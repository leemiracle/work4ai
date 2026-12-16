<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/claude-code · page 5 Plugins & Marketplace · fetched 2026-11-19 -->

# Plugins & Marketplace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [README.md](README.md)
- [demo.gif](demo.gif)
- [plugins/README.md](plugins/README.md)

</details>



This page provides a high-level overview of how Claude Code plugins work within this repository, covering the `claude-code-plugins` marketplace manifest, plugin structure and development guidelines, and repository-level slash commands. Plugins extend Claude Code with custom slash commands, specialized agents, hooks, and MCP servers [plugins/README.md:1-7]().

As a PARENT page, this document summarizes plugin discovery, packaging, and internal commands. For detailed technical specifications, refer to the child pages:
- [Plugin Marketplace & Discovery](#5.1)
- [Plugin Structure & Development](#5.2)
- [Repository Slash Commands](#5.3)

Sources: [.claude-plugin/marketplace.json:1-184](), [plugins/README.md:1-7]()

## 5.1. Plugin Marketplace & Discovery

The `claude-code-plugins` marketplace is defined in [.claude-plugin/marketplace.json:1-184]() and provides metadata for official plugins. While plugins are developed externally in `claude-plugins-official`, the marketplace manifest lists entries using `git-subdir` sources pointing to GitHub (`https://github.com/anthropics/claude-plugins-official.git`) [.claude-plugin/marketplace.json:10-184]().

Categories include development tools, productivity helpers, learning outputs, and security guidance [.claude-plugin/marketplace.json:20-184](). Users discover and install plugins via the `/plugin` command within Claude Code [plugins/README.md:25-25]().

```mermaid
graph TB
    marketplace["marketplace.json"]
    plugins["plugins[]"]
    codeReview["code-review"]
    featureDev["feature-dev"]
    hookify["hookify"]
    pluginDev["plugin-dev"]
    ralphLoop["ralph-loop"]
    securityGuidance["security-guidance"]
    
    sourceGit["git-subdir:claude-plugins-official"]
    
    marketplace --> plugins
    plugins --> codeReview
    plugins --> featureDev
    plugins --> hookify
    plugins --> pluginDev
    plugins --> ralphLoop
    plugins --> securityGuidance
    
    codeReview -.->|"source"| sourceGit
    featureDev -.->|"source"| sourceGit
    hookify -.->|"source"| sourceGit
    pluginDev -.->|"source"| sourceGit
    ralphLoop -.->|"source"| sourceGit
    securityGuidance -.->|"source"| sourceGit
```
**Diagram: Marketplace Manifest and Git Subdirectory Sources**

For details on the `marketplace.json` structure, plugin categories, and installation workflows, see [Plugin Marketplace & Discovery](#5.1).

Sources: [.claude-plugin/marketplace.json:1-184](), [plugins/README.md:25-25]()

## 5.2. Plugin Structure & Development

Claude Code plugins follow a standardized layout containing metadata, commands, agents, skills, hooks, and optional MCP server configs [plugins/README.md:29-43](). While this repository houses the marketplace manifest, official plugins now live externally in the `claude-plugins-official` repository [README.md:48-50](), [plugins/README.md:1-3]().

```mermaid
graph TD
    PluginRoot["plugin-dir"] --> Meta[".claude-plugin/plugin.json"]
    PluginRoot --> Cmds["commands/"]
    PluginRoot --> Agents["agents/"]
    PluginRoot --> Skills["skills/"]
    PluginRoot --> Hooks["hooks/"]
    PluginRoot --> Mcp[".mcp.json"]
```
**Diagram: Standard Plugin Layout**

For details on authoring guides, manifest parameters, and plugin source organization, see [Plugin Structure & Development](#5.2).

Sources: [.claude-plugin/marketplace.json:1-184](), [plugins/README.md:29-43]()

## 5.3. Repository Slash Commands

In addition to external plugins, this repository incorporates specific internal workflows under `.claude/commands/` (such as `/dedupe`, `/triage-issue`, and `/commit-push-pr`) along with supporting shell scripts like `gh.sh`, `edit-issue-labels.sh`, and `comment-on-duplicates.sh`. These workflows automate issue management, deduplication, and GitHub PR creation directly within the repository.

```mermaid
graph TD
    UserCommand["UserCommand"] --> DedupCmd["/dedupe"]
    UserCommand --> TriageCmd["/triage-issue"]
    UserCommand --> CommitCmd["/commit-push-pr"]
    
    DedupCmd --> GhScript["gh.sh"]
    TriageCmd --> EditLabels["edit-issue-labels.sh"]
    CommitCmd --> GhScript
```
**Diagram: Repository Slash Commands and Scripts**

For details on repository workflow commands and helper scripts, see [Repository Slash Commands](#5.3).

Sources: [README.md:7](), [.claude-plugin/marketplace.json:1-184]()

---

