<!-- source: DeepWiki mcp.deepwiki.com · repo mindsdb/mindshub · page 6 Documentation Site · fetched 2026-11-19 -->

# Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs.json](docs/docs.json)
- [docs/index.html](docs/index.html)
- [docs/setup.html](docs/setup.html)
- [docs/use-cases.html](docs/use-cases.html)

</details>



The `docs/` directory contains the source for the static documentation site that serves as the primary technical reference for the MindsHub / Minds Cowork platform. This site is architected to provide both a conceptual overview of the platform and a deep technical reference for developers and contributors.

The documentation is served as a static HTML site and is automatically deployed via GitHub Actions to GitHub Pages.

### Documentation Architecture

The documentation system is composed of four primary HTML entry points and a central navigation manifest.

| Component | File Path | Role |
| :--- | :--- | :--- |
| **Landing Page** | `docs/index.html` | High-level introduction and entry point. |
| **Setup Guide** | `docs/setup.html` | Installation instructions for Desktop, Docker, and Source. |
| **API Reference** | `docs/api.html` | Documentation for the REST API and resource models. |
| **Use Cases** | `docs/use-cases.html` | Practical applications and persona-based workflows. |
| **Nav Manifest** | `docs/docs.json` | The central schema for site structure and pillars. |

#### Documentation Site Structure
The following diagram illustrates how the static assets and the navigation manifest relate to the deployment workflow.

```mermaid
graph TD
    subgraph "Source (Code Entity Space)"
        [docs/index.html] --> [Static Assets]
        [docs/setup.html] --> [Static Assets]
        [docs/api.html] --> [Static Assets]
        [docs/docs.json] --> [Nav Manifest]
    end

    subgraph "CI/CD Pipeline"
        [deploy_docs.yml] -- "Triggers on push to docs/**" --> [GitHub Actions]
        [GitHub Actions] -- "Uses" --> [upload-pages-artifact]
        [upload-pages-artifact] -- "Deploys to" --> [GitHub Pages]
    end

    subgraph "Natural Language Space"
        [GitHub Pages] --> "Public Documentation Site"
    end
```
**Sources:**
- [docs/index.html:1-19]()
- [docs/setup.html:1-19]()
- [docs/api.html:1-19]() (referenced in file list)
- [docs/docs.json:1-11]()

---

### The MindsDB Platform Pillars

The documentation follows the MindsDB platform taxonomy, organizing information into three functional pillars defined in the navigation manifest:

1.  **Connect**: Focuses on data handlers and application integrations (e.g., Binance, HubSpot, GitHub) [docs/docs.json:61-114]().
2.  **Unify**: Covers how disparate data sources and AI models are brought together into a single interface.
3.  **Respond**: Details the output mechanisms, including agents, automation, and SDK interactions.

The `docs.json` file uses a schema compatible with modern documentation engines to define these tabs and their nested groups [docs/docs.json:1-15]().

For a deep-dive into the taxonomy, handler categories, and the extension framework, see **[MindsDB Platform Documentation Structure (docs.json)](#6.1)**.

---

### CI/CD and Deployment

The documentation site is automatically synchronized with the `main` branch. The deployment process is handled by a specialized GitHub Actions workflow that manages permissions and concurrency to ensure a stable hosting environment on GitHub Pages.

**Key Workflow Characteristics:**
- **Trigger**: Any push to the `main` branch that modifies files within the `docs/` directory.
- **Actions**: Utilizes `actions/deploy-pages` to publish the static build.

For details on the workflow configuration and deployment permissions, see **[Docs CI/CD: GitHub Pages Deployment](#6.2)**.

---

### Documentation Pillars to Code Mapping

This diagram maps the high-level documentation pillars to the specific integration categories found in the navigation manifest.

```mermaid
graph LR
    subgraph "Natural Language Space"
        "Connect Pillar"
        "Unify Pillar"
        "Respond Pillar"
    end

    subgraph "Code Entity Space (docs.json)"
        "Connect Pillar" --> [integrations/app-integrations]
        "Connect Pillar" --> [integrations/data-integrations]
        "Unify Pillar" --> [sql/project]
        "Unify Pillar" --> [mindsdb-fqe]
        "Respond Pillar" --> [mindsdb-sdk]
        "Respond Pillar" --> [agents/overview]
    end
```
**Sources:**
- [docs/docs.json:77-115]()
- [docs/docs.json:117-160]()
- [docs/docs.json:52-67]()

---

### Related Pages
- [MindsDB Platform Documentation Structure (docs.json)](#6.1) — Detailed breakdown of the `docs.json` manifest and the Connect/Unify/Respond taxonomy.
- [Docs CI/CD: GitHub Pages Deployment](#6.2) — Technical details of the `deploy_docs.yml` workflow and the deployment pipeline.

---

