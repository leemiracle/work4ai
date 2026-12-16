<!-- source: DeepWiki mcp.deepwiki.com · repo memodb-io/memobase · page 9 Developer Guide · fetched 2026-11-22 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Changelog.md](Changelog.md)
- [ROADMAP.md](ROADMAP.md)
- [docs/experiments/locomo-benchmark/compute_p95_latency.py](docs/experiments/locomo-benchmark/compute_p95_latency.py)
- [docs/site/api-reference/blobs/insert_data.mdx](docs/site/api-reference/blobs/insert_data.mdx)
- [docs/site/api-reference/blobs/modal/chat.mdx](docs/site/api-reference/blobs/modal/chat.mdx)
- [docs/site/api-reference/blobs/modal/summary.mdx](docs/site/api-reference/blobs/modal/summary.mdx)
- [src/mcp/.dockerignore](src/mcp/.dockerignore)
- [src/mcp/.env.example](src/mcp/.env.example)
- [src/mcp/.gitattributes](src/mcp/.gitattributes)
- [src/mcp/.gitignore](src/mcp/.gitignore)
- [src/mcp/Dockerfile](src/mcp/Dockerfile)
- [src/mcp/README.md](src/mcp/README.md)
- [src/mcp/pyproject.toml](src/mcp/pyproject.toml)
- [src/mcp/src/main.py](src/mcp/src/main.py)
- [src/mcp/src/utils.py](src/mcp/src/utils.py)
- [src/mcp/uv.lock](src/mcp/uv.lock)
- [src/server/api/DEVELOPMENT.md](src/server/api/DEVELOPMENT.md)
- [src/server/api/readme.md](src/server/api/readme.md)

</details>



This guide provides technical information for developers who want to contribute to, extend, or deeply understand the Memobase codebase. It covers development environment setup, testing infrastructure, code organization, and key architectural patterns.

