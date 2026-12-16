<!-- source: DeepWiki mcp.deepwiki.com · repo jnMetaCode/agency-agents-zh · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENT-LIST.md](AGENT-LIST.md)
- [CATALOG.md](CATALOG.md)
- [README.md](README.md)
- [README.zh-TW.md](README.zh-TW.md)
- [UPSTREAM.md](UPSTREAM.md)
- [engineering/engineering-mobile-app-builder.md](engineering/engineering-mobile-app-builder.md)
- [engineering/engineering-senior-developer.md](engineering/engineering-senior-developer.md)
- [integrations/cursor/README.md](integrations/cursor/README.md)
- [package.json](package.json)
- [scripts/convert.sh](scripts/convert.sh)
- [scripts/install.sh](scripts/install.sh)
- [scripts/lint-agents.sh](scripts/lint-agents.sh)
- [scripts/sync-tw.sh](scripts/sync-tw.sh)
- [support/support-executive-summary-generator.md](support/support-executive-summary-generator.md)
- [support/support-finance-tracker.md](support/support-finance-tracker.md)
- [support/support-infrastructure-maintainer.md](support/support-infrastructure-maintainer.md)
- [support/support-supply-chain-strategist.md](support/support-supply-chain-strategist.md)
- [testing/testing-accessibility-auditor.md](testing/testing-accessibility-auditor.md)
- [testing/testing-test-results-analyzer.md](testing/testing-test-results-analyzer.md)
- [testing/testing-tool-evaluator.md](testing/testing-tool-evaluator.md)
- [testing/testing-workflow-optimizer.md](testing/testing-workflow-optimizer.md)

</details>



`agency-agents-zh` is a comprehensive library of **193 plug-and-play AI expert personas** specifically optimized for the Chinese market and integrated with 14 mainstream AI development tools [README.md:1-7](). Unlike generic prompts, these agents define specific cognitive frameworks, professional workflows, and standardized deliverables [README.md:24-27]().

The project serves as the Chinese community edition of the upstream [agency-agents](https://github.com/msitarzewski/agency-agents), extending it with 46 original agents tailored for platforms like Xiaohongshu, Douyin, WeChat, Feishu, and DingTalk [README.md:7-18]().

## System Architecture

The ecosystem consists of three primary layers: the **Agent Library** (definitions), the **Conversion & Installation Pipeline** (automation), and the **NEXUS Orchestration Framework** (coordination).

### 1. Agent Library
The library is organized into 18 departments [README.md:18](), ranging from Engineering and Design to specialized Chinese-market roles like "Gaokao Advisor" or "Government Digital Presales Consultant" [AGENT-LIST.md:20-30](). Each agent is defined in a Markdown file containing YAML frontmatter (metadata) and a structured body (identity, mission, and rules) [scripts/lint-agents.sh:33-40]().

### 2. Conversion & Installation Pipeline
Because different AI tools (Cursor, Claude Code, Windsurf, etc.) require different file formats, the project uses a two-stage pipeline:
*   **`convert.sh`**: Parses the raw Markdown files and transforms them into tool-specific formats (e.g., `.mdc` for Cursor, `.json` for Kiro, or aggregated files for Aider) [scripts/convert.sh:11-25]().
*   **`install.sh`**: Detects local tool installations and deploys the converted agents to the correct configuration directories (e.g., `~/.claude/agents/` or project-local `.cursor/rules/`) [scripts/install.sh:11-26]().

### 3. NEXUS Orchestration
For complex tasks, the **NEXUS** framework (and the companion `agency-orchestrator` NPM package) allows multiple agents to collaborate [README.md:28-43](). It defines a 7-phase lifecycle and standardized handoff protocols to ensure context is maintained as a project moves from Discovery to Launch.

## From Natural Language to Code Entities

The following diagrams illustrate how human-readable agent definitions are transformed into technical entities recognized by AI tools.

### Agent Definition to Tool Entity Mapping
This diagram shows how `get_field` and `get_body` functions in the pipeline scripts extract data from the Markdown "Natural Language Space" into the "Code Entity Space."

```mermaid
graph TD
    subgraph "Natural Language Space (.md files)"
        A["Frontmatter (YAML)"] -- "get_field('name')" --> B["Agent Name"]
        A -- "get_field('description')" --> C["Tool Hint/Search Index"]
        D["Markdown Body (## Identity)"] -- "get_body()" --> E["System Prompt"]
    end

    subgraph "Code Entity Space (scripts/convert.sh)"
        B & C & E --> F["slugify_from_file()"]
        F --> G["Cursor (.mdc)"]
        F --> H["OpenClaw (SOUL.md)"]
        F --> I["Aider (CONVENTIONS.md)"]
    end
    
    style G stroke-dasharray: 5 5
    style H stroke-dasharray: 5 5
    style I stroke-dasharray: 5 5
```
Sources: [scripts/convert.sh:60-80](), [scripts/convert.sh:185-205](), [scripts/convert.sh:229-245]()

### Installation & Environment Detection
This diagram traces how the `install.sh` script bridges the repository content to the user's local filesystem by identifying specific "Code Entities" (directories and binaries).

```mermaid
graph LR
    subgraph "Repository"
        A["integrations/"]
    end

    subgraph "System Detection (scripts/install.sh)"
        B["detect_claude_code()"] --> C["~/.claude/agents/"]
        D["detect_cursor()"] --> E[".cursor/rules/"]
        F["detect_openclaw()"] --> G["~/.openclaw/agency-agents/"]
        H["detect_aider()"] --> I["./CONVENTIONS.md"]
    end

    A --> B
    A --> D
    A --> F
    A --> H
```
Sources: [scripts/install.sh:65-79](), [scripts/install.sh:121-125](), [scripts/install.sh:139-141]()

## Key Subsystems

| Subsystem | Primary Code Entities | Purpose |
| :--- | :--- | :--- |
| **Definitions** | `engineering/`, `marketing/`, etc. | Source Markdown files for all 193 agents. |
| **Pipeline** | `scripts/convert.sh`, `scripts/install.sh` | Format transformation and local deployment. |
| **Validation** | `scripts/lint-agents.sh` | Ensures frontmatter and section compliance. |
| **Localization** | `scripts/sync-tw.sh` | Automated Traditional Chinese conversion via `opencc`. |

Sources: [README.md:49-72](), [scripts/lint-agents.sh:13-31](), [scripts/sync-tw.sh:17-35]()

## Navigation

*   **[Getting Started](#1.1)**: Step-by-step installation and your first agent activation.
*   **[Contributing Agents](#1.2)**: Guide on translating upstream agents or creating new Chinese-market originals.
*   **[Agent Library](#2)**: Deep dive into the 18 departments and individual agent capabilities.
*   **[Conversion & Installation Pipeline](#3)**: Technical details of the Bash and PowerShell transformation logic.
*   **[Tool Integrations](#4)**: Specific documentation for all 14 supported AI tools.
*   **[NEXUS Multi-Agent Orchestration](#5)**: Framework for coordinating complex, multi-agent workflows.
*   **[Validation & CI/CD](#6)**: Quality control via linting and GitHub Actions.

---

