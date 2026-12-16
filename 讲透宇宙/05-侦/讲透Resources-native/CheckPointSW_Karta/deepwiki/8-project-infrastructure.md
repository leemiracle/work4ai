<!-- source: DeepWiki mcp.deepwiki.com · repo CheckPointSW/Karta · page 8 Project Infrastructure · fetched 2026-11-16 -->

# Project Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [setup.py](setup.py)

</details>



## Purpose and Scope

The Project Infrastructure subsystem governs the packaging, distribution, automated testing, code style enforcement, and documentation generation for the Karta codebase. Distribution and dependencies are defined via `[setup.py:1-25]()`, ensuring compatibility with Python 3 and modern IDA Pro environments. Automated checks, validation scripts, and documentation engines maintain code hygiene and user guides across releases.

As this is a parent page, high-level summaries are provided below. For deep technical details, consult the respective child pages:
- For testing procedures and CI pipelines, see [Testing & CI](#8.1).
- For documentation configuration and Sphinx building, see [Documentation Build](#8.2).

```mermaid
graph TD
    A["Project Infrastructure"] --> B["Testing & CI"]
    A --> C["Documentation Build"]
    B --> D["setup.py"]
    B --> E["CONTRIBUTING.md"]
    C --> F["docs/conf.py"]
    C --> G["docs/index.rst"]
```
Sources: [setup.py:1-25](), [docs/conf.py:41-83](), [docs/index.rst:6-40](), [CONTRIBUTING.md:30-43]()

---

## Infrastructure Architecture Mapping

The following diagram bridges natural language descriptions of the infrastructure components to their concrete implementation files and configuration entities within the repository.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Pkg["Python Package Setup"]
        Lint["Style & Docstring Linters"]
        CI["Continuous Integration"]
        Docs["Sphinx Documentation"]
    end

    subgraph "Code Entity Space"
        SP["setup.py"]
        TP["tests.py"]
        FL["flake8 src"]
        DC["docs/conf.py"]
        DR["docs/index.rst"]
    end

    Pkg --> SP
    Lint --> TP
    Lint --> FL
    CI --> TP
    Docs --> DC
    Docs --> DR
```
Sources: [setup.py:1-25](), [docs/conf.py:41-83](), [docs/index.rst:6-40](), [CONTRIBUTING.md:30-43]()

---

## 8.1 Testing & CI

Karta relies on a structured validation workflow combining local utility scripts and automated continuous integration services. Code style and docstring formatting standards are enforced using `pydocstyle` and `flake8` as outlined in `[CONTRIBUTING.md:30-43]()`. Package dependencies and metadata required for installation and testing are specified in `[setup.py:19-24]`.

For complete details on execution scripts, configuration files, and pipeline definitions, see [Testing & CI](#8.1).

Sources: [setup.py:19-24](), [CONTRIBUTING.md:30-43]()

---

## 8.2 Documentation Build

Documentation for Karta is generated using Sphinx and hosted on ReadTheDocs, referencing the master document structure defined in `[docs/index.rst:6-40]()`. The build environment is configured via `[docs/conf.py:41-83]()`, applying the `sphinx_rtd_theme` layout and parsing Markdown files via `recommonmark`.

For detailed information on writing guidelines, Sphinx extensions, and build commands, see [Documentation Build](#8.2).

Sources: [docs/conf.py:41-83](), [docs/index.rst:6-40]()

---

