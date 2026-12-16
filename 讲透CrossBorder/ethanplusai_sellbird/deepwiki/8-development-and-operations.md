<!-- source: DeepWiki mcp.deepwiki.com · repo ethanplusai/sellbird · page 8 Development and Operations · fetched 2026-11-17 -->

# Development and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This page provides a high-level overview of the testing infrastructure, packaging configuration, containerization, continuous integration (CI), and developer operations for the Sellbird codebase. Sellbird is built as a modular local-first application using standard Python packaging tools (`pyproject.toml`) [pyproject.toml:1-69]() and container runtimes. 

For deep technical details, implementation specifics, and execution steps, refer to the respective child pages:
- [Testing Strategy](#8.1)
- [Packaging, Docker and CI](#8.2)
- [Contributing and Project Docs](#8.3)

---

## 8.1 Testing Strategy

The test suite relies on `pytest` and `pytest-asyncio` [pyproject.toml:43-46]() to validate asynchronous agent loops, database models, and client handlers without hitting live external endpoints. Test fixtures, mock state, and specialized harnesses—such as a fake Codex transport—isolate unit tests from network calls and state leakage. 

For details on test layout, conftest fixtures, and key test areas, see [Testing Strategy](#8.1).

```mermaid
graph TD
    A["UserTestRun"] --> B["pytest"]
    B --> C["pytest-asyncio"]
    C --> D["conftest.py"]
    D --> E["FakeCodexHarness"]
    D --> F["AsyncClientFixtures"]

    subgraph "Code Entity Space"
        B
        C
        D
        E
        F
    end

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Testing architecture linking test runners to async harnesses.*

Sources: `pyproject.toml:43-46`

---

## 8.2 Packaging, Docker and CI

Sellbird packages its Python modules, scripts, and static web dashboard assets via `setuptools` defined in `pyproject.toml` [pyproject.toml:1-69](), with production and container installations mirrored in `requirements.txt` [requirements.txt:1-19](). Continuous integration pipelines automate testing, linting, and container builds across multiple operating systems.

For details on packaging layout, Dockerfiles, compose setups, and GitHub workflows, see [Packaging, Docker and CI](#8.2).

```mermaid
graph TD
    A["BuildSource"] --> B["pyproject.toml"]
    B --> C["setuptools.build_meta"]
    A --> D["requirements.txt"]
    D --> E["Dockerfile"]
    B --> F["GitHubWorkflows"]

    subgraph "Code Entity Space"
        B
        C
        D
        E
        F
    end

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Packaging specifications and CI build pipeline components.*

Sources: `pyproject.toml:1-70`, `requirements.txt:1-20`

---

## 8.3 Contributing and Project Docs

Collaboration standards, issue templates, documentation structures, and diagnostic troubleshooting scripts guide contributors through the development life cycle. These resources ensure consistent code quality, proper license compliance, and structured contribution pathways.

For contribution guidelines, licensing details, documentation layouts, and troubleshooting commands, see [Contributing and Project Docs](#8.3).

Sources: `pyproject.toml:8-12`

---

