<!-- source: DeepWiki mcp.deepwiki.com · repo fivetran/great_expectations · page 10 Documentation Infrastructure · fetched 2026-11-19 -->

# Documentation Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/teams.yml](.github/teams.yml)
- [.github/workflows/README.md](.github/workflows/README.md)
- [docs/docusaurus/docs/components/_data.jsx](docs/docusaurus/docs/components/_data.jsx)
- [docs/docusaurus/docs/components/examples_under_test.py](docs/docusaurus/docs/components/examples_under_test.py)
- [docs/docusaurus/docs/oss/changelog.md](docs/docusaurus/docs/oss/changelog.md)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/distribution.md](docs/docusaurus/docs/reference/learn/data_quality_use_cases/distribution.md)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/dq_use_cases_lp.md](docs/docusaurus/docs/reference/learn/data_quality_use_cases/dq_use_cases_lp.md)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/freshness.md](docs/docusaurus/docs/reference/learn/data_quality_use_cases/freshness.md)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/integrity.md](docs/docusaurus/docs/reference/learn/data_quality_use_cases/integrity.md)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/missingness.md](docs/docusaurus/docs/reference/learn/data_quality_use_cases/missingness.md)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/schema.md](docs/docusaurus/docs/reference/learn/data_quality_use_cases/schema.md)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/uniqueness.md](docs/docusaurus/docs/reference/learn/data_quality_use_cases/uniqueness.md)
- [docs/docusaurus/docs/reference/learn/data_quality_use_cases/volume.md](docs/docusaurus/docs/reference/learn/data_quality_use_cases/volume.md)
- [docs/docusaurus/docusaurus.config.js](docs/docusaurus/docusaurus.config.js)
- [docs/docusaurus/sidebars.js](docs/docusaurus/sidebars.js)
- [docs/docusaurus/static/_redirects](docs/docusaurus/static/_redirects)
- [docs/docusaurus/versioned_docs/version-0.18/components/_data.jsx](docs/docusaurus/versioned_docs/version-0.18/components/_data.jsx)
- [docs/sphinx_api_docs_source/public_api_excludes.py](docs/sphinx_api_docs_source/public_api_excludes.py)
- [docs/sphinx_api_docs_source/public_api_missing_threshold.py](docs/sphinx_api_docs_source/public_api_missing_threshold.py)
- [great_expectations/deployment_version](great_expectations/deployment_version)
- [scripts/cleanup/__init__.py](scripts/cleanup/__init__.py)

</details>



The Documentation Infrastructure for Great Expectations (GX) is a multi-layered system designed to provide high-quality, versioned, and verified technical guidance. It consists of a user-facing Docusaurus site, a formal Sphinx-based API reference, and a validation pipeline that ensures code snippets in the documentation remain functional and accurate against the current codebase.

## Documentation Ecosystem Overview

The documentation system bridges the gap between high-level conceptual guides and the low-level Python API. The infrastructure is managed through three primary subsystems:

