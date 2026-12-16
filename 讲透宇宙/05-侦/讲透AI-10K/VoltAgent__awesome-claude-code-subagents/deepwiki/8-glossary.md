<!-- source: DeepWiki mcp.deepwiki.com · repo VoltAgent/awesome-claude-code-subagents · page 8 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude/settings.local.json](.claude/settings.local.json)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [categories/02-language-specialists/README.md](categories/02-language-specialists/README.md)
- [categories/02-language-specialists/elixir-expert.md](categories/02-language-specialists/elixir-expert.md)
- [categories/02-language-specialists/symfony-specialist.md](categories/02-language-specialists/symfony-specialist.md)
- [categories/03-infrastructure/README.md](categories/03-infrastructure/README.md)
- [categories/03-infrastructure/docker-expert.md](categories/03-infrastructure/docker-expert.md)
- [categories/03-infrastructure/terragrunt-expert.md](categories/03-infrastructure/terragrunt-expert.md)
- [categories/04-quality-security/README.md](categories/04-quality-security/README.md)
- [categories/04-quality-security/ai-writing-auditor.md](categories/04-quality-security/ai-writing-auditor.md)
- [categories/06-developer-experience/.claude-plugin/plugin.json](categories/06-developer-experience/.claude-plugin/plugin.json)
- [categories/06-developer-experience/README.md](categories/06-developer-experience/README.md)
- [categories/06-developer-experience/readme-generator.md](categories/06-developer-experience/readme-generator.md)
- [categories/06-developer-experience/slack-expert.md](categories/06-developer-experience/slack-expert.md)
- [categories/09-meta-orchestration/context-manager.md](categories/09-meta-orchestration/context-manager.md)
- [categories/10-research-analysis/.claude-plugin/plugin.json](categories/10-research-analysis/.claude-plugin/plugin.json)
- [categories/10-research-analysis/README.md](categories/10-research-analysis/README.md)
- [categories/10-research-analysis/project-idea-validator.md](categories/10-research-analysis/project-idea-validator.md)
- [categories/10-research-analysis/scientific-literature-researcher.md](categories/10-research-analysis/scientific-literature-researcher.md)

</details>



This glossary defines technical terms, architectural components, and domain-specific jargon used throughout the Awesome Claude Code Subagents repository. It serves as a reference for engineers to understand the implementation details and data flow of the subagent ecosystem.

## Core Architectural Terms

### Subagent
A specialized AI assistant defined by a Markdown file containing YAML frontmatter and a system prompt [README.md:45-48](). Subagents are designed for specific development tasks like API design, infrastructure automation, or language-specific expertise [README.md:105-123]().

### Plugin
A collection of subagents bundled together for distribution via the Claude Code marketplace [.claude-plugin/marketplace.json:11-13](). Each plugin targets a specific category, such as `voltagent-core-dev` for essential coding tasks or `voltagent-infra` for DevOps [.claude-plugin/marketplace.json:13-35]().

### Context Manager
A specialized orchestration agent (found in `voltagent-meta`) responsible for maintaining state and distributing relevant information across multiple subagents during complex workflows [.claude-plugin/marketplace.json:77-83]().

### MCP (Model Context Protocol)
A standard protocol used to connect AI systems with external tools and data sources [categories/06-developer-experience/README.md:54-58](). The `mcp-developer` subagent specializes in building servers and clients that implement this protocol [categories/06-developer-experience/README.md:54-58]().

## Technical Concepts & Implementation

### Context Query Pattern
A mandatory communication protocol where a subagent requests existing configuration and architecture details before performing tasks [categories/06-developer-experience/slack-expert.md:95-110](). This ensures the agent is grounded in the project's current reality.

### Progress Tracking
A JSON-based status reporting mechanism used by agents to communicate their current state and completed milestones to the user or an orchestrator [categories/06-developer-experience/slack-expert.md:176-188]().

### Multi-Stage Build Optimization
A technique mastered by the `docker-expert` to reduce container image sizes and improve security by separating the build environment from the runtime environment [categories/03-infrastructure/README.md:34-38]().

