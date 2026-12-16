<!-- source: DeepWiki mcp.deepwiki.com · repo Tracer-Cloud/opensre · page 11 Documentation Site & Daily Updates · fetched 2026-11-19 -->

# Documentation Site & Daily Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [docs/custom.css](docs/custom.css)
- [docs/daily-updates/2026-04-28.mdx](docs/daily-updates/2026-04-28.mdx)
- [docs/daily-updates/2026-04-29.mdx](docs/daily-updates/2026-04-29.mdx)
- [docs/daily-updates/2026-04-30.mdx](docs/daily-updates/2026-04-30.mdx)
- [docs/daily-updates/2026-05-01.mdx](docs/daily-updates/2026-05-01.mdx)
- [docs/daily-updates/2026-05-02.mdx](docs/daily-updates/2026-05-02.mdx)
- [docs/daily-updates/2026-05-03.mdx](docs/daily-updates/2026-05-03.mdx)
- [docs/daily-updates/2026-05-04.mdx](docs/daily-updates/2026-05-04.mdx)
- [docs/daily-updates/2026-05-05.mdx](docs/daily-updates/2026-05-05.mdx)
- [docs/daily-updates/overview.mdx](docs/daily-updates/overview.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/index.mdx](docs/index.mdx)
- [docs/sidebar.css](docs/sidebar.css)
- [tests/tools/test_telemetry.py](tests/tools/test_telemetry.py)
- [tools/registry_discovery.py](tools/registry_discovery.py)

</details>



This section describes the OpenSRE documentation ecosystem, which consists of a Mintlify-powered public documentation site and an automated pipeline that generates daily engineering changelogs directly from GitHub activity. The documentation serves as the primary resource for onboarding, integration guides, and tracking the project's rapid development pace.

## Documentation Site Structure

The OpenSRE documentation is built using **Mintlify**, which consumes MDX files and a central configuration file to generate a structured, searchable site. The navigation hierarchy and site-wide settings are managed in `docs/docs.json` [docs/docs.json:1-209]().

### Key Components
*   **Navigation Hierarchy**: Defined in the `navigation` block of `docs/docs.json`, organizing content into logical tabs such as "Welcome", "Get started", "CI/CD", "Using the shell", "Run it anywhere", "Platform", and "Integrations" [docs/docs.json:29-209]().
*   **Styling**: Custom CSS files like `sidebar.css` [docs/sidebar.css:1-167]() and `custom.css` [docs/custom.css:1-246]() are used to override Mintlify's default styles, ensuring consistent branding and typography across the site [docs/docs.json:15-19]().
*   **Integration Guides**: Pages are categorized under "Integrations" for various services, including "Monitoring", "Incidents", "Cloud", "Code and CI", "Collaboration", and "Messaging" [docs/docs.json:106-209]().
*   **Assets and Snippets**: The documentation includes assets like images (e.g., `/images/onboarding-ci-analysis-report.png` [docs/index.mdx:49-49]()) and code snippets to illustrate usage (e.g., `curl -fsSL https://install.opensre.com | bash -s -- -dc` [docs/index.mdx:42-42]()).

For details, see [Documentation Site Structure](#11.1).

### Documentation Configuration Overview
The following diagram illustrates how the `docs.json` file structures the documentation site, linking to various content and styling assets.

**Diagram: Documentation Site Configuration**
```mermaid
graph TD
    A[("docs/docs.json")] --> B{"Theme: mint"}
    A --> C{"Name: OpenSRE Documentation"}
    A --> D{"Styles"}
    D --> D1["/sidebar.css"]
    D --> D2["/custom.css"]
    A --> E{"Scripts"}
    E --> E1["/toc-actions.js"]
    E --> E2["https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"]
    E --> E3["/radar-chart.js"]
    A --> F{"Navigation Groups"}
    F --> F1["Welcome"]
    F --> F2["Get started"]
    F --> F3["CI/CD"]
    F --> F4["Using the shell"]
    F --> F5["Run it anywhere"]
    F --> F6["Platform"]
    F --> F7["Integrations"]
    F7 --> F7a["Monitoring"]
    F7 --> F7b["Incidents"]
    F7 --> F7c["Cloud"]
    F7 --> F7d["Code and CI"]
    F7 --> F7e["Collaboration"]
    F7 --> F7f["Messaging"]
```
Sources: [docs/docs.json:1-209](), [docs/custom.css:1-246](), [docs/sidebar.css:1-167]()

---

## Daily Update Generation Pipeline

OpenSRE maintains a high-velocity engineering log through an automated pipeline that scans merged pull requests and generates MDX-formatted daily updates. This ensures the community and maintainers have a clear view of shipped features and bug fixes without manual intervention.

### Pipeline Execution
The pipeline is orchestrated by a GitHub Action (typically `daily-update.yml`). It runs on a cron schedule, targeting the previous calendar day in London time (`Europe/London`) [docs/daily-updates/overview.mdx:6-6](). The `Generator version` and `UTC window` are included in the metadata of each generated update [docs/daily-updates/2026-05-05.mdx:44-46]().

### Core Logic
The generation process transforms raw GitHub PR data into structured engineering highlights:
1.  **PR Scanning**: The pipeline identifies PRs merged within the last 24 hours, such as `feat(integrations): support Cursor Agent CLI as non-interactive LLM backend` [docs/daily-updates/2026-05-05.mdx:12-12]().
2.  **Highlight Extraction**: Key changes are summarized, including the author and contributors, and categorized by type (e.g., `feat`, `fix`, `chore`, `test`, `docs`) [docs/daily-updates/2026-05-05.mdx:10-31]().
3.  **Source Pull Requests**: Each highlight is linked back to its original GitHub pull request, providing direct access to the code changes and discussion (e.g., `[#1291](https://github.com/Tracer-Cloud/opensre/pull/1291)`) [docs/daily-updates/2026-05-05.mdx:35-49]().

### Output Format
Updates are saved to `docs/daily-updates/` as MDX files. Each file contains:
*   **Highlights**: A summary of significant features, fixes, and chores [docs/daily-updates/2026-05-05.mdx:10-31]().
*   **Archive Index**: A central `overview.mdx` file serves as the navigation hub for historical updates, providing links to specific dates [docs/daily-updates/overview.mdx:19-50]().

For details, see [Daily Update Generation Pipeline](#11.2).

### Daily Update Data Flow
The following diagram illustrates how raw GitHub activity is transformed into structured documentation.

**Diagram: PR Activity to MDX Generation**
```mermaid
graph TD
    subgraph "GitHub"
        PRs[("Pull Requests Merged")]
        GH_API["GitHub REST API"]
    end

    subgraph "Automated Pipeline"
        PR_Scanner["Scan Merged PRs"]
        Highlight_Extractor["Extract Highlights & Metadata"]
        MDX_Formatter["Format as MDX"]
    end

    subgraph "Documentation Site"
        Daily_MDX["docs/daily-updates/YYYY-MM-DD.mdx"]
        Overview_Index["docs/daily-updates/overview.mdx"]
    end

    PRs --> GH_API
    GH_API --> PR_Scanner
    PR_Scanner --> Highlight_Extractor
    Highlight_Extractor --> MDX_Formatter
    MDX_Formatter --> Daily_MDX
    Daily_MDX --> Overview_Index
```
Sources: [docs/daily-updates/overview.mdx:1-51](), [docs/daily-updates/2026-05-05.mdx:1-49](), [docs/daily-updates/2026-05-04.mdx:1-45](), [docs/daily-updates/2026-05-03.mdx:1-48](), [docs/daily-updates/2026-05-02.mdx:1-44]()

---

