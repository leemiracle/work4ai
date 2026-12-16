<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/claude-plugins-official · page 5 Internal Plugins · fetched 2026-11-22 -->

# Internal Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.github/bump-tracking.json](.github/bump-tracking.json)
- [plugins/agent-sdk-dev/.claude-plugin/plugin.json](plugins/agent-sdk-dev/.claude-plugin/plugin.json)
- [plugins/agent-sdk-dev/README.md](plugins/agent-sdk-dev/README.md)
- [plugins/commit-commands/.claude-plugin/plugin.json](plugins/commit-commands/.claude-plugin/plugin.json)
- [plugins/commit-commands/README.md](plugins/commit-commands/README.md)
- [plugins/explanatory-output-style/.claude-plugin/plugin.json](plugins/explanatory-output-style/.claude-plugin/plugin.json)
- [plugins/feature-dev/.claude-plugin/plugin.json](plugins/feature-dev/.claude-plugin/plugin.json)
- [plugins/feature-dev/README.md](plugins/feature-dev/README.md)
- [plugins/frontend-design/.claude-plugin/plugin.json](plugins/frontend-design/.claude-plugin/plugin.json)
- [plugins/hookify/.claude-plugin/plugin.json](plugins/hookify/.claude-plugin/plugin.json)
- [plugins/learning-output-style/.claude-plugin/plugin.json](plugins/learning-output-style/.claude-plugin/plugin.json)
- [plugins/pr-review-toolkit/.claude-plugin/plugin.json](plugins/pr-review-toolkit/.claude-plugin/plugin.json)
- [plugins/security-guidance/.claude-plugin/plugin.json](plugins/security-guidance/.claude-plugin/plugin.json)
- [plugins/security-guidance/hooks/ensure_agent_sdk.py](plugins/security-guidance/hooks/ensure_agent_sdk.py)
- [plugins/security-guidance/tests/test_bootstrap_spawn_cwd.py](plugins/security-guidance/tests/test_bootstrap_spawn_cwd.py)
- [plugins/security-guidance/tests/test_interp_reparse_metric.py](plugins/security-guidance/tests/test_interp_reparse_metric.py)
- [plugins/security-guidance/tests/test_sdk_install_timeout.py](plugins/security-guidance/tests/test_sdk_install_timeout.py)

</details>



## Purpose and scope

This page summarizes Anthropic-developed plugins in `plugins/`, grouped by role. It is an orientation page; category pages cover individual plugins and their implementation details. The marketplace identifies Anthropic as its owner and registers plugins from the repository alongside external entries. [`.claude-plugin/marketplace.json:1-8`]() [`.claude-plugin/marketplace.json:22-65`]()

**Sources:** [`.claude-plugin/marketplace.json:1-8`]() [`.claude-plugin/marketplace.json:22-65`]()

## Overview

Internal plugins cover several connected parts of Claude Code work: setting up projects and creating plugins, supporting development and review, adding language intelligence, and providing specialized workflow, security, reporting, and domain tools. The marketplace registry is the shared directory for these extensions; its entries include plugin names, descriptions, authors, categories, and sources. [`.claude-plugin/marketplace.json:1-8`]() [`.claude-plugin/marketplace.json:22-65`]()

The following diagrams relate user-facing plugin roles to names used in the codebase. They are high-level navigation aids; see the linked category pages for details.

**Sources:** [`.claude-plugin/marketplace.json:1-8`]() [`.claude-plugin/marketplace.json:22-65`]() [`plugins/security-guidance/.claude-plugin/plugin.json:1-10`]() [`plugins/explanatory-output-style/.claude-plugin/plugin.json:1-9`]()

### Category map: development and review

**Natural-language roles to plugin entities**

```mermaid
flowchart LR
    Setup["Set up a project"] --> SetupPlugin["claude-code-setup"]
    Create["Develop plugins"] --> DevPlugin["plugin-dev"]
    BuildSDK["Develop Agent SDK apps"] --> SDKPlugin["agent-sdk-dev"]
    Review["Review code and changes"] --> ReviewPlugin["code-review"]
    Review --> PRToolkit["pr-review-toolkit"]
    Security["Review generated code for security"] --> SecurityPlugin["security-guidance"]
```

**Sources:** [`.claude-plugin/marketplace.json:56-65`]() [`plugins/security-guidance/.claude-plugin/plugin.json:1-10`]()

### Category map: workflow and learning

**Natural-language roles to plugin entities**

```mermaid
flowchart LR
    Commit["Manage commits"] --> CommitPlugin["commit-commands"]
    Hooks["Create behavior-prevention hooks"] --> HookifyPlugin["hookify"]
    Explain["Explain implementation choices"] --> ExplainPlugin["explanatory-output-style"]
    Learn["Support interactive learning"] --> LearnPlugin["learning-output-style"]
    Design["Implement frontend design"] --> DesignPlugin["frontend-design"]
```

**Sources:** [`plugins/explanatory-output-style/.claude-plugin/plugin.json:1-9`]() [`plugins/learning-output-style/.claude-plugin/plugin.json:1-9`]() [`plugins/frontend-design/.claude-plugin/plugin.json:1-8`]() [`plugins/hookify/.claude-plugin/plugin.json:1-9`]()

## Plugin catalog

The categories below organize internal plugins by their primary role. Marketplace categories are registry metadata and may not correspond one-to-one with these documentation groups. For plugin-level inventories and implementation details, see the relevant child page.