| Subsystem | Technology | Primary Purpose |
| :--- | :--- | :--- |
| **User Documentation** | [Docusaurus](https://docusaurus.io/) | Conceptual guides, tutorials, and use-case references. |
| **API Reference** | [Sphinx](https://www.sphinx-doc.org/) | Technical reference for classes, methods, and the `@public_api`. |
| **Validation Pipeline** | Pytest / Custom Scripts | Testing documentation snippets to prevent "docs rot". |

### System Integration Diagram
The following diagram illustrates how the documentation sources are processed and validated.

**Documentation Build & Validation Flow**
```mermaid
graph TD
    subgraph "Source Content"
        MD["Markdown Docs (.md)"]
        PY_SNIP["Python Snippets (.py)"]
        CODE["GX Source Code"]
    end

    subgraph "Processing Engines"
        Docusaurus["Docusaurus Engine"]
        Sphinx["Sphinx / build_sphinx_api_docs.py"]
        SnippetValidator["validate_docs_snippets.py"]
    end

    subgraph "Output Artifacts"
        WebSite["docs.greatexpectations.io"]
        API_Ref["API Reference Section"]
        CI_Report["CI Snippet Status"]
    end

    MD --> Docusaurus
    PY_SNIP --> SnippetValidator
    PY_SNIP -- "remark-named-snippets" --> Docusaurus
    CODE -- "@public_api decorator" --> Sphinx
    Sphinx --> Docusaurus
    SnippetValidator --> CI_Report
    Docusaurus --> WebSite
    WebSite --> API_Ref
```
**Sources:** [docs/docusaurus/docusaurus.config.js:1-100](), [docs/docusaurus/docs/components/examples_under_test.py:1-20]()

---

## Docusaurus Site and Content Structure
The primary documentation site is built with Docusaurus, serving as the hub for all user-facing content. It utilizes a versioning system to support legacy releases (e.g., v0.17 and v0.18) while maintaining the current `gx-core` focus.

Key components include:
*   **Navigation:** Managed via `sidebars.js`, which defines the structure for "GX Core", "Learn", and "GX API" sections [docs/docusaurus/sidebars.js:1-204]().
*   **Plugins:** Integration with Algolia for search, PostHog for analytics, and Sentry for error tracking [docs/docusaurus/docusaurus.config.js:22-66]().
*   **Dynamic Data:** Versioning and environment variables (like `min_python`) are injected via React components [docs/docusaurus/docs/components/_data.jsx:1-5]().

For details, see **[Docusaurus Site and Content Structure](#10.1)**.

---

## Sphinx API Reference and Public API Governance
The API reference is generated from the source code docstrings using Sphinx. A strict governance model is enforced via the `@public_api` decorator to distinguish stable interfaces from internal utilities.

The build process involves:
*   **Public API Reporting:** Scripts like `public_api_report.py` track which methods are exposed [docs/sphinx_api_docs_source/public_api_missing_threshold.py:1-11]().
*   **Exclusion Logic:** `public_api_excludes.py` filters out internal Fluent interfaces and Marshmallow boilerplate to keep the reference clean [docs/sphinx_api_docs_source/public_api_excludes.py:15-35]().

For details, see **[Sphinx API Reference and Public API Governance](#10.2)**.

---

## Documentation Validation and Snippet Testing
To ensure that the code examples provided in the documentation actually work, GX employs a "snippets under test" architecture.

**Code-to-Docs Association Diagram**
```mermaid
graph LR
    subgraph "Code Entity Space"
        ITF["IntegrationTestFixture"]
        BED["BackendDependencies"]
        EUT["examples_under_test.py"]
    end

    subgraph "Natural Language Space"
        SNIP_TAG["# <snippet_name>"]
        DOC_PAGE["Markdown Guide"]
    end

    EUT -- "references" --> ITF
    ITF -- "requires" --> BED
    ITF -- "validates" --> SNIP_TAG
    SNIP_TAG -- "embedded in" --> DOC_PAGE
```

Key validation mechanisms:
*   **Registry:** `examples_under_test.py` maps documentation scripts to `IntegrationTestFixture` objects for CI execution [docs/docusaurus/docs/components/examples_under_test.py:11-40]().
*   **Snippet Injection:** The `remark-named-snippets` plugin pulls tagged code blocks directly into Markdown files [docs/docusaurus/docusaurus.config.js:3-3]().
*   **CI Enforcement:** The `docs-snippets` job runs these fixtures against various backends (PostgreSQL, Spark, etc.) to verify correctness [docs/docusaurus/docs/components/examples_under_test.py:31-38]().

For details, see **[Documentation Validation and Snippet Testing](#10.3)**.

---

## Use Case Reference Pages
A significant portion of the "Learn" section is dedicated to Data Quality use cases, providing standardized patterns for common validation tasks:
*   **Schema Validation:** Ensuring structural integrity [docs/docusaurus/docs/reference/learn/data_quality_use_cases/schema.md:6-17]().
*   **Missingness:** Managing null values and intermittent data gaps [docs/docusaurus/docs/reference/learn/data_quality_use_cases/missingness.md:6-10]().
*   **Other Dimensions:** Coverage for Volume, Distribution, Freshness, Integrity, and Uniqueness.

**Sources:**
* [docs/docusaurus/docusaurus.config.js:1-200]()
* [docs/docusaurus/sidebars.js:151-204]()
* [docs/docusaurus/docs/components/examples_under_test.py:1-100]()
* [docs/sphinx_api_docs_source/public_api_missing_threshold.py:1-50]()
* [docs/sphinx_api_docs_source/public_api_excludes.py:1-50]()

---

