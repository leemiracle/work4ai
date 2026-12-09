<!-- source: DeepWiki mcp.deepwiki.com · repo data-privacy-stack/presidio · page 9 Documentation Infrastructure · fetched 2026-11-28 -->

# Documentation Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.gitignore](.gitignore)
- [docs/NOTICE](docs/NOTICE)
- [docs/api.md](docs/api.md)
- [docs/assets/before-after.png](docs/assets/before-after.png)
- [docs/assets/findings.png](docs/assets/findings.png)
- [docs/assets/ocr-example.png](docs/assets/ocr-example.png)
- [docs/community.md](docs/community.md)
- [docs/evaluation/index.md](docs/evaluation/index.md)
- [docs/requirements-docs.txt](docs/requirements-docs.txt)
- [docs/samples/index.md](docs/samples/index.md)
- [docs/samples/python/batch_processing.ipynb](docs/samples/python/batch_processing.ipynb)
- [docs/samples/python/customizing_presidio_analyzer.ipynb](docs/samples/python/customizing_presidio_analyzer.ipynb)
- [docs/samples/python/getting_entity_values.ipynb](docs/samples/python/getting_entity_values.ipynb)
- [docs/stylesheets/extra.css](docs/stylesheets/extra.css)
- [mkdocs.yml](mkdocs.yml)
- [overrides/main.html](overrides/main.html)
- [scripts/zensical_build.py](scripts/zensical_build.py)

</details>



The Presidio documentation infrastructure provides a robust and integrated publishing pipeline designed to serve both high-level users and core developers. It bridges static Markdown guides, executable Jupyter notebooks, auto-generated Python API references, and interactive REST documentation into a cohesive site built with **Zensical** (the successor to Material for MkDocs) [docs/requirements-docs.txt:1-13](), `scripts/zensical_build.py:1-46]().

## Build and Deployment Pipeline

The documentation site is compiled through a multi-stage pre-processing pipeline managed by `scripts/zensical_build.py`. Because the Zensical rendering engine does not natively execute external MkDocs plugins, Presidio employs a pre-processor to convert Jupyter notebooks (`*.ipynb`) into standard Markdown files (`*.md`) before building [scripts/zensical_build.py:1-18]().

### The Zensical Build Process
The build pipeline performs the following staging steps:
1. **Staging Mirror**: Mirrors the `docs/` directory into a temporary `.zensical-build/` staging directory [scripts/zensical_build.py:64-68]().
2. **Notebook Conversion**: Scans `mkdocs.yml` for referenced Jupyter notebooks and invokes `nbconvert` to translate them into Markdown pages [scripts/zensical_build.py:92-159]().
3. **Link Rewriting**: Rewrites internal links pointing to `.ipynb` files to reference `.md` destinations so that users browse rendered pages rather than downloading raw source files [scripts/zensical_build.py:165-183]().
4. **Config Generation**: Emits a generated `zensical.yml` configuration targeting the staged tree [scripts/zensical_build.py:61-62]().

### Documentation Build Architecture
The diagram below illustrates the flow from source assets through the pre-processing stage to the final deployment target.

```mermaid
graph TD
    subgraph "Natural Language Space"
        MK["mkdocs.yml"]
        MD_DOCS["docs/*.md"]
        NB_SAMPLES["docs/samples/*.ipynb"]
    end

    subgraph "Code Entity Space (scripts/zensical_build.py)"
        STAGE[".zensical-build/docs/"]
        NBCONV["nbconvert"]
        REWRITE["Link Rewriter"]
    end

    subgraph "Deployment Target"
        ZEN["Zensical Build Engine"]
        GHP["GitHub Pages"]
    end

    MK -->|Defines Nav| STAGE
    MD_DOCS -->|Mirror| STAGE
    NB_SAMPLES -->|Input| NBCONV
    NBCONV -->|Markdown Output| STAGE
    STAGE --> REWRITE
    REWRITE --> ZEN
    ZEN --> GHP
```
**Sources:** `scripts/zensical_build.py:60-183()`, `mkdocs.yml:1-125()`

---

## Python API Reference Generation

Presidio generates technical Python API references automatically from module docstrings using `mkdocstrings-python` [docs/requirements-docs.txt:15-15](). This guarantees that documentation for core packages remains strictly synchronized with the underlying codebase implementation.

The API reference covers the primary Presidio modules:
* **Presidio Analyzer Python API**: Documented under `api/analyzer_python.md` [mkdocs.yml:76-76]().
* **Presidio Anonymizer Python API**: Documented under `api/anonymizer_python.md` [mkdocs.yml:77-77]().
* **Presidio Image Redactor Python API**: Documented under `api/image_redactor_python.md` [mkdocs.yml:78-78]().
* **Presidio Structured Python API**: Documented under `api/structured_python.md` [mkdocs.yml:79-79]().

---

## Tutorials and Sample Notebooks

Presidio provides an extensive collection of tutorials and sample notebooks covering text de-identification, custom recognizers, image redacting, and batch processing [docs/samples/index.md:1-46](). Because these samples originate as Jupyter notebooks, a custom UI override (`overrides/main.html`) injects download actions allowing users to retrieve the raw notebooks directly from the rendered site [overrides/main.html:136-141]().

For a complete index and walkthrough of the learning curriculum, see [Tutorials and Sample Notebooks](#9.1).

---

## REST API Reference

In addition to the Python SDK documentation, Presidio provides an interactive OpenAPI-driven REST API reference [mkdocs.yml:80-80](). The specification is defined in `api-docs.yml` and rendered using ReDoc via an HTML wrapper at `docs/api-docs/api-docs.html` [mkdocs.yml:80-80]().

For endpoint details, request/response schemas, and integration guides, see [REST API Reference](#9.2).

---

## Visual Identity and Theme Architecture

The documentation styling is governed by custom CSS overrides (`docs/stylesheets/extra.css`) and layout templates (`overrides/main.html`). The visual identity utilizes *Plus Jakarta Sans* for headers and *Inter* for body text, centered around a violet and navy brand palette [docs/stylesheets/extra.css:8-35](). Additionally, Microsoft Clarity tracking and consent banner logic are integrated directly into the base template headers [overrides/main.html:9-132]().

### Documentation Concept Mapping
The following diagram maps high-level documentation domains to their corresponding code entities and configuration files.

```mermaid
graph LR
    subgraph "Natural Language Space"
        TUT["Tutorials & Guides"]
        API_REF["Python API Reference"]
        REST_API["REST Documentation"]
    end

    subgraph "Code Entity Space"
        NAV_CONF["mkdocs.yml:nav"]
        DOCSTRINGS["mkdocstrings-python"]
        REDOC_HTML["docs/api-docs/api-docs.html"]
        NB_FILES["docs/samples/*.ipynb"]
    end

    TUT --> NAV_CONF
    TUT --> NB_FILES
    API_REF --> DOCSTRINGS
    REST_API --> REDOC_HTML
```
**Sources:** `mkdocs.yml:1-125()`, `docs/requirements-docs.txt:1-24()`, `docs/samples/index.md:1-47()`

---
**Sources:**
* [scripts/zensical_build.py:1-183]()
* [mkdocs.yml:1-125]()
* [docs/requirements-docs.txt:1-24]()
* [overrides/main.html:1-144]()
* [docs/stylesheets/extra.css:1-128]()
* [docs/samples/index.md:1-46]()

---

