<!-- source: DeepWiki mcp.deepwiki.com · repo VoltAgent/awesome-claude-code-subagents · page 7 Contributing · fetched 2026-11-19 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/settings.local.json](.claude/settings.local.json)
- [.github/workflows/enforce-plugin-version-bump.yml](.github/workflows/enforce-plugin-version-bump.yml)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [categories/03-infrastructure/README.md](categories/03-infrastructure/README.md)
- [categories/03-infrastructure/docker-expert.md](categories/03-infrastructure/docker-expert.md)
- [categories/03-infrastructure/terragrunt-expert.md](categories/03-infrastructure/terragrunt-expert.md)

</details>



This document provides a comprehensive guide for contributing new subagents to the `awesome-claude-code-subagents` repository. It covers technical requirements, file structure conventions, mandatory versioning for plugins, and the pull request workflow.

## Purpose and Scope

The contributing process ensures that new subagents integrate seamlessly with the Claude Code environment, follow consistent documentation patterns, and maintain the quality standards expected by developers. This document covers the complete lifecycle from agent design to repository integration.

## Contribution Workflow

The process follows a structured approach to maintain consistency across the 130+ specialized agents [README.md:17-18]() while ensuring proper integration with the Claude Code plugin marketplace.

### Contribution Process Flow

```mermaid
flowchart TD
    START["Start Contributing"] --> CHOOSE["Choose Category Folder"]
    CHOOSE --> DESIGN["Design Agent .md File"]
    DESIGN --> TEST["Test with Claude Code"]
    TEST --> UPDATE_FILES["Update Required Files"]
    
    subgraph "Required File Updates"
        direction TB
        MAIN_README["Update Main README.md<br/>(Alphabetical Order)"]
        CAT_README["Update Category README.md<br/>(Tables & Descriptions)"]
        VERSION_BUMP["Bump Plugin Versions<br/>(plugin.json & marketplace.json)"]
    end

    UPDATE_FILES --> MAIN_README
    UPDATE_FILES --> CAT_README
    UPDATE_FILES --> VERSION_BUMP
    VERSION_BUMP --> PR["Submit Pull Request"]
    PR --> GITHUB_ACTIONS["CI: Enforce Version Bump"]
    GITHUB_ACTIONS --> REVIEW["Code Review"]
    REVIEW --> MERGE["Merge to Main"]
```
Sources: [CONTRIBUTING.md:7-16](), [CONTRIBUTING.md:28-45](), [.github/workflows/enforce-plugin-version-bump.yml:1-7]()

### File Structure Requirements

When contributing, you must understand the repository's hierarchical organization. Agents are stored in numbered category folders [CLAUDE.md:12-23]().

```mermaid
graph TD
    subgraph "Repository Structure [Code Entity Space]"
        ROOT["/ (Root)"] --> READ_ME["README.md"]
        ROOT --> MARKET["/.claude-plugin/marketplace.json"]
        ROOT --> CATS["/categories/"]
        
        CATS --> CAT_DIR["03-infrastructure/"]
        CAT_DIR --> CAT_README["README.md"]
        CAT_DIR --> PLUGIN_DIR[".claude-plugin/"]
        PLUGIN_DIR --> PLUGIN_JSON["plugin.json"]
        CAT_DIR --> AGENT_FILE["docker-expert.md"]
    end
    
    subgraph "Logic Links"
        AGENT_FILE -.->|"Listed in"| CAT_README
        CAT_README -.->|"Linked from"| READ_ME
        PLUGIN_JSON -.->|"Version synced with"| MARKET
    end
```
Sources: [CLAUDE.md:9-23](), [CONTRIBUTING.md:30-45](), [.github/workflows/enforce-plugin-version-bump.yml:54-68]()

## Subagent Technical Requirements

Each subagent must adhere to specific structural requirements to ensure compatibility with the Claude Code environment.

### YAML Frontmatter & Template
Subagents are Markdown files with specific YAML frontmatter that Claude Code uses for auto-selection and tool permissioning [CLAUDE.md:25-34]().

| Field | Purpose | Example |
|-------|---------|---------|
| `name` | Unique identifier for the agent | `docker-expert` |
| `description` | Trigger phrase used by Claude for auto-selection | `Use when you need to build/optimize Docker images` |
| `tools` | Comma-separated list of allowed Claude Code tools | `Read, Write, Edit, Bash, Glob, Grep` |

Sources: [CLAUDE.md:29-34](), [categories/03-infrastructure/docker-expert.md:1-6]()

### Tool Assignment Guidelines
Permissions should follow the principle of least privilege based on the agent's role [CLAUDE.md:47-52]():
*   **Reviewers/Auditors**: `Read, Grep, Glob`
*   **Analysts**: `Read, Grep, Glob, WebFetch, WebSearch`
*   **Developers**: `Read, Write, Edit, Bash, Glob, Grep`
*   **Documentation**: `Read, Write, Edit, Glob, Grep, WebFetch, WebSearch`

Sources: [CLAUDE.md:49-52]()

## Versioning and Plugin Updates

When modifying existing content or adding new agents, you **MUST** update version numbers to ensure users receive updates via `claude plugin update` [CONTRIBUTING.md:46-48]().

1.  **Category Plugin**: Update `version` in `categories/<category>/.claude-plugin/plugin.json` [CONTRIBUTING.md:50-52]().
2.  **Marketplace Manifest**: Update the corresponding entry in `.claude-plugin/marketplace.json` to match the category version [CONTRIBUTING.md:54-56]().

### CI Enforcement
The repository uses a GitHub Action to validate that versions are bumped whenever a Markdown file in a category changes [.github/workflows/enforce-plugin-version-bump.yml:38-49](). It also checks for version parity between the category and the root marketplace manifest [.github/workflows/enforce-plugin-version-bump.yml:54-77]().

Sources: [CONTRIBUTING.md:46-56](), [.github/workflows/enforce-plugin-version-bump.yml:1-82]()

## Pull Request Process

To submit your contribution, follow these steps:

1.  **Fork and Branch**: Create a feature branch (e.g., `feature/new-subagent`) [CONTRIBUTING.md:83-84]().
2.  **Implement**: Create the agent file following the template in `categories/` [CONTRIBUTING.md:85]().
3.  **Update Manifests**:
    *   Add the agent to the main `README.md` category section in alphabetical order [CONTRIBUTING.md:32-35]().
    *   Add a detailed description to the category `README.md` and update the "Quick Selection Guide" table [CONTRIBUTING.md:37-40]().
    *   Bump versions in `plugin.json` and `marketplace.json` [CONTRIBUTING.md:46-56]().
4.  **Verify**: Ensure all links work and test the agent locally in Claude Code [CONTRIBUTING.md:89-90]().
5.  **Submit**: Open a PR with a clear description of the agent's purpose [CONTRIBUTING.md:90]().

### Quality Guidelines
*   Include clear role definitions and expertise areas [CONTRIBUTING.md:20-21]().
*   Provide a **Communication Protocol** section with JSON examples for inter-agent data flow [CONTRIBUTING.md:23](), [categories/03-infrastructure/docker-expert.md:117-132]().
*   Define a structured **Development Workflow** with implementation phases [CLAUDE.md:43-45]().

Sources: [CONTRIBUTING.md:19-27](), [CONTRIBUTING.md:81-91](), [CLAUDE.md:54-62]()

---