### Tiered Vocabulary System
A 103-entry classification system used by the `ai-writing-auditor` to detect and remove machine-generated patterns [categories/04-quality-security/ai-writing-auditor.md:31-41]().
*   **Tier 1:** High-frequency AI words (e.g., "delve", "tapestry") [categories/04-quality-security/ai-writing-auditor.md:33-34]().
*   **Tier 2:** Contextual flags (e.g., "harness", "streamline") [categories/04-quality-security/ai-writing-auditor.md:36-37]().
*   **Tier 3:** Density-based flags (e.g., "innovative", "scalable") [categories/04-quality-security/ai-writing-auditor.md:39-40]().

## Natural Language to Code Entity Mapping

The following diagrams bridge the gap between high-level agent concepts and their specific code implementations.

### Subagent Definition Structure
This diagram maps the conceptual "Subagent" to its physical file structure and metadata.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Frontend Developer Agent'"]
    end

    subgraph "Code Entity Space"
        B["File: categories/01-core-development/frontend-developer.md"]
        C["YAML Frontmatter"]
        D["System Prompt"]
        E["Tool Permissions"]
    end

    A --- B
    B --> C
    B --> D
    C --> E
```
**Sources:** [README.md:116-116](), [categories/04-quality-security/ai-writing-auditor.md:1-6]()

### Plugin Distribution Flow
This diagram shows how a "Category" of agents is represented in the marketplace configuration.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Cat["'Infrastructure Category'"]
    end

    subgraph "Code Entity Space"
        M["marketplace.json"]
        P["Plugin: voltagent-infra"]
        S["Source: ./categories/03-infrastructure"]
        A["Agent Files: *.md"]
    end

    Cat --- P
    M --> P
    P --> S
    S --> A
```
**Sources:** [.claude-plugin/marketplace.json:29-35](), [categories/03-infrastructure/README.md:1-3]()

## Domain-Specific Jargon

| Term | Definition | Relevant Agent/File |
| :--- | :--- | :--- |
| **A11y** | Abbreviation for Accessibility; ensuring software is usable by people with disabilities. | `accessibility-tester` [categories/04-quality-security/README.md:19-22]() |
| **Block Kit** | Slack's UI framework for building rich, interactive app messages. | `slack-expert` [categories/06-developer-experience/slack-expert.md:43-50]() |
| **DRY IaC** | "Don't Repeat Yourself" Infrastructure as Code; minimizing redundancy in Terraform/Bicep. | `terragrunt-expert` [categories/03-infrastructure/README.md:89-90]() |
| **Hotwire** | An alternative approach to building modern web applications without much JavaScript. | `rails-expert` (implied in Category 4.2.2) |
| **P0/P1/P2** | Severity levels for issues (e.g., "Credibility Killers" vs "Stylistic Polish"). | `ai-writing-auditor` [categories/04-quality-security/ai-writing-auditor.md:52-56]() |
| **RSAT** | Remote Server Administration Tools for managing Windows Server features. | `powershell-5.1-expert` (implied in Category 4.2.1.2) |
| **SLI/SLO** | Service Level Indicators and Objectives used to measure system reliability. | `sre-engineer` [categories/03-infrastructure/README.md:79-83]() |
| **Socket Mode** | A method for Slack apps to communicate over a WebSocket instead of public HTTP. | `slack-expert` [categories/06-developer-experience/slack-expert.md:22-22]() |

**Sources:** [categories/04-quality-security/README.md:19-22](), [categories/06-developer-experience/slack-expert.md:22-50](), [categories/03-infrastructure/README.md:79-90](), [categories/04-quality-security/ai-writing-auditor.md:52-56]()

## Security & Permissions

### Permission Whitelist
A configuration in `.claude/settings.local.json` that defines which shell commands and tools Claude is allowed to execute without explicit user confirmation for every step [.claude/settings.local.json:1-14]().

### Least Privilege
The security principle of granting an agent only the tools and scopes necessary for its task (e.g., `slack-expert` requesting only specific OAuth scopes) [categories/06-developer-experience/slack-expert.md:51-57]().

**Sources:** [.claude/settings.local.json:1-14](), [categories/06-developer-experience/slack-expert.md:51-57]()