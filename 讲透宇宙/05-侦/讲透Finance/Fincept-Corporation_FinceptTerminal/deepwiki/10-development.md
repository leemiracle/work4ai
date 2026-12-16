<!-- source: DeepWiki mcp.deepwiki.com · repo Fincept-Corporation/FinceptTerminal · page 10 Development · fetched 2026-11-12 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/documentation.md](.github/ISSUE_TEMPLATE/documentation.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/improvement.md](.github/ISSUE_TEMPLATE/improvement.md)
- [.github/ISSUE_TEMPLATE/performance_issues.md](.github/ISSUE_TEMPLATE/performance_issues.md)
- [.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md](.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/CODE_OF_CONDUCT.md](docs/CODE_OF_CONDUCT.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/PYTHON_CONTRIBUTOR_GUIDE.md](docs/PYTHON_CONTRIBUTOR_GUIDE.md)
- [setup.sh](setup.sh)
- [updates.json](updates.json)

</details>



## Purpose and Scope

This section provides a high-level guide for developers contributing to Fincept Terminal. It covers the project's contribution philosophy, the "Scope Gate" process, build system architecture, and development workflows. Fincept Terminal is a high-performance, native C++20 desktop application built on the Qt 6.8.3 framework, utilizing a dual-environment Python strategy for financial analytics and AI agents.

