# Page: AgentScope Overview

# AgentScope Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gemini/styleguide.md](.gemini/styleguide.md)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [assets/images/agentscope.png](assets/images/agentscope.png)
- [docs/NEWS.md](docs/NEWS.md)
- [docs/NEWS_zh.md](docs/NEWS_zh.md)
- [examples/agent_service/README.md](examples/agent_service/README.md)
- [src/agentscope/__init__.py](src/agentscope/__init__.py)
- [src/agentscope/_version.py](src/agentscope/_version.py)
- [src/agentscope/middleware/__init__.py](src/agentscope/middleware/__init__.py)
- [src/agentscope/middleware/_longterm_memory/__init__.py](src/agentscope/middleware/_longterm_memory/__init__.py)
- [src/agentscope/middleware/_longterm_memory/_reme/__init__.py](src/agentscope/middleware/_longterm_memory/_reme/__init__.py)

</details>



AgentScope v2 is a production-ready, high-performance multi-agent framework designed to leverage the reasoning and tool-calling capabilities of modern Large Language Models (LLMs) [README.md:64-70](). Unlike frameworks that rely on rigid prompt templates, AgentScope focuses on flexible abstractions that allow agents to operate autonomously while providing developers with robust control through a two-layer architecture [README.md:64-70]().

The current version of the framework is `2.0.12dev` [src/agentscope/_version.py:4-4](). For quick setup and guidelines on contributing, see the child pages below:
- [Getting Started & Installation](#1.1) — How to install AgentScope, configure API keys via credentials, set up the environment, and run the first agent [README.md:98-120]().
- [Contributing & Development Standards](#1.2) — Guidelines for contributing, coding standards, and repository workflows [.github/copilot-instructions.md:1-12]() (for details, see [Contributing & Development Standards](#1.2)).

Sources: [README.md:64-70](), [src/agentscope/_version.py:4-4](), [README.md:98-120](), [.github/copilot-instructions.md:1-12]()

## Two-Layer Architecture

AgentScope is structured into two primary layers: the **SDK Layer** for local development and agent logic, and the **Agent Service Layer** for production deployment and multi-agent orchestration [README.md:124-142]().

### SDK Layer (Core Logic)
The SDK provides the building blocks for creating individual agents. It revolves around the `Agent` class and the **ReAct** (Reasoning-Acting) loop, which handles structured outputs, real-time interruptions, and tool execution [README.md:128-128](). Recent additions include `PipelineProtocol` and `GoalPipeline`, which allow for fixed-logic multi-agent execution and goal-oriented iteration [README_zh.md:79-79]().

*   **Models:** Support for LLM, Embedding, and TTS providers including OpenAI, Anthropic, Gemini, DashScope, DeepSeek, Moonshot, Volcengine, xAI, and Ollama [README.md:130-130]().
*   **Middleware:** A hook-based system (e.g., `RAGMiddleware`, `TTSMiddleware`, `ModelRouterMiddleware`) that wraps agent actions to handle context compression, memory, and tracing [src/agentscope/middleware/__init__.py:4-14]().
*   **Tool System:** Managed via `Toolkit` and `ToolGroup`, supporting Python functions, MCP (Model Context Protocol), and specialized skills [README.md:129-129]().

### Agent Service Layer (Backend & Deployment)
The Service layer facilitates scaling agents into multi-user, multi-session applications. It utilizes a FastAPI-based backend to manage agent lifecycles, persistence, and communication [examples/agent_service/README.md:1-3]().

*   **Persistence:** Standardized `StorageBase` for SQL and Redis backends [examples/agent_service/README.md:7-7]().
*   **Workspaces:** Sandboxed environments for safe tool execution including Docker, K8s, Daytona, E2B, and OpenSandbox [docs/NEWS.md:21-22]().
*   **Channels:** Integration with IM platforms like Feishu (Lark), Discord, and DingTalk [docs/NEWS.md:15-17]().

#### AgentScope Architecture Overview
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserInteraction["User Interaction"]
        WebUI["Web UI"]
        Console["Console launch_console"]
    end

    subgraph "CodeEntitySpaceSDK"
        AgentClass["Agent Class"]
        GoalPipeline["GoalPipeline"]
        ReActLoop["ReAct Loop"]
        MiddlewareBase["MiddlewareBase"]
        Toolkit["Toolkit"]
    end

    subgraph "CodeEntitySpaceService"
        FastAPIApp["FastAPI create_app"]
        MessageBus["MessageBus"]
        StorageRedis["StorageBase Redis"]
        WorkspaceDaytona["WorkspaceBase Daytona"]
    end

    UserInteraction <--> WebUI
    UserInteraction <--> Console
    WebUI <--> FastAPIApp
    Console <--> AgentClass
    FastAPIApp <--> AgentClass
    AgentClass --> ReActLoop
    GoalPipeline --> AgentClass
    ReActLoop --> MiddlewareBase
    ReActLoop --> Toolkit
    FastAPIApp --> MessageBus
    FastAPIApp --> StorageRedis
    Toolkit --> WorkspaceDaytona
```
Sources: [README.md:124-142](), [README_zh.md:79-79](), [README.md:130-130](), [src/agentscope/middleware/__init__.py:4-14](), [README.md:129-129](), [examples/agent_service/README.md:1-3](), [examples/agent_service/README.md:7-7](), [docs/NEWS.md:21-22](), [docs/NEWS.md:15-17]()

## Key Design Principles

AgentScope is built on several core principles to ensure maintainability and performance:

1.  **Reasoning over Constraints:** The framework prioritizes the model's innate reasoning and tool-use abilities over opinionated orchestrations [README.md:68-70]().
2.  **Lazy Loading:** To keep the core package lightweight, third-party dependencies are imported only when needed at the function level [.github/copilot-instructions.md:10-19](). This is enforced by the `[MUST] Lazy Loading` rule in the contribution guidelines [.github/copilot-instructions.md:10-19]().
3.  **Strict Encapsulation:** Internal framework components are prefixed with `_` to distinguish them from the public API, with exposure controlled through `__init__.py` [src/agentscope/__init__.py:5-10](). This is part of the `[MUST] Encapsulation Standards` [.github/copilot-instructions.md:27-30]().
4.  **Extensibility:** Features like Long-term Memory are implemented as swappable middlewares, such as `ReMeMiddleware`, `Mem0Middleware`, and `AgenticMemoryMiddleware` [src/agentscope/middleware/_longterm_memory/__init__.py:4-6]().

#### Bridging NL and Code Entities
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        direction TB
        Memory["Memory"]
        Tools["Tools"]
        Sandbox["Sandbox"]
        IMChannels["IM Channels"]
        FixedLogic["Fixed Logic"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        ReMeMemory["ReMeMiddleware AgenticMemoryMiddleware Mem0Middleware"]
        ToolkitTools["Toolkit MCPTool FunctionTool"]
        SandboxBackends["DaytonaBackend DockerBackend K8sBackend"]
        Channels["FeishuChannel DiscordChannel DingTalkChannel"]
        Pipelines["GoalPipeline PipelineProtocol"]
    end

    Memory -.-> ReMeMemory
    Tools -.-> ToolkitTools
    Sandbox -.-> SandboxBackends
    IMChannels -.-> Channels
    FixedLogic -.-> Pipelines
```
Sources: [README.md:68-70](), [.github/copilot-instructions.md:10-19](), [src/agentscope/__init__.py:5-10](), [.github/copilot-instructions.md:27-30](), [src/agentscope/middleware/_longterm_memory/__init__.py:4-6]()

## Wiki Navigation

This wiki is organized to take you from basic setup to deep architectural dives:

*   **[Getting Started & Installation](#1.1):** Environment setup (Python 3.11+), API key configuration, and running your first agent via package installation [README.md:98-120]().
*   **[Contributing & Development Standards](#1.2):** Guidelines for contributions, lazy-loading rules, docstring formats, and coding style [.github/copilot-instructions.md:1-97]().
*   **[Core SDK Architecture](#2):** Deep dive into the `Agent` class, message system, and middleware hooks. Covers `GoalPipeline` orchestration [README_zh.md:79-79]().
*   **[Model Layer](#3):** Details on LLM adapters (OpenAI, Anthropic, Gemini, etc.), embedding models, and TTS integration [README.md:130-130]().
*   **[Tool System](#4):** How to build skills, use built-in tools (Bash, Filesystem), and integrate with MCP servers [README.md:129-129]().
*   **[Workspace & Execution Environments](#5):** Managing local and sandboxed environments like Docker, K8s, and Daytona [docs/NEWS.md:21-22]().
*   **[RAG (Retrieval-Augmented Generation)](#6):** Implementing document pipelines, vector stores, and long-term memory [src/agentscope/middleware/_longterm_memory/__init__.py:4-6]().
*   **[Agent Service (Backend)](#7):** Building and deploying the FastAPI backend, session management, and multi-agent teams [examples/agent_service/README.md:1-3]().
*   **[Web UI Frontend](#8):** Exploring the React-based frontend components and SSE streaming [examples/agent_service/README.md:53-61]().
*   **[Realtime Voice & Terminal Interfaces](#9):** Overview of the speech-to-speech realtime stack and text-based terminal interfaces [README_zh.md:81-82]().
*   **[Testing Infrastructure](#10):** Overview of unit tests, integration tests, and model example scripts.
*   **[Glossary](#11):** Definitions of codebase-specific terms and code pointers.

Sources: [README.md:98-120](), [.github/copilot-instructions.md:1-97](), [README_zh.md:79-79](), [README.md:130-130](), [README.md:129-129](), [docs/NEWS.md:21-22](), [src/agentscope/middleware/_longterm_memory/__init__.py:4-6](), [examples/agent_service/README.md:1-3](), [examples/agent_service/README.md:53-61](), [README_zh.md:81-82]()

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gemini/styleguide.md](.gemini/styleguide.md)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [assets/images/agentscope.png](assets/images/agentscope.png)
- [docs/NEWS.md](docs/NEWS.md)
- [docs/NEWS_zh.md](docs/NEWS_zh.md)
- [examples/agent_service/README.md](examples/agent_service/README.md)
- [examples/rag/README.md](examples/rag/README.md)
- [pyproject.toml](pyproject.toml)
- [src/agentscope/_version.py](src/agentscope/_version.py)
- [src/agentscope/middleware/__init__.py](src/agentscope/middleware/__init__.py)
- [src/agentscope/middleware/_longterm_memory/__init__.py](src/agentscope/middleware/_longterm_memory/__init__.py)
- [src/agentscope/middleware/_longterm_memory/_reme/__init__.py](src/agentscope/middleware/_longterm_memory/_reme/__init__.py)
- [src/agentscope/rag/__init__.py](src/agentscope/rag/__init__.py)
- [src/agentscope/rag/_vdb/__init__.py](src/agentscope/rag/_vdb/__init__.py)

</details>



This page covers the core setup procedures for AgentScope, detailing how to install the package, manage optional dependencies via `pyproject.toml`, configure API keys using centralized credentials, and execute your first agentic workflow or retrieval pipeline.

Sources:
- [README.md:98-120]()
- [pyproject.toml:1-52]()

---

## Installation

AgentScope requires **Python 3.11** or higher [pyproject.toml:20-20](). It utilizes a modular installation scheme powered by `pyproject.toml` optional dependencies, keeping the base installation lightweight while supporting diverse models, storage backends, search providers, and execution environments [pyproject.toml:53-195]().

### Core Installation
To install the base SDK with standard runtime dependencies:
```bash
uv pip install agentscope
```

Sources:
- [pyproject.toml:21-52]()

### From Source
To install AgentScope from its source code:
```bash
# Pull the source code from GitHub
git clone -b main https://github.com/agentscope-ai/agentscope.git

# Install the package in editable mode
cd agentscope
uv pip install -e .
```

Sources:
- [README.md:110-120]()
- [pyproject.toml:21-52]()

### Optional Dependencies (Extras)
Advanced capabilities are exposed through optional dependency groups defined in `pyproject.toml` [pyproject.toml:53-195]():

| Extra | Description | Key Dependencies |
| :--- | :--- | :--- |
| `models` | Extended provider support (Gemini, Ollama, xAI) | `google-genai`, `ollama>=0.5.4`, `xai-sdk` [pyproject.toml:55-64]() |
| `service` | FastAPI-based Agent Service components | `fastapi`, `uvicorn`, `ag-ui-protocol>=0.1.10` [pyproject.toml:67-73]() |
| `storage-redis` | Redis storage backend | `redis` [pyproject.toml:75-75]() |
| `storage-sql` | Async SQLAlchemy 2.0 + Alembic storage | `sqlalchemy[asyncio]>=2.0`, `alembic>=1.13` [pyproject.toml:79-82]() |
| `rag` | Document processing parsers and utilities | `pypdf`, `python-pptx`, `python-docx`, `pandas` [pyproject.toml:137-144]() |
| `vdb-qdrant` | In-memory/cloud vector search | `qdrant-client` [pyproject.toml:128-128]() |
| `vdb-milvus` | Local persistent vector search | `pymilvus>=2.4.0`, `milvus-lite>=3.1.0` [pyproject.toml:129-132]() |
| `vdb-mongodb` | MongoDB Atlas vector search | `pymongo>=4.7` [pyproject.toml:133-133]() |
| `vdb-elasticsearch` | Elasticsearch vector search | `elasticsearch[async]>=8.12` [pyproject.toml:134-134]() |
| `workspace` | Sandboxed execution backends | `aiodocker`, `kubernetes-asyncio`, `e2b`, `daytona` [pyproject.toml:91-103]() |
| `channel` | IM Platform integrations | `lark-oapi`, `discord.py`, `dingtalk-stream` [pyproject.toml:86-90]() |
| `memory` | Long-term memory backends | `mem0ai>=2.0.0`, `reme-ai>=0.4.0.6` [pyproject.toml:153-159]() |
| `realtime` | Realtime voice capabilities | `websockets>=13`, `sounddevice` [pyproject.toml:115-118]() |
| `tui` | Terminal User Interface | `textual>=8.2,<9` [pyproject.toml:120-122]() |
| `a2a` | Agent-to-Agent communication protocol | `a2a-sdk>=1.1.1` [pyproject.toml:124-126]() |
| `full` | All features and integrations | All above extras combined [pyproject.toml:176-195]() |

**Example: Installing RAG with local Milvus support**
```bash
uv pip install "agentscope[rag,vdb-milvus]"
```

Sources:
- [pyproject.toml:20-195]()

---

## Architecture: Mapping Natural Language to Code Entities

AgentScope bridges high-level natural language instructions and unstructured inputs into concrete code classes within the SDK.

### Request Execution Pipeline
This diagram maps the transition from natural language inputs to SDK runtime entities during model execution, bridging the natural language space to specific classes such as `Msg` and `ChatModelBase`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        UserInput["UserInput"]
    end

    subgraph CodeEntitySpace["CodeEntitySpace"]
        Msg["Msg"]
        Agent["Agent"]
        Model["ChatModelBase"]
        Cred["CredentialBase"]
    end

    subgraph ExternalAPI["ExternalAPI"]
        ProviderAPI["ProviderAPI"]
    end

    UserInput -->|"EncapsulatedInto"| Msg
    Msg -->|"ProcessedBy"| Agent
    Agent -->|"InvokesImpl"| Model
    Model -->|"AuthenticatesWith"| Cred
    Model -->|"TransmitsHTTP"| ProviderAPI
```

Sources:
- [pyproject.toml:21-52]()
- [src/agentscope/middleware/__init__.py:4-39]()

### RAG Subsystem Mapping
This diagram associates document processing concepts with classes in the `agentscope.rag` module, such as `ParserBase` [src/agentscope/rag/__init__.py:9-17]() and `VectorStoreBase` [src/agentscope/rag/__init__.py:18-27]().

```mermaid
graph LR
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        RawDocs["RawDocuments"]
        SearchQuery["SearchQuery"]
    end

    subgraph CodeEntitySpace["CodeEntitySpace"]
        Parser["ParserBase"]
        Chunker["ApproxTokenChunker"]
        VDB["VectorStoreBase"]
        KB["KnowledgeBase"]
    end

    RawDocs -->|"ParsedBy"| Parser
    Parser -->|"ChunkedInto"| Chunker
    Chunker -->|"IndexedAsVectorRecord"| VDB
    VDB -->|"ManagedBy"| KB
    SearchQuery -->|"QueriedAgainst"| KB
```

Sources:
- [src/agentscope/rag/__init__.py:4-51]()

---

## Vector Database Setup for RAG

For Retrieval-Augmented Generation, AgentScope abstracts vector persistence behind the `VectorStoreBase` interface [src/agentscope/rag/__init__.py:18-27](). Concrete stores implement bulk indexing, metadata filtering, and vector search operations [examples/rag/README.md:1-192]().

| Database | Implementation Class | Extra |
| :--- | :--- | :--- |
| Qdrant | `QdrantStore` | `vdb-qdrant` [pyproject.toml:128-128]() |
| Milvus Lite | `MilvusLiteStore` | `vdb-milvus` [pyproject.toml:129-132]() |
| MongoDB | `MongoDBStore` | `vdb-mongodb` [pyproject.toml:133-133]() |
| Elasticsearch | `ElasticsearchStore` | `vdb-elasticsearch` [pyproject.toml:134-134]() |

### Quick-Start: Milvus Lite
Milvus Lite provides local file-based vector storage without requiring an external server daemon [examples/rag/README.md:22-31]().

```python
from agentscope.rag import MilvusLiteStore

store = MilvusLiteStore(uri="./rag_demo.db")
```

Sources:
- [examples/rag/README.md:22-41]()
- [src/agentscope/rag/__init__.py:18-27]()

### Quick-Start: Elasticsearch
For production deployments, `ElasticsearchStore` supports HNSW indexing, point-in-time search, and metadata filtering [examples/rag/README.md:156-175]().

```python
import os
from agentscope.rag import ElasticsearchStore

store = ElasticsearchStore(
    hosts=os.environ["ELASTICSEARCH_URL"],
    num_candidates=100,
    refresh="wait_for"
)
```

Sources:
- [examples/rag/README.md:156-175]()
- [src/agentscope/rag/__init__.py:18-27]()

---

# Page: Contributing & Development Standards

# Contributing & Development Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/claim-expiry.yml](.github/workflows/claim-expiry.yml)
- [.github/workflows/issue-claim.yml](.github/workflows/issue-claim.yml)
- [.github/workflows/issue-triage.yml](.github/workflows/issue-triage.yml)
- [.github/workflows/pr-review-relay.yml](.github/workflows/pr-review-relay.yml)
- [.github/workflows/pr-state-labels.yml](.github/workflows/pr-state-labels.yml)
- [.github/workflows/pr-title-check.yml](.github/workflows/pr-title-check.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/publish-pypi.yml](.github/workflows/publish-pypi.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/unittest.yml](.github/workflows/unittest.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONTRIBUTING_zh.md](CONTRIBUTING_zh.md)
- [scripts/claim_intent.py](scripts/claim_intent.py)
- [scripts/issue_triage.py](scripts/issue_triage.py)
- [src/agentscope/app/workspace_manager/__init__.py](src/agentscope/app/workspace_manager/__init__.py)
- [src/agentscope/workspace/__init__.py](src/agentscope/workspace/__init__.py)
- [tests/issue_triage_test.py](tests/issue_triage_test.py)
- [tests/workspace_manager_applecontainer_test.py](tests/workspace_manager_applecontainer_test.py)

</details>



This page outlines the technical standards, workflows, and infrastructure for contributing to the AgentScope codebase. It covers coding conventions, mandatory lazy-loading rules and factory patterns for optional dependencies, docstring and comment standards, pre-commit hooks, CI/CD pipelines in `.github/workflows/`, and the pull request (PR) lifecycle.

---

## 1. Development Workflow & PR Process

AgentScope follows a structured contribution workflow to ensure code quality and maintainability. All contributors are expected to follow the [Conventional Commits](https://www.conventionalcommits.org/) specification for commit messages and PR titles [CONTRIBUTING.md:128-128]().

### PR Title & Commit Standards
PR titles are automatically validated by GitHub Actions [.github/workflows/pr-title-check.yml:1-49]() to follow the format: `<type>(<scope>): <description>` [.github/PULL_REQUEST_TEMPLATE.md:3-4](). The scope must be lowercase, using only alphanumeric characters, hyphens, or underscores [.github/workflows/pr-title-check.yml:33-36]().

| Type | Purpose |
| :--- | :--- |
| `feat` | New features or capabilities [CONTRIBUTING.md:135-135](). |
| `fix` | Bug fixes [CONTRIBUTING.md:136-136](). |
| `docs` | Documentation changes only [CONTRIBUTING.md:137-137](). |
| `style` | Changes that do not affect the meaning of the code (white-space, formatting, etc.) [CONTRIBUTING.md:138-138](). |
| `refactor` | Code changes that neither fix a bug nor add a feature [CONTRIBUTING.md:139-139](). |
| `perf` | Performance improvements [CONTRIBUTING.md:140-140](). |
| `ci` | Changes to CI/CD configuration or scripts [CONTRIBUTING.md:142-142](). |
| `chore` | Build process or auxiliary tool/library changes [CONTRIBUTING.md:143-143](). |

Sources: [CONTRIBUTING.md:128-152](), [.github/PULL_REQUEST_TEMPLATE.md:1-8](), [.github/workflows/pr-title-check.yml:1-49]()

### Issue Claiming and PR Review Process
Contributors can claim issues labeled `help wanted` by commenting on them [CONTRIBUTING.md:20-25](). The `issue-claim.yml` workflow [.github/workflows/issue-claim.yml:1-171]() manages issue assignments, ensuring that issues are not claimed if they are still being verified (`triage/verifying` label) [.github/workflows/issue-claim.yml:119-125](), not confirmed as a bug (`triage/confirmed` label) [.github/workflows/issue-claim.yml:140-147](), or are on the roadmap and not explicitly marked `Help Wanted` [.github/workflows/issue-claim.yml:149-159]().

Sources: [.github/workflows/issue-claim.yml:1-171](), [.github/workflows/pr-state-labels.yml:1-159]()

### PR Checklist & AI Usage Policy
Before submitting a PR, contributors must ensure:
1. An issue has been created for this PR and is linked [.github/PULL_REQUEST_TEMPLATE.md:21-21]().
2. Docstrings follow Google style [.github/PULL_REQUEST_TEMPLATE.md:23-23]().
3. Related documentation has been updated in the `agentscope-ai/docs` repository [.github/PULL_REQUEST_TEMPLATE.md:24-24]().
4. All pre-commit hooks pass locally [CONTRIBUTING.md:110-118]().
5. Unit tests are provided for new features.
6. Optional dependencies are lazy-loaded [CONTRIBUTING.md:145-155]().

AgentScope welcomes AI coding assistants (e.g., Claude Code, Cursor, Copilot) under a responsible use policy: contributors remain the authors, must review all generated code line by line, and must keep PRs atomic [CONTRIBUTING.md:46-78]().

Sources: [CONTRIBUTING.md:46-78](), [CONTRIBUTING.md:110-118](), [CONTRIBUTING.md:145-155](), [.github/PULL_REQUEST_TEMPLATE.md:19-25]()

---

## 2. Coding Standards & Conventions

### Lazy Loading & Factory Patterns
To keep the core SDK lightweight, any dependency **not listed in `[project.dependencies]` of `pyproject.toml`** must be **lazy-imported** at the point of use rather than at the module top level [CONTRIBUTING.md:145-155](). This ensures that `import agentscope` remains lightweight and `ImportError` only surfaces when a feature actually relying on the optional extra is invoked [CONTRIBUTING.md:155-155]().

For example:
```python
def some_function():
    import google.genai  # from the `gemini` extra — lazy-imported
    # ... use google.genai here
```
[CONTRIBUTING.md:145-155]()

### Encapsulation Standards
- All Python files under `src/agentscope` should be named with an underscore (`_`) prefix, and public exposure is strictly controlled through `__init__.py` files (e.g., `src/agentscope/workspace/__init__.py:1-35]`, `src/agentscope/app/workspace_manager/__init__.py:1-30]()`).
- Classes and functions used internally by the framework that do not need to be exposed to users must also be prefixed with an underscore (`_`).

### Docstring & Comment Standards
All classes and methods must have complete English docstrings following Google style with reStructuredText formatting for special blocks [.github/PULL_REQUEST_TEMPLATE.md:23-23]().

```python
def func(a: str, b: int | None = None) -> str:
    """{description}

    Args:
        a (`str`):
            The argument a
        b (`int | None`, optional):
            The argument b

    Returns:
        `str`:
            The return str

    .. note::
        Example note regarding behavior.
    """
```

Sources: [CONTRIBUTING.md:145-155](), [.github/PULL_REQUEST_TEMPLATE.md:23-23](), [src/agentscope/workspace/__init__.py:1-35](), [src/agentscope/app/workspace_manager/__init__.py:1-30]()

---

## 3. Pre-commit & Validation Pipeline

AgentScope employs a multi-stage linting process via `pre-commit` and GitHub Actions to ensure code consistency and type safety [.github/workflows/pre-commit.yml:1-29]().

### Contribution Validation Pipeline Architecture
Diagram Title: "Contribution Validation Pipeline Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        Contributor["Contributor"] --> WriteCodeAndCommit["Write Code and Commit"]
    end

    subgraph "Code Entity Space"
        WriteCodeAndCommit --> PreCommitHook["pre-commit install"]
        PreCommitHook --> BlackFormatter["Black Formatter"]
        PreCommitHook --> MypyTypeChecker["Mypy Type Checker"]
        PreCommitHook --> Flake8Linter["Flake8 Linter"]
    end

    subgraph "CI Validation Space"
        BlackFormatter --> WorkflowPreCommit["pre-commit.yml"]
        MypyTypeChecker --> WorkflowPreCommit
        Flake8Linter --> WorkflowPreCommit
        WorkflowPreCommit --> UnittestYml["unittest.yml"]
    end
```
Sources: [.github/workflows/pre-commit.yml:1-29](), [.github/workflows/unittest.yml:1-38]()

---

## 4. CI/CD Workflows & Automation Architecture

AgentScope utilizes GitHub Actions in the `.github/workflows/` directory for automated validation, package publishing, and issue maintenance.

| Workflow | File | Description |
| :--- | :--- | :--- |
| **Pre-commit** | `pre-commit.yml` | Executes linting hooks on the entire codebase [.github/workflows/pre-commit.yml:1-29](). |
| **Stale** | `stale.yml` | Marks and closes inactive issues/PRs after 60 days [.github/workflows/stale.yml:21-35](). |
| **Publish PyPi Package** | `publish-pypi.yml` | Builds wheels and uploads packages to PyPI upon release [.github/workflows/publish-pypi.yml:9-43](). |
| **PR State Labels** | `pr-state-labels.yml` | Manages PR state labels (e.g., `pr/awaiting-review`, `pr/awaiting-changes`) and checks for linked issues [.github/workflows/pr-state-labels.yml:1-159](). |
| **PR Title Check** | `pr-title-check.yml` | Enforces Conventional Commits formatting on pull request titles [.github/workflows/pr-title-check.yml:1-49](). |
| **Issue Triage** | `issue-triage.yml` | An AI agent triages new issues to determine if they are bug reports and verifies claims [.github/workflows/issue-triage.yml:1-177](). |
| **Issue Claim** | `issue-claim.yml` | Allows contributors to claim issues by commenting, assigning them to the claimant [.github/workflows/issue-claim.yml:1-171](). |

### CI/CD Automation Architecture
Diagram Title: "CI/CD Automation Architecture"
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserIssueOrPR["User Issue / Pull Request"] --> TriggerWorkflow["Trigger GitHub Action"]
    end

    subgraph "Code Entity Space"
        TriggerWorkflow --> IssueTriageWorkflow["issue-triage.yml"]
        TriggerWorkflow --> IssueClaimWorkflow["issue-claim.yml"]
        TriggerWorkflow --> PrStateLabelsWorkflow["pr-state-labels.yml"]
        TriggerWorkflow --> PrTitleCheckWorkflow["pr-title-check.yml"]
        TriggerWorkflow --> PublishPypiWorkflow["publish-pypi.yml"]
        TriggerWorkflow --> StaleWorkflow["stale.yml"]

        IssueTriageWorkflow --> ScriptIssueTriage["scripts/issue_triage.py"]
        IssueClaimWorkflow --> ScriptClaimIntent["scripts/claim_intent.py"]
    end

    subgraph "Execution Output"
        ScriptIssueTriage --> TriageResult["Triage Label & Verdict"]
        ScriptClaimIntent --> ClaimResult["Issue Assignment"]
        PrTitleCheckWorkflow --> TitleValid["Semantic Check"]
    end
```
Sources: [.github/workflows/pre-commit.yml:1-29](), [.github/workflows/stale.yml:1-35](), [.github/workflows/publish-pypi.yml:9-43](), [.github/workflows/pr-state-labels.yml:1-159](), [.github/workflows/pr-title-check.yml:1-49](), [.github/workflows/issue-triage.yml:1-177](), [.github/workflows/issue-claim.yml:1-171]()

---

# Page: Core SDK Architecture

# Core SDK Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agentscope/agent/_agent.py](src/agentscope/agent/_agent.py)
- [src/agentscope/event/_event.py](src/agentscope/event/_event.py)
- [src/agentscope/message/_base.py](src/agentscope/message/_base.py)
- [tests/agent_basic_test.py](tests/agent_basic_test.py)
- [tests/agent_interrupt_test.py](tests/agent_interrupt_test.py)
- [tests/compress_context_test.py](tests/compress_context_test.py)
- [tests/event_test.py](tests/event_test.py)
- [tests/event_to_message_test.py](tests/event_to_message_test.py)
- [tests/hitl_external_execution_test.py](tests/hitl_external_execution_test.py)
- [tests/hitl_user_confirmation_test.py](tests/hitl_user_confirmation_test.py)

</details>



The AgentScope SDK layer provides the fundamental building blocks for creating autonomous agents. It defines the core `Agent` class [src/agentscope/agent/_agent.py:125-135](), the reasoning-acting loop, a sophisticated middleware system for intercepting execution, state management, permission enforcement [src/agentscope/agent/_agent.py:202-204](), and a robust message/event bus [src/agentscope/event/_event.py:25-68]().

As a parent page, this section offers a high-level overview of the SDK architecture. For deep technical details, refer to the child pages linked throughout.

Sources: [src/agentscope/agent/_agent.py:125-135](), [src/agentscope/agent/_agent.py:202-204](), [src/agentscope/event/_event.py:25-68]()

## Agent & ReAct Loop

The `Agent` class [src/agentscope/agent/_agent.py:125-135]() is the primary entity in the SDK. It orchestrates the interaction between a language model, a toolkit, internal state, and optional middlewares. The core of its execution is the **Reasoning-Acting (ReAct)** loop, which allows the agent to iteratively think, call tools, and process results until a task is completed or interrupted.

Key configurations and interfaces include:
*   `reply` and `reply_stream`: High-level coroutines and async generators for generating full responses and streaming events [src/agentscope/agent/_agent.py:128-187]().
*   `ReActConfig`: Controls loop parameters such as maximum iterations [src/agentscope/agent/_agent.py:140-140]().
*   `ContextConfig`: Manages trigger ratios, compression prompts, and tool result limits [src/agentscope/agent/_config.py:51-165]().
*   `InjectionConfig`: Controls runtime state injection like wall-clock time and task context [src/agentscope/agent/_agent.py:141-141]().

For details, see [Agent & ReAct Loop](#2.1).

Sources: [src/agentscope/agent/_agent.py:125-187]()

### SDK Component Interaction Diagram
```mermaid
graph TD
    subgraph "Code Entity Space"
        AgentNode["Agent"]
        MiddlewareNode["MiddlewareBase"]
        StateNode["AgentState"]
        ToolkitNode["Toolkit"]
        PermissionEngineNode["PermissionEngine"]
    end

    AgentNode -->|"wraps execution with"| MiddlewareNode
    AgentNode -->|"persists/loads"| StateNode
    AgentNode -->|"executes tools via"| ToolkitNode
    AgentNode -->|"validates actions with"| PermissionEngineNode
```
Sources: [src/agentscope/agent/_agent.py:125-204](), [src/agentscope/state/_state.py:1-21]()

## Middleware System

AgentScope employs an interception system based on `MiddlewareBase`. Middlewares can be injected into an agent to modify its behavior (e.g., adding RAG, logging, TTS, or long-term memory) without altering the core agent source code. Supported patterns include:
1.  **Onion Pattern**: Wraps execution points such as `on_reply`, `on_reasoning`, `on_acting`, and `on_model_call`.
2.  **Transformer Pattern**: Sequentially modifies data payloads like system prompts.

For details, see [Middleware System](#2.2).

Sources: [src/agentscope/agent/_agent.py:134-134]()

## Messages & Events

Communication and streaming updates in AgentScope are handled via structured message objects and agent events:
*   **Messages**: Structured objects (`Msg`, `AssistantMsg`, `UserMsg`, `SystemMsg`) representing conversation history and outputs, containing typed `ContentBlock` elements [src/agentscope/message/_base.py:70-98]().
*   **Events**: Fine-grained signals defined in the `AgentEvent` hierarchy (e.g., `TextBlockDeltaEvent`, `ToolCallStartEvent`, `ModelCallEndEvent`) emitted during `reply_stream` execution [src/agentscope/event/_event.py:25-68]().

For details, see [Messages & Events](#2.3).

Sources: [src/agentscope/message/_base.py:70-98](), [src/agentscope/event/_event.py:25-68]()

## State Management

The `AgentState` class encapsulates all persistent data for an agent, enabling seamless serialization and session resumption. It includes:
*   **Context**: The uncompressed conversation history (`list[Msg]`).
*   **Summary**: Compressed memory for long-running sessions governed by `ContextConfig` [src/agentscope/agent/_agent.py:139-139]().
*   **ToolContext**: Caches for file tools and activated tool groups.
*   **ReplyContext**: Metadata for the active reply, tracking iteration counts and structured output schemas [src/agentscope/agent/_agent.py:35-35]().

Sources: [src/agentscope/agent/_agent.py:34-35](), [src/agentscope/agent/_agent.py:139-139]()

## Permission Engine & HITL

The `PermissionEngine` governs tool execution safety [src/agentscope/agent/_agent.py:202-204](). It evaluates rules to determine if an action should be allowed, denied, or require **Human-In-The-Loop (HITL)** confirmation.
*   **HITL Flow**: When a rule returns a prompt requirement, the agent emits a `RequireUserConfirmEvent` [src/agentscope/event/_event.py:59-60]() and pauses execution until a `UserConfirmResultEvent` is received [src/agentscope/event/_event.py:62-62]().
*   **File Permissions**: Built-in tools integrate with the permission context to enforce safe path boundaries and sensitive file checks.

For details, see [Permission Engine & HITL](#2.4).

Sources: [src/agentscope/agent/_agent.py:202-204](), [src/agentscope/event/_event.py:59-62]()

## Pipelines, Console & A2A

Beyond individual agents, the SDK offers higher-level orchestration and interaction channels:
*   **Pipelines**: `PipelineProtocol` and workflow pipelines manage multi-step goals.
*   **Interactive Console**: Terminal-based rendering handles event streams and HITL prompt handling.
*   **A2A Integration**: Agent-to-agent protocol client-server communication.

For details, see [Pipelines, Console & A2A](#2.5).

Sources: [src/agentscope/agent/_agent.py:125-135]()

### Natural Language to Code Entity Space Mapping
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_A["TheAgent"]
        NL_M["AgentMemory"]
        NL_P["HumanApproval"]
        NL_E["RealtimeEvents"]
        NL_T["FileTools"]
    end

    subgraph "CodeEntitySpace"
        C_A["Agent"]
        C_M["AgentState"]
        C_P["PermissionEngine"]
        C_E["AgentEvent"]
        C_T["Toolkit"]
    end

    NL_A --- C_A
    NL_M --- C_M
    NL_P --- C_P
    NL_E --- C_E
    NL_T --- C_T
```
Sources: [src/agentscope/agent/_agent.py:125-135](), [src/agentscope/state/_state.py:1-21](), [src/agentscope/agent/_agent.py:202-204](), [src/agentscope/event/_event.py:25-68]()

### Execution Pipeline Space Bridge
```mermaid
graph TD
    subgraph "NaturalLanguageConcepts"
        NL_Loop["ReasoningActingLoop"]
        NL_Middleware["CustomInterception"]
    end

    subgraph "CodeEntities"
        C_Agent["Agent"]
        C_Middleware["MiddlewareBase"]
    end

    NL_Loop -->|"implemented by"| C_Agent
    NL_Middleware -->|"subclassed from"| C_Middleware
```
Sources: [src/agentscope/agent/_agent.py:125-135]()

---

# Page: Agent & ReAct Loop

# Agent & ReAct Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/web_ui/frontend/src/pages/knowledge/index.tsx](examples/web_ui/frontend/src/pages/knowledge/index.tsx)
- [src/agentscope/agent/_agent.py](src/agentscope/agent/_agent.py)
- [src/agentscope/agent/_config.py](src/agentscope/agent/_config.py)
- [src/agentscope/app/_router/_agent.py](src/agentscope/app/_router/_agent.py)
- [src/agentscope/app/_router/_knowledge_base.py](src/agentscope/app/_router/_knowledge_base.py)
- [src/agentscope/app/_router/_schema/_knowledge_base.py](src/agentscope/app/_router/_schema/_knowledge_base.py)
- [src/agentscope/app/_router/_schema/_sop.py](src/agentscope/app/_router/_schema/_sop.py)
- [src/agentscope/app/_router/_sop.py](src/agentscope/app/_router/_sop.py)
- [src/agentscope/app/_router/_workspace.py](src/agentscope/app/_router/_workspace.py)
- [src/agentscope/app/_service/_knowledge_base.py](src/agentscope/app/_service/_knowledge_base.py)
- [src/agentscope/event/_event.py](src/agentscope/event/_event.py)
- [src/agentscope/message/_base.py](src/agentscope/message/_base.py)
- [tests/agent_basic_test.py](tests/agent_basic_test.py)
- [tests/agent_config_grouping_test.py](tests/agent_config_grouping_test.py)
- [tests/agent_injection_test.py](tests/agent_injection_test.py)
- [tests/agent_interrupt_test.py](tests/agent_interrupt_test.py)
- [tests/compress_context_test.py](tests/compress_context_test.py)
- [tests/compress_tool_result_test.py](tests/compress_tool_result_test.py)
- [tests/event_test.py](tests/event_test.py)
- [tests/event_to_message_test.py](tests/event_to_message_test.py)
- [tests/hitl_external_execution_test.py](tests/hitl_external_execution_test.py)
- [tests/hitl_user_confirmation_test.py](tests/hitl_user_confirmation_test.py)
- [tests/service_knowledge_base_upload_test.py](tests/service_knowledge_base_upload_test.py)

</details>



## Purpose and Scope

This page provides a comprehensive technical breakdown of the `Agent` class (`[src/agentscope/agent/_agent.py:125-142]()`), which serves as the core orchestration entity in AgentScope v2. It details the asynchronous execution interfaces `reply` and `reply_stream`, the Reasoning-Acting (ReAct) loop internals, runtime state injection, context compression pipelines, structured output enforcement, and interruption/HITL handling mechanisms.

Sources: `[src/agentscope/agent/_agent.py:125-142]()`

---

## 1. The Agent Class Overview & Configuration

The `Agent` class encapsulates conversation history, model adapters, toolkits, and execution configuration to power autonomous multi-turn agents.

### Key Components
- **State Management**: Uses `AgentState` (`[src/agentscope/agent/_agent.py:182-183]()`) to track conversation history, summaries, read file caches, and task states (`[src/agentscope/state/_state.py:175-180]()`).
- **Model Integration**: Operates over a `ChatModelBase` instance (`[src/agentscope/agent/_agent.py:181-181]()`) for text generation and reasoning.
- **Toolkit**: A unified `Toolkit` instance (`[src/agentscope/agent/_agent.py:133-133]()`) that exposes native functions, skills, and MCP tools as the sole source.
- **Middlewares**: A pipeline of `MiddlewareBase` hooks (`[src/agentscope/agent/_agent.py:134-134]()`) intercepting reply execution, reasoning, permission checking, model calls, and context compression.
- **Permission Engine**: An internal `PermissionEngine` (`[src/agentscope/agent/_agent.py:202-204]()`) linked to `PermissionContext` to evaluate tool permissions.

### Configuration Objects
The agent's behavior is fine-tuned via specialized Pydantic configuration classes (`[src/agentscope/agent/_config.py:1-165]()`):
- `ModelConfig`: Retries, fallback models, and timeout settings (`[src/agentscope/agent/_agent.py:184-184]()`).
- `ContextConfig`: Token trigger ratios (`trigger_ratio`, `reserve_ratio`), tool result size limits, and summarization schemas (`[src/agentscope/agent/_config.py:51-140]()`).
- `ReActConfig`: Iteration limits (`max_iters`) for the reasoning-acting loop (`[src/agentscope/agent/_agent.py:186-186]()`).
- `InjectionConfig`: Controls runtime state injection parameters such as wall-clock time, timezones, and task reminders (`[src/agentscope/agent/_agent.py:187-187]()`).

Sources: `[src/agentscope/agent/_agent.py:125-204]()...`, `[src/agentscope/agent/_config.py:1-165]()`, `[src/agentscope/state/_state.py:175-180]()`

---

## 2. The Reply Interface: `reply` & `reply_stream`

The `Agent` provides two primary asynchronous entry points for handling user interactions and multi-turn workflows: `reply` and `reply_stream`.

### reply vs. reply_stream
- **`reply`**: A convenience wrapper that consumes the `reply_stream` asynchronous generator internally and returns the final `Msg` object (`[src/agentscope/message/_base.py:70-74]()`).
- **`reply_stream`**: The core asynchronous generator that yields `AgentEvent` objects (`[src/agentscope/event/_event.py:69-80]()`) representing text streaming deltas, thinking blocks, tool call lifecycles, and HITL prompts, terminating with the final `Msg`.

### Event-Driven Data Flow

Title: "Agent Reply Stream Event Architecture"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserQuery["UserMsg"]
        AgentOutput["AssistantMsg"]
    end

    subgraph "CodeEntitySpace"
        AgentReplyStream["Agent.reply_stream()"]
        ReasoningLoop["Agent._reasoning()"]
        EventBus["AgentEvent"]
        YieldMsg["Msg"]
    end

    UserQuery --> AgentReplyStream
    AgentReplyStream --> ReasoningLoop
    ReasoningLoop --> EventBus
    EventBus --> AgentReplyStream
    AgentReplyStream --> YieldMsg
    YieldMsg --> AgentOutput
```

Sources: `[src/agentscope/agent/_agent.py:125-204]()...`, `[src/agentscope/event/_event.py:69-80]()...`, `[src/agentscope/message/_base.py:70-74]()`

---

## 3. ReAct Loop Internals

The Reasoning-Acting (ReAct) loop coordinates model invocations, tool execution batches, permission checks, and state transitions.

### Execution Pipeline Diagram

Title: "ReAct Loop Internal Logic"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserMsg["UserMsg"]
        ModelThought["ThinkingBlock"]
    end

    subgraph "CodeEntitySpace"
        AgentReply["Agent.reply_stream()"]
        ReplyImpl["Agent._reply_impl()"]
        NextAction["Agent._next_action()"]
        Reasoning["Agent._reasoning()"]
        BatchTools["Agent._batch_tool_calls()"]
        ActingImpl["Agent._acting_impl()"]
        ToolkitCall["Toolkit.call_tool()"]
    end

    UserMsg --> AgentReply
    AgentReply --> ReplyImpl
    ReplyImpl --> NextAction
    NextAction --> Reasoning
    Reasoning --> BatchTools
    BatchTools --> ActingImpl
    ActingImpl --> ToolkitCall
    ToolkitCall --> NextAction
    NextAction --> ReplyImpl
```

### Key Loop Functions
- **`_next_action`**: Evaluates whether the model produced a final response or requested tool calls, determining if the ReAct loop should continue or terminate.
- **`_reasoning`**: Wraps the LLM invocation, formatting prompts via the middleware pipeline and emitting `ModelCallStartEvent` and `ModelCallEndEvent` (`[src/agentscope/event/_event.py:127-157]()`).
- **`_batch_tool_calls`**: Orchestrates tool execution, separating tools into sequential batches (`is_concurrency_safe == False`) and concurrent batches (`is_concurrency_safe == True`) (`[tests/agent_basic_test.py:33-106]()`).

Sources: `[src/agentscope/agent/_agent.py:125-204]()...`, `[tests/agent_basic_test.py:33-106]()`, `[src/agentscope/event/_event.py:127-157]()`

---

## 4. Structured Output Enforcement

AgentScope supports enforcing structured output via Pydantic models. When a structured schema is provided in `reply(..., structured_schema=...)`, the agent registers an internal tool called `_GenerateStructuredOutput` (`[src/agentscope/agent/_structured_output_tool.py:1-100]()`).

### Mechanism
1. The target Pydantic model class or JSON schema dictionary is stored in the active reply context (`[src/agentscope/state/_state.py:182-203]()`).
2. The agent automatically injects `_GenerateStructuredOutput` into the model's available tool definitions (`[src/agentscope/agent/_structured_output_tool.py:1-100]()`).
3. When the model invokes `_GenerateStructuredOutput`, the tool validates the generated payload against the Pydantic schema (`[src/agentscope/agent/_structured_output_tool.py:35-85]()`).
4. If validation fails, the structured error is fed back into the context, allowing the model to self-correct in subsequent iterations.

Sources: `[src/agentscope/agent/_agent.py:113-113]()...`, `[src/agentscope/state/_state.py:182-203]()`

---

## 5. Human-in-the-Loop (HITL) & Interruption Handling

AgentScope handles asynchronous interruptions and permission-based pauses via `PermissionEngine` (`[src/agentscope/agent/_agent.py:202-204]()`).

### Permission and HITL Flow

Title: "HITL and Tool Execution Flow"
```mermaid
graph LR
    subgraph "CodeEntitySpace"
        Batch["Agent._batch_tool_calls"]
        Engine["PermissionEngine.check_permission"]
        Decision["PermissionDecision"]
        ConfirmEvent["RequireUserConfirmEvent"]
        ExecEvent["RequireExternalExecutionEvent"]
    end

    Batch --> Engine
    Engine --> Decision
    Decision --> ConfirmEvent
    Decision --> ExecEvent
    ConfirmEvent --> Batch
```

### Interruption Handling
- **Cancellation**: If an `asyncio.Task` is cancelled during execution, the agent catches `asyncio.CancelledError`, emits a `UserInterruptEvent` (`[src/agentscope/event/_event.py:62-64]()`), and marks active tools as interrupted.
- **Parked Replies**: When a tool decision yields `PermissionBehavior.ASK`, the agent emits a `RequireUserConfirmEvent` (`[src/agentscope/event/_event.py:59-59]()`) and pauses. Resumption occurs when a `UserConfirmResultEvent` (`[src/agentscope/event/_event.py:62-62]()`) is provided back into the stream.

Sources: `[src/agentscope/agent/_agent.py:202-204]()...`, `[src/agentscope/event/_event.py:59-64]()`, `[tests/agent_interrupt_test.py:1-107]()`

---

## 6. Runtime State Injection & Context Compression

To maintain conversational coherence and anchor temporal context, the agent automatically injects runtime state and manages token limits.

### Runtime State Injection
Through `_inject_runtime_state`, the agent periodically appends `HintBlock` messages (`[src/agentscope/message/_base.py:12-12]()`) containing:
- **`current_time`**: Localized wall-clock time derived from `InjectionConfig.timezone` (`[src/agentscope/agent/_agent.py:187-187]()`).
- **`tasks`**: Active tasks from `AgentState.tasks_context` (`[src/agentscope/state/_state.py:175-180]()`).
- **`context_usage`**: Token consumption metrics relative to the model's maximum context window.

### Context Compression Pipeline
When token usage exceeds `ContextConfig.trigger_ratio` (`[src/agentscope/agent/_config.py:57-60]()`):
1. The agent triggers an internal compression pass using `SummarySchema` (`[src/agentscope/agent/_config.py:9-49]()`).
2. It generates a structured continuation summary via the model (`[src/agentscope/agent/_config.py:82-114]()`).
3. Old conversation history is offloaded via the configured `Offloader` (`[src/agentscope/agent/_agent.py:205-207]()`).
4. `AgentState.summary` is updated with the new compressed memory block, ensuring infinite conversation continuity without context overflow.

Sources: `[src/agentscope/agent/_agent.py:187-207]()`, `[src/agentscope/agent/_config.py:9-165]()`, `[src/agentscope/message/_base.py:9-14]()`, `[src/agentscope/state/_state.py:175-180]()`

---

# Page: Middleware System

# Middleware System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [src/agentscope/app/middleware/_protocol/_agui.py](src/agentscope/app/middleware/_protocol/_agui.py)
- [src/agentscope/app/middleware/_protocol/_base.py](src/agentscope/app/middleware/_protocol/_base.py)
- [src/agentscope/middleware/_base.py](src/agentscope/middleware/_base.py)
- [src/agentscope/middleware/_budget.py](src/agentscope/middleware/_budget.py)
- [src/agentscope/middleware/_rag.py](src/agentscope/middleware/_rag.py)
- [src/agentscope/middleware/_tracing/__init__.py](src/agentscope/middleware/_tracing/__init__.py)
- [src/agentscope/middleware/_tracing/_attributes.py](src/agentscope/middleware/_tracing/_attributes.py)
- [src/agentscope/middleware/_tracing/_converter.py](src/agentscope/middleware/_tracing/_converter.py)
- [src/agentscope/middleware/_tracing/_extractor.py](src/agentscope/middleware/_tracing/_extractor.py)
- [src/agentscope/middleware/_tracing/_setup.py](src/agentscope/middleware/_tracing/_setup.py)
- [src/agentscope/middleware/_tracing/_trace.py](src/agentscope/middleware/_tracing/_trace.py)
- [src/agentscope/middleware/_tracing/_utils.py](src/agentscope/middleware/_tracing/_utils.py)
- [src/agentscope/tool/_builtin/_glob.py](src/agentscope/tool/_builtin/_glob.py)
- [src/agentscope/tool/_builtin/_grep.py](src/agentscope/tool/_builtin/_grep.py)
- [src/agentscope/tool/_builtin/_scripts/_glob_helper.py](src/agentscope/tool/_builtin/_scripts/_glob_helper.py)
- [tests/agui_protocol_test.py](tests/agui_protocol_test.py)
- [tests/builtin_glob_test.py](tests/builtin_glob_test.py)
- [tests/builtin_grep_test.py](tests/builtin_grep_test.py)
- [tests/middleware_budget_test.py](tests/middleware_budget_test.py)
- [tests/middleware_rag_test.py](tests/middleware_rag_test.py)
- [tests/middleware_test.py](tests/middleware_test.py)
- [tests/tracing_test.py](tests/tracing_test.py)

</details>



## Purpose and Scope

The AgentScope Middleware System provides a modular interception and transformation pipeline that allows developers to customize agent behavior across the execution lifecycle without modifying core agent source code. This page covers the architectural design of middlewares, including the Onion and Transformer patterns, `MiddlewareBase` hook definitions [`src/agentscope/middleware/_base.py:16-53](), runtime interception mechanisms, and built-in middleware implementations such as `TracingMiddleware`, `TTSMiddleware`, `ReplyBudgetControlMiddleware`, `ModelRouterMiddleware`, `RAGMiddleware`, and long-term memory.

Sources: [`src/agentscope/middleware/_base.py:1-53](), [`tests/middleware_test.py:1-30`]()

---

## Architecture and Patterns

AgentScope utilizes two primary design patterns for its middleware pipeline:

1. **Onion Pattern**: Applied to execution lifecycle hooks (`on_reply`, `on_reasoning`, `on_acting`, `on_model_call`, `on_check_permission`, `on_compress_context`). Middlewares wrap around inner handlers, executing pre-processing logic, delegating to `next_handler()`, and executing post-processing or stream-consumption logic on the way back out [`src/agentscope/middleware/_base.py:16-26]().
2. **Transformer Pattern**: Applied sequentially for state transformations such as `on_system_prompt`, where input data is sequentially transformed by each active middleware [`src/agentscope/middleware/_base.py:27-29]().

### Hook Points and Data Flows

Middlewares subclass `MiddlewareBase` and override specific hook methods. The runtime checks which hooks are implemented via `is_implemented()` to minimize overhead [`src/agentscope/middleware/_base.py:30-32](), [`src/agentscope/middleware/_base.py:55-66`]().

| Hook Name | Pattern | Purpose | Data Flow / Signature |
| :--- | :--- | :--- | :--- |
| `on_reply` | Onion | Intercepts the entire reply process. | `AsyncGenerator[AgentEvent \| Msg]` [`src/agentscope/middleware/_base.py:68-95`]() |
| `on_reasoning` | Onion | Wraps the reasoning and model inference phase. | `AsyncGenerator` [`src/agentscope/middleware/_base.py:101-122`]() |
| `on_acting` | Onion | Wraps individual tool executions (`toolkit.call_tool`). | `AsyncGenerator[ToolChunk \| ToolResponse]` [`src/agentscope/middleware/_base.py:124-164`]() |
| `on_model_call` | Onion | Intercepts raw model API invocation calls. | `AsyncGenerator[ChatResponse]` [`src/agentscope/middleware/_base.py:200-221`]() |
| `on_check_permission` | Onion | Intercepts tool permission decisions. | `Awaitable[PermissionDecision]` [`src/agentscope/middleware/_base.py:170-179`]() |
| `on_compress_context` | Onion | Intercepts context compression logic. | `AsyncGenerator` [`src/agentscope/middleware/_base.py:223-244`]() |
| `on_system_prompt` | Transformer | Modifies the system prompt string. | `str -> str` [`src/agentscope/middleware/_base.py:246-259`]() |

**Title: Natural Language Space to Code Entity Space: Lifecycle Hooks**
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NL_A["Agent Reply Lifecycle"]
        NL_B["Reasoning Phase"]
        NL_C["Tool Execution"]
        NL_D["Model API Call"]
        NL_E["Tool Permission Check"]
        NL_F["Context Compression"]
        NL_G["System Prompt Transformation"]
    end

    subgraph CodeEntitySpace
        CE_A["MiddlewareBase.on_reply"]
        CE_B["MiddlewareBase.on_reasoning"]
        CE_C["MiddlewareBase.on_acting"]
        CE_D["MiddlewareBase.on_model_call"]
        CE_E["MiddlewareBase.on_check_permission"]
        CE_F["MiddlewareBase.on_compress_context"]
        CE_G["MiddlewareBase.on_system_prompt"]
    end

    NL_A --> CE_A
    NL_B --> CE_B
    NL_C --> CE_C
    NL_D --> CE_D
    NL_E --> CE_E
    NL_F --> CE_F
    NL_G --> CE_G
```
Sources: [`src/agentscope/middleware/_base.py:13-29](), [`src/agentscope/middleware/_base.py:68-304`]()

---

## Implementation Details & Execution Flow

Middlewares are registered during `Agent` instantiation and sorted into internal invocation chains based on implemented hooks. For generator-based hooks, middleware must iterate over `next_handler()` and yield events to maintain streaming continuity [`tests/middleware_test.py:40-71`]().

**Title: Natural Language Space to Code Entity Space: Onion Pipeline**
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NL_ENTRY["Agent Reply Execution"]
        NL_WRAPPER["Middleware Interception Chain"]
        NL_CORE["Core Agent Reasoning/Acting"]
    end

    subgraph CodeEntitySpace
        CE_REPLY["Agent.reply"]
        CE_MW_ON_REPLY["MiddlewareBase.on_reply"]
        CE_NEXT_HANDLER["next_handler"]
        CE_IMPL["Agent._reply_impl"]
    end

    NL_ENTRY --> CE_REPLY
    CE_REPLY --> CE_MW_ON_REPLY
    CE_MW_ON_REPLY --> CE_NEXT_HANDLER
    CE_NEXT_HANDLER --> CE_IMPL
    CE_IMPL --> CE_NEXT_HANDLER
    CE_NEXT_HANDLER --> CE_MW_ON_REPLY
    CE_MW_ON_REPLY --> CE_REPLY
```
Sources: [`src/agentscope/middleware/_base.py:13-53](), [`tests/middleware_test.py:40-123`]()

---

## Built-in Middlewares

AgentScope includes several built-in middlewares located in `agentscope.middleware`:

### 1. Tracing Middleware (`TracingMiddleware`)
`TracingMiddleware` integrates OpenTelemetry spans into the agent execution lifecycle. It hooks into `on_reply`, tracking conversation IDs (`gen_ai.conversation.id`), model parameters, and tool call spans [`tests/tracing_test.py:34-53](), [`src/agentscope/middleware/_tracing/_attributes.py:1-202`](). The `_get_provider_name` function extracts the LLM provider name, handling special cases like OpenAI-compatible endpoints with custom base URLs [`src/agentscope/middleware/_tracing/_extractor.py:69-105`]().

Sources: [`tests/tracing_test.py:34-53](), [`src/agentscope/middleware/_tracing/_extractor.py:51-105](), [`src/agentscope/middleware/_tracing/_attributes.py:1-202`]()

### 2. Budget Middleware (`ReplyBudgetControlMiddleware`)
Monitors and restricts token or reasoning iteration budgets during agent execution. It computes weighted cost across input and output tokens via:
```python
cost = input_token_weight * input_tokens + output_token_weight * output_tokens
```
Budget state is stored in `agent.state.middle_context` keyed by the middleware key, persisting across human-in-the-loop (HITL) interruptions and resumptions. When exceeded, it injects a `HintBlock` and overrides `tool_choice` to `"none"` [`src/agentscope/middleware/_budget.py:21-86`]().

Sources: [`src/agentscope/middleware/_budget.py:21-171](), [`tests/middleware_budget_test.py:37-145`]()

### 3. TTS Middleware (`TTSMiddleware`)
Converts reasoning text into audio streams by intercepting text delta events. In realtime mode, text deltas are pushed directly to the TTS model; otherwise, accumulated text is synthesized on block end.

Sources: [`tests/middleware_test.py:1-30`]()

### 4. Model Router Middleware (`ModelRouterMiddleware`)
Dynamically routes each reply to a chat model chosen by a classifier or routing LLM based on user input. The routing decision is made once per reply upon receiving `ReplyStartEvent` and preserved across message resumptions using `agent.state.middle_context`.

Sources: [`src/agentscope/middleware/_base.py:1-53`]()

### 5. Long-Term Memory Middlewares
Provides persistent memory integrations such as `ReMeMiddleware`, `Mem0Middleware`, and `AgenticMemoryMiddleware`.

Sources: [`src/agentscope/middleware/_base.py:1-53`]()

### 6. RAG Middleware (`RAGMiddleware`)
Connects agents to a `KnowledgeBase`, executing document retrieval prior to model inference within `on_reply` or `on_reasoning`. Operates in either `"agentic"` mode or `"static"` mode [`src/agentscope/middleware/_rag.py:10-30`]().

Sources: [`src/agentscope/middleware/_rag.py:1-65](), [`tests/middleware_rag_test.py:19-39`]()

---

## Usage Example

```python
from agentscope.agent import Agent
from agentscope.middleware import TracingMiddleware, ReplyBudgetControlMiddleware

tracing = TracingMiddleware()
budget = ReplyBudgetControlMiddleware(token_budget=10000)

agent = Agent(
    name="Assistant",
    model=my_model,
    system_prompt="You are a helpful assistant.",
    middlewares=[tracing, budget],
)
```

Sources: [`src/agentscope/middleware/_base.py:33-53](), [`tests/middleware_test.py:84-95`]()

---

# Page: Messages & Events

# Messages & Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agentscope/agent/_agent.py](src/agentscope/agent/_agent.py)
- [src/agentscope/event/_event.py](src/agentscope/event/_event.py)
- [src/agentscope/formatter/_openai_response_formatter.py](src/agentscope/formatter/_openai_response_formatter.py)
- [src/agentscope/message/_base.py](src/agentscope/message/_base.py)
- [src/agentscope/message/_block.py](src/agentscope/message/_block.py)
- [tests/agent_basic_test.py](tests/agent_basic_test.py)
- [tests/agent_interrupt_test.py](tests/agent_interrupt_test.py)
- [tests/compress_context_test.py](tests/compress_context_test.py)
- [tests/event_test.py](tests/event_test.py)
- [tests/event_to_message_test.py](tests/event_to_message_test.py)
- [tests/formatter_openai_response_test.py](tests/formatter_openai_response_test.py)
- [tests/hitl_external_execution_test.py](tests/hitl_external_execution_test.py)
- [tests/hitl_user_confirmation_test.py](tests/hitl_user_confirmation_test.py)
- [tests/message_test.py](tests/message_test.py)

</details>



## Purpose & Scope
This page details the message and event subsystem in AgentScope, covering structured data representation via the `Msg` class and its `ContentBlock` variants, the granular `AgentEvent` hierarchy, and how these events accumulate into messages and stream to frontends via Server-Sent Events (SSE).

Sources: [src/agentscope/message/_base.py:70-118](), [src/agentscope/event/_event.py:25-67]()

---

## Message Structure

The `Msg` class serves as the fundamental unit of information storage and transmission between agents [src/agentscope/message/_base.py:70-73](). It inherits from Pydantic's `BaseModel` and encapsulates both conversational content and execution metadata.

### The `Msg` Class Fields
A `Msg` contains several core groups of fields:
- **Context fields**: `name` (sender name) [src/agentscope/message/_base.py:78-79](), `content` (list of content blocks) [src/agentscope/message/_base.py:80-81](), `role` (`"user"`, `"assistant"`, or `"system"`) [src/agentscope/message/_base.py:82-83](), and `id` (generated via `_generate_id`) [src/agentscope/message/_base.py:84-85]().
- **Metadata & usage**: `metadata` (dict) [src/agentscope/message/_base.py:92-93](), `created_at` (timestamp) [src/agentscope/message/_base.py:94-95](), and `usage` (`Usage` tracking `input_tokens`, `output_tokens`, `cache_input_tokens`, and `cache_creation_input_tokens`) [src/agentscope/message/_base.py:57-68,96-97]().
- **Workflow control**: `finished_at` [src/agentscope/message/_base.py:104-105](), `finished_reason` (`ReplyFinishedReason`) [src/agentscope/message/_base.py:106-108](), `structured_output` (dict populated when requested) [src/agentscope/message/_base.py:109-114](), and `error` (`ErrorInfo`) [src/agentscope/message/_base.py:115-117]().

Sources: [src/agentscope/message/_base.py:57-118]()

### Content Block Types
Content is stored as a list of `ContentBlock` objects [src/agentscope/message/_base.py:80-81](), supporting rich multimodal and structured interaction:

| Block Type | Class | Description |
| :--- | :--- | :--- |
| **Text** | `TextBlock` | Standard plain text content [src/agentscope/message/_block.py:10-10]() |
| **Thinking** | `ThinkingBlock` | Internal reasoning chain, supporting extra provider fields (e.g., Anthropic `signature`, `redacted_thinking_data`) via `extra="allow"` [src/agentscope/message/_block.py:11-11]() |
| **Data** | `DataBlock` | Binary content (images, audio, video) backed by `Base64Source` or `URLSource` [src/agentscope/message/_block.py:13-15]() |
| **Hint** | `HintBlock` | Out-of-band instructions or system injections (e.g., RAG context) [src/agentscope/message/_block.py:12-12]() |
| **Tool Call** | `ToolCallBlock` | Tool invocation request with raw JSON `input` string and `ToolCallState` (`pending`, `asking`, `allowed`, `submitted`, `finished`) [src/agentscope/message/_block.py:16-17]() |
| **Tool Result** | `ToolResultBlock` | Execution outcome containing output data/text and `ToolResultState` [src/agentscope/message/_block.py:18-19]() |

Sources: [src/agentscope/message/_base.py:9-22](), [src/agentscope/message/_block.py:10-19]()

### Role-Based Validation
The `Msg` class validates its content blocks against the sender's `role` using a model validator (`validate_role_content`) [src/agentscope/message/_base.py:119-129]():
- `user` messages are restricted to `text` and `data` blocks [src/agentscope/message/_base.py:32-38,122-124]().
- `system` messages are restricted exclusively to `text` blocks [src/agentscope/message/_base.py:41-47,125-126]().
- `assistant` messages permit any block type (including `thinking`, `tool_call`, etc.) [src/agentscope/message/_base.py:127-128]().

Sources: [src/agentscope/message/_base.py:32-49,119-129]()

---

## Agent Events

Events are transient Pydantic models emitted asynchronously during agent execution (such as `reply_stream`) to communicate progress, token usage, block updates, and human-in-the-loop (HITL) requirements.

### Event Hierarchy & Enum
All events inherit from `EventBase`, which standardizes `id`, `created_at`, and `metadata` [src/agentscope/event/_event.py:69-80](). The `EventType` enumeration defines all discrete event signals [src/agentscope/event/_event.py:25-67](), categorized into:
- **Lifecycle**: `REPLY_START`, `REPLY_END`, `MODEL_CALL_START`, `MODEL_CALL_END` [src/agentscope/event/_event.py:28-32,82-157]()
- **Content Streaming Deltas**: `TEXT_BLOCK_START`, `TEXT_BLOCK_DELTA`, `TEXT_BLOCK_END`, `THINKING_BLOCK_START`, `THINKING_BLOCK_DELTA`, `THINKING_BLOCK_END`, `DATA_BLOCK_START`, `DATA_BLOCK_DELTA`, `DATA_BLOCK_END` [src/agentscope/event/_event.py:34-45]()
- **Tool Execution & Deltas**: `TOOL_CALL_START`, `TOOL_CALL_DELTA`, `TOOL_CALL_END`, `TOOL_RESULT_START`, `TOOL_RESULT_TEXT_DELTA`, `TOOL_RESULT_DATA_DELTA`, `TOOL_RESULT_END` [src/agentscope/event/_event.py:48-55]()
- **HITL & Interruption**: `REQUIRE_USER_CONFIRM`, `USER_CONFIRM_RESULT`, `REQUIRE_EXTERNAL_EXECUTION`, `EXTERNAL_EXECUTION_RESULT`, `USER_INTERRUPT`, `EXCEED_MAX_ITERS` [src/agentscope/event/_event.py:57-65]()

Sources: [src/agentscope/event/_event.py:25-80]()

### Diagram: Model Response Parsing (Natural Language Space to Code Entity Space)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        LLMStream["RawLLMTokenStream"]
    end

    subgraph "CodeEntitySpace"
        ChatResp["ChatResponse"]
        TB["TextBlock"]
        THB["ThinkingBlock"]
        TCB["ToolCallBlock"]
        EvtBase["EventBase"]
        TBD["TextBlockDeltaEvent"]
        THBD["ThinkingBlockDeltaEvent"]
        TCBD["ToolCallDeltaEvent"]
    end

    LLMStream -->|"ParsedInto"| ChatResp
    ChatResp -->|"AppendsContent"| TB
    ChatResp -->|"AppendsContent"| THB
    ChatResp -->|"AppendsContent"| TCB
    TB -->|"EmitsStreamEvent"| TBD
    THB -->|"EmitsStreamEvent"| THBD
    TCB -->|"EmitsStreamEvent"| TCBD

    style LLMStream stroke-dasharray: 5 5
```
Sources: [src/agentscope/event/_event.py:25-214](), [tests/event_to_message_test.py:2-62]()

---

## Streaming Architecture & SSE

AgentScope streams agent activity to frontends via Server-Sent Events (SSE). 

### Event-to-Message Accumulation
Clients and backend session handlers reconstruct `Msg` objects from event streams by invoking `append_event(...)` on `Msg` instances [tests/event_to_message_test.py:2-6](). As deltas arrive (`TextBlockDeltaEvent`, `ToolCallDeltaEvent`, etc.), they are appended to the corresponding active block within the message structure, ensuring state consistency between the executing agent and the UI renderer.

Sources: [src/agentscope/event/_event.py:25-214](), [tests/event_to_message_test.py:2-245]()

### Diagram: SSE Event Accumulation (Natural Language Space to Code Entity Space)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SSEStream["ServerSentEventStream"]
    end

    subgraph "CodeEntitySpace"
        AgentEvt["AgentEvent"]
        MsgObj["Msg"]
        AppendEvent["Msg.append_event()"]
        FinalMsg["AssistantMsg"]
    end

    SSEStream -->|"DeserializedTo"| AgentEvt
    AgentEvt -->|"PassedTo"| AppendEvent
    AppendEvent -->|"Mutates"| MsgObj
    MsgObj -->|"FinalizesInto"| FinalMsg

    style SSEStream stroke-dasharray: 5 5
```
Sources: [src/agentscope/event/_event.py:25-214](), [tests/event_to_message_test.py:2-245]()

---

# Page: Permission Engine & HITL

# Permission Engine & HITL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agentscope/permission/_decision.py](src/agentscope/permission/_decision.py)
- [src/agentscope/permission/_engine.py](src/agentscope/permission/_engine.py)
- [src/agentscope/permission/_types.py](src/agentscope/permission/_types.py)
- [src/agentscope/tool/_base.py](src/agentscope/tool/_base.py)
- [src/agentscope/tool/_builtin/_bash.py](src/agentscope/tool/_builtin/_bash.py)
- [src/agentscope/tool/_builtin/_bash_parser.py](src/agentscope/tool/_builtin/_bash_parser.py)
- [tests/builtin_bash_test.py](tests/builtin_bash_test.py)
- [tests/permission_bash_parser_test.py](tests/permission_bash_parser_test.py)
- [tests/permission_engine_test.py](tests/permission_engine_test.py)
- [tests/permission_mode_test.py](tests/permission_mode_test.py)

</details>



## Purpose & Scope
This page covers AgentScope's fine-grained permission and security infrastructure. It details `PermissionEngine`, rule evaluation via `PermissionRule`, operational policies defined in `PermissionMode`, Human-In-The-Loop (HITL) execution flows using confirmation events, and static code analysis of shell commands via `BashCommandParser`.

Sources: [src/agentscope/permission/_engine.py:17-48](), [src/agentscope/permission/_types.py:18-86](), [src/agentscope/tool/_builtin/_bash_parser.py:144-150]()

---

## Permission Architecture

The permission system intercepts tool execution requests and evaluates them against active security constraints. It centers around `PermissionEngine`, which consults a `PermissionContext` containing active rules and the current `PermissionMode`.

### Core Components

| Class | Responsibility | Code Reference |
| :--- | :--- | :--- |
| `PermissionEngine` | Evaluates tool inputs against rules, delegating matching strategies per mode and tool type. | [src/agentscope/permission/_engine.py:17-31]() |
| `PermissionRule` | Defines a specific permission policy (`allow`, `deny`, or `ask`) targeting a tool and resource pattern. | [src/agentscope/permission/_types.py:88-102]() |
| `PermissionContext` | Holds the active `PermissionMode` and rule collections (`allow_rules`, `deny_rules`, `ask_rules`). | [src/agentscope/permission/_types.py:18-86]() |
| `PermissionDecision` | Encapsulates the outcome (`PermissionBehavior`), rationale, updated input, and suggested rules. | [src/agentscope/permission/_decision.py:10-68]() |

Sources: [src/agentscope/permission/_engine.py:17-48](), [src/agentscope/permission/_decision.py:10-68](), [src/agentscope/permission/_types.py:18-102]()

### Permission Check Flow

Diagram: Permission Check Flow (Natural Language to Code Entity Space)
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserRequest["User Request"] --> AgentReasoning["Agent Reasoning"]
        AgentReasoning --> ActionIntent["Action Intent"]
    end

    subgraph "CodeEntitySpace"
        ActionIntent --> AgentActing["Agent._acting_impl"]
        AgentActing --> CheckLoop["Agent._check_permission_loop"]
        CheckLoop --> EngineCheck["PermissionEngine.check_permission"]
        
        EngineCheck --> ToolCheck["ToolBase.check_permissions"]
        ToolCheck --> Decision["PermissionDecision"]
        
        Decision -- "PASSTHROUGH" --> EvaluateRules["PermissionEngine._check_default"]
        Decision -- "ASK" --> HITLFlow["RequireUserConfirmEvent"]
        Decision -- "ALLOW" --> ExecuteTool["ToolBase.call"]
        
        EvaluateRules --> RuleMatch["PermissionRule Matching"]
    end
```
Sources: [src/agentscope/permission/_engine.py:77-116](), [src/agentscope/permission/_decision.py:10-68]()

---

## Permission Modes

The `PermissionMode` enum defines baseline operational policies for the engine:

*   **`DEFAULT`**: Most secure. Every operation requires explicit permission unless an allow rule matches or the tool's `check_permissions` explicitly returns `ALLOW` (e.g., `Bash` auto-allows recognized read-only commands).
*   **`ACCEPT_EDITS`**: Automatically allows file writes, reads, and filesystem commands (`mkdir`, `rm`, `cp`, etc.) *only when all target paths resolve inside a working directory*.
*   **`EXPLORE`**: Read-only mode. Auto-allows read-only tools (`Read`, `Grep`, `Glob`) and read-only shell commands while denying any modifications.
*   **`BYPASS`**: Skips safety checks and relies solely on user-configured deny/ask rules. Safety ASKs from tools are intentionally ignored (useful for trusted container/VM environments).
*   **`DONT_ASK`**: Unattended mode. Converts every `ASK` decision (including safety ASKs and ASK-rule hits) to `DENY` to ensure safe headless execution.

Sources: [src/agentscope/permission/_types.py:18-86](), [src/agentscope/permission/_decision.py:33-68](), [src/agentscope/tool/_builtin/_bash.py:137-164]()

---

## Human-In-The-Loop (HITL) Flow

When a permission check yields `PermissionBehavior.ASK`, the agent suspends execution, emits a confirmation event, and awaits user input via the event bus or session message loop.

### HITL Event Sequence

Diagram: HITL Event Sequence
```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant Bus as "EventBus"
    participant UI as "User/Frontend"

    Agent->>Agent: "Detect ASK behavior"
    Agent->>Bus: "Emit RequireUserConfirmEvent"
    Note over Agent: "Coroutine suspended"
    UI->>Bus: "Send UserConfirmResultEvent"
    Bus->>Agent: "Resume reply loop"
    Agent->>Agent: "Update PermissionRules"
    Agent->>Agent: "Re-evaluate Permission"
    Agent->>Agent: "Proceed to Execute Tool"
```
Sources: [src/agentscope/permission/_engine.py:117-166]()

---

## Fine-Grained Shell Permissions & Bash Parser

For shell-based tools like `Bash`, AgentScope uses `BashCommandParser` backed by `tree-sitter-bash` to perform static syntax analysis on commands prior to execution [src/agentscope/tool/_builtin/_bash_parser.py:144-150]().

### Parser Capabilities
*   **Compound Splitting**: Decomposes chained commands (`&&`, `||`, `;`, `|`) into discrete subcommands [src/agentscope/tool/_builtin/_bash_parser.py:6-10]().
*   **Read-Only Detection**: Evaluates whether a command and all its subcommands are strictly read-only (e.g., `ls`, `git status`, `docker ps`), allowing safe queries to bypass interactive prompts [src/agentscope/tool/_builtin/_bash_parser.py:151-189]().
*   **Dangerous Path Inspection**: Identifies sensitive files and directories (such as `~/.bashrc` or `/etc/shadow`) defined in constants [src/agentscope/tool/_builtin/_bash.py:137-160]().

### Bash Command Parsing Example

Diagram: Bash Command Parsing Example (Natural Language to Code Entity Space)
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ShellCommand["Shell Command Prompt"] --> BashToolCall["Bash Tool Invocation"]
    end

    subgraph "CodeEntitySpace"
        BashToolCall --> BashCheck["Bash.check_permissions"]
        BashCheck --> Parser["BashCommandParser.is_read_only_command"]
        Parser --> TreeSitter["Parser(Language(tsbash.language()))"]
        TreeSitter --> Subcommands["BashCommandParser.split_compound_command"]
        Subcommands --> ReadOnlyCheck["BashCommandParser._is_single_command_read_only"]
        ReadOnlyCheck --> RuleMatch["PermissionEngine._check_rules"]
    end
```
Sources: [src/agentscope/tool/_builtin/_bash_parser.py:144-194](), [tests/permission_bash_parser_test.py:81-95]()

---

## Backend Abstraction

Built-in tools interact with the environment through `BackendBase`, an abstraction layer separating environment primitives (`exec_shell`, `read_file`, `write_file`) from tool logic. This allows identical permission and tool execution workflows across local, Docker, and E2B workspaces.

Sources: [src/agentscope/tool/_builtin/_backend.py:1-46]()

---

# Page: Pipelines, Console & A2A

# Pipelines, Console & A2A

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/a2a/README.md](examples/a2a/README.md)
- [examples/a2a/client.py](examples/a2a/client.py)
- [examples/a2a/server.py](examples/a2a/server.py)
- [examples/console/README.md](examples/console/README.md)
- [examples/console/main.py](examples/console/main.py)
- [examples/pipeline/goal/README.md](examples/pipeline/goal/README.md)
- [examples/pipeline/goal/goal_pipeline.py](examples/pipeline/goal/goal_pipeline.py)
- [src/agentscope/agent/__init__.py](src/agentscope/agent/__init__.py)
- [src/agentscope/agent/_a2a_agent.py](src/agentscope/agent/_a2a_agent.py)
- [src/agentscope/console/__init__.py](src/agentscope/console/__init__.py)
- [src/agentscope/console/_console.py](src/agentscope/console/_console.py)
- [src/agentscope/console/_renderer.py](src/agentscope/console/_renderer.py)
- [src/agentscope/pipeline/__init__.py](src/agentscope/pipeline/__init__.py)
- [src/agentscope/pipeline/_base.py](src/agentscope/pipeline/_base.py)
- [src/agentscope/pipeline/_goal_pipeline.py](src/agentscope/pipeline/_goal_pipeline.py)
- [src/agentscope/pipeline/_team_pipeline.py](src/agentscope/pipeline/_team_pipeline.py)
- [src/agentscope/state/__init__.py](src/agentscope/state/__init__.py)
- [src/agentscope/state/_a2a_state.py](src/agentscope/state/_a2a_state.py)
- [tests/a2a_agent_e2e_test.py](tests/a2a_agent_e2e_test.py)
- [tests/a2a_agent_test.py](tests/a2a_agent_test.py)
- [tests/console_renderer_test.py](tests/console_renderer_test.py)
- [tests/console_test.py](tests/console_test.py)
- [tests/pipeline_goal_test.py](tests/pipeline_goal_test.py)
- [tests/pipeline_team_cleanup_test.py](tests/pipeline_team_cleanup_test.py)
- [tests/pipeline_team_test.py](tests/pipeline_team_test.py)

</details>



## Purpose and Scope
This page covers higher-level SDK entrypoints and integration mechanisms in AgentScope v2 that extend beyond a single standalone agent. Specifically, it details:
1. **Pipelines**: The `PipelineProtocol` interface (`[src/agentscope/pipeline/_base.py:1-15]()`), `GoalPipeline` executor-verifier loop (`[src/agentscope/pipeline/_goal_pipeline.py:55-100]()`), and `TeamPipeline` for orchestrating multi-agent leader-worker tasks behind a unified event stream (`[src/agentscope/pipeline/_team_pipeline.py:111-186]()`).
2. **Interactive Terminal Console**: The terminal debugging interface (`launch_console`), event rendering (`ConsoleRenderer`), verbosity levels, and console-based Human-in-the-Loop (HITL) confirmation prompts (`[src/agentscope/console/_console.py:18-166]()`, `[src/agentscope/console/_renderer.py:78-145]()`).
3. **A2A Protocol**: The Agent-to-Agent (A2A) client integration via `A2AAgent` (`[src/agentscope/agent/_a2a_agent.py:189-207]()`) and `A2AAgentState` (`[src/agentscope/state/_a2a_state.py:10-23]()-ish`), mapping remote A2A protocol streams and task states into AgentScope's event and message models.

---

## 1. Pipelines (`PipelineProtocol`, `GoalPipeline` & `TeamPipeline`)

AgentScope pipelines allow complex multi-agent workflows or structured processing loops to expose the exact same consumer interface as a single `Agent`. 

### `PipelineProtocol`
Defined in `[src/agentscope/pipeline/_base.py:1-15]()`, `PipelineProtocol` establishes the structural contract that any pipeline must satisfy. It exposes methods equivalent to an agent's execution entrypoints, enabling pipelines to be nested or passed directly into interfaces like `launch_console`.
Sources: `[src/agentscope/pipeline/_base.py:1-15]()`

### `GoalPipeline`
The `GoalPipeline` (`[src/agentscope/pipeline/_goal_pipeline.py:55-100]()`) implements an executor-verifier loop pattern. In this pattern:
- An **Executor Agent** attempts to solve a specified high-level goal or task using its provisioned tools and middleware, generating an achievement report structured via `_ExecutionReport` (`[src/agentscope/pipeline/_goal_pipeline.py:22-31]()`).
- A **Verifier Agent** evaluates the resulting artifacts or terminal output against completion criteria, returning a structured verdict via `_VerificationResult` (`[src/agentscope/pipeline/_goal_pipeline.py:34-52]()`).
- The loop continues or terminates based on verification feedback, maintaining iteration budgets (`self._iters`) across HITL resumptions and streaming intermediate progress through standard AgentScope events.
Sources: `[src/agentscope/pipeline/_goal_pipeline.py:22-100]()`

### `TeamPipeline`
The `TeamPipeline` (`[src/agentscope/pipeline/_team_pipeline.py:111-186]()`) orchestrates a leader agent and multiple member agents.
- A **Leader Agent** (`self.leader`) assigns tasks to team members using a special `_TeamAssign` tool (`[src/agentscope/pipeline/_team_pipeline.py:52-101]()`).
- **Team Members** (`self.members`) are `Agent` instances wrapped in `TeamMember` objects (`[src/agentscope/pipeline/_team_pipeline.py:38-50]()`), each with a description for the leader.
- When the leader calls `_TeamAssign`, the pipeline runs the specified member in its own context. The member's final reply is fed back to the leader as the tool result, abstracting away the member's intermediate steps.
- Members can run concurrently, but assignments to the same member are sequential (`[src/agentscope/pipeline/_team_pipeline.py:111-122]()`).
- HITL requests from members are streamed out, and results are routed back to the correct participant by `reply_id` (`[src/agentscope/pipeline/_team_pipeline.py:111-129]()`).
- The `reset_members` flag (`[src/agentscope/pipeline/_team_pipeline.py:131-148]()`) controls whether member contexts are cleared after each leader reply.
Sources: `[src/agentscope/pipeline/_team_pipeline.py:38-186]()`

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserGoal[""High-Level User Goal & Verification""] --> ExecutorTask[""Executor Task Execution""]
        ExecutorTask --> VerifierEval[""Verifier Agent Evaluation""]
        VerifierEval -->|Failure| ExecutorTask
        VerifierEval -->|Success| FinalStream[""Final Event Stream""]
    end

    subgraph "CodeEntitySpace"
        PipeProtocol[""PipelineProtocol""] --> GoalPipe[""GoalPipeline.__init__()""]
        GoalPipe --> ExecAgent[""Agent (executor)""]
        GoalPipe --> VerAgent[""Agent (verifier)""]
        GoalPipe --> ExecRep[""class _ExecutionReport""]
        GoalPipe --> VerRes[""class _VerificationResult""]
        GoalPipe --> ReplyStrm[""GoalPipeline.reply_stream()""]
    end

    UserGoal -.-> GoalPipe
    ExecutorTask -.-> ExecAgent
    VerifierEval -.-> VerAgent
    FinalStream -.-> ReplyStrm

    classDef default stroke:#000,fill:none;
```
Title: Pipeline Architecture: Natural Language Space to Code Entity Space
Sources: `[src/agentscope/pipeline/_base.py:1-15]()`, `[src/agentscope/pipeline/_goal_pipeline.py:22-100]()`, `[src/agentscope/pipeline/_team_pipeline.py:38-186]()`

---

## 2. Interactive Terminal Console (`launch_console` & Renderer)

To facilitate local testing and debugging without deploying a web server or database, AgentScope provides an interactive terminal console module (`[src/agentscope/console/_console.py]()`).

### Execution Flow & HITL Integration
The entrypoint `launch_console()` (`[src/agentscope/console/_console.py:105-166]()`) initializes a `ConsoleRenderer` and enters an asynchronous input loop:
1. Reads user queries from `stdin` via `asyncio.to_thread(input, ...)` (`[src/agentscope/console/_console.py:153-155]()`).
2. Invokes `_run_reply()` (`[src/agentscope/console/_console.py:18-71]()`) to consume `agent.reply_stream()`, rendering events in real time.
3. Intercepts `signal.SIGINT` (`Ctrl+C`) to cancel the active reply task without crashing the session (`[src/agentscope/console/_console.py:51-58]()`).
4. If a reply pauses on a permission check, `_run_reply()` returns a `RequireUserConfirmEvent`. The console triggers `_confirm()` (`[src/agentscope/console/_console.py:74-103]()`), prompting the user in the terminal to allow (`y`/`yes`), deny (`N`), or establish persistent session rules (`a`/`always`).
Sources: `[src/agentscope/console/_console.py:18-166]()`

### Renderer and Verbosity
The `ConsoleRenderer` (`[src/agentscope/console/_renderer.py:78-145]()`) formats events according to a configured `Verbosity` level:
- **`"quiet"`**: Displays only streamed reply text and errors (`[src/agentscope/console/_renderer.py:40-42]()-ish`).
- **`"default"`**: Displays thinking blocks, tool invocations/results, token usage summaries, and HITL notices (`[src/agentscope/console/_renderer.py:108-115]()`).
- **`"debug"`**: Exposes low-level lifecycle events and internal state transitions (`[src/agentscope/console/_renderer.py:113-115]()`).
Sources: `[src/agentscope/console/_renderer.py:40-145]()`

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        TerminalInput[""Interactive Terminal Input (stdin)""] --> StreamExecution[""Live Event Streaming""]
        StreamExecution --> HitlPrompt[""HITL Confirmation Prompt ([y]/[N]/[a])""]
        HitlPrompt --> RenderedOutput[""Formatted Console Output""]
    end

    subgraph "CodeEntitySpace"
        ConsoleLauncher[""launch_console()""] --> RunReplyFn[""_run_reply()""]
        RunReplyFn --> AgentStream[""Agent.reply_stream()""]
        RunReplyFn --> ConfirmFn[""_confirm()""]
        ConfirmFn --> UserConfirmEvt[""UserConfirmResultEvent""]
        ConsoleLauncher --> RendererCls[""ConsoleRenderer.render()""]
    end

    TerminalInput -.-> ConsoleLauncher
    StreamExecution -.-> RunReplyFn
    HitlPrompt -.-> ConfirmFn
    RenderedOutput -.-> RendererCls

    classDef default stroke:#000,fill:none;
```
Title: Terminal Console Execution & Rendering Mapping
Sources: `[src/agentscope/console/_console.py:18-166]()`, `[src/agentscope/console/_renderer.py:78-145]()`

---

## 3. A2A (Agent-to-Agent) Protocol Integration (`A2AAgent` & `A2AAgentState`)

AgentScope supports interoperability with remote agents implementing the A2A 1.0 protocol standard through `A2AAgent` (`[src/agentscope/agent/_a2a_agent.py:189-207]()`) and `A2AAgentState` (`[src/agentscope/state/_a2a_state.py:10-23]()-ish`).

### Architectural Role
While a local `Agent` manages its own model, toolkits, and reasoning loop, `A2AAgent` acts as a stateful client-side adapter. It delegates reasoning and execution to a remote A2A server while maintaining local conversation state (`context_id`) and active task tracking (`task_id`) within `A2AAgentState`.
Sources: `[src/agentscope/agent/_a2a_agent.py:189-207]()`

### Event Translation Pipeline
When `A2AAgent.reply_stream()` communicates with a remote A2A endpoint, incoming protocol parts are dynamically translated via `_parts_to_events()` (`[src/agentscope/agent/_a2a_agent.py:53-154]()`) into AgentScope's native `AgentEvent` hierarchy:
- **Text Parts**: Streamed into continuous text blocks via `_TextRun` (`[src/agentscope/agent/_a2a_agent.py:40-52]()`) and emitted using `TextBlockStartEvent`, `TextBlockDeltaEvent`, and `TextBlockEndEvent` (`[src/agentscope/agent/_a2a_agent.py:72-106]()`).
- **Binary/URL Parts**: Translated into `DataBlockStartEvent`, `DataBlockDeltaEvent`, and `DataBlockEndEvent` (`[src/agentscope/agent/_a2a_agent.py:115-149]()`).
- **Task States**: Mapped using `_get_finished_reason()` (`[src/agentscope/agent/_a2a_agent.py:156-176]()`) to reconcile whether a remote interaction has completed successfully, requires user/auth input via `_awaiting_input()` (`[src/agentscope/agent/_a2a_agent.py:178-187]()`), or encountered an error.
Sources: `[src/agentscope/agent/_a2a_agent.py:40-187]()`

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RemoteServer[""Remote A2A Server 1.0 Response Stream""] --> PartTranslation[""Protocol Part Translation""]
        PartTranslation --> TextStreaming[""Continuous Text Streaming""]
        PartTranslation --> BinaryData[""Binary / URL Artifact Handling""]
        TaskLifecycle[""Task State & Completion Reconciliation""]
    end

    subgraph "CodeEntitySpace"
        A2AClient[""A2AAgent""] --> ReplyStreamMethod[""A2AAgent.reply_stream()""]
        ReplyStreamMethod --> PartsToEvts[""_parts_to_events()""]
        PartsToEvts --> TextRunObj[""class _TextRun""]
        ReplyStreamState[""A2AAgentState (context_id, task_id)""]
        FinishedReasonFn[""_get_finished_reason()""]
        AwaitingInputFn[""_awaiting_input()""]
    end

    RemoteServer -.-> A2AClient
    PartTranslation -.-> PartsToEvts
    TextStreaming -.-> TextRunObj
    TaskLifecycle -.-> FinishedReasonFn
    TaskLifecycle -.-> AwaitingInputFn

    classDef default stroke:#000,fill:none;
```
Title: A2A Protocol Integration: Natural Language to Code Entities
Sources: `[src/agentscope/agent/_a2a_agent.py:40-207]()`

---

# Page: Model Layer

# Model Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/model_examples/minimax_call.py](scripts/model_examples/minimax_call.py)
- [scripts/model_examples/minimax_multiagent.py](scripts/model_examples/minimax_multiagent.py)
- [scripts/model_examples/minimax_multiagent_multimodal.py](scripts/model_examples/minimax_multiagent_multimodal.py)
- [scripts/model_examples/minimax_multimodal.py](scripts/model_examples/minimax_multimodal.py)
- [src/agentscope/_utils/_audio.py](src/agentscope/_utils/_audio.py)
- [src/agentscope/credential/__init__.py](src/agentscope/credential/__init__.py)
- [src/agentscope/credential/_minimax.py](src/agentscope/credential/_minimax.py)
- [src/agentscope/formatter/__init__.py](src/agentscope/formatter/__init__.py)
- [src/agentscope/model/__init__.py](src/agentscope/model/__init__.py)
- [src/agentscope/model/_base.py](src/agentscope/model/_base.py)
- [src/agentscope/model/_model_response.py](src/agentscope/model/_model_response.py)
- [src/agentscope/model/_utils.py](src/agentscope/model/_utils.py)
- [tests/model_base_test.py](tests/model_base_test.py)
- [tests/model_count_tokens_test.py](tests/model_count_tokens_test.py)
- [tests/model_response_test.py](tests/model_response_test.py)
- [tests/service_agent_interrupt_test.py](tests/service_agent_interrupt_test.py)

</details>



The Model Layer in AgentScope provides a unified abstraction for interacting with various Large Language Model (LLM) providers, embedding models, text-to-speech services, typed probabilistic classifiers, and speech recognition services. It handles API communication, streaming response accumulation, retry logic, and credential management, allowing agents to remain model-agnostic.

For details on provider-specific implementations, see [LLM Provider Adapters](#3.1). For message translation rules, see [Message Formatters](#3.2). For embeddings, TTS, classifiers, and ASR, see [Embedding Models](#3.3), [Text-to-Speech (TTS) Models](#3.4), [Classifier Models](#3.5), and [Speech Recognition (ASR) Models](#3.6).

### Core Abstraction: `ChatModelBase`

The foundation of the chat model layer is the `ChatModelBase` class [src/agentscope/model/_base.py:37-38](). It defines the standard interface for all chat-based models, including support for streaming [src/agentscope/model/_base.py:50-51](), retry policies [src/agentscope/model/_base.py:53-57](), and context size management for compression [src/agentscope/model/_base.py:59-60]().

When an agent calls a model via the `__call__` method [src/agentscope/model/_base.py:184-190](), execution is wrapped in a retry loop based on `max_retries`, retrying only on exceptions defined in `_get_retryable_exceptions` [src/agentscope/model/_base.py:101-109](). Streaming responses are accumulated using specialized accumulator blocks (`_StreamAccumulator`), and cancellations via `asyncio.CancelledError` are caught and translated into a `ChatResponse` with `FinishedReason.INTERRUPTED` [src/agentscope/model/_model_response.py:24-25]().

Sources: [src/agentscope/model/_base.py:37-190](), [src/agentscope/model/_model_response.py:21-25]()

---

### Model Entity Architecture

The following diagram illustrates how internal code entities bridge the gap between abstract user prompts and provider-specific model classes.

**Model Layer Architecture**
```mermaid
---
title: "Model Layer Architecture"
---
graph TD
    subgraph "NaturalLanguageSpace"
        UserPrompt["User Prompt & Tools"]
        LLMOutput["LLM Response (Text/Tools/Thinking)"]
    end

    subgraph "CodeEntitySpace"
        Msg["Msg Object"]
        Base["ChatModelBase"]
        Response["ChatResponse"]
        Accumulator["_StreamAccumulator"]
        
        subgraph "Providers"
            OpenAI["OpenAIChatModel"]
            Anthropic["AnthropicChatModel"]
            Moonshot["MoonshotChatModel"]
            DeepSeek["DeepSeekChatModel"]
            DashScope["DashScopeChatModel"]
            Ollama["OllamaChatModel"]
            xAI["XAIChatModel"]
            Volcengine["VolcengineChatModel"]
            Gemini["GeminiChatModel"]
            MiniMax["MiniMaxChatModel"]
        end
    end

    UserPrompt --> Msg
    Msg --> Base
    Base --> OpenAI
    Base --> Anthropic
    Base --> Moonshot
    Base --> DeepSeek
    Base --> DashScope
    Base --> Ollama
    Base --> xAI
    Base --> Volcengine
    Base --> Gemini
    Base --> MiniMax
    
    OpenAI -->|"deltas"| Accumulator
    Accumulator --> Response
    Response --> LLMOutput
```
Sources: [src/agentscope/model/_base.py:37-98]()

---

### Model Cards and Configuration

AgentScope uses **Model Cards** to manage model metadata and parameters via YAML definitions [src/agentscope/model/_base.py:135-154](). Each subclass of `ChatModelBase` can list candidate models using `list_models` [src/agentscope/model/_base.py:135-182]().

*   **`ModelCard`**: A data structure storing metadata like `name`, `label`, `input_types`, `output_types`, and `context_size` [src/agentscope/model/_model_card.py:11-63]().
*   **Parameter Management**: Each model class defines an inner `Parameters` class using Pydantic [src/agentscope/model/_base.py:40-42]() to validate configuration options.
*   **Credential Management**: API keys and secrets are encapsulated via subclasses of `CredentialBase` [src/agentscope/model/_base.py:19]() and managed through unified factory and credentials wiring.

Sources: [src/agentscope/model/_base.py:19](), [src/agentscope/model/_base.py:40-42](), [src/agentscope/model/_base.py:135-182]()

---

### Standardized Responses and Usage

All chat models return a `ChatResponse` object [src/agentscope/model/_base.py:14](), which standardizes outputs across different provider APIs:
*   **`content`**: A list containing blocks such as `TextBlock`, `ToolCallBlock`, `ThinkingBlock`, and `DataBlock` [src/agentscope/model/_base.py:21-30]().
*   **`finished_reason`**: A `FinishedReason` enum value (`COMPLETED` or `INTERRUPTED`) indicating why execution stopped [src/agentscope/model/_model_response.py:21-29]().
*   **`usage`**: A `ChatUsage` object tracking token consumption and execution metrics [src/agentscope/model/_model_response.py:54]().

Sources: [src/agentscope/model/_base.py:21-30](), [src/agentscope/model/_model_response.py:21-65]()

---

### Data Transformation Pipeline

The following diagram details the data flow from internal messages to external API payloads and back into structured responses, bridging natural language interaction spaces with concrete formatting and execution entities.

**Model Data Pipeline**
```mermaid
---
title: "Model Data Pipeline"
---
graph LR
    subgraph "NaturalLanguageSpace"
        InputMsg["User Msg (Internal)"]
        OutputResp["ChatResponse (Internal)"]
    end

    subgraph "CodeEntitySpace"
        Formatter["FormatterBase.format()"]
        Adapter["ChatModelBase.__call__()"]
    end

    subgraph "ExternalAPI"
        Payload["JSON Payload / gRPC Proto"]
        RawResp["API Response / Stream"]
    end

    InputMsg --> Formatter
    Formatter --> Payload
    Payload --> Adapter
    Adapter --> RawResp
    RawResp --> OutputResp
```
Sources: [src/agentscope/model/_base.py:184-190]()

---

### Detailed Sub-topics

For in-depth information on specific components of the Model Layer, refer to the following child pages:

*   **[LLM Provider Adapters](#3.1)** — Detailed coverage of each provider adapter: OpenAI (Chat & Responses API), Anthropic, Gemini, DashScope, DeepSeek, Moonshot, Ollama, xAI, Volcengine, MiniMax. Covers `_call_api`, streaming, thinking modes, tool calling, multimodal, schema sanitization.
*   **[Message Formatters](#3.2)** — How internal `Msg` objects are translated to provider-specific API payloads: `FormatterBase`, provider formatters, multi-agent flattening, tool result grouping, multimodal promotion, and JSON repair.
*   **[Embedding Models](#3.3)** — Embedding model infrastructure: `EmbeddingBase`, provider implementations, `EmbeddingResponse`, caching, and RAG integration.
*   **[Text-to-Speech (TTS) Models](#3.4)** — TTS model infrastructure: `TTSBase`, provider implementations (OpenAI, DashScope CosyVoice, Gemini), streaming audio, `TTSMiddleware` integration, and model YAML cards.
*   **[Classifier Models](#3.5)** — The typed probabilistic classifier subsystem: `ClassifierModelBase`, question types, answer/response models, `ClassifierUsage`, and model router integration.
*   **[Speech Recognition (ASR) Models](#3.6)** — The ASR subsystem in `src/agentscope/asr`: `ASRModelBase`, `ASRResponse`, ASR model cards, and OpenAI `gpt-4o-transcribe` implementations plus credential wiring.

---

# Page: LLM Provider Adapters

# LLM Provider Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agentscope/model/_anthropic/_model.py](src/agentscope/model/_anthropic/_model.py)
- [src/agentscope/model/_anthropic/_models/claude-haiku-5-5.yaml](src/agentscope/model/_anthropic/_models/claude-haiku-5-5.yaml)
- [src/agentscope/model/_anthropic/_models/claude-opus-4-5.yaml](src/agentscope/model/_anthropic/_models/claude-opus-4-5.yaml)
- [src/agentscope/model/_anthropic/_models/claude-opus-4-6.yaml](src/agentscope/model/_anthropic/_models/claude-opus-4-6.yaml)
- [src/agentscope/model/_anthropic/_models/claude-opus-4-8.yaml](src/agentscope/model/_anthropic/_models/claude-opus-4-8.yaml)
- [src/agentscope/model/_anthropic/_models/claude-opus-5-5.yaml](src/agentscope/model/_anthropic/_models/claude-opus-5-5.yaml)
- [src/agentscope/model/_anthropic/_models/claude-sonnet-4-5.yaml](src/agentscope/model/_anthropic/_models/claude-sonnet-4-5.yaml)
- [src/agentscope/model/_anthropic/_models/claude-sonnet-5-5.yaml](src/agentscope/model/_anthropic/_models/claude-sonnet-5-5.yaml)
- [src/agentscope/model/_dashscope/_model.py](src/agentscope/model/_dashscope/_model.py)
- [src/agentscope/model/_deepseek/_model.py](src/agentscope/model/_deepseek/_model.py)
- [src/agentscope/model/_gemini/_model.py](src/agentscope/model/_gemini/_model.py)
- [src/agentscope/model/_model_card.py](src/agentscope/model/_model_card.py)
- [src/agentscope/model/_model_usage.py](src/agentscope/model/_model_usage.py)
- [src/agentscope/model/_moonshot/_model.py](src/agentscope/model/_moonshot/_model.py)
- [src/agentscope/model/_moonshot/_models/kimi-k2.5.yaml](src/agentscope/model/_moonshot/_models/kimi-k2.5.yaml)
- [src/agentscope/model/_moonshot/_models/kimi-k2.6.yaml](src/agentscope/model/_moonshot/_models/kimi-k2.6.yaml)
- [src/agentscope/model/_moonshot/_models/kimi-k3.1-pro-highspeed.yaml](src/agentscope/model/_moonshot/_models/kimi-k3.1-pro-highspeed.yaml)
- [src/agentscope/model/_moonshot/_models/kimi-k3.1-pro.yaml](src/agentscope/model/_moonshot/_models/kimi-k3.1-pro.yaml)
- [src/agentscope/model/_moonshot/_models/kimi-k3.yaml](src/agentscope/model/_moonshot/_models/kimi-k3.yaml)
- [src/agentscope/model/_moonshot/_models/moonshot-v1-128k.yaml](src/agentscope/model/_moonshot/_models/moonshot-v1-128k.yaml)
- [src/agentscope/model/_moonshot/_models/moonshot-v1-32k.yaml](src/agentscope/model/_moonshot/_models/moonshot-v1-32k.yaml)
- [src/agentscope/model/_moonshot/_models/moonshot-v1-8k.yaml](src/agentscope/model/_moonshot/_models/moonshot-v1-8k.yaml)
- [src/agentscope/model/_ollama/_model.py](src/agentscope/model/_ollama/_model.py)
- [src/agentscope/model/_ollama/_models/llama3.2-3b.yaml](src/agentscope/model/_ollama/_models/llama3.2-3b.yaml)
- [src/agentscope/model/_ollama/_models/phi4-mini.yaml](src/agentscope/model/_ollama/_models/phi4-mini.yaml)
- [src/agentscope/model/_ollama/_models/qwen3-8b.yaml](src/agentscope/model/_ollama/_models/qwen3-8b.yaml)
- [src/agentscope/model/_openai_chat/_model.py](src/agentscope/model/_openai_chat/_model.py)
- [src/agentscope/model/_openai_chat/_models/gpt-4.1-mini.yaml](src/agentscope/model/_openai_chat/_models/gpt-4.1-mini.yaml)
- [src/agentscope/model/_openai_chat/_models/gpt-4.1-nano.yaml](src/agentscope/model/_openai_chat/_models/gpt-4.1-nano.yaml)
- [src/agentscope/model/_openai_chat/_models/gpt-4o-mini.yaml](src/agentscope/model/_openai_chat/_models/gpt-4o-mini.yaml)
- [src/agentscope/model/_openai_chat/_models/gpt-4o.yaml](src/agentscope/model/_openai_chat/_models/gpt-4o.yaml)
- [src/agentscope/model/_openai_chat/_models/gpt-5.5.yaml](src/agentscope/model/_openai_chat/_models/gpt-5.5.yaml)
- [src/agentscope/model/_openai_chat/_models/gpt-6-luna.yaml](src/agentscope/model/_openai_chat/_models/gpt-6-luna.yaml)
- [src/agentscope/model/_openai_chat/_models/gpt-6-sol.yaml](src/agentscope/model/_openai_chat/_models/gpt-6-sol.yaml)
- [src/agentscope/model/_openai_chat/_models/gpt-6.1-sol.yaml](src/agentscope/model/_openai_chat/_models/gpt-6.1-sol.yaml)
- [src/agentscope/model/_openai_response/_model.py](src/agentscope/model/_openai_response/_model.py)
- [src/agentscope/model/_openai_response/_models/gpt-4.1-mini.yaml](src/agentscope/model/_openai_response/_models/gpt-4.1-mini.yaml)
- [src/agentscope/model/_openai_response/_models/gpt-4.1-nano.yaml](src/agentscope/model/_openai_response/_models/gpt-4.1-nano.yaml)
- [src/agentscope/model/_openai_response/_models/gpt-4.1.yaml](src/agentscope/model/_openai_response/_models/gpt-4.1.yaml)
- [src/agentscope/model/_openai_response/_models/gpt-4o-mini.yaml](src/agentscope/model/_openai_response/_models/gpt-4o-mini.yaml)
- [src/agentscope/model/_openai_response/_models/gpt-4o.yaml](src/agentscope/model/_openai_response/_models/gpt-4o.yaml)
- [src/agentscope/model/_openai_response/_models/gpt-5.5.yaml](src/agentscope/model/_openai_response/_models/gpt-5.5.yaml)
- [src/agentscope/model/_openai_response/_models/gpt-5.6-luna.yaml](src/agentscope/model/_openai_response/_models/gpt-5.6-luna.yaml)
- [src/agentscope/model/_openai_response/_models/gpt-5.6-sol.yaml](src/agentscope/model/_openai_response/_models/gpt-5.6-sol.yaml)
- [src/agentscope/model/_openai_response/_models/gpt-5.6-terra.yaml](src/agentscope/model/_openai_response/_models/gpt-5.6-terra.yaml)
- [src/agentscope/model/_openai_response/_models/gpt-6-luna.yaml](src/agentscope/model/_openai_response/_models/gpt-6-luna.yaml)
- [src/agentscope/model/_openai_response/_models/gpt-6-sol.yaml](src/agentscope/model/_openai_response/_models/gpt-6-sol.yaml)
- [src/agentscope/model/_openai_response/_models/gpt-6.1-sol.yaml](src/agentscope/model/_openai_response/_models/gpt-6.1-sol.yaml)
- [src/agentscope/model/_volcengine/_models/doubao-seed-evolving.yaml](src/agentscope/model/_volcengine/_models/doubao-seed-evolving.yaml)
- [src/agentscope/model/_xai/_model.py](src/agentscope/model/_xai/_model.py)
- [tests/model_anthropic_test.py](tests/model_anthropic_test.py)
- [tests/model_dashscope_test.py](tests/model_dashscope_test.py)
- [tests/model_deepseek_test.py](tests/model_deepseek_test.py)
- [tests/model_gemini_test.py](tests/model_gemini_test.py)
- [tests/model_moonshot_test.py](tests/model_moonshot_test.py)
- [tests/model_ollama_test.py](tests/model_ollama_test.py)
- [tests/model_openai_chat_test.py](tests/model_openai_chat_test.py)
- [tests/model_openai_response_test.py](tests/model_openai_response_test.py)
- [tests/model_xai_test.py](tests/model_xai_test.py)

</details>



## Purpose and Scope
This page provides a detailed technical overview of the LLM provider adapters in AgentScope. These adapters bridge the gap between AgentScope's internal message representations and the diverse APIs of various model providers, handling API communication, streaming, tool calling, multimodal data, schema sanitization, and model configuration cards.

Sources: [src/agentscope/model/_base.py:37-38]()

---

## Architecture Overview

AgentScope uses a unified `ChatModelBase` interface [src/agentscope/model/_base.py:37-38]() that all provider adapters implement. The core of each adapter is the `_call_api` method [src/agentscope/model/_base.py:184-191](), which handles message formatting, parameter preparation, and the actual network request.

### Data Flow: Message to API Response

The following diagram bridges the abstract agent interaction layer ("Natural Language Space") to concrete execution entities ("Code Entity Space") during a model call.

**Provider Adapter Data Flow and Code Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        AgentReply["Agent.reply()"] --> ModelCall["ChatModelBase.__call__()"]
    end

    subgraph "CodeEntitySpace_ModelAdapters"
        ModelCall --> CallApi["OpenAIChatModel._call_api()"]
        CallApi --> Formatter["OpenAIChatFormatter.format()"]
        Formatter --> Client["openai.AsyncClient"]
    end

    subgraph "ExternalProviderAndResponseParsing"
        Client --> RestAPI["LLM API Endpoint"]
        RestAPI --> Stream["AsyncStream / Response"]
        Stream --> Parse["ChatResponseBuilder"]
        Parse --> RespObj["ChatResponse"]
    end

    RespObj --> AgentReply
```
Sources: [src/agentscope/model/_openai_chat/_model.py:195-201](), [src/agentscope/model/_gemini/_model.py:228-235](), [src/agentscope/model/_anthropic/_model.py:187-195]()

---

## OpenAI Adapters

AgentScope provides two distinct adapters for OpenAI, reflecting the evolution of their API from simple completions to complex reasoning events.

### OpenAI Chat Completions API (`OpenAIChatModel`)
The standard adapter for models like `gpt-4o`. It supports:
*   **Multimodal Inputs:** Handles images and audio via `DataBlock` and `Base64Source` [src/agentscope/model/_openai_chat/_model.py:18-27]().
*   **Audio Output:** Can trigger voice responses by setting the `voice` parameter, which automatically fills in `modalities` [src/agentscope/model/_openai_chat/_model.py:101-114]().
*   **Reasoning:** Supports reasoning models via `reasoning_effort` and `thinking_enable` [src/agentscope/model/_openai_chat/_model.py:41-77]().

Sources: [src/agentscope/model/_openai_chat/_model.py:38-115]()

### OpenAI Responses API (`OpenAIResponseModel`)
A specialized adapter designed for reasoning models (e.g., `o3`, `o4-mini`) that provides first-class streaming events for thinking/reasoning [src/agentscope/model/_openai_response/_model.py:53-60]().
*   **Thinking Blocks:** Specifically parses `reasoning` items into `ThinkingBlock` objects in non-streaming and corresponding events in streaming mode.
*   **Event Handling:** Unlike the Chat API which uses `delta` text, the Responses API uses specific event types like `ResponseStreamEvent` [src/agentscope/model/_openai_response/_model.py:21](). It utilizes `OpenAIResponseFormatter` to translate blocks into input text, images, and function calls [src/agentscope/model/_openai_response/_model.py:15-16]().

Sources: [src/agentscope/model/_openai_response/_model.py:53-107](), [src/agentscope/model/_openai_response/_model.py:111-168]()

---

## Anthropic Adapter (`AnthropicChatModel`)

The Anthropic adapter manages the `AsyncAnthropic` client and handles their unique event-based streaming protocol [src/agentscope/model/_anthropic/_model.py:44-178]().

*   **Thinking Modes:** Supports `adaptive`, `enabled`, and `disabled` modes, as well as `thinking_budget` and `thinking_display` [src/agentscope/model/_anthropic/_model.py:50-103]().
*   **Reasoning Effort:** Supports Anthropic's `output_config.effort` via `reasoning_effort` [src/agentscope/model/_anthropic/_model.py:105-118]().
*   **Streaming Logic:** Iterates through events such as `message_start`, `content_block_start`, and `content_block_delta` to assemble the final `ChatResponse` [src/agentscope/model/_anthropic/_model.py:20-24]().

Sources: [src/agentscope/model/_anthropic/_model.py:44-178]()

---

## Google Gemini Adapter (`GeminiChatModel`)

Gemini integration utilizes the `google.genai` SDK and features a strict schema sanitization layer [src/agentscope/model/_gemini/_model.py:33-140]().

### Schema Sanitization
Gemini's API has specific restrictions on JSON schemas for tool calling. The `_sanitize_schema_for_gemini` function performs the following [src/agentscope/model/_gemini/_model.py:33-64]():
*   **Removes `additionalProperties`**: Not supported by Gemini [src/agentscope/model/_gemini/_model.py:96-97]().
*   **Const to Enum**: Converts `const` keywords to single-value `enum` lists [src/agentscope/model/_gemini/_model.py:99-103]().
*   **Null Type Handling**: Rewrites `{"type": "null"}` to `{"type": "object"}` or simplifies `anyOf` containing null to ensure compatibility [src/agentscope/model/_gemini/_model.py:79-123]().

### Features
*   **Thinking Budget:** Allows specifying a token budget for reasoning via `thinking_enable` and `thinking_budget` [src/agentscope/model/_gemini/_model.py:146-170]().
*   **Client:** Uses the `google.genai` client, initialized for async execution [src/agentscope/model/_gemini/_model.py:19-22]().

Sources: [src/agentscope/model/_gemini/_model.py:33-140](), [src/agentscope/model/_gemini/_model.py:143-181]()

---

## DashScope, DeepSeek, Moonshot, Ollama, xAI, Volcengine & MiniMax Adapters

These providers leverage OpenAI-compatible endpoints or dedicated clients while incorporating provider-specific capabilities such as reasoning depth, token parameter variations, and model context sizing.

| Feature | DashScope (`DashScopeChatModel`) | DeepSeek (`DeepSeekChatModel`) | Moonshot (`MoonshotChatModel`) | Ollama (`OllamaChatModel`) | xAI (`XAIChatModel`) | Volcengine / MiniMax |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Client** | `openai.AsyncClient` [src/agentscope/model/_dashscope/_model.py:170-174]() | `openai.AsyncClient` | `openai.AsyncClient` [src/agentscope/model/_moonshot/_model.py:149-153]() | `ollama.AsyncClient` [src/agentscope/model/_ollama/_model.py:116-119]() | `openai.AsyncClient` | `openai.AsyncClient` |
| **Thinking** | `thinking_enable` & `thinking_budget` [src/agentscope/model/_dashscope/_model.py:53-67]() | `thinking_enable` (via `reasoning_content`) | `thinking_enable` & `reasoning_effort` [src/agentscope/model/_moonshot/_model.py:53-74]() | `thinking_enable` [src/agentscope/model/_ollama/_model.py:38-45]() | `thinking_enable` | Provider specific |
| **Audio** | Supports omni-style voice output [src/agentscope/model/_dashscope/_model.py:99-112]() | N/A | N/A | N/A | N/A | N/A |
| **Context Size** | 131,072 [src/agentscope/model/_dashscope/_model.py:125]() | 64,556 | 131,072 [src/agentscope/model/_moonshot/_model.py:125]() | 32,768 [src/agentscope/model/_ollama/_model.py:66]() | 128,000 | 128,000+ |

Sources: [src/agentscope/model/_moonshot/_model.py:28-91](), [src/agentscope/model/_dashscope/_model.py:34-113](), [src/agentscope/model/_ollama/_model.py:25-68]()

---

## Technical Implementation Details

### Provider Adapter Class Structure

The following class diagram illustrates the inheritance hierarchy and core methods across the model provider ecosystem in AgentScope.

**Model Adapter Class Hierarchy**
```mermaid
classDiagram
    class ChatModelBase {
        <<abstract>>
        +__call__(messages, tools, tool_choice)
        #_call_api(model_name, messages, tools, tool_choice)*
        #_get_retryable_exceptions()
    }
    class OpenAIChatModel {
        +client: AsyncClient
        +formatter: OpenAIChatFormatter
        #_call_api()
    }
    class OpenAIResponseModel {
        +client: AsyncClient
        +formatter: OpenAIResponseFormatter
        #_call_api()
    }
    class GeminiChatModel {
        +client: google.genai.Client
        +formatter: GeminiChatFormatter
        #_call_api()
        -_sanitize_schema_for_gemini(schema)
    }
    class AnthropicChatModel {
        +client: AsyncAnthropic
        +formatter: AnthropicChatFormatter
        #_call_api()
    }
    class DashScopeChatModel {
        +client: AsyncClient
        +formatter: DashScopeChatFormatter
        #_call_api()
    }
    class DeepSeekChatModel {
        +client: AsyncClient
        +formatter: DeepSeekChatFormatter
        #_call_api()
    }
    class MoonshotChatModel {
        +client: AsyncClient
        +formatter: MoonshotChatFormatter
        #_call_api()
    }
    class OllamaChatModel {
        +client: AsyncClient
        +formatter: OllamaChatFormatter
        #_call_api()
    }
    class XAIChatModel {
        +client: AsyncClient
        +formatter: XAIChatFormatter
        #_call_api()
    }
    
    ChatModelBase <|-- OpenAIChatModel
    ChatModelBase <|-- OpenAIResponseModel
    ChatModelBase <|-- GeminiChatModel
    ChatModelBase <|-- AnthropicChatModel
    ChatModelBase <|-- DashScopeChatModel
    ChatModelBase <|-- DeepSeekChatModel
    ChatModelBase <|-- MoonshotChatModel
    ChatModelBase <|-- OllamaChatModel
    ChatModelBase <|-- XAIChatModel
```
Sources: [src/agentscope/model/_base.py:37-38](), [src/agentscope/model/_openai_chat/_model.py:38](), [src/agentscope/model/_openai_response/_model.py:53](), [src/agentscope/model/_gemini/_model.py:143](), [src/agentscope/model/_anthropic/_model.py:27](), [src/agentscope/model/_moonshot/_model.py:26]()

### Tool Calling, Schema Sanitization & Natural Language Bridge

When tool specifications or schemas are created from agent toolkits, adapters sanitize and map them to target provider formats. The pipeline bridging high-level natural language prompt workflows to specific code sanitizer entities is illustrated below.

**Tool Schema Sanitization and Execution Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguagePromptSpace"
        NaturalPrompt["User Task / Agent Tool Request"] --> ToolkitBuild["Toolkit.get_tool_schemas()"]
    end

    subgraph "CodeEntitySpace_SanitizationAndFormatting"
        ToolkitBuild --> SchemaEval["GeminiChatModel._call_api()"]
        SchemaEval --> Sanitizer["_sanitize_schema_for_gemini()"]
        Sanitizer --> PropertyClean["Schema.pop('additionalProperties')"]
        PropertyClean --> NullClean["_is_null_schema() Rewrite"]
        NullClean --> FormatterOut["GeminiChatFormatter.format()"]
    end

    subgraph "ExternalProviderAPI"
        FormatterOut --> GenAIClient["google.genai.Client.aio.models.generate_content()"]
    end
```
Sources: [src/agentscope/model/_gemini/_model.py:25-140](), [src/agentscope/model/_gemini/_model.py:143-181]()

### Streaming Logic & Model YAML Cards
All adapters support streaming by returning an `AsyncGenerator[ChatResponse, None]` [src/agentscope/model/_base.py:184-191]():
1.  **Intermediate Chunks:** `is_last` is set to `False`. Chunks carry partial text, reasoning deltas, or incremental tool arguments.
2.  **Accumulation:** Adapters stream and accumulate responses incrementally via helper accumulators [src/agentscope/model/_base.py:37-38]().
3.  **Final Chunk:** `is_last` is set to `True`, containing the full accumulated content and final `ChatUsage` statistics.
4.  **Model YAML Cards:** Providers store default configurations, context limits, and voice suggestions inside YAML files located in provider subdirectories (e.g., `_models/` directories across OpenAI, Gemini, DashScope, Ollama, and Anthropic).

Sources: [src/agentscope/model/_base.py:37-38](), [src/agentscope/model/_ollama/_model.py:134-182]()

---

# Page: Message Formatters

# Message Formatters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agentscope/formatter/_anthropic_formatter.py](src/agentscope/formatter/_anthropic_formatter.py)
- [src/agentscope/formatter/_dashscope_formatter.py](src/agentscope/formatter/_dashscope_formatter.py)
- [src/agentscope/formatter/_deepseek_formatter.py](src/agentscope/formatter/_deepseek_formatter.py)
- [src/agentscope/formatter/_formatter_base.py](src/agentscope/formatter/_formatter_base.py)
- [src/agentscope/formatter/_gemini_formatter.py](src/agentscope/formatter/_gemini_formatter.py)
- [src/agentscope/formatter/_minimax_formatter.py](src/agentscope/formatter/_minimax_formatter.py)
- [src/agentscope/formatter/_moonshot_formatter.py](src/agentscope/formatter/_moonshot_formatter.py)
- [src/agentscope/formatter/_ollama_formatter.py](src/agentscope/formatter/_ollama_formatter.py)
- [src/agentscope/formatter/_openai_formatter.py](src/agentscope/formatter/_openai_formatter.py)
- [src/agentscope/formatter/_openai_response_formatter.py](src/agentscope/formatter/_openai_response_formatter.py)
- [src/agentscope/formatter/_volcengine_formatter.py](src/agentscope/formatter/_volcengine_formatter.py)
- [src/agentscope/formatter/_xai_formatter.py](src/agentscope/formatter/_xai_formatter.py)
- [src/agentscope/message/_block.py](src/agentscope/message/_block.py)
- [tests/formatter_anthropic_test.py](tests/formatter_anthropic_test.py)
- [tests/formatter_dashscope_test.py](tests/formatter_dashscope_test.py)
- [tests/formatter_gemini_test.py](tests/formatter_gemini_test.py)
- [tests/formatter_moonshot_test.py](tests/formatter_moonshot_test.py)
- [tests/formatter_ollama_test.py](tests/formatter_ollama_test.py)
- [tests/formatter_openai_chat_test.py](tests/formatter_openai_chat_test.py)
- [tests/formatter_openai_response_test.py](tests/formatter_openai_response_test.py)
- [tests/formatter_xai_test.py](tests/formatter_xai_test.py)
- [tests/message_test.py](tests/message_test.py)

</details>



Message formatters in AgentScope translate internal `Msg` objects into the specific JSON payloads or client objects required by LLM provider APIs. This layer handles provider-specific role conventions (e.g., `assistant` vs `model`), multimodal data structures (e.g., `image_url` vs `inline_data`), tool calls, reasoning content blocks, and multi-agent conversation histories.

Sources: `[src/agentscope/formatter/_formatter_base.py:1-50]`, `[src/agentscope/formatter/_openai_formatter.py:1-35]`

---

## Core Architecture

All formatters inherit from `FormatterBase`, which establishes the standard interface for transforming a sequence of `Msg` objects into provider-compliant structures `[src/agentscope/formatter/_formatter_base.py:20-47]`.

### Data Flow: Msg to API Payload

The transformation pipeline proceeds through several stages:
1.  **Extraction**: Iterates over `Msg` instances and invokes `get_content_blocks()` to retrieve underlying `ContentBlock` instances (`TextBlock`, `DataBlock`, `ToolCallBlock`, `ThinkingBlock`, `HintBlock`) `[src/agentscope/formatter/_anthropic_formatter.py:53-60]`, `[src/agentscope/formatter/_gemini_formatter.py:170-182]`.
2.  **Multimodal Processing**: `DataBlock` sources (`URLSource`, `Base64Source`) are converted to base64 data URIs, local file reads via `file://`, or provider-specific url structures `[src/agentscope/formatter/_openai_formatter.py:31-79]`, `[src/agentscope/formatter/_gemini_formatter.py:32-110]`.
3.  **Role Mapping**: Internal agent roles are adapted to target constraints (e.g., Gemini maps assistant roles to `model` `[src/agentscope/formatter/_gemini_formatter.py:131-133]`, while Anthropic/OpenAI use standard roles).
4.  **Structural Assembly**: Blocks are organized into provider-expected message dictionaries or protobuf objects.

Sources: `[src/agentscope/formatter/_formatter_base.py:20-47]`, `[src/agentscope/formatter/_openai_formatter.py:31-122]`, `[src/agentscope/formatter/_gemini_formatter.py:32-110]`

### Entity Mapping: Natural Language to Code

The following diagram associates natural language conversation entities with concrete code entities in the formatter subsystem.

**Message Transformation Entity Map**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserInputOrAgentResponse"]
    end

    subgraph "InternalSDKSpace"
        B["Msg"]
        C["ContentBlock"]
        B --> C
        C1["TextBlock"]
        C2["DataBlock"]
        C3["ToolCallBlock"]
        C4["ThinkingBlock"]
    end

    subgraph "CodeEntitySpace_Formatters"
        D["FormatterBase"]
        E["OpenAIChatFormatter"]
        F["GeminiChatFormatter"]
        G["AnthropicChatFormatter"]
        
        D -.->|"implements"| E
        D -.->|"implements"| F
        D -.->|"implements"| G
    end

    subgraph "ProviderAPISpace"
        H["OpenAIJSONPayload"]
        I["GeminiJSONPayload"]
    end

    A --> B
    C1 & C2 & C3 & C4 --> D
    E --> H
    F --> I
```
Sources: `[src/agentscope/formatter/_formatter_base.py:20-47]`, `[src/agentscope/formatter/_openai_formatter.py:26-33]`, `[src/agentscope/formatter/_gemini_formatter.py:28-30]`

---

## Provider-Specific Implementation Details

### OpenAI (Chat & Responses API)
*   **Chat Completions**: Implemented via `OpenAIChatFormatter`. Maps `Msg.name` to the API `name` field to identify agents in shared conversations.
*   **Responses API**: Implemented via `OpenAIResponseFormatter`. Translates content blocks into `input_text`/`output_text` and promotes tool calls and results to top-level items in the input list `[src/agentscope/formatter/_openai_formatter.py:205-215]`.

Sources: `[src/agentscope/formatter/_openai_formatter.py:31-180]`

### Anthropic
`AnthropicChatFormatter` and `_AnthropicFormatterBase` handle Claude's specific schema constraints:
*   **Thinking Continuity**: Preserves `ThinkingBlock` objects and their required cryptographic `signature` fields when forwarding reasoning blocks back to the API `[src/agentscope/formatter/_anthropic_formatter.py:85-124]`.
*   **Tool Result Forcing**: Forces message roles to `user` when processing `ToolResultBlock` entries, as Anthropic requires tool outputs to reside in user turns `[src/agentscope/formatter/_anthropic_formatter.py:60-74]`.

Sources: `[src/agentscope/formatter/_anthropic_formatter.py:28-171]`

### Gemini
`GeminiChatFormatter` and `_GeminiFormatterBase` map assistant responses to the `model` role and format content into `parts` lists `[src/agentscope/formatter/_gemini_formatter.py:28-176]`. Multimodal inputs utilize `inline_data`, and reasoning steps set `thought: true` on content parts `[src/agentscope/formatter/_gemini_formatter.py:32-110]`, `[src/agentscope/formatter/_gemini_formatter.py:199-202]`.

Sources: `[src/agentscope/formatter/_gemini_formatter.py:28-203]`

### Ollama
`OllamaChatFormatter` flattens text content blocks into a single string `content` field and converts JSON string arguments in `ToolCallBlock` objects into native Python dictionaries `[src/agentscope/formatter/_ollama_formatter.py:103-157]`.

Sources: `[src/agentscope/formatter/_ollama_formatter.py:28-192]`

### DashScope, Moonshot & xAI
*   **DashScope**: `_DashScopeFormatterBase` extends OpenAI-compatible formatting to support `video_url`, `input_audio`, and reasoning preservation via `application/x-thinking` `[src/agentscope/formatter/_dashscope_formatter.py:27-62]`.
*   **Moonshot**: `MoonshotChatFormatter` translates remote image/video URLs into base64 data URIs and maps `ThinkingBlock` items to `reasoning_content` for Kimi thinking models (`kimi-k2.6`) `[src/agentscope/formatter/_moonshot_formatter.py:27-150]`.
*   **xAI**: `XAIChatFormatter` converts `Msg` objects into `xai_sdk` protobuf `Message` objects rather than plain dictionaries, interfacing directly with the gRPC client `[src/agentscope/formatter/_xai_formatter.py:101-189]`.

Sources: `[src/agentscope/formatter/_dashscope_formatter.py:27-114]`, `[src/agentscope/formatter/_moonshot_formatter.py:27-150]`, `[src/agentscope/formatter/_xai_formatter.py:101-189]`

---

## Advanced Formatting Logic

### Multi-Agent Flattening
Multi-agent conversation histories are flattened into standard user/assistant exchanges by wrapping past turns inside `<history>...</history>` tags accompanied by a `conversation_history_prompt` `[tests/formatter_ollama_test.py:131-167]`.

Sources: `[tests/formatter_ollama_test.py:131-167]`

### Tool Result Grouping
`FormatterBase.convert_tool_result_to_string` handles fallback grouping for complex tool outputs, promoting multimodal elements while generating text descriptions for unsupported objects `[src/agentscope/formatter/_formatter_base.py:105-184]`.

Sources: `[src/agentscope/formatter/_formatter_base.py:105-184]`

### Multimodal Promotion
Formatters automatically resolve local `file://` paths and remote URLs into base64 data URIs (`data:{media_type};base64,{data}`) or provider-native types (`inline_data`, `image_url`, `input_audio`) `[src/agentscope/formatter/_openai_formatter.py:80-121]`, `[src/agentscope/formatter/_gemini_formatter.py:63-109]`.

Sources: `[src/agentscope/formatter/_openai_formatter.py:80-121]`, `[src/agentscope/formatter/_gemini_formatter.py:63-109]`

### JSON Repair
Formatters use `_json_loads_with_repair` to safely parse potentially malformed or truncated JSON strings from streaming tool calls, falling back to an empty dictionary `{}` when parsing fails `[src/agentscope/_utils/_common.py:86-108]`, `[src/agentscope/formatter/_anthropic_formatter.py:169-171]`.

Sources: `[src/agentscope/_utils/_common.py:86-108]`, `[src/agentscope/formatter/_anthropic_formatter.py:169-171]`

### Multi-Agent & Tool Pipeline Entity Map

The following diagram bridges multi-agent text and tool payloads to the formatting functions responsible for normalization and grouping.

**MultiAgent and Tool Pipeline Map**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace_MultiAgent"
        MA1["MultiAgentConversationHistory"]
        TR1["MultimodalToolOutput"]
    end

    subgraph "InternalSDKSpace_Processing"
        P1["MultiAgentFormatterBase"]
        P2["FormatterBase.convert_tool_result_to_string"]
        P3["_json_loads_with_repair"]
        MA1 --> P1
        TR1 --> P2
    end

    subgraph "CodeEntitySpace_Formatters"
        F1["AnthropicMultiAgentFormatter"]
        F2["OpenAIMultiAgentFormatter"]
        F3["GeminiMultiAgentFormatter"]
        P1 -.->|"subclassed by"| F1 & F2 & F3
    end

    subgraph "ProviderAPISpace_Flattened"
        O1["UserRoleWithHistoryXMLTags"]
        O2["ToolResultBlockAsUserMsg"]
        P1 --> O1
        P2 --> O2
    end
```
Sources: `[src/agentscope/formatter/_formatter_base.py:105-184]`, `[src/agentscope/_utils/_common.py:86-108]`, `[src/agentscope/formatter/_anthropic_formatter.py:284-288]`

---

## Implementation Sequence

The sequence below illustrates how a model wrapper invokes a formatter before dispatching an API request.

**API Call Preparation Sequence**
```mermaid
sequenceDiagram
    participant A as Agent
    participant M as OpenAIResponseModel
    participant F as OpenAIResponseFormatter
    participant C as openai.AsyncClient

    A->>M: "__call__(messages: list[Msg])"
    M->>M: "_call_api(messages, tools, ...)"
    M->>F: "format(messages)"
    loop For each Msg
        F->>F: "get_content_blocks()"
        alt is TextBlock
            F->>F: "map to input_text"
        else is DataBlock (Image)
            F->>F: "_format_response_data_block()"
        else is ToolCallBlock
            F->>F: "promote to top-level function_call"
        end
    end
    F-->>M: "formatted_messages: list[dict]"
    M->>C: "responses.create(input=formatted_messages, ...)"
    C-->>M: "Response Object"
    M-->>A: "ChatResponse"
```
Sources: `[src/agentscope/formatter/_openai_formatter.py:205-215]`

---

## Summary of Formatter Roles

| Formatter Class | Key Characteristic | Source |
| :--- | :--- | :--- |
| `OpenAIChatFormatter` | Maps `Msg.name` to API `name` field. | `[tests/formatter_openai_chat_test.py:117]()` |
| `AnthropicChatFormatter` | Preserves `ThinkingBlock` signatures. | `[src/agentscope/formatter/_anthropic_formatter.py:105-115]()` |
| `GeminiChatFormatter` | Maps `assistant` to `model`; uses `parts`. | `[src/agentscope/formatter/_gemini_formatter.py:112-135]()` |
| `OllamaChatFormatter` | Flattens content to string; repairs tool JSON. | `[src/agentscope/formatter/_ollama_formatter.py:103-149]()` |
| `DashScopeChatFormatter` | Extends multimodal support to video/audio. | `[src/agentscope/formatter/_dashscope_formatter.py:27-62]()` |
| `MoonshotChatFormatter` | Handles `reasoning_content`; converts URLs to base64. | `[src/agentscope/formatter/_moonshot_formatter.py:63-102]()` |
| `XAIChatFormatter` | Translates to `xai_sdk` protobuf messages. | `[src/agentscope/formatter/_xai_formatter.py:101-139]()` |

Sources:
- `[src/agentscope/formatter/_formatter_base.py:1-184]()`
- `[src/agentscope/formatter/_openai_formatter.py:1-215]()`
- `[src/agentscope/formatter/_anthropic_formatter.py:1-171]()`
- `[src/agentscope/formatter/_gemini_formatter.py:1-203]()`
- `[src/agentscope/formatter/_ollama_formatter.py:1-192]()`
- `[src/agentscope/formatter/_dashscope_formatter.py:1-114]()`
- `[src/agentscope/formatter/_moonshot_formatter.py:1-150]()`
- `[src/agentscope/formatter/_xai_formatter.py:1-189]()`

---

# Page: Embedding Models

# Embedding Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agentscope/embedding/__init__.py](src/agentscope/embedding/__init__.py)
- [src/agentscope/embedding/_dashscope/_model.py](src/agentscope/embedding/_dashscope/_model.py)
- [src/agentscope/embedding/_embedding_base.py](src/agentscope/embedding/_embedding_base.py)
- [src/agentscope/embedding/_file_cache.py](src/agentscope/embedding/_file_cache.py)
- [src/agentscope/embedding/_gemini/_model.py](src/agentscope/embedding/_gemini/_model.py)
- [src/agentscope/embedding/_ollama/_model.py](src/agentscope/embedding/_ollama/_model.py)
- [src/agentscope/embedding/_openai/_model.py](src/agentscope/embedding/_openai/_model.py)
- [tests/embedding_base_test.py](tests/embedding_base_test.py)
- [tests/embedding_dashscope_test.py](tests/embedding_dashscope_test.py)
- [tests/embedding_file_cache_test.py](tests/embedding_file_cache_test.py)
- [tests/embedding_gemini_test.py](tests/embedding_gemini_test.py)
- [tests/embedding_ollama_test.py](tests/embedding_ollama_test.py)
- [tests/embedding_openai_test.py](tests/embedding_openai_test.py)

</details>



The embedding model infrastructure in AgentScope provides a standardized interface for transforming text and multimodal inputs into numerical vectors. This subsystem supports multiple providers, batching, retry logic, persistent file-based caching, and seamless integration with the Retrieval-Augmented Generation (RAG) framework.

## Purpose and Scope

This page documents the embedding model layer in AgentScope v2. It covers the abstract base class `EmbeddingModelBase`, concrete text and multimodal provider implementations (such as `DashScopeEmbeddingModel`, `GeminiEmbeddingModel`, `OpenAIEmbeddingModel`, and `OllamaEmbeddingModel`), structured response types like `EmbeddingResponse`, persistent caching mechanisms via `FileEmbeddingCache`, and orchestration within the RAG subsystem.

Sources: `[src/agentscope/embedding/_embedding_base.py:34-165]`, `[src/agentscope/embedding/_embedding_response.py:7-32]`, `[src/agentscope/embedding/_file_cache.py:19-45]()`

---

## Core Infrastructure

AgentScope defines a unified contract for embedding models through `EmbeddingModelBase`. This base class coordinates input sanitization, batching large request payloads, and executing retry wrappers for transient API failures.

### Key Data Structures and Base Classes
*   **`EmbeddingModelBase`**: The abstract base class providing common batching, validation, and retry logic for embedding providers `[src/agentscope/embedding/_embedding_base.py:34-165]()`.
*   **`EmbeddingResponse`**: Encapsulates embedding vectors, metadata, and usage metrics `[src/agentscope/embedding/_embedding_response.py:7-32]()`.
*   **`EmbeddingUsage`**: Tracks token consumption and processing duration `[src/agentscope/embedding/_embedding_usage.py:7-14]()`.
*   **`EmbeddingCacheBase`**: An abstract interface for caching generated embeddings to minimize duplicate network round-trips `[src/agentscope/embedding/_cache_base.py:10-40]()`.

### Embedding Data Flow
The following diagram maps natural language and multimodal inputs to the internal execution pipeline of `EmbeddingModelBase`, bridging natural language space to specific code entities.

**Title: "Embedding Request Pipeline"**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Input["list[str | TextBlock | DataBlock]"]
    end

    subgraph "CodeEntitySpace:EmbeddingModelBase"
        Base["EmbeddingModelBase.__call__()"]
        Sanitize["_sanitize_inputs()"]
        Batch["_batch_generator()"]
        Retry["_retry_wrapper()"]
    end

    subgraph "ProviderImplementations"
        OAI["OpenAIEmbeddingModel._call_api()"]
        DS["DashScopeEmbeddingModel.__call__()"]
        GEM["GeminiEmbeddingModel.__call__()"]
        OLL["OllamaEmbeddingModel._call_api()"]
    end

    subgraph "CachingLayer"
        Cache["FileEmbeddingCache.retrieve()"]
    end

    Input --> Base
    Base --> Sanitize
    Sanitize --> Batch
    Batch --> Cache
    Cache -- "Miss" --> Retry
    Retry --> OAI & DS & GEM & OLL
    OAI & DS & GEM & OLL --> Resp["EmbeddingResponse"]
```
Sources: `[src/agentscope/embedding/_embedding_base.py:79-136]()`, `[src/agentscope/embedding/_dashscope/_model.py:183-187]()`, `[src/agentscope/embedding/_gemini/_model.py:163-183]()`, `[src/agentscope/embedding/_openai/_model.py:115-176]()`, `[src/agentscope/embedding/_ollama/_model.py:89-146]()`.

---

## Provider Implementations

AgentScope integrates several providers, supporting both text-only payloads and multimodal data objects (`DataBlock` for images, video, and audio).

| Provider | Class Name | Default Batch Size | Supported Input Types |
| :--- | :--- | :--- | :--- |
| **OpenAI** | `OpenAIEmbeddingModel` | 2048 | Text `[src/agentscope/embedding/_openai/_model.py:16-30]()` |
| **DashScope** | `DashScopeEmbeddingModel` | 10 (Text) / Model limits (Multimodal) | Text, Images, Video `[src/agentscope/embedding/_dashscope/_model.py:42-82]()` |
| **Gemini** | `GeminiEmbeddingModel` | 100 (Text) / Model limits (Multimodal) | Text, Images, Video, Audio, PDF `[src/agentscope/embedding/_gemini/_model.py:34-62]()` |
| **Ollama** | `OllamaEmbeddingModel` | 512 | Text `[src/agentscope/embedding/_ollama/_model.py:15-26]()` |

### Multimodal Routing and Content Constraints
*   **DashScope**: `DashScopeEmbeddingModel` inspects the model name prefix (`_MULTIMODAL_PREFIXES`) to determine whether to use text-only batching or multimodal content-aware batching `[src/agentscope/embedding/_dashscope/_model.py:33-88]()`. It enforces strict per-request limits on total elements, images, and videos via `_MultimodalLimits` `[src/agentscope/embedding/_dashscope/_model.py:42-53]()`.
*   **Gemini**: `GeminiEmbeddingModel` supports `gemini-embedding-001` (text) and `gemini-embedding-2` (multimodal) `[src/agentscope/embedding/_gemini/_model.py:31-62]()`. Multimodal requests respect model constraints for images, videos, audios, and PDFs, grouping elements into explicit content payloads `[src/agentscope/embedding/_gemini/_model.py:34-52]()`.
*   **Ollama**: `OllamaEmbeddingModel` wraps locally hosted models via `ollama.AsyncClient` and includes the resolved endpoint in the cache identifier to separate models served across different local ports or URLs `[src/agentscope/embedding/_ollama/_model.py:78-87]()`.

Sources: `[src/agentscope/embedding/_dashscope/_model.py:1-190]()`, `[src/agentscope/embedding/_gemini/_model.py:1-183]()`, `[src/agentscope/embedding/_openai/_model.py:16-182]()`, `[src/agentscope/embedding/_ollama/_model.py:15-146]()`.

---

## Caching Mechanism

To prevent redundant API calls, AgentScope implements `FileEmbeddingCache`, which serializes and persists embedding vectors as binary NumPy arrays (`.npy`) on disk `[src/agentscope/embedding/_file_cache.py:19-45]()`.

### Implementation Details & Eviction Policy
*   **Identifiers**: Input identifiers are converted to a normalized JSON string and hashed via SHA-256 to determine the cache filename `[src/agentscope/embedding/_file_cache.py:146-150]()`.
*   **Size Limits**: The `max_cache_size` parameter restricts cache directory consumption in megabytes `[src/agentscope/embedding/_file_cache.py:27-47]()`. If a newly written vector set exceeds `max_cache_size` on its own, it is dropped immediately rather than emptying the entire cache `[src/agentscope/embedding/_file_cache.py:168-172]()`. Otherwise, oldest files are evicted until directory constraints are satisfied `[src/agentscope/embedding/_file_cache.py:151-172]()`.
*   **File Count Limits**: The `max_file_number` parameter enforces an independent upper bound on the number of cached `.npy` files stored in the directory `[tests/embedding_file_cache_test.py:30-63]()`.

Sources: `[src/agentscope/embedding/_file_cache.py:1-172]()`, `[tests/embedding_file_cache_test.py:27-162]()`.

---

## Integration with RAG Subsystem

Embedding models connect raw documents to vector stores within the Retrieval-Augmented Generation subsystem, orchestrated by `KnowledgeBase`.

**Title: "RAG Integration and Vector Space Mapping"**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Doc["Document (PDF/Text)"]
        Query["UserPrompt"]
    end

    subgraph "CodeEntitySpace:RAGPipeline"
        Parser["ParserBase.parse()"]
        Chunker["ApproxTokenChunker.chunk()"]
        KB["KnowledgeBase"]
        Embed["EmbeddingModelBase.__call__()"]
    end

    subgraph "VectorStoreSpace"
        VDB["VectorStoreBase"]
        VR["VectorRecord"]
    end

    Doc --> Parser
    Parser --> Chunker
    Chunker --> KB
    KB -- "embed(chunks)" --> Embed
    Embed -- "EmbeddingResponse" --> KB
    KB -- "insert()" --> VDB
    VDB -.-> VR
    
    Query --> KB
    KB -- "embed(query)" --> Embed
    Embed --> KB
    KB -- "search(vector)" --> VDB
```
Sources: `[src/agentscope/rag/_knowledge.py:44-120]()`, `[src/agentscope/rag/_vdb/_vector_store.py:28-51]()`.

### Data Flow in RAG
1.  **Parsing & Chunking**: Unstructured text or documents are processed into text segments and chunked via chunker components `[src/agentscope/rag/_knowledge.py:36-41]()`.
2.  **Embedding Generation**: `KnowledgeBase` invokes the configured `EmbeddingModelBase` instance to compute dense vector representations for text chunks `[src/agentscope/rag/_knowledge.py:94-98]()`.
3.  **Storage**: Vectors and associated metadata are mapped to `VectorRecord` structures and persisted into a `VectorStoreBase` backend `[src/agentscope/rag/_vdb/_vector_store.py:28-51]()`.
4.  **Similarity Retrieval**: User queries undergo embedding via the same model instance before executing vector similarity searches across the vector store collection `[src/agentscope/rag/_knowledge.py:63-63]()`.

Sources: `[src/agentscope/rag/_knowledge.py:44-120]()`, `[src/agentscope/rag/_vdb/_vector_store.py:28-51]()`.

---

# Page: Text-to-Speech (TTS) Models

# Text-to-Speech (TTS) Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agentscope/credential/_dashscope.py](src/agentscope/credential/_dashscope.py)
- [src/agentscope/credential/_openai.py](src/agentscope/credential/_openai.py)
- [src/agentscope/middleware/_tts_middleware.py](src/agentscope/middleware/_tts_middleware.py)
- [src/agentscope/tts/__init__.py](src/agentscope/tts/__init__.py)
- [src/agentscope/tts/_dashscope/__init__.py](src/agentscope/tts/_dashscope/__init__.py)
- [src/agentscope/tts/_dashscope/_cosyvoice_model.py](src/agentscope/tts/_dashscope/_cosyvoice_model.py)
- [src/agentscope/tts/_dashscope/_cosyvoice_models/cosyvoice-v3-flash.yaml](src/agentscope/tts/_dashscope/_cosyvoice_models/cosyvoice-v3-flash.yaml)
- [src/agentscope/tts/_dashscope/_cosyvoice_models/cosyvoice-v3-plus.yaml](src/agentscope/tts/_dashscope/_cosyvoice_models/cosyvoice-v3-plus.yaml)
- [src/agentscope/tts/_dashscope/_cosyvoice_models/qwen-audio-3.0-tts-flash.yaml](src/agentscope/tts/_dashscope/_cosyvoice_models/qwen-audio-3.0-tts-flash.yaml)
- [src/agentscope/tts/_dashscope/_cosyvoice_models/qwen-audio-3.0-tts-plus.yaml](src/agentscope/tts/_dashscope/_cosyvoice_models/qwen-audio-3.0-tts-plus.yaml)
- [src/agentscope/tts/_dashscope/_cosyvoice_models/qwen-audio-3.1-tts-flash.yaml](src/agentscope/tts/_dashscope/_cosyvoice_models/qwen-audio-3.1-tts-flash.yaml)
- [src/agentscope/tts/_dashscope/_cosyvoice_models/qwen-audio-3.1-tts-plus.yaml](src/agentscope/tts/_dashscope/_cosyvoice_models/qwen-audio-3.1-tts-plus.yaml)
- [src/agentscope/tts/_dashscope/_cosyvoice_utils.py](src/agentscope/tts/_dashscope/_cosyvoice_utils.py)
- [src/agentscope/tts/_dashscope/_model.py](src/agentscope/tts/_dashscope/_model.py)
- [src/agentscope/tts/_dashscope/_realtime_model.py](src/agentscope/tts/_dashscope/_realtime_model.py)
- [src/agentscope/tts/_gemini/__init__.py](src/agentscope/tts/_gemini/__init__.py)
- [src/agentscope/tts/_gemini/_model.py](src/agentscope/tts/_gemini/_model.py)
- [src/agentscope/tts/_gemini/_models/gemini-2.5-flash-preview-tts.yaml](src/agentscope/tts/_gemini/_models/gemini-2.5-flash-preview-tts.yaml)
- [src/agentscope/tts/_gemini/_models/gemini-2.5-pro-preview-tts.yaml](src/agentscope/tts/_gemini/_models/gemini-2.5-pro-preview-tts.yaml)
- [src/agentscope/tts/_openai/__init__.py](src/agentscope/tts/_openai/__init__.py)
- [src/agentscope/tts/_openai/_model.py](src/agentscope/tts/_openai/_model.py)
- [src/agentscope/tts/_openai/_models/gpt-4o-mini-tts.yaml](src/agentscope/tts/_openai/_models/gpt-4o-mini-tts.yaml)
- [src/agentscope/tts/_openai/_models/tts-1-hd.yaml](src/agentscope/tts/_openai/_models/tts-1-hd.yaml)
- [src/agentscope/tts/_openai/_models/tts-1.yaml](src/agentscope/tts/_openai/_models/tts-1.yaml)
- [tests/tts_dashscope_test.py](tests/tts_dashscope_test.py)
- [tests/tts_gemini_test.py](tests/tts_gemini_test.py)
- [tests/tts_middleware_test.py](tests/tts_middleware_test.py)
- [tests/tts_openai_test.py](tests/tts_openai_test.py)

</details>



The Text-to-Speech (TTS) module in AgentScope provides a standardized infrastructure for converting agent reasoning or response text into audio streams. It supports multiple providers, streaming output, lifecycle hooks, and seamless integration with the agent's message loop via middleware.

Sources: [src/agentscope/tts/__init__.py:1-32]()

---

## Architecture Overview

The TTS system is built around the abstract base class `TTSModelBase`, which defines the uniform contract for synthesis, streaming, and connection lifecycle management. The infrastructure bridges raw text from language models to structured audio data blocks transmitted downstream.

### Core Components

*   **`TTSModelBase`**: The abstract base class defining the interface for all TTS implementations [src/agentscope/tts/_tts_base.py](). It supplies safe no-op defaults for realtime hooks like `connect`, `close`, and `push` so non-realtime subclasses do not need to implement them [tests/tts_dashscope_test.py:129-191]().
*   **`TTSResponse`**: A standardized container wrapping synthesized audio in a `DataBlock` (`Base64Source`) and providing usage tracking [src/agentscope/tts/_tts_response.py]().
*   **`TTSMiddleware`**: An onion-pattern middleware intercepting agent replies, accumulating text blocks, and injecting audio events (`DataBlockStartEvent`, `DataBlockDeltaEvent`, `DataBlockEndEvent`) [src/agentscope/middleware/_tts_middleware.py]().
*   **Model Cards**: YAML-based definitions describing model capabilities, input types, output types, and supported voices via `TTSModelCard` [src/agentscope/tts/_tts_model_card.py]().

### Data Flow: Natural Language to Code Entity Space

The following diagram illustrates how natural language reasoning from an LLM bridges into the code entity space, transforming text blocks into structured audio events through `TTSMiddleware` and `TTSModelBase`.

**TTS Synthesis Pipeline**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        LLM_Output["LLMOutputText"] --> Agent_Reasoning["AgentReasoningBlock"]
    end

    subgraph "CodeEntitySpace"
        Agent_Reasoning --> |"TextBlockDeltaEvent"| TTSMiddleware["TTSMiddleware.on_reply"]
        TTSMiddleware --> |"synthesize/push"| TTSModel["TTSModelBase"]
        TTSModel --> |"RawAudioBytes"| Response["TTSResponse"]
        Response --> |"Base64Encoding"| DataBlock["DataBlock"]
        DataBlock --> |"EventInjection"| EventBus["DataBlockStartEvent"]
    end

    EventBus --> Frontend["WebUIWebSocketStream"]
```
Sources: [src/agentscope/tts/__init__.py:1-32](), [src/agentscope/middleware/_tts_middleware.py]()

---

## Provider Implementations

AgentScope integrates multiple major TTS providers via specialized model wrappers and credentials.

### 1. OpenAI TTS
*   **Class**: `OpenAITTSModel` [src/agentscope/tts/_openai/_model.py:46-131]()
*   **Capabilities**: Supports standard non-streaming synthesis and streaming output via OpenAI's Audio Speech endpoints [src/agentscope/tts/_openai/_model.py:168-175]().
*   **Parameters**: Exposes `voice`, `response_format` (`mp3`, `opus`, `aac`, `flac`, `wav`, `pcm`), and optional `instructions` for supported models such as `gpt-4o-mini-tts` [src/agentscope/tts/_openai/_model.py:52-81]().

Sources: [src/agentscope/tts/_openai/_model.py:46-131](), [src/agentscope/credential/_openai.py:81-86]()

### 2. DashScope (Alibaba)
*   **Classes**: `DashScopeTTSModel`, `DashScopeRealtimeTTSModel`, `DashScopeCosyVoiceTTSModel` [src/agentscope/credential/_dashscope.py:85-97]()
*   **Credentials**: Integrated through `DashScopeCredential`, supporting custom `base_url` and optional `websocket_url` overrides for gateways [src/agentscope/credential/_dashscope.py:25-56]().
*   **Realtime Support**: `DashScopeRealtimeTTSModel` and `DashScopeCosyVoiceTTSModel` implement WebSocket-based stateful connection hooks (`connect`, `close`, `push`) for ultra-low latency incremental audio [tests/tts_dashscope_test.py:11-16](), [src/agentscope/tts/_dashscope/_cosyvoice_model.py:32-107]().
*   **WAV Wrapping**: Raw PCM outputs from DashScope are automatically wrapped with streaming WAV headers (e.g., 24kHz, mono, 16-bit) via `_build_streaming_wav_header` to ensure direct compatibility with browser media elements [src/agentscope/tts/_dashscope/_model.py:30-37](), [src/agentscope/tts/_dashscope/_cosyvoice_model.py:32-107](), [src/agentscope/tts/_dashscope/_cosyvoice_utils.py:17-102]().

Sources: [src/agentscope/credential/_dashscope.py:24-97](), [src/agentscope/tts/_dashscope/_model.py:30-108](), [src/agentscope/tts/_dashscope/_cosyvoice_model.py:32-107](), [src/agentscope/tts/_dashscope/_cosyvoice_utils.py:1-165]()

### 3. Gemini TTS
*   **Class**: `GeminiTTSModel` [src/agentscope/tts/_gemini/_model.py:51-118]()
*   **Credentials**: Managed via `GeminiCredential` wiring [src/agentscope/credential/_gemini.py]().
*   **Logic**: Uses Google GenAI generation endpoints with `responseModalities: ["AUDIO"]`, aggregating or streaming responses into cohesive `TTSResponse` containers [src/agentscope/tts/_gemini/_model.py:151-170]().

Sources: [src/agentscope/tts/_gemini/_model.py:51-118]()

---

## TTSMiddleware Integration

`TTSMiddleware` operates in two distinct modes depending on whether the underlying model is configured for realtime streaming (`realtime=True`) or non-realtime buffer accumulation (`realtime=False`) [src/agentscope/middleware/_tts_middleware.py]().

| Feature | Non-Realtime (`realtime=False`) | Realtime (`realtime=True`) |
| :--- | :--- | :--- |
| **Trigger Event** | `TextBlockEndEvent` [tests/tts_middleware_test.py:54-83]() | `TextBlockDeltaEvent` [src/agentscope/middleware/_tts_middleware.py]() |
| **Input Payload** | Accumulated full text buffer | Incremental text deltas |
| **Model Method** | `tts.synthesize(text)` [tests/tts_middleware_test.py:128]() | `tts.push(delta)` |
| **Output Behavior** | Full audio sequence emitted upon block completion | Audio deltas emitted incrementally as model responds |

### Lifecycle Management
For stateful realtime models, the middleware utilizes an `async with` context manager block around `on_reply` execution to invoke connection setup and teardown hooks cleanly [tests/tts_dashscope_test.py:199-205]().

**Middleware Execution Flow**
```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant TTSMiddleware as "TTSMiddleware.on_reply"
    participant TTSModelRealtime as "TTSModelBase"

    Agent->>TTSMiddleware: "TextBlockDeltaEvent(delta=Hello)"
    TTSMiddleware->>TTSModelRealtime: "push(text=Hello)"
    TTSModelRealtime-->>TTSMiddleware: "TTSResponse(audio_chunk_1)"
    TTSMiddleware->>Agent: "DataBlockStartEvent"
    TTSMiddleware->>Agent: "DataBlockDeltaEvent(data=audio_chunk_1)"

    Agent->>TTSMiddleware: "TextBlockEndEvent"
    TTSMiddleware->>TTSModelRealtime: "synthesize()"
    TTSModelRealtime-->>TTSMiddleware: "TTSResponse(audio_chunk_final)"
    TTSMiddleware->>Agent: "DataBlockDeltaEvent(data=audio_chunk_final)"
    TTSMiddleware->>Agent: "DataBlockEndEvent"
```
Sources: [tests/tts_dashscope_test.py:11-45](), [src/agentscope/middleware/_tts_middleware.py]()

---

## Model YAML Cards

Models use declarative YAML cards to expose supported metadata, voice rosters, and media constraints.

**Example: Qwen Audio TTS Flash Card (`qwen-audio-3.1-tts-flash.yaml`)**
```yaml
# Source: src/agentscope/tts/_dashscope/_cosyvoice_models/qwen-audio-3.1-tts-flash.yaml
name: qwen-audio-3.1-tts-flash
label: Qwen Audio 3.1 TTS Flash
status: active
voice_cloning: true

input_types:
  - text/plain

output_types:
  - audio/wav

voices:
  - longanhuan_v3.1
  - longanlingxin_v3.1
  - longanfengyue_v3.1
  - xunanchuan_v3.1
```
Sources: [src/agentscope/tts/__init__.py:1-32](), [src/agentscope/tts/_dashscope/_cosyvoice_model.py:59-123]()

---

## Key Classes and Functions

### `TTSModelBase`
*   `synthesize(text, **kwargs)`: Abstract method defined in `TTSModelBase` for non-realtime conversion. Returns a single `TTSResponse` or an async generator of responses [src/agentscope/tts/_tts_base.py]().
*   `push(text, **kwargs)`: Pushes text deltas into a realtime model buffer with default no-op behavior [src/agentscope/tts/_tts_base.py]().
*   `connect()` / `close()`: Lifecycle hooks managing persistent network channels on context entry and exit [src/agentscope/tts/_tts_base.py]().

### `TTSResponse`
*   `content`: A `DataBlock` containing a `Base64Source` (`data` as base64-encoded audio bytes, `media_type` as MIME type like `audio/wav`) [src/agentscope/tts/_tts_response.py]().
*   `is_last`: Boolean flag indicating completion of an audio stream [src/agentscope/tts/_tts_response.py]().
*   `usage`: A `TTSUsage` object capturing token or character consumption metrics [src/agentscope/tts/_tts_response.py]().

Sources: [src/agentscope/tts/__init__.py:1-32](), [src/agentscope/tts/_tts_base.py](), [src/agentscope/tts/_tts_response.py]()

---

# Page: Classifier Models

# Classifier Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agentscope/classifier/__init__.py](src/agentscope/classifier/__init__.py)
- [src/agentscope/classifier/_base.py](src/agentscope/classifier/_base.py)
- [src/agentscope/classifier/_jev/__init__.py](src/agentscope/classifier/_jev/__init__.py)
- [src/agentscope/classifier/_jev/_model.py](src/agentscope/classifier/_jev/_model.py)
- [src/agentscope/classifier/_openai/__init__.py](src/agentscope/classifier/_openai/__init__.py)
- [src/agentscope/classifier/_openai/_model.py](src/agentscope/classifier/_openai/_model.py)
- [src/agentscope/classifier/_question.py](src/agentscope/classifier/_question.py)
- [src/agentscope/classifier/_response.py](src/agentscope/classifier/_response.py)
- [src/agentscope/credential/_factory.py](src/agentscope/credential/_factory.py)
- [src/agentscope/credential/_typesafe.py](src/agentscope/credential/_typesafe.py)
- [src/agentscope/middleware/_model_router.py](src/agentscope/middleware/_model_router.py)
- [tests/classifier_jev_test.py](tests/classifier_jev_test.py)
- [tests/classifier_openai_test.py](tests/classifier_openai_test.py)
- [tests/classifier_test.py](tests/classifier_test.py)
- [tests/middleware_model_router_test.py](tests/middleware_model_router_test.py)

</details>



The typed probabilistic classifier subsystem provides a provider-independent interface for evaluating text, JSON, or multimodal input states against structured, typed questions. Unlike standard generative chat models that return freeform text, classifier models output normalized probability distributions, confidence metrics, expected scores, and refusals. This page details the core abstract classes, question specifications, response models, usage tracking, concrete provider implementations (`OpenAIClassifierModel` and `JevClassifierModel`), and its deep integration with the agent model router subsystem.

---

## 1. Base Classifier Abstraction (`ClassifierModelBase` & `ClassifierUsage`)

The subsystem is anchored by `ClassifierModelBase`, an abstract base class defined in `[src/agentscope/classifier/_base.py:13-59]()`. It manages authentication credentials, model identifiers, and provider-specific parameter containers via nested `Parameters` Pydantic models `[src/agentscope/classifier/_base.py:16-38]()`.

The primary execution contract is the asynchronous `__call__` method, which accepts a shared input state (`str | dict`) and a mapping of named `ClassifierQuestion` instances, returning a `ClassifierResponse` `[src/agentscope/classifier/_base.py:40-45]()`. Execution resource consumption is tracked by `ClassifierUsage`, capturing execution time, input tokens, and output tokens `[src/agentscope/classifier/_jev/_model.py:165-169]()`.

### Classifier Model Base Class Diagram
```mermaid
graph TD
    subgraph "Code Entity Space"
        ClassifierModelBase["ClassifierModelBase"]
        CredentialBase["CredentialBase"]
        Parameters["ClassifierModelBase.Parameters"]
        ClassifierQuestion["ClassifierQuestion"]
        ClassifierResponse["ClassifierResponse"]
        ClassifierUsage["ClassifierUsage"]

        ClassifierModelBase --> CredentialBase
        ClassifierModelBase --> Parameters
        ClassifierModelBase --> ClassifierQuestion
        ClassifierModelBase --> ClassifierResponse
        ClassifierModelBase --> ClassifierUsage
    end

    subgraph "Input State"
        InputState["state: str | dict"] --> ClassifierModelBase
        QuestionsMap["questions: Mapping[str, ClassifierQuestion]"] --> ClassifierModelBase
    end
```

Sources: `[src/agentscope/classifier/_base.py:1-59](), [src/agentscope/classifier/_response.py:1-115](), [src/agentscope/classifier/_jev/_model.py:165-169]()`

---

## 2. Typed Question Specifications (`ClassifierQuestion`)

Classifier questions are defined using Pydantic models with strict validation (`extra="forbid"`). The subsystem defines three distinct question types, unified under the `ClassifierQuestion` type alias using a Pydantic discriminator field `[src/agentscope/classifier/_question.py:1-69]()`:

*   **`BinaryQuestion`**: Evaluates a statement returning a probability between `0.0` and `1.0`. It supports optional `BinaryCriteria` to define positive and negative outcome semantics `[src/agentscope/classifier/_question.py:20-33]()`.
*   **`ChoiceQuestion`**: Selects a single named alternative from a dictionary of criteria `[src/agentscope/classifier/_question.py:35-48]()`.
*   **`ScoreQuestion`**: Assigns an expected score using an ordered list of score descriptions starting at index zero `[src/agentscope/classifier/_question.py:50-63]()`.

### Natural Language to Code Entity Space: Question Hierarchy
```mermaid
graph TD
    subgraph "Natural Language Space"
        NLBinary["Binary Evaluation Prompt"]
        NLChoice["Alternative Choice Selection"]
        NLSco["Ordered Rubric Scoring"]
    end

    subgraph "Code Entity Space"
        BinaryQuestionNode["BinaryQuestion"]
        ChoiceQuestionNode["ChoiceQuestion"]
        ScoreQuestionNode["ScoreQuestion"]
        BinaryCriteriaNode["BinaryCriteria"]
        ClassifierQuestionAlias["ClassifierQuestion"]

        BinaryQuestionNode --> BinaryCriteriaNode
        BinaryQuestionNode --> ClassifierQuestionAlias
        ChoiceQuestionNode --> ClassifierQuestionAlias
        ScoreQuestionNode --> ClassifierQuestionAlias
    end

    NLBinary --> BinaryQuestionNode
    NLChoice --> ChoiceQuestionNode
    NLSco --> ScoreQuestionNode
```

Sources: `[src/agentscope/classifier/_question.py:1-69]()`

---

## 3. Answer & Response Models (`ClassifierResponse`)

Corresponding to the question types, provider-independent answer models are defined in `[src/agentscope/classifier/_response.py:1-115]()`:

*   **`BinaryAnswer`**: Contains a `probability` float value `[src/agentscope/classifier/_response.py:13-23]()`.
*   **`ChoiceAnswer`**: Contains the selected `choice` string, provider `confidence`, and a dictionary of `probabilities` across alternatives `[src/agentscope/classifier/_response.py:26-41]()`.
*   **`ScoreAnswer`**: Contains the weighted expected `score`, `confidence`, `legend` mapping integer levels to descriptions, and `probabilities` `[src/agentscope/classifier/_response.py:45-70]()`.
*   **`RefusalAnswer`**: Represents a refusal to answer a specific question without fabricating scores or probabilities `[src/agentscope/classifier/_response.py:73-80]()`.

These are unified into `ClassifierAnswer` (`[src/agentscope/classifier/_response.py:83-85]()`) and wrapped within a `ClassifierResponse` object (`[src/agentscope/classifier/_response.py:89-115]()`), which indexes answers by question name and attaches `ClassifierUsage`, unique IDs, timestamps, and metadata.

### Classifier Response Data Flow
```mermaid
graph TD
    subgraph "Code Entity Space"
        BinaryAnswerNode["BinaryAnswer"]
        ChoiceAnswerNode["ChoiceAnswer"]
        ScoreAnswerNode["ScoreAnswer"]
        RefusalAnswerNode["RefusalAnswer"]
        ClassifierAnswerType["ClassifierAnswer"]
        ClassifierResponseModel["ClassifierResponse"]
        ClassifierUsageNode["ClassifierUsage"]

        BinaryAnswerNode --> ClassifierAnswerType
        ChoiceAnswerNode --> ClassifierAnswerType
        ScoreAnswerNode --> ClassifierAnswerType
        RefusalAnswerNode --> ClassifierAnswerType

        ClassifierResponseModel --> ClassifierAnswerType
        ClassifierResponseModel --> ClassifierUsageNode
    end

    RawProviderPayload["Raw Provider Answer Payload"] --> BinaryAnswerNode
    RawProviderPayload --> ChoiceAnswerNode
    RawProviderPayload --> ScoreAnswerNode
    RawProviderPayload --> RefusalAnswerNode
```

Sources: `[src/agentscope/classifier/_response.py:1-115]()`

---

## 4. Concrete Provider Implementations (`OpenAIClassifierModel` & `JevClassifierModel`)

The subsystem includes native integrations with specialized probabilistic classifier APIs.

### 4.1 OpenAI Decisions Provider (`OpenAIClassifierModel`)
Located in `[src/agentscope/classifier/_openai/_model.py:125-177]()`, `OpenAIClassifierModel` integrates with the OpenAI Decisions API (`openai>=3.26.0`).

*   **Payload Translation**: `_to_sdk_question` maps `BinaryQuestion` into predicates and converts choice/score specifications into OpenAI decisions schema format `[src/agentscope/classifier/_openai/_model.py:30-63]()`. Multimodal inputs are processed via `_to_sdk_input`, supporting `TextBlock` and base64-encoded image `DataBlock` objects `[src/agentscope/classifier/_openai/_model.py:92-123]()`.
*   **Response Handling**: `_from_sdk_answer` normalizes predicate, choice, score, and refusal outputs into AgentScope answer counterparts `[src/agentscope/classifier/_openai/_model.py:65-90]()`.

### 4.2 TypeSafe Jev Provider (`JevClassifierModel`)
Located in `[src/agentscope/classifier/_jev/_model.py:70-170]()`, `JevClassifierModel` integrates with TypeSafe's Jev System One API (`typesafe-sdk`).

*   **Payload Translation**: `_to_sdk_question` maps AgentScope questions into TypeSafe primitives (`Noul`, `Choice`, `Score`) `[src/agentscope/classifier/_jev/_model.py:26-47]()`.
*   **Response Handling**: `_from_sdk_answer` translates TypeSafe's `noul`, `choice`, and `score` answers into AgentScope's normalized dataclasses `[src/agentscope/classifier/_jev/_model.py:49-68]()`.

### Natural Language / Provider Space to Code Entity Space: Provider Pipeline
```mermaid
graph TD
    subgraph "Natural Language & Provider Space"
        RawOpenAI["OpenAI Decisions Endpoint"]
        RawJev["TypeSafe System One API"]
    end

    subgraph "Code Entity Space"
        OpenAIClassifierModel["OpenAIClassifierModel"]
        JevClassifierModel["JevClassifierModel"]
        ToSdkQuestionOpenAI["_to_sdk_question (OpenAI)"]
        ToSdkQuestionJev["_to_sdk_question (Jev)"]
        FromSdkAnswerOpenAI["_from_sdk_answer (OpenAI)"]
        FromSdkAnswerJev["_from_sdk_answer (Jev)"]

        OpenAIClassifierModel --> ToSdkQuestionOpenAI
        OpenAIClassifierModel --> FromSdkAnswerOpenAI
        JevClassifierModel --> ToSdkQuestionJev
        JevClassifierModel --> FromSdkAnswerJev
    end

    ToSdkQuestionOpenAI --> RawOpenAI
    RawOpenAI --> FromSdkAnswerOpenAI
    ToSdkQuestionJev --> RawJev
    RawJev --> FromSdkAnswerJev
```

Sources: `[src/agentscope/classifier/_openai/_model.py:30-177](), [src/agentscope/classifier/_jev/_model.py:26-170]()`

---

## 5. Model Router Integration (`ModelRouterMiddleware`)

The classifier subsystem powers dynamic model selection via `ModelRouterMiddleware` located in `[src/agentscope/middleware/_model_router.py:37-158]()`. 

When an agent processes a user message, `ModelRouterMiddleware` intercepts the reply workflow in `on_reply`, extracts the latest user text, and queries either a `ClassifierModelBase` instance (or a fallback chat model using structured output) with a `ChoiceQuestion` built from registered `ChatModelCandidate` descriptions `[src/agentscope/middleware/_model_router.py:67-71](), [src/agentscope/middleware/_model_router.py:84-111]()`.

The selected model name is cached in `agent.state.middle_context` for the duration of the reply (preserving model consistency across multi-step interactions like HITL confirmations) and automatically restored afterwards `[src/agentscope/middleware/_model_router.py:90-111]()`.

### Model Router Data Flow & Classifier Integration
```mermaid
graph TD
    subgraph "agentscope.middleware"
        ModelRouterMiddleware["ModelRouterMiddleware"]
        ChatModelCandidate["ChatModelCandidate"]
    end

    subgraph "agentscope.classifier"
        ClassifierModelBase["ClassifierModelBase"]
        ChoiceQuestion["ChoiceQuestion"]
    end

    subgraph "agentscope.agent"
        Agent["Agent"]
    end

    UserInput["UserMsg Text"] --> ModelRouterMiddleware
    ModelRouterMiddleware -- "creates" --> ChoiceQuestion
    ChoiceQuestion --> ClassifierModelBase
    ClassifierModelBase -- "ChoiceAnswer" --> ModelRouterMiddleware
    ModelRouterMiddleware -- "swaps agent.model" --> Agent
```

Sources: `[src/agentscope/middleware/_model_router.py:23-158](), [tests/middleware_model_router_test.py:11-186]()`

---

# Page: Speech Recognition (ASR) Models

# Speech Recognition (ASR) Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agentscope/asr/__init__.py](src/agentscope/asr/__init__.py)
- [src/agentscope/asr/_asr_base.py](src/agentscope/asr/_asr_base.py)
- [src/agentscope/asr/_asr_model_card.py](src/agentscope/asr/_asr_model_card.py)
- [src/agentscope/asr/_asr_response.py](src/agentscope/asr/_asr_response.py)
- [src/agentscope/asr/_openai/__init__.py](src/agentscope/asr/_openai/__init__.py)
- [src/agentscope/asr/_openai/_model.py](src/agentscope/asr/_openai/_model.py)
- [src/agentscope/asr/_openai/_models/gpt-4o-mini-transcribe.yaml](src/agentscope/asr/_openai/_models/gpt-4o-mini-transcribe.yaml)
- [src/agentscope/asr/_openai/_models/gpt-4o-transcribe.yaml](src/agentscope/asr/_openai/_models/gpt-4o-transcribe.yaml)
- [src/agentscope/credential/_base.py](src/agentscope/credential/_base.py)
- [tests/asr_openai_test.py](tests/asr_openai_test.py)

</details>



## Purpose and Scope

This section covers the Automatic Speech Recognition (ASR) subsystem in AgentScope located under `src/agentscope/asr` [src/agentscope/asr/__init__.py:1-17](). The ASR module provides a unified abstraction layer for both batch audio file transcription and realtime streaming audio processing. It defines core base interfaces such as `ASRModelBase` [src/agentscope/asr/_asr_base.py:19-30](), structured output containers like `ASRResponse` [src/agentscope/asr/_asr_response.py:13-35](), metadata management via `ASRModelCard` [src/agentscope/asr/_asr_model_card.py:10-47](), and concrete provider implementations such as OpenAI's transcription API along with credential wiring.

Sources: [src/agentscope/asr/__init__.py:1-17](), [src/agentscope/asr/_asr_base.py:19-30](), [src/agentscope/asr/_asr_response.py:13-35](), [src/agentscope/asr/_asr_model_card.py:10-47]()

---

## Core ASR Architecture and Base Classes

The ASR subsystem defines a common contract for speech-to-text models, supporting both batch transcription and asynchronous realtime streaming.

### `ASRModelBase`

`ASRModelBase` serves as the abstract base class for all ASR model implementations [src/agentscope/asr/_asr_base.py:19-30](). It handles initialization of credentials, model identifiers, and provider-specific parameters, while standardizing the asynchronous context manager interface (`__aenter__` and `__aexit__`) for realtime models [src/agentscope/asr/_asr_base.py:51-109]().

- **Batch Models**: Transcribe complete audio files by overriding and invoking `transcribe(audio, filename, **kwargs)` directly [src/agentscope/asr/_asr_base.py:22-25]() [src/agentscope/asr/_asr_base.py:59-64]().
- **Realtime Models**: Set `realtime = True`, override `connect()`, `close()`, and `push()`, and manage incremental audio streaming within an `async with` block [src/agentscope/asr/_asr_base.py:27-30]() [src/agentscope/asr/_asr_base.py:82-127]().

### `ASRResponse`

The `ASRResponse` dataclass standardizes the output returned by transcription models [src/agentscope/asr/_asr_response.py:13-35](). It inherits from `DictMixin` and includes fields for the transcribed `TextBlock` content, a unique response ID, a creation timestamp, type discriminator (`asr`), metadata dictionaries, and an `is_last` boolean flag indicating the end of a streaming transcription session [src/agentscope/asr/_asr_response.py:14-35]().

### `ASRModelCard`

Model metadata is managed via `ASRModelCard`, which parses YAML configuration files alongside provider parameter schemas to expose model capabilities (`input_types`, `output_types`, `realtime`) [src/agentscope/asr/_asr_model_card.py:10-63](). The `list_models()` class method on `ASRModelBase` automatically discovers and validates matching YAML files in provider-specific directories [src/agentscope/asr/_asr_base.py:161-198]().

### Diagram: ASR Lifecycle & Code Entity Mapping

```mermaid
graph TD
    UserAudio["UserAudioInput"] --> ASRModelBase["src/agentscope/asr/_asr_base.py:ASRModelBase"]
    ASRModelBase --> AsyncCtx["__aenter__ / __aexit__"]
    AsyncCtx -->|BatchMode| TranscribeMethod["transcribe()"]
    AsyncCtx -->|RealtimeMode| RealtimeFlow["connect() -> push() -> transcribe() -> close()"]
    TranscribeMethod --> ASRResponse["src/agentscope/asr/_asr_response.py:ASRResponse"]
    RealtimeFlow --> ASRResponse
    ASRResponse --> StructuredOutput["StructuredOutputDict"]

    subgraph ASRSubsystem ["ASR Subsystem"]
        ASRModelBase
        AsyncCtx
        TranscribeMethod
        RealtimeFlow
        ASRResponse
    end
```

Sources: [src/agentscope/asr/_asr_base.py:19-198](), [src/agentscope/asr/_asr_response.py:13-35](), [src/agentscope/asr/_asr_model_card.py:10-63]()

---

## OpenAI ASR Implementation

The OpenAI provider implementation resides in `src/agentscope/asr/_openai/_model.py` [src/agentscope/asr/_openai/_model.py:1-72]() and integrates with the OpenAI Python SDK's asynchronous client (`openai.AsyncClient`) [src/agentscope/asr/_openai/_model.py:43-49]().

### `OpenAIASRModel`

`OpenAIASRModel` inherits from `ASRModelBase` and targets OpenAI's Audio Transcriptions API (`audio.transcriptions.create`) [src/agentscope/asr/_openai/_model.py:14-72]().

- **Parameters**: Supports optional query options like ISO-639-1 `language` codes and text `prompt` guidance via the nested `Parameters` Pydantic model [src/agentscope/asr/_openai/_model.py:17-28]().
- **Transcribe Execution**: Validates non-empty input bytes and filenames, merges default parameters with caller overrides, and wraps the resulting string in an `ASRResponse` containing a `TextBlock` [src/agentscope/asr/_openai/_model.py:51-72]().

```python
# Example usage pattern for OpenAIASRModel
from agentscope.asr import OpenAIASRModel
from agentscope.credential import OpenAICredential

credential = OpenAICredential(api_key="your-api-key")
model = OpenAIASRModel(credential=credential, model="gpt-4o-mini-transcribe")

# Batch transcription
response = await model.transcribe(audio=audio_bytes, filename="speech.wav")
```

### Model Card Configurations

OpenAI ASR models define their capabilities in YAML card files:
- `gpt-4o-transcribe.yaml`: Supports standard audio input formats (`audio/flac`, `audio/mpeg`, `audio/mp4`, `audio/ogg`, `audio/wav`, `audio/webm`) [src/agentscope/asr/_openai/_models/gpt-4o-transcribe.yaml:1-9]().
- `gpt-4o-mini-transcribe.yaml`: Supports the same set of audio input types for lighter-weight batch transcription tasks [src/agentscope/asr/_openai/_models/gpt-4o-mini-transcribe.yaml:1-9]().

Sources: [src/agentscope/asr/_openai/_model.py:1-72](), [src/agentscope/asr/_openai/_models/gpt-4o-transcribe.yaml:1-9](), [src/agentscope/asr/_openai/_models/gpt-4o-mini-transcribe.yaml:1-9]()

---

## Credential Wiring & Provider Integration

Credentials tie authentication parameters to concrete ASR model implementations. The base credential class `CredentialBase` defines extension hooks for ASR models [src/agentscope/credential/_base.py:82-93]().

### `OpenAICredential` Integration

`OpenAICredential` overrides credential discovery hooks to expose OpenAI ASR model classes and list available model cards via `get_asr_model_classes()` and `list_asr_models()`.

### Diagram: Credential to ASR Model Code Mapping

```mermaid
graph TD
    CredentialBase["src/agentscope/credential/_base.py:CredentialBase"] --> OpenAICredential["OpenAICredential"]
    OpenAICredential -->|get_asr_model_classes| OpenAIASRModel["src/agentscope/asr/_openai/_model.py:OpenAIASRModel"]
    OpenAICredential -->|list_asr_models| ASRModelCard["src/agentscope/asr/_asr_model_card.py:ASRModelCard"]
    OpenAIASRModel --> ASRModelBase["src/agentscope/asr/_asr_base.py:ASRModelBase"]
    ASRModelCard --> FromYaml["ASRModelCard.from_yaml()"]
    FromYaml --> YamlFiles["YAML Card Configs"]
    OpenAIASRModel --> OpenAIAsyncClient["openai.AsyncClient"]
```

Sources: [src/agentscope/credential/_base.py:1-93](), [src/agentscope/asr/_openai/_model.py:43-72]()

---

# Page: Tool System

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agentscope/tool/__init__.py](src/agentscope/tool/__init__.py)
- [src/agentscope/tool/_builtin/__init__.py](src/agentscope/tool/_builtin/__init__.py)
- [src/agentscope/tool/_builtin/_ask_user.py](src/agentscope/tool/_builtin/_ask_user.py)
- [src/agentscope/tool/_builtin/_meta.py](src/agentscope/tool/_builtin/_meta.py)
- [src/agentscope/tool/_builtin/_skill.py](src/agentscope/tool/_builtin/_skill.py)
- [tests/ask_user_tool_test.py](tests/ask_user_tool_test.py)

</details>



## Purpose and Scope
This page provides an overview of the AgentScope tool system, which offers a unified framework for extending agent capabilities through Python functions, the Model Context Protocol (MCP), and multi-step skills. It manages tool lifecycles, automatically generates JSON schemas for Large Language Models (LLMs), and orchestrates secure execution across local and sandboxed environments.

As a parent overview page, this document outlines the high-level architecture of the tool system. For in-depth technical details, refer to the child pages linked at the bottom.

Sources: [src/agentscope/tool/__init__.py:1-70]()

---

## Architecture Overview

The system is centered around the `Toolkit` class (`[src/agentscope/tool/__init__.py:6]`), which acts as a container and manager for all executable extensions. Tools are organized into `ToolGroup` instances (`[src/agentscope/tool/__init__.py:33]`), enabling agents to dynamically activate or deactivate sets of capabilities during conversation threads.

### Bridging Natural Language and Code
The following diagram illustrates how natural language tool calls from an LLM are resolved into executable code entities within the AgentScope SDK.

**Tool Execution Pipeline**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    A["LLMOutput"] -- "JSONToolCall" --> B["ToolCallBlock"]
    end

    subgraph "CodeEntitySpace"
    B -- "name_and_input" --> C["Toolkit.call_tool"]
    C -- "Lookup" --> D["RegisteredTool"]
    D -- "Execute" --> E["ToolBase.call"]
    
        subgraph "ToolAdapters"
        E --> F["FunctionTool"]
        E --> G["MCPTool"]
        end
        
    F -- "Invoke" --> H["PythonFunction"]
    G -- "Request" --> I["MCPClientSession"]
    end

    H -- "Result" --> J["ToolChunk_or_ToolResponse"]
    I -- "Result" --> J
    J -- "StructuredContent" --> K["LLMObservation"]
```
Sources: [src/agentscope/tool/__init__.py:4-8](), [src/agentscope/tool/__init__.py:33]()

---

## Core Components

### Toolkit & Tool Groups
The `Toolkit` (`[src/agentscope/tool/__init__.py:6]`) is the primary interface for managing tools. It supports registering `ToolBase` implementations (`[src/agentscope/tool/__init__.py:7]`), automatically producing JSON schemas, and supporting dynamic control using the `ResetTools` meta-tool (`[src/agentscope/tool/_builtin/_meta.py:21-41]`).

For details on schema aggregation, argument repair, and group management, see [Toolkit & Tool Groups](#4.1).

Sources: [src/agentscope/tool/__init__.py:6-7](), [src/agentscope/tool/_builtin/_meta.py:21-41]()

### Tool Base & Responses
All tools inherit from `ToolBase` (`[src/agentscope/tool/__init__.py:7]`). Execution results are encapsulated in structured formats such as `ToolChunk` (`[src/agentscope/tool/__init__.py:5]`) for streaming execution and `ToolResponse` (`[src/agentscope/tool/__init__.py:5]`) for final aggregated results.

Sources: [src/agentscope/tool/__init__.py:5](), [src/agentscope/tool/__init__.py:7]()

---

## Extensions and Integration

### Built-in Tools
AgentScope provides a suite of filesystem and shell tools backed by `BackendBase` abstractions (`[src/agentscope/tool/__init__.py:22]`), including `Bash` (`[src/agentscope/tool/__init__.py:15]`) and `PowerShell` (`[src/agentscope/tool/__init__.py:16]`) support, filesystem utilities like `Read`, `Write`, `Edit`, `Grep`, and `Glob` (`[src/agentscope/tool/__init__.py:17-21]`), and meta-tools like `ResetTools` (`[src/agentscope/tool/_builtin/_meta.py:21-41]`) and `SkillViewer` (`[src/agentscope/tool/_builtin/_skill.py:18-62]`). The `AskUser` tool (`[src/agentscope/tool/_builtin/_ask_user.py:166-193]`) is a built-in external tool for human-in-the-loop interactions.

For details on backends, file cache states, and platform differences, see [Built-in Tools](#4.2).

Sources: [src/agentscope/tool/__init__.py:9-26](), [src/agentscope/tool/_builtin/_meta.py:21-41](), [src/agentscope/tool/_builtin/_skill.py:18-62](), [src/agentscope/tool/_builtin/_ask_user.py:166-193]()

### MCP Integration
The Model Context Protocol (MCP) allows agents to connect to external tool servers. AgentScope's `MCPTool` adapter maps MCP tool definitions to the internal `ToolBase` interface (`[src/agentscope/tool/__init__.py:8]`), supporting both stateful and stateless connections.

For protocol details, workspace MCP management, and the MCP Hub, see [MCP (Model Context Protocol) Integration](#4.3).

Sources: [src/agentscope/tool/__init__.py:8]()

### Skills
Skills are high-level capabilities defined by instructions and resource requirements. Agents use the `SkillViewer` tool (`[src/agentscope/tool/_builtin/_skill.py:18-62]`) to read skill instructions, while loading is managed via `ToolGroup` bindings (`[src/agentscope/tool/__init__.py:33]`).

For skill formats, loading logic, and the Skill Hub, see [Skills](#4.4).

Sources: [src/agentscope/tool/__init__.py:33](), [src/agentscope/tool/_builtin/_skill.py:18-62]()

---

## Entity Relationship

The following diagram maps code entities and their containment hierarchy within the SDK tool architecture, bridging system architecture to class structures.

**System Entity Mapping**
```mermaid
classDiagram
    class Toolkit {
        +list tool_groups
        +call_tool()
        +get_tool_schemas()
    }
    class ToolGroup {
        +str name
        +list tools
        +list skills_or_loaders
    }
    class ToolBase {
        <<abstract>>
        +call()
        +check_permissions()
    }
    class RegisteredTool {
        +ToolBase tool
    }

    Toolkit "1" *-- "n" ToolGroup
    Toolkit "1" *-- "n" RegisteredTool
    ToolGroup "1" *-- "n" ToolBase
    RegisteredTool "1" o-- "1" ToolBase
```
Sources: [src/agentscope/tool/__init__.py:4-8](), [src/agentscope/tool/__init__.py:33]()

---

## Child Pages
- [Toolkit & Tool Groups](#4.1) — Toolkit internals: group activation, get_tool_schemas, call_tool pipeline, FunctionTool/MCPTool adapters, ToolChunk/ToolResponse aggregation, schema generation, argument repair, and the ResetTools meta-tool.
- [Built-in Tools](#4.2) — All built-in filesystem and shell tools: Bash, PowerShell, Read, Write, Edit, Grep, Glob. Covers backend abstraction, file cache state, permission integration, and platform differences.
- [MCP (Model Context Protocol) Integration](#4.3) — How AgentScope integrates with MCP servers: MCPClient, stateful vs. stateless connections, MCPTool adapter, MCP gateway, workspace MCP management, and the MCP Hub.
- [Skills](#4.4) — What skills are, how they differ from tools, the SKILL.md format with frontmatter, SkillLoaderBase, LocalSkillLoader, SkillViewer tool, skill instructions in the system prompt, and the Skill Hub (ClawHub).

---

# Page: Toolkit & Tool Groups

# Toolkit & Tool Groups

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agentscope/_utils/_common.py](src/agentscope/_utils/_common.py)
- [src/agentscope/mcp/_mcp_client.py](src/agentscope/mcp/_mcp_client.py)
- [src/agentscope/skill/_local_loader.py](src/agentscope/skill/_local_loader.py)
- [src/agentscope/tool/_adapters.py](src/agentscope/tool/_adapters.py)
- [src/agentscope/tool/_response.py](src/agentscope/tool/_response.py)
- [src/agentscope/tool/_tool_group.py](src/agentscope/tool/_tool_group.py)
- [src/agentscope/tool/_toolkit.py](src/agentscope/tool/_toolkit.py)
- [src/agentscope/tool/_types.py](src/agentscope/tool/_types.py)
- [src/agentscope/tool/_utils.py](src/agentscope/tool/_utils.py)
- [tests/agent_structured_output_test.py](tests/agent_structured_output_test.py)
- [tests/mcp_client_reconnect_test.py](tests/mcp_client_reconnect_test.py)
- [tests/mcp_runtime_headers_test.py](tests/mcp_runtime_headers_test.py)
- [tests/mcp_sse_client_test.py](tests/mcp_sse_client_test.py)
- [tests/mcp_streamable_http_client_test.py](tests/mcp_streamable_http_client_test.py)
- [tests/mcp_tool_result_test.py](tests/mcp_tool_result_test.py)
- [tests/skill_loader_test.py](tests/skill_loader_test.py)
- [tests/tool_argument_repair_test.py](tests/tool_argument_repair_test.py)
- [tests/tool_group_ownership_test.py](tests/tool_group_ownership_test.py)
- [tests/tool_lazy_annotations_test.py](tests/tool_lazy_annotations_test.py)
- [tests/toolkit_skill_test.py](tests/toolkit_skill_test.py)
- [tests/toolkit_test.py](tests/toolkit_test.py)

</details>



The purpose of this page is to provide a complete technical reference for the AgentScope tool system internals, covering `Toolkit` coordination [src/agentscope/tool/_toolkit.py:66-86](), `ToolGroup` management, schema generation, adapters (`FunctionTool` [src/agentscope/tool/_adapters.py:39-56]() and `MCPTool`), execution pipelines (`call_tool`), argument repair, tool response aggregation [src/agentscope/tool/_response.py:51-73](), and built-in meta-tools (`ResetTools` and `SkillViewer`) [src/agentscope/tool/_toolkit.py:156-169]().

---

## Toolkit Architecture

The `Toolkit` is the central registry and execution engine for tools in AgentScope. It manages the lifecycle of tool functions, MCP (Model Context Protocol) clients, and Agent Skills, providing a unified interface for LLMs to consume tool schemas and execute actions.

The `Toolkit` operates by organizing tools into `ToolGroup` objects. By default, every `Toolkit` contains a `"basic"` group [src/agentscope/tool/_toolkit.py:127-134](). Users can define additional groups to dynamically activate or deactivate sets of capabilities for an agent.

### Key Classes & Entities

| Entity | Description | Source |
| :--- | :--- | :--- |
| `Toolkit` | The main coordinator for tool registration, schema generation, and execution. | [src/agentscope/tool/_toolkit.py:66-86]() |
| `ToolGroup` | A logical container for tool objects, `Skill` objects, and `MCPClient` instances. | [src/agentscope/tool/_toolkit.py:38-38]() |
| `RegisteredTool` | A wrapper for tool base that handles schema transformation and Pydantic model extensions. | [src/agentscope/tool/_types.py:25-42]() |
| `FunctionTool` | Adapter class wrapping Python callables into `ToolBase`. | [src/agentscope/tool/_adapters.py:39-56]() |

Sources: [src/agentscope/tool/_toolkit.py:66-86](), [src/agentscope/tool/_types.py:25-42](), [src/agentscope/tool/_adapters.py:39-56]()

### Data Flow: Schema to Execution

The following diagram illustrates how tools move from code definitions to LLM-consumable schemas and back to execution results, bridging natural language reasoning with concrete code entities.

**Diagram: Tool Schema and Execution Pipeline**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        LLM["LLMReasoning"]
        Schema["JSONSchemas Toolkit.get_tool_schemas"]
        CallBlock["ToolCallBlock name input"]
    end

    subgraph "CodeEntitySpace"
        TK["Toolkit Toolkit"]
        TG["ToolGroup ToolGroup"]
        RT["RegisteredTool RegisteredTool"]
        Adapter["FunctionTool / MCPTool"]
        Pipeline["Toolkit.call_tool Pipeline"]
    end

    TK -->|"aggregates"| TG
    TG -->|"contains"| RT
    RT -->|"transforms"| Schema
    Schema -->|"consumed by"| LLM
    LLM -->|"generates"| CallBlock
    CallBlock -->|"processed by"| Pipeline
    Pipeline -->|"dispatches to"| Adapter
    Adapter -->|"returns"| ToolChunk["ToolChunk / ToolResponse"]
    ToolChunk -->|"formatted for"| LLM
```
Sources: [src/agentscope/tool/_toolkit.py:66-174](), [src/agentscope/tool/_adapters.py:39-176](), [src/agentscope/tool/_response.py:28-73]()

---

## Tool Registration & Adapters

AgentScope uses adapters to normalize different tool types into a common interface.

### FunctionTool
Wraps standard Python functions into tool compliance via `FunctionTool` [src/agentscope/tool/_adapters.py:39-56](). It automatically parses docstrings to generate JSON schemas using `_extract_func_description` [src/agentscope/tool/_utils.py:163-182]() and `_extract_input_schema` [src/agentscope/tool/_utils.py:194-216](). It handles both synchronous and asynchronous functions, including those that return generators or async generators [src/agentscope/tool/_adapters.py:140-176](), normalizing their output into `ToolChunk` sequences.

### MCPTool & MCPClient
Integrates with Model Context Protocol (MCP) servers via `MCPClient` [src/agentscope/mcp/_mcp_client.py:32-78]() and `MCPTool`. It handles translation between MCP's internal result format and AgentScope's `ToolChunk` format [src/agentscope/mcp/_mcp_client.py:25-30](). It supports both stateful persistent sessions (required for STDIO transports) and stateless ephemeral connections over HTTP [src/agentscope/mcp/_mcp_client.py:97-104]().

### Schema Generation & $defs Preservation
When generating schemas, the `Toolkit` preserves nested Pydantic models by merging `$defs` from extended models into the final JSON schema [src/agentscope/tool/_utils.py:151-160](). Titles are automatically stripped from schemas via `_remove_title_field` [src/agentscope/tool/_utils.py:127-160]() to reduce LLM token noise.

Sources: [src/agentscope/tool/_adapters.py:39-176](), [src/agentscope/mcp/_mcp_client.py:32-124](), [src/agentscope/tool/_utils.py:127-216]()

---

## Execution Pipeline (`call_tool`) & Argument Repair

The execution pipeline manages the lifecycle of invoking tools and processing arguments.

1. **Resolution**: The `Toolkit` searches for the requested tool by name across all activated `ToolGroup`s. If not found or inactive, it raises `ToolNotFoundError` or `ToolGroupInactiveError` [src/agentscope/tool/_toolkit.py:27-31]().
2. **Argument Repair**: Malformed JSON strings or incorrect argument types generated by the LLM are repaired using `_json_loads_with_repair` [src/agentscope/_utils/_common.py:95-123]() guided by the tool's input schema.
3. **State Injection**: If the tool requires state (`is_state_injected = True`), the `AgentState` is injected into the call.
4. **Aggregation**: The pipeline yields `ToolChunk` objects during execution and aggregates them into a final `ToolResponse` [src/agentscope/tool/_response.py:51-73]().

### ToolChunk and ToolResponse Aggregation
Tools can stream results using `ToolChunk` [src/agentscope/tool/_response.py:28-49](). The `ToolResponse.append_chunk` method handles the merging logic [src/agentscope/tool/_response.py:74-131]():
* **TextBlocks**: Appended to existing text content [src/agentscope/tool/_response.py:89-93]().
* **DataBlocks (Base64)**: Merged using `_merge_base64_chunks` to avoid corrupting padding when combining multiple base64 fragments [src/agentscope/tool/_response.py:13-25](), [src/agentscope/tool/_response.py:101-106]().
* **State**: Final state transitions from `RUNNING` to `SUCCESS`, `ERROR`, `DENIED`, or `INTERRUPTED` based on chunks received [src/agentscope/tool/_response.py:136-148]().

Sources: [src/agentscope/tool/_toolkit.py:66-174](), [src/agentscope/_utils/_common.py:95-123](), [src/agentscope/tool/_response.py:28-148]()

---

## Meta-Tools & Group Management

The `Toolkit` includes built-in meta-tools to allow agents to manage their own tool environment.

### ResetTools
A meta-tool (`ResetTools`) that allows the agent to activate or deactivate specific `ToolGroup`s dynamically [src/agentscope/tool/_toolkit.py:156-163](). When invoked, it updates the activated groups and generates dynamic input schemas based on available group configurations.

**Diagram: ToolGroup Activation Flow**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Agent["Agent Agent"]
        NL["ToolInstructionCall"]
    end

    subgraph "CodeEntitySpace"
        TK["Toolkit Toolkit"]
        RT["ResetTools ResetTools"]
        AS["AgentState AgentState"]
        TG_A["ToolGroup Active"]
        TG_B["ToolGroup Inactive"]
    end

    Agent -->|"invokes"| RT
    RT -->|"updates"| AS
    AS -->|"filters"| TK
    TK -->|"activates"| TG_B
    TK -->|"deactivates"| TG_A
    Agent -->|"Toolkit.get_tool_schemas"| TK
    TK -->|"returns schemas from"| TG_B
```
Sources: [src/agentscope/tool/_toolkit.py:66-164](), [src/agentscope/state.py:1-1]()

### SkillViewer
Since Agent Skills are not tools but rather complex instructions, the `SkillViewer` tool allows agents to read the full instructions of a registered skill [src/agentscope/tool/_toolkit.py:165-169](). The `Toolkit` provides a `_get_available_skills` method to the viewer to ensure it only accesses skills within currently activated groups.

Sources: [src/agentscope/tool/_toolkit.py:51-63](), [src/agentscope/tool/_toolkit.py:165-169]()

---

# Page: Built-in Tools

# Built-in Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/web_ui/frontend/src/api/workspace.ts](examples/web_ui/frontend/src/api/workspace.ts)
- [src/agentscope/app/_router/_schema/_workspace.py](src/agentscope/app/_router/_schema/_workspace.py)
- [src/agentscope/app/_service/_download_token.py](src/agentscope/app/_service/_download_token.py)
- [src/agentscope/middleware/_budget.py](src/agentscope/middleware/_budget.py)
- [src/agentscope/state/_state.py](src/agentscope/state/_state.py)
- [src/agentscope/tool/_builtin/_backend.py](src/agentscope/tool/_builtin/_backend.py)
- [src/agentscope/tool/_builtin/_edit.py](src/agentscope/tool/_builtin/_edit.py)
- [src/agentscope/tool/_builtin/_glob.py](src/agentscope/tool/_builtin/_glob.py)
- [src/agentscope/tool/_builtin/_grep.py](src/agentscope/tool/_builtin/_grep.py)
- [src/agentscope/tool/_builtin/_powershell.py](src/agentscope/tool/_builtin/_powershell.py)
- [src/agentscope/tool/_builtin/_read.py](src/agentscope/tool/_builtin/_read.py)
- [src/agentscope/tool/_builtin/_scripts/_glob_helper.py](src/agentscope/tool/_builtin/_scripts/_glob_helper.py)
- [src/agentscope/tool/_builtin/_write.py](src/agentscope/tool/_builtin/_write.py)
- [src/agentscope/tool/_constants.py](src/agentscope/tool/_constants.py)
- [src/agentscope/tool/_task/_update_task.py](src/agentscope/tool/_task/_update_task.py)
- [tests/backend_local_test.py](tests/backend_local_test.py)
- [tests/builtin_edit_test.py](tests/builtin_edit_test.py)
- [tests/builtin_file_cache_test.py](tests/builtin_file_cache_test.py)
- [tests/builtin_glob_test.py](tests/builtin_glob_test.py)
- [tests/builtin_grep_test.py](tests/builtin_grep_test.py)
- [tests/builtin_powershell_test.py](tests/builtin_powershell_test.py)
- [tests/builtin_read_test.py](tests/builtin_read_test.py)
- [tests/builtin_write_test.py](tests/builtin_write_test.py)
- [tests/middleware_budget_test.py](tests/middleware_budget_test.py)
- [tests/service_chat_middleware_factory_test.py](tests/service_chat_middleware_factory_test.py)
- [tests/service_workspace_files_test.py](tests/service_workspace_files_test.py)
- [tests/task_tool_test.py](tests/task_tool_test.py)

</details>



## Purpose and Scope
This page details the implementation, architecture, and operational semantics of AgentScope's built-in tools (`Bash`, `PowerShell`, `Read`, `Write`, `Edit`, `Grep`, `Glob`, `AskUser`, and task tools). It covers the backend abstraction layer (`BackendBase`), runtime file cache state and validation mechanisms, shell command parsing, and permission engine integration.

Sources: `[src/agentscope/tool/_builtin/_bash.py:25-33]`, `[src/agentscope/tool/_builtin/_read.py:82-96]`, `[src/agentscope/tool/_builtin/_write.py:26-36]`, `[src/agentscope/tool/_builtin/_edit.py:25-47]`, `[src/agentscope/tool/_builtin/_grep.py:39-45]`, `[src/agentscope/tool/_builtin/_glob.py:45-52]()`.

---

## Tool Suite Overview

The built-in tools provide controlled, secure access to execution environments. They reside in `src/agentscope/tool/_builtin/` and are exposed to the toolkit ecosystem.

| Tool | Class Name | Purpose | Code Reference |
| :--- | :--- | :--- | :--- |
| **Bash** | `Bash` | Executes bash commands with a persistent working directory across calls. | `[src/agentscope/tool/_builtin/_bash.py:25-33]()` |
| **PowerShell** | `PowerShell` | Executes PowerShell commands on Windows environments. | `[src/agentscope/tool/__init__.py:60-60]()` |
| **Read** | `Read` | Reads file content with line numbering, ranges, and multimodal data extraction. | `[src/agentscope/tool/_builtin/_read.py:82-96]()` |
| **Write** | `Write` | Overwrites or creates files on the filesystem with safety checks. | `[src/agentscope/tool/_builtin/_write.py:26-36]()` |
| **Edit** | `Edit` | Performs exact string replacements (search-and-replace) with uniqueness guarantees. | `[src/agentscope/tool/_builtin/_edit.py:25-47]()` |
| **Grep** | `Grep` | High-performance content search wrapping `ripgrep`. | `[src/agentscope/tool/_builtin/_grep.py:39-45]()` |
| **Glob** | `Glob` | File and directory discovery using fast glob pattern matching. | `[src/agentscope/tool/_builtin/_glob.py:45-52]()` |
| **AskUser** | `AskUser` | Collects structured input, clarifications, or approvals from the human user. | `[src/agentscope/tool/__init__.py:27-32]()` |

Sources: `[src/agentscope/tool/_builtin/_bash.py:25-33]`, `[src/agentscope/tool/__init__.py:60-60]`, `[src/agentscope/tool/_builtin/_read.py:82-96]`, `[src/agentscope/tool/_builtin/_write.py:26-36]`, `[src/agentscope/tool/_builtin/_edit.py:25-47]`, `[src/agentscope/tool/_builtin/_grep.py:39-45]`, `[src/agentscope/tool/_builtin/_glob.py:45-52]`, `[src/agentscope/tool/__init__.py:27-32]()`.

---

## Backend Abstraction (`BackendBase`)

To ensure execution portability across local, Docker, and sandboxed runtimes, all built-in tools interact with the environment via `BackendBase` (`[src/agentscope/tool/_builtin/_backend.py:138-147]()`). 

Every backend implements three core abstract primitives:
1. `exec_shell`: Executes a command program from an `argv` list without an implicit shell wrapper `[src/agentscope/tool/_builtin/_backend.py:11-12]()`.
2. `read_file`: Reads raw bytes from a target path `[src/agentscope/tool/_builtin/_backend.py:13-13]()`.
3. `write_file`: Writes raw bytes to a target path `[src/agentscope/tool/_builtin/_backend.py:14-14]()`.

Secondary filesystem operations (`file_exists`, `is_dir`, `list_dir`, `stat_mtime`) are derived on `BackendBase` or overridden natively by subclasses like `LocalBackend` using `os.*` and `asyncio` subprocesses `[src/agentscope/tool/_builtin/_backend.py:16-26]()`.

Title: "Read Tool Execution Flow from Natural Language to System Code"
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL["UserOrAgentRequest:ReadTargetFile"] --> TCB["agentscope.message.ToolCallBlock"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        TCB --> ReadTool["agentscope.tool.Read"]
        ReadTool --> Backend["agentscope.tool._builtin._backend.LocalBackend.read_file()"]
        Backend --> FS["Filesystem / Disk"]
        FS --> Backend
        Backend --> ReadTool
        ReadTool --> Cache["agentscope.state.AgentState.tool_context.read_file_cache"]
        ReadTool --> Result["agentscope.message.ToolResultBlock"]
    end
```

Sources: `[src/agentscope/tool/_builtin/_backend.py:4-33]`, `[src/agentscope/tool/_builtin/_backend.py:138-177]`, `[src/agentscope/tool/_builtin/_read.py:82-175]()`.

---

## File Cache State & Integrity

AgentScope maintains file reading and modification state across tool executions using runtime context structures (`AgentState` and tool context).

### Read Cache and Validation
- **Read Cache:** When files are read via `Read`, their lines, modification timestamps (`mtime`), and byte sizes are cached in `agent.state.tool_context.read_file_cache` `[src/agentscope/state/_state.py:32-40]()`.
- **LRU Eviction:** The cache enforces `max_cache_files` and `max_cache_bytes` limits, evicting the oldest entries when thresholds are exceeded `[src/agentscope/state/_state.py:132-153]()`.
- **Read-Before-Write/Edit Enforcement:** Tools like `Write` and `Edit` enforce that an existing file must be read into the agent's context prior to modification, preventing blind overwrites `[src/agentscope/tool/_builtin/_edit.py:35-37]`, `[src/agentscope/tool/_builtin/_write.py:36-37]()`.
- **Cache Invalidation:** If a file is modified externally or deleted after being read, subsequent edit or write operations detect the `mtime` mismatch or missing path and raise an error `[src/agentscope/state/_state.py:67-88]`, `[tests/builtin_file_cache_test.py:146-197]()`.

Title: "Edit Tool Validation and Execution Flow from Natural Language to Code"
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL["UserOrAgentRequest:EditFileContents"] --> TCB["agentscope.message.ToolCallBlock"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        TCB --> EditTool["agentscope.tool.Edit"]
        EditTool --> StateCheck["agentscope.state.AgentState.tool_context.read_file_cache"]
        StateCheck --> Validate["agentscope.tool._builtin._edit.Edit.check_permissions"]
        Validate --> Backend["agentscope.tool._builtin._backend.LocalBackend.write_file()"]
        Backend --> FS["Filesystem"]
        FS --> EditTool
        EditTool --> Res["agentscope.message.ToolResultBlock"]
    end
```

Sources: `[src/agentscope/state/_state.py:32-153]`, `[src/agentscope/tool/_builtin/_edit.py:25-48]`, `[src/agentscope/tool/_builtin/_write.py:26-41]`, `[src/agentscope/tool/_builtin/_backend.py:138-177]`, `[tests/builtin_file_cache_test.py:14-197]()`.

---

## Shell Tools: Bash & PowerShell

The `Bash` and `PowerShell` tools execute arbitrary command-line instructions while maintaining a persistent working directory (`cwd`) across calls `[src/agentscope/tool/_builtin/_bash.py:33-144]()`.

- **Platform Handling:** On Windows hosts, `LocalBackend` configures subprocess creation flags (`creationflags=0x08000000`) to suppress popup console windows `[tests/builtin_bash_test.py:36-42]()`. Shell wrappers resolve to `cmd /c` on Windows and `/bin/sh -c` on Unix `[tests/builtin_bash_test.py:68-76]()`.
- **Newline Normalization:** The `_normalize_newlines` utility standardizes Windows (`\r\n`) and classic Mac (`\r`) carriage returns into POSIX newlines (`\n`) to ensure consistent line-based text matching across operating systems `[src/agentscope/tool/_builtin/_backend.py:114-132]()`.

Sources: `[src/agentscope/tool/_builtin/_bash.py:25-144]`, `[src/agentscope/tool/_builtin/_backend.py:114-132]`, `[tests/builtin_bash_test.py:25-76]()`.

---

## Filesystem Tools

Filesystem tools offer structured operations that replace raw command-line utilities.

- **Read:** Formats outputs using `cat -n` style line numbering and extracts multimodal payloads (`DataBlock`) for supported image types and PDF document pages `[src/agentscope/tool/_builtin/_read.py:82-122]()`.
- **Write:** Overwrites or creates files, enforcing prior read validation on existing targets `[src/agentscope/tool/_builtin/_write.py:26-56]()`.
- **Edit:** Performs precise string matching and replacement, failing if `old_string` matches multiple locations unless `replace_all` is explicitly set to `True` `[src/agentscope/tool/_builtin/_edit.py:25-80]()`.
- **Grep:** Wraps `ripgrep` across output modes (`content`, `files_with_matches`, `count`) with built-in caps (`DEFAULT_HEAD_LIMIT = 250`) to avoid token flooding `[src/agentscope/tool/_builtin/_grep.py:39-151]()`.
- **Glob:** Executes fast pattern matching for file discovery using helper scripts deployed on the backend environment `[src/agentscope/tool/_builtin/_glob.py:45-91]()`.

Sources: `[src/agentscope/tool/_builtin/_read.py:82-122]`, `[src/agentscope/tool/_builtin/_write.py:26-56]`, `[src/agentscope/tool/_builtin/_edit.py:25-80]`, `[src/agentscope/tool/_builtin/_grep.py:39-151]`, `[src/agentscope/tool/_builtin/_glob.py:45-91]()`.

---

## Interactive & Task Tools: AskUser & Task Subsystem

- **AskUser:** Inherits from `ToolBase` with `is_external_tool = True`. Rather than executing locally, the agent yields an `AskUser` tool call event to the frontend client, presenting structured options or questions. Responses return via `ToolResultBlock` with structured answer records `[src/agentscope/tool/__init__.py:27-32]()`.
- **Task Tools:** Tools such as task creation (`_update_task.py`), retrieval, and updating allow agents to track complex work items, update task statuses, and maintain progress across multi-step execution graphs `[src/agentscope/tool/__init__.py:27-32]()`.

Sources: `[src/agentscope/tool/__init__.py:27-32]()`.

---

## Permission Integration

Built-in tools integrate with the `PermissionEngine` via `check_permissions` and `match_rule` hooks `[src/agentscope/tool/_builtin/_write.py:101-164]`, `[src/agentscope/tool/_builtin/_edit.py:124-178]()`.

- **Dangerous Path Checks:** Operations referencing sensitive system files (`DEFAULT_DANGEROUS_FILES`) or directories (`DEFAULT_DANGEROUS_DIRECTORIES`) trigger `bypass_immune` protection, forcing explicit user interactive confirmation even under bypass permission modes `[src/agentscope/tool/_builtin/_write.py:131-139]()`.
- **Mode-Based Behavior:** Under `ACCEPT_EDITS` or `DONT_ASK` permission modes, I/O actions inside designated working directories are automatically allowed without prompting `[src/agentscope/tool/_builtin/_write.py:145-157]`, `[src/agentscope/tool/_builtin/_edit.py:168-178]()`.
- **Rule Matching:** Tools implement `match_rule` to evaluate custom glob rules against target paths using `fnmatch` `[src/agentscope/tool/_builtin/_write.py:165-173]`, `[src/agentscope/tool/_builtin/_glob.py:150-187]()`.

Title: "Permission Check Flow for Write Tool"
```mermaid
graph TD
    subgraph PermissionEngine["agentscope.permission._engine.PermissionEngine"]
        PE["PermissionEngine.check_tool_permission()"] --> CT["agentscope.tool.Write.check_permissions"]
    end

    subgraph WriteToolPermissionLogic["Write Tool Permission Logic"]
        CT -- "Get file_path from tool_input" --> FP{file_path provided?}
        FP -- "No" --> PD_PASSTHROUGH["agentscope.permission.PermissionDecision(PASSTHROUGH)"]
        FP -- "Yes" --> DP{_is_dangerous_path(file_path)?}
        DP -- "Yes" --> PD_ASK["agentscope.permission.PermissionDecision(ASK, bypass_immune=True)"]
        DP -- "No" --> PM{context.mode in ACCEPT_EDITS, DONT_ASK?}
        PM -- "Yes" --> PIW{_path_in_allowed_working_path(file_path, context)?}
        PIW -- "Yes" --> PD_ALLOW["agentscope.permission.PermissionDecision(ALLOW)"]
        PIW -- "No" --> PD_PASSTHROUGH
        PM -- "No" --> PD_PASSTHROUGH
    end

    PD_PASSTHROUGH --> PE_RULE_CHECK["Check allow/deny rules"]
    PD_ASK --> PE_USER_PROMPT["Prompt user for approval"]
    PD_ALLOW --> PE_EXECUTE["Execute tool"]
```

Sources: `[src/agentscope/tool/_builtin/_write.py:101-173]`, `[src/agentscope/tool/_builtin/_edit.py:124-178]`, `[src/agentscope/tool/_builtin/_glob.py:150-187]`, `[src/agentscope/permission/_engine.py:1-50]()`.

---

# Page: MCP (Model Context Protocol) Integration

# MCP (Model Context Protocol) Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/web_ui/frontend/src/components/dialog/InstallMCPDialog.tsx](examples/web_ui/frontend/src/components/dialog/InstallMCPDialog.tsx)
- [src/agentscope/app/_router/_hub.py](src/agentscope/app/_router/_hub.py)
- [src/agentscope/app/_service/_mcp_render.py](src/agentscope/app/_service/_mcp_render.py)
- [src/agentscope/app/hub/_mcp/_github_hub.py](src/agentscope/app/hub/_mcp/_github_hub.py)
- [src/agentscope/mcp/_mcp_client.py](src/agentscope/mcp/_mcp_client.py)
- [src/agentscope/tool/_adapters.py](src/agentscope/tool/_adapters.py)
- [src/agentscope/tool/_response.py](src/agentscope/tool/_response.py)
- [src/agentscope/tool/_utils.py](src/agentscope/tool/_utils.py)
- [src/agentscope/workspace/_bubblewrap/__init__.py](src/agentscope/workspace/_bubblewrap/__init__.py)
- [src/agentscope/workspace/_bubblewrap/_bubblewrap_backend.py](src/agentscope/workspace/_bubblewrap/_bubblewrap_backend.py)
- [src/agentscope/workspace/_bubblewrap/_bubblewrap_workspace.py](src/agentscope/workspace/_bubblewrap/_bubblewrap_workspace.py)
- [src/agentscope/workspace/_bubblewrap/_constants.py](src/agentscope/workspace/_bubblewrap/_constants.py)
- [src/agentscope/workspace/_gateway_client.py](src/agentscope/workspace/_gateway_client.py)
- [src/agentscope/workspace/_gateway_shim.py](src/agentscope/workspace/_gateway_shim.py)
- [src/agentscope/workspace/_mcp_gateway/_mcp_gateway_app.py](src/agentscope/workspace/_mcp_gateway/_mcp_gateway_app.py)
- [tests/backend_bubblewrap_test.py](tests/backend_bubblewrap_test.py)
- [tests/hub_github_test.py](tests/hub_github_test.py)
- [tests/hub_router_test.py](tests/hub_router_test.py)
- [tests/mcp_client_reconnect_test.py](tests/mcp_client_reconnect_test.py)
- [tests/mcp_runtime_headers_test.py](tests/mcp_runtime_headers_test.py)
- [tests/mcp_sse_client_test.py](tests/mcp_sse_client_test.py)
- [tests/mcp_streamable_http_client_test.py](tests/mcp_streamable_http_client_test.py)
- [tests/mcp_tool_result_test.py](tests/mcp_tool_result_test.py)
- [tests/service_mcp_render_test.py](tests/service_mcp_render_test.py)
- [tests/tool_lazy_annotations_test.py](tests/tool_lazy_annotations_test.py)
- [tests/toolkit_test.py](tests/toolkit_test.py)

</details>



## Purpose and Scope
This page documents AgentScope's integration with the **Model Context Protocol (MCP)**. It covers the unified `MCPClient` implementation for managing stateful and stateless connections [src/agentscope/mcp/_mcp_client.py:33-46](), runtime header injection [tests/mcp_runtime_headers_test.py:60-154](), the `MCPTool` and `GatewayMCPTool` adapters mapping MCP definitions to `ToolBase` [src/agentscope/workspace/_gateway_client.py:57-167](), structured tool result preservation [src/agentscope/tool/_response.py:28-73](), the workspace gateway and shim architecture for sandboxed environments [src/agentscope/workspace/_gateway_client.py:1-22](), and the MCP Hub system for browsing and rendering server configurations from external registries [tests/hub_router_test.py:50-130]().

---

## 1. Core Architecture & `MCPClient`

AgentScope provides a unified client abstraction, `MCPClient`, which handles both stateful (persistent sessions over stdio or HTTP/SSE) and stateless (ephemeral sessions over HTTP) connections to MCP servers [src/agentscope/mcp/_mcp_client.py:33-111]().

### Diagram: Natural Language to MCP Tool Execution

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Req[""List files in my GitHub repo""]
    end

    subgraph "Code Entity Space (AgentScope SDK)"
        Agent["Agent"]
        Toolkit["Toolkit"]
        MCPTool["MCPTool"]
        MCPClient["MCPClient"]
    end

    subgraph "External MCP Server"
        ClientSession["ClientSession"]
        Server["ServerProcess"]
    end

    NL_Req --> Agent
    Agent -->|"toolkit.get_tool_schemas()"| Toolkit
    Toolkit -->|"input_schema"| Agent
    Agent -->|"toolkit.call_tool(ToolCallBlock)"| Toolkit
    Toolkit -->|"mcp_tool.call(**kwargs)"| MCPTool
    MCPTool -->|"session.call_tool()"| MCPClient
    MCPClient -->|"JSON-RPC Request"| ClientSession
    ClientSession --> Server
    Server -->|"Result"| ClientSession
    ClientSession -->|"ToolChunk"| MCPClient
    MCPClient -->|"ToolChunk"| MCPTool
    MCPTool -->|"ToolResponse"| Toolkit
    Toolkit -->|"ToolResultBlock"| Agent
```
Sources: [src/agentscope/mcp/_mcp_client.py:33-111](), [tests/toolkit_test.py:190-233]()

### Stateful vs. Stateless Connections

`MCPClient` parses either `StdioMCPConfig` or `HttpMCPConfig` to configure the underlying transport [src/agentscope/mcp/_mcp_client.py:106-110]().

| Feature | Stateful Connection | Stateless Connection |
| :--- | :--- | :--- |
| **Persistence** | Connection remains open; maintains `ClientSession` [src/agentscope/mcp/_mcp_client.py:33-46](). | Temporary session created per tool call [src/agentscope/mcp/_mcp_client.py:33-41](). |
| **Transports** | Required for `stdio_mcp`; optional for `http_mcp` [src/agentscope/mcp/_mcp_client.py:163-167](). | Available for `http_mcp` only [src/agentscope/mcp/_mcp_client.py:97-105](). |
| **Performance** | Lower latency for repeated execution. | Higher overhead (handshake per call). |
| **Lifecycle** | Requires explicit `connect()` and `close()` [src/agentscope/mcp/_mcp_client.py:56-65](). | No `connect()` needed [src/agentscope/mcp/_mcp_client.py:67-76](). |

Sources: [src/agentscope/mcp/_mcp_client.py:33-181](), [tests/mcp_sse_client_test.py:117-215]()

### Reconnection, Lifecycle Management, and Runtime Headers
For stateful connections, `MCPClient` guarantees that the underlying transport context manager is re-instantiated on every `connect()` call to prevent reusing exhausted context stacks [tests/mcp_client_reconnect_test.py:118-190](). Additionally, `MCPClient` supports live runtime header updates via `set_runtime_headers` without serializing sensitive credentials into stored configs, ensuring that per-request transport headers correctly outrank static configuration [tests/mcp_runtime_headers_test.py:60-154]().

Sources: [src/agentscope/mcp/_mcp_client.py:33-181](), [tests/mcp_client_reconnect_test.py:118-190](), [tests/mcp_runtime_headers_test.py:60-154]()

---

## 2. `MCPTool` & `GatewayMCPTool` Adapters

To expose MCP-discovered tools to AgentScope agents, MCP tools are wrapped into concrete implementations of `ToolBase`.

### Key Functions, Properties, and Structured Result Handling
- **`__init__`**: Translates the raw MCP `inputSchema` into AgentScope's standard schema format and enforces the model-facing tool naming convention: `mcp__{mcp_name}__{tool_name}` [src/agentscope/mcp/_mcp_client.py:154-161]().
- **`check_permissions`**: Integrates with AgentScope's `PermissionEngine`. Tools flagged with `readOnlyHint` automatically return `PermissionBehavior.ALLOW`; all other operations return `PermissionBehavior.ASK` to trigger Human-in-the-Loop confirmations [src/agentscope/workspace/_gateway_client.py:121-137]().
- **`__call__` / `call`**: Dispatches execution requests via the `MCPClient` or gateway and normalizes responses into `ToolChunk` and `ToolResponse` objects [src/agentscope/tool/_response.py:28-73](). Furthermore, `MCPTool` handles advanced MCP result payload structures such as `structured_content` and `EmbeddedResource`, converting them safely into JSON text blocks or multimodal components so the LLM does not lose payload data [tests/mcp_tool_result_test.py:62-200]().

Sources: [src/agentscope/mcp/_mcp_client.py:154-181](), [src/agentscope/tool/_response.py:28-73](), [src/agentscope/workspace/_gateway_client.py:121-137](), [tests/mcp_tool_result_test.py:62-200]()

---

## 3. Sandboxed MCP: Gateway and Shim Architecture

When agents operate inside sandboxed execution providers (such as Docker or Bubblewrap) where direct host-to-sandbox network routes are restricted, AgentScope employs an intermediary gateway architecture [src/agentscope/workspace/_gateway_client.py:1-22]().

### Diagram: Natural Language to Gateway Tool Execution

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Req2[""Run query on sandbox database""]
    end

    subgraph "Code Entity Space (AgentScope SDK)"
        Agent2["Agent"]
        Toolkit2["Toolkit"]
        GatewayMCPTool["GatewayMCPTool"]
        GatewayClient["GatewayClient"]
    end

    subgraph "Sandboxed Workspace"
        Shim["SHIM_SCRIPT"]
        GatewayApp["_mcp_gateway_app.py"]
        MCPServer2["ServerProcess"]
    end

    NL_Req2 --> Agent2
    Agent2 --> Toolkit2
    Toolkit2 --> GatewayMCPTool
    GatewayMCPTool -->|"exec_shell(python3 -c SHIM_SCRIPT)"| GatewayClient
    GatewayClient --> Shim
    Shim -->|"Local HTTP Request (POST /mcps/...)"| GatewayApp
    GatewayApp -->|"MCPClient.call_tool()"| MCPServer2
    MCPServer2 --> GatewayApp
    GatewayApp -->|"JSON Envelope"| Shim
    Shim -->|"stdout"| GatewayClient
    GatewayClient --> GatewayMCPTool
    GatewayMCPTool -->|"ToolChunk"| Toolkit2
    Toolkit2 --> Agent2
```
Sources: [src/agentscope/workspace/_gateway_client.py:57-167](), [src/agentscope/workspace/_gateway_shim.py:48-96]()

### Gateway Components
- **`GatewayClient`**: A host-side facade that communicates with the sandbox using shell execution backends [src/agentscope/workspace/_gateway_client.py:7-8]().
- **`SHIM_SCRIPT`**: An inline Python script injected into the sandbox that uses standard HTTP requests to talk to the local gateway server and outputs a structured JSON envelope [src/agentscope/workspace/_gateway_shim.py:8-16]().
- **`GatewayMCPClient`**: A specialized `MCPClient` subclass that short-circuits local connection logic, routing lifecycle hooks (`connect`, `close`, `list_tools`) through the gateway API [src/agentscope/workspace/_gateway_client.py:173-187]().
- **`GatewayMCPTool`**: A `ToolBase` implementation inside the sandbox that routes tool invocations to the gateway endpoints [src/agentscope/workspace/_gateway_client.py:57-167]().

Sources: [src/agentscope/workspace/_gateway_client.py:1-188](), [src/agentscope/workspace/_gateway_shim.py:1-96](), [src/agentscope/workspace/_mcp_gateway/_mcp_gateway_app.py:44-187]()

---

## 4. MCP Hub and Template Rendering

The MCP Hub system enables users to browse, search, and install MCP servers from external catalogs (such as the GitHub MCP Registry) [tests/hub_router_test.py:50-130]().

### Registry Integration and Rendering Pipeline
1. **Catalog Querying**: Queries remote catalogs and translates package and remote definitions into configuration card structures containing input schemas and config templates [tests/hub_router_test.py:50-130]().
2. **Template Rendering**: Takes configuration cards and user-submitted inputs (such as API keys or environment variables), validates them against the schema, and performs safe template substitution (`${VAR}`) on URLs, arguments, and headers [tests/hub_router_test.py:65-128]().
3. **Installation & Storage**: Stores the rendered `MCPClient` configuration inside persistent records via the application's storage backend (`StorageBase`) [tests/hub_router_test.py:16-29]().

Sources: [tests/hub_router_test.py:16-130]()

---

# Page: Skills

# Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agentscope/_utils/_common.py](src/agentscope/_utils/_common.py)
- [src/agentscope/app/hub/_skill/_claw_hub.py](src/agentscope/app/hub/_skill/_claw_hub.py)
- [src/agentscope/skill/_local_loader.py](src/agentscope/skill/_local_loader.py)
- [src/agentscope/tool/_toolkit.py](src/agentscope/tool/_toolkit.py)
- [src/agentscope/tool/_types.py](src/agentscope/tool/_types.py)
- [tests/agent_structured_output_test.py](tests/agent_structured_output_test.py)
- [tests/hub_claw_test.py](tests/hub_claw_test.py)
- [tests/skill_loader_test.py](tests/skill_loader_test.py)
- [tests/tool_argument_repair_test.py](tests/tool_argument_repair_test.py)
- [tests/toolkit_skill_test.py](tests/toolkit_skill_test.py)

</details>



## Purpose and Scope
This page covers the skills subsystem in AgentScope. Skills provide a high-level abstraction for extending agent capabilities using natural language instructions, scripts, and resources, complementing atomic tool functions. We examine the `SKILL.md` format, loading mechanisms (`SkillLoaderBase`, `LocalSkillLoader`), toolkit integration, prompt injection, the `SkillViewer` tool, and remote distribution through the Skill Hub (`ClawSkillHub`).

Sources: `[src/agentscope/skill/_local_loader.py:16-30](), [src/agentscope/app/hub/_skill/_claw_hub.py:75-84]()`

---

## 1. Skills vs. Tools

Skills differ fundamentally from tools in how they are discovered, presented, and executed by an agent.

| Feature | Tools | Skills |
| :--- | :--- | :--- |
| **Execution** | Called directly by LLM via JSON schema. | Not called directly; instructions are read and followed. |
| **Format** | Python functions or MCP tool definitions. | `SKILL.md` file with frontmatter and Markdown. |
| **Discovery** | Listed in `tools` field of LLM payload. | Injected into system prompt; requires `SkillViewer` tool to read. |
| **Purpose** | Atomic actions (e.g., `read_file`, `bash`). | Procedural knowledge (e.g., "How to debug a React app"). |

Sources: `[src/agentscope/skill/_local_loader.py:16-88](), [src/agentscope/app/hub/_skill/_claw_hub.py:75-84]()`

---

## 2. The SKILL.md Format & Frontmatter

A skill is encapsulated within a directory containing a `SKILL.md` file. It combines YAML frontmatter for metadata with a Markdown body for operational instructions.

### Structure
```markdown
---
name: skill_name
description: A brief description of what this skill does.
---

# Instructions
Detailed steps, rules, or resource locations for the agent.
```

- **Frontmatter Validation**: The `LocalSkillLoader` parses the frontmatter using the `frontmatter` library, validating that both `name` and `description` are present. If missing, the loader emits a warning and skips the skill `[src/agentscope/skill/_local_loader.py:68-80]()`.
- **Content Storage**: The Markdown payload following the frontmatter is stored inside the `markdown` attribute of the `Skill` data model `[src/agentscope/skill/_local_loader.py:82-88]()`.
- **UTF-8 BOM Handling**: The `LocalSkillLoader` explicitly uses `utf-8-sig` encoding when reading `SKILL.md` files. This ensures that files saved with a Byte Order Mark (BOM), common in Windows environments, are correctly parsed and do not interfere with frontmatter detection `[src/agentscope/skill/_local_loader.py:60-66](), [tests/skill_loader_test.py:92-112]()`.

Sources: `[src/agentscope/skill/_local_loader.py:60-88](), [tests/skill_loader_test.py:92-112]()`

---

## 3. Skill Loading Architecture: SkillLoaderBase & LocalSkillLoader

Discovery and ingestion are mediated by `SkillLoaderBase` and implemented concretely by `LocalSkillLoader` `[src/agentscope/skill/_local_loader.py:16-31]()`.

- **Asynchronous Operations**: `LocalSkillLoader` utilizes `aiofiles` and `aiofiles.ospath` to inspect paths and read files asynchronously without blocking the event loop `[src/agentscope/skill/_local_loader.py:6-7](), [src/agentscope/skill/_local_loader.py:46-50]()`.
- **Subdirectory Scanning**: Controlled via the `scan_subdir` parameter, which recursively searches subdirectories via `os.walk` when enabled `[src/agentscope/skill/_local_loader.py:19-30](), [src/agentscope/skill/_local_loader.py:128-138]()`. The root directory is always scanned regardless of `scan_subdir` `[tests/skill_loader_test.py:185-194]()`.
- **File-Based Caching**: Caches loaded `Skill` objects in `self._cache`, checking file modification timestamps (`updated_at`) against disk to avoid redundant disk reads `[src/agentscope/skill/_local_loader.py:31](), [src/agentscope/skill/_local_loader.py:50-57]()`.
- **Path Normalization**: The `directory` path provided to `LocalSkillLoader` is normalized using `_normalize_local_path`, which expands user home directory shortcuts (e.g., `~`) `[src/agentscope/skill/_local_loader.py:29](), [src/agentscope/_utils/_common.py:90-92]()`.

Sources: `[src/agentscope/skill/_local_loader.py:16-175](), [tests/skill_loader_test.py:185-194](), [src/agentscope/_utils/_common.py:90-92]()`

---

## 4. Toolkit Integration & Prompt Injection

The `Toolkit` class aggregates skills from registered loaders across tool groups and injects them into the agent's system prompt using templates like `DEFAULT_SKILL_INSTRUCTION` `[src/agentscope/tool/_toolkit.py:51-63]()`.

### Prompt Injection Logic
1. **Aggregation**: `Toolkit` gathers all available skills from active tool groups via `_get_available_skills`.
2. **Template Rendering**: Skills are formatted into the system prompt using a Jinja2 template, which informs the agent that skills are not directly executable functions and instructs them to use the `SkillViewer` tool (`agentscope.tool._builtin.SkillViewer`) `[src/agentscope/tool/_toolkit.py:51-64](), [src/agentscope/tool/_toolkit.py:165-169]()`.

### Skill Discovery & Prompt Injection Flow
Title: "Skill Discovery and Prompt Injection Flow"

```mermaid
graph TD
    subgraph "FilesystemSpace"
        SKILL_md_Path["SKILL.md Path"]
    end

    subgraph "CodeEntitySpace"
        LocalSkillLoader["LocalSkillLoader"]
        Skill["Skill"]
        Toolkit["Toolkit"]
        SkillViewer["SkillViewer"]
    end

    subgraph "NaturalLanguageSpace"
        SystemPrompt_AvailableSkills["System Prompt Available Skills"]
        ToolResult_FullInstructions["Tool Result Full Instructions"]
    end

    SKILL_md_Path -- "path" --> LocalSkillLoader
    LocalSkillLoader -- "list_skills()" --> Skill
    Skill -- "registered in" --> Toolkit
    Toolkit -- "injects" --> SystemPrompt_AvailableSkills
    Toolkit -- "provides method to" --> SkillViewer
    SkillViewer -- "returns Markdown" --> ToolResult_FullInstructions
```

Sources: `[src/agentscope/tool/_toolkit.py:51-64](), [src/agentscope/skill/_local_loader.py:33-47]()`

---

## 5. The SkillViewer Tool & Execution Flow

Because full skill instructions are voluminous, they are omitted from the initial system prompt. Instead, `Toolkit` provisions a built-in `SkillViewer` tool `[src/agentscope/tool/_toolkit.py:165-169]()`.

- **Execution**: When an agent decides to use a skill, it invokes `SkillViewer` with the target skill name. The tool executes a callback to fetch the matching `Skill` markdown payload and returns it to the agent `[src/agentscope/tool/_toolkit.py:165-169]()`.

### Skill Execution Sequence
Title: "Skill Execution Sequence"

```mermaid
sequenceDiagram
    participant LLM as "LLM (Agent)"
    participant TK as "Toolkit"
    participant SV as "SkillViewer"
    participant FS as "LocalSkillLoader"

    Note over LLM, FS: "Initialization"
    FS->>TK: "list_skills()"
    TK->>LLM: "get_skill_instructions() -> System Prompt"

    Note over LLM, FS: "Execution Loop"
    LLM->>TK: "call_tool('SkillViewer', {'skill_name': 'debug_web'})"
    TK->>SV: "_call_tool_impl()"
    SV->>TK: "_get_available_skills()"
    TK-->>SV: "Return list[Skill]"
    SV-->>LLM: "Return Skill.markdown"
    LLM->>LLM: "Reasoning (follows instructions)"
    LLM->>TK: "call_tool('bash', {'command': '...'})"
```

Sources: `[src/agentscope/tool/_toolkit.py:165-169](), [src/agentscope/skill/_local_loader.py:103-168]()`

---

## 6. Skill Hub (ClawHub)

AgentScope supports cloud-based skill discovery and distribution via **ClawHub** (`ClawSkillHub`) `[src/agentscope/app/hub/_skill/_claw_hub.py:75-84]()`.

- **Client Capabilities**: `ClawSkillHub` provides asynchronous methods to list, search, and download skill archives from `https://clawhub.ai` `[src/agentscope/app/hub/_skill/_claw_hub.py:75-97]()`.
- **Version Normalization**: Automatically converts timestamp-based versions (`0.YYYYMMDD.HHMMSS`) into human-readable `YYYY-MM-DD` strings via `_humanize_version` for UI consumption `[src/agentscope/app/hub/_skill/_claw_hub.py:46-72]()`.
- **Authentication**: Supports an optional `api_token` for authenticated requests, which can increase rate limits `[src/agentscope/app/hub/_skill/_claw_hub.py:113-115](), [src/agentscope/app/hub/_skill/_claw_hub.py:169-171]()`.
- **Retry Mechanism**: Implements a retry mechanism for rate-limited (HTTP 429) responses, respecting `Retry-After` headers via `_retry_delay` `[src/agentscope/app/hub/_skill/_claw_hub.py:118-120](), [src/agentscope/app/hub/_skill/_claw_hub.py:174-199]()`.

### Registry to Workspace Mapping
Title: "Registry to Workspace Mapping"

```mermaid
graph LR
    subgraph "RegistrySpace"
        SkillRecord_SlugOwner["Skill Record Slug Owner"]
        SkillArchive_zip["Skill Archive Zip"]
    end

    subgraph "CodeEntitySpace"
        ClawSkillHub["ClawSkillHub"]
        SkillCard["SkillCard"]
        LocalSkillLoader["LocalSkillLoader"]
    end

    subgraph "WorkspaceSpace"
        SKILL_md["SKILL.md"]
    end

    SkillRecord_SlugOwner -- "API Response" --> ClawSkillHub
    ClawSkillHub -- "transforms to" --> SkillCard
    SkillArchive_zip -- "download()" --> ClawSkillHub
    ClawSkillHub -- "extracts to" --> SKILL_md
    SKILL_md -- "loads" --> LocalSkillLoader
```

Sources: `[src/agentscope/app/hub/_skill/_claw_hub.py:46-199](), [tests/hub_claw_test.py:11-57]()`

---

# Page: Workspace & Execution Environments

# Workspace & Execution Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agentscope/workspace/_base.py](src/agentscope/workspace/_base.py)
- [src/agentscope/workspace/_local_workspace.py](src/agentscope/workspace/_local_workspace.py)
- [src/agentscope/workspace/_sandboxed_base.py](src/agentscope/workspace/_sandboxed_base.py)
- [tests/workspace_base_test.py](tests/workspace_base_test.py)
- [tests/workspace_local_test.py](tests/workspace_local_test.py)

</details>



The workspace system in AgentScope provides a managed environment for agents to execute tools, manage skills, and persist session data. It abstracts the underlying execution backend—whether it is a local filesystem or a remote sandboxed container—allowing agents to operate consistently across different infrastructure providers.

For details, see the child pages:
- **[Local Workspace](#5.1)** — LocalWorkspace internals: directory layout, tool provisioning, skill management, MCP lifecycle, context offloading, workspace:// URLs, archive security.
- **[Sandboxed Workspace Providers](#5.2)** — Docker, Kubernetes, E2B, OpenSandbox, Daytona, Bubblewrap, Apple Container. SandboxedBase, gateway client/shim, workspace manager integration.

Sources: [src/agentscope/workspace/_base.py:1-60]()

---

### Core Architecture

The workspace system is built around the `WorkspaceBase` abstract class defined in `src/agentscope/workspace/_base.py`, which establishes the canonical directory layout and lifecycle management for all execution environments [src/agentscope/workspace/_base.py:3-60]().

#### Canonical Directory Layout
Every workspace, regardless of the provider, follows a standardized internal structure relative to its work directory:

| Directory/File | Purpose |
| :--- | :--- |
| `.mcp` | Persisted JSON array of Model Context Protocol (MCP) client configurations. |
| `data/` | Storage for offloaded multimodal payloads. |
| `skills/` | Subdirectories containing reusable agent skills, partitioned per agent under `skills/` alongside `.seed` [src/agentscope/workspace/_base.py:38-42](). |
| `sessions/` | Per-session context and tool-result files [src/agentscope/workspace/_base.py:42-42](). |

#### Entity Mapping: Natural Language to Code
The following diagram illustrates how high-level workspace concepts map to specific code entities within the codebase.

**Workspace Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        LocalFilesystem["LocalFilesystem"]
        SandboxedContainer["SandboxedContainer"]
        WorkspaceManager["WorkspaceManager"]
    end

    subgraph "CodeEntitySpace"
        LocalFilesystem --- LW["LocalWorkspace"]
        SandboxedContainer --- SW["SandboxedWorkspaceBase"]
        WorkspaceManager --- WMB["WorkspaceManagerBase"]
    end

    WMB -- "manages" --> LW
    WMB -- "manages" --> SW
    LW -- "inherits" --> WB["WorkspaceBase"]
    SW -- "inherits" --> WB
```
Sources: [src/agentscope/workspace/_base.py:3-60](), [src/agentscope/workspace/_local_workspace.py:65-76](), [src/agentscope/workspace/_sandboxed_base.py:38-51]()

---

### Local Workspace

The `LocalWorkspace` class (defined in `src/agentscope/workspace/_local_workspace.py`) operates directly on the host machine's filesystem [src/agentscope/workspace/_local_workspace.py:65-76](). It is the default environment for local development and testing, automatically selecting between `Bash` or `PowerShell` backends depending on the operating system and managing partitioned skills.

For a deep dive into directory internals, tool provisioning, skill management, MCP lifecycle, context offloading, and archive security shims, see **[Local Workspace](#5.1)**.

Sources: [src/agentscope/workspace/_local_workspace.py:65-163]()

---

### Sandboxed Workspace Providers

For production environments requiring security and isolation, AgentScope supports several sandboxed providers inheriting from `SandboxedWorkspaceBase` (`src/agentscope/workspace/_sandboxed_base.py`). These providers utilize an in-sandbox MCP gateway to communicate between the host and the isolated environment [src/agentscope/workspace/_sandboxed_base.py:38-51]().

**Sandboxed Communication Flow**
```mermaid
sequenceDiagram
    participant H as "HostEnvironment"
    participant G as "GatewayClient"
    participant M as "MCPGatewayApp"

    H->>G: "exec_shell"
    G->>M: "HTTPRequest"
    M-->>G: "JSONResponse"
    G-->>H: "StdoutEnvelope"
```
Sources: [src/agentscope/workspace/_sandboxed_base.py:38-116]()

Supported providers include Docker, Kubernetes, E2B, OpenSandbox, Daytona, Bubblewrap, and Apple Container workspaces [src/agentscope/workspace/_base.py:12-19](). For configuration details, provider-specific setup, and workspace manager integration, see **[Sandboxed Workspace Providers](#5.2)**.

Sources: [src/agentscope/workspace/_base.py:12-19](), [src/agentscope/workspace/_sandboxed_base.py:38-116]()

---

# Page: Local Workspace

# Local Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agentscope/workspace/_base.py](src/agentscope/workspace/_base.py)
- [src/agentscope/workspace/_local_workspace.py](src/agentscope/workspace/_local_workspace.py)
- [src/agentscope/workspace/_sandboxed_base.py](src/agentscope/workspace/_sandboxed_base.py)
- [tests/workspace_base_test.py](tests/workspace_base_test.py)
- [tests/workspace_local_test.py](tests/workspace_local_test.py)

</details>



## Purpose & Scope
This page details the implementation, architecture, and lifecycle mechanics of `LocalWorkspace`, the primary host-filesystem workspace provider in AgentScope. It covers directory layouts, OS-aware tool provisioning, agent skill partitioning, lazy Model Context Protocol (MCP) management, context offloading, `workspace://` URL resolution, and secure archive extraction.

Sources: [src/agentscope/workspace/_local_workspace.py:65-75](), [src/agentscope/workspace/_base.py:3-11]()

## Directory Layout

A `LocalWorkspace` is initialized with a `workdir` path (automatically resolved to an absolute path via `os.path.abspath`) and establishes a standardized internal layout to isolate runtime state across independent agents and sessions [src/agentscope/workspace/_local_workspace.py:120-125](), [src/agentscope/workspace/_base.py:32-43]().

| Directory/File | Purpose |
| :--- | :--- |
| `.mcp` | Persists `MCPClient` declarations, enabling the workspace to restore client configurations across restarts [src/agentscope/workspace/_local_workspace.py:71](). |
| `data/` | Stores offloaded multimodal payloads (such as images and audio files) extracted from message contexts [src/agentscope/workspace/_local_workspace.py:72](). |
| `skills/` | Contains the `.seed` template directory and per-agent partitions (`skills/{agent_id}/`), ensuring individual agent skill modifications remain isolated [src/agentscope/workspace/_local_workspace.py:73](), [src/agentscope/workspace/_base.py:50-57](). |
| `sessions/` | Structured by `session_id`, storing compressed history and intermediate tool execution results [src/agentscope/workspace/_local_workspace.py:74](). |

Sources: [src/agentscope/workspace/_local_workspace.py:65-75](), [src/agentscope/workspace/_base.py:32-43]()

## Tool Provisioning

The `list_tools` method dynamically builds the agent's execution tool set based on the host operating system platform [src/agentscope/workspace/_local_workspace.py:141-162]().

*   **Shell Selection**: On Windows systems (`os.name == "nt"`), it instantiates the `PowerShell` tool; on POSIX systems, it instantiates `Bash` [src/agentscope/workspace/_local_workspace.py:150-153]().
*   **Filesystem Tools**: Always provisions the core file operation suite: `Edit`, `Glob`, `Grep`, `Read`, and `Write` [src/agentscope/workspace/_local_workspace.py:157-162]().
*   **Backend Binding**: All tools are bound to a shared `LocalBackend` instance (`self._backend`), executing filesystem and process calls directly on the host machine [src/agentscope/workspace/_local_workspace.py:127]().

Sources: [src/agentscope/workspace/_local_workspace.py:141-162](), [tests/workspace_local_test.py:101-170]()

## Skill Management & Partitioning

`LocalWorkspace` implements a partitioned skill architecture. While `skill_paths` are provided during initialization to seed the template directory (`skills/.seed`), each agent operates within a dedicated partition under `skills/` to prevent cross-agent interference [src/agentscope/workspace/_base.py:50-57]().

### SHA-256 Indexing
Partitions maintain a `.skills` index file structured as `_SkillsFile` containing `_SkillEntry` definitions [src/agentscope/workspace/_local_workspace.py:29-45]().
1.  **Validation & Hashing**: When skills are loaded or added, `SKILL.md` frontmatter is parsed via `frontmatter` and a SHA-256 hash of its body content is calculated [src/agentscope/workspace/_local_workspace.py:13-14](), [src/agentscope/workspace/_local_workspace.py:29-33]().
2.  **Conflict Resolution**: If duplicate skill names with differing hashes are encountered during partition initialization, unique directory names are assigned via numeric suffixing [src/agentscope/workspace/_local_workspace.py:220-230](), [tests/workspace_base_test.py:59-76]().

### Skill Initialization Flow

Title: Skill Partition Initialization Flow
```mermaid
sequenceDiagram
    participant A as "Agent"
    participant LW as "LocalWorkspace"
    participant S as "SKILL_SEED_DIR"
    participant P as "AgentPartition"

    A->>LW: "list_skills(agent_id)"
    LW->>LW: "Check if Partition exists"
    alt "Partition Missing"
        LW->>S: "Copy .seed to Partition"
        Note over LW, S: "Executed via _EQUIP_PARTITION_SHIM"
    end
    LW->>P: "Load SKILL.md files"
    LW-->>A: "Return list[Skill]"
```
Sources: [src/agentscope/workspace/_base.py:143-160](), [src/agentscope/workspace/_local_workspace.py:183-215]()

## MCP Lifecycle

The `LocalWorkspace` manages the lifecycle of Model Context Protocol (MCP) clients. MCP configurations are declared and persisted, but client instances are created lazily.

1.  **Declaration Persistence**: MCP configurations are stored in the `.mcp` JSON file within the workspace directory [src/agentscope/workspace/_local_workspace.py:71](). This file contains `MCPClient` specifications to restore declared MCPs across restarts [src/agentscope/workspace/_local_workspace.py:181]().
2.  **Lazy Instantiation**: Clients are instantiated and connected only when an agent or session first calls `list_mcps` [src/agentscope/workspace/_base.py:44-48]().
3.  **Session Isolation**: Each session receives its own instances of stateful MCPs, preventing state leakage across agents or sessions [src/agentscope/workspace/_base.py:44-48]().
4.  **Concurrency Control**: `LocalWorkspace` uses an `asyncio.Lock` (`self._mcp_lock`) to coordinate concurrent access to MCP operations [src/agentscope/workspace/_local_workspace.py:130]().
5.  **Max Live Stateful MCPs**: A configurable limit (`max_live_stateful_mcps`) caps the number of concurrently active stateful MCP instances across all agents and sessions [src/agentscope/workspace/_local_workspace.py:110](), [src/agentscope/workspace/_base.py:111]().

Title: MCP Lifecycle State Machine
```mermaid
graph TD
    subgraph "MCPLifecycle"
        A[".mcp file"] --> B["LocalWorkspace.initialize()"]
        B --> C["_restore_mcp_specs()"]
        C --> D["self._mcp_specs"]
        D --> E["list_mcps(agent_id, session_id)"]
        E -- "First call for session" --> F["Instantiate MCPClient"]
        F --> G["Connect to MCP server"]
        G --> H["Return live MCPClient instance"]
        E -- "Subsequent calls" --> H
        I["add_mcp()"] --> D
        J["remove_mcp()"] --> D
    end
```
Sources: [src/agentscope/workspace/_local_workspace.py:71](), [src/agentscope/workspace/_local_workspace.py:110](), [src/agentscope/workspace/_local_workspace.py:130](), [src/agentscope/workspace/_local_workspace.py:181](), [src/agentscope/workspace/_base.py:44-48](), [src/agentscope/workspace/_base.py:111]()

## Context Offloading & Data Scheme

To keep active LLM context windows concise, `LocalWorkspace` offloads large text blocks and binary data payloads to durable storage [src/agentscope/workspace/_local_workspace.py:417-430]().

### Multimodal Offloading
When `offload_context` or tool result handlers process a `DataBlock` containing a `Base64Source`, the following pipeline executes [src/agentscope/workspace/_base.py:380-410]():
1.  **Decoding**: The base64 data string is decoded into binary bytes.
2.  **Hashing**: A SHA-256 checksum determines a unique filename [src/agentscope/workspace/_base.py:400-405]().
3.  **Persistence**: The file is written to `{workdir}/data/{hash}.{ext}` [src/agentscope/workspace/_base.py:403-408]().
4.  **URL Replacement**: The inline `Base64Source` is replaced with a `workspace://` data URL referencing the persisted asset [src/agentscope/workspace/_base.py:403-408]().

### The `workspace://` URL Schema
`workspace://` URLs abstract physical storage locations. The `WorkspaceService` and FastAPI router endpoints resolve these URIs dynamically when delivering static files or streaming assets to the Web UI frontend [src/agentscope/workspace/_base.py:3-11](), [tests/workspace_local_test.py:180-215]().

Sources: [src/agentscope/workspace/_base.py:380-410](), [tests/workspace_local_test.py:180-215]()

## Security & Archive Management

`LocalWorkspace` and `WorkspaceBase` utilize robust security shims to handle untrusted archive extractions (such as `add_skill_archive`) safely [src/agentscope/workspace/_base.py:23-26]().

*   **Archive Security Shim**: The `_EXTRACT_ARCHIVE_SHIM` script inspects archive structures inside isolated bounds prior to filesystem extraction [src/agentscope/workspace/_base.py:183-196]().
*   **Path Traversal Protection**: Uses `os.path.realpath` checks to reject any member attempting to write outside the staging path (`../` traversal attempts raise `RuntimeError`) [src/agentscope/workspace/_base.py:189-193](), [tests/workspace_base_test.py:94-114]().
*   **Decompression Bomb Mitigation**: Enforces `max_extracted_bytes` limits (defaulting to 500MB) by aggregating member uncompressed sizes prior to writing files to disk [src/agentscope/workspace/_base.py:23](), [src/agentscope/workspace/_base.py:204-208]().

Sources: [src/agentscope/workspace/_base.py:183-208](), [tests/workspace_base_test.py:94-114]()

## Architecture Overview

The following diagrams bridge natural language system concepts to code entity implementations within the workspace subsystem.

Title: Code Entity Architecture Mapping
```mermaid
graph TD
    subgraph "CodeEntitySpace"
        LW["LocalWorkspace"]
        LB["LocalBackend"]
        TK["Toolkit"]
        MCPC["MCPClient"]
        SK["Skill"]
    end

    subgraph "FilesystemLayout"
        MCP_FILE[".mcp"]
        SKILLS_DIR["skills/"]
        SESSIONS_DIR["sessions/"]
        DATA_DIR["data/"]
    end

    TK -->|"list_tools()"| LW
    LW -->|"_backend"| LB
    LW -->|"_restore_mcp_specs()"| MCP_FILE
    LW -->|"_load_skills_file()"| SKILLS_DIR
    LW -->|"offload_context()"| SESSIONS_DIR
    LW -->|"offload_data_block()"| DATA_DIR
    LW -->|"list_mcps()"| MCPC
    LW -->|"list_skills()"| SK
```
Sources: [src/agentscope/workspace/_local_workspace.py:65-127](), [src/agentscope/workspace/_local_workspace.py:71-74]()

Title: MCP Lifecycle Code Flow
```mermaid
graph LR
    subgraph "CodeEntityStateFlow"
        Restore["_restore_mcp_specs()"]
        Specs["self._mcp_specs"]
        Lazy["list_mcps()"]
        Client["MCPClient"]
    end

    Restore --> Specs
    Specs --> Lazy
    Lazy -->|"First Connection"| Client
    Client -->|"Stateful Instance"| Pool["StatefulMCPPool"]
```
Sources: [src/agentscope/workspace/_local_workspace.py:164-180](), [src/agentscope/workspace/_base.py:44-48](), [src/agentscope/workspace/_base.py:111]()

---

# Page: Sandboxed Workspace Providers

# Sandboxed Workspace Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/k8s-workspace.yml](.github/workflows/k8s-workspace.yml)
- [examples/workspace/apple-container-workspace.md](examples/workspace/apple-container-workspace.md)
- [src/agentscope/app/workspace_manager/_applecontainer_workspace_manager.py](src/agentscope/app/workspace_manager/_applecontainer_workspace_manager.py)
- [src/agentscope/app/workspace_manager/_base.py](src/agentscope/app/workspace_manager/_base.py)
- [src/agentscope/app/workspace_manager/_bubblewrap_workspace_manager.py](src/agentscope/app/workspace_manager/_bubblewrap_workspace_manager.py)
- [src/agentscope/app/workspace_manager/_daytona_workspace_manager.py](src/agentscope/app/workspace_manager/_daytona_workspace_manager.py)
- [src/agentscope/app/workspace_manager/_docker_workspace_manager.py](src/agentscope/app/workspace_manager/_docker_workspace_manager.py)
- [src/agentscope/app/workspace_manager/_e2b_workspace_manager.py](src/agentscope/app/workspace_manager/_e2b_workspace_manager.py)
- [src/agentscope/app/workspace_manager/_k8s_workspace_manager.py](src/agentscope/app/workspace_manager/_k8s_workspace_manager.py)
- [src/agentscope/app/workspace_manager/_local_workspace_manager.py](src/agentscope/app/workspace_manager/_local_workspace_manager.py)
- [src/agentscope/app/workspace_manager/_opensandbox_workspace_manager.py](src/agentscope/app/workspace_manager/_opensandbox_workspace_manager.py)
- [src/agentscope/workspace/_applecontainer/__init__.py](src/agentscope/workspace/_applecontainer/__init__.py)
- [src/agentscope/workspace/_applecontainer/_applecontainer_backend.py](src/agentscope/workspace/_applecontainer/_applecontainer_backend.py)
- [src/agentscope/workspace/_applecontainer/_applecontainer_workspace.py](src/agentscope/workspace/_applecontainer/_applecontainer_workspace.py)
- [src/agentscope/workspace/_applecontainer/_constants.py](src/agentscope/workspace/_applecontainer/_constants.py)
- [src/agentscope/workspace/_daytona/_daytona_workspace.py](src/agentscope/workspace/_daytona/_daytona_workspace.py)
- [src/agentscope/workspace/_docker/Dockerfile.template](src/agentscope/workspace/_docker/Dockerfile.template)
- [src/agentscope/workspace/_docker/_docker_workspace.py](src/agentscope/workspace/_docker/_docker_workspace.py)
- [src/agentscope/workspace/_docker/_make_dockerfile.py](src/agentscope/workspace/_docker/_make_dockerfile.py)
- [src/agentscope/workspace/_e2b/_e2b_workspace.py](src/agentscope/workspace/_e2b/_e2b_workspace.py)
- [src/agentscope/workspace/_k8s/_k8s_workspace.py](src/agentscope/workspace/_k8s/_k8s_workspace.py)
- [src/agentscope/workspace/_opensandbox/_constants.py](src/agentscope/workspace/_opensandbox/_constants.py)
- [src/agentscope/workspace/_opensandbox/_opensandbox_backend.py](src/agentscope/workspace/_opensandbox/_opensandbox_backend.py)
- [src/agentscope/workspace/_opensandbox/_opensandbox_workspace.py](src/agentscope/workspace/_opensandbox/_opensandbox_workspace.py)
- [src/agentscope/workspace/_utils.py](src/agentscope/workspace/_utils.py)
- [tests/backend_applecontainer_test.py](tests/backend_applecontainer_test.py)
- [tests/backend_daytona_test.py](tests/backend_daytona_test.py)
- [tests/backend_docker_test.py](tests/backend_docker_test.py)
- [tests/backend_e2b_test.py](tests/backend_e2b_test.py)
- [tests/backend_opensandbox_test.py](tests/backend_opensandbox_test.py)
- [tests/docker/k8s_workspace_test.Dockerfile](tests/docker/k8s_workspace_test.Dockerfile)
- [tests/sandbox_checkout_wheel_test.py](tests/sandbox_checkout_wheel_test.py)
- [tests/sandbox_test_support/__init__.py](tests/sandbox_test_support/__init__.py)
- [tests/sandbox_test_support/_verify_wheel.py](tests/sandbox_test_support/_verify_wheel.py)
- [tests/test_e2e_docker_mcp.py](tests/test_e2e_docker_mcp.py)
- [tests/test_e2e_e2b_mcp.py](tests/test_e2e_e2b_mcp.py)
- [tests/workspace_applecontainer_test.py](tests/workspace_applecontainer_test.py)
- [tests/workspace_bubblewrap_test.py](tests/workspace_bubblewrap_test.py)
- [tests/workspace_daytona_test.py](tests/workspace_daytona_test.py)
- [tests/workspace_docker_build_test.py](tests/workspace_docker_build_test.py)
- [tests/workspace_docker_test.py](tests/workspace_docker_test.py)
- [tests/workspace_e2b_test.py](tests/workspace_e2b_test.py)
- [tests/workspace_k8s_test.py](tests/workspace_k8s_test.py)
- [tests/workspace_manager_daytona_test.py](tests/workspace_manager_daytona_test.py)
- [tests/workspace_manager_docker_test.py](tests/workspace_manager_docker_test.py)
- [tests/workspace_opensandbox_test.py](tests/workspace_opensandbox_test.py)
- [tests/workspace_skill_archive_test.py](tests/workspace_skill_archive_test.py)

</details>



The sandboxed workspace system in AgentScope provides isolated execution environments for agents to perform file operations, run shell commands, and host Model Context Protocol (MCP) servers. By leveraging various virtualization and containerization technologies, AgentScope ensures that agent activities are confined to secure, reproducible, and optionally persistent environments.

Sources: `src/agentscope/workspace/_base.py:1-50]`, `src/agentscope/app/workspace_manager/_base.py:1-40`

---

## Architecture Overview

Sandboxed workspaces follow a **Gateway Client/Shim** architecture. Instead of the host process communicating directly with tools inside the sandbox over an arbitrary network port, a lightweight FastAPI-based gateway runs inside the environment (`src/agentscope/workspace/_mcp_gateway/_mcp_gateway_app.py`) `[src/agentscope/workspace/_mcp_gateway/_mcp_gateway_app.py:1-45]`. The host-side `SandboxedWorkspaceBase` communicates with this gateway via a `GatewayClient` that tunnels requests through the provider's native execution mechanism (e.g., `docker exec`, `kubectl exec`, or `bwrap`) using a small Python shim script (`src/agentscope/workspace/_gateway_shim.py`) `[src/agentscope/workspace/_gateway_client.py:1-35]`.

### Data Flow and Lifecycle

The lifecycle of a sandboxed workspace involves provisioning the underlying resource, bootstrapping the environment, and launching the gateway:

1. **Provisioning**: The provider-specific backend attaches to or creates the sandbox resource (e.g., `DockerWorkspace`, `E2BWorkspace`, or `K8sWorkspace`).
2. **Bootstrap**: If the environment is fresh, AgentScope installs dependencies (`uv`, `fastapi`, `mcp`) and uploads the gateway script `_mcp_gateway_app.py` `[src/agentscope/workspace/_utils.py:111-137]`.
3. **Gateway Launch**: The gateway starts inside the sandbox, listening on a configurable `gateway_port` `[src/agentscope/workspace/_docker/_docker_workspace.py:120-125]`.
4. **Tool Execution**: Commands or tool requests route through `GatewayClient.exec_request` via `backend.exec_shell` `[src/agentscope/workspace/_gateway_client.py:140-160]`.

### System Entity Mapping

The following diagram illustrates the relationship between host-side SDK classes and sandbox-side execution entities, bridging system architecture to specific code entities (`WorkspaceManagerBase`, `SandboxedWorkspaceBase`, `GatewayClient`, `DockerBackend`, `_mcp_gateway_app.py`, etc.).

**Diagram: Sandboxed Workspace Architecture and Code Mapping**
```mermaid
graph TD
    subgraph HostSpace["Python Process"]
    WorkspaceManagerBase["WorkspaceManagerBase"] -->|manages| SandboxedWorkspaceBase["SandboxedWorkspaceBase"]
    SandboxedWorkspaceBase -->|owns| GatewayClient["GatewayClient"]
    SandboxedWorkspaceBase -->|uses| DockerBackend["DockerBackend"]
    end

    subgraph SandboxSpace["Container/VM/Jail"]
    GatewayApp["_mcp_gateway_app.py FastAPI"]
    GlobHelper["_glob_helper.py"]
    MCPClient["MCPClient"]
    Workdir["AgentWorkdir /workspace"]
        
    GatewayApp -->|spawns| MCPClient
    GatewayApp -->|executes| Workdir
    end

    GatewayClient -->|exec_request| DockerBackend
    DockerBackend -->|exec_shell python -c SHIM_SCRIPT| GatewayApp
    SandboxedWorkspaceBase -->|write_file| DockerBackend
    DockerBackend -->|ProviderAPI| GlobHelper
```
Sources: `src/agentscope/workspace/_gateway_client.py:1-22]`, `src/agentscope/workspace/_gateway_shim.py:1-30]`, `src/agentscope/workspace/_docker/_make_dockerfile.py:33-43`

---

## Core Base Classes

### SandboxedWorkspaceBase
The `SandboxedWorkspaceBase` class provides the template-method lifecycle for all gateway-backed sandboxes. It handles the derivation of sandbox-side paths for the virtual environment, gateway scripts, and logs.

| Attribute | Role |
| :--- | :--- |
| `workdir` | The agent-visible root inside the sandbox (e.g., `/workspace`) `[src/agentscope/workspace/_docker/_docker_workspace.py:116-116]`. |
| `_gateway_home` | Directory holding the venv, script, and config inside the sandbox `[src/agentscope/workspace/_docker/_docker_workspace.py:50-50]`. |
| `_bootstrap_cmd_timeout` | Maximum time allowed for installing dependencies `[src/agentscope/workspace/_e2b/_e2b_workspace.py:77-77]`. |

Key Methods:
- `initialize()`: Orchestrates backend provisioning, layout setup, and gateway startup.
- `_setup_mcp_gateway()`: Probes for the gateway, bootstraps if missing, and starts the FastAPI process.
- `_bootstrap_commands()`: Abstract hook for subclasses to provide shell commands for initial setup.

Sources: `src/agentscope/workspace/_base.py:1-50]`, `src/agentscope/workspace/_docker/_docker_workspace.py:43-60`

---

## Supported Providers

### Docker
`DockerWorkspace` uses `aiodocker` to manage container lifecycles. It supports optional host bind-mounts for persistence.
- **Persistence**: If `host_workdir` is provided, the container's `/workspace` is mapped to the host, allowing `.mcp` and `skills/` to survive container deletion `[src/agentscope/workspace/_docker/_docker_workspace.py:135-138]`.
- **Image Building**: Uses a content-hashed Dockerfile generated by `prepare_build_context` and `render_dockerfile` to skip builds if configuration remains unchanged `[src/agentscope/workspace/_docker/_make_dockerfile.py:30-45]`.

Sources: `src/agentscope/workspace/_docker/_docker_workspace.py:1-45]`, `src/agentscope/app/workspace_manager/_docker_workspace_manager.py:50-80]`, `tests/workspace_docker_test.py:1-40`

### Kubernetes (K8s)
`K8sWorkspace` uses the Kubernetes API to manage Pods and Persistent Volume Claims (PVCs).
- **Persistence**: A PVC named `as-ws-{workspace_id}` is mounted at `/workspace`, ensuring data survives Pod restarts.
- **Lifecycle**: Reuses existing Pods if they are in the `Running` state, or recreates them if they have failed.

Sources: `src/agentscope/app/workspace_manager/_k8s_workspace_manager.py:1-50]`, `src/agentscope/workspace/_k8s/_k8s_workspace.py:1-25`

### E2B
`E2BWorkspace` leverages the E2B SDK (`AsyncSandbox`) for cloud-based execution.
- **Lifecycle**: `initialize()` resumes a paused sandbox by `workspace_id` stored in E2B metadata. `close()` calls `sandbox.pause()` to preserve the filesystem `[src/agentscope/workspace/_e2b/_e2b_workspace.py:10-20]`.
- **Persistence**: Sandbox filesystem state is the persistence layer; pausing keeps the disk, and resuming brings it back wholesale `[src/agentscope/workspace/_e2b/_e2b_workspace.py:15-25]`.

Sources: `src/agentscope/app/workspace_manager/_e2b_workspace_manager.py:1-45]`, `src/agentscope/workspace/_e2b/_e2b_workspace.py:1-40`

### OpenSandbox
`OpenSandboxWorkspace` provides a flexible sandbox environment with configurable network policies and resource hints.
- **Identification**: Uses metadata keys to reattach to existing sandboxes `[src/agentscope/workspace/_opensandbox/_opensandbox_workspace.py:150-165]`.
- **Configuration**: Supports network policies and resource limits (CPU/Memory) during sandbox creation `[src/agentscope/workspace/_opensandbox/_opensandbox_workspace.py:90-110]`.

Sources: `src/agentscope/app/workspace_manager/_opensandbox_workspace_manager.py:1-35]`, `src/agentscope/workspace/_opensandbox/_opensandbox_workspace.py:1-120`

### Bubblewrap (Linux Only)
`BubblewrapWorkspace` provides unprivileged kernel-level isolation using `bwrap`.
- **Mounts**: Mounts a host directory at resolved sandbox paths and handles secure directory setups `[src/agentscope/workspace/_bubblewrap/_bubblewrap_workspace.py:1-20]`.
- **Networking**: Requires `share_net=True` to allow the host-side `GatewayClient` to reach the in-sandbox FastAPI server over loopback across separate `bwrap` executions `[src/agentscope/workspace/_bubblewrap/_bubblewrap_workspace.py:139-145]`.
- **Installation**: `bubblewrap` can be verified on Linux systems via availability checks `[tests/workspace_bubblewrap_test.py:45-60]`.

Sources: `src/agentscope/app/workspace_manager/_bubblewrap_workspace_manager.py:30-100]`, `src/agentscope/workspace/_bubblewrap/_bubblewrap_workspace.py:1-30]`, `tests/workspace_bubblewrap_test.py:45-65`

### Daytona
`DaytonaWorkspace` integrates with the Daytona SDK, managed via `DaytonaWorkspaceManager`.
- **Path Discovery**: Dynamically derives paths from Daytona SDK path APIs rather than assuming fixed root paths `[src/agentscope/workspace/_daytona/_daytona_workspace.py:1-25]`.
- **Persistence**: Uses Daytona's stop mechanisms to ensure the filesystem survives between sessions `[src/agentscope/workspace/_daytona/_daytona_workspace.py:1-25]`.

Sources: `src/agentscope/app/workspace_manager/_daytona_workspace_manager.py:1-100]`, `tests/workspace_manager_daytona_test.py:1-50]`, `src/agentscope/workspace/_daytona/_daytona_workspace.py:1-30`

### Apple Container
`AppleContainerWorkspace` provides isolation on macOS using Apple's Virtualization framework or compatible OCI runtimes, managed by `AppleContainerWorkspaceManager` `[src/agentscope/app/workspace_manager/_applecontainer_workspace_manager.py:35-65]`.
- **OCI Support**: Images are pulled as OCI images directly (`python:3.11-slim` by default) `[tests/workspace_applecontainer_test.py:40-50]`.
- **Lifecycle**: `initialize()` creates the container, bootstraps the gateway venv via `uv`, and starts the MCP gateway `[tests/workspace_applecontainer_test.py:160-190]`.
- **Prerequisites**: Requires macOS with Apple silicon and Apple Container tooling installed `[tests/workspace_applecontainer_test.py:25-35]`.

Sources: `src/agentscope/app/workspace_manager/_applecontainer_workspace_manager.py:30-120]`, `tests/workspace_applecontainer_test.py:1-50]`, `src/agentscope/workspace/_applecontainer/_applecontainer_workspace.py:1-30`

---

## Workspace Configuration & Management

### Provider Configuration Parameters

| Provider | Key Configuration Entities |
| :--- | :--- |
| **Docker** | `base_image`, `host_workdir`, `node_version`, `extra_pip` `[src/agentscope/workspace/_docker/_docker_workspace.py:53-65]` |
| **Kubernetes** | `image`, `namespace`, `storage_class`, `storage_size` `[src/agentscope/workspace/_k8s/_k8s_workspace.py:30-50]` |
| **E2B** | `template`, `api_key`, `timeout_seconds` `[src/agentscope/workspace/_e2b/_e2b_workspace.py:80-94]` |
| **OpenSandbox** | `image`, `network_policy`, `resource`, `sandbox_metadata` `[src/agentscope/workspace/_opensandbox/_opensandbox_workspace.py:65-85]` |
| **Daytona** | `api_url`, `target`, `os_user` `[src/agentscope/workspace/_daytona/_daytona_workspace.py:40-60]` |
| **Bubblewrap** | `basedir`, `host_workdir`, `share_net` `[src/agentscope/workspace/_bubblewrap/_bubblewrap_workspace.py:35-50]` |
| **Apple Container** | `base_image`, `cpus`, `memory`, `gateway_port` `[tests/workspace_applecontainer_test.py:50-65]` |

### The Workspace Manager
The `WorkspaceManagerBase` and its provider-specific implementations (`DockerWorkspaceManager`, `DaytonaWorkspaceManager`, `AppleContainerWorkspaceManager`, `BubblewrapWorkspaceManager`, etc.) manage workspace allocation, TTL-based caching, and background resource sweeps `[src/agentscope/app/workspace_manager/_docker_workspace_manager.py:49-80]`.

**Diagram: Workspace Manager and Provider Interaction Code Mapping**
```mermaid
graph LR
    subgraph AgentServiceLayer["Agent Service Layer"]
    ChatService["ChatService"] -->|requests| DockerWorkspaceManager["DockerWorkspaceManager"]
    end

    subgraph WorkspaceLifecycleManager["Manager & Provider Implementation"]
    DockerWorkspaceManager -->|get_workspace| WorkspaceIdMapping["WorkspaceIdMapping"]
    WorkspaceIdMapping -->|_build_and_start| DockerWorkspace["DockerWorkspace"]
    DockerWorkspace -->|initialize| ProvisionBackend["_provision_backend"]
    ProvisionBackend -->|_setup_mcp_gateway| GatewayApp["_mcp_gateway_app.py"]
    end
```
Sources: `src/agentscope/app/workspace_manager/_docker_workspace_manager.py:1-50]`, `src/agentscope/app/workspace_manager/_base.py:1-40`

---

## Technical Details: The Gateway Shim

The `GatewayClient` does not connect to the FastAPI server via a standard network socket from the host. Instead, it uses the provider's `exec_shell` capability to run a Python shim (`SHIM_SCRIPT`) defined in `src/agentscope/workspace/_gateway_shim.py` that acts as a local proxy `[src/agentscope/workspace/_gateway_client.py:1-30]`.

1. **Request**: `GatewayClient.exec_request` prepares an HTTP request payload `[src/agentscope/workspace/_gateway_client.py:140-160]`.
2. **Tunnel**: It calls `backend.exec_shell(["python3", "-c", SHIM_SCRIPT, ...])` `[src/agentscope/workspace/_gateway_client.py:145-155]`.
3. **Internal Call**: The `SHIM_SCRIPT` inside the sandbox uses `urllib.request` to make a `localhost` call to the FastAPI gateway (`_mcp_gateway_app.py`) `[src/agentscope/workspace/_mcp_gateway/_mcp_gateway_app.py:1-30]`.
4. **Response**: The shim prints a JSON envelope containing the status and body to `stdout`, which the host-side `GatewayClient` parses `[src/agentscope/workspace/_gateway_client.py:155-165]`.

This design ensures that sandboxes do not need to expose ports to the host network, maintaining a high security posture while supporting diverse container backends.

Sources: `src/agentscope/workspace/_gateway_client.py:1-30]`, `src/agentscope/workspace/_mcp_gateway/_mcp_gateway_app.py:1-40`

---

# Page: RAG (Retrieval-Augmented Generation)

# RAG (Retrieval-Augmented Generation)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/rag/README.md](examples/rag/README.md)
- [pyproject.toml](pyproject.toml)
- [src/agentscope/rag/__init__.py](src/agentscope/rag/__init__.py)
- [src/agentscope/rag/_vdb/__init__.py](src/agentscope/rag/_vdb/__init__.py)

</details>



The RAG subsystem in AgentScope provides a modular framework for enhancing agent reasoning with external data. It abstracts the complexities of document processing, vector storage, and retrieval into a unified interface centered around the `KnowledgeBase` class [src/agentscope/rag/__init__.py:28-28]().

The system bridges the gap between unstructured documents (PDFs, Word, Excel, etc.) and the structured vector space required by Large Language Models (LLMs). It integrates with the AgentScope SDK via a middleware layer (`RAGMiddleware`) that allows agents to either automatically receive relevant context (`static` mode) or actively search for information using tools (`agentic` mode) [src/agentscope/middleware/_rag.py:10-22](), [examples/rag/README.md:8-8]().

### RAG System Architecture

The following diagram illustrates the relationship between natural language concepts and their corresponding code entities within the RAG subsystem, bridging the natural language domain to the underlying codebase implementation.

**RAG System Map: Natural Language to Code Space**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        DOCS["UnstructuredDocuments"]
        QUERY["UserQueries"]
        ANS["EnhancedAgentResponse"]
    end

    subgraph "CodeEntitySpace"
        KB["KnowledgeBase (src/agentscope/rag/_knowledge.py)"]
        PIPE["ParserBase & ApproxTokenChunker (src/agentscope/rag/)"]
        VDB["VectorStoreBase (src/agentscope/rag/_vdb/)"]
        MID["RAGMiddleware (src/agentscope/middleware/_rag.py)"]
    end

    DOCS --> PIPE
    PIPE -- "Chunk" --> KB
    KB -- "insert()" --> VDB
    QUERY --> MID
    MID -- "search_knowledge" --> KB
    KB -- "search()" --> VDB
    VDB -- "VectorSearchResult" --> KB
    KB -- "Msg HintBlock" --> ANS
```
Sources: [src/agentscope/rag/__init__.py:1-51](), [src/agentscope/middleware/_rag.py:10-22](), [examples/rag/README.md:1-10]()

---

### Core Components

The RAG subsystem is built on four primary pillars:

| Component | Code Entity | Responsibility |
|:---|:---|:---|
| **Knowledge Base** | `KnowledgeBase` | Orchestrates the pipeline and vector store; provides the main `search` and `insert` API [src/agentscope/rag/__init__.py:28-28](). |
| **Document Pipeline** | `ParserBase`, `ApproxTokenChunker` | Transforms raw files into discrete, embeddable `Chunk` objects [src/agentscope/rag/__init__.py:4-16](). |
| **Vector Store** | `VectorStoreBase` | Handles persistence and similarity search across backends like Qdrant, Milvus, MongoDB, and Elasticsearch [src/agentscope/rag/__init__.py:18-27](). |
| **Middleware** | `RAGMiddleware` | Integrates retrieval into the Agent's ReAct loop, supporting both `static` (auto-injection) and `agentic` (tool-driven) modes [src/agentscope/middleware/_rag.py:10-22](), [examples/rag/README.md:8-8](). |

Sources: [src/agentscope/rag/__init__.py:4-51](), [src/agentscope/middleware/_rag.py:10-22](), [examples/rag/README.md:1-10]()

---

## 6.1 RAG Pipeline: Parsing, Chunking & Indexing

The RAG process begins with the document pipeline, which ingests raw data and prepares it for vector storage. This involves parsing files via specialized parsers (`ParserBase`, `PDFParser`, `TextParser`, etc.) and splitting them into manageable segments using chunkers like `ApproxTokenChunker` [src/agentscope/rag/__init__.py:4-16]().

**Pipeline Architecture: Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_FILE["RawDocumentFiles"]
        NL_QUERY["UserQueryAndContext"]
    end

    subgraph "CodeEntitySpace"
        PARSER["ParserBase (PDFParser, TextParser, etc.)"]
        CHUNKER["ApproxTokenChunker"]
        EMBED["EmbeddingBase"]
        VDB["VectorStoreBase (QdrantStore, MongoDBStore, etc.)"]
    end

    NL_FILE --> PARSER
    PARSER -- "Section" --> CHUNKER
    CHUNKER -- "Chunk" --> EMBED
    EMBED -- "VectorRecord" --> VDB
    NL_QUERY --> EMBED
```
Sources: [src/agentscope/rag/__init__.py:4-27](), [src/agentscope/rag/_vdb/__init__.py:4-14]()

For details on parser implementations, token chunking strategies, `VectorRecord`/`Chunk` models, and background indexing workers, see **[RAG Pipeline: Parsing, Chunking & Indexing](#6.1)**.

---

## 6.2 Vector Store Backends

AgentScope supports multiple vector database (VDB) backends through the `VectorStoreBase` interface [src/agentscope/rag/__init__.py:22-22](). This allows developers to switch between local development setups and production-grade distributed databases with minimal code changes. Supported implementations include Qdrant, Milvus Lite, MongoDB, and Elasticsearch [src/agentscope/rag/__init__.py:18-27](), [examples/rag/README.md:16-192]().

For details on collection lifecycles, insert/search/delete operations, metadata filtering, and backend configurations, see **[Vector Store Backends](#6.2)**.

Sources: [src/agentscope/rag/__init__.py:18-27](), [src/agentscope/rag/_vdb/__init__.py:10-14](), [examples/rag/README.md:16-192]()

---

## 6.3 Long-term Memory

Beyond static document retrieval, AgentScope utilizes RAG principles to provide agents with long-term memory capabilities. This allows agents to persist information across different sessions, manage user preferences, and recall historical interactions [pyproject.toml:146-159]().

Primary integrations include:
*   **ReMe Middleware**: Integration with `reme-ai` for memory management [pyproject.toml:155-155]().
*   **Mem0 Middleware**: Integration with `mem0ai` for structured memory extraction and retrieval [pyproject.toml:153-153]().
*   **Agentic Memory**: Filesystem-backed Markdown memory for local agent persistence.

For details on how to configure these memory backends and their integration into agent middleware pipelines, see **[Long-term Memory](#6.3)**.

Sources: [examples/rag/README.md:1-10](), [pyproject.toml:144-159]()

---

## Installation & Examples

The RAG subsystem requires additional dependencies based on the desired parsers and vector stores, managed via optional extras [pyproject.toml:137-159](), [examples/rag/README.md:12-20]().

```bash
# Basic RAG (parsers and default Qdrant)
uv pip install "agentscope[rag]"

# With specific VDB backends
uv pip install "agentscope[vdb-milvus]"
uv pip install "agentscope[vdb-mongodb]"
uv pip install "agentscope[vdb-elasticsearch]"
```

Library-mode walk-throughs of `agentscope.rag` are available under `examples/rag/`, showing manual component wiring (`index_and_search.py`) and agent integration (`integrate_with_agent.py`) [examples/rag/README.md:1-10]().

Sources: [pyproject.toml:137-159](), [examples/rag/README.md:1-195]()

---

# Page: RAG Pipeline: Parsing, Chunking & Indexing

# RAG Pipeline: Parsing, Chunking & Indexing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agentscope/app/_service/_index_worker.py](src/agentscope/app/_service/_index_worker.py)
- [src/agentscope/rag/_chunker/_approx_token_chunker.py](src/agentscope/rag/_chunker/_approx_token_chunker.py)
- [src/agentscope/rag/_chunker/_base.py](src/agentscope/rag/_chunker/_base.py)
- [src/agentscope/rag/_parser/__init__.py](src/agentscope/rag/_parser/__init__.py)
- [src/agentscope/rag/_parser/_excel.py](src/agentscope/rag/_parser/_excel.py)
- [src/agentscope/rag/_parser/_pdf.py](src/agentscope/rag/_parser/_pdf.py)
- [src/agentscope/rag/_parser/_ppt.py](src/agentscope/rag/_parser/_ppt.py)
- [src/agentscope/rag/_parser/_utils.py](src/agentscope/rag/_parser/_utils.py)
- [src/agentscope/rag/_parser/_word.py](src/agentscope/rag/_parser/_word.py)
- [tests/index_worker_content_type_test.py](tests/index_worker_content_type_test.py)
- [tests/index_worker_lease_test.py](tests/index_worker_lease_test.py)
- [tests/rag_chunker_approx_token_test.py](tests/rag_chunker_approx_token_test.py)
- [tests/rag_parser_test.py](tests/rag_parser_test.py)

</details>



The Retrieval-Augmented Generation (RAG) subsystem in AgentScope provides a modular framework for transforming unstructured data into searchable vector representations. This page details the document processing lifecycle: file parsing via `ParserBase` implementations, text chunking with `ApproxTokenChunker`, structured data models (`VectorRecord`, `Chunk`, `DocumentSummary`), runtime orchestration through `KnowledgeBase`, and asynchronous background task coordination using `IndexWorker` and storage leases.

---

## Purpose and Scope

The RAG ingestion pipeline bridges raw file storage (blob stores) and high-performance vector stores. Its primary responsibilities include:
1. **Multi-format Parsing**: Converting binary formats (Word, Excel, PowerPoint, PDF, text, images) into a unified sequence of `Section` objects.
2. **Format-Agnostic Chunking**: Slicing long text into boundary-safe `Chunk` models using token or approximate character metrics without crossing section limits.
3. **Asynchronous Orchestration**: Driving documents through parsing, chunking, embedding, and database writes via `IndexWorker` with distributed lease protection.

Sources: `src/agentscope/app/_service/_index_worker.py` [1-22](), `src/agentscope/rag/_chunker/_base.py` [1-18]()

---

## Pipeline Architecture

The RAG pipeline follows a sequential data flow: **Parse → Chunk → Embed → Index**. The high-level orchestration of these stages is managed by the `KnowledgeBase` runtime handle, which delegates concrete operations to specialized components.

### System to Code Mapping: RAG Orchestration

The following diagram maps high-level RAG operations from natural language processing spaces to the underlying code entities in the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Doc["RawDocuments"]
        Query["UserQuery"]
    end

    subgraph "CodeEntitySpace"
        KB["KnowledgeBase"]
        Parser["ParserBaseImpl"]
        Chunker["ApproxTokenChunker"]
        Store["VectorStoreBase"]
        EModel["EmbeddingBase"]
    end

    Doc -->|"parse"| Parser
    Parser -->|"SectionList"| KB
    KB -->|"process"| Chunker
    Chunker -->|"ChunkList"| KB
    KB -->|"embed"| EModel
    EModel -->|"VectorRecord"| KB
    KB -->|"insert"| Store
    Query -->|"search"| KB
    KB -->|"VectorSearchResult"| Store
```

Sources: `src/agentscope/rag/_chunker/_approx_token_chunker.py` [20-35](), `src/agentscope/rag/_chunker/_base.py` [1-54]()

---

## Data Models

Data exchange across pipeline stages relies on explicit Pydantic models to guarantee payload and structural metadata integrity.

| Class | Purpose | Source |
| :--- | :--- | :--- |
| `Section` | Output of a parser. Represents a logical unit of a document (e.g., paragraph, slide, or image block). | `src/agentscope/rag/_document.py` [5-25]() |
| `Chunk` | Output of a chunker. A refined segment optimized for embedding model context boundaries. | `src/agentscope/rag/_document.py` [26-50]() |
| `VectorRecord` | Payload wrapper for database inserts, combining the dense `vector` array with its owning `Chunk` and `document_id`. | `src/agentscope/rag/_vdb/_vector_store.py` [28-52]() |
| `DocumentSummary` | Lightweight aggregate metadata about a stored document, tracking `document_id`, filename, chunk counts, and metadata. | `src/agentscope/rag/_vdb/_vector_store.py` [78-102]() |
| `VectorSearchResult` | Query hit container returned by vector stores, pairing a relevance `score` with the matched `Chunk` and `document_id`. | `src/agentscope/rag/_vdb/_vector_store.py` [53-76]() |

Sources: `src/agentscope/rag/_document.py` [5-50](), `src/agentscope/rag/_vdb/_vector_store.py` [28-102]()

---

## Document Parsing (`ParserBase`)

Parsers translate raw byte streams or filesystem paths into a sequence of `Section` objects. All parser implementations inherit from `ParserBase` (`src/agentscope/rag/_parser/_base.py`).

### Supported Implementations
* **TextParser**: Decodes raw text bytes using configurable text encodings [tests/rag_parser_test.py:20]().
* **PDFParser**: Extracts text blocks and embedded objects from PDF documents using `pypdf` [src/agentscope/rag/_parser/_pdf.py:16-94]().
* **WordParser**: Implemented in `src/agentscope/rag/_parser/_word.py`, using `python-docx` to traverse document elements sequentially, extract text via `_extract_text_from_paragraph` [src/agentscope/rag/_parser/_word.py:38-71](), extract tables via `_extract_table_data` [src/agentscope/rag/_parser/_word.py:194](), and extract embedded images into `DataBlock` models [src/agentscope/rag/_parser/_word.py:1-183]().
* **ExcelParser**: Implemented in `src/agentscope/rag/_parser/_excel.py`, processing spreadsheet sheets via `pandas` and `openpyxl`, mapping grid structures, cell coordinates, native error recovery via `_restore_native_excel_errors`, and worksheet images via `_extract_images_from_worksheet` [src/agentscope/rag/_parser/_excel.py:79-194]().
* **PPTParser**: Implemented in `src/agentscope/rag/_parser/_ppt.py`, processing PowerPoint presentations slide-by-slide using shape iterators (`_iter_shapes`) and table extractors (`_extract_table_rows`), wrapping slide indices into section metadata for downstream citation tracking [src/agentscope/rag/_parser/_ppt.py:32-185]().
* **ImageParser**: Wraps binary image inputs into `DataBlock` sections for multimodal processing [tests/rag_parser_test.py:18]().

### Table Processing Utilities
Parsers for `docx`, `pptx`, and `xlsx` share utility functions from `src/agentscope/rag/_parser/_utils.py`:
* `_table_to_markdown`: Formats two-dimensional arrays into pipe-delimited Markdown tables with escaped internal characters [src/agentscope/rag/_parser/_utils.py:66-101]().
* `_table_to_json`: Encodes tables as JSON structures prefixed with a system marker for LLM consumption [src/agentscope/rag/_parser/_utils.py:104-123]().

Sources: `src/agentscope/rag/_parser/_word.py` [38-183](), `src/agentscope/rag/_parser/_excel.py` [79-194](), `src/agentscope/rag/_parser/_ppt.py` [32-185](), `src/agentscope/rag/_parser/_utils.py` [1-124](), `src/agentscope/rag/_parser/_pdf.py` [16-95](), `tests/rag_parser_test.py` [18-20]()

---

## Chunking (`ChunkerBase`)

Content splitting is handled by chunker implementations to ensure segments fit within target LLM or embedding model context windows. `ChunkerBase` enforces strict rules: no cross-section merging, `DataBlock` pass-through, and continuous indexing (`chunk_index` from `0` to `total_chunks - 1`) [src/agentscope/rag/_chunker/_base.py:26-54]().

### `ApproxTokenChunker`
The primary implementation is `ApproxTokenChunker` (`src/agentscope/rag/_chunker/_approx_token_chunker.py`), which estimates token volumes via `len(text.encode("utf-8")) // 4` to avoid continuous tokenizer overhead while supporting configurable `chunk_size` and `overlap` parameters [src/agentscope/rag/_chunker/_approx_token_chunker.py:20-68](). It slices text in `_split_text` [src/agentscope/rag/_chunker/_approx_token_chunker.py:174-189]() while ensuring that `DataBlock` items pass through unmodified [src/agentscope/rag/_chunker/_approx_token_chunker.py:129-172]().

Sources: `src/agentscope/rag/_chunker/_base.py` [26-54](), `src/agentscope/rag/_chunker/_approx_token_chunker.py` [20-172](), `tests/rag_chunker_approx_token_test.py` [28-179]()

---

## Indexing & Service Orchestration

In the agent service architecture, document indexing runs asynchronously via `IndexWorker` (`src/agentscope/app/_service/_index_worker.py`), which coordinates parsing, chunking, embedding, and database writes.

### Background Indexing Lifecycle
The `IndexWorker` manages documents through the following phases:
1. **Lease Acquisition**: Claims processing rights using storage Compare-And-Swap (CAS) semantics to prevent multi-worker collisions [src/agentscope/app/_service/_index_worker.py:105-163]().
2. **Streamed Retrieval**: Reads source bytes from the backing blob store in bounded chunks (`_READ_CHUNK = 1 MiB`) [src/agentscope/app/_service/_index_worker.py:41-43]().
3. **Media Routing**: Dispatches bytes to the appropriate `ParserBase` via `_build_parser_registry`, normalizing media types and parameterised headers [src/agentscope/app/_service/_index_worker.py:46-103](), as verified by tests [tests/index_worker_content_type_test.py:11-60]().
4. **Status Transitions**: Updates document records through `parsing → chunking → indexing → ready` (or `error`) states [src/agentscope/app/_service/_index_worker.py:105-163]().

### System to Code Mapping: Indexing Worker Execution Flow

The following diagram illustrates how asynchronous document tasks transition from raw job execution to specific code implementations in the indexing worker subsystem.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserUpload["UploadedDocumentBytes"]
        JobQueue["JobLeaseQueue"]
    end

    subgraph "CodeEntitySpace"
        Worker["IndexWorker"]
        Registry["_build_parser_registry"]
        Parser["ParserBase"]
        Chunker["ApproxTokenChunker"]
        KB["KnowledgeBaseManager"]
    end

    JobQueue -->|"acquire"| Worker
    UserUpload -->|"streamBytes"| Worker
    Worker -->|"resolveParser"| Registry
    Registry -->|"dispatch"| Parser
    Parser -->|"parseSections"| Worker
    Worker -->|"chunkSections"| Chunker
    Chunker -->|"chunks"| KB
```

Sources: `src/agentscope/app/_service/_index_worker.py` [41-163](), `src/agentscope/app/rag/index_worker/__main__.py` [53-107]()

### Lease Handling and Sweepers
To handle worker crashes safely, `IndexWorker` runs a background heartbeat loop and renews processing leases. If a worker stalls and fails to renew its lease before TTL expiration, a sweeper task reclaims the document record and resets its state for reprocessing (tested in `tests/index_worker_lease_test.py`) [tests/index_worker_lease_test.py:140-192](). Deployment bootstrapper modules invoke the worker via `main()` in `src/agentscope/app/rag/index_worker/__main__.py` [src/agentscope/app/rag/index_worker/__main__.py:80-107]().

Sources: `src/agentscope/app/_service/_index_worker.py` [105-163](), `src/agentscope/app/rag/index_worker/__main__.py` [80-107](), `tests/index_worker_lease_test.py` [140-192]()

---

# Page: Vector Store Backends

# Vector Store Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agentscope/rag/_knowledge.py](src/agentscope/rag/_knowledge.py)
- [src/agentscope/rag/_vdb/_elasticsearch.py](src/agentscope/rag/_vdb/_elasticsearch.py)
- [src/agentscope/rag/_vdb/_milvus_lite.py](src/agentscope/rag/_vdb/_milvus_lite.py)
- [src/agentscope/rag/_vdb/_mongodb.py](src/agentscope/rag/_vdb/_mongodb.py)
- [src/agentscope/rag/_vdb/_qdrant.py](src/agentscope/rag/_vdb/_qdrant.py)
- [src/agentscope/rag/_vdb/_vector_store.py](src/agentscope/rag/_vdb/_vector_store.py)
- [tests/rag_knowledge_metadata_test.py](tests/rag_knowledge_metadata_test.py)
- [tests/rag_vdb_elasticsearch_test.py](tests/rag_vdb_elasticsearch_test.py)
- [tests/rag_vdb_milvus_lite_test.py](tests/rag_vdb_milvus_lite_test.py)
- [tests/rag_vdb_mongodb_test.py](tests/rag_vdb_mongodb_test.py)
- [tests/rag_vdb_qdrant_test.py](tests/rag_vdb_qdrant_test.py)

</details>



This page covers the vector store backend subsystem in AgentScope (`agentscope.rag._vdb`), detailing the `VectorStoreBase` abstract interface and its concrete implementations: `QdrantStore`, `MilvusLiteStore`, `MongoDBStore`, and `ElasticsearchStore` [src/agentscope/rag/_vdb/_vector_store.py:104-113](). It explains collection lifecycles, idempotent record insertion, similarity search, metadata filtering, and dependency management.

Sources: [src/agentscope/rag/_vdb/_vector_store.py:104-113]()

## VectorStoreBase Interface

The `VectorStoreBase` class defines the standard contract for all vector backend implementations [src/agentscope/rag/_vdb/_vector_store.py:104-113](). It guarantees uniform operations across disparate database engines for collection lifecycle management, idempotent data insertion, metadata-filtered querying, and document deletion.

### Data Flow and Lifecycle
Vector stores operate as asynchronous context managers via `__aenter__` and `__aexit__` [src/agentscope/rag/_vdb/_vector_store.py:116-140](). They lazily initialize client connections upon acquisition and cleanly release resources on exit.

**Vector Store Interaction Flow**
```mermaid
sequenceDiagram
    participant KB as "KnowledgeBase"
    participant VS as "VectorStoreBase"
    participant DB as "Database Engine"

    KB->>VS: "create_collection(name, dimensions)"
    VS->>DB: "Check existence & create schema/index"
    KB->>VS: "insert(collection, records)"
    Note over VS,DB: "Idempotent bulk upsert"
    VS->>DB: "Store vectors and JSON metadata"
    KB->>VS: "search(collection, query_vector, top_k)"
    VS->>DB: "Execute kNN search + metadata filter"
    DB-->>VS: "Raw search hits"
    VS-->>KB: "List[VectorSearchResult]"
```
Sources: [src/agentscope/rag/_vdb/_vector_store.py:116-194](), [src/agentscope/rag/_vdb/_qdrant.py:95-124](), [src/agentscope/rag/_vdb/_milvus_lite.py:78-103]()

### Key Data Structures
- **`VectorRecord`**: Encapsulates a single indexing payload, linking a `Chunk` object with its dense embedding `vector` and parent `document_id` [src/agentscope/rag/_vdb/_vector_store.py:28-51]().
- **`VectorSearchResult`**: Represents a query match, pairing the retrieved `Chunk` with its normalized relevance `score` and `document_id` [src/agentscope/rag/_vdb/_vector_store.py:53-76]().
- **`DocumentSummary`**: Summarizes an indexed source document, storing its `document_id`, filename `source`, `chunk_count`, and document-level `metadata` [src/agentscope/rag/_vdb/_vector_store.py:78-102]().

Sources: [src/agentscope/rag/_vdb/_vector_store.py:28-102]()

## Concrete Implementations

AgentScope ships with four concrete vector store backends to suit varying deployment scopes.

### 1. Qdrant
`QdrantStore` utilizes the asynchronous `AsyncQdrantClient` SDK [src/agentscope/rag/_vdb/_qdrant.py:4-7](). It supports memory-based ephemeral instances, local disk storage, and remote production servers.

| Mode | Configuration | Use Case |
| :--- | :--- | :--- |
| **In-Memory** | `location=":memory:"` | Unit tests and ephemeral prototyping [src/agentscope/rag/_vdb/_qdrant.py:45-45]() |
| **Local Disk** | `path="/path/to/db"` | Persistent local development [src/agentscope/rag/_vdb/_qdrant.py:61-62]() |
| **Remote/Cloud** | `url="http://host:6333"` | Production distributed setups [src/agentscope/rag/_vdb/_qdrant.py:48-51]() |

Sources: [src/agentscope/rag/_vdb/_qdrant.py:31-94]()

### 2. Milvus Lite
`MilvusLiteStore` integrates with `pymilvus` to provide a zero-configuration embedded vector database inside a local `.db` file [src/agentscope/rag/_vdb/_milvus_lite.py:2-6]().

- **Collection Mapping**: Maps each knowledge base directly to a Milvus collection [src/agentscope/rag/_vdb/_milvus_lite.py:28-32]().
- **Filtering**: Stores chunks and metadata inside JSON schema fields for flat equality filtering [src/agentscope/rag/_vdb/_milvus_lite.py:28-32]().
- **Cleanup**: Manages local server shutdown sequences upon context exit [src/agentscope/rag/_vdb/_milvus_lite.py:86-103]().

Sources: [src/agentscope/rag/_vdb/_milvus_lite.py:26-103]()

### 3. MongoDB Vector Search
`MongoDBStore` interfaces with MongoDB Atlas or self-hosted MongoDB 7.0+ clusters via `pymongo.AsyncMongoClient` [src/agentscope/rag/_vdb/_mongodb.py:2-13]().

- **Indexing**: Leverages `SearchIndexModel` to deploy `vectorSearch` indices automatically [src/agentscope/rag/_vdb/_mongodb.py:161-185]().
- **Metadata Declarations**: Requires filter fields to be explicitly declared at initialization via `filter_fields` [src/agentscope/rag/_vdb/_mongodb.py:70-71]().
- **Aggregation**: Executes queries through the native `$vectorSearch` aggregation stage [src/agentscope/rag/_vdb/_mongodb.py:31-73]().

Sources: [src/agentscope/rag/_vdb/_mongodb.py:31-185]()

### 4. Elasticsearch
`ElasticsearchStore` builds upon dense-vector indices using the official `AsyncElasticsearch` client [src/agentscope/rag/_vdb/_elasticsearch.py:2-17]().

- **Mapping Schemas**: Configures `dense_vector` fields with `cosine` similarity alongside dynamic runtime metadata mapping [src/agentscope/rag/_vdb/_elasticsearch.py:89-110]().
- **Bulk Execution**: Processes high-throughput indexing payloads via the `bulk` API [src/agentscope/rag/_vdb/_elasticsearch.py:124-161]().

Sources: [src/agentscope/rag/_vdb/_elasticsearch.py:20-110]()

## Code Entity Space Mapping

The following diagrams illustrate the bridge between natural language RAG workflows and concrete code entities inside `agentscope.rag`.

**Entity Mapping: Document to Vector Record**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Doc["SourceDocument"]
        Text["TextChunkContent"]
        Meta["MetadataProperties"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        CR["Chunk"]
        VR["VectorRecord"]
        VSB["VectorStoreBase"]
    end

    Doc -->|"Parsed into"| CR
    CR -->|"Paired with Vector"| VR
    Meta -->|"Stored in"| CR
    VR -->|"Passed to insert()"| VSB
```
Sources: [src/agentscope/rag/_document.py:5-8](), [src/agentscope/rag/_vdb/_vector_store.py:28-51](), [src/agentscope/rag/_vdb/_vector_store.py:189-194]()

**Entity Mapping: Search and Retrieval Pipeline**
```mermaid
graph TD
    subgraph "QueryFlow"
        UserQuery["NaturalLanguageQuery"]
        EmbedModel["EmbeddingModelBase.embed_text()"]
        Vec["list[float]"]
    end

    subgraph "VectorStoreAbstraction"
        Search["VectorStoreBase.search()"]
        Filter["metadata_filter: dict"]
    end

    subgraph "ConcreteBackends"
        Qdrant["QdrantStore"]
        Milvus["MilvusLiteStore"]
        Mongo["MongoDBStore"]
        ES["ElasticsearchStore"]
    end

    UserQuery --> EmbedModel
    EmbedModel --> Vec
    Vec --> Search
    Filter --> Search
    Search --> Qdrant
    Search --> Milvus
    Search --> Mongo
    Search --> ES
```
Sources: [src/agentscope/rag/_vdb/_vector_store.py:104-113](), [src/agentscope/rag/_vdb/_vector_store.py:171-186](), [src/agentscope/rag/_vdb/__init__.py:4-14]()

## Core Implementation Details

### Idempotent Writes
To safeguard against duplicate entries during network retries or interrupted indexing pipelines, backends implement deterministic point or record identifiers:
- **`QdrantStore`**: Derives point IDs deterministically from `(document_id, chunk_index)` [src/agentscope/rag/_vdb/_qdrant.py:182-198]().
- **`MilvusLiteStore`**: Generates deterministic primary entity IDs [src/agentscope/rag/_vdb/_milvus_lite.py:195-212]().
- **`MongoDBStore`**: Utilizes unique document-chunk hashes for record IDs [src/agentscope/rag/_vdb/_mongodb.py:196-215]().
- **`ElasticsearchStore`**: Relies on a deterministic `_record_id` helper for bulk upserts [src/agentscope/rag/_vdb/_elasticsearch.py:124-137]().

Sources: [src/agentscope/rag/_vdb/_qdrant.py:182-198](), [src/agentscope/rag/_vdb/_milvus_lite.py:195-212](), [src/agentscope/rag/_vdb/_elasticsearch.py:124-137](), [src/agentscope/rag/_vdb/_mongodb.py:196-215]()

### Metadata Filtering
Payload filtering restricts retrieval scopes through the `metadata_filter` argument [src/agentscope/rag/_knowledge.py:107-120](). Each backend maps this dictionary into native query parameters:
- **MongoDB**: Injected into the `filter` clause of the `$vectorSearch` aggregation stage [src/agentscope/rag/_vdb/_mongodb.py:31-73]().
- **Elasticsearch**: Translated to boolean term queries within the hybrid search execution context [src/agentscope/rag/_vdb/_elasticsearch.py:171-186]().
- **Milvus Lite**: Bound to the expression evaluation engine via string filtering parameters [src/agentscope/rag/_vdb/_milvus_lite.py:26-52]().

Sources: [src/agentscope/rag/_knowledge.py:107-120](), [src/agentscope/rag/_vdb/_mongodb.py:31-73](), [src/agentscope/rag/_vdb/_elasticsearch.py:171-186](), [src/agentscope/rag/_vdb/_milvus_lite.py:26-52]()

### Installation Extras
Optional database dependencies are managed via `pyproject.toml` extras to keep the core SDK footprint minimal:

```bash
# Install individual backends
pip install "agentscope[vdb-qdrant]"
pip install "agentscope[vdb-milvus]"
pip install "agentscope[vdb-mongodb]"
pip install "agentscope[vdb-elasticsearch]"

# Install all vector store dependencies
pip install "agentscope[full]"
```
Sources: [pyproject.toml:127-133](), [pyproject.toml:175-194]()

---

# Page: Long-term Memory

# Long-term Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/long_term_memory/mem0/README.md](examples/long_term_memory/mem0/README.md)
- [examples/long_term_memory/mem0/oss_demo.py](examples/long_term_memory/mem0/oss_demo.py)
- [examples/long_term_memory/reme/README.md](examples/long_term_memory/reme/README.md)
- [examples/long_term_memory/reme/reme_demo.py](examples/long_term_memory/reme/reme_demo.py)
- [src/agentscope/agent/_realtime/_agent.py](src/agentscope/agent/_realtime/_agent.py)
- [src/agentscope/middleware/_longterm_memory/_agentic_memory/_middleware.py](src/agentscope/middleware/_longterm_memory/_agentic_memory/_middleware.py)
- [src/agentscope/middleware/_longterm_memory/_mem0/__init__.py](src/agentscope/middleware/_longterm_memory/_mem0/__init__.py)
- [src/agentscope/middleware/_longterm_memory/_mem0/_agentscope_adapter.py](src/agentscope/middleware/_longterm_memory/_mem0/_agentscope_adapter.py)
- [src/agentscope/middleware/_longterm_memory/_mem0/_middleware.py](src/agentscope/middleware/_longterm_memory/_mem0/_middleware.py)
- [src/agentscope/middleware/_longterm_memory/_mem0/_tools.py](src/agentscope/middleware/_longterm_memory/_mem0/_tools.py)
- [src/agentscope/middleware/_longterm_memory/_reme/_config.py](src/agentscope/middleware/_longterm_memory/_reme/_config.py)
- [src/agentscope/middleware/_longterm_memory/_reme/_middleware.py](src/agentscope/middleware/_longterm_memory/_reme/_middleware.py)
- [tests/middleware_filesystem_memory_test.py](tests/middleware_filesystem_memory_test.py)
- [tests/realtime_agent_test.py](tests/realtime_agent_test.py)
- [tests/reme_middleware_test.py](tests/reme_middleware_test.py)
- [tests/webrtc_audio_transport_test.py](tests/webrtc_audio_transport_test.py)

</details>



## Purpose and Scope

Long-term memory in AgentScope provides agents with the capability to persist and retrieve information across distinct sessions and conversations [src/agentscope/middleware/_longterm_memory/_reme/_middleware.py:4-12](). Unlike short-term agent context, which is bounded by model token limits, long-term memory allows an `Agent` to recall durable facts, user preferences, and historical decisions [src/agentscope/middleware/_longterm_memory/_reme/_middleware.py:78-85]().

AgentScope implements this functionality via the middleware system [src/agentscope/middleware/_longterm_memory/_reme/_middleware.py:9-31](). Memory hooks intercept the agent's reasoning loop to handle retrieval and write-back without altering core agent logic [src/agentscope/middleware/_longterm_memory/_reme/_middleware.py:14-31](). Three primary backends are supported: **ReMe** (AgentScope's native file-based memory) [src/agentscope/middleware/_longterm_memory/_reme/_middleware.py:4-12](), **Mem0** [examples/long_term_memory/mem0/README.md:3-8](), and **Agentic Memory** (filesystem Markdown memory) [src/agentscope/middleware/_longterm_memory/_agentic_memory/_middleware.py:2-7]().

Sources: [src/agentscope/middleware/_longterm_memory/_reme/_middleware.py:4-31](), [examples/long_term_memory/mem0/README.md:3-8](), [src/agentscope/middleware/_longterm_memory/_agentic_memory/_middleware.py:2-7]()

---

## Architecture & Data Flow

The long-term memory architecture bridges the "Natural Language Space" (where users speak and models reason over message histories) to the "Code Entity Space" (where vector stores, embedded apps, background tasks, and filesystem stores execute).

Title: Memory Middleware Execution & Data Flow
```mermaid
sequenceDiagram
    participant User as "NaturalLanguageUser"
    participant Agent as "agentscope.agent.Agent"
    participant MW as "ReMeMiddleware / Mem0Middleware / AgenticMemoryMiddleware"
    participant Backend as "ReMe App / Mem0 Client / LocalWorkspace"
    participant State as "agentscope.state.AgentState"

    User->>Agent: "UserMsg input"
    Agent->>MW: "on_reply (pre-hook)"
    Note over MW,Backend: "Extract query text and trigger background search / index read"
    MW->>Backend: "_async_search() / run_job('search') / read MEMORY.md"

    loop "Reasoning Loop"
        Agent->>MW: "on_reasoning (poll)"
        MW->>Backend: "Check search completion / file read"
        alt "Search Finished"
            Backend-->>MW: "Return memory results"
            MW->>State: "Append AssistantMsg (name='memory') with HintBlock"
        end
        Agent->>Agent: "Model call with injected memory hint"
    end

    Agent->>MW: "on_reply (post-hook)"
    MW->>Backend: "auto_memory / add_memory write-back / Write tool"
    Note over Backend: "Persist new conversation exchange or markdown file"
```
Sources: [src/agentscope/middleware/_longterm_memory/_reme/_middleware.py:14-31](), [examples/long_term_memory/mem0/README.md:131-146](), [examples/long_term_memory/reme/README.md:87-101](), [src/agentscope/middleware/_longterm_memory/_agentic_memory/_middleware.py:4-7]()

---

## ReMe Middleware

`ReMeMiddleware` embeds the [ReMe](https://github.com/agentscope-ai/ReMe) file-based memory toolkit directly in-process [src/agentscope/middleware/_longterm_memory/_reme/_middleware.py:4-12](). It listens to conversations via the `on_reply` hook and triggers LLM-backed jobs for summarization and indexing [src/agentscope/middleware/_longterm_memory/_reme/_middleware.py:14-17]().

### Configuration and Lifecycle
The embedded ReMe application is initialized lazily on the first invocation [src/agentscope/middleware/_longterm_memory/_reme/_middleware.py:91-113](). User-tunable parameters are defined under `ReMeMiddleware.Parameters`:

| Parameter | Type | Description |
|:---|:---|:---|
| `workspace_dir` | `str` | Directory path where memory cards and search indexes are stored [examples/long_term_memory/reme/README.md:54](). |
| `chat_model` | `ChatModelBase \| None` | Fixed chat model injected into ReMe's LLM component to drive `auto_memory` write-back [src/agentscope/middleware/_longterm_memory/_reme/_middleware.py:140-149](). |
| `embedding_model` | `EmbeddingModelBase \| None` | Embedding model injected into ReMe; enables semantic vector search when provided (otherwise defaults to BM25 keyword search) [src/agentscope/middleware/_longterm_memory/_reme/_middleware.py:151-161](). |
| `mode` | `Literal` | Retrieval control mode: `"static_control"`, `"agent_control"`, or `"both"` [src/agentscope/middleware/_longterm_memory/_reme/_middleware.py:163-167](). |

### ReMe Job Pipeline
The embedded ReMe application executes specific background jobs defined in `_build_reme_app_config` [src/agentscope/middleware/_longterm_memory/_reme/_config.py:77-80]():
- `auto_memory`: Records conversation exchanges into daily Markdown cards [src/agentscope/middleware/_longterm_memory/_reme/_config.py:137-149]().
- `index_update_loop`: A background file watcher that updates search indexes when memory cards change [src/agentscope/middleware/_longterm_memory/_reme/_config.py:84-106]().
- `auto_dream`: A consolidation phase aggregating daily cards into digest nodes and interest topics [src/agentscope/middleware/_longterm_memory/_reme/_config.py:159-179]().
- `reindex`: Rebuilds the search index synchronously from disk [src/agentscope/middleware/_longterm_memory/_reme/_config.py:120-136]().

Sources: [src/agentscope/middleware/_longterm_memory/_reme/_middleware.py:4-167](), [src/agentscope/middleware/_longterm_memory/_reme/_config.py:77-179](), [examples/long_term_memory/reme/README.md:54]()

---

## Mem0 Middleware

`Mem0Middleware` integrates the [Mem0](https://github.com/mem0ai/mem0) library, supporting both open-source self-hosted backends (`mem0.AsyncMemory`) and the hosted Mem0 Platform (`mem0.AsyncMemoryClient`) [examples/long_term_memory/mem0/README.md:10-17]().

### AgentScope Model Adapters
When utilizing the open-source backend without a pre-built client, AgentScope bridges its own models to Mem0 via model adapters [src/agentscope/middleware/_longterm_memory/_mem0/_agentscope_adapter.py:8-16](). These adapters wrap `ChatModelBase` and `EmbeddingModelBase` instances, running synchronous Mem0 calls across an asynchronous event loop thread [src/agentscope/middleware/_longterm_memory/_mem0/_agentscope_adapter.py:63-145]().

### Construction Paths
`Mem0Middleware` supports three construction patterns:
1. **Models only**: Pass `chat_model` and `embedding_model` alongside `user_id` to build an internal OSS `AsyncMemory` instance [examples/long_term_memory/mem0/README.md:44-51]().
2. **Models + `mem0_config`**: Supply a custom `MemoryConfig` (e.g., custom vector store or history path) where `.llm` and `.embedder` slots are automatically overridden by AgentScope model adapters [examples/long_term_memory/mem0/README.md:60-72]().
3. **Pre-built client**: Pass an explicit `client` (`AsyncMemory` or `AsyncMemoryClient`), which takes absolute precedence over model parameters [examples/long_term_memory/mem0/README.md:74-94]().

Sources: [src/agentscope/middleware/_longterm_memory/_mem0/_agentscope_adapter.py:8-145](), [examples/long_term_memory/mem0/README.md:10-110]()

---

## Agentic Memory (Filesystem Markdown Memory)

Agentic Memory provides a workspace-local, file-based memory system where agents manage their own durable records in Markdown format [src/agentscope/middleware/_longterm_memory/_agentic_memory/_middleware.py:2-7]().

### Mechanics & Structure
- **Bounded Index (`MEMORY.md`)**: The middleware injects a structured index into the system prompt pointing to workspace memory files categorized by type (`user`, `feedback`, `project`, `reference`) [src/agentscope/middleware/_longterm_memory/_agentic_memory/_middleware.py:44-62]().
- **Direct File Manipulation**: Unlike ReMe or Mem0 which use automated background listeners or specific search/add tools, Agentic Memory leverages standard filesystem capabilities (such as the `Write` tool) to let the agent directly update its memory store when instructed or when important user preferences/feedback emerge [src/agentscope/middleware/_longterm_memory/_agentic_memory/_middleware.py:44-57]().
- **Asynchronous Hinting**: Relevant topic files can be asynchronously surfaced as hint blocks during reasoning turns to provide contextual background [src/agentscope/middleware/_longterm_memory/_agentic_memory/_middleware.py:4-7]().

Sources: [src/agentscope/middleware/_longterm_memory/_agentic_memory/_middleware.py:2-62]()

---

## Control Modes

Both `ReMeMiddleware` and `Mem0Middleware` support three operational modes via the `mode` parameter:

1. **`static_control`**: Automatic retrieval and injection. The middleware queries the memory backend prior to reasoning and appends a `HintBlock` inside an `AssistantMsg` (named `"memory"`) directly into `state.context` [src/agentscope/middleware/_longterm_memory/_reme/_middleware.py:19-23](), [examples/long_term_memory/mem0/README.md:131-146](). Write-back occurs automatically after the reply [src/agentscope/middleware/_longterm_memory/_reme/_middleware.py:19-23]().
2. **`agent_control`**: On-demand tool use. The middleware lists search and write tools to the agent's toolkit [src/agentscope/middleware/_longterm_memory/_reme/_middleware.py:24-25](). No automatic retrieval or context injection is performed [src/agentscope/middleware/_longterm_memory/_reme/_middleware.py:24-25]().
3. **`both`**: Combines both mechanisms, enabling automatic context injection alongside agent-callable search and write tools [src/agentscope/middleware/_longterm_memory/_reme/_middleware.py:26]().

Sources: [src/agentscope/middleware/_longterm_memory/_reme/_middleware.py:18-27](), [examples/long_term_memory/mem0/README.md:126-166]()

---

## Code Entity Mapping

The following diagrams bridge high-level long-term memory concepts in Natural Language Space to concrete classes and files in the AgentScope codebase.

Title: Long-term Memory Code Entity Architecture
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLQ["UserQueryAndPromptContext"]
        NLR["RetrievedMemoryHint"]
        NLT["AgentMemoryToolCall"]
    end

    subgraph "CodeEntitySpace"
        MB["MiddlewareBase [src/agentscope/middleware/_base.py]"]
        RMM["ReMeMiddleware [src/agentscope/middleware/_longterm_memory/_reme/_middleware.py]"]
        M0M["Mem0Middleware [src/agentscope/middleware/_longterm_memory/_mem0/_middleware.py]"]
        AMM["AgenticMemoryMiddleware [src/agentscope/middleware/_longterm_memory/_agentic_memory/_middleware.py]"]

        ASL["AgentScopeLLM [src/agentscope/middleware/_longterm_memory/_mem0/_agentscope_adapter.py]"]
        ASE["AgentScopeEmbedding [src/agentscope/middleware/_longterm_memory/_mem0/_agentscope_adapter.py]"]

        ST1["_SearchMemoryTool [src/agentscope/middleware/_longterm_memory/_mem0/_tools.py]"]
        ST2["_AddMemoryTool [src/agentscope/middleware/_longterm_memory/_mem0/_tools.py]"]
    end

    NLQ --> RMM
    NLQ --> M0M
    NLQ --> AMM
    RMM --> NLR
    M0M --> NLR
    AMM --> NLR
    NLT --> ST1
    NLT --> ST2

    MB --> RMM
    MB --> M0M
    MB --> AMM
    M0M --> ASL
    M0M --> ASE
    M0M --> ST1
    M0M --> ST2
```
Sources: [src/agentscope/middleware/_base.py:1-50](), [src/agentscope/middleware/_longterm_memory/_reme/_middleware.py:88-130](), [src/agentscope/middleware/_longterm_memory/_mem0/_middleware.py:86-141](), [src/agentscope/middleware/_longterm_memory/_agentic_memory/_middleware.py:1-25]()

Title: Memory State Flow and Tool Integration
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        S1["UserPromptInput"]
        S2["MemorySearchQuery"]
        S3["MemoryWriteBack"]
    end

    subgraph "CodeEntitySpace"
        C1["Agent.reply_stream [src/agentscope/agent.py]"]
        C2["ReMeMiddleware.on_reply [src/agentscope/middleware/_longterm_memory/_reme/_middleware.py]"]
        C3["Mem0Middleware.on_reply [src/agentscope/middleware/_longterm_memory/_mem0/_middleware.py]"]
        C4["Toolkit [src/agentscope/tool/_toolkit.py]"]
    end

    S1 --> C1
    C1 --> C2
    C1 --> C3
    C2 --> C4
    C3 --> C4
    S2 --> C4
    S3 --> C2
    S3 --> C3
```
Sources: [src/agentscope/middleware/_longterm_memory/_reme/_middleware.py:1-100](), [src/agentscope/middleware/_longterm_memory/_mem0/_middleware.py:1-120]()

---

# Page: Agent Service (Backend)

# Agent Service (Backend)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/agent_service/main.py](examples/agent_service/main.py)
- [src/agentscope/app/_app.py](src/agentscope/app/_app.py)
- [src/agentscope/app/_lifespan.py](src/agentscope/app/_lifespan.py)
- [src/agentscope/app/_service/_chat.py](src/agentscope/app/_service/_chat.py)
- [src/agentscope/app/message_bus/__init__.py](src/agentscope/app/message_bus/__init__.py)
- [src/agentscope/app/message_bus/_in_memory_message_bus.py](src/agentscope/app/message_bus/_in_memory_message_bus.py)
- [tests/in_memory_message_bus_test.py](tests/in_memory_message_bus_test.py)
- [tests/service_team_failure_report_test.py](tests/service_team_failure_report_test.py)

</details>



The Agent Service is a FastAPI-based, multi-tenant, and multi-session backend built with AgentScope v2 [src/agentscope/app/_app.py:113-140](). It transitions AgentScope from a local SDK into a managed service capable of persistent storage, background task scheduling, distributed locking, and cross-platform channel integration [src/agentscope/app/_lifespan.py:37-49]().

## System Architecture

The service follows a layered architecture where the FastAPI application factory wires together core managers and services [src/agentscope/app/_lifespan.py:37-49](). These components are managed through a unified lifespan context to ensure graceful startup and shutdown of persistent resources like Redis, vector stores, and background workers [src/agentscope/app/_lifespan.py:37-103]().

### Entity Relationship: Logic to Code (Architecture Map)

The following diagram maps high-level system concepts to their corresponding classes and identifiers in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_App["App Factory"]
        NL_Storage["Persistence"]
        NL_Bus["Communication"]
        NL_Access["Resource Guard"]
        NL_Chat["Task Runner"]
        NL_Sched["Task Scheduler"]
        NL_Channel["External Platforms"]
        NL_Ws["Workspace Management"]
        NL_Kb["Knowledge Base"]
    end

    subgraph "Code Entity Space"
        NL_App --- create_app["create_app (src/agentscope/app/_app.py)"]
        NL_Storage --- StorageBase["StorageBase (src/agentscope/app/storage.py)"]
        NL_Bus --- MessageBus["MessageBus (src/agentscope/app/message_bus/_base.py)"]
        NL_Access --- ResourceAccessService["ResourceAccessService (src/agentscope/app/_service/_access.py)"]
        NL_Chat --- ChatService["ChatService (src/agentscope/app/_service/_chat.py)"]
        NL_Sched --- SchedulerManager["SchedulerManager (src/agentscope/app/_lifespan.py)"]
        NL_Channel --- ChannelBase["ChannelBase (src/agentscope/app/channel/_base.py)"]
        NL_Ws --- WorkspaceManagerBase["WorkspaceManagerBase (src/agentscope/app/workspace_manager.py)"]
        NL_Kb --- KnowledgeBaseManagerBase["KnowledgeBaseManagerBase (src/agentscope/app/rag/knowledge_base_manager.py)"]
    end
```
Sources: [src/agentscope/app/_app.py:113-140](), [src/agentscope/app/_service/_chat.py:143-156](), [src/agentscope/app/_lifespan.py:94-102]()

### Service Subsystems: Natural Language to Code Entity Mapping

The following diagram bridges additional runtime service abstractions to their code definitions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Router["Chat Router"]
        NL_Token["Download Tokens"]
        NL_Template["Subagent Templates"]
        NL_Bg["Background Tasks"]
        NL_Cancel["Cancel Dispatcher"]
    end

    subgraph "Code Entity Space"
        NL_Router --- chat_router["chat_router (src/agentscope/app/_router/_chat.py)"]
        NL_Token --- sign_download_token["sign_download_token (src/agentscope/app/_service/_download_token.py)"]
        NL_Template --- SubAgentTemplate["SubAgentTemplate (src/agentscope/app/_types.py)"]
        NL_Bg --- BackgroundTaskManager["BackgroundTaskManager (src/agentscope/app/_manager/_background_task_manager.py)"]
        NL_Cancel --- CancelDispatcher["CancelDispatcher (src/agentscope/app/_lifespan.py)"]
    end
```
Sources: [src/agentscope/app/_types.py:58-63](), [src/agentscope/app/_lifespan.py:79-83](), [src/agentscope/app/_lifespan.py:11-15]()

## Core Components

### Application Factory & Lifespan
The `create_app` function is the primary entry point for embedding or running the service [src/agentscope/app/_app.py:113-140](). It initializes the FastAPI instance and attaches core managers (`Storage`, `MessageBus`, `WorkspaceManager`, `KnowledgeBaseManager`) to `app.state`. The `lifespan` context manager [src/agentscope/app/_lifespan.py:37-49]() handles the ordered initialization of these resources using an `AsyncExitStack` [src/agentscope/app/_lifespan.py:60-70](). This includes setting up `BackgroundTaskManager`, `SchedulerManager`, `WakeupDispatcher`, and `CancelDispatcher` for managing asynchronous operations and scheduled tasks [src/agentscope/app/_lifespan.py:79-103]().

For details, see [Application Factory & Lifespan](#7.1).

Sources: [src/agentscope/app/_app.py:113-140](), [src/agentscope/app/_lifespan.py:37-70](), [src/agentscope/app/_lifespan.py:79-103]()

### Chat Service & Session Management
The `ChatService` [src/agentscope/app/_service/_chat.py:143-156]() is the central execution engine. It handles agent assembly at runtime, including wiring `InboxMiddleware`, `SOPStepSubmitMiddleware`, `StateChangeMiddleware`, `ToolOffloadMiddleware`, and `TeamMemberLoopMiddleware` [src/agentscope/app/_service/_chat.py:47-54](). It uses the `MessageBus` for distributed locking to guarantee at most one chat run per session across all processes [src/agentscope/app/_service/_chat.py:143-156](). The service also manages event persistence and handles Human-in-the-Loop (HITL) parking and wake-up mechanisms [src/agentscope/app/_service/_chat.py:143-156]().

For details, see [Chat Service & Session Management](#7.2).

Sources: [src/agentscope/app/_service/_chat.py:47-54](), [src/agentscope/app/_service/_chat.py:143-195]()

### Storage Backends
Persistence is abstracted through the `StorageBase` interface. The service supports backends like `RedisStorage` [examples/agent_service/main.py:50-53]() and SQL storage to persist records such as `AgentRecord`, `SessionRecord`, and team configurations [src/agentscope/app/_service/_chat.py:36-43](). Data models are defined in the storage module and are used for both internal persistence and API schemas. Alembic migrations are used for managing schema changes in SQL databases.

For details, see [Storage Backends](#7.3).

Sources: [src/agentscope/app/_service/_chat.py:36-43](), [examples/agent_service/main.py:50-53]()

### API Routers & Schemas
The service exposes REST API routers for agents, chat, sessions, credentials, knowledge bases, models, and workspaces [src/agentscope/app/_app.py:17-37](). The chat router provides endpoints for session interaction, while events are delivered via a separate SSE stream [src/agentscope/app/_service/_chat.py:9-13](). Shared dependencies provide clean access to backend resources. Pydantic schemas define request and response structures, while resource access policies and download tokens are managed centrally [src/agentscope/app/_app.py:136-138]().

For details, see [API Routers & Schemas](#7.4).

Sources: [src/agentscope/app/_app.py:17-37](), [src/agentscope/app/_service/_chat.py:9-13](), [src/agentscope/app/_app.py:136-138]()

### Multi-Agent Teams & Sub-Agent Orchestration
The service supports complex orchestration through `SubAgentTemplate` blueprints [src/agentscope/app/_types.py:58-63](). Developers can register custom templates at `create_app` [examples/agent_service/main.py:111-148](). Leaders can use tools to spawn workers. Projectors ensure that Human-in-the-Loop (HITL) requests from sub-agents are projected to the leader's UI session, facilitating team collaboration and permission inheritance [src/agentscope/app/_service/_chat.py:70-70]().

For details, see [Multi-Agent Teams & Sub-Agent Orchestration](#7.5).

Sources: [src/agentscope/app/_service/_chat.py:70-70](), [src/agentscope/app/_types.py:58-63](), [examples/agent_service/main.py:111-148]()

### Channel Integrations
External platform integrations like `DingTalkChannel`, `DiscordChannel`, and `FeishuChannel` are supported [examples/agent_service/main.py:11-16](). The `ChannelLifecycleDispatcher` manages platform-to-session bindings and heartbeat loops [src/agentscope/app/_lifespan.py:154-164](). For external chat platforms, the service handles platform-specific event adapters and capability mappings. Channel workers can run out-of-process, allowing for scalable and distributed channel management [src/agentscope/app/_lifespan.py:153-164]().

For details, see [Channel Integrations](#7.6).

Sources: [src/agentscope/app/_lifespan.py:153-164](), [examples/agent_service/main.py:11-16]()

### Scheduling & Background Tasks
The application manages recurring workflows and asynchronous long-running tool tasks via `SchedulerManager` and `BackgroundTaskManager` [src/agentscope/app/_lifespan.py:79-102](). Scheduled triggers and cancellations are handled seamlessly through message bus mechanisms and dedicated cancel dispatchers.

For details, see [Scheduling & Background Tasks](#7.7).

Sources: [src/agentscope/app/_lifespan.py:79-102]()

## Execution Flow

The following sequence diagram illustrates how a chat request is handled, from the service entry to background execution and event publishing.

```mermaid
sequenceDiagram
    participant UI as "Web UI / Client"
    participant Router as "chat_router"
    participant Registry as "ChatRunRegistry"
    participant Bus as "MessageBus"
    participant Service as "ChatService"
    participant Agent as "Agent Instance"

    UI->>Router: "POST /chat (ChatRequest)"
    alt New User Message / Continue
        Router->>Registry: "spawn(chat_service.run(...))"
        Registry->>Service: "run(user_id, session_id, agent_id, input_msg)"
        Service->>Bus: "session_run(session_id)"
        Service->>Agent: "reply(input_msg)"
        Agent->>Bus: "publish_session_event(AgentEvent)"
        Bus-->>UI: "SSE Stream"
        Service->>Bus: "Lock Released"
    else HITL Resume
        Router->>Router: "resolve worker session"
        Router->>Bus: "enqueue_run_trigger"
        Bus-->>Service: "dispatches trigger"
        Service->>Bus: "session_run(worker_session_id)"
        Service->>Agent: "reply(HITL_result)"
        Agent->>Bus: "publish_session_event(AgentEvent)"
        Bus-->>UI: "SSE Stream"
        Service->>Bus: "Lock Released"
    end
```
Sources: [src/agentscope/app/_service/_chat.py:9-13](), [src/agentscope/app/_service/_chat.py:143-156]()

## Child Pages
- [Application Factory & Lifespan](#7.1) — create_app wiring, lifespan startup/shutdown, BackgroundTaskManager, SchedulerManager, WakeupDispatcher, CancelDispatcher, message bus.
- [Chat Service & Session Management](#7.2) — ChatService internals: agent assembly, session locking, reply_stream iteration, event persistence, HITL parking, wake-up, error handling.
- [Storage Backends](#7.3) — StorageBase interface, Redis storage, SQL storage with alembic migrations, data models, storage utilities.
- [API Routers & Schemas](#7.4) — All FastAPI routers and Pydantic schemas, deps.py injection, resource access policy, download tokens.
- [Multi-Agent Teams & Sub-Agent Orchestration](#7.5) — Leader-Worker orchestration: AgentCreate, AgentInvite, TeamSay, TeamDelete tools, SubAgentTemplate, permission inheritance, team sessions.
- [Channel Integrations](#7.6) — ChannelBase, registry, routing config, session scopes, Feishu, Discord, DingTalk, out-of-process channel worker, lifecycle dispatcher, wiki tools.
- [Scheduling & Background Tasks](#7.7) — SchedulerManager, schedule tools (create/delete), schedule router/schema/storage model, background task manager and cancel dispatcher.

---

# Page: Application Factory & Lifespan

# Application Factory & Lifespan

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/agent_service/main.py](examples/agent_service/main.py)
- [examples/web_ui/frontend/src/pages/schedule/create-schedule-dialog.tsx](examples/web_ui/frontend/src/pages/schedule/create-schedule-dialog.tsx)
- [examples/web_ui/frontend/src/pages/schedule/schedule-utils.ts](examples/web_ui/frontend/src/pages/schedule/schedule-utils.ts)
- [src/agentscope/app/_app.py](src/agentscope/app/_app.py)
- [src/agentscope/app/_bus_ops.py](src/agentscope/app/_bus_ops.py)
- [src/agentscope/app/_lifespan.py](src/agentscope/app/_lifespan.py)
- [src/agentscope/app/_manager/_background_task_manager.py](src/agentscope/app/_manager/_background_task_manager.py)
- [src/agentscope/app/_manager/_cancel_dispatcher.py](src/agentscope/app/_manager/_cancel_dispatcher.py)
- [src/agentscope/app/_manager/_chat_input_queue.py](src/agentscope/app/_manager/_chat_input_queue.py)
- [src/agentscope/app/_manager/_scheduler/_scheduler_manager.py](src/agentscope/app/_manager/_scheduler/_scheduler_manager.py)
- [src/agentscope/app/_manager/_scheduler/_tools/_schedule_create.py](src/agentscope/app/_manager/_scheduler/_tools/_schedule_create.py)
- [src/agentscope/app/_manager/_scheduler/_tools/_schedule_delete.py](src/agentscope/app/_manager/_scheduler/_tools/_schedule_delete.py)
- [src/agentscope/app/_manager/_wakeup_dispatcher.py](src/agentscope/app/_manager/_wakeup_dispatcher.py)
- [src/agentscope/app/_router/_schedule.py](src/agentscope/app/_router/_schedule.py)
- [src/agentscope/app/_router/_schema/_schedule.py](src/agentscope/app/_router/_schema/_schedule.py)
- [src/agentscope/app/_service/_chat.py](src/agentscope/app/_service/_chat.py)
- [src/agentscope/app/message_bus/__init__.py](src/agentscope/app/message_bus/__init__.py)
- [src/agentscope/app/message_bus/_base.py](src/agentscope/app/message_bus/_base.py)
- [src/agentscope/app/message_bus/_in_memory_message_bus.py](src/agentscope/app/message_bus/_in_memory_message_bus.py)
- [src/agentscope/app/message_bus/_keys.py](src/agentscope/app/message_bus/_keys.py)
- [src/agentscope/app/message_bus/_redis_message_bus.py](src/agentscope/app/message_bus/_redis_message_bus.py)
- [src/agentscope/app/middleware/_tool_offload_middleware.py](src/agentscope/app/middleware/_tool_offload_middleware.py)
- [src/agentscope/app/storage/_model/_schedule.py](src/agentscope/app/storage/_model/_schedule.py)
- [tests/in_memory_message_bus_test.py](tests/in_memory_message_bus_test.py)
- [tests/schedule_router_test.py](tests/schedule_router_test.py)
- [tests/service_cancel_dispatcher_test.py](tests/service_cancel_dispatcher_test.py)
- [tests/service_inbox_middleware_test.py](tests/service_inbox_middleware_test.py)
- [tests/service_message_bus_test.py](tests/service_message_bus_test.py)
- [tests/service_scheduler_test.py](tests/service_scheduler_test.py)
- [tests/service_team_failure_report_test.py](tests/service_team_failure_report_test.py)
- [tests/service_wakeup_dispatcher_test.py](tests/service_wakeup_dispatcher_test.py)
- [tests/tool_offload_middleware_test.py](tests/tool_offload_middleware_test.py)

</details>



## Purpose and Scope

This page documents the application factory (`create_app`) and lifespan management system in the AgentScope Agent Service backend `[src/agentscope/app/_app.py:115-143]`, `[src/agentscope/app/_lifespan.py:37-49]`. It covers how core infrastructure components such as `StorageBase`, `MessageBus`, `WorkspaceManagerBase`, `KnowledgeBaseManagerBase`, hubs, and channels are wired together, how the `AsyncExitStack` manages startup and shutdown lifecycles, and how managers and dispatchers (`BackgroundTaskManager`, `SchedulerManager`, `WakeupDispatcher`, `CancelDispatcher`) coordinate asynchronous execution `[src/agentscope/app/_lifespan.py:60-171]`.

Sources: `[src/agentscope/app/_app.py:115-143]()`, `[src/agentscope/app/_lifespan.py:37-171]()`

---

## Application Factory (`create_app`)

The `create_app` function serves as the primary entry point for embedding AgentScope into an existing FastAPI application or running it as a standalone service `[src/agentscope/app/_app.py:115-143]`. It automatically registers all built-in routers (such as `agent_router`, `chat_router`, `session_router`, `mcp_router`, `skill_router`, and `schedule_router`) and assigns the core infrastructure components to `app.state` `[src/agentscope/app/_app.py:17-37]`, `[src/agentscope/app/_app.py:115-143]`.

### Component Wiring Table

| Component | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Storage** | `StorageBase` | Persistence layer for agents, sessions, and messages `[src/agentscope/app/_app.py:170-172]()` |
| **Message Bus** | `MessageBus` | Cross-session inbox delivery, event fan-out, and distributed locking `[src/agentscope/app/_app.py:173-178]()` |
| **Workspace** | `WorkspaceManagerBase` | Manages sandboxed environments, skills, and MCP servers per session `[src/agentscope/app/_app.py:179-184]()` |
| **Knowledge Base** | `KnowledgeBaseManagerBase` | Orchestrates RAG pipelines and vector store handles `[src/agentscope/app/_app.py:185-191]()` |
| **Hubs** | `MCPHubBase`, `SkillHubBase` | External registries for browsing and installing tools and skills `[src/agentscope/app/_app.py:124-125]()` |
| **Channels** | `ChannelBase` | External platform integrations (e.g., Discord, Feishu, DingTalk) `[src/agentscope/app/_app.py:137]()` |

Sources: `[src/agentscope/app/_app.py:115-143]()`, `[src/agentscope/app/_app.py:170-191]()`

### Natural Language to Code Entity Mapping

Diagram: Application Component Mapping
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Storage_Backend"]
        B["Communication_Bus"]
        C["Workspace_Manager"]
        D["Knowledge_Manager"]
        E["Channel_Integrations"]
    end

    subgraph "Code_Entity_Space"
        A1["StorageBase"]
        B1["MessageBus"]
        C1["WorkspaceManagerBase"]
        D1["KnowledgeBaseManagerBase"]
        E1["ChannelBase"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    E --- E1

    A1 --> F["create_app"]
    B1 --> F
    C1 --> F
    D1 --> F
    E1 --> F
```
Sources: `[src/agentscope/app/_app.py:115-143]()`, `[src/agentscope/app/_app.py:170-191]()`

---

## Lifespan Startup & Shutdown (`lifespan`)

The application lifespan is managed by an asynchronous context manager utilizing an `AsyncExitStack` `[src/agentscope/app/_lifespan.py:37-49]`. This guarantees that resources are initialized in a deterministic order and torn down in exact reverse order, preventing resource leaks even if an exception occurs during startup `[src/agentscope/app/_lifespan.py:40-46]`.

### Startup Sequence

1.  **Core Infrastructure**: Enters `storage`, `message_bus`, and `workspace_manager` contexts `[src/agentscope/app/_lifespan.py:60-63]()`.
2.  **RAG & Blob Storage**: Enters `knowledge_base_manager` (which enters the bound vector store concurrently) and `blob_store` if configured `[src/agentscope/app/_lifespan.py:64-69]()`.
3.  **Hubs**: Enters all registered `mcp_hubs` and `skill_hubs` so clients maintain persistent connection state across catalog requests `[src/agentscope/app/_lifespan.py:73-77]()`.
4.  **Managers**:
    *   `BackgroundTaskManager`: Tracks offloaded long-running tool tasks `[src/agentscope/app/_lifespan.py:79-82]()`.
    *   `ChatRunRegistry`: Maintains a per-process registry of in-flight chat-run `asyncio.Task` instances `[src/agentscope/app/_lifespan.py:84-89]()`.
    *   `SchedulerManager`: Manages cron timers and scheduled executions `[src/agentscope/app/_lifespan.py:94-102]()`.
5.  **Services & Dispatchers**: Instantiates `ResourceAccessService`, `ChatService`, channel subsystems, and background dispatchers (`WakeupDispatcher`, `CancelDispatcher`, `ChannelLifecycleDispatcher`) `[src/agentscope/app/_lifespan.py:108-171]()`.

Sources: `[src/agentscope/app/_lifespan.py:37-171]()`, `[src/agentscope/app/_manager/_scheduler/_scheduler_manager.py:100-150]()`

Diagram: Lifespan Execution Sequence
```mermaid
sequenceDiagram
    participant App as "create_app"
    participant Life as "lifespan (AsyncExitStack)"
    participant Bus as "MessageBus"
    participant Sched as "SchedulerManager"
    participant Reg as "ChatRunRegistry"

    App->>Life: "Enter lifespan(app)"
    Life->>Bus: "__aenter__()"
    Life->>Reg: "__aenter__()"
    Life->>Sched: "__aenter__()"

    Note over Life, Sched: "Services and Dispatchers active"

    Sched->>Bus: "enqueue_run_trigger / deliver_to_inbox"

    Life->>Sched: "__aexit__()"
    Life->>Reg: "__aexit__() (Cancel active tasks)"
    Life->>Bus: "__aexit__()"
```
Sources: `[src/agentscope/app/_lifespan.py:37-171]()`, `[src/agentscope/app/_manager/_scheduler/_scheduler_manager.py:100-150]()`

---

## Core Managers & Dispatchers

### BackgroundTaskManager & ChatRunRegistry
The `BackgroundTaskManager` tracks tool executions that outlive a single request cycle via `ToolOffloadMiddleware` `[src/agentscope/app/_manager/_background_task_manager.py]()`. Working alongside it, the `ChatRunRegistry` tracks active `asyncio.Task` instances for chat runs, allowing the lifespan teardown or cancellation dispatchers to cleanly stop running agents `[src/agentscope/app/_lifespan.py:84-89]`.

Sources: `[src/agentscope/app/_manager/_background_task_manager.py]()`, `[src/agentscope/app/_lifespan.py:84-89]()`

### SchedulerManager
The `SchedulerManager` owns the in-memory `AsyncIOScheduler` instance and manages scheduled task records in storage `[src/agentscope/app/_manager/_scheduler/_scheduler_manager.py:33-94]`. When a scheduled task fires, it pushes a `HintBlock` into the target session's inbox and enqueues a wakeup signal via the `MessageBus`, keeping the timer logic decoupled from `ChatService` `[src/agentscope/app/_manager/_scheduler/_scheduler_manager.py:34-43]`. The `SchedulerManager` also provides tools like `ScheduleCreate`, `ScheduleDelete`, `ScheduleList`, and `ScheduleView` for agents to interact with the scheduling system `[src/agentscope/app/_manager/_scheduler/_scheduler_manager.py:17-17]`.

Sources: `[src/agentscope/app/_manager/_scheduler/_scheduler_manager.py:33-150]()`, `[src/agentscope/app/_router/_schedule.py:61-139]()`, `[src/agentscope/app/_manager/_scheduler/_tools/_schedule_create.py]()`

### WakeupDispatcher & CancelDispatcher
These background workers bridge transport events from `MessageBus` to local process execution:
*   **WakeupDispatcher**: Drains the session wakeup queue and invokes `ChatService.run` when idle sessions receive inbound messages, cron triggers, or HITL results `[src/agentscope/app/_service/_chat.py:143-161]()`. The wakeup queue is identified by `MessageBusKeys.WAKEUP_QUEUE` `[src/agentscope/app/message_bus/_keys.py]()`.
*   **CancelDispatcher**: Subscribes to session cancellation channels, looks up active tasks in the `ChatRunRegistry`, and issues `asyncio.Task.cancel()` calls `[src/agentscope/app/_lifespan.py:84-89]()`.

Sources: `[src/agentscope/app/_service/_chat.py:143-195]()`, `[src/agentscope/app/_manager/_wakeup_dispatcher.py]()`, `[src/agentscope/app/_manager/_cancel_dispatcher.py]()`, `[src/agentscope/app/_lifespan.py:84-89]()`

### Message Bus
The `MessageBus` is a crucial component for inter-process communication and event handling within the AgentScope service. It provides several modes of operation via implementations such as `RedisMessageBus` `[src/agentscope/app/message_bus/_redis_message_bus.py:63-86]` and `InMemoryMessageBus` `[src/agentscope/app/message_bus/_in_memory_message_bus.py:31-57]`:
*   **Drain Queue (Mode A)**: Uses Redis Streams with `XRANGE` and `XDEL` in a single Lua script `[src/agentscope/app/message_bus/_redis_message_bus.py:22-28]`.
*   **Replay Log (Mode C)**: Uses Redis Streams with `XADD` and `XRANGE` without destructive deletion on read `[src/agentscope/app/message_bus/_redis_message_bus.py:63-86]`.
*   **Transient Broadcast (Mode D)**: Rides Redis Pub/Sub for live event fan-out `[src/agentscope/app/message_bus/_redis_message_bus.py:63-86]`.
*   **Distributed Lock (Mode E)**: Uses Redis `SET NX EX` primitives for cross-process synchronization.
*   **Registry Map (Mode F)**: Uses Redis hash primitives (`HSET`, `HGET`, `HDEL`) for session and worker registers `[src/agentscope/app/message_bus/_redis_message_bus.py:33-46]`.

Sources: `[src/agentscope/app/message_bus/_base.py]()`, `[src/agentscope/app/message_bus/_redis_message_bus.py:22-86]()`, `[src/agentscope/app/message_bus/_in_memory_message_bus.py:31-57]()`

Diagram: Message Bus Modes and Redis Primitives
```mermaid
graph TD
    subgraph "MessageBus_Modes"
        A[("Mode_A_Drain_Queue")] --> A1["queue_push"]
        A --> A2["queue_drain"]
        C[("Mode_C_Replay_Log")] --> C1["log_append"]
        C --> C2["log_read"]
        D[("Mode_D_Transient_Broadcast")] --> D1["publish"]
        D --> D2["subscribe"]
        E[("Mode_E_Distributed_Lock")] --> E1["acquire_lock"]
        E --> E2["release_lock"]
        F[("Mode_F_Registry_Map")] --> F1["registry_set"]
        F --> F2["registry_get"]
    end

    subgraph "Redis_Primitives"
        RA[("Redis Stream XRANGE XDEL")]
        RC[("Redis Stream XADD XRANGE")]
        RD[("Redis PubSub")]
        RE[("Redis SET NX EX")]
        RF[("Redis Hash HSET HGET HDEL")]
    end

    A1 & A2 --> RA
    C1 & C2 --> RC
    D1 & D2 --> RD
    E1 & E2 --> RE
    F1 & F2 --> RF
```
Sources: `[src/agentscope/app/message_bus/_base.py]()`, `[src/agentscope/app/message_bus/_redis_message_bus.py:22-86]()`

---

## ChatService Assembly

`ChatService` serves as the single source of truth for executing an agent against a session `[src/agentscope/app/_service/_chat.py:4-7]`. During initialization `[src/agentscope/app/_service/_chat.py:158-174]`, it wires:
*   **Middlewares**: `InboxMiddleware`, `StateChangeMiddleware`, `ToolOffloadMiddleware`, `TeamMemberLoopMiddleware`, and optional RAG/TTS middlewares `[src/agentscope/app/_service/_chat.py:47-55]`.
*   **Toolkits**: Resolves workspace tools, MCP connections, and service tools like `ScheduleCreate` and `ToolStop` through `get_toolkit` `[src/agentscope/app/_service/_chat.py:67]`.
*   **Locking**: Uses `MessageBus.session_run` to acquire a distributed lock ensuring at most one chat run executes per session across all cluster processes `[src/agentscope/app/_service/_chat.py:143-156]`.

Sources: `[src/agentscope/app/_service/_chat.py:4-174]()`

---

# Page: Chat Service & Session Management

# Chat Service & Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/agent_service/main.py](examples/agent_service/main.py)
- [src/agentscope/app/_app.py](src/agentscope/app/_app.py)
- [src/agentscope/app/_lifespan.py](src/agentscope/app/_lifespan.py)
- [src/agentscope/app/_router/_schema/_session.py](src/agentscope/app/_router/_schema/_session.py)
- [src/agentscope/app/_router/_session.py](src/agentscope/app/_router/_session.py)
- [src/agentscope/app/_service/__init__.py](src/agentscope/app/_service/__init__.py)
- [src/agentscope/app/_service/_chat.py](src/agentscope/app/_service/_chat.py)
- [src/agentscope/app/_service/_session.py](src/agentscope/app/_service/_session.py)
- [src/agentscope/app/_service/_sop.py](src/agentscope/app/_service/_sop.py)
- [src/agentscope/app/message_bus/__init__.py](src/agentscope/app/message_bus/__init__.py)
- [src/agentscope/app/message_bus/_in_memory_message_bus.py](src/agentscope/app/message_bus/_in_memory_message_bus.py)
- [src/agentscope/app/storage/__init__.py](src/agentscope/app/storage/__init__.py)
- [src/agentscope/app/storage/_model/__init__.py](src/agentscope/app/storage/_model/__init__.py)
- [src/agentscope/app/storage/_model/_session.py](src/agentscope/app/storage/_model/_session.py)
- [tests/app_sop_service_test.py](tests/app_sop_service_test.py)
- [tests/in_memory_message_bus_test.py](tests/in_memory_message_bus_test.py)
- [tests/service_inbox_handoff_test.py](tests/service_inbox_handoff_test.py)
- [tests/service_team_failure_report_test.py](tests/service_team_failure_report_test.py)
- [tests/session_service_delete_test.py](tests/session_service_delete_test.py)

</details>



## Purpose and Scope
This page details the internals of `ChatService` [src/agentscope/app/_service/_chat.py:143-156]() and session management within the AgentScope agent service backend. It covers the complete lifecycle of a chat run: dynamic agent assembly, distributed session locking, streaming event iteration, event persistence, human-in-the-loop (HITL) parking and resumption, wake-up logic, error handling, and safe state persistence using `asyncio.shield` [src/agentscope/app/_service/_chat.py:2-13]().

Sources: [src/agentscope/app/_service/_chat.py:2-13](), [src/agentscope/app/_service/_chat.py:143-156]()

---

## Service Architecture

`ChatService` [src/agentscope/app/_service/_chat.py:143-156]() acts as the single source of truth for executing agents against a session. Whether a request originates from an HTTP chat endpoint or a scheduled background wakeup, execution passes through identical validation, assembly, and persistence logic [src/agentscope/app/_service/_chat.py:4-7]().

### Agent Assembly Pipeline
Every chat turn performs a dynamic assembly of the agent to inject session-specific state, tools, and middlewares [src/agentscope/app/_service/_chat.py:4-7]().

1. **Identity Resolution**: Resolves target records via storage lookups [src/agentscope/app/_service/_chat.py:2-13]().
2. **Context Resolution**: Determines whether the session acts as a `_LeaderContext` or a `_WorkerContext` within a multi-agent team [src/agentscope/app/_service/_chat.py:99-114]().
3. **Workspace Binding**: Retrieves the per-session `Workspace` handle from `WorkspaceManagerBase` [src/agentscope/app/_service/_chat.py:46-46]().
4. **Middleware Injection**: Merges core middlewares (`InboxMiddleware`, `SteeringMiddleware`, `SOPStepSubmitMiddleware`, `StateChangeMiddleware`, `ToolOffloadMiddleware`, `TeamMemberLoopMiddleware`) with custom factories like `RAGMiddleware` and `TTSMiddleware` [src/agentscope/app/_service/_chat.py:47-55](). The `extra_agent_middlewares` parameter allows custom middleware injection [src/agentscope/app/_service/_chat.py:167-167]().
5. **Toolkit Construction**: Calls `get_toolkit` to assemble tools from workspaces, skill loaders, background tasks, and team participation protocols [src/agentscope/app/_service/_chat.py:67-67]().
6. **Agent Instantiation**: Assembles the final `Agent` instance [src/agentscope/app/_service/_chat.py:73-73](). The `custom_agent_cls` parameter allows for using a custom `Agent` subclass [src/agentscope/app/_service/_chat.py:170-170]().

Sources: [src/agentscope/app/_service/_chat.py:2-13](), [src/agentscope/app/_service/_chat.py:47-55](), [src/agentscope/app/_service/_chat.py:67-67](), [src/agentscope/app/_service/_chat.py:73-73](), [src/agentscope/app/_service/_chat.py:99-114](), [src/agentscope/app/_service/_chat.py:143-156](), [src/agentscope/app/_service/_chat.py:167-170]()

### Distributed Session Locking
To prevent race conditions across distributed cluster workers, `ChatService` leverages the `MessageBus` to acquire a distributed session lock [src/agentscope/app/_service/_chat.py:148-156](). The `bus.session_run` context manager ensures at most one worker holds an active lease for a given `session_id` [src/agentscope/app/_service/_chat.py:148-156](). State is re-loaded from storage *after* acquiring the lock.

Sources: [src/agentscope/app/_service/_chat.py:148-156]()

### Diagram: Agent Assembly & Distributed Locking Code Entity Map
```mermaid
graph TD
    UserMsg["UserMsg"] --> chat_router["src/agentscope/app/_router/_chat.py"]
    chat_router --> ChatService_run["src/agentscope/app/_service/_chat.py:ChatService.run"]
    ChatService_run --> MessageBus_session_run["src/agentscope/app/message_bus/_base.py:MessageBus.session_run"]
    MessageBus_session_run --> Agent_reply_stream["src/agentscope/agent/_agent.py:Agent.reply_stream"]

    subgraph "AgentAssemblyPipeline"
        ChatService_run --> IdentityResolution["Identity Resolution"]
        IdentityResolution --> StorageBase_get_agent["src/agentscope/app/storage/_base.py:StorageBase.get_agent"]
        IdentityResolution --> StorageBase_get_session["src/agentscope/app/storage/_base.py:StorageBase.get_session"]
        
        ChatService_run --> ContextResolution["Context Resolution"]
        ContextResolution --> _LeaderContext["src/agentscope/app/_service/_chat.py:_LeaderContext"]
        ContextResolution --> _WorkerContext["src/agentscope/app/_service/_chat.py:_WorkerContext"]
        
        ChatService_run --> WorkspaceBinding["Workspace Binding"]
        WorkspaceBinding --> WorkspaceManagerBase_get_workspace["src/agentscope/app/workspace_manager/_base.py:WorkspaceManagerBase.get_workspace"]
        
        ChatService_run --> MiddlewareInjection["Middleware Injection"]
        MiddlewareInjection --> InboxMiddleware["src/agentscope/middleware/_inbox.py:InboxMiddleware"]
        MiddlewareInjection --> RAGMiddleware["src/agentscope/middleware/_rag.py:RAGMiddleware"]
        MiddlewareInjection --> TTSMiddleware["src/agentscope/middleware/_tts.py:TTSMiddleware"]
        
        ChatService_run --> ToolkitConstruction["Toolkit Construction"]
        ToolkitConstruction --> get_toolkit["src/agentscope/app/_service/_toolkit.py:get_toolkit"]
        
        ChatService_run --> AgentInstantiation["Agent Instantiation"]
        AgentInstantiation --> Agent["src/agentscope/agent/_agent.py:Agent"]
        AgentInstantiation --> custom_agent_cls["src/agentscope/app/_service/_chat.py:ChatService.custom_agent_cls"]
    end
```
Sources: [src/agentscope/app/_service/_chat.py:2-13](), [src/agentscope/app/_service/_chat.py:47-55](), [src/agentscope/app/_service/_chat.py:67-67](), [src/agentscope/app/_service/_chat.py:73-73](), [src/agentscope/app/_service/_chat.py:99-114](), [src/agentscope/app/_service/_chat.py:143-156](), [src/agentscope/app/_service/_chat.py:167-170]()

---

## Execution & Streaming

The core execution loop processes user inputs or wakeup events [src/agentscope/app/_service/_chat.py:2-13]().

### Reply Stream Iteration
During execution, events yielded by the agent's `reply_stream` are processed through three primary actions:
1. **Event Persistence**: Events are recorded into the session's durable history via `SessionProjection` [src/agentscope/app/_service/_chat.py:68-68]().
2. **Bus Publication**: Events are fanned out to the `MessageBus` via `publish_session_event` for live Server-Sent Events (SSE) streaming to frontends [src/agentscope/app/_bus_ops.py:29-29]().
3. **HITL Parking**: If user confirmation or external execution events occur, tool call states are updated and the loop parks.

Sources: [src/agentscope/app/_service/_chat.py:2-13](), [src/agentscope/app/_service/_chat.py:29-32](), [src/agentscope/app/_service/_chat.py:68-68](), [src/agentscope/app/_bus_ops.py:29-29]()

### Safe Persistence with `asyncio.shield`
To prevent session corruption upon client disconnections or request cancellations mid-run, state persistence tasks are wrapped in `asyncio.shield`. This guarantees that even if the outer coroutine is cancelled, memory state, tool results, and context updates are correctly flushed to `StorageBase` [src/agentscope/app/storage/_base.py:1-50]().

Sources: [src/agentscope/app/storage/_base.py:1-50]()

---

## Session Status & HITL Logic

Session status reflects both active bus leases and persisted state history across cluster nodes.

* **Unified Status (`SessionStatus`)**: Encapsulates `RUNNING`, `IDLE`, `AWAITING_PERMISSION`, and `AWAITING_EXTERNAL_RESULT` states [src/agentscope/app/_service/_session.py:62-97]().
* **Wake-up and Inbox Handoff**: Cross-session messaging (such as team messages via `TeamSay` or scheduler triggers) uses an inbox hand-off protocol [tests/service_inbox_handoff_test.py:3-16](). `deliver_to_inbox` pushes payloads and wakes the session only if no run is actively consuming [src/agentscope/app/_bus_ops.py:25-32](). `has_pending_inbox_or_release` coordinates clean hand-offs when a run finishes [src/agentscope/app/_bus_ops.py:28-28]().
* **Interruption Handling**: Client cancellations trigger `UserInterruptEvent`s, terminating the stream and persisting the interrupted status [src/agentscope/app/_service/_chat.py:83-83]().
* **HITL Resumption**: Submission of a `UserConfirmResultEvent` or `ExternalExecutionResultEvent` pushes a trigger to the session inbox and enqueues a wakeup to restart the ReAct loop [src/agentscope/app/_bus_ops.py:26-26]().

Sources: [src/agentscope/app/_bus_ops.py:25-32](), [src/agentscope/app/_service/_chat.py:83-83](), [src/agentscope/app/_service/_session.py:62-97](), [tests/service_inbox_handoff_test.py:3-16]()

### Diagram: Session Status, Inbox Handoff & HITL Code Entity Map
```mermaid
graph LR
    StatusReq["SessionStatusRequest"] --> SessionService_get_session_status["src/agentscope/app/_service/_session.py:SessionService.get_session_status"]
    SessionService_get_session_status --> MessageBus["src/agentscope/app/message_bus/_base.py:MessageBus"]
    MessageBus --> has_pending_inbox_or_release["src/agentscope/app/_bus_ops.py:has_pending_inbox_or_release"]
    
    subgraph "InboxAndWakeupHandoff"
        deliver_to_inbox["src/agentscope/app/_bus_ops.py:deliver_to_inbox"] --> InboxMiddleware["src/agentscope/middleware/_inbox.py:InboxMiddleware"]
        InboxMiddleware --> WakeupDispatcher["src/agentscope/app/_manager/_wakeup.py:WakeupDispatcher"]
    end

    subgraph "HITLResumption"
        UserConfirmResultEvent["src/agentscope/event/_event.py:UserConfirmResultEvent"] --> chat_router["src/agentscope/app/_router/_chat.py"]
        ExternalExecutionResultEvent["src/agentscope/event/_event.py:ExternalExecutionResultEvent"] --> chat_router
        chat_router --> SubagentHitlProjector_resolve["src/agentscope/app/_service/_projectors.py:SubagentHitlProjector"]
        chat_router --> enqueue_run_trigger["src/agentscope/app/_bus_ops.py:enqueue_run_trigger"]
    end
```
Sources: [src/agentscope/app/_bus_ops.py:25-32](), [src/agentscope/app/_service/_chat.py:83-83](), [src/agentscope/app/_service/_session.py:62-97](), [tests/service_inbox_handoff_test.py:3-16]()

---

## Error Handling

`ChatService` categorizes operational exceptions into two distinct paths:
1. **Setup Errors**: Failures during agent assembly (e.g., missing credentials, invalid model configurations, or workspace instantiation errors) are classified by `_classify_setup_error` [src/agentscope/app/_service/_chat.py:85-85]() and immediately raise an HTTP exception [src/agentscope/app/_service/_chat.py:20-20]().
2. **Runtime Errors**: Failures during `reply_stream` iteration (such as LLM timeouts or tool execution errors) are caught within the execution loop, published as error events to the UI stream, and classified via `_classify_error` [src/agentscope/app/_service/_chat.py:85-85]() to maintain consistent session terminal states.

Sources: [src/agentscope/app/_service/_chat.py:20-20](), [src/agentscope/app/_service/_chat.py:85-85]()

---

# Page: Storage Backends

# Storage Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agentscope/app/_router/_schema/_session.py](src/agentscope/app/_router/_schema/_session.py)
- [src/agentscope/app/_router/_session.py](src/agentscope/app/_router/_session.py)
- [src/agentscope/app/_service/__init__.py](src/agentscope/app/_service/__init__.py)
- [src/agentscope/app/storage/__init__.py](src/agentscope/app/storage/__init__.py)
- [src/agentscope/app/storage/_base.py](src/agentscope/app/storage/_base.py)
- [src/agentscope/app/storage/_model/__init__.py](src/agentscope/app/storage/_model/__init__.py)
- [src/agentscope/app/storage/_model/_session.py](src/agentscope/app/storage/_model/_session.py)
- [src/agentscope/app/storage/_redis_storage.py](src/agentscope/app/storage/_redis_storage.py)
- [src/agentscope/app/storage/_sql/_mappers.py](src/agentscope/app/storage/_sql/_mappers.py)
- [src/agentscope/app/storage/_sql/_storage.py](src/agentscope/app/storage/_sql/_storage.py)
- [src/agentscope/app/storage/_sql/_tables.py](src/agentscope/app/storage/_sql/_tables.py)
- [tests/storage_redis_test.py](tests/storage_redis_test.py)
- [tests/storage_sql_test.py](tests/storage_sql_test.py)

</details>



The Storage Backends layer provides a unified persistence interface for all AgentService resources, including agents, sessions, message history, credentials, and RAG metadata [src/agentscope/app/storage/_sql/_storage.py:3-18](). It abstracts the underlying database technology, allowing the system to operate across different environments ranging from local development (`sqlite+aiosqlite`) to distributed production deployments (`Redis`, PostgreSQL, MySQL) [src/agentscope/app/storage/_sql/_storage.py:3-18]().

Sources: [src/agentscope/app/storage/_sql/_storage.py:3-18](), [src/agentscope/app/storage/_base.py:32-33]()

## Architecture & Interface (`StorageBase`)

The persistence layer is built around a provider-agnostic abstract base class, `StorageBase`, which defines the complete contract for CRUD operations on system entities [src/agentscope/app/storage/_base.py:32-33](). This interface handles async context management via `__aenter__` and `__aexit__`, delegating teardown to `aclose()` [src/agentscope/app/storage/_base.py:35-49]().

### Natural Language to Code Entity Mapping

The following diagram associates high-level system concepts and natural language descriptions with their concrete Pydantic record models, storage implementations, and base interfaces.

Title: Natural Language to Code Entity Mapping for Storage

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentConfiguration"]
        B["ChatHistoryAndSession"]
        C["UserCredentials"]
        D["KnowledgeBaseMetadata"]
        E["MCPClientInstallation"]
        F["SkillDefinition"]
    end

    subgraph "CodeEntitySpace"
        A --- A1["AgentRecord"]
        B --- B1["SessionRecord"]
        C --- C1["CredentialRecord"]
        D --- D1["KnowledgeBaseRecord"]
        E --- E1["MCPRecord"]
        F --- F1["SkillRecord"]
    end

    A1 --- S["StorageBase"]
    B1 --- S
    C1 --- S
    D1 --- S
    E1 --- S
    F1 --- S

    S --- R["RedisStorage"]
    S --- SQL["AsyncSQLAlchemyStorage"]
```
Sources: [src/agentscope/app/storage/_base.py:9-30](), [src/agentscope/app/storage/_model/__init__.py:4-55](), [src/agentscope/app/storage/__init__.py:86-140](), [src/agentscope/app/storage/_base.py:32-33](), [src/agentscope/app/storage/_base.py:35-49]()

## Storage Models (Data Schema)

AgentScope uses Pydantic models to define schemas for all persisted entities. These models are shared across backends and re-exported through the main storage module [src/agentscope/app/storage/__init__.py:7-57]().

| Model | Purpose | Key Fields | Source Citation |
| :--- | :--- | :--- | :--- |
| `AgentRecord` | Agent configuration and logic settings. | `user_id`, `data.name`, `data.system_prompt`, `data.context_config`, `data.react_config` | [tests/storage_redis_test.py:54-65]() |
| `SessionRecord` | Metadata for active chat sessions. | `user_id`, `agent_id`, `workspace_id`, `chat_model_config` | [src/agentscope/app/storage/_model/_session.py:25-41]() |
| `ChannelRecord` | External platform bindings (Feishu, etc.). | `id`, `channel_type`, `user_id`, `credentials`, `routing`, `session` | [src/agentscope/app/storage/_model/_channel.py:5-11]() |
| `CredentialRecord` | API keys and authentication tokens. | `user_id`, `data.type`, `data` | [src/agentscope/app/storage/_model/_credential.py:12-12]() |
| `KnowledgeBaseRecord` | Metadata for RAG vector collections. | `user_id`, `data.name`, `data.embedding_model_config`, `data.collection_name` | [src/agentscope/app/storage/_model/_knowledge_base.py:13-17]() |
| `KnowledgeDocumentRecord` | Document state and blob URIs within a KB. | `user_id`, `knowledge_base_id`, `data.filename`, `data.blob_uri` | [src/agentscope/app/storage/_model/_knowledge_document.py:18-22]() |
| `MCPRecord` | Installed Model Context Protocol clients. | `user_id`, `client.name`, `client.is_stateful`, `client.mcp_config` | [tests/storage_sql_test.py:185-195]() |
| `ScheduleRecord` | Cron expressions and agent tasks. | `user_id`, `agent_id`, `data.name`, `data.cron_expression` | [src/agentscope/app/storage/_model/_schedule.py:24-24]() |
| `SkillRecord` | Installed agent skills. | `user_id`, `name`, `description`, `content` | [src/agentscope/app/storage/_model/_skill.py:1-11]() |
| `SOPRecord` | Standard Operating Procedure definitions. | `user_id`, `name`, `description`, `steps` | [src/agentscope/app/storage/_model/_sop.py:43-53]() |
| `SOPRunRecord` | Execution status of an SOP instance. | `user_id`, `sop_id`, `state`, `current_step_index` | [src/agentscope/app/storage/_model/_sop.py:43-53]() |
| `TeamRecord` | Multi-agent team definitions. | `user_id`, `name`, `members` | [src/agentscope/app/storage/_model/_team.py:54-55]() |

Sources: [src/agentscope/app/storage/__init__.py:7-57](), [src/agentscope/app/storage/_model/_session.py:25-41](), [src/agentscope/app/storage/_model/_channel.py:5-11](), [src/agentscope/app/storage/_model/_credential.py:12-12](), [src/agentscope/app/storage/_model/_knowledge_base.py:13-17](), [src/agentscope/app/storage/_model/_knowledge_document.py:18-22](), [src/agentscope/app/storage/_model/_schedule.py:24-24](), [src/agentscope/app/storage/_model/_skill.py:1-11](), [src/agentscope/app/storage/_model/_sop.py:43-53](), [src/agentscope/app/storage/_model/_team.py:54-55](), [tests/storage_redis_test.py:54-65](), [tests/storage_sql_test.py:185-195]()

## Redis Storage Backend (`RedisStorage`)

The `RedisStorage` class implements `StorageBase` using Redis data structures for distributed setups [src/agentscope/app/storage/_redis_storage.py:57-58]().

*   **Key Management (`KeyConfig`)**: Redis storage organizes keys through a nested `KeyConfig` Pydantic model (`RedisStorage.KeyConfig`) [src/agentscope/app/storage/_redis_storage.py:60-66]().
    *   **Record Strings**: Individual entities are stored as serialized JSON strings under templates like `agentscope:user:{user_id}:agent:{agent_id}` [src/agentscope/app/storage/_redis_storage.py:68-75]().
    *   **Index Sets**: Redis Sets track collection identifiers per user scope, such as `agentscope:user:{user_id}:agents` [src/agentscope/app/storage/_redis_storage.py:77-80]().
    *   **Name Hashes**: Redis Hashes map unique resource names to record IDs (e.g., `agentscope:user:{user_id}:skill_names`) to enforce user-level name uniqueness and support workspace lookups [src/agentscope/app/storage/_redis_storage.py:82-87]().
    *   **Message Lists**: Session conversation histories are stored in Redis Lists under `agentscope:user:{user_id}:session:{session_id}:messages` [src/agentscope/app/storage/_redis_storage.py:97-100]().
*   **Connection Lifecycle**: Connection pools can be passed externally or created dynamically based on host, port, db, and password parameters during `__aenter__` [src/agentscope/app/storage/_redis_storage.py:158-178]().

Sources: [src/agentscope/app/storage/_redis_storage.py:57-178](), [tests/storage_redis_test.py:44-51]()

## SQL Storage Backend (`AsyncSQLAlchemyStorage`) & Alembic Migrations

`AsyncSQLAlchemyStorage` provides an asynchronous relational database backend built on SQLAlchemy 2.0 [src/agentscope/app/storage/_sql/_storage.py:3-100]().

*   **Dialect Neutrality**: Operates across any async-compatible driver (`sqlite+aiosqlite`, `postgresql+asyncpg`, etc.) using standard SQLAlchemy constructs [src/agentscope/app/storage/_sql/_storage.py:3-10]().
*   **Naive UTC Timestamps**: Timestamps are generated in UTC via `_utcnow()` and normalized with `_to_naive_utc()` to guarantee safe comparisons across distributed nodes without tz-aware driver discrepancies [src/agentscope/app/storage/_sql/_storage.py:76-96]().
*   **Schema Provisioning**:
    *   `create_tables`: Executes `Base.metadata.create_all` upon entry when enabled [src/agentscope/app/storage/_sql/_storage.py:133-137]().
    *   `auto_migrate`: Automatically runs Alembic migrations (`alembic upgrade head`) at startup when set to `True` [src/agentscope/app/storage/_sql/_storage.py:138-146]().
*   **Table Mapping**: Entity tables inherit from `_JsonRecordMixin`, splitting envelope properties (`id`, `created_at`, `updated_at`) and indexed query columns from a generic JSON `payload` column [src/agentscope/app/storage/_sql/_tables.py:46-62]().

### SQL Write Data Flow and Method Association

Title: SQL Storage Write Flow and Code Entities

```mermaid
graph TD
    subgraph "ExecutionMethods"
        CS["ChatService"] --> UPS["AsyncSQLAlchemyStorage.upsert_agent"]
    end

    subgraph "MappingLayer"
        UPS --> MAP["agentscope.app.storage._sql._mappers._from_record"]
        MAP --> ROW["agentscope.app.storage._sql._tables.AgentRow"]
    end

    subgraph "Persistence"
        ROW --> DB["SQLDatabaseAsyncEngine"]
    end
```
Sources: [src/agentscope/app/storage/_sql/_storage.py:115-188](), [src/agentscope/app/storage/_sql/_mappers.py:54-95]()

### SQL Write Data Flow Sequence

```mermaid
sequenceDiagram
    participant App as "ChatService"
    participant Store as "AsyncSQLAlchemyStorage"
    participant Mapper as "_mappers.py"
    participant Row as "_tables.py"
    participant DB as "SQL Database"

    App->>Store: "upsert_agent(user_id, agent_record: AgentRecord)"
    Store->>Mapper: "_from_record(AgentRow, agent_record)"
    Note over Mapper: "1. Extract envelope fields (id, created_at, updated_at)\n2. Extract indexed fields (user_id, name)\n3. Store remaining data in 'payload' JSON"
    Mapper-->>Row: "AgentRow instance"
    Row-->>Store: "Populated AgentRow"
    Store->>DB: "Execute dialect-specific UPSERT statement"
    DB-->>Store: "Operation Result"
    Store-->>App: "agent_id"
```
Sources: [src/agentscope/app/storage/_sql/_storage.py:115-188](), [src/agentscope/app/storage/_sql/_mappers.py:54-95]()

Sources: [src/agentscope/app/storage/_sql/_storage.py:3-146](), [src/agentscope/app/storage/_sql/_tables.py:46-62](), [src/agentscope/app/storage/_sql/_mappers.py:54-95]()

## Mappers & Utilities

*   **`_from_record` & `_to_record`**: Bidirectional mapper helpers located in `_mappers.py` that serialize Pydantic `_RecordBase` instances to SQLAlchemy rows and vice versa [src/agentscope/app/storage/_sql/_mappers.py:54-137]().
*   **`_dump_with_secrets`**: Utility function that handles serialization of Pydantic models containing `SecretStr` attributes by converting them safely into plain strings [src/agentscope/app/storage/_utils.py]() [src/agentscope/app/storage/_redis_storage.py:33]().
*   **Lazy Loading**: `AsyncSQLAlchemyStorage` is lazily loaded via `agentscope.app.storage.__getattr__` to prevent mandatory SQLAlchemy and Alembic imports for users relying strictly on Redis or filesystem-based storage [src/agentscope/app/storage/__init__.py:71-86]().

Sources: [src/agentscope/app/storage/_sql/_mappers.py:54-137](), [src/agentscope/app/storage/_redis_storage.py:33](), [src/agentscope/app/storage/__init__.py:71-86]()

---

# Page: API Routers & Schemas

# API Routers & Schemas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/web_ui/frontend/src/api/workspace.ts](examples/web_ui/frontend/src/api/workspace.ts)
- [examples/web_ui/frontend/src/components/dialog/InstallMCPDialog.tsx](examples/web_ui/frontend/src/components/dialog/InstallMCPDialog.tsx)
- [examples/web_ui/frontend/src/pages/knowledge/index.tsx](examples/web_ui/frontend/src/pages/knowledge/index.tsx)
- [src/agentscope/agent/_config.py](src/agentscope/agent/_config.py)
- [src/agentscope/app/_router/_agent.py](src/agentscope/app/_router/_agent.py)
- [src/agentscope/app/_router/_hub.py](src/agentscope/app/_router/_hub.py)
- [src/agentscope/app/_router/_knowledge_base.py](src/agentscope/app/_router/_knowledge_base.py)
- [src/agentscope/app/_router/_schema/_knowledge_base.py](src/agentscope/app/_router/_schema/_knowledge_base.py)
- [src/agentscope/app/_router/_schema/_sop.py](src/agentscope/app/_router/_schema/_sop.py)
- [src/agentscope/app/_router/_schema/_workspace.py](src/agentscope/app/_router/_schema/_workspace.py)
- [src/agentscope/app/_router/_sop.py](src/agentscope/app/_router/_sop.py)
- [src/agentscope/app/_router/_workspace.py](src/agentscope/app/_router/_workspace.py)
- [src/agentscope/app/_service/_download_token.py](src/agentscope/app/_service/_download_token.py)
- [src/agentscope/app/_service/_knowledge_base.py](src/agentscope/app/_service/_knowledge_base.py)
- [src/agentscope/app/_service/_mcp_render.py](src/agentscope/app/_service/_mcp_render.py)
- [src/agentscope/app/_service/_model.py](src/agentscope/app/_service/_model.py)
- [src/agentscope/app/hub/_mcp/_github_hub.py](src/agentscope/app/hub/_mcp/_github_hub.py)
- [src/agentscope/tool/_builtin/_backend.py](src/agentscope/tool/_builtin/_backend.py)
- [tests/agent_config_grouping_test.py](tests/agent_config_grouping_test.py)
- [tests/agent_injection_test.py](tests/agent_injection_test.py)
- [tests/backend_local_test.py](tests/backend_local_test.py)
- [tests/hub_github_test.py](tests/hub_github_test.py)
- [tests/hub_router_test.py](tests/hub_router_test.py)
- [tests/service_chat_middleware_factory_test.py](tests/service_chat_middleware_factory_test.py)
- [tests/service_knowledge_base_upload_test.py](tests/service_knowledge_base_upload_test.py)
- [tests/service_mcp_render_test.py](tests/service_mcp_render_test.py)
- [tests/service_model_test.py](tests/service_model_test.py)
- [tests/service_workspace_files_test.py](tests/service_workspace_files_test.py)

</details>



The AgentScope backend is implemented as a FastAPI application created via `create_app()` [src/agentscope/app/_app.py:81-104](), structured into a modular collection of API routers that expose the SDK's capabilities. This layer manages HTTP/WebSocket request validation via Pydantic schemas, resource access control through dependency injection (`deps.py`), and real-time event distribution via Server-Sent Events (SSE) and message buses.

Sources: [src/agentscope/app/_app.py:81-104]()

---

## Router Architecture & Application Wiring

Routers are registered during application factory initialization [src/agentscope/app/_app.py:108-109](). Each router corresponds to a distinct subsystem, such as agents, sessions, chat runs, credentials, knowledge bases, models, MCP/skills, hubs, schedules, workspaces, channels, and health checks.

### Natural Language Space to Code Entity Space: Router & Service Wiring
```mermaid
graph TD
    subgraph "FastAPI Entrypoint"
        App["App"] --> create_app["create_app() [src/agentscope/app/_app.py:81]"]
    end

    subgraph "API Routers"
        SessionRouter["session_router (_session.py)"]
        AgentRouter["agent_router (_agent.py)"]
        ChatRouter["chat_router (_chat.py)"]
        WorkspaceRouter["workspace_router (_workspace.py)"]
        ChannelRouter["channel_router (_channel.py)"]
        CredentialRouter["credential_router (_credential.py)"]
        KnowledgeBaseRouter["knowledge_base_router (_knowledge_base.py)"]
        ModelRouter["model_router (_model.py)"]
        TTSRouter["tts_model_router (_tts_model.py)"]
        EmbeddingRouter["embedding_model_router (_embedding_model.py)"]
        MCPRouter["mcp_router (_mcp.py)"]
        SkillRouter["skill_router (_skill.py)"]
        HubRouter["hub_router (_hub.py)"]
        ScheduleRouter["schedule_router (_schedule.py)"]
        HealthRouter["health_router (_health.py)"]
        SOPRouter["sop_router (_sop.py)"]
    end

    subgraph "Dependency Injection (deps.py)"
        GetStorage["get_storage() [src/agentscope/app/deps.py:60]"]
        GetAccess["get_resource_access_service() [src/agentscope/app/deps.py:101]"]
        GetBus["get_message_bus() [src/agentscope/app/deps.py:72]"]
        GetCurrentUserId["get_current_user_id() [src/agentscope/app/deps.py:35]"]
        GetChatService["get_chat_service()"]
        GetSessionService["get_session_service()"]
        GetWorkspaceService["get_workspace_service()"]
    end

    create_app -->|registers| SessionRouter
    create_app -->|registers| AgentRouter
    create_app -->|registers| ChatRouter
    create_app -->|registers| WorkspaceRouter
    create_app -->|registers| ChannelRouter
    create_app -->|registers| CredentialRouter
    create_app -->|registers| KnowledgeBaseRouter
    create_app -->|registers| ModelRouter
    create_app -->|registers| TTSRouter
    create_app -->|registers| EmbeddingRouter
    create_app -->|registers| MCPRouter
    create_app -->|registers| SkillRouter
    create_app -->|registers| HubRouter
    create_app -->|registers| ScheduleRouter
    create_app -->|registers| HealthRouter
    create_app -->|registers| SOPRouter

    SessionRouter & AgentRouter & ChatRouter & WorkspaceRouter & ChannelRouter & CredentialRouter & KnowledgeBaseRouter & ModelRouter & TTSRouter & EmbeddingRouter & MCPRouter & SkillRouter & HubRouter & ScheduleRouter & HealthRouter & SOPRouter -->|Depends on| GetCurrentUserId
    SessionRouter & AgentRouter & ChatRouter & WorkspaceRouter & ChannelRouter & CredentialRouter & KnowledgeBaseRouter & ModelRouter & TTSRouter & EmbeddingRouter & MCPRouter & SkillRouter & HubRouter & ScheduleRouter & SOPRouter -->|Depends on| GetStorage
    SessionRouter & ChatRouter & ChannelRouter & ScheduleRouter -->|Depends on| GetBus
    SessionRouter & AgentRouter & ChatRouter & WorkspaceRouter & ChannelRouter & CredentialRouter & KnowledgeBaseRouter & ModelRouter & TTSRouter & EmbeddingRouter & MCPRouter & SkillRouter & HubRouter & ScheduleRouter & SOPRouter -->|Depends on| GetAccess
    ChatRouter -->|Depends on| GetChatService
    SessionRouter & ScheduleRouter -->|Depends on| GetSessionService
    WorkspaceRouter -->|Depends on| GetWorkspaceService
```
Sources: [src/agentscope/app/_app.py:81-109](), [src/agentscope/app/deps.py:33-231](), [src/agentscope/app/_router/__init__.py:1-39]()

---

## Complete Routers Inventory

The backend exposes functional routers under designated prefixes:

| Router Module | Prefix | Responsibility |
|:---|:---|:---|
| `agent_router` | `/agent` | Agent definition CRUD, templates, schema generation [src/agentscope/app/_router/_agent.py:29-33]() |
| `session_router` | `/session` | Session lifecycle, state trimming, message lists, event streaming |
| `chat_router` | `/chat` | Message injection, chat turn execution, human-in-the-loop (HITL) resumption |
| `credential_router` | `/credential` | API keys and provider binding configurations |
| `knowledge_base_router` | `/knowledge-base` | RAG management, vector collection config, document uploads, vector search |
| `model_router` | `/model` | LLM provider metadata and capability listing |
| `tts_model_router` | `/tts-model` | Text-to-speech voice and parameter listings |
| `embedding_model_router` | `/embedding-model` | Embedding model configurations and dimension listings |
| `mcp_router` | `/mcp` | Workspace Model Context Protocol client state and management |
| `skill_router` | `/skill` | Workspace custom script/skill management |
| `hub_router` | `/hub` | Global discovery for remote MCP and Skill templates |
| `schedule_router` | `/schedule` | Cron schedule creation, persistence, and session triggers |
| `sop_router` | `/sop` | Standard Operating Procedure (SOP) definition and execution [src/agentscope/app/_router/_sop.py:35-39]() |
| `workspace_router` | `/workspace` | Filesystem operations, file viewing, file downloads via signed tokens [src/agentscope/app/_router/_workspace.py:44]() |
| `channel_router` | `/channel` | IM platform binding, lifecycle status, webhook / websocket management [src/agentscope/app/channel/__init__.py:2-10]() |
| `health_router` | `/health` | System connectivity verification across storage, message bus, and workspace |

Sources: [src/agentscope/app/_router/__init__.py:1-39](), [src/agentscope/app/_router/_agent.py:29-33](), [src/agentscope/app/_router/_sop.py:35-39](), [src/agentscope/app/_router/_workspace.py:44]()

---

## Dependency Injection & Resource Access Policy

FastAPI dependency injection (`deps.py`) bridges incoming HTTP requests with application-wide services stored on `request.app.state`.

### Core Dependencies
*   `get_current_user_id`: Extracts the caller's identity from the `X-User-ID` request header [src/agentscope/app/deps.py:35-57]().
*   `get_storage`: Retrieves the application-wide `StorageBase` instance [src/agentscope/app/deps.py:60-69]().
*   `get_message_bus`: Provides access to the pub/sub `MessageBus` [src/agentscope/app/deps.py:72-81]().
*   `get_resource_access_service`: Returns the `ResourceAccessService` used to validate permissions and sharing rules across credentials, agents, and knowledge bases [src/agentscope/app/deps.py:101-115]().

### Resource Access Control
Routers validate access using resource validation helpers before performing mutations or reads. For instance, session creation and update routes verify underlying credentials and knowledge bases against the requesting user's visibility scope. The `ResourceAccessService` is central to this, providing methods to resolve resources and list accessible resources based on permission rules. Model loading routes leverage this to build valid model instances securely [src/agentscope/app/_service/_model.py:11-77]().

Sources: [src/agentscope/app/deps.py:35-115](), [src/agentscope/app/_service/_model.py:11-77]()

---

## Session Router & SSE Streaming Architecture

The `session_router` manages persistent conversation contexts, status monitoring, team member resolution, and live Server-Sent Events (SSE) streaming.

### Live Streaming Data Flow
```mermaid
sequenceDiagram
    participant UI as "WebUIClient"
    participant SR as "session_router"
    participant MB as "MessageBus"
    participant AS as "ChatService"

    UI->>SR: "GET /session/{id}/stream"
    SR->>MB: "subscribe(session_id)"
    loop Active Chat Turn
        AS->>MB: "publish(AgentEvent)"
        MB->>SR: "yield event packet"
        SR->>UI: "data: event json\n\n"
    end
    Note over UI,SR: "Stream terminates on completion or client abort"
```
Sources: [src/agentscope/app/deps.py:72-81](), [src/agentscope/app/_router/_session.py:1-120]()

---

## Workspace, Hub, MCP & Skills Routers

The workspace subsystem exposes filesystem management, file search, MCP server instances, and custom script skills [src/agentscope/app/_router/_workspace.py:2-44]().

*   **Workspace Files & Signed URLs**: To bypass browser limitations regarding custom headers on `<img>` or `<iframe>` tags, file downloads use HMAC-signed tokens generated via `sign_download_token` and verified through `verify_download_token` [src/agentscope/app/_service/_download_token.py:1-40](). The `DownloadTokenResponse` schema [src/agentscope/app/_router/_schema/_workspace.py:38]() returns the signed URL.
*   **Hub & Template Rendering**: The `hub_router` allows users to browse global MCP and Skill repositories, rendering template variables into concrete configurations.

### Natural Language Space to Code Entity Space: Workspace Tool & Download Pipeline
```mermaid
graph LR
    subgraph "API Layer"
        WR["workspace_router (_workspace.py)"]
        HubR["hub_router (_hub.py)"]
        MCPR["mcp_router (_mcp.py)"]
    end

    subgraph "Service & Helper Layer"
        WS["WorkspaceService"]
        CreateToken["sign_download_token() [src/agentscope/app/_service/_download_token.py:1]"]
        VerifyToken["verify_download_token() [src/agentscope/app/_service/_download_token.py:20]"]
        WorkspaceResolve["WorkspaceService.resolve() [src/agentscope/app/_router/_workspace.py:60]"]
    end

    subgraph "Core Entities"
        MCPClient["MCPClient [src/agentscope/mcp/_client.py]"]
        DownloadTokenResponse["DownloadTokenResponse [src/agentscope/app/_router/_schema/_workspace.py:38]"]
    end

    WR -->|resolves via| WorkspaceResolve
    WR -->|signs token via| CreateToken
    CreateToken -->|returns| DownloadTokenResponse
    MCPR -->|manages| MCPClient
```
Sources: [src/agentscope/app/_router/_workspace.py:44-68](), [src/agentscope/app/_router/_schema/_workspace.py:38](), [src/agentscope/app/_service/_download_token.py:1-40]()

---

## Channel & Health Routers

*   **Channel Router**: Manages platform bindings for IM integrations such as Feishu, Discord, and DingTalk [src/agentscope/app/channel/__init__.py:2-10](). It handles webhook dispatching, incoming normalization via `ChannelEvent`, card interaction callbacks, and live instance reconciliation. The `ChannelActionResponse` and `ChannelChatIdsResponse` schemas handle channel responses [src/agentscope/app/_router/_schema/_channel.py:4-13]().
*   **Health Router**: Evaluates backend liveness and readiness across database persistence, message broker queues, and storage using `ComponentStatus` and `HealthResponse` [src/agentscope/app/_router/_schema/_health.py:22]().

Sources: [src/agentscope/app/channel/__init__.py:2-10](), [src/agentscope/app/_router/_schema/_channel.py:4-13](), [src/agentscope/app/_router/_schema/_health.py:22]()

---

## Pydantic Schemas & Data Models

API request validation, response serialization, and internal configuration models are strictly typed using Pydantic across modular schema files [src/agentscope/app/_router/_schema/__init__.py:1-128]().

### Major Schema Groups
1.  **Session & Configuration Models**:
    *   `ChatModelConfig`, `TTSModelConfig`, `RealtimeModelConfig`: Define model bindings, credentials, and provider-specific parameters [src/agentscope/app/_router/_schema/__init__.py:36-48]().
    *   `CreateSessionRequest`, `UpdateSessionRequest`, `SessionView`: Inputs and views for session lifecycle mutations [src/agentscope/app/_router/_schema/__init__.py:101-113]().
2.  **Agent & Knowledge Base Models**:
    *   `CreateAgentRequest`, `UpdateAgentRequest`, `AgentSchemaV2Response` [src/agentscope/app/_router/_schema/__init__.py:66-73]().
    *   `CreateKnowledgeBaseRequest`, `KnowledgeDocumentView`, `DocumentDownloadTokenResponse` [src/agentscope/app/_router/_schema/__init__.py:81-100]().
3.  **Context & Execution Configuration**:
    *   `ContextConfig`, `SummarySchema`: Governs context window compression thresholds, token reserve ratios, and prompt structures [src/agentscope/agent/_config.py:9-165]().

Sources: [src/agentscope/app/_router/_schema/__init__.py:1-128](), [src/agentscope/agent/_config.py:9-165]()

---

# Page: Multi-Agent Teams & Sub-Agent Orchestration

# Multi-Agent Teams & Sub-Agent Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agentscope/app/_service/_toolkit.py](src/agentscope/app/_service/_toolkit.py)
- [src/agentscope/app/_tool/__init__.py](src/agentscope/app/_tool/__init__.py)
- [src/agentscope/app/_tool/_agent_create.py](src/agentscope/app/_tool/_agent_create.py)
- [src/agentscope/app/_tool/_agent_invite.py](src/agentscope/app/_tool/_agent_invite.py)
- [src/agentscope/app/_tool/_team_say.py](src/agentscope/app/_tool/_team_say.py)
- [src/agentscope/app/_types.py](src/agentscope/app/_types.py)
- [src/agentscope/app/middleware/__init__.py](src/agentscope/app/middleware/__init__.py)
- [src/agentscope/app/storage/_model/_team.py](src/agentscope/app/storage/_model/_team.py)
- [src/agentscope/app/storage/_utils.py](src/agentscope/app/storage/_utils.py)
- [tests/service_team_tools_test.py](tests/service_team_tools_test.py)
- [tests/service_toolkit_test.py](tests/service_toolkit_test.py)

</details>



## Purpose and Scope
This wiki page details the multi-agent team orchestration subsystem in AgentScope v2. It covers the backend Agent Service leader-worker architecture, including framework-builtin tools (`TeamCreate`, `AgentCreate`, `AgentInvite`, `TeamDelete`, `TeamSay`) defined in `src/agentscope/app/_tool/` [src/agentscope/app/_tool/__init__.py:1-50](), sub-agent templates with permission inheritance (`SubAgentTemplate`) [src/agentscope/app/_types.py:114-175](), role-gated toolkit assembly [src/agentscope/app/_service/_toolkit.py:40-135](), team session data models [src/agentscope/app/storage/_model/_team.py:10-124](), and in-memory multi-agent pipelines (`TeamPipeline`) [src/agentscope/pipeline/_team_pipeline.py:38-136]().

---

## 1. Orchestration Pattern: Leader-Worker & Team Tools

Orchestration in AgentScope relies on framework-builtin tools that interact directly with persistent storage (`RedisStorage`) and the message bus (`RedisMessageBus`) [tests/service_team_tools_test.py:1-16](). 

### 1.1 Team Lifecycle & Management Tools
*   **`TeamCreate`**: Initializes a `TeamRecord` in storage and stamps the calling session with a `team_id`, establishing it as the team leader [tests/service_team_tools_test.py:171-214]().
*   **`AgentCreate`**: Spawns a brand-new worker agent dedicated to the team from a `SubAgentTemplate`, automatically registering its session in the team roster (`TeamMember`) [src/agentscope/app/_tool/_agent_create.py:146-176](), [src/agentscope/app/storage/_model/_team.py:10-54]().
*   **`AgentInvite`**: Borrows an existing user-owned agent into the team by minting a fresh team-scoped `SessionRecord` on top of the existing `AgentRecord`, preserving its workspace and global configurations [src/agentscope/app/_tool/_agent_invite.py:6-16]().
*   **`TeamDelete`**: Dissolves the team, deletes all member sessions and team-spawned agent records, and cleans up workspace states [src/agentscope/app/_tool/__init__.py:1-50]().

### 1.2 Communication via TeamSay
Inter-agent messaging is handled by `TeamSay` [src/agentscope/app/_tool/_team_say.py:78-125](). Its instructions and prompt descriptions are role-gated:
*   **Leaders**: Use `TeamSay` to broadcast updates or pass new requirements to specific members [src/agentscope/app/_tool/_team_say.py:35-60](). Leaders are instructed not to poll workers, as workers report back autonomously [src/agentscope/app/_tool/_team_say.py:35-60]().
*   **Workers**: Must use `TeamSay` to report task results back to the leader upon completion [src/agentscope/app/_tool/_team_say.py:62-75]().

### 1.3 In-Memory Orchestration: TeamPipeline
In addition to backend service-backed teams, AgentScope provides `TeamPipeline` in `src/agentscope/pipeline/_team_pipeline.py` [src/agentscope/pipeline/_team_pipeline.py:38-136]() for programmatic multi-agent execution. 
*   **`TeamMember`**: Combines an `Agent` instance with a descriptive string read by the leader [src/agentscope/pipeline/_team_pipeline.py:38-50]().
*   **`_TeamAssign`**: An internal external tool (`ToolBase`) given to the leader to delegate tasks to members concurrently or sequentially [src/agentscope/pipeline/_team_pipeline.py:52-101]().

### 1.4 Natural Language to Code Entity Space: Team Orchestration

| Natural Language Concept | Code Entity / Class | File Reference |
| :--- | :--- | :--- |
| **Team Leader** | `_resolve_team_leader` | [src/agentscope/app/storage/_utils.py:128-168]() |
| **Spawn Worker** | `AgentCreate` | [src/agentscope/app/_tool/_agent_create.py:146-176]() |
| **Borrow Agent** | `AgentInvite` | [src/agentscope/app/_tool/_agent_invite.py:141-160]() |
| **Worker Template** | `SubAgentTemplate` | [src/agentscope/app/_types.py:114-175]() |
| **Report Results** | `TeamSay` | [src/agentscope/app/_tool/_team_say.py:78-125]() |
| **Team Roster** | `TeamMember` / `_ensure_team_members` | [src/agentscope/app/storage/_model/_team.py:10-54]() |
| **Programmatic Team** | `TeamPipeline` / `_TeamAssign` | [src/agentscope/pipeline/_team_pipeline.py:38-136]() |

Title: Team_Orchestration_Architecture_Flow
```mermaid
graph TD
    LeaderSession["SessionRecord_Leader"] -->|"TeamCreate"| TeamRec["TeamRecord"]
    TeamRec -->|"AgentCreate"| WorkerSession["SessionRecord_Worker"]
    TeamRec -->|"AgentInvite"| BorrowedSession["SessionRecord_Borrowed"]
    WorkerSession -->|"TeamSay"| MessageBus["RedisMessageBus_deliver_to_inbox"]
    BorrowedSession -->|"TeamSay"| MessageBus
    MessageBus -->|"HintBlock_and_Wakeup"| LeaderSession
```
Sources: [src/agentscope/app/_tool/__init__.py:1-50](), [src/agentscope/app/_tool/_agent_create.py:146-176](), [src/agentscope/app/_tool/_agent_invite.py:6-16](), [src/agentscope/app/_tool/_team_say.py:35-125](), [src/agentscope/app/storage/_model/_team.py:10-54](), [src/agentscope/pipeline/_team_pipeline.py:38-136]()

---

## 2. Sub-Agent Templates & Permission Inheritance

`SubAgentTemplate` defines blueprints for workers created via `AgentCreate` [src/agentscope/app/_types.py:114-175]().

### 2.1 Configuration & Permission Merging
Workers inherit state from the leader via `_merge_leader_permissions` [src/agentscope/app/_tool/_agent_create.py:67-112]():
*   **`system_prompt_template`**: Formatted with variables like `{member_name}`, `{team_name}`, and `{leader_name}` [src/agentscope/app/_tool/_agent_create.py:34-43]().
*   **`override_leader_mode`**: When `False`, the worker inherits the leader's `PermissionMode` [src/agentscope/app/_tool/_agent_create.py:93-95]().
*   **`extend_leader_permission_rules`**: Appends the leader's allow/deny/ask rules after the template's rules, preventing redundant prompting for permissions the user has already granted in the leader session [src/agentscope/app/_tool/_agent_create.py:104-110]().
*   **`extend_leader_working_directories`**: Merges leader working directories into the worker's execution context [src/agentscope/app/_tool/_agent_create.py:96-102]().

### 2.2 Template Registry & Fallbacks
Templates are supplied during toolkit assembly in `get_toolkit` [src/agentscope/app/_service/_toolkit.py:40-135](). If no custom template is specified, `DEFAULT_SUB_AGENT_TEMPLATE` is used [src/agentscope/app/_tool/_agent_create.py:45-52]().

Sources: [src/agentscope/app/_tool/_agent_create.py:34-112](), [src/agentscope/app/_service/_toolkit.py:40-135](), [src/agentscope/app/_types.py:114-175]()

---

## 3. Toolkit Assembly & Role Gating

### 3.1 Toolkit Assembly & Role Gating
The `get_toolkit` function inspects team participation and role parameters to assemble role-gated tools [src/agentscope/app/_service/_toolkit.py:40-135]():
*   **Workers**: Receive only `TeamSay` with worker-specific instructions (`team_role="worker"`) [src/agentscope/app/_service/_toolkit.py:55-74]().
*   **Leaders**: Receive `TeamCreate`, `AgentCreate`, `TeamSay`, `TeamDelete`, and conditionally `AgentInvite` [src/agentscope/app/_service/_toolkit.py:40-77]().

### 3.2 Team Session Management
Team tools subclass `_TeamToolBase`, which provides runtime validation guards ensuring the calling session belongs to an active team or holds the correct role [src/agentscope/app/_tool/__init__.py:1-50]().

Sources: [src/agentscope/app/_service/_toolkit.py:40-135](), [src/agentscope/app/_tool/__init__.py:1-50]()

---

## 4. Subagent HITL Projection & Session Management

Because worker agents run inside background sessions, their Human-In-The-Loop (HITL) confirmation requests must be surfaced to the user via the leader's interface through projections.

### 4.1 Subagent HITL Projection Data Flow
*   When a worker triggers a permission check, the projector intercepts the event.
*   It resolves the associated team leader via `_resolve_team_leader` [src/agentscope/app/storage/_utils.py:128-168]().
*   It persists a projection into the leader's session state and pushes an SSE notification, allowing the Web UI to render confirmation cards.

### 4.2 Natural Language to Code Entity Space: HITL & Projection

| Natural Language Concept | Code Entity / Class | File Reference |
| :--- | :--- | :--- |
| **Leader Resolution** | `_resolve_team_leader` | [src/agentscope/app/storage/_utils.py:128-168]() |
| **Team Leader Struct** | `_TeamLeader` | [src/agentscope/app/storage/_utils.py:111-126]() |
| **Team Member Roster** | `_ensure_team_members` | [src/agentscope/app/storage/_utils.py:40-108]() |
| **Team Tool Base** | `_TeamToolBase` | [src/agentscope/app/_tool/_team_say.py:78-125]() |

Title: Subagent_HITL_Projection_Flow
```mermaid
sequenceDiagram
    participant Worker as "WorkerAgent"
    participant Bus as "RedisMessageBus"
    participant Projector as "SubagentHitlProjector"
    participant Leader as "LeaderSession"
    participant UI as "WebUIFrontend"

    Worker->>Bus: "RequireUserConfirmEvent"
    Bus->>Projector: "HandleEvent"
    Projector->>Leader: "ResolveVia_resolve_team_leader"
    Projector->>Leader: "WriteProjectionState"
    Leader->>UI: "SSEEvent_subagent_hitl_require"
    Note over UI: "Render SubagentHitlCard"
```
Sources: [src/agentscope/app/storage/_utils.py:40-168](), [src/agentscope/app/_tool/_team_say.py:78-125]()

---

# Page: Channel Integrations

# Channel Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/dingtalk/tool_approval_card.json](assets/dingtalk/tool_approval_card.json)
- [src/agentscope/app/_router/_channel.py](src/agentscope/app/_router/_channel.py)
- [src/agentscope/app/_router/_schema/_channel.py](src/agentscope/app/_router/_schema/_channel.py)
- [src/agentscope/app/_service/_channel.py](src/agentscope/app/_service/_channel.py)
- [src/agentscope/app/channel/__init__.py](src/agentscope/app/channel/__init__.py)
- [src/agentscope/app/channel/_base.py](src/agentscope/app/channel/_base.py)
- [src/agentscope/app/channel/_clients.py](src/agentscope/app/channel/_clients.py)
- [src/agentscope/app/channel/_dingtalk/_card.py](src/agentscope/app/channel/_dingtalk/_card.py)
- [src/agentscope/app/channel/_dingtalk/_channel.py](src/agentscope/app/channel/_dingtalk/_channel.py)
- [src/agentscope/app/channel/_dingtalk/_openapi.py](src/agentscope/app/channel/_dingtalk/_openapi.py)
- [src/agentscope/app/channel/_dingtalk/_tools/_list_conversations.py](src/agentscope/app/channel/_dingtalk/_tools/_list_conversations.py)
- [src/agentscope/app/channel/_dingtalk/_tools/_list_users.py](src/agentscope/app/channel/_dingtalk/_tools/_list_users.py)
- [src/agentscope/app/channel/_discord/_channel.py](src/agentscope/app/channel/_discord/_channel.py)
- [src/agentscope/app/channel/_dispatcher.py](src/agentscope/app/channel/_dispatcher.py)
- [src/agentscope/app/channel/_feishu/_channel.py](src/agentscope/app/channel/_feishu/_channel.py)
- [src/agentscope/app/channel/_gateway.py](src/agentscope/app/channel/_gateway.py)
- [src/agentscope/app/channel/_stream.py](src/agentscope/app/channel/_stream.py)
- [src/agentscope/app/deps.py](src/agentscope/app/deps.py)
- [src/agentscope/app/storage/_model/_channel.py](src/agentscope/app/storage/_model/_channel.py)
- [src/agentscope/app/storage/_sql/_alembic/versions/0003_channels.py](src/agentscope/app/storage/_sql/_alembic/versions/0003_channels.py)
- [tests/channel_clients_test.py](tests/channel_clients_test.py)
- [tests/channel_dingtalk_test.py](tests/channel_dingtalk_test.py)
- [tests/channel_discord_test.py](tests/channel_discord_test.py)
- [tests/channel_gateway_test.py](tests/channel_gateway_test.py)
- [tests/channel_routing_test.py](tests/channel_routing_test.py)
- [tests/channel_stream_test.py](tests/channel_stream_test.py)
- [tests/service_chat_channel_delivery_test.py](tests/service_chat_channel_delivery_test.py)

</details>



Channel integrations allow AgentScope agents to connect to external communication platforms such as **Feishu**, **Discord**, and **DingTalk**. The system bridges external platform events (like messages and interactive card clicks) to the internal AgentScope session and message bus infrastructure, enabling agents to operate as bots or automated assistants within third-party ecosystems.

## Purpose and Scope

This page covers the technical implementation of the channel integration subsystem in AgentScope v2. It details the core abstractions (`ChannelBase`, `ChannelGateway`, `ChannelLifecycleDispatcher`), out-of-process workers (`ChannelClients`), routing configuration, session scoping, and specific platform implementations including Feishu, Discord, and DingTalk (along with their OpenAPI, card callbacks, and wiki integrations).

Sources: [src/agentscope/app/channel/_base.py:2-14](), [src/agentscope/app/channel/_gateway.py:2-18](), [src/agentscope/app/channel/_dispatcher.py:2-16]()

---

## Architecture Overview

The channel system follows a distributed, registry-based architecture designed to separate **long-lived connection management** from **agent execution logic**. This allows bot connections to reside in dedicated worker processes while agent runs execute across a cluster of API nodes.

### Data Flow: Platform to Agent

1. **Inbound Connection**: A `ChannelLifecycleDispatcher` [src/agentscope/app/channel/_dispatcher.py:54-55]() on a worker node starts the channel's `start_listening` loop [tests/channel_clients_test.py:72-75]().
2. **Event Normalization**: The platform-specific channel translates raw payloads into a `ChannelEvent` [src/agentscope/app/channel/_base.py:57-57]() or `ChannelConfirmationResultEvent` [src/agentscope/app/channel/_base.py:107-107]().
3. **Gateway Processing**: The `ChannelGateway` [src/agentscope/app/channel/_gateway.py:46-47]() receives the event, resolves routing configurations and bindings to determine the target `agent_id` and `session_id`.
4. **Run Triggering**: The gateway calls `enqueue_run_trigger` [src/agentscope/app/channel/_gateway.py:25-25](), pushing a message to the wakeup queue on the `MessageBus` [src/agentscope/app/message_bus.py:1-1]().
5. **Agent Execution**: A `ChatService` [src/agentscope/app/_service/_chat.py:1-1]() on an API node picks up the trigger, executes the agent, and streams events back to the bus using `open_reply_stream` [src/agentscope/app/channel/_stream.py:39-56]().
6. **Outbound Delivery**: The node running the agent uses `ChannelClients` [src/agentscope/app/channel/_clients.py:47-48]() to build a stateless client and invokes `send_response` [src/agentscope/app/channel/_base.py:109-110]() to update the platform UI.

Title: "Communication Space to Code Entity Mapping"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        A["ExternalPlatformMessage"]
        B["RoutingRules"]
        C["ConversationContext"]
        D["ResponseDelivery"]
    end

    subgraph "CodeEntitySpace"
        A1["ChannelEvent"]
        B1["RoutingConfig"]
        C1["SessionScope"]
        D1["ChannelClients"]
    end

    A -- "implements" --> A1
    B -- "definedBy" --> B1
    C -- "managedVia" --> C1
    D -- "invokes" --> D1
```
Sources: [src/agentscope/app/channel/_base.py:57-57](), [src/agentscope/app/channel/_clients.py:47-48](), [src/agentscope/app/storage/_model/_channel.py:37-37](), [src/agentscope/app/storage/_model/_session.py:211-225]()

---

## Core Components & Gateway

### ChannelBase & Registry
`ChannelBase` [src/agentscope/app/channel/_base.py:23-23]() is the abstract base class for all platform integrations, defining `start_listening` [src/agentscope/app/channel/_base.py:106-107]() and `send_response` [src/agentscope/app/channel/_base.py:109-110](). The `ChannelTypeRegistry` [src/agentscope/app/channel/_registry.py:20-20]() maintains a mapping of registered platform types, their credentials, and configuration schemas.

### ChannelGateway & Reply Streaming
The `ChannelGateway` [src/agentscope/app/channel/_gateway.py:46-47]() provides inbound-only data-plane orchestration via its `process` method [src/agentscope/app/channel/_gateway.py:67-70](). It handles two main paths:
- **Messages**: Resolved via routing (`resolve` [src/agentscope/app/channel/_routing.py:29-29]()) to an `(agent_id, session_id)` pair, delivering user input or inbox hints [src/agentscope/app/channel/_gateway.py:7-10]().
- **Card Clicks (`ChannelConfirmationResultEvent`)**: Resumes paused tool approvals by matching `tool_call_id` against session state (`_handle_decision` [src/agentscope/app/channel/_gateway.py:88-91](), `resume_after_decision` [src/agentscope/app/channel/_gateway.py:37-37]()).

The `open_reply_stream` function [src/agentscope/app/channel/_stream.py:39-56]() handles reading session events gap-free from the shared `MessageBus` to decouple the reader from the execution worker.

Title: "Channel Message Processing Flow"
```mermaid
sequenceDiagram
    participant Platform as "ExternalPlatform"
    participant Dispatcher as "ChannelLifecycleDispatcher"
    participant Gateway as "ChannelGateway"
    participant Bus as "MessageBus"
    participant ChatSvc as "ChatService"
    participant Clients as "ChannelClients"

    Platform->>Dispatcher: InboundEvent
    Dispatcher->>Gateway: process(ChannelEvent)
    Gateway->>Bus: enqueue_run_trigger()
    Bus->>ChatSvc: WakeSession()
    Note over ChatSvc: Agent executes turn
    ChatSvc->>Clients: deliver()
    Clients->>Platform: send_response()
```
Sources: [src/agentscope/app/channel/_base.py:23-23](), [src/agentscope/app/channel/_channel.py:21-21](), [src/agentscope/app/channel/_gateway.py:46-70](), [src/agentscope/app/channel/_dispatcher.py:140-143](), [src/agentscope/app/channel/_clients.py:157-158](), [src/agentscope/app/channel/_stream.py:39-56]()

---

## Lifecycle Dispatcher & Out-of-Process Workers

### ChannelLifecycleDispatcher
The `ChannelLifecycleDispatcher` [src/agentscope/app/channel/_dispatcher.py:54-55]() reconciles the local node's live channel instances against `ChannelRecord` storage.
- **Reconciliation**: The `reconcile` method [src/agentscope/app/channel/_dispatcher.py:101-102]() starts new channels, stops removed or disabled ones, and restarts instances when configuration timestamps (`updated_at`) change.
- **Heartbeats**: Publishes a `ChannelHeartbeat` [src/agentscope/app/channel/_base.py:162-162]() to the message bus every 10 seconds (`LIVENESS_REFRESH_SECS` [src/agentscope/app/channel/_dispatcher.py:41-41]()).
- **Liveness**: Reports are considered valid within `LIVENESS_TTL_SECS` [src/agentscope/app/channel/_base.py:159-159]().

### ChannelClients (Out-of-Process Worker)
The `ChannelClients` [src/agentscope/app/channel/_clients.py:47-48]() factory allows processes holding no long-lived connections to send messages via platform REST APIs.
- **Caching**: Instances are cached by `channel_id` and configuration version.
- **Retirement**: Replaced instances are retired rather than closed immediately [src/agentscope/app/channel/_clients.py:99-100](), ensuring in-flight tool calls and deliveries complete safely before cleanup at shutdown.

Sources: [src/agentscope/app/channel/_base.py:159-162](), [src/agentscope/app/channel/_clients.py:47-100](), [src/agentscope/app/channel/_dispatcher.py:41-55](), [src/agentscope/app/channel/_dispatcher.py:101-102]()

---

## Service & Configuration Management

### ChannelService
The `ChannelService` [src/agentscope/app/_service/_channel.py:24-25]() handles stateless CRUD operations for channel records:
- **Create**: Validates credentials and checks uniqueness of the platform bot ID [src/agentscope/app/_service/_channel.py:69-81]().
- **Update & Delete**: Modifies routing or platform configurations and dispatches change notifications [src/agentscope/app/_service/_channel.py:102-149]().
- **Status Reporting**: Aggregates liveness heartbeats from the message bus cluster [src/agentscope/app/_service/_channel.py:153-187]().

### Session Scopes & Routing
Routing determines how an external platform's `chat_id` maps to an internal `session_id`. The `RoutingConfig` [src/agentscope/app/storage/_model/_channel.py:37-37]() defines rules for matching inbound events to agents. The `SessionSettings` [src/agentscope/app/storage/_model/_session.py:222-222]() within a `ChannelRecord` specify how sessions are created.

| Scope | Description | Code Symbol |
| :--- | :--- | :--- |
| `per_chat` | All users in a conversation share a single agent session. | `SessionScope.PER_CHAT` [src/agentscope/app/storage/_model/_session.py:211-225]() |
| `per_chat_user` | Each user in a group maintains an isolated session with the agent. | `SessionScope.PER_CHAT_USER` [src/agentscope/app/storage/_model/_session.py:211-225]() |

Title: "Session and Routing Infrastructure Mapping"
```mermaid
graph TD
    subgraph "StorageEntities"
        SR["SessionRecord"]
        CR["ChannelRecord"]
    end

    subgraph "RoutingAndConfiguration"
        OR["ChannelOrigin"]
        RC["RoutingConfig"]
        CB["ChannelBinding"]
        SS["SessionSettings"]
    end

    SR --> OR
    CR --> RC
    CR --> SS
    RC --> CB
```
Sources: [src/agentscope/app/_service/_channel.py:24-187](), [src/agentscope/app/storage/_model/_channel.py:37-37](), [src/agentscope/app/storage/_model/_session.py:44-44](), [src/agentscope/app/storage/_model/_session.py:211-225]()

---

## Concrete Channel Platforms

### Feishu Channel
The `FeishuChannel` [src/agentscope/app/channel/_feishu/_channel.py:91-91]() integrates with Feishu (Lark) using its WebSocket SDK for inbound events and HTTP API for outbound messages.
- **Event Loop Management**: Uses `_ThreadLoopProxy` [src/agentscope/app/channel/_feishu/_channel.py:62-62]() to ensure each Feishu WebSocket client runs on its own event loop within a dedicated thread.
- **Interactive Cards**: Employs `_build_approval_card` [src/agentscope/app/channel/_feishu/_card_templates.py:39-39]() and `_parse_action` [src/agentscope/app/channel/_feishu/_card_templates.py:41-41]() to handle user confirmations.

### Discord Channel
The `DiscordChannel` [src/agentscope/app/channel/_discord/_channel.py:100-100]() integrates with Discord using its async-native `discord.py` library and gateway WebSocket.
- **Event Handling**: Processes Discord events such as messages and interactions directly on the application event loop.
- **Interactive Components**: Supports Discord's interactive components for user input and confirmations, emitting `ChannelConfirmationResultEvent` [src/agentscope/app/channel/_base.py:107-107]() upon button clicks.

### DingTalk Channel
The `DingTalkChannel` [src/agentscope/app/channel/_dingtalk/_channel.py:83-84]() integrates with DingTalk enterprise bots using the official Stream SDK for inbound connectivity and `_DingTalkOpenAPI` [src/agentscope/app/channel/_dingtalk/_openapi.py:31-32]() for outbound messages, media, and interactive cards.
- **Interactive Cards**: Uses `_parse_card_callback` [src/agentscope/app/channel/_dingtalk/_card.py:47-47]() and tracking IDs (`_tracking_id` [src/agentscope/app/channel/_dingtalk/_card.py:49-49]()) to map button clicks back to `RequireUserConfirmEvent` approvals.
- **Platform Tools**: Provides tools like `ListUsers` [src/agentscope/app/channel/_dingtalk/_tools/_list_users.py:19-19]() and `ListConversations` [src/agentscope/app/channel/_dingtalk/_tools/_list_conversations.py:19-19]() for directory and chat inspection.
- **Wiki Integration**: Supports `WikiSpace` [src/agentscope/app/channel/_base.py:199-206](), `WikiNode` [src/agentscope/app/channel/_base.py:208-215](), and `WikiDocument` [src/agentscope/app/channel/_base.py:217-224]() for knowledge base interactions, with tools like `ListWikiSpaces`, `ListWikiNodes`, and `ReadWikiDocument`.

Sources: [src/agentscope/app/channel/_base.py:107-224](), [src/agentscope/app/channel/_dingtalk/_card.py:47-49](), [src/agentscope/app/channel/_dingtalk/_channel.py:83-84](), [src/agentscope/app/channel/_dingtalk/_openapi.py:31-32](), [src/agentscope/app/channel/_dingtalk/_tools/_list_conversations.py:19-19](), [src/agentscope/app/channel/_dingtalk/_tools/_list_users.py:19-19](), [src/agentscope/app/channel/_discord/_channel.py:100-100](), [src/agentscope/app/channel/_feishu/_card_templates.py:39-41](), [src/agentscope/app/channel/_feishu/_channel.py:62-91]()

---

# Page: Scheduling & Background Tasks

# Scheduling & Background Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/web_ui/frontend/src/pages/schedule/create-schedule-dialog.tsx](examples/web_ui/frontend/src/pages/schedule/create-schedule-dialog.tsx)
- [examples/web_ui/frontend/src/pages/schedule/schedule-utils.ts](examples/web_ui/frontend/src/pages/schedule/schedule-utils.ts)
- [src/agentscope/app/_manager/_background_task_manager.py](src/agentscope/app/_manager/_background_task_manager.py)
- [src/agentscope/app/_manager/_cancel_dispatcher.py](src/agentscope/app/_manager/_cancel_dispatcher.py)
- [src/agentscope/app/_manager/_scheduler/_scheduler_manager.py](src/agentscope/app/_manager/_scheduler/_scheduler_manager.py)
- [src/agentscope/app/_manager/_scheduler/_tools/_schedule_create.py](src/agentscope/app/_manager/_scheduler/_tools/_schedule_create.py)
- [src/agentscope/app/_manager/_scheduler/_tools/_schedule_delete.py](src/agentscope/app/_manager/_scheduler/_tools/_schedule_delete.py)
- [src/agentscope/app/_router/_schedule.py](src/agentscope/app/_router/_schedule.py)
- [src/agentscope/app/_router/_schema/_schedule.py](src/agentscope/app/_router/_schema/_schedule.py)
- [src/agentscope/app/message_bus/_base.py](src/agentscope/app/message_bus/_base.py)
- [src/agentscope/app/message_bus/_redis_message_bus.py](src/agentscope/app/message_bus/_redis_message_bus.py)
- [src/agentscope/app/storage/_model/_schedule.py](src/agentscope/app/storage/_model/_schedule.py)
- [tests/schedule_router_test.py](tests/schedule_router_test.py)
- [tests/service_cancel_dispatcher_test.py](tests/service_cancel_dispatcher_test.py)
- [tests/service_inbox_middleware_test.py](tests/service_inbox_middleware_test.py)
- [tests/service_message_bus_test.py](tests/service_message_bus_test.py)
- [tests/service_scheduler_test.py](tests/service_scheduler_test.py)

</details>



## Purpose and Scope

This page documents the scheduling and background task infrastructure in the AgentScope Agent Service. It covers the lifecycle management of recurring and one-off scheduled tasks via `SchedulerManager`, the HTTP API endpoints (`schedule_router`), Pydantic schemas (`_schema/_schedule.py`), storage models (`ScheduleRecord`), tool-driven schedule creation and deletion (`ScheduleCreate`, `ScheduleDelete`), and asynchronous background execution managed by `BackgroundTaskManager` and `CancelDispatcher`.

Sources: `src/agentscope/app/_manager/_scheduler/_scheduler_manager.py`, `src/agentscope/app/_router/_schedule.py`, `src/agentscope/app/storage/_model/_schedule.py`

---

## 1. Storage Models & Schema Definitions

Schedules are persisted as structured records in the storage backend. A schedule configuration encapsulates cron rules, timezones, temporal execution bounds, target agent bindings, chat configurations, and permissions.

### Schedule Data Model
- **`ScheduleRecord`**: The root persistence entity containing metadata (`id`, `user_id`, `agent_id`, `created_at`, `updated_at`) and payload data (`data`).
- **`ScheduleData`**: Encapsulates schedule properties:
  - `cron_expression`: Standard 5-field cron expression (e.g., `0 9 * * *`).
  - `timezone`: IANA timezone name (e.g., `Asia/Shanghai`).
  - `started_at` / `ended_at`: Optional absolute temporal boundaries.
  - `stateful`: Boolean determining whether consecutive executions share a persistent session context or spawn fresh sessions.
  - `permission_mode`: Permission enforcement level during headless execution (defaults to `PermissionMode.DONT_ASK` since no human user is present).
  - `source`: Origin marker (`ScheduleSource.USER` or generated via tools).

```
Diagram 1: Natural Language Space to Code Entity Space (Schedule Storage Model & API Schemas)
```
```mermaid
graph TD
    User["User/Agent Request"] -->|CreateScheduleRequest| Router["agentscope.app._router._schedule.create_schedule"]
    Router -->|Validates via| Val["SchedulerManager.validate_schedule"]
    Val -->|Constructs| Rec["ScheduleRecord"]
    Rec -->|Contains| Data["ScheduleData"]
    Data -->|Persists via| Store["StorageBase.upsert_schedule"]
    Store -->|Notifies| Notifier["SchedulerManager.notify_changed"]

    style User fill:none,stroke:#000,stroke-width:1px
    style Router fill:none,stroke:#000,stroke-width:1px
    style Val fill:none,stroke:#000,stroke-width:1px
    style Rec fill:none,stroke:#000,stroke-width:1px
    style Data fill:none,stroke:#000,stroke-width:1px
    style Store fill:none,stroke:#000,stroke-width:1px
    style Notifier fill:none,stroke:#000,stroke-width:1px
```

Sources: `src/agentscope/app/storage/_model/_schedule.py`, `src/agentscope/app/_router/_schema/_schedule.py`, `src/agentscope/app/_router/_schedule.py`

---

## 2. API Routers and Schemas

The schedule router provides RESTful endpoints under the `/schedule` prefix for user-facing management of scheduled tasks.

### Key Endpoints
- **`GET /schedule/`**: Lists all scheduled tasks owned by the authenticated user [src/agentscope/app/_router/_schedule.py:38-58]().
- **`POST /schedule/`**: Validates agent visibility, checks resource access policies for credentials, validates the cron expression/timezone using `SchedulerManager.validate_schedule()`, persists the record, and notifies the scheduler owner [src/agentscope/app/_router/_schedule.py:61-139]().
- **`PATCH /schedule/{schedule_id}`**: Updates fields partially, recalculates triggers, and triggers immediate reconciliation [src/agentscope/app/_router/_schedule.py:142-202]().

Sources: `src/agentscope/app/_router/_schedule.py`, `src/agentscope/app/_router/_schema/_schedule.py`

---

## 3. Scheduler Manager & Timer Execution

`SchedulerManager` manages the cron scheduler lifecycle within the agent service using an in-memory `AsyncIOScheduler` instance powered by `apscheduler`.

### Deployment Topology & Reconciliation
- **Single-Node Timer Owner**: In multi-replica deployments, exactly one node enables the scheduler (`enabled=True`), holding the active timers in memory. Other nodes can create, edit, or delete schedules, but do not fire them.
- **Source of Truth**: Storage is the definitive source of truth. The timer-owning node runs a periodic reconciliation loop (`_periodic()`, every 60 seconds) and listens for lifecycle notifications (`_listen()`) via the message bus to reconcile in-memory jobs with storage updates [src/agentscope/app/_manager/_scheduler/_scheduler_manager.py:55-136]().

### Trigger Execution Flow
When a timer fires:
1. Skips execution if `enabled` is false.
2. Resolves or creates the target execution session (stateful schedules reuse a fixed session ID; non-stateful schedules create a fresh session per run).
3. Constructs a `HintBlock` containing a `<scheduled-task>` prompt wrapper and pushes it to the target session's inbox.
4. Enqueues a wakeup event via `MessageBus` so the application-wide `WakeupDispatcher` picks up and executes the session [src/agentscope/app/_manager/_scheduler/_scheduler_manager.py:155-190]().

```
Diagram 2: Natural Language Space to Code Entity Space (Trigger Execution Flow)
```
```mermaid
graph TD
    Timer["APScheduler Timer Tick"] -->|Executes Coroutine| Trigger["SchedulerManager._build_trigger"]
    Trigger -->|Checks enabled| Check{Enabled?}
    Check -->|No| Noop["Skip Execution"]
    Check -->|Yes| Session["Create or Resolve Session"]
    Session -->|Pushes HintBlock| BusQueue["MessageBus.queue_push (Inbox)"]
    Session -->|Enqueues Wakeup| BusWake["MessageBus.enqueue_wakeups"]
    BusWake -->|Processed by| Dispatcher["WakeupDispatcher"]

    style Timer fill:none,stroke:#000,stroke-width:1px
    style Trigger fill:none,stroke:#000,stroke-width:1px
    style Check fill:none,stroke:#000,stroke-width:1px
    style Noop fill:none,stroke:#000,stroke-width:1px
    style Session fill:none,stroke:#000,stroke-width:1px
    style BusQueue fill:none,stroke:#000,stroke-width:1px
    style BusWake fill:none,stroke:#000,stroke-width:1px
    style Dispatcher fill:none,stroke:#000,stroke-width:1px
```

Sources: `src/agentscope/app/_manager/_scheduler/_scheduler_manager.py`

---

## 4. Schedule Tools (`ScheduleCreate` & `ScheduleDelete`)

Agents can autonomously configure schedules or remove them via built-in tools.

### `ScheduleCreate`
- Defined in `src/agentscope/app/_manager/_scheduler/_tools/_schedule_create.py`.
- Allows agents to register recurring or one-off tasks by specifying cron expressions, timezones, descriptions, statefulness, and permission modes.
- Persists the record via storage and invokes `scheduler_manager.notify_changed()` to alert the scheduler.

### `ScheduleDelete`
- Defined in `src/agentscope/app/_manager/_scheduler/_tools/_schedule_delete.py`.
- Enables agents to delete existing schedules by ID, removing them from storage and updating the scheduler state.

Sources: `src/agentscope/app/_manager/_scheduler/_tools/_schedule_create.py`, `src/agentscope/app/_manager/_scheduler/_tools/_schedule_delete.py`

---

## 5. Background Task Manager & Cancel Dispatcher

In addition to scheduled cron jobs, AgentService supports asynchronous background tasks and cancellation handling.

- **`BackgroundTaskManager`**: Manages fire-and-forget or tracked asynchronous background tasks across the service lifecycle, ensuring proper error capture and resource cleanup.
- **`CancelDispatcher`**: Listens for cancellation requests across distributed nodes via the message bus, permitting immediate termination of running agent sessions or background tasks.

Sources: `src/agentscope/app/_manager/_background_task_manager.py`, `src/agentscope/app/_manager/_cancel_dispatcher.py`

---

# Page: Web UI Frontend

# Web UI Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/web_ui/frontend/package.json](examples/web_ui/frontend/package.json)
- [examples/web_ui/frontend/src/components/panel/McpPanel.tsx](examples/web_ui/frontend/src/components/panel/McpPanel.tsx)
- [examples/web_ui/frontend/src/components/panel/PanelDock.tsx](examples/web_ui/frontend/src/components/panel/PanelDock.tsx)
- [examples/web_ui/frontend/src/components/panel/PanelEmpty.tsx](examples/web_ui/frontend/src/components/panel/PanelEmpty.tsx)
- [examples/web_ui/frontend/src/components/panel/PermissionPanel.tsx](examples/web_ui/frontend/src/components/panel/PermissionPanel.tsx)
- [examples/web_ui/frontend/src/components/panel/SkillPanel.tsx](examples/web_ui/frontend/src/components/panel/SkillPanel.tsx)
- [examples/web_ui/frontend/src/components/panel/TaskPanel.tsx](examples/web_ui/frontend/src/components/panel/TaskPanel.tsx)
- [examples/web_ui/frontend/src/components/ui/resizable.tsx](examples/web_ui/frontend/src/components/ui/resizable.tsx)
- [examples/web_ui/frontend/src/components/ui/toggle.tsx](examples/web_ui/frontend/src/components/ui/toggle.tsx)
- [examples/web_ui/pnpm-lock.yaml](examples/web_ui/pnpm-lock.yaml)

</details>



The AgentScope Web UI is a React-based single-page application (SPA) built with TypeScript and Vite. It serves as the primary human-interactive layer for the Agent Service, providing a visual environment for multi-agent chat, workspace management, and resource configuration (credentials, knowledge bases, MCP servers, and skills) [examples/web_ui/frontend/package.json:1-74]().

As a parent page, this section provides a high-level overview of the application structure, routing, styling, internationalization, and entity mapping. For detailed technical specifications, refer to the child pages:
- **Chat Interface**: For details, see [Chat Interface](#8.1).
- **Management Pages & Panels**: For details, see [Management Pages & Panels](#8.2).
- **Frontend API Client**: For details, see [Frontend API Client](#8.3).

---

## Application Structure & Routing

The frontend is structured as a client-side routed application using `react-router-dom` [examples/web_ui/frontend/package.json:45](). It utilizes a layout-driven architecture where the `AppLayout` component provides a persistent navigation sidebar via `AppSidebar`, while page-specific content is rendered within an `Outlet`.

Diagram: Application Routing to Code Entities
```mermaid
graph TD
    App["App.tsx"] --> QueryClientProvider["QueryClientProvider"]
    QueryClientProvider --> OnbordaProvider["OnbordaProvider"]
    OnbordaProvider --> UploadProvider["UploadProvider"]
    UploadProvider --> RouterProvider["RouterProvider"]

    RouterProvider --> AppLayout["AppLayout.tsx"]
    AppLayout --> AppSidebar["AppSidebar.tsx"]
    AppLayout --> Outlet["Outlet"]
    
    Outlet --> ChatPage["ChatViewport.tsx"]
    Outlet --> ChannelPage["ChannelPage.tsx"]
    Outlet --> KnowledgePage["KnowledgeBasePanel.tsx"]
    Outlet --> MCPHubPage["McpPanel.tsx"]
    Outlet --> SkillHubPage["SkillPanel.tsx"]
    Outlet --> CredentialPage["CreateCredentialDialog.tsx"]

    SetupPage["SetupPage.tsx"]
```

Sources:
- Package dependencies: [examples/web_ui/frontend/package.json:1-74]()
- Panel dock component layout: [examples/web_ui/frontend/src/components/panel/PanelDock.tsx:143-189]()

---

## Setup, Theming, and Localization

### Setup and Health Probing
Before the application is accessible, the setup route checks browser storage for server configuration to determine if setup is complete. It uses health APIs to probe the backend and verify service compatibility. The setup components handle this initial configuration and render when initial parameters are missing.

### Styling and Theming
The project uses Tailwind CSS integrated with `shadcn/ui` component primitives, supported by structural layout components such as `PanelDock` [examples/web_ui/frontend/src/components/panel/PanelDock.tsx:143-189]() and resizable primitives [examples/web_ui/frontend/src/components/ui/resizable.tsx:5-40](). It supports both light and dark modes via CSS custom properties. Theme initialization occurs prior to the first paint to prevent flashes.

### Internationalization (i18n)
The UI supports multi-language execution through JSON locale files, managing localized labels for navigation, tool names, error handlers, and conversational prompts [examples/web_ui/frontend/package.json:29-30](). The translation hooks provide access to these localized strings across all view components.

Sources:
- Panel dock component: [examples/web_ui/frontend/src/components/panel/PanelDock.tsx:143-189]()
- Resizable primitives: [examples/web_ui/frontend/src/components/ui/resizable.tsx:5-40]()

---

## Error Handling

The frontend implements route-level error boundaries to catch errors that occur within a route's element and display user-friendly messages with options to retry or navigate home, preventing the entire application from crashing. Error details are extracted using formatting helpers while full error tracing is logged to the console for developers.

Sources:
- Package configuration: [examples/web_ui/frontend/package.json:1-74]()

---

## Entity Mapping: Frontend to Backend

The frontend communicates with the FastAPI backend through a typed TypeScript API client layer that mirrors server-side Pydantic models. Specific docked panels (such as `McpPanel`, `SkillPanel`, `PermissionPanel`, and `TaskPanel`) consume data structures defined across the client boundary [examples/web_ui/frontend/src/components/panel/McpPanel.tsx:197-209](), [examples/web_ui/frontend/src/components/panel/SkillPanel.tsx:65-72](), [examples/web_ui/frontend/src/components/panel/PermissionPanel.tsx:154-162](), [examples/web_ui/frontend/src/components/panel/TaskPanel.tsx:86-98]().

Diagram: Frontend Components to Backend API Service Mapping
```mermaid
graph LR
    subgraph "UI Component Space"
        ChatViewport["ChatViewport.tsx"]
        McpPanel["McpPanel.tsx"]
        SkillPanel["SkillPanel.tsx"]
        PermissionPanel["PermissionPanel.tsx"]
        TaskPanel["TaskPanel.tsx"]
    end

    subgraph "API Client Space"
        apiClient["APIClient"]
    end

    subgraph "Backend Entity & Service Space"
        chatRouter["_router/_chat.py"]
        sessionRouter["_router/_session.py"]
        ChatService["_service/_chat.py"]
    end

    ChatViewport --> apiClient
    McpPanel --> apiClient
    SkillPanel --> apiClient
    PermissionPanel --> apiClient
    TaskPanel --> apiClient

    apiClient --> chatRouter
    apiClient --> sessionRouter
    chatRouter --> ChatService
```

Sources:
- MCP panel binding: [examples/web_ui/frontend/src/components/panel/McpPanel.tsx:197-209]()
- Skill panel binding: [examples/web_ui/frontend/src/components/panel/SkillPanel.tsx:65-72]()
- Permission panel binding: [examples/web_ui/frontend/src/components/panel/PermissionPanel.tsx:154-162]()
- Task panel binding: [examples/web_ui/frontend/src/components/panel/TaskPanel.tsx:86-98]()

---

## Child Section Overview

- **Chat Interface**: Covers message list rendering (`ChatViewport`), message bubbles, tool call visualizations, HITL confirmation components (`ConfirmCard`), and SSE streaming hooks (`useMessages`, `TextInput`). For details, see [Chat Interface](#8.1).
- **Management Pages & Panels**: Covers administrative dialogs, credential management, knowledge bases, MCP and Skill Hub integrations (`PanelDock`, `McpPanel`, `SkillPanel`, `PermissionPanel`, `TaskPanel`), channel configurations, session management, and docking panels. For details, see [Management Pages & Panels](#8.2).
- **Frontend API Client**: Covers base client configuration, generated modules, TypeScript interfaces mirroring server schemas, and request interceptors. For details, see [Frontend API Client](#8.3).

---

# Page: Chat Interface

# Chat Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/web_ui/frontend/index.html](examples/web_ui/frontend/index.html)
- [examples/web_ui/frontend/src/assets/images/agentscope_mono.svg](examples/web_ui/frontend/src/assets/images/agentscope_mono.svg)
- [examples/web_ui/frontend/src/components/chat/ASMessageBubble.tsx](examples/web_ui/frontend/src/components/chat/ASMessageBubble.tsx)
- [examples/web_ui/frontend/src/components/chat/ConfirmCard.tsx](examples/web_ui/frontend/src/components/chat/ConfirmCard.tsx)
- [examples/web_ui/frontend/src/components/chat/SubagentHitlCard.tsx](examples/web_ui/frontend/src/components/chat/SubagentHitlCard.tsx)
- [examples/web_ui/frontend/src/components/chat/tool-renderers/BashRenderer.tsx](examples/web_ui/frontend/src/components/chat/tool-renderers/BashRenderer.tsx)
- [examples/web_ui/frontend/src/components/chat/tool-renderers/DefaultRenderer.tsx](examples/web_ui/frontend/src/components/chat/tool-renderers/DefaultRenderer.tsx)
- [examples/web_ui/frontend/src/components/chat/tool-renderers/EditRenderer.tsx](examples/web_ui/frontend/src/components/chat/tool-renderers/EditRenderer.tsx)
- [examples/web_ui/frontend/src/components/chat/tool-renderers/ReadRenderer.tsx](examples/web_ui/frontend/src/components/chat/tool-renderers/ReadRenderer.tsx)
- [examples/web_ui/frontend/src/components/chat/tool-renderers/WriteRenderer.tsx](examples/web_ui/frontend/src/components/chat/tool-renderers/WriteRenderer.tsx)
- [examples/web_ui/frontend/src/components/chat/tool-renderers/_shared.tsx](examples/web_ui/frontend/src/components/chat/tool-renderers/_shared.tsx)
- [examples/web_ui/frontend/src/components/layout/AppSidebar.tsx](examples/web_ui/frontend/src/components/layout/AppSidebar.tsx)
- [examples/web_ui/frontend/src/hooks/useMessages.ts](examples/web_ui/frontend/src/hooks/useMessages.ts)
- [examples/web_ui/frontend/src/hooks/useSessions.ts](examples/web_ui/frontend/src/hooks/useSessions.ts)
- [examples/web_ui/frontend/src/index.css](examples/web_ui/frontend/src/index.css)
- [examples/web_ui/frontend/src/pages/chat/index.tsx](examples/web_ui/frontend/src/pages/chat/index.tsx)
- [examples/web_ui/frontend/src/pages/credential/index.tsx](examples/web_ui/frontend/src/pages/credential/index.tsx)
- [src/agentscope/credential/_moonshot.py](src/agentscope/credential/_moonshot.py)

</details>



## Purpose and Scope

This page documents section 8.1 of the AgentScope Web UI frontend architecture: the Chat Interface. It details the React component hierarchy (`ChatPageInner`, `ChatViewport`, `ChatContent`, `TextInput`, `ASMessageBubble`), tool renderers, Human-in-the-Loop (`ConfirmCard`, `SubagentHitlCard`), state management via `useMessages`, and Server-Sent Events (SSE) stream consumption.

Sources: [examples/web_ui/frontend/src/pages/chat/index.tsx:59-79]()

---

## Architecture Overview & Routing

The chat interface relies on a hierarchical shell separating routing context from viewport execution:

*   **`ChatPageInner`**: The outer shell that owns the `(agent, session)` context derived directly from URL parameters (`urlAgentId`, `urlSessionId`, `urlMemberId`) [examples/web_ui/frontend/src/pages/chat/index.tsx:93-102](). It computes `effectiveAgentId` and `effectiveSessionId` to support both standalone sessions and team member drill-downs [examples/web_ui/frontend/src/pages/chat/index.tsx:133-143]().
*   **`ChatViewport`**: The primary container for a single session, managing model configurations, permission modes, and the panel dock.
*   **`useMessages`**: The stateful hook managing message arrays, SSE event consumption, and HITL lifecycles [examples/web_ui/frontend/src/hooks/useMessages.ts:118-148]().

### Data Flow: From Natural Language Space to Code Entity Space

The following diagram maps user actions and backend events to concrete frontend code entities during streaming execution, bridging natural language spaces to code entities.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        A["UserPromptOrAgentReasoningEvent"] --> B["ChatServiceReplyStream"]
    end

    subgraph CodeEntitySpace["CodeEntitySpace"]
        B -- "SSEStreamSessionsStream" --> C["chatApi.stream[api/chat.ts]"]
        C --> D["useMessages[hooks/useMessages.ts]"]
        D --> E["processEventOrAppendEvent[useMessages.ts]"]
        E --> F["msgsState[Msg[]]"]
        F --> G["ChatContentComponent[components/chat/ChatContent.tsx]"]
        G --> H["ASMessageBubbleComponent[components/chat/ASMessageBubble.tsx]"]
    end
```
Sources: [examples/web_ui/frontend/src/hooks/useMessages.ts:118-148](), [examples/web_ui/frontend/src/pages/chat/index.tsx:93-102]()

---

## Core Components

### ChatViewport
`ChatViewport` organizes the active session's workspace. It utilizes a layout framework to arrange the chat content alongside the panel dock for MCP, skills, tasks, and permissions. It tracks local UI states and synchronizes updates via session API integrations.

Sources: [examples/web_ui/frontend/src/pages/chat/index.tsx:60-79]()

### ChatContent, ASMessageBubble & TextInput
*   **`ChatContent`**: Manages the scrollable message container and integrates scroll anchoring during token streaming.
*   **`ASMessageBubble`**: Renders individual `Msg` instances, utilizing `groupToolCalls` to fold consecutive tool calls into unified collapsible blocks [examples/web_ui/frontend/src/components/chat/ASMessageBubble.tsx:137-199](). It also handles rendering of audio blocks with playback controls [examples/web_ui/frontend/src/components/chat/ASMessageBubble.tsx:210-223]().
*   **`TextInput`**: A multi-functional composer supporting auto-growing textareas, asynchronous file processing via file processors, and phase tracking (`idle`, `streaming`, `interrupting`). It handles file attachments, displaying processing status for each file.

Sources: [examples/web_ui/frontend/src/components/chat/ASMessageBubble.tsx:137-199](), [examples/web_ui/frontend/src/components/chat/ASMessageBubble.tsx:210-223]()

---

## Tool Renderers

AgentScope uses specialized renderers wrapped around tool blocks to visualize tool executions consistently.

### Data Flow: Tool Call Grouping to Renderer Mapping

```mermaid
graph TD
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        A["ToolCallAndToolResultEvents"] --> B["BackendExecutionEngine"]
    end

    subgraph CodeEntitySpace["CodeEntitySpace"]
        B --> C["groupToolCalls[ASMessageBubble.tsx]"]
        C --> D["ExtendedContentBlock[ToolCallGroupBlock]"]
        D --> E["renderToolCall[components/chat/tool-renderers/index.tsx]"]
        E --> F["BashReadEditWriteRenderers"]
    end
```
Sources: [examples/web_ui/frontend/src/components/chat/ASMessageBubble.tsx:137-199](), [examples/web_ui/frontend/src/components/chat/ASMessageBubble.tsx:29-29]()

| Tool Category | Renderer Implementation | Key Code Symbols |
| :--- | :--- | :--- |
| **Bash** | Renders shell commands and terminal output | `BashRenderer` |
| **Read** | Displays file contents with line numbers | `ReadRenderer` |
| **Write** | Displays file creation/overwrites with diff statistics | `WriteRenderer`, `countDiffStats` [examples/web_ui/frontend/src/components/chat/tool-renderers/_shared.tsx:158-169]() |
| **Edit** | Renders unified diffs of file changes | `EditRenderer`, `getResultDiff` [examples/web_ui/frontend/src/components/chat/tool-renderers/_shared.tsx:175-178]() |
| **Default** | Fallback for generic or MCP tool calls | `DefaultRenderer` [examples/web_ui/frontend/src/components/chat/tool-renderers/DefaultRenderer.tsx:8-10]() |

Sources: [examples/web_ui/frontend/src/components/chat/ASMessageBubble.tsx:29-29](), [examples/web_ui/frontend/src/components/chat/tool-renderers/_shared.tsx:158-169](), [examples/web_ui/frontend/src/components/chat/tool-renderers/_shared.tsx:175-178](), [examples/web_ui/frontend/src/components/chat/tool-renderers/DefaultRenderer.tsx:8-10]()

---

## Human-in-the-Loop (HITL)

HITL interactions are managed via confirmation cards when permissions or approvals are required.

### ConfirmCard
Triggered when a `ToolCallBlock` enters the `asking` state. It supports keyboard navigation (`ArrowUp`, `ArrowDown`, `Enter`) [examples/web_ui/frontend/src/components/chat/ConfirmCard.tsx:51-69]() and suggested permission rules to bypass future prompts within the same session. The card's options are dynamically determined by the presence of `suggested_rules` in the `ToolCallBlock` [examples/web_ui/frontend/src/components/chat/ConfirmCard.tsx:25-28]().

Sources: [examples/web_ui/frontend/src/components/chat/ConfirmCard.tsx:25-28](), [examples/web_ui/frontend/src/components/chat/ConfirmCard.tsx:51-69]()

### SubagentHitlCard
In multi-agent teams, team members may request confirmations. The backend's `SubagentHitlProjector` projects these requests onto the leader session via `CustomEvent` payloads (`name="subagent_require_user_confirm"`), rendered via `SubagentHitlCard` [examples/web_ui/frontend/src/hooks/useMessages.ts:29-44](). This component renders pending tool calls originating from subagents, adding a header to identify the requesting agent [examples/web_ui/frontend/src/components/chat/SubagentHitlCard.tsx:41-44]().

Sources: [examples/web_ui/frontend/src/hooks/useMessages.ts:29-44](), [examples/web_ui/frontend/src/components/chat/SubagentHitlCard.tsx:41-44]()

---

## State Management & SSE Consumption: useMessages Hook

The `useMessages` hook synchronizes historical messages with the live SSE event stream.

### Message Lifecycle State Machine

```mermaid
stateDiagram-v2
    direction LR
    state "idle[ReplyPhase=idle]" as Idle
    state "streaming[ReplyPhase=streaming]" as Streaming
    state "interrupting[ReplyPhase=interrupting]" as Interrupting

    [*] --> Idle : InitialState
    Idle --> Streaming : ReplyStartEvent
    Streaming --> Streaming : ContentBlockDeltaEvent
    Streaming --> Interrupting : onInterruptOrUserClickStop
    Interrupting --> Idle : ReplyEndEventOrTimeout
    Streaming --> Idle : ReplyEndEvent
```
Sources: [examples/web_ui/frontend/src/hooks/useMessages.ts:82-82](), [examples/web_ui/frontend/src/hooks/useMessages.ts:118-148]()

### Key Functions in `useMessages`
*   **Event Processing & SSE**: Subscribes to `/sessions/{sid}/stream`, consuming `AgentEvent` objects and updating the `msgs` state array [examples/web_ui/frontend/src/hooks/useMessages.ts:118-148]().
*   **`onUserConfirm(...)`**: Sends HITL confirmations via chat API endpoints.
*   **`abort()` / `interrupt()`**: Transitions phase to `interrupting` while awaiting the terminal `ReplyEndEvent`. A safety timeout (`INTERRUPT_TIMEOUT_MS`) is implemented to revert to `idle` if the `ReplyEndEvent` is not received [examples/web_ui/frontend/src/hooks/useMessages.ts:85-85]().

Sources: [examples/web_ui/frontend/src/hooks/useMessages.ts:82-85](), [examples/web_ui/frontend/src/hooks/useMessages.ts:118-148]()

---

# Page: Management Pages & Panels

# Management Pages & Panels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/web_ui/frontend/package.json](examples/web_ui/frontend/package.json)
- [examples/web_ui/frontend/src/api/knowledgeBase.ts](examples/web_ui/frontend/src/api/knowledgeBase.ts)
- [examples/web_ui/frontend/src/components/dialog/AgentDialog.tsx](examples/web_ui/frontend/src/components/dialog/AgentDialog.tsx)
- [examples/web_ui/frontend/src/components/dialog/CreateCredentialDialog.tsx](examples/web_ui/frontend/src/components/dialog/CreateCredentialDialog.tsx)
- [examples/web_ui/frontend/src/components/dialog/EditAgentDialog.tsx](examples/web_ui/frontend/src/components/dialog/EditAgentDialog.tsx)
- [examples/web_ui/frontend/src/components/dialog/EditCredentialDialog.tsx](examples/web_ui/frontend/src/components/dialog/EditCredentialDialog.tsx)
- [examples/web_ui/frontend/src/components/dialog/RenameSessionDialog.tsx](examples/web_ui/frontend/src/components/dialog/RenameSessionDialog.tsx)
- [examples/web_ui/frontend/src/components/knowledge/DocumentDetailDrawer.tsx](examples/web_ui/frontend/src/components/knowledge/DocumentDetailDrawer.tsx)
- [examples/web_ui/frontend/src/components/knowledge/KnowledgeDocumentsPanel.tsx](examples/web_ui/frontend/src/components/knowledge/KnowledgeDocumentsPanel.tsx)
- [examples/web_ui/frontend/src/components/panel/McpPanel.tsx](examples/web_ui/frontend/src/components/panel/McpPanel.tsx)
- [examples/web_ui/frontend/src/components/panel/PanelDock.tsx](examples/web_ui/frontend/src/components/panel/PanelDock.tsx)
- [examples/web_ui/frontend/src/components/panel/PanelEmpty.tsx](examples/web_ui/frontend/src/components/panel/PanelEmpty.tsx)
- [examples/web_ui/frontend/src/components/panel/PermissionPanel.tsx](examples/web_ui/frontend/src/components/panel/PermissionPanel.tsx)
- [examples/web_ui/frontend/src/components/panel/SkillPanel.tsx](examples/web_ui/frontend/src/components/panel/SkillPanel.tsx)
- [examples/web_ui/frontend/src/components/panel/TaskPanel.tsx](examples/web_ui/frontend/src/components/panel/TaskPanel.tsx)
- [examples/web_ui/frontend/src/components/popover/ModelParametersPopover.tsx](examples/web_ui/frontend/src/components/popover/ModelParametersPopover.tsx)
- [examples/web_ui/frontend/src/components/select/EmbeddingSelect.tsx](examples/web_ui/frontend/src/components/select/EmbeddingSelect.tsx)
- [examples/web_ui/frontend/src/components/select/LlmSelect.tsx](examples/web_ui/frontend/src/components/select/LlmSelect.tsx)
- [examples/web_ui/frontend/src/components/ui/calendar.tsx](examples/web_ui/frontend/src/components/ui/calendar.tsx)
- [examples/web_ui/frontend/src/components/ui/resizable.tsx](examples/web_ui/frontend/src/components/ui/resizable.tsx)
- [examples/web_ui/frontend/src/components/ui/toggle.tsx](examples/web_ui/frontend/src/components/ui/toggle.tsx)
- [examples/web_ui/frontend/src/hooks/useKnowledgeBases.ts](examples/web_ui/frontend/src/hooks/useKnowledgeBases.ts)
- [examples/web_ui/frontend/src/hooks/useKnowledgeDocuments.ts](examples/web_ui/frontend/src/hooks/useKnowledgeDocuments.ts)
- [examples/web_ui/frontend/src/hooks/useSkills.ts](examples/web_ui/frontend/src/hooks/useSkills.ts)
- [examples/web_ui/frontend/src/utils/common.ts](examples/web_ui/frontend/src/utils/common.ts)
- [examples/web_ui/frontend/tsconfig.app.json](examples/web_ui/frontend/tsconfig.app.json)
- [examples/web_ui/pnpm-lock.yaml](examples/web_ui/pnpm-lock.yaml)

</details>



The purpose of this page is to document the AgentScope Web UI management pages, dialogs, contextual panels, and layout primitives. These components bridge user intents to underlying FastAPI backend services, managing resources such as knowledge bases, agents, credentials, MCP/Skill hubs, channels, and session workspaces.

---

## Architecture Overview & Data Flow

The management UI is structured into two primary patterns:
1. **Full-screen Pages**: Dedicated routes for broad resource management [examples/web_ui/frontend/package.json:1-74]().
2. **Contextual Panels**: Dockable sidebars within the chat viewport that provide session-specific controls (e.g., Team, Skill, Permissions, Task, MCP).

### Data Flow: Natural Language to Code Entity Space

The following diagrams map high-level user goals to frontend components, hooks, and backend FastAPI endpoints.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Create_New_Agent"]
        B["Add_API_Key"]
        C["Equip_A_Skill"]
        D["Upload_Knowledge_Document"]
        E["Configure_Channel"]
        F["Schedule_Agent_Task"]
    end

    subgraph "Code_Entity_Space_Frontend"
        A1["AgentDialog.tsx"]
        B1["EditCredentialDialog.tsx"]
        C1["McpPanel.tsx"]
        D1["KnowledgeDocumentsPanel.tsx"]
        E1["useSkills.ts"]
        F1["CreateScheduleDialog.tsx"]

        A2["useAgents"]
        B2["credentialApi"]
        C2["useMCPs"]
        D2["useKnowledgeDocuments"]
        E2["useSkills"]
        F2["useSchedules"]
    end

    subgraph "Backend_FastAPI_Service"
        A3["POST_Agents"]
        B3["POST_Credentials"]
        C3["POST_Workspace_MCPs"]
        D3["POST_Knowledge_Documents"]
        E3["POST_Skills"]
        F3["POST_schedule"]
    end

    A --> A1
    A1 --> A2
    A2 --> A3

    B --> B1
    B1 --> B2
    B2 --> B3

    C --> C1
    C1 --> C2
    C2 --> C3

    D --> D1
    D1 --> D2
    D2 --> D3

    E --> E1
    E1 --> E2
    E2 --> E3

    F --> F1
    F1 --> F2
    F2 --> F3
```

Sources: [examples/web_ui/frontend/src/components/dialog/AgentDialog.tsx:33-133](), [examples/web_ui/frontend/src/hooks/useKnowledgeDocuments.ts:16-54](), [examples/web_ui/frontend/src/hooks/useSkills.ts:13-45]()

---

## Knowledge Base Page & Documents Panel

The Knowledge Base page manages vector store collections and document ingestion pipelines through the `KnowledgeDocumentsPanel` component [examples/web_ui/frontend/src/components/knowledge/KnowledgeDocumentsPanel.tsx:27-31]().

### Configuration and Ingestion Lifecycle
Knowledge bases are pinned to specific embedding model configs and chunker configs.
*   **Status Aggregation**: The `KnowledgeDocumentStatus` union tracks progression through `queued`, `uploading`, `pending`, `parsing`, `chunking`, and `indexing`, settling on `ready` or `error` [examples/web_ui/frontend/src/components/knowledge/KnowledgeDocumentsPanel.tsx:40-41](). The `StatusBadge` component renders these states with appropriate icons [examples/web_ui/frontend/src/components/knowledge/KnowledgeDocumentsPanel.tsx:54-92]().
*   **Optimistic UI & Polling**: `KnowledgeDocumentsPanel` merges local upload tasks with server-side `KnowledgeDocumentView` items fetched via `useKnowledgeDocuments` [examples/web_ui/frontend/src/hooks/useKnowledgeDocuments.ts:16-54](), [examples/web_ui/frontend/src/components/knowledge/KnowledgeDocumentsPanel.tsx:36-38]().

```mermaid
graph TD
    subgraph "Frontend_Indexing"
        UI["User_Uploads_File"] --> UPLOAD_TASK["UploadTask_Local"]
        UPLOAD_TASK --> MERGE["Merge_Local_and_Server_Records"]
        MERGE --> ROW_VIEW["RowView_Render_Progress"]
    end

    subgraph "Backend_IndexWorker"
        ROW_VIEW -- "Polling" --> API_STATUS["GET_Document_Status"]
        API_STATUS --> WORKER["IndexWorker.process()"]
        WORKER -- "CAS Lease" --> STORAGE_ACQUIRE["Storage.acquire_knowledge_document_lease()"]
        STORAGE_ACQUIRE --> PIPELINE["_run_pipeline()"]
        PIPELINE --> STORAGE_UPDATE["Storage.update_knowledge_document_status()"]
    end
```

Sources: [examples/web_ui/frontend/src/components/knowledge/KnowledgeDocumentsPanel.tsx:27-200](), [examples/web_ui/frontend/src/hooks/useKnowledgeDocuments.ts:16-54]()

---

## Agent & Session Management

### Agent Dialogs
Agents are managed via `AgentDialog`, which binds dynamic schemas returned by `useAgentSchema` to `AgentFormFields` [examples/web_ui/frontend/src/components/dialog/AgentDialog.tsx:33-133]().
*   **Creation**: Initialises defaults using `defaultAgentFormValues(schema)` and invokes `create` from `useAgents` [examples/web_ui/frontend/src/components/dialog/AgentDialog.tsx:43-77]().

Sources: [examples/web_ui/frontend/src/components/dialog/AgentDialog.tsx:33-133]()

### Schedule Management

The AgentScope UI provides a dedicated interface for scheduling agent tasks, allowing users to define recurring or one-off executions of agents.

#### Frontend Implementation
*   **Task Details**: `name` and `description` for the schedule.
*   **Frequency & Timing**: Timezone-aware date and time selection, converting inputs into cron expressions via utility helpers.
*   **Agent and Model Selection**: Selection via `LlmSelect` [examples/web_ui/frontend/src/components/select/LlmSelect.tsx:23-51]().

Sources: [examples/web_ui/frontend/src/components/select/LlmSelect.tsx:23-51]()

---

## MCP & Skill Hub Pages

The Hub router provides endpoints to browse catalogs of third-party Model Context Protocol (MCP) servers and reusable agent skills, installing them into the user's library.
*   **useSkills**: Manages the user's library of installed skills, providing functionality to fetch, remove, and refetch skills [examples/web_ui/frontend/src/hooks/useSkills.ts:13-45]().

Sources: [examples/web_ui/frontend/src/hooks/useSkills.ts:13-45]()

---

## Credential & Model Configuration Management

Credential management pages utilize dynamic schema forms backed by API clients.
*   **ModelParametersPopover**: This component provides a UI for configuring model-specific parameters [examples/web_ui/frontend/src/components/popover/ModelParametersPopover.tsx:1-133](). It dynamically renders input fields based on the `ParameterSchema` provided by the model card.
    *   It resolves the effective scalar type and enum values for properties, handling `anyOf` and `null` variants [examples/web_ui/frontend/src/components/popover/ModelParametersPopover.tsx:109-122]().
    *   It extracts default values from the schema [examples/web_ui/frontend/src/components/popover/ModelParametersPopover.tsx:125-133]().

Sources: [examples/web_ui/frontend/src/components/popover/ModelParametersPopover.tsx:1-133]()

---

## Contextual Panels & PanelDock

Contextual sidebars provide session-specific tooling within the chat interface.

| Panel | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Team** | `TeamPanel` | Manage sub-agents and worker session focus. |
| **Skill** | `SkillPanel` | Browse, upload, and remove workspace skills. The `useSkills` hook manages the user's library of installed skills [examples/web_ui/frontend/src/hooks/useSkills.ts:13-45](). |
| **Permission** | `PermissionPanel` | Monitor active tool execution rules (Allow/Deny/Ask). |
| **Task** | `TaskPanel` | Visualize current execution plans or task states. |
| **MCP** | `McpPanel` | Manage MCP servers and exposed tools. |

Sources: [examples/web_ui/frontend/src/hooks/useSkills.ts:13-45]()

---

# Page: Frontend API Client

# Frontend API Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [examples/web_ui/frontend/src/api/index.ts](examples/web_ui/frontend/src/api/index.ts)
- [examples/web_ui/frontend/src/api/types.ts](examples/web_ui/frontend/src/api/types.ts)
- [examples/web_ui/frontend/src/components/chat/ChatContent.tsx](examples/web_ui/frontend/src/components/chat/ChatContent.tsx)
- [examples/web_ui/frontend/src/components/chat/TextInput.tsx](examples/web_ui/frontend/src/components/chat/TextInput.tsx)
- [examples/web_ui/frontend/src/i18n/locales/en.json](examples/web_ui/frontend/src/i18n/locales/en.json)
- [examples/web_ui/frontend/src/i18n/locales/zh.json](examples/web_ui/frontend/src/i18n/locales/zh.json)
- [examples/web_ui/frontend/src/pages/chat/ChatViewport.tsx](examples/web_ui/frontend/src/pages/chat/ChatViewport.tsx)
- [src/agentscope/app/_router/__init__.py](src/agentscope/app/_router/__init__.py)
- [src/agentscope/app/_router/_schema/__init__.py](src/agentscope/app/_router/_schema/__init__.py)
- [src/agentscope/app/middleware/_protocol/_agui.py](src/agentscope/app/middleware/_protocol/_agui.py)
- [src/agentscope/app/middleware/_protocol/_base.py](src/agentscope/app/middleware/_protocol/_base.py)
- [src/agentscope/middleware/_base.py](src/agentscope/middleware/_base.py)
- [tests/agui_protocol_test.py](tests/agui_protocol_test.py)
- [tests/middleware_test.py](tests/middleware_test.py)

</details>



The Frontend API Client provides the TypeScript communication layer bridging the React Web UI with the FastAPI-powered Agent Service. It implements type-safe CRUD operations, session management, workspace utilities, and handles the Server-Sent Events (SSE) stream transformation via the AGUI protocol middleware.

Sources: [examples/web_ui/frontend/src/api/index.ts:1-25]()

---

## Base Client Configuration & Data Flow

The core communication logic is centralized in the client configuration, which uses the standard Web `fetch` API to manage options, headers, timeouts, and error handling.

### Server Connection & Identity
*   **Base URL**: Retrieved dynamically via `getBaseUrl()`, reading the `server_url` storage key.
*   **User Identity**: Injected into every outbound HTTP header using `X-User-ID`, fetched via `getUserId()` from the `username` key.

### Error Handling & Timeouts
The client maps non-2xx responses to an `ApiError` instance. It extracts backend Pydantic validation details, triggers automatic toast notifications via `sonner` unless marked `silent`, and handles timeout abort signals with `TIMEOUT_STATUS` (408).

### Request Lifecycle Diagram
The following diagram bridges the Natural Language UI component space to the concrete FastAPI code entities:

**Diagram: API Request Lifecycle**
```mermaid
sequenceDiagram
    participant UI as "ModelParametersPopover [ModelParametersPopover.tsx]"
    participant API as "agentApi [agent.ts]"
    participant C as "clientFetch [client.ts]"
    participant R as "agent_router [src/agentscope/app/_router/_agent.py]"

    UI->>API: "create(CreateAgentRequest)"
    API->>C: "post('/agent/', body)"
    C->>C: "buildHeaders(userId)"
    C->>R: "POST /agent/ (JSON Body)"
    Note over R: "Pydantic Validation via CreateAgentRequest"
    R-->>C: "201 Created (CreateAgentResponse)"
    C->>C: "res.json()"
    C-->>API: "Promise<CreateAgentResponse>"
    API-->>UI: "result"
```
Sources: [examples/web_ui/frontend/src/api/index.ts:1-25]()

---

## API Modules & TypeScript Schemas

The frontend API layer is partitioned into modules mirroring the backend router registry [examples/web_ui/frontend/src/api/index.ts:1-25](). TypeScript types under `types.ts` mirror the Pydantic schemas defined in the backend service [src/agentscope/app/_router/_schema/__init__.py:1-242]().

| Module | Purpose | Key Functions & Schemas |
| :--- | :--- | :--- |
| `agentApi` | Agent management & schemas | `list()`, `getSchema()`, `create()`, `update()`, `AgentView`, `CreateAgentRequest` |
| `sessionApi` | Session lifecycle & messages | `list()`, `create()`, `delete()`, `stream()`, `SessionRecord`, `CreateSessionRequest` |
| `workspaceApi` | Sandboxed FS, MCP, and Skills | `directories()`, `mcp.add()`, `skill.upload()`, `DirectoryEntry` |
| `modelApi` | Model configurations & providers | `list()`, `listEmbedding()`, `listTTS()`, `ChatModelConfig`, `TTSModelConfig`, `ASRModelConfig`, `RealtimeModelConfig` |
| `knowledgeBaseApi` | RAG vector stores & documents | `list()`, `upload()`, `delete()`, `KnowledgeDocumentView` |
| `channelApi` | External chat platform bindings | `list()`, `create()`, `update()`, `ChannelResponse` |
| `asrApi` | Speech recognition | `listModels()`, `transcribe()`, `RealtimeASRStartRequest` |
| `voiceProfileApi` | Voice profile management | `list()`, `create()`, `clone()`, `VoiceProfileRecord` |
| `chatApi` | Chat queue management | `getQueue()`, `updateQueueItem()`, `reorderQueue()`, `ChatQueueItem` |

### Schema Mirroring
TypeScript interfaces mirror backend data structures:
*   **Record Base & Configs**: `RecordBase`, `ChatModelConfig`, `TTSModelConfig`, `ASRModelConfig`, and `RealtimeModelConfig` define base attributes and model parameters [examples/web_ui/frontend/src/api/types.ts:3-37]().
*   **Agent Data**: `AgentData` captures name, system prompt, and `ChatConfig` containing context, ReAct, and invite rules [examples/web_ui/frontend/src/api/types.ts:69-74]().
*   **Session Records**: `SessionRecord` holds state, configuration (`SessionConfig`), origins (`SessionOrigin`), and team identifiers [examples/web_ui/frontend/src/api/types.ts:187-200]().

Sources: [examples/web_ui/frontend/src/api/index.ts:1-25](), [examples/web_ui/frontend/src/api/types.ts:1-225](), [src/agentscope/app/_router/_schema/__init__.py:1-242]()

---

## AGUI Protocol Middleware & Stream Processing

The frontend consumes real-time agent output via Server-Sent Events (SSE). To reconcile backend event models with frontend rendering contracts, `AGUIProtocolMiddleware` translates internal `AgentEvent` objects into the AGUI protocol format [src/agentscope/app/middleware/_protocol/_agui.py:15-15]().

### Protocol Mapping Logic
The base middleware `ProtocolMiddlewareBase` intercepts `text/event-stream` responses, parses `data:` SSE frames, and invokes subclass conversion logic [src/agentscope/app/middleware/_protocol/_base.py:1-1]().

Key event translations implemented in `AGUIProtocolMiddleware`:
*   `ReplyStartEvent` $\rightarrow$ `AGUIRunStartedEvent` [tests/agui_protocol_test.py:75-79]()
*   `ReplyEndEvent` $\rightarrow$ `AGUIRunFinishedEvent` or `AGUIRunErrorEvent` [tests/agui_protocol_test.py:191-198]()
*   `ModelCallStartEvent` / `ModelCallEndEvent` $\rightarrow$ `AGUIStepStartedEvent` / `AGUIStepFinishedEvent` [tests/agui_protocol_test.py:220-225]()
*   `TextBlockDeltaEvent` $\rightarrow$ `AGUITextMessageContentEvent` [tests/agui_protocol_test.py:242-248]()
*   `ThinkingBlockDeltaEvent` $\rightarrow$ `AGUIReasoningMessageContentEvent` [tests/agui_protocol_test.py:264-270]()
*   `ToolCallStartEvent` $\rightarrow$ `AGUIToolCallStartEvent` [tests/agui_protocol_test.py:286-292]()

### Stream Transformation Architecture
The following diagram bridges the Python backend streaming event architecture to the TypeScript client consumption layer:

**Diagram: AGUI Protocol Transformation**
```mermaid
graph TD
    subgraph "BackendPython"
        CS["ChatService [_chat.py]"]
        AE["AgentEvent [src/agentscope/event]"]
        MW["AGUIProtocolMiddleware [src/agentscope/app/middleware/_protocol/_agui.py]"]
        SSE["StreamingResponse [text/event-stream]"]
    end

    subgraph "FrontendTypeScript"
        FC["client.stream [client.ts]"]
        UI["ChatViewport [ChatViewport.tsx]"]
    end

    CS -->|yields| AE
    AE -->|serialize| MW
    MW -->|transform| AGUI["AGUIJSON (e.g. RUN_STARTED, TEXT_MESSAGE_CONTENT)"]
    AGUI -->|wrap| SSE
    SSE -.->|HTTPConnection| FC
    FC --> UI
```
Sources: [src/agentscope/app/middleware/_protocol/_agui.py:15-15](), [tests/agui_protocol_test.py:1-198]()

---

## Internationalization (i18n) Locales

The frontend provides multi-language support through locale definition files stored under `examples/web_ui/frontend/src/i18n/locales/`.

### Structure and Interpolation
*   **Localization Dictionaries**: `en.json` [examples/web_ui/frontend/src/i18n/locales/en.json:1-199]() and `zh.json` [examples/web_ui/frontend/src/i18n/locales/zh.json:1-262]() map UI keys to localized strings for common components, modals, tools, and error categories.
*   **Dynamic Placeholders**: Templates support variable injection such as `{{count}}`, `{{entity}}`, and `{{name}}` (e.g., `"deleteTitle": "Delete {{entity}} \"{{name}}\"?"` [examples/web_ui/frontend/src/i18n/locales/en.json:45]()).
*   **Error Categorization**: Detailed frontend-side error descriptions map backend exception codes for authentication failures, rate limits, and setup errors (e.g., `messageBubble.error.authentication` [examples/web_ui/frontend/src/i18n/locales/en.json:161]()).

Sources: [examples/web_ui/frontend/src/i18n/locales/en.json:1-199](), [examples/web_ui/frontend/src/i18n/locales/zh.json:1-262]()

---

## Health Probing and Setup

The `healthApi` enables pre-flight validation of the Agent Service before persistence of connection settings.

### Health Probing Workflow
1.  **Endpoint Validation**: The backend route `get_health` evaluates `app.state` to confirm readiness of core subsystems like storage, message bus, and chat services [src/agentscope/app/_router/_schema/__init__.py:31-32]().
2.  **Service Unavailable Handling**: Returns a `503 Service Unavailable` response if any dependent service component is uninitialized.
3.  **Client-Side Setup**: The UI setup page invokes `healthApi.check` with provisional parameters, writing valid session settings to `localStorage` upon receiving a successful `HealthResponse`.

Sources: [src/agentscope/app/_router/_schema/__init__.py:31-32]()

---

# Page: Realtime Voice & Terminal Interfaces

# Realtime Voice & Terminal Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agentscope/realtime/__init__.py](src/agentscope/realtime/__init__.py)
- [src/agentscope/realtime/_base.py](src/agentscope/realtime/_base.py)
- [src/agentscope/realtime/_dashscope/_model.py](src/agentscope/realtime/_dashscope/_model.py)
- [src/agentscope/realtime/_gemini/_model.py](src/agentscope/realtime/_gemini/_model.py)
- [src/agentscope/realtime/_openai/_model.py](src/agentscope/realtime/_openai/_model.py)
- [src/agentscope/realtime/_xai/_model.py](src/agentscope/realtime/_xai/_model.py)
- [tests/realtime_reconnect_test.py](tests/realtime_reconnect_test.py)

</details>



## Purpose and Scope

This page provides a high-level overview of AgentScope v2's speech-to-speech realtime stack and text-based terminal interfaces. This subsystem spans bidirectional WebSocket-based audio models (`RealtimeModelBase`), full-duplex agent orchestration (`RealtimeAgent`), audio transports (`TransportBase`, `LocalAudioTransport`), and rich terminal UI components (TUI) paired with the SOP (Standard Operating Procedure) workflow engine.

As this is a parent page, it introduces each sub-topic at a high level. For deep technical details, implementation specifics, and configuration guides, refer to the child pages:
- For realtime model WebSocket implementations, session updates, VAD configurations, and YAML cards, see [Realtime Model Providers](#9.1).
- For wiring realtime models to toolkits, barge-in handling, and audio I/O execution, see [RealtimeAgent & Voice Sessions](#9.2).
- For Textual-based TUI layouts, message widgets, and SOP state machine workflows, see [Terminal UI (TUI) & SOP Engine](#9.3).

Sources: `src/agentscope/realtime/_base.py`, `src/agentscope/agent/_realtime/_agent.py`, `src/agentscope/tui/_launcher.py`

---

## Realtime Model Providers

Realtime model providers handle low-latency, bidirectional streaming of audio and control frames over WebSockets. The core abstraction is `RealtimeModelBase` [src/agentscope/realtime/_base.py:20-185](), which defines uniform lifecycle methods (`connect`, `close`, `events`), input handlers (`push_audio`, `push_text`, `push_tool_result`), and response controls.

AgentScope includes native adapters for major multimodal and voice-enabled providers:
- **OpenAI Realtime API**: Implemented via `OpenAIRealtimeModel` [src/agentscope/realtime/_openai/_model.py:20-63](), supporting 24 kHz PCM, explicit turn truncation, and server/semantic VAD configurations.
- **xAI Grok Voice**: Implemented via `XAIRealtimeModel` [src/agentscope/realtime/_xai/_model.py:18-56](), utilizing nested audio configurations and `response_id`-based event grouping.
- **DashScope Qwen-Omni/Audio**: Implemented via `DashScopeRealtimeModel` [src/agentscope/realtime/_dashscope/_model.py:31-78](), providing 16 kHz audio streaming and tool call integrations.
- **Gemini Live**: Managed via `GeminiRealtimeModel` [src/agentscope/realtime/_gemini/_model.py:27-68]() integrated through `GeminiCredential`.

Each adapter loads its parameters, sample rates, and capabilities from declarative Realtime Model YAML cards (`RealtimeModelCard`) [src/agentscope/realtime/_model_card.py]().

```mermaid
title "Natural-Language-to-Code Realtime Provider Topology"
graph TD
    UserVoice["UserSpokenVoice"] -->|PCM Audio Stream| Transport["LocalAudioTransport\n[src/agentscope/realtime/_transport/_local.py]()"]
    Transport -->|AudioFrames| Agent["RealtimeAgent\n[src/agentscope/agent/_realtime/_agent.py]()"]
    
    subgraph RealtimeModelBaseImplementations ["RealtimeModelBase Implementations [src/agentscope/realtime/_base.py:20-185]()"]
        Agent -->|push_audio()| ModelBase["RealtimeModelBase\n[src/agentscope/realtime/_base.py:20-185]()"]
        ModelBase -->|WebSocket WS| OpenAI["OpenAIRealtimeModel\n[src/agentscope/realtime/_openai/_model.py:20-63]()"]
        ModelBase -->|WebSocket WS| DashScope["DashScopeRealtimeModel\n[src/agentscope/realtime/_dashscope/_model.py:31-78]()"]
        ModelBase -->|WebSocket WS| XAI["XAIRealtimeModel\n[src/agentscope/realtime/_xai/_model.py:18-56]()"]
        ModelBase -->|WebSocket WS| Gemini["GeminiRealtimeModel\n[src/agentscope/realtime/_gemini/_model.py:27-68]()"]
    end
```
Sources: `src/agentscope/realtime/_base.py`, `src/agentscope/realtime/_openai/_model.py`, `src/agentscope/realtime/_xai/_model.py`, `src/agentscope/realtime/_dashscope/_model.py`, `src/agentscope/realtime/_gemini/_model.py`

For complete connection lifecycles, VAD parameter schemas, and custom YAML cards, see [Realtime Model Providers](#9.1).

---

## RealtimeAgent & Voice Sessions

The `RealtimeAgent` class bridges continuous audio input streams with realtime model sessions and agent state machines. Unlike traditional request-response agents, `RealtimeAgent` operates in a full-duplex manner via asynchronous event streams.

Key responsibilities of `RealtimeAgent` include:
- **Barge-in & Interruption Handling**: Detecting when a user speaks while the assistant is talking, using audio position tracking (`PlayoutPosition`) [src/agentscope/realtime/_playout.py]() and transcript prefix matching to truncate active outputs cleanly.
- **Tool Call Execution**: Intercepting model tool calls during voice turns, validating them against the agent's `Toolkit` and permission engine (`PermissionEngine`), and feeding results back via `push_tool_result`.
- **Audio Transports**: Interacting with hardware or browser audio streams via `TransportBase` and `LocalAudioTransport` [src/agentscope/realtime/_transport/_local.py]().

```mermaid
title "RealtimeAgent Full-Duplex Event Flow"
graph LR
    Mic["MicrophoneInput"] -->|AudioFrame| T["TransportBase\n[src/agentscope/realtime/_transport/_base.py]()"]
    T -->|incoming()| RA["RealtimeAgent\n[src/agentscope/agent/_realtime/_agent.py]()"]
    RA -->|push_audio()| RMB["RealtimeModelBase\n[src/agentscope/realtime/_base.py:20-185]()"]
    RMB -->|ModelEvents| RA
    RA -->|AudioDelta / TextDelta| T
    T -->|Playout / Speaker| User["UserEars"]
```
Sources: `src/agentscope/agent/_realtime/_agent.py`, `src/agentscope/realtime/_transport/_base.py`, `src/agentscope/realtime/_base.py`

For code examples using local microphones, tool-call callbacks, and event type hierarchies (`AudioDeltaEvent`, `TranscriptDeltaEvent`), see [RealtimeAgent & Voice Sessions](#9.2).

---

## Terminal UI (TUI) & SOP Engine

AgentScope provides an interactive Textual-based Terminal User Interface (TUI) for launching agent sessions, rendering structured chat histories, and prompting users via `ask_user` dialogs directly inside the terminal.

The core components of the TUI include:
- **Launcher & Chat View**: The `_AgentScopeTUI` and `_RealtimeTUI` classes extend `_ChatAppBase` [src/agentscope/tui/_launcher.py:44-154]() to manage message streams and asynchronous rendering. The `ChatUI` widget provides the main chat interface, while `MessagesUI` handles the display of individual messages and their blocks.
- **Message Widgets**: Individual message components like `MessageUI`, `TextBlockUI`, `ThinkingUI`, and `ToolGroupUI` [src/agentscope/tui/_messages.py]() are responsible for rendering different types of `Msg` content.
- **AskUser Prompts**: The `AskUserUI` widget [src/agentscope/tui/_ask_user.py:45-530]() provides a keyboard-first interface for `AskUser` tool calls, allowing users to select options or provide text input, and returning schema-valid structured metadata to the agent.

Combined with the **SOP (Standard Operating Procedure) Engine**, the terminal environment allows developers to execute rigid, state-machine-driven multi-agent workflows with human-in-the-loop checkpoints. The `SOPEngine` defines schemas (`SOP`, `SOPStep`) and state machines (`SOPRunState`, `SOPPhase`) to govern agent task transitions, validation steps, and error recovery in terminal environments.

```mermaid
title "Natural-Language-to-Code Terminal TUI & SOP Pipeline"
graph TD
    TerminalUser["TerminalUserInput"] -->|Keystrokes / Commands| Launcher["_AgentScopeTUI\n[src/agentscope/tui/_launcher.py]()"]
    Launcher -->|Renders View| ChatView["ChatUI\n[src/agentscope/tui/_chat.py]()"]
    ChatView -->|User Prompts| AskUser["AskUserUI\n[src/agentscope/tui/_ask_user.py:45-530]()"]
    ChatView -->|Drives Workflows| SOPEngine["SOPEngine\n[src/agentscope/sop/_engine.py]()"]
    SOPEngine -->|Manages State| SOPRunState["SOPRunState\n[src/agentscope/sop/_state.py]()"]
    SOPEngine -->|Executes Steps| SOPStep["SOPStep\n[src/agentscope/sop/_schema.py]()"]
```
Sources: `src/agentscope/tui/_launcher.py`, `src/agentscope/tui/_chat.py`, `src/agentscope/tui/_ask_user.py`, `src/agentscope/sop/_engine.py`, `src/agentscope/sop/_state.py`, `src/agentscope/sop/_schema.py`

For details on Textual layout composition, message widgets, and SOP schema definitions, see [Terminal UI (TUI) & SOP Engine](#9.3).

---

# Page: Realtime Model Providers

# Realtime Model Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/realtime/README.md](examples/realtime/README.md)
- [examples/realtime/local_mic.py](examples/realtime/local_mic.py)
- [src/agentscope/credential/_xai.py](src/agentscope/credential/_xai.py)
- [src/agentscope/realtime/__init__.py](src/agentscope/realtime/__init__.py)
- [src/agentscope/realtime/_base.py](src/agentscope/realtime/_base.py)
- [src/agentscope/realtime/_dashscope/_audio_model.py](src/agentscope/realtime/_dashscope/_audio_model.py)
- [src/agentscope/realtime/_dashscope/_model.py](src/agentscope/realtime/_dashscope/_model.py)
- [src/agentscope/realtime/_dashscope/_models/qwen3.8-omni-flash-realtime.yaml](src/agentscope/realtime/_dashscope/_models/qwen3.8-omni-flash-realtime.yaml)
- [src/agentscope/realtime/_gemini/_model.py](src/agentscope/realtime/_gemini/_model.py)
- [src/agentscope/realtime/_openai/_model.py](src/agentscope/realtime/_openai/_model.py)
- [src/agentscope/realtime/_xai/__init__.py](src/agentscope/realtime/_xai/__init__.py)
- [src/agentscope/realtime/_xai/_model.py](src/agentscope/realtime/_xai/_model.py)
- [src/agentscope/realtime/_xai/_models/grok-voice-latest.yaml](src/agentscope/realtime/_xai/_models/grok-voice-latest.yaml)
- [src/agentscope/realtime/_xai/_models/grok-voice-think-fast-2.0.yaml](src/agentscope/realtime/_xai/_models/grok-voice-think-fast-2.0.yaml)
- [tests/realtime_dashscope_test.py](tests/realtime_dashscope_test.py)
- [tests/realtime_gemini_test.py](tests/realtime_gemini_test.py)
- [tests/realtime_openai_test.py](tests/realtime_openai_test.py)
- [tests/realtime_reconnect_test.py](tests/realtime_reconnect_test.py)
- [tests/realtime_xai_test.py](tests/realtime_xai_test.py)

</details>



## Purpose and Scope
This page covers the technical architecture of the realtime voice and speech-to-speech model subsystem in AgentScope v2. It documents `RealtimeModelBase` [src/agentscope/realtime/_base.py:20](), concrete WebSocket-based provider adapters (`OpenAIRealtimeModel` [src/agentscope/realtime/_openai/_model.py:20](), `XAIRealtimeModel` [src/agentscope/realtime/_xai/_model.py:18](), `DashScopeRealtimeModel` [src/agentscope/realtime/_dashscope/_model.py:31](), `DashScopeAudioRealtimeModel` [src/agentscope/realtime/_dashscope/_audio_model.py:16](), and `GeminiRealtimeModel` [src/agentscope/realtime/_gemini/_model.py:27]()), connection lifecycles, session update protocol payloads, Voice Activity Detection (VAD) configurations, asynchronous audio streaming (`push_audio`), event parsing (`ModelEvent` subclasses), and provider model YAML cards.

Sources: `src/agentscope/realtime/_base.py:20-185`, `src/agentscope/realtime/_openai/_model.py:20-70`, `src/agentscope/realtime/_xai/_model.py:18-27`, `src/agentscope/realtime/_dashscope/_model.py:31-38`, `src/agentscope/realtime/_dashscope/_audio_model.py:16-22`, `src/agentscope/realtime/_gemini/_model.py:27-41`

---

## 1. Base Architecture & `RealtimeModelBase`

The foundational abstract class `RealtimeModelBase` defines the uniform asynchronous interface for full-duplex, speech-to-speech and multimodal realtime connections.

Title: "Realtime Model Subsystem Class Hierarchy"
```mermaid
graph TD
    RealtimeModelBase["RealtimeModelBase"]
    RealtimeModelBase -- "connect(instructions, tools, **kwargs)" --> ConnectMethod["RealtimeModelBase.connect"]
    RealtimeModelBase -- "close()" --> CloseMethod["RealtimeModelBase.close"]
    RealtimeModelBase -- "events() -> AsyncIterator[ModelEvent]" --> EventsMethod["RealtimeModelBase.events"]
    RealtimeModelBase -- "push_audio(pcm: bytes)" --> PushAudioMethod["RealtimeModelBase.push_audio"]
    RealtimeModelBase -- "push_text(text: str)" --> PushTextMethod["RealtimeModelBase.push_text"]
    RealtimeModelBase -- "push_tool_result(block: ToolResultBlock)" --> PushToolResultMethod["RealtimeModelBase.push_tool_result"]

    OpenAIRealtimeModel["OpenAIRealtimeModel"]
    XAIRealtimeModel["XAIRealtimeModel"]
    DashScopeRealtimeModel["DashScopeRealtimeModel"]
    DashScopeAudioRealtimeModel["DashScopeAudioRealtimeModel"]
    GeminiRealtimeModel["GeminiRealtimeModel"]

    RealtimeModelBase <|-- OpenAIRealtimeModel
    RealtimeModelBase <|-- XAIRealtimeModel
    RealtimeModelBase <|-- DashScopeRealtimeModel
    DashScopeRealtimeModel <|-- DashScopeAudioRealtimeModel
    RealtimeModelBase <|-- GeminiRealtimeModel

    subgraph "Code Entity Space: RealtimeModelBase"
        ConnectMethod
        CloseMethod
        EventsMethod
        PushAudioMethod
        PushTextMethod
        PushToolResultMethod
    end
```
Sources: `src/agentscope/realtime/_base.py:20-185`, `src/agentscope/realtime/_dashscope/_audio_model.py:16`

### Key Abstract and Concrete Methods
* `connect()`: Establishes the underlying WebSocket connection and transmits initial system prompts, tool declarations, and session parameters [src/agentscope/realtime/_base.py:150-169]() [src/agentscope/realtime/_openai/_model.py:102-137]().
* `close()`: Cancels background reader tasks and cleanly terminates the WebSocket connection [src/agentscope/realtime/_base.py:171-173]() [src/agentscope/realtime/_openai/_model.py:139-148]().
* `events()`: Async generator yielding normalized `ModelEvent` instances from an internal queue [src/agentscope/realtime/_base.py:175-180]() [src/agentscope/realtime/_openai/_model.py:149-156]().
* `push_audio()`: Encodes raw PCM16 mono audio into Base64 and pushes it via provider-specific buffer append frames [src/agentscope/realtime/_base.py:180-185]() [src/agentscope/realtime/_openai/_model.py:161-168]().

Sources: `src/agentscope/realtime/_base.py:150-185`, `src/agentscope/realtime/_xai/_model.py:94-136`, `src/agentscope/realtime/_openai/_model.py:102-168`

---

## 2. Provider WebSocket Implementations

AgentScope integrates multiple upstream real-time voice protocols, normalizing them into a single event stream and schema format.

### OpenAI Realtime Model (`OpenAIRealtimeModel`)
* **Protocol**: GA Realtime WebSocket API (`/v1/realtime`) [src/agentscope/realtime/_openai/_model.py:21-26]().
* **Sample Rates**: 24 kHz input and 24 kHz output PCM16 audio [tests/realtime_openai_test.py:35-37]() [tests/realtime_openai_test.py:121-122]().
* **Parameters**: Configured via `OpenAIRealtimeModel.Parameters` supporting voices (`alloy`, `ash`, `ballad`, `marin`, etc.), turn detection modes (`server_vad`, `semantic_vad`, `none`), and transcription models [src/agentscope/realtime/_openai/_model.py:28-62]().

Sources: `src/agentscope/realtime/_openai/_model.py:20-97`, `tests/realtime_openai_test.py:23-115`, `src/agentscope/credential/_openai.py`

### xAI Grok Voice Model (`XAIRealtimeModel`)
* **Protocol**: OpenAI-compatible WebSocket schema with nested `session.audio` blocks and `response.output_audio.delta` frames [src/agentscope/realtime/_xai/_model.py:18-27]().
* **Parameters**: Configured via `XAIRealtimeModel.Parameters` including voice names (e.g., `eve`), turn detection, VAD thresholds, and reasoning effort [src/agentscope/realtime/_xai/_model.py:29-54]().

Sources: `src/agentscope/realtime/_xai/_model.py:18-62`, `tests/realtime_xai_test.py:24-87`

### DashScope Qwen-Omni Realtime Model (`DashScopeRealtimeModel`)
* **Protocol**: DashScope Realtime API over WebSocket (`/api-ws/v1/realtime`) [src/agentscope/realtime/_dashscope/_model.py:19-38]().
* **Sample Rates**: 16 kHz input PCM16 audio (see model cards).
* **Parameters**: Configured via `DashScopeRealtimeModel.Parameters` including voice, turn detection (`server_vad`, `semantic_vad`, `none`), VAD thresholds, and input transcription [src/agentscope/realtime/_dashscope/_model.py:40-76]().
* **Limitations**: Does not support text input directly (`supports_text_input = False`); only audio and images are accepted by the API [src/agentscope/realtime/_dashscope/_model.py:78-80]().

Sources: `src/agentscope/realtime/_dashscope/_model.py:31-85`

### DashScope Qwen-Audio Realtime Model (`DashScopeAudioRealtimeModel`)
* **Protocol**: Same endpoint and framing as Qwen-Omni [src/agentscope/realtime/_dashscope/_audio_model.py:16-22]().
* **Text Input**: Supports text turns (`supports_text_input = True`) [src/agentscope/realtime/_dashscope/_audio_model.py:75]().
* **History Replay**: Supports replaying conversation history (`supports_history_replay = True`) [src/agentscope/realtime/_dashscope/_audio_model.py:76]().
* **Parameters**: Configured via `DashScopeAudioRealtimeModel.Parameters` including voice, turn detection (`server_vad`, `smart_turn`, `none`), VAD thresholds, voiceprint audio URLs, and max history turns [src/agentscope/realtime/_dashscope/_audio_model.py:24-73]().

Sources: `src/agentscope/realtime/_dashscope/_audio_model.py:16-76`, `src/agentscope/realtime/_dashscope/_audio_model.py:95-189`

### Gemini Live Realtime Model (`GeminiRealtimeModel`)
* **Protocol**: Gemini Live Multimodal WebSocket API (`GenerativeService.BidiGenerateContent`) [src/agentscope/realtime/_gemini/_model.py:20-41]().
* **Sample Rates**: 16 kHz input, 24 kHz output [tests/realtime_gemini_test.py:103-118]().
* **Parameters**: Configured via `GeminiRealtimeModel.Parameters` including voice, turn detection (`automatic`, `none`), start/end sensitivity, prefix padding, silence duration, and input transcription [src/agentscope/realtime/_gemini/_model.py:43-67]().

Sources: `src/agentscope/realtime/_gemini/_model.py:27-109`, `tests/realtime_gemini_test.py:1-120`

---

## 3. Connection Lifecycle & Data Flow

This diagram bridges natural language voice streaming concepts to concrete code entities in `RealtimeModelBase` and provider modules.

Title: "Natural Language to Code Entity Space: Realtime Connection Lifecycle & Event Streaming"
```mermaid
graph TD
    UserVoice["User Voice Input / Microphone"] -->|PCM Buffer Bytes| PushAudioMethod["RealtimeModelBase.push_audio"]
    PushAudioMethod -->|Base64 Encoded Frame| WebsocketsConnect["websockets.connect()"]
    WebsocketsConnect -->|Upstream Binary/JSON WS| UpstreamProvider["Upstream Provider Realtime WebSocket API"]

    UpstreamProvider -->|Incoming WS Message| ReaderTask["asyncio.create_task(_read())"]
    ReaderTask -->|Parse Payload & Dispatch| QueuePut["_queue.put(ModelEvent)"]
    QueuePut -->|Async Iterator| EventsMethod["RealtimeModelBase.events"]
    EventsMethod -->|Normalized ModelEvent| RealtimeAgent["RealtimeAgent Voice Loop"]

    subgraph "Code Entity Space"
        PushAudioMethod["RealtimeModelBase.push_audio"]
        ReaderTask["_read()"]
        QueuePut["_queue.put"]
        EventsMethod["RealtimeModelBase.events"]
    end
```

Sources: `src/agentscope/realtime/_xai/_model.py:94-136`, `src/agentscope/realtime/_openai/_model.py:102-151`, `src/agentscope/realtime/_base.py:150-180`

---

## 4. Session Configuration & VAD Tuning

When connecting, providers expect an initialization payload configuring modality, voices, and VAD parameters.

### OpenAI GA `session.update` Payload Structure
```json
{
  "type": "session.update",
  "session": {
    "type": "realtime",
    "instructions": "be nice",
    "output_modalities": ["audio"],
    "audio": {
      "input": {
        "format": { "type": "audio/pcm", "rate": 24000 },
        "turn_detection": {
          "type": "server_vad",
          "threshold": 0.5,
          "prefix_padding_ms": 300,
          "silence_duration_ms": 500
        },
        "transcription": { "model": "gpt-4o-mini-transcribe" }
      },
      "output": {
        "format": { "type": "audio/pcm", "rate": 24000 },
        "voice": "marin"
      }
    },
    "tools": [...]
  }
}
```

Sources: `tests/realtime_openai_test.py`

### VAD Configurations
* **Server VAD / Automatic**: Evaluates incoming audio stream energy/probability against a `vad_threshold` and triggers response generation after `vad_silence_duration_ms` of silence [src/agentscope/realtime/_openai/_model.py:43-50]() [src/agentscope/realtime/_gemini/_model.py:47-61]().
* **Semantic VAD / Smart Turn**: Leverages model-based endpointing controlled via `vad_eagerness` or specialized voiceprint rules [src/agentscope/realtime/_openai/_model.py:51-55]() [src/agentscope/realtime/_dashscope/_audio_model.py:28-39]().
* **None**: Disables automatic server-side turn detection, handing endpointing responsibility to the caller via explicit invocation [src/agentscope/realtime/_openai/_model.py:46]() [src/agentscope/realtime/_dashscope/_model.py:47]().

Sources: `src/agentscope/realtime/_openai/_model.py:28-62`, `src/agentscope/realtime/_dashscope/_audio_model.py:24-64`, `src/agentscope/realtime/_gemini/_model.py:43-67`

---

## 5. Audio Push, Tool Integration & Event Parsing

### Audio & Text Push
* `push_audio(pcm)`: Converts raw audio bytes into Base64 strings and emits `input_audio_buffer.append` frames [src/agentscope/realtime/_xai/_model.py:146-153]() [src/agentscope/realtime/_openai/_model.py:161-168]().
* `push_text(text)`: Creates a user conversation item with `input_text` content and requests a model response [src/agentscope/realtime/_xai/_model.py:155-168]() [src/agentscope/realtime/_openai/_model.py:170-183]().
* `push_tool_result(block)`: Formats execution output from a `ToolResultBlock` into a provider-specific `function_call_output` item [src/agentscope/realtime/_xai/_model.py:169-187]() [src/agentscope/realtime/_openai/_model.py:184-205]().

### Event Parsing Architecture
This diagram connects natural language event parsing concepts to concrete functions and queues.

Title: "Natural Language to Code Entity Space: Event Parsing and Normalization Pipeline"
```mermaid
graph TD
    RawWebSocket["Raw WebSocket JSON Message"] --> ParseJSON["json.loads() in _read() loop"]
    ParseJSON --> SwitchType{"Event Type Dispatch"}

    SwitchType -->|Audio Delta| AudioEvt["AudioDeltaEvent"]
    SwitchType -->|Transcript Delta| TextEvt["TranscriptDeltaEvent"]
    SwitchType -->|Speech Started| SpeechStart["SpeechStartedEvent"]
    SwitchType -->|Tool Call| ToolEvt["ToolCallEvent"]
    SwitchType -->|Error| ErrEvt["ModelErrorEvent"]

    AudioEvt --> QueuePush["_queue.put(ModelEvent)"]
    TextEvt --> QueuePush
    SpeechStart --> QueuePush
    ToolEvt --> QueuePush
    ErrEvt --> QueuePush

    QueuePush --> RealtimeConsumer["RealtimeAgent Event Consumer"]

    subgraph "Code Entity Space"
        ParseJSON["_read"]
        QueuePush["_queue.put"]
    end
```

Sources: `src/agentscope/realtime/_events.py`, `src/agentscope/realtime/_xai/_model.py:86-136`, `tests/realtime_xai_test.py`

---

## 6. Realtime Model YAML Cards

Realtime models are registered via YAML model cards specifying capabilities, input/output mime types, token limits, and sampling rates [src/agentscope/realtime/_base.py:101-125]().

### Example: `qwen3.8-omni-flash-realtime.yaml`
```yaml
type: realtime_model
name: qwen3.8-omni-flash-realtime
label: Qwen3.8-Omni-Flash Realtime
status: active
release_date: 2026-09-21

input_types:
  - audio/pcm
  - image/jpeg
output_types:
  - audio/pcm
  - text/plain

input_sample_rate: 16000
output_sample_rate: 24000

supports_tools: true

max_context_tokens: 196608
max_audio_turns: 100
max_audio_duration_s: 600
max_session_duration_s: 7200

parameter_overrides:
  voice:
    default: "Tina"
    enum: ["Tina", "Serena", "Ryan", "Katerina", "longanlingxin"]
```

Sources: `src/agentscope/realtime/_dashscope/_models/qwen3.8-omni-flash-realtime.yaml`, `src/agentscope/realtime/_model_card.py`

---

# Page: RealtimeAgent & Voice Sessions

# RealtimeAgent & Voice Sessions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/realtime/README.md](examples/realtime/README.md)
- [examples/realtime/local_mic.py](examples/realtime/local_mic.py)
- [src/agentscope/agent/_realtime/_agent.py](src/agentscope/agent/_realtime/_agent.py)
- [src/agentscope/middleware/_longterm_memory/_agentic_memory/_middleware.py](src/agentscope/middleware/_longterm_memory/_agentic_memory/_middleware.py)
- [src/agentscope/realtime/_dashscope/_audio_model.py](src/agentscope/realtime/_dashscope/_audio_model.py)
- [src/agentscope/realtime/_dashscope/_models/qwen3.8-omni-flash-realtime.yaml](src/agentscope/realtime/_dashscope/_models/qwen3.8-omni-flash-realtime.yaml)
- [tests/middleware_filesystem_memory_test.py](tests/middleware_filesystem_memory_test.py)
- [tests/realtime_agent_test.py](tests/realtime_agent_test.py)
- [tests/realtime_dashscope_test.py](tests/realtime_dashscope_test.py)
- [tests/webrtc_audio_transport_test.py](tests/webrtc_audio_transport_test.py)

</details>



## Purpose and Scope

This page covers the technical architecture and implementation details of `RealtimeAgent` and the speech-to-speech realtime subsystem in AgentScope v2. Unlike standard single-turn or ReAct request/reply agents, `RealtimeAgent` maintains a continuous, bidirectional WebSocket session with a realtime LLM provider (`RealtimeModelBase`) on one side and an audio transport (`TransportBase`) on the other.

Topics covered include session lifecycle separation, event stream transformation, barge-in and interruption handling, tool-call authorization via Human-in-the-Loop (HITL) during voice turns, and practical audio I/O structures.

Sources: `[src/agentscope/agent/_realtime/_agent.py:102-137]`, `[src/agentscope/agent/_realtime/_agent.py:182-186]`

---

## 1. RealtimeAgent Architecture & Session Lifecycle

`RealtimeAgent` decouples three distinct lifecycles:
1. **The Model Session**: Managed by `RealtimeModelBase`, opened via `connect()` and persisting independently across multiple interactions. If a session times out, it can be re-established on the next user turn without tearing down client connections.
2. **The Transport**: Owned externally (e.g., a browser WebSocket connection or local microphone via `TransportBase`), handling raw PCM audio frames (`AudioFrame`) and control frames (`ControlFrame`).
3. **The Reply Stream**: `reply_stream()` borrows both the agent's model session and the active transport for the duration of streaming interaction.

```mermaid
graph TD
    subgraph "Code Entity Space"
        RealtimeAgent["RealtimeAgent"] --> RealtimeModelBase["RealtimeModelBase"]
        RealtimeAgent --> Toolkit["Toolkit"]
        RealtimeAgent --> VADBase["VADBase"]
        TransportBase["TransportBase"] -->|"Provides AudioFrame"| RealtimeAgent
        RealtimeAgent -->|"Consumes reply_stream()"| TransportBase
    end
    subgraph "Natural Language Space"
        VoiceAssistant["Voice Assistant Instance"] --> BidirectionalLLM["Bidirectional LLM WebSocket"]
        VoiceAssistant --> ToolExecutions["Tool Executions & HITL"]
        VoiceAssistant --> VoiceActivity["Voice Activity Detector"]
        MicrophoneSpeaker["Hardware Microphone/Speaker"] --> VoiceAssistant
    end
    VoiceAssistant -.-> RealtimeAgent
    BidirectionalLLM -.-> RealtimeModelBase
    ToolExecutions -.-> Toolkit
    VoiceActivity -.-> VADBase
    MicrophoneSpeaker -.-> TransportBase
```
*Figure 1: Bridging voice session concepts to AgentScope code entities.*

Sources: `[src/agentscope/agent/_realtime/_agent.py:102-186]`, `[src/agentscope/agent/_realtime/_agent.py:68-100]`

---

## 2. Event Streams & Realtime Event Types

The agent bridges provider-specific WebSocket events (`agentscope.realtime._events`) into standardized `AgentEvent` objects (`agentscope.event`).

Each assistant turn is encapsulated in a `_Reply` tracker class that tracks audio duration, text accumulation, and temporal alignment markers for accurate transcript syncing during interruptions:

- `_Reply` manages `item_id`, `reply_id`, `text_block_id`, `audio_block_id`, `text_started`, and `audio_started` `[src/agentscope/agent/_realtime/_agent.py:68-82]`.
- Standardized events emitted include `ReplyStartEvent`, `ReplyEndEvent`, `TextBlockDeltaEvent`, `ToolCallStartEvent`, `ToolCallEndEvent`, and `ToolResultEndEvent` `[src/agentscope/agent/_realtime/_agent.py:23-45]`.

Sources: `[src/agentscope/agent/_realtime/_agent.py:68-100]`, `[src/agentscope/agent/_realtime/_agent.py:23-45]`

---

## 3. Barge-in & Interruption Handling

When a user speaks while the assistant is talking, a barge-in event occurs. `RealtimeAgent` coordinates VAD state transitions (`SpeechTransition`) with transport audio clearing and model turn cancellation.

```mermaid
graph TD
    subgraph "Code Entity Space"
        VADBase["VADBase"] -->|"SpeechTransition.STARTED / SpeechTransition.ENDED"| RealtimeAgent["RealtimeAgent"]
        RealtimeAgent -->|"cancel_response()"| RealtimeModelBase["RealtimeModelBase"]
        RealtimeAgent -->|"clear_audio()"| TransportBase["TransportBase"]
        RealtimeAgent -->|"truncate()"| RealtimeModelBase
    end
    subgraph "Natural Language Space"
        UserInterrupts["User Interrupts Assistant"] --> StopAudio["Stop Audio Playout"]
        StopAudio --> CancelGeneration["Cancel In-flight Model Generation"]
        CancelGeneration --> TruncateTranscript["Truncate Transcript to Match What User Heard"]
    end
    UserInterrupts -.-> VADBase
    StopAudio -.-> TransportBase
    CancelGeneration -.-> RealtimeModelBase
    TruncateTranscript -.-> RealtimeModelBase
```
*Figure 2: Interruption flow mapping natural language barge-ins to model/transport methods.*

Depending on the provider's capabilities, the agent either issues an explicit truncation call or relies on the server to handle state correction `[src/agentscope/agent/_realtime/_agent.py:102-186]`, `[tests/realtime_agent_test.py:115-180]`.

Sources: `[src/agentscope/agent/_realtime/_agent.py:102-186]`, `[tests/realtime_agent_test.py:115-180]`

---

## 4. Tool Calling & HITL in Voice Turns

When a `RealtimeModelBase` requests a tool call during a voice session, `RealtimeAgent` intercepts the invocation, validates permissions via `state.permission_context` and `PermissionEngine`, and emits `RequireUserConfirmEvent` if interactive confirmation is required.

- **`RequireUserConfirmEvent`**: Signals that pending tool calls require authorization before execution `[src/agentscope/agent/_realtime/_agent.py:33]`.
- **`UserConfirmResultEvent`**: Sent back to the agent containing `ConfirmResult` items granting or denying permissions `[src/agentscope/agent/_realtime/_agent.py:43]`.

Sources: `[src/agentscope/agent/_realtime/_agent.py:23-57]`, `[src/agentscope/agent/_realtime/_agent.py:33-43]`

---

## 5. Audio I/O & Transport Abstraction (`TransportBase`)

The `TransportBase` interface abstracts where audio is captured from and delivered to. Upstream audio flows via `AudioFrame` `[src/agentscope/agent/_realtime/_agent.py:14-19]`, and non-audio upstream commands are structured as `ControlFrame` objects `[src/agentscope/agent/_realtime/_agent.py:16-19]`.

The transport layer manages sample rates (`input_sample_rate`, `output_sample_rate`), asynchronous iteration over incoming transport frames (`incoming()`), and downstream playout control (`send_audio()`, `clear_audio()`, `playout()`) to support responsive voice interactions `[src/agentscope/agent/_realtime/_agent.py:14-19]`, as exemplified in local audio implementations (`[examples/realtime/local_mic.py:61-66]()`).

Sources: `[src/agentscope/agent/_realtime/_agent.py:14-19]`, `[tests/webrtc_audio_transport_test.py:29-33]`, `[examples/realtime/local_mic.py:61-66]()`

---

# Page: Terminal UI (TUI) & SOP Engine

# Terminal UI (TUI) & SOP Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/tui/README.md](examples/tui/README.md)
- [examples/tui/main.py](examples/tui/main.py)
- [src/agentscope/sop/__init__.py](src/agentscope/sop/__init__.py)
- [src/agentscope/sop/_engine.py](src/agentscope/sop/_engine.py)
- [src/agentscope/sop/_schema.py](src/agentscope/sop/_schema.py)
- [src/agentscope/sop/_state.py](src/agentscope/sop/_state.py)
- [src/agentscope/tui/__init__.py](src/agentscope/tui/__init__.py)
- [src/agentscope/tui/_ask_user.py](src/agentscope/tui/_ask_user.py)
- [src/agentscope/tui/_chat.py](src/agentscope/tui/_chat.py)
- [src/agentscope/tui/_launcher.py](src/agentscope/tui/_launcher.py)
- [src/agentscope/tui/_messages.py](src/agentscope/tui/_messages.py)
- [tests/sop_engine_test.py](tests/sop_engine_test.py)
- [tests/tui_test.py](tests/tui_test.py)

</details>



The purpose and scope of this page cover the Textual-based Terminal UI (TUI) subsystem (`agentscope.tui`) and the Standard Operating Procedure (SOP) engine (`agentscope.sop`). The TUI provides terminal-native chat interfaces, streaming message widgets, and keyboard-first Human-in-the-Loop (HITL) prompts [examples/tui/README.md:1-26](). The SOP engine provides a structured state machine to coordinate multi-step agent workflows with attempt budgets, context handovers, and resumable state [src/agentscope/sop/__init__.py:1-10]().

Sources: [examples/tui/README.md:1-26](), [src/agentscope/sop/__init__.py:1-10]()

---

## 1. Terminal UI (TUI) Architecture

The TUI is an optional subsystem (`pip install "agentscope[tui]"`) built on the Textual application framework [src/agentscope/tui/__init__.py:4-13](). It separates static history rendering (`MessagesUI`) from interactive controls, composing them inside launcher applications [examples/tui/README.md:33-145]().

### 1.1 Launcher and Session Management

The standalone launcher function `launch_tui` constructs an internal `_AgentScopeTUI` instance wrapping an `Agent` or `PipelineProtocol` target [src/agentscope/tui/_launcher.py:155-166](). Realtime voice sessions utilize `launch_realtime_ui` with a `RealtimeAgent` and `TransportBase` [src/agentscope/tui/_launcher.py:41-42](). Both applications inherit shared streaming and submission logic from `_ChatAppBase` [src/agentscope/tui/_launcher.py:44-49]().

Title: TUI Launcher Execution and Event Routing Architecture
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserInput["User Input / CLI"] --> LaunchTUI["launch_tui()"]
        VoiceInput["Voice Input"] --> LaunchRealtime["launch_realtime_ui()"]
    end

    subgraph "CodeEntitySpace"
        LaunchTUI --> AgentScopeTUI["_AgentScopeTUI"]
        LaunchRealtime --> RealtimeTUI["_RealtimeTUI"]
        AgentScopeTUI -- "inherits" --> ChatAppBase["_ChatAppBase"]
        RealtimeTUI -- "inherits" --> ChatAppBase
        
        ChatAppBase -- "composes" --> ChatUI["ChatUI"]
        ChatUI -- "emits" --> Submitted["ChatUI.Submitted"]
        ChatUI -- "emits" --> Confirmed["ChatUI.Confirmed"]
        ChatUI -- "emits" --> ExternalSub["ChatUI.ExternalExecutionSubmitted"]
        ChatUI -- "emits" --> InterruptReq["ChatUI.InterruptRequested"]

        TargetAgent["Agent / PipelineProtocol"]
        RealtimeAgent["RealtimeAgent"]
        Transport["TransportBase"]

        AgentScopeTUI -- "target" --> TargetAgent
        RealtimeTUI -- "target" --> RealtimeAgent
        RealtimeTUI -- "transport" --> Transport

        Submitted --> TargetAgent
        Confirmed --> TargetAgent
        ExternalSub --> TargetAgent
        InterruptReq --> TargetAgent

        TargetAgent -- "reply_stream" --> ChatAppBase
        RealtimeAgent -- "reply_stream" --> ChatAppBase
    end
```
*Diagram 1: TUI launcher execution and event routing architecture bridging natural language entry points to Textual widget and agent classes.*

Sources: [src/agentscope/tui/_launcher.py:34-221](), [src/agentscope/tui/__init__.py:4-20]()

### 1.2 Message Widgets & Streaming Data Flow

The widget hierarchy maps internal `Msg` and `ContentBlock` objects into Rich-compatible terminal renderables [src/agentscope/tui/_messages.py:28-37]().

- **`TextBlockUI`**: Extends Textual's `Markdown` widget and consumes streaming `TextBlock` deltas using `Markdown.get_stream()` without re-rendering historical DOM nodes [src/agentscope/tui/_messages.py:107-135]().
- **`ThinkingUI`**: Implements a collapsed-by-default `Collapsible` widget displaying model reasoning tokens with live elapsed time calculations [src/agentscope/tui/_messages.py:142-184]().
- **`AttachmentUI`**: Renders multimodal data blocks (images, audio, video) with Base64 or URL source size metrics [src/agentscope/tui/_messages.py:185-207]().

When `MessagesUI.update_message(message)` is called, message reconciliation occurs via message and block IDs to prevent full-history rebuilds [tests/tui_test.py:104-136](), [examples/tui/README.md:59-71]().

Sources: [src/agentscope/tui/_messages.py:28-207](), [tests/tui_test.py:104-199]()

### 1.3 Human-in-the-Loop & AskUser Forms

When execution pauses for HITL verification or external inputs, specialized form widgets mount:
- **`HitlUI`**: Renders tool confirmation prompts navigated via keyboard (`↑`/`↓` and `Enter`) [examples/tui/README.md:16-21]().
- **`AskUserUI`**: Implements a keyboard-first form for `AskUser` tool calls [src/agentscope/tui/_ask_user.py:2-46](). It validates inputs against `AskUserParams`, handles single-select and multi-select options, manages live preview blocks, and posts `ExternalExecutionResultEvent` payloads back to the event stream [src/agentscope/tui/_ask_user.py:144-227]().

Sources: [src/agentscope/tui/_ask_user.py:144-227](), [src/agentscope/tui/_chat.py:161-199]()

---

## 2. SOP (Standard Operating Procedure) Engine

The SOP engine coordinates multi-milestone workflows where each milestone is executed by an `AgentLike` entity and verified iteratively [src/agentscope/sop/_schema.py:28-48]().

### 2.1 SOP Schema & Step Definitions

A `SOP` definition encapsulates an ordered list of `SOPStep` objects [src/agentscope/sop/_schema.py:162-203]().

- **`SOPStepBase`**: Abstract base defining a milestone with a `subject`, `description`, `max_attempts`, and a `state_type` subclass [src/agentscope/sop/_schema.py:65-83]().
- **`SOPStep`**: Implements the executor-verifier pattern [src/agentscope/sop/_schema.py:193-203](). The `executor` (`AgentLike`) produces a submission, while the optional `verifier` (`AgentLike`) validates the result against criteria [src/agentscope/sop/_schema.py:28-48]().

Title: SOP Engine Execution State Machine
```mermaid
graph TD
    subgraph "WorkflowGoalSpace"
        GoalDef["SOP Definition"] --> StepA["SOPStep Step A"]
        GoalDef --> StepB["SOPStep Step B"]
    end

    subgraph "CodeEntitySpace"
        StepBase["SOPStepBase"]
        StepBase -- "inherits" --> StepA
        StepBase -- "inherits" --> StepB

        StepBase -- "defines" --> Subject["subject: str"]
        StepBase -- "defines" --> Description["description: str"]
        StepBase -- "defines" --> MaxAttempts["max_attempts: int"]
        StepBase -- "defines" --> StateType["state_type: Type[SOPStepRunState]"]

        StepA -- "has" --> Exec["executor: AgentLike"]
        StepA -- "has" --> Verif["verifier: AgentLike"]

        RunState["SOPRunState"]
        RunState -- "contains" --> StepRunState["SOPStepRunState"]
        StepRunState -- "tracks" --> Phase["phase: SOPPhase"]
        StepRunState -- "tracks" --> Given["given: list[Msg]"]
        StepRunState -- "tracks" --> Submission["submission: list[TextBlock | DataBlock]"]
        StepRunState -- "tracks" --> Verifications["verifications: list[VerificationResult]"]

        Engine["SOPEngine"]
        Engine -- "manages" --> RunState
        Engine -- "executes" --> GoalDef
        Engine -- "calls reply_stream" --> Exec
    end
```
*Diagram 2: SOP engine execution state machine bridging workflow definitions to code entities.*

Sources: [src/agentscope/sop/_schema.py:28-203](), [src/agentscope/sop/_engine.py:24-103]()

### 2.2 State Machine & Phases

Persistence state is managed by `SOPRunState` and `SOPStepRunState` [src/agentscope/sop/_state.py:68-127]().

Step and run progression are governed by `SOPPhase` [src/agentscope/sop/_state.py:23-44]():
- `PENDING`: Unstarted or sent back to retry after refusal [src/agentscope/sop/_state.py:30-31]().
- `RUNNING`: Actively in flight [src/agentscope/sop/_state.py:33-34]().
- `AWAITING`: Parked awaiting external input or HITL resumption [src/agentscope/sop/_state.py:36-37]().
- `COMPLETED`: Work successfully accepted [src/agentscope/sop/_state.py:39-40]().
- `FAILED`: Exhausted `max_attempts` without verification success [src/agentscope/sop/_state.py:42-43]().

`VerificationResult` records individual attempt verdicts, failure messages, and verifier identities [src/agentscope/sop/_state.py:46-66]().

Sources: [src/agentscope/sop/_state.py:23-127]()

### 2.3 Engine Execution Flow

`SOPEngine.reply_stream()` iterates through procedure steps sequentially, managing handover data and attempt budgets [src/agentscope/sop/_engine.py:76-154]().

1. **Handover**: Between steps, `SOPEngine._handover()` packages previous outputs into formatted `UserMsg` blocks (`<handover from="...">`) so subsequent steps receive distilled conclusions rather than raw conversation history [src/agentscope/sop/_engine.py:155-174]().
2. **Attempt Budgeting**: If a step fails verification, its submission is cleared, and it retries with the verifier's feedback until `max_attempts` is reached [src/agentscope/sop/_schema.py:127-164](), [src/agentscope/sop/_engine.py:151-153]().
3. **Parking & Resumption**: When a step yields confirmation or external execution requests, the generator stream halts (`AWAITING`), releasing coroutine resources until external results (`UserConfirmResultEvent`, `ExternalExecutionResultEvent`) resume execution [src/agentscope/sop/_engine.py:100-148]().

Sources: [src/agentscope/sop/_engine.py:76-174](), [src/agentscope/sop/_schema.py:1-203](), [tests/sop_engine_test.py:136-160]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/publish-pypi.yml](.github/workflows/publish-pypi.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/unittest.yml](.github/workflows/unittest.yml)
- [src/agentscope/app/workspace_manager/__init__.py](src/agentscope/app/workspace_manager/__init__.py)
- [src/agentscope/workspace/__init__.py](src/agentscope/workspace/__init__.py)
- [tests/workspace_manager_applecontainer_test.py](tests/workspace_manager_applecontainer_test.py)

</details>



AgentScope employs a multi-tiered testing strategy to ensure the reliability of its SDK, model adapters, and execution environments. The infrastructure spans from local unit tests with mocked models to integration tests running in sandboxed containers and automated CI/CD pipelines.

### Testing Architecture Overview

The testing suite is designed to validate both the logic of the SDK and the connectivity of the model layer. It utilizes `pytest` for unit testing and specialized scripts for verifying LLM provider integrations.

#### Test Execution Flow
The following diagram illustrates how tests interact with different layers of the AgentScope ecosystem, mapping test execution mechanisms to codebase components.

**AgentScope Testing Data Flow**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["pytestRunner"] --> B["UnitTests"]
        B --> C["MockModel"]
        C -.-> D["AgentLogic"]
    end

    subgraph "Sandboxed_Environments"
        E["IntegrationTests"] --> F["AppleContainerBackend"]
        F --> G["containerCLI"]
    end

    subgraph "External_Providers"
        H["run_tests.py"] --> I["ProviderScripts"]
        I --> J["RemoteLLMAPIs"]
    end

    subgraph "CI_CD_Automation"
        K["unittest.yml"] --> A
        L["pre-commit.yml"] --> M["pre_commit_run"]
    end

    style C stroke-dasharray: 5 5
```
Sources: [.github/workflows/unittest.yml:30-34](), [src/agentscope/workspace/__init__.py:13-13]()

---

### Unit & Integration Tests

The core of workspace and component testing resides in the `tests/` directory. It covers every major component, including agents, middleware, formatters, and storage backends. To avoid high API costs and latency during development, AgentScope provides comprehensive mocking utilities.

Mocking utilities allow developers to simulate complex LLM behaviors, including streaming responses, structured JSON outputs, and API exceptions, without making actual network calls. Specialized tests for sandboxed environments verify that shell commands and file I/O operate correctly within isolated containers via backends like `DockerBackend`, `K8sBackend`, or `BubblewrapBackend` [src/agentscope/workspace/__init__.py:8-14]().

For a detailed breakdown of test categories across agent, middleware, model, formatter, workspace, storage, service, permission, RAG, and tool tests, mocking patterns, and running specific test groups, see **[Unit & Integration Tests](#10.1)**.

Sources: [.github/workflows/unittest.yml:29-37](), [src/agentscope/workspace/__init__.py:1-35]()

---

### Model Example Scripts

Located in `scripts/model_examples/`, these scripts serve a dual purpose: they act as executable documentation for users and as a functional test suite for LLM provider adapters.

The unified runner `run_tests.py` provides a single entry point to detect available API keys and run provider-specific tests, while individual scripts exercise specific features like reasoning blocks, tool calling, and structured output across different providers.

For details on setting up environment variables, provider availability detection, unified runner usage, and issue triage utilities, see **[Model Example Scripts](#10.2)**.

Sources: [.github/workflows/unittest.yml:1-38]()

---

### Docker & Sandboxed Workspace Tests

AgentScope includes robust testing for its sandboxed execution layers. These tests ensure that tools (like Bash or File I/O) behave consistently across different backends.

Workspace managers and concrete backends such as `BubblewrapWorkspace` and `AppleContainerBackend` manage the lifecycle of isolated environments [src/agentscope/workspace/__init__.py:8-14](). Tests verify isolation policies, TTL-based eviction, and cache behavior, ensuring secure and reliable execution across container runtimes [tests/workspace_manager_applecontainer_test.py:38-195]().

Sources: [src/agentscope/app/workspace_manager/__init__.py:1-30](), [tests/workspace_manager_applecontainer_test.py:38-195](), [src/agentscope/workspace/__init__.py:1-35]()

---

### CI/CD Pipeline

The project uses GitHub Actions to automate testing across multiple operating systems and Python versions, ensuring code quality, style enforcement, and release stability.

| Component | Description |
| :--- | :--- |
| **Unit Testing** | `unittest.yml` runs on `ubuntu-latest`, `windows-latest`, and `macos-26` using `uv` [.github/workflows/unittest.yml:8-20]() |
| **Linux Isolation** | Automatically installs `bubblewrap` on Linux runners to test sandboxed workspaces [.github/workflows/unittest.yml:21-25]() |
| **Coverage** | Generates detailed coverage reports using `coverage run -m pytest` [.github/workflows/unittest.yml:30-37]() |
| **Pre-commit Hooks** | The `pre-commit.yml` workflow ensures code quality by running pre-commit checks on push and pull requests [.github/workflows/pre-commit.yml:1-29]() |
| **PyPI Publish** | The `publish-pypi.yml` workflow automates building and publishing the package to PyPI upon release events or manual dispatch [.github/workflows/publish-pypi.yml:1-45]() |
| **Stale Issues/PRs** | The `stale.yml` workflow automatically marks and closes inactive issues and pull requests to maintain repository hygiene [.github/workflows/stale.yml:1-35]() |

**CI/CD Entity Mapping**
```mermaid
graph LR
    subgraph "GitHubActionsWorkflow"
        A["unittest.yml"] --> B["Install_uv"]
        B --> C["Install_bubblewrap"]
        C --> D["pytest_tests"]
        D --> E["coverage_report"]
        F["pre-commit.yml"] --> G["pre_commit_run"]
        H["publish-pypi.yml"] --> I["build_package"]
        I --> J["publish_package"]
        K["stale.yml"] --> L["mark_stale_issues_prs"]
    end
    
    subgraph "CodeEntitySpace"
        D -- "targets" --> M["tests_directory"]
        C -- "dependency" --> N["BubblewrapWorkspace"]
        B -- "runner" --> O["pyproject.toml"]
        G -- "tool" --> P["pre-commit_config"]
        I -- "tool" --> Q["python_build"]
        J -- "destination" --> R["PyPI_registry"]
        L -- "tool" --> S["actions/stale@v10"]
    end
```
Sources: [.github/workflows/unittest.yml:1-38](), [src/agentscope/workspace/__init__.py:14-14](), [.github/workflows/pre-commit.yml:1-29](), [.github/workflows/publish-pypi.yml:1-45](), [.github/workflows/stale.yml:1-35]()

---

# Page: Unit & Integration Tests

# Unit & Integration Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agentscope/embedding/_embedding_response.py](src/agentscope/embedding/_embedding_response.py)
- [src/agentscope/mcp/_mcp_client.py](src/agentscope/mcp/_mcp_client.py)
- [src/agentscope/state/_task.py](src/agentscope/state/_task.py)
- [src/agentscope/tool/_adapters.py](src/agentscope/tool/_adapters.py)
- [src/agentscope/tool/_response.py](src/agentscope/tool/_response.py)
- [src/agentscope/tool/_utils.py](src/agentscope/tool/_utils.py)
- [src/agentscope/tts/_tts_base.py](src/agentscope/tts/_tts_base.py)
- [src/agentscope/tts/_tts_response.py](src/agentscope/tts/_tts_response.py)
- [src/agentscope/workspace/_opensandbox/_opensandbox_backend.py](src/agentscope/workspace/_opensandbox/_opensandbox_backend.py)
- [tests/backend_daytona_test.py](tests/backend_daytona_test.py)
- [tests/backend_docker_test.py](tests/backend_docker_test.py)
- [tests/backend_e2b_test.py](tests/backend_e2b_test.py)
- [tests/backend_opensandbox_test.py](tests/backend_opensandbox_test.py)
- [tests/id_factory_test.py](tests/id_factory_test.py)
- [tests/mcp_client_reconnect_test.py](tests/mcp_client_reconnect_test.py)
- [tests/mcp_runtime_headers_test.py](tests/mcp_runtime_headers_test.py)
- [tests/mcp_sse_client_test.py](tests/mcp_sse_client_test.py)
- [tests/mcp_streamable_http_client_test.py](tests/mcp_streamable_http_client_test.py)
- [tests/mcp_tool_result_test.py](tests/mcp_tool_result_test.py)
- [tests/sandbox_checkout_wheel_test.py](tests/sandbox_checkout_wheel_test.py)
- [tests/sandbox_test_support/__init__.py](tests/sandbox_test_support/__init__.py)
- [tests/sandbox_test_support/_verify_wheel.py](tests/sandbox_test_support/_verify_wheel.py)
- [tests/test_e2e_docker_mcp.py](tests/test_e2e_docker_mcp.py)
- [tests/test_e2e_e2b_mcp.py](tests/test_e2e_e2b_mcp.py)
- [tests/tool_lazy_annotations_test.py](tests/tool_lazy_annotations_test.py)
- [tests/toolkit_test.py](tests/toolkit_test.py)
- [tests/workspace_e2b_test.py](tests/workspace_e2b_test.py)
- [tests/workspace_opensandbox_test.py](tests/workspace_opensandbox_test.py)

</details>



## Purpose and Scope

The AgentScope test suite verifies the reliability of its asynchronous architecture, covering core SDK message formatting, sandboxed workspace executions, permission enforcement, agent reasoning loops, middleware pipelines, tool schemas, MCP connections, and service-layer integrations `[tests/agent_basic_test.py:4-103]()`, `[tests/event_to_message_test.py:2-24]`, `[tests/hitl_user_confirmation_test.py:3-27]()`. The test suite uses Python's standard `unittest` and `IsolatedAsyncioTestCase` frameworks to handle asynchronous operations and model interactions `[tests/agent_basic_test.py:4-103]()`, `[tests/toolkit_test.py:8-146]()`.

Sources: `[tests/agent_basic_test.py:4-103]()`, `[tests/event_to_message_test.py:2-24]`, `[tests/hitl_user_confirmation_test.py:3-27]()`, `[tests/toolkit_test.py:8-146]()`.

## Test Suite Organization

The testing infrastructure is organized into functional test groups mapping across agent, middleware, model, formatter, workspace, storage, service, permission, RAG, and tool subsystems.

| Test Group | Focus Area | Key Files |
|:---|:---|:---|
| **Agent & Basic** | Reasoning loops, default config isolation, ratio validation, and event emission. | `tests/agent_basic_test.py` `[tests/agent_basic_test.py:103-203]()` |
| **Agent Context Compression** | Context compression logic, image handling, and offloading. | `tests/compress_context_test.py` `[tests/compress_context_test.py:1-110]()` |
| **Middleware Pipeline** | Middleware `on_reply` pre/post/yield execution hooks, event swallowing, and inbox routing. | `tests/middleware_test.py` `[tests/middleware_test.py:31-123]()`, `tests/service_inbox_middleware_test.py` `[tests/service_inbox_middleware_test.py:3-19]()` |
| **Agent Structured Output** | Agent-level structured output generation and validation. | `tests/agent_structured_output_test.py` |
| **Agent Interruption & Service** | Task cancellation, `UserInterruptEvent`, and `CancelDispatcher` service wiring. | `tests/agent_interrupt_test.py` `[tests/agent_interrupt_test.py:1-13]`, `tests/service_agent_interrupt_test.py` |
| **Model Adapters** | Provider-specific API handling, streaming, thinking modes, and tool call parsing. | `tests/model_openai_response_test.py`, `tests/model_anthropic_test.py`, `tests/model_gemini_test.py` |
| **Formatters** | Translation of `Msg` objects to provider-specific payloads across OpenAI, Gemini, Anthropic, Ollama, and DeepSeek. | `tests/formatter_openai_response_test.py`, `tests/formatter_anthropic_test.py`, `tests/formatter_gemini_test.py` |
| **Toolkit & Tools** | Tool schema generation, argument repair, concurrent execution, and MCP adapters. | `tests/toolkit_test.py` `[tests/toolkit_test.py:146-233]()`, `tests/tool_argument_repair_test.py`, `tests/tool_lazy_annotations_test.py` `[tests/tool_lazy_annotations_test.py:95-194]()` |
| **MCP Integration** | Stateful and stateless MCP client connections, SSE/HTTP transport, runtime headers, and reconnections. | `tests/mcp_sse_client_test.py` `[tests/mcp_sse_client_test.py:70-215]()`, `tests/mcp_runtime_headers_test.py` `[tests/mcp_runtime_headers_test.py:23-118]()`, `tests/mcp_client_reconnect_test.py` `[tests/mcp_client_reconnect_test.py:118-190]()` |
| **Workspaces & File Cache** | Local filesystem layout, context offloading, and `ToolContext` file read/write caches. | `tests/workspace_local_test.py`, `tests/builtin_file_cache_test.py` `[tests/builtin_file_cache_test.py:14-197]()`, `src/agentscope/state/_state.py` `[src/agentscope/state/_state.py:32-154]()` |
| **Sandboxed Workspaces** | Docker, Bubblewrap, Apple Container, E2B, Daytona, K8s, OpenSandbox. | `tests/workspace_docker_test.py`, `tests/backend_opensandbox_test.py` `[tests/backend_opensandbox_test.py:41-65]()`, `tests/workspace_e2b_test.py` `[tests/workspace_e2b_test.py:25-78]()` |
| **HITL & Permission** | Human-In-The-Loop confirmation, external execution flows, and permission rules. | `tests/hitl_user_confirmation_test.py` `[tests/hitl_user_confirmation_test.py:148-150]()`, `tests/hitl_external_execution_test.py`, `tests/hitl_mixed_test.py` |

Sources: `[tests/agent_basic_test.py:103-203]()`, `[tests/compress_context_test.py:1-110]()`, `[tests/middleware_test.py:31-123]()`, `[tests/service_inbox_middleware_test.py:3-19]()`, `[tests/agent_interrupt_test.py:1-13]()`, `[tests/builtin_file_cache_test.py:14-197]()`, `[src/agentscope/state/_state.py:32-154]()`, `[tests/toolkit_test.py:146-233]()`, `[tests/tool_lazy_annotations_test.py:95-194]()`, `[tests/mcp_sse_client_test.py:70-215]()`, `[tests/mcp_runtime_headers_test.py:23-118]()`, `[tests/mcp_client_reconnect_test.py:118-190]()`, `[tests/workspace_e2b_test.py:25-78]()`, `[tests/backend_opensandbox_test.py:41-65]()`, `[tests/hitl_user_confirmation_test.py:148-150]()`.

## Mocking Patterns & Test Utilities

AgentScope uses specialized mocks and test utilities to prevent external network dependencies and ensure deterministic execution across components.

### Model Mocking & Special Mocks
- **MockModel**: A shared mock model utility (`tests/utils.py`) returning predefined responses or streaming chunks for basic agent verification `[tests/agent_basic_test.py:112]()`.
- **RecordingStructuredMockModel**: A specialized mock model used in context compression tests to record structured output calls and simulate failures or token overflows `[tests/compress_context_test.py:111-164]()`.
- **InterruptibleModel**: A `ChatModelBase` implementation used in service integration tests that blocks on its first call to test task cancellation and interruption propagation `[tests/service_agent_interrupt_test.py:54-75]()`.
- **Client Injection**: Provider-specific model tests inject `AsyncMock` instances into client attributes to intercept API calls `[tests/model_gemini_test.py:130-136]()`, `[tests/model_anthropic_test.py:120-125]()`.

### Test Utilities & Fixtures
- **AnyString**: A test assertion helper matching any string value, used for validating dynamically generated entity IDs and timestamps `[tests/agent_basic_test.py:126]()` (`agentscope._utils._common._generate_id` `[src/agentscope/message/_base.py:8]()`).
- **_FakeBus**: An in-memory message bus implementation in inbox middleware tests that supports queue push and drain primitives while raising `NotImplementedError` for unused storage modes `[tests/service_inbox_middleware_test.py:38-184]()`.
- **_make_agent**: A helper that constructs a lightweight `SimpleNamespace` mock mimicking an agent's state for middleware testing `[tests/service_inbox_middleware_test.py:186-214]()`.
- **ID and Timestamp Factories**: `set_id_factory` and `set_timestamp_factory` allow overriding default ID and timestamp generation logic to guarantee determinism in assertions `[tests/id_factory_test.py:46-109]()`.

Sources: `[tests/agent_basic_test.py:112]()`, `[tests/compress_context_test.py:111-164]()`, `[tests/service_agent_interrupt_test.py:54-75]()`, `[tests/agent_basic_test.py:126]()`, `[src/agentscope/message/_base.py:8]()`, `[tests/service_inbox_middleware_test.py:38-214]`, `[tests/id_factory_test.py:46-109]()`.

## Streaming & Event-to-Message Integration Tests

The test suite validates event stream projection through `EventToMessageTest`, which drives a single `Msg` object through streaming sequences and asserts state correctness after every event `[tests/event_to_message_test.py:2-24]()`.

### Event-to-Message Coverage
- **Content Blocks**: Validates incremental assembly of `TextBlock`, `ThinkingBlock`, and `DataBlock` (base-64 and URL sources) via start, delta, and end events `[tests/event_to_message_test.py:7-12]()`.
- **Tool Calls and Results**: Tracks tool invocation states (`TOOL_CALL_START`, `TOOL_CALL_DELTA`, `TOOL_CALL_END`) and maps `RequireUserConfirmEvent`, `UserConfirmResultEvent`, and `RequireExternalExecutionEvent` into appropriate `ToolCallBlock` and `ToolResultBlock` states `[tests/event_to_message_test.py:13-19]()`.
- **Token Usage and Lifecycle**: Accumulates token usage across multiple `ModelCallEndEvent` instances and stamps `finished_at` upon receiving `ReplyEndEvent` `[tests/event_to_message_test.py:20-21]()`.

Title: "Event-to-Message Accumulation Flow"
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        N1[""Incoming Event Stream""]
        N2[""Content Block Streaming""]
        N3[""HITL State Transition""]
        N4[""Reply Finalization""]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        C1[Msg.append_event]
        C2[TextBlockStartEvent]
        C3[TextBlockDeltaEvent]
        C4[RequireUserConfirmEvent]
        C5[UserConfirmResultEvent]
        C6[ModelCallEndEvent]
        C7[ReplyEndEvent]
    end

    N1 -- "processed by" --> C1
    N2 -- "emits" --> C2
    C2 -- "followed by" --> C3
    N3 -- "triggers" --> C4
    C4 -- "resolved by" --> C5
    N4 -- "accumulates" --> C6
    N4 -- "stamps timestamp" --> C7
```
Sources: `[tests/event_to_message_test.py:2-24]()`, `[src/agentscope/message/_base.py:70-130]()`.

## Tool System & MCP Protocol Tests

The test suite thoroughly validates tool wrappers, JSON schema extraction under complex constraints (including PEP 563 lazy string annotations), chunk response streaming/merging, and Model Context Protocol (MCP) integrations `[tests/toolkit_test.py:146-233]()`, `[tests/tool_lazy_annotations_test.py:95-194]()`, `[tests/mcp_sse_client_test.py:70-215]()`.

### Key Tool and MCP Test Components
- **Toolkit & FunctionTool Execution**: `ToolkitTest` tests tool registration, schema generation, and invocation of both single-chunk tools (`Tool1`) and stream-generating tools (`Tool2`) `[tests/toolkit_test.py:152-233]()`.
- **Lazy Annotations & $defs**: `LazyAnnotationsTest` verifies that `_extract_input_schema` correctly resolves stringized annotations under `from __future__ import annotations` and preserves Pydantic sub-model `$defs` `[tests/tool_lazy_annotations_test.py:95-194]()`.
- **MCP Client Connectivity**: `SseMCPClientTest` and `StreamableHttpMCPClientTest` test both stateful and stateless `MCPClient` instances against local test servers running over Server-Sent Events (SSE) and streamable HTTP transports `[tests/mcp_sse_client_test.py:70-215]()`, `[tests/mcp_streamable_http_client_test.py:67-146]()`.
- **Runtime Headers & Reconnections**: `MCPRuntimeHeadersTest` ensures runtime header overrides and clear operations apply correctly to HTTP requests, while `MCPClientReconnectTest` validates one-shot transport lifecycle and task-bound context exit rules `[tests/mcp_runtime_headers_test.py:59-118]()`, `[tests/mcp_client_reconnect_test.py:118-190]()`.

Title: "Tool and MCP Integration Verification"
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        N1[""Tool Schema Extraction""]
        N2[""MCP Client Lifecycle""]
        N3[""Chunk Stream Merging""]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        C1[FunctionTool]
        C2[Toolkit]
        C3[MCPClient]
        C4[ToolResponse]
        C5[_extract_input_schema]
    end

    N1 -- "processed by" --> C5
    C5 -- "wraps into" --> C1
    N2 -- "managed by" --> C3
    N3 -- "accumulates via" --> C4
    C1 -- "registered in" --> C2
    C3 -- "supplies tools to" --> C2
```
Sources: `[tests/toolkit_test.py:146-233]()`, `[tests/tool_lazy_annotations_test.py:95-194]()`, `[tests/mcp_sse_client_test.py:70-215]()`, `[tests/mcp_streamable_http_client_test.py:67-146]()`, `[tests/mcp_runtime_headers_test.py:59-118]()`, `[tests/mcp_client_reconnect_test.py:118-190]()`.

## Sandboxed Workspaces & Cloud Provider Tests

Cloud-backed and containerized workspace tests verify backend primitives against live environments or skip execution cleanly when credentials or daemons are absent.

### Sandboxed Workspace Test Architecture
- **OpenSandbox Backend**: `TestOpenSandboxBackend` executes live shell commands (`exec_shell`), file reads/writes, and directory listings against an active OpenSandbox instance when `OPENSANDBOX_DOMAIN` is provided `[tests/backend_opensandbox_test.py:41-65]()`.
- **Docker Workspace Offload**: `TestDockerWorkspaceOffload` verifies pure text and multimodal context offloading to container-side paths (`/workspace/sessions/...`) while mirroring file writes to host-side temporary directories `[tests/workspace_docker_test.py:146-206]()`.
- **E2B Lifecycle Integration**: `TestE2BWorkspaceLifecycle` initializes cloud sandboxes using `E2BWorkspace`, enumerates MCP clients via `list_mcps`, and verifies tool exposure `[tests/workspace_e2b_test.py:25-78]()`.

Title: "Sandboxed Workspace & Backend Verification"
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        N1[""Cloud Sandbox Lifecycle""]
        N2[""Container File Offload""]
        N3[""Shell & File Execution""]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        C1[E2BWorkspace]
        C2[DockerWorkspace]
        C3[OpenSandboxWorkspace]
        C4[OpenSandboxBackend]
        C5[exec_shell]
        C6[offload_context]
    end

    N1 -- "managed by" --> C1
    N2 -- "handled by" --> C2
    N3 -- "executed via" --> C3
    C3 -- "delegates to" --> C4
    C4 -- "runs" --> C5
    C2 -- "invokes" --> C6
```
Sources: `[tests/backend_opensandbox_test.py:41-65]()`, `[tests/workspace_docker_test.py:146-206]`, `[tests/workspace_e2b_test.py:25-78]()`.

## Middleware, HITL & Permission Testing

Middleware and HITL tests validate that interception hooks, confirmation workflows, and task cancellations operate correctly within the agent lifecycle.

### Middleware Execution Pipeline & Inbox Routing
- **Pre, Post, and Yield Hooks**: `TestMiddleware` verifies that `MiddlewareBase.on_reply` intercepts execution before reasoning loops, wraps the `next_handler()` generator stream, and executes post-processing steps `[tests/middleware_test.py:40-123]()`.
- **Inbox Middleware Branches**: `InboxMiddleware` tests verify four execution paths: empty inbox (no-op), hint extension into an existing assistant message, appending a fresh assistant message when the last message belongs to a different sender, and handling empty contexts `[tests/service_inbox_middleware_test.py:3-19]()`.

### Confirmation, Interruption, and Service Wiring
- **User Confirmation**: `AgentUserConfirmationTest` asserts that when `check_permissions` returns `PermissionBehavior.ASK`, the agent yields a `RequireUserConfirmEvent` and parks execution until a `UserConfirmResultEvent` is received `[tests/hitl_user_confirmation_test.py:46-64]()`, `[src/agentscope/event/_event.py:59-62]()`.
- **External Execution**: `AgentExternalExecutionTest` verifies that tools marked `is_external_tool=True` yield `RequireExternalExecutionEvent` and resume upon receiving `ExternalExecutionResultEvent`.
- **Service-Layer Interruption**: `ServiceAgentInterruptTest` tests the full asynchronous pipeline where an external cancellation signal passes through `InMemoryMessageBus`, gets dispatched by `CancelDispatcher`, looks up `ChatRunRegistry`, invokes `task.cancel()`, and terminates the agent reply with `finished_reason='interrupted'` `[tests/service_agent_interrupt_test.py:44-113]()`.

Sources: `[tests/middleware_test.py:40-123]()`, `[tests/service_inbox_middleware_test.py:3-19]()`, `[tests/hitl_user_confirmation_test.py:46-64]()`, `[src/agentscope/event/_event.py:59-62]`, `[tests/service_agent_interrupt_test.py:44-113]()`.

---

# Page: Model Example Scripts

# Model Example Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/claim-expiry.yml](.github/workflows/claim-expiry.yml)
- [.github/workflows/issue-claim.yml](.github/workflows/issue-claim.yml)
- [.github/workflows/issue-triage.yml](.github/workflows/issue-triage.yml)
- [.github/workflows/pr-review-relay.yml](.github/workflows/pr-review-relay.yml)
- [.github/workflows/pr-state-labels.yml](.github/workflows/pr-state-labels.yml)
- [.github/workflows/pr-title-check.yml](.github/workflows/pr-title-check.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONTRIBUTING_zh.md](CONTRIBUTING_zh.md)
- [scripts/claim_intent.py](scripts/claim_intent.py)
- [scripts/issue_triage.py](scripts/issue_triage.py)
- [scripts/model_examples/README.md](scripts/model_examples/README.md)
- [scripts/model_examples/anthropic_call.py](scripts/model_examples/anthropic_call.py)
- [scripts/model_examples/dashscope_call.py](scripts/model_examples/dashscope_call.py)
- [scripts/model_examples/deepseek_call.py](scripts/model_examples/deepseek_call.py)
- [scripts/model_examples/gemini_call.py](scripts/model_examples/gemini_call.py)
- [scripts/model_examples/moonshot_call.py](scripts/model_examples/moonshot_call.py)
- [scripts/model_examples/ollama_call.py](scripts/model_examples/ollama_call.py)
- [scripts/model_examples/openai_chat_call.py](scripts/model_examples/openai_chat_call.py)
- [scripts/model_examples/openai_response_call.py](scripts/model_examples/openai_response_call.py)
- [scripts/model_examples/run_tests.py](scripts/model_examples/run_tests.py)
- [scripts/model_examples/volcengine_multimodal.py](scripts/model_examples/volcengine_multimodal.py)
- [scripts/model_examples/xai_call.py](scripts/model_examples/xai_call.py)
- [src/agentscope/model/_volcengine/_model.py](src/agentscope/model/_volcengine/_model.py)
- [src/agentscope/model/_volcengine/_models/doubao-seed-2-1-lite-260915.yaml](src/agentscope/model/_volcengine/_models/doubao-seed-2-1-lite-260915.yaml)
- [tests/formatter_volcengine_test.py](tests/formatter_volcengine_test.py)
- [tests/issue_triage_test.py](tests/issue_triage_test.py)
- [tests/model_volcengine_test.py](tests/model_volcengine_test.py)

</details>



The `scripts/model_examples/` directory provides a comprehensive suite of verification scripts for the LLM providers supported by AgentScope. These scripts serve as both integration tests and technical references for developers, demonstrating how to interact with model adapters directly, handle streaming reasoning, execute tool calling, and manage structured outputs.

Sources: [scripts/model_examples/README.md:1-5]()

## Directory Layout and Test Types

The examples are organized by provider and suffixed by the specific capability they demonstrate.

| Suffix | File Pattern | Verification Scope |
|:---|:---|:---|
| `call` | `*_call.py` | Simple text interaction, two-round tool calling, and structured JSON output via `generate_structured_output` [scripts/model_examples/openai_chat_call.py:27-185](). |
| `multiagent` | `*_multiagent.py` | Multi-party conversations utilizing specialized multi-agent formatters [scripts/model_examples/README.md:75](). |
| `multimodal` | `*_multimodal.py` | Processing of multimodal data blocks containing images, audio, or video [scripts/model_examples/README.md:76](). |
| `multiagent_multimodal` | `*_multiagent_multimodal.py` | Combined scenarios where multimodal content is shared within a multi-agent context [scripts/model_examples/README.md:77](). |

Sources: [scripts/model_examples/README.md:8-77]()

## Provider Availability Detection & Environment Setup

The unified runner detects available providers by checking specific environment variables or local server endpoints. The credential subsystem manages deserialization and validation of provider credentials.

| Provider Name | Environment Variable | Model Adapter Class | Credential Class |
|:---|:---|:---|:---|
| `openai_chat` | `OPENAI_API_KEY` | `OpenAIChatModel` [scripts/model_examples/openai_chat_call.py:17]() | `OpenAICredential` [scripts/model_examples/openai_chat_call.py:18]() |
| `anthropic` | `ANTHROPIC_API_KEY` | `AnthropicChatModel` [scripts/model_examples/README.md:88]() | `AnthropicCredential` [scripts/model_examples/README.md:88]() |
| `dashscope` | `DASHSCOPE_API_KEY` | `DashScopeChatModel` [scripts/model_examples/README.md:90]() | `DashScopeCredential` [scripts/model_examples/README.md:90]() |
| `deepseek` | `DEEPSEEK_API_KEY` | `DeepSeekChatModel` [scripts/model_examples/README.md:91]() | `DeepSeekCredential` [scripts/model_examples/README.md:91]() |
| `gemini` | `GEMINI_API_KEY` | `GeminiChatModel` [scripts/model_examples/README.md:92]() | `GeminiCredential` [scripts/model_examples/README.md:92]() |
| `minimax` | `MINIMAX_API_KEY` | `MiniMaxChatModel` [scripts/model_examples/README.md:89]() | `MiniMaxCredential` [scripts/model_examples/README.md:89]() |
| `moonshot` | `MOONSHOT_API_KEY` | `MoonshotChatModel` [scripts/model_examples/README.md:93]() | `MoonshotCredential` [scripts/model_examples/README.md:93]() |
| `ollama` | *(none - local server)* | `OllamaChatModel` [scripts/model_examples/README.md:96]() | `OllamaCredential` [scripts/model_examples/README.md:96]() |
| `volcengine` | `VOLCENGINE_API_KEY` | `VolcengineChatModel` [scripts/model_examples/volcengine_multimodal.py:24]() | `VolcengineCredential` [scripts/model_examples/volcengine_multimodal.py:16]() |
| `xai` | `XAI_API_KEY` | `XAIChatModel` [scripts/model_examples/README.md:95]() | `XAICredential` [scripts/model_examples/README.md:95]() |

Sources: [scripts/model_examples/README.md:83-96](), [scripts/model_examples/openai_chat_call.py:17-18](), [scripts/model_examples/volcengine_multimodal.py:16-24]()

### Natural Language to Code Entity Mapping: Model Integration
The following diagram bridges high-level provider concepts to their corresponding Python classes in the codebase.

Title: "Model Integration Code Entity Map"
```mermaid
graph TD
    subgraph Natural_Language_Space["Natural Language Space"]
        NL_OpenAI["OpenAI Chat Provider"]
        NL_Anthropic["Anthropic Claude Provider"]
        NL_VolcEngine["Volcengine Provider"]
        NL_Credential["API Credential Manager"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        CE_OpenAI["OpenAIChatModel"]
        CE_Anthropic["AnthropicChatModel"]
        CE_VolcEngine["VolcengineChatModel"]
        CE_CredFactory["CredentialFactory"]
        CE_OpenAICred["OpenAICredential"]
        CE_AnthropicCred["AnthropicCredential"]
        CE_VolcEngineCred["VolcengineCredential"]
    end

    NL_OpenAI --> CE_OpenAI
    NL_Anthropic --> CE_Anthropic
    NL_VolcEngine --> CE_VolcEngine
    NL_Credential --> CE_CredFactory
    CE_CredFactory --> CE_OpenAICred
    CE_CredFactory --> CE_AnthropicCred
    CE_CredFactory --> CE_VolcEngineCred
    CE_OpenAI -.uses.-> CE_OpenAICred
    CE_Anthropic -.uses.-> CE_AnthropicCred
    CE_VolcEngine -.uses.-> CE_VolcEngineCred
```
Sources: [scripts/model_examples/openai_chat_call.py:17-18](), [scripts/model_examples/volcengine_multimodal.py:16-24](), [scripts/model_examples/README.md:83-96]()

## Unified Test Runner (`run_tests.py`)

The `run_tests.py` script coordinates batch execution across provider scripts. It inspects environment configurations, supports selective filtering by provider or test type, and applies per-script timeouts.

### Options and Usage
*   `--providers` (`-p`): Comma-separated list of provider identifiers [scripts/model_examples/README.md:160]().
*   `--tests` (`-t`): Comma-separated test capabilities (`call`, `multiagent`, `multimodal`, `multiagent_multimodal`) [scripts/model_examples/README.md:161]().
*   `--timeout`: Maximum execution time per script in seconds (default `120`) [scripts/model_examples/README.md:162]().
*   `--list` (`-l`): Prints provider status table based on environment variables and exits [scripts/model_examples/README.md:163]().
*   `--verbose` (`-v`): Streams raw script output in real time rather than suppressing it [scripts/model_examples/README.md:164]().

Sources: [scripts/model_examples/README.md:157-185](), [scripts/model_examples/run_tests.py:36-45]()

### Natural Language to Code Entity Mapping: Test Runner Flow
The following diagram maps execution control concepts to the test runner and underlying script modules.

Title: "Model Example Execution Flow"
```mermaid
graph TD
    subgraph Execution_Controller["Execution Controller"]
        Runner["run_tests.py"]
    end

    subgraph Test_Implementation_Space["Test Implementation Space"]
        OC["openai_chat_call.py"]
        OR["openai_response_call.py"]
        AC["anthropic_call.py"]
        GC["gemini_call.py"]
        XC["xai_call.py"]
        DC["deepseek_call.py"]
        MC["moonshot_call.py"]
        OL["ollama_call.py"]
        VC["volcengine_call.py"]
    end

    subgraph Shared_Utilities["Shared Utilities"]
        Utils["_utils.py"]
        SC["stream_and_collect()"]
    end

    subgraph AgentScope_Core_Entities["AgentScope Core Entities"]
        Model["ChatModelBase Subclasses"]
        Msg["Msg / ContentBlock"]
        Toolkit["Toolkit / FunctionTool"]
    end

    Runner -- "spawns_process" --> OC
    Runner -- "spawns_process" --> AC
    Runner -- "spawns_process" --> VC
    OC -- "calls" --> SC
    SC -- "iterates" --> Model
    OC -- "uses" --> Toolkit
    Model -- "returns" --> Msg
```
Sources: [scripts/model_examples/run_tests.py:36-76](), [scripts/model_examples/openai_chat_call.py:27-191]()

## Shared Utilities (`_utils.py`)

The `stream_and_collect` helper processes asynchronous generators yielding `ChatResponse` instances.

### Key Responsibilities of `stream_and_collect`:
1.  **Thinking Block Extraction**: Identifies reasoning tokens and prints them with designated prefixes [scripts/model_examples/README.md:1-5]().
2.  **Streaming Chunks**: Accumulates and renders text block deltas in real time [scripts/model_examples/README.md:1-5]().
3.  **Final Aggregation**: Returns the final `ChatResponse` object containing complete content blocks, such as `ToolCallBlock` or structured output payloads [scripts/model_examples/openai_chat_call.py:99-104]().

Sources: [scripts/model_examples/README.md:1-5](), [scripts/model_examples/openai_chat_call.py:99-116]()

## Model Interaction Patterns

The example scripts verify three core interaction paradigms across all provider adapters.

### 1. Tool Calling Verification
The `*_call.py` scripts implement a two-round tool invocation flow. Tool definitions are generated via `Toolkit` and `FunctionTool` [scripts/model_examples/openai_chat_call.py:73-74]().

Title: "Tool Call Verification Pattern"
```mermaid
sequenceDiagram
    participant Script as "openai_chat_call.py"
    participant Model as "OpenAIChatModel"
    participant Tool as "FunctionTool (get_weather)"

    Note over Script: "Round 1: Model Request with Tools"
    Script->>Model: "__call__(msgs, tools=tools, tool_choice=ToolChoice(mode='auto'))"
    Model-->>Script: "ChatResponse (contains ToolCallBlock)"
    
    Note over Script: "Round 2: Tool Execution & Feedback"
    Script->>Tool: "get_weather(**args)"
    Tool-->>Script: "sunny and 25°C"
    Script->>Script: "Construct ToolResultBlock"
    Script->>Model: "__call__(msgs + assistant_msg + tool_result_msg)"
    Model-->>Script: "Final Text Response"
```
Sources: [scripts/model_examples/openai_chat_call.py:71-134]()

### 2. Structured Output
Scripts invoke `generate_structured_output` using Pydantic `BaseModel` definitions (e.g., `MathSolution`) to enforce JSON schema conformance [scripts/model_examples/openai_chat_call.py:140-185](). The model adapter validates and parses the raw generation into structured content [scripts/model_examples/openai_chat_call.py:180-185]().

Sources: [scripts/model_examples/openai_chat_call.py:150-186]()

## Other Scripts and Utilities

Beyond model examples, the `scripts/` directory contains various utilities, primarily for GitHub issue management. These scripts leverage AgentScope's agent capabilities to automate parts of the issue triage and claim process.

### Issue Triage (`issue_triage.py`)
This script uses an AgentScope agent to classify and verify newly opened GitHub issues. It operates in two stages:
1.  **Intent Classification**: Determines if the issue is a bug report [.github/workflows/issue-triage.yml:3-6]().
2.  **Bug Verification**: If it's a bug, the agent attempts to reproduce or confirm the bug against the codebase [.github/workflows/issue-triage.yml:121-125](). It uses a secure environment configuration and restricted permissions to ensure safe execution [.github/workflows/issue-triage.yml:77-79]().

The script outputs a JSON verdict for the GitHub Actions workflow to consume [.github/workflows/issue-triage.yml:154-178](). It never directly interacts with GitHub APIs from untrusted input contexts [.github/workflows/issue-triage.yml:3-6]().

Sources: [.github/workflows/issue-triage.yml:1-178]()

### Claim Intent (`claim_intent.py`)
This script determines if a GitHub issue comment expresses an intent to claim an issue [.github/workflows/issue-claim.yml:3-8](). It uses a model to classify natural language comments into intent actions [.github/workflows/issue-claim.yml:40-55](). This helps automate issue assignment based on user comments [.github/workflows/issue-claim.yml:70-84]().

Sources: [.github/workflows/issue-claim.yml:1-105]()

### GitHub Workflow Integration
These scripts are integrated into GitHub Actions workflows:
*   `.github/workflows/issue-triage.yml`: Triggers `issue_triage.py` on new issues to label and comment on them [.github/workflows/issue-triage.yml:11-13](), [.github/workflows/issue-triage.yml:143-152]().
*   `.github/workflows/issue-claim.yml`: Triggers `claim_intent.py` on new comments to assign issues to users who express intent to claim them [.github/workflows/issue-claim.yml:10-11](), [.github/workflows/issue-claim.yml:77-83]().

Sources: [.github/workflows/issue-triage.yml:11-13](), [.github/workflows/issue-claim.yml:10-11]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gemini/styleguide.md](.gemini/styleguide.md)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [assets/images/agentscope.png](assets/images/agentscope.png)
- [docs/NEWS.md](docs/NEWS.md)
- [docs/NEWS_zh.md](docs/NEWS_zh.md)
- [examples/agent_service/README.md](examples/agent_service/README.md)
- [src/agentscope/_version.py](src/agentscope/_version.py)
- [src/agentscope/agent/_agent.py](src/agentscope/agent/_agent.py)
- [src/agentscope/event/_event.py](src/agentscope/event/_event.py)
- [src/agentscope/message/_base.py](src/agentscope/message/_base.py)
- [src/agentscope/middleware/__init__.py](src/agentscope/middleware/__init__.py)
- [src/agentscope/middleware/_longterm_memory/__init__.py](src/agentscope/middleware/_longterm_memory/__init__.py)
- [src/agentscope/middleware/_longterm_memory/_reme/__init__.py](src/agentscope/middleware/_longterm_memory/_reme/__init__.py)
- [tests/agent_basic_test.py](tests/agent_basic_test.py)
- [tests/agent_interrupt_test.py](tests/agent_interrupt_test.py)
- [tests/compress_context_test.py](tests/compress_context_test.py)
- [tests/event_test.py](tests/event_test.py)
- [tests/event_to_message_test.py](tests/event_to_message_test.py)
- [tests/hitl_external_execution_test.py](tests/hitl_external_execution_test.py)
- [tests/hitl_user_confirmation_test.py](tests/hitl_user_confirmation_test.py)

</details>



This page provides technical definitions and implementation details for the core concepts, abbreviations, and domain-specific terms used throughout the AgentScope codebase.

## Purpose and Scope
The glossary acts as the canonical reference for architecture terms, class identifiers, and runtime concepts in AgentScope v2. Each entry links directly to its source code implementation and provides a summary of its role within the SDK or agent service backend.

Sources: [README.md:64-70]()

---

## Core Concepts

### Agent
The fundamental unit of execution in AgentScope. An `Agent` encapsulates a Large Language Model (LLM), a `Toolkit`, and a set of `Middleware` to perform reasoning and actions.
*   **Implementation**: Defined in the `Agent` class [src/agentscope/agent/_agent.py:125-200]().
*   **Data Flow**: The agent operates within a **ReAct Loop** (Reasoning-Acting), processing inputs via `reply` or asynchronous streams [src/agentscope/agent/_agent.py:228-260]().

### ReAct Loop
The Reasoning-Acting cycle where the agent iteratively generates reasoning (thoughts) and actions (tool calls) until a termination condition is met or maximum iterations are reached.
*   **Configuration**: Managed via `ReActConfig` [src/agentscope/agent/_agent.py:179-179]().
*   **Logic**: Implemented in reply loops that orchestrate reasoning and acting phases, handling structured outputs via `_GenerateStructuredOutput` [src/agentscope/agent/_agent.py:113-113](). The core logic involves `Reasoning` and `Acting` states [src/agentscope/agent/_agent.py:36-36]().

### Middleware
A system of composable hooks that wrap agent operations (onion pattern). Middlewares can intercept and modify data at various stages: model calls, tool execution, system prompt generation, and context compression.
*   **Hook Points**: Supported hooks include `on_reply`, `on_reasoning`, `on_acting`, `on_model_call`, `on_system_prompt`, `on_compress_context`, and `on_check_permission` [src/agentscope/agent/_agent.py:151-153]().
*   **Built-in Middlewares**: Examples include RAG and TTS middlewares, as well as model routers and memory integrations [README.md:128-134]().

### Toolkit
A registry and execution manager for tools, MCP clients, and skills. It handles the generation of JSON schemas for LLM consumption and the dispatching of tool calls.
*   **Implementation**: `Toolkit` class [tests/agent_basic_test.py:119-120]().
*   **Key Function**: Translates Python functions and tools into LLM-readable definitions, including support for MCP tools.

### Workspace
An isolated environment for agent execution, file storage, and tool provisioning. Workspaces provide resources (skills), tools (MCPs), and offloading persistence.
*   **Management**: Handled by workspace manager interfaces and providers [README.md:129-130](). The `LocalWorkspace` class defines local file storage [tests/compress_context_test.py:34-34]().
*   **Sandboxing**: Supports providers like Docker, Kubernetes, E2B, and Daytona via optional packages.

Sources: [src/agentscope/agent/_agent.py:36-260](), [tests/agent_basic_test.py:119-120](), [README.md:128-134](), [tests/compress_context_test.py:34-34]()

---

## Technical Terms & Abbreviations

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Msg** | The unified message object (`Msg`). Variants include `UserMsg`, `AssistantMsg`, and `SystemMsg`. | [src/agentscope/message/_base.py:70-118]() |
| **ContentBlock** | A structured unit within a `Msg`, such as `TextBlock`, `ThinkingBlock`, `ToolCallBlock`, or `ToolResultBlock`. | [src/agentscope/message/_base.py:9-22]() |
| **HITL** | Human-In-The-Loop. Implemented via `RequireUserConfirmEvent` and `UserConfirmResultEvent`. | [src/agentscope/agent/_agent.py:63-66]() |
| **MCP** | Model Context Protocol. Integration via `MCPClient` for external tool interaction. | [src/agentscope/agent/_agent.py:99-106]() |
| **Offloader** | A component responsible for moving large data (like files/images) to persistent storage to save context window space. | [src/agentscope/agent/_agent.py:114-114]() |
| **RAG** | Retrieval-Augmented Generation. Orchestrated via knowledge bases and document parsers. | [README.md:131-131]() |
| **SSE** | Server-Sent Events. Used to stream `AgentEvent` objects from the backend to the UI. | [README.md:132-132]() |
| **ToolChunk** | A granular unit of tool execution output, used for streaming tool results. | [tests/agent_basic_test.py:14-15]() |
| **Pipeline** | A mechanism to run multiple agents with a fixed logic, providing a unified interface and event stream. | [docs/NEWS.md:16-16]() |
| **VAD** | Voice Activity Detection. Used in realtime voice models to detect speech. | [README_zh.md:75-84]() |
| **SOP** | Standard Operating Procedure. Refers to engine-driven workflows, often used in terminal UIs. | [docs/NEWS.md:7-7]() |
| **Channel** | A mechanism to connect agents to instant messaging platforms. | [docs/NEWS.md:20-20]() |
| **ASR** | Automatic Speech Recognition subsystem for speech-to-text processing. | [README_zh.md:75-84]() |
| **Classifier** | Typed probabilistic classifier subsystem for answering structured question types. | [docs/NEWS.md:11-11]() |

Sources: [src/agentscope/message/_base.py:9-118](), [src/agentscope/agent/_agent.py:63-114](), [tests/agent_basic_test.py:14-15](), [README.md:128-134](), [docs/NEWS.md:7-20]()

---

## Architecture Diagrams

### SDK Entity Mapping
This diagram maps conceptual agent components to the specific classes and data structures that implement them, bridging Natural Language Space to Code Entity Space.

Title: SDK Entity Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N1["Agent"]
        N2["Tools"]
        N3["Memory/Context"]
        N4["ReActLoop"]
    end

    subgraph "CodeEntitySpace"
        AgentClass["Agent (src/agentscope/agent/_agent.py)"]
        ToolkitClass["Toolkit (tests/agent_basic_test.py)"]
        AgentStateClass["AgentState (src/agentscope/state/_state.py)"]
        ReActLoopImpl["Agent._reply_loop (src/agentscope/agent/_agent.py)"]

        N1 --> AgentClass
        N2 --> ToolkitClass
        N3 --> AgentStateClass
        N4 --> ReActLoopImpl

        AgentClass -- "uses" --> ToolkitClass
        AgentClass -- "manages" --> AgentStateClass
        AgentClass -- "implements" --> ReActLoopImpl
    end
```
Sources: [src/agentscope/agent/_agent.py:125-197](), [src/agentscope/state/_state.py](), [tests/agent_basic_test.py:119-120]()

### Model and State Entity Mapping
This diagram maps conceptual model invocations and state management to underlying classes in the codebase.

Title: Model and State Entity Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N5["ChatModel"]
        N6["ContextConfiguration"]
        N7["PermissionManagement"]
    end

    subgraph "CodeEntitySpace"
        ChatModelBase["ChatModelBase (src/agentscope/model/_base.py)"]
        ContextConfig["ContextConfig (src/agentscope/agent/_config.py)"]
        PermissionEngine["PermissionEngine (src/agentscope/permission/_engine.py)"]

        N5 --> ChatModelBase
        N6 --> ContextConfig
        N7 --> PermissionEngine

        AgentClass["Agent (src/agentscope/agent/_agent.py)"]
        AgentClass -- "uses" --> ChatModelBase
        AgentClass -- "configures with" --> ContextConfig
        AgentClass -- "integrates" --> PermissionEngine
    end
```
Sources: [src/agentscope/agent/_config.py:31-33](), [src/agentscope/agent/_agent.py:202-204](), [src/agentscope/permission/__init__.py]()

---

## Domain Concepts

### Permission Engine
A system that evaluates `PermissionRule` objects against a `PermissionContext` to decide if an action is allowed.
*   **Implementation**: `PermissionEngine` initialized within the `Agent` [src/agentscope/agent/_agent.py:202-204](). It uses `PermissionDecision` to convey the outcome.
*   **Rules**: Defined via `PermissionRule` and `PermissionDecision` [src/agentscope/agent/_agent.py:107-112]().

### Message Formatters
Adapters that translate AgentScope's internal `Msg` objects into the specific payload formats required by different LLM providers.
*   **Provider Support**: Includes OpenAI, Anthropic, Gemini, DashScope, DeepSeek, and Ollama.

### Knowledge Base (RAG)
An abstraction over vector databases and document parsers used to provide agents with external information.
*   **Pipelines**: Document parsing, chunking, and vector embedding indexing [README.md:131-131]().

### Skills
Instructions, scripts, and resources that extend agent capabilities. Unlike tools, skills are not called directly; agents use viewers to read instructions.
*   **Registration**: Handled via `Toolkit` using skill loaders [README.md:129-129]().

### Classifier Subsystem
A typed probabilistic classifier subsystem supporting binary, choice, and scoring questions via specialized models such as `JevClassifierModel` [docs/NEWS.md:11-11]().

Sources: [src/agentscope/agent/_agent.py:107-204](), [README.md:129-131](), [docs/NEWS.md:11-11]()