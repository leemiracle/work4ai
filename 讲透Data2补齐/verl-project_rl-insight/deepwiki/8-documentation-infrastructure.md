<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/rl-insight · page 8 Documentation Infrastructure · fetched 2026-11-22 -->

# Documentation Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yaml](.readthedocs.yaml)
- [docs/index.rst](docs/index.rst)
- [docs/monitor/metric-name-catalog.md](docs/monitor/metric-name-catalog.md)
- [docs/requirements-docs.txt](docs/requirements-docs.txt)

</details>



## Purpose and Scope

The RL-Insight documentation infrastructure is designed to provide high-quality, searchable, and automated technical references. It utilizes **Sphinx** as the primary documentation engine, leveraging **MyST-Parser** to support Markdown content alongside traditional reStructuredText (RST). The documentation is automatically built and hosted via **Read the Docs**, ensuring that the latest architectural changes and API updates are always accessible to the community.

This is a parent page providing a high-level overview of the documentation stack. For detailed technical configurations and directory trees, refer to the child pages:
*   [Sphinx Configuration and Build](#8.1)
*   [Documentation Content Structure](#8.2)

---

### System Architecture: Documentation Flow

The following diagram illustrates how the documentation is synthesized from source files, configuration, and the codebase itself, bridging natural language specifications with code entities.

**Documentation Synthesis and Hosting Pipeline**
```mermaid
graph TD
    subgraph "Natural_Language_and_Structure"
        MD[""docs/monitor/quick_start.md""]
        RST[""docs/index.rst""]
    end

    subgraph "Code_Entity_Space"
        PY[""rl_insight/""]
        DOCSTRINGS["Google_Style_Docstrings"]
    end

    subgraph "Build_Engine"
        CONF[""docs/conf.py""]
        SPHINX["Sphinx_Builder"]
        EXT_AD["sphinx.ext.autodoc"]
        EXT_MYST["myst_parser"]
        EXT_NAP["sphinx.ext.napoleon"]
    end

    subgraph "Deployment_Infrastructure"
        RTD_YAML["".readthedocs.yaml""]
        RTD_HOST["Read_the_Docs_Ubuntu_24.04"]
        REQ[""docs/requirements-docs.txt""]
    end

    MD --> EXT_MYST
    RST --> SPHINX
    PY --> EXT_AD
    DOCSTRINGS --> EXT_NAP
    EXT_MYST --> SPHINX
    EXT_AD --> SPHINX
    EXT_NAP --> SPHINX
    CONF --> SPHINX
    REQ --> RTD_HOST
    SPHINX --> RTD_HOST
    RTD_YAML --> RTD_HOST
```
Sources: `[.readthedocs.yaml:1-24]`, `[docs/index.rst:17-38]`, `[docs/requirements-docs.txt:1-5]`

---

### Core Components

#### 1. Sphinx Configuration (`docs/conf.py`)
The configuration file defines the behavior of the documentation builder. Key settings include:
*   **Theme:** Uses `sphinx_rtd_theme` for the classic Read the Docs appearance.
*   **Extensions:** Integrates `autodoc` and `autosummary` for automatic API generation, `napoleon` for parsing Google-style docstrings, and `myst_parser` for Markdown support.
*   **Source Mapping:** Configures Sphinx to recognize both `.rst` and `.md` files as valid source types via `source_suffix`.
*   **Math Support:** Enables `dollarmath` and `amsmath` via `myst_enable_extensions`.

For details, see [Sphinx Configuration and Build](#8.1).

#### 2. Build Environment (`.readthedocs.yaml`)
The project specifies a modern build environment to ensure compatibility with the latest Python features:
*   **OS:** Ubuntu 24.04 `[.readthedocs.yaml:9-9]()`.
*   **Python:** Version 3.13 `[.readthedocs.yaml:11-11]()`.
*   **Dependencies:** Documentation-specific requirements are isolated in `docs/requirements-docs.txt` `[.readthedocs.yaml:22-22]()`, which includes `sphinx`, `myst_parser`, `sphinx-markdown-tables`, and `sphinx-rtd-theme` `[docs/requirements-docs.txt:1-5]()`.

For details, see [Sphinx Configuration and Build](#8.1).

#### 3. Content Hierarchy (`docs/index.rst`)
The documentation is organized into logical sections via `toctree` directives:
*   **Monitor:** Covers `Getting Started`, `Instrumentation`, `Operations`, and `Hardware Monitoring` `[docs/index.rst:17-24]()`.
*   **Framework Integrations:** Covers framework specific guides such as `verl` and `verl-omni` `[docs/index.rst:25-32]()`.
*   **Tuning Guides:** Includes asynchronous training and multimodal model tuning tutorials `[docs/index.rst:32-38]()`.

For details, see [Documentation Content Structure](#8.2).

Sources: `[.readthedocs.yaml:1-24]`, `[docs/requirements-docs.txt:1-5]`, `[docs/index.rst:17-38]`

---

### Documentation Infrastructure Map

The table below maps documentation requirements to the specific infrastructure entities and code symbols responsible for them.

| Requirement | Entity / Extension | Configuration Field |
| :--- | :--- | :--- |
| **API Auto-generation** | `sphinx.ext.autodoc` | `extensions` |
| **Markdown Support** | `myst_parser` | `extensions` |
| **Google Docstrings** | `sphinx.ext.napoleon` | `napoleon_google_docstring` |
| **Build Dependencies** | `pip install` | `docs/requirements-docs.txt` `[docs/requirements-docs.txt:1-5]()` |
| **Environment Config** | Read the Docs YAML | `version: 2` `[.readthedocs.yaml:5-5]()` |
| **Entry Point** | `master_doc` | `"index"` |

Sources: `[.readthedocs.yaml:1-24]`, `[docs/requirements-docs.txt:1-5]`, `[docs/index.rst:17-38]`

---

### File Hierarchy to Documentation Mapping

This diagram maps the physical file structure in `docs/` to the logical sections rendered in the documentation.

**Documentation Content Mapping**
```mermaid
graph LR
    subgraph "Physical_Files"
        INDEX[""docs/index.rst""]
        MON_QUICK[""docs/monitor/quick_start.md""]
        HW_INDEX[""docs/monitor/hardware/index.md""]
        CPU_EN[""docs/monitor/hardware/cpu_monitoring_en.md""]
        NPU_ZH[""docs/monitor/hardware/npu_monitoring_zh.md""]
    end

    subgraph "Logical_Sections"
        MON_SEC[""Monitor_Section""]
        HW_SEC[""Hardware_Monitoring""]
    end

    INDEX -- "toctree" --> MON_SEC
    MON_SEC -- "sub-toctree" --> HW_SEC

    MON_QUICK -.-> MON_SEC
    HW_INDEX -.-> HW_SEC
    CPU_EN -.-> HW_SEC
    NPU_ZH -.-> HW_SEC
```
Sources: `[docs/index.rst:17-32]`

---

### Related Child Pages

*   **[Sphinx Configuration and Build](#8.1)**
    Details `docs/conf.py` settings including `html_theme` (`sphinx_rtd_theme`), extensions (`autodoc`, `napoleon`, `myst_parser`), and the `.readthedocs.yaml` pipeline that imports modules for automated API documentation.

*   **[Documentation Content Structure](#8.2)**
    Maps the `docs/` directory including the `index.rst` `toctree` hierarchy (Monitor and Recipe sections), hardware monitoring guides in `docs/monitor/hardware/`, and the developer guide references.

Sources: `[docs/index.rst:1-44]`, `[.readthedocs.yaml:1-24]`, `[docs/requirements-docs.txt:1-5]`

---

