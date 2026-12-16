<!-- source: DeepWiki mcp.deepwiki.com · repo QoderAI/better-harness · page 4 Harness Inspector · fetched 2026-11-13 -->

# Harness Inspector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/docs/concepts/harness-inspector.md](docs/docs/concepts/harness-inspector.md)
- [docs/i18n/zh-Hans/code.json](docs/i18n/zh-Hans/code.json)
- [docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/concepts/harness-inspector.md](docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/concepts/harness-inspector.md)
- [docs/specs/2026-08-14-inspector-qoder-dialogue-normalization.md](docs/specs/2026-08-14-inspector-qoder-dialogue-normalization.md)
- [docs/specs/2026-08-14-inspector-zero-argument-quickstart.md](docs/specs/2026-08-14-inspector-zero-argument-quickstart.md)
- [docs/src/pages/inspector/index.js](docs/src/pages/inspector/index.js)
- [docs/src/pages/inspector/inspector.module.css](docs/src/pages/inspector/inspector.module.css)
- [package.json](package.json)
- [qwen-extension.json](qwen-extension.json)
- [scripts/commit-session-link/git-facts.mjs](scripts/commit-session-link/git-facts.mjs)
- [scripts/harness-inspector/cli.mjs](scripts/harness-inspector/cli.mjs)
- [scripts/session-analysis/platforms/qoder.mjs](scripts/session-analysis/platforms/qoder.mjs)
- [test/cli/better-harness-cli.test.mjs](test/cli/better-harness-cli.test.mjs)
- [test/reporting/harness-inspector.test.mjs](test/reporting/harness-inspector.test.mjs)
- [test/sessions/commit-session-link.test.mjs](test/sessions/commit-session-link.test.mjs)

</details>



The **Harness Inspector** is a local, read-only delivery provenance workbench. It serves as a technical bridge between product intent (the "Why"), coding-agent activity (the "How"), and Git outcomes (the "What"). By correlating these disparate data sources into a self-contained HTML report, it allows engineers to audit the **Agent Work Loop** without treating correlation as definitive proof of authorship.

The Inspector answers three core questions:
1. What product intent, sessions, tool calls, and commits are visible within a specific window?
2. Why are two objects related, and how strong is the evidence supporting that link?
3. What information is missing or unsuitable for a stronger conclusion?

### Architecture Overview

The Inspector follows a strict **Collect → Normalize → Correlate → Render** pipeline. It is designed to be privacy-safe, ensuring that raw tool payloads, credentials, and absolute system paths never leave the local environment.

#### Data Flow & Space Bridge
The following diagram illustrates how the Inspector bridges **Natural Language Space** (Requirements/Prompts) to **Code Entity Space** (Commits/Files).

**Inspector Correlation Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        FT["Feature Tree (.md)"]
        UP["User Prompts"]
    end

    subgraph "Normalization Logic"
        SA["scripts/session-analysis/"]
        NM["NormalizedToolActivityV1"]
    end

    subgraph "Code Entity Space"
        GC["Git Commits"]
        RP["Repository Paths"]
        EC["Entire Checkpoints"]
    end

    FT -- "Explicit Link" --> UP
    UP -- "Observed Activity" --> SA
    SA -- "Classification" --> NM
    NM -- "Path Overlap" --> RP
    GC -- "Commit Event" --> RP
    EC -- "State Capture" --> GC
    
    RP -- "Correlation Engine" --> WB["Inspector Workbench (HTML)"]
```
**Sources:** [docs/concepts/harness-inspector.md:20-41](), [scripts/harness-inspector/cli.mjs:170-205]()

---

### Core Components & Child Pages

The Inspector's functionality is divided into several specialized modules, each documented in detail on its respective child page.

#### [4.1 Inspector CLI & Evidence Pipeline](#)
The primary entry point is the `better-harness inspector` command. It supports a zero-argument quickstart that scans the last 30 days of activity. The pipeline discovers evidence across multiple platforms (Claude Code, Codex, Qoder, etc.) and produces a portable `inspector.html` artifact.
*   **Key File:** `scripts/harness-inspector/cli.mjs` [scripts/harness-inspector/cli.mjs:24-52]()
*   **Default Output:** `.qoder/better-harness-runs/harness-inspector/inspector.html` [scripts/harness-inspector/cli.mjs:189-195]()

#### [4.2 Commit-Session Correlation Engine](#)
This engine determines the relationship strength between coding sessions and Git history. It uses a confidence ranking system (Explicit > High > Medium > Low) based on factors like time overlap, repository path matches, and explicit metadata trailers.
*   **Key Files:** `scripts/commit-session-link/correlate.mjs`, `git-facts.mjs`, `tool-activity.mjs` [test/reporting/harness-inspector.test.mjs:136-178]()

#### [4.3 Inspector Report Model & Feature Tree](#)
Defines the `HarnessInspectorReportV1` schema and the logic for parsing the Capability Tree. It handles the normalization of user prompts, the binding of prompts to turns, and the redaction of sensitive data before the report is generated.
*   **Key File:** `scripts/harness-inspector/report-model.mjs` [scripts/harness-inspector/cli.mjs:19-22]()

#### [4.4 Inspector Workbench UI](#)
The interactive HTML interface features a three-lane layout: User Prompts, Agent Activity, and Commits/Files. It includes a **Session Replay** mode that advances through retained evidence without rerunning tools or mutating the repository.
*   **Key Files:** `workbench.js`, `workbench.html`, `workbench.css` [docs/concepts/harness-inspector.md:42-54]()

#### [4.5 Inspector Demo & Public Site](#)
Covers the deterministic demo used for documentation and the public-facing landing page at `/inspector/`. This allows users to explore the workbench capabilities using fictional sample data.
*   **Key File:** `docs/src/pages/inspector/index.js` [docs/src/pages/inspector/index.js:9-44]()

---

### Evidence Vocabulary

The Inspector distinguishes between different levels of evidence to avoid overstating AI impact.

| Label | Definition | What it Supports |
| :--- | :--- | :--- |
| **Explicit** | Direct metadata or reviewed reference. | Verified links between a Story and a Session. |
| **Observed** | Shared repository-relative paths. | Judgment of relevance between activity and commits. |
| **Candidate** | Structural or timing-based suggestion. | Useful associations requiring human confirmation. |
| **Contextual** | Nearby history (date/path). | Explaining the delivery window context. |

**Sources:** [docs/concepts/harness-inspector.md:55-66](), [docs/i18n/zh-Hans/code.json:98-109]()

### Quickstart Command

To generate a private, read-only report for your current repository:

```bash
npx @qoder-ai/better-harness inspector
```
This command performs a bounded scan (default 200 commits, 100 sessions) and opens the result in your default browser.

**Sources:** [CHANGELOG.md:10-13](), [package.json:78-79](), [scripts/harness-inspector/cli.mjs:79-94]()

---

