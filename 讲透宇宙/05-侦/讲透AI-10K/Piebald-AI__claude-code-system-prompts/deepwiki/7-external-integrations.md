<!-- source: DeepWiki mcp.deepwiki.com · repo Piebald-AI/claude-code-system-prompts · page 7 External Integrations · fetched 2026-11-19 -->

# External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [system-prompts/agent-prompt-code-review-part-2-low-effort-minimum-findings-mode.md](system-prompts/agent-prompt-code-review-part-2-low-effort-minimum-findings-mode.md)
- [system-prompts/data-claude-code-live-documentation-sources.md](system-prompts/data-claude-code-live-documentation-sources.md)
- [system-prompts/data-claude-tag-claude-in-slack-reference.md](system-prompts/data-claude-tag-claude-in-slack-reference.md)
- [system-prompts/data-governed-github-cli-shim-header.md](system-prompts/data-governed-github-cli-shim-header.md)
- [system-prompts/data-governed-github-cli-shim-routing.md](system-prompts/data-governed-github-cli-shim-routing.md)
- [system-prompts/skill-claude-code-configuration-guide.md](system-prompts/skill-claude-code-configuration-guide.md)
- [system-prompts/system-reminder-plan-mode-is-active.md](system-prompts/system-reminder-plan-mode-is-active.md)
- [system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md](system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md)
- [system-prompts/tool-description-exitplanmode.md](system-prompts/tool-description-exitplanmode.md)
- [system-prompts/tool-description-websearch.md](system-prompts/tool-description-websearch.md)

</details>



This page documents Claude Code's integrations with external services and platforms. These integrations enable Claude Code to interact with version control systems, web resources, and remote Slack workspaces beyond the local development environment.

