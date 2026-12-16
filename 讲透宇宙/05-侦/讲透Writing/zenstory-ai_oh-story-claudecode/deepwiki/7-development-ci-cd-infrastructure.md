<!-- source: DeepWiki mcp.deepwiki.com · repo zenstory-ai/oh-story-claudecode · page 7 Development & CI/CD Infrastructure · fetched 2026-11-12 -->

# Development & CI/CD Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/cross-platform.yml
- CONTRIBUTING.md
- scripts/README.md
- scripts/check-current-skill-contracts.py
- scripts/doc-budget.json
- scripts/test-current-skill-contracts.py
- scripts/test-scan-runtime.js
- skills/story-import/references/format-and-structure.md
- skills/story-long-write/references/format-and-structure.md
- skills/story-long-write/references/workflow-chapter.md
- skills/story-setup/references/agent-references/format-and-structure.md

</details>



This page provides a high-level overview of the development tooling, continuous integration (CI) pipelines, and contribution workflows for the `oh-story-claudecode` repository. The infrastructure is designed to ensure cross-platform compatibility across Claude Code, OpenCode, Codex, ZCode, OpenClaw, and Reasonix while maintaining strict creative writing quality standards.

### Infrastructure Overview

The repository utilizes a multi-layered verification system that combines static analysis, behavioral regression tests, and platform-specific adapter generation. All automation is anchored in the `scripts/` directory, which serves as the "guard rail" for the skill pack's creative content.

### System Interaction Diagram

The following diagram illustrates how the development scripts bridge the gap between human-authored skills and the multi-platform runtime environment.

**Development to Runtime Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Skills)"
        A["SKILL.md"]
        B["references/*.md"]
    end

    subgraph "Code Entity Space (Infrastructure)"
        direction TB
        S1["scripts/static-check.sh"]
        S2["scripts/skill-numbering.py"]
        S3["scripts/sync-shared-assets.py"]
        S4["scripts/sync-opencode.py"]
        S5["scripts/generate-codex-agents.py"]
    end

    subgraph "CI/CD Pipeline (.github/workflows/)"
        C1["cross-platform.yml (Static & Smoke)"]
        C2["cli-compat.yml (Real CLI E2E)"]
    end

    subgraph "Platform Adapters"
        P1["Claude Code (.claude/)"]
        P2["OpenCode (.opencode/)"]
        P3["Codex (.codex/)"]
        P4["ZCode (plugin.json)"]
    end

    A & B --> S1
    A --> S2
    B --> S3
    S1 & S2 & S3 --> C1
    
    S4 --> P2
    S5 --> P3
    C1 --> C2
    C2 --> P1 & P2 & P3 & P4
```
**Sources:** [CONTRIBUTING.md:5-23](), [scripts/README.md:1-7](), [.github/workflows/cross-platform.yml:8-81]()

---

### CI Pipeline & Static Guards

The primary gatekeeper for the repository is the `cross-platform.yml` GitHub Actions workflow. It executes a comprehensive suite of static checks to ensure that the natural language "skills" follow strict structural contracts required by the AI agents.

*   **Static Analysis**: Validates frontmatter, Markdown anchors, and agent-to-reference reachability using `scripts/static-check.sh` [CONTRIBUTING.md:62]().
*   **Workflow Numbering**: Enforces sequential numbering for `Step N` titles to prevent fractional or duplicate steps using `scripts/skill-numbering.py` [CONTRIBUTING.md:127-140]().
*   **Contract Enforcement**: The `scripts/check-current-skill-contracts.sh` script ensures that the current version of the skill pack adheres to the schema defined in `scripts/current-contract.json` [scripts/README.md:14]().
*   **Document Budgeting**: To prevent context window inflation, `scripts/check-doc-budget.sh` monitors the character count of "hot-path" documents [scripts/doc-budget.json:1-11]().

For details, see [CI Pipeline & Static Guards](#7.1).

**Sources:** [.github/workflows/cross-platform.yml:20-37](), [scripts/README.md:9-27]()

---

### Test Suite & Regression Scripts

Beyond static checks, the repository maintains a suite of regression tests to ensure that the AI agents' behavior remains consistent across model updates and platform changes.

| Test Script | Purpose |
| :--- | :--- |
| `test-ai-patterns.sh` | Regresses the `check-ai-patterns.js` detector for formulaic AI prose [scripts/README.md:33](). |
| `test-prose-net-parity.sh` | Ensures the "Prose Net" fallback logic works identically across Claude, OpenCode, and Codex [scripts/README.md:35](). |
| `test-tracking-commit.py` | Validates the transaction integrity of `_tracking-state.json` [scripts/README.md:38](). |
| `test-author-memory-commit.py` | Tests the author memory persistence and conflict resolution logic [scripts/README.md:39](). |
| `test-hook-encoding-portable.sh` | Verifies hook path-encoding safety on Windows GBK/CP936 environments [.github/workflows/cross-platform.yml:90-91](). |

For details, see [Test Suite & Regression Scripts](#7.2).

**Sources:** [.github/workflows/cross-platform.yml:48-63](), [scripts/README.md:29-53]()

---

### Platform Adapter Generation

The repository follows a "Source of Truth" model where skills are written for Claude Code, and adapters for other platforms are generated automatically.

**Adapter Mapping Logic**
```mermaid
graph LR
    subgraph "Source"
        T1["templates/agents/*.md"]
        T2["CLAUDE.md.tmpl"]
    end

    subgraph "Generators"
        G1["sync-opencode.py"]
        G2["generate-codex-agents.py"]
        G3["sync-shared-assets.py"]
    end

    subgraph "Targets"
        direction TB
        OUT1["opencode/agents/"]
        OUT2[".codex/agents/*.toml"]
        OUT3["Shared Runtime Scripts"]
    end

    T1 & T2 --> G1 --> OUT1
    T1 --> G2 --> OUT2
    G3 --> OUT3
```
**Sources:** [CONTRIBUTING.md:179-203](), [scripts/README.md:55-64]()

*   **OpenCode Sync**: `scripts/sync-opencode.py` transforms Claude agent templates into OpenCode-compatible formats [CONTRIBUTING.md:181]().
*   **Codex/ZCode Generation**: `scripts/generate-codex-agents.py` and `generate-codex-hooks.py` manage the TOML agent definitions and JSON hook contracts for Codex and ZCode [scripts/README.md:60-61]().
*   **Shared Assets**: The `scripts/shared-assets.json` manifest ensures that runtime scripts (like `cdp-utils.js`) remain byte-identical across all skills that require them [CONTRIBUTING.md:148-151]().

For details, see [Platform Adapter Generation](#7.3).

**Sources:** [scripts/README.md:55-64](), [CONTRIBUTING.md:144-152]()

---