For deployment and configuration of Memobase in production environments, see [Deployment](#8). For API usage and integration patterns, see [Client SDKs](#4).

---

## Development Environment Overview

Memobase is structured as a monorepo containing the server API, client SDKs, and documentation. Development requires Python 3.11+, PostgreSQL with pgvector extension, and Redis for async task processing.

### Development Environment Architecture

```mermaid
graph TB
    subgraph "Developer Machine"
        Code["Source Code<br/>src/server/api"]
        Venv["Python venv<br/>.venv"]
        TestDB["Test PostgreSQL<br/>memobase_test"]
        TestRedis["Test Redis<br/>localhost:6379"]
    end
    
    subgraph "Development Tools"
        Pytest["pytest<br/>test runner"]
        Alembic["alembic<br/>migrations"]
        Uvicorn["uvicorn<br/>--reload"]
        Docker["docker compose<br/>infra services"]
    end
    
    subgraph "External Dependencies"
        LLMDev["LLM Services<br/>OpenAI/Doubao"]
        EmbedDev["Embedding Services<br/>OpenAI/Jina/Ollama"]
    end
    
    Code --> Venv
    Venv --> Uvicorn
    Venv --> Pytest
    Venv --> Alembic
    
    Docker --> TestDB
    Docker --> TestRedis
    
    Pytest --> TestDB
    Pytest --> TestRedis
    
    Uvicorn --> TestDB
    Uvicorn --> TestRedis
    Uvicorn --> LLMDev
    Uvicorn --> EmbedDev
```

**Sources**: [CONTRIBUTING.md:15-42](), [src/server/api/readme.md:1-117]()

---

## Code Organization

The codebase follows a layered architecture with clear separation between API routes, business logic controllers, data models, and external integrations.

### Directory Structure and Key Modules

```mermaid
graph TB
    subgraph "src/server/api"
        API["api.py<br/>FastAPI app + routes"]
        Env["env.py<br/>CONFIG, ENCODER, LOG"]
        Connectors["connectors.py<br/>DB & Redis Connections"]
    end
    
    subgraph "Controllers Layer"
        UserCtrl["controllers/user/<br/>User Management"]
        BlobCtrl["controllers/blob/<br/>Blob Data Handling"]
        BufferCtrl["controllers/buffer/<br/>Buffer Operations"]
        ProfileCtrl["controllers/profile/<br/>Profile Management"]
    end
    
    subgraph "Modal Processing"
        ModalProc["controllers/modal/<br/>Chat/Summary Processing<br/>Extraction & Merging"]
    end
    
    subgraph "Models"
        DBModels["models/database.py<br/>SQLAlchemy Models"]
        BlobModels["models/blob.py<br/>Blob Definitions"]
        RespModels["models/response.py<br/>API Structures"]
        UtilModels["models/utils.py<br/>Promise Pattern"]
    end
    
    subgraph "Integrations"
        LLM["llms/<br/>OpenAI Integration"]
        Prompts["prompts/<br/>Templates & Logic"]
    end
    
    API --> UserCtrl
    API --> BlobCtrl
    API --> BufferCtrl
    
    UserCtrl --> DBModels
    BlobCtrl --> DBModels
    BufferCtrl --> ModalProc
    
    ModalProc --> LLM
    ModalProc --> Prompts
    ModalProc --> ProfileCtrl
```

**Sources**: [src/server/api/readme.md:5-84](), [src/server/api/DEVELOPMENT.md:28-51]()

---

## Development Workflow

### Local Development Setup

For details, see [Development Setup](#9.1).

| Step | Command | Purpose |
|------|---------|---------|
| 1. Clone repository | `git clone https://github.com/memodb-io/memobase.git` | Get source code |
| 2. Enter API directory | `cd src/server/api` | Navigate to server code |
| 3. Create virtual environment | `python3 -m venv .venv` | Isolate Python dependencies |
| 4. Install dependencies | `pip3 install -r requirements.txt` | Install packages |
| 5. Start infrastructure | `docker compose up -d` | Launch PostgreSQL + Redis |
| 6. Start development server | `uvicorn api:app --reload` | Launch with hot-reload |

**Sources**: [CONTRIBUTING.md:24-42](), [src/server/api/DEVELOPMENT.md:155-164]()

---

## Testing Infrastructure

Memobase uses `pytest` with fixtures for database isolation and LLM mocking. For details, see [Testing](#9.2).

### Key Test Patterns

- **Database Isolation**: Uses fixtures to ensure clean database state per test.
- **LLM Mocking**: Mocks `llm_complete` calls to ensure deterministic results and avoid costs.
- **Promise Assertion**: All controller functions return `Promise[T]`. Tests verify success with `.ok()` and extract data with `.data()`.

**Sources**: [src/server/api/readme.md:103-115](), [CONTRIBUTING.md:59-61]()

---

## Core Development Patterns

For details, see [Architecture Decisions and Design Patterns](#9.3).

### Promise Pattern for Error Handling

Memobase implements a custom `Promise[T]` pattern for consistent error handling. This pattern replaces standard exception-based flows with explicit success/failure states.

```mermaid
graph LR
    subgraph "Promise[T] States"
        Resolve["Promise.resolve(data)<br/>CODE.OK"]
        Reject["Promise.reject(code, msg)<br/>Error State"]
    end
    
    Call["Controller Function"] --> Resolve
    Call --> Reject
```

**Sources**: [src/server/api/readme.md:110-115](), [src/server/api/DEVELOPMENT.md:38-38]()

### Buffer-First Design

Data is not processed immediately upon insertion. It is first stored in a `BufferZone` and processed in batches to optimize LLM token usage and context coherence.

**Sources**: [src/server/api/readme.md:68-73](), [src/server/api/DEVELOPMENT.md:115-121]()

---

## MCP Integration

Memobase provides a Model Context Protocol (MCP) server implementation, allowing AI agents (like Cursor or Claude Desktop) to use Memobase as a persistent memory layer.

```mermaid
graph LR
    Agent["AI Agent<br/>(Cursor/Claude)"] -- "MCP Protocol" --> MCPServer["MCP Server<br/>src/mcp/src/main.py"]
    MCPServer -- "AsyncMemoBaseClient" --> API["Memobase API"]
```

**Sources**: [src/mcp/README.md:1-58](), [src/mcp/src/utils.py:1-11]()

---

## Contributing

Guidelines for contributing to the project, including branch naming, commit message styles (Conventional Commits), and the PR review process. For details, see [Contributing](#9.4).

### PR Checklist
1. All tests pass.
2. Code follows the `async/await` pattern for DB operations.
3. Documentation is updated.
4. Proper typing with Pydantic models.

**Sources**: [CONTRIBUTING.md:45-87](), [src/server/api/readme.md:102-109]()

---

## Roadmap & Changelog

- **Changelog**: Tracks version history from `0.0.29` to `0.0.40`, highlighting features like YOLO profile merge and multi-language support. [Changelog.md:1-168]()
- **Roadmap**: Future plans include Multi-Profile Schemas, Social Graphs, and Profile Slot data types. [ROADMAP.md:1-12]()

**Sources**: [Changelog.md:1-168](), [ROADMAP.md:1-12]()

---

