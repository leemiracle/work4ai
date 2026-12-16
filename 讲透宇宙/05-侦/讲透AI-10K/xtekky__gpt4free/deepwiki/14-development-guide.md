<!-- source: DeepWiki mcp.deepwiki.com · repo xtekky/gpt4free · page 14 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [etc/tool/contributers.py](etc/tool/contributers.py)

</details>



This document provides guidance for developers and contributors working on the g4f (GPT4Free) codebase. It covers the contribution workflow, project organization, development setup, testing requirements, and CI/CD processes.

For detailed information on specific development tasks, see:

- [Project Structure](#14.1) — Directory layout, module organization, file naming conventions.
- [Development Setup](#14.2) — Setting up a development environment, dependencies, testing locally.
- [Adding New Providers](#14.3) — Step-by-step guide for implementing new provider integrations.
- [Testing & CI](#14.4) — Unit tests, CI workflows, Copilot AI reviewer, testing providers.
- [Error Handling Patterns](#14.5) — Exception hierarchy, error propagation, retry strategies, debugging.

---

## Contribution Workflow

The g4f project follows a community-driven model where contributors reverse-engineer AI provider interfaces to make them accessible via a unified API.

### Development Lifecycle

```mermaid
graph TB
    Reverse["Reverse Website"] -- "1. Research" --> Unittest["etc/unittest/"]
    Unittest -- "2. Draft" --> Provider["g4f/Provider/"]
    Provider -- "3. Refactor" --> PR["Pull Request"]
    
    subgraph Validation_Process
        Test["python -m etc.unittest"]
        CI["GitHub_Actions_CI"]
        Review["Manual_Code_Review"]
    end
    
    PR --> Test
    Test --> CI
    CI --> Review
    Review --> Merge["Merge"]
```

Sources: [CONTRIBUTING.md:3-8]()

---

## Development Entry Points

The package can be interacted with through several interfaces. Developers should be familiar with how CLI commands and internal tools map to internal Python modules.

### System Mapping: CLI and Tools to Code

```mermaid
graph LR
    subgraph Entry_Points
        CLI["g4f_CLI"] -- "g4f" --> Main["g4f.cli:main"]
        Tray["g4f_Tray"] -- "g4f-tray" --> TrayMain["g4f.tray:_tray_main"]
        MCP["g4f_MCP"] -- "g4f-mcp" --> MCPMain["g4f.mcp.server:main"]
    end
    
    subgraph Code_Entities
        CC["g4f.ChatCompletion"]
        Client["g4f.client.Client"]
        Base["g4f.providers.base_provider.BaseProvider"]
    end
    
    Main --> CC
    CC --> Service["g4f.client.service:get_model_and_provider"]
    Service --> Base
    Client --> CC
```

Sources: [setup.py:124-130](), [g4f/__init__.py:27-28](), [g4f/__init__.py:46-53]()

- **Core Logic**: The `ChatCompletion` class provides the static methods `create` and `create_async` which serve as the primary high-level interface [g4f/__init__.py:65-118]().
- **Service Discovery**: Request preparation relies on `get_model_and_provider` to resolve string aliases to code objects [g4f/__init__.py:46-53]().
- **CLI Entry Points**: The package defines console scripts for the main CLI, a system tray application, and a Model Context Protocol (MCP) server [setup.py:124-130]().

---

## Development Setup

To set up a local development environment, Python 3.10 or higher is recommended [README.md:96](). For full details on environment configuration, see [Development Setup](#14.2).

### Setup Steps
1. **Clone the repository**:
   ```bash
   git clone https://github.com/xtekky/gpt4free.git
   cd gpt4free
   ```
2. **Install Dependencies**:
   - **Full Install**: `pip install -U g4f[all]` installs all optional components including GUI, API, and search tools [setup.py:20-47]().
   - **Developer/Source Install**: `pip install -e .` allows live code changes to be reflected immediately.
3. **Internal Tools**:
   - Use `etc/tool/contributers.py` to update contributor lists [etc/tool/contributers.py:3-8]().
   - Configure logging via `g4f.debug` to assist in provider debugging [g4f/__init__.py:7-24]().

Sources: [README.md:162-165](), [setup.py:20-47](), [etc/tool/contributers.py:3-8]()

---

## Testing and Validation

Testing is mandatory before submitting a Pull Request. Contributors should verify their changes using unit tests and functional checks. For comprehensive testing instructions, refer to [Testing & CI](#14.4).

### Validation Scenarios
| Scenario | Method |
|----------|---------|
| **Unit Tests** | Run scripts in `etc/unittest/` as per contribution guidelines [CONTRIBUTING.md:5](). |
| **Functional Test** | Verify `ChatCompletion.create` with `stream=True` and `stream=False` [g4f/__init__.py:65-90](). |
| **Async Support** | Verify `ChatCompletion.create_async` for non-blocking execution [g4f/__init__.py:92-118](). |
| **Dependency Check** | Ensure new dependencies are added to `setup.py` and `requirements.txt` [setup.py:12-18](), [requirements.txt:1-24](). |

### Manual Verification Code
```python
import g4f

# Test synchronous streaming completion
response = g4f.ChatCompletion.create(
    model="gpt-4",
    messages=[{"role": "user", "content": "Hello"}],
    stream=True,
)

for chunk in response:
    print(chunk, end="", flush=True)
```

Sources: [g4f/__init__.py:65-90](), [CONTRIBUTING.md:5]()

---

## Project Structure Overview

For a detailed breakdown of module organization and directory layouts, see [Project Structure](#14.1).

| Directory / File | Responsibility |
|-----------|----------------|
| `g4f/` | Core package containing models, client, and provider logic [g4f/__init__.py:9-17](). |
| `g4f/providers/` | Implementation of AI service adapters and base classes [g4f/__init__.py:13-14](). |
| `g4f/gui/` | Flask-based backend for the web interface [setup.py:83-88](). |
| `g4f/api/` | FastAPI-based OpenAI-compatible API server [setup.py:82](). |
| `etc/` | Internal development tools, unit tests, and staging area [CONTRIBUTING.md:5-6](). |
| `setup.py` | Package metadata, entry points, and dependency groups [setup.py:111-130](). |

Sources: [g4f/__init__.py:1-17](), [setup.py:82-88](), [setup.py:124-130]()

---

