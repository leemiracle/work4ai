<!-- source: DeepWiki mcp.deepwiki.com · repo dagster-io/dagster · page 10 Documentation and Public API · fetched 2026-11-19 -->

# Documentation and Public API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/.yarn/releases/yarn-4.14.1.cjs](docs/.yarn/releases/yarn-4.14.1.cjs)
- [docs/.yarnrc.yml](docs/.yarnrc.yml)
- [docs/Makefile](docs/Makefile)
- [docs/README.md](docs/README.md)
- [docs/dagsterVersions.json](docs/dagsterVersions.json)
- [docs/docs/about/changelog.md](docs/docs/about/changelog.md)
- [docs/docs/about/data-portability.md](docs/docs/about/data-portability.md)
- [docs/docs/guides/test/asset-checks.md](docs/docs/guides/test/asset-checks.md)
- [docs/docs/integrations/libraries/jupyter/using-notebooks-with-dagster.md](docs/docs/integrations/libraries/jupyter/using-notebooks-with-dagster.md)
- [docs/docs/intro.md](docs/docs/intro.md)
- [docs/docs/tags.yml](docs/docs/tags.yml)
- [docs/docusaurus.config.ts](docs/docusaurus.config.ts)
- [docs/package.json](docs/package.json)
- [docs/scripts/build-api-docs.sh](docs/scripts/build-api-docs.sh)
- [docs/scripts/build-kinds-tags.sh](docs/scripts/build-kinds-tags.sh)
- [docs/sphinx/Makefile](docs/sphinx/Makefile)
- [docs/sphinx/_ext/dagster-sphinx/dagster_sphinx/__init__.py](docs/sphinx/_ext/dagster-sphinx/dagster_sphinx/__init__.py)
- [docs/sphinx/_ext/dagster-sphinx/dagster_sphinx/configurable.py](docs/sphinx/_ext/dagster-sphinx/dagster_sphinx/configurable.py)
- [docs/sphinx/_ext/dagster-sphinx/dagster_sphinx/docstring_flags.py](docs/sphinx/_ext/dagster-sphinx/dagster_sphinx/docstring_flags.py)
- [docs/sphinx/_ext/dagster-sphinx/tox.ini](docs/sphinx/_ext/dagster-sphinx/tox.ini)
- [docs/sphinx/_ext/sphinx-mdx-builder/README.md](docs/sphinx/_ext/sphinx-mdx-builder/README.md)
- [docs/sphinx/_ext/sphinx-mdx-builder/sphinxcontrib/mdxbuilder/__init__.py](docs/sphinx/_ext/sphinx-mdx-builder/sphinxcontrib/mdxbuilder/__init__.py)
- [docs/sphinx/_ext/sphinx-mdx-builder/sphinxcontrib/mdxbuilder/builders/mdx.py](docs/sphinx/_ext/sphinx-mdx-builder/sphinxcontrib/mdxbuilder/builders/mdx.py)
- [docs/sphinx/_ext/sphinx-mdx-builder/sphinxcontrib/mdxbuilder/writers/mdx.py](docs/sphinx/_ext/sphinx-mdx-builder/sphinxcontrib/mdxbuilder/writers/mdx.py)
- [docs/sphinx/conf.py](docs/sphinx/conf.py)
- [docs/sphinx/index.rst](docs/sphinx/index.rst)
- [docs/src/clientModules/disableSlashSearch.js](docs/src/clientModules/disableSlashSearch.js)
- [docs/src/components/Cards.tsx](docs/src/components/Cards.tsx)
- [docs/src/components/Changelog.tsx](docs/src/components/Changelog.tsx)
- [docs/src/components/CodeReferenceLink.tsx](docs/src/components/CodeReferenceLink.tsx)
- [docs/src/components/PackageInstall.tsx](docs/src/components/PackageInstall.tsx)
- [docs/src/components/WideContent.tsx](docs/src/components/WideContent.tsx)
- [docs/src/plugins/llms-txt/index.ts](docs/src/plugins/llms-txt/index.ts)
- [docs/src/plugins/sidebar-scroll-into-view/index.js](docs/src/plugins/sidebar-scroll-into-view/index.js)
- [docs/src/styles/custom.scss](docs/src/styles/custom.scss)
- [docs/src/theme/DocCard/index.tsx](docs/src/theme/DocCard/index.tsx)
- [docs/src/theme/DocCard/styles.module.css](docs/src/theme/DocCard/styles.module.css)
- [docs/src/theme/DocCardList/index.tsx](docs/src/theme/DocCardList/index.tsx)
- [docs/src/theme/MDXComponents.tsx](docs/src/theme/MDXComponents.tsx)
- [docs/tox.ini](docs/tox.ini)
- [docs/yarn.lock](docs/yarn.lock)
- [examples/docs_projects/project_ask_ai_dagster/src/project_ask_ai_dagster/defs/ingestion.py](examples/docs_projects/project_ask_ai_dagster/src/project_ask_ai_dagster/defs/ingestion.py)
- [examples/docs_projects/project_dbt/src/project_dbt/defs/assets/metrics.py](examples/docs_projects/project_dbt/src/project_dbt/defs/assets/metrics.py)
- [examples/docs_projects/project_etl_tutorial/dashboard/package-lock.json](examples/docs_projects/project_etl_tutorial/dashboard/package-lock.json)
- [examples/docs_projects/project_etl_tutorial/dashboard/package.json](examples/docs_projects/project_etl_tutorial/dashboard/package.json)
- [js_modules/.yarnrc.yml](js_modules/.yarnrc.yml)

