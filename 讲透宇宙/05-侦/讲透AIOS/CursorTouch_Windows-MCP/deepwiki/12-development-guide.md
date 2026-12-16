<!-- source: DeepWiki mcp.deepwiki.com · repo CursorTouch/Windows-MCP · page 12 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.python-version](.python-version)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [src/windows_mcp/tools/notification.py](src/windows_mcp/tools/notification.py)

</details>



This document provides technical guidance for developers contributing to or extending the Windows-MCP codebase. It covers development environment setup, project structure, code quality standards, testing practices, and contribution workflows.

For deployment and configuration information, see [Configuration and Deployment](#8). For detailed architectural concepts, see [System Architecture](#3).

---

## Development Environment Setup

### Prerequisites

Windows-MCP requires a Windows 10/11 environment with Python 3.13 or higher. The project uses `uv` as its package manager for fast, deterministic dependency resolution.

| Requirement | Version | Purpose |
|------------|---------|---------|
| Python | ≥3.13 | Runtime environment |
| uv | Latest | Package manager and task runner |
| Windows | 10/11 | Target platform for UI automation |
| Git | Any | Version control |

**Sources:** [pyproject.toml:11](), [.python-version:1](), [CONTRIBUTING.md:43-47]()

### Installation from Source

Clone the repository and install in development mode:

```bash
git clone https://github.com/CursorTouch/Windows-MCP.git
cd Windows-MCP
uv sync
```

The `uv sync` command installs all runtime dependencies plus optional development dependencies defined in `[project.optional-dependencies]`.

**Sources:** [CLAUDE.md:10-13](), [CONTRIBUTING.md:57-71]()

### Development Dependencies

Development dependencies are defined in the `[project.optional-dependencies]` section of `pyproject.toml`. These include tools for linting (`ruff`) and testing (`pytest`).

**Sources:** [CLAUDE.md:14-18](), [CONTRIBUTING.md:136-184]()

---

## Project Structure

For a deep dive into the codebase organization and module responsibilities, see [Project Structure](#12.1).

### Directory Layout

```mermaid
graph TB
    Root["Repository Root"]
    
    Root --> Src["src/"]
    Root --> Tests["tests/"]
    Root --> Docs["Documentation Files"]
    Root --> Config["Configuration Files"]
    
    Src --> WindowsMCP["windows_mcp/"]
    
    WindowsMCP --> Main["__main__.py<br/>FastMCP server entry"]
    WindowsMCP --> Analytics["analytics.py<br/>PostHog telemetry"]
    WindowsMCP --> Desktop["desktop/<br/>High-level orchestration"]
    WindowsMCP --> Tree["tree/<br/>UI tree traversal"]
    WindowsMCP --> WatchDog["watchdog/<br/>Event monitoring"]
    WindowsMCP --> UIA["uia/<br/>UIAutomation wrapper"]
    WindowsMCP --> VDM["vdm/<br/>Virtual desktop manager"]
    WindowsMCP --> Tools["tools/<br/>MCP Tool Definitions"]
    
    Desktop --> DesktopService["service.py"]
    Desktop --> DesktopViews["views.py"]
    
    Tree --> TreeService["service.py"]
    Tree --> TreeViews["views.py"]
    Tree --> TreeConfig["config.py"]
    
    UIA --> UIACore["core.py"]
    UIA --> UIAControls["controls.py"]
    UIA --> UIAPatterns["patterns.py"]
    UIA --> UIAEnums["enums.py"]
    UIA --> UIAEvents["events.py"]
    
    Tools --> Notif["notification.py"]
    
    Docs --> README["README.md"]
    Docs --> CLAUDE["CLAUDE.md"]
    Docs --> Security["SECURITY.md"]
    Docs --> Contrib["CONTRIBUTING.md"]
```

**Sources:** [CLAUDE.md:23-40](), [CONTRIBUTING.md:212]()

### Mapping Natural Language to Code Entities

The following diagram maps high-level system concepts to their specific implementations in the codebase.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Concept_Server["MCP Server"]
        Concept_UI["UI Inspector"]
        Concept_Events["OS Event Monitor"]
        Concept_Telemetry["Usage Tracking"]
        Concept_Tool["Toast Notifications"]
    end

    subgraph "Code Entity Space"
        Entity_Server["__main__.py"]
        Entity_Tree["tree/service.py"]
        Entity_WatchDog["watchdog/service.py"]
        Entity_Analytics["analytics.py"]
        Entity_Notif["tools/notification.py"]
    end

    Concept_Server -- "implemented in" --> Entity_Server
    Concept_UI -- "implemented in" --> Entity_Tree
    Concept_Events -- "implemented in" --> Entity_WatchDog
    Concept_Telemetry -- "implemented in" --> Entity_Analytics
    Concept_Tool -- "defined in" --> Entity_Notif
```

**Sources:** [CLAUDE.md:27-39](), [src/windows_mcp/tools/notification.py:12-22]()

---

## Code Quality and Testing

Windows-MCP maintains high standards for code quality through automated linting and a comprehensive testing suite. For detailed standards and setup instructions, see [Code Quality and Testing](#12.2).

### Code Style Summary

| Convention | Standard | Reference |
|-----------|----------|-----------|
| Formatter/Linter | **Ruff** | [CLAUDE.md:43]() |
| Line Length | 100 characters | [CLAUDE.md:43]() |
| Naming | PEP 8 (`snake_case`) | [CLAUDE.md:44]() |
| Type Hints | Required on signatures | [CLAUDE.md:45]() |
| Docstrings | Google-style | [CLAUDE.md:46]() |

**Sources:** [CLAUDE.md:41-47](), [CONTRIBUTING.md:134-172]()

---

## Contributing Guidelines

We welcome contributions from the community. To ensure a smooth process, please follow our established workflows for branching, commits, and pull requests. For the full guide, see [Contributing Guidelines](#12.3).

### Workflow Overview

```mermaid
sequenceDiagram
    participant Dev as Contributor
    participant Git as GitHub Fork
    participant Main as Upstream Main
    
    Dev->>Main: Fork Repository
    Dev->>Dev: Create feature/ branch
    Dev->>Dev: Edit & Test (uv run/pytest)
    Dev->>Dev: Format & Lint (ruff)
    Dev->>Git: Push changes
    Dev->>Main: Open Pull Request
    Main->>Dev: Code Review
    Main->>Main: Merge to Main
```

**Sources:** [CONTRIBUTING.md:80-117](), [CONTRIBUTING.md:241-261]()

---

## Key Development Patterns

### Tool Registration Pattern

Tools are registered using a modular pattern where each tool file (in `tools/`) contains a `register` function that interacts with the FastMCP instance.

```python
# Example from src/windows_mcp/tools/notification.py
def register(mcp, *, get_desktop, get_analytics):
    @mcp.tool(name="Notification", ...)
    @with_analytics(get_analytics(), "Notification-Tool")
    def notification_tool(title: str, message: str, app_id: str, ctx: Context = None):
        return get_desktop().send_notification(title, message, app_id)
```

**Sources:** [src/windows_mcp/tools/notification.py:11-42]()

### Service Lifespan Management

The server entry point manages the lifecycle of core services (Desktop, WatchDog, Analytics) using an async lifespan, ensuring clean startup and shutdown.

**Sources:** [CLAUDE.md:27]()

---

## Security for Developers

When extending Windows-MCP, developers must adhere to the security policy. Many operations are **irreversible** and have **full system access**.

| Risk Level | Tools | Developer Responsibility |
|------------|-------|--------------------------|
| **Critical** | Shell | Ensure inputs are sanitized; no sandboxing exists. |
| **High** | Click, Type, Shortcut | Be aware that `clear=True` in Type overwrites data. |
| **Safe** | Snapshot, Scrape | Ensure sensitive data isn't leaked in screenshots. |

**Sources:** [SECURITY.md:11-28](), [SECURITY.md:94-125]()

---