| Category | Focus | Details |
|---|---|---|
| Development & Setup Tools | Plugin development, project setup, documentation management, and skill or MCP server creation | [Development & Setup Tools](#5.1) |
| Code Quality & Development Agents | Validation, code quality, feature work, and review agents | [Code Quality & Development Agents](#5.2) |
| Language Server Plugins | Code intelligence for supported languages | [Language Server Plugins](#5.3) |
| Playground System | Interactive HTML review interfaces and templates | [Playground System](#5.4) |
| Workflow and Utility Plugins | Commit workflows, hook creation, output styles, design, and MCP utilities | [Workflow and Utility Plugins](#5.5) |
| Security Plugins | Hook-based security guidance and agentic scanning | [Security Plugins](#5.6) |
| Code Modernization Plugin | Legacy-code migration workflows and orchestration | [Code Modernization Plugin](#5.7) |
| Reporting and Analysis Plugins | Impact reports, token-use analysis, and project status artifacts | [Reporting and Analysis Plugins](#5.8) |
| Specialized Domain Plugins | Math, hardware onboarding, and other focused workflows | [Specialized Domain Plugins](#5.9) |
| Claude for Manufacturing | Manufacturing-oriented skills, connectors, and conventions | [Claude for Manufacturing](#5.10) |
| Champion Kit | Tools and skills for Claude Code champions | [Champion Kit](#5.11) |
| Theme Examples (Terminal UI Hooks) | Terminal visual themes implemented through hooks | [Theme Examples (Terminal UI Hooks)](#5.12) |

**Sources:** [`.claude-plugin/marketplace.json:1-8`]() [`.claude-plugin/marketplace.json:22-65`]()

## Plugin categories

### Development & Setup Tools (5.1)

Tools for plugin development, codebase setup, project documentation management, skill creation, and MCP server development. For details, see [Development & Setup Tools](#5.1).

**Sources:** [`.claude-plugin/marketplace.json:56-65`]()

### Code Quality & Development Agents (5.2)

Agents and workflows for plugin validation, skill review, code simplification, feature development, and pull-request review. For details, see [Code Quality & Development Agents](#5.2).

**Sources:** [`.claude-plugin/marketplace.json:56-65`]() [`plugins/pr-review-toolkit/.claude-plugin/plugin.json:1-9`]()

### Language Server Plugins (5.3)

Language Server Protocol plugins provide code intelligence across supported languages. For details, see [Language Server Plugins](#5.3).

**Sources:** [`.claude-plugin/marketplace.json:1-8`]()

### Playground System (5.4)

The playground plugin and its templates support interactive HTML review interfaces. For details, see [Playground System](#5.4).

**Sources:** [`.claude-plugin/marketplace.json:1-8`]()

### Workflow and Utility Plugins (5.5)

This group includes `commit-commands`, `hookify`, `explanatory-output-style`, `learning-output-style`, `frontend-design`, and `mcp-tunnels`. The output-style manifests describe educational insights and interactive learning, while `hookify` is described as a way to create hooks from conversation patterns. For details, see [Workflow and Utility Plugins](#5.5). [`plugins/explanatory-output-style/.claude-plugin/plugin.json:1-9`]() [`plugins/learning-output-style/.claude-plugin/plugin.json:1-9`]() [`plugins/frontend-design/.claude-plugin/plugin.json:1-8`]() [`plugins/hookify/.claude-plugin/plugin.json:1-9`]()

**Sources:** [`plugins/explanatory-output-style/.claude-plugin/plugin.json:1-9`]() [`plugins/learning-output-style/.claude-plugin/plugin.json:1-9`]() [`plugins/frontend-design/.claude-plugin/plugin.json:1-8`]() [`plugins/hookify/.claude-plugin/plugin.json:1-9`]()

### Security Plugins (5.6)

The security-focused group covers `security-guidance` and `claude-security`. The `security-guidance` manifest describes pattern-based warnings on edits, diff review, and agentic commit review. For details, see [Security Plugins](#5.6). [`plugins/security-guidance/.claude-plugin/plugin.json:1-10`]()

**Sources:** [`plugins/security-guidance/.claude-plugin/plugin.json:1-10`]()

### Code Modernization Plugin (5.7)

The `code-modernization` plugin organizes legacy-code migration around commands, multi-agent workflows, and human-in-the-loop gates. For details, see [Code Modernization Plugin](#5.7).

**Sources:** [`.claude-plugin/marketplace.json:1-8`]()

### Reporting and Analysis Plugins (5.8)

This category groups `receipts`, `session-report`, and `project-artifact`, covering impact reporting, token-use analysis, and living project status pages. For details, see [Reporting and Analysis Plugins](#5.8).

**Sources:** [`.claude-plugin/marketplace.json:1-8`]()

### Specialized Domain Plugins (5.9)

Focused tools include `math-olympiad`, `math-proof`, `mcp-tunnels`, and `cwc-makers`. For details, see [Specialized Domain Plugins](#5.9).

**Sources:** [`.claude-plugin/marketplace.json:1-8`]()

### Claude for Manufacturing (5.10)

This reference implementation brings together manufacturing-focused skills, onboarding, connectors, and shared conventions. For details, see [Claude for Manufacturing](#5.10).

**Sources:** [`.claude-plugin/marketplace.json:1-8`]()

### Champion Kit (5.11)

The `champion-kit` plugin groups skills and an agent for supporting Claude Code champions. For details, see [Champion Kit](#5.11).

**Sources:** [`.claude-plugin/marketplace.json:1-8`]()

### Theme Examples (Terminal UI Hooks) (5.12)

The `theme-examples` plugin demonstrates custom terminal visuals through hooks and animated scenes. For details, see [Theme Examples (Terminal UI Hooks)](#5.12).

**Sources:** [`.claude-plugin/marketplace.json:1-8`]()

---