</details>



This page describes how Dagster's documentation is generated, maintained, and deployed, as well as how the public API surface is defined and managed. It covers the dual documentation system (Docusaurus for the site frontend and Sphinx for API references), the public API export mechanism in `dagster/__init__.py`, and the versioning system that communicates changes to users.

For information about package structure and development infrastructure, see [Repository Structure and Packages](#1.2). For CI/CD and build system details, see [Build and Package Management](#9.1).

---

## Public API Surface

Dagster's public API is explicitly defined through the `python_modules/dagster/dagster/__init__.py` module, which serves as the single source of truth for what is considered "public" and subject to semantic versioning guarantees. The module carefully controls which symbols are exported to ensure static analyzers correctly identify the intended API surface.

### Export Mechanism and Guidelines

The public API follows strict import formatting rules defined in the file header [python_modules/dagster/dagster/__init__.py:4-37]().

```mermaid
graph TD
    subgraph "Import Standards in dagster/__init__.py"
        RedundantAlias["'from dagster.foo import X as X'"]
        DirectImport["Import from defining module (not container)"]
        NoTransitive["Avoid intermediate private imports"]
    end

    subgraph "Code Entity Space"
        Asset["@asset decorator"]
        Job["@job decorator"]
        Config["Config class"]
        Instance["DagsterInstance"]
    end

    RedundantAlias -->|"Exposes symbol to static analyzers"| Asset
    DirectImport -->|"Prevents linter errors (e.g. pyright)"| Job
    NoTransitive -->|"Ensures clean dependency chain"| Config

    Asset --- AssetDef["dagster._core.definitions.assets.definition.asset_decorator"]
    Job --- JobDef["dagster._core.definitions.decorators.job_decorator"]
    Config --- ConfigDef["dagster._config.pythonic_config"]
```
**Diagram: Public API Export Standards**

Key rules documented in the module:
1. **Redundant alias form** (`from ... import X as X`): This is preferred over `__all__` because it explicitly marks symbols as public for static analyzers like Pyright [python_modules/dagster/dagster/__init__.py:11-15]().
2. **Import from definition site**: Imports target the module where a symbol is actually defined, rather than a container module, to avoid triggering linter errors regarding private imports [python_modules/dagster/dagster/__init__.py:16-36]().

### Core API Categories

The public API is organized into functional categories, re-exporting symbols from internal `_core` and `_config` modules:

| Category | Key Symbols | Definition Source |
| :--- | :--- | :--- |
| **Assets** | `@asset`, `AssetSpec`, `AssetSelection` | `dagster._core.definitions.*` |
| **Jobs & Ops** | `@job`, `@op`, `OpExecutionContext` | `dagster._core.definitions.*` |
| **Resources** | `ConfigurableResource`, `ResourceDefinition` | `dagster._config.pythonic_config` |
| **Config** | `Config`, `Field`, `EnvVar`, `Shape` | `dagster._config.*` |
| **Execution** | `DagsterInstance`, `execute_job`, `materialize` | `dagster._core.execution.*` |

Sources: [python_modules/dagster/dagster/__init__.py:40-537]()

For details on API stability and specific exported symbols, see [Public API Surface](#10.2).

---

## Documentation System

Dagster uses a dual-engine approach: **Docusaurus** for the high-level user interface, guides, and tutorials, and **Sphinx** for deep API reference generation from Python docstrings.

### Documentation Architecture

The documentation build process is orchestrated through `tox` [docs/tox.ini:1-5]() and the `build-api-docs.sh` script [docs/scripts/build-api-docs.sh:1-62]().

```mermaid
graph TB
    subgraph "Source Space"
        Docstrings["Python Docstrings<br/>(dagster._core, etc.)"]
        MDXFiles["Manual Guides<br/>(docs/docs/**/*.mdx)"]
        RSTFiles["Sphinx RST Sources<br/>(docs/sphinx/sections/**/*.rst)"]
    end

    subgraph "Processing Space"
        Sphinx["Sphinx Engine<br/>(docs/sphinx/conf.py)"]
        MdxBuilder["MdxWriter / MdxTranslator<br/>(docs/sphinx/_ext/sphinx-mdx-builder/...)"]
        Docusaurus["Docusaurus Engine<br/>(docs/docusaurus.config.ts)"]
    end

    subgraph "Output Space"
        API_MDX["Generated API MDX<br/>(docs/api/dagster/*.mdx)"]
        StaticSite["docs.dagster.io"]
    end

    Docstrings --> Sphinx
    RSTFiles --> Sphinx
    Sphinx --> MdxBuilder
    MdxBuilder --> API_MDX
    API_MDX --> Docusaurus
    MDXFiles --> Docusaurus
    Docusaurus --> StaticSite
```
**Diagram: Documentation Build Pipeline**

### Build and Configuration
- **Sphinx**: Generates MDX files for the API section using a custom `mdxbuilder` [docs/sphinx/conf.py:70-71](). It uses `autodoc` to introspect Python modules and `napoleon` for Google-style docstrings [docs/sphinx/conf.py:54-61]().
- **Docusaurus**: Handles the main site structure, search (Algolia/Lunr), and versioning [docs/docusaurus.config.ts:9-49]().
- **Versioning**: Historical versions are tracked in `docs/dagsterVersions.json` [docs/dagsterVersions.json:1-5]() and presented via a dropdown in the UI [docs/docusaurus.config.ts:145-164]().

### Specialized Documentation Outputs
- **LLM Support**: The `llms-txt-plugin` generates `/llms.txt` and `/llms-full.txt` to facilitate AI-assisted development [docs/src/plugins/llms-txt/index.ts:1-83]().
- **API MDX Generation**: The `MdxTranslator` in `mdxbuilder` handles the conversion of Sphinx's internal document tree into MDX files suitable for Docusaurus [docs/sphinx/_ext/sphinx-mdx-builder/sphinxcontrib/mdxbuilder/writers/mdx.py:143-205]().

Sources: [docs/tox.ini:28-45](), [docs/docusaurus.config.ts:1-193](), [docs/sphinx/conf.py:1-163](), [docs/scripts/build-api-docs.sh:1-62](), [docs/sphinx/_ext/sphinx-mdx-builder/sphinxcontrib/mdxbuilder/writers/mdx.py:143-205]()

For details, see [Documentation System](#10.1).

---

## Migration and Versioning

Dagster communicates changes to its users through a structured release process and clear migration paths.

### Release Tracking
- **Changelog**: The `CHANGES.md` file (referenced in [docs/docs/about/changelog.md:1-14]()) provides a history of new features and bugfixes.
- **Migration Guides**: Breaking changes and required database schema updates are documented in `MIGRATION.md`.
- **Data Portability**: Dagster provides specific guidance on exporting customer data (CSV, JSON, Parquet) in accordance with portability laws [docs/docs/about/data-portability.md:1-34]().

### Versioning Scheme
Dagster follows semantic versioning across its packages. The `dagsterVersions.json` file maintains links to archived documentation for major releases like 1.11, 1.10, and 1.9 [docs/dagsterVersions.json:1-5](). Docusaurus is configured to show these versions in the navigation bar [docs/docusaurus.config.ts:145-164]().

Sources: [docs/docs/about/changelog.md:1-14](), [docs/docs/about/data-portability.md:1-58](), [docs/dagsterVersions.json:1-5](), [docs/docusaurus.config.ts:145-164]()

For details, see [Migration and Versioning](#10.3).

---

