# Page: Overview — SpecterOps Skills Repository

# Overview — SpecterOps Skills Repository

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/plugins/marketplace.json](.agents/plugins/marketplace.json)
- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [tools/maintenance/catalog.toml](tools/maintenance/catalog.toml)

</details>



The SpecterOps Skills Repository is a centralized, modular collection of reusable offensive security capabilities, automated review pipelines, reporting utilities, and engineering workflows tailored for AI assistants such as OpenAI Codex and Claude Code [README.md:1-3](). The repository bridges advanced offensive tradecraft, adversary simulation frameworks (like Cobalt Strike, Mythic, and Outflank C2), and security engineering with agent-driven automation.

For comprehensive installation guides, environment bootstrapping, and configuration instructions, see [Getting Started — Installation and Setup](#1.1). For structural conventions, marketplace schemas, and directory layouts, see [Plugin and Skill Architecture](#1.2).

---

## Repository Structure and Core Components

The repository is organized around a modular plugin architecture where each capability is isolated within its own directory under `plugins/` [README.md:70](). These plugins expose standardized manifests for Codex (`.codex-plugin/plugin.json`) [README.md:7](), Claude Code (`.claude-plugin/plugin.json`) [README.md:70](), and agent marketplaces (`.agents/plugins/marketplace.json`) [.agents/plugins/marketplace.json:1-6](). Additionally, the centralized catalog manifest (`tools/maintenance/catalog.toml`) defines publication surfaces and protocol requirements [tools/maintenance/catalog.toml:1-104]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq[""User Intent / Natural Language Prompt""]
        Assistant[""AI Assistant (Codex / Claude Code)""]
    end

    subgraph "Code Entity Space"
        MarketplaceJSON[""Marketplace Manifest (.claude-plugin/marketplace.json)""]
        CatalogTOML[""Catalog Manifest (tools/maintenance/catalog.toml)""]
        PluginDir[""Plugin Directory (plugins/<name>/)""]
        CodexPlugin[""Codex Manifest (.codex-plugin/plugin.json)""]
        ClaudePlugin[""Claude Manifest (.claude-plugin/plugin.json)""]
        SkillDir[""Skill Instructions (skills/ or plugin skills)""]
        MCPConfig[""MCP Integration (stdio/HTTP bindings)""]
    end

    UserReq --> Assistant
    Assistant --> MarketplaceJSON
    MarketplaceJSON --> CatalogTOML
    CatalogTOML --> PluginDir
    PluginDir --> CodexPlugin
    PluginDir --> ClaudePlugin
    PluginDir --> SkillDir
    PluginDir --> MCPConfig

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [README.md:1-133](), [.claude-plugin/marketplace.json:1-152](), [.agents/plugins/marketplace.json:1-308](), [tools/maintenance/catalog.toml:1-104]()*

---

## Modular Plugin and Integration Architecture

The repository supports multiple consumption models depending on the target AI assistant or workflow runner:

1. **Full Plugins**: Complete packages containing agent definitions, commands, hooks, standalone skills, and Model Context Protocol (MCP) server configurations (e.g., BloodHound, Ghostwriter, Binary Ninja) [README.md:7-66, 107-133]().
2. **Standalone Skills**: Lightweight instruction files (`SKILL.md`) that can be installed independently via `npx skills` without deploying full plugin binaries or hook execution layers [README.md:86-93]().
3. **Agent Definitions**: Specialized subagent TOML configurations under `agents/` that define specific operational personas, sandbox policies, model parameters, and routing rules.
4. **MCP Integrations**: Declarative stdio and HTTP/websocket server bindings configured in environment files or assistant configuration files (e.g., `~/.codex/config.toml`) [README.md:31-66]().

```mermaid
graph TD
    subgraph "Execution Surface"
        CodexRunner[""Codex Runtime Engine""]
        ClaudeRunner[""Claude Code CLI""]
        NPXSkills[""Standalone npx skills""]
    end

    subgraph "Entity Implementation"
        CodexManifest[""Codex Plugin Manifest (.codex-plugin/plugin.json)""]
        ClaudeManifest[""Claude Plugin Manifest (.claude-plugin/plugin.json)""]
        SkillFile[""Skill Definition (SKILL.md)""]
        MCPServer[""MCP Server Stdio Binding (mcp_servers)""]
    end

    CodexRunner --> CodexManifest
    ClaudeRunner --> ClaudeManifest
    NPXSkills --> SkillFile
    CodexManifest --> MCPServer
    ClaudeManifest --> MCPServer

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [README.md:7-99](), [.claude-plugin/marketplace.json:1-152](), [tools/maintenance/catalog.toml:1-104]()*

---

## Child Pages

- **[Getting Started — Installation and Setup](#1.1)** — Covers marketplace registration for Codex and Claude Code, `npx skills` installation options, external MCP server setup (BloodHound, Ghostwriter, Binary Ninja, Ghidra), and contributor environment setup [README.md:5-105]().
- **[Plugin and Skill Architecture](#1.2)** — Details the structural conventions, directory layouts (`plugins/<name>/`), manifest schemas, `catalog.toml` publication surfaces, ownership tracking (`ownership.json`), and skill frontmatter standards [README.md:70](), [.claude-plugin/marketplace.json:1-152](), [tools/maintenance/catalog.toml:1-104]().

---

# Page: Getting Started — Installation and Setup

# Getting Started — Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/plugins/marketplace.json](.agents/plugins/marketplace.json)
- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [tools/maintenance/catalog.toml](tools/maintenance/catalog.toml)

</details>



## Purpose and Scope

This page covers the installation, configuration, and environment setup for the SpecterOps skills repository [README.md:1-3](). It details how to consume plugins using the Codex and Claude Code marketplace ecosystems [README.md:5-84](), install standalone skills using `npx` [README.md:86-100](), configure external Model Context Protocol (MCP) servers for services like BloodHound and Ghostwriter [README.md:17-67](), and bootstrap a full development and validation environment for repository contributors [CONTRIBUTING.md:14-34]().

---

## 1. Plugin Marketplace Installation (Codex & Claude Code)

The repository provides modular offensive security and engineering capabilities packaged as plugins under `plugins/` [README.md:70](). Each plugin contains manifests tailored for specific AI assistant surfaces.

### Codex Plugin Installation
Codex consumes plugins via local paths or remote Git repositories registered through the Codex marketplace CLI or interface [README.md:9-16](). 

To add the marketplace and install plugins:
```bash
codex plugin marketplace add /Users/<user>/Projects/skills
# or
codex plugin marketplace add SpecterOps/skills
```
Once registered, open Codex and install the desired plugins directly from the `/plugins` interface [README.md:15](). Each Codex plugin includes a manifest located at `.codex-plugin/plugin.json` [README.md:7]().

### Claude Code Plugin Installation
Claude Code manages plugins using centralized marketplace metadata defined in `.claude-plugin/marketplace.json` [.claude-plugin/marketplace.json:1-9](). 

For local development or hosted repositories, use the interactive Claude Code CLI commands:
```text
/plugin marketplace add /Users/<user>/Projects/skills
/plugin install <plugin-name>@specterops-skills
```
Alternatively, for remote repository deployments:
```text
/plugin marketplace add SpecterOps/skills
/plugin install <plugin-name>@specterops-skills
```

```mermaid
graph TD
    User["User Workspace"] -->|Run command| CodexCLI["Codex CLI /plugins"]
    User -->|Run command| ClaudeCLI["Claude Code /plugin install"]
    
    SubspaceCodex["Codex Environment"] -->|Reads manifest| CodexManifest[".codex-plugin/plugin.json"]
    SubspaceClaude["Claude Environment"] -->|Reads index| ClaudeMarket[".claude-plugin/marketplace.json"]
    
    CodexCLI -.-> SubspaceCodex
    ClaudeCLI -.-> SubspaceClaude
    
    SubspaceClaude -->|Resolves source| PluginDir["plugins/<name>/"]
    SubspaceCodex -->|Resolves source| PluginDir
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 1: Natural Language Marketplace Registration to Plugin Directory Entity Mapping*

Sources: [README.md:5-84](), [.claude-plugin/marketplace.json:1-11]()

---

## 2. Standalone Skill Installation via `npx skills`

When full plugin infrastructure (such as MCP configurations, hooks, or custom agent runtimes) is unnecessary, operators can install raw skill markdown instructions using `npx skills` [README.md:86-88]().

To list available skills or install specific skills globally across supported agents:
```bash
npx skills add SpecterOps/skills --list
npx skills add SpecterOps/skills --skill <skill-name> --agent claude-code --agent codex --global
```

For local testing and offline skill iteration:
```bash
npx skills add /Users/<user>/Projects/skills --list
```
This utility extracts skill prompts without modifying local workspace configuration files or establishing active IPC links [README.md:86-88]().

Sources: [README.md:86-100]()

---

## 3. Model Context Protocol (MCP) Server Configuration

Certain plugins (such as `bloodhound`, `report-drafting`, and `reverse-engineering`) leverage external Model Context Protocol (MCP) servers to interact with local or remote APIs [README.md:119,122,123](). Codex relies on declarative `mcp_servers` configuration blocks inside `~/.codex/config.toml` or project-level `.codex/config.toml` files [README.md:17-20]().

Operators must clone or install external MCP servers manually and supply the required execution parameters and environmental variables [README.md:17-20]().

### BloodHound and Ghostwriter MCP Stanzas
Example configurations for BloodHound and Ghostwriter stdio servers:

```toml
[mcp_servers.bloodhound_mcp]
command = "uv"
args = ["--directory", "/path/to/bloodhound-mcp", "run", "main.py"]

[mcp_servers.bloodhound_mcp.env]
BLOODHOUND_DOMAIN = "YOUR_DOMAIN"
BLOODHOUND_TOKEN_ID = "YOUR_TOKEN_ID"
BLOODHOUND_TOKEN_KEY = "YOUR_TOKEN_KEY"
BLOODHOUND_SCHEME = "https"
BLOODHOUND_PORT = "443"

[mcp_servers.ghostwriter]
command = "uv"
args = ["--directory", "/path/to/GhostWriterMCP", "run", "python", "-m", "ghostwritermcp.server"]

[mcp_servers.ghostwriter.env]
GHOSTWRITER_URL = "https://ghostwriter.example.com/"
GHOSTWRITER_API_KEY = "YOUR_API_KEY"
GHOSTWRITER_CA_BUNDLE = "/path/to/ca-bundle.crt"
GHOSTWRITER_OPLOG_ID = "123"
GHOSTWRITER_OPERATOR = "your-callsign"
GHOSTWRITER_SOURCE_IP = "10.0.0.5"
```

### Binary Ninja MCP Stanza
For binary analysis capabilities using Binary Ninja:

```toml
[mcp_servers.binary_ninja_mcp]
command = "npx"
args = ["-y", "binary-ninja-mcp", "--host", "localhost", "--port", "9009"]
```

After modifying MCP configuration files, restart Codex and verify tool availability under `/mcp` [README.md:66]().

```mermaid
graph TD
    CodexRuntime["Codex Assistant Runtime"] -->|Spawns via stdio| BloodhoundMCP["mcp_servers.bloodhound_mcp"]
    CodexRuntime -->|Spawns via stdio| GhostwriterMCP["mcp_servers.ghostwriter.server"]
    CodexRuntime -->|Spawns via npx| BinjaMCP["mcp_servers.binary_ninja_mcp"]

    BloodhoundMCP -->|Executes| UVRunner1["uv run main.py"]
    GhostwriterMCP -->|Executes| UVRunner2["uv run python -m ghostwritermcp.server"]
    BinjaMCP -->|Executes| NodeRunner["npx binary-ninja-mcp"]

    UVRunner1 -->|Queries API| BloodHoundAPI["BloodHound Enterprise API"]
    UVRunner2 -->|Syncs findings| GhostwriterAPI["Ghostwriter Platform API"]
    NodeRunner -->|Analyzes binaries| BinaryNinja["Binary Ninja Core"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 2: Model Context Protocol (MCP) Server Process Topology and External System Integration*

Sources: [README.md:17-67]()

---

## 4. Contributor Environment Setup and Validation

Contributors modifying plugins, validation checks, or automation scripts must configure a strict local or containerized development environment [CONTRIBUTING.md:14-22]().

### Toolchain Dependencies
The repository enforces specific toolchain versions defined in `tools/maintenance/toolchain.toml`:
* **Python**: Version 3.13 [CONTRIBUTING.md:16]()
* **Go**: Version 1.22 or newer [CONTRIBUTING.md:16]()
* **Task Runner**: `just` (v1.58.0 locked) [.devcontainer/devcontainer.json:10]()
* **Package Manager**: `uv` [CONTRIBUTING.md:16]()

### Dev Container Setup
The repository includes a complete Dev Container configuration `.devcontainer/devcontainer.json` based on Python 3.13 Trixie [.devcontainer/devcontainer.json:3](). Opening the repository in a Dev Container-compatible editor automatically runs the post-create bootstrap sequence [.devcontainer/devcontainer.json:10]():
```json
"postCreateCommand": "python3.13 -m tools.repo_maintenance.bootstrap_uv ensure && cargo install just --version 1.58.0 --locked && just setup && just doctor"
```

### Local Setup Instructions
To initialize the workspace manually without a container:
```bash
just bootstrap-uv
just setup
just doctor
```
These commands create repository-local isolated environments and verify system integrity [CONTRIBUTING.md:27-34]().

### Validation Gates
Before submitting changes via a pull request, run the read-only validation suite to check policies, catalogs, inventories, and linters [CONTRIBUTING.md:36-42]():
```bash
just check
```

Specific sub-checks can be executed independently:
```bash
just fmt-check
just validate
just test
just go-review-test
just check-catalog
just check-inventory
```

Sources: [CONTRIBUTING.md:14-65](), [.devcontainer/devcontainer.json:1-12]()

---

# Page: Plugin and Skill Architecture

# Plugin and Skill Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/plugins/marketplace.json](.agents/plugins/marketplace.json)
- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [README.md](README.md)
- [plugins/README.md](plugins/README.md)
- [plugins/c2-outflankc2/assets/icon.png](plugins/c2-outflankc2/assets/icon.png)
- [plugins/c2-outflankc2/assets/icon.svg](plugins/c2-outflankc2/assets/icon.svg)
- [plugins/c2-outflankc2/assets/logo.svg](plugins/c2-outflankc2/assets/logo.svg)
- [plugins/c2-outflankc2/skills/oc2-bof-script-development/assets/icon.png](plugins/c2-outflankc2/skills/oc2-bof-script-development/assets/icon.png)
- [plugins/c2-outflankc2/skills/oc2-bof-script-development/assets/icon.svg](plugins/c2-outflankc2/skills/oc2-bof-script-development/assets/icon.svg)
- [plugins/c2-outflankc2/skills/oc2-bot-development/assets/icon.png](plugins/c2-outflankc2/skills/oc2-bot-development/assets/icon.png)
- [plugins/c2-outflankc2/skills/oc2-bot-development/assets/icon.svg](plugins/c2-outflankc2/skills/oc2-bot-development/assets/icon.svg)
- [tools/maintenance/catalog.toml](tools/maintenance/catalog.toml)
- [tools/maintenance/schemas/codex-plugin.schema.json](tools/maintenance/schemas/codex-plugin.schema.json)
- [tools/maintenance/schemas/ownership.schema.json](tools/maintenance/schemas/ownership.schema.json)

</details>



## Purpose and Scope

This page documents the structural conventions, layout requirements, metadata schemas, and publication mechanisms for plugins, standalone skills, and agent definitions within the SpecterOps skills repository. It outlines how components are organized under `plugins/` and `skills/`, how they conform to manifests such as `.codex-plugin/plugin.json` and `.claude-plugin/plugin.json`, and how the repository manages release surfaces through `catalog.toml` and validation pipelines `[README.md:1-133](), [tools/maintenance/catalog.toml:1-104]()`.

---

## Plugin Directory Layout and Manifest Conventions

Each plugin is self-contained within the `plugins/<plugin-name>/` directory. The architectural layout standardizes metadata configuration, skill packaging, branding assets, and maintainer ownership tracking. 

The standard layout comprises:
- `.codex-plugin/plugin.json`: Codex-specific plugin metadata manifest adhering to `tools/maintenance/schemas/codex-plugin.schema.json` `[README.md:5-7](), [tools/maintenance/schemas/codex-plugin.schema.json:1-32]()`.
- `.claude-plugin/plugin.json`: Claude Code-specific plugin configuration and command bindings `[README.md:68-70]()`.
- `skills/`: Directory holding individual skill subdirectories or Markdown instructions `[README.md:68-70]()`.
- `assets/`: Optional visual branding assets (e.g., `icon.svg`, `logo.svg`) `[plugins/c2-outflankc2/assets/icon.svg:1-7]()`.
- `ownership.json`: Defines primary maintainers and security contact metadata for the plugin package.

```mermaid
graph TD
    Root["Repository Root"] --> PluginsDir["plugins/"]
    PluginsDir --> PluginAlpha["plugins/<plugin-name>/"]
    
    PluginAlpha --> CodexManifest[".codex-plugin/plugin.json"]
    PluginAlpha --> ClaudeManifest[".claude-plugin/plugin.json"]
    PluginAlpha --> SkillsDir["skills/"]
    PluginAlpha --> AssetsDir["assets/"]
    PluginAlpha --> OwnershipJson["ownership.json"]

    CodexManifest -->|"Schema Validation"| CodexSchema["tools/maintenance/schemas/codex-plugin.schema.json"]
    ClaudeManifest -->|"Marketplace Mapping"| ClaudeMarketplace[".claude-plugin/marketplace.json"]
    OwnershipJson -->|"Policy Enforcement"| OwnershipSchema["tools/maintenance/schemas/ownership.schema.json"]

    classDef default fill:#FFFFFF,stroke:#000000,stroke-width:1px;
    class Root,PluginsDir,PluginAlpha,CodexManifest,ClaudeManifest,SkillsDir,AssetsDir,OwnershipJson,CodexSchema,ClaudeMarketplace,OwnershipSchema default;
```

Sources: `[README.md:1-133](), [.claude-plugin/marketplace.json:1-152](), [tools/maintenance/schemas/codex-plugin.schema.json:1-32](), [plugins/c2-outflankc2/assets/icon.svg:1-7]()`

---

## Standalone Skills and SKILL.md Format

In addition to multi-component plugins, the repository hosts standalone skills located directly under the root `skills/` directory or within plugin-specific `skills/` directories `[README.md:86-100]()`. 

Every skill is defined primarily through a `SKILL.md` file. The file utilizes YAML frontmatter block headers followed by Markdown instructions that guide the AI assistant in performing specialized operations (such as code reviews, protocol analysis, or offensive tooling invocation).

A typical `SKILL.md` structure contains:
- **Frontmatter**: Defines metadata fields including skill name, version, description, and agent capability bindings.
- **Context & Directives**: System prompts and execution instructions.
- **Workflow Steps**: Step-by-step logic detailing how the AI assistant should parse inputs, run scripts, or evaluate outputs.

Sources: `[README.md:86-100]()`

---

## Agent Configurations and Routing Schemas

Specialized subagents are defined using TOML and YAML configurations under agent directories (e.g., `agents/` and `.agents/`) `[README.md:1-133]()`. These files declare model parameters, sandbox execution constraints, allowed skill boundaries, and inter-agent delegation routing rules. 

Marketplace integrations register these configurations collectively, mapping local source paths to distinct operational categories (e.g., *Productivity*, *Security*, *Infrastructure*) `[.agents/plugins/marketplace.json:1-267]()`. Each agent definition controls the contextual window, operational safety rails, and tool-invocation permissions available during runtime sessions.

Sources: `[.agents/plugins/marketplace.json:1-267]()`

---

## Marketplace Metadata Schemas and Catalog Publication Surfaces

Publishing surfaces and external marketplace registrations are governed by centralized catalog configurations. The repository maintains primary indexing via `tools/maintenance/catalog.toml` and marketplace indexes such as `.claude-plugin/marketplace.json` and `.agents/plugins/marketplace.json` `[.claude-plugin/marketplace.json:1-152](), [.agents/plugins/marketplace.json:1-267](), [tools/maintenance/catalog.toml:1-104]()`.

The `catalog.toml` manifest enumerates all available plugins, declaring their target publication surfaces (e.g., `codex`, `claude`) and optional requirements like manual Model Context Protocol (MCP) configuration `[tools/maintenance/catalog.toml:1-105]`.

```mermaid
graph TD
    CatalogToml["tools/maintenance/catalog.toml"] -->|Defines Surfaces| GeneratorScript["Catalog Generator Script"]
    ClaudeMarketplace[".claude-plugin/marketplace.json"] -->|Metadata Binding| MarketplacePluginList["Marketplace Plugin Index"]
    CodexSchema["tools/maintenance/schemas/codex-plugin.schema.json"] -->|Validates| CodexPluginJson[".codex-plugin/plugin.json"]

    GeneratorScript -->|Updates Table| ReadmeCatalog["README.md Plugin Catalog Table"]
    MarketplacePluginList -->|Consumed By| ClaudeCode["Claude Code CLI Engine"]
    CodexPluginJson -->|Consumed By| CodexClient["Codex Plugin Marketplace"]

    classDef default fill:#FFFFFF,stroke:#000000,stroke-width:1px;
    class CatalogToml,GeneratorScript,ClaudeMarketplace,MarketplacePluginList,CodexSchema,CodexPluginJson,ReadmeCatalog,ClaudeCode,CodexClient default;
```

Sources: `[README.md:1-133](), [.claude-plugin/marketplace.json:1-152](), [.agents/plugins/marketplace.json:1-267](), [tools/maintenance/catalog.toml:1-104](), [tools/maintenance/schemas/codex-plugin.schema.json:1-32]()`

---

# Page: Agent System — Subagent Definitions and Orchestration

# Agent System — Subagent Definitions and Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/plugins/marketplace.json](.agents/plugins/marketplace.json)
- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [README.md](README.md)
- [agents/architect.toml](agents/architect.toml)
- [agents/bloodhound-analyst.toml](agents/bloodhound-analyst.toml)
- [agents/code-reviewer.toml](agents/code-reviewer.toml)
- [agents/domain-ops.toml](agents/domain-ops.toml)
- [agents/internal-network-recon.toml](agents/internal-network-recon.toml)
- [agents/ludus.toml](agents/ludus.toml)
- [agents/mythic-developer.toml](agents/mythic-developer.toml)
- [agents/osint-recon.toml](agents/osint-recon.toml)
- [agents/planner.toml](agents/planner.toml)
- [tools/maintenance/catalog.toml](tools/maintenance/catalog.toml)

</details>



## Purpose and Scope

The `agents/` directory in the SpecterOps skills repository houses 21 specialized TOML-based agent definitions. These agent profiles act as discrete, domain-expert subagents for AI assistants like Codex and Claude Code. Each agent configuration defines a precise mission, bounded responsibilities, underlying model parameters (such as reasoning effort), sandbox isolation modes, bound skill families, and explicit coordination routing rules. 

This page provides a high-level architectural overview of the agent system and how subagents coordinate their workflows. For granular details on specific agent categories, see the child pages:
- Planning and Architecture Agents: [Planning and Architecture Agents](#2.1)
- Security Operations Agents: [Security Operations Agents](#2.2)
- Development and QA Agents: [Development and QA Agents](#2.3)

Sources: [agents/architect.toml:1-34](), [agents/planner.toml:1-34]()

---

## Agent TOML Structure and Configuration

Every agent in the repository is defined via a structured TOML manifest. These manifests govern how the AI assistant interprets its runtime context, what file system privileges it holds, and which specialized skill instructions it can invoke.

Key structural properties common across all agent configurations include:
- **`name`**: The unique identifier of the subagent (e.g., `architect`, `planner`, `domain-ops`).
- **`description`**: A concise natural language summary used by orchestrators to select the correct subagent.
- **`model`** and **`model_reasoning_effort`**: Performance tuning parameters (e.g., `gpt-5.4` with `high` reasoning effort for complex analytical tasks) [agents/architect.toml:3-4]().
- **`sandbox_mode`**: Security isolation bounds, specified as either `read-only` or `workspace-write` [agents/architect.toml:5](), [agents/osint-recon.toml:5]().
- **`developer_instructions`**: System prompts outlining the subagent's mission, primary repo skills, standard workflows, and strict coordination/routing boundaries [agents/architect.toml:7-34]().

Sources: [agents/architect.toml:1-34](), [agents/osint-recon.toml:1-5]()

---

## Orchestration and Coordination Routing

The agent ecosystem relies on explicit routing directives embedded within each TOML file. Rather than relying on a monolithic agent to handle multi-disciplinary tasks, the system enforces a federated model where broad objectives are broken down by orchestrators (`planner` [agents/planner.toml:1-34](), `architect` [agents/architect.toml:1-34]()) and delegated to domain specialists (`bloodhound-analyst` [agents/bloodhound-analyst.toml:1-37](), `domain-ops` [agents/domain-ops.toml:1-36](), `osint-recon` [agents/osint-recon.toml:1-33](), etc.).

```mermaid
graph TD
    User["User Objective"] --> Planner["agents/planner.toml"]
    Planner -->|Decompose & Route| Arch["agents/architect.toml"]
    Planner -->|Graph Analysis| BH["agents/bloodhound-analyst.toml"]
    Planner -->|Identity Ops| Dom["agents/domain-ops.toml"]
    BH -->|Graph Context| Dom
    Dom -->|Findings| Report["Report Delivery"]
    
    subgraph "Natural Language Space"
        User
    end
    
    subgraph "Code Entity Space"
        Planner
        Arch
        BH
        Dom
    end
```
*Figure 1: Natural Language Space to Code Entity Space — Agent Routing Topology*

Sources: [agents/planner.toml:1-34](), [agents/architect.toml:1-34](), [agents/bloodhound-analyst.toml:1-37](), [agents/domain-ops.toml:1-36]()

### Delegation Lifecycle

When an operator provides a high-level task, the lifecycle follows a strict handoff protocol governed by the coordination clauses in each agent's developer instructions:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Planner as "agents/planner.toml"
    participant Specialist as "Domain Specialist Agent"
    participant Reporter as "Report Writer"

    User->>Planner: "Initiate assessment or engineering task"
    Planner->>Planner: "Decompose into bounded tasks and select agent"
    Planner->>Specialist: "Delegate task with scoped parameters & skills"
    Specialist->>Specialist: "Execute bounded workflow & gather evidence"
    Specialist->>Reporter: "Hand off validated findings / code changes"
    Reporter->>User: "Synthesized deliverable"
```
*Figure 2: Natural Language Space to Code Entity Space — Agent Subagent Delegation Lifecycle*

Sources: [agents/planner.toml:7-34](), [agents/architect.toml:29-34]()

---

## Agent Categories

The 21 agents are partitioned into three core functional categories. For deep-dive specifications on each group, refer to their respective child pages:

1. **Planning and Architecture Agents**: Focused on high-level orchestration, repository design, research synthesis, and reporting deliverables. For details, see [Planning and Architecture Agents](#2.1).
2. **Security Operations Agents**: Specialized in offensive tradecraft, reconnaissance, Active Directory validation, C2 operations, and network enumeration. For details, see [Security Operations Agents](#2.2).
3. **Development and QA Agents**: Dedicated to source code review, binary analysis, cyber range provisioning, telemetry analysis, and vulnerability research. For details, see [Development and QA Agents](#2.3).

Sources: [agents/architect.toml:1-34](), [agents/domain-ops.toml:1-36](), [agents/ludus.toml:1-30]()

---

# Page: Planning and Architecture Agents

# Planning and Architecture Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/architect.toml](agents/architect.toml)
- [agents/bloodhound-analyst.toml](agents/bloodhound-analyst.toml)
- [agents/code-reviewer.toml](agents/code-reviewer.toml)
- [agents/domain-ops.toml](agents/domain-ops.toml)
- [agents/internal-network-recon.toml](agents/internal-network-recon.toml)
- [agents/ludus.toml](agents/ludus.toml)
- [agents/mythic-developer.toml](agents/mythic-developer.toml)
- [agents/osint-recon.toml](agents/osint-recon.toml)
- [agents/planner.toml](agents/planner.toml)

</details>



## Purpose and Scope
This page details the planning and architecture tier of the subagent system defined under `agents/` in the SpecterOps skills repository. These agents—specifically the `planner`, `architect`, `researcher`, and `report-writer`—serve as the orchestration, structural design, knowledge synthesis, and documentation backbone for AI assistants (Codex and Claude Code). They do not perform direct offensive execution or code mutation themselves; instead, they analyze ambiguous requirements, decompose objectives into bounded tasks, govern repository module boundaries, query reference materials, and structure deliverables.

---

## 1. Agent Configuration Schema and Parameters
All agents within the repository are declared via TOML configuration files located in the `agents/` directory. Each configuration specifies the subagent's runtime identifier, underlying Large Language Model (LLM), reasoning effort, execution sandbox restrictions, system prompts, and bound repo skills.

The foundational schema attributes across planning and architecture agents include:
*   `name`: The unique string identifier of the subagent (e.g., `planner`, `architect`).
*   `description`: A concise capability summary used by routing systems and parent agents to select the specialist.
*   `model`: The assigned model identifier (e.g., `gpt-5.4`).
*   `model_reasoning_effort`: The execution reasoning tier (`high`, `medium`, `low`).
*   `sandbox_mode`: The security isolation level (`read-only`, `workspace-write`).
*   `developer_instructions`: The core system prompt defining the agent's mission, primary skill bindings, execution workflow, and cross-agent coordination routing rules.

Sources: `agents/planner.toml:1-6`, `agents/architect.toml:1-6`

---

## 2. The Planner Agent (`planner`)
The `planner` subagent acts as the assessment orchestration specialist [agents/planner.toml:1-4]. Its primary mission is to convert broad, high-level operational or engineering objectives into bounded, evidence-driven task execution plans, selecting appropriate downstream subagents and repository skills.

### Configuration and Model Profile
*   **File Location**: `agents/planner.toml` [agents/planner.toml:1-34]()
*   **Model**: `gpt-5.4` [agents/planner.toml:3-3]()
*   **Reasoning Effort**: `high` [agents/planner.toml:4-4]()
*   **Sandbox Mode**: `read-only` [agents/planner.toml:5-5]() (prevents direct file modifications during planning phases)

### Primary Skill Families
The planner orchestrates capabilities across multiple domains without directly executing them:
*   **Reconnaissance**: `$osint-recon`, `$shodan`, `$nmap-parse` [agents/planner.toml:16-16]()
*   **Identity & Graph Analysis**: `$bloodhound-analysis`, `$bloodhound-query`, `$bloodhound-ad-analysis`, `$azurehound-analysis` [agents/planner.toml:17-17]()
*   **Application Security**: `$security-review`, `$webapp-review`, `$secret-scan`, `$code-review` [agents/planner.toml:18-18]()
*   **Operational Infrastructure**: `$ssh-ops`, `$proxychains-tunnel`, `$nftables-allow-source`, `$iac-attack-surface` [agents/planner.toml:19-20]()
*   **Reporting**: `$finding-report`, `$timeline-workflow` [agents/planner.toml:20-20]()

### Coordination and Delegation Patterns
The planner enforces a strict delegation hierarchy:
1. Clarifies objectives, scope, constraints, and success criteria [agents/planner.toml:23-23]
2. Splits work into independent tasks with designated owners [agents/planner.toml:24-24]
3. Re-plans dynamically when blockers or low-confidence findings emerge [agents/planner.toml:26-26]
4. Prefers specialized domain agents over generalists (`bloodhound-analyst` for graph analysis, `domain-ops` for identity path validation, `security-researcher` for exploitability, and `report-writer` for final deliverables) [agents/planner.toml:29-33]

Sources: `agents/planner.toml:1-35`

---

## 3. The Architect Agent (`architect`)
The `architect` subagent provides software architecture and implementation planning specialization [agents/architect.toml:1-3]. It resolves complex engineering challenges, designs module boundaries, determines dependency shapes, and establishes implementation sequences for new plugins, skills, or tooling.

### Configuration and Model Profile
*   **File Location**: `agents/architect.toml` [agents/architect.toml:1-34]()
*   **Model**: `gpt-5.4` [agents/architect.toml:3-3]()
*   **Reasoning Effort**: `high` [agents/architect.toml:4-4]()
*   **Sandbox Mode**: `read-only` [agents/architect.toml:5-5]()

### Bound Skills and Workflow
The architect relies on repository scaffolding and research skills to ensure newly designed code adheres to structural conventions:
*   `$scaffold-python` [agents/architect.toml:16-16]()
*   `$scaffold-security` [agents/architect.toml:17-17]()
*   `$readme-generation` [agents/architect.toml:18-18]()
*   `$source-research` [agents/architect.toml:19-19]()
*   `$git-preflight` [agents/architect.toml:20-20]()

#### Architectural Workflow Steps
1. Inspects repository structure, manifests (`plugin.json`), README documentation, and existing skill formats [agents/architect.toml:23-23].
2. Identifies constraints, public interfaces, data flow paths, and explicit non-goals [agents/architect.toml:24-24].
3. Formulates a concrete implementation approach accompanied by brief trade-off analyses [agents/architect.toml:25-25].
4. Outlines an implementation sequence with validation gates and ownership boundaries [agents/architect.toml:26-26].
5. Delegates actual code generation tasks to implementation subagents like `poc-dev` or `exploit-dev` [agents/architect.toml:27-27].

Sources: `agents/architect.toml:1-34`

---

## 4. Research and Reporting Subagents (`researcher`, `report-writer`)
While `planner` and `architect` manage coordination and design, the `researcher` and `report-writer` subagents handle deep reference acquisition and documentation synthesis.

### The Researcher Agent
*   **Role**: External and internal source investigation, vulnerability intelligence gathering, and protocol analysis.
*   **Sandbox Mode**: Typically operates in `read-only` or restricted workspace modes to query offline knowledge bases, source code repositories, and technical documentation via skills like `$source-research`.
*   **Coordination**: Feeds raw technical insights and feasibility reports directly to `architect`, `planner`, or `exploit-dev`.

### The Report-Writer Agent
*   **Role**: Technical writing, finding synthesis, timeline consolidation, and Ghostwriter MCP integration.
*   **Primary Skills**: `$finding-report`, Ghostwriter integration skills (`report-drafting`).
*   **Coordination**: Consumes findings and artifacts from operational agents (`domain-ops`, `bloodhound-analyst`, `internal-network-recon`) to produce client-ready documentation and audit trails.

Sources: `agents/architect.toml:29-33`, `agents/planner.toml:29-34`

---

## 5. Coordination Routing and Data Flow

The following diagram illustrates how natural language intents map to concrete code entities (agent TOML configurations and skill files) and how the planning and architecture tier routes tasks across the subagent ecosystem.

```mermaid
graph TD
    UserQuery["Natural Language Assessment Request"] --> PlannerCode["agents/planner.toml"]
    UserQuery2["Natural Language Design Request"] --> ArchitectCode["agents/architect.toml"]

    PlannerCode -->|Orchestrates| ReconAgent["agents/osint-recon.toml"]
    PlannerCode -->|Orchestrates| IdentityAgent["agents/domain-ops.toml"]
    PlannerCode -->|Orchestrates| GraphAgent["agents/bloodhound-analyst.toml"]
    PlannerCode -->|Delegates Reporting| ReportWriter["Report Writer Subagent"]

    ArchitectCode -->|Uses Skill| ScaffoldPython["skills/workflows-development/scaffold-python"]
    ArchitectCode -->|Uses Skill| ScaffoldSec["skills/workflows-development/scaffold-security"]
    ArchitectCode -->|Delegates Implementation| PocDev["agents/poc-dev (or exploit-dev)"]
    ArchitectCode -->|Routes Review| CodeReviewer["agents/code-reviewer.toml"]

    subgraph "Code Entity Space"
        PlannerCode
        ArchitectCode
        ReconAgent
        IdentityAgent
        GraphAgent
        CodeReviewer
    end

    subgraph "Skill Binding Space"
        ScaffoldPython
        ScaffoldSec
    end
```
Sources: `agents/planner.toml:1-35`, `agents/architect.toml:1-34`, `agents/domain-ops.toml:1-36`

---

## 6. Execution Sandbox Enforcement and Security Boundaries

To maintain operational integrity and prevent unintended repository mutation or unmonitored external interactions, planning and architecture agents operate under strict sandbox constraints:

| Agent Identifier | Code Definition | Sandbox Mode | Reasoning Effort | Mutation Privilege |
| :--- | :--- | :--- | :--- | :--- |
| `planner` | `agents/planner.toml` [agents/planner.toml:1-5]() | `read-only` [agents/planner.toml:5-5]() | `high` [agents/planner.toml:4-4]() | None (Orchestration only) |
| `architect` | `agents/architect.toml` [agents/architect.toml:1-5]() | `read-only` [agents/architect.toml:5-5]() | `high` [agents/architect.toml:4-4]() | None (Design & Handoff) |
| `researcher` | `agents/researcher.toml` (Implicit) | `read-only` | `medium` | None (Information Gathering) |
| `report-writer` | `agents/report-writer.toml` (Implicit) | `workspace-write` | `medium` | Report Artifacts Only |

By enforcing `read-only` sandbox modes on `planner` and `architect`, the system ensures that high-level reasoning and structural planning cannot inadvertently execute filesystem writes, shell scripts, or offensive tooling without passing through authorized implementation agents (`poc-dev`, `exploit-dev`) with explicit operator approval.

Sources: `agents/planner.toml:1-6`, `agents/architect.toml:1-6`

---

# Page: Security Operations Agents

# Security Operations Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/architect.toml](agents/architect.toml)
- [agents/bloodhound-analyst.toml](agents/bloodhound-analyst.toml)
- [agents/code-reviewer.toml](agents/code-reviewer.toml)
- [agents/domain-ops.toml](agents/domain-ops.toml)
- [agents/internal-network-recon.toml](agents/internal-network-recon.toml)
- [agents/ludus.toml](agents/ludus.toml)
- [agents/mythic-developer.toml](agents/mythic-developer.toml)
- [agents/osint-recon.toml](agents/osint-recon.toml)
- [agents/planner.toml](agents/planner.toml)

</details>



This page details the security operations and reconnaissance subagents defined in the repository's `agents/` directory [agents/architect.toml:1-34](). These specialized AI subagents act under root assistant control, using dedicated model parameters, bound skill sets, specific sandbox access constraints, and inter-agent delegation paths to perform authorized offensive security, reconnaissance, and infrastructure analysis operations.

## Purpose and Scope

The agent definitions under `agents/` configure specialized subagents used by AI assistants (Codex and Claude Code) to handle complex security workflows. Section 2.2 focuses specifically on the security operations agents:
- **Domain & Attack Path Analysis**: `domain-ops`, `bloodhound-analyst`
- **Reconnaissance & OSINT**: `osint-recon`, `internal-network-recon`
- **Infrastructure & Access**: `ssh-operator`, `sccm-ops`
- **Engineering & Offensive Tradecraft**: `exploit-dev`, `poc-dev`, `social-engineer`, `mythic-developer`, `ludus`

---

## Security Operations Agent Profiles

Each agent is defined via a TOML configuration file specifying its `model`, `model_reasoning_effort`, `sandbox_mode`, primary repo skills, and developer instructions.

### Reconnaissance Agents

#### `osint-recon`
* **File**: `agents/osint-recon.toml` [agents/osint-recon.toml:1-33]()
* **Model Configuration**: `model = "gpt-5.4"`, `model_reasoning_effort = "medium"`, `sandbox_mode = "workspace-write"` [agents/osint-recon.toml:3-5]()
* **Mission**: Map target attack surfaces and public exposure with reproducible evidence. Starts passive before escalating to active checks [agents/osint-recon.toml:10-12]().
* **Primary Skills**: `$osint-recon`, `$shodan`, `$nmap-parse`, `$source-research` [agents/osint-recon.toml:16-19]()
* **Delegation**: Routes internal service validation to `internal-network-recon`, exploitability questions to `security-researcher`, and pretext research to `social-engineer` [agents/osint-recon.toml:29-32]().

#### `internal-network-recon`
* **File**: `agents/internal-network-recon.toml` [agents/internal-network-recon.toml:1-32]()
* **Model Configuration**: `model = "gpt-5.4"`, `model_reasoning_effort = "high"`, `sandbox_mode = "workspace-write"` [agents/internal-network-recon.toml:3-5]()
* **Mission**: Discover live hosts, exposed services, authentication posture, and unauthenticated internal exposures using bounded, evidence-friendly enumeration [agents/internal-network-recon.toml:10-12]().
* **Primary Skills**: `$nmap-parse`, `$proxychains-tunnel`, `$ssh-ops` [agents/internal-network-recon.toml:15-18]()
* **Delegation**: Routes external infrastructure tasks to `osint-recon`, AD-heavy findings to `domain-ops` and `bloodhound-analyst`, and exploitability validation to `security-researcher` [agents/internal-network-recon.toml:28-31]().

---

### Identity and Attack-Path Agents

#### `bloodhound-analyst`
* **File**: `agents/bloodhound-analyst.toml` [agents/bloodhound-analyst.toml:1-37]()
* **Model Configuration**: `model = "gpt-5.4"`, `model_reasoning_effort = "high"`, `sandbox_mode = "workspace-write"` [agents/bloodhound-analyst.toml:3-5]()
* **Mission**: Analyze BloodHound CE, AzureHound, and OpenGraph data to locate and explain identity attack paths with graph-backed evidence [agents/bloodhound-analyst.toml:8-11]().
* **Primary Skills**: `$bloodhound-analysis`, `$bloodhound-query`, `$bloodhound-ad-analysis`, `$azurehound-analysis`, `$bloodhound-opengraph`, `$openhound-github`, `$openhound-jamf`, `$openhound-okta`, `$openhound-development` [agents/bloodhound-analyst.toml:15-24]()
* **Delegation**: Routes live validation of AD paths to `domain-ops`, schema development to `poc-dev` or `architect`, and reporting text to `report-writer` [agents/bloodhound-analyst.toml:33-36]().

#### `domain-ops`
* **File**: `agents/domain-ops.toml` [agents/domain-ops.toml:1-36]()
* **Model Configuration**: `model = "gpt-5.4"`, `model_reasoning_effort = "high"`, `sandbox_mode = "workspace-write"` [agents/domain-ops.toml:3-5]()
* **Mission**: Validate Active Directory, Windows authentication, Kerberos, delegation, ACLs, ADCS, trusts, GPO, LAPS, gMSA, NTLM relay, DPAPI, and token abuse paths [agents/domain-ops.toml:2-12]().
* **Primary Skills**: `$bloodhound-ad-analysis`, `$bloodhound-query`, `$sccm-recon`, `$sccm-takeover-relay`, `$nmap-parse`, `$ssh-ops`, `$proxychains-tunnel` [agents/domain-ops.toml:15-22]()
* **Delegation**: Consumes graph context from `bloodhound-analyst`, delegates SCCM tasks to `sccm-ops`, and routes exploit tooling work to `exploit-dev` [agents/domain-ops.toml:32-34]().

---

### Infrastructure, Development, and Coordination Agents

#### `mythic-developer`
* **File**: `agents/mythic-developer.toml` [agents/mythic-developer.toml:1-32]()
* **Model Configuration**: `model = "gpt-5.4"`, `model_reasoning_effort = "high"`, `sandbox_mode = "workspace-write"` [agents/mythic-developer.toml:3-5]()
* **Mission**: Build and troubleshoot Mythic implants, C2 profiles, translation containers, and payload-type workflows [agents/mythic-developer.toml:10-12]().
* **Primary Skills**: `$mythic-implant-development`, `$mythic-profiles`, `$mythic-translation-containers`, `$scaffold-security` [agents/mythic-developer.toml:15-19]()

#### `ludus`
* **File**: `agents/ludus.toml` [agents/ludus.toml:1-30]()
* **Model Configuration**: `model = "gpt-5.4"`, `model_reasoning_effort = "medium"`, `sandbox_mode = "workspace-write"` [agents/ludus.toml:3-5]()
* **Mission**: Design, configure, and troubleshoot Ludus cyber range lab environments for security testing [agents/ludus.toml:10-12]().
* **Primary Skills**: `$ludus-development`, `$source-research` [agents/ludus.toml:15-17]()

#### `architect` and `planner`
* **Architect File**: `agents/architect.toml` [agents/architect.toml:1-34]() (`sandbox_mode = "read-only"`) [agents/architect.toml:5]()
* **Planner File**: `agents/planner.toml` [agents/planner.toml:1-34]() (`sandbox_mode = "read-only"`) [agents/planner.toml:5]()
* **Mission**: Orchestrate assessments, convert broad objectives into task trees, design plugin/skill layouts, and assign execution tasks to specialized security agents.

---

## Agent Architecture and Data Flow

The security operations agents coordinate in a structured pipeline, flowing from external discovery to identity analysis, validation, and reporting.

```mermaid
graph TD
    subgraph "Orchestration & Planning"
        Planner["planner.toml"]
        Architect["architect.toml"]
    end

    subgraph "Reconnaissance Space"
        OSINT["osint-recon.toml"]
        InternalNet["internal-network-recon.toml"]
    end

    subgraph "Identity & Graph Space"
        BHAnalyst["bloodhound-analyst.toml"]
        DomainOps["domain-ops.toml"]
    end

    subgraph "Engineering & Operations"
        MythicDev["mythic-developer.toml"]
        LudusRange["ludus.toml"]
    end

    Planner --> OSINT
    Planner --> InternalNet
    OSINT --> InternalNet
    InternalNet --> BHAnalyst
    BHAnalyst --> DomainOps
    Architect --> MythicDev
    Planner --> LudusRange

    classDef default fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class Planner,Architect,OSINT,InternalNet,BHAnalyst,DomainOps,MythicDev,LudusRange default;
```
*Sources: `agents/planner.toml`, `agents/architect.toml`, `agents/osint-recon.toml`, `agents/internal-network-recon.toml`, `agents/bloodhound-analyst.toml`, `agents/domain-ops.toml`, `agents/mythic-developer.toml`, `agents/ludus.toml`*

---

## Inter-Agent Delegation Mapping

Security operations agents delegate specialized tasks across domains based on finding types and target environments.

```mermaid
graph LR
    subgraph "Code Entity Space"
        AgentOsint["osint-recon"]
        AgentInternal["internal-network-recon"]
        AgentBH["bloodhound-analyst"]
        AgentDomain["domain-ops"]
        AgentMythic["mythic-developer"]
    end

    AgentOsint -->|"Route Internal Scope"| AgentInternal
    AgentInternal -->|"Route AD / ACLs"| AgentBH
    AgentBH -->|"Route Live Path Validation"| AgentDomain
    AgentDomain -->|"Route C2 / Implant Needs"| AgentMythic

    classDef code font-family:monospace;
    class AgentOsint,AgentInternal,AgentBH,AgentDomain,AgentMythic code;
```
*Sources: `agents/osint-recon.toml:28-33]`, `agents/internal-network-recon.toml:27-32]`, `agents/bloodhound-analyst.toml:33-37]`, `agents/domain-ops.toml:31-36]*

---

## Summary of Agent Sandbox Modes and Models

| Agent Name | Config File | Model | Reasoning Effort | Sandbox Mode |
| :--- | :--- | :--- | :--- | :--- |
| `osint-recon` | `agents/osint-recon.toml` [agents/osint-recon.toml:1-33]() | `gpt-5.4` [agents/osint-recon.toml:3]() | `medium` [agents/osint-recon.toml:4]() | `workspace-write` [agents/osint-recon.toml:5]() |
| `internal-network-recon` | `agents/internal-network-recon.toml` [agents/internal-network-recon.toml:1-32]() | `gpt-5.4` [agents/internal-network-recon.toml:3]() | `high` [agents/internal-network-recon.toml:4]() | `workspace-write` [agents/internal-network-recon.toml:5]() |
| `bloodhound-analyst` | `agents/bloodhound-analyst.toml` [agents/bloodhound-analyst.toml:1-37]() | `gpt-5.4` [agents/bloodhound-analyst.toml:3]() | `high` [agents/bloodhound-analyst.toml:4]() | `workspace-write` [agents/bloodhound-analyst.toml:5]() |
| `domain-ops` | `agents/domain-ops.toml` [agents/domain-ops.toml:1-36]() | `gpt-5.4` [agents/domain-ops.toml:3]() | `high` [agents/domain-ops.toml:4]() | `workspace-write` [agents/domain-ops.toml:5]() |
| `mythic-developer` | `agents/mythic-developer.toml` [agents/mythic-developer.toml:1-32]() | `gpt-5.4` [agents/mythic-developer.toml:3]() | `high` [agents/mythic-developer.toml:4]() | `workspace-write` [agents/mythic-developer.toml:5]() |
| `ludus` | `agents/ludus.toml` [agents/ludus.toml:1-30]() | `gpt-5.4` [agents/ludus.toml:3]() | `medium` [agents/ludus.toml:4]() | `workspace-write` [agents/ludus.toml:5]() |
| `architect` | `agents/architect.toml` [agents/architect.toml:1-34]() | `gpt-5.4` [agents/architect.toml:3]() | `high` [agents/architect.toml:4]() | `read-only` [agents/architect.toml:5]() |
| `planner` | `agents/planner.toml` [agents/planner.toml:1-34]() | `gpt-5.4` [agents/planner.toml:3]() | `high` [agents/planner.toml:4]() | `read-only` [agents/planner.toml:5]() |

*Sources: `agents/osint-recon.toml`, `agents/internal-network-recon.toml`, `agents/bloodhound-analyst.toml`, `agents/domain-ops.toml`, `agents/mythic-developer.toml`, `agents/ludus.toml`, `agents/architect.toml`, `agents/planner.toml`*

---

# Page: Development and QA Agents

# Development and QA Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/architect.toml](agents/architect.toml)
- [agents/bloodhound-analyst.toml](agents/bloodhound-analyst.toml)
- [agents/code-reviewer.toml](agents/code-reviewer.toml)
- [agents/domain-ops.toml](agents/domain-ops.toml)
- [agents/internal-network-recon.toml](agents/internal-network-recon.toml)
- [agents/ludus.toml](agents/ludus.toml)
- [agents/mythic-developer.toml](agents/mythic-developer.toml)
- [agents/osint-recon.toml](agents/osint-recon.toml)
- [agents/planner.toml](agents/planner.toml)

</details>



This page details the implementation, model parameters, bound skills, and coordination mechanics of the development, quality assurance, and engineering subagents within the SpecterOps skills repository (`agents/`). These agents serve as specialized subagents for AI assistants (such as Codex and Claude Code) to handle code review, C2 framework development, infrastructure modeling, and software architecture planning.

---

## 1. Code Reviewer Agent

The `code-reviewer` agent is designed for risk-focused code review, patch analysis, regression checking, and security validation [agents/code-reviewer.toml:1-13]. It operates with high reasoning effort in a read-only sandbox mode to prevent unintended state mutations during review cycles [agents/code-reviewer.toml:3-5].

### Model Parameters and Configuration
- **Model:** `gpt-5.4` [agents/code-reviewer.toml:3]
- **Reasoning Effort:** `high` [agents/code-reviewer.toml:4]
- **Sandbox Mode:** `read-only` [agents/code-reviewer.toml:5]

### Primary Repo Skills and Workflow
The agent evaluates code diffs and repositories using a structured workflow that prioritizes concrete file and line evidence over style-only feedback [agents/code-reviewer.toml:10-28]:
1. Reads git status and relevant staged, unstaged, or base diffs [agents/code-reviewer.toml:24].
2. Inspects full changed files and surrounding test suites rather than isolated hunks [agents/code-reviewer.toml:25].
3. Detects security vulnerabilities, correctness flaws, regressions, and missing tests [agents/code-reviewer.toml:26].
4. Ranks findings by severity and confidence, generating precise fix recommendations or test additions [agents/code-reviewer.toml:27-28].

Primary skills bound to `code-reviewer`:
- `$code-review` [agents/code-reviewer.toml:16]
- `$cpp-core-guidelines` [agents/code-reviewer.toml:17]
- `$security-review` [agents/code-reviewer.toml:18]
- `$webapp-review` [agents/code-reviewer.toml:19]
- `$webapp-qa` [agents/code-reviewer.toml:20]
- `$secret-scan` [agents/code-reviewer.toml:21]

### Coordination Rules
- Routes web behavioral validation tasks to `qa-tester` [agents/code-reviewer.toml:31].
- Routes source and background research tasks to `researcher` [agents/code-reviewer.toml:32].
- Routes exploitability validation or proof-of-concept requirements to `security-researcher` or `exploit-dev` [agents/code-reviewer.toml:33].

Sources: `[agents/code-reviewer.toml:1-34]()`

---

## 2. Mythic Developer Agent

The `mythic-developer` agent specializes in the development, extension, and debugging of the Mythic C2 framework ecosystem, including implant modules, C2 profiles, translation containers, and custom payload workflows [agents/mythic-developer.toml:1-13]. It operates with high reasoning effort and workspace write permissions [agents/mythic-developer.toml:3-5].

### Model Parameters and Configuration
- **Model:** `gpt-5.4` [agents/mythic-developer.toml:3]
- **Reasoning Effort:** `high` [agents/mythic-developer.toml:4]
- **Sandbox Mode:** `workspace-write` [agents/mythic-developer.toml:5]

### Primary Repo Skills and Workflow
The agent follows a rigorous engineering lifecycle for C2 tooling [agents/mythic-developer.toml:10-26]:
1. Confirms the Mythic component type, target payload language, C2 profile, and deployment build target [agents/mythic-developer.toml:22].
2. Reviews reference documentation via bound Mythic skills before designing modifications [agents/mythic-developer.toml:23].
3. Defines message serialization flows, command execution behaviors, compilation pipelines, and test parameters [agents/mythic-developer.toml:24].
4. Implements or delegates bounded code changes with explicit validation criteria [agents/mythic-developer.toml:25].
5. Documents operator instructions and troubleshooting procedures [agents/mythic-developer.toml:26].

Primary skills bound to `mythic-developer`:
- `$mythic-implant-development` [agents/mythic-developer.toml:16]
- `$mythic-profiles` [agents/mythic-developer.toml:17]
- `$mythic-translation-containers` [agents/mythic-developer.toml:18]
- `$scaffold-security` [agents/mythic-developer.toml:19]

### Coordination Rules
- Routes generic exploit and tool development tasks to `exploit-dev` [agents/mythic-developer.toml:29].
- Routes architecture-heavy design questions to `architect` [agents/mythic-developer.toml:30].
- Routes final operational documentation and reporting deliverables to `report-writer` [agents/mythic-developer.toml:31].

Sources: `[agents/mythic-developer.toml:1-32]()`

---

## 3. Ludus Cyber Range Agent

The `ludus` agent coordinates cyber range provisioning, template planning, range troubleshooting, and lab environment design for authorized security validation exercises [agents/ludus.toml:1-13]. It utilizes medium reasoning effort and workspace write capabilities [agents/ludus.toml:3-5].

### Model Parameters and Configuration
- **Model:** `gpt-5.4` [agents/ludus.toml:3]
- **Reasoning Effort:** `medium` [agents/ludus.toml:4]
- **Sandbox Mode:** `workspace-write` [agents/ludus.toml:5]

### Primary Repo Skills and Workflow
The agent manages lab infrastructure through structured orchestration steps [agents/ludus.toml:10-24]:
1. Confirms lab objectives, target technologies, network topology, administrative credentials, and operational constraints [agents/ludus.toml:20].
2. Drafts or reviews Ludus range configurations, role definitions, and template allocations [agents/ludus.toml:21].
3. Validates configuration assumptions against Ludus CLI and API references [agents/ludus.toml:22].
4. Provides deployment, verification, and troubleshooting sequences [agents/ludus.toml:23].
5. Supplies range endpoints and access parameters to exploit, domain, and application security agents [agents/ludus.toml:24].

Primary skills bound to `ludus`:
- `$ludus-development` [agents/ludus.toml:16]
- `$source-research` [agents/ludus.toml:17]

### Coordination Rules
- Accepts exploit test requirements from `exploit-dev` or `poc-dev` [agents/ludus.toml:27].
- Accepts Active Directory scenario specifications from `domain-ops` and `bloodhound-analyst` [agents/ludus.toml:28].
- Routes final lab documentation and architectural summaries to `report-writer` [agents/ludus.toml:29].

Sources: `[agents/ludus.toml:1-30]()`

---

## 4. Software Architecture and Planning Support

The `architect` agent acts as a cross-cutting engineering support subagent for software design, module boundary enforcement, dependency selection, and API definition [agents/architect.toml:1-13]. It operates with high reasoning effort in a read-only sandbox mode [agents/architect.toml:3-5].

### Model Parameters and Configuration
- **Model:** `gpt-5.4` [agents/architect.toml:3]
- **Reasoning Effort:** `high` [agents/architect.toml:4]
- **Sandbox Mode:** `read-only` [agents/architect.toml:5]

### Primary Repo Skills and Workflow
The architect translates ambiguous engineering requirements into concrete structural plans [agents/architect.toml:10-26]:
1. Examines repository structures, manifests, README files, and skill documentation [agents/architect.toml:23].
2. Identifies technical constraints, public interfaces, data flow paths, and explicit non-goals [agents/architect.toml:24].
3. Recommends a single concrete architectural pattern with documented trade-offs [agents/architect.toml:25].
4. Outlines an implementation sequence featuring validation steps and ownership boundaries [agents/architect.toml:26].
5. Delegates implementation execution to `poc-dev` or `exploit-dev` [agents/architect.toml:27].

Primary skills bound to `architect`:
- `$scaffold-python` [agents/architect.toml:16]
- `$scaffold-security` [agents/architect.toml:17]
- `$readme-generation` [agents/architect.toml:18]
- `$source-research` [agents/architect.toml:19]
- `$git-preflight` [agents/architect.toml:20]

### Coordination Rules
- Routes research-heavy uncertainty to `researcher` [agents/architect.toml:30].
- Routes security validation questions to `security-researcher` [agents/architect.toml:31].
- Routes code quality review tasks to `code-reviewer` [agents/architect.toml:32].
- Routes report and documentation deliverables to `report-writer` [agents/architect.toml:33].

Sources: `[agents/architect.toml:1-34]()`

---

## 5. Agent Coordination and Routing Architecture

To bridge natural language task assignments to specific code entities within the repository, agents communicate via structured routing rules defined in their TOML configurations. 

### Diagram: Agent Entity to TOML Configuration Mapping
The following diagram maps natural language agent designations to their exact configuration entities in the repository codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Review["Code Reviewer"]
        NL_Mythic["Mythic C2 Developer"]
        NL_Range["Ludus Range Operator"]
        NL_Arch["Software Architect"]
    end

    subgraph "Code Entity Space"
        TOML_Review["agents/code-reviewer.toml"]
        TOML_Mythic["agents/mythic-developer.toml"]
        TOML_Range["agents/ludus.toml"]
        TOML_Arch["agents/architect.toml"]
    end

    NL_Review -->|"Configures execution model"| TOML_Review
    NL_Mythic -->|"Defines C2 workflow"| TOML_Mythic
    NL_Range -->|"Sets lab parameters"| TOML_Range
    NL_Arch -->|"Establishes boundaries"| TOML_Arch

    classDef default stroke:#000,fill:none;
```

Sources: `[agents/code-reviewer.toml:1-34]`, `[agents/mythic-developer.toml:1-32]`, `[agents/ludus.toml:1-30]`, `[agents/architect.toml:1-34]()`

### Diagram: Development Agent Coordination Topology
The inter-agent delegation and handoff pathways for quality assurance, development, and architectural planning are structured as follows:

```mermaid
graph TD
    Architect[agents/architect.toml] -->|"Delegates code impl"| MythicDev[agents/mythic-developer.toml]
    Architect -->|"Routes architecture review"| CodeReviewer[agents/code-reviewer.toml]
    CodeReviewer -->|"Handoff test validation"| QA[qa-tester]
    CodeReviewer -->|"Escalates security bugs"| SecResearch[security-researcher]
    Ludus[agents/ludus.toml] -->|"Provides lab target"| ExploitDev[exploit-dev]
    MythicDev -->|"Deliverables handoff"| ReportWriter[report-writer]

    classDef default stroke:#000,fill:none;
```

Sources: `[agents/architect.toml:27-33]`, `[agents/code-reviewer.toml:31-33]`, `[agents/mythic-developer.toml:29-31]`, `[agents/ludus.toml:27-29]()`

---

# Page: Security Plugins — Offensive Operations

# Security Plugins — Offensive Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/plugins/marketplace.json](.agents/plugins/marketplace.json)
- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [README.md](README.md)
- [tools/maintenance/catalog.toml](tools/maintenance/catalog.toml)

</details>



This section provides a high-level overview of the offensive security plugins included within the SpecterOps skills repository. These plugins encapsulate specialized operational capabilities, including attack path analysis, Command and Control (C2) frameworks, platform-specific tradecraft, reconnaissance, social engineering, and operational infrastructure. 

For comprehensive technical implementation details, query workflows, and collector architecture, refer to the respective child pages linked throughout this document.

```mermaid
graph TD
    A["OffensiveOperationsRoot"] --> B["BloodHoundCategory"]
    A --> C["C2FrameworksCategory"]
    A --> D["TradecraftCategory"]
    A --> E["ReconPayloadsCategory"]
    B --> F["bloodhound (README.md:119)"]
    C --> G["c2-cobaltstrike (.claude-plugin/marketplace.json:132)"]
    C --> H["c2-outflankc2 (.claude-plugin/marketplace.json:146)"]
    C --> I["c2-mythic (.claude-plugin/marketplace.json:124)"]
    D --> J["tradecraft-windows (.claude-plugin/marketplace.json:212)"]
    D --> K["tradecraft-linux (.claude-plugin/marketplace.json:260)"]
    D --> L["tradecraft-mac (.claude-plugin/marketplace.json:248)"]
    E --> M["ops-reconnaissance (.claude-plugin/marketplace.json:33)"]
    E --> N["payloads (.claude-plugin/marketplace.json:61)"]
```
Sources: README.md:110-133, .claude-plugin/marketplace.json:33-260

---

## 3.1. BloodHound Plugin and OpenHound Development

The `bloodhound` plugin delivers specialized workflows for BloodHound, AzureHound, and OpenGraph attack-path query analysis, alongside SCIM bridge references and optional Model Context Protocol (MCP) packaging (`[README.md:119]`, `[.claude-plugin/marketplace.json:54-59]`). It equips AI assistants with snapshot querying capabilities and reference materials to navigate complex Active Directory and Azure environments.

Additionally, the plugin establishes the OpenHound collector development framework, covering the ingestion pipeline, pre-processing, conversion, Directed Logical Trees (DLT), and OpenGraph structures.

For details, see [BloodHound Plugin and OpenHound Development](#3.1).

Sources: README.md:119, .claude-plugin/marketplace.json:54-59

---

## 3.2. C2 Frameworks — Cobalt Strike, Outflank C2, Mythic, and Extensions

The repository integrates a robust set of Command and Control (C2) plugins designed to support implant development, profile customization, and custom loader workflows (`[.claude-plugin/marketplace.json:68-73]`, `[.claude-plugin/marketplace.json:124-150]`). These plugins span multiple enterprise frameworks:

* **Cobalt Strike (`c2-cobaltstrike`)**: Comprehensive Malleable C2 profile reference system, Aggressor scripts, Beacon Object File (BOF) loaders, and post-exploitation indicators (`[README.md:109-133]`, `[.claude-plugin/marketplace.json:131-136]`).
* **Outflank C2 (`c2-outflankc2`)**: BOF script development, event-driven bot mechanics, runtime APIs, and V2-to-V3 migration guides (`[.claude-plugin/marketplace.json:145-150]`).
* **Mythic (`c2-mythic`)**: Implant development guides, payload type definitions, C2 profiles, and translation container protocols (`[.claude-plugin/marketplace.json:124-129]`).
* **Extensions (`c2-extensions`)**: Generic BOF development and modular C2 extension workflows (`[README.md:121]`, `[.claude-plugin/marketplace.json:68-73]`).

```mermaid
graph TD
    T["CatalogManifest"] --> U["catalog.toml:28"]
    T --> V["catalog.toml:95"]
    T --> W["catalog.toml:103"]
    T --> X["catalog.toml:75"]
    U --> Y["BloodhoundPlugin"]
    V --> Z["CobaltStrikePlugin"]
    W --> AA["OutflankPlugin"]
    X --> AB["TradecraftWindowsPlugin"]
```
Sources: tools/maintenance/catalog.toml:28-105, .claude-plugin/marketplace.json:68-150

For details, see [C2 Frameworks — Cobalt Strike, Outflank C2, Mythic, and Extensions](#3.2).

Sources: README.md:121, .claude-plugin/marketplace.json:68-150, tools/maintenance/catalog.toml:28-105

---

## 3.3. Tradecraft Plugins — Linux, macOS, and Windows

Platform-specific tradecraft plugins provide operators and AI assistants with validated execution, persistence, and triage mechanisms across major operating systems:

* **Windows (`tradecraft-windows`)**: Focuses on COM proxy triage, execution validation, and post-exploitation workflows (`[.claude-plugin/marketplace.json:212-221]`).
* **Linux (`tradecraft-linux`)**: Encompasses advanced process injection techniques, `ptrace` usage, and `/proc/pid/mem` manipulation (`[.agents/plugins/marketplace.json:260-267]`).
* **macOS (`tradecraft-mac`)**: Covers initial access methods, application bundles, installer packages, and disk image distribution strategies (`[README.md:133]`, `[.agents/plugins/marketplace.json:248-258]`).

For details, see [Tradecraft Plugins — Linux, macOS, and Windows](#3.3).

Sources: README.md:133, .claude-plugin/marketplace.json:212-221, .agents/plugins/marketplace.json:248-267

---

## 3.4. Reconnaissance, Social Engineering, and Payloads

Operational support plugins provide foundational capabilities for external intelligence gathering, target pretexts, payload distribution, and network pivoting:

* **Reconnaissance (`ops-reconnaissance`, `ops-sccm`)**: OSINT, Shodan, Nmap integration, service enumeration, and Microsoft Configuration Manager (SCCM) takeover validation (`[README.md:113-118]`, `[.claude-plugin/marketplace.json:33-52]`).
* **Social Engineering (`social-engineering`)**: Phishing pretexts, vishing frameworks, and social engineering research workflows (`[README.md:127]`, `[.claude-plugin/marketplace.json:110-115]`).
* **Payloads (`payloads`)**: Electron application auditing, repackaging, and persistence workflows (`[README.md:120]`, `[.claude-plugin/marketplace.json:61-66]`).
* **Infrastructure (`ops-infrastructure`)**: SSH management, proxychains, tunneling, firewalls, and offensive Infrastructure-as-Code (IaC) attack surfaces (`[README.md:126]`, `[.claude-plugin/marketplace.json:103-108]`).

For details, see [Reconnaissance, Social Engineering, and Payloads](#3.4).

Sources: README.md:113-127, .claude-plugin/marketplace.json:33-115

---

# Page: BloodHound Plugin and OpenHound Development

# BloodHound Plugin and OpenHound Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/bloodhound/skills/openhound-development/SKILL.md](plugins/bloodhound/skills/openhound-development/SKILL.md)
- [plugins/bloodhound/skills/openhound-development/references/add-asset.md](plugins/bloodhound/skills/openhound-development/references/add-asset.md)
- [plugins/bloodhound/skills/openhound-development/references/architecture.md](plugins/bloodhound/skills/openhound-development/references/architecture.md)
- [plugins/bloodhound/skills/openhound-development/references/multi-auth.md](plugins/bloodhound/skills/openhound-development/references/multi-auth.md)
- [plugins/bloodhound/skills/openhound-development/references/plan-collector.md](plugins/bloodhound/skills/openhound-development/references/plan-collector.md)
- [plugins/bloodhound/skills/openhound-development/references/preproc-lookup.md](plugins/bloodhound/skills/openhound-development/references/preproc-lookup.md)
- [plugins/bloodhound/skills/openhound-development/references/register-extension.md](plugins/bloodhound/skills/openhound-development/references/register-extension.md)
- [plugins/bloodhound/skills/openhound-development/references/source-collection.md](plugins/bloodhound/skills/openhound-development/references/source-collection.md)
- [plugins/bloodhound/skills/openhound-development/references/validate-extension.md](plugins/bloodhound/skills/openhound-development/references/validate-extension.md)

</details>



## Purpose and Scope

The BloodHound plugin suite within the SpecterOps skills repository (comprising 448 files under `plugins/bloodhound/`) provides robust capabilities for Active Directory and Azure Active Directory analysis, query snapshots, reference documentation, Model Context Protocol (MCP) integrations, and the OpenHound collector development framework. OpenHound is a resource collector built on Data Load Tool (DLT) that translates SaaS and enterprise service APIs into BloodHound-compatible OpenGraph nodes and edges. This wiki page covers the architecture of the BloodHound plugin, operational analysis skills, and the complete OpenHound development lifecycle including the `collect`, `preproc`, and `convert` pipeline.

Sources: `plugins/bloodhound/skills/openhound-development/references/architecture.md:1-20` [], `plugins/bloodhound/skills/openhound-development/SKILL.md:1-11` []

---

## OpenHound Pipeline Architecture

The OpenHound collector framework executes collection, preprocessing, and graph conversion via a strict three-phase pipeline. All phases are orchestrated from `src/<pkg>/main.py` through a single `OpenHound` application instance [plugins/bloodhound/skills/openhound-development/references/architecture.md:5-20]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["CollectUpstreamAPI"] --> B["PreprocessAndLookup"]
      B --> C["ConvertOpenGraphNodesAndEdges"]
    end

    subgraph "Code Entity Space"
      D["OpenHound.collect()"] --> E["OpenHound.preproc()"]
      E --> F["OpenHound.convert()"]
      G["src/pkg/main.py:app"] --> D
      H["src/pkg/source.py:source()"] --> D
      I["src/pkg/transforms.py:transforms()"] --> E
      J["src/pkg/lookup.py:EXLookup"] --> F
    end

    A -.-> D
    B -.-> E
    C -.-> F
```
*Figure 1: Bridging Natural Language Pipeline Concept to Code Entities (`OpenHound` app, decorators, and phase modules).*

Sources: `plugins/bloodhound/skills/openhound-development/references/architecture.md:5-20` [], `plugins/bloodhound/skills/openhound-development/references/register-extension.md:1-43` []

---

## Phase Registration and Extension Metadata

Every collector package registers its execution phases and application metadata in `src/<pkg>/main.py` and `extension.yaml` [plugins/bloodhound/skills/openhound-development/references/register-extension.md:1-43]().

### Application Initialization

The core application must define exactly one `OpenHound` instance:

```python
app = OpenHound("myservice", help="OpenGraph collector for MyService")
```
*Defined in `src/<pkg>/main.py` [plugins/bloodhound/skills/openhound-development/references/register-extension.md:20-20]().*

### Phase Decorators

- `@app.collect()`: Executes upstream resource collection, returning a `DltSource` [plugins/bloodhound/skills/openhound-development/references/register-extension.md:23-28]().
- `@app.preproc()`: Loads raw JSONL tables into DuckDB, optionally executing SQL transformations from `transforms.py` and mapping table identifiers [plugins/bloodhound/skills/openhound-development/references/preproc-lookup.md:5-61]().
- `@app.convert()`: Injects a `LookupManager` subclass (e.g., `EXLookup`) and yields `EXNode` and `Edge` objects [plugins/bloodhound/skills/openhound-development/references/preproc-lookup.md:104-114]().

Sources: `plugins/bloodhound/skills/openhound-development/references/register-extension.md:1-133` [], `plugins/bloodhound/skills/openhound-development/references/preproc-lookup.md:1-61` []

---

## Source Collection and Multi-Authentication

Upstream API collection is implemented in `src/<pkg>/source.py` utilizing `dlt.sources.rest_api.RESTClient` for built-in pagination, retries, and rate limiting [plugins/bloodhound/skills/openhound-development/references/source-collection.md:5-53]().

### Multi-Auth Configuration

Collectors supporting multiple authentication schemes define dedicated `@configspec` classes and accept a unified `Union[...]` parameter on the source function [plugins/bloodhound/skills/openhound-development/references/multi-auth.md:7-48]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      MA["MultiAuthCollector"] --> TC["TokenCredentials"]
      MA --> AC["AppCredentials"]
      TC --> SC["RESTClient"]
      AC --> SC
    end

    subgraph "Code Entity Space"
      TSpec["TokenCredentials(CredentialsConfiguration)"] --> Src["source(credentials: Union[TokenCredentials, AppCredentials])"]
      ASpec["AppCredentials(CredentialsConfiguration)"] --> Src
      Src --> BC["build_context(credentials)"]
      BC --> RC["RESTClient"]
    end

    MA -.-> TSpec
    MA -.-> ASpec
    SC -.-> RC
```
*Figure 2: Multi-Authentication Resolution Mapping (`TokenCredentials`, `AppCredentials`, and `build_context`).*

Sources: `plugins/bloodhound/skills/openhound-development/references/multi-auth.md:7-48` [], `plugins/bloodhound/skills/openhound-development/references/source-collection.md:5-53` []

---

## Preprocessing, SQL Transforms, and Lookup Management

When node properties or relationships require joins across multiple collected tables, OpenHound utilizes DuckDB preprocessing [plugins/bloodhound/skills/openhound-development/references/preproc-lookup.md:1-10]().

### Transforms and Lookup Classes

- **`src/<pkg>/transforms.py`**: Contains DuckDB SQL execution functions that construct derived tables (e.g., `CREATE OR REPLACE TABLE`) [plugins/bloodhound/skills/openhound-development/references/preproc-lookup.md:27-39]().
- **`src/<pkg>/lookup.py`**: Implements extension lookup managers extending `LookupManager`. Methods are wrapped with `@lru_cache` for optimized property resolution [plugins/bloodhound/skills/openhound-development/references/preproc-lookup.md:69-98]().

| Component | Target File | Core Role |
|---|---|---|
| SQL Transforms | `src/<pkg>/transforms.py` | Builds temporary/derived relational tables in DuckDB [plugins/bloodhound/skills/openhound-development/references/preproc-lookup.md:27-39]() |
| Lookup Manager | `src/<pkg>/lookup.py` | Caches and queries DuckDB tables via `self._find_single_object()` [plugins/bloodhound/skills/openhound-development/references/preproc-lookup.md:69-100]() |
| Model Integration | `src/<pkg>/models/<name>.py` | Accesses resolved attributes through `self._lookup` during conversion [plugins/bloodhound/skills/openhound-development/references/preproc-lookup.md:116-132]() |

Sources: `plugins/bloodhound/skills/openhound-development/references/preproc-lookup.md:1-155` []

---

## Asset Modeling, Nodes, and Conditional Edge Paths

Resource models under `src/<pkg>/models/` define both raw extraction schemas and OpenGraph target representations [plugins/bloodhound/skills/openhound-development/references/add-asset.md:1-21]().

### Structure of an Asset Model

Every collected asset combines a Pydantic `BaseAsset` subclass with a corresponding node property dataclass [plugins/bloodhound/skills/openhound-development/references/add-asset.md:17-21]().

```python
@dataclass
class AssetProperties(EXNodeProperties):
    """Properties for the Asset node.

    Attributes:
        hostname: The asset hostname.
    """
    hostname: str
```
*Defined in `src/<pkg>/models/<name>.py` [plugins/bloodhound/skills/openhound-development/references/add-asset.md:34-42]().*

### Edge Paths and Conditional Resolution

Edges are yielded using `Edge` objects. When target nodes must be resolved dynamically by property matching rather than static IDs, OpenHound uses `ConditionalEdgePath` [plugins/bloodhound/skills/openhound-development/references/add-asset.md:129-155]().

```python
yield Edge(
    kind=ek.MEMBERSHIP_SYNC,
    start=ConditionalEdgePath(
        kind=nk.GROUP,
        property_matchers=[
            PropertyMatch(key="tenant_domain", value=source_domain),
            PropertyMatch(key="type", value="OKTA_GROUP"),
            PropertyMatch(key="name", value=self.profile.name.upper()),
        ],
    ),
    end=EdgePath(value=self.id, match_by="id"),
    properties=EdgeProperties(traversable=True),
)
```
*Example conditional edge emission [plugins/bloodhound/skills/openhound-development/references/add-asset.md:142-155]().*

Sources: `plugins/bloodhound/skills/openhound-development/references/add-asset.md:1-180` [], `plugins/bloodhound/skills/openhound-development/references/architecture.md:21-38` []

---

## Extension Validation and Quality Gates

Before finalizing any OpenHound collector or BloodHound plugin modification, developers must execute structural validation checks and test suites within an isolated virtual environment [plugins/bloodhound/skills/openhound-development/references/validate-extension.md:1-40]().

### Validation Commands

```bash
export UV_PROJECT_ENVIRONMENT=/tmp/openhound-<source>-venv
uv run pytest
uv run ruff check src/
uv run mypy src/
```
*Execution standard for validation [plugins/bloodhound/skills/openhound-development/references/validate-extension.md:34-39]().*

### Structural Rules Checklist

- Node kind strings are strictly imported from `kinds/nodes.py` and edge kinds from `kinds/edges.py` [plugins/bloodhound/skills/openhound-development/references/validate-extension.md:9-10]().
- Every emitted node sets `environmentid` to the root/environment node identifier [plugins/bloodhound/skills/openhound-development/references/validate-extension.md:12-13]().
- Every OpenGraph property dataclass field includes docstring documentation within an `Attributes` section [plugins/bloodhound/skills/openhound-development/references/validate-extension.md:14-14]().
- Static and explicit resource registration is maintained without dynamic reflection loops [plugins/bloodhound/skills/openhound-development/references/validate-extension.md:24-25]().

Sources: `plugins/bloodhound/skills/openhound-development/references/validate-extension.md:1-78` [], `plugins/bloodhound/skills/openhound-development/SKILL.md:1-41` []

---

# Page: C2 Frameworks — Cobalt Strike, Outflank C2, Mythic, and Extensions

# C2 Frameworks — Cobalt Strike, Outflank C2, Mythic, and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/exploit-dev.toml](agents/exploit-dev.toml)
- [plugins/c2-cobaltstrike/.claude-plugin/plugin.json](plugins/c2-cobaltstrike/.claude-plugin/plugin.json)
- [plugins/c2-cobaltstrike/.codex-plugin/plugin.json](plugins/c2-cobaltstrike/.codex-plugin/plugin.json)
- [plugins/c2-cobaltstrike/README.md](plugins/c2-cobaltstrike/README.md)
- [plugins/c2-cobaltstrike/ownership.json](plugins/c2-cobaltstrike/ownership.json)
- [plugins/c2-cobaltstrike/skills/README.md](plugins/c2-cobaltstrike/skills/README.md)
- [plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/SKILL.md](plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/SKILL.md)
- [plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/agents/openai.yaml](plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/agents/openai.yaml)
- [plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/assets/icon.png](plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/assets/icon.png)
- [plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-c2/http_beacons.md](plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-c2/http_beacons.md)
- [plugins/c2-outflankc2/.claude-plugin/plugin.json](plugins/c2-outflankc2/.claude-plugin/plugin.json)
- [plugins/c2-outflankc2/.codex-plugin/plugin.json](plugins/c2-outflankc2/.codex-plugin/plugin.json)
- [plugins/c2-outflankc2/README.md](plugins/c2-outflankc2/README.md)
- [plugins/c2-outflankc2/ownership.json](plugins/c2-outflankc2/ownership.json)
- [plugins/c2-outflankc2/skills/README.md](plugins/c2-outflankc2/skills/README.md)
- [plugins/c2-outflankc2/skills/oc2-bof-script-development/SKILL.md](plugins/c2-outflankc2/skills/oc2-bof-script-development/SKILL.md)
- [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/bof-port-v2-to-v3.md](plugins/c2-outflankc2/skills/oc2-bof-script-development/references/bof-port-v2-to-v3.md)
- [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-authoring.md](plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-authoring.md)
- [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-examples.md](plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-examples.md)
- [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-runtime-api.md](plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-runtime-api.md)
- [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-authoring.md](plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-authoring.md)
- [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-examples.md](plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-examples.md)
- [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-runtime-api.md](plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-runtime-api.md)

</details>



## Purpose and Scope

This page provides an architectural overview of the Command and Control (C2) framework integration plugins within the SpecterOps skills repository. These plugins provide specialized engineering references, profile generators, script wrappers, and development kits for prominent commercial and open-source C2 platforms: Cobalt Strike, Outflank C2 (OC2), Mythic, and generic Beacon Object File (BOF) extensions.

As a parent page, this document summarizes the primary capabilities of each C2 plugin and links directly to detailed child pages for deep technical dives:
- For Cobalt Strike profile references and post-exploitation internals, see [Cobalt Strike Malleable C2 and Post-Exploitation References](#3.2.1).
- For Outflank C2 BOF development, SDK migration guides, and bot development, see [Outflank C2 BOF and Bot Development](#3.2.2).

---

## C2 Framework Architecture Overview

The repository organizes C2 capabilities into discrete, modular plugins under the root directory. Each plugin defines its own metadata manifest for AI assistance engines (`.codex-plugin/plugin.json`, `.claude-plugin/plugin.json`), ownership scopes (`ownership.json`), and skill definitions under `skills/`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        CS["Cobalt Strike Framework"]
        OC2["Outflank C2 Framework"]
        MYTHIC["Mythic C2 Framework"]
        EXT["Generic BOF Extensions"]
    end

    subgraph "Code Entity Space"
        PluginCS["plugins/c2-cobaltstrike/.codex-plugin/plugin.json"]
        PluginOC2["plugins/c2-outflankc2/ownership.json"]
        SkillOC2["plugins/c2-outflankc2/skills/oc2-bof-script-development/SKILL.md"]
        RefHttp["plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-c2/http_beacons.md"]
    end

    CS --> PluginCS
    CS --> RefHttp
    OC2 --> PluginOC2
    OC2 --> SkillOC2
    MYTHIC --> PluginCS
    EXT --> PluginOC2

    classDef default stroke:#000,fill:#fff;
```

Sources: `plugins/c2-cobaltstrike/.codex-plugin/plugin.json:1-40`(), `plugins/c2-outflankc2/ownership.json:1-10`(), `plugins/c2-outflankc2/skills/oc2-bof-script-development/SKILL.md:1-6`()

---

## Cobalt Strike Plugin (`c2-cobaltstrike`)

The `c2-cobaltstrike` plugin comprises an extensive reference and skill system (encompassing over 600 files) designed to assist operators and developers with Malleable C2 profile authoring, Aggressor Script development, Sleep language idioms, BOF loaders, and post-exploitation tradecraft integration.

### Core Capabilities
- **Malleable C2 Profiles**: Comprehensive coverage of HTTP/HTTPS beacons (`http-beacon`), DNS beacons, staging options, SSL configurations, profile syntax, variants, and parameter overrides [plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-c2/http_beacons.md:1-24]().
- **Aggressor Scripts & Sleep**: References for writing automation scripts, UI dialogs, custom menu items, and event handlers using the Sleep scripting language.
- **BOF Loader & Memory Execution**: Technical documentation regarding Beacon Object File execution mechanics, argument packaging (`bof_pack`), and process injection patterns.

For detailed specifications, syntax references, and post-exploitation structures, see [Cobalt Strike Malleable C2 and Post-Exploitation References](#3.2.1).

Sources: `plugins/c2-cobaltstrike/.codex-plugin/plugin.json:1-40`(), `plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-c2/http_beacons.md:1-25`()

---

## Outflank C2 Plugin (`c2-outflankc2`)

The `c2-outflankc2` plugin provides specialized workflows and reference material for Outflank C2 BOF script development and event-driven bot development [plugins/c2-outflankc2/ownership.json:1-10](). It covers both Version 2 (`*_bof.s1.py`, `BaseBOFTask`) and Version 3 (`oc2_sdk_python`, `@command`, `manifest.json`) authoring models [plugins/c2-outflankc2/skills/oc2-bof-script-development/SKILL.md:1-20]().

### Core Capabilities
- **OC2 BOF Script Development (`oc2-bof-script-development`)**: Guides engineers through constructing Python command wrappers, parsing arguments via `DefaultArgumentParser`, packing parameters with `bof_pack`, and managing task lifecycles [plugins/c2-outflankc2/skills/oc2-bof-script-development/SKILL.md:1-10]().
- **V2-to-V3 Migration**: Structured cookbook and hook-mapping strategies to port legacy class-based `BaseBOFTask` implementations into asynchronous `@command` provider applications [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/bof-port-v2-to-v3.md:1-45]().
- **Bot Development (`oc2-bot-development`)**: Event-driven automation workflows and runtime API usage for OC2 bots.

```mermaid
graph TD
    subgraph "Natural Language Space"
        V2Task["OC2 V2 BaseBOFTask Wrapper"]
        V3App["OC2 V3 Async Command Provider"]
    end

    subgraph "Code Entity Space"
        BaseBOF["plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-authoring.md"]
        PortGuide["plugins/c2-outflankc2/skills/oc2-bof-script-development/references/bof-port-v2-to-v3.md"]
        V3Command["plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-authoring.md"]
    end

    V2Task --> BaseBOF
    BaseBOF --> PortGuide
    PortGuide --> V3Command
    V3App --> V3Command

    classDef default stroke:#000,fill:#fff;
```

For comprehensive code examples, argument encoding TLVs, and runtime API reference guides, see [Outflank C2 BOF and Bot Development](#3.2.2).

Sources: `plugins/c2-outflankc2/ownership.json:1-10`(), `plugins/c2-outflankc2/skills/oc2-bof-script-development/SKILL.md:1-41`(), `plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-authoring.md:1-24`(), `plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-authoring.md:1-81`()

---

## Mythic C2 Plugin (`c2-mythic`)

The `c2-mythic` plugin focuses on the Mythic C2 agent ecosystem. It supplies reference architectures and integration patterns for building custom Mythic agents, implementing communication profiles (HTTP, DNS, WebSockets), and developing translation containers to normalize agent traffic and payloads.

Sources: `plugins/c2-mythic/.codex-plugin/plugin.json` (implied by catalog structure)

---

## Extensions Plugin (`c2-extensions`)

The `c2-extensions` plugin provides generic Beacon Object File (BOF) development patterns, cross-compiler build recipes, and template structures applicable across multiple C2 platforms that support COFF object loading (such as Cobalt Strike and derivative loaders).

Sources: `plugins/c2-extensions/` (implied by repository architecture)

---

# Page: Cobalt Strike Malleable C2 and Post-Exploitation References

# Cobalt Strike Malleable C2 and Post-Exploitation References

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-c2/http_beacons.md](plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-c2/http_beacons.md)
- [plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-c2/index.md](plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-c2/index.md)
- [plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-c2/profile_language.md](plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-c2/profile_language.md)
- [plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-postex/index.md](plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-postex/index.md)
- [plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-postex/process_injection.md](plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-postex/process_injection.md)
- [plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-postex/user_defined_reflective_loader.md](plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-postex/user_defined_reflective_loader.md)

</details>



## Purpose and Scope

This wiki page provides a technical deep dive into the Cobalt Strike Malleable Command and Control (C2) profile reference system and post-exploitation configuration mechanics used within the `c2-cobaltstrike` plugin (`[plugins/c2-cobaltstrike/]()`). It covers the profile language specification, data transform operations, HTTP and DNS beacon configurations, process injection primitives, User-Defined Reflective Loader (UDRL) integration via Aggressor script hooks, and memory/PE indicator controls.

---

## 1. Malleable C2 Profile Reference System

Cobalt Strike Malleable C2 profiles act as interpreter programs that dictate how network transaction indicators, payload staging, and in-memory behaviors are structured `[plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-c2/index.md:20-21]`. When the Cobalt Strike team server parses a profile (`./teamserver [external IP] [password] [/path/to/my.profile]`), it configures both the client-side payload generation routines and the server-side extraction logic `[plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-c2/index.md:20-24]`.

### Profile Language and Data Transform Architecture

Profiles use block-based scopes delimited by curly braces, setting global or transaction-specific options (`[plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-c2/profile_language.md:7-25]`). Within transaction blocks (`http-get`, `http-post`, etc.), client and server indicators define the bidirectional data pipeline. 

Data transforms execute a sequential series of operations on telemetry items (such as Beacon metadata). Each forward transformation has a deterministic inverse execution path used by the team server to recover original values `[plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-c2/profile_language.md:20-68]`:

```mermaid
graph TD
    Start["StartMetadata"] --> T1["base64"]
    T1 --> T2["prepend \"user=\""]
    T2 --> T3["header \"Cookie\""]
    
    subgraph NaturalLanguageSpace
        T3
    end
    
    subgraph CodeEntitySpace
        ServerExtract["TeamServer::ExtractMetadata"]
        HeaderParse["HTTP::ParseHeaderCookie"]
        RemovePrepend["InversePrepend \"user=\""
        Base64Decode["Base64Decode"]
    end
    
    T3 --> ServerExtract
    ServerExtract --> HeaderParse
    HeaderParse --> RemovePrepend
    RemovePrepend --> Base64Decode
```
*Sources: [plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-c2/profile_language.md:46-68]()*

Data transform statements and their inverses include:
- `append "string"` / Remove last length characters `[plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-c2/profile_language.md:76]()`
- `base64` / Base64 Decode `[plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-c2/profile_language.md:77]()`
- `base64url` / URL-safe Base64 Decode `[plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-c2/profile_language.md:78]()`
- `mask` / XOR mask with random key `[plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-c2/profile_language.md:79]()`
- `netbios` / NetBIOS Encode `'a'` `[plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-c2/profile_language.md:80]()`
- `netbiosu` / NetBIOS Encode `'A'` `[plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-c2/profile_language.md:81]()`
- `prepend "string"` / Remove first length characters `[plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-c2/profile_language.md:82]()`

Every data transform concludes with a single termination statement (`header "header"`, `parameter "key"`, `print`, or `uri-append`) which determines storage placement within the HTTP transaction `[plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-c2/profile_language.md:86-95]`.

### HTTP and DNS Beacon Configuration

The `http-beacon` block specifies general attributes for HTTP/HTTPS beacons, controlling underlying WinINet versus WinHTTP API choices and check-in padding behavior `[plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-c2/http_beacons.md:1-11]`:

- `library`: Specifies `"wininet"` or `"winhttp"` as the underlying communication library `[plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-c2/http_beacons.md:22]`.
- `data_required`: Boolean flag forcing data inclusion in all beacon check-ins to prevent empty HTTP 200 OK responses `[plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-c2/http_beacons.md:23]`.
- `data_required_length`: Configures fixed, ranged, or random lengths (`1-2048`) for "nothing to do" payload padding `[plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-c2/http_beacons.md:24]`.

Sources:
- `[plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-c2/index.md:1-34]()`
- `[plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-c2/profile_language.md:1-115]()`
- `[plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-c2/http_beacons.md:1-24]()`

---

## 2. Post-Exploitation and Memory Indicators

Beyond network wire-format profiles, Malleable C2 configurations dictate in-memory characteristics, process injection mechanics, BOF execution behaviors, and reflective loading routines `[plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-postex/index.md:12]`.

### Process Injection and Drip-Loading

The `process-inject` block shapes injected shellcode and Beacon Object File (BOF) allocation behaviors `[plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-postex/process_injection.md:3]`:

```mermaid
graph TD
    ProcInject["ProcessInjectBlock"] --> Alloc["Allocator: VirtualAllocEx / NtMapViewOfSection"]
    ProcInject --> BofAlloc["BofAllocator: VirtualAlloc / HeapAlloc"]
    ProcInject --> Perms["Permissions: startrwx & userwx"]
    ProcInject --> Transforms["Transform x86/x64: prepend & append"]
    ProcInject --> Execute["Execute Methods: CreateThread / NtQueueApcThread-s"]
    
    subgraph NaturalLanguageSpace
        ProcInject
    end
    
    subgraph CodeEntitySpace
        RemoteAlloc["VirtualAllocExAPI"]
        LocalAlloc["VirtualAllocAPI"]
        QueueAPC["NtQueueApcThreadKernel"]
    end
    
    Alloc --> RemoteAlloc
    BofAlloc --> LocalAlloc
    Execute --> QueueAPC
```
*Sources: [plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-postex/process_injection.md:1-68]()*

Key options within the `process-inject` configuration include:
- `allocator`: Remote memory allocation method (`VirtualAllocEx` or `NtMapViewOfSection`) `[plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-postex/process_injection.md:43]`.
- `bof_allocator`: Local BOF memory allocation method (`VirtualAlloc`, `MapViewOfFile`, or `HeapAlloc`) `[plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-postex/process_injection.md:44]`.
- `bof_reuse_memory`: Boolean flag to cache and reuse local memory allocations across BOF invocations `[plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-postex/process_injection.md:45]`.
- `startrwx` / `userwx`: Initial and final memory protection toggles (`RWX`, `RW`, or `RX`) `[plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-postex/process_injection.md:47-48]`.
- Drip-loading controls (`use_driploading`, `dripload_delay`) to throttle injection chunk writes `[plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-postex/process_injection.md:70-80]`.

### User-Defined Reflective Loader (UDRL) and Aggressor Hooks

Cobalt Strike supports custom reflective loaders via the Artifact Kit and Aggressor script hook architecture `[plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-postex/user_defined_reflective_loader.md:3]`. 

| Aggressor Hook / Function | Description |
| ------------------------- | ----------- |
| `BEACON_RDLL_GENERATE` | Hook for standard reflective loader replacement `[plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-postex/user_defined_reflective_loader.md:12]` |
| `BEACON_RDLL_GENERATE_LOCAL` | Advanced hook providing Beacon ID, `GetModuleHandleA`, and `GetProcAddress` pointers `[plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-postex/user_defined_reflective_loader.md:13-14]` |
| `setup_strings` | Applies Malleable C2 profile strings to the beacon payload `[plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-postex/user_defined_reflective_loader.md:20]` |
| `setup_transformations` | Applies Malleable C2 data transformation rules `[plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-postex/user_defined_reflective_loader.md:21]` |
| `pedump` | Parses PE headers and sections into a map structure similar to `peclone dump` `[plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-postex/user_defined_reflective_loader.md:27]` |

Sources:
- `[plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-postex/index.md:1-13]()`
- `[plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-postex/process_injection.md:1-79]()`
- `[plugins/c2-cobaltstrike/skills/cobalt-strike-malleable-c2-development/references/malleable-postex/user_defined_reflective_loader.md:1-77]()`

---

# Page: Outflank C2 BOF and Bot Development

# Outflank C2 BOF and Bot Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/c2-outflankc2/skills/oc2-bof-script-development/SKILL.md](plugins/c2-outflankc2/skills/oc2-bof-script-development/SKILL.md)
- [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/bof-port-v2-to-v3.md](plugins/c2-outflankc2/skills/oc2-bof-script-development/references/bof-port-v2-to-v3.md)
- [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-authoring.md](plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-authoring.md)
- [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-examples.md](plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-examples.md)
- [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-runtime-api.md](plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-runtime-api.md)
- [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-authoring.md](plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-authoring.md)
- [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-examples.md](plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-examples.md)
- [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-runtime-api.md](plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-runtime-api.md)
- [plugins/c2-outflankc2/skills/oc2-bot-development/SKILL.md](plugins/c2-outflankc2/skills/oc2-bot-development/SKILL.md)
- [plugins/c2-outflankc2/skills/oc2-bot-development/references/bot-development.md](plugins/c2-outflankc2/skills/oc2-bot-development/references/bot-development.md)
- [plugins/c2-outflankc2/skills/oc2-bot-development/references/bot-runtime-api.md](plugins/c2-outflankc2/skills/oc2-bot-development/references/bot-runtime-api.md)

</details>



## Purpose and Scope

This page provides a deep technical dive into Outflank C2 (OC2) Beacon Object File (BOF) script development, event-driven bot creation, runtime APIs, and the evolution of the OC2 Software Development Kit (SDK) architecture from Version 2 to Version 3. It details wrapper packaging, lifecycle hooks, argument serialization (TLV encoding and `bof_pack`), manifest configurations, artifact management, and bot automation subsystems.

Sources: [plugins/c2-outflankc2/skills/oc2-bof-script-development/SKILL.md:1-40](), [plugins/c2-outflankc2/skills/oc2-bot-development/SKILL.md:1-27]()

---

## 1. OC2 BOF Script Architecture Overview

Outflank C2 Python wrappers expose compiled Beacon Object Files as command primitives inside the OC2 server framework. OC2 wrapper development spans two distinct major versions:
- **Version 2**: Relies on the legacy `BaseBOFTask` class framework, scanning local directories (`shared/bofs`) for `*_bof.s1.py` scripts and managing execution hooks internally [plugins/c2-outflankc2/skills/oc2-bof-script-development/SKILL.md:18](), [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-authoring.md:1-24]().
- **Version 3**: Implements an asynchronous, application-based command provider architecture utilizing `oc2_sdk_python`, the `@command` decorator, structured manifest definitions (`manifest.json`), and explicit REST artifact interactions (`upsert_artifact`, `schedule_task`) [plugins/c2-outflankc2/skills/oc2-bof-script-development/SKILL.md:19](), [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-authoring.md:1-81]().

Sources: [plugins/c2-outflankc2/skills/oc2-bof-script-development/SKILL.md:1-40]()

---

## 2. Version 2 BOF Architecture (`BaseBOFTask`)

### Packaging and Discovery

Version 2 BOF wrappers are discovered by scanning the `shared/bofs` directory structure for files adhering to the `_bof.s1.py` naming convention (e.g., `sample_bof.s1.py`) [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-authoring.md:1-8](). A command named `sample` automatically resolves architecture-specific object files such as `sample.x86.o`, `sample.x64.o`, or `sample.arm64.o` from the task base path [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-authoring.md:1-8](). 

### Lifecycle Hooks and Execution Flow

The `BaseBOFTask` base class executes validation and encoding hooks in a strict, predefined sequence:

```mermaid
graph TD
    A["split_arguments"] --> B["rewrite_arguments"]
    B --> C["validate_arguments"]
    C --> D["validate_binary_content"]
    D --> E["validate_files"]
    E --> F["_encode_arguments_bof"]
    F --> G["BaseBOFTask.run"]
    G --> H["exec_bof"]

    subgraph "Code Entity Space"
        A
        B
        C
        D
        E
        F
        G
        H
    end
```
*Figure 1: Version 2 `BaseBOFTask` execution and hook pipeline.*

Sources: [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-authoring.md:9-24]()

| Hook Method | Purpose |
|---|---|
| `split_arguments()` | Customizes tokenization or preserves single paths [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-authoring.md:9-13]() |
| `rewrite_arguments()` | Normalizes operator input prior to validation [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-authoring.md:9-14]() |
| `validate_arguments()` | Performs local semantic or cross-field validation [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-authoring.md:9-15]() |
| `validate_binary_content()` | Validates BOF binary size limits and COFF headers [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-authoring.md:9-16]() |
| `validate_files()` | Validates uploaded task files [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-authoring.md:9-17]() |
| `_encode_arguments_bof()` | Returns typed argument tuples `(BOFArgumentEncoding, value)` in ABI order [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-authoring.md:9-18]() |
| `run()` | Enforces target restrictions and schedules the execution command [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-authoring.md:9-23]() |

Sources: [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-authoring.md:1-24]()

### Runtime Enums and Constructors

The `BaseBOFTask` constructor accepts configuration arguments such as `name`, `base_binary_name`, `base_binary_path`, `min_privilege`, `supported_architectures`, `supported_os`, and `bof_type` [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-runtime-api.md:1-16](). Key enumeration classes include:
- `ImplantArch`: `INTEL_X86`, `INTEL_X64`, `ARM64` [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-runtime-api.md:18-20]()
- `ImplantOSType`: `WINDOWS`, `MAC_OS`, `LINUX` [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-runtime-api.md:18-21]()
- `ImplantPrivilege`: `UNTRUSTED`, `LOW`, `MEDIUM`, `HIGH`, `SYSTEM`, `PROTECTED_PROCESS` [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-runtime-api.md:18-22]()
- `BOFType`: `DEFAULT` (`exec_bof`), `DEFAULT_NON_THREADED` (`exec_bof_non_threaded`), `ASYNC` (`exec_bof_async`) [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-runtime-api.md:18-24,41-54]()

Sources: [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-runtime-api.md:1-62]()

---

## 3. Version 3 BOF Architecture (`@command` & SDK)

### Application Layout and Manifest Configuration

Version 3 command providers are packaged as standalone applications containing a `pyproject.toml`, `uv.lock`, a `manifest.json` file, and provider scripts [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-authoring.md:1-46](). The `manifest.json` declares runtime properties (`uv-python`), minimum API versions (`_metadata.min_api_version`), and artifact declarations (`artifacts[]` with type `"bof"`) [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-authoring.md:47-81]().

Unlike V2, V3 does not discover commands via directory scanning; instead, application command providers connect to OC2 and register decorated handlers via `app.command_provider.add_commands_from_module(...)` prior to calling `Application.run()` [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-authoring.md:85-87]().

Sources: [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-authoring.md:1-115]()

### Command Decorator and Runtime API

Commands are defined using the `@command` decorator alongside `CommandSupport` metadata specifying operating systems and architectures [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-runtime-api.md:1-16](). 

```python
@command(
    name="env",
    description="List environment variables.",
    support=[CommandSupport(OperatingSystem.WINDOWS, Architecture.INTEL_X64)],
)
async def env(ctx: CommandContext) -> None:
    ...
```
*(Reference implementation structure)* [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-examples.md:29-46]()

Sources: [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-runtime-api.md:1-24]()

### Argument Packing and TLV Serialization

Argument packing is handled explicitly via `bof_pack` or `bof_pack_for_task` from `oc2_sdk_python.bof` [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-runtime-api.md:25-32](). The serialized payload consists of an 8-byte message header followed by ordered Type-Length-Value (TLV) structures:
- Message type (2-byte LE, value `7`) [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-runtime-api.md:33-36]()
- Message version (2-byte LE, value `1`) [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-runtime-api.md:33-37]()
- Total message length (4-byte LE) [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-runtime-api.md:33-38]()
- Repeated TLV records: Encoding type (4-byte LE), Value length (4-byte LE), Value bytes [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-runtime-api.md:39-43]()

| Encoding | Code | Python Value | Wire Format |
|---|---:|---|---|
| `WSTR` | `10` | `str` | NUL-terminated UTF-16LE [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-runtime-api.md:47-49]() |
| `STR` | `20` | `str` | NUL-terminated UTF-8 [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-runtime-api.md:47-50]() |
| `BUFFER` | `30` | `bytes` | Unchanged bytes (subject to 4-byte rule) [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-runtime-api.md:47-51]() |
| `INT` | `40` | `int` | Signed 32-bit little-endian [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-runtime-api.md:47-52]() |
| `SHORT` | `50` | `int` | Signed 16-bit little-endian [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-runtime-api.md:47-53]() |

Sources: [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-runtime-api.md:25-58]()

### Binary Resolution and Execution Opcodes

To execute a BOF in V3, providers read the manifest artifact via `read_manifest_artifact`, register it using `upsert_artifact`, and schedule an implant task via `ctx.schedule_task` [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-runtime-api.md:86-97](). Supported execution opcodes include:
- `exec_bof`: Default execution mode running in a new thread with exception handling [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-runtime-api.md:103-107]()
- `exec_bof_async`: Long-running execution mode controllable via `cancel` and task UIDs [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-runtime-api.md:103-108]()

Sources: [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v3/bof-runtime-api.md:82-111]()

---

## 4. Version 2 to Version 3 Porting Cookbook

When migrating V2 BOF scripts (`*_bof.s1.py`) to V3 applications, automatic class reuse is unsupported [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/bof-port-v2-to-v3.md:1-6](). Wrappers must be refactored into asynchronous command providers utilizing `@command` [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/bof-port-v2-to-v3.md:7-9]().

### Hook and API Mapping Summary

| V2 Concept | V3 Equivalent |
|---|---|
| `class X(BaseBOFTask)` | `@command` decorator + `async def` handler [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/bof-port-v2-to-v3.md:31-33]() |
| Constructor base binary properties | Manifest `artifacts[]` entries and `read_manifest_artifact` [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/bof-port-v2-to-v3.md:31-34]() |
| `supported_architectures` / `supported_os` | Explicit `CommandSupport` OS/architecture pairings [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/bof-port-v2-to-v3.md:31-35]() |
| `min_privilege` | Explicit runtime check via `ImplantsApi` and integrity levels [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/bof-port-v2-to-v3.md:31-36]() |
| `_encode_arguments_bof()` tuples | `bof_pack()` or `bof_pack_for_task()` [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/bof-port-v2-to-v3.md:31-44]() |
| `BOFType.DEFAULT` | `ctx.schedule_task(name="exec_bof")` [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/bof-port-v2-to-v3.md:31-46]() |
| `BOFType.ASYNC` | `ctx.schedule_task(name="exec_bof_async")` [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/bof-port-v2-to-v3.md:31-48]() |
| `rewrite_response()` | `await ctx.wait_for_task_response(...)` followed by parsing [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/bof-port-v2-to-v3.md:31-52]() |

Sources: [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/bof-port-v2-to-v3.md:29-56]()

---

## 5. Outflank C2 Event-Driven Bot Development

### Bot Model and Discovery

OC2 supports event-driven automation bots written in Python [plugins/c2-outflankc2/skills/oc2-bot-development/SKILL.md:8-10](). The bot engine discovers bots by scanning Python files under `shared/bots/on`, instantiating classes derived from `BaseBot` (excluding classes starting with `Base`) [plugins/c2-outflankc2/skills/oc2-bot-development/references/bot-development.md:1-6](). 

Bots operate outside database transactions; mutating an `Implant` or `BaseTask` in-memory object only modifies local state, requiring explicit OC2 services for persistence [plugins/c2-outflankc2/skills/oc2-bot-development/references/bot-development.md:7-9]().

Sources: [plugins/c2-outflankc2/skills/oc2-bot-development/references/bot-development.md:1-10]()

### Bot Runtime Architecture

```mermaid
graph TD
    A["OC2ServerEvent"] --> B["BaseBot"]
    B --> C["on_new_implant"]
    B --> D["on_implant_checkin"]
    B --> E["on_task_request"]
    B --> F["on_task_response"]
    
    C --> G["ImplantService"]
    D --> G
    E --> H["TaskService"]
    F --> H
    
    C --> I["ChannelService"]
    D --> I

    subgraph "Code Entity Space"
        A
        B
        C
        D
        E
        F
        G
        H
        I
    end
```
*Figure 2: Bot event propagation and service delegation architecture.*

Sources: [plugins/c2-outflankc2/skills/oc2-bot-development/references/bot-runtime-api.md:1-44]()

### Runtime Services and Accessors

Bots interact with the OC2 server through core service singletons:
- **`TaskService`**: Schedules tasks against implants via `TaskService().schedule_task(implant_uid=uid, task=task)` [plugins/c2-outflankc2/skills/oc2-bot-development/references/bot-runtime-api.md:16-23]()
- **`ImplantService`**: Resolves implant objects via `ImplantService().get_by_uid(uid)` or `ImplantService().get_all_implants()` [plugins/c2-outflankc2/skills/oc2-bot-development/references/bot-runtime-api.md:24-32]()
- **`ChannelService`**: Manages network tunnels and redirection channels (`PORT_FORWARD`, `REV_PORT_FORWARD`, `LINK`, `SOCKS`) via `ChannelService.create_channel(...)` and `ChannelService.delete_channel(...)` [plugins/c2-outflankc2/skills/oc2-bot-development/references/bot-runtime-api.md:33-49]()

Typed task classes (e.g., `SleepTask`, `NoteTask`, `LsTask`, `ExitTask`, `ExecBOFTask`) are imported from `outflank_stage1.task.tasks`, while untyped server commands utilize `GenericTask` [plugins/c2-outflankc2/skills/oc2-bot-development/references/bot-runtime-api.md:50-71]().

Sources: [plugins/c2-outflankc2/skills/oc2-bot-development/references/bot-runtime-api.md:1-135]()

---

# Page: Tradecraft Plugins — Linux, macOS, and Windows

# Tradecraft Plugins — Linux, macOS, and Windows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/tradecraft-linux/.codex-plugin/plugin.json](plugins/tradecraft-linux/.codex-plugin/plugin.json)
- [plugins/tradecraft-linux/README.md](plugins/tradecraft-linux/README.md)
- [plugins/tradecraft-linux/ownership.json](plugins/tradecraft-linux/ownership.json)
- [plugins/tradecraft-linux/skills/README.md](plugins/tradecraft-linux/skills/README.md)
- [plugins/tradecraft-linux/skills/linux-process-injection/SKILL.md](plugins/tradecraft-linux/skills/linux-process-injection/SKILL.md)
- [plugins/tradecraft-linux/skills/linux-process-injection/agents/openai.yaml](plugins/tradecraft-linux/skills/linux-process-injection/agents/openai.yaml)
- [plugins/tradecraft-linux/skills/linux-process-injection/assets/icon.png](plugins/tradecraft-linux/skills/linux-process-injection/assets/icon.png)
- [plugins/tradecraft-linux/skills/linux-process-injection/assets/icon.svg](plugins/tradecraft-linux/skills/linux-process-injection/assets/icon.svg)
- [plugins/tradecraft-linux/skills/linux-process-injection/references/capability-matrix.md](plugins/tradecraft-linux/skills/linux-process-injection/references/capability-matrix.md)
- [plugins/tradecraft-mac/.codex-plugin/plugin.json](plugins/tradecraft-mac/.codex-plugin/plugin.json)
- [plugins/tradecraft-mac/README.md](plugins/tradecraft-mac/README.md)
- [plugins/tradecraft-mac/ownership.json](plugins/tradecraft-mac/ownership.json)
- [plugins/tradecraft-mac/skills/README.md](plugins/tradecraft-mac/skills/README.md)
- [plugins/tradecraft-mac/skills/macos-initial-access/SKILL.md](plugins/tradecraft-mac/skills/macos-initial-access/SKILL.md)
- [plugins/tradecraft-mac/skills/macos-initial-access/agents/openai.yaml](plugins/tradecraft-mac/skills/macos-initial-access/agents/openai.yaml)
- [plugins/tradecraft-mac/skills/macos-initial-access/assets/icon.png](plugins/tradecraft-mac/skills/macos-initial-access/assets/icon.png)
- [plugins/tradecraft-mac/skills/macos-initial-access/assets/icon.svg](plugins/tradecraft-mac/skills/macos-initial-access/assets/icon.svg)
- [plugins/tradecraft-mac/skills/macos-initial-access/references/app-bundles.md](plugins/tradecraft-mac/skills/macos-initial-access/references/app-bundles.md)
- [plugins/tradecraft-mac/skills/macos-initial-access/references/disk-images.md](plugins/tradecraft-mac/skills/macos-initial-access/references/disk-images.md)
- [plugins/tradecraft-mac/skills/macos-initial-access/references/installer-packages.md](plugins/tradecraft-mac/skills/macos-initial-access/references/installer-packages.md)

</details>



## Purpose and Scope

This page provides technical documentation for the platform-specific tradecraft plugins in the SpecterOps skills repository: `tradecraft-linux`, `tradecraft-mac`, and `tradecraft-windows`. These plugins provide structured offensive security workflows, primitive capability matrices, execution models, and trust control assessments for AI assistants interacting with host operating systems. 

---

## 1. Linux Tradecraft (`tradecraft-linux`)

The `tradecraft-linux` plugin provides capabilities focused on Linux process injection, execution tradecraft, persistence validation, and service context analysis [plugins/tradecraft-linux/.codex-plugin/plugin.json:1-35](). Its core engine centers around the `linux-process-injection` skill, supported by exploit development and proof-of-concept developer agents [plugins/tradecraft-linux/ownership.json:1-12]().

### Process Injection Models and Primitives

Unlike Windows, Linux lacks direct equivalents to `VirtualAllocEx`, `VirtualProtectEx`, or `CreateRemoteThread`. Instead, memory allocation, permission modifications, and thread creation must be induced within the target process [plugins/tradecraft-linux/skills/linux-process-injection/SKILL.md:8-12](). 

Injection methods are categorized into two primary models [plugins/tradecraft-linux/skills/linux-process-injection/SKILL.md:14-18]():
1. **Live Process Modification**: Modifying an existing image using `ptrace`, `/proc/<pid>/mem`, or `process_vm_writev` following an `overwrite -> execute -> recover` lifecycle.
2. **Controlled Launch / Execution**: Arranging loading into a new image via `LD_PRELOAD` or seccomp user notifications.

#### Capability Matrix and Constraints

The `linux-process-injection` skill relies on a strict capability matrix defined in `plugins/tradecraft-linux/skills/linux-process-injection/references/capability-matrix.md` [plugins/tradecraft-linux/skills/linux-process-injection/SKILL.md:36-38]():

* **`ptrace`**: Provides memory and register access with per-thread control [plugins/tradecraft-linux/skills/linux-process-injection/references/capability-matrix.md:7-9](). Gated by `PTRACE_MODE_ATTACH_REALCREDS`, dumpability flags, capabilities, and LSM/Yama policy.
* **`/proc/<pid>/mem`**: Provides remote memory access using filesystem credentials (`PTRACE_MODE_ATTACH_FSCREDS`) [plugins/tradecraft-linux/skills/linux-process-injection/references/capability-matrix.md:10-10](). Non-writable VMA access depends heavily on kernel proc-mem override policies.
* **`process_vm_writev`**: Performs batched writes to writable remote memory without register or stop control [plugins/tradecraft-linux/skills/linux-process-injection/references/capability-matrix.md:11-11]().
* **`LD_PRELOAD`**: Leverages the dynamic loader (`ld.so`) to map a shared object during process execution, subject to secure execution mode and static compilation limits [plugins/tradecraft-linux/skills/linux-process-injection/references/capability-matrix.md:12-12]().
* **Seccomp User Notification**: Mediates selected system calls (such as `openat`) via a supervisor process using `SECCOMP_IOCTL_NOTIF_ADDFD` [plugins/tradecraft-linux/skills/linux-process-injection/references/capability-matrix.md:13-13]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Live["Live Process Injection Request"]
        NL_Launch["Controlled Launch Request"]
    end

    subgraph "CodeEntitySpace"
        Plugin["tradecraft-linux plugin.json"] --> Skill["linux-process-injection SKILL.md"]
        Skill --> Matrix["capability-matrix.md"]
        Matrix --> Ptrace["ptrace PTRACE_POKETEXT"]
        Matrix --> ProcMem["/proc/pid/mem"]
        Matrix --> VMWrite["process_vm_writev"]
        Matrix --> Preload["LD_PRELOAD Dynamic Loader"]
        Matrix --> Seccomp["seccomp-notify listener"]
    end

    NL_Live --> Ptrace
    NL_Live --> ProcMem
    NL_Live --> VMWrite
    NL_Launch --> Preload
    NL_Launch --> Seccomp

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Sources: [plugins/tradecraft-linux/.codex-plugin/plugin.json:1-35](), [plugins/tradecraft-linux/skills/linux-process-injection/SKILL.md:1-42](), [plugins/tradecraft-linux/skills/linux-process-injection/references/capability-matrix.md:1-14]() *

---

## 2. macOS Tradecraft (`tradecraft-mac`)

The `tradecraft-mac` plugin offers initial access, execution, and persistence workflows targeting macOS environments [plugins/tradecraft-mac/ownership.json:1-12](). Its core capabilities are driven by the `macos-initial-access` skill [plugins/tradecraft-mac/skills/macos-initial-access/SKILL.md:1-32]().

### Trust Controls and Enforcement

Initial access tradecraft on macOS must navigate Apple's rigorous trust and validation stack:
* **Code Signing**: Binds developer identity and integrity metadata to code. All nested executables, frameworks, and helpers must be signed before signing the outer bundle [plugins/tradecraft-mac/skills/macos-initial-access/SKILL.md:21-21]().
* **Hardened Runtime**: Restricts process tampering, unsigned executable memory injection, DYLD manipulation, and untrusted libraries [plugins/tradecraft-mac/skills/macos-initial-access/SKILL.md:22-22](). It is mandatory for notarization.
* **Notarization**: Automated Apple malware and signing checks that issue a ticket for Gatekeeper validation [plugins/tradecraft-mac/skills/macos-initial-access/SKILL.md:23-23]().
* **Gatekeeper**: Evaluates downloaded or quarantined software for signatures, notarization, and provenance [plugins/tradecraft-mac/skills/macos-initial-access/SKILL.md:24-24]().

### Format Routing

The plugin routes formatting requests based on the selected delivery mechanism [plugins/tradecraft-mac/skills/macos-initial-access/SKILL.md:26-32]():
* **App Bundles (`.app`)**: Directory structures containing an `Info.plist` and a Mach-O binary executable.
* **Installer Packages (`.pkg`)**: Component or product packages containing payload files, with optional `preinstall` or `postinstall` shell scripts.
* **Disk Images (`.dmg`)**: Compressed filesystem containers used for distributing application bundles.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_MacAccess["macOS Initial Access Generation"]
        NL_Trust["Trust and Notarization Check"]
    end

    subgraph "CodeEntitySpace"
        PluginMac["tradecraft-mac plugin.json"] --> SkillMac["macos-initial-access SKILL.md"]
        SkillMac --> RefApp["references/app-bundles.md"]
        SkillMac --> RefPkg["references/installer-packages.md"]
        SkillMac --> RefDmg["references/disk-images.md"]
        RefApp --> MachO["Mach-O Binary & Info.plist"]
        RefPkg --> Scripts["preinstall / postinstall scripts"]
        RefDmg --> HDIUtil["hdiutil create / attach"]
    end

    NL_MacAccess --> RefApp
    NL_MacAccess --> RefPkg
    NL_MacAccess --> RefDmg
    NL_Trust --> SkillMac

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Sources: [plugins/tradecraft-mac/.codex-plugin/plugin.json](), [plugins/tradecraft-mac/skills/macos-initial-access/SKILL.md:1-32]() *

---

## 3. Windows Tradecraft (`tradecraft-windows`)

The `tradecraft-windows` plugin covers advanced Windows-specific tradecraft, with a primary focus on Component Object Model (COM) proxy triage, object marshalling, and interface hijacking.

### COM Proxy Triage Mechanics

Windows COM proxy triage involves analyzing how out-of-process and cross-machine COM servers marshal interface method calls through proxy and stub DLLs. Key operational aspects include:
* **Proxy-Stub Registration**: Inspecting registry hives (`HKCR\Interface`) to map interface IDs (IIDs) to proxy CLSIDs and their corresponding proxy DLLs.
* **Custom Marshalling vs. Standard Marshalling**: Distinguishing between standard marshalled interfaces (using `CoGetStandardMarshal`) and custom implementations that implement `IMarshal` to control object serialization across process boundaries.
* **Activator Triage**: Analyzing object activation requests via `CoCreateInstance`, `CoGetClassObject`, and Moniker parsing to identify unauthorized or high-privilege COM activation paths.

---

---

# Page: Reconnaissance, Social Engineering, and Payloads

# Reconnaissance, Social Engineering, and Payloads

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/plugins/marketplace.json](.agents/plugins/marketplace.json)
- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [README.md](README.md)
- [plugins/ops-infrastructure/.claude-plugin/plugin.json](plugins/ops-infrastructure/.claude-plugin/plugin.json)
- [plugins/ops-infrastructure/.codex-plugin/plugin.json](plugins/ops-infrastructure/.codex-plugin/plugin.json)
- [plugins/ops-infrastructure/README.md](plugins/ops-infrastructure/README.md)
- [plugins/ops-infrastructure/skills/README.md](plugins/ops-infrastructure/skills/README.md)
- [plugins/ops-infrastructure/skills/iac-attack-surface/SKILL.md](plugins/ops-infrastructure/skills/iac-attack-surface/SKILL.md)
- [plugins/ops-infrastructure/skills/iac-attack-surface/agents/openai.yaml](plugins/ops-infrastructure/skills/iac-attack-surface/agents/openai.yaml)
- [plugins/ops-infrastructure/skills/iac-attack-surface/assets/icon.svg](plugins/ops-infrastructure/skills/iac-attack-surface/assets/icon.svg)
- [tools/maintenance/catalog.toml](tools/maintenance/catalog.toml)

</details>



## Purpose and Scope

This section covers the security operations plugins dedicated to external and internal reconnaissance, social engineering campaigns, payload crafting, infrastructure management, and specialized protocol assessments. These capabilities span the `ops-reconnaissance`, `social-engineering`, `payloads`, `ops-infrastructure`, `ops-sccm`, `ops-adcs`, and `ops-mssql` plugins [README.md:116](). Each plugin integrates into the Codex and Claude Code platforms via declarative manifests, skill definitions, and specialized agent routing.

---

## 3.4.1 Ops Reconnaissance (`ops-reconnaissance`)

The `ops-reconnaissance` plugin provides structured workflows for OSINT gathering, Shodan queries, Nmap service enumeration, and exposure discovery [README.md:116](). 

### Architecture and Execution Flow
The reconnaissance workflow bridges natural language reconnaissance intents to concrete tooling commands, aggregating target scope definitions, port scanning parameters, and exposure analysis.

```mermaid
graph TD
    UserQuery["User Natural Language Query"] -->|Triggers| ReconSkill["ops-reconnaissance Skill"]
    ReconSkill -->|Executes| NmapEngine["Nmap Service Enumeration"]
    ReconSkill -->|Queries| ShodanAPI["Shodan Exposure Discovery"]
    NmapEngine --> OutputParser["Structured Finding Parser"]
    ShodanAPI --> OutputParser
    OutputParser --> AssessmentReport["Assessment-Ready Recon Findings"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [README.md:116](), [.claude-plugin/marketplace.json:33]()*

---

## 3.4.2 Social Engineering (`social-engineering`)

The `social-engineering` plugin structures research, pretext development, and phishing campaign design for authorized security assessments [README.md:127]().

### Workflow and Mechanics
The plugin equips AI assistants with methodology checklists for phishing, vishing, and physical pretexts. It assists operators in tailoring messaging to organizational contexts while maintaining strict safety boundaries around campaign execution.

*Sources: [README.md:127](), [.claude-plugin/marketplace.json:110]()*

---

## 3.4.3 Payloads and Electron Application Auditing (`payloads`)

The `payloads` plugin provides reusable workflows for Electron application auditing, payload repackaging, and persistence establishment [README.md:120]().

### Audit and Repackaging Pipeline
Electron-based desktop applications frequently expose insecure IPC bindings, node integration flaws, or unprotected preload scripts. The `payloads` plugin guides operators through unpacking application bundles (e.g., `app.asar`), reviewing JavaScript entry points, injecting payloads or persistence mechanisms, and repackaging the application archive.

```mermaid
graph TD
    AsarFile["app.asar Archive"] -->|Unpacks| Extractor["asar Extract Engine"]
    Extractor -->|Analyzes| Codebase["Main & Renderer JS Codebase"]
    Codebase -->|Identifies| IPCFlaws["Insecure IPC / Node Integration"]
    Codebase -->|Injects| Persistence["Persistence / Payload Logic"]
    Persistence -->|Repacks| RepackagedAsar["Modified app.asar"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [README.md:120](), [.claude-plugin/marketplace.json:61]()*

---

## 3.4.4 Infrastructure Operations and IaC Attack Surface (`ops-infrastructure`)

The `ops-infrastructure` plugin coordinates operational infrastructure tasks, including scoped SSH sessions, proxychains tunnel management, `nftables` firewall updates, and infrastructure-as-code (IaC) misconfiguration reviews [plugins/ops-infrastructure/README.md:1]().

### IaC Attack Surface Analysis (`iac-attack-surface`)
The `iac-attack-surface` skill inspects Terraform, Docker, Docker Compose, Kubernetes, Ansible, and `cloud-init` configurations for exploitable offensive paths [plugins/ops-infrastructure/skills/iac-attack-surface/SKILL.md:3]().

```mermaid
graph TD
    TargetDir["Target Infrastructure Directory"] -->|Scans| FileDiscovery["File Pattern Matching"]
    FileDiscovery -->|Extracts| TerraformFiles["*.tf & .tfvars"]
    FileDiscovery -->|Extracts| ContainerFiles["Dockerfile & Compose YAML"]
    FileDiscovery -->|Extracts| K8sFiles["Kubernetes Manifests YAML"]
    TerraformFiles --> ReviewEngine["iac-attack-surface Review Engine"]
    ContainerFiles --> ReviewEngine
    K8sFiles --> ReviewEngine
    ReviewEngine -->|Produces| FindingShards["Attacker-Focused Finding Shards"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [plugins/ops-infrastructure/README.md:1](), [plugins/ops-infrastructure/skills/iac-attack-surface/SKILL.md:47]()

### Infrastructure Catalog Mapping
The following diagram maps the logical plugin registration in the repository catalog to the underlying operational skills and agents for infrastructure management.

```mermaid
graph TD
    CatalogTOML["tools/maintenance/catalog.toml"] -->|Registers| OpsInfraPlugin["ops-infrastructure Plugin"]
    OpsInfraPlugin -->|ExposesSkill| SSHOp["ssh-ops Skill"]
    OpsInfraPlugin -->|ExposesSkill| ProxyTunnel["proxychains-tunnel Skill"]
    OpsInfraPlugin -->|ExposesSkill| NftablesRule["nftables-allow-source Skill"]
    OpsInfraPlugin -->|ExposesSkill| IACSurface["iac-attack-surface Skill"]
    OpsInfraPlugin -->|DeploysAgent| SSHOperator["ssh-operator Agent"]
    OpsInfraPlugin -->|DeploysAgent| SecurityResearcher["security-researcher Agent"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [tools/maintenance/catalog.toml:59](), [plugins/ops-infrastructure/README.md:1](), [plugins/ops-infrastructure/.codex-plugin/plugin.json:1]()

---

## 3.4.5 Microsoft Configuration Manager Operations (`ops-sccm`)

The `ops-sccm` plugin focuses on Microsoft Configuration Manager (SCCM/MECM) reconnaissance, site server discovery, client push installation analysis, and takeover validation workflows [README.md:118]().

*Sources: [README.md:118](), [.claude-plugin/marketplace.json:47]()*

---

## 3.4.6 Active Directory Certificate Services (`ops-adcs`)

The `ops-adcs` plugin provides Active Directory Certificate Services assessment and attack-path validation workflows [README.md:131](). 

> [!NOTE]
> As defined in the plugin metadata and catalog, `ops-adcs` is currently planned; no execution capabilities are packaged in the current release cycle [README.md:131](), [tools/maintenance/catalog.toml:79]().

*Sources: [README.md:131](), [tools/maintenance/catalog.toml:79]()*

---

## 3.4.7 Microsoft SQL Server Operations (`ops-mssql`)

The `ops-mssql` plugin provides Microsoft SQL Server reconnaissance, privilege mapping, linked server enumeration, and database assessment workflows [README.md:132]().

> [!NOTE]
> Similar to `ops-adcs`, `ops-mssql` is designated as planned within the repository catalog configuration [README.md:132](), [tools/maintenance/catalog.toml:83]().

*Sources: [README.md:132](), [tools/maintenance/catalog.toml:83]()*

---

# Page: Code Review and Security Analysis Plugins

# Code Review and Security Analysis Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/plugins/marketplace.json](.agents/plugins/marketplace.json)
- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [README.md](README.md)
- [plugins/code-review-and-qa/.codex-plugin/plugin.json](plugins/code-review-and-qa/.codex-plugin/plugin.json)
- [plugins/code-review-and-qa/README.md](plugins/code-review-and-qa/README.md)
- [plugins/code-review-and-qa/ownership.json](plugins/code-review-and-qa/ownership.json)
- [plugins/code-review-and-qa/skills/README.md](plugins/code-review-and-qa/skills/README.md)
- [tools/maintenance/catalog.toml](tools/maintenance/catalog.toml)

</details>



This page provides a high-level overview of the code review, security analysis, and binary auditing capabilities packaged within the SpecterOps skills repository. These capabilities encompass automated multi-phase code scanning pipelines, language-specific guidelines, vulnerability corpus analysis skills, and reverse engineering integrations for AI assistants [.claude-plugin/marketplace.json:138-143](), [tools/maintenance/catalog.toml:8-49]().

---

## 4.1 Go Security Review Pipeline

The `go-review` plugin provides a 7-phase automated pipeline designed to audit Go packages and services [,.claude-plugin/marketplace.json:138-143](). It systematically inspects trust boundaries, injection flaws, filesystem operations, cryptography usage, concurrency patterns, and unsafe/cgo edges.

Title: Go Security Review Pipeline Architecture
```mermaid
graph TD
    "UserRequest" -->|"prepare_review.py"| "go_inventory.go"
    "go_inventory.go" -->|"ReviewClusters"| "build_run_plan.py"
    "build_run_plan.py" -->|"FindingShards"| "WorkerAgents"
    "WorkerAgents" -->|"SARIFOutput"| "finalize_run.py"
    "finalize_run.py" -->|"JudgeAgents"| "FinalReport"

    subgraph "Code Entity Space"
    "go_inventory.go"
    "prepare_review.py"
    "build_run_plan.py"
    "finalize_run.py"
    end
```
Sources: [.claude-plugin/marketplace.json:138-143](), [tools/maintenance/catalog.toml:99-101]()

For full technical specifications regarding AST inventory generation, capability flags, review clusters, finding shards, SARIF output formatting, and judge/worker orchestration, see [Go Security Review Pipeline](#4.1).

---

## 4.2 Standalone Security Review Skills — CWE, OpenSSF, OWASP

Standalone review skills provide structured vulnerability knowledge bases, weakness indexes, and adversarial review frameworks that can be invoked independently or integrated into broader assessment workflows. These include Common Weakness Enumeration (CWE) corpuses, OpenSSF Python review guidelines focusing on trust boundary surfaces, and OWASP-based security code review patterns and attack trees.

For details on schema guides, lookup scripts, vulnerability patterns, and adversarial review instructions, see [Standalone Security Review Skills — CWE, OpenSSF, OWASP](#4.2).

Sources: [README.md:117-117](), [.claude-plugin/marketplace.json:40-45]()

---

## 4.3 Code Review and QA Plugin, and Reverse Engineering

The `code-review-and-qa` plugin provides focused workflows for evaluating code diffs against standards like the C++ Core Guidelines, conducting web application quality assurance, and validating implementation quality prior to merging [plugins/code-review-and-qa/.codex-plugin/plugin.json:1-36](). Concurrently, the `reverse-engineering` plugin and related observability tools integrate Model Context Protocol (MCP) servers for Binary Ninja and Ghidra analysis [.claude-plugin/marketplace.json:82-87](), [tools/maintenance/catalog.toml:46-48]().

Title: Code Review and QA Plugin Entity Mapping
```mermaid
graph TD
    "NaturalLanguagePrompt" -->|"code-review-and-qa"| "code-reviewer"
    "code-reviewer" -->|"code-review"| "code_review_skill"
    "code-reviewer" -->|"cpp-core-guidelines"| "cpp_guidelines_skill"
    "qa-tester" -->|"webapp-qa"| "webapp_qa_skill"

    subgraph "Code Entity Space"
    "code-reviewer"
    "qa-tester"
    "code-review-and-qa"
    end
```
Sources: [plugins/code-review-and-qa/.codex-plugin/plugin.json:1-36](), [plugins/code-review-and-qa/ownership.json:1-13]()

For details on agent roles (`code-reviewer`, `qa-tester`, `reverse-engineer`), MCP integrations, and telemetry reporting, see [Code Review and QA Plugin, and Reverse Engineering](#4.3).

Sources: [plugins/code-review-and-qa/README.md:1-14](), [plugins/code-review-and-qa/ownership.json:1-13]()

---

# Page: Go Security Review Pipeline

# Go Security Review Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/go-review/.claude-plugin/plugin.json](plugins/go-review/.claude-plugin/plugin.json)
- [plugins/go-review/.codex-plugin/plugin.json](plugins/go-review/.codex-plugin/plugin.json)
- [plugins/go-review/README.md](plugins/go-review/README.md)
- [plugins/go-review/agents/go-review-dedup-judge.md](plugins/go-review/agents/go-review-dedup-judge.md)
- [plugins/go-review/agents/go-review-fp-judge.md](plugins/go-review/agents/go-review-fp-judge.md)
- [plugins/go-review/agents/go-review-worker.md](plugins/go-review/agents/go-review-worker.md)
- [plugins/go-review/ownership.json](plugins/go-review/ownership.json)
- [plugins/go-review/prompts/clusters/concurrency-runtime.md](plugins/go-review/prompts/clusters/concurrency-runtime.md)
- [plugins/go-review/prompts/clusters/crypto-session.md](plugins/go-review/prompts/clusters/crypto-session.md)
- [plugins/go-review/prompts/clusters/filesystem-archive.md](plugins/go-review/prompts/clusters/filesystem-archive.md)
- [plugins/go-review/prompts/clusters/manifest.json](plugins/go-review/prompts/clusters/manifest.json)
- [plugins/go-review/scripts/build_run_plan.py](plugins/go-review/scripts/build_run_plan.py)
- [plugins/go-review/scripts/finalize_run.py](plugins/go-review/scripts/finalize_run.py)
- [plugins/go-review/scripts/generate_sarif.py](plugins/go-review/scripts/generate_sarif.py)
- [plugins/go-review/scripts/prepare_review.py](plugins/go-review/scripts/prepare_review.py)
- [plugins/go-review/scripts/pyproject.toml](plugins/go-review/scripts/pyproject.toml)
- [plugins/go-review/scripts/test_finalize_run.py](plugins/go-review/scripts/test_finalize_run.py)
- [plugins/go-review/scripts/test_prepare_review.py](plugins/go-review/scripts/test_prepare_review.py)
- [plugins/go-review/scripts/validate_artifacts.py](plugins/go-review/scripts/validate_artifacts.py)
- [plugins/go-review/skills/go-review/SKILL.md](plugins/go-review/skills/go-review/SKILL.md)
- [plugins/go-review/skills/go-review/agents/openai.yaml](plugins/go-review/skills/go-review/agents/openai.yaml)

</details>



The `go-review` plugin provides a deterministic, multi-phase automated security review pipeline for Go packages, libraries, frameworks, command-line tools, HTTP/gRPC services, and backend applications `[plugins/go-review/skills/go-review/SKILL.md:1-4]`, `[plugins/go-review/README.md:1-4]`. It relies on an AST-backed inventory analyzer (`go_inventory.go`) written in Go 1.22+ and a suite of Python-driven orchestration scripts (`prepare_review.py`, `build_run_plan.py`, `validate_artifacts.py`, `finalize_run.py`, and `generate_sarif.py`) to enforce rigorous security checks across trust boundaries, injection vectors, cryptographic surfaces, concurrency hazards, and `unsafe`/cgo edges `[plugins/go-review/skills/go-review/SKILL.md:54-170]`, `[plugins/go-review/README.md:8-12]`.

---

## 1. The 7-Phase Automated Review Pipeline

The review workflow executes sequentially through seven distinct phases managed by the orchestrator skill `[plugins/go-review/skills/go-review/SKILL.md:8-10]`:

1. **Resolve Plugin Root**: Locates plugin configuration assets, schemas, and scripts from environment roots (`${CODEX_PLUGIN_ROOT}` or `${CLAUDE_PLUGIN_ROOT}`) `[plugins/go-review/skills/go-review/SKILL.md:47-53]`.
2. **Build Go Inventory**: Executes `prepare_review.py` to invoke `go_inventory.go`, generating `go-inventory.json` inside `.go-review-results/<UTC timestamp>/` `[plugins/go-review/skills/go-review/SKILL.md:61-69]`, `[plugins/go-review/README.md:47]`.
3. **Write Context**: Reads the inventory and summarizes entry points, untrusted input sources, trust boundaries, and risk surfaces into `context.md` `[plugins/go-review/skills/go-review/SKILL.md:85-104]`.
4. **Build Deterministic Run Plan**: Runs `build_run_plan.py` against `manifest.json` and capability flags to output `plan.json` `[plugins/go-review/skills/go-review/SKILL.md:105-128]`.
5. **Run Worker Protocols**: Spawns worker agents across selected review clusters in waves of up to 16, utilizing bundled worker protocol definitions `[plugins/go-review/skills/go-review/SKILL.md:130-153]`.
6. **Validate Worker Artifacts**: Validates worker shards and coverage files using `validate_artifacts.py`, then reconciles findings via `finalize_run.py` `[plugins/go-review/skills/go-review/scripts/finalize_run.py:25-66]`, `[plugins/go-review/skills/go-review/SKILL.md:156-170]`.
7. **Judges and Reporting**: Executes deduplication, false-positive filtering, severity adjustment, and generates Markdown (`REPORT.md`) and SARIF (`REPORT.sarif`) reports `[plugins/go-review/README.md:54-66]`.

### Pipeline Data Flow and Execution Architecture

```mermaid
graph TD
    A["User Skill Invocation\n(/go-review:go-review)"] --> B["Phase 1 & 2: prepare_review.py"]
    B -->|"Executes go_inventory.go"| C["go-inventory.json"]
    C --> D["Phase 3: Write context.md"]
    D --> E["Phase 4: build_run_plan.py"]
    E -->|"Reads manifest.json"| F["plan.json"]
    F --> G["Phase 5: Worker Agents\n(go-review-worker.md)"]
    G --> H["Phase 6: validate_artifacts.py\n& finalize_run.py"]
    H -->|"Reconciles shards"| I["findings-index.txt"]
    I --> J["Phase 7: Deduplication & Judges\n(go-review-dedup-judge.md,\ngo-review-fp-judge.md)"]
    J --> K["REPORT.md & REPORT.sarif"]

    classDef script fill:#f9f,stroke:#333,stroke-width:2px;
    class B,E,H script;
```

Sources: `[plugins/go-review/skills/go-review/SKILL.md:45-172]`, `[plugins/go-review/README.md:57-67]`, `[plugins/go-review/scripts/prepare_review.py:23-69]`, `[plugins/go-review/scripts/build_run_plan.py:102-160]`, `[plugins/go-review/scripts/finalize_run.py:25-66]`.

---

## 2. AST Inventory and Capability Detection (`go_inventory.go`)

The inventory analyzer inspects source files using Go's standard library parser (`go/parser`) and AST packages (`go/ast`) rather than fragile text searches `[plugins/go-review/README.md:13-14, 68-71]`. 

### Execution and Isolation
`prepare_review.py` invokes the inventory builder with isolated environment variables to prevent host toolchain pollution `[plugins/go-review/scripts/prepare_review.py:30-51]`:
* `GOCACHE`: Set to a temporary directory `[plugins/go-review/scripts/prepare_review.py:30-32]`.
* `GOTOOLCHAIN`: Explicitly locked to `local` `[plugins/go-review/scripts/prepare_review.py:33]`.

The analyzer operates as a conservative syntax analyzer. It does not perform type inference or Static Single Assignment (SSA) analysis `[plugins/go-review/README.md:73]`. It inventories all matching non-test `.go` files across scopes, recording imports, function/method declarations, calls, goroutines, and channel types `[plugins/go-review/README.md:68-71]`.

### Capability Flags
Based on AST traversal, the inventory computes boolean capability flags that dictate which review clusters are scheduled in downstream phases `[plugins/go-review/skills/go-review/SKILL.md:110-125]`:

| Capability Flag | Description | Trigger Conditions in AST |
|-----------------|-------------|---------------------------|
| `has_service` | HTTP/gRPC/RPC service boundaries | Detection of `net/http`, `google.golang.org/grpc`, or routing frameworks `[plugins/go-review/skills/go-review/SKILL.md:117]` |
| `has_outbound_http` | Outbound HTTP calls / SSRF risk | References to `http.Client`, `http.Get`, or transport dialers `[plugins/go-review/skills/go-review/SKILL.md:118]` |
| `has_sql` | Database queries / SQL injection | Database driver imports and query execution calls (`Query`, `Exec`) `[plugins/go-review/skills/go-review/SKILL.md:119]` |
| `has_exec` | Command execution | Imports of `os/exec` `[plugins/go-review/skills/go-review/SKILL.md:120]` |
| `has_fs_archive` | Filesystem and archive operations | Imports of `archive/tar`, `archive/zip`, or unsafe path resolution `[plugins/go-review/skills/go-review/SKILL.md:121]` |
| `has_template` | Template rendering / XSS | Imports of `html/template` or `text/template` `[plugins/go-review/skills/go-review/SKILL.md:122]` |
| `has_crypto_auth` | Cryptographic and session handling | Imports of `crypto/*`, JWT libraries, or cookie managers `[plugins/go-review/skills/go-review/SKILL.md:123]` |
| `has_concurrency` | Shared-state and synchronization hazards | Goroutine instantiations (`go stmt`) and channel primitives `[plugins/go-review/skills/go-review/SKILL.md:124]` |
| `has_unsafe_cgo` | Unsafe pointers and cgo usage | Imports of `unsafe` or `C` pseudo-package headers `[plugins/go-review/skills/go-review/SKILL.md:125]` |

Sources: `[plugins/go-review/skills/go-review/SKILL.md:54-83]`, `[plugins/go-review/README.md:68-82]`, `[plugins/go-review/scripts/prepare_review.py:23-69]`, `[plugins/go-review/scripts/build_run_plan.py:19-29]`.

---

## 3. Run Planning and Review Clusters (`build_run_plan.py`)

The run planner (`build_run_plan.py`) reads `manifest.json` and evaluates capability flags against user-supplied threat models (`REMOTE`, `LOCAL_UNPRIVILEGED`, `BOTH`) and severity filters (`all`, `medium`, `high`) `[plugins/go-review/scripts/build_run_plan.py:17-31, 102-114]`.

### Gate Evaluation Logic
Clusters within `manifest.json` are bound to capability gates via `gate` or `gate_any` declarations `[plugins/go-review/scripts/build_run_plan.py:67-82]`:
* `gate == "always"`: Always selected regardless of inventory flags `[plugins/go-review/scripts/build_run_plan.py:81]`.
* `gate == "<capability_flag>"`: Selected if the specific flag evaluates to `true` `[plugins/go-review/scripts/build_run_plan.py:81]`.
* `gate_any`: A list of capability flags; selected if *any* flag in the list is `true` `[plugins/go-review/scripts/build_run_plan.py:72-78]`.

Individual bug class passes within a cluster can also specify `requires` dependencies or `skip_threat_models` filters `[plugins/go-review/scripts/build_run_plan.py:84-90]`. The resulting plan is serialized to `plan.json` containing active worker assignments and target bug classes `[plugins/go-review/skills/go-review/SKILL.md:128]`.

Sources: `[plugins/go-review/scripts/build_run_plan.py:1-160]`.

---

## 4. Execution, Artifact Validation, and Sharding (`validate_artifacts.py`, `finalize_run.py`)

During Phase 5, worker agents execute review passes and record findings into isolated shard files under `findings-index.d/worker-N.txt` and individual Markdown reports under `findings/` `[plugins/go-review/skills/go-review/SKILL.md:130-150]`, `[plugins/go-review/scripts/finalize_run.py:31-33]`.

### Artifact Validation (`validate_artifacts.py`)
Before finalization, `validate_artifacts.py` inspects each worker's output `[plugins/go-review/scripts/validate_artifacts.py:6-14]`:
* Verifies that finding files referenced in worker shards exist within the `findings/` directory and do not traverse out-of-bounds `[plugins/go-review/scripts/validate_artifacts.py:137-143]`.
* Ensures frontmatter `id` fields match the finding filename stem (e.g., `TEST-001.md` must declare `id: TEST-001`) `[plugins/go-review/scripts/validate_artifacts.py:145-155]`.
* Validates coverage markdown tables against declared pass prefixes and bug classes `[plugins/go-review/scripts/validate_artifacts.py:161-175]`.

### Run Finalization (`finalize_run.py`)
`finalize_run.py` aggregates all valid shards into the master `findings-index.txt` and generates `run-summary.md` `[plugins/go-review/scripts/finalize_run.py:25-66]`:

```mermaid
graph TD
    A["findings-index.d/worker-N.txt"] --> B["finalize_run.py reconcile()"]
    B --> C["Resolve & Validate Path\n(must end in .md, reside in findings/)"]
    C -->|Valid| D["Add to indexed findings set"]
    C -->|Invalid / Out-of-bounds| E["Log warning in run-summary.md"]
    D --> F["Write master findings-index.txt"]
    F --> G{"Findings Count > 0?"}
    G -->|Yes| H["Proceed to Judges & SARIF Generation"]
    G -->|No| I["initialize_empty_reports()\n(Emit empty stub reports)"]

    classDef pythonScript fill:#f9f,stroke:#333,stroke-width:2px;
    class B,C script;
```

Sources: `[plugins/go-review/scripts/finalize_run.py:1-96]`, `[plugins/go-review/scripts/validate_artifacts.py:1-180]`.

---

## 5. Subagents and Judges (`go-review-worker.md`, `go-review-dedup-judge.md`, `go-review-fp-judge.md`)

The pipeline delegates review tasks to specialized portable protocol definitions located in the agent directories `[plugins/go-review/skills/go-review/SKILL.md:132-136]`:

* **`go-review-worker.md`**: Assigned specific review clusters and pass prefixes. Workers inspect source files, trace data flows for capabilities like SQL injection, SSRF, or race conditions, and emit individual finding documents `[plugins/go-review/skills/go-review/SKILL.md:130-146]`.
* **`go-review-dedup-judge.md`**: Consolidates findings across multiple workers to eliminate duplicate vulnerability reports pointing to identical code paths and root causes `[plugins/go-review/skills/go-review/SKILL.md:10]`.
* **`go-review-fp-judge.md`**: Evaluates findings for false positives, verifies reachability assumptions, and adjusts severity rankings based on the selected threat model `[plugins/go-review/skills/go-review/SKILL.md:10]`.

Sources: `[plugins/go-review/skills/go-review/SKILL.md:8-10, 130-136]`.

---

## 6. SARIF Output and Reporting (`generate_sarif.py`)

Once judges complete their evaluations, findings are compiled into human-readable and machine-consumable formats `[plugins/go-review/README.md:45-56]`:
* `REPORT.md`: Consolidated markdown report containing executive summaries, vulnerability breakdowns, and code snippets `[plugins/go-review/README.md:54]`.
* `REPORT.sarif`: Static Analysis Results Interchange Format (SARIF) output generated by `generate_sarif.py`, enabling native integration with CI/CD platforms, GitHub Security code scanning, and IDE dashboards `[plugins/go-review/README.md:55]`, `[plugins/go-review/scripts/finalize_run.py:79-84]`.

Sources: `[plugins/go-review/README.md:45-56]`, `[plugins/go-review/scripts/finalize_run.py:79-84]`.

---

# Page: Standalone Security Review Skills — CWE, OpenSSF, OWASP

# Standalone Security Review Skills — CWE, OpenSSF, OWASP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/cwe-code-review/SKILL.md](skills/cwe-code-review/SKILL.md)
- [skills/cwe-code-review/references/cwe-catalog-summary.md](skills/cwe-code-review/references/cwe-catalog-summary.md)
- [skills/cwe-code-review/scripts/cwe_lookup.py](skills/cwe-code-review/scripts/cwe_lookup.py)
- [skills/openssf-python-review/SKILL.md](skills/openssf-python-review/SKILL.md)
- [skills/owasp-security-code-review/SKILL.md](skills/owasp-security-code-review/SKILL.md)

</details>



## Purpose and Scope
This section covers the standalone security review skills located under the `skills/` directory of the repository: `cwe-code-review`, `openssf-python-review`, and `owasp-security-code-review` [skills/cwe-code-review/SKILL.md:1-4](), [skills/openssf-python-review/SKILL.md:1-4](), [skills/owasp-security-code-review/SKILL.md:1-4](). These modules provide specialized, offline-capable analysis frameworks that guide AI assistants (Codex and Claude Code) through rigorous source code audits, precise weakness classification, Python-specific adversarial tracing, and evidence-driven vulnerability verification.

---

## 1. CWE Code Review (`cwe-code-review`)

The `cwe-code-review` skill equips the assistant with a locally derived MITRE CWE corpus, relationship graphs, mapping notes, detection methods, mitigations, and schema semantics [skills/cwe-code-review/SKILL.md:1-4](). Rather than generating arbitrary or superficial security observations, this skill enforces root-cause weakness mapping where findings must be defensibly mapped to specific base or variant CWE identifiers [skills/cwe-code-review/SKILL.md:8-16]().

### Corpus Architecture and Lookup Tools
The local reference corpus is generated from MITRE CWE data (e.g., CWE 4.20) and packaged directly into the skill tree:
- `references/cwe-records.jsonl`: Machine-readable record per weakness containing mapping notes, relationships, detection methods, mitigations, and examples [skills/cwe-code-review/references/cwe-catalog-summary.md:53-53]().
- `references/cwe-weakness-index.md`: A compact, line-oriented index of every weakness for fast grep-based scanning [skills/cwe-code-review/references/cwe-catalog-summary.md:50-50]().
- `references/cwe-schema-guide.md`: XSD-derived field semantics and enumeration vocabulary [skills/cwe-code-review/references/cwe-catalog-summary.md:52-52]().
- `scripts/cwe_lookup.py`: A query engine that searches and renders the CWE review corpus without loading the entire dataset directly into memory context [skills/cwe-code-review/SKILL.md:26-40](), [skills/cwe-code-review/scripts/cwe_lookup.py:1-40]().

The lookup script supports searching by text query, specific CWE ID, views, functional areas, or impact characteristics [skills/cwe-code-review/SKILL.md:34-40](), [skills/cwe-code-review/scripts/cwe_lookup.py:82-107]().

```mermaid
graph TD
    A["UserQuery"] --> B["scripts/cwe_lookup.py"]
    B --> C["load_records(references/cwe-records.jsonl)"]
    C --> D["score_query() / matches_filters()"]
    D --> E["render_record()"]
    E --> F["MarkdownOutput"]

    classDef default stroke:#000,fill:#fff;
```
*Sources: [skills/cwe-code-review/SKILL.md:26-40](), [skills/cwe-code-review/scripts/cwe_lookup.py:31-107]() *

### Mapping Rules and Guidance
When reviewing code, the skill enforces strict structural constraints:
- **Avoid Categories and Views**: Views and categories organize the corpus for navigation but must never be used as root-cause finding mappings [skills/cwe-code-review/SKILL.md:63-64](), [skills/cwe-code-review/references/cwe-catalog-summary.md:16-16]().
- **Prefer Base or Variant Abstractions**: Use precise leaf nodes rather than broad pillars or classes when supporting evidence exists [skills/cwe-code-review/SKILL.md:63-64](), [skills/cwe-code-review/references/cwe-catalog-summary.md:16-16]().
- **Evaluate Mapping Notes**: `Allowed` and `Allowed-with-Review` entries are valid finding targets, whereas `Discouraged` and `Prohibited` entries require explicit justification [skills/cwe-code-review/SKILL.md:15-15](), [skills/cwe-code-review/references/cwe-catalog-summary.md:15-15]().

Sources: [skills/cwe-code-review/SKILL.md:1-85](), [skills/cwe-code-review/references/cwe-catalog-summary.md:1-54](), [skills/cwe-code-review/scripts/cwe_lookup.py:1-182]()

---

## 2. OpenSSF Python Review (`openssf-python-review`)

The `openssf-python-review` skill provides adversarial Python security code review capabilities grounded in the OpenSSF Secure Coding Guide for Python [skills/openssf-python-review/SKILL.md:1-4](). It targets vulnerabilities specific to the Python ecosystem, including insecure deserialization, unsafe archive extraction, dynamic import paths, and concurrency issues [skills/openssf-python-review/SKILL.md:1-4]().

### Trust Boundary and Project Triage Surfaces
The skill guides reviews across several specialized reference dimensions:
- `references/openssf-python-rule-index.md`: Maps OpenSSF rules to associated CWE candidates and review checkpoints [skills/openssf-python-review/SKILL.md:23-23]().
- `references/large-python-project-triage.md`: Outlines repository-scale baseline generation and coverage ledgers [skills/openssf-python-review/SKILL.md:24-24]().
- `references/python-trust-boundary-surfaces.md`: Traces untrusted data inputs to sinks such as subprocess execution, database queries, and filesystem parsers [skills/openssf-python-review/SKILL.md:25-25]().
- `references/recovered-python-source-review.md`: Addresses challenges when analyzing code extracted from compiled bytecode (`.pyc`), wheels, frozen binaries, or containers [skills/openssf-python-review/SKILL.md:27-27]().

### Review Workflow for Python Codebases
1. **Inventory Construction**: Maps packages, entry points, configuration loaders, native C-extensions, and thread boundaries [skills/openssf-python-review/SKILL.md:31-34]().
2. **Trust Boundary Modeling**: Identifies vectors such as environment variables, serialized objects (`pickle`, `marshal`), YAML loaders, and archive extractors [skills/openssf-python-review/SKILL.md:36-39]().
3. **Integrity and Availability Analysis**: Inspects numeric conversions, thread pool races, exception handling, and cleanup blocks (`finally`) [skills/openssf-python-review/SKILL.md:46-49]().

Sources: [skills/openssf-python-review/SKILL.md:1-66]()

---

## 3. OWASP Security Code Review (`owasp-security-code-review`)

The `owasp-security-code-review` skill acts as the baseline cross-cutting review framework for applications, services, and libraries when no narrower language-specific skill applies [skills/owasp-security-code-review/SKILL.md:1-4](). 

### Architecture and Reference Materials
The skill organizes application security concepts into actionable reference sets:
- `references/attack-trees.md`: Guides multi-step attack path mapping and critical business workflow analysis [skills/owasp-security-code-review/SKILL.md:24-24]().
- `references/common-vulnerability-patterns.md`: Details common patterns across injection, authentication, authorization, and cryptographic storage [skills/owasp-security-code-review/SKILL.md:23-23]().
- **Topic-Specific References**: Provides dedicated guides on input validation, SQL injection, XSS, file uploads, OS command injection, deserialization, XML external entities (XXE), and session management [skills/owasp-security-code-review/SKILL.md:26-28]().

### Source-to-Sink Tracing Methodology
The core operational methodology requires tracing untrusted user input from entry points through normalization and validation routines to sensitive sinks (e.g., SQL execution, template rendering, deserialization, or process spawning) [skills/owasp-security-code-review/SKILL.md:10-17]().

Sources: [skills/owasp-security-code-review/SKILL.md:1-74]()

---

## 4. Standalone PoC Artifact Generation

Across all three review skills (`cwe-code-review`, `openssf-python-review`, and `owasp-security-code-review`), a mandatory output requirement is the creation of independent, reproducible proof-of-concept scripts named `poc_<finding_slug>.py` [skills/cwe-code-review/SKILL.md:18-18](), [skills/openssf-python-review/SKILL.md:19-19](), [skills/owasp-security-code-review/SKILL.md:18-18]().

```mermaid
graph TD
    A["ConfirmedFinding"] --> B["poc_<finding_slug>.py"]
    B --> C["PrerequisitesCheck"]
    C --> D["AuthenticationOrMaterialAcquisition"]
    D --> E["SafeTriggerVerification"]
    E --> F["ImpactConfirmation"]

    classDef default stroke:#000,fill:#fff;
```
*Sources: [skills/cwe-code-review/SKILL.md:73-84](), [skills/openssf-python-review/SKILL.md:57-63]() *

### PoC Design Standards
- **Standalone Execution**: Each script must be independently runnable using Python's standard library where possible [skills/cwe-code-review/SKILL.md:85-85]().
- **Numbered Steps**: Scripts must print or implement numbered steps for prerequisites, material acquisition, triggering, and verification [skills/cwe-code-review/SKILL.md:76-76]().
- **Safe Defaults**: Scripts must default to dry-run or harmless validation markers, requiring explicit flags for state-changing actions [skills/cwe-code-review/SKILL.md:78-78]().

Sources: [skills/cwe-code-review/SKILL.md:73-85](), [skills/openssf-python-review/SKILL.md:57-64]()

---

# Page: Code Review and QA Plugin, and Reverse Engineering

# Code Review and QA Plugin, and Reverse Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/code-review-and-qa/.codex-plugin/plugin.json](plugins/code-review-and-qa/.codex-plugin/plugin.json)
- [plugins/code-review-and-qa/README.md](plugins/code-review-and-qa/README.md)
- [plugins/code-review-and-qa/ownership.json](plugins/code-review-and-qa/ownership.json)
- [plugins/code-review-and-qa/skills/README.md](plugins/code-review-and-qa/skills/README.md)
- [plugins/code-review-and-qa/skills/cpp-core-guidelines/SKILL.md](plugins/code-review-and-qa/skills/cpp-core-guidelines/SKILL.md)
- [plugins/code-review-and-qa/skills/cpp-core-guidelines/agents/openai.yaml](plugins/code-review-and-qa/skills/cpp-core-guidelines/agents/openai.yaml)
- [plugins/code-review-and-qa/skills/cpp-core-guidelines/assets/icon.png](plugins/code-review-and-qa/skills/cpp-core-guidelines/assets/icon.png)
- [plugins/code-review-and-qa/skills/cpp-core-guidelines/assets/icon.svg](plugins/code-review-and-qa/skills/cpp-core-guidelines/assets/icon.svg)
- [plugins/code-review-and-qa/skills/cpp-core-guidelines/references/core-guidelines-condensed.md](plugins/code-review-and-qa/skills/cpp-core-guidelines/references/core-guidelines-condensed.md)
- [plugins/reverse-engineering/README.md](plugins/reverse-engineering/README.md)
- [plugins/reverse-engineering/skills/binary-ninja-mcp-analysis/SKILL.md](plugins/reverse-engineering/skills/binary-ninja-mcp-analysis/SKILL.md)

</details>



## Purpose and Scope

This page covers the implementation details, plugin structure, and operational workflows for the `code-review-and-qa` plugin, the `reverse-engineering` plugin, and their associated skills within the SpecterOps skills repository. These plugins provide structured capabilities for automated code review, C++ modernization against the ISO C++ Core Guidelines (`cpp-core-guidelines`), web application QA (`webapp-qa`), and Model Context Protocol (MCP) assisted binary reverse engineering using Binary Ninja and Ghidra.

Sources:
- `plugins/code-review-and-qa/.codex-plugin/plugin.json:1-36`
- `plugins/reverse-engineering/README.md:1-19`

---

## 1. Code Review and QA Plugin Architecture

The `code-review-and-qa` plugin is packaged as a standard Specter Codex productivity plugin under `plugins/code-review-and-qa/`. Its manifest file `plugins/code-review-and-qa/.codex-plugin/plugin.json` defines its identity, interface characteristics, and default prompts.

```json
{
  "name": "code-review-and-qa",
  "version": "0.1.0",
  "description": "Code review and web application QA workflows for Specter Codex.",
  "keywords": ["codex", "specter", "code", "review", "qa"],
  "skills": "./skills/",
  "interface": {
    "displayName": "Code Review and QA",
    "category": "Productivity",
    "brandColor": "#00B36B",
    "capabilities": ["Read", "Write"]
  }
}
```

The plugin owns three primary skills and registers the `code-reviewer` agent as defined in `plugins/code-review-and-qa/ownership.json`:
- `code-review`
- `cpp-core-guidelines`
- `webapp-qa`

```mermaid
graph TD
    A["CodexPluginManifest" /plugins/code-review-and-qa/.codex-plugin/plugin.json] --> B["OwnershipModel" /plugins/code-review-and-qa/ownership.json]
    B --> C["Subagent" code-reviewer]
    B --> D["Skill" code-review]
    B --> E["Skill" cpp-core-guidelines]
    B --> F["Skill" webapp-qa]
    
    subgraph "NaturalLanguageSpace"
    N1["'Review this diff for bugs'"] --> C
    N2["'Check C++ code against guidelines'"] --> E
    end

    subgraph "CodeEntitySpace"
    E --> R1["/plugins/code-review-and-qa/skills/cpp-core-guidelines/SKILL.md"]
    E --> R2["/plugins/code-review-and-qa/skills/cpp-core-guidelines/references/core-guidelines-condensed.md"]
    end
```

Sources:
- `plugins/code-review-and-qa/.codex-plugin/plugin.json:1-36`
- `plugins/code-review-and-qa/ownership.json:1-14`

---

## 2. C++ Core Guidelines Skill and Review Mechanics

The `cpp-core-guidelines` skill (`plugins/code-review-and-qa/skills/cpp-core-guidelines/SKILL.md`) applies a condensed subset of the ISO C++ Core Guidelines to C++ design, implementation, refactoring, and code review across `.cpp`, `.cc`, `.cxx`, `.h`, `.hpp`, and CMake-backed projects.

### Operational Workflow and High-Signal Checklist

When invoked via its OpenAI agent configuration (`plugins/code-review-and-qa/skills/cpp-core-guidelines/agents/openai.yaml`), the skill instructs the reviewer to follow a strict review hierarchy detailed in `plugins/code-review-and-qa/skills/cpp-core-guidelines/references/core-guidelines-condensed.md`:

1. **Ownership**: Prohibit raw owning `T*` pointers. Ownership flows through values, `std::unique_ptr`, `std::shared_ptr`, RAII handles, or explicitly marked legacy `gsl::owner`.
2. **Lifetime**: Ensure references, pointers, iterators, lambdas, coroutines, and asynchronous operations never outlive their referenced objects.
3. **Bounds**: Convert raw arrays and pointer-count pairs to `std::span` or `gsl::span`; prefer `std::array` or `std::vector` over C-style arrays.
4. **Nullability**: Use references for required objects and `gsl::not_null` where a pointer shape cannot be avoided.
5. **Exceptions**: Constructors throw when invariants cannot be established; destructors, deallocation functions, `swap`, and exception moves/copies are marked `noexcept`.
6. **Concurrency**: Enforce zero data races using RAII locking mechanisms; prohibit unknown callbacks while holding locks and avoid `volatile` for synchronization.

Sources:
- `plugins/code-review-and-qa/skills/cpp-core-guidelines/SKILL.md:1-26`
- `plugins/code-review-and-qa/skills/cpp-core-guidelines/agents/openai.yaml:1-9`
- `plugins/code-review-and-qa/skills/cpp-core-guidelines/references/core-guidelines-condensed.md:1-127`

---

## 3. Reverse Engineering Plugin and MCP Integration

The `reverse-engineering` plugin (`plugins/reverse-engineering/README.md`) provides workflows and Model Context Protocol (MCP) server integration guidelines for binary analysis using Binary Ninja (`binary-ninja-mcp-analysis`) and Ghidra (`ghidra-mcp-analysis`).

### Binary Ninja MCP Setup and Architecture

Codex interacts with Binary Ninja through the `fosdickio/binary_ninja_mcp` server. Configuration requires registering the MCP server in `~/.codex/config.toml` or project-local configuration:

```toml
[mcp_servers.binary_ninja_mcp]
command = "npx"
args = ["-y", "binary-ninja-mcp", "--host", "localhost", "--port", "9009"]
```

Alternatively, a legacy Python bridge can be configured directly against the plugin virtual environment interpreter.

```mermaid
graph TD
    A["CodexClient"] -->|"MCP JSON-RPC over stdio / npx"| B["BinaryNinjaMCPBridge" binary-ninja-mcp]
    B -->|"Local HTTP / TCP port 9009"| C["BinaryNinjaPlugin" fosdickio/binary_ninja_mcp]
    C -->|"BinaryView API"| D["LoadedBinary" BNDB / PE / ELF]

    subgraph "CodeEntitySpace"
    D --> E["load_binary"]
    D --> F["decompile_function" HLIL]
    D --> G["get_mlil"]
    D --> H["get_llil"]
    D --> I["get_xrefs_to"]
    end
```

Sources:
- `plugins/reverse-engineering/README.md:1-101`
- `plugins/reverse-engineering/skills/binary-ninja-mcp-analysis/SKILL.md:1-104`

---

## 4. Binary Ninja Intermediate Language (BNIL) and Tool Reference

The `binary-ninja-mcp-analysis` skill (`plugins/reverse-engineering/skills/binary-ninja-mcp-analysis/SKILL.md`) categorizes binary analysis operations across multiple Intermediate Language (IL) abstraction levels and MCP tool calls.

### BinjaMCP Tool Categories

| Category | Tool Names | Purpose |
|---|---|---|
| **Lifecycle** | `load_binary`, `list_loaded_binaries`, `close_binary` | Load and manage target binaries |
| **Functions** | `list_functions`, `search_functions`, `get_function_info`, `get_function_type` | Discover and inspect functions |
| **IL / Decompilation**| `decompile_function`, `get_hlil`, `get_mlil`, `get_llil`, `get_disassembly` | View code at different abstraction levels |
| **Cross-references** | `get_xrefs_to`, `get_xrefs_from`, `get_function_callers`, `get_function_callees` | Trace references and call graphs |
| **Annotation** | `rename_function`, `rename_variable`, `set_comment`, `set_function_comment` | Annotate binary symbols and types |

### Choosing an IL Level

- **HLIL (`decompile_function` / `get_hlil`)**: Tree-based high-level pseudo-C output with recovered control flow (`if`, `while`, `for`, `switch`). Used for initial vulnerability discovery and logic review.
- **MLIL (`get_mlil`)**: Medium-Level IL with register-to-variable translation, type associations, and constant propagation. Preferred for precise data-flow analysis.
- **LLIL (`get_llil`)**: Low-Level IL operating closely on registers, explicit flags, and stack manipulation.
- **Disassembly (`get_disassembly`)**: Raw native machine instructions.

Sources:
- `plugins/reverse-engineering/skills/binary-ninja-mcp-analysis/SKILL.md:31-104`

---

## 5. Ghidra MCP Configuration

For Ghidra-backed analysis, the plugin establishes integration with `LaurieWired/GhidraMCP`. The bridge script is configured in Codex as follows:

```toml
[mcp_servers.ghidra]
command = "python3"
args = [
  "/ABSOLUTE_PATH_TO/GhidraMCP/bridge_mcp_ghidra.py",
  "--ghidra-server",
  "http://127.0.0.1:8080/"
]
```

This connects Codex to the running `GhidraMCPPlugin` inside the Ghidra workstation instance, exposing parallel decompilation and annotation capabilities for analysis agents (`reverse-engineer`, `winternals`, `exploit-dev`).

Sources:
- `plugins/reverse-engineering/README.md:86-101`

---

# Page: Reporting, Workflows, and Productivity Plugins

# Reporting, Workflows, and Productivity Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/plugins/marketplace.json](.agents/plugins/marketplace.json)
- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [README.md](README.md)
- [plugins/ludus/.codex-plugin/plugin.json](plugins/ludus/.codex-plugin/plugin.json)
- [tools/maintenance/catalog.toml](tools/maintenance/catalog.toml)

</details>



## Purpose and Scope

This section provides a high-level overview of the non-security-operations plugins within the SpecterOps skills repository. While offensive security plugins focus on direct tradecraft and analysis, productivity and workflow plugins streamline administrative overhead, report generation, exercise tracking, development scaffolding, research synthesis, and cyber range provisioning. 

These capabilities are organized into modular plugins that integrate with AI assistants such as Codex and Claude Code via standardized manifests (`.codex-plugin/plugin.json` and `.claude-plugin/plugin.json`) [README.md:5-7, README.md:70] and are cataloged in `tools/maintenance/catalog.toml:41-68`.

Sources: `README.md:1-125`, `tools/maintenance/catalog.toml:41-68`

---

## 5.1 Report Drafting and Timeline Plugins

The reporting and tracking ecosystem encompasses the `report-drafting` and `report-timeline` plugins [README.md:122, README.md:124]. The `report-drafting` plugin provides skills for drafting finding reports, maintaining operation logs (`ghostwriter-oplog`), and interacting with Ghostwriter instances via Model Context Protocol (`ghostwriter-mcp`) [README.md:122]. This enables operators to synchronize assessment artifacts directly with centralized reporting platforms.

The `report-timeline` plugin consolidates multi-source timelines into unified chronological artifacts [README.md:124]. It ingests terminal recordings (`timeline-asciinema`), C2 activity from Cobalt Strike and Mythic (`timeline-cobaltstrike`, `timeline-mythic`), and platform logs (`timeline-ghostwriter`), processing them through normalization and consolidation workflows (`timeline-consolidator`, `timeline-workflow`).

For deep technical details, configuration schemas, and step-by-step operator workflows, see [Report Drafting and Timeline Plugins](#5.1).

### Timeline Consolidation Architecture

```mermaid
graph TD
    sub511[""timeline-asciinema""] --> sub512[""timeline-consolidator""]
    sub512[""timeline-cobaltstrike""] --> sub512
    sub513[""timeline-mythic""] --> sub512
    sub514[""timeline-ghostwriter""] --> sub512
    sub512 --> sub515[""timeline-workflow""]
```
*Figure 5.1: Mapping of multi-source timeline plugins to the consolidation pipeline.*

Sources: `README.md:122-124`, `tools/maintenance/catalog.toml:41-53`

---

## 5.2 Development Workflows, Research, and Ludus

Productivity and development infrastructure are supported by `workflows-development`, `workflows-research`, `codex-observability`, and the `ludus` plugin [README.md:113, README.md:115, README.md:125, README.md:128]. 

- **workflows-development**: Focuses on repository hygiene, git operations (`git-cleanup`, `git-preflight`, `git-merge`), automated `README` generation, and project scaffolding for Python and security tools (`scaffold-python`, `scaffold-security`) [README.md:113].
- **workflows-research**: Provides structured methodologies for source-backed research, information synthesis, and reference verification [README.md:115].
- **codex-observability**: Delivers activity reporting and telemetry workflows to monitor assistant execution and token usage [README.md:125].
- **ludus**: Manages Proxmox-backed cyber range infrastructure configurations, providing full API, CLI, and deployment references [README.md:128, plugins/ludus/.codex-plugin/plugin.json:14-17].

For detailed technical breakdowns, script implementations, and range deployment guides, see [Development Workflows, Research, and Ludus](#5.2).

### Productivity and Range Provisioning Entity Mapping

```mermaid
graph TD
    sub521[""workflows-development""] --> sub522[""scaffold-python""]
    sub521 --> sub523[""git-preflight""]
    sub524[""workflows-research""] --> sub525[""source-research""]
    sub526[""ludus""] --> sub527[""cyber-range-api""]
    sub528[""codex-observability""] --> sub529[""telemetry-reporting""]
```
*Figure 5.2: Relationship between productivity workflows and underlying execution entities.*

Sources: `README.md:113-128`, `plugins/ludus/.codex-plugin/plugin.json:1-37`

---

# Page: Report Drafting and Timeline Plugins

# Report Drafting and Timeline Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/plugins/marketplace.json](.agents/plugins/marketplace.json)
- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [README.md](README.md)
- [tools/maintenance/catalog.toml](tools/maintenance/catalog.toml)

</details>



## Purpose and Scope

This section details the implementation, architecture, and workflow design for the `report-drafting` and `report-timeline` plugins within the SpecterOps skills repository. These plugins provide non-security-operations capabilities focused on assessment deliverables, structured finding creation, operation logging (`oplog`), Model Context Protocol (MCP) interactions with Ghostwriter, and multi-source timeline consolidation.

Sources: `README.md:122-124`, `.claude-plugin/marketplace.json:75-94`

---

## 5.1.1 Report Drafting Plugin (`report-drafting`)

The `report-drafting` plugin packages skills designed to streamline the creation of security assessment deliverables, interface with finding databases, and maintain operation logs via the Ghostwriter platform [README.md:122-122] [.claude-plugin/marketplace.json:75-80]. It relies on a manual MCP setup configuration to connect AI assistants to live Ghostwriter instances [README.md:45-56, 122-122].

### Core Skills
- **`finding-report`**: Structures vulnerability findings according to standard offensive security reporting taxonomies, incorporating affected components, proof-of-concept evidence, impact assessments, and remediation guidance.
- **`ghostwriter-mcp`**: Integrates Model Context Protocol capabilities to query, create, and update project data, objectives, and reports within a Ghostwriter server backend [README.md:45-56].
- **`ghostwriter-oplog`**: Manages operation log entries, synchronizing operator actions, timestamps, source IPs, and callsigns directly into Ghostwriter's operational logging database [README.md:53-56].

### Architecture and Data Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["DraftFindingRequest"] --> B["finding-report"]
        C["LogActionRequest"] --> D["ghostwriter-oplog"]
    end
    subgraph "CodeEntitySpace"
        B --> E["plugins/report-drafting"]
        D --> E
        E --> F["ghostwriter-mcp"]
        F --> G["GhostwriterAPIClient"]
    end
```

Sources: `README.md:45-56, 122-122`, `.claude-plugin/marketplace.json:75-80`, `tools/maintenance/catalog.toml:41-44`

---

## 5.1.2 Report Timeline Plugin (`report-timeline`)

The `report-timeline` plugin provides structured workflows and skills for ingesting, parsing, and consolidating disparate operational logs into a unified chronological timeline for assessment debriefs and client reporting [README.md:124-124] [.claude-plugin/marketplace.json:89-94].

### Core Skills
- **`timeline-asciinema`**: Parses terminal session recordings (`.cast` files) to extract timestamped interactive commands and outputs for inclusion in the assessment timeline.
- **`timeline-cobaltstrike`**: Ingests Cobalt Strike team server event logs and beacon outputs to map operator actions and implant callbacks.
- **`timeline-mythic`**: Processes Mythic C2 callback histories, operational messages, and operator tasks.
- **`timeline-ghostwriter`**: Formats and pushes consolidated timeline entries back into Ghostwriter's reporting infrastructure.
- **`timeline-consolidator`**: Merges multi-source event streams, resolves time synchronization discrepancies, and structures output arrays.
- **`timeline-workflow`**: Orchestrates the end-to-end execution of timeline generation, review, and publishing phases.

### Timeline Ingestion and Consolidation Pipeline

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        TS["TerminalSessionRecording"] --> AC["timeline-asciinema"]
        CB["CobaltStrikeLogs"] --> CS["timeline-cobaltstrike"]
        MY["MythicPayloadEvents"] --> MT["timeline-mythic"]
    end
    subgraph "CodeEntitySpace"
        AC --> TC["timeline-consolidator"]
        CS --> TC
        MT --> TC
        TC --> TW["timeline-workflow"]
        TW --> TG["timeline-ghostwriter"]
    end
```

Sources: `README.md:124-124`, `.claude-plugin/marketplace.json:89-94`, `tools/maintenance/catalog.toml:51-53`

---

# Page: Development Workflows, Research, and Ludus

# Development Workflows, Research, and Ludus

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/plugins/marketplace.json](.agents/plugins/marketplace.json)
- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [README.md](README.md)
- [plugins/ludus/.codex-plugin/plugin.json](plugins/ludus/.codex-plugin/plugin.json)
- [tools/maintenance/catalog.toml](tools/maintenance/catalog.toml)

</details>



## Purpose and Scope

This page provides full technical documentation for the non-security-operations productivity, repository maintenance, development workflows, and cyber range management plugins within the SpecterOps skills repository. Specifically, this covers the `workflows-development` plugin (git operations, README generation, Python and security scaffolding), the `workflows-research` plugin (source-backed research and synthesis), and the `ludus` plugin (cyber range configuration, deployment, API/CLI management).

Sources: [README.md:113-128](), [.claude-plugin/marketplace.json:12-31](), [.agents/plugins/marketplace.json:8-42](), [tools/maintenance/catalog.toml:4-14]()

---

## 1. Development Workflows Plugin (`workflows-development`)

The `workflows-development` plugin provides automated repository hygiene, standardized scaffolding, and git lifecycle management skills for Specter Codex and Claude Code environments. It ensures that codebases maintain consistent structure, robust security baselines, and clean git history during rapid engineering iterations.

### Core Skills and Execution Flow

The plugin bundles several discrete skills under its plugin directory:
- **`git-cleanup`**: Cleans stale branches, prunes remote tracking references, and sanitizes working tree state.
- **`git-preflight`**: Executes pre-commit validations, linting checks, and diff hygiene verification before pushing or merging.
- **`git-merge`**: Manages clean merge strategies, conflict triage guidance, and branch integration protocols.
- **`readme-generation`**: Automatically scaffolds or updates `README.md` documentation based on codebase structure and catalog manifests.
- **`scaffold-python`**: Generates standardized Python project layouts, packaging configuration (`pyproject.toml`, dependency pins), and test harnesses.
- **`scaffold-security`**: Injects security review templates, policy checks, and structural definitions into target repositories.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["User Request: Scaffold Python Project"] --> B["User Request: Run Git Preflight"]
        C["User Request: Generate README"] --> D["User Request: Scaffold Security Rules"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        E["plugins/workflows-development/skills/scaffold-python"] --> F["pyproject.toml / Toolchain Configs"]
        G["plugins/workflows-development/skills/git-preflight"] --> H["Git Hooks & Validation Checks"]
        I["plugins/workflows-development/skills/readme-generation"] --> J["Markdown Catalog Generators"]
        K["plugins/workflows-development/skills/scaffold-security"] --> L["Security Policy & Compliance Specs"]
    end

    A --> E
    B --> G
    C --> I
    D --> K

    E --> F
    G --> H
    I --> J
    K --> L
```
Sources: [README.md:113](), [.claude-plugin/marketplace.json:12-17](), [.agents/plugins/marketplace.json:8-18](), [tools/maintenance/catalog.toml:4-6]()

---

## 2. Research Workflows Plugin (`workflows-research`)

The `workflows-research` plugin delivers the `source-research` skill, designed to support AI assistants in executing source-backed literature reviews, technical fact-checking, and structured synthesis of external documentation.

### Architecture and Data Flow

The `source-research` skill operates by ingesting reference URLs, local documents, or API endpoints, parsing raw text, and extracting structured citations to prevent hallucination during technical research tasks.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        M["Research Request / Technical Inquiry"] --> N["Synthesis & Fact-Checking Prompt"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        O["plugins/workflows-research/"] --> P["source-research Skill Definition"]
        P --> Q["Citation Parser & Source Validation"]
    end

    M --> O
    N --> P
    O --> Q
```
Sources: [README.md:115](), [.claude-plugin/marketplace.json:26-31](), [.agents/plugins/marketplace.json:32-42](), [tools/maintenance/catalog.toml:12-14]()

---

## 3. Ludus Cyber Range Plugin (`ludus`)

The `ludus` plugin provides comprehensive configuration, management, and deployment references for Ludus cyber ranges. Developed originally by `xpn`, it bridges AI assistants to Ludus APIs, CLI tools, and Proxmox-backed infrastructure templates.

### Plugin Manifest and Configuration

The plugin is registered under version `0.2.0` with explicit metadata defining its security capabilities, brand styling, and integration hooks for both Codex and Claude Code.

```json
{
  "name": "ludus",
  "version": "0.2.0",
  "description": "Ludus cyber range configuration and management skill with full API, CLI, and deployment references",
  "author": {
    "name": "xpn"
  },
  "license": "MIT",
  "keywords": [
    "ludus",
    "range",
    "lab",
    "infrastructure",
    "proxmox",
    "codex",
    "specter",
    "cyber-range"
  ],
  "skills": "./skills/",
  "interface": {
    "displayName": "Ludus",
    "shortDescription": "Ludus cyber range configuration and management skill with full API, CLI, and deployment references",
    "longDescription": "Ludus cyber range configuration and management skill with full API, CLI, and deployment references",
    "developerName": "SpecterOps",
    "category": "Security",
    "capabilities": [
      "Read",
      "Write"
    ],
    "defaultPrompt": [
      "Use the Ludus plugin."
    ],
    "brandColor": "#2C2677",
    "composerIcon": "./assets/icon.png",
    "logo": "./assets/icon.png"
  }
}
```

### Range Deployment and Orchestration Pipeline

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        R["Deploy Windows Domain Controller Lab"] --> S["Configure Range Templates"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        T["plugins/ludus/.codex-plugin/plugin.json"] --> U["plugins/ludus/skills/"]
        U --> V["Ludus CLI / Proxmox API Bridge"]
    end

    R --> T
    S --> U
    T --> V
```
Sources: [README.md:128](), [.claude-plugin/marketplace.json:117-122](), [.agents/plugins/marketplace.json:188-198](), [tools/maintenance/catalog.toml:67-69](), [plugins/ludus/.codex-plugin/plugin.json:1-37]()

---

# Page: Repository Maintenance and Tooling

# Repository Maintenance and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/maintenance/just/bloodhound.just](tools/maintenance/just/bloodhound.just)
- [tools/maintenance/just/core.just](tools/maintenance/just/core.just)
- [tools/maintenance/pyproject.toml](tools/maintenance/pyproject.toml)
- [tools/maintenance/recipes.toml](tools/maintenance/recipes.toml)
- [tools/maintenance/toolchain.toml](tools/maintenance/toolchain.toml)
- [tools/maintenance/uv.lock](tools/maintenance/uv.lock)
- [tools/repo_maintenance/checks/check_policy.py](tools/repo_maintenance/checks/check_policy.py)

</details>



## Purpose and Scope

The repository maintenance and tooling framework provides the automation, validation, and build infrastructure for the SpecterOps skills repository. It ensures repository health, policy compliance, and deterministic execution of local tasks through a structured task runner setup (`just`), pinned Python toolchains (`uv`), and a modular check system (`tools/repo_maintenance/`) [tools/maintenance/recipes.toml:1-116](), [tools/maintenance/just/core.just:1-61](), [tools/repo_maintenance/checks/check_policy.py:1-139]().

As a parent page, this document outlines the core components of the maintenance system. For deep technical details, refer to the following child pages:
- [Task Runner and Recipes](#6.1)
- [Validation Checks and Policy Enforcement](#6.2)
- [Generators, Schemas, and CI/CD](#6.3)

---

## Task Runner and Recipes

Task execution across the codebase is managed by `just` backed by a declarative recipe configuration (`tools/maintenance/recipes.toml`) [tools/maintenance/recipes.toml:1-116]() and modular `.just` script fragments located in `tools/maintenance/just/` [tools/maintenance/just/core.just:1-61](), [tools/maintenance/just/bloodhound.just:1-4](). 

The maintenance framework classifies every task by its network access (`network = true/false`) and mutation profile (`mutation = "none" | "local-cache" | "declared-output" | "maintenance-source"`) [tools/maintenance/recipes.toml:1-116](), ensuring that core quality gates like `just check` remain strictly offline and read-only [tools/maintenance/just/core.just:60-61]().

```mermaid
graph TD
    A["UserCommand"] --> B["just check"]
    B --> C["_require-uv"]
    C --> D["tools.repo_maintenance.bootstrap_uv"]
    B --> E["core.just:fmt-check"]
    B --> F["core.just:validate"]
    B --> G["core.just:test"]
    B --> H["core.just:go-review-test"]
```
Sources: [tools/maintenance/just/core.just:1-61](), [tools/maintenance/recipes.toml:1-116]()

For detailed documentation on recipe declarations, manifest structures, and available commands (`doctor`, `setup`, `fmt`, `test`, `validate`, `check`), see [Task Runner and Recipes](#6.1).

---

## Validation Checks and Policy Enforcement

Repository integrity and policy compliance are enforced by a discovery-based check system residing in `tools/repo_maintenance/` [tools/repo_maintenance/checks/check_policy.py:1-139](). The check engine loads specifications via `CheckSpec`, inspects repository state using `CheckContext`, and produces structured `Diagnostic` records [tools/repo_maintenance/checks/check_policy.py:6-8]().

Policies such as dependency pinning, toolchain alignment between `toolchain.toml` and GitHub Actions workflows, and recipe classifications are validated automatically during local test runs and continuous integration pipelines [tools/repo_maintenance/checks/check_policy.py:30-136]().

```mermaid
graph TD
    A["CheckContext"] --> B["tools.repo_maintenance.checks.check_policy.run"]
    B --> C["tools/maintenance/toolchain.toml"]
    B --> D["tools/maintenance/recipes.toml"]
    B --> E[".github/workflows/quality.yml"]
    B --> F["Diagnostic"]
```
Sources: [tools/repo_maintenance/checks/check_policy.py:1-139](), [tools/maintenance/toolchain.toml:1-21]()

For detailed documentation on check discovery, the `CheckSpec` and `Diagnostic` models, and individual check implementations (such as `check_policy`, `check_catalog`, `check_provenance`, and `check_secrets`), see [Validation Checks and Policy Enforcement](#6.2).

---

## Generators, Schemas, and CI/CD

The maintenance package utilizes centralized schemas (`tools/maintenance/pyproject.toml`) [tools/maintenance/pyproject.toml:1-34]() and strict dependency locks (`tools/maintenance/uv.lock`) [tools/maintenance/uv.lock:1-103]() to govern metadata generation, catalog compilation, and inventory tracking. Toolchain versions, Python requirements, and external action hashes are pinned in `toolchain.toml` [tools/maintenance/toolchain.toml:1-21]() to guarantee reproducibility across local development environments, Dev Containers, and GitHub Actions pipelines (`quality.yml`, `scheduled-maintenance.yml`).

For detailed coverage of catalog and inventory generators, metadata scaffolding, JSON schemas, CI workflow definitions, and the development container setup, see [Generators, Schemas, and CI/CD](#6.3).

Sources: [tools/maintenance/pyproject.toml:1-34](), [tools/maintenance/toolchain.toml:1-21](), [tools/maintenance/uv.lock:1-103]()

---

# Page: Task Runner and Recipes

# Task Runner and Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [justfile](justfile)
- [plugins/go-review/CHANGELOG.md](plugins/go-review/CHANGELOG.md)
- [plugins/go-review/references/provenance.md](plugins/go-review/references/provenance.md)
- [tools/__init__.py](tools/__init__.py)
- [tools/maintenance/.python-version](tools/maintenance/.python-version)
- [tools/maintenance/exceptions.toml](tools/maintenance/exceptions.toml)
- [tools/maintenance/just/activity_report.just](tools/maintenance/just/activity_report.just)
- [tools/maintenance/just/bloodhound.just](tools/maintenance/just/bloodhound.just)
- [tools/maintenance/just/catalog.just](tools/maintenance/just/catalog.just)
- [tools/maintenance/just/ci.just](tools/maintenance/just/ci.just)
- [tools/maintenance/just/core.just](tools/maintenance/just/core.just)
- [tools/maintenance/just/hygiene.just](tools/maintenance/just/hygiene.just)
- [tools/maintenance/recipes.toml](tools/maintenance/recipes.toml)
- [tools/repo_maintenance/generators/catalog.py](tools/repo_maintenance/generators/catalog.py)
- [tools/repo_maintenance/scaffold.py](tools/repo_maintenance/scaffold.py)
- [tools/repo_maintenance/tests/test_bootstrap_uv.py](tools/repo_maintenance/tests/test_bootstrap_uv.py)
- [tools/repo_maintenance/tests/test_doctor.py](tools/repo_maintenance/tests/test_doctor.py)
- [tools/repo_maintenance/tests/test_policy.py](tools/repo_maintenance/tests/test_policy.py)
- [tools/repo_maintenance/tests/test_scaffold.py](tools/repo_maintenance/tests/test_scaffold.py)

</details>



## Purpose and Scope

The task runner system provides a unified command-line interface for local maintenance, policy validation, formatting, dependency synchronization, and artifact generation across the repository. Built on top of the `just` command runner [tools/maintenance/just/core.just:1-61]() and orchestrated through python-based modules under `tools/repo_maintenance/` [tools/repo_maintenance/generators/catalog.py:1-66](), the system enforces strict separation between read-only checks, offline test suites, and operations requiring network access or workspace mutations.

Sources:
- `tools/maintenance/just/core.just:1-61`
- `tools/repo_maintenance/generators/catalog.py:1-66`

---

## Recipes Manifest (`recipes.toml`)

The central manifest for all repository automation commands is defined in `tools/maintenance/recipes.toml`. Every public recipe available via the task runner must be explicitly declared in this manifest with precise security and side-effect classifications (`network` boolean and `mutation` category string).

The schema tracks:
- `version`: Manifest schema version (currently `1`) [tools/maintenance/recipes.toml:1-1]().
- `recipes`: An array of recipe declarations containing:
  - `name`: The unique identifier of the recipe.
  - `network`: A boolean indicating whether the task requires external network connectivity.
  - `mutation`: A string classifying the nature of any file system or cache modifications.

| Recipe Name | Network Access | Mutation Class | Description / Role |
| :--- | :--- | :--- | :--- |
| `bootstrap-uv` | `true` | `local-cache` | Ensures the pinned `uv` toolchain is present [tools/maintenance/recipes.toml:4-7](). |
| `check` | `false` | `none` | Runs the full offline read-only quality gate [tools/maintenance/recipes.toml:9-12](). |
| `check-catalog` | `false` | `none` | Validates marketplace schemas and generated catalog drift [tools/maintenance/just/catalog.just:7-10](). |
| `check-links` | `false` | `none` | Validates internal Markdown links and anchors [tools/maintenance/just/hygiene.just:2-4](). |
| `check-external-links` | `true` | `none` | Validates external Markdown links using bounded retries [tools/maintenance/just/hygiene.just:11-14](). |
| `fmt` | `false` | `maintenance-source` | Formats maintenance Python scripts using `ruff` [tools/maintenance/just/core.just:33-38](). |
| `generate-catalog` | `false` | `declared-output` | Regenerates marketplace metadata files [tools/maintenance/just/catalog.just:2-4](). |
| `setup` | `true` | `local-cache` | Synchronizes project-local Python environment from lockfile [tools/maintenance/just/core.just:28-30](). |

Sources:
- `tools/maintenance/recipes.toml:1-117`
- `tools/maintenance/just/core.just:28-38`
- `tools/maintenance/just/catalog.just:2-10`
- `tools/maintenance/just/hygiene.just:2-14`

---

## Core Maintenance (`core.just`)

Core maintenance routines are defined in `tools/maintenance/just/core.just` and imported by the root `justfile` [justfile:1-14](). They manage the local execution environment, Python interpreter bounds (`python3.13`), tool dependencies via `uv`, and execution of quality gates.

### Key Recipes in `core.just`
- `doctor`: Inspects system dependencies (`just`, `python3.13`, `uv`, `shellcheck`, `powershell`, `PSScriptAnalyzer`) and reports version status or configuration issues [tools/maintenance/just/core.just:10-21]().
- `bootstrap-uv`: Invokes `tools.repo_maintenance.bootstrap_uv` to establish a Git-ignored Python environment containing the pinned `uv` version [tools/maintenance/just/core.just:24-25]().
- `setup`: Depends on `bootstrap-uv` and runs `uv sync --project tools/maintenance --locked` with network downloading disabled [tools/maintenance/just/core.just:28-30]().
- `fmt` / `fmt-check`: Runs `ruff format` and `ruff check --fix` over `tools/repo_maintenance/` using isolated ruff caches [tools/maintenance/just/core.just:33-44]().
- `test target=""`: Executes deterministic offline maintenance tests optionally filtered by a target string using `tools.repo_maintenance` [tools/maintenance/just/core.just:47-52]().
- `validate target=""`: Runs repository structural validation parsers [tools/maintenance/just/core.just:54-58]().
- `check`: Aggregates `fmt-check`, `validate`, `test`, and `go-review-test` into a complete offline quality gate [tools/maintenance/just/core.just:60-61]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A[ "DoctorCheck" ] --> B[ "SetupEnvironment" ]
        B --> C[ "QualityGateCheck" ]
    end

    subgraph CodeEntitySpace
        D[ "core.just::doctor" ] --> E[ "tools/repo_maintenance/bootstrap_uv.py" ]
        E --> F[ "core.just::setup" ]
        F --> G[ "core.just::check" ]
        G --> H[ "tools/repo_maintenance/__main__.py" ]
    end

    A -.-> D
    B -.-> F
    C -.-> G

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources:
- `tools/maintenance/just/core.just:1-61`
- `justfile:1-15`

---

## Catalog, Hygiene, and Specialized Justfiles

Beyond core operations, specialized modular justfiles handle metadata generation, link checking, upstream synchronization, and code review test pipelines.

### Catalog (`catalog.just`)
- `generate-catalog`: Invokes `tools.repo_maintenance.generators.catalog` to update marketplace structures (`.agents/plugins/marketplace.json`, `.claude-plugin/marketplace.json`, `README.md`) [tools/maintenance/just/catalog.just:2-4]().
- `check-catalog`: Verifies lifecycle metadata, ownership structures, and manifest integrity [tools/maintenance/just/catalog.just:7-10]().
- `generate-inventory` / `check-inventory`: Manages root skill, agent, and MCP inventory sections [tools/maintenance/just/catalog.just:12-19]().
- `scaffold-plugin-metadata`: Plans or applies metadata-only plugin structures via `tools.repo_maintenance.scaffold` [tools/maintenance/just/catalog.just:21-24]().

### Hygiene (`hygiene.just`)
- `check-links`: Validates first-party Markdown links and anchors [tools/maintenance/just/hygiene.just:2-4]().
- `check-secrets`: Scans repository files for high-confidence secret patterns [tools/maintenance/just/hygiene.just:7-9]().
- `check-external-links`: Validates external URLs against live endpoints with rate limiting [tools/maintenance/just/hygiene.just:11-14]().

### BloodHound & Go Review (`bloodhound.just`, `go_review.just`)
- `check-upstream-bloodhound`: Compares bundled BloodHound snapshots against upstream release branches using network calls [tools/maintenance/just/bloodhound.just:2-4]().
- `go-review-test`: Runs test suites associated with the Go security review pipeline.

Sources:
- `tools/maintenance/just/catalog.just:1-25`
- `tools/maintenance/just/hygiene.just:1-15`
- `tools/maintenance/just/bloodhound.just:1-5`

---

## Mutation and Network Classification System

To maintain security and reproducibility, the task runner framework enforces a strict policy classification system. Every task defined in `tools/maintenance/recipes.toml` must declare its network boundaries and mutation profile.

### Mutation Categories
- `none`: Read-only operation that modifies no files and caches nothing.
- `local-cache`: Modifies only ephemeral local cache structures or isolated virtual environments outside tracked workspace files.
- `maintenance-source`: Modifies repository maintenance source code (e.g., auto-formatting Python scripts).
- `declared-output`: Generates or updates tracked documentation, inventory regions, or marketplace JSON files.

### Enforcement Mechanism
The policy enforcement engine (`tools/repo_maintenance/checks/check_policy.py`) validates that all public recipes are declared and that core verification tasks (such as `check`) remain strictly offline (`network = false`) and non-mutating (`mutation = "none"`). Tests such as `test_every_public_recipe_is_classified` and `test_core_recipe_cannot_be_networked` guarantee policy compliance during execution of `just check` [tools/repo_maintenance/tests/test_policy.py:15-34]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        TaskReq[ "RecipeDefinition" ] --> PolicyCheck[ "PolicyValidationEngine" ]
        PolicyCheck --> GateResult[ "QualityGateExecution" ]
    end

    subgraph CodeEntitySpace
        Manifest[ "tools/maintenance/recipes.toml" ] --> PolicyMod[ "tools/repo_maintenance/policy.py" ]
        PolicyMod --> CheckPolicy[ "tools/repo_maintenance/checks/check_policy.py" ]
        CheckPolicy --> TestPolicy[ "tools/repo_maintenance/tests/test_policy.py" ]
    end

    TaskReq -.-> Manifest
    PolicyCheck -.-> CheckPolicy
    GateResult -.-> TestPolicy

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources:
- `tools/maintenance/recipes.toml:1-117`
- `tools/repo_maintenance/tests/test_policy.py:1-35`

---

# Page: Validation Checks and Policy Enforcement

# Validation Checks and Policy Enforcement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/quality.yml](.github/workflows/quality.yml)
- [.github/workflows/scheduled-maintenance.yml](.github/workflows/scheduled-maintenance.yml)
- [tools/maintenance/inventory.toml](tools/maintenance/inventory.toml)
- [tools/maintenance/just/catalog.just](tools/maintenance/just/catalog.just)
- [tools/maintenance/pyproject.toml](tools/maintenance/pyproject.toml)
- [tools/maintenance/toolchain.toml](tools/maintenance/toolchain.toml)
- [tools/maintenance/uv.lock](tools/maintenance/uv.lock)
- [tools/repo_maintenance/checks/check_exceptions.py](tools/repo_maintenance/checks/check_exceptions.py)
- [tools/repo_maintenance/checks/check_policy.py](tools/repo_maintenance/checks/check_policy.py)
- [tools/repo_maintenance/generators/catalog.py](tools/repo_maintenance/generators/catalog.py)
- [tools/repo_maintenance/scaffold.py](tools/repo_maintenance/scaffold.py)
- [tools/repo_maintenance/tests/test_catalog.py](tools/repo_maintenance/tests/test_catalog.py)
- [tools/repo_maintenance/tests/test_policy.py](tools/repo_maintenance/tests/test_policy.py)
- [tools/repo_maintenance/tests/test_scaffold.py](tools/repo_maintenance/tests/test_scaffold.py)

</details>



## Purpose and Scope
This page details the repository maintenance and policy enforcement subsystem located in `tools/repo_maintenance/checks/`. The subsystem provides an automated validation framework that guards repository integrity, ensures schema compliance for plugins and manifests, verifies toolchain pin consistency across workflows and development containers, and enforces exception policies.

---

## Core Data Models and Discovery Mechanism
The check framework relies on three core data models: `CheckContext`, `CheckSpec`, and `Diagnostic`. These models standardize how validation checks interact with the repository tree and report policy violations.

- `CheckContext`: Encapsulates the runtime context, primarily holding the repository root path (`context.root`) [tools/repo_maintenance/checks/check_policy.py:6]().
- `CheckSpec`: Defines a named validation check, associating a check identifier, a set of categorization tags (e.g., `frozenset({"policy", "core", "ci"})`), and a callable execution function [tools/repo_maintenance/checks/check_policy.py:139]().
- `Diagnostic`: Represents a discrete policy violation or maintenance issue, storing a rule identifier, a target file path, and a human-readable failure description [tools/repo_maintenance/checks/check_policy.py:14-15]().

### Diagram: Check Subsystem Architecture
```mermaid
graph TD
    subgraph "Execution Context"
        A["CheckContext"] -->|"provides root Path"| B["CheckSpec"]
    end
    subgraph "Check Specifications"
        B -->|"runs check_policy.run()"| C["tools/repo_maintenance/checks/check_policy.py"]
        B -->|"runs check_exceptions.run()"| D["tools/repo_maintenance/checks/check_exceptions.py"]
        B -->|"runs catalog.check()"| E["tools/repo_maintenance/generators/catalog.py"]
    end
    subgraph "Output Diagnostics"
        C -->|"returns list of"| F["Diagnostic"]
        D -->|"returns list of"| F
        E -->|"returns list of"| F
    end
```
*Sources: [tools/repo_maintenance/checks/check_policy.py:6](), [tools/repo_maintenance/checks/check_policy.py:139](), [tools/repo_maintenance/generators/catalog.py:12]()*, [tools/repo_maintenance/checks/check_exceptions.py:7]()

---

## Policy Enforcement and Toolchain Checks (`check_policy`)
The `check_policy.py` module enforces toolchain consistency, dependency pinning, GitHub Actions workflow parameters, devcontainer configurations, and recipe classifications [tools/repo_maintenance/checks/check_policy.py:29-136]().

### Key Validations in `check_policy.py`
1. **Toolchain Version Alignment**: Verifies that `tools/maintenance/toolchain.toml` specifies version `1` and that Python requirements match `tools/maintenance/pyproject.toml` [tools/repo_maintenance/checks/check_policy.py:43-50]().
2. **Dependency Pinning**: Inspects python dependencies against pinned expected versions in the toolchain manifest [tools/repo_maintenance/checks/check_policy.py:53-58]().
3. **Workflow and Devcontainer Integration**: Ensures GitHub Actions workflow files (`.github/workflows/quality.yml`, `.github/workflows/scheduled-maintenance.yml`) and `.devcontainer/devcontainer.json` contain the exact tool versions (`uv`, `just`, Python minor versions, commit hashes for actions) [tools/repo_maintenance/checks/check_policy.py:60-103]().
4. **Recipe Classification**: Validates `tools/maintenance/recipes.toml`, checking for duplicate recipe declarations, unclassified public recipes, and ensuring core gate recipes (`check`, `ci`, `test`, `validate`) remain offline (`network = false`) and read-only (`mutation = "none"`) [tools/repo_maintenance/checks/check_policy.py:105-135]().

### Diagram: Policy Validation Data Flow
```mermaid
graph TD
    subgraph "Configuration Files"
        TC["tools/maintenance/toolchain.toml"]
        PP["tools/maintenance/pyproject.toml"]
        RC["tools/maintenance/recipes.toml"]
        WF[".github/workflows/quality.yml"]
        DC[".devcontainer/devcontainer.json"]
    end
    subgraph "Code Entity Space"
        CP["tools/repo_maintenance/checks/check_policy.py"]
        TS["tools/repo_maintenance/policy.py"]
    end
    TC -->|"toolchain()"| CP
    PP -->|"load_toml_mapping()"| CP
    RC -->|"public_recipes()"| CP
    WF -->|"load_yaml_text()"| CP
    DC -->|"read_text()"| CP
    CP -->|"CheckSpec('maintenance.policy')"| OUT["Diagnostic List"]
```
*Sources: [tools/repo_maintenance/checks/check_policy.py:29](), [tools/repo_maintenance/checks/check_policy.py:139](), [tools/repo_maintenance/policy.py:7]()*, [tools/repo_maintenance/schemas.py:8]()

Sources: [tools/repo_maintenance/checks/check_policy.py:1-139](), [tools/repo_maintenance/tests/test_policy.py:1-70]()

---

## Catalog and Inventory Validation (`check_catalog`, `check_inventory`)
Catalog validation inspects plugin manifests, marketplace outputs, and structural ownership declarations. Handled primarily via `tools/repo_maintenance/generators/catalog.py`, the inspection process performs the following checks:

- **Catalog Schema Compliance**: Validates `tools/maintenance/catalog.toml` against the JSON schema (`tools/maintenance/schemas/catalog.schema.json`) [tools/repo_maintenance/generators/catalog.py:73]().
- **Ownership Verification**: Ensures each plugin under `plugins/` has a valid `ownership.json` matching schema definitions and registering correct plugin names [tools/repo_maintenance/generators/catalog.py:108-113]().
- **Manifest Parity**: Enforces that canonical Codex manifests (`.codex-plugin/plugin.json`) exist, use valid semantic versioning (`SEMVER`), and match release versions declared in `ownership.json` [tools/repo_maintenance/generators/catalog.py:117-164]().
- **Active Plugin Capabilities**: Confirms that active plugins package at least one valid capability (e.g., under `skills/`) [tools/repo_maintenance/tests/test_catalog.py:90-92]() while incubating plugins adhere to publication surface restrictions [tools/repo_maintenance/tests/test_catalog.py:95-97]().

Sources: [tools/repo_maintenance/generators/catalog.py:1-164](), [tools/repo_maintenance/tests/test_catalog.py:1-189]()

---

## Exception Policy Enforcement (`check_exceptions`)
The `check_exceptions.py` module enforces compliance for repository policy exceptions declared in `tools/maintenance/exceptions.toml` [tools/repo_maintenance/checks/check_exceptions.py:1-73]().

### Validation Rules in `check_exceptions.py`
- **Structure**: The configuration must parse as a TOML mapping containing an `exceptions` array [tools/repo_maintenance/checks/check_exceptions.py:15-23]().
- **Required Fields**: Every exception entry must include the exact set of required fields: `rule`, `path`, `rationale`, `owner`, and `expires` [tools/repo_maintenance/checks/check_exceptions.py:9](). Additional or missing fields generate diagnostics [tools/repo_maintenance/checks/check_exceptions.py:37-45]().
- **Path Restrictions**: Exception paths must be exact repository-relative paths without globs (`*?[]{}`), absolute paths, or path traversal components (`..`) [tools/repo_maintenance/checks/check_exceptions.py:50-55]().
- **Expiration Tracking**: The `expires` field must be an ISO date. Entries whose expiration date has passed (`expires < current`) fail validation with an expiration diagnostic [tools/repo_maintenance/checks/check_exceptions.py:56-60]().

Sources: [tools/repo_maintenance/checks/check_exceptions.py:1-73]()

---

## Additional Maintenance Checks
The complete check suite includes several other specialized modules under `tools/repo_maintenance/checks/`:

| Check Module | Target Domain | Key Validation Responsibilities |
| :--- | :--- | :--- |
| `check_links` | Documentation & Markdown | Validates internal and external hyperlink integrity across markdown files. |
| `check_metadata` | Plugin & Skill Metadata | Verifies frontmatter attributes, descriptions, and keyword schemas. |
| `check_parsing` | Syntax & Formatting | Ensures all TOML, JSON, YAML, and Markdown files parse cleanly. |
| `check_portability` | File Paths & Shell Scripts | Detects non-portable path separators or hardcoded environment assumptions. |
| `check_provenance` | Build Artifacts & Sources | Verifies supply-chain provenance attestations and dependency hashes. |
| `check_secrets` | Repository Safety | Scans code and configuration for accidental API keys, tokens, or credentials. |
| `check_structures` | Directory Layouts | Enforces structural conventions (e.g., required files in plugin directories). |
| `check_workflows` | CI/CD Pipelines | Validates GitHub Actions workflow syntax, permissions, and concurrency rules. |

Sources: [tools/repo_maintenance/checks/check_policy.py:1-139](), [tools/repo_maintenance/checks/check_exceptions.py:1-73]()

---

# Page: Generators, Schemas, and CI/CD

# Generators, Schemas, and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/quality.yml](.github/workflows/quality.yml)
- [.github/workflows/scheduled-maintenance.yml](.github/workflows/scheduled-maintenance.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [plugins/README.md](plugins/README.md)
- [tools/maintenance/inventory.toml](tools/maintenance/inventory.toml)
- [tools/maintenance/schemas/codex-plugin.schema.json](tools/maintenance/schemas/codex-plugin.schema.json)
- [tools/maintenance/schemas/ownership.schema.json](tools/maintenance/schemas/ownership.schema.json)
- [tools/repo_maintenance/checks/check_exceptions.py](tools/repo_maintenance/checks/check_exceptions.py)

</details>



## Purpose and Scope
This section covers the automation, schemas, generators, and continuous integration/continuous deployment (CI/CD) pipelines that govern the SpecterOps Skills repository. It details how metadata-only plugins are scaffolded, how catalogs and inventories are generated, the strict JSON schemas enforcing plugin and ownership compliance, and the automated verification infrastructure running on GitHub Actions (`quality.yml`, `scheduled-maintenance.yml`) alongside the containerized development environment (`devcontainer.json`).

Sources: 
- `CONTRIBUTING.md:1-114`
- `plugins/README.md:1-62`
- `.devcontainer/devcontainer.json:1-12`

---

## Catalog, Inventory Generators, and Plugin Metadata Scaffolding
The repository provides maintenance automation to ensure that metadata across plugins, marketplaces, and inventories remains synchronized without manual duplication. 

Plugin scaffolding is managed via task runner commands. Contributors can plan a metadata-only plugin before file creation using `just scaffold-plugin-metadata`, which generates Codex and Claude manifest templates, incubating ownership records, icons, and plugin READMEs [CONTRIBUTING.md:66-78]. 

Catalog and inventory generation synchronize publication surfaces. As documented in `plugins/README.md`, adding or changing a plugin requires declaring its ordering and publication surfaces in `tools/maintenance/catalog.toml`, updating its manifests and `ownership.json`, and then running `just generate-catalog` [plugins/README.md:21-24]. Similarly, the runtime inventory of Model Context Protocol (MCP) servers is tracked via `tools/maintenance/inventory.toml` [tools/maintenance/inventory.toml:1-22].

```mermaid
graph TD
    A["DeveloperInput"] -->|"just scaffold-plugin-metadata"| B["PluginDirectory"]
    B --> C[".codex-plugin/plugin.json"]
    B --> D[".claude-plugin/plugin.json"]
    B --> E["ownership.json"]
    F["catalog.toml"] -->|"just generate-catalog"| G["MarketplaceJSON"]
    H["inventory.toml"] -->|"just generate-inventory"| I["RootInventory"]

    subImage1["Code Entity Space"]
    class B,C,D,E,F,H codeEntity;
```
*Figure 1: Metadata scaffolding and generation data flow.*

Sources:
- `CONTRIBUTING.md:66-89`
- `plugins/README.md:21-27`
- `tools/maintenance/inventory.toml:1-22`

---

## JSON Schemas and Policy Enforcement
Strict JSON schemas ensure that plugin manifests, ownership records, and policy exceptions conform to expected standards. 

The Codex plugin manifest schema (`tools/maintenance/schemas/codex-plugin.schema.json`) enforces required properties such as `name`, `version`, `description`, `author`, `license`, `keywords`, `skills`, and an `interface` object containing UI metadata (`displayName`, `shortDescription`, `longDescription`, `developerName`, `category`, `capabilities`, `defaultPrompt`) [tools/maintenance/schemas/codex-plugin.schema.json:1-32].

The ownership schema (`tools/maintenance/schemas/ownership.schema.json`) dictates the validation rules for plugin ownership metadata, requiring `plugin`, `purpose`, `status` (`active`, `incubating`, `deprecated`), `agents`, and `skills` [tools/maintenance/schemas/ownership.schema.json:1-43]. If a plugin's status is set to `deprecated`, conditional constraints require a `retirement` property [tools/maintenance/schemas/ownership.schema.json:37-43].

Policy exceptions are validated by `tools/repo_maintenance/checks/check_exceptions.py`, which parses `tools/maintenance/exceptions.toml` and validates required fields (`rule`, `path`, `rationale`, `owner`, `expires`) while ensuring dates are valid and paths do not use forbidden globs or absolute notation [tools/repo_maintenance/checks/check_exceptions.py:1-73].

Sources:
- `tools/maintenance/schemas/codex-plugin.schema.json:1-32`
- `tools/maintenance/schemas/ownership.schema.json:1-43`
- `tools/repo_maintenance/checks/check_exceptions.py:1-73`

---

## GitHub Actions Workflows (CI/CD)
The repository uses GitHub Actions for continuous integration quality gates and scheduled maintenance audits. 

The primary quality workflow (`.github/workflows/quality.yml`) runs on pull requests and pushes to `master` [entropy/quality.yml:1-7]. It defines two primary validation jobs:
1. `linux-quality`: Executes on `ubuntu-24.04`, sets up Python 3.13, installs pinned maintenance tools (`uv==0.12.4`, `just 1.58.0`), and runs the offline repository gate via `just ci` [.github/workflows/quality.yml:19-38].
2. `windows-powershell`: Executes on `windows-2025`, installs PSScriptAnalyzer, and runs PowerShell-specific checks via `just check-powershell` [.github/workflows/quality.yml:40-62].

The scheduled maintenance workflow (`.github/workflows/scheduled-maintenance.yml`) runs weekly via cron (`17 6 * * 1`) or workflow dispatch [ .github/workflows/scheduled-maintenance.yml:1-7]. It executes read-only network audits including `just check-external-links` and upstream BloodHound drift checks [.github/workflows/scheduled-maintenance.yml:19-41].

```mermaid
graph TD
    A["GitHubTrigger"] --> B["quality.yml"]
    A --> C["scheduled-maintenance.yml"]
    B --> D["linux-quality"]
    B --> E["windows-powershell"]
    D --> F["just ci"]
    E --> G["just check-powershell"]
    C --> H["network-audit"]
    H --> I["just check-external-links"]
    H --> J["just check-upstream-bloodhound"]

    subImage2["Code Entity Space: CI/CD Pipeline"]
    class F,G,I,J codeEntity;
```
*Figure 2: CI/CD workflow execution routing to task runner recipes.*

Sources:
- `.github/workflows/quality.yml:1-62`
- `.github/workflows/scheduled-maintenance.yml:1-41`

---

## Devcontainer Setup
The development environment is fully containerized to ensure identical tooling across developer workstations. 

The configuration in `.devcontainer/devcontainer.json` specifies the Microsoft devcontainers Python image (`mcr.microsoft.com/devcontainers/python:3.13-trixie`) with the Rust feature enabled (version `1.97.1`) to install `just` [.devcontainer/devcontainer.json:1-9]. 

Upon container creation, the `postCreateCommand` executes a bootstrap sequence:
1. Invokes Python 3.13 to run `tools.repo_maintenance.bootstrap_uv ensure` [.devcontainer/devcontainer.json:10].
2. Installs `just` via cargo (`--version 1.58.0 --locked`) [.devcontainer/devcontainer.json:10].
3. Runs `just setup` and `just doctor` to initialize the project-local environment and verify toolchain health [.devcontainer/devcontainer.json:10].
4. Sets the remote user to `vscode` [.devcontainer/devcontainer.json:11].

Sources:
- `.devcontainer/devcontainer.json:1-12`
- `CONTRIBUTING.md:14-30`

---

# Page: Contributing Guide

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page provides a high-level overview of the contribution workflow for the SpecterOps Skills repository (`https://github.com/SpecterOps/skills`). Contributions to documentation, plugin metadata, compatibility fixes, tests, and maintenance automation are welcome [CONTRIBUTING.md:1-5](). 

This is a parent page. Detailed instructions for setting up the environment are available in [Development Environment Setup](#7.1), and comprehensive instructions for creating new plugins are covered in [Plugin Authoring and Scaffolding](#7.2).

Sources: [CONTRIBUTING.md:1-5]()

---

## 1. Development Environment Overview

The repository maintenance framework relies on strict version pins for **Python 3.13**, **Go 1.22 or newer**, `just`, and `uv` [CONTRIBUTING.md:16](). These runtime requirements and version pins are maintained in `tools/maintenance/toolchain.toml` [CONTRIBUTING.md:16-17]().

Contributors can choose between a pre-configured **Dev Container** or a **local command-line setup** [CONTRIBUTING.md:14-24](). The Dev Container automatically provisions the required environment via `.devcontainer/devcontainer.json` [.devcontainer/devcontainer.json:1-12](). For local development, dependency bootstrapping and health checks are handled via `just` recipes [CONTRIBUTING.md:24-30]().

For detailed instructions, troubleshooting, and toolchain configurations, see [Development Environment Setup](#7.1).

```mermaid
graph TD
    A["DeveloperWorkstation"] -->|Opens| B["DevContainerConfig"]
    A -->|Executes| C["LocalSetupRecipes"]
    B -->|Invokes| D["devcontainer.json"]
    C -->|Runs| E["bootstrap-uv"]
    C -->|Runs| F["setup"]
    C -->|Runs| G["doctor"]
    D -->|Pins| H["toolchain.toml"]
    E -->|Verifies| H
    F -->|Synchronizes| H
    G -->|Validates| H

    subgraph "Code Entity Space"
        B
        D
        H
        E
        F
        G
    end
```
*Figure 7.1: Relationship between developer initialization paths and toolchain enforcement.*

Sources: [CONTRIBUTING.md:14-35](), [.devcontainer/devcontainer.json:1-12]()

---

## 2. Validation Gates and Task Runner

Before submitting a pull request, contributors must execute the local validation gate to ensure policy adherence, metadata correctness, and test stability [CONTRIBUTING.md:36-42](). The validation suite is read-only and offline-capable [CONTRIBUTING.md:32-34]().

The primary validation command runs all check suites:
```bash
just check
```
[CONTRIBUTING.md:40-42]()

Finer-grained targets can be run independently during development:
- `just fmt-check` — Verifies formatting of maintenance Python code [CONTRIBUTING.md:47]()
- `just validate` — Executes schema and manifest validation [CONTRIBUTING.md:48]()
- `just test` — Runs unit and integration test suites [CONTRIBUTING.md:49]()
- `just go-review-test` — Executes Go-specific security pipeline tests [CONTRIBUTING.md:50]()
- `just check-catalog` — Validates catalog publication surfaces [CONTRIBUTING.md:51]()
- `just check-inventory` — Validates repository file inventories [CONTRIBUTING.md:52]()

```mermaid
graph TD
    I["just check"] --> J["fmt-check"]
    I --> K["validate"]
    I --> L["test"]
    I --> M["go-review-test"]
    I --> N["check-catalog"]
    I --> O["check-inventory"]
    
    subgraph "Validation Gates"
        I
        J
        K
        L
        M
        N
        O
    end
```
*Figure 7.2: Local validation gate hierarchy invoked by the `just check` recipe.*

Sources: [CONTRIBUTING.md:36-54]()

---

## 3. Plugin Authoring and Scaffolding

When contributing new capabilities, plugins must follow established structural conventions, manifest schemas, and ownership tracking [CONTRIBUTING.md:66-89](). To simplify creation, the repository includes a metadata scaffolding command [CONTRIBUTING.md:66-73]().

Plan a new metadata-only plugin before generating files [CONTRIBUTING.md:68-73]():
```bash
just scaffold-plugin-metadata example-plugin "Example workflows for a focused use case."
```

Once the dry-run plan is verified, apply it explicitly [CONTRIBUTING.md:79-84]():
```bash
just scaffold-plugin-metadata example-plugin "Example workflows for a focused use case." mode=apply
```

For detailed specifications on required directory layouts, manifest parity between Codex and Claude, `ownership.json` updates, and `catalog.toml` registration, see [Plugin Authoring and Scaffolding](#7.2).

Sources: [CONTRIBUTING.md:66-89]()

---

## 4. Pull Request Process and Contribution Checklist

Contributions are submitted via GitHub pull requests following the project checklist and template guidelines [CONTRIBUTING.md:103-108]().

### Plugin Contribution Checklist
- [ ] The plugin name uses lowercase hyphen-separated words [CONTRIBUTING.md:93]().
- [ ] `ownership.json` matches packaged skills and agents [CONTRIBUTING.md:94]().
- [ ] Manifests agree on name, version, and description [CONTRIBUTING.md:95]().
- [ ] The plugin README documents status, prerequisites, supported clients, example prompts, support, and release info [CONTRIBUTING.md:96-97]().
- [ ] External tools, credentials, network access, and platform requirements are declared [CONTRIBUTING.md:98-99]().
- [ ] Generated marketplaces and root inventory are updated (`just generate-catalog`, `just generate-inventory`) [CONTRIBUTING.md:60-64](), [CONTRIBUTING.md:100]().
- [ ] `just check` passes cleanly without modifying the working tree [CONTRIBUTING.md:101]().

Pull requests must complete the PR template (`.github/pull_request_template.md`), explaining the user-visible outcome, affected clients, and verification commands used [.github/pull_request_template.md:1-8]().

Sources: [CONTRIBUTING.md:60-64](), [CONTRIBUTING.md:91-108](), [.github/pull_request_template.md:1-8]()

---

## 5. Getting Help and Issue Reporting

For reproducible bugs or proposals, use GitHub issues with the provided templates [.github/ISSUE_TEMPLATE/bug_report.yml:1-44](). 

> **Security Note:** Never include credentials, customer data, operational evidence, or vulnerability details in a public issue [CONTRIBUTING.md:11-12](), [CONTRIBUTING.md:111-113](). Coordinate security disclosures privately with maintainers.

Sources: [CONTRIBUTING.md:11-12](), [CONTRIBUTING.md:109-113](), [.github/ISSUE_TEMPLATE/bug_report.yml:1-44]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [tools/maintenance/pyproject.toml](tools/maintenance/pyproject.toml)
- [tools/maintenance/toolchain.toml](tools/maintenance/toolchain.toml)
- [tools/maintenance/uv.lock](tools/maintenance/uv.lock)
- [tools/repo_maintenance/checks/check_policy.py](tools/repo_maintenance/checks/check_policy.py)

</details>



## Purpose and Scope

This page provides technical documentation for configuring and initializing the development environment for the SpecterOps Skills repository. It outlines the dependency requirements, toolchain version pins, Dev Container automation, and local bootstrap commands (`just bootstrap-uv`, `just setup`, and `just doctor`) required for contributors.

Sources: `CONTRIBUTING.md:1-35` (), `tools/maintenance/toolchain.toml:1-22` ()

---

## Toolchain Requirements and Version Pins

The maintenance framework and repository automation enforce strict version pins for all underlying toolchains. These versions are centralized in `tools/maintenance/toolchain.toml` and mirrored in `tools/maintenance/pyproject.toml`.

### Core Requirements
- **Python**: Requires Python minor version `3.13` (specifically `>=3.13,<3.14`) as defined in `tools/maintenance/toolchain.toml` (`[python]` block) and `tools/maintenance/pyproject.toml` (`[project]` block).
- **Go**: Requires Go version `1.22` or newer for compiling and testing go-based modules and tools.
- **`uv`**: Pinned to version `0.12.4` for fast Python package management and virtual environment synchronization.
- **`just`**: Pinned to version `1.58.0` as the task runner for local recipes and validation gates.
- **`psscriptanalyzer`**: Pinned to version `1.25.0` for PowerShell script linting.

```toml
# tools/maintenance/toolchain.toml excerpt
[python]
minor = "3.13"
requirement = ">=3.13,<3.14"

[tools]
uv = "0.12.4"
just = "1.58.0"
psscriptanalyzer = "1.25.0"
```

Sources: `tools/maintenance/toolchain.toml:1-11` (), `tools/maintenance/pyproject.toml:1-10` (), `CONTRIBUTING.md:16-17` ()

---

## Dev Container Configuration

For containerized workflows, the repository provides a fully configured Dev Container specification under `.devcontainer/devcontainer.json`. The container builds upon the official Python 3.13 image and provisions the Rust toolchain to compile the pinned `just` task runner.

### Initialization Workflow
When the container is created, the `postCreateCommand` executes a sequence of provisioning tasks:
1. `python3.13 -m tools.repo_maintenance.bootstrap_uv ensure`: Invokes the bootstrap utility to acquire the correct `uv` binary.
2. `cargo install just --version 1.58.0 --locked`: Installs the exact pinned version of `just`.
3. `just setup`: Synchronizes repository-local Python environments and dependencies.
4. `just doctor`: Executes system health checks to verify the environment.

```mermaid
graph TD
    A["DevContainerInit"] --> B["mcr.microsoft.com/devcontainers/python:3.13-trixie"]
    B --> C["tools.repo_maintenance.bootstrap_uv ensure"]
    C --> D["cargo install just --version 1.58.0 --locked"]
    D --> E["just setup"]
    E --> F["just doctor"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
```
Sources: `.devcontainer/devcontainer.json:1-12` ()

---

## Local Setup and Bootstrapping via `just`

For local (non-containerized) development, contributors use the `just` task runner in conjunction with network-enabled bootstrap recipes. These targets create repository-local, ignored virtual environments without modifying global system site-packages.

### Bootstrap Sequence
1. **`just bootstrap-uv`**: Sets up the local `uv` packaging utility.
2. **`just setup`**: Initializes the virtual environment under `.bootstrap-venv` and locks/syncs dependencies defined in `tools/maintenance/pyproject.toml` and `tools/maintenance/uv.lock`.
3. **`just doctor`**: Runs diagnostic checks to validate that all toolchain pins and path variables are correctly satisfied.

```mermaid
graph TD
    Start["UserLocalTerminal"] -->|"just bootstrap-uv"| Bootstrap["tools.repo_maintenance.bootstrap_uv"]
    Bootstrap -->|"just setup"| Setup["SyncVirtualEnvironment"]
    Setup -->|"just doctor"| Doctor["RunSystemDiagnostics"]
    Doctor --> Complete["EnvironmentReady"]

    style Start fill:none,stroke:#000,stroke-width:1px
    style Bootstrap fill:none,stroke:#000,stroke-width:1px
    style Setup fill:none,stroke:#000,stroke-width:1px
    style Doctor fill:none,stroke:#000,stroke-width:1px
    style Complete fill:none,stroke:#000,stroke-width:1px
```

Sources: `CONTRIBUTING.md:24-34` (), `tools/maintenance/pyproject.toml:18-21` ()

---

## Policy Enforcement and Validation

To prevent configuration drift between local environments, CI pipelines, and Dev Containers, the maintenance framework includes an automated policy checker (`tools/repo_maintenance/checks/check_policy.py`).

### Verification Scope
The `check_policy.py` script (`tools/repo_maintenance/checks/check_policy.py:29-136`) asserts the following invariants:
- **Toolchain Alignment**: Ensures `.github/workflows/quality.yml`, `.github/workflows/scheduled-maintenance.yml`, and `.devcontainer/devcontainer.json` match Python `3.13`, `uv` `0.12.4`, and `just` `1.58.0` version pins from `tools/maintenance/toolchain.toml`.
- **Manifest Consistency**: Confirms `tools/maintenance/pyproject.toml` requires Python `>=3.13,<3.14` and references the correct `uv-version`.
- **Recipe Classifications**: Validates public recipes declared in `recipes.toml` against network and mutation constraints.

```python
# tools/repo_maintenance/checks/check_policy.py excerpt
def run(context: CheckContext) -> list[Diagnostic]:
    diagnostics: list[Diagnostic] = []
    toolchain_path = "tools/maintenance/toolchain.toml"
    recipes_path = "tools/maintenance/recipes.toml"
    try:
        pins = toolchain(context.root)
        recipes = load_toml_mapping(context.root / recipes_path)
        project = load_toml_mapping(context.root / "tools/maintenance/pyproject.toml")
        workflow = load_yaml_text(
            (context.root / ".github/workflows/quality.yml").read_text(encoding="utf-8")
        )
    except (OSError, ValueError) as exc:
        return [_issue("tools/maintenance", str(exc))]
    # ... validation rules executed against pins and files ...
```

Sources: `tools/repo_maintenance/checks/check_policy.py:29-104` ()

---

# Page: Plugin Authoring and Scaffolding

# Plugin Authoring and Scaffolding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [plugins/README.md](plugins/README.md)
- [tools/maintenance/just/catalog.just](tools/maintenance/just/catalog.just)
- [tools/maintenance/schemas/ownership.schema.json](tools/maintenance/schemas/ownership.schema.json)
- [tools/repo_maintenance/generators/catalog.py](tools/repo_maintenance/generators/catalog.py)
- [tools/repo_maintenance/scaffold.py](tools/repo_maintenance/scaffold.py)
- [tools/repo_maintenance/tests/test_policy.py](tools/repo_maintenance/tests/test_policy.py)
- [tools/repo_maintenance/tests/test_scaffold.py](tools/repo_maintenance/tests/test_scaffold.py)

</details>



## Purpose and Scope

This page provides comprehensive technical documentation on authoring, scaffolding, registering, and validating new plugins within the SpecterOps Skills repository. It covers the end-to-end lifecycle of plugin creation—from executing the metadata scaffolding command to configuring manifest parity between Codex and Claude clients, establishing governance records via `ownership.json`, registering publication surfaces in `catalog.toml`, and passing automated validation checks.

---

## 1. Plugin Scaffolding Automation

New plugins are never created manually from scratch. Instead, contributors use the `just scaffold-plugin-metadata` recipe, which delegates execution to the maintenance scaffolding module (`tools/repo_maintenance/scaffold.py`) [tools/maintenance/just/catalog.just:21-24](). The scaffolding tool operates in two distinct modes: a read-only **plan** mode (default) that previews generated file paths and contents, and an **apply** mode that materializes the file structure and triggers catalog generation [CONTRIBUTING.md:66-84](), [tools/repo_maintenance/scaffold.py:132-164]().

### Scaffolding Execution Flow

```mermaid
graph TD
    User["User Input"] -->|Executes| Task["just scaffold-plugin-metadata name description mode=plan"]
    Task -->|Invokes Python Module| Script["tools/repo_maintenance/scaffold.py:main"]
    Script -->|Calls Function| Plan["tools/repo_maintenance/scaffold.py:planned_outputs"]
    Plan -->|Validates Name & URL| Regex["tools/repo_maintenance/scaffold.py:PLUGIN_NAME"]
    Plan -->|Constructs Outputs| OutputDict["Dictionary of Paths and Text Content"]
    OutputDict -->|If mode=apply| Install["tools/repo_maintenance/transaction.py:install_text_outputs"]
    OutputDict -->|If mode=apply| GenCatalog["tools/repo_maintenance/generators.catalog:generate"]
    
    style User fill:none,stroke:#000,stroke-width:2px
    style Task fill:none,stroke:#000,stroke-width:2px
    style Script fill:none,stroke:#000,stroke-width:2px
    style Plan fill:none,stroke:#000,stroke-width:2px
```
*Sources: [tools/maintenance/just/catalog.just:21-24](), [tools/repo_maintenance/scaffold.py:28-164]()*

When running `scaffold-plugin-metadata`, the engine enforces strict naming conventions: plugin names must consist entirely of lowercase alphanumeric characters separated by single hyphens (`^[a-z0-9]+(?:-[a-z0-9]+)*$`) [tools/repo_maintenance/scaffold.py:13-13](), [tools/repo_maintenance/scaffold.py:37-38](). Support URLs must use the `https` scheme and contain a valid network location [tools/repo_maintenance/scaffold.py:44-46]().

Sources: [tools/maintenance/just/catalog.just:21-24](), [CONTRIBUTING.md:66-84](), [tools/repo_maintenance/scaffold.py:1-171]()

---

## 2. Required Directory Structure

Every plugin resides under the `plugins/` directory and must adhere to a standardized filesystem layout [plugins/README.md:9-17](). A newly scaffolded plugin establishes the mandatory structural foundation prior to capability implementation [CONTRIBUTING.md:75-77]().

```text
plugins/<plugin-name>/
├── .codex-plugin/
│   └── plugin.json
├── .claude-plugin/
│   └── plugin.json
├── assets/
│   └── icon.svg
├── skills/
├── ownership.json
└── README.md
```

### Component Roles

| Directory / File | Path Pattern | Purpose & Requirements |
| :--- | :--- | :--- |
| Codex Manifest | `plugins/<name>/.codex-plugin/plugin.json` | Required canonical metadata manifest defining identity, version, and interface parameters [tools/repo_maintenance/generators/catalog.py:140-147](). |
| Claude Manifest | `plugins/<name>/.claude-plugin/plugin.json` | Optional client-specific manifest mirroring core metadata for Claude Code compatibility [tools/repo_maintenance/scaffold.py:120-128](). |
| Ownership Record | `plugins/<name>/ownership.json` | Governance contract tracking maintainers, support channels, status, and owned agent/skill lists [tools/maintenance/schemas/ownership.schema.json:1-43](). |
| Asset Directory | `plugins/<name>/assets/` | Stores vector branding assets, such as the composer icon (`icon.svg`) [tools/repo_maintenance/scaffold.py:66-67](). |
| Skills Directory | `plugins/<name>/skills/` | Contains isolated skill subdirectories, each hosting its own `SKILL.md` frontmatter definition [tools/repo_maintenance/generators/catalog.py:49-52](). |
| Plugin README | `plugins/<name>/README.md` | Documents status, supported clients, prerequisites, packaged skills, example prompts, and support channels [tools/repo_maintenance/scaffold.py:94-112](). |

Sources: [plugins/README.md:9-20](), [tools/repo_maintenance/scaffold.py:28-129]()

---

## 3. Manifest Parity and Metadata Schemas

The repository enforces manifest parity and structural validity using JSON Schema definitions stored in `tools/maintenance/schemas/`. The catalog inspector (`tools/repo_maintenance/generators/catalog.py`) verifies that every declared plugin provides valid metadata conforming to its schema [tools/repo_maintenance/generators/catalog.py:108-139]().

### Manifest and Schema Relationship

```mermaid
graph TD
    Catalog["tools/maintenance/catalog.toml"] -->|Inspects Plugin| Inspect["tools/repo_maintenance/generators.catalog:inspect"]
    Inspect -->|Reads Ownership| OwnJSON["plugins/name/ownership.json"]
    Inspect -->|Validates Ownership| OwnSchema["tools/maintenance/schemas/ownership.schema.json"]
    Inspect -->|Reads Codex Manifest| CodexJSON["plugins/name/.codex-plugin/plugin.json"]
    Inspect -->|Validates Codex| CodexSchema["tools/maintenance/schemas/codex-plugin.schema.json"]
    Inspect -->|Reads Claude Manifest| ClaudeJSON["plugins/name/.claude-plugin/plugin.json"]
    Inspect -->|Validates Claude| ClaudeSchema["tools/maintenance/schemas/claude-plugin.schema.json"]
    
    style Catalog fill:none,stroke:#000,stroke-width:2px
    style Inspect fill:none,stroke:#000,stroke-width:2px
    style OwnJSON fill:none,stroke:#000,stroke-width:2px
    style OwnSchema fill:none,stroke:#000,stroke-width:2px
    style CodexJSON fill:none,stroke:#000,stroke-width:2px
    style CodexSchema fill:none,stroke:#000,stroke-width:2px
    style ClaudeJSON fill:none,stroke:#000,stroke-width:2px
    style ClaudeSchema fill:none,stroke:#000,stroke-width:2px
```
*Sources: [tools/repo_maintenance/generators/catalog.py:66-147](), [tools/maintenance/schemas/ownership.schema.json:1-43]*

### Key Parity Rules
1. **Codex Canonical Status:** The Codex manifest (`.codex-plugin/plugin.json`) is mandatory; it serves as the canonical source of truth for plugin versioning and description [tools/repo_maintenance/generators/catalog.py:140-147]().
2. **Semantic Versioning:** The `version` field in the Codex manifest must comply strictly with semantic versioning regex (`SEMVER`) [tools/repo_maintenance/generators/catalog.py:18-20](), [tools/repo_maintenance/generators/catalog.py:153-157]().
3. **Version Synchronization:** The version specified in `ownership.json` under `release.version` must precisely match the version declared in the Codex manifest [tools/repo_maintenance/generators/catalog.py:158-164]().
4. **Name Consistency:** The plugin name declared in `ownership.json`, the Codex manifest, and the directory path under `plugins/` must be identical [tools/repo_maintenance/generators/catalog.py:110-113](), [tools/repo_maintenance/generators/catalog.py:148-152]().

Sources: [tools/repo_maintenance/generators/catalog.py:1-164](), [tools/maintenance/schemas/ownership.schema.json:1-43]()

---

## 4. Ownership and Governance (`ownership.json`)

Every plugin contains an `ownership.json` file that establishes administrative boundaries, release channels, and capability inventories [tools/maintenance/schemas/ownership.schema.json:1-43]().

### Schema Specification
```json
{
  "plugin": "example-plugin",
  "purpose": "Example workflows for a focused use case.",
  "status": "incubating",
  "contacts": {
    "maintainers": ["SpecterOps"],
    "support": "https://github.com/SpecterOps/skills/issues"
  },
  "release": {
    "version": "0.1.0",
    "channel": "unreleased"
  },
  "agents": [],
  "skills": []
}
```

### Lifecycle Statuses
- **`incubating`:** Newly scaffolded plugins start in this state. They are not installable until capabilities are packaged and explicit promotion occurs [CONTRIBUTING.md:75-77]().
- **`active`:** Fully functional, supported plugins published in marketplace surfaces.
- **`deprecated`:** Outdated plugins scheduled for retirement. Deprecated schemas enforce the presence of a `retirement` rationale and optional `replacement` pointer [tools/maintenance/schemas/ownership.schema.json:31-41]().

Sources: [tools/maintenance/schemas/ownership.schema.json:1-43](), [tools/repo_maintenance/scaffold.py:72-86]()

---

## 5. Catalog Registration (`catalog.toml`)

To make a plugin visible to the repository's maintenance generators and marketplace builders, it must be registered in `tools/maintenance/catalog.toml` [plugins/README.md:21-26]().

### Registration Entry Structure
```toml
[[plugins]]
name = "example-plugin"
surfaces = ["codex"]
```

When `just scaffold-plugin-metadata` is executed in `apply` mode, it automatically appends this `[[plugins]]` block to `tools/maintenance/catalog.toml` [tools/repo_maintenance/scaffold.py:87-88](). 

### Catalog Generation and Validation
After modifying plugin metadata, adding skills, or altering publication surfaces, maintainers must regenerate derived marketplace artifacts and check for drift:
- **Regenerate Catalogs:** `just generate-catalog` updates `.agents/plugins/marketplace.json`, `.claude-plugin/marketplace.json`, and the plugin table in the root `README.md` [tools/maintenance/just/catalog.just:1-4](), [tools/repo_maintenance/generators/catalog.py:16-25]().
- **Validate Catalogs:** `just check-catalog` inspects lifecycle states, schema compliance, manifest parity, and generated drift in read-only mode [tools/maintenance/just/catalog.just:6-9](), [plugins/README.md:24-26]().

Sources: [tools/maintenance/just/catalog.just:1-10](), [tools/repo_maintenance/generators/catalog.py:1-64](), [tools/repo_maintenance/scaffold.py:87-88]()

---

## 6. Plugin Contribution Checklist

Before submitting a pull request containing a new plugin or modifications to an existing one, contributors must verify compliance against the repository quality gate [CONTRIBUTING.md:91-102]().

- [ ] **Naming:** The plugin name uses lowercase hyphen-separated words (`[a-z0-9]+(?:-[a-z0-9]+)*`) [CONTRIBUTING.md:93](), [tools/repo_maintenance/scaffold.py:13]().
- [ ] **Ownership Records:** `ownership.json` matches packaged skills and agents precisely and validates against `ownership.schema.json` [CONTRIBUTING.md:94](), [tools/repo_maintenance/generators/catalog.py:108-113]().
- [ ] **Manifest Parity:** Codex and Claude manifests agree on name, version, and description [CONTRIBUTING.md:95](), [tools/repo_maintenance/generators/catalog.py:134-152]().
- [ ] **Documentation:** The plugin `README.md` states status, prerequisites, supported clients, example prompts, support channels, and release information [CONTRIBUTING.md:96-97]().
- [ ] **Prerequisites & Dependencies:** External tools, MCP servers, credentials, network access, and platform requirements are fully documented [CONTRIBUTING.md:98-99]().
- [ ] **Artifact Generation:** Generated marketplaces and root inventory regions are up to date via `just generate-catalog` and `just generate-inventory` [CONTRIBUTING.md:100](), [tools/maintenance/just/catalog.just:1-14]().
- [ ] **Quality Gate:** Running `just check` passes successfully without modifying the worktree [CONTRIBUTING.md:41-42](), [CONTRIBUTING.md:101]().

Sources: [CONTRIBUTING.md:91-102](), [tools/maintenance/just/catalog.just:1-20]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/plugins/marketplace.json](.agents/plugins/marketplace.json)
- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [README.md](README.md)
- [agents/architect.toml](agents/architect.toml)
- [agents/bloodhound-analyst.toml](agents/bloodhound-analyst.toml)
- [agents/code-reviewer.toml](agents/code-reviewer.toml)
- [agents/domain-ops.toml](agents/domain-ops.toml)
- [agents/internal-network-recon.toml](agents/internal-network-recon.toml)
- [agents/ludus.toml](agents/ludus.toml)
- [agents/mythic-developer.toml](agents/mythic-developer.toml)
- [agents/osint-recon.toml](agents/osint-recon.toml)
- [agents/planner.toml](agents/planner.toml)
- [plugins/bloodhound/skills/openhound-development/SKILL.md](plugins/bloodhound/skills/openhound-development/SKILL.md)
- [plugins/bloodhound/skills/openhound-development/references/architecture.md](plugins/bloodhound/skills/openhound-development/references/architecture.md)
- [plugins/c2-outflankc2/skills/oc2-bof-script-development/SKILL.md](plugins/c2-outflankc2/skills/oc2-bof-script-development/SKILL.md)
- [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/bof-port-v2-to-v3.md](plugins/c2-outflankc2/skills/oc2-bof-script-development/references/bof-port-v2-to-v3.md)
- [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-authoring.md](plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-authoring.md)
- [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-examples.md](plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-examples.md)
- [plugins/go-review/README.md](plugins/go-review/README.md)
- [plugins/go-review/scripts/finalize_run.py](plugins/go-review/scripts/finalize_run.py)
- [plugins/go-review/scripts/prepare_review.py](plugins/go-review/scripts/prepare_review.py)
- [plugins/go-review/scripts/test_finalize_run.py](plugins/go-review/scripts/test_finalize_run.py)
- [plugins/go-review/scripts/test_prepare_review.py](plugins/go-review/scripts/test_prepare_review.py)
- [plugins/go-review/skills/go-review/SKILL.md](plugins/go-review/skills/go-review/SKILL.md)
- [plugins/tradecraft-linux/.codex-plugin/plugin.json](plugins/tradecraft-linux/.codex-plugin/plugin.json)
- [plugins/tradecraft-linux/README.md](plugins/tradecraft-linux/README.md)
- [plugins/tradecraft-linux/ownership.json](plugins/tradecraft-linux/ownership.json)
- [plugins/tradecraft-linux/skills/README.md](plugins/tradecraft-linux/skills/README.md)
- [plugins/tradecraft-linux/skills/linux-process-injection/SKILL.md](plugins/tradecraft-linux/skills/linux-process-injection/SKILL.md)
- [plugins/tradecraft-linux/skills/linux-process-injection/agents/openai.yaml](plugins/tradecraft-linux/skills/linux-process-injection/agents/openai.yaml)
- [plugins/tradecraft-linux/skills/linux-process-injection/assets/icon.png](plugins/tradecraft-linux/skills/linux-process-injection/assets/icon.png)
- [plugins/tradecraft-linux/skills/linux-process-injection/assets/icon.svg](plugins/tradecraft-linux/skills/linux-process-injection/assets/icon.svg)
- [plugins/tradecraft-linux/skills/linux-process-injection/references/capability-matrix.md](plugins/tradecraft-linux/skills/linux-process-injection/references/capability-matrix.md)
- [plugins/tradecraft-mac/.codex-plugin/plugin.json](plugins/tradecraft-mac/.codex-plugin/plugin.json)
- [plugins/tradecraft-mac/README.md](plugins/tradecraft-mac/README.md)
- [plugins/tradecraft-mac/ownership.json](plugins/tradecraft-mac/ownership.json)
- [plugins/tradecraft-mac/skills/README.md](plugins/tradecraft-mac/skills/README.md)
- [plugins/tradecraft-mac/skills/macos-initial-access/SKILL.md](plugins/tradecraft-mac/skills/macos-initial-access/SKILL.md)
- [plugins/tradecraft-mac/skills/macos-initial-access/agents/openai.yaml](plugins/tradecraft-mac/skills/macos-initial-access/agents/openai.yaml)
- [plugins/tradecraft-mac/skills/macos-initial-access/assets/icon.png](plugins/tradecraft-mac/skills/macos-initial-access/assets/icon.png)
- [plugins/tradecraft-mac/skills/macos-initial-access/assets/icon.svg](plugins/tradecraft-mac/skills/macos-initial-access/assets/icon.svg)
- [plugins/tradecraft-mac/skills/macos-initial-access/references/app-bundles.md](plugins/tradecraft-mac/skills/macos-initial-access/references/app-bundles.md)
- [tools/maintenance/catalog.toml](tools/maintenance/catalog.toml)
- [tools/maintenance/just/bloodhound.just](tools/maintenance/just/bloodhound.just)
- [tools/maintenance/just/core.just](tools/maintenance/just/core.just)
- [tools/maintenance/pyproject.toml](tools/maintenance/pyproject.toml)
- [tools/maintenance/recipes.toml](tools/maintenance/recipes.toml)
- [tools/maintenance/toolchain.toml](tools/maintenance/toolchain.toml)
- [tools/maintenance/uv.lock](tools/maintenance/uv.lock)
- [tools/repo_maintenance/checks/check_policy.py](tools/repo_maintenance/checks/check_policy.py)

</details>



## Purpose and Scope

This glossary defines codebase-specific terms, jargon, abbreviations, and domain concepts required by onboarding engineers working within the SpecterOps skills repository (`https://github.com/SpecterOps/skills`). Each term includes precise technical definitions, operational context, and relevant code pointers.

Sources: `README.md:1-133()`, `.claude-plugin/marketplace.json:1-152()`

---

## Core Architecture & Metadata Terms

### Plugin
A modular collection of AI assistant capabilities, containing manifests for Codex (`.codex-plugin/plugin.json`) and Claude Code (`.claude-plugin/plugin.json`), paired with skill instructions, assets, and optional Model Context Protocol (MCP) integrations.
- Code pointers: `README.md:7-12()`, `.claude-plugin/marketplace.json:10-151()`
- Sources: `README.md:1-133()`, `.claude-plugin/marketplace.json:1-152()`

### Skill
A standalone markdown instruction file (`SKILL.md`) defining prompts, routing rules, and tradecraft guidance for specific tasks. Skills can be installed via package managers or embedded inside plugins.
- Code pointers: `README.md:86-93()`, `plugins/bloodhound/skills/openhound-development/SKILL.md:1-41()`
- Sources: `README.md:1-133()`, `plugins/bloodhound/skills/openhound-development/SKILL.md:1-41()`

### Agent
A specialized subagent configuration (`.toml` or `.yaml`) under `agents/` that defines model parameters, sandbox behaviors, and bound skills for AI execution environments.
- Code pointers: `agents/architect.toml`, `agents/planner.toml`
- Sources: `README.md:1-133()`

### MCP (Model Context Protocol)
An open protocol enabling AI assistants to securely connect to external tools, databases, and APIs (e.g., BloodHound, Ghostwriter, Binary Ninja) via stdio or HTTP.
- Code pointers: `README.md:31-64()`, `tools/maintenance/catalog.toml:28-30()`
- Sources: `README.md:1-133()`, `tools/maintenance/catalog.toml:1-105()`

### Catalog TOML
The central manifest file (`tools/maintenance/catalog.toml`) that tracks all plugins, their publication surfaces, and MCP requirements across the repository.
- Code pointers: `tools/maintenance/catalog.toml:1-105()`
- Sources: `tools/maintenance/catalog.toml:1-105()`

### Ownership JSON
Metadata files (`ownership.json`) located within plugin directories that declare component maintainers, security contacts, and operational boundaries.
- Code pointers: `plugins/tradecraft-linux/ownership.json()`, `plugins/tradecraft-mac/ownership.json()`
- Sources: `README.md:1-133()`

### Publication Surface
The supported platform deployment targets for a plugin, denoted in `catalog.toml` as `codex` or `claude`.
- Code pointers: `tools/maintenance/catalog.toml:3-5()`, `tools/maintenance/catalog.toml:28-30()`
- Sources: `tools/maintenance/catalog.toml:1-105()`

```mermaid
graph TD
    A["CatalogTOMLtools/maintenance/catalog.toml:1-105"] --> B["PluginNameplugins/bloodhound"]
    B --> C["CodexManifest.codex-plugin/plugin.json"]
    B --> D["ClaudeManifest.claude-plugin/plugin.json"]
    B --> E["SkillSKILL.md"]
```
Sources: `tools/maintenance/catalog.toml:1-105()`, `README.md:1-133()`

---

## BloodHound & Data Engineering Concepts

### OpenGraph
The generalized graph schema and query specification language used across BloodHound and its extended collectors for attack-path analytics.
- Code pointers: `plugins/bloodhound/README.md()`, `plugins/bloodhound/skills/openhound-development/SKILL.md:25-25()`
- Sources: `plugins/bloodhound/skills/openhound-development/SKILL.md:1-41()`

### OpenHound
The modular collector development framework under the BloodHound plugin used to ingest external data sources into OpenGraph structures.
- Code pointers: `plugins/bloodhound/skills/openhound-development/SKILL.md:8-19()`
- Sources: `plugins/bloodhound/skills/openhound-development/SKILL.md:1-41()`

### DLT (Data Load Tool)
A pythonic data loading framework utilized by OpenHound collectors for schema definition, extraction pipelines, normalization, and sink transport.
- Code pointers: `plugins/bloodhound/skills/openhound-development/SKILL.md:27-28()`
- Sources: `plugins/bloodhound/skills/openhound-development/SKILL.md:1-41()`

### BloodHound
An enterprise security graph platform illustrating active directory and Azure attack paths.
- Code pointers: `README.md:34-44()`, `README.md:119-119()`
- Sources: `README.md:1-133()`

### AzureHound
A data collector designed to enumerate Azure and Entra ID object graphs for analysis within BloodHound.
- Code pointers: `README.md:119-119()`
- Sources: `README.md:1-133()`

### LookupManager
A core architectural component in OpenHound and preprocessing pipelines that resolves entity mappings, identifiers, and cross-references during data transformation.
- Code pointers: `plugins/bloodhound/skills/openhound-development/SKILL.md:30-30()`
- Sources: `plugins/bloodhound/skills/openhound-development/SKILL.md:1-41()`

---

## Command & Control & Operating System Tradecraft

### BOF (Beacon Object File)
Compiled position-independent C object files executed in-memory by C2 agents (such as Cobalt Strike or Outflank C2) without spawning external processes.
- Code pointers: `README.md:121-121()`, `plugins/c2-outflankc2/skills/oc2-bof-script-development/SKILL.md()`
- Sources: `README.md:1-133()`

### Malleable C2
A configuration language and specification used to alter the network indicators and payload structure of C2 beacons to mimic legitimate protocols.
- Code pointers: `.claude-plugin/marketplace.json:131-136()`, `README.md:119-121()`
- Sources: `.claude-plugin/marketplace.json:1-152()`, `README.md:1-133()`

### Aggressor Script
A scripting language built on Sleep used within Cobalt Strike to automate operations, modify user interfaces, and handle event responses.
- Code pointers: `.claude-plugin/marketplace.json:131-136()`
- Sources: `.claude-plugin/marketplace.json:1-152()`

### BaseBOFTask
The version 2 (V2) base class and execution structure for authoring Outflank C2 BOF automation scripts.
- Code pointers: `plugins/c2-outflankc2/skills/oc2-bof-script-development/SKILL.md()`
- Sources: `README.md:1-133()`

### oc2_sdk_python
The Python software development kit for Outflank C2 enabling programmatic interaction, event handling, and bot automation.
- Code pointers: `plugins/c2-outflankc2/skills/oc2-bof-script-development/SKILL.md()`
- Sources: `README.md:1-133()`

### Yama
A Linux kernel security module that restricts `ptrace`-based process inspection scope to enhance process isolation.
- Code pointers: `plugins/tradecraft-linux/skills/linux-process-injection/SKILL.md:3-3()`, `plugins/tradecraft-linux/skills/linux-process-injection/SKILL.md:14-14()`
- Sources: `plugins/tradecraft-linux/skills/linux-process-injection/SKILL.md:1-43()`

### ptrace
A Linux system call facilitating process tracing, debugging, and live memory/register manipulation used in tradecraft injection models.
- Code pointers: `plugins/tradecraft-linux/skills/linux-process-injection/SKILL.md:16-16()`
- Sources: `plugins/tradecraft-linux/skills/linux-process-injection/SKILL.md:1-43()`

### Gatekeeper
macOS subsystem responsible for verifying downloaded software provenance, signatures, and notarization tickets before execution.
- Code pointers: `plugins/tradecraft-mac/skills/macos-initial-access/SKILL.md:24-24()`
- Sources: `plugins/tradecraft-mac/skills/macos-initial-access/SKILL.md:1-33()`

### Hardened Runtime
macOS security feature that restricts untrusted dynamic library loading, memory writing, and debugging capabilities on signed binaries.
- Code pointers: `plugins/tradecraft-mac/skills/macos-initial-access/SKILL.md:21-21()`
- Sources: `plugins/tradecraft-mac/skills/macos-initial-access/SKILL.md:1-33()`

### Notarization
Apple's automated cloud-based validation service that checks Developer ID-signed binaries for malware before ticket issuance.
- Code pointers: `plugins/tradecraft-mac/skills/macos-initial-access/SKILL.md:22-22()`
- Sources: `plugins/tradecraft-mac/skills/macos-initial-access/SKILL.md:1-33()`

```mermaid
graph TD
    A["LinuxProcessInjectionplugins/tradecraft-linux/skills/linux-process-injection/SKILL.md"] --> B["YamaKernelPolicy"]
    A --> C["PtraceSyscall"]
    D["MacOSInitialAccessplugins/tradecraft-mac/skills/macos-initial-access/SKILL.md"] --> E["GatekeeperCheck"]
    D --> F["HardenedRuntime"]
    D --> G["NotarizationTicket"]
```
Sources: `plugins/tradecraft-linux/skills/linux-process-injection/SKILL.md:1-43()`, `plugins/tradecraft-mac/skills/macos-initial-access/SKILL.md:1-33()`

---

## Code Review, Reporting & Quality Gates

### Ghostwriter
An operational management and reporting platform used by security teams to track assessments and compile findings.
- Code pointers: `README.md:45-56()`, `README.md:122-122()`
- Sources: `README.md:1-133()`

### SARIF (Static Analysis Results Interchange Format)
A standard JSON-based format for outputting static analysis findings, utilized across code review pipelines.
- Code pointers: `plugins/go-review/README.md()`
- Sources: `README.md:1-133()`

### CheckSpec
The structural model definition representing an individual repository validation check in the maintenance test runner.
- Code pointers: `tools/repo_maintenance/checks/check_policy.py:6-6()`, `tools/repo_maintenance/checks/check_policy.py:139-139()`
- Sources: `tools/repo_maintenance/checks/check_policy.py:1-140()`

### CheckContext
The runtime execution context passed to validation check functions, containing repository root paths and configuration state.
- Code pointers: `tools/repo_maintenance/checks/check_policy.py:6-6()`, `tools/repo_maintenance/checks/check_policy.py:29-29()`
- Sources: `tools/repo_maintenance/checks/check_policy.py:1-140()`

### Diagnostic
The result object returned by validation checks containing failure details, file paths, and diagnostic messages.
- Code pointers: `tools/repo_maintenance/checks/check_policy.py:14-16()`, `tools/repo_maintenance/checks/check_policy.py:29-30()`
- Sources: `tools/repo_maintenance/checks/check_policy.py:1-140()`

### Sandbox Mode
An operational constraint configuration applied to agents to limit file system access, network connectivity, or command execution permissions.
- Code pointers: `agents/architect.toml`, `agents/planner.toml`
- Sources: `README.md:1-133()`

### Review Cluster
Logical grouping of related files or functions evaluated together during automated multi-phase code reviews.
- Code pointers: `plugins/go-review/README.md()`
- Sources: `README.md:1-133()`

### Capability Flag
Boolean markers or metadata attributes assigned to modules or code entities denoting specific execution permissions or security risks.
- Code pointers: `plugins/go-review/README.md()`
- Sources: `README.md:1-133()`

### Finding Shard
Isolated data units representing individual vulnerabilities or issues discovered during parallelized code review and QA worker runs.
- Code pointers: `plugins/go-review/README.md()`
- Sources: `README.md:1-133()`

---

## Build, Tooling, & Maintenance Infrastructure

### just
A command runner used across the repository to execute maintenance recipes defined in `.just` files and `recipes.toml`.
- Code pointers: `tools/maintenance/just/core.just:1-12()`, `tools/maintenance/recipes.toml:1-117()`
- Sources: `tools/maintenance/just/core.just:1-61()`, `tools/maintenance/recipes.toml:1-117()`

### uv
An extremely fast Python package installer and resolver used to manage virtual environments and dependencies for repository maintenance tools.
- Code pointers: `tools/maintenance/just/core.just:5-7()`, `tools/maintenance/just/core.just:24-30()`
- Sources: `tools/maintenance/just/core.just:1-61()`

### recipes.toml
The manifest file that classifies every maintenance recipe by its network access requirements and mutation behavior.
- Code pointers: `tools/maintenance/recipes.toml:1-117()`, `tools/repo_maintenance/checks/check_policy.py:35-36()`
- Sources: `tools/maintenance/recipes.toml:1-117()`, `tools/repo_maintenance/checks/check_policy.py:1-140()`

### toolchain.toml
The version pin manifest specifying exact Python runtimes, tool versions, and dependency locks for repository maintenance infrastructure.
- Code pointers: `tools/maintenance/toolchain.toml()`, `tools/repo_maintenance/checks/check_policy.py:31-34()`
- Sources: `tools/repo_maintenance/checks/check_policy.py:1-140()`