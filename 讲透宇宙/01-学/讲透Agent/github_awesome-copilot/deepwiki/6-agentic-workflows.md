<!-- source: DeepWiki mcp.deepwiki.com · repo github/awesome-copilot · page 6 Agentic Workflows · fetched 2026-11-13 -->

# Agentic Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/aw/actions-lock.json](.github/aw/actions-lock.json)
- [.github/skills/agentic-workflows/SKILL.md](.github/skills/agentic-workflows/SKILL.md)
- [.github/workflows/cli-for-beginners-sync.lock.yml](.github/workflows/cli-for-beginners-sync.lock.yml)
- [.github/workflows/cli-for-beginners-sync.md](.github/workflows/cli-for-beginners-sync.md)
- [.github/workflows/codeowner-update.lock.yml](.github/workflows/codeowner-update.lock.yml)
- [.github/workflows/codeowner-update.md](.github/workflows/codeowner-update.md)
- [.github/workflows/copilot-setup-steps.yml](.github/workflows/copilot-setup-steps.yml)
- [.github/workflows/duplicate-resource-detector.lock.yml](.github/workflows/duplicate-resource-detector.lock.yml)
- [.github/workflows/duplicate-resource-detector.md](.github/workflows/duplicate-resource-detector.md)
- [.github/workflows/learning-hub-updater.lock.yml](.github/workflows/learning-hub-updater.lock.yml)
- [.github/workflows/learning-hub-updater.md](.github/workflows/learning-hub-updater.md)
- [.github/workflows/pr-duplicate-check.lock.yml](.github/workflows/pr-duplicate-check.lock.yml)
- [.github/workflows/pr-duplicate-check.md](.github/workflows/pr-duplicate-check.md)
- [.github/workflows/resource-staleness-report.lock.yml](.github/workflows/resource-staleness-report.lock.yml)
- [.github/workflows/resource-staleness-report.md](.github/workflows/resource-staleness-report.md)
- [docs/README.workflows.md](docs/README.workflows.md)
- [website/src/content/docs/learning-hub/agentic-workflows.md](website/src/content/docs/learning-hub/agentic-workflows.md)
- [website/src/content/docs/learning-hub/agents-and-subagents.md](website/src/content/docs/learning-hub/agents-and-subagents.md)
- [website/src/content/docs/learning-hub/automating-with-hooks.md](website/src/content/docs/learning-hub/automating-with-hooks.md)
- [website/src/content/docs/learning-hub/before-after-customization-examples.md](website/src/content/docs/learning-hub/before-after-customization-examples.md)
- [website/src/content/docs/learning-hub/building-custom-agents.md](website/src/content/docs/learning-hub/building-custom-agents.md)
- [website/src/content/docs/learning-hub/copilot-configuration-basics.md](website/src/content/docs/learning-hub/copilot-configuration-basics.md)
- [website/src/content/docs/learning-hub/creating-effective-skills.md](website/src/content/docs/learning-hub/creating-effective-skills.md)
- [website/src/content/docs/learning-hub/defining-custom-instructions.md](website/src/content/docs/learning-hub/defining-custom-instructions.md)
- [website/src/content/docs/learning-hub/github-copilot-terminology-glossary.md](website/src/content/docs/learning-hub/github-copilot-terminology-glossary.md)
- [website/src/content/docs/learning-hub/installing-and-using-plugins.md](website/src/content/docs/learning-hub/installing-and-using-plugins.md)
- [website/src/content/docs/learning-hub/understanding-copilot-context.md](website/src/content/docs/learning-hub/understanding-copilot-context.md)
- [website/src/content/docs/learning-hub/understanding-mcp-servers.md](website/src/content/docs/learning-hub/understanding-mcp-servers.md)
- [website/src/content/docs/learning-hub/using-copilot-coding-agent.md](website/src/content/docs/learning-hub/using-copilot-coding-agent.md)
- [website/src/content/docs/learning-hub/what-are-agents-skills-instructions.md](website/src/content/docs/learning-hub/what-are-agents-skills-instructions.md)
- [workflows/ospo-contributors-report.md](workflows/ospo-contributors-report.md)
- [workflows/ospo-org-health.md](workflows/ospo-org-health.md)
- [workflows/ospo-release-compliance-checker.md](workflows/ospo-release-compliance-checker.md)
- [workflows/ospo-stale-repos.md](workflows/ospo-stale-repos.md)
- [workflows/relevance-check.md](workflows/relevance-check.md)
- [workflows/relevance-summary.md](workflows/relevance-summary.md)
- [workflows/weekly-comment-sync.md](workflows/weekly-comment-sync.md)

</details>



**Agentic Workflows** (gh-aw) is a system for creating AI-powered repository automations that run coding agents in GitHub Actions. Defined in natural language markdown files, these workflows enable event-triggered and scheduled automation with built-in guardrails and a security-first execution model. Workflows are authored as `.md` files containing instructions, compiled to executable `.lock.yml` GitHub Actions files, and executed through a two-stage architecture. [docs/README.workflows.md:1-13]()

