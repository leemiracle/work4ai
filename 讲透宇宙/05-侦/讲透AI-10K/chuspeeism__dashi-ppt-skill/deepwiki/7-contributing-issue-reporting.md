<!-- source: DeepWiki mcp.deepwiki.com · repo chuspeeism/dashi-ppt-skill · page 7 Contributing & Issue Reporting · fetched 2026-11-19 -->

# Contributing & Issue Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)

</details>



This section outlines the protocols for reporting bugs and proposing enhancements to the `dashi-ppt-skill` codebase. To maintain high-quality issue tracking for a project that spans multiple AI agent environments and complex rendering pipelines, we utilize structured GitHub issue templates and a stage-based triage model.

The contribution process is designed to capture the specific state of the "Double-Loop" workflow (interaction between the AI agent and the local skill environment) to ensure issues can be reproduced across different operating systems and agent implementations.

## Issue Reporting Overview

All issues are categorized at the point of entry to facilitate rapid triage. The project uses a stage-based pipeline model to identify where in the generation-to-export lifecycle a failure occurred.

### Stage-Based Triage
When reporting an issue, contributors must identify the specific stage of the failure. This helps maintainers determine if the bug lies in the agent's goal construction, the React SSR rendering, or the Playwright-based export engine.

| Stage | Scope | Key Code Entities |
| :--- | :--- | :--- |
| **Installation** | NPM/npx setup and dependency resolution. | `install.mjs` |
| **Generation** | AI agent writing `goal.json` or rendering the initial HTML. | `render-goal-deck.jsx` |
| **Preview** | Local HTTPS server or browser-side runtime errors. | `start-preview-server.mjs` |
| **Export** | Failures during PDF or PPTX conversion. | `export-pptx.mjs` |

**Sources:** [ .github/ISSUE_TEMPLATE/bug_report.yml:8-15 ]()

### Localhost Enforcement
A common failure point for export issues is the security context of the browser. The project enforces a **Localhost Requirement** for all export-related bug reports. Issues occurring when an HTML file is opened via the `file://` protocol (double-clicking the file) are generally rejected, as the export engine requires the `http://127.0.0.1` context to handle asset loading and authentication flows correctly.

**Sources:** [ .github/ISSUE_TEMPLATE/bug_report.yml:47-51 ]()

## Bug Reporting Process

Bug reports are handled through a structured form that requires specific environmental data. This is critical because the skill behaves differently depending on the host Agent (e.g., Claude Code vs. Codex) and the OS.

For a detailed breakdown of the validation rules and diagnostic data requirements, see **[Bug Report Template](#7.1)**.

### Diagnostic Data Sources
A complete bug report should include data from three primary sources:
1.  **Terminal Output:** Errors from the `npx` command or the local preview server.
2.  **Browser Console:** Red error logs (F12) from the deck preview interface.
3.  **Skill Version:** The "Current Version" string found in `SKILL.md`.

**Sources:** [ .github/ISSUE_TEMPLATE/bug_report.yml:29-31 ](), [ .github/ISSUE_TEMPLATE/bug_report.yml:40-43 ]()

## Feature Requests

We follow a **Problem-First** approach to feature requests. Instead of proposing a specific technical solution immediately, contributors are encouraged to describe the scenario and the pain point they are experiencing.

For details on the bilingual interface and enhancement labeling, see **[Feature Request Template](#7.2)**.

**Sources:** [ .github/ISSUE_TEMPLATE/feature_request.yml:8-11 ]()

## System Interaction Mapping

The following diagram maps the issue reporting stages to the specific code entities responsible for those operations, bridging the "Natural Language Space" of the issue templates to the "Code Entity Space."

### Issue Stage to Code Entity Mapping
```mermaid
graph TD
    subgraph "Issue Template Stages"
        S1["'安装/更新 skill'"]
        S2["'生成 PPT'"]
        S3["'浏览器内编辑/预览'"]
        S4["'导出 PDF/PPTX'"]
    end

    subgraph "Code Entity Space"
        E1["install.mjs"]
        E2["render-goal-deck.jsx"]
        E3["start-preview-server.mjs"]
        E4["export-pptx.mjs"]
        E5["client-runtime.jsx"]
    end

    S1 --> E1
    S2 --> E2
    S3 --> E3
    S3 --> E5
    S4 --> E4
```
**Sources:** [ .github/ISSUE_TEMPLATE/bug_report.yml:8-15 ]()

### Diagnostic Data Flow
```mermaid
graph LR
    subgraph "User Environment"
        T["Terminal Output"]
        BC["Browser Console (F12)"]
        SM["SKILL.md Version"]
    end

    subgraph "GitHub Issue Template"
        L["id: logs"]
        V["id: version"]
    end

    T --> L
    BC --> L
    SM --> V
```
**Sources:** [ .github/ISSUE_TEMPLATE/bug_report.yml:26-43 ]()

---
- **[Bug Report Template](#7.1)** — Detailed field validation and diagnostic requirements.
- **[Feature Request Template](#7.2)** — Guidelines for proposing new themes and functionality.

---

