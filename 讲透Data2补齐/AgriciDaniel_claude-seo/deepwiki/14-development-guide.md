<!-- source: DeepWiki mcp.deepwiki.com · repo AgriciDaniel/claude-seo · page 14 Development Guide · fetched 2026-11-22 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/v2.yml](.github/workflows/v2.yml)
- [.github/workflows/windows-smoke.yml](.github/workflows/windows-smoke.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [pyproject.toml](pyproject.toml)
- [scripts/google_report.py](scripts/google_report.py)
- [tests/test_contributors.py](tests/test_contributors.py)
- [tests/test_google_report_full_audit.py](tests/test_google_report_full_audit.py)
- [uv.lock](uv.lock)

</details>



**Purpose**: This page provides technical documentation for developers who need to work with, extend, or contribute to the claude-seo system. It covers development environment setup, dependency management, the validation hook system, code organization patterns, and extension points.

**Scope**: This document focuses on the developer-facing aspects of the codebase—dependency management, validation infrastructure, file organization, and contribution patterns. For usage documentation of individual SEO analysis commands, see [Command Reference](#3). For architectural patterns and data flow, see [System Architecture](#4).

---

## Development Environment Requirements

### Python Runtime

The claude-seo system requires **Python 3.11 or higher** [pyproject.toml:5](). All skills and validation hooks are written in Python and depend on the packages defined in `requirements.txt`.

### Core Dependencies

The system uses several primary dependencies with security-conscious version bounds. For a detailed breakdown of version pinning rationale and CVE fix tracking, see [Dependencies and Security Policy](#14.1).

**Installation**:

```bash
pip install -r requirements.txt
```

### CI/CD and Linting

The project uses GitHub Actions for continuous integration. The `lint` job performs syntax checks on Python scripts using `py_compile` [.github/workflows/ci.yml:24-28](). The `test` job executes the `pytest` suite after installing the full dependency set to match the runtime contract [.github/workflows/ci.yml:55-63](). A `secret-scan` job also runs to detect leaked credentials using high-signal patterns [.github/workflows/ci.yml:74-96]().

**Sources**: [.github/workflows/ci.yml:1-97](), [requirements.txt:1-27](), [pyproject.toml:1-23]()

---

## Code Organization and File Structure

The claude-seo system follows a hierarchical skill-based architecture. The plugin ships 25 sub-skills and 18 sub-agents.

**File Structure Diagram**: Skill and Script Organization

```mermaid
graph TB
    subgraph "Root: claude-seo/"
        ROOT_SKILL["skills/seo/SKILL.md<br/>Main orchestrator"]
        SCRIPTS["scripts/<br/>Python execution scripts"]
        AGENTS["agents/<br/>Specialized sub-agents"]
        HOOKS_DIR["hooks/<br/>Validation hooks"]
        CI_WORKFLOW[".github/workflows/ci.yml<br/>Linting & Testing"]
    end

    subgraph "scripts/ Directory (Execution Space)"
        FETCH["fetch_page.py<br/>Raw-HTTP fetcher"]
        SAFETY["url_safety.py<br/>SSRF/DNS-rebinding protection"]
        RENDER["render_page.py<br/>Playwright renderer"]
        SCHEMA_GEN["schema_generate.py<br/>JSON-LD generation"]
        PORT_CHECK["portability_check.py<br/>Frontmatter linter"]
        GOOGLE_REPORT["google_report.py<br/>PDF/HTML Report Generation"]
    end

    subgraph "hooks/ Directory (Validation Space)"
        VALIDATE_SCHEMA["validate-schema.py<br/>Post-edit validator"]
        HOOKS_JSON["hooks.json<br/>Hook configuration"]
    end

    subgraph "Sub-Skills (Logic Space)"
        SS_AUDIT["skills/seo-audit/"]
        SS_TECH["skills/seo-technical/"]
        SS_GEO["skills/seo-geo/"]
        SS_FLOW["skills/seo-flow/"]
    end

    ROOT_SKILL -->|"Delegates to"| SS_AUDIT
    ROOT_SKILL -->|"Delegates to"| SS_TECH

    SS_TECH -->|"Calls"| FETCH
    SS_TECH -->|"Calls"| RENDER

    FETCH -->|"Imports"| SAFETY
    RENDER -->|"Imports"| SAFETY

    VALIDATE_SCHEMA -->|"Checks"| SCHEMA_GEN
    PORT_CHECK -->|"Validates"| SS_AUDIT
    SS_AUDIT -->|"Generates reports via"| GOOGLE_REPORT
```

**Sources**: [scripts/google_report.py:1-14](), [scripts/portability_check.py:1-186]()

### Key Component Types

| Component | Directory | Purpose |
|-----------|-----------|---------|
| **Skills** | `skills/` | Markdown files (`SKILL.md`) defining capabilities and instructions. |
| **Subagents** | `agents/` | Specialized workers that can be delegated tasks. |
| **Scripts** | `scripts/` | Python execution scripts for network, parsing, and API tasks. |
| **Hooks** | `hooks/` | Post-edit validation scripts to enforce schema and quality standards. |

---

## Validation Hook System

The validation hook system is the **quality enforcement layer** that prevents invalid schema markup or malformed project files from being committed.

For details on the post-edit schema validation (e.g., `hooks/validate-schema.py`), exit codes, and extending validation rules, see [Validation Hook System](#14.2).

### Portability Linter

The system includes a portability check script (`scripts/portability_check.py`) to ensure `SKILL.md` files remain compatible across different agent harnesses like Cursor, Cline, and Aider.

**Command**:
```bash
python scripts/portability_check.py
```
This script confirms that each `SKILL.md` contains the minimum required frontmatter (`name`, `description`) and warns on Claude-Code-specific features that other harnesses may ignore. It specifically checks for kebab-case naming and description length limits.

**Sources**: [scripts/portability_check.py:5-20](), [scripts/portability_check.py:141-144](), [scripts/portability_check.py:153-160]()

---

## Technical SEO and Safety Layer

Developers extending the system must adhere to the security architecture, specifically regarding network requests.

**Safety Layer Diagram**: SSRF Protection Flow

```mermaid
graph LR
    subgraph "Natural Language Space"
        AUDIT_NL["/seo audit"]
        TECHNICAL_NL["/seo technical"]
        REPORT_NL["Generate PDF Report"]
    end

    subgraph "Code Entity Space"
        AUDIT_SKILL["skills/seo-audit/SKILL.md"]
        TECHNICAL_SKILL["skills/seo-technical/SKILL.md"]
        FETCH_PAGE_SCRIPT["scripts/fetch_page.py"]
        RENDER_PAGE_SCRIPT["scripts/render_page.py"]
        GOOGLE_AUTH_SCRIPT["scripts/google_auth.py"]
        URL_SAFETY_MODULE["scripts/url_safety.py::validate_url()"]
        GOOGLE_REPORT_SCRIPT["scripts/google_report.py::generate_report()"]
    end

    AUDIT_NL --> AUDIT_SKILL
    TECHNICAL_NL --> TECHNICAL_SKILL
    AUDIT_SKILL --> FETCH_PAGE_SCRIPT
    TECHNICAL_SKILL --> RENDER_PAGE_SCRIPT
    GOOGLE_AUTH_SCRIPT --> URL_SAFETY_MODULE
    FETCH_PAGE_SCRIPT --> URL_SAFETY_MODULE
    RENDER_PAGE_SCRIPT --> URL_SAFETY_MODULE
    AUDIT_SKILL --> GOOGLE_REPORT_SCRIPT
    REPORT_NL --> GOOGLE_REPORT_SCRIPT
```

Every script that performs URL fetching **must** interface with the safety layer to protect against SSRF and DNS-rebinding attacks. This is a critical requirement for scripts like `fetch_page.py`.

**Sources**: [.github/workflows/ci.yml:47-50](), [scripts/google_report.py:1-14](), [tests/test_google_report_full_audit.py:1-223]()

---

## Future Enhancements

The roadmap for the claude-seo system includes several deferred features and planned improvements to stay aligned with 2026 SEO trends.

For details on planned features such as fake freshness detection, mobile parity checks, and brand mention analysis, see [Future Enhancements](#14.5).

---

## Contributing to the Project

The project is licensed under the MIT license.

### Development Guidelines
- **Metadata**: Every skill must include `metadata.version` for consistency tests.
- **Naming**: Names must be kebab-case (lowercase, hyphens, no leading/trailing dash).
- **Portability**: Skills should use a portable subset of the Claude Code skill spec to ensure compatibility with Cursor, Gemini CLI, and others.
- **Style**: The project uses `ruff` for linting with a target version of `py311` and a line length of 100 [pyproject.toml:17-23]().
- **Community Contributions**: The project actively integrates community contributions, as detailed in [CONTRIBUTORS.md]().

**Sources**: [pyproject.toml:1-23](), [CONTRIBUTORS.md:1-126]()

---