For detailed instructions, refer to the following child pages:
- **[Contributing Guidelines](#10.1)** — The Scope Gate process, architectural guardrails, and contributor recognition.
- **[Issue Templates & PR Workflow](#10.2)** — Templates, branch naming, and automated PR gates.
- **[Build System & CI/CD](#10.3)** — Cross-platform compilation, GitHub Actions, and deployment pipelines.
- **[Development Environment Setup](#10.4)** — Local setup for C++, Qt, and Python.
- **[Python Contributor Guide](#10.5)** — Organizing scripts, `PythonRunner` patterns, and AI agent extension.

## Contribution Philosophy: The Scope Gate

Fincept Terminal employs a strict **Scope Gate** policy to maintain architectural integrity and prevent "churn" (unsolicited formatting or minor wording changes). Every Pull Request must link to a maintainer-approved issue [[.github/CONTRIBUTING.md:23-31]]().

### Issue Labeling Requirements
Before writing code, developers must claim or open an issue and wait for one of the following labels to be applied by a maintainer:
- `good-first-issue`: Newcomer-friendly, pre-approved.
- `help-wanted`: Open for external contribution.
- `scope:approved`: Approach agreed upon with a maintainer.

PRs against issues without these labels are automatically flagged by the `PR Scope Gate` workflow and closed after 7 days [[.github/CONTRIBUTING.md:31]]().

**Sources:** [[.github/CONTRIBUTING.md:1-31]](), [[.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md:7-15]](), [[.github/ISSUE_TEMPLATE/feature_request.md:9-13]]()

## Technology Stack & Architecture

The application is structured as a native C++20 application with a multi-process Python bridge, managing approximately 342,000 lines of C++ and over 1,400 Python scripts [[docs/ARCHITECTURE.md:17-19]]().

| Component | Technology | Role |
|-----------|------------|------|
| **Core Framework** | Qt 6.8.3 EXACT | UI, Networking (HTTP/WS), and Sql (SQLite) [[docs/CONTRIBUTING.md:41-44]]() |
| **Language** | C++20 | MSVC 19.38 / GCC 12.3 / Apple Clang 15.0 [[docs/CONTRIBUTING.md:40]]() |
| **Build System** | CMake 3.27.7+ | Cross-platform build with Ninja 1.11.1 [[docs/CONTRIBUTING.md:48]]() |
| **Python Runtime** | Python 3.11.9 | Analytics, AI Agents, and Data Fetchers [[docs/CONTRIBUTING.md:45]]() |
| **Persistence** | SQLite | 26 typed repositories via `BaseRepository<T>` [[docs/ARCHITECTURE.md:23]]() |

### Natural Language to Code Entity Space: Application Core

**Title: Application Entry and Component Interaction**

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserStart["User starts Terminal"]
        ScreenNav["User switches Screens"]
        DataUpdate["Data arrives in UI"]
    end

    subgraph "Code Entity Space (C++)"
        Main["main.cpp"]
        MW["MainWindow"]
        DSR["DockScreenRouter"]
        DH["DataHub"]
        PR["PythonRunner"]
        Repo["BaseRepository"]
    end

    UserStart --> Main
    Main --> MW
    MW --> DSR
    ScreenNav --> DSR
    DSR -- "lazy_load" --> Screen["BaseWidget/IStatefulScreen"]
    DataUpdate -- "subscribe()" --> DH
    Screen -- "run()" --> PR
    PR -- "publish()" --> DH
    DH -- "notify" --> Screen
    Screen -- "persist" --> Repo
```

**Sources:** [[docs/ARCHITECTURE.md:31-70]](), [[docs/CONTRIBUTING.md:141-158]](), [[docs/PYTHON_CONTRIBUTOR_GUIDE.md:83-99]]()

## Development Workflows

### Python Integration
Python powers over 100 scripts including 34 Analytics modules and 80+ data fetchers [[docs/PYTHON_CONTRIBUTOR_GUIDE.md:3-4]](). C++ invokes these scripts via the `PythonRunner` singleton.

**Title: Python Execution Flow**

```mermaid
graph LR
    subgraph "C++ Entity Space"
        Service["DataService"]
        Runner["PythonRunner::instance()"]
    end

    subgraph "Python Entity Space"
        Script["scripts/Analytics/..."]
        Standard["fincept_output_standard.py"]
    end

    Service -- "run(script_path, args)" --> Runner
    Runner -- "QProcess spawn" --> Script
    Script -- "JSON stdout" --> Standard
    Standard -- "TOKEN:DATA" --> Runner
    Runner -- "callback/signal" --> Service
```

**Sources:** [[docs/PYTHON_CONTRIBUTOR_GUIDE.md:83-109]](), [[.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md:48-49]]()

### Build & CI/CD
The build pipeline utilizes GitHub Actions to verify cross-platform compatibility. Automated scripts `setup.sh` (Linux/macOS) and `setup.bat` (Windows) are provided to enforce pinned toolchain versions [[setup.sh:12-17]](), [[docs/CONTRIBUTING.md:71-78]]().

| Pipeline | Trigger | Output |
|----------|---------|--------|
| `build-cpp.yml` | Pull Request | Compilation verification & Linting [[.github/CONTRIBUTING.md:47]]() |
| `release.yml` | Version Tag (`v*`) | `.exe` (Windows), `.run` (Linux), `.dmg` (macOS) [[updates.json:1-27]]() |

**Sources:** [[setup.sh:1-43]](), [[.github/CONTRIBUTING.md:45-48]](), [[updates.json:1-27]]()

## Code Quality & Guardrails

To ensure terminal stability, all contributors must adhere to these "Golden Rules" found in the PR checklist [[.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md:43-53]]():

1. **No UI Thread Blocking**: Never call blocking functions (like `waitForFinished()`) on the main thread [[.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md:46]]().
2. **DataHub Discipline**: Respect rules D1–D5 when touching data flow to prevent flooding the message bus [[.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md:51]]().
3. **Python Execution**: Use `PythonRunner::instance().run()` instead of raw `QProcess` [[.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md:48]]().
4. **Lifecycle Management**: Start/Stop timers and network polls in `showEvent()` and `hideEvent()` [[.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md:47]]().
5. **No Python print()**: Use `logger.info` or `logger.warning` in scripts to ensure proper C++ log integration [[.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md:49]]().

**Sources:** [[.github/PULL_REQUEST_TEMPLATE/pull_request_for_terminal.md:43-53]](), [[.github/CONTRIBUTING.md:35-43]]()

---