The primary external integrations covered here are:
- **GitHub Integration** — Pull request workflows, code review, and governed API access via the `gh` CLI. For details, see [GitHub Integration](#7.1).
- **Web Integration** — Information retrieval through `WebFetch` and `WebSearch` tools, including documentation fetching. For details, see [Web Integration](#7.2).
- **Slack Integration (Claude Tag)** — Organization-managed teammate presence in Slack threads.

---

## Integration Architecture Overview

Claude Code's external integrations follow a tool-based architecture where specialized tools encapsulate interaction patterns with external services. A key architectural component is the **Agent Proxy**, which governs traffic to specific providers like GitHub.

### External Integration Entity Map

This diagram bridges the natural language concepts of external services to the specific code symbols and prompts that manage them.

```mermaid
graph TB
    subgraph "Natural Language Space"
        GH_NL["GitHub Platform"]
        Web_NL["The Open Web"]
        Slack_NL["Slack Workspace"]
    end

    subgraph "Code Entity Space"
        subgraph "GitHub Entities"
            GH_Shim["Governed GH Shim<br/>(shell routing)"]
            GH_Safety["Git Safety Protocol<br/>(1386 tokens)"]
            GH_Review["Agent: /review-pr<br/>(part-2-low-effort)"]
        end
        
        subgraph "Web Entities"
            WebFetch["Tool: WebFetch"]
            WebSearch["Tool: WebSearch"]
            DocsMap["Data: Docs Map<br/>(live-sources.md)"]
        end

        subgraph "Slack Entities"
            ClaudeTag["Data: Claude Tag Reference<br/>(claude-tag.md)"]
            InstallSlack["Command: /install-slack-app"]
        end
    end

    GH_NL -.-> GH_Shim
    GH_NL -.-> GH_Safety
    Web_NL -.-> WebFetch
    Web_NL -.-> WebSearch
    Slack_NL -.-> ClaudeTag

    GH_Shim --> REAL_GH_PATH["Variable: REAL_GH_PATH"]
    GH_Shim --> AGENT_PROXY_URL["Variable: AGENT_PROXY_URL"]
    
    WebSearch --> SourcesReq["CRITICAL: Sources section"]
    DocsMap --> WebFetch
```

**Sources:** [system-prompts/data-governed-github-cli-shim-routing.md:1-39](), [system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md:1-110](), [system-prompts/data-claude-code-live-documentation-sources.md:1-80]()

---

## GitHub Integration

Claude Code integrates with GitHub primarily through the `gh` CLI, executed via the `Bash` tool. This integration is governed by a security shim and a strict safety protocol.

### Governed GitHub CLI Shim
To ensure security and compliance, Claude Code uses a "Governed GH Shim" [system-prompts/data-governed-github-cli-shim-header.md:1-18](). This shim routes `github.com` traffic through an agent proxy [system-prompts/data-governed-github-cli-shim-routing.md:34-38]() while allowing GitHub Enterprise (GHE) traffic to execute directly [system-prompts/data-governed-github-cli-shim-routing.md:28-30]().

### Git Safety Protocol
All git operations follow a 7-point safety protocol [system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md:30-37]():
1. **No Config Updates:** Never update git configuration.
2. **No Destructive Commands:** Commands like `reset --hard` or `clean -f` are forbidden unless explicitly requested.
3. **No Hook Skipping:** Never use `--no-verify`.
4. **Main Branch Protection:** Warn before force-pushing to `main`/`master`.
5. **New Commits Only:** Always create NEW commits rather than amending [system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md:35]().
6. **Specific Staging:** Prefer naming files over `git add .` to avoid leaking secrets.
7. **Explicit Request:** Only commit when the user explicitly asks [system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md:37]().

For details on PR creation and review workflows, see [GitHub Integration](#7.1).

**Sources:** [system-prompts/tool-description-bash-git-commit-and-pr-creation-instructions.md:30-71](), [system-prompts/data-governed-github-cli-shim-routing.md:1-39]()

---

## Web Integration

Web integration allows Claude to access real-time information and documentation beyond its training cutoff.

### WebSearch and WebFetch
- **`WebSearch`**: Used for current events and general information. It has a **CRITICAL REQUIREMENT** to include a "Sources:" section with markdown hyperlinks at the end of every response [system-prompts/tool-description-websearch.md:15-18]().
- **`WebFetch`**: Used for retrieving specific page content. It is the primary tool for the **Claude Code Configuration Guide** skill, which fetches live documentation from `code.claude.com` [system-prompts/skill-claude-code-configuration-guide.md:18-21]().

### Live Documentation
Claude maintains a `Data: Claude Code live documentation sources` map [system-prompts/data-claude-code-live-documentation-sources.md:6-10]() that provides URLs for:
- CLI and Settings references
- Hook and Skill development guides
- Security and Sandboxing documentation

For details on HTML conversion and caching, see [Web Integration](#7.2).

**Sources:** [system-prompts/tool-description-websearch.md:1-34](), [system-prompts/data-claude-code-live-documentation-sources.md:1-80]()

---

## Slack Integration (Claude Tag)

Claude Tag is the organization-managed Slack surface for Claude Code. It replaces the legacy "Claude in Slack" app with a teammate-centric model.

### Key Concepts
- **Thread = Session:** Each Slack thread maps to a single remote Claude Code session [system-prompts/data-claude-tag-claude-in-slack-reference.md:19-20]().
- **Org-Managed Identity:** Claude acts as a shared organization identity with admin-configured permissions, rather than using individual user accounts [system-prompts/data-claude-tag-claude-in-slack-reference.md:18]().
- **Snapshot Configuration:** Session tools and repository access are snapshotted when a thread starts [system-prompts/data-claude-tag-claude-in-slack-reference.md:20]().

### Integration Workflow

```mermaid
sequenceDiagram
    participant Admin as Org Admin
    participant CLI as Claude Code CLI
    participant Slack as Slack Workspace
    participant Session as Remote Session
    
    Admin->>CLI: Run /install-slack-app
    CLI-->>Admin: Open Slack Marketplace
    Admin->>Slack: Install & Configure Repos/Tools
    
    Note over Slack, Session: User mentions @Claude
    
    Slack->>Session: Initialize Session (Snapshot Config)
    Session->>Session: Execute Task
    Session-->>Slack: Post Progress/Result
```

**Sources:** [system-prompts/data-claude-tag-claude-in-slack-reference.md:1-79]()

---

## Planning and External State

When external integrations involve complex changes (like multi-file PRs), Claude uses **Plan Mode**. In this mode, the system is strictly **READ-ONLY** [system-prompts/system-reminder-plan-mode-is-active.md:20](). Claude must explore the codebase and design a strategy before exiting via `ExitPlanMode` to request user approval [system-prompts/tool-description-exitplanmode.md:8-13]().

**Sources:** [system-prompts/system-reminder-plan-mode-is-active.md:12-20](), [system-prompts/tool-description-exitplanmode.md:8-24]()

---

