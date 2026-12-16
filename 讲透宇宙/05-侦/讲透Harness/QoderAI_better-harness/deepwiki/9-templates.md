<!-- source: DeepWiki mcp.deepwiki.com · repo QoderAI/better-harness · page 9 Templates · fetched 2026-11-13 -->

# Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/specs/2026-07-28-codex-report-actions.md](docs/specs/2026-07-28-codex-report-actions.md)
- [docs/specs/2026-07-30-html-finding-fix-callback.md](docs/specs/2026-07-30-html-finding-fix-callback.md)
- [docs/specs/2026-07-30-routing-workbuddy-host.md](docs/specs/2026-07-30-routing-workbuddy-host.md)
- [docs/specs/2026-08-01-html-usage-activity-date-alignment.md](docs/specs/2026-08-01-html-usage-activity-date-alignment.md)
- [docs/specs/2026-08-11-codex-long-session-tool-traces.md](docs/specs/2026-08-11-codex-long-session-tool-traces.md)
- [scripts/harness-analysis/renderers/html-interactions.mjs](scripts/harness-analysis/renderers/html-interactions.mjs)
- [scripts/harness-analysis/renderers/html.mjs](scripts/harness-analysis/renderers/html.mjs)
- [templates/reporting/html-visual.md](templates/reporting/html-visual.md)
- [templates/reporting/routing.md](templates/reporting/routing.md)

</details>



The `templates/` directory defines the visual and structural contracts for all generated reports within the Better Harness ecosystem. It separates the **structure** of the report (what sections exist and what data they contain) from the **style** (the visual persona and formatting directives).

This separation allows the `scripts/harness-analysis/` capability to render findings into multiple formats—such as portable HTML, Qoder Canvas, or Markdown—while applying distinct analytical "lenses" (e.g., an Executive Dashboard vs. an Engineering Diagnosis) without altering the underlying data contract [templates/reporting/routing.md:1-5]().

### Template Architecture

The template system is governed by two primary sub-directories:

| Component | Location | Role |
| :--- | :--- | :--- |
| **Reporting** | `templates/reporting/` | Defines the physical structure, output routes, and field roles for the findings [templates/reporting/routing.md:7-13](). |
| **Style** | `templates/style/` | Defines the visual "grammar" and analytical persona used during rendering [templates/reporting/routing.md:12](). |

The following diagram illustrates how the rendering logic bridges these templates to produce final artifacts:

**Report Rendering Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space (Directives)"
        STYLE_MD["templates/style/*.md (Visual Style)"]
        STRUCT_MD["templates/reporting/report-structure.md (Skeleton)"]
    end

    subgraph "Code Entity Space (Execution)"
        FINDINGS_JSON["findings.json (Data)"]
        ROUTING_GATE["templates/reporting/routing.md (Logic)"]
        HTML_RENDERER["scripts/harness-analysis/renderers/html.mjs"]
    end

    FINDINGS_JSON --> HTML_RENDERER
    ROUTING_GATE --> HTML_RENDERER
    STYLE_MD --> HTML_RENDERER
    STRUCT_MD --> HTML_RENDERER

    HTML_RENDERER --> OUTPUT_HTML["report.html (Self-contained)"]
    HTML_RENDERER --> OUTPUT_MD["report.md (Markdown)"]
```
Sources: [templates/reporting/routing.md:7-13](), [templates/reporting/html-visual.md:1-9](), [scripts/harness-analysis/renderers/html.mjs:1-5]()

---

## 9.1 Reporting Templates
The reporting templates define the "contract" for what a Better Harness report is. This includes the mandatory Markdown sections, the JSON schema for findings, and the logic for selecting output formats based on the host environment (e.g., Claude Code, Codex, Qoder, or Cursor).

Key components include:
*   **Output Routing**: A switchboard that selects report structure and mode. For example, Claude Code and Codex are routed to the Portable HTML route [templates/reporting/routing.md:28-34]().
*   **HTML Visuals**: Defines the `report.html` contract, ensuring it remains self-contained with zero remote assets or network calls [templates/reporting/html-visual.md:35-45]().
*   **Interactive Data**: The `html-interactions.mjs` module provides local "Copy AI Fix" functionality, allowing users to transport findings back to the coding agent without a host bridge [scripts/harness-analysis/renderers/html-interactions.mjs:118-136]().

For details on how data is structured and routed, see **[Reporting Templates](#9.1)**.

Sources: [templates/reporting/routing.md:1-34](), [templates/reporting/html-visual.md:1-50](), [scripts/harness-analysis/renderers/html-interactions.mjs:1-136]()

---

## 9.2 Style Templates
Style templates provide the visual and analytical "persona" for the report. Unlike reporting templates, which define structure, style templates use a **directive-only grammar** to influence how the AI emphasizes certain findings.

The style system supports eight distinct personas, including:
*   **Engineering Diagnosis**: Focused on technical debt and implementation risks.
*   **Executive Dashboard**: High-level summaries of software fluency and delivery impact.
*   **Audit Scorecard**: Strict adherence to the Agent Work Loop scoring rules.
*   **Transformation Playbook**: Focused on organizational change and maturity.

The selected style file (e.g., `templates/style/analyst.md`) owns the visual grammar, while the physical renderer (e.g., `html.mjs`) handles the implementation of that grammar into specific formats like SVG charts or finding cards [templates/reporting/html-visual.md:7-9](), [templates/reporting/routing.md:12]().

For details on the visual styles and their grammars, see **[Style Templates](#9.2)**.

Sources: [templates/reporting/routing.md:12](), [templates/reporting/html-visual.md:7-9](), [scripts/harness-analysis/renderers/html.mjs:128-143]()

---

