<!-- source: DeepWiki mcp.deepwiki.com · repo cft0808/edict · page 12 Development and Testing · fetched 2026-11-13 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/auto-label.yml](.github/workflows/auto-label.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [docker-compose.yml](docker-compose.yml)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/task-dispatch-architecture.md](docs/task-dispatch-architecture.md)
- [scripts/file_lock.py](scripts/file_lock.py)
- [tests/test_dashboard_review_action.py](tests/test_dashboard_review_action.py)
- [tests/test_kanban.py](tests/test_kanban.py)
- [tests/test_server.py](tests/test_server.py)

</details>



This page documents the testing strategy, development workflows, and extension mechanisms for the Edict system. It covers the test suite architecture, validation procedures, code conventions, and how to extend the system with new agents or skills.

For conceptual architecture, see page 1 (Overview) and page 3 (Core Concepts). For deployment procedures, see page 11 (Installation and Deployment). For the task management CLI used by agents at runtime, see page 5 (Task Management System).

---

## Repository Structure

| Path | Purpose | Change Frequency |
|---|---|---|
| `edict/frontend/src/` | React 18 + TypeScript frontend source | 🔥 High |
| `dashboard/server.py` | API server (~2200 lines, stdlib only) | 🔥 High |
| `agents/*/SOUL.md` | 12 Agent persona templates | 🔶 Medium |
| `dashboard/court_discuss.py` | Court Discussion engine | 🔶 Medium |
| `scripts/kanban_update.py` | Task board CLI + data validation (~350 lines) | 🔶 Medium |
| `tests/` | pytest test suite | 🔶 Medium |
| `install.sh` | One-shot installation and agent registration | 🟢 Low |
| `data/` | Shared JSON store — **gitignored at runtime** | Runtime only |

The `data/` directory and all its JSON files are populated at runtime by the sync scripts and must not be committed.

Sources: [CONTRIBUTING.md:78-90](), [Dockerfile:19-35]()

---

## Development Environment Setup

### Prerequisites

- [OpenClaw](https://openclaw.ai) installed and accessible via `openclaw` CLI [docs/getting-started.md:7-23]()
- Python 3.9+ [CONTRIBUTING.md:56]()
- Node.js 18+ and npm [docs/getting-started.md:38]()
- macOS or Linux [CONTRIBUTING.md:57]()

### Initial Installation

```bash
# Clone and install
git clone https://github.com/cft0808/edict.git
cd edict
chmod +x install.sh && ./install.sh
```

`install.sh` registers all 12 agents with OpenClaw, writes `openclaw.json`, and sets up the workspace structure [docs/getting-started.md:33-41]().

### Starting the Backend

```bash
# Start 15-second data refresh loop (background)
bash scripts/run_loop.sh &

# Start the dashboard API server on port 7891
python3 dashboard/server.py
```

Sources: [docs/getting-started.md:57-70](), [CONTRIBUTING.md:61-73]()

---

## Testing Strategy

The Edict testing strategy uses a multi-layered approach: unit tests for the Kanban CLI, regression tests for the dashboard API, and CI/CD automation. For details, see [Testing Strategy](#12.1).

### Test Architecture Overview

**Diagram: Test Layer Architecture and Code Mapping**

```mermaid
graph TB
  subgraph "Test Files (tests/)"
    unit["test_kanban.py"]
    e2e["test_e2e_kanban.py"]
    server["test_server.py"]
    review["test_dashboard_review_action.py"]
  end

  subgraph "Code Entities"
    kb["scripts/kanban_update.py"]
    srv["dashboard/server.py"]
    lock["scripts/file_lock.py"]
    tasks["data/tasks_source.json"]
  end

  unit -->|"Validates cmd_create/state"| kb
  e2e -->|"Validates full flow"| kb
  review -->|"Tests handle_review_action"| srv
  server -->|"Tests /healthz"| srv
  kb -->|"Atomic I/O"| lock
  lock -->|"Persists to"| tasks
```

Sources: [tests/test_kanban.py:1-10](), [tests/test_dashboard_review_action.py:10-16](), [scripts/file_lock.py:1-15]()

### CI/CD Pipeline

The system uses GitHub Actions for automated linting, syntax checking, and multi-version Python testing.

| Job | Description | Files Involved |
|---|---|---|
| `lint` | Shell script linting and install script check | `scripts/*.sh`, `install.sh` |
| `test` | Python syntax check and pytest execution (Py 3.10-3.13) | `scripts/*.py`, `dashboard/*.py` |
| `docker-build` | Multi-platform build verification | `Dockerfile` |
| `edict-backend` | Integration tests with Postgres/Redis services | `edict/backend/` |

Sources: [.github/workflows/ci.yml:1-125]()

---

## Extending the System

Edict is designed for modular expansion of agents, skills, and state machine transitions. For a detailed guide, see [Extending the System](#12.2).

### Adding a New Agent

Agents are defined by their `SOUL.md` persona and registered in the OpenClaw permission matrix.

**Diagram: Natural Language Persona to Code Deployment**

```mermaid
graph LR
  subgraph "Natural Language Space"
    persona["SOUL.md Persona"]
    rules["Permission Rules"]
  end

  subgraph "Code Entity Space"
    ws["~/.openclaw/workspace-*"]
    oc_json["openclaw.json"]
    sync["sync_agent_config.py"]
    data_json["data/agent_config.json"]
  end

  persona -->|"Copied to"| ws
  rules -->|"Registered in"| oc_json
  oc_json -->|"Scanned by"| sync
  sync -->|"Generates"| data_json
```

Sources: [docs/getting-started.md:33-41](), [Dockerfile:32-35]()

### Skill Management

Skills can be added locally or from the official hub.

```bash
# Add a local skill to an agent
python3 scripts/skill_manager.py add-local --agent hubu --name data_viz

# Add a remote skill from GitHub
python3 scripts/skill_manager.py add-remote --agent bingbu --name code_review --source <URL>
```

Sources: [docs/getting-started.md:115-117]()

---

## Pre-Commit Checklist

Before submitting a Pull Request, ensure the following pass:

1.  **Syntax Check**: `python3 -m py_compile dashboard/server.py scripts/kanban_update.py` [CONTRIBUTING.md:178-180]()
2.  **Unit/E2E Tests**: `pytest tests/ -v` [.github/workflows/ci.yml:50]()
3.  **Data Sync**: `python3 scripts/refresh_live_data.py` [CONTRIBUTING.md:186]()
4.  **Frontend Build**: `npm run build` in `edict/frontend` [Dockerfile:12]()

Sources: [CONTRIBUTING.md:175-192](), [.github/workflows/ci.yml:39-51]()

---