This page provides a high-level overview of the system. For deep technical details, see the following child pages:
- [Workflow Architecture and Execution](#6.1) — Explains the two-stage execution model (activation + agent jobs), AWF sandbox, MCP gateway, and safe outputs.
- [Workflow Definition Format](#6.2) — Details the markdown format with frontmatter (triggers, permissions, safe-outputs) and compilation.
- [Workflow Examples and Security](#6.3) — Showcases production workflows and explains security layers like sandboxing and schema enforcement.

---

## System Overview

The `gh-aw` system bridges the gap between natural language intent and GitHub Actions execution. The following diagram illustrates how user-defined markdown entities map to the underlying execution components.

### From Natural Language to Code Entity Space

```mermaid
graph TB
    subgraph "Natural Language Space (User Authored)"
        WF_MD["Workflow Markdown<br/>(.github/workflows/*.md)"]
        Instr["Natural Language Instructions<br/>(Markdown Body)"]
        Configs["Frontmatter Config<br/>(YAML)"]
    end

    subgraph "Code Entity Space (System Internals)"
        Compiler["gh-aw compiler<br/>(v0.81.6)"]
        LockFile["Actions Workflow<br/>(.lock.yml)"]
        
        subgraph "Execution Components"
            AWF["gh-aw-firewall/agent<br/>(0.27.11)"]
            MCPG["gh-aw-mcpg<br/>(v0.3.30)"]
            SafeOut["Safe Outputs Server<br/>(Port 3001)"]
            GH_MCP["github-mcp-server<br/>(v1.4.0)"]
        end
    end

    WF_MD --> Compiler
    Compiler --> LockFile
    LockFile --> AWF
    AWF --> MCPG
    MCPG --> SafeOut
    MCPG --> GH_MCP
    Instr -.->|"Injected into"| AWF
    Configs -.->|"Configures"| SafeOut
```
Sources: [.github/workflows/codeowner-update.lock.yml:1-51](), [docs/README.workflows.md:11-20]()

---

## Workflow Definition and Compilation

Workflows are stored in `.github/workflows/` as `.md` files. They use YAML frontmatter to define GitHub event triggers (`on`), required `permissions`, and `safe-outputs` constraints. [website/src/content/docs/learning-hub/agentic-workflows.md:1-50]()

The compilation process is handled by the `gh aw` CLI. When running `gh aw compile`, the system parses the markdown and generates a strictly defined `.lock.yml` file. This generated file includes a `gh-aw-metadata` header containing hashes of the source content to prevent and detect manual drift. [.github/workflows/codeowner-update.lock.yml:1-3](), [docs/README.workflows.md:15-21]()

For details, see [Workflow Definition Format](#6.2).

---

## Execution Model: Two-Stage Jobs

To maintain security, workflows execute in two distinct stages:

1.  **Activation Job**: A low-privilege `ubuntu-slim` job that validates the environment, checks for file drift, and constructs the final prompt by interpolating GitHub context variables into the markdown instructions. [.github/workflows/codeowner-update.lock.yml:67-105]()
2.  **Agent Job**: A higher-privilege job that runs the GitHub Copilot CLI within a secure sandbox. This job manages the **Agentic Workflow Firewall (AWF)** and the **Model Context Protocol (MCP) Gateway**. [.github/workflows/codeowner-update.lock.yml:266-350]()

### Execution Logic Flow

```mermaid
graph LR
    Trigger["GitHub Event<br/>(issue_comment, schedule)"]
    
    subgraph "Activation Job (Secure Setup)"
        Setup["setup action<br/>(v0.81.6)"]
        PromptBuilder["Prompt Construction"]
    end
    
    subgraph "Agent Job (Sandboxed AI)"
        Firewall["AWF Firewall/Squid<br/>(Network Isolation)"]
        CopilotCLI["Copilot CLI<br/>(AI Reasoning)"]
        Router["MCP Gateway<br/>(Tool Routing)"]
    end
    
    subgraph "Safe Execution"
        Validation["Safe Outputs Server<br/>(Schema Check)"]
        GitHubAPI["GitHub API Write<br/>(Final Action)"]
    end

    Trigger --> Setup
    Setup --> PromptBuilder
    PromptBuilder --> Firewall
    Firewall --> CopilotCLI
    CopilotCLI --> Router
    Router --> Validation
    Validation --> GitHubAPI
```
Sources: [.github/workflows/codeowner-update.lock.yml:96-150](), [.github/workflows/pr-duplicate-check.lock.yml:340-400]()

For details, see [Workflow Architecture and Execution](#6.1).

---

## Security and Safe Outputs

Security is enforced through multiple layers:
*   **Network Isolation**: The AWF Squid proxy restricts the agent's outbound traffic to a predefined whitelist of domains (e.g., `api.github.com`). [.github/workflows/codeowner-update.lock.yml:46-48]()
*   **Read-Only Context**: The `github-mcp-server` provides the agent with a read-only view of the repository. [.github/workflows/codeowner-update.lock.yml:51]()
*   **Safe Outputs**: Any "write" action (like creating a PR or adding a comment) must be routed through the Safe Outputs server, which validates the request against a JSON schema and enforces maximum quotas (e.g., `max: 1` comment). [.github/workflows/codeowner-update.md:15-22]()

For details, see [Workflow Examples and Security](#6.3).

---

## Core Capabilities

The `gh-aw` system is used across the `awesome-copilot` repository for several critical tasks:

| Workflow | Role / Purpose | Trigger |
| :--- | :--- | :--- |
| `codeowner-update` | Updates `CODEOWNERS` when maintainers use `#codeowner` | `issue_comment` |
| `duplicate-resource-detector` | Scans for duplicate agents, skills, or instructions | `schedule` |
| `learning-hub-updater` | Keeps the documentation site in sync with repository changes | `schedule` |
| `pr-duplicate-check` | Validates new PRs against existing repository resources | `pull_request_target` |

Sources: [.github/workflows/codeowner-update.md:1-5](), [.github/workflows/duplicate-resource-detector.lock.yml:52-57](), [.github/workflows/pr-duplicate-check.lock.yml:52-59]()

---

