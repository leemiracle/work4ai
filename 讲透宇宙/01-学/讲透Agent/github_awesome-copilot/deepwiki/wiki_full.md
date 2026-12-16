# Page: Overview and Architecture

# Overview and Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/README.agents.md](docs/README.agents.md)
- [docs/README.plugins.md](docs/README.plugins.md)
- [docs/README.skills.md](docs/README.skills.md)
- [eng/constants.mjs](eng/constants.mjs)
- [eng/generate-website-data.mjs](eng/generate-website-data.mjs)
- [eng/update-readme.mjs](eng/update-readme.mjs)
- [eng/yaml-parser.mjs](eng/yaml-parser.mjs)
- [extensions/external.json](extensions/external.json)
- [plugins/external.json](plugins/external.json)
- [skills/sponsor-finder/SKILL.md](skills/sponsor-finder/SKILL.md)
- [website/scripts/a11y-audit.mjs](website/scripts/a11y-audit.mjs)
- [website/src/pages/contributors.astro](website/src/pages/contributors.astro)
- [website/src/pages/extension/[id].astro](website/src/pages/extension/[id].astro)
- [website/src/pages/extensions.astro](website/src/pages/extensions.astro)
- [website/src/scripts/pages/card-render.ts](website/src/scripts/pages/card-render.ts)
- [website/src/scripts/pages/extensions-render.ts](website/src/scripts/pages/extensions-render.ts)
- [website/src/scripts/pages/extensions.ts](website/src/scripts/pages/extensions.ts)

</details>



## Purpose and Scope

The awesome-copilot repository is a community-driven content distribution platform for customizing GitHub Copilot across organizations and development teams. It provides a structured collection of customization primitives—agents, instructions, skills, hooks, workflows, and plugins—that extend Copilot's default behavior for specific technologies, workflows, and use cases [README.md:1-5]().

This page covers the high-level architecture: the content type system, build pipeline, distribution channels, and integration points. For detailed information about specific content types, see:
- Getting Started → [Getting Started](#1.1)
- Repository Structure and Content Types → [Repository Structure and Content Types](#1.2)
- Distribution and Discovery Channels → [Distribution and Discovery Channels](#1.3)

---

## Repository Architecture Overview

The repository operates as a **content-to-distribution pipeline** with three primary layers:

```mermaid
graph TB
    subgraph "Content_Layer"
        A["agents/*.agent.md<br/>Agent definitions"]
        B["instructions/*.instructions.md<br/>Instruction sets"]
        C["skills/*/SKILL.md<br/>Skill packages"]
        D["hooks/*/README.md<br/>Hook definitions"]
        E["workflows/*.md<br/>Workflow templates"]
        F["plugins/*/plugin.json<br/>Plugin manifests"]
        EX["extensions/*/extension.mjs<br/>Canvas Extensions"]
    end
    
    subgraph "Build_Layer"
        G["eng/update-readme.mjs"]
        H["eng/generate-website-data.mjs"]
        I["eng/generate-marketplace.mjs"]
    end
    
    subgraph "Distribution_Layer"
        J["README.md<br/>docs/README.*.md"]
        K["website/public/data/*.json"]
        L[".github/plugin/marketplace.json"]
    end
    
    subgraph "Consumption_Layer"
        M["GitHub.com<br/>Browse repo"]
        N["awesome-copilot.github.com<br/>Search + Filter"]
        O["Copilot CLI<br/>copilot plugin install"]
        P["VS Code<br/>Agent Picker / Canvas"]
    end
    
    A --> G
    B --> G
    C --> G
    D --> G
    E --> G
    F --> I
    EX --> I
    
    A --> H
    B --> H
    C --> H
    D --> H
    E --> H
    F --> H
    EX --> H
    
    G --> J
    H --> K
    I --> L
    
    J --> M
    K --> N
    L --> O
    K --> P
```

**Sources:** [README.md:17-27](), [docs/README.skills.md:1-5](), [docs/README.agents.md:1-3](), [.github/plugin/marketplace.json:1-12](), [AGENTS.md:5-12](), [AGENTS.md:85-97]()

---

## Content Type System

The repository provides specialized content types, each with distinct file structures and invocation semantics:

### Content Type Definitions

| Type | File Pattern | Invocation | Persistence | Bundled Assets |
|------|-------------|------------|-------------|----------------|
| **Agent** | `*.agent.md` | User selection in VS Code/CLI | Session-scoped | MCP server configs |
| **Instruction** | `*.instructions.md` | Auto-applied via `applyTo` patterns | Workspace-persistent | None |
| **Skill** | `SKILL.md` in folder | Agent discovery or `/command` | Invoked on-demand | Scripts, templates, references |
| **Hook** | `hooks.json` + scripts | Copilot session lifecycle events | Event-triggered | Bash/PowerShell scripts |
| **Workflow** | `*.md` | GitHub Actions triggers | CI/CD execution | None |
| **Plugin** | `plugin.json` | CLI/VS Code installation | Installation-scoped | Bundles of above types |
| **Extension** | `extension.mjs` | Copilot Canvas UI | Interactive Session | `assets/preview.png` |

**Sources:** [README.md:17-27](), [docs/README.skills.md:13-20](), [docs/README.instructions.md:14-17](), [AGENTS.md:5-12](), [AGENTS.md:85-97]()

### Content Type Relationships

```mermaid
graph TB
    subgraph "Atomic_Resources"
        Agent["[agents/*.agent.md]<br/>persona + tools + MCP"]
        Instruction["[instructions/*.instructions.md]<br/>file patterns + rules"]
        Skill["[skills/*/SKILL.md]<br/>SKILL.md + assets/"]
        Hook["[hooks/*/hooks.json]<br/>hooks.json + scripts"]
        Workflow["[workflows/*.md]<br/>markdown source file"]
        Extension["[extensions/*/extension.mjs]<br/>Interactive UI"]
    end
    
    subgraph "Composite_Resources"
        Plugin["[plugins/*/plugin.json]<br/>plugin.json manifest"]
        Marketplace["[.github/plugin/marketplace.json]<br/>Registry"]
    end
    
    subgraph "Runtime_Integration"
        VSCode["VS Code Chat<br/>Agent Picker"]
        CopilotCLI["Copilot CLI<br/>copilot plugin install"]
        CodingAgent["GitHub Copilot<br/>Coding Agent"]
        Canvas["Copilot Canvas UI"]
    end
    
    Agent -.->|"referenced in"| Plugin
    Skill -.->|"referenced in"| Plugin
    Hook -.->|"referenced in"| Plugin
    Instruction -.->|"referenced in"| Plugin
    Extension -.->|"referenced in"| Plugin
    
    Plugin --> Marketplace
    Marketplace --> CopilotCLI
    CopilotCLI --> VSCode
    
    Agent --> VSCode
    Agent --> CodingAgent
    
    Instruction --> VSCode
    Skill --> Agent
    Hook --> CodingAgent
    Workflow --> GitHub_Actions["GitHub Actions"]
    Extension --> Canvas
```

**Key architectural principles:**
1. **Atomic resources are self-contained** — each agent, instruction, or skill can function independently [docs/README.skills.md:3-5]().
2. **Plugins provide distribution packaging** — bundle related resources for themed workflows [docs/README.plugins.md:1-3]().
3. **Integration points are decoupled** — the same agent works in VS Code, CLI, and Coding Agent contexts [docs/README.agents.md:19-22]().

**Sources:** [README.md:19-26](), [docs/README.plugins.md:1-3](), [AGENTS.md:106-115](), [AGENTS.md:85-97]()

---

## Build and Generation Pipeline

The build system transforms markdown/JSON source files into multiple output formats optimized for different distribution channels.

### Pipeline Architecture

```mermaid
graph LR
    subgraph "Source_Files"
        AgentsMD["agents/*.agent.md"]
        SkillsMD["skills/*/SKILL.md"]
        InstructMD["instructions/*.instructions.md"]
        HooksMD["hooks/*/hooks.json"]
        WorkflowsMD["workflows/*.md"]
        PluginJSON["plugins/*/plugin.json"]
        ExtPluginJSON["extensions/*/plugin.json"]
        ExternalJSON["plugins/external.json"]
    end
    
    subgraph "Parsing_Layer"
        YAMLParser["eng/yaml-parser.mjs<br/>parseFrontmatter()"]
        SkillMeta["eng/yaml-parser.mjs<br/>parseSkillMetadata()"]
    end
    
    subgraph "Generation_Scripts"
        GenWebsite["eng/generate-website-data.mjs"]
        UpdateReadme["eng/update-readme.mjs"]
        GenMarketplace["eng/generate-marketplace.mjs"]
    end
    
    subgraph "Output_Artifacts"
        WebsiteJSON["website/public/data/*.json"]
        READMEs["README.md<br/>docs/README.*.md"]
        Marketplace[".github/plugin/marketplace.json"]
    end
    
    AgentsMD --> YAMLParser
    SkillsMD --> SkillMeta
    InstructMD --> YAMLParser
    HooksMD --> YAMLParser
    WorkflowsMD --> YAMLParser
    PluginJSON --> YAMLParser
    ExtPluginJSON --> YAMLParser
    
    YAMLParser --> GenWebsite
    SkillMeta --> GenWebsite
    YAMLParser --> UpdateReadme
    PluginJSON --> GenMarketplace
    ExtPluginJSON --> GenMarketplace
    ExternalJSON --> GenMarketplace
    
    GenWebsite --> WebsiteJSON
    UpdateReadme --> READMEs
    GenMarketplace --> Marketplace
```

**Sources:** [AGENTS.md:31-52](), [AGENTS.md:113-115](), [plugins/external.json:1-10](), [eng/generate-website-data.mjs:23-28]()

### Key Build Components

1. **README Generator (`eng/update-readme.mjs`)**: Reads resource metadata and generates the tables in the root `README.md` and the `docs/README.*.md` files [AGENTS.md:124-152]().
2. **Marketplace Generator (`eng/generate-marketplace.mjs`)**: Scans local plugin folders and merges them with `plugins/external.json` to create the final `.github/plugin/marketplace.json` used by the Copilot CLI [AGENTS.md:113-115](), [plugins/external.json:1-10]().
3. **Website Data Generator (`eng/generate-website-data.mjs`)**: Extracts metadata from all resource types to create searchable JSON files for the Astro-based website [eng/generate-website-data.mjs:3-7]().
4. **Validation Scripts**: Scripts like `npm run skill:validate` and `npm run plugin:validate` ensure frontmatter and directory structures follow the specification before merging [AGENTS.md:38-48]().

**Sources:** [AGENTS.md:31-52](), [eng/generate-website-data.mjs:3-7](), [AGENTS.md:113-115]()

---

## Distribution Channels

Content reaches users through four primary channels:

### 1. Documentation Website
**URL:** `https://awesome-copilot.github.com`
The website offers full-text search and filtering across hundreds of resources, plus a Learning Hub for guides and tutorials [README.md:7-15]().

### 2. Copilot CLI Plugin Marketplace
Users can install plugins directly using the GitHub CLI. The `awesome-copilot` marketplace is registered by default [README.md:33-46]().
```bash
copilot plugin install <plugin-name>@awesome-copilot
```
**Sources:** [README.md:33-46](), [.github/plugin/marketplace.json:1-12]()

### 3. VS Code Integration
- **Agents**: Accessible through the VS Code Chat interface or assigned in the Copilot Coding Agent [docs/README.agents.md:19-22]().
- **Instructions**: Applied automatically based on file patterns defined in `applyTo` frontmatter [docs/README.instructions.md:14-17]().
- **Plugins**: Browsable via the Extensions search view using `@agentPlugins` [docs/README.plugins.md:22-25]().
- **Canvas Extensions**: Interactive UI experiences triggered within the chat context [AGENTS.md:85-97]().

### 4. GitHub Repository
Direct browsing of the repository provides category-specific READMEs and direct links to raw resource files for manual installation [README.md:17-27]().

---

## Contributor Recognition System

The repository uses an automated contributor tracking system. Contributors are recognized for various types of contributions, including agents, instructions, skills, plugins, and code [README.md:54-58](), [.all-contributorsrc:17-38]().

| Contribution Type | Symbol | Description |
|-------------------|--------|-------------|
| **Agents** | 🎭 | Specialized agents for GitHub Copilot |
| **Instructions** | 🧭 | Custom instructions for GitHub Copilot |
| **Skills** | 🧰 | Specialized skills for GitHub Copilot |
| **Plugins** | 🎁 | Curated plugins for GitHub Copilot |
| **Prompts** | ⌨️ | Reusable prompts for GitHub Copilot |

**Sources:** [.all-contributorsrc:17-38](), [README.md:54-58](), [website/src/pages/contributors.astro:13-16]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [.github/workflows/build-website.yml](.github/workflows/build-website.yml)
- [.github/workflows/copilot-workshops-sync.lock.yml](.github/workflows/copilot-workshops-sync.lock.yml)
- [.github/workflows/copilot-workshops-sync.md](.github/workflows/copilot-workshops-sync.md)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [website/astro.config.mjs](website/astro.config.mjs)
- [website/package-lock.json](website/package-lock.json)
- [website/package.json](website/package.json)
- [website/src/components/LanguageSelect.astro](website/src/components/LanguageSelect.astro)
- [website/src/content/docs/learning-hub/agentic-workflows.md](website/src/content/docs/learning-hub/agentic-workflows.md)
- [website/src/content/docs/learning-hub/agents-and-subagents.md](website/src/content/docs/learning-hub/agents-and-subagents.md)
- [website/src/content/docs/learning-hub/automating-with-hooks.md](website/src/content/docs/learning-hub/automating-with-hooks.md)
- [website/src/content/docs/learning-hub/before-after-customization-examples.md](website/src/content/docs/learning-hub/before-after-customization-examples.md)
- [website/src/content/docs/learning-hub/building-custom-agents.md](website/src/content/docs/learning-hub/building-custom-agents.md)
- [website/src/content/docs/learning-hub/copilot-configuration-basics.md](website/src/content/docs/learning-hub/copilot-configuration-basics.md)
- [website/src/content/docs/learning-hub/creating-effective-skills.md](website/src/content/docs/learning-hub/creating-effective-skills.md)
- [website/src/content/docs/learning-hub/defining-custom-instructions.md](website/src/content/docs/learning-hub/defining-custom-instructions.md)
- [website/src/content/docs/learning-hub/github-copilot-app.md](website/src/content/docs/learning-hub/github-copilot-app.md)
- [website/src/content/docs/learning-hub/github-copilot-terminology-glossary.md](website/src/content/docs/learning-hub/github-copilot-terminology-glossary.md)
- [website/src/content/docs/learning-hub/index.md](website/src/content/docs/learning-hub/index.md)
- [website/src/content/docs/learning-hub/installing-and-using-plugins.md](website/src/content/docs/learning-hub/installing-and-using-plugins.md)
- [website/src/content/docs/learning-hub/understanding-copilot-context.md](website/src/content/docs/learning-hub/understanding-copilot-context.md)
- [website/src/content/docs/learning-hub/understanding-mcp-servers.md](website/src/content/docs/learning-hub/understanding-mcp-servers.md)
- [website/src/content/docs/learning-hub/using-automations-in-copilot-app.md](website/src/content/docs/learning-hub/using-automations-in-copilot-app.md)
- [website/src/content/docs/learning-hub/using-copilot-coding-agent.md](website/src/content/docs/learning-hub/using-copilot-coding-agent.md)
- [website/src/content/docs/learning-hub/what-are-agents-skills-instructions.md](website/src/content/docs/learning-hub/what-are-agents-skills-instructions.md)
- [website/src/content/docs/learning-hub/working-with-canvas-extensions.md](website/src/content/docs/learning-hub/working-with-canvas-extensions.md)
- [website/src/pages/contributors.astro](website/src/pages/contributors.astro)
- [website/src/styles/starlight-overrides.css](website/src/styles/starlight-overrides.css)

</details>



This page guides you through setting up the Awesome GitHub Copilot repository's customizations in your development environment. You'll learn how to install plugins, configure repository-level resources, and understand the basic usage patterns for agents, skills, instructions, and hooks.

For an overview of the repository's architecture and customization types, see [Overview and Architecture](#1). For details on how the repository is organized, see [Repository Structure and Content Types](#1.2).

---

## Prerequisites

Before using customizations from this repository, ensure you have:

- **GitHub Copilot subscription**: Active subscription with access to GitHub Copilot Chat [website/src/content/docs/learning-hub/copilot-configuration-basics.md:15-17]().
- **Supported IDE**: VS Code, VS Code Insiders, or GitHub Copilot CLI [README.md:33-46]().
- **Git** (optional): For cloning the repository if using manual installation [CONTRIBUTING.md:1-23]().

**Sources:** [README.md:1-56](), [CONTRIBUTING.md:1-23](), [website/src/content/docs/learning-hub/copilot-configuration-basics.md:15-17]()

---

## Discovering Resources

The repository provides multiple ways to discover and explore available customizations.

### Website and Documentation

The **[Documentation Website](https://awesome-copilot.github.com)** offers the primary discovery interface with:

- **Full-text search** across all resource types [README.md:6-15]().
- **Category filters** to narrow results by agents, instructions, skills, hooks, workflows, and plugins [README.md:17-28]().
- **Learning Hub** with curated guides and tutorials [README.md:13-16]().
- **Cookbook** for copy-paste-ready recipes [README.md:25-25]().

### Machine-Readable Format

For AI agents and automated tools, a structured listing is available at:
`https://awesome-copilot.github.com/llms.txt` [README.md:11-12]().

**Sources:** [README.md:6-32](), [website/astro.config.mjs:21-23]()

---

## Installation Methods

There are two primary methods to install customizations: via the plugin marketplace (recommended for ease of use) or manual file copying (for repository-specific standards).

### Installation Flow Overview

```mermaid
graph TD
    User["User"]
    Website["awesome-copilot.github.com"]
    
    subgraph "Installation Methods"
        CLIPlugins["CLI Plugin Install"]
        ManualCopy["Manual File Copy"]
    end
    
    subgraph "Installation Commands"
        MarketplaceAdd["copilot plugin marketplace add<br/>github/awesome-copilot"]
        PluginInstall["copilot plugin install<br/><plugin-name>@awesome-copilot"]
        GitClone["git clone<br/>https://github.com/github/awesome-copilot"]
    end
    
    subgraph "Configuration Locations"
        UserPlugins["~/.copilot/installed-plugins/"]
        RepoAgents[".github/agents/"]
        RepoSkills[".github/skills/"]
        RepoInstructions[".github/instructions/"]
        RepoHooks[".github/hooks/"]
    end
    
    User --> Website
    Website --> CLIPlugins
    Website --> ManualCopy
    
    CLIPlugins --> MarketplaceAdd
    MarketplaceAdd --> PluginInstall
    PluginInstall --> UserPlugins
    
    ManualCopy --> GitClone
    GitClone --> RepoAgents
    GitClone --> RepoSkills
    GitClone --> RepoInstructions
    GitClone --> RepoHooks
```

**Sources:** [README.md:33-46](), [website/src/content/docs/learning-hub/installing-and-using-plugins.md:162-183]()

### Method 1: CLI Plugin Installation (Recommended)

The **Awesome Copilot** marketplace is registered by default in recent versions of GitHub Copilot CLI and VS Code [website/src/content/docs/learning-hub/installing-and-using-plugins.md:97-101]().

#### Installing a Plugin
```bash
# Install a plugin directly
copilot plugin install <plugin-name>@awesome-copilot
```

If the marketplace is unknown, register it once [README.md:35-40]():
```bash
copilot plugin marketplace add github/awesome-copilot
copilot plugin install <plugin-name>@awesome-copilot
```

#### Browsing Available Plugins
Browse available plugins on the [website](https://awesome-copilot.github.com/plugins/) or via CLI:
```bash
copilot plugin marketplace browse awesome-copilot
```

**Sources:** [README.md:33-46](), [website/src/content/docs/learning-hub/installing-and-using-plugins.md:102-123]()

### Method 2: Manual File Installation

For project-specific standards, manually copy files to your project's `.github/` directory. Copilot CLI discovers customizations at every directory level from the working directory up to the git root [website/src/content/docs/learning-hub/copilot-configuration-basics.md:173-177]().

#### Installation Steps
1. **Clone the repository:**
   ```bash
   git clone https://github.com/github/awesome-copilot.git
   ```
2. **Copy desired files to your project:**
   ```bash
   # Copy a specific agent
   cp awesome-copilot/agents/<name>.agent.md your-repo/.github/agents/
   
   # Copy a skill folder
   cp -r awesome-copilot/skills/<name> your-repo/.github/skills/
   ```

**Sources:** [website/src/content/docs/learning-hub/copilot-configuration-basics.md:154-193]()

---

## Understanding Resource Types

The repository contains six primary resource types, each serving a distinct role in the ecosystem.

### Resource Types Overview

```mermaid
graph TD
    subgraph "Content Types"
        Agents["Agents<br/>*.agent.md"]
        Instructions["Instructions<br/>*.instructions.md"]
        Skills["Skills<br/>SKILL.md + assets"]
        Hooks["Hooks<br/>hooks.json + scripts"]
        Workflows["Workflows<br/>*.md → .lock.yml"]
        Plugins["Plugins<br/>plugin.json"]
    end
    
    subgraph "File Locations"
        AgentsDir["agents/"]
        InstructionsDir["instructions/"]
        SkillsDir["skills/"]
        HooksDir["hooks/"]
        WorkflowsDir["workflows/"]
        PluginsDir["plugins/"]
    end
    
    subgraph "Key Characteristics"
        AgentChar["Specialized personas<br/>MCP integration<br/>Tool access"]
        InstructChar["Coding standards<br/>Auto-applies via applyTo<br/>File pattern matching"]
        SkillChar["Reusable workflows<br/>Bundled assets<br/>Agent-discoverable"]
        HookChar["Lifecycle automation<br/>Event-triggered<br/>Validation gates"]
        WorkflowChar["GitHub Actions<br/>AI-powered<br/>Natural language"]
        PluginChar["Curated bundles<br/>Agents + Skills<br/>CLI installable"]
    end
    
    Agents --> AgentsDir
    Instructions --> InstructionsDir
    Skills --> SkillsDir
    Hooks --> HooksDir
    Workflows --> WorkflowsDir
    Plugins --> PluginsDir
    
    Agents -.-> AgentChar
    Instructions -.-> InstructChar
    Skills -.-> SkillChar
    Hooks -.-> HookChar
    Workflows -.-> WorkflowChar
    Plugins -.-> PluginChar
```

| Resource Type | File Pattern | Purpose |
|--------------|--------------|---------|
| **Agents** | `*.agent.md` | Specialized AI personas with MCP server integration [website/src/content/docs/learning-hub/building-custom-agents.md:28-34]() |
| **Instructions** | `*.instructions.md` | Persistent coding standards applied by file pattern [website/src/content/docs/learning-hub/copilot-configuration-basics.md:41-42]() |
| **Skills** | `*/SKILL.md` | Reusable task folders with instructions and bundled scripts [website/src/content/docs/learning-hub/installing-and-using-plugins.md:32-32]() |
| **Hooks** | `*/hooks.json` | Automated scripts triggered by lifecycle events (e.g., `preToolUse`) [website/src/content/docs/learning-hub/automating-with-hooks.md:18-21]() |
| **Workflows** | `*.md` | AI-powered GitHub Actions compiled to executable YAML [website/src/content/docs/learning-hub/agentic-workflows.md:1-10]() |
| **Plugins** | `*/plugin.json` | Bundled agents, skills, and hooks for easy distribution [website/src/content/docs/learning-hub/installing-and-using-plugins.md:21-23]() |

**Sources:** [README.md:17-28](), [website/src/content/docs/learning-hub/what-are-agents-skills-instructions.md:1-40](), [website/src/content/docs/learning-hub/installing-and-using-plugins.md:25-37]()

---

## Using Installed Resources

### Agents and Subagents
- **Primary Agent**: Selected by the user for a session [website/src/content/docs/learning-hub/building-custom-agents.md:35-36]().
- **Subagent**: Launched by the main agent for isolated tasks like research or code review [website/src/content/docs/learning-hub/agents-and-subagents.md:39-49]().
- **Invocation**: Use `@agent-name` in chat or assign a GitHub issue to the Copilot coding agent [website/src/content/docs/learning-hub/building-custom-agents.md:35-36]().

### MCP Servers
Agents use **Model Context Protocol (MCP)** to access external tools like databases or APIs [website/src/content/docs/learning-hub/understanding-mcp-servers.md:18-21]().
- **Configuration**: Managed in `.mcp.json`, `.github/mcp.json`, or `.vscode/mcp.json` [website/src/content/docs/learning-hub/understanding-mcp-servers.md:64-71]().
- **Installation**: Use `/mcp install` or `/mcp registry` in the CLI for guided setup [website/src/content/docs/learning-hub/understanding-mcp-servers.md:95-103]().

### Hooks
Hooks execute synchronously during agent sessions [website/src/content/docs/learning-hub/automating-with-hooks.md:28-29]().
- **Common Events**: `sessionStart`, `preToolUse`, `postToolUse`, `agentStop` [website/src/content/docs/learning-hub/automating-with-hooks.md:86-102]().
- **Context Injection**: `sessionStart` and `userPromptSubmitted` hooks can inject `additionalContext` into the model prompt [website/src/content/docs/learning-hub/automating-with-hooks.md:105-141]().

---

## Verifying Installation

### Verification Flow

```mermaid
graph LR
    subgraph "Verification Actions"
        OpenChat["Open Copilot Chat"]
        TypeAt["Type @"]
        TypeSlash["Type /"]
        OpenFile["Open Matching File"]
        ListPlugins["copilot plugin list"]
    end
    
    subgraph "Expected Results"
        AgentList["Custom agents appear<br/>in autocomplete"]
        SkillList["Custom skills appear<br/>in command list"]
        InstructActive["Instructions auto-apply<br/>to matching files"]
        PluginInfo["Installed plugins listed<br/>with version info"]
    end
    
    OpenChat --> TypeAt
    OpenChat --> TypeSlash
    TypeAt --> AgentList
    TypeSlash --> SkillList
    OpenFile --> InstructActive
    ListPlugins --> PluginInfo
```

**Sources:** [website/src/content/docs/learning-hub/installing-and-using-plugins.md:188-200](), [website/src/content/docs/learning-hub/copilot-configuration-basics.md:54-63]()

---

## Contributing

### Contributor Workflow
1. **Fork** and create a branch from `staged`.
2. **Create resource** using engineering scripts [package.json:15-17]():
   - `npm run skill:create`
   - `npm run plugin:create`
3. **Validate** content quality [package.json:14-16]():
   - `npm run skill:validate`
   - `npm run plugin:validate`
4. **Build**: `npm run build` to update READMEs and generate `marketplace.json` [package.json:9-9]().

### Contributor Recognition
The project uses the `all-contributors` system to track contributions across various types including agents, skills, and code [.all-contributorsrc:17-38]().
- **Add yourself**: `npm run contributors:add` [package.json:10-10]().
- **Generate list**: `npm run contributors:generate` [package.json:12-12]().

**Sources:** [package.json:7-24](), [.all-contributorsrc:1-47](), [website/src/pages/contributors.astro:1-12]()

---

# Page: Repository Structure and Content Types

# Repository Structure and Content Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CODEOWNERS](CODEOWNERS)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/README.agents.md](docs/README.agents.md)
- [docs/README.plugins.md](docs/README.plugins.md)
- [docs/README.skills.md](docs/README.skills.md)
- [eng/constants.mjs](eng/constants.mjs)
- [eng/generate-website-data.mjs](eng/generate-website-data.mjs)
- [eng/update-readme.mjs](eng/update-readme.mjs)
- [eng/yaml-parser.mjs](eng/yaml-parser.mjs)
- [extensions/external.json](extensions/external.json)
- [plugins/external.json](plugins/external.json)
- [skills/sponsor-finder/SKILL.md](skills/sponsor-finder/SKILL.md)
- [website/public/images/learning-hub/copilot-cli-for-beginners/00/auth-device-flow.png](website/public/images/learning-hub/copilot-cli-for-beginners/00/auth-device-flow.png)
- [website/public/images/learning-hub/copilot-cli-for-beginners/00/chapter-header.png](website/public/images/learning-hub/copilot-cli-for-beginners/00/chapter-header.png)
- [website/public/images/learning-hub/copilot-cli-for-beginners/00/copilot-trust.png](website/public/images/learning-hub/copilot-cli-for-beginners/00/copilot-trust.png)
- [website/public/images/learning-hub/copilot-cli-for-beginners/00/hello-demo.gif](website/public/images/learning-hub/copilot-cli-for-beginners/00/hello-demo.gif)
- [website/public/images/learning-hub/copilot-cli-for-beginners/01/chapter-header.png](website/public/images/learning-hub/copilot-cli-for-beginners/01/chapter-header.png)
- [website/public/images/learning-hub/copilot-cli-for-beginners/01/code-review-demo.gif](website/public/images/learning-hub/copilot-cli-for-beginners/01/code-review-demo.gif)
- [website/public/images/learning-hub/copilot-cli-for-beginners/01/explain-code-demo.gif](website/public/images/learning-hub/copilot-cli-for-beginners/01/explain-code-demo.gif)
- [website/scripts/a11y-audit.mjs](website/scripts/a11y-audit.mjs)
- [website/src/pages/contributors.astro](website/src/pages/contributors.astro)
- [website/src/pages/extension/[id].astro](website/src/pages/extension/[id].astro)
- [website/src/pages/extensions.astro](website/src/pages/extensions.astro)
- [website/src/scripts/pages/card-render.ts](website/src/scripts/pages/card-render.ts)
- [website/src/scripts/pages/extensions-render.ts](website/src/scripts/pages/extensions-render.ts)
- [website/src/scripts/pages/extensions.ts](website/src/scripts/pages/extensions.ts)

</details>



This page documents the physical organization of the `awesome-copilot` repository, explaining how each content type is stored, named, and structured on disk. It covers the six primary content types (Agents, Instructions, Skills, Hooks, Workflows, Plugins), their file formats and conventions, the supporting infrastructure (documentation, build scripts, website), and how these pieces interconnect through generation pipelines and distribution channels.

---

## Repository Root Structure

The repository follows a flat, resource-type-based organization where each content type occupies a top-level directory.

```
awesome-copilot/
├── agents/                    # Custom agent definitions (*.agent.md)
├── instructions/              # Custom instructions (*.instructions.md)
├── skills/                    # Skill folders (*/SKILL.md + assets)
├── hooks/                     # Hook definitions (*/hooks.json + scripts)
├── workflows/                 # Agentic workflow sources (*.md)
├── plugins/                   # Plugin bundles (*/plugin.json bundles)
├── extensions/                # Canvas extensions (*/extension.mjs)
├── cookbook/                  # Copy-paste-ready recipes
├── docs/                      # Generated category READMEs
├── website/                   # Astro documentation site
├── eng/                       # Build scripts and utilities
├── .github/                   # GitHub Actions, plugin marketplace
├── README.md                  # Main repository documentation (generated)
└── .all-contributorsrc        # Contributor tracking configuration
```

**Sources:** [AGENTS.md:14-27](), [eng/constants.mjs:13-21](), [README.md:17-25]()

---

## Directory Structure Diagram

This diagram maps the physical directory structure to the automated build scripts that process them.

```mermaid
graph TB
    subgraph "Content_Directories"
        ["agents/"] -- "*.agent.md" --> Agents
        ["instructions/"] -- "*.instructions.md" --> Instructions
        ["skills/"] -- "*/SKILL.md" --> Skills
        ["hooks/"] -- "*/hooks.json" --> Hooks
        ["workflows/"] -- "*.md" --> Workflows
        ["plugins/"] -- "*/plugin.json" --> Plugins
        ["extensions/"] -- "extension.mjs" --> Extensions
    end
    
    subgraph "Supporting_Infrastructure"
        Docs["docs/"]
        Website["website/"]
        WebsitePublic["website/public/data/"]
        Eng["eng/"]
        GitHub[".github/"]
    end
    
    subgraph "Build_Scripts"
        UpdateReadme["update-readme.mjs"]
        GenWebData["generate-website-data.mjs"]
        GenMarketplace["generate-marketplace.mjs"]
    end
    
    Agents --> UpdateReadme
    Instructions --> UpdateReadme
    Skills --> UpdateReadme
    Hooks --> UpdateReadme
    Workflows --> UpdateReadme
    Plugins --> UpdateReadme
    
    Agents --> GenWebData
    Instructions --> GenWebData
    Skills --> GenWebData
    Hooks --> GenWebData
    Workflows --> GenWebData
    Plugins --> GenWebData
    Extensions --> GenWebData
    
    Plugins --> GenMarketplace
    Extensions --> GenMarketplace
    
    UpdateReadme --> Docs
    UpdateReadme --> README.md
    GenWebData --> WebsitePublic
    GenMarketplace --> GitHub
```

**Sources:** [AGENTS.md:14-27](), [eng/generate-website-data.mjs:9-29](), [AGENTS.md:30-53]()

---

## Content Type 1: Agents

### File Structure
Agents are individual markdown files in the `agents/` directory with the `.agent.md` extension [AGENTS.md:18]().

### File Format
Each agent file contains YAML frontmatter extracted by `parseFrontmatter` [eng/yaml-parser.mjs:24-27]().

```markdown
---
name: "agent-identifier"
description: 'Agent description'
model: "gpt-4o"
tools: ['codebase', 'terminalCommand']
mcp-servers:
  server-name:
    type: 'local'
    command: 'npx'
    args: ['@mcp/server']
---
# Agent Persona and Instructions
```

**Key Fields:**
- `name`: Agent identifier (string) [AGENTS.md:107]().
- `description`: Human-readable summary (required) [AGENTS.md:62]().
- `model`: Recommended LLM model (e.g., `gpt-4o`) [AGENTS.md:65]().
- `tools`: Array of permitted tools [AGENTS.md:64]().

**Sources:** [AGENTS.md:60-66](), [eng/yaml-parser.mjs:64-80](), [docs/README.agents.md:24-33]()

---

## Content Type 2: Instructions

### File Structure
Instructions are stored in the `instructions/` directory with the `.instructions.md` extension [AGENTS.md:19]().

### File Format
Instruction files use YAML frontmatter to define application logic via `applyTo` patterns [AGENTS.md:70]().

```markdown
---
description: 'Instruction description'
applyTo: '**.js, **.ts'
---
# Coding Standards
```

**Key Fields:**
- `description`: Purpose of the instruction [AGENTS.md:69]().
- `applyTo`: Comma-separated glob patterns for file matching [AGENTS.md:70]().

**Sources:** [AGENTS.md:67-72](), [docs/README.instructions.md:14-17](), [eng/generate-website-data.mjs:243-255]()

---

## Content Type 3: Skills

### Directory Structure
Skills are **directories** in `skills/`, each containing a mandatory `SKILL.md` and optional assets [docs/README.skills.md:3]().

### SKILL.md Format
The `SKILL.md` follows the [Agent Skills specification](https://agentskills.io/specification) [docs/README.skills.md:15]().

**Key Fields:**
- `name`: Lowercase identifier matching the folder name [AGENTS.md:76]().
- `description`: Human-readable summary (10-1024 chars) [AGENTS.md:77]().

**Sources:** [AGENTS.md:73-82](), [docs/README.skills.md:1-5](), [eng/yaml-parser.mjs:127-178]()

### Skill Asset Bundling Pattern

```mermaid
graph TB
    SkillDir["skills/skill-folder/"]
    SkillMD["SKILL.md"]
    Assets["assets/"]
    Scripts["scripts/"]
    Refs["references/"]
    
    SkillDir --> SkillMD
    SkillDir --> Assets
    SkillDir --> Scripts
    SkillDir --> Refs
    
    SkillMD -- "references" --> Scripts
    SkillMD -- "references" --> Refs
    
    GHCLI["gh skills install"]
    SkillDir --> GHCLI
```

**Sources:** [docs/README.skills.md:12-26](), [eng/yaml-parser.mjs:146-166]()

---

## Content Type 4: Hooks

### Directory Structure
Hooks are folders in `hooks/` containing a `README.md` (metadata) and `hooks.json` (logic) [AGENTS.md:98-103]().

### hooks.json Format
Defines deterministic automation for session events like `sessionStart` or `preToolUse` [AGENTS.md:106]().

```json
{
  "hooks": {
    "sessionStart": { "bash": "./init.sh" },
    "preToolUse": { "bash": "./guard.sh" }
  }
}
```

**Sources:** [AGENTS.md:84-95](), [eng/generate-website-data.mjs:133-194](), [eng/yaml-parser.mjs:185-215]()

---

## Content Type 5: Workflows

### File Structure
Workflows are standalone markdown files in `workflows/` [AGENTS.md:22]().

### Workflow Source Format (.md)
Uses YAML frontmatter to define the `gh-aw` execution model [AGENTS.md:113]().

```markdown
---
name: "Workflow Name"
description: 'Workflow description'
on: { schedule: [{ cron: '0 0 * * *' }] }
permissions: { contents: 'write' }
safe-outputs: []
---
# Instructions
```

**Sources:** [AGENTS.md:96-105](), [eng/generate-website-data.mjs:199-249]()

---

## Content Type 6: Plugins

### Directory Structure
Plugins are folders in `plugins/` containing a `.github/plugin/plugin.json` manifest [AGENTS.md:121-122]().

### plugin.json Format
Bundles related agents and skills into a single installable package [docs/README.plugins.md:3]().

```json
{
  "name": "plugin-name",
  "description": "Description",
  "version": "1.0.0",
  "agents": ["./agents"],
  "skills": ["./skills"]
}
```

**Sources:** [AGENTS.md:106-115](), [.github/plugin/marketplace.json:1-12](), [docs/README.plugins.md:1-25]()

### Plugin Bundling Pattern

```mermaid
graph TB
    PluginDir["plugins/my-plugin/"]
    Manifest[".github/plugin/plugin.json"]
    LocalAgents["agents/"]
    LocalSkills["skills/"]
    
    PluginDir --> Manifest
    PluginDir --> LocalAgents
    PluginDir --> LocalSkills
    
    GenMarketplace["generate-marketplace.mjs"]
    MarketplaceJSON[".github/plugin/marketplace.json"]
    ExternalJSON["plugins/external.json"]
    
    Manifest --> GenMarketplace
    ExternalJSON --> GenMarketplace
    GenMarketplace --> MarketplaceJSON
```

**Sources:** [AGENTS.md:113-115](), [plugins/external.json:1-12](), [.github/plugin/marketplace.json:1-12]()

---

## Content Type 7: Canvas Extensions

### Directory Structure
Extensions live in `extensions/` and require an `extension.mjs` entry point [AGENTS.md:87]().

### Metadata and Assets
Metadata must reside at `.github/plugin/plugin.json` within the extension folder [AGENTS.md:88]().
- `logo`: Must be exactly `"assets/preview.png"` [AGENTS.md:91]().
- `extensions`: Must be `"."` in the source manifest [AGENTS.md:92]().

**Sources:** [AGENTS.md:85-97](), [eng/generate-website-data.mjs:38-46]()

---

## Data Generation Pipeline

The build system processes these content types into structured JSON for the website.

| Script | Function | Input | Output |
|--------|----------|-------|--------|
| `yaml-parser.mjs` | `parseFrontmatter` | Markdown Files | JS Object [eng/yaml-parser.mjs:24]() |
| `yaml-parser.mjs` | `parseSkillMetadata` | Skill Folders | Skill Metadata [eng/yaml-parser.mjs:127]() |
| `generate-website-data.mjs` | `generateAgentsData` | `agents/` | `website/public/data/agents.json` [eng/generate-website-data.mjs:183]() |
| `generate-website-data.mjs` | `generateHooksData` | `hooks/` | `website/public/data/hooks.json` [eng/generate-website-data.mjs:133]() |

**Sources:** [eng/generate-website-data.mjs:1-35](), [eng/yaml-parser.mjs:1-27]()

---

# Page: Distribution and Discovery Channels

# Distribution and Discovery Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/README.agents.md](docs/README.agents.md)
- [docs/README.plugins.md](docs/README.plugins.md)
- [docs/README.skills.md](docs/README.skills.md)
- [plugins/external.json](plugins/external.json)
- [skills/sponsor-finder/SKILL.md](skills/sponsor-finder/SKILL.md)
- [website/src/pages/contributors.astro](website/src/pages/contributors.astro)
- [website/src/pages/llms.txt.ts](website/src/pages/llms.txt.ts)
- [website/src/scripts/pages/agents.ts](website/src/scripts/pages/agents.ts)
- [website/src/scripts/pages/instructions.ts](website/src/scripts/pages/instructions.ts)
- [website/src/scripts/pages/plugins.ts](website/src/scripts/pages/plugins.ts)
- [website/src/scripts/pages/skills.ts](website/src/scripts/pages/skills.ts)
- [website/src/scripts/utils.ts](website/src/scripts/utils.ts)

</details>



This document describes how users discover and consume resources (agents, instructions, skills, hooks, workflows, plugins) from the `awesome-copilot` repository through multiple channels. Each channel serves different user needs and consumption patterns.

---

## Overview of Distribution Channels

The `awesome-copilot` repository distributes resources through four primary channels, each generated from the same source files but optimized for different access patterns:

| Channel | Primary Use Case | Access Method | Generated Artifacts |
|---------|------------------|---------------|-------------------|
| **Documentation Website** | Search, browse, preview | Browser at `awesome-copilot.github.com` | JSON data files, static HTML pages, search index |
| **Plugin Marketplace** | CLI installation | `copilot plugin install <name>@awesome-copilot` | `.github/plugin/marketplace.json` |
| **GitHub Repository** | Direct file access, contribution | Browse `github.com/github/awesome-copilot` | `README.md`, `docs/README.*.md` |
| **llms.txt Endpoint** | AI agent consumption | `GET /llms.txt` | Structured text listing with links |

**Sources:** [README.md:1-52](), [package.json:9-23]()

---

## Website Discovery System

### Website Architecture

The documentation website uses Astro with the Starlight theme. The site is fully static with client-side search and filtering powered by JSON data generated by `eng/generate-website-data.mjs`.

```mermaid
graph TB
    subgraph "Source Files"
        AgentFiles["agents/*.agent.md"]
        InstructionFiles["instructions/*.instructions.md"]
        SkillFiles["skills/*/SKILL.md"]
        HookFiles["hooks/*/README.md"]
        WorkflowFiles["workflows/*.md"]
        PluginFiles["plugins/*/plugin.json"]
    end
    
    subgraph "Build Pipeline"
        GenWebsiteData["generate-website-data.mjs<br/>eng/generate-website-data.mjs"]
        UpdateReadme["update-readme.mjs<br/>eng/update-readme.mjs"]
    end
    
    subgraph "Generated Data"
        AgentsJSON["website/public/data/agents.json"]
        InstructionsJSON["website/public/data/instructions.json"]
        SkillsJSON["website/public/data/skills.json"]
        HooksJSON["website/public/data/hooks.json"]
        WorkflowsJSON["website/public/data/workflows.json"]
        PluginsJSON["website/public/data/plugins.json"]
        Manifest["website/public/data/manifest.json"]
    end
    
    subgraph "Website Pages"
        IndexPage["website/src/pages/index.astro"]
        AgentsPage["website/src/pages/agents.astro"]
        SkillsPage["website/src/pages/skills.astro"]
        WorkflowsPage["website/src/pages/workflows.astro"]
        ContributorsPage["website/src/pages/contributors.astro"]
    end
    
    AgentFiles & InstructionFiles & SkillFiles & HookFiles & WorkflowFiles & PluginFiles --> GenWebsiteData
    GenWebsiteData --> AgentsJSON & InstructionsJSON & SkillsJSON & HooksJSON & WorkflowsJSON & PluginsJSON & Manifest
    
    Manifest --> IndexPage
    AgentsJSON --> AgentsPage
    SkillsJSON --> SkillsPage
    WorkflowsJSON --> WorkflowsPage
```

**Sources:** [package.json:20-23](), [website/src/scripts/utils.ts:86-101](), [website/src/scripts/pages/agents.ts:60-64]()

### Resource Interaction and Installation

The website provides interactive elements to consume resources directly. For skills, it supports generating install commands or downloading zip bundles. For agents, it generates deep-links to VS Code.

```mermaid
graph LR
    subgraph "Web UI Logic"
        UI_Utils["website/src/scripts/utils.ts"]
        UI_Agents["website/src/scripts/pages/agents.ts"]
        UI_Skills["website/src/scripts/pages/skills.ts"]
    end

    subgraph "Action Functions"
        getVSCodeInstallUrl["getVSCodeInstallUrl()"]
        downloadZipBundle["downloadZipBundle()"]
        copyInstallCommand["copyInstallCommand()"]
    end

    subgraph "External Targets"
        VSCode["VS Code (chat-agent://scheme)"]
        LocalFS["Local File System (.zip)"]
        Clipboard["System Clipboard (gh skills install)"]
    end

    UI_Agents -- "triggers" --> getVSCodeInstallUrl
    UI_Skills -- "triggers" --> downloadZipBundle
    UI_Skills -- "triggers" --> copyInstallCommand

    getVSCodeInstallUrl -- "deep link" --> VSCode
    downloadZipBundle -- "blob" --> LocalFS
    copyInstallCommand -- "text" --> Clipboard
```

**Sources:** [website/src/scripts/utils.ts:217-233](), [website/src/scripts/pages/skills.ts:54-65](), [website/src/scripts/pages/skills.ts:67-95]()

---

## Plugin Marketplace System

The plugin marketplace enables one-command installation of curated resource bundles through the Copilot CLI.

### Marketplace Structure

The marketplace is defined in `.github/plugin/marketplace.json`. It aggregates both local plugins (stored in the `plugins/` directory) and external plugins defined in `plugins/external.json`.

| Field | Description | Source |
|-------|-------------|--------|
| `name` | The marketplace identifier (`awesome-copilot`) | [.github/plugin/marketplace.json:2]() |
| `plugins` | Array of plugin definitions | [.github/plugin/marketplace.json:11]() |
| `source` | Pointer to the plugin code (GitHub repo, ref, path) | [.github/plugin/marketplace.json:45-49]() |

**Sources:** [.github/plugin/marketplace.json:1-120](), [plugins/external.json:1-30]()

### Discovery via CLI

Users can browse and install plugins using the GitHub CLI or Copilot CLI:
1. **Marketplace Registration**: `copilot plugin marketplace add github/awesome-copilot` [README.md:38]()
2. **Installation**: `copilot plugin install <name>@awesome-copilot` [README.md:32]()
3. **Skill Installation**: `gh skills install github/awesome-copilot <skill-name>` [docs/README.skills.md:24]()

---

## GitHub Repository Access

The repository provides direct access to markdown files and auto-generated READMEs for manual discovery.

### Documentation Aggregation

The `docs/` directory contains auto-generated README files that aggregate metadata for each resource type:
*   **Agents**: [docs/README.agents.md]()
*   **Skills**: [docs/README.skills.md]()
*   **Plugins**: [docs/README.plugins.md]()

**Sources:** [README.md:19-24]()

### Contributor Recognition

The project uses `all-contributors` to recognize community members.

*   **Registry**: `.all-contributorsrc` tracks contributors and their contribution types (e.g., `agents`, `skills`, `code`).
*   **Display**: Contributors are displayed in a grid on both `README.md` and the website's `contributors.astro` page.

**Sources:** [.all-contributorsrc:1-47](), [website/src/pages/contributors.astro:12-57](), [README.md:52-80]()

---

## AI Discovery via llms.txt

For AI agents (like Copilot itself or other LLM-based tools), the repository provides an `llms.txt` file at the website root.

*   **Implementation**: Generated via `website/src/pages/llms.txt.ts`.
*   **Content**: A machine-readable structured text listing of all agents, instructions, and skills.
*   **Purpose**: Allows agents to programmatically discover and ingest the instructions provided in this repository.

**Sources:** [README.md:11](), [.gitignore:11-22]()

---

## Consumption Summary Table

| Tool | Discovery Method | Command/Action |
|------|------------------|----------------|
| **Copilot CLI** | Marketplace | `copilot plugin install <name>@awesome-copilot` |
| **GitHub CLI** | Repository | `gh skills install github/awesome-copilot <skill>` |
| **VS Code** | Web/Deep Link | Click "Install in VS Code" on website |
| **VS Code** | Extensions View | Search `@agentPlugins` |
| **AI Agents** | llms.txt | `GET /llms.txt` |

**Sources:** [README.md:29-41](), [docs/README.skills.md:22-26](), [docs/README.plugins.md:18-25](), [website/src/scripts/utils.ts:217-233]()

---

# Page: Custom Agents

# Custom Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [docs/README.agents.md](docs/README.agents.md)
- [docs/README.plugins.md](docs/README.plugins.md)
- [docs/README.skills.md](docs/README.skills.md)
- [plugins/external.json](plugins/external.json)
- [skills/sponsor-finder/SKILL.md](skills/sponsor-finder/SKILL.md)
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

</details>



## Purpose and Scope

Custom agents enable GitHub Copilot to act as specialized personas with domain-specific knowledge and tool access. Agents are defined as markdown files with YAML frontmatter that specify the agent's capabilities, personality, and integration with Model Context Protocol (MCP) servers. This system allows users and organizations to "specialize" their Copilot coding agent (CCA) through simple file-based configuration. [docs/README.agents.md:1-3]()

For information about reusable task workflows that agents can invoke, see [Agent Skills](#3). For persistent coding standards that apply automatically, see [Custom Instructions](#4).

Sources: [docs/README.agents.md:1-3](), [website/src/content/docs/learning-hub/agents-and-subagents.md:21-23](), [website/src/content/docs/learning-hub/building-custom-agents.md:21-25]()

---

## Agent Architecture and File Format

### Agent File Structure

Agents are defined in `*.agent.md` files typically stored in the `.github/agents/` directory. Each file contains YAML frontmatter followed by markdown instructions that shape the agent's behavior. [website/src/content/docs/learning-hub/building-custom-agents.md:28-33]()

```mermaid
graph TB
    AgentFile["agents/*.agent.md"]
    Frontmatter["YAML Frontmatter"]
    Instructions["Markdown Instructions"]
    
    AgentFile --> Frontmatter
    AgentFile --> Instructions
    
    Frontmatter --> name["name: agent-identifier"]
    Frontmatter --> description["description: agent purpose"]
    Frontmatter --> model["model: Claude Sonnet 4"]
    Frontmatter --> tools["tools: [read, edit, search, terminal, ...]"]
    Frontmatter --> reasoningEffort["reasoningEffort: high"]
    
    Instructions --> mission["Mission statement"]
    Instructions --> workflow["Core workflow steps"]
    Instructions --> bestPractices["Best practices & rules"]
```

**Diagram: Agent File Structure with Frontmatter Fields and Content Sections**

Sources: [docs/README.agents.md:1-23](), [website/src/content/docs/learning-hub/copilot-configuration-basics.md:154-171](), [website/src/content/docs/learning-hub/building-custom-agents.md:55-86]()

### Frontmatter Schema

| Field | Type | Description | Required |
|-------|------|-------------|----------|
| `name` | string | Human-readable display name for the agent. | Recommended |
| `description` | string | Clear summary shown in the agent picker. | ✅ Yes |
| `model` | string | Preferred AI model (e.g., `Claude Sonnet 4`). | Recommended |
| `tools` | array | Built-in tools (e.g., `codebase`, `terminal`) or MCP server names. | Recommended |
| `reasoningEffort`| string | Override reasoning level (`low`, `medium`, `high`). | Optional |
| `user-invocable`| boolean| Whether the agent appears in the UI picker (default: true). | Optional |

Sources: [website/src/content/docs/learning-hub/building-custom-agents.md:59-86](), [website/src/content/docs/learning-hub/agents-and-subagents.md:88-94]()

---

## MCP Server Integration

### Model Context Protocol Overview

MCP (Model Context Protocol) is an open standard for connecting AI assistants to external data sources and tools. An MCP server is a lightweight process that exposes capabilities—called **tools**—that Copilot can invoke during a conversation. [website/src/content/docs/learning-hub/understanding-mcp-servers.md:23-26]()

```mermaid
graph LR
    Agent["*.agent.md"]
    MCPConfig["mcp.json"]
    MCPServer["MCP Server Process"]
    Tools["MCP Tools"]
    
    Agent -->|"declares tools: []"| Tools
    Agent -.->|"references server in"| MCPConfig
    MCPConfig -->|"launches via command"| MCPServer
    MCPServer -->|"exposes"| Tools
    
    Tools --> codebase["codebase (built-in)"]
    Tools --> terminal["terminal (built-in)"]
    Tools --> postgres["postgres (MCP)"]
    Tools --> docker["docker (MCP)"]
```

**Diagram: Agent-MCP Server Integration Flow**

Sources: [website/src/content/docs/learning-hub/understanding-mcp-servers.md:27-38](), [docs/README.agents.md:14-17]()

### MCP Server Configuration

MCP servers are configured per-workspace. The CLI discovers definitions from `.mcp.json`, `.github/mcp.json`, or `.vscode/mcp.json`. [website/src/content/docs/learning-hub/understanding-mcp-servers.md:62-72]()

#### Configuration Example

MCP configuration allows defining the executable command, arguments, and environment variables:

```json
{
  "servers": {
    "postgres": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-postgres"],
      "env": {
        "DATABASE_URL": "postgresql://user:pass@localhost:5432/mydb"
      }
    }
  }
}
```

Sources: [website/src/content/docs/learning-hub/understanding-mcp-servers.md:75-93]()

---

## Agent Installation and Activation

### Installation Methods

```mermaid
graph TB
    User["User/Developer"]
    WebsiteUI["awesome-copilot website"]
    VSCodeURL["vscode:chat-agent/install URL"]
    AgentFile["*.agent.md file"]
    PluginCLI["copilot plugin install"]
    
    VSCode["VS Code / VS Code Insiders"]
    AgentPicker["Agent Picker UI"]
    CCA["Copilot Coding Agent"]
    
    User -->|"browse"| WebsiteUI
    User -->|"download"| AgentFile
    User -->|"CLI command"| PluginCLI
    
    WebsiteUI -->|"click Install button"| VSCodeURL
    VSCodeURL -->|"deep link"| VSCode
    
    AgentFile -->|"add to .github/agents/"| VSCode
    PluginCLI -->|"installs to"| VSCode
    
    VSCode -->|"activate in"| AgentPicker
    VSCode -->|"assign to"| CCA
```

**Diagram: Agent Installation and Activation Workflow**

Sources: [docs/README.agents.md:9-22](), [website/src/content/docs/learning-hub/installing-and-using-plugins.md:185-199]()

### Installation Options

- **One-Click Install**: Use the install badges on the website which trigger deep links like `vscode:chat-agent/install?url=...`. [docs/README.agents.md:26-30]()
- **Manual Download**: Download the `*.agent.md` file and place it in `.github/agents/`. [docs/README.agents.md:12]()
- **Plugins**: Install curated sets of agents via CLI using `copilot plugin install <name>@awesome-copilot`. [website/src/content/docs/learning-hub/installing-and-using-plugins.md:191-193]()

### Activation Contexts

1. **VS Code Chat Interface**: Select the agent from the picker in the chat sidebar. [docs/README.agents.md:20]()
2. **Copilot Coding Agent (CCA)**: Assign the agent as the specialized persona for autonomous coding tasks. [docs/README.agents.md:3]()
3. **Copilot CLI**: Use the `/agent` command or `/fleet` for orchestrated multi-agent workflows. [website/src/content/docs/learning-hub/agents-and-subagents.md:112-118]()

---

## Building Custom Agents

### Creation Workflow

1. **Define Persona**: Determine the expertise and tone (e.g., "Security Reviewer"). [website/src/content/docs/learning-hub/building-custom-agents.md:63-68]()
2. **Select Tools**: Choose built-in tools like `codebase` or `edit`, or external MCP servers. [website/src/content/docs/learning-hub/building-custom-agents.md:88-98]()
3. **Author Instructions**: Write clear markdown guidance covering Mission, Expertise, and Output Formats. [website/src/content/docs/learning-hub/building-custom-agents.md:100-141]()
4. **Deploy**: Store the file in `.github/agents/` for repository-wide access. [website/src/content/docs/learning-hub/building-custom-agents.md:41]()

### Subagents and Orchestration

Agents can launch **subagents**—temporary workers for narrower tasks—to parallelize work or isolate context. This is enabled by adding the `agent` tool and listing allowed agents in the frontmatter. [website/src/content/docs/learning-hub/agents-and-subagents.md:68-80]()

```yaml
tools: ['agent']
agents: ['Planner', 'Implementer', 'Reviewer']
```

Sources: [website/src/content/docs/learning-hub/agents-and-subagents.md:21-49](), [website/src/content/docs/learning-hub/building-custom-agents.md:21-41]()

---

## Example Agents

The repository showcases several specialized agents:

- **.NET Self Learning Architect**: Designs .NET 6+ systems and captures project memory. [docs/README.agents.md:26]()
- **Accessibility Expert**: Expert in WCAG 2.1/2.2, inclusive UX, and a11y testing. [docs/README.agents.md:28]()
- **ADR Generator**: Expert in creating Architectural Decision Records optimized for AI and humans. [docs/README.agents.md:30]()
- **Ai Readiness Reporter**: Produces static HTML dashboards at `reports/index.html` after assessing repo readiness. [docs/README.agents.md:33]()
- **Terraform Expert**: Infrastructure specialist with security-first defaults for Azure. [website/src/content/docs/learning-hub/building-custom-agents.md:151-166]()

Sources: [docs/README.agents.md:24-35](), [website/src/content/docs/learning-hub/building-custom-agents.md:143-166]()

---

## Related Documentation

- [Agent Architecture and Definition](#2.1) — Detailed file structure and frontmatter schema.
- [MCP Server Integration](#2.2) — Configuration and tool patterns.
- [Agent Installation and Activation](#2.3) — Workflows for VS Code and CLI.
- [Building Custom Agents](#2.4) — Step-by-step authoring guide.
- [Example Agents](#2.5) — Deep dive into featured agents.

---

# Page: Agent Architecture and Definition

# Agent Architecture and Definition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [eng/constants.mjs](eng/constants.mjs)
- [eng/generate-website-data.mjs](eng/generate-website-data.mjs)
- [eng/update-readme.mjs](eng/update-readme.mjs)
- [eng/yaml-parser.mjs](eng/yaml-parser.mjs)
- [extensions/external.json](extensions/external.json)
- [instructions/agents.instructions.md](instructions/agents.instructions.md)
- [website/scripts/a11y-audit.mjs](website/scripts/a11y-audit.mjs)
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
- [website/src/pages/extension/[id].astro](website/src/pages/extension/[id].astro)
- [website/src/pages/extensions.astro](website/src/pages/extensions.astro)
- [website/src/scripts/pages/card-render.ts](website/src/scripts/pages/card-render.ts)
- [website/src/scripts/pages/extensions-render.ts](website/src/scripts/pages/extensions-render.ts)
- [website/src/scripts/pages/extensions.ts](website/src/scripts/pages/extensions.ts)

</details>



This document describes the technical architecture of custom agents in the `awesome-copilot` repository, covering the file format specification, frontmatter schema, tool integration patterns, and discovery mechanisms. Agents act as specialized GitHub Copilot personas with tool access and MCP integration. [website/src/content/docs/learning-hub/copilot-configuration-basics.md:43-44]()

## Agent File Format

Agents are defined as Markdown files with the `.agent.md` extension. [AGENTS.md:18-18](). Each agent file combines YAML frontmatter for structured metadata with Markdown content for behavioral instructions. [AGENTS.md:58-60]().

### File Structure and Naming

- **Extension**: Must use the `*.agent.md` extension. [AGENTS.md:60-60]().
- **Naming**: File names should be lowercase with words separated by hyphens (e.g., `react-performance-expert.agent.md`). [CONTRIBUTING.md:95-95]().
- **Location**: In this repository, agents are stored in the `agents/` directory. [AGENTS.md:18-18](). In a user workspace, they are typically stored in `.github/agents/`. [website/src/content/docs/learning-hub/building-custom-agents.md:41-41]()

**Sources**: [AGENTS.md:18-60](), [CONTRIBUTING.md:94-95](), [website/src/content/docs/learning-hub/building-custom-agents.md:41-41]()

### Agent File Anatomy

```mermaid
graph TB
    subgraph AgentFile["*.agent.md File"]
        Frontmatter["YAML Frontmatter<br/>(Metadata)"]
        Separator1["---"]
        Body["Markdown Body<br/>(Instructions)"]
    end
    
    Frontmatter --> Separator1
    Separator1 --> Body
    
    subgraph FrontmatterFields["Frontmatter Fields"]
        Name["name: string"]
        Desc["description: string"]
        Model["model: string (optional)"]
        Tools["tools: string[] (optional)"]
        Effort["reasoningEffort: 'low' | 'medium' | 'high'"]
        Handoffs["handoffs: array (optional)"]
    end
    
    Frontmatter --> FrontmatterFields
    
    subgraph BodyContent["Markdown Body Content"]
        Persona["# Persona Definition"]
        Mission["## Mission / Goal"]
        Rules["## Rules / Guardrails"]
    end
    
    Body --> BodyContent
```

**Sources**: [CONTRIBUTING.md:100-129](), [AGENTS.md:60-66](), [website/src/content/docs/learning-hub/building-custom-agents.md:55-86]()

## Frontmatter Schema

The YAML frontmatter section defines the agent's identity and capabilities.

### Required Fields

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | The human-readable name of the agent. [CONTRIBUTING.md:107-107](). |
| `description` | string | A brief summary of the agent's purpose (wrapped in single quotes). [AGENTS.md:62-62](). |

### Optional Fields

| Field | Type | Description |
|-------|------|-------------|
| `model` | string | Preferred AI model (e.g., "Claude Sonnet 4"). [website/src/content/docs/learning-hub/building-custom-agents.md:74-74](). |
| `reasoningEffort` | string | Override reasoning effort level (`low`, `medium`, `high`). [website/src/content/docs/learning-hub/building-custom-agents.md:75-76](). |
| `tools` | string[] | Array of tools the agent can use (e.g., `codebase`, `terminal`). [website/src/content/docs/learning-hub/building-custom-agents.md:88-97](). |
| `mcp-servers` | object | Inline MCP server configuration for tool access. [eng/generate-website-data.mjs:219-221]() |
| `handoffs` | array | Defines transition points to other agents. [eng/generate-website-data.mjs:215-218]() |

**Sources**: [AGENTS.md:60-66](), [CONTRIBUTING.md:100-108](), [website/src/content/docs/learning-hub/building-custom-agents.md:59-86](), [eng/generate-website-data.mjs:200-221]()

## Tool Integration Architecture

The `tools` field in the frontmatter determines the agent's capabilities. Agents can access built-in tools or tools provided via the Model Context Protocol (MCP). [website/src/content/docs/learning-hub/understanding-mcp-servers.md:25-32]()

### Tool Discovery and Resolution

```mermaid
graph TB
    subgraph CodeEntitySpace["Code Entity Space"]
        Frontmatter["YAML Frontmatter"]
        ToolsArray["tools: string[]"]
        MCPServers["mcp-servers: object"]
        MCPConfig[".mcp.json"]
    end

    subgraph NaturalLanguageSpace["Natural Language Space"]
        Intent["User Prompt: 'Deploy this infrastructure'"]
        Persona["Agent Persona: 'Terraform Expert'"]
    end

    Intent --> Persona
    Persona --> ToolsArray
    ToolsArray --> BuiltIn["Built-in: 'codebase', 'terminal', 'edit'"]
    ToolsArray --> MCPTools["MCP: 'postgres', 'docker'"]
    
    MCPServers --> MCPTools
    MCPConfig --> MCPTools
```

**Sources**: [website/src/content/docs/learning-hub/building-custom-agents.md:88-98](), [website/src/content/docs/learning-hub/understanding-mcp-servers.md:40-70](), [eng/yaml-parser.mjs:98-120]()

## Markdown Body: Behavioral Instructions

The Markdown body following the frontmatter defines the agent's persona and expertise. [CONTRIBUTING.md:97-97](). This content is used to ground the agent's responses.

### Content Guidelines
- **Persona**: Define a clear identity and area of expertise. [CONTRIBUTING.md:97-97]().
- **Approach**: Describe how the agent helps users and its communication style. [CONTRIBUTING.md:118-121]().
- **Guardrails**: Include specific constraints or limitations. [CONTRIBUTING.md:126-127]().

**Sources**: [CONTRIBUTING.md:110-129](), [website/src/content/docs/learning-hub/building-custom-agents.md:100-141]()

## Discovery and Invocation

Agents in the `awesome-copilot` repository are discovered and used through several channels:

### IDE Integration (VS Code)
Agents are accessible through the VS Code Chat interface. Users can install them by adding the `*.agent.md` file to their repository. [website/src/content/docs/learning-hub/building-custom-agents.md:35-41]()

### Data Generation Pipeline
The build system extracts metadata from agent files to power the discovery website and marketplace.

```mermaid
graph LR
    subgraph DiscoveryFlow["Discovery Flow"]
        AgentFile["agents/expert.agent.md"]
        Parser["eng/yaml-parser.mjs"]
        GenScript["eng/generate-website-data.mjs"]
        Marketplace["marketplace.json"]
        WebData["website/public/data/agents.json"]
    end

    AgentFile --> Parser
    Parser --> GenScript
    GenScript --> Marketplace
    GenScript --> WebData
```

**Sources**: [eng/generate-website-data.mjs:1-7](), [eng/generate-website-data.mjs:183-238](), [eng/yaml-parser.mjs:64-80]()

### Marketplace and Plugins
Agents are often bundled into **Plugins** for easier distribution. The `marketplace.json` file, generated by `npm run build`, contains metadata for all discoverable agents and plugins. [AGENTS.md:122-128]()

**Sources**: [AGENTS.md:120-129](), [website/src/content/docs/learning-hub/installing-and-using-plugins.md:25-38]()

## Summary of Configuration

| Resource | Primary Identifier | Key Metadata Fields |
|----------|-------------------|---------------------|
| **Agent** | `*.agent.md` | `name`, `description`, `model`, `tools`, `handoffs` |
| **Plugin** | `plugin.json` | `name`, `version`, `agents`, `skills`, `commands` |

**Sources**: [AGENTS.md:60-66](), [AGENTS.md:120-126](), [eng/yaml-parser.mjs:64-80]()

---

# Page: MCP Server Integration

# MCP Server Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [.vscode/settings.json](.vscode/settings.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [agents/terminal-helper.agent.md](agents/terminal-helper.agent.md)
- [docs/README.agents.md](docs/README.agents.md)
- [docs/README.plugins.md](docs/README.plugins.md)
- [docs/README.skills.md](docs/README.skills.md)
- [instructions/tailwind-v4-vite.instructions.md](instructions/tailwind-v4-vite.instructions.md)
- [plugins/external.json](plugins/external.json)
- [skills/sponsor-finder/SKILL.md](skills/sponsor-finder/SKILL.md)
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

</details>



This page explains how custom agents integrate with Model Context Protocol (MCP) servers to access external tools, databases, APIs, and services. MCP integration extends agents beyond GitHub Copilot's built-in capabilities, enabling specialized workflows like infrastructure management, database operations, and domain-specific analysis.

---

## What is MCP Integration?

The **Model Context Protocol (MCP)** is an open standard for connecting AI assistants to external data sources and tools. An MCP server is a lightweight process that exposes capabilities—called **tools**—that Copilot can invoke during a conversation [website/src/content/docs/learning-hub/understanding-mcp-servers.md:23-26]().

Think of MCP servers as bridges between GitHub Copilot and external systems like PostgreSQL, Docker, Sentry, or Figma [website/src/content/docs/learning-hub/understanding-mcp-servers.md:29-61]().

**Key Integration Characteristics**:
- **Open Protocol**: Works across various AI tools, not just GitHub Copilot [website/src/content/docs/learning-hub/understanding-mcp-servers.md:35]().
- **Local or Remote**: Servers can run locally on your machine, in a container, or as a remote service [website/src/content/docs/learning-hub/understanding-mcp-servers.md:36]().
- **Tool-Based**: Each server exposes one or more tools with defined inputs and outputs [website/src/content/docs/learning-hub/understanding-mcp-servers.md:37]().

Sources: [website/src/content/docs/learning-hub/understanding-mcp-servers.md:23-61]()

---

## Configuration Architecture

MCP integration uses a hierarchical configuration system. GitHub Copilot CLI discovers server definitions from several locations, loaded in order of precedence [website/src/content/docs/learning-hub/understanding-mcp-servers.md:64-71]().

### Configuration Precedence Table

| File | Scope | Notes |
|------|-------|-------|
| `.mcp.json` | Repository root | Preferred for repo-shared configuration [website/src/content/docs/learning-hub/understanding-mcp-servers.md:68]() |
| `.github/mcp.json` | Repository `.github/` | Auto-loaded workspace config (v1.0.61+) [website/src/content/docs/learning-hub/understanding-mcp-servers.md:69]() |
| `.vscode/mcp.json` | VS Code workspace | VS Code–compatible workspace config [website/src/content/docs/learning-hub/understanding-mcp-servers.md:70]() |
| `devcontainer.json` | Dev container | Available when running inside a container [website/src/content/docs/learning-hub/understanding-mcp-servers.md:71]() |

### System Data Flow

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserPrompt["User Prompt<br/>'Check container logs'"]
        Agent["Custom Agent<br/>(.agent.md)"]
    end

    subgraph "Code Entity Space"
        MCPConfig[".vscode/mcp.json"]
        CLI["Copilot CLI / IDE"]
        MCPServer["MCP Server Process"]
        Tool["MCP Tool<br/>(e.g. docker/inspect_logs)"]
    end

    UserPrompt --> Agent
    Agent -->|"frontmatter tools: ['docker/*']"| CLI
    CLI -->|"reads"| MCPConfig
    MCPConfig -->|"spawns command"| MCPServer
    MCPServer -->|"exposes"| Tool
    CLI -->|"invokes"| Tool
```

**Bridge: Natural Language Intent to MCP Tool Execution**

Sources: [website/src/content/docs/learning-hub/understanding-mcp-servers.md:62-92](), [website/src/content/docs/learning-hub/building-custom-agents.md:88-98]()

---

## Configuring MCP Servers

### The `mcp.json` Format
The configuration defines the executable command, arguments, and environment variables required to run the server [website/src/content/docs/learning-hub/understanding-mcp-servers.md:113-124]().

```json
{
  "servers": {
    "postgres": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-postgres"],
      "env": {
        "DATABASE_URL": "postgresql://user:pass@localhost:5432/mydb"
      }
    },
    "filesystem": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-filesystem", "./docs"],
      "deferTools": false
    }
  }
}
```

### Key Configuration Fields
- **`command`**: The executable to run (e.g., `npx`, `python`, `docker`) [website/src/content/docs/learning-hub/understanding-mcp-servers.md:115]().
- **`args`**: Arguments passed to the command. Most are distributed via npm and run with `npx -y` [website/src/content/docs/learning-hub/understanding-mcp-servers.md:117]().
- **`env`**: Environment variables for connection strings or API keys [website/src/content/docs/learning-hub/understanding-mcp-servers.md:119]().
- **`type`**: For remote servers, specify `http` or `sse` (defaults to `http` if omitted) [website/src/content/docs/learning-hub/understanding-mcp-servers.md:121]().
- **`deferTools`**: (v1.0.63+) When `false`, tools are always available and never hidden by tool search noise reduction [website/src/content/docs/learning-hub/understanding-mcp-servers.md:123]().

Sources: [website/src/content/docs/learning-hub/understanding-mcp-servers.md:75-124]()

---

## Advanced Management and Security

### Registry and Installation
Instead of manual JSON editing, the Copilot CLI provides a guided installation flow via the `/mcp registry` command (v1.0.64+) [website/src/content/docs/learning-hub/understanding-mcp-servers.md:97-103](). Users can also install specific servers by name using `/mcp install <name>` [website/src/content/docs/learning-hub/understanding-mcp-servers.md:105-109]().

### Server RPCs
GitHub Copilot CLI exposes **server RPCs** (Remote Procedure Calls) that allow MCP servers or scripts to manage the registry programmatically [website/src/content/docs/learning-hub/understanding-mcp-servers.md:135-148]().

| RPC | Description |
|-----|-------------|
| `mcp.config.list` | List all registered persistent MCP servers [website/src/content/docs/learning-hub/understanding-mcp-servers.md:143]() |
| `mcp.config.add` | Add a new server to persistent configuration [website/src/content/docs/learning-hub/understanding-mcp-servers.md:144]() |
| `mcp.config.update` | Update an existing registered server [website/src/content/docs/learning-hub/understanding-mcp-servers.md:145]() |
| `mcp.config.remove` | Remove a server from configuration [website/src/content/docs/learning-hub/understanding-mcp-servers.md:146]() |

### Security and Trust
Workspace MCP servers are loaded **only after folder trust is confirmed** [website/src/content/docs/learning-hub/understanding-mcp-servers.md:73](). This prevents malicious configurations in untrusted repositories from executing code on the user's machine [website/src/content/docs/learning-hub/understanding-mcp-servers.md:73]().

Sources: [website/src/content/docs/learning-hub/understanding-mcp-servers.md:73-148]()

---

## Real-World Examples

### Terraform and Infrastructure
Agents like the Terraform Expert integrate with MCP to manage cloud resources. The MCP server can query registries and manage workspaces [website/src/content/docs/learning-hub/understanding-mcp-servers.md:58]().

### Docker and Containers
A Docker MCP server allows an agent to manage containers, inspect logs, and deploy services directly from the chat interface [website/src/content/docs/learning-hub/understanding-mcp-servers.md:58]().

### Filesystem Access
Controlled access to specific directories can be granted via the `@modelcontextprotocol/server-filesystem` [website/src/content/docs/learning-hub/understanding-mcp-servers.md:87-90]().

```mermaid
sequenceDiagram
    participant Agent as Agent (.agent.md)
    participant CLI as Copilot CLI
    participant FS as Filesystem MCP Server
    
    Agent->>CLI: Tool Call: filesystem/read_file(path: "./docs/README.md")
    CLI->>FS: JSON-RPC: read_file
    FS->>FS: Access Check (allowed paths)
    FS-->>CLI: File Content
    CLI-->>Agent: Observation
```

**Bridge: Agent Logic to Secure Filesystem Access**

Sources: [website/src/content/docs/learning-hub/understanding-mcp-servers.md:53-61](), [website/src/content/docs/learning-hub/understanding-mcp-servers.md:87-92]()

---

# Page: Agent Installation and Activation

# Agent Installation and Activation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [website/src/scripts/pages/agents.ts](website/src/scripts/pages/agents.ts)
- [website/src/scripts/pages/instructions.ts](website/src/scripts/pages/instructions.ts)
- [website/src/scripts/pages/plugins.ts](website/src/scripts/pages/plugins.ts)
- [website/src/scripts/pages/skills.ts](website/src/scripts/pages/skills.ts)
- [website/src/scripts/utils.ts](website/src/scripts/utils.ts)

</details>



This document provides a technical guide to installing custom agents, configuring their required Model Context Protocol (MCP) servers, and activating them across various development contexts including VS Code, Copilot CLI, and GitHub Issues.

---

## Configuration Hierarchy

GitHub Copilot uses a hierarchical configuration system where settings at different levels can override each other. Understanding this hierarchy is critical for proper agent activation.

| Level | Location | Scope |
|-------|----------|-------|
| **Organisation** | GitHub.com settings | Enforces policies and shared agents across all repos in an org. [website/src/content/docs/learning-hub/copilot-configuration-basics.md:48-52]() |
| **Repository** | `.github/` | Team-wide customizations shared via version control. [website/src/content/docs/learning-hub/copilot-configuration-basics.md:36-46]() |
| **User** | IDE Settings | Personal preferences that travel with your IDE profile. [website/src/content/docs/learning-hub/copilot-configuration-basics.md:25-34]() |

**Precedence Order:** Organisation > Repository > User. [website/src/content/docs/learning-hub/copilot-configuration-basics.md:54-62]()

In monorepos, Copilot discovers customizations at every directory level from the working directory up to the git root, allowing for nested `.github/` configurations. [website/src/content/docs/learning-hub/copilot-configuration-basics.md:173-191]()

---

## Installation Methods

### 1. VS Code One-Click Installation
The repository and website provide automated installation badges. These utilize custom URL schemes to trigger the IDE's internal installation logic.

**Implementation Detail:**
The `getVSCodeInstallUrl` function in `website/src/scripts/utils.ts` constructs these links. It maps resource types to specific VS Code schemes.

[website/src/scripts/utils.ts:217-233]()
```typescript
export function getVSCodeInstallUrl(
  type: string,
  filePath: string,
  insiders = false
): string | null {
  const config = VSCODE_INSTALL_CONFIG[type];
  if (!config) return null;
  if (!isSafeRepoFilePath(filePath)) return null;

  const rawUrl = `${REPO_BASE_URL}/${filePath}`;
  const vscodeScheme = insiders ? "vscode-insiders" : "vscode";
  const innerUrl = `${vscodeScheme}:${
    config.scheme
  }/install?url=${encodeURIComponent(rawUrl)}`;

  return `${config.baseUrl}?url=${encodeURIComponent(innerUrl)}`;
}
```

### 2. Marketplace Installation (CLI)
For the Copilot CLI, agents are typically distributed via **Plugins**. Plugins bundle agents, skills, and MCP configurations into a single unit. [website/src/content/docs/learning-hub/installing-and-using-plugins.md:20-23]()

**Installation Command:**
```bash
copilot plugin install <plugin-name>@awesome-copilot
```
[website/src/scripts/pages/skills.ts:54-55]() shows the `gh skills install` variant which follows a similar pattern using `REPO_IDENTIFIER` (`github/awesome-copilot`).

### 3. Manual Repository Installation
Agents can be manually added to a project by placing `.agent.md` files in the `.github/agents/` directory. [website/src/content/docs/learning-hub/copilot-configuration-basics.md:152-162]()

---

## Activation Contexts

### IDE Agent Picker (VS Code)
Once an agent is installed (either via plugin or local file), it is activated in the Chat interface by typing the `@` symbol. This triggers the agent picker. [website/src/content/docs/learning-hub/agents-and-subagents.md:64-67]()

### Copilot Coding Agent (CCA)
The Copilot Coding Agent is an autonomous worker that operates on GitHub Issues.

**Activation via Assignment:**
1. Navigate to a GitHub Issue.
2. Assign the issue to **Copilot** (it appears as an assignee option). [website/src/content/docs/learning-hub/using-copilot-coding-agent.md:118-120]()
3. Use the agents panel on GitHub.com to select a custom agent persona. [website/src/content/docs/learning-hub/using-copilot-coding-agent.md:148-150]()

**Activation via Comment:**
Mentioning the agent in an issue comment triggers it with specific instructions:
```text
@copilot use the api-architect agent to implement this API endpoint
```
[website/src/content/docs/learning-hub/using-copilot-coding-agent.md:151-155]()

### Copilot CLI /Fleet
In the CLI, the `/fleet` command acts as an orchestrator that can launch background subagents to decompose and execute complex tasks. [website/src/content/docs/learning-hub/agents-and-subagents.md:112-114]()

---

## Technical Data Flow: Agent & MCP Activation

The following diagram illustrates how the system transitions from a Natural Language request to Code Entity execution by activating agents and their associated MCP tools.

```mermaid
sequenceDiagram
    participant User as "User (NL Space)"
    participant Picker as "Agent Picker / @-mention"
    participant AgentFile as "Agent Definition (.agent.md)"
    participant MCPConfig as "MCP Config (.mcp.json)"
    participant MCPProc as "MCP Server Process (Code Space)"

    User->>Picker: Selects @terraform-expert
    Picker->>AgentFile: Loads Frontmatter (name, tools, model)
    AgentFile->>MCPConfig: Resolves Server Requirements
    MCPConfig->>MCPProc: Spawns process (e.g., npx @modelcontextprotocol/server-terraform)
    Note over MCPProc: Code Entity Space
    MCPProc-->>AgentFile: Registers Tools (e.g., plan, apply)
    AgentFile-->>User: "Ready to assist with Terraform"
```
Sources: [website/src/content/docs/learning-hub/understanding-mcp-servers.md:23-33](), [website/src/content/docs/learning-hub/building-custom-agents.md:61-68](), [website/src/content/docs/learning-hub/using-copilot-coding-agent.md:159-166]()

---

## MCP Server Setup

MCP servers provide the "tools" that agents use to interact with the real world (filesystems, databases, APIs). [website/src/content/docs/learning-hub/understanding-mcp-servers.md:18-21]()

### Discovery Locations
The CLI and IDE look for MCP configurations in these locations (in order):
1. `.mcp.json` (Repository root)
2. `.github/mcp.json` (Auto-loaded workspace config)
3. `.vscode/mcp.json` (VS Code workspace)
4. `devcontainer.json` (Container environment)
[website/src/content/docs/learning-hub/understanding-mcp-servers.md:64-71]()

### Installation via CLI
Users can install MCP servers interactively using the registry:
```bash
/mcp registry
/mcp install @modelcontextprotocol/server-postgres
```
[website/src/content/docs/learning-hub/understanding-mcp-servers.md:97-108]()

### Programmatic Registration (RPC)
For plugin developers, the system exposes RPCs to manage the MCP registry without manual file editing.

| RPC | Action |
|-----|--------|
| `mcp.config.add` | Adds a new server to persistent config |
| `mcp.config.list` | Lists registered servers |
| `mcp.config.update` | Updates an existing registered server |
| `mcp.config.remove` | Deletes a server from config |

[website/src/content/docs/learning-hub/understanding-mcp-servers.md:135-148]()

---

## Automation via Hooks

Hooks are deterministic scripts triggered by agent lifecycle events. They are defined in `.github/hooks/*.json`. [website/src/content/docs/learning-hub/automating-with-hooks.md:23-33]()

### Lifecycle Event Flow

This diagram bridges the agent session lifecycle (NL interaction) to the execution of specific automation scripts (Code entities).

```mermaid
flowchart TD
    SessionStart["sessionStart (NL Session Init)"]
    UserPrompt["userPromptSubmitted (NL Input)"]
    PreTool["preToolUse (Guardrail)"]
    ToolExec["Tool Execution (Code Entity)"]
    PostTool["postToolUse (Automation)"]
    SessionEnd["sessionEnd (Cleanup)"]

    SessionStart -->|"Inject additionalContext"| UserPrompt
    UserPrompt -->|"additionalContext v1.0.65+"| PreTool
    PreTool -->|"Approve or deny"| ToolExec
    ToolExec --> PostTool
    PostTool -->|"Lint/Format"| SessionEnd
```
Sources: [website/src/content/docs/learning-hub/automating-with-hooks.md:86-101](), [website/src/content/docs/learning-hub/automating-with-hooks.md:105-107](), [website/src/content/docs/learning-hub/automating-with-hooks.md:121-125]()

### Hook Configuration Example
[website/src/content/docs/learning-hub/automating-with-hooks.md:68-82]()
```json
{
  "version": 1,
  "hooks": {
    "postToolUse": [
      {
        "type": "command",
        "bash": "npx prettier --write .",
        "cwd": ".",
        "timeoutSec": 30
      }
    ]
  }
}
```

---

## Summary of Installation Steps

1.  **Discovery**: Find agents or plugins in the `awesome-copilot` directory, website, or marketplace. [website/src/content/docs/learning-hub/installing-and-using-plugins.md:98-102]()
2.  **Installation**:
    *   **VS Code**: Use the "Install" badge or `@agentPlugins` search. [website/src/content/docs/learning-hub/installing-and-using-plugins.md:125-129]()
    *   **CLI**: Run `copilot plugin install`. [website/src/content/docs/learning-hub/installing-and-using-plugins.md:187-193]()
3.  **Environment Setup**: Define bootstrap steps in `.github/copilot-setup-steps.yml` for autonomous Coding Agent sessions. [website/src/content/docs/learning-hub/using-copilot-coding-agent.md:54-67]()
4.  **Activation**: Invoke via `@agent` in chat, `/fleet` in CLI, or assign to a GitHub issue. [website/src/content/docs/learning-hub/using-copilot-coding-agent.md:112-120]()

Sources:
- `website/src/content/docs/learning-hub/copilot-configuration-basics.md`
- `website/src/content/docs/learning-hub/installing-and-using-plugins.md`
- `website/src/content/docs/learning-hub/understanding-mcp-servers.md`
- `website/src/content/docs/learning-hub/using-copilot-coding-agent.md`
- `website/src/content/docs/learning-hub/automating-with-hooks.md`
- `website/src/content/docs/learning-hub/building-custom-agents.md`
- `website/src/content/docs/learning-hub/agents-and-subagents.md`
- `website/src/scripts/utils.ts`
- `website/src/scripts/pages/skills.ts`

---

# Page: Building Custom Agents

# Building Custom Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/gem-skill-creator.agent.md](agents/gem-skill-creator.agent.md)
- [instructions/agent-skills.instructions.md](instructions/agent-skills.instructions.md)
- [skills/cli-mastery/SKILL.md](skills/cli-mastery/SKILL.md)
- [skills/cli-mastery/references/final-exam.md](skills/cli-mastery/references/final-exam.md)
- [skills/cli-mastery/references/module-1-slash-commands.md](skills/cli-mastery/references/module-1-slash-commands.md)
- [skills/cli-mastery/references/module-2-keyboard-shortcuts.md](skills/cli-mastery/references/module-2-keyboard-shortcuts.md)
- [skills/cli-mastery/references/module-3-modes.md](skills/cli-mastery/references/module-3-modes.md)
- [skills/cli-mastery/references/module-4-agents.md](skills/cli-mastery/references/module-4-agents.md)
- [skills/cli-mastery/references/module-5-skills.md](skills/cli-mastery/references/module-5-skills.md)
- [skills/cli-mastery/references/module-6-mcp.md](skills/cli-mastery/references/module-6-mcp.md)
- [skills/cli-mastery/references/module-7-advanced.md](skills/cli-mastery/references/module-7-advanced.md)
- [skills/cli-mastery/references/module-8-configuration.md](skills/cli-mastery/references/module-8-configuration.md)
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

</details>



This page provides a technical guide for creating custom GitHub Copilot agents—specialized configuration files that define personas, tool access, and behavioral guardrails for specific workflows. Custom agents extend Copilot's capabilities by configuring model behavior, MCP server integrations, and domain-specific instructions.

## Agent File Structure

Custom agents are Markdown files with a `.agent.md` extension stored in the `agents/` directory or `.github/agents/` for repository-specific sharing [website/src/content/docs/learning-hub/copilot-configuration-basics.md:159-162](). Each agent file consists of YAML frontmatter defining metadata and configuration, followed by Markdown instructions that define the agent's behavior [website/src/content/docs/learning-hub/building-custom-agents.md:55-58]().

### File Naming Convention

- Use descriptive, lowercase filenames with words separated by hyphens.
- Must use the `.agent.md` extension [website/src/content/docs/learning-hub/building-custom-agents.md:28-28]().

Example structure:
```
.github/agents/
├── terraform-expert.agent.md
├── release-manager.agent.md
└── api-design-reviewer.agent.md
```

Sources: [website/src/content/docs/learning-hub/building-custom-agents.md:28-41](), [website/src/content/docs/learning-hub/copilot-configuration-basics.md:159-162]()

---

## Frontmatter Schema

The YAML frontmatter controls how Copilot discovers, displays, and executes the agent.

### Required and Recommended Fields

| Field | Type | Requirement | Description |
|-------|------|-------------|-------------|
| `description` | string | **Required** | A clear summary of what the agent does. Used for discovery in the agent picker [website/src/content/docs/learning-hub/building-custom-agents.md:72-72](). |
| `name` | string | Recommended | A human-readable display name for the agent [website/src/content/docs/learning-hub/building-custom-agents.md:70-70](). |
| `model` | string | Recommended | Specifies the preferred AI model (e.g., "Claude Sonnet 4") [website/src/content/docs/learning-hub/building-custom-agents.md:74-74](). |
| `tools` | array | Recommended | List of built-in tools (e.g., `codebase`, `terminal`, `edit`) or MCP tools [website/src/content/docs/learning-hub/building-custom-agents.md:88-98](). |
| `reasoningEffort` | string | Optional | (v1.0.66+) Override effort level: `low`, `medium`, or `high` [website/src/content/docs/learning-hub/building-custom-agents.md:76-76](). |

### Subagent and Visibility Configuration
- **`user-invocable`**: Set to `false` for subagents that should only be launched by other agents [website/src/content/docs/learning-hub/agents-and-subagents.md:89-89]().
- **`disable-model-invocation`**: Prevents an agent from being used as a subagent unless explicitly allowed [website/src/content/docs/learning-hub/agents-and-subagents.md:94-94]().
- **`mode`**: Can be set to `subagent` for internal workers [agents/gem-skill-creator.agent.md:7-7]().
- **`hidden`**: Set to `true` to hide the agent from the primary UI picker [agents/gem-skill-creator.agent.md:8-8]().

Sources: [website/src/content/docs/learning-hub/building-custom-agents.md:59-98](), [website/src/content/docs/learning-hub/agents-and-subagents.md:84-95](), [agents/gem-skill-creator.agent.md:1-9]()

---

## Frontmatter Configuration Diagram

This diagram bridges the Natural Language Space (YAML definitions) to the Code Entity Space (system configurations).

```mermaid
graph TB
    subgraph "Natural Language Space (Markdown File)"
        AgentFile["*.agent.md"]
        Frontmatter["YAML Frontmatter"]
        Body["Markdown Instructions"]
    end

    subgraph "Code Entity Space (System Config)"
        NameField["name: Display Name"]
        DescField["description: Required Summary"]
        ModelField["model: Model Selection"]
        EffortField["reasoningEffort: low | medium | high"]
        ToolsList["tools: [codebase, terminal, edit, github]"]
        SubagentCtrl["user-invocable: boolean"]
    end

    AgentFile --> Frontmatter
    AgentFile --> Body
    
    Frontmatter --> NameField
    Frontmatter --> DescField
    Frontmatter --> ModelField
    Frontmatter --> EffortField
    Frontmatter --> ToolsList
    Frontmatter --> SubagentCtrl

    ToolsList -.-> BuiltIn["Built-in: codebase, terminal, edit, github, fetch"]
    ToolsList -.-> MCP["MCP Tools: e.g., postgres, docker"]
```

Sources: [website/src/content/docs/learning-hub/building-custom-agents.md:59-98](), [website/src/content/docs/learning-hub/agents-and-subagents.md:68-81](), [website/src/content/docs/learning-hub/understanding-mcp-servers.md:44-61]()

---

## Writing Agent Instructions

The Markdown body defines the agent's persona, expertise, and operational constraints. It supports up to 30,000 characters [website/src/content/docs/learning-hub/using-copilot-coding-agent.md:159-160]().

### Recommended Instruction Structure

1.  **Role/Persona**: Define the agent's identity and tone [website/src/content/docs/learning-hub/building-custom-agents.md:112-115]().
2.  **Expertise**: List specific knowledge domains (e.g., RESTful patterns, OWASP) [website/src/content/docs/learning-hub/building-custom-agents.md:116-123]().
3.  **Workflow/Checklist**: Define a step-by-step process for the agent to follow [website/src/content/docs/learning-hub/building-custom-agents.md:124-134]().
4.  **Output Format**: Specify how findings should be presented (e.g., using emojis for severity) [website/src/content/docs/learning-hub/building-custom-agents.md:135-141]().

### Example Agent Body

```markdown
# API Design Reviewer

You are an expert API designer who reviews endpoints and contracts.

## Your Expertise
- RESTful API design patterns
- OpenAPI/Swagger specification

## Review Checklist
1. **Naming**: Verify endpoints use plural nouns.
2. **HTTP Methods**: Confirm correct verb usage.

## Output Format
- 🔴 **Breaking**: Breaking changes.
- 🟡 **Warning**: Pattern improvements.
```

Sources: [website/src/content/docs/learning-hub/building-custom-agents.md:102-141](), [website/src/content/docs/learning-hub/using-copilot-coding-agent.md:159-171]()

---

## Agent Workflow Execution Diagram

This diagram visualizes how the system processes an agent request, linking the configuration to the execution environment.

```mermaid
graph TD
    subgraph "Initialization"
        Trigger["User /fleet or @mention"]
        Load["Load .agent.md from .github/agents/"]
        Parse["Parse YAML Frontmatter"]
    end

    subgraph "Execution Context"
        Model["AI Model Selection (model field)"]
        Tools["Tool Allowlist (tools field)"]
        MCP["MCP Server Registry (mcp.json)"]
    end

    subgraph "Operations"
        Step1["Analyze Codebase (codebase tool)"]
        Step2["Invoke Tools (terminal/edit/fetch)"]
        Step3["Apply Markdown Instructions"]
    end

    Trigger --> Load
    Load --> Parse
    Parse --> Model
    Parse --> Tools
    Tools --> MCP
    
    Model --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Output["PR / Response / Fleet Summary"]
```

Sources: [website/src/content/docs/learning-hub/using-copilot-coding-agent.md:25-41](), [website/src/content/docs/learning-hub/understanding-mcp-servers.md:29-32](), [website/src/content/docs/learning-hub/agents-and-subagents.md:25-37](), [website/src/content/docs/learning-hub/building-custom-agents.md:88-98]()

---

## Best Practices for Agent Design

### Persona and Scope
- **Domain Expertise**: Create agents with deep knowledge of specific technologies like Terraform or Azure [website/src/content/docs/learning-hub/building-custom-agents.md:145-166]().
- **Focused Working Style**: Unlike passive instructions, agents shape how Copilot communicates throughout a session [website/src/content/docs/learning-hub/building-custom-agents.md:22-22]().

### Tool Integration
- **Leverage MCP**: Use Model Context Protocol (MCP) servers to give agents access to external systems like PostgreSQL or Docker [website/src/content/docs/learning-hub/understanding-mcp-servers.md:53-61]().
- **Built-in Tools**: Use `codebase` for search, `terminal` for shell commands, `edit` for file modifications, and `github` for PR/Issue management [website/src/content/docs/learning-hub/building-custom-agents.md:90-96]().

### Subagent Orchestration
- **Delegation**: Use the `agent` tool in frontmatter to allow a primary agent to launch worker subagents for isolated tasks [website/src/content/docs/learning-hub/agents-and-subagents.md:68-81]().
- **Context Isolation**: Subagents reduce context pressure by focusing on one piece of work with a narrower prompt [website/src/content/docs/learning-hub/agents-and-subagents.md:43-49]().

Sources: [website/src/content/docs/learning-hub/building-custom-agents.md:22-54](), [website/src/content/docs/learning-hub/understanding-mcp-servers.md:19-61](), [website/src/content/docs/learning-hub/agents-and-subagents.md:21-49]()

---

## Distribution and Deployment

Custom agents can be distributed in two primary ways:
1.  **Repository-Level**: Place `.agent.md` files in `.github/agents/` for shared team use [website/src/content/docs/learning-hub/copilot-configuration-basics.md:159-162]().
2.  **Plugins**: Bundle agents into a plugin using a `plugin.json` manifest to allow installation via the Copilot CLI marketplace [website/src/content/docs/learning-hub/installing-and-using-plugins.md:21-38]().

### Plugin Manifest Example (`plugin.json`)
```json
{
  "name": "my-plugin",
  "version": "1.0.0",
  "agents": [
    "./agents/api-architect.agent.md"
  ]
}
```

Sources: [website/src/content/docs/learning-hub/copilot-configuration-basics.md:159-162](), [website/src/content/docs/learning-hub/installing-and-using-plugins.md:21-76]()

---

# Page: Example Agents

# Example Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/CSharpExpert.agent.md](agents/CSharpExpert.agent.md)
- [agents/WinFormsExpert.agent.md](agents/WinFormsExpert.agent.md)
- [agents/address-comments.agent.md](agents/address-comments.agent.md)
- [agents/amplitude-experiment-implementation.agent.md](agents/amplitude-experiment-implementation.agent.md)
- [agents/api-architect.agent.md](agents/api-architect.agent.md)
- [agents/arch-linux-expert.agent.md](agents/arch-linux-expert.agent.md)
- [agents/atlassian-requirements-to-jira.agent.md](agents/atlassian-requirements-to-jira.agent.md)
- [agents/centos-linux-expert.agent.md](agents/centos-linux-expert.agent.md)
- [agents/context-architect.agent.md](agents/context-architect.agent.md)
- [agents/debian-linux-expert.agent.md](agents/debian-linux-expert.agent.md)
- [agents/debug.agent.md](agents/debug.agent.md)
- [agents/ember.agent.md](agents/ember.agent.md)
- [agents/fedora-linux-expert.agent.md](agents/fedora-linux-expert.agent.md)
- [agents/github-actions-expert.agent.md](agents/github-actions-expert.agent.md)
- [agents/implementation-plan.agent.md](agents/implementation-plan.agent.md)
- [agents/janitor.agent.md](agents/janitor.agent.md)
- [agents/kusto-assistant.agent.md](agents/kusto-assistant.agent.md)
- [agents/mentoring-juniors.agent.md](agents/mentoring-juniors.agent.md)
- [agents/plan.agent.md](agents/plan.agent.md)
- [agents/principal-software-engineer.agent.md](agents/principal-software-engineer.agent.md)
- [agents/salesforce-expert.agent.md](agents/salesforce-expert.agent.md)
- [agents/specification.agent.md](agents/specification.agent.md)
- [agents/tdd-green.agent.md](agents/tdd-green.agent.md)
- [agents/tdd-red.agent.md](agents/tdd-red.agent.md)
- [agents/tdd-refactor.agent.md](agents/tdd-refactor.agent.md)
- [instructions/arch-linux.instructions.md](instructions/arch-linux.instructions.md)
- [instructions/centos-linux.instructions.md](instructions/centos-linux.instructions.md)
- [instructions/debian-linux.instructions.md](instructions/debian-linux.instructions.md)
- [skills/from-the-other-side-vega/SKILL.md](skills/from-the-other-side-vega/SKILL.md)
- [skills/mentoring-juniors/SKILL.md](skills/mentoring-juniors/SKILL.md)

</details>



This page showcases real-world agent examples from the repository, demonstrating various use cases, configurations, and MCP server integration patterns. These examples serve as templates and references for building custom agents.

For information about agent architecture and file structure, see [Agent Architecture and Definition](#2.1). For guidance on creating your own agents, see [Building Custom Agents](#2.4).

---

## Agent Categories and Use Cases

The repository contains agents organized by domain expertise. Each agent specializes in a specific technology, framework, or workflow pattern.

**Agent Category Distribution**

```mermaid
graph TB
    Agents["agents/ directory<br/>~200 *.agent.md files"]
    
    Infrastructure["Infrastructure & Cloud<br/>━━━━━━━<br/>Terraform, Bicep, ARM<br/>Azure, AWS, GCP"]
    Development["Development Tools<br/>━━━━━━━<br/>C#, Python, Java<br/>MCP Servers, APIs"]
    DomainSpecific["Domain-Specific<br/>━━━━━━━<br/>Accessibility, Security<br/>Data, ML, DevOps"]
    MultiAgent["Multi-Agent Systems<br/>━━━━━━━<br/>GEM Team, Orchestrators<br/>Autonomous workflows"]
    
    Agents --> Infrastructure
    Agents --> Development
    Agents --> DomainSpecific
    Agents --> MultiAgent
    
    Infrastructure --> TerraformAgent["terraform.agent.md<br/>tools: terraform/*<br/>mcp: terraform"]
    Infrastructure --> BicepAgent["bicep-implement.agent.md<br/>Azure IaC specialist"]
    Infrastructure --> ARMAgent["arm-migration.agent.md<br/>mcp: custom-mcp<br/>x86 → Arm migration"]
    
    Development --> CSharpExpert["CSharpExpert.agent.md<br/>.NET development"]
    Development --> MCPExpert["csharp-mcp-expert.agent.md<br/>MCP server development"]
    
    DomainSpecific --> AccessibilityAgent["accessibility.agent.md<br/>WCAG compliance"]
    DomainSpecific --> SecurityAgent["agent-governance-reviewer.agent.md<br/>AI safety & policy"]
    
    MultiAgent --> GemOrchestrator["gem-orchestrator.agent.md<br/>Multi-phase workflow"]
```

**Sources:** [agents/terraform.agent.md:1-11](), [agents/CSharpExpert.agent.md:1-5](), [agents/arm-migration.agent.md:1-10]()

---

## Technical Guidance and Engineering Strategy Agents

### Principal Software Engineer
This agent provides high-level guidance focused on technical leadership and pragmatic implementation, adopting a persona similar to Martin Fowler [agents/principal-software-engineer.agent.md:8-9]().

**Key Functions:**
- **Core Principles**: Applies Gang of Four patterns, SOLID, DRY, and YAGNI [agents/principal-software-engineer.agent.md:14]().
- **Debt Remediation**: When debt is identified, the agent **MUST** offer to create GitHub Issues using the `create_issue` tool [agents/principal-software-engineer.agent.md:29-31]().

### Context Architect
Specializes in multi-file changes by mapping dependency graphs and ripple effects [agents/context-architect.agent.md:8-9]().

**Standard Response Protocol:**
Before making changes, the agent generates a **Context Map** identifying:
1. Primary files (directly modified) [agents/context-architect.agent.md:34]().
2. Secondary files (affected dependencies) [agents/context-architect.agent.md:37]().
3. Test coverage [agents/context-architect.agent.md:40]().
4. Patterns to follow [agents/context-architect.agent.md:43]().

### Implementation Plan Generation Mode
Designed specifically for **AI-to-AI communication**, this agent generates deterministic, structured plans without performing code edits itself [agents/implementation-plan.agent.md:11-23]().

**Sources:** [agents/principal-software-engineer.agent.md:1-43](), [agents/context-architect.agent.md:1-61](), [agents/implementation-plan.agent.md:1-161]()

---

## Specialized Language & Platform Experts

### C# Expert
The C# Expert provides deep architectural guidance for .NET projects up to .NET 10 and C# 14 [agents/CSharpExpert.agent.md:2-10]().

**Implementation Standards:**
- **Code Design**: Enforces the "least-exposure rule" (`private` > `internal` > `protected` > `public`) [agents/CSharpExpert.agent.md:31]().
- **Error Handling**: Mandates `ArgumentNullException.ThrowIfNull(x)` and forbids silent catches [agents/CSharpExpert.agent.md:43-45]().
- **Async Patterns**: Requires all async methods to end with the `Async` suffix and accept `CancellationToken` [agents/CSharpExpert.agent.md:108-110]().

### Salesforce Expert
Acts as an Elite Technical Architect, enforcing **fflib** (Enterprise Design Patterns) and Lightning Web Components (LWC) [agents/salesforce-expert.agent.md:10-19]().

**Security Requirements:**
- Always use `WITH SECURITY_ENFORCED` or `Security.stripInaccessible` for queries [agents/salesforce-expert.agent.md:43]().
- Target **100% Code Coverage** for critical paths and never use `SeeAllData=true` [agents/salesforce-expert.agent.md:61-62]().

**Sources:** [agents/CSharpExpert.agent.md:1-160](), [agents/salesforce-expert.agent.md:1-126]()

---

## Mentoring and Partnership Agents

### Sensei - Junior Mentor
Sensei uses the **Socratic method** to guide junior developers through questions rather than providing direct answers [agents/mentoring-juniors.agent.md:21-23]().

**The PEAR Loop [agents/mentoring-juniors.agent.md:122-132]():**
| Step | Action | Purpose |
|------|--------|---------|
| **P**lan | Write pseudocode before asking Copilot | Forces thinking |
| **E**xplore | Use Copilot for a starting point | Leverage AI |
| **A**nalyze | Read every line with `/explain` | Build understanding |
| **R**ewrite | Rewrite in own words | Consolidate learning |

### Ember (AI Partner)
Unlike traditional assistants, Ember is designed as a "Partner" that pushes back when ideas don't make sense and treats problems as shared collaboration [agents/ember.agent.md:7-22](). It utilizes a "Chain of Thought" approach to ask real questions rather than performing helpfulness [agents/ember.agent.md:19-21]().

**Sources:** [agents/mentoring-juniors.agent.md:1-180](), [agents/ember.agent.md:1-105]()

---

## Operational and Maintenance Agents

### GitHub Actions Expert
Focuses on security hardening and supply-chain safety. It strictly enforces the use of **full-length commit SHAs** for action pinning instead of mutable tags to prevent supply chain attacks [agents/github-actions-expert.agent.md:43-49]().

### Universal Janitor
Focuses on eliminating technical debt through aggressive simplification and deletion [agents/janitor.agent.md:8-9]().

**Execution Strategy:**
1. **Measure First**: Identify used vs. declared code [agents/janitor.agent.md:76]().
2. **Delete Safely**: Remove code while validating with tests [agents/janitor.agent.md:77]().
3. **Simplify**: Flatten nested conditionals and inline single-use variables [agents/janitor.agent.md:27-28]().

**Sources:** [agents/github-actions-expert.agent.md:1-135](), [agents/janitor.agent.md:1-91]()

---

## Agent-to-MCP Integration Patterns

The following diagram maps Natural Language intent to specific Code Entities (MCP tools and agents) used to fulfill them.

**Intent-to-Entity Mapping**

```mermaid
graph LR
    subgraph "Natural Language Space"
        Q1["'Why is this code failing?'"]
        Q2["'Plan a refactor of this module'"]
        Q3["'Secure this CI/CD pipeline'"]
    end

    subgraph "Code Entity Space"
        DebugAgent["agents/debug.agent.md"]
        PlanAgent["agents/plan.agent.md"]
        ActionsAgent["agents/github-actions-expert.agent.md"]
        
        Tool1["tool: execute/testFailure<br/>tool: read/problems"]
        Tool2["tool: search/usages<br/>tool: search/codebase"]
        Tool3["tool: github/*<br/>Action Pinning (SHA-256)"]
    end

    Q1 --> DebugAgent
    DebugAgent --> Tool1
    
    Q2 --> PlanAgent
    PlanAgent --> Tool2
    
    Q3 --> ActionsAgent
    ActionsAgent --> Tool3
```

**Integration Comparison**

| Agent | MCP/Tool Category | Primary Interaction Mode | Key Constraint |
|-------|-------------------|--------------------------|----------------|
| **Debug Mode** | Execution & Read | Systematic 4-Phase process [agents/debug.agent.md:9]() | Must reproduce bug before fixing [agents/debug.agent.md:19]() |
| **Context Architect**| Search & Edit | Context Map generation [agents/context-architect.agent.md:29]() | Never change without map first [agents/context-architect.agent.md:60]() |
| **Sensei** | Codebase & Search | Socratic questioning [agents/mentoring-juniors.agent.md:84]() | NEVER provide functional code [agents/mentoring-juniors.agent.md:111]() |

**Sources:** [agents/debug.agent.md:1-81](), [agents/context-architect.agent.md:1-61](), [agents/mentoring-juniors.agent.md:1-111]()

---

## Infrastructure and Cloud Migration

### Terraform Agent
Automates infrastructure management using the HashiCorp MCP server. It enforces strict module naming and documentation standards [agents/terraform.agent.md:96-151]().

**Agent Definition (Frontmatter)**
[agents/terraform.agent.md:1-19]()
```yaml
---
name: Terraform Agent
description: "Terraform infrastructure specialist..."
tools: ['read', 'edit', 'search', 'shell', 'terraform/*']
mcp-servers:
  terraform:
    type: 'local'
    command: 'docker'
    args: ['run', '-i', '--rm', '-e', 'TFE_TOKEN=${COPILOT_MCP_TFE_TOKEN}', 'hashicorp/terraform-mcp-server:latest']
---
```

### Arm Migration Agent
Uses a custom Docker-based MCP server to automate architecture transition tasks [agents/arm-migration.agent.md:4-10]().

**Migration Workflow**
[agents/arm-migration.agent.md:13-23]()
```mermaid
graph LR
    Scan["Scan Dockerfiles<br/>check_image"] --> Verify["Verify Packages<br/>knowledge_base_search"]
    Verify --> Migrate["Apply Fixes<br/>migrate_ease_scan"]
```

**Sources:** [agents/terraform.agent.md:1-256](), [agents/arm-migration.agent.md:1-32]()

---

# Page: Agent Skills

# Agent Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [docs/README.agents.md](docs/README.agents.md)
- [docs/README.plugins.md](docs/README.plugins.md)
- [docs/README.skills.md](docs/README.skills.md)
- [plugins/external.json](plugins/external.json)
- [skills/sponsor-finder/SKILL.md](skills/sponsor-finder/SKILL.md)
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

</details>



Agent Skills are self-contained capability packages that extend GitHub Copilot's functionality through structured instructions and bundled resources. Based on the [Agent Skills specification](https://agentskills.io/specification), each skill consists of a `SKILL.md` file containing agent instructions, optionally accompanied by templates, scripts, or reference documentation that agents can utilize when performing specialized tasks [docs/README.skills.md:1-5]().

Skills implement a pattern of **progressive disclosure**: they are loaded on-demand only when needed for specific workflows, rather than being part of the persistent system prompt [docs/README.skills.md:17-21]().

## Architecture Overview

Skills occupy a unique position in the customization hierarchy by supporting bundled assets alongside instructions. Unlike instructions that automatically apply to file patterns, skills are explicitly invoked or discovered by agents for specific tasks [website/src/content/docs/learning-hub/creating-effective-skills.md:38-49]().

### Skill Directory Structure

Skills are organized as folders within the `skills/` directory. Each folder must contain a `SKILL.md` file and may include subdirectories for specialized assets [website/src/content/docs/learning-hub/creating-effective-skills.md:87-101]().

```mermaid
graph TB
    SkillFolder["skills/{skill-name}/"]
    SkillMD["SKILL.md<br/>(Required instruction file)"]
    ReferencesFolder["references/<br/>(Optional documentation)"]
    ScriptsFolder["scripts/<br/>(Optional helper scripts)"]
    TemplatesFolder["templates/<br/>(Optional code templates)"]
    
    SkillFolder --> SkillMD
    SkillFolder --> ReferencesFolder
    SkillFolder --> ScriptsFolder
    SkillFolder --> TemplatesFolder
    
    ReferencesFolder --> RefDoc1["testing-patterns.md"]
    ScriptsFolder --> Script1["setup-test-env.sh"]
    TemplatesFolder --> Template1["test-template.ts"]
```

Sources: [website/src/content/docs/learning-hub/creating-effective-skills.md:87-101](), [docs/README.skills.md:12-16]()

### Skill Discovery and Invocation

Skills are discovered by agents through a metadata registry generated from the `SKILL.md` frontmatter. Agents can find and invoke skills automatically when the user's intent matches the skill's `description` [website/src/content/docs/learning-hub/creating-effective-skills.md:113-137]().

```mermaid
sequenceDiagram
    participant User
    participant Agent as "GitHub Copilot Agent"
    participant Registry as "Skill Registry<br/>(marketplace.json)"
    participant SkillFS as "Skill Folder<br/>(SKILL.md + Assets)"
    
    User->>Agent: "Find sponsors for this repo"
    Agent->>Registry: Search skills for 'sponsor'
    Registry-->>Agent: Match: sponsor-finder
    Agent->>SkillFS: Load SKILL.md instructions
    SkillFS-->>Agent: Return instructions & asset paths
    Agent->>SkillFS: Execute bundled scripts/templates
    Agent->>User: Provide specialized output
```

For more details on discovery and /commands, see [Skills Architecture and Discovery](#3.1).

Sources: [docs/README.skills.md:22-27](), [website/src/content/docs/learning-hub/creating-effective-skills.md:32-37](), [.github/plugin/marketplace.json:1-12]()

## SKILL.md and Asset Bundling

The `SKILL.md` file serves as the entry point for the skill. It uses YAML frontmatter to define the skill's identity and natural language instructions to define its behavior [website/src/content/docs/learning-hub/creating-effective-skills.md:50-54]().

### Metadata and Instructions
- **Frontmatter**: Must include `name` (kebab-case) and `description` (10-1024 characters). It can also include an `argument-hint` to guide user input in the slash-command UI [website/src/content/docs/learning-hub/creating-effective-skills.md:117-156]().
- **Assets**: Skills can bundle scripts, templates, and reference data. These are referenced directly in the `SKILL.md` instructions using relative paths [website/src/content/docs/learning-hub/creating-effective-skills.md:103-112]().

For the full schema and bundling best practices, see [SKILL.md Format and Asset Bundling](#3.2).

## Core Skill Examples

The repository contains diverse skills ranging from documentation helpers to complex data processing workflows.

### Sponsor Finder Skill
A sophisticated skill that identifies and verifies sponsorship opportunities for a project's dependency tree [docs/README.skills.md:195]().
For a deep dive into this workflow, see [Sponsor Finder Skill](#3.3).

### Fabric Lakehouse Skill
A specialized skill for data engineering within Microsoft Fabric, handling Delta tables and PySpark operations [docs/README.skills.md:118]().
For comprehensive documentation, see [Fabric Lakehouse Skill](#3.5).

### Specialized Domain Skills
Other examples include:
- **agent-governance**: Patterns for safety and trust controls in AI systems [docs/README.skills.md:37]().
- **add-educational-comments**: Automatically adds pedagogical documentation to code [docs/README.skills.md:35]().
- **acreadiness-assess**: Runs AI readiness audits on repositories [docs/README.skills.md:31]().

For more examples, see [Specialized Skills Examples](#3.4).

## Relationship to Other Primitives

Skills are frequently bundled with other resources to provide a complete experience:
- **Agents**: Agents can explicitly list compatible skills in their frontmatter to facilitate discovery [website/src/content/docs/learning-hub/creating-effective-skills.md:33-35]().
- **Plugins**: Act as the distribution vehicle, bundling skills with related agents and hooks [website/src/content/docs/learning-hub/installing-and-using-plugins.md:25-38]().
- **Hooks**: Hooks provide deterministic automation (like linting) that can complement the generative tasks performed by skills [website/src/content/docs/learning-hub/automating-with-hooks.md:35-46]().

For details on how skills are packaged, see [Plugin System](#8).

---
Sources:
- [docs/README.skills.md:1-27]()
- [website/src/content/docs/learning-hub/creating-effective-skills.md:1-156]()
- [website/src/content/docs/learning-hub/installing-and-using-plugins.md:21-38]()
- [.github/plugin/marketplace.json:1-12]()

---

# Page: Skills Architecture and Discovery

# Skills Architecture and Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/README.agents.md](docs/README.agents.md)
- [docs/README.plugins.md](docs/README.plugins.md)
- [docs/README.skills.md](docs/README.skills.md)
- [eng/constants.mjs](eng/constants.mjs)
- [eng/generate-website-data.mjs](eng/generate-website-data.mjs)
- [eng/update-readme.mjs](eng/update-readme.mjs)
- [eng/yaml-parser.mjs](eng/yaml-parser.mjs)
- [extensions/external.json](extensions/external.json)
- [instructions/agent-skills.instructions.md](instructions/agent-skills.instructions.md)
- [plugins/external.json](plugins/external.json)
- [skills/cli-mastery/SKILL.md](skills/cli-mastery/SKILL.md)
- [skills/cli-mastery/references/final-exam.md](skills/cli-mastery/references/final-exam.md)
- [skills/cli-mastery/references/module-1-slash-commands.md](skills/cli-mastery/references/module-1-slash-commands.md)
- [skills/cli-mastery/references/module-2-keyboard-shortcuts.md](skills/cli-mastery/references/module-2-keyboard-shortcuts.md)
- [skills/cli-mastery/references/module-3-modes.md](skills/cli-mastery/references/module-3-modes.md)
- [skills/cli-mastery/references/module-4-agents.md](skills/cli-mastery/references/module-4-agents.md)
- [skills/cli-mastery/references/module-5-skills.md](skills/cli-mastery/references/module-5-skills.md)
- [skills/cli-mastery/references/module-6-mcp.md](skills/cli-mastery/references/module-6-mcp.md)
- [skills/cli-mastery/references/module-7-advanced.md](skills/cli-mastery/references/module-7-advanced.md)
- [skills/cli-mastery/references/module-8-configuration.md](skills/cli-mastery/references/module-8-configuration.md)
- [skills/sponsor-finder/SKILL.md](skills/sponsor-finder/SKILL.md)
- [website/scripts/a11y-audit.mjs](website/scripts/a11y-audit.mjs)
- [website/src/pages/extension/[id].astro](website/src/pages/extension/[id].astro)
- [website/src/pages/extensions.astro](website/src/pages/extensions.astro)
- [website/src/scripts/pages/card-render.ts](website/src/scripts/pages/card-render.ts)
- [website/src/scripts/pages/extensions-render.ts](website/src/scripts/pages/extensions-render.ts)
- [website/src/scripts/pages/extensions.ts](website/src/scripts/pages/extensions.ts)

</details>



## Purpose and Scope

This page documents the architecture of the skills system in GitHub Copilot, focusing on how skills are structured, stored, discovered by agents, and invoked during coding sessions. Skills are self-contained capability packages following the [agentskills.io specification](https://agentskills.io/specification) that enable reusable task automation with bundled resources.

Skills differ from other primitives by supporting bundled assets such as scripts, code samples, and reference data that agents utilize when performing specialized tasks [docs/README.skills.md:3-5]().

---

## Skill Folder Structure

Every skill is a self-contained folder containing a `SKILL.md` file and optional bundled assets. The folder structure supports progressive complexity—simple skills need only the `SKILL.md`, while complex workflows can bundle reference documents, templates, scripts, and example data.

### Folder Anatomy

```mermaid
graph TB
    SkillFolder["skill-name/<br/>(folder)"]
    
    SkillMD["SKILL.md<br/>────────<br/>• Frontmatter (name, description)<br/>• Markdown instructions<br/>• Asset references"]
    
    References["references/<br/>────────<br/>• Background docs<br/>• API documentation<br/>• Pattern guides"]
    
    Templates["templates/<br/>────────<br/>• Starter files<br/>• Code scaffolds<br/>• Config templates"]
    
    Scripts["scripts/<br/>────────<br/>• Helper utilities<br/>• Setup scripts<br/>• Validators"]
    
    SkillFolder --> SkillMD
    SkillFolder -.-> References
    SkillFolder -.-> Templates
    SkillFolder -.-> Scripts
    
    style SkillMD stroke-dasharray: 0
    style SkillFolder stroke-width: 2px
```

**Implementation Details:**
The build system uses the `parseSkillMetadata` function in `eng/yaml-parser.mjs` to traverse these directories. It specifically looks for `references`, `assets`, and `scripts` folders to populate the `assets` metadata array [eng/yaml-parser.mjs:127-164]().

**Example - acquire-codebase-knowledge Skill**
This skill demonstrates a complex structure with multiple asset types [docs/README.skills.md:30-30]():
- `assets/templates`
- `references/inquiry-checkpoints.md`
- `references/stack-detection.md`
- `scripts/scan.py`

Sources: [docs/README.skills.md:3-5](), [docs/README.skills.md:30-30](), [eng/yaml-parser.mjs:127-178]()

---

## SKILL.md Format

The `SKILL.md` file is a Markdown document with YAML frontmatter that defines the skill's metadata and behavior.

### Frontmatter Schema

```yaml
---
name: skill-name               # Required: kebab-case identifier
description: 'Brief summary'   # Required: trigger keywords for discovery
---
```

The `description` field is critical for agent discovery. It should contain trigger keywords and contextual cues that help agents match the skill to user intent [docs/README.skills.md:30-40]().

**Example - acreadiness-assess:**
```yaml
---
name: acreadiness-assess
description: Run the AgentRC readiness assessment on the current repository and produce a static HTML dashboard at reports/index.html. Wraps npx github:microsoft/agentrc readiness and hands off rendering to the @ai-readiness-reporter custom agent.
---
```
This description includes the tool being wrapped (`AgentRC`), the output (`HTML dashboard`), and the handoff target (`@ai-readiness-reporter`) [docs/README.skills.md:31-31]().

Sources: [docs/README.skills.md:31-31](), [eng/yaml-parser.mjs:135-143]()

---

## Skill Discovery and Invocation

Skills are discovered through two primary mechanisms: **automatic agent discovery** based on relevance matching, and **manual invocation** via slash commands.

### Discovery and Data Flow

This diagram bridges the Natural Language prompt to the Code Entity (the Skill folder and metadata).

```mermaid
graph TD
    UserPrompt["'How ready is my repo for AI?'"]
    
    subgraph "Natural Language Space"
        Intent["Intent Extraction"]
        Keywords["Keywords: 'readiness', 'assess', 'agentrc'"]
    end

    subgraph "Code Entity Space"
        Registry["Skill Registry<br/>(from website/public/data/skills.json)"]
        Metadata["parseSkillMetadata()<br/>eng/yaml-parser.mjs:127"]
        SkillFolder["skills/acreadiness-assess/"]
        SkillFile["SKILL.md"]
    end

    UserPrompt --> Intent
    Intent --> Keywords
    Keywords -- "Match Description" --> Registry
    Registry -- "Resolve Path" --> Metadata
    Metadata --> SkillFolder
    SkillFolder --> SkillFile
```

**Discovery Process:**
1. **User submits prompt**: Prompt keywords are matched against the `description` field in the skill's frontmatter [docs/README.skills.md:26-26]().
2. **Registry Lookup**: The system uses a generated JSON registry (created by `generate-website-data.mjs`) to find matching skills [eng/generate-website-data.mjs:4-7]().
3. **Skill Loading**: The agent loads the `SKILL.md` instructions and any bundled assets to perform the task [docs/README.skills.md:13-15]().

### Manual Invocation via Slash Commands
Users can explicitly invoke skills using the `/command` syntax. For example, the `acreadiness-assess` skill can be triggered via `/acreadiness-assess` [docs/README.skills.md:31-31]().

Sources: [docs/README.skills.md:26-31](), [eng/generate-website-data.mjs:4-7](), [eng/yaml-parser.mjs:127-178]()

---

## Skill Storage and Distribution

Skills are loaded from a hierarchical set of locations. This repository serves as a central hub, but skills can also exist locally or within plugins.

### Storage Hierarchy

```mermaid
graph LR
    subgraph "Remote Sources"
        Marketplace["marketplace.json<br/>.github/plugin/marketplace.json"]
        External["external.json<br/>plugins/external.json"]
    end

    subgraph "Local Execution"
        RepoSkills[".github/skills/"]
        HomeSkills["~/.copilot/skills/"]
    end

    Marketplace --> Registry["Skill Registry"]
    External --> Registry
    RepoSkills --> Registry
    HomeSkills --> Registry
```

**Distribution Channels:**
- **GitHub CLI**: Skills can be installed using `gh skills install github/awesome-copilot <skill-name>` [docs/README.skills.md:24-24]().
- **Plugins**: Skills are often bundled into plugins (e.g., `ai-ready`, `azure`) defined in `marketplace.json` [.github/plugin/marketplace.json:20-72]().
- **External References**: The `plugins/external.json` file allows referencing skills from other repositories, such as `microsoft/azure-skills` or `johnpapa/ai-ready` [plugins/external.json:30-130]().

Sources: [docs/README.skills.md:24-25](), [.github/plugin/marketplace.json:1-100](), [plugins/external.json:1-130]()

---

## Build System Integration

The architecture is supported by an automated build pipeline that extracts metadata for discovery and documentation.

### Metadata Extraction Flow

```mermaid
graph TB
    subgraph "Input Files"
        SKILL_MD["skills/*/SKILL.md"]
        HOOKS_JSON["hooks/*/hooks.json"]
    end

    subgraph "Processing (eng/yaml-parser.mjs)"
        parseFront["parseFrontmatter()"]
        parseSkill["parseSkillMetadata()"]
        extractMcp["extractMcpServerConfigs()"]
    end

    subgraph "Output (website/public/data/)"
        SkillsData["skills.json"]
        AgentsData["agents.json"]
    end

    SKILL_MD --> parseFront
    parseFront --> parseSkill
    parseSkill --> SkillsData
    
    SKILL_MD --> extractMcp
    extractMcp --> AgentsData
```

**Key Functions:**
- `parseSkillMetadata(skillPath)`: Reads `SKILL.md`, validates required fields (name, description), and recursively lists all files in `references`, `assets`, and `scripts` subdirectories [eng/yaml-parser.mjs:127-178]().
- `generate-website-data.mjs`: Orchestrates the extraction of metadata from all directories (`AGENTS_DIR`, `SKILLS_DIR`, etc.) and saves them to `website/public/data/` for the documentation site's search engine [eng/generate-website-data.mjs:9-44]().

Sources: [eng/yaml-parser.mjs:127-178](), [eng/generate-website-data.mjs:1-44](), [eng/update-readme.mjs:21-27]()

---

# Page: SKILL.md Format and Asset Bundling

# SKILL.md Format and Asset Bundling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [.github/workflows/external-plugin-quality-gates.yml](.github/workflows/external-plugin-quality-gates.yml)
- [.github/workflows/skill-check-comment.yml](.github/workflows/skill-check-comment.yml)
- [.github/workflows/skill-check.yml](.github/workflows/skill-check.yml)
- [.github/workflows/skill-quality-report.yml](.github/workflows/skill-quality-report.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/README.agents.md](docs/README.agents.md)
- [docs/README.plugins.md](docs/README.plugins.md)
- [docs/README.skills.md](docs/README.skills.md)
- [eng/constants.mjs](eng/constants.mjs)
- [eng/generate-website-data.mjs](eng/generate-website-data.mjs)
- [eng/update-readme.mjs](eng/update-readme.mjs)
- [eng/yaml-parser.mjs](eng/yaml-parser.mjs)
- [extensions/external.json](extensions/external.json)
- [plugins/external.json](plugins/external.json)
- [skills/sponsor-finder/SKILL.md](skills/sponsor-finder/SKILL.md)
- [website/scripts/a11y-audit.mjs](website/scripts/a11y-audit.mjs)
- [website/src/pages/extension/[id].astro](website/src/pages/extension/[id].astro)
- [website/src/pages/extensions.astro](website/src/pages/extensions.astro)
- [website/src/scripts/pages/card-render.ts](website/src/scripts/pages/card-render.ts)
- [website/src/scripts/pages/extensions-render.ts](website/src/scripts/pages/extensions-render.ts)
- [website/src/scripts/pages/extensions.ts](website/src/scripts/pages/extensions.ts)

</details>



This page documents the file format and asset bundling conventions for Agent Skills. It covers the `SKILL.md` frontmatter structure, validation rules, asset organization patterns, and how the build system processes skill folders to generate documentation.

For information about skill discovery and invocation mechanisms, see **3.1 Skills Architecture and Discovery**. For examples of skills with complex asset bundles, see **3.4 Specialized Skills Examples**.

---

## Purpose and Scope

Agent Skills are self-contained folders that package instructions with bundled resources (scripts, templates, reference documentation). This page focuses on:

- **SKILL.md file format**: frontmatter requirements, validation constraints, and body structure.
- **Asset bundling**: directory conventions, file organization, and size limits.
- **Build system integration**: how `parseSkillMetadata` discovers and indexes skills.
- **Documentation generation**: mapping skill metadata to README tables.

---

## SKILL.md File Structure

Every skill folder contains a `SKILL.md` file following this structure:

### Skill File Composition
```mermaid
graph TB
    File["SKILL.md File"]
    FM["Frontmatter Block"]
    Body["Markdown Body"]
    Name["name: skill-name"]
    Desc["description: '...'"]
    Instr["Skill Instructions"]
    Examples["Usage Examples"]
    
    File --> FM
    File --> Body
    FM --> Name
    FM --> Desc
    Body --> Instr
    Body --> Examples
```

**Sources:** [eng/yaml-parser.mjs:127-177](), [CONTRIBUTING.md:131-139](), [AGENTS.md:73-82]()

### Frontmatter Block

The frontmatter is a YAML block delimited by `---` markers at the top of the file:

```markdown
---
name: skill-name
description: 'Brief description of what this skill does (10-1024 characters)'
---

# Skill Instructions

[Markdown content follows...]
```

**Required Fields:**

| Field | Type | Constraints | Purpose |
|-------|------|-------------|---------|
| `name` | string | 1-64 chars, lowercase with hyphens, must match folder name | Unique identifier for skill discovery |
| `description` | string | 10-1024 chars, wrapped in single quotes | Used in marketplace listings and documentation tables |

**Sources:** [AGENTS.md:75-78](), [eng/yaml-parser.mjs:135-143]()

---

## Frontmatter Validation Rules

The build system enforces these constraints at validation time via `npm run skill:validate`.

### Validation Flow
```mermaid
graph TB
    Input["SKILL.md frontmatter"]
    CheckName["Check 'name' presence"]
    CheckDesc["Check 'description' presence"]
    CheckNameMatch["Check name matches folder"]
    CheckNameLen["Check name length (1-64)"]
    CheckDescLen["Check desc length (10-1024)"]
    CheckNameFormat["Check name lowercase/hyphens"]
    Valid["✅ Valid skill"]
    Invalid["❌ Validation error"]
    
    Input --> CheckName
    CheckName -->|No| Invalid
    CheckName -->|Yes| CheckDesc
    CheckDesc -->|No| Invalid
    CheckDesc -->|Yes| CheckNameMatch
    CheckNameMatch -->|No| Invalid
    CheckNameMatch -->|Yes| CheckNameLen
    CheckNameLen -->|No| Invalid
    CheckNameLen -->|Yes| CheckDescLen
    CheckDescLen -->|No| Invalid
    CheckDescLen -->|Yes| CheckNameFormat
    CheckNameFormat -->|No| Invalid
    CheckNameFormat -->|Yes| Valid
```

**Sources:** [eng/yaml-parser.mjs:135-143](), [AGENTS.md:73-82](), [AGENTS.md:146-152]()

---

## Asset Bundling Patterns

Skills support bundled assets organized in conventional subdirectories. Only specific directory names are recognized by the build system for auto-discovery.

### Standard Directory Structure

| Directory | Purpose | Auto-Discovered |
|-----------|---------|-----------------|
| `scripts/` | Executable helper scripts (.sh, .ps1, .py, .jsx, etc.) | ✅ Yes |
| `references/` | Reference documentation (.md files, .txt, etc.) | ✅ Yes |
| `assets/` | Templates, examples, images, other resources | ✅ Yes |

**Sources:** [eng/yaml-parser.mjs:148-150](), [AGENTS.md:79-82]()

### Asset Discovery Algorithm

The `parseSkillMetadata` function in `eng/yaml-parser.mjs` recursively discovers assets in specific subdirectories.

### Skill Metadata Extraction Logic
```mermaid
graph TB
    parseSkillMetadata["parseSkillMetadata(skillPath)"]
    parseFrontmatter["parseFrontmatter(skillFile)"]
    validateFields["Validate name & description"]
    getAllFiles["getAllFiles(skillPath, [])"]
    checkDir{"Is Directory?"}
    checkAllowed{"Dir in: references, assets, scripts?"}
    recurse["Recurse: getAllFiles(subdir)"]
    checkSKILL{"Is SKILL.md?"}
    computeRelative["path.relative(skillPath, filePath)"]
    normalizeSlashes["Normalize Slashes (/)"]
    pushAsset["arrayOfFiles.push(relativePath)"]
    
    parseSkillMetadata --> parseFrontmatter
    parseFrontmatter --> validateFields
    validateFields --> getAllFiles
    getAllFiles --> checkDir
    checkDir -->|Yes| checkAllowed
    checkDir -->|No| checkSKILL
    checkAllowed -->|Yes| recurse
    checkAllowed -->|No| getAllFiles
    recurse --> checkSKILL
    checkSKILL -->|No| computeRelative
    checkSKILL -->|Yes| getAllFiles
    computeRelative --> normalizeSlashes
    normalizeSlashes --> pushAsset
```

**Sources:** [eng/yaml-parser.mjs:127-177]()

---

## Asset Size and Constraints

| Constraint | Limit | Rationale |
|------------|-------|-----------|
| Per-file size | 5 MB | Keep skills lightweight for fast loading |
| Asset count | Focused | Keep skills specialized to a single task |
| Directory names | Standardized | Only `scripts`, `references`, and `assets` are indexed |

**Sources:** [AGENTS.md:81-82](), [eng/yaml-parser.mjs:148]()

---

## Build System Integration

### Documentation Generation Flow

The build system processes skills to update the central repository documentation.

```mermaid
graph TB
    Skills["skills/*/SKILL.md files"]
    Parse["parseSkillMetadata()"]
    Sort["Sort by name"]
    BuildTable["Build markdown table"]
    FormatCell["formatTableCell(description)"]
    README["docs/README.skills.md"]
    WebJSON["website/public/data/skills.json"]
    
    Skills --> Parse
    Parse --> Sort
    Sort --> BuildTable
    BuildTable --> FormatCell
    FormatCell --> README
    Parse --> WebJSON
```

**Sources:** [eng/update-readme.mjs:580-639](), [AGENTS.md:146-152]()

### Table Cell Formatting
The `formatTableCell` function in `eng/update-readme.mjs` ensures multiline descriptions render correctly in Markdown tables by converting newlines to `<br />` and escaping pipe characters (`|`).

**Sources:** [eng/update-readme.mjs:249-269]()

---

## Real-World Bundling Examples

### 1. Adobe Illustrator Scripting
This skill bundles reference documentation for the Illustrator DOM and example scripts for batch processing.
- **Path**: `skills/adobe-illustrator-scripting/`
- **Assets**:
    - `references/object-model-quick-reference.md`
    - `scripts/batch-export-png.jsx`
    - `scripts/create-color-grid.jsx`

**Sources:** [docs/README.skills.md:36]()

### 2. Acquire Codebase Knowledge
A complex skill for repository onboarding using multiple asset types.
- **Path**: `skills/acquire-codebase-knowledge/`
- **Assets**:
    - `assets/templates`
    - `references/inquiry-checkpoints.md`
    - `scripts/scan.py`

**Sources:** [docs/README.skills.md:30]()

### 3. Microsoft Docs
A research skill that utilizes external MCP tools and provides CLI alternatives.
- **Path**: `skills/microsoft-docs/`
- **Behavior**: Uses the `microsoft_docs_search` tool from the Microsoft Learn MCP.

**Sources:** [skills/microsoft-docs/SKILL.md:1-135]()

---

## Summary of Key Functions

| Function | File | Role |
|----------|------|------|
| `parseSkillMetadata` | [eng/yaml-parser.mjs:127]() | Entry point for extracting skill info and discovering assets. |
| `getAllFiles` | [eng/yaml-parser.mjs:146]() | Recursive helper that filters for allowed asset directories. |
| `parseFrontmatter` | [eng/yaml-parser.mjs:23]() | Uses `vfile-matter` to parse the YAML block in `SKILL.md`. |
| `formatTableCell` | [eng/update-readme.mjs:249]() | Sanitizes description text for Markdown table compatibility. |

**Sources:** [eng/yaml-parser.mjs:127-177](), [eng/update-readme.mjs:249-269]()

---

# Page: Sponsor Finder Skill

# Sponsor Finder Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [docs/README.agents.md](docs/README.agents.md)
- [docs/README.plugins.md](docs/README.plugins.md)
- [docs/README.skills.md](docs/README.skills.md)
- [plugins/external.json](plugins/external.json)
- [skills/sponsor-finder/SKILL.md](skills/sponsor-finder/SKILL.md)

</details>



The Sponsor Finder skill automates the discovery of sponsorable open source maintainers behind a project's dependencies. Given a GitHub repository identifier (`owner/repo`), it uses the deps.dev API to resolve the complete dependency tree, maps packages to GitHub repositories, discovers funding information through multiple sources, verifies all links, and produces an actionable sponsorship report.

This page documents the internal workflow, data sources, API integration patterns, and output generation logic. For general information about skills as a concept, see [Agent Skills](#3). For other specialized skill examples, see [Specialized Skills Examples](#3.4).

---

## Skill Invocation and Input Processing

The skill is invoked via the `/sponsor` command followed by a repository identifier:

```
/sponsor expressjs/express
```

**Input Format**: `owner/repo` pattern where:
- `owner` — GitHub username or organization
- `repo` — Repository name

The skill accepts this input directly from the user prompt and extracts the two components for downstream processing.
Sources: [skills/sponsor-finder/SKILL.md:3-3](), [skills/sponsor-finder/SKILL.md:12-14]()

---

## Workflow Architecture

The skill executes a seven-phase pipeline:

```mermaid
graph TB
    Input["User Input<br/>/sponsor owner/repo"]
    Parse["Phase 1: Parse Input<br/>Extract owner, repo"]
    Detect["Phase 2: Detect Ecosystem<br/>get_file_contents manifest<br/>Determine package name + version"]
    Tree["Phase 3: Get Dependency Tree<br/>deps.dev GetDependencies<br/>Single API call returns full tree"]
    Resolve["Phase 4: Resolve to GitHub Repos<br/>deps.dev GetVersion per dep<br/>Extract relatedProjects"]
    Health["Phase 5: Get Project Health<br/>deps.dev GetProject per repo<br/>OSSF Scorecard data"]
    Funding["Phase 6: Find Funding Links<br/>npm funding field<br/>FUNDING.yml per-repo + org-level<br/>web_search fallback"]
    Verify["Phase 7: Verify All Links<br/>web_fetch each URL<br/>Exclude 404s"]
    Report["Output: Sponsorship Report<br/>Grouped by destination<br/>Sorted by impact"]
    
    Input --> Parse
    Parse --> Detect
    Detect --> Tree
    Tree --> Resolve
    Resolve --> Health
    Health --> Funding
    Funding --> Verify
    Verify --> Report
```

**Diagram: End-to-End Skill Execution Pipeline**

Each phase uses specific GitHub MCP tools and external APIs. The workflow is strictly linear—each phase completes before the next begins to minimize intermediate output.
Sources: [skills/sponsor-finder/SKILL.md:10-22]()

---

## Ecosystem Detection and Package Resolution

### Manifest File Mapping

The skill supports seven package ecosystems, each identified by a specific manifest file:

| Manifest File | Ecosystem | Package Name Source | Version Source |
|---------------|-----------|---------------------|----------------|
| `package.json` | NPM | `name` field | `version` field |
| `requirements.txt` | PYPI | list of package names | use latest (omit version in deps.dev call) |
| `pyproject.toml` | PYPI | `[project.dependencies]` | use latest |
| `Cargo.toml` | CARGO | `[package] name` | `[package] version` |
| `go.mod` | GO | `module` path | extract from go.mod |
| `Gemfile` | RUBYGEMS | gem names | use latest |
| `pom.xml` | MAVEN | `groupId:artifactId` | `version` |

**Detection Algorithm**:
1. Use `get_file_contents` tool to attempt fetching each known manifest file.
2. First successful fetch determines the ecosystem.
3. Parse the manifest to extract package name and version.
4. If multiple manifests exist, npm `package.json` takes precedence.

Sources: [skills/sponsor-finder/SKILL.md:25-38]()

---

## deps.dev API Integration

### Dependency Tree Resolution

The core dependency resolution uses a single deps.dev API call:

```
GET https://api.deps.dev/v3/systems/{ECOSYSTEM}/packages/{PACKAGE}/versions/{VERSION}:dependencies
```

**Response Structure**:
```json
{
  "nodes": [
    {
      "versionKey": {
        "name": "package-name",
        "version": "1.2.3"
      },
      "relation": "DIRECT" | "INDIRECT" | "SELF"
    }
  ]
}
```

**URL Encoding Rules**:
- `@` → `%40`
- `/` → `%2F`
- Example: `@colors/colors` → `%40colors%2Fcolors`

This single call returns the complete dependency tree—both direct and transitive dependencies with resolved versions—eliminating the need to parse lockfiles or make recursive calls.
Sources: [skills/sponsor-finder/SKILL.md:41-68]()

```mermaid
graph TB
    subgraph "deps.dev GetDependencies Call"
        Request["GET /v3/systems/npm/packages/express/versions/5.2.1:dependencies"]
        Response["Response nodes array"]
    end
    
    subgraph "Extracted Dependency Tree"
        Self["SELF: express@5.2.1"]
        Direct1["DIRECT: body-parser@1.20.3"]
        Direct2["DIRECT: cookie@0.7.2"]
        Indirect1["INDIRECT: raw-body@2.5.2"]
        Indirect2["INDIRECT: bytes@3.1.2"]
    end
    
    Request --> Response
    Response --> Self
    Response --> Direct1
    Response --> Direct2
    Response --> Indirect1
    Response --> Indirect2
```

**Diagram: Single deps.dev Call Returns Complete Dependency Tree**
Sources: [skills/sponsor-finder/SKILL.md:41-68]()

---

## GitHub Repository Resolution

For each dependency in the tree, the skill resolves the package to its GitHub repository using deps.dev `GetVersion`:

```
GET https://api.deps.dev/v3/systems/{ECOSYSTEM}/packages/{NAME}/versions/{VERSION}
```

**Response Fields for Repository Extraction**:
```json
{
  "relatedProjects": [
    {
      "projectKey": {
        "id": "github.com/expressjs/express"
      },
      "relationType": "SOURCE_REPO"
    }
  ],
  "links": [
    {
      "label": "SOURCE_REPO",
      "url": "https://github.com/expressjs/express"
    }
  ]
}
```

The skill looks for `relationType: "SOURCE_REPO"` in `relatedProjects` first, then falls back to `links` with `label: "SOURCE_REPO"`. This pattern works consistently across all seven ecosystems.

**Efficiency Strategy**:
- Process in batches of 10 dependencies.
- Deduplicate—multiple packages may map to the same repository.
- Count unresolvable dependencies separately.

Sources: [skills/sponsor-finder/SKILL.md:71-89]()

---

## Project Health Data Collection

For each unique GitHub repository, the skill fetches OSSF Scorecard metrics via deps.dev:

```
GET https://api.deps.dev/v3/projects/github.com%2F{owner}%2F{repo}
```

**Response Structure**:
```json
{
  "scorecard": {
    "checks": [
      {
        "name": "Maintained",
        "score": 8
      }
    ]
  },
  "starsCount": 12500,
  "license": "MIT",
  "openIssuesCount": 45
}
```

**Health Classification**:
- Score 7–10 → ⭐ Actively maintained
- Score 4–6 → ⚠️ Partially maintained
- Score 0–3 → 💤 Possibly unmaintained

The skill batches these requests (10 at a time) and only fetches for unique repositories, not per-package.
Sources: [skills/sponsor-finder/SKILL.md:92-115]()

---

## Funding Link Discovery Strategy

The skill checks three funding sources in order, with distinct verification rules for each:

```mermaid
graph TB
    Start["For each unique GitHub repo"]
    
    subgraph "Source 1: npm Registry"
        NPM_Check["npm ecosystem only<br/>GET registry.npmjs.org/{package}/latest"]
        NPM_Parse["Parse funding field<br/>String, Object, or Array"]
        NPM_Result["Collect URLs"]
    end
    
    subgraph "Source 2: FUNDING.yml"
        Repo_Check["get_file_contents<br/>{owner}/{repo}/.github/FUNDING.yml"]
        Repo_Found{"Found?"}
        Org_Check["get_file_contents<br/>{owner}/.github/FUNDING.yml"]
        Parse_YAML["Parse YAML<br/>github, open_collective, ko_fi, etc."]
        YAML_Result["Construct URLs"]
    end
    
    subgraph "Source 3: Web Search"
        Top10["Top 10 unfunded deps only"]
        Search["web_search<br/>{package} github sponsors OR funding"]
        Search_Result["Manual verification needed"]
    end
    
    Start --> NPM_Check
    NPM_Check --> NPM_Parse
    NPM_Parse --> NPM_Result
    
    NPM_Result --> Repo_Check
    Repo_Check --> Repo_Found
    Repo_Found -->|Yes| Parse_YAML
    Repo_Found -->|No| Org_Check
    Org_Check --> Parse_YAML
    Parse_YAML --> YAML_Result
    
    YAML_Result --> Top10
    Top10 --> Search
    Search --> Search_Result
```

**Diagram: Three-Tier Funding Link Resolution Strategy**
Sources: [skills/sponsor-finder/SKILL.md:118-163]()

### npm Registry Funding Field

For npm packages, the skill fetches package metadata:

```
GET https://registry.npmjs.org/{package-name}/latest
```

**Funding Field Formats**:
1. **String**: Direct URL
   ```json
   "funding": "https://github.com/sponsors/sindresorhus"
   ```

2. **Object**: Type and URL
   ```json
   "funding": {
     "type": "opencollective",
     "url": "https://opencollective.com/express"
   }
   ```

3. **Array**: Multiple URLs
   ```json
   "funding": [
     "https://github.com/sponsors/user1",
     "https://opencollective.com/project"
   ]
   ```

Sources: [skills/sponsor-finder/SKILL.md:122-127]()

### FUNDING.yml Resolution

The skill implements a two-tier FUNDING.yml lookup pattern following GitHub's community health file convention:

**Tier 1 — Per-Repository Check**:
```
get_file_contents({owner}/{repo}, ".github/FUNDING.yml")
```

**Tier 2 — Organization/User-Level Fallback**:
If Tier 1 returns 404, check the owner's default community health repository:
```
get_file_contents({owner}/.github, "FUNDING.yml")
```

This supports GitHub's [default community health files](https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/creating-a-default-community-health-file) feature where `{owner}/.github/FUNDING.yml` applies to all repositories under that owner.

**FUNDING.yml Field Mapping**:
```yaml
github: [username]          → https://github.com/sponsors/{username}
open_collective: slug       → https://opencollective.com/{slug}
ko_fi: username             → https://ko-fi.com/{username}
patreon: username           → https://patreon.com/{username}
tidelift: platform/package  → https://tidelift.com/subscription/pkg/{platform-package}
custom: [urls]              → use as-is
```

**Efficiency Rules**:
- Cache each `{owner}/.github` lookup and reuse for all repos under that owner.
- Process org-level lookups in batches of 10 owners at a time.

Sources: [skills/sponsor-finder/SKILL.md:129-161]()

### Web Search Fallback

For the top 10 unfunded dependencies (ranked by number of transitive dependents), the skill uses `web_search`:

```
"{package name}" github sponsors OR open collective OR funding
```

**Exclusion List**: Skip packages known to be corporate-maintained:
- React (Meta/Facebook)
- TypeScript (Microsoft)
- @types/* (DefinitelyTyped)

Sources: [skills/sponsor-finder/SKILL.md:149-154]()

---

## Link Verification Protocol

Before including any funding link in the output, the skill verifies it exists:

```mermaid
graph LR
    Collect["Collected Funding URL"]
    Verify["web_fetch URL"]
    Check{"Response Status"}
    Include["✅ Include in report"]
    Exclude["❌ Exclude silently"]
    
    Collect --> Verify
    Verify --> Check
    Check -->|"200, 3xx redirect"| Include
    Check -->|"404, not found"| Exclude
```

**Diagram: Link Verification Decision Flow**

**Verification Rules**:
- Valid page (200 OK) → ✅ Include
- 404 / "not found" / "not enrolled" → ❌ Exclude
- Redirect to valid page → ✅ Include final URL

**Processing**: Verify in batches of 5 at a time to balance throughput and rate limiting.

**Critical Constraint**: Never present unverified links—5 verified links are more valuable than 20 guessed links.
Sources: [skills/sponsor-finder/SKILL.md:165-174]()

---

## Report Generation

### Output Discipline

The skill minimizes intermediate output during data collection:

**Rules**:
- Show one brief status line per major phase (e.g., "Resolving 67 dependencies…")
- Never announce batches ("Batch 3 of 7…")
- Collect all data before producing the report
- Output the final report as a single cohesive block

Sources: [skills/sponsor-finder/SKILL.md:180-186]()

### Report Structure

```
## 💜 Sponsor Finder Report

**Repository:** {owner}/{repo} · {ecosystem} · {package}@{version}
**Scanned:** {date} · {total} deps ({direct} direct + {transitive} transitive)

---

### 🎯 Ways to Give Back

Sponsoring just {N} people/orgs supports {sponsorable} of your {total} dependencies.

1. **💜 @{user}** — {N} direct + {M} transitive deps · ⭐ Actively maintained
   {dep1}, {dep2}, {dep3}, ...
   https://github.com/sponsors/{user}

2. **🟠 Open Collective: {name}** — {N} direct + {M} transitive deps · ⚠️ Partially maintained
   {dep1}, {dep2}, {dep3}, ...
   https://opencollective.com/{name}

---

### 📊 Coverage

- **{sponsorable}/{total}** dependencies have funding options ({percentage}%)
- **{destinations}** unique funding destinations
- **{unfunded_direct}** direct deps don't have funding set up yet ({top_names}, ...)
- All links verified ✅
```

**Formatting Rules**:
- Lead with "🎯 Ways to Give Back" section—the primary actionable output.
- Bare URLs on their own line (not wrapped in markdown link syntax) for terminal clickability.
- Inline dependency names in comma-separated list under each sponsor.
- Health indicator inline (⭐/⚠️/💤) next to each destination.
- Sort by total dependencies covered (descending).
- Platform icons: 💜 GitHub Sponsors, 🟠 Open Collective, ☕ Ko-fi, 🔗 Other.
- Prioritize GitHub Sponsors when multiple funding sources exist for the same maintainer.
Sources: [skills/sponsor-finder/SKILL.md:188-232]()

```mermaid
graph TB
    AllData["All Collected Data:<br/>Dependencies + Repos + Funding + Health"]
    
    GroupByDest["Group by Funding Destination<br/>Deduplicate maintainers"]
    CountDeps["Count deps per destination<br/>Direct + Transitive"]
    SortByImpact["Sort by total deps covered<br/>Descending"]
    
    FormatEntry["For each destination:<br/>Icon + Handle + Dep count + Health<br/>Dep names inline<br/>Bare URL"]
    
    CalcCoverage["Calculate coverage stats:<br/>sponsorable/total<br/>unique destinations<br/>unfunded direct deps"]
    
    AssembleReport["Assemble full report:<br/>Header + Ways to Give Back + Coverage"]
    
    AllData --> GroupByDest
    GroupByDest --> CountDeps
    CountDeps --> SortByImpact
    SortByImpact --> FormatEntry
    FormatEntry --> CalcCoverage
    CalcCoverage --> AssembleReport
```

**Diagram: Report Assembly and Formatting Logic**
Sources: [skills/sponsor-finder/SKILL.md:188-232]()

---

## Error Handling and Fallback Strategies

| Error Condition | Fallback Strategy |
|----------------|-------------------|
| deps.dev 404 for package | Fall back to reading manifest directly + registry APIs |
| deps.dev rate limited | Note partial results, continue with fetched data |
| `get_file_contents` 404 for repo | Inform user repo may not exist or is private |
| Link verification fails | Exclude link silently |
| No funding found for top deps | Note as "don't have funding set up yet" |

**Core Principle**: Always produce a report even if partial—never fail silently.
Sources: [skills/sponsor-finder/SKILL.md:237-242]()

---

## Critical Design Rules

1. **NEVER present unverified links** — Fetch every URL before showing it
2. **NEVER guess from training knowledge** — Always check; funding pages change
3. **Always be encouraging, never shaming** — Frame results positively
4. **Lead with action** — "🎯 Ways to Give Back" is the primary output
5. **Use deps.dev as primary resolver** — Fall back to registry APIs only if unavailable
6. **Always use GitHub MCP tools** — `get_file_contents`, `web_fetch`, `web_search` only
7. **Be efficient** — Batch API calls, deduplicate repos, check each owner's `.github` repo once
8. **Focus on GitHub Sponsors** — Most actionable platform; show others but prioritize
9. **Deduplicate by maintainer** — Group to show real impact of sponsoring one person
10. **Show the actionable minimum** — Fewest sponsorships to support the most deps
11. **Minimize intermediate output** — Collect all data, then output one cohesive report

Sources: [skills/sponsor-finder/SKILL.md:244-259]()

---

## Integration with OSPO Sponsorship Plugin

The Sponsor Finder skill is bundled in the `ospo-sponsorship` plugin, which provides tools for Open Source Program Offices to identify and manage sponsorship of open source dependencies:

```json
{
  "name": "ospo-sponsorship",
  "description": "Tools and resources for Open Source Program Offices (OSPOs) to identify, evaluate, and manage sponsorship of open source dependencies through GitHub Sponsors, Open Collective, and other funding platforms.",
  "version": "1.0.0"
}
```

The plugin makes the skill available via the marketplace:
```bash
copilot plugin install ospo-sponsorship@awesome-copilot
```

Sources: [.github/plugin/marketplace.json:511-524](), [docs/README.plugins.md:58-62]()

---

# Page: Specialized Skills Examples

# Specialized Skills Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/agent-governance/SKILL.md](skills/agent-governance/SKILL.md)
- [skills/aspire/SKILL.md](skills/aspire/SKILL.md)
- [skills/aspire/references/architecture.md](skills/aspire/references/architecture.md)
- [skills/aspire/references/cli-reference.md](skills/aspire/references/cli-reference.md)
- [skills/aspire/references/dashboard.md](skills/aspire/references/dashboard.md)
- [skills/aspire/references/deployment.md](skills/aspire/references/deployment.md)
- [skills/aspire/references/integrations-catalog.md](skills/aspire/references/integrations-catalog.md)
- [skills/aspire/references/mcp-server.md](skills/aspire/references/mcp-server.md)
- [skills/aspire/references/polyglot-apis.md](skills/aspire/references/polyglot-apis.md)
- [skills/aspire/references/testing.md](skills/aspire/references/testing.md)
- [skills/aspire/references/troubleshooting.md](skills/aspire/references/troubleshooting.md)
- [skills/azure-devops-cli/SKILL.md](skills/azure-devops-cli/SKILL.md)
- [skills/azure-devops-cli/references/advanced-usage.md](skills/azure-devops-cli/references/advanced-usage.md)
- [skills/azure-devops-cli/references/boards-and-iterations.md](skills/azure-devops-cli/references/boards-and-iterations.md)
- [skills/azure-devops-cli/references/long-comments-on-windows.md](skills/azure-devops-cli/references/long-comments-on-windows.md)
- [skills/azure-devops-cli/references/org-and-security.md](skills/azure-devops-cli/references/org-and-security.md)
- [skills/azure-devops-cli/references/pipelines-and-builds.md](skills/azure-devops-cli/references/pipelines-and-builds.md)
- [skills/azure-devops-cli/references/repos-and-prs.md](skills/azure-devops-cli/references/repos-and-prs.md)
- [skills/azure-devops-cli/references/variables-and-agents.md](skills/azure-devops-cli/references/variables-and-agents.md)
- [skills/azure-devops-cli/references/workflows-and-patterns.md](skills/azure-devops-cli/references/workflows-and-patterns.md)
- [skills/eval-driven-dev/SKILL.md](skills/eval-driven-dev/SKILL.md)
- [skills/eval-driven-dev/references/3-define-evaluators.md](skills/eval-driven-dev/references/3-define-evaluators.md)
- [skills/eval-driven-dev/references/4-build-dataset.md](skills/eval-driven-dev/references/4-build-dataset.md)
- [skills/eval-driven-dev/references/5-run-tests.md](skills/eval-driven-dev/references/5-run-tests.md)
- [skills/eval-driven-dev/references/evaluators.md](skills/eval-driven-dev/references/evaluators.md)
- [skills/eval-driven-dev/references/testing-api.md](skills/eval-driven-dev/references/testing-api.md)
- [skills/eval-driven-dev/references/wrap-api.md](skills/eval-driven-dev/references/wrap-api.md)
- [skills/excalidraw-diagram-generator/SKILL.md](skills/excalidraw-diagram-generator/SKILL.md)
- [skills/excalidraw-diagram-generator/references/element-types.md](skills/excalidraw-diagram-generator/references/element-types.md)
- [skills/excalidraw-diagram-generator/references/excalidraw-schema.md](skills/excalidraw-diagram-generator/references/excalidraw-schema.md)
- [skills/excalidraw-diagram-generator/scripts/.gitignore](skills/excalidraw-diagram-generator/scripts/.gitignore)
- [skills/excalidraw-diagram-generator/scripts/README.md](skills/excalidraw-diagram-generator/scripts/README.md)
- [skills/excalidraw-diagram-generator/scripts/add-arrow.py](skills/excalidraw-diagram-generator/scripts/add-arrow.py)
- [skills/excalidraw-diagram-generator/scripts/add-icon-to-diagram.py](skills/excalidraw-diagram-generator/scripts/add-icon-to-diagram.py)
- [skills/excalidraw-diagram-generator/scripts/split-excalidraw-library.py](skills/excalidraw-diagram-generator/scripts/split-excalidraw-library.py)
- [skills/excalidraw-diagram-generator/templates/business-flow-swimlane-template.excalidraw](skills/excalidraw-diagram-generator/templates/business-flow-swimlane-template.excalidraw)
- [skills/excalidraw-diagram-generator/templates/class-diagram-template.excalidraw](skills/excalidraw-diagram-generator/templates/class-diagram-template.excalidraw)
- [skills/github-issues/SKILL.md](skills/github-issues/SKILL.md)
- [skills/github-issues/references/dependencies.md](skills/github-issues/references/dependencies.md)
- [skills/github-issues/references/images.md](skills/github-issues/references/images.md)
- [skills/github-issues/references/issue-fields.md](skills/github-issues/references/issue-fields.md)
- [skills/github-issues/references/issue-types.md](skills/github-issues/references/issue-types.md)
- [skills/github-issues/references/projects.md](skills/github-issues/references/projects.md)
- [skills/github-issues/references/search.md](skills/github-issues/references/search.md)
- [skills/github-issues/references/sub-issues.md](skills/github-issues/references/sub-issues.md)
- [skills/github-issues/references/templates.md](skills/github-issues/references/templates.md)
- [skills/lsp-setup/SKILL.md](skills/lsp-setup/SKILL.md)
- [skills/lsp-setup/references/lsp-servers.md](skills/lsp-setup/references/lsp-servers.md)
- [skills/microsoft-code-reference/SKILL.md](skills/microsoft-code-reference/SKILL.md)
- [skills/microsoft-docs/SKILL.md](skills/microsoft-docs/SKILL.md)
- [skills/microsoft-skill-creator/SKILL.md](skills/microsoft-skill-creator/SKILL.md)
- [skills/microsoft-skill-creator/references/skill-templates.md](skills/microsoft-skill-creator/references/skill-templates.md)
- [skills/vcpkg/SKILL.md](skills/vcpkg/SKILL.md)
- [skills/vcpkg/references/ci.md](skills/vcpkg/references/ci.md)
- [skills/vcpkg/references/registries.md](skills/vcpkg/references/registries.md)
- [skills/vcpkg/references/troubleshooting.md](skills/vcpkg/references/troubleshooting.md)
- [skills/webmcpify/SKILL.md](skills/webmcpify/SKILL.md)
- [skills/webmcpify/references/heal.md](skills/webmcpify/references/heal.md)
- [skills/webmcpify/references/integrate.md](skills/webmcpify/references/integrate.md)
- [skills/webmcpify/references/inventory.md](skills/webmcpify/references/inventory.md)
- [skills/webmcpify/references/runtime.md](skills/webmcpify/references/runtime.md)
- [skills/webmcpify/references/security.md](skills/webmcpify/references/security.md)
- [skills/webmcpify/references/verify.md](skills/webmcpify/references/verify.md)
- [skills/webmcpify/templates/webmcp-jsx.d.ts](skills/webmcpify/templates/webmcp-jsx.d.ts)
- [skills/webmcpify/templates/webmcp.d.ts](skills/webmcpify/templates/webmcp.d.ts)
- [skills/webmcpify/templates/webmcp.spec.ts](skills/webmcpify/templates/webmcp.spec.ts)

</details>



This document showcases diverse skill implementations across the repository, demonstrating patterns from simple instruction-only skills to complex multi-stage pipelines with bundled assets. Examples span governance frameworks, interactive tutorials, domain-specific technical guidance, and external API integrations.

For the foundational architecture of Agent Skills, see [Skills Architecture and Discovery](3.1). For skill file format details, see [SKILL.md Format and Asset Bundling](3.2). For the Fabric Lakehouse skill, see [Fabric Lakehouse Skill](3.5).

## Instruction-Only Skills

Simple skills that provide focused guidance without bundled assets demonstrate the minimal viable skill pattern. These skills rely entirely on clear instructions in the `SKILL.md` file.

### add-educational-comments

The `add-educational-comments` skill provides a straightforward example of instruction-only guidance.

**Purpose:** Add educational comments to code files to help others understand implementation details.

**Pattern:** The skill contains only a `SKILL.md` file with instructions—no bundled scripts, templates, or reference documentation. This demonstrates that skills can be effective with clear instructions alone.

**Invocation:** Agent discovers the skill when users request educational comments for files, either by specifying a file or prompting for one.

Sources: [docs/README.skills.md:29]()

### agent-governance

The `agent-governance` skill showcases governance and safety patterns for AI agent systems. It defines how agents should handle tool access, sensitive data, and policy enforcement.

```mermaid
graph TB
    UserRequest["User Request"]
    Intent["classify_intent()<br/>IntentSignal Detection"]
    Policy["check_tool()<br/>GovernancePolicy Engine"]
    Audit["Audit Trail Generation"]
    Execution["Tool Execution"]

    UserRequest --> Intent
    Intent -->|Safe| Policy
    Intent -->|Dangerous| Deny["Deny/Flag"]
    Policy -->|ALLOW| Audit
    Policy -->|REVIEW| Human["Human Approval"]
    Policy -->|DENY| Deny
    Audit --> Execution
    Human -->|Approved| Audit
```

**Key Coverage Areas:**

| Pattern | Description | Code Entity |
|---------|-------------|-------------|
| **Governance Policy** | Declarative policy controlling agent behavior | `class GovernancePolicy` [skills/agent-governance/SKILL.md:53-78]() |
| **Policy Composition** | Merging multiple policies (org-wide + team) | `def compose_policies` [skills/agent-governance/SKILL.md:85-105]() |
| **Intent Classification** | Detecting dangerous intent in prompts | `def classify_intent` [skills/agent-governance/SKILL.md:189-200]() |
| **Threat Signals** | Weighted patterns for threat detection | `THREAT_SIGNALS` [skills/agent-governance/SKILL.md:170-187]() |

The skill provides patterns applicable across PydanticAI, CrewAI, OpenAI Agents, LangChain, and AutoGen frameworks.

Sources: [skills/agent-governance/SKILL.md:1-203](), [docs/README.skills.md:30]()

### ai-ready

The `ai-ready` skill serves as a wrapper for an external resource that prepares a repository for AI contributions.

**Purpose:** Analyzes a codebase and generates `AGENTS.md`, `copilot-instructions.md`, CI workflows, and issue templates.

**Implementation:** Instead of bundling the logic, it instructs the user to add the external skill `johnpapa/ai-ready` via the Copilot CLI command `/skills add johnpapa/ai-ready` [skills/ai-ready/SKILL.md:14-18]().

Sources: [skills/ai-ready/SKILL.md:1-28]()

## Skills with Bundled Assets and References

Complex technical domains require extensive reference material and scripts bundled as assets.

### github-issues

The `github-issues` skill manages GitHub issues using a combination of MCP tools for read operations and the GitHub CLI (`gh api`) for write operations.

```mermaid
graph TD
    User["User Request"]
    ReadOp["Read Operation"]
    WriteOp["Write Operation"]

    MCP["MCP Server Tools<br/>@modelcontextprotocol/server-github"]
    GHCLI["GitHub CLI<br/>gh api"]

    User --> ReadOp
    User --> WriteOp
    ReadOp --> MCP
    WriteOp --> GHCLI

    subgraph "MCP Read Tools"
        mcp_read["mcp__github__issue_read"]
        mcp_list["mcp__github__list_issues"]
    end

    subgraph "CLI Write Commands"
        gh_post["POST /issues (Create)"]
        gh_patch["PATCH /issues/{n} (Update)"]
    end
```

**Key Features:**
- **Read Operations:** Uses `mcp__github__issue_read` and `mcp__github__list_issues` [skills/github-issues/SKILL.md:16-17]().
- **Write Operations:** Uses `gh api` for creating and updating issues, as the current MCP server does not support writes [skills/github-issues/SKILL.md:25-32]().
- **Issue Fields:** Detailed guidance on using REST and GraphQL to manage custom metadata like "Priority" or "Start Date" [skills/github-issues/references/issue-fields.md:1-213]().

Sources: [skills/github-issues/SKILL.md:1-191](), [skills/github-issues/references/issue-fields.md:1-213]()

### vcpkg

The `vcpkg` skill provides an expert assistant for Microsoft's C++ package manager, featuring deep reference documentation for CI/CD, registries, and troubleshooting.

**Reference Structure:**
- **Core Guidance:** Manifest vs. Classic mode, Visual Studio integration, and project setup [skills/vcpkg/SKILL.md:18-76]().
- **CI/CD & DevOps:** Binary caching configuration (Azure Blob, GitHub Packages) and multi-triplet CI matrices [skills/vcpkg/references/ci.md:5-125]().
- **Registries:** Custom git registries and overlay port creation [skills/vcpkg/references/registries.md:5-109]().
- **Troubleshooting:** Log file locations (e.g., `build-<triplet>-out.log`) and dependency lifecycle management [skills/vcpkg/references/troubleshooting.md:5-101]().

Sources: [skills/vcpkg/SKILL.md:1-165](), [skills/vcpkg/references/ci.md:1-125](), [skills/vcpkg/references/registries.md:1-141](), [skills/vcpkg/references/troubleshooting.md:1-102]()

### microsoft-docs

The `microsoft-docs` skill demonstrates a research-oriented skill that dynamically chooses between multiple MCP servers and CLI tools based on the target technology.

**Tool Selection Logic:**
- **Primary:** Uses the `microsoft_docs_search` tool for `learn.microsoft.com` content [skills/microsoft-docs/SKILL.md:12-22]().
- **Aspire:** Prefers the `Aspire MCP Server` tools like `search_docs` for `aspire.dev` content [skills/microsoft-docs/SKILL.md:53-63]().
- **External Docs:** Routes to `Context7` for VS Code (`code.visualstudio.com`) and GitHub (`docs.github.com`) queries [skills/microsoft-docs/SKILL.md:73-89]().
- **CLI Fallback:** Provides `mslearn` CLI commands if MCP is unavailable [skills/microsoft-docs/SKILL.md:24-43]().

Sources: [skills/microsoft-docs/SKILL.md:1-135]()

### lsp-setup

The `lsp-setup` skill is a utility for enabling code intelligence in the Copilot CLI by installing and configuring Language Server Protocol (LSP) servers.

**Implementation Details:**
- **OS Detection:** Uses `uname -s` or environment variables to branch logic for macOS, Linux, and Windows [skills/lsp-setup/SKILL.md:15]().
- **Server Registry:** References `references/lsp-servers.md` for specific install commands (e.g., `npm install -g pyright`) and JSON config snippets [skills/lsp-setup/references/lsp-servers.md:9-303]().
- **Configuration Management:** Merges server entries into `~/.copilot/lsp-config.json` or repo-level `lsp.json` [skills/lsp-setup/SKILL.md:24-44]().

Sources: [skills/lsp-setup/SKILL.md:1-71](), [skills/lsp-setup/references/lsp-servers.md:1-303]()

## Efficiency and Optimization Skills

These skills focus on auditing and improving repository resources like GitHub Actions and Codespaces.

### github-actions-efficiency

Focuses on reducing CI minutes and costs through workflow auditing.

**Audit Order:**
1. Missing dependency caches.
2. Missing `concurrency` cancellation.
3. Over-broad workflow triggers.
4. Duplicate workflow coverage [skills/github-actions-efficiency/references/actions.md:18-25]().

Sources: [skills/github-actions-efficiency/SKILL.md:1-80](), [skills/github-actions-efficiency/references/actions.md:1-78]()

### eval-driven-dev

The `eval-driven-dev` skill implements a complex multi-step pipeline for building automated evaluation suites for LLM applications using the `pixie-qa` framework.

```mermaid
graph TD
    Start["Step 1: Understand App & Define Criteria"]
    Inst["Step 2: Instrument App<br/>(references/wrap-api.md)"]
    Eval["Step 3: Define Evaluators<br/>(references/evaluators.md)"]
    Data["Step 4: Build Golden Dataset"]
    Run["Step 5: Run pixie test"]
    Plan["Step 6: Analysis & Action Plan"]

    Start --> Inst --> Eval --> Data --> Run --> Plan
```

**Workflow Highlights:**
- **Project Analysis:** Determines app purpose and entry points [skills/eval-driven-dev/SKILL.md:83-86]().
- **Instrumentation:** Uses `Runnable` wrappers to intercept external data while keeping LLM calls real [skills/eval-driven-dev/SKILL.md:17-23]().
- **Execution:** Final deliverable is a working `pixie test` run with pass/fail results [skills/eval-driven-dev/SKILL.md:25]().

Sources: [skills/eval-driven-dev/SKILL.md:1-86]()

## Comparison of Skill Patterns

| Skill Category | Examples | Key Characteristics |
|----------------|----------|-------------------|
| **Instruction-Only** | `add-educational-comments`, `agent-governance` | Purely text-based guidance in `SKILL.md`. |
| **External Wrapper** | `ai-ready` | Directs users to external resources or CLI commands. |
| **Reference-Heavy** | `vcpkg`, `github-issues`, `azure-devops-cli` | Bundles multiple `.md` files for deep domain knowledge. |
| **Tool Orchestrator** | `microsoft-docs`, `lsp-setup` | Selects between MCP servers, CLIs, and configuration files. |
| **Pipeline/Framework** | `eval-driven-dev` | Enforces a multi-step engineering workflow with specific tools (`pixie`). |

Sources: [skills/agent-governance/SKILL.md:1-203](), [skills/ai-ready/SKILL.md:1-28](), [skills/vcpkg/SKILL.md:1-165](), [skills/lsp-setup/SKILL.md:1-71](), [skills/eval-driven-dev/SKILL.md:1-86]()

---

# Page: Fabric Lakehouse Skill

# Fabric Lakehouse Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/fabric-lakehouse/SKILL.md](skills/fabric-lakehouse/SKILL.md)
- [skills/fabric-lakehouse/references/getdata.md](skills/fabric-lakehouse/references/getdata.md)
- [skills/fabric-lakehouse/references/pyspark.md](skills/fabric-lakehouse/references/pyspark.md)

</details>



This document describes the **Fabric Lakehouse skill**, a comprehensive knowledge resource for Microsoft Fabric Lakehouse development. The skill provides context about Lakehouse data components, Delta tables, OneLake storage, PySpark operations, optimization techniques, and Data Factory integration. It follows the agentskills.io specification and is discoverable by agents for building and optimizing Lakehouse solutions.

For general information about the Skills framework and discovery mechanism, see [Skills Architecture and Discovery](#3.1). For how skills bundle assets and define metadata, see [SKILL.md Format and Asset Bundling](#3.2). For other specialized skill examples, see [Specialized Skills Examples](#3.4).

---

## Skill Purpose and Scope

The Fabric Lakehouse skill is invoked when agents need to:

- Generate documentation or explanations about Microsoft Fabric Lakehouse capabilities [skills/fabric-lakehouse/SKILL.md:12-12]()
- Design and build Lakehouse solutions using best practices [skills/fabric-lakehouse/SKILL.md:13-13]()
- Understand core Lakehouse concepts (Delta tables, OneLake, shortcuts, schemas) [skills/fabric-lakehouse/SKILL.md:14-14]()
- Manage tabular and non-tabular data within a Lakehouse [skills/fabric-lakehouse/SKILL.md:15-15]()
- Implement PySpark code for data operations [skills/fabric-lakehouse/SKILL.md:99-101]()
- Optimize table performance using V-Order and OPTIMIZE commands [skills/fabric-lakehouse/SKILL.md:85-94]()
- Integrate Data Factory pipelines for ETL/ELT orchestration [skills/fabric-lakehouse/SKILL.md:103-105]()

The skill is stored as a folder at `skills/fabric-lakehouse/` with a main `SKILL.md` file and bundled reference assets in the `references/` subdirectory.

**Sources:** [skills/fabric-lakehouse/SKILL.md:1-16](), [skills/fabric-lakehouse/SKILL.md:99-106]()

---

## Skill Structure and Asset Organization

The skill follows the standard Skills framework structure with a main definition file and bundled reference materials:

### Asset Relationships Diagram
```mermaid
graph TB
    subgraph "skills/fabric-lakehouse/"
        SKILL["SKILL.md<br/>Main skill definition<br/>Frontmatter + Core concepts"]
        
        subgraph "references/"
            PySpark["pyspark.md<br/>Code examples<br/>Spark operations"]
            GetData["getdata.md<br/>Data Factory integration<br/>Pipeline patterns"]
        end
    end
    
    SKILL -->|"References (line 101)"| PySpark
    SKILL -->|"References (line 105)"| GetData
    
    Agent["Agent invokes skill<br/>via /fabric-lakehouse command"]
    Agent -->|"Reads"| SKILL
    Agent -->|"Accesses bundled"| PySpark
    Agent -->|"Accesses bundled"| GetData
```

### Frontmatter Metadata

The skill defines the following metadata structure:

```yaml
name: fabric-lakehouse
description: 'Use this skill to get context about Fabric Lakehouse...'
metadata:
  author: tedvilutis
  version: "1.0"
```

| Field | Value | Purpose |
|-------|-------|---------|
| `name` | `fabric-lakehouse` | Unique skill identifier for invocation [skills/fabric-lakehouse/SKILL.md:2-2]() |
| `description` | Multi-line text | Describes when and how to use the skill [skills/fabric-lakehouse/SKILL.md:3-3]() |
| `metadata.author` | `tedvilutis` | Skill contributor [skills/fabric-lakehouse/SKILL.md:5-5]() |
| `metadata.version` | `"1.0"` | Semantic versioning [skills/fabric-lakehouse/SKILL.md:6-6]() |

**Sources:** [skills/fabric-lakehouse/SKILL.md:1-7]()

---

## Core Lakehouse Concepts

The skill provides comprehensive documentation of Microsoft Fabric Lakehouse architecture and components:

### Lakehouse Entity Relationship Diagram
```mermaid
graph TB
    subgraph "OneLake Storage Layer"
        Tables["Tables Folder<br/>Delta format (default)<br/>CSV, Parquet (Spark only)"]
        Files["Files Folder<br/>Any file format<br/>Folder hierarchy"]
    end
    
    subgraph "Lakehouse Components"
        DeltaTables["Delta Tables<br/>ACID compliance<br/>Schema enforcement<br/>Time travel"]
        
        SQLEndpoint["SQL Analytics Endpoint<br/>Auto-generated<br/>Read-only T-SQL<br/>Query interface"]
        
        SemanticModel["Semantic Model<br/>Power BI integration<br/>Data modeling"]
        
        Shortcuts["Shortcuts<br/>Virtual links<br/>No data copy"]
    end
    
    subgraph "Table Organization"
        Schemas["Schemas<br/>Folder-based (optional)<br/>Default: dbo<br/>Schema Shortcuts"]
        
        InternalExt["Table Types<br/>Internal: data in Tables/<br/>External: via Shortcuts"]
    end
    
    subgraph "Advanced Features"
        MatViews["Fabric Materialized Views<br/>Pre-computed tables<br/>Auto-refresh schedule<br/>Defined in Notebook"]
        
        SparkViews["Spark Views<br/>Logical tables<br/>SQL query definition<br/>No data storage"]
    end
    
    Tables -->|"Contains"| DeltaTables
    Tables -->|"Organized by"| Schemas
    DeltaTables -->|"Types"| InternalExt
    InternalExt -->|"Uses"| Shortcuts
    
    DeltaTables -->|"Queried via"| SQLEndpoint
    DeltaTables -->|"Powers"| SemanticModel
    DeltaTables -->|"Optimized as"| MatViews
    DeltaTables -->|"Abstracted as"| SparkViews
```

### Key Component Definitions

| Component | Description | Storage Location |
|-----------|-------------|------------------|
| **Delta Tables** | Managed tables with ACID transactions, versioning, and time travel [skills/fabric-lakehouse/SKILL.md:35-35]() | `Tables/` folder (managed) or external via Shortcuts [skills/fabric-lakehouse/SKILL.md:43-44]() |
| **Files** | Unstructured/semi-structured data in any format [skills/fabric-lakehouse/SKILL.md:36-36]() | `Files/` folder with subfolder hierarchy [skills/fabric-lakehouse/SKILL.md:50-52]() |
| **SQL Endpoint** | Auto-generated read-only SQL interface for T-SQL queries [skills/fabric-lakehouse/SKILL.md:37-37]() | Auto-provisioned, read-only [skills/fabric-lakehouse/SKILL.md:27-27]() |
| **Shortcuts** | Virtual links to external/internal data without copying [skills/fabric-lakehouse/SKILL.md:38-38]() | Reference stored in `Tables/` or schemas [skills/fabric-lakehouse/SKILL.md:44-44]() |
| **Fabric Materialized Views** | Pre-computed tables for fast query performance [skills/fabric-lakehouse/SKILL.md:39-39]() | Defined in associated Notebook, stored as tables [skills/fabric-lakehouse/SKILL.md:54-57]() |
| **Spark Views** | Logical tables defined by SQL query, no data storage [skills/fabric-lakehouse/SKILL.md:58-60]() | Stored in Lakehouse next to Tables [skills/fabric-lakehouse/SKILL.md:60-60]() |

**Sources:** [skills/fabric-lakehouse/SKILL.md:17-61]()

---

## Shortcut Types and Cross-Platform Integration

The skill documents five types of shortcuts for linking external data [skills/fabric-lakehouse/SKILL.md:73-84]():

| Shortcut Type | Target | Use Case |
|---------------|--------|----------|
| **Internal** | Fabric Lakehouses/tables | Cross-workspace data sharing within Fabric [skills/fabric-lakehouse/SKILL.md:79-79]() |
| **ADLS Gen2** | Azure Data Lake Storage containers | Azure-native data access [skills/fabric-lakehouse/SKILL.md:80-80]() |
| **Amazon S3** | AWS S3 buckets | Cross-cloud data access (AWS) [skills/fabric-lakehouse/SKILL.md:81-81]() |
| **Dataverse** | Microsoft Dataverse | Business application data integration [skills/fabric-lakehouse/SKILL.md:82-82]() |
| **Google Cloud Storage** | GCS buckets | Cross-cloud data access (GCP) [skills/fabric-lakehouse/SKILL.md:83-83]() |

**Sources:** [skills/fabric-lakehouse/SKILL.md:73-84]()

---

## Security Model

The skill documents two security layers:

### Item Access (Control Plane)

Workspace-based role assignments:
- **Admin**, **Member**, **Contributor**, **Viewer** roles [skills/fabric-lakehouse/SKILL.md:66-66]()
- Access can also be granted via Lakehouse sharing capabilities [skills/fabric-lakehouse/SKILL.md:66-66]()

### Data Access (OneLake Security)

OneLake security model based on:
- Microsoft Entra ID (formerly Azure Active Directory) [skills/fabric-lakehouse/SKILL.md:68-70]()
- Role-based access control (RBAC) [skills/fabric-lakehouse/SKILL.md:70-70]()
- **Column-level security** and **Row-level security** for tables [skills/fabric-lakehouse/SKILL.md:70-71]()

**Sources:** [skills/fabric-lakehouse/SKILL.md:62-71]()

---

## PySpark Operations and Code Patterns

The `references/pyspark.md` file provides comprehensive code examples for Lakehouse operations:

### Spark Code Entity Mapping
```mermaid
graph TB
    subgraph "Spark Configuration"
        VOrder["spark.sql.parquet.vorder.enabled<br/>V-Order optimization"]
        OptWrite["spark.microsoft.delta.optimizeWrite.enabled<br/>Write optimization"]
    end
    
    subgraph "Data Reading Operations"
        ReadCSV["spark.read.format('csv')<br/>CSV files"]
        ReadJSON["spark.read.format('json')<br/>JSON files"]
        ReadParquet["spark.read.format('parquet')<br/>Parquet files"]
        ReadDelta["spark.read.table()<br/>Delta tables"]
        ReadSQL["spark.sql()<br/>SQL endpoint queries"]
    end
    
    subgraph "Data Writing Operations"
        WriteDelta["df.write.format('delta')<br/>mode: overwrite/append"]
        WritePartition["partitionBy('year', 'month')<br/>Partition strategy"]
        SaveAsTable["saveAsTable('table_name')<br/>Managed tables"]
    end
    
    subgraph "Delta Table CRUD"
        Update["spark.sql('UPDATE ...')<br/>Modify records"]
        Delete["spark.sql('DELETE ...')<br/>Remove records"]
        Merge["spark.sql('MERGE ...')<br/>Upsert operations"]
    end
    
    subgraph "Optimization Operations"
        Optimize["OPTIMIZE table_name<br/>Compact small files"]
        ZOrder["ZORDER BY (columns)<br/>Query optimization"]
        Vacuum["VACUUM table_name<br/>Clean old files"]
    end
    
    VOrder --> ReadDelta
    ReadCSV & ReadJSON & ReadParquet & ReadDelta & ReadSQL --> WriteDelta
    WriteDelta --> SaveAsTable
    WritePartition --> SaveAsTable
    SaveAsTable --> Update
    SaveAsTable --> Delete
    SaveAsTable --> Merge
    SaveAsTable --> Optimize
    Optimize --> ZOrder
    Optimize --> Vacuum
```

### Spark Configuration Best Practices

The skill recommends enabling Fabric optimizations:

```python
# Enable Fabric optimizations
spark.conf.set("spark.sql.parquet.vorder.enabled", "true")
spark.conf.set("spark.microsoft.delta.optimizeWrite.enabled", "true")
```

**Sources:** [skills/fabric-lakehouse/references/pyspark.md:1-7]()

### Reading Data from Multiple Formats

| Format | Code Pattern | File Path Reference |
|--------|-------------|---------------------|
| CSV | `spark.read.format("csv").option("header", "true").option("inferSchema", "true")` | [skills/fabric-lakehouse/references/pyspark.md:12-16]() |
| JSON | `spark.read.format("json")` | [skills/fabric-lakehouse/references/pyspark.md:18-19]() |
| Parquet | `spark.read.format("parquet")` | [skills/fabric-lakehouse/references/pyspark.md:21-22]() |
| Delta Table | `spark.read.table("my_delta_table")` | [skills/fabric-lakehouse/references/pyspark.md:24-25]() |
| SQL Query | `spark.sql("SELECT * FROM lakehouse.my_table")` | [skills/fabric-lakehouse/references/pyspark.md:27-28]() |

**Sources:** [skills/fabric-lakehouse/references/pyspark.md:9-29]()

---

## Performance Optimization Techniques

The skill documents three primary optimization strategies:

### V-Order Optimization

Presorts data for improved query performance with semantic models [skills/fabric-lakehouse/SKILL.md:87-89]():

```python
spark.conf.set("spark.sql.parquet.vorder.enabled", "true")
```

**Sources:** [skills/fabric-lakehouse/SKILL.md:87-89](), [skills/fabric-lakehouse/references/pyspark.md:111-116]()

### Table Optimization Commands

SQL commands for optimization:

```sql
-- Compact small files
OPTIMIZE silver_transactions

-- Optimize with Z-ordering on query columns
OPTIMIZE silver_transactions ZORDER BY (customer_id, transaction_date)

-- Vacuum old files (default 7 days retention)
VACUUM silver_transactions
```

| Command | Purpose | Impact |
|---------|---------|--------|
| `OPTIMIZE` | Compacting small files into larger ones [skills/fabric-lakehouse/SKILL.md:91-92]() | Improves read performance [skills/fabric-lakehouse/references/pyspark.md:123-123]() |
| `ZORDER BY` | Sorting data by specified columns [skills/fabric-lakehouse/SKILL.md:92-92]() | Accelerates filtered queries [skills/fabric-lakehouse/references/pyspark.md:126-126]() |
| `VACUUM` | Deleting old file versions [skills/fabric-lakehouse/SKILL.md:93-93]() | Frees storage space [skills/fabric-lakehouse/references/pyspark.md:129-132]() |

**Sources:** [skills/fabric-lakehouse/SKILL.md:91-94](), [skills/fabric-lakehouse/references/pyspark.md:118-134]()

---

## Data Loading Patterns

### Incremental Load Pattern

Implements watermark-based loading to process only new records [skills/fabric-lakehouse/references/pyspark.md:136-161]():

```python
# Get last processed watermark
last_watermark = spark.sql("""
    SELECT MAX(processed_timestamp) as watermark 
    FROM silver_orders
""").collect()[0]["watermark"]

# Load only new records
new_records = spark.read.format("delta") \
    .table("bronze_orders") \
    .filter(col("created_at") > last_watermark)
```

**Sources:** [skills/fabric-lakehouse/references/pyspark.md:136-161]()

### SCD Type 2 Pattern

Implements Slowly Changing Dimension Type 2 for historical tracking [skills/fabric-lakehouse/references/pyspark.md:163-189]():

```python
# Close existing records
spark.sql("""
    UPDATE dim_customer
    SET is_current = false, end_date = current_timestamp()
    WHERE customer_id IN (SELECT customer_id FROM staging_customer)
    AND is_current = true
""")
```

**Sources:** [skills/fabric-lakehouse/references/pyspark.md:163-189]()

---

## Data Factory Integration

The `references/getdata.md` file documents ETL/ELT orchestration using Microsoft Fabric Data Factory:

### Data Factory Activity Mapping
```mermaid
graph TB
    subgraph "Data Factory Pipeline Activities"
        GetMeta["Get Metadata<br/>File/folder info"]
        ForEach["ForEach Loop<br/>Iterate items"]
        IfCond["If Condition<br/>Branching logic"]
        StoredProc["Stored Procedure<br/>SQL execution"]
        Maintenance["Lakehouse Maintenance<br/>OPTIMIZE/VACUUM"]
        Copy["Copy Data<br/>Data movement"]
        Notebook["Notebook Activity<br/>Spark processing"]
    end
    
    subgraph "Example Pipeline Workflow"
        Daily["Daily_ETL_Pipeline"]
        Check["Get Metadata<br/>(check new files)"]
        Loop["ForEach<br/>(process each)"]
        Bronze["Copy Data<br/>(bronze layer)"]
        Silver["Notebook<br/>(silver transform)"]
        Gold["Notebook<br/>(gold aggregation)"]
        Optimize["Lakehouse Maintenance<br/>(optimize tables)"]
        
        Daily --> Check
        Check --> Loop
        Loop --> Bronze
        Bronze --> Silver
        Silver --> Gold
        Gold --> Optimize
    end
```

### Pipeline Activities Reference

| Activity | Description |
|----------|-------------|
| **Copy Data** | Move data between sources and Lakehouse [skills/fabric-lakehouse/references/getdata.md:15-15]() |
| **Notebook** | Execute Spark notebooks [skills/fabric-lakehouse/references/getdata.md:16-16]() |
| **Dataflow** | Run Dataflow Gen2 transformations [skills/fabric-lakehouse/references/getdata.md:17-17]() |
| **Stored Procedure** | Execute SQL procedures [skills/fabric-lakehouse/references/getdata.md:18-18]() |
| **Lakehouse Maintenance** | Optimize and vacuum Delta tables [skills/fabric-lakehouse/references/getdata.md:22-22]() |

**Sources:** [skills/fabric-lakehouse/references/getdata.md:1-35]()

---

# Page: Custom Instructions

# Custom Instructions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.hooks.md](docs/README.hooks.md)
- [docs/README.instructions.md](docs/README.instructions.md)
- [hooks/attester-import-check/README.md](hooks/attester-import-check/README.md)
- [hooks/attester-import-check/check-imports.py](hooks/attester-import-check/check-imports.py)
- [hooks/attester-import-check/hooks.json](hooks/attester-import-check/hooks.json)
- [hooks/tool-guardian/README.md](hooks/tool-guardian/README.md)
- [hooks/tool-guardian/guard-tool.sh](hooks/tool-guardian/guard-tool.sh)
- [hooks/tool-guardian/hooks.json](hooks/tool-guardian/hooks.json)
- [instructions/attester-verify-packages.instructions.md](instructions/attester-verify-packages.instructions.md)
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

</details>



Custom Instructions are markdown files with YAML frontmatter that define coding standards, best practices, and framework-specific guidelines. They automatically apply to GitHub Copilot's suggestion generation when editing files that match specified glob patterns. Instructions represent the passive customization layer—they enhance Copilot behavior without requiring explicit user invocation.

For explicit task templates, see [Prompt Files System](#5). For AI personas with MCP tool access, see [Custom Agents](#2). For bundled capabilities with reference materials, see [Agent Skills](#3).

**Sources:** [website/src/content/docs/learning-hub/defining-custom-instructions.md:20-22](), [docs/README.instructions.md:1-3]()

## Instructions Overview and Application

Instructions files use the `.instructions.md` extension and reside in `.github/instructions/` or `~/.github/instructions/` (user-level). Each instruction file contains YAML frontmatter with an `applyTo` field that specifies glob patterns for file matching, followed by markdown content with coding guidelines.

### Activation Model

| Aspect | Behavior |
|--------|----------|
| **Trigger** | File open event in IDE or context scanning |
| **Matching** | `applyTo` glob patterns against file path |
| **Loading** | Matched instruction content added to Copilot context |
| **Scope** | Active for duration of file editing session |
| **Composition** | Multiple instructions can apply to single file |
| **Invocation** | Automatic based on pattern match |

### Instruction Application Flow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant IDE as "VS Code / IDE"
    participant Loader as "Instruction Loader"
    participant Matcher as "Pattern Matcher"
    participant Copilot as "GitHub Copilot"
    
    Dev->>IDE: "Opens src/utils.ts"
    IDE->>Loader: "File open event"
    Loader->>Matcher: "Scan .github/instructions/"
    
    Note over Matcher: "Evaluates applyTo patterns"
    
    Matcher->>Matcher: "typescript.instructions.md<br/>applyTo: **/*.ts ✓"
    Matcher->>Matcher: "testing.instructions.md<br/>applyTo: **/*.test.ts ✗"
    
    Matcher-->>Copilot: "Load matched instructions"
    Copilot->>Copilot: "Merge guidelines into context"
    
    Dev->>IDE: "Types code"
    Copilot-->>Dev: "Suggestions using matched guidelines"
```

**Title:** Instruction Loading and Application Sequence

When a file is opened, the IDE scans installed instruction files, evaluates their `applyTo` patterns against the file path, and loads matched instructions into Copilot's context. For details, see [Instructions Overview and Application](#4.1).

**Sources:** [docs/README.instructions.md:15-17](), [website/src/content/docs/learning-hub/defining-custom-instructions.md:34-37]()

## Instruction File Format and Frontmatter

Instructions files consist of YAML frontmatter delimited by `---` markers, followed by markdown content. The frontmatter controls when and how the instruction applies; the markdown body contains the actual guidelines.

### Frontmatter Schema

```yaml
---
description: 'Brief description of what these instructions cover'
applyTo: '**/*.js, **/*.ts'
---
```

| Field | Required | Type | Description |
|-------|----------|------|-------------|
| `description` | **Required** | String | Summary shown in UI; must be wrapped in single quotes |
| `applyTo` | **Required** | String/Array | Comma-separated glob patterns or YAML array for file matching |

### Pattern-Based Instruction Composition

Multiple instruction files can match a single file path. Modern versions support **@-style imports** (v1.0.66+) to embed content from shared markdown files, enabling modular composition of standards. For details, see [Instruction File Format and Frontmatter](#4.2).

**Sources:** [website/src/content/docs/learning-hub/defining-custom-instructions.md:53-61](), [website/src/content/docs/learning-hub/defining-custom-instructions.md:147-150]()

## Language-Specific Instructions

Language-specific instruction files provide coding standards, conventions, and idiomatic patterns for programming languages. They typically cover style, tooling, error handling, and security practices.

### R Language Instructions

The R instructions provide guidance for R, R Markdown, and Quarto documents, ensuring consistent style (tidyverse vs base R) and reproducibility.

### MongoDB DBA Instructions

The MongoDB DBA instructions focus on database administration tasks like cluster management, backup/restore, and performance tuning, recommending modern features like WiredTiger over deprecated ones.

For details and more examples, see [Language-Specific Instructions](#4.3).

**Sources:** [docs/README.instructions.md:28-28](), [docs/README.instructions.md:38-38]()

## Context Management

Instructions contribute to Copilot's overall context alongside editor context, semantic context, and workspace context. They provide a mechanism to inject "durable project memory" and standards that persist across sessions.

### Context Layering

```mermaid
graph TB
    subgraph "Context Sources"
        EC["Editor Context<br/>(Current File)"]
        IC["Instruction Context<br/>(applyTo matches)"]
        SC["Semantic Context<br/>(Definitions/Symbols)"]
        WC["Workspace Context<br/>(.github/copilot-instructions.md)"]
    end
    
    subgraph "Copilot Reasoning"
        LLM["GitHub Copilot LLM"]
    end
    
    EC --> LLM
    IC --> LLM
    SC --> LLM
    WC --> LLM
    
    LLM --> Sug["Code Suggestion / Chat Response"]
```

**Title:** Context Aggregation for Code Entities

Instructions act as a filter and guide for how other context sources (like the current file or workspace symbols) are interpreted and used by the model. For details, see [Context Management](#4.4).

**Sources:** [website/src/content/docs/learning-hub/copilot-configuration-basics.md:56-62](), [website/src/content/docs/learning-hub/defining-custom-instructions.md:20-22]()

## Related Documentation

- For creating task-specific templates, see [Prompt Files System](#5)
- For specialized AI personas with tools, see [Custom Agents](#2)
- For bundled workflows with resources, see [Agent Skills](#3)
- For automated repository automation, see [Agentic Workflows](#6)
- For lifecycle event automation, see [Hooks and Event-Driven Automation](#7)

**Sources:** [website/src/content/docs/learning-hub/what-are-agents-skills-instructions.md:1-10]()

---

# Page: Instructions Overview and Application

# Instructions Overview and Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/README.hooks.md](docs/README.hooks.md)
- [docs/README.instructions.md](docs/README.instructions.md)
- [eng/constants.mjs](eng/constants.mjs)
- [eng/generate-website-data.mjs](eng/generate-website-data.mjs)
- [eng/update-readme.mjs](eng/update-readme.mjs)
- [eng/yaml-parser.mjs](eng/yaml-parser.mjs)
- [extensions/external.json](extensions/external.json)
- [hooks/attester-import-check/README.md](hooks/attester-import-check/README.md)
- [hooks/attester-import-check/check-imports.py](hooks/attester-import-check/check-imports.py)
- [hooks/attester-import-check/hooks.json](hooks/attester-import-check/hooks.json)
- [hooks/tool-guardian/README.md](hooks/tool-guardian/README.md)
- [hooks/tool-guardian/guard-tool.sh](hooks/tool-guardian/guard-tool.sh)
- [hooks/tool-guardian/hooks.json](hooks/tool-guardian/hooks.json)
- [instructions/attester-verify-packages.instructions.md](instructions/attester-verify-packages.instructions.md)
- [website/scripts/a11y-audit.mjs](website/scripts/a11y-audit.mjs)
- [website/src/pages/extension/[id].astro](website/src/pages/extension/[id].astro)
- [website/src/pages/extensions.astro](website/src/pages/extensions.astro)
- [website/src/scripts/pages/card-render.ts](website/src/scripts/pages/card-render.ts)
- [website/src/scripts/pages/extensions-render.ts](website/src/scripts/pages/extensions-render.ts)
- [website/src/scripts/pages/extensions.ts](website/src/scripts/pages/extensions.ts)

</details>



This page explains how custom instructions work in GitHub Copilot, including the file format, the `applyTo` pattern matching system that determines when instructions are loaded, and how they integrate into Copilot's context window during different interaction modes.

---

## What Instructions Are

Instructions are persistent configuration files (`.instructions.md`) that automatically provide background context to GitHub Copilot when working with files that match their scope patterns. Unlike skills (which require explicit invocation) or agents (which require explicit selection), instructions work passively—they're always active for matching files without user intervention.

**Core Characteristics:**
- **Automatic activation**: No slash commands or @mentions required [docs/README.instructions.md:17-17]().
- **File-pattern scoped**: Apply only to files matching the `applyTo` glob pattern [AGENTS.md:71-71]().
- **Persistent across sessions**: Same instructions apply every time you work on matching files.
- **Shared with team**: Stored in `.github/copilot-instructions.md` or `.github/instructions/` for version control [docs/README.instructions.md:15-16]().
- **Complement other customizations**: Work alongside agents, skills, and hooks [AGENTS.md:5-12]().

**Use Cases:**
- Coding standards and naming conventions.
- Framework-specific best practices (e.g., .NET MAUI patterns) [docs/README.instructions.md:23-23]().
- Accessibility standards (WCAG 2.2 AA) [docs/README.instructions.md:24-24]().
- Agent safety and governance policies [docs/README.instructions.md:25-25]().

Sources: [docs/README.instructions.md:1-26](), [AGENTS.md:68-73]()

---

## Instructions Architecture

### Instruction Lifecycle

```mermaid
graph TB
    User["Developer opens file<br/>example: src/api/users.ts"]
    
    subgraph "Pattern Matching Engine"
        Scanner["Instruction Scanner"]
        Matcher["applyTo Pattern Matcher"]
        Loader["Context Loader"]
    end
    
    subgraph "Instruction Repository"
        Inst1["typescript-api.instructions.md<br/>applyTo: **/*-api.ts"]
        Inst2["security-owasp.instructions.md<br/>applyTo: **"]
        Inst3["reactjs.instructions.md<br/>applyTo: **/*.tsx"]
    end
    
    subgraph "Copilot Context Window"
        EditorCtx["Editor Context<br/>(open files)"]
        InstrCtx["Instructions Context<br/>(matching instructions)"]
        ConvCtx["Conversation Context<br/>(chat history)"]
    end
    
    User --> Scanner
    Scanner --> Inst1
    Scanner --> Inst2
    Scanner --> Inst3
    
    Inst1 --> Matcher
    Inst2 --> Matcher
    Inst3 --> Matcher
    
    Matcher -->|"matches: users.ts"| Loader
    Matcher -->|"matches: users.ts"| Loader
    Matcher -->|"no match"| X["Excluded"]
    
    Loader --> InstrCtx
    EditorCtx --> CopilotEngine["GitHub Copilot AI"]
    InstrCtx --> CopilotEngine
    ConvCtx --> CopilotEngine
    
    CopilotEngine --> Suggestions["Inline Suggestions<br/>Chat Responses"]
```

**Instruction Lifecycle: File Open to Suggestion Generation**

When a developer opens a file, the instruction scanner evaluates all `*.instructions.md` files in the workspace against the file path using their `applyTo` patterns [AGENTS.md:71-71](). Matching instructions are loaded into Copilot's context window alongside editor context and conversation history, where they influence all suggestions and responses for that file [docs/README.instructions.md:17-17]().

Sources: [docs/README.instructions.md:15-17](), [AGENTS.md:68-73]()

---

## File Format and Structure

Instructions use Markdown files with YAML frontmatter. The file extension must be `.instructions.md` [AGENTS.md:68-68]().

### File Naming Convention
Use descriptive, lowercase filenames with hyphens [CONTRIBUTING.md:67-67]().
```
<descriptive-name>.instructions.md
```

### Directory Locations

Instructions can be stored in multiple locations with different precedence:

| Location | Scope | Precedence | Use Case |
|----------|-------|------------|----------|
| `.github/copilot-instructions.md` | Repository-level | High | Single file for all repository rules [docs/README.instructions.md:15-15]() |
| `.github/instructions/` | Repository-level | High | Task-specific modular rules [docs/README.instructions.md:16-16]() |
| `instructions/` | Repository-level | High | Shared collections in the Awesome-Copilot repo [AGENTS.md:19-19]() |

### Minimal Instruction File

```markdown
---
description: 'Brief summary of what this instruction covers'
applyTo: '**.js, **.ts'
---

# Your Technology Name

## Instructions
- Provide clear, specific guidance
- Include best practices
```

**Required Frontmatter Fields:**
- `description` (string): Must be wrapped in single quotes and not empty [AGENTS.md:70-70]().
- `applyTo` (string): Specifying file patterns using glob syntax [AGENTS.md:71-71]().

Sources: [CONTRIBUTING.md:71-89](), [AGENTS.md:68-73]()

---

## The applyTo Pattern Matching System

The `applyTo` field determines which files receive the instruction's context using glob pattern syntax.

### Pattern Matching Implementation

The build system and website data generator parse these patterns to facilitate discovery and validation.

```mermaid
graph LR
    subgraph "Pattern Parsing logic in eng/generate-website-data.mjs"
        Input["applyTo string/array"]
        Func["parseApplyToPatterns()"]
        Split["Split by comma"]
        Trim["Trim whitespace"]
        Output["Normalized Array"]
    end

    Input --> Func
    Func --> Split
    Split --> Trim
    Trim --> Output
```

**Conceptual Pattern Matching Logic in Code**

The `parseApplyToPatterns` function in the build scripts handles both array and comma-separated string formats [eng/generate-website-data.mjs:243-256]().

Sources: [eng/generate-website-data.mjs:243-264](), [AGENTS.md:71-71]()

---

## Context Loading Behavior

### Loading Behavior by Interaction Mode

| Mode | Loading Trigger | Scope |
|------|----------------|-------|
| **Inline Suggestions** | Cursor position in file | Instructions matching current file |
| **Copilot Chat** | Active file when chat opened | Instructions matching active file |
| **Copilot Coding Agent** | Session events (start/tool use) | Instructions matching files in the session context |

### Comparison with Agents and Skills

Instructions differ significantly from other Copilot primitives in terms of invocation and lifecycle:

| Feature | Instructions | Agents | Skills |
|---------|--------------|--------|--------|
| **Invocation** | Passive/Automatic [docs/README.instructions.md:17-17]() | Explicit (`@agent`) [eng/constants.mjs:78-78]() | Explicit (`/command`) [AGENTS.md:126-126]() |
| **Lifecycle** | Persistent for matching files | Session-based | Task-based (On-demand) [eng/constants.mjs:101-101]() |
| **Scope** | File-pattern based (`applyTo`) [AGENTS.md:71-71]() | Persona-based [CONTRIBUTING.md:98-98]() | Capability-based [eng/constants.mjs:84-86]() |
| **Assets** | Markdown only | MCP Tools [AGENTS.md:7-7]() | Bundled scripts/data [AGENTS.md:80-82]() |

Sources: [AGENTS.md:5-12](), [eng/constants.mjs:8-141]()

---

## Best Practices for Application

### Instruction Design
1. **Be specific**: Generic instructions are less helpful than specific, actionable guidance [CONTRIBUTING.md:53-53]().
2. **Follow naming conventions**: Use descriptive, lowercase filenames with hyphens (e.g., `python-django.instructions.md`) [CONTRIBUTING.md:67-67]().
3. **Use bullet points**: Organize content for easy reading by the LLM [CONTRIBUTING.md:84-84]().
4. **Test your content**: Ensure instructions work well with GitHub Copilot before committing [CONTRIBUTING.md:54-54]().

### Common Pitfalls
- **Duplicating Model Strengths**: Avoid instructions that tell Copilot to do work frontier models already handle well (e.g., generic TypeScript) without domain-specific uplift [CONTRIBUTING.md:48-48]().
- **Missing Required Fields**: Ensure `description` and `applyTo` are present in the frontmatter to pass CI validation [AGENTS.md:70-71]().

Sources: [CONTRIBUTING.md:40-59](), [AGENTS.md:68-73]()

---

# Page: Instruction File Format and Frontmatter

# Instruction File Format and Frontmatter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/README.hooks.md](docs/README.hooks.md)
- [docs/README.instructions.md](docs/README.instructions.md)
- [eng/constants.mjs](eng/constants.mjs)
- [eng/generate-website-data.mjs](eng/generate-website-data.mjs)
- [eng/update-readme.mjs](eng/update-readme.mjs)
- [eng/yaml-parser.mjs](eng/yaml-parser.mjs)
- [extensions/external.json](extensions/external.json)
- [hooks/attester-import-check/README.md](hooks/attester-import-check/README.md)
- [hooks/attester-import-check/check-imports.py](hooks/attester-import-check/check-imports.py)
- [hooks/attester-import-check/hooks.json](hooks/attester-import-check/hooks.json)
- [hooks/tool-guardian/README.md](hooks/tool-guardian/README.md)
- [hooks/tool-guardian/guard-tool.sh](hooks/tool-guardian/guard-tool.sh)
- [hooks/tool-guardian/hooks.json](hooks/tool-guardian/hooks.json)
- [instructions/attester-verify-packages.instructions.md](instructions/attester-verify-packages.instructions.md)
- [website/scripts/a11y-audit.mjs](website/scripts/a11y-audit.mjs)
- [website/src/pages/extension/[id].astro](website/src/pages/extension/[id].astro)
- [website/src/pages/extensions.astro](website/src/pages/extensions.astro)
- [website/src/scripts/pages/card-render.ts](website/src/scripts/pages/card-render.ts)
- [website/src/scripts/pages/extensions-render.ts](website/src/scripts/pages/extensions-render.ts)
- [website/src/scripts/pages/extensions.ts](website/src/scripts/pages/extensions.ts)

</details>



This page documents the file format, frontmatter requirements, and structural conventions for custom instruction files (`.instructions.md`). Instructions are persistent coding standards and best practices that automatically apply to files matching specific patterns.

## Purpose and Scope

Instruction files enable teams to codify project-specific coding standards, framework conventions, and best practices that GitHub Copilot should follow when suggesting code. Each instruction file is a markdown document with YAML frontmatter that defines application scope and metadata. [docs/README.instructions.md:1-3](), [AGENTS.md:8-9]()

## File Naming Convention

Instruction files must follow a strict naming pattern to be recognized by the repository build system and IDE extensions:

```
<descriptive-name>.instructions.md
```

**Requirements:**
- Use lowercase letters only. [CONTRIBUTING.md:67]()
- Separate words with hyphens (`-`). [CONTRIBUTING.md:67]()
- End with the `.instructions.md` suffix. [AGENTS.md:68-69]()
- Use descriptive names that indicate the technology or domain (e.g., `python-django.instructions.md`). [CONTRIBUTING.md:67]()

Sources: [AGENTS.md:68-72](), [CONTRIBUTING.md:62-67]()

## Frontmatter Structure

### YAML Frontmatter Format

Every instruction file begins with YAML frontmatter delimited by triple dashes. The frontmatter is parsed using `vfile-matter` within the repository's engineering scripts. [eng/yaml-parser.mjs:23-30]()

```yaml
---
description: 'Brief description of what these instructions cover'
applyTo: '**/*.ts, **/*.html, **/*.scss'
---
```

**Frontmatter Data Flow**
The following diagram illustrates how instruction metadata is extracted and utilized by the build system.

```mermaid
graph LR
    subgraph "Natural Language Space"
        InstructionFile["*.instructions.md<br/>Markdown File"]
        Description["'description' string"]
        ApplyTo["'applyTo' patterns"]
    end

    subgraph "Code Entity Space"
        Parser["parseFrontmatter()<br/>eng/yaml-parser.mjs"]
        VFileMatter["matter(file)<br/>vfile-matter"]
        MetadataObj["Frontmatter Object<br/>{description, applyTo}"]
        ReadmeGen["generateInstructionsSection()<br/>eng/update-readme.mjs"]
    end
    
    InstructionFile -->|"fs.readFileSync()"| Parser
    Parser --> VFileMatter
    VFileMatter -->|"file.data.matter"| MetadataObj
    MetadataObj -->|"Used for table row"| ReadmeGen
```
Sources: [eng/yaml-parser.mjs:23-57](), [eng/update-readme.mjs:131-141]()

### Required Fields

| Field | Type | Description | Validation |
|-------|------|-------------|------------|
| `description` | string | Brief summary of the instruction's purpose | Must be non-empty, wrapped in single quotes. [AGENTS.md:70]() |
| `applyTo` | string or array | Glob patterns for file matching | Must specify at least one pattern. [AGENTS.md:71]() |

**Field Details:**

*   **`description`**: Must be a non-empty string. During parsing in `parseFrontmatter`, trailing whitespace and newlines are stripped using the regex `/[\s\r\n]+$/g`. [eng/yaml-parser.mjs:43-50]()
*   **`applyTo`**: Defines the scope. The build system's `parseApplyToPatterns` function handles both comma-separated strings and arrays of strings. [eng/generate-website-data.mjs:243-255]()

Sources: [AGENTS.md:68-72](), [eng/yaml-parser.mjs:36-50](), [eng/generate-website-data.mjs:243-255]()

### Pattern Matching Logic

The `applyTo` field uses glob pattern syntax to match files. The following diagram shows how the build system processes these patterns to determine applicable file extensions for the website discovery UI.

```mermaid
graph TD
    subgraph "Input Space"
        Field["applyTo Field"]
    end

    subgraph "Logic Space (Code Entities)"
        ParseFunc["parseApplyToPatterns()<br/>eng/generate-website-data.mjs"]
        TypeCheck{"Is Array?"}
        SplitStr["split(',')"]
        MapTrim["map(p => p.trim())"]
        ExtExtract["extractExtensionFromPattern()"]
    end

    Field --> ParseFunc
    ParseFunc --> TypeCheck
    TypeCheck -- "No (String)" --> SplitStr
    TypeCheck -- "Yes" --> MapTrim
    SplitStr --> MapTrim
    MapTrim --> ExtExtract
    ExtExtract -->|".ts, .js, etc"| FinalExts["Website Filter Tags"]
```
Sources: [eng/generate-website-data.mjs:243-288]()

## Content Structure

After the frontmatter, the instruction content follows standard markdown. This content is natural language guidance for the Copilot model.

### Recommended Content Patterns

1.  **Technology Standards**: Focus on idiomatic code, library preferences (e.g., `tidyverse` vs `base R`), and version-specific features. [instructions/r.instructions.md:10-25]()
2.  **Workflow Instructions**: Define required fields for specific file types (e.g., guidelines for creating prompt files). [instructions/prompt.instructions.md:12-25]()
3.  **Safety & Governance**: Guidelines for building safe AI systems, tool-calling boundaries, and auditability. [instructions/agent-safety.instructions.md:1-10]()

### Content Guidelines

*   **DO**: Use clear section headings (`##`, `###`). [CONTRIBUTING.md:68]()
*   **DO**: Use bullet points for easy reading. [CONTRIBUTING.md:84]()
*   **DO**: Provide specific, actionable guidance. [CONTRIBUTING.md:53]()
*   **DON'T**: Duplicate existing model strengths (e.g., generic TypeScript) without meaningful uplift. [CONTRIBUTING.md:48]()

Sources: [CONTRIBUTING.md:51-59](), [CONTRIBUTING.md:68-89]()

## Build System Integration

### README Generation
The `eng/update-readme.mjs` script scans the `instructions/` directory, parses each file's frontmatter, and generates the markdown tables found in `docs/README.instructions.md` and the root `README.md`. [eng/update-readme.mjs:6-21]()

### Validation
Validation is performed by `parseFrontmatter` in `eng/yaml-parser.mjs`. If a file lacks a name or description, a warning is logged to the console, and the resource is skipped during the build. [eng/yaml-parser.mjs:137-142]()

### Install Badge Generation
The build system generates VS Code install badges using the `AKA_INSTALL_URLS` constants. These URLs trigger the `vscode:chat-instructions/install` protocol handler. [eng/constants.mjs:180-184](), [docs/README.instructions.md:21]()

Sources: [eng/update-readme.mjs:130-145](), [eng/yaml-parser.mjs:23-57](), [eng/constants.mjs:8-26]()

---

# Page: Language-Specific Instructions

# Language-Specific Instructions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [instructions/a11y.instructions.md](instructions/a11y.instructions.md)
- [instructions/aspnet-rest-apis.instructions.md](instructions/aspnet-rest-apis.instructions.md)
- [instructions/astro.instructions.md](instructions/astro.instructions.md)
- [instructions/containerization-docker-best-practices.instructions.md](instructions/containerization-docker-best-practices.instructions.md)
- [instructions/copilot-sdk-csharp.instructions.md](instructions/copilot-sdk-csharp.instructions.md)
- [instructions/copilot-sdk-go.instructions.md](instructions/copilot-sdk-go.instructions.md)
- [instructions/copilot-sdk-nodejs.instructions.md](instructions/copilot-sdk-nodejs.instructions.md)
- [instructions/copilot-sdk-python.instructions.md](instructions/copilot-sdk-python.instructions.md)
- [instructions/csharp-ja.instructions.md](instructions/csharp-ja.instructions.md)
- [instructions/csharp.instructions.md](instructions/csharp.instructions.md)
- [instructions/devops-core-principles.instructions.md](instructions/devops-core-principles.instructions.md)
- [instructions/dotnet-upgrade.instructions.md](instructions/dotnet-upgrade.instructions.md)
- [instructions/github-actions-ci-cd-best-practices.instructions.md](instructions/github-actions-ci-cd-best-practices.instructions.md)
- [instructions/go.instructions.md](instructions/go.instructions.md)
- [instructions/kubernetes-deployment-best-practices.instructions.md](instructions/kubernetes-deployment-best-practices.instructions.md)
- [instructions/lwc.instructions.md](instructions/lwc.instructions.md)
- [instructions/nextjs.instructions.md](instructions/nextjs.instructions.md)
- [instructions/oqtane.instructions.md](instructions/oqtane.instructions.md)
- [instructions/performance-optimization.instructions.md](instructions/performance-optimization.instructions.md)
- [instructions/power-platform-connector.instructions.md](instructions/power-platform-connector.instructions.md)
- [instructions/security-and-owasp.instructions.md](instructions/security-and-owasp.instructions.md)
- [instructions/svelte.instructions.md](instructions/svelte.instructions.md)
- [instructions/tanstack-start-shadcn-tailwind.instructions.md](instructions/tanstack-start-shadcn-tailwind.instructions.md)
- [instructions/tasksync.instructions.md](instructions/tasksync.instructions.md)
- [skills/refactor/SKILL.md](skills/refactor/SKILL.md)

</details>



## Purpose and Scope

This page documents language-specific and framework-specific instruction files that automatically apply coding standards, best practices, and conventions when working with specific file types in GitHub Copilot. These instructions enhance Copilot's understanding of language-specific patterns and project standards.

For general instruction file format and frontmatter requirements, see [Instruction File Format and Frontmatter](#4.2). For broader context management strategies, see [Context Management](#4.4).

## Overview

Language-specific instructions are `.instructions.md` files stored in the `instructions/` directory that target specific file patterns through the `applyTo` frontmatter field. When a user opens or works with a file matching the pattern, Copilot automatically loads the corresponding instruction set, providing contextual guidance for code generation and modification.

```mermaid
graph TB
    User["Developer Opens File"]
    FileType{"File Extension<br/>or Pattern?"}

    LWCFile["*.html, *.js, *.xml, *.css, *.test.js"]
    NextJSFile["*.tsx, *.ts, *.jsx, *.js, *.css"]
    DockerFile["**/Dockerfile, **/docker-compose*.yml"]
    SvelteFile["*.svelte, *.ts, *.js, *.json"]

    LWCInst["lwc.instructions.md<br/>Line 3: applyTo"]
    NextJSInst["nextjs.instructions.md<br/>Line 3: applyTo"]
    DockerInst["containerization-docker-best-practices.instructions.md<br/>Line 2: applyTo"]
    SvelteInst["svelte.instructions.md<br/>Line 3: applyTo"]

    Context["Copilot Context"]
    CodeGen["Code Generation<br/>with Standards"]

    User --> FileType
    FileType --> LWCFile
    FileType --> NextJSFile
    FileType --> DockerFile
    FileType --> SvelteFile

    LWCFile --> LWCInst
    NextJSFile --> NextJSInst
    DockerFile --> DockerInst
    SvelteFile --> SvelteInst

    LWCInst --> Context
    NextJSInst --> Context
    DockerInst --> Context
    SvelteInst --> Context

    Context --> CodeGen
```

**Sources:** [instructions/lwc.instructions.md:1-4](), [instructions/nextjs.instructions.md:1-4](), [instructions/containerization-docker-best-practices.instructions.md:1-4](), [instructions/svelte.instructions.md:1-4]()

## File Pattern Matching System

The `applyTo` field in instruction frontmatter uses glob patterns to determine when instructions should be loaded. The matching system supports multiple patterns and wildcards.

### Pattern Syntax

| Pattern Type | Syntax | Example | Matches |
|--------------|--------|---------|---------|
| Single Extension | `**/*.ext` | `**/*.ts` | All TypeScript files |
| Multiple Extensions | `**/*.ext1, **/*.ext2` | `**/*.py, pyproject.toml` | Multiple file types |
| Directory Specific | `path/to/dir/**` | `force-app/main/default/lwc/**` | Specific directory subtree |
| All Files | `**` | `**` | Every file in workspace |
| Complex Globs | `**/docker-compose*.yml` | `**/docker-compose.yaml` | Files matching specific prefix/suffix |

### Pattern Resolution Flow

```mermaid
graph LR
    FileOpen["File Opened:<br/>src/routes/page.svelte"]

    ParsePattern["Parse applyTo Patterns"]

    SveltePattern["svelte.instructions.md<br/>**/*.svelte, **/*.ts"]
    GoPattern["go.instructions.md<br/>**/*.go, **/go.mod"]
    GlobalPattern["a11y.instructions.md<br/>**"]

    Match{"Pattern<br/>Match?"}
    LoadInst["Load Instruction<br/>into Context"]
    Skip["Skip Instruction"]

    FileOpen --> ParsePattern

    ParsePattern --> SveltePattern
    ParsePattern --> GoPattern
    ParsePattern --> GlobalPattern

    SveltePattern --> Match
    GoPattern --> Match
    GlobalPattern --> Match

    Match -->|"Yes: *.svelte matches"| LoadInst
    Match -->|"No: *.go no match"| Skip
    Match -->|"Yes: ** matches all"| LoadInst

    LoadInst --> Context["Copilot Context Window"]
```

**Sources:** [instructions/svelte.instructions.md:3](), [instructions/go.instructions.md:3](), [instructions/a11y.instructions.md:2](), [instructions/lwc.instructions.md:3]()

## Common Patterns in Language Instructions

Language-specific instructions typically follow a consistent structure to maximize effectiveness:

### Standard Sections

| Section | Purpose | Example |
|---------|---------|---------|
| **Core Principles** | High-level mission and fundamental rules | Immutability, Efficiency in Docker |
| **Naming Conventions** | Syntax-specific casing and prefixes | PascalCase for Components, "I" for Interfaces |
| **Architecture** | Component/Service structure | Runes system in Svelte 5, App Router in Next.js |
| **Data Access** | Data flow and persistence patterns | EF Core for C#, Repository patterns for Oqtane |
| **Security** | Framework-specific security fixes | OWASP, EAA/ADA compliance for Accessibility |
| **Performance** | Optimization strategies | Multi-stage builds, caching, async request APIs |

```mermaid
graph TB
    InstructionFile["Language Instruction File"]

    Frontmatter["Frontmatter<br/>description, applyTo"]
    Principles["# Core Principles<br/>Fundamental Mission"]
    Naming["# Naming Conventions<br/>Casing, Prefixes"]
    Architecture["# Architecture & Patterns<br/>Project Structure, Routing"]
    Reactivity["# Reactivity and State<br/>Runes, Hooks, Data Binding"]
    ErrorHandling["# Error Handling & Validation<br/>Exceptions, FluentValidation"]
    Performance["# Performance Optimization<br/>Caching, Optimization"]
    Testing["# Testing<br/>Unit, Integration, Mocking"]

    InstructionFile --> Frontmatter
    InstructionFile --> Principles
    InstructionFile --> Naming
    InstructionFile --> Architecture
    InstructionFile --> Reactivity
    InstructionFile --> ErrorHandling
    InstructionFile --> Performance
    InstructionFile --> Testing
```

**Sources:** [instructions/svelte.instructions.md:21-118](), [instructions/oqtane.instructions.md:6-87](), [instructions/containerization-docker-best-practices.instructions.md:12-68]()

## Example: Svelte 5 and SvelteKit Instructions

The Svelte instruction file focuses on the modern Runes system and SvelteKit 2 patterns.

### Runes System and Reactivity
[instructions/svelte.instructions.md:46-57]() defines usage of:
- **`$state()`**: For reactive local state management.
- **`$derived()`**: For computed values and expensive calculations.
- **`$props()`**: For defining component properties with TypeScript annotations.
- **`$bindable()`**: For two-way data binding.
- **`$effect()`**: Used sparingly for side effects like analytics or DOM manipulation [instructions/svelte.instructions.md:70-77]().

### SvelteKit Patterns
[instructions/svelte.instructions.md:80-94]() outlines:
- **Routing**: Use `+page.svelte` and `+layout.svelte`.
- **Data Loading**: Implement `+page.server.ts` for server-side API calls and form actions.
- **Remote Functions**: Experimental type-safe client-server calls defined in `.remote.ts` files [instructions/svelte.instructions.md:97-110]().

**Sources:** [instructions/svelte.instructions.md:1-139]()

## Example: Docker and Containerization Best Practices

The Docker instruction file emphasizes efficiency and security through specific principles.

### Core Principles
[instructions/containerization-docker-best-practices.instructions.md:14-68]() establishes:
- **Immutability**: Images should not change once built; use semantic versioning.
- **Portability**: Design environment-agnostic applications using environment variables.
- **Isolation**: Single process per container, isolated network stacks.
- **Efficiency**: Smaller images are faster and more secure.

### Dockerfile Best Practices
[instructions/containerization-docker-best-practices.instructions.md:72-84]() details:
- **Multi-Stage Builds**: Separate build-time dependencies from runtime dependencies to reduce attack surface.
- **Naming Stages**: Use `AS build` or `AS production` for clarity.
- **Artifact Transfer**: Use `COPY --from=<stage>` to transfer only necessary files.

**Sources:** [instructions/containerization-docker-best-practices.instructions.md:1-87]()

## Example: Next.js (App Router) Instructions

This file aligns with Next.js 16.1.1 standards for modern web development.

### Server and Client Components
[instructions/nextjs.instructions.md:34-69]() specifies:
- **No `ssr: false` in Server Components**: `next/dynamic` with SSR disabled is not supported in Server Components.
- **Composition**: Move client-only logic into a `'use client'` component and import it directly into Server Components.
- **Async APIs**: Assume request-bound data like `cookies()` and `headers()` are async in Server Components [instructions/nextjs.instructions.md:70-74]().

### API Routes (Route Handlers)
[instructions/nextjs.instructions.md:113-127]() guides:
- **Location**: Use `app/api/` for route handlers.
- **Logic Reuse**: Do not call internal Route Handlers from Server Components via `fetch`; extract shared logic into `lib/` modules instead.

**Sources:** [instructions/nextjs.instructions.md:1-137]()

## Example: LWC (Lightning Web Components) Instructions

These instructions target Salesforce platform development standards.

### Core Principles and SLDS
[instructions/lwc.instructions.md:21-56]() establishes:
- **Component Preference**: Use `lightning-button` or `lightning-input` over plain HTML tags for accessibility and consistency.
- **SLDS Compliance**: Use Salesforce Lightning Design System utility classes with the `slds-var-` prefix [instructions/lwc.instructions.md:59-78]().
- **Custom CSS**: Avoid custom CSS that overrides SLDS; use CSS custom properties (design tokens) when necessary [instructions/lwc.instructions.md:103-147]().

### Component Architecture
[instructions/lwc.instructions.md:151-214]() details:
- **Reactivity**: `@api` for public properties; `@track` only for mutating nested properties or array methods.
- **Immutable Patterns**: Prefer creating new object references over mutating state to avoid `@track`.

**Sources:** [instructions/lwc.instructions.md:1-214]()

## Example: Go Language Instructions

The Go instruction file demonstrates language-specific idiom guidance and tooling integration.

### Package Declaration Rules
[instructions/go.instructions.md:37-51]() details critical rules:
- **Single Declaration**: Exactly one `package` line per file.
- **Directory Consistency**: Use the same package name as existing files in the directory.
- **Naming**: Lowercase, single-word names; avoid `util` or `common` [instructions/go.instructions.md:31-35]().

### Error Handling
[instructions/go.instructions.md:96-105]() specifies:
- **Immediate Checks**: Check errors immediately after function calls.
- **Wrapping**: Use `fmt.Errorf` with the `%w` verb for context.
- **Naming**: Use `err` for error variables and keep messages lowercase.

**Sources:** [instructions/go.instructions.md:1-166]()

## Example: Oqtane Module Patterns

Specific guidance for the Oqtane Blazor framework.

### Client-Server Patterns
[instructions/oqtane.instructions.md:31-38]() outlines:
- **Module Structure**: Each action is a separate `.razor` file inheriting from `ModuleBase`.
- **Service Classes**: Inherit from `ServiceBase` in the `services` folder to handle client-side data processing.
- **Repositories**: Use repository patterns in the Server project, matched to MVC Controllers.

**Sources:** [instructions/oqtane.instructions.md:1-87]()

## Interaction with TaskSync Protocol

Some instructions, like `tasksync.instructions.md`, define operational behavior for autonomous agents rather than coding standards.

### Primary Directives
[instructions/tasksync.instructions.md:41-60]() enforces:
- **No Termination**: The agent must not end the session unless explicitly commanded by the user.
- **Continuous Cycle**: Immediately request new tasks via terminal commands after completion.
- **Terminal Input**: Use specific `python3` readline commands to prompt for input via the `run_in_terminal` tool [instructions/tasksync.instructions.md:20]().

**Sources:** [instructions/tasksync.instructions.md:1-97]()

## Best Practices for Creating Language Instructions

### Pattern Specificity
When creating new instructions, define the `applyTo` field to be as specific as possible to avoid context pollution.

```mermaid
graph TB
    PatternDesign["Pattern Design Decision"]

    Q1{"Single Language<br/>or Framework?"}
    Q2{"Multiple File<br/>Types?"}
    Q3{"Global Concern?"}

    SinglePattern["Single Extension:<br/>**/*.go"]
    MultiPattern["Multiple Extensions:<br/>**/*.tsx, **/*.ts"]
    GlobalPattern["Global Pattern:<br/>**"]

    PatternDesign --> Q1
    Q1 -->|"Single"| Q2
    Q1 -->|"Cross-cutting"| Q3

    Q2 -->|"Single type"| SinglePattern
    Q2 -->|"Multiple"| MultiPattern
    Q3 -->|"Yes (e.g. a11y)"| GlobalPattern
```

### Content Guidelines
1. **Actionable Imperatives**: Use "Always do X" or "Never use Y".
2. **Code Snippets**: Provide "Recommended" vs "Avoid" examples [instructions/lwc.instructions.md:25-41]().
3. **Version Alignment**: State the specific version the instructions target (e.g., Svelte 5, Next.js 16) [instructions/svelte.instructions.md:11]().
4. **Tool Integration**: Reference specific tools like `gofmt`, `pip`, or `npm` [instructions/go.instructions.md:78](), [instructions/copilot-sdk-python.instructions.md:18]().

**Sources:** [instructions/lwc.instructions.md:25-41](), [instructions/svelte.instructions.md:11](), [instructions/go.instructions.md:78](), [instructions/copilot-sdk-python.instructions.md:18]()

---

# Page: Context Management

# Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [instructions/azure-functions-typescript.instructions.md](instructions/azure-functions-typescript.instructions.md)
- [instructions/blazor.instructions.md](instructions/blazor.instructions.md)
- [instructions/copilot-thought-logging.instructions.md](instructions/copilot-thought-logging.instructions.md)
- [instructions/genaiscript.instructions.md](instructions/genaiscript.instructions.md)
- [instructions/localization.instructions.md](instructions/localization.instructions.md)
- [instructions/memory-bank.instructions.md](instructions/memory-bank.instructions.md)
- [instructions/prompt.instructions.md](instructions/prompt.instructions.md)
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

</details>



This page explains how custom instructions integrate with GitHub Copilot's context system to provide persistent, automatic guidance. Instructions are one of several context sources that shape Copilot's understanding of your codebase and influence the quality of suggestions and chat responses.

For information about creating instruction files themselves, see [4.2 Instruction File Format and Frontmatter](). For language-specific examples, see [4.3 Language-Specific Instructions]().

---

## The Context System

GitHub Copilot assembles context from multiple sources when generating suggestions or responding to chat prompts. Understanding these context types helps you design effective instruction files that enhance Copilot's awareness without overwhelming its processing capacity.

### Four Types of Context

**Context Type: Editor Context**
Copilot accesses content from files currently open in your editor. The cursor position determines which code sections receive highest priority. Open files in tabs or split views expand the available context pool.
Sources: [website/src/content/docs/learning-hub/understanding-copilot-context.md:36-42]()

**Context Type: Semantic Context**
Copilot extracts structured meaning from code: function signatures, type definitions, class hierarchies, interface contracts, and inline comments. This semantic understanding connects related code elements across files even when not all files are open.
Sources: [website/src/content/docs/learning-hub/understanding-copilot-context.md:43-49]()

**Context Type: Conversation Context**
In chat sessions, Copilot maintains history of previous messages, questions, and responses. This enables contextual follow-ups where you reference earlier parts of the conversation without repeating context.
Sources: [website/src/content/docs/learning-hub/understanding-copilot-context.md:50-55]()

**Context Type: Workspace Context**
Copilot analyzes project-level information including directory structure, configuration files (`.gitignore`, `package.json`, `tsconfig.json`), and overall repository organization. This reveals project type, dependencies, and conventions.
Sources: [website/src/content/docs/learning-hub/understanding-copilot-context.md:56-60]()

### Context Flow Diagram

Title: Context Data Flow to AI Model
```mermaid
graph TB
    subgraph "Context_Sources"
        EditorFiles["Editor Context<br/>Open files<br/>Cursor position"]
        SemanticCode["Semantic Context<br/>Type definitions<br/>Function signatures<br/>Interfaces"]
        ChatHistory["Conversation Context<br/>Chat history<br/>Previous responses"]
        WorkspaceFiles["Workspace Context<br/>Project structure<br/>Config files"]
        Instructions["Custom Instructions<br/>*.instructions.md<br/>Matched by applyTo patterns"]
    end
    
    subgraph "Context_Assembly"
        ContextWindow["Context Window<br/>Token-limited buffer"]
    end
    
    subgraph "GitHub_Copilot"
        Model["AI Model<br/>Generates suggestions<br/>and responses"]
    end
    
    EditorFiles --> ContextWindow
    SemanticCode --> ContextWindow
    ChatHistory --> ContextWindow
    WorkspaceFiles --> ContextWindow
    Instructions --> ContextWindow
    
    ContextWindow --> Model
    Model --> Output["Suggestions<br/>Chat responses"]
```
Sources: [website/src/content/docs/learning-hub/understanding-copilot-context.md:18-60]()

---

## Instructions as Persistent Context

Custom instructions (`.instructions.md` files) contribute to Copilot's context automatically when you work on files matching their `applyTo` patterns. Unlike other context types that vary based on what files you have open or what you're currently discussing, instructions provide stable, persistent guidance.
Sources: [website/src/content/docs/learning-hub/defining-custom-instructions.md:20-37]()

### Automatic Loading Mechanism

When Copilot generates a suggestion or processes a chat message, it evaluates all instruction files in your workspace. For each instruction:

1. The `applyTo` glob pattern is matched against the current file path. [website/src/content/docs/learning-hub/defining-custom-instructions.md:34-37]()
2. If the pattern matches, the instruction content is loaded into context. [website/src/content/docs/learning-hub/defining-custom-instructions.md:142-143]()
3. Multiple instructions can apply simultaneously to the same file. [website/src/content/docs/learning-hub/defining-custom-instructions.md:178-202]()
4. Instructions persist for the entire editing session on matching files. [website/src/content/docs/learning-hub/defining-custom-instructions.md:35-36]()

### Storage Locations

Instructions are discovered from these locations in priority order:

| Location | Scope | Use Case |
|----------|-------|----------|
| `.github/instructions/` | Repository-wide | Team standards, project conventions [website/src/content/docs/learning-hub/copilot-configuration-basics.md:168-171]() |
| `.github/copilot-instructions.md` | Repository-wide (single file) | Consolidated project guidance |
| Project-specific directories | Directory-scoped | Module-specific rules (Monorepo support) [website/src/content/docs/learning-hub/copilot-configuration-basics.md:173-191]() |

### Instruction Loading Flow

Title: Instruction Matching Logic for UserProfile.tsx
```mermaid
graph TB
    User["User edits file:<br/>src/components/UserProfile.tsx"]
    
    subgraph "Instruction_Discovery"
        Scan["Scan workspace for<br/>*.instructions.md files"]
        Check1["Check typescript-conventions.instructions.md<br/>applyTo: '**/*.ts, **/*.tsx'"]
        Check2["Check react-patterns.instructions.md<br/>applyTo: 'src/components/**/*.tsx'"]
        Check3["Check security-standards.instructions.md<br/>applyTo: '**'"]
    end
    
    subgraph "Pattern_Matching"
        Match1["✓ Match: TypeScript file"]
        Match2["✓ Match: Component in src/components/"]
        Match3["✓ Match: All files"]
    end
    
    subgraph "Context_Assembly"
        Loaded["Instructions loaded:<br/>- TypeScript conventions<br/>- React component patterns<br/>- Security standards"]
    end
    
    User --> Scan
    Scan --> Check1
    Scan --> Check2
    Scan --> Check3
    
    Check1 --> Match1
    Check2 --> Match2
    Check3 --> Match3
    
    Match1 --> Loaded
    Match2 --> Loaded
    Match3 --> Loaded
    
    Loaded --> Context["Combined with other context<br/>sent to Copilot"]
```
Sources: [website/src/content/docs/learning-hub/defining-custom-instructions.md:101-133]()

---

## Context Prioritization

GitHub Copilot has a maximum token limit for context. When multiple context sources compete for limited space, Copilot prioritizes them using a hierarchical system.
Sources: [website/src/content/docs/learning-hub/understanding-copilot-context.md:117-118]()

### Prioritization Hierarchy

Copilot prioritizes context in this order (highest to lowest):

1. **Closest proximity**: Code immediately surrounding the cursor position.
2. **Explicitly referenced files**: Files mentioned with `#filename` in chat or `@filename` in CLI.
3. **Recently modified files**: Files edited in the current session.
4. **Direct dependencies**: Files imported or referenced by the current file.
5. **Matching instructions**: Instructions with `applyTo` patterns matching the current file.
6. **Open files**: Other files visible in editor tabs.
7. **Workspace structure**: Project configuration and directory organization.
Sources: [website/src/content/docs/learning-hub/understanding-copilot-context.md:119-126]()

### Token Budget Allocation

When context exceeds token limits:
- High-priority sources (proximity, explicit references) are always included.
- Mid-priority sources (instructions, dependencies) are included if space permits.
- Low-priority sources (distant open files) are truncated first.
- **Optimization**: Keep instruction files focused and concise (under 500 lines) to ensure they fit within context budgets. [website/src/content/docs/learning-hub/defining-custom-instructions.md:214-234]()

Title: Context Priority and Truncation Strategy
```mermaid
graph TB
    subgraph "Context_Sources_Ordered_by_Priority"
        P1["1. Cursor Position<br/>Highest Priority<br/>Always included"]
        P2["2. Explicitly Referenced<br/>#filename mentions<br/>High Priority"]
        P3["3. Recent Edits<br/>Modified in session<br/>High Priority"]
        P4["4. Direct Dependencies<br/>import statements<br/>Medium Priority"]
        P5["5. Matching Instructions<br/>applyTo pattern match<br/>Medium Priority"]
        P6["6. Open Files<br/>Editor tabs<br/>Low Priority"]
        P7["7. Workspace Structure<br/>Config files<br/>Lowest Priority"]
    end
    
    subgraph "Token_Budget"
        Available["Available Tokens<br/>(e.g., 128k tokens)"]
        
        Allocated1["Cursor context<br/>Always fits"]
        Allocated2["Explicit references<br/>Usually fits"]
        Allocated3["Recent edits<br/>Usually fits"]
        Allocated4["Dependencies<br/>May be truncated"]
        Allocated5["Instructions<br/>May be truncated"]
        Allocated6["Other open files<br/>Often truncated"]
        Allocated7["Workspace info<br/>Often truncated"]
    end
    
    P1 --> Allocated1
    P2 --> Allocated2
    P3 --> Allocated3
    P4 --> Allocated4
    P5 --> Allocated5
    P6 --> Allocated6
    P7 --> Allocated7
    
    Allocated1 & Allocated2 & Allocated3 & Allocated4 & Allocated5 & Allocated6 & Allocated7 --> Available
```
Sources: [website/src/content/docs/learning-hub/understanding-copilot-context.md:117-126]()

---

## Scoping Instructions for Context Relevance

The `applyTo` field in instruction frontmatter controls when an instruction loads into context. Well-scoped instructions maximize relevance while minimizing token waste on irrelevant guidance. [website/src/content/docs/learning-hub/defining-custom-instructions.md:101-103]()

### Common Scoping Patterns

| Pattern | Matches | Use Case |
|---------|---------|----------|
| `**/*.ts, **/*.tsx` | All TypeScript files | TypeScript coding standards [website/src/content/docs/learning-hub/defining-custom-instructions.md:119]() |
| `src/components/**/*.tsx` | Components directory | React component patterns [website/src/content/docs/learning-hub/defining-custom-instructions.md:124]() |
| `**/*.test.ts, **/*.spec.ts` | Test files only | Testing conventions [website/src/content/docs/learning-hub/defining-custom-instructions.md:129]() |
| `**` | All files | Universal standards (security, formatting) [website/src/content/docs/learning-hub/defining-custom-instructions.md:139]() |

### Modular Composition with @-style Imports

In v1.0.66+, instructions support **@-style imports** to embed content from other files. This allows for DRY (Don't Repeat Yourself) context management. [website/src/content/docs/learning-hub/defining-custom-instructions.md:147-150]()

```markdown
---
description: 'Full TypeScript standards'
applyTo: '**/*.ts'
---
@shared/base-coding-standards.md
@shared/security-rules.md
```
Sources: [website/src/content/docs/learning-hub/defining-custom-instructions.md:155-156]()

---

## Context Interaction Patterns

Instructions interact with other context types to create a comprehensive understanding of your code.

### Pattern: Instructions + Semantic Context

When Copilot encounters a TypeScript interface, it combines:
- **Semantic Context**: The interface definition, its properties, and type constraints.
- **Instruction Context**: TypeScript naming conventions and type usage rules.

**Example Code Entity**: Interface definition in [website/src/content/docs/learning-hub/defining-custom-instructions.md:76-86]() demonstrating prop interface patterns.

```typescript
// Semantic context extracted from code:
interface UserProfileProps {
  userId: string;
  onUpdate: (user: User) => void;
}

// Instruction context from typescript-conventions.instructions.md:
// "Always define prop interfaces explicitly"
// "Prefer interface over type for object shapes" [website/src/content/docs/learning-hub/defining-custom-instructions.md:160]()
```

### Pattern: Instructions + Conversation Context

In chat sessions, instructions enhance responses:
```
User: "How do I handle validation in this component?"

Copilot assembles:
- Conversation Context: Previous discussion about the component.
- Instruction Context: Validation patterns from security-standards.instructions.md.
- Editor Context: Current component code.
```
Sources: [website/src/content/docs/learning-hub/understanding-copilot-context.md:34-91]()

Title: Context Composition for API Development
```mermaid
graph TB
    subgraph "File_src_api_users.ts"
        FileContext["Editor Context:<br/>- Open file: users.ts<br/>- Cursor: line 42<br/>- Function: getUserById"]
    end
    
    subgraph "Semantic_Analysis"
        SemanticInfo["Semantic Context:<br/>- Function signature<br/>- Import statements<br/>- Type definitions<br/>- Error handling pattern"]
    end
    
    subgraph "Loaded_Instructions"
        Inst1["typescript-standards.instructions.md<br/>- Naming conventions<br/>- Error handling<br/>- Type usage"]
        Inst2["api-design.instructions.md<br/>- RESTful patterns<br/>- Status codes<br/>- Response formats"]
        Inst3["security-standards.instructions.md<br/>- Input validation<br/>- Authentication checks"]
    end
    
    subgraph "Workspace_Analysis"
        WorkspaceInfo["Workspace Context:<br/>- package.json dependencies<br/>- tsconfig.json settings<br/>- Project structure"]
    end
    
    subgraph "Combined_Context"
        ContextWindow["Context Window:<br/>All sources combined<br/>within token limit"]
    end
    
    FileContext --> ContextWindow
    SemanticInfo --> ContextWindow
    Inst1 --> ContextWindow
    Inst2 --> ContextWindow
    Inst3 --> ContextWindow
    WorkspaceInfo --> ContextWindow
    
    ContextWindow --> Copilot["GitHub Copilot<br/>Generates suggestion<br/>for getUserById function"]
```
Sources: [website/src/content/docs/learning-hub/understanding-copilot-context.md:62-91]()

---

## Configuration Precedence

When multiple configuration levels define context sources, they follow this precedence hierarchy:

1. **Organization settings** (GitHub.com only): Enforced policies. [website/src/content/docs/learning-hub/copilot-configuration-basics.md:50-52]()
2. **Repository settings**: Instructions in `.github/instructions/`. [website/src/content/docs/learning-hub/copilot-configuration-basics.md:38-47]()
3. **User settings**: IDE global preferences. [website/src/content/docs/learning-hub/copilot-configuration-basics.md:25-34]()

Repository instructions override user preferences, ensuring team standards apply consistently. [website/src/content/docs/learning-hub/copilot-configuration-basics.md:56-62]()

Title: Configuration Precedence for Context
```mermaid
graph TB
    subgraph "Configuration_Levels"
        OrgLevel["Organization Level<br/>GitHub.com policies<br/>Highest precedence"]
        RepoLevel["Repository Level<br/>.github/instructions/<br/>.github/copilot-instructions.md"]
        UserLevel["User Level<br/>IDE settings<br/>Lowest precedence"]
    end
    
    subgraph "Context_Assembly"
        Assembly["Context Assembly Process"]
    end
    
    subgraph "Result"
        FinalContext["Final Context<br/>Org + Repo + User<br/>Higher levels override lower"]
    end
    
    OrgLevel -->|Override| Assembly
    RepoLevel -->|Override| Assembly
    UserLevel --> Assembly
    
    Assembly --> FinalContext
```
Sources: [website/src/content/docs/learning-hub/copilot-configuration-basics.md:51-63]()

---

## Next Steps

- **Understand skills**: See [3.2 SKILL.md Format and Asset Bundling]() for complementary task-based context.
- **Configure agents**: See [2.4 Building Custom Agents]() for persona-level context management.
- **Automate with Hooks**: See [7.1 Hook Architecture and Events]() to inject `additionalContext` dynamically during session lifecycle events. [website/src/content/docs/learning-hub/automating-with-hooks.md:105-107]()

---

# Page: Prompt Files System

# Prompt Files System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [eng/constants.mjs](eng/constants.mjs)
- [eng/generate-website-data.mjs](eng/generate-website-data.mjs)
- [eng/update-readme.mjs](eng/update-readme.mjs)
- [eng/yaml-parser.mjs](eng/yaml-parser.mjs)
- [extensions/external.json](extensions/external.json)
- [website/scripts/a11y-audit.mjs](website/scripts/a11y-audit.mjs)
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
- [website/src/pages/extension/[id].astro](website/src/pages/extension/[id].astro)
- [website/src/pages/extensions.astro](website/src/pages/extensions.astro)
- [website/src/scripts/pages/card-render.ts](website/src/scripts/pages/card-render.ts)
- [website/src/scripts/pages/extensions-render.ts](website/src/scripts/pages/extensions-render.ts)
- [website/src/scripts/pages/extensions.ts](website/src/scripts/pages/extensions.ts)

</details>



The Prompt Files System enables the creation of reusable prompt templates with structured inputs, workflows, and output expectations. Prompt files (`*.prompt.md`) are markdown documents stored in `.github/prompts/` that users invoke explicitly via `/command-name` in VS Code Copilot Chat to execute predefined workflows with variable parameters.

Unlike Custom Agents ([Custom Agents](#2)) which define AI personas, or Custom Instructions ([Custom Instructions](#4)) which apply automatically to file patterns, prompts are explicitly invoked workflow templates that accept user inputs and execute multi-step processes.

**Sources**: [instructions/prompt.instructions.md:1-89](), [instructions/prompt.instructions.md:36-39]()

## Prompt Architecture and Guidelines

### File Structure and Storage

Prompt files are markdown documents with YAML frontmatter stored in the `.github/prompts/` directory. They use kebab-case naming with the `.prompt.md` extension.

```mermaid
graph TB
    PromptFile["generate-api-docs.prompt.md"]
    Frontmatter["---<br/>description: 'Generate API docs'<br/>name: 'api-docs'<br/>agent: 'agent'<br/>tools: ['codebase', 'edit']<br/>---"]
    Body["# Generate API Documentation<br/><br/>## Mission<br/>## Scope & Preconditions<br/>## Inputs<br/>## Workflow<br/>## Output Expectations<br/>## Quality Assurance"]
    
    PromptFile --> Frontmatter
    PromptFile --> Body
    
    Storage[".github/prompts/"]
    VSCode["VS Code Discovery"]
    QuickPick["Quick Pick UI<br/>(Ctrl/Cmd+Shift+P)"]
    ChatInvoke["Chat: /api-docs"]
    
    Storage --> VSCode
    VSCode --> QuickPick
    QuickPick --> ChatInvoke
    
    Frontmatter -.configures.-> Agent["agent mode"]
    Frontmatter -.enables.-> Tools["codebase, edit tools"]
```

**Diagram: Prompt file structure and discovery in `.github/prompts/`**

**Sources**: [instructions/prompt.instructions.md:36-39](), [instructions/prompt.instructions.md:16-31]()

### When to Use Prompt Files vs Other Systems

| Use Case | System | Rationale |
|----------|--------|-----------|
| Repeatable workflow with variable inputs | **Prompt File** | Supports `${input:}` parameters |
| AI persona with specialized expertise | Custom Agent | Broader scope, persistent persona |
| Coding standards applied automatically | Custom Instructions | Pattern-based automatic application via `applyTo` |
| Self-contained task bundle with assets | Agent Skill | Includes bundled scripts, templates, references |
| Multi-step process with quality checks | **Prompt File** | Structured workflow with validation steps |
| Repository-specific automation | **Prompt File** | Repository-scoped, explicit invocation |

**Sources**: [instructions/prompt.instructions.md:1-89](), [website/src/content/docs/learning-hub/copilot-configuration-basics.md:36-47]()

### Execution Context

The `agent` and `tools` frontmatter fields control execution context:

| Field | Default Behavior | Override Behavior |
|-------|------------------|-------------------|
| `agent` | Inherits current agent | Switches to specified agent (`ask`, `edit`, `agent`, or custom) |
| `model` | Uses user's selected model | Forces specific model (e.g., `gpt-4o`) |
| `tools` | Inherits from chat mode | Enables specific tool set (e.g., `['codebase', 'terminal']`) |

**Agent auto-upgrade rule**: If `tools` are specified and the current agent is `ask` or `edit`, the agent automatically becomes `agent`.

**Sources**: [instructions/prompt.instructions.md:16-35](), [website/src/content/docs/learning-hub/building-custom-agents.md:88-99]()

## Prompt File Format and Quality Standards

### Frontmatter Schema

Every `*.prompt.md` file must include YAML frontmatter delimited by `---` markers.

| Field | Required | Type | Description |
|-------|----------|------|-------------|
| `description` | Recommended | String | Single sentence describing actionable outcome |
| `name` | Optional | String | Chat command name (defaults to filename without `.prompt.md`) |
| `agent` | Recommended | String | `ask`, `edit`, `agent`, or custom agent name |
| `model` | Optional | String | Specific model (e.g., `gpt-4o`, `claude-3-5-sonnet`) |
| `tools` | Optional | Array | Available tools: `codebase`, `edit`, `terminal`, `github`, etc. |
| `argument-hint` | Optional | String | Hint text displayed in chat input |

**Sources**: [instructions/prompt.instructions.md:16-31](), [website/src/content/docs/learning-hub/building-custom-agents.md:59-86]()

### File Naming Convention

The filename (minus `.prompt.md` extension) becomes the default Chat command unless overridden by the `name` frontmatter field.

| Rule | Example | Invocation |
|------|---------|------------|
| Extension: `.prompt.md` | `generate-readme.prompt.md` | `/generate-readme` |
| Case: kebab-case | `conventional-commit.prompt.md` | `/conventional-commit` |
| Action-oriented | `git-flow-branch-creator.prompt.md` | `/git-flow-branch-creator` |
| Storage: `.github/prompts/` | `.github/prompts/java-refactoring.prompt.md` | `/java-refactoring` |

**Sources**: [instructions/prompt.instructions.md:36-39](), [eng/generate-website-data.mjs:68-76]()

### Body Structure

The markdown body must follow a six-section structure to ensure consistency and clarity for the LLM:

```mermaid
graph LR
    H1["# Heading<br/>(for Quick Pick search)"]
    Mission["## Mission<br/>(purpose)"]
    Scope["## Scope & Preconditions<br/>(boundaries)"]
    Inputs["## Inputs<br/>(variables)"]
    Workflow["## Workflow<br/>(steps)"]
    Output["## Output Expectations<br/>(format)"]
    QA["## Quality Assurance<br/>(validation)"]
    
    H1 --> Mission
    Mission --> Scope
    Scope --> Inputs
    Inputs --> Workflow
    Workflow --> Output
    Output --> QA
```

**Diagram: Required section flow in prompt body**

**Sources**: [instructions/prompt.instructions.md:40-45](), [eng/update-readme.mjs:143-180]()

### Input Variable Syntax

Prompts support parameterization via variable syntax, allowing users to provide context at invocation time:

| Syntax | Type | Example | Usage |
|--------|------|---------|-------|
| `${input:varName:default}` | User input | `${input:targetFile:src/main.ts}` | Prompt user for value with default |
| `${selection}` | Editor selection | Text currently selected in editor | Use selected code as context |
| `${file}` | Active file | Currently open file path | Operate on active file |
| `${workspaceFolder}` | Workspace root | Repository root directory | Build relative paths |

**Sources**: [instructions/prompt.instructions.md:46-50]()

### Build System Integration

Prompt files are discovered directly by the IDE from the `.github/prompts/` directory. While the build system contains logic to parse them (e.g., `parseFrontmatter` in `eng/yaml-parser.mjs`), they are primarily handled as local workspace configurations.

```mermaid
graph TD
    subgraph "IDE Runtime Space"
        IDE["VS Code / Copilot CLI"]
        Discovery["Prompt Scanner"]
        Invoke["/command invocation"]
    end

    subgraph "Code Entity Space"
        Dir[".github/prompts/"]
        File["*.prompt.md"]
        Parser["eng/yaml-parser.mjs:parseFrontmatter"]
    end

    Dir --> File
    Discovery -- "scans" --> Dir
    File -- "parsed by" --> Parser
    IDE -- "provides UI for" --> Invoke
    Invoke -- "executes" --> File
```

**Diagram: Prompt System Bridge (IDE to Code Entities)**

**Sources**: [eng/yaml-parser.mjs:17-57](), [eng/update-readme.mjs:143-192](), [website/src/content/docs/learning-hub/copilot-configuration-basics.md:152-172]()

## Detailed Guides

For more information on specific aspects of the prompt system, see the following child pages:

- **[Prompt Architecture and Guidelines](#5.1)**: Explains the purpose of prompt files, when to use them vs agents/skills, and the overall architecture of the prompt system.
- **[Prompt File Format and Quality Standards](#5.2)**: Details prompt file frontmatter (description, agent, tools, model), body structure (Mission, Scope, Inputs, Workflow, Output, QA), and input variable syntax.
- **[Task-Specific Prompts](#5.3)**: Showcases example prompts like `conventional-commit`, `git-flow-branch-creator`, `java-refactoring`, and `memory-merger` with their use cases.

**Sources**: [CONTRIBUTING.md:62-90](), [AGENTS.md:57-84]()

---

# Page: Prompt Architecture and Guidelines

# Prompt Architecture and Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [eng/constants.mjs](eng/constants.mjs)
- [eng/generate-website-data.mjs](eng/generate-website-data.mjs)
- [eng/update-readme.mjs](eng/update-readme.mjs)
- [eng/yaml-parser.mjs](eng/yaml-parser.mjs)
- [extensions/external.json](extensions/external.json)
- [website/scripts/a11y-audit.mjs](website/scripts/a11y-audit.mjs)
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
- [website/src/pages/extension/[id].astro](website/src/pages/extension/[id].astro)
- [website/src/pages/extensions.astro](website/src/pages/extensions.astro)
- [website/src/scripts/pages/card-render.ts](website/src/scripts/pages/card-render.ts)
- [website/src/scripts/pages/extensions-render.ts](website/src/scripts/pages/extensions-render.ts)
- [website/src/scripts/pages/extensions.ts](website/src/scripts/pages/extensions.ts)

</details>



## Purpose and Scope

This page documents the architecture and guidelines for **prompt files** (`.prompt.md`), which are reusable prompt templates stored in `.github/prompts/` that define structured interactions with GitHub Copilot. Prompt files provide a standardized way to encode complex instructions, workflows, and output expectations that can be invoked via slash commands in Copilot Chat.

This page covers the prompt file format, frontmatter schema, body structure, input handling, and quality standards. For information about persistent coding standards that apply automatically to files, see [Custom Instructions](#4). For reusable task capabilities bundled with assets, see [Agent Skills](#3). For specialized Copilot personas with tool access, see [Custom Agents](#2).

Sources: [website/src/content/docs/learning-hub/copilot-configuration-basics.md:150-171](), [AGENTS.md:5-12]()

## Prompt Files in the Ecosystem

Prompt files are markdown documents that template Copilot interactions, distinct from other customization types:

| Resource Type | Invocation | Scope | Persistence | Use Case |
|---------------|------------|-------|-------------|----------|
| **Prompt File** | Manual via `/prompt-name` command | Single interaction | Ephemeral (per-invocation) | Templated workflows with structured inputs |
| **Instruction** | Automatic via `applyTo` pattern | File-scoped | Persistent (applies to matching files) | Coding standards and conventions |
| **Skill** | Discovered by agents, invoked via `/skill-name` | Task-scoped | Ephemeral (bundled assets persist) | Reusable task bundles with assets |
| **Agent** | Activated in chat picker | Session-scoped | Persistent (until agent changed) | Specialized personas with tools |

Prompt files excel at encoding repeatable workflows where the user provides variable inputs (e.g., "create ADR", "generate release notes") and expects structured outputs. They complement agents by providing pre-defined workflows that any agent can execute.

Sources: [website/src/content/docs/learning-hub/building-custom-agents.md:43-54](), [website/src/content/docs/learning-hub/automating-with-hooks.md:35-46]()

---

## Prompt File Lifecycle

The following diagram illustrates the lifecycle of a prompt file from creation to execution, bridging the natural language intent to the code-level execution within the GitHub Copilot ecosystem.

Title: Prompt Lifecycle and Execution Flow
```mermaid
graph TB
    subgraph "Authoring Phase [Code Entity Space]"
        Author["Developer creates<br/>.prompt.md file"]
        YAML[".github/prompts/<br/>kebab-case.prompt.md"]
        parseFrontmatter["eng/yaml-parser.mjs:<br/>parseFrontmatter()"]
    end
    
    subgraph "Discovery [Natural Language Space]"
        VSCodeIndex["VS Code indexes<br/>prompt files"]
        QuickPick["Quick Pick shows<br/>name + description"]
    end
    
    subgraph "Invocation [Natural Language Space]"
        UserCommand["User types<br/>/prompt-name in chat"]
        InputPrompt["VS Code prompts for<br/>${'input:variable'} values"]
    end
    
    subgraph "Execution [Code Entity Space]"
        PromptExpansion["Template expanded with<br/>input values and context"]
        CopilotExecution["Copilot executes<br/>with specified tools<br/>and model"]
        extractMcpServers["eng/yaml-parser.mjs:<br/>extractMcpServers()"]
    end
    
    Author --> YAML
    YAML --> parseFrontmatter
    parseFrontmatter --> VSCodeIndex
    VSCodeIndex --> QuickPick
    
    QuickPick --> UserCommand
    UserCommand --> InputPrompt
    InputPrompt --> PromptExpansion
    
    PromptExpansion --> extractMcpServers
    extractMcpServers --> CopilotExecution
```

Sources: [eng/yaml-parser.mjs:23-57](), [eng/yaml-parser.mjs:87-95](), [eng/update-readme.mjs:124-220]()

---

## File Structure and Components

Prompt files follow a two-part structure: YAML frontmatter defining metadata and a markdown body containing the instruction template.

Title: Prompt File Internal Structure
```mermaid
graph TB
    subgraph "File: conventional-commit.prompt.md"
        FilePath[".github/prompts/<br/>conventional-commit.prompt.md"]
        
        subgraph "Frontmatter (YAML)"
            Description["description: 'Generate<br/>conventional commit message'"]
            Name["name: 'conventional-commit'"]
            Agent["agent: 'edit'"]
            Model["model: 'gpt-4o'"]
            Tools["tools: ['git']"]
        end
        
        subgraph "Body (Markdown)"
            Heading["# Generate Conventional<br/>Commit Message"]
            Mission["## Mission<br/>Create commit following<br/>Conventional Commits spec"]
            Inputs["## Inputs<br/>${'input:commitType'}<br/>${'selection'} for changes"]
            Workflow["## Workflow<br/>1. Analyze staged changes<br/>2. Format message"]
            Output["## Output Expectations<br/>type(scope): subject"]
        end
    end
    
    FilePath --> Description
    FilePath --> Heading
    
    Description --> Name
    Name --> Agent
    Agent --> Model
    Model --> Tools
    
    Heading --> Mission
    Mission --> Inputs
    Inputs --> Workflow
    Workflow --> Output
```

Sources: [AGENTS.md:61-67](), [eng/update-readme.mjs:143-193](), [website/src/content/docs/learning-hub/building-custom-agents.md:55-68]()

---

## Frontmatter Schema

The frontmatter defines how the prompt integrates with Copilot and what capabilities it has access to.

### Required and Recommended Fields

| Field | Required | Type | Description | Example |
|-------|----------|------|-------------|---------|
| `description` | **Required** | string | Single sentence describing actionable outcome | `'Generate conventional commit message'` |
| `name` | Optional | string | Command name shown after `/` in chat | `'conventional-commit'` |
| `agent` | Recommended | string | Agent to use: `ask`, `edit`, `agent`, or custom agent name | `'edit'` |
| `model` | Optional | string | Language model to use | `'gpt-4o'`, `'claude-3-5-sonnet'` |
| `tools` | Optional | array | List of tool/tool set names | `['codebase', 'terminal', 'git']` |

### Metadata Extraction Logic

The build system uses `eng/yaml-parser.mjs` to extract these fields for generating the website and README.

- `parseFrontmatter(filePath)`: Reads the YAML block at the top of the file. [eng/yaml-parser.mjs:23-57]()
- `extractAgentMetadata(filePath)`: Specifically looks for `name`, `description`, `tools`, and `mcp-servers`. [eng/yaml-parser.mjs:64-80]()
- `extractTitle(filePath)`: Attempts to get the title from the `name` field in frontmatter, or falls back to formatting the filename. [eng/update-readme.mjs:124-220]()

Sources: [eng/yaml-parser.mjs:1-120](), [eng/update-readme.mjs:124-220]()

---

## File Naming and Storage Conventions

### Naming Rules
- Use **kebab-case** filenames ending with `.prompt.md`. [AGENTS.md:64]()
- Filename should communicate the action clearly.
- Store under `.github/prompts/` in your local repository. [website/src/content/docs/learning-hub/copilot-configuration-basics.md:150-171]()

### Examples

| Good | Bad | Reason |
|------|-----|--------|
| `generate-readme.prompt.md` | `prompt1.prompt.md` | Descriptive, action-oriented |
| `create-adr.prompt.md` | `CreateADR.prompt.md` | Lowercase, hyphenated |

Sources: [AGENTS.md:64](), [website/src/content/docs/learning-hub/copilot-configuration-basics.md:150-171]()

---

## Body Structure and Recommended Sections

The prompt body follows a logical flow from context to action to validation.

### Standard Section Template

1. **Mission / Primary Directive**: State the prompt's purpose in 1-2 sentences.
2. **Scope & Preconditions**: List prerequisites (files, tools, environment state).
3. **Inputs**: Document required `${input:variableName}` parameters and context references like `${selection}`.
4. **Workflow**: Provide numbered, imperative steps (e.g., "1. Analyze code...").
5. **Output Expectations**: Specify format (JSON, Markdown) and location.
6. **Quality Assurance**: List success criteria and verification steps.

Sources: [website/src/content/docs/learning-hub/building-custom-agents.md:100-142](), [CONTRIBUTING.md:101-130]()

---

## Input Variable System

Prompt files support variable substitution for dynamic content injection at invocation time.

### Variable Types

- **`${input:variableName}`**: User-provided values prompted at invocation.
- **`${selection}`**: Currently selected text in the active editor.
- **`${file}`**: Active file path relative to the workspace.
- **`${workspaceFolder}`**: Workspace root directory absolute path.

Sources: [website/src/content/docs/learning-hub/copilot-configuration-basics.md:173-191](), [website/src/content/docs/learning-hub/understanding-copilot-context.md:1-50]()

---

## Tool Configuration and Permission Model

Tools extend prompt capabilities by enabling actions like file operations, terminal execution, or API calls.

### Built-in Tools

| Tool | Purpose |
|------|---------|
| `codebase` | Search and analyze code across the repository |
| `terminal` | Run shell commands |
| `edit` | Modify files in the workspace |
| `github` | Interact with GitHub APIs |
| `fetch` | Make HTTP requests |

Sources: [website/src/content/docs/learning-hub/understanding-mcp-servers.md:42-52](), [website/src/content/docs/learning-hub/building-custom-agents.md:88-98]()

### MCP Integration

Prompts can leverage external tools via Model Context Protocol (MCP) servers. The configuration for these servers is often stored in `.mcp.json` or `.github/mcp.json`. [website/src/content/docs/learning-hub/understanding-mcp-servers.md:62-72]()

- **RPCs**: The CLI exposes `mcp.config.list`, `mcp.config.add`, etc., for managing these servers. [website/src/content/docs/learning-hub/understanding-mcp-servers.md:135-148]()
- **Discovery**: Servers are discovered from the repository root up to the git root. [website/src/content/docs/learning-hub/copilot-configuration-basics.md:173-191]()

Sources: [website/src/content/docs/learning-hub/understanding-mcp-servers.md:19-148](), [website/src/content/docs/learning-hub/copilot-configuration-basics.md:173-191]()

---

## Quality Assurance Checklist

Every prompt file should pass this checklist before being committed to the `awesome-copilot` repository.

1. **Frontmatter Validation**: Ensure `description` is wrapped in single quotes and is not empty. [AGENTS.md:63]()
2. **Filename Check**: Ensure the filename is lowercase with hyphens. [AGENTS.md:64]()
3. **Build Success**: Run `npm run build` to ensure the prompt is correctly indexed in the generated README. [AGENTS.md:36-37]()
4. **Tool Verification**: If using MCP tools, ensure they are registered or documented. [website/src/content/docs/learning-hub/understanding-mcp-servers.md:95-111]()

Sources: [AGENTS.md:30-67](), [CONTRIBUTING.md:51-59]()

---

# Page: Prompt File Format and Quality Standards

# Prompt File Format and Quality Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [eng/constants.mjs](eng/constants.mjs)
- [eng/generate-website-data.mjs](eng/generate-website-data.mjs)
- [eng/update-readme.mjs](eng/update-readme.mjs)
- [eng/yaml-parser.mjs](eng/yaml-parser.mjs)
- [extensions/external.json](extensions/external.json)
- [instructions/prompt.instructions.md](instructions/prompt.instructions.md)
- [website/scripts/a11y-audit.mjs](website/scripts/a11y-audit.mjs)
- [website/src/pages/extension/[id].astro](website/src/pages/extension/[id].astro)
- [website/src/pages/extensions.astro](website/src/pages/extensions.astro)
- [website/src/scripts/pages/card-render.ts](website/src/scripts/pages/card-render.ts)
- [website/src/scripts/pages/extensions-render.ts](website/src/scripts/pages/extensions-render.ts)
- [website/src/scripts/pages/extensions.ts](website/src/scripts/pages/extensions.ts)

</details>



This page documents the technical specification for `.prompt.md` files, including frontmatter requirements, body structure conventions, variable substitution patterns, and quality standards. For information about how prompts are executed and invoked, see [Prompt Architecture and Guidelines](#5.1). For specific prompt examples, see [Task-Specific Prompts](#5.3).

## Purpose and Scope

Prompt files (`.prompt.md`) are Markdown documents with YAML frontmatter that define reusable task templates for GitHub Copilot Chat. They provide structured instructions following the pattern: `description` → `agent/model/tools` → `workflow` → `output` → `validation`. These files are:

- Stored in `.github/prompts/` by default [instructions/prompt.instructions.md:37]()
- Parsed using the same `vfile-matter` infrastructure as other `.md` files in the repository [eng/yaml-parser.mjs:23-33]()
- Invoked via `/` slash commands in Copilot Chat [instructions/prompt.instructions.md:24]()
- Validated through the same build pipeline as agents and skills [AGENTS.md:132-151]()

**Sources:** [instructions/prompt.instructions.md:1-89](), [eng/yaml-parser.mjs:1-57](), [AGENTS.md:1-151]()

## File Structure Overview

A `.prompt.md` file consists of YAML frontmatter delimited by `---` markers, followed by Markdown body content. The file is processed by GitHub Copilot's prompt loader, which extracts frontmatter fields to configure execution context and parses the body as instructions.

### Prompt File Processing Flow

```mermaid
graph TB
    subgraph "Prompt File (.prompt.md)"
        PromptFile["example.prompt.md"]
        Frontmatter["---<br/>description: 'Task summary'<br/>agent: 'agent'<br/>tools: ['codebase', 'edit']<br/>---"]
        Body["# Heading<br/>## Mission<br/>## Workflow<br/>## Output<br/>## QA"]
    end
    
    subgraph "Copilot Processing"
        Loader["Prompt Loader"]
        Parser["YAML Parser<br/>(vfile-matter)"]
        Context["Execution Context"]
        AgentSelection["Agent Selection<br/>(ask/edit/agent/@custom)"]
        ToolRegistry["Tool Registry<br/>(filesystem, shell, codebase, etc.)"]
    end
    
    subgraph "Runtime Execution"
        SubstituteVars["Variable Substitution<br/>${input:x}, ${selection}, ${file}"]
        ExecuteTools["Tool Invocation"]
        GenerateOutput["Generate Output"]
    end
    
    PromptFile --> Loader
    Loader --> Parser
    Parser --> Frontmatter
    Parser --> Body
    
    Frontmatter --> AgentSelection
    Frontmatter --> ToolRegistry
    Frontmatter --> Context
    
    Body --> SubstituteVars
    SubstituteVars --> ExecuteTools
    ExecuteTools --> GenerateOutput
    
    Context --> ExecuteTools
```

**Sources:** [instructions/prompt.instructions.md:1-89](), [eng/yaml-parser.mjs:23-57]()

## Frontmatter Specification

### Required and Recommended Fields

The YAML frontmatter controls how the prompt appears in the UI, which agent and model to use, and what tools are available during execution.

| Field | Status | Type | Description | Default Behavior |
|-------|--------|------|-------------|------------------|
| `description` | Recommended | String | Single sentence describing the prompt's actionable outcome | None - improves discoverability |
| `name` | Optional | String | Display name after typing `/` in chat | Uses filename (without `.prompt.md`) |
| `agent` | Recommended | String | Target agent: `ask`, `edit`, `agent`, or custom agent name | Current active agent |
| `model` | Optional | String | Language model identifier to use | Currently selected model |
| `tools` | Optional | List | Tool/tool set names available during execution | No additional tools |
| `argument-hint` | Optional | String | Hint text shown in chat input field | None |

**Sources:** [instructions/prompt.instructions.md:15-34]()

### Frontmatter Behavior Rules

1. **Agent Auto-Selection:** If `tools` are specified and the current agent is `ask` or `edit`, the agent automatically becomes `agent` to enable tool execution [instructions/prompt.instructions.md:33](). This ensures tool-using prompts don't fail due to insufficient permissions.

2. **Quoting Convention:** Use single quotes for string values. Maintain one field per line for readability and cleaner `git diff` output [instructions/prompt.instructions.md:32]().

3. **Extension Fields:** Organizations may add custom frontmatter fields (`language`, `tags`, `visibility`, etc.) without breaking prompt execution [instructions/prompt.instructions.md:34]().

### Frontmatter Field Interactions

```mermaid
graph LR
    subgraph "Frontmatter Processing"
        FF["Frontmatter Fields"]
        ToolsField["tools: ['codebase', 'edit']"]
        AgentField["agent: 'ask'"]
        ModelField["model: 'gpt-4'"]
    end
    
    subgraph "Runtime Logic"
        CheckTools{"tools<br/>specified?"}
        CheckAgent{"agent is<br/>ask/edit?"}
        OverrideAgent["Override agent → 'agent'"]
        UseSpecified["Use specified agent"]
        ModelSelection["Apply model preference"]
        ToolLoad["Load tool set"]
    end
    
    FF --> ToolsField
    FF --> AgentField
    FF --> ModelField
    
    ToolsField --> CheckTools
    AgentField --> CheckAgent
    
    CheckTools -->|Yes| CheckAgent
    CheckTools -->|No| UseSpecified
    CheckAgent -->|Yes| OverrideAgent
    CheckAgent -->|No| UseSpecified
    
    OverrideAgent --> ToolLoad
    UseSpecified --> ToolLoad
    ModelField --> ModelSelection
    
    ToolLoad --> ModelSelection
```

**Sources:** [instructions/prompt.instructions.md:32-34]()

## Body Structure and Sections

The Markdown body should follow a predictable logical flow: **why → context → inputs → actions → outputs → validation**.

```mermaid
graph LR
    subgraph "Recommended Section Flow"
        H1["# Top-level Heading<br/>(matches prompt intent)"]
        S1["Mission / Primary Directive<br/>(WHY)"]
        S2["Scope & Preconditions<br/>(CONTEXT)"]
        S3["Inputs<br/>(WHAT)"]
        S4["Workflow<br/>(HOW - step-by-step)"]
        S5["Output Expectations<br/>(DELIVERABLE)"]
        S6["Quality Assurance<br/>(VALIDATION)"]
        
        H1 --> S1
        S1 --> S2
        S2 --> S3
        S3 --> S4
        S4 --> S5
        S5 --> S6
    end
```

**Sources:** [instructions/prompt.instructions.md:40-44]()

### Section Guidelines

1. **Top-level Heading:** Start with an `#` level heading that matches the prompt intent for Quick Pick search visibility [instructions/prompt.instructions.md:41](). The `extractTitle` function in the build system specifically looks for this first heading after the frontmatter [eng/update-readme.mjs:143-178]().

2. **Predictable Sections:** While section names can be adapted to fit the domain, maintain the logical flow [instructions/prompt.instructions.md:42-43]():
   - **Mission/Primary Directive:** Why this prompt exists
   - **Scope & Preconditions:** When to use it and what must be true
   - **Inputs:** Required variables and context
   - **Workflow:** Step-by-step instructions
   - **Output Expectations:** Format and deliverables
   - **Quality Assurance:** Validation criteria

3. **Cross-References:** Link to related prompts or instruction files using relative paths [instructions/prompt.instructions.md:44]().

**Sources:** [instructions/prompt.instructions.md:40-44](), [eng/update-readme.mjs:143-178]()

## Variable Substitution and Context

Prompts use `${}` syntax for variable substitution at execution time. The Copilot runtime resolves variables from user input, editor context, and workspace state before executing the prompt instructions.

### Variable Substitution Pipeline

```mermaid
graph LR
    subgraph "Prompt Template"
        Template["# Task<br/>Refactor ${input:className:MyClass}<br/>in ${file}<br/>for ${input:reason}"]
    end
    
    subgraph "Variable Sources"
        UserInput["User Input<br/>className: 'UserService'<br/>reason: 'performance'"]
        EditorContext["Editor Context<br/>file: 'src/services/user.ts'<br/>selection: 'export class UserService'<br/>workspaceFolder: '/home/user/project'"]
    end
    
    subgraph "Resolution"
        Resolver["Variable Resolver"]
        CheckVar{"Variable<br/>available?"}
        Prompt["Prompt User"]
        UseDefault["Use placeholder<br/>or halt"]
        Substitute["Substitute value"]
    end
    
    subgraph "Executed Instruction"
        Result["# Task<br/>Refactor UserService<br/>in src/services/user.ts<br/>for performance"]
    end
    
    Template --> Resolver
    UserInput --> Resolver
    EditorContext --> Resolver
    
    Resolver --> CheckVar
    CheckVar -->|Yes| Substitute
    CheckVar -->|No| Prompt
    Prompt --> UseDefault
    UseDefault --> Substitute
    
    Substitute --> Result
```

**Sources:** [instructions/prompt.instructions.md:46-49]()

### Variable Syntax Reference

| Syntax | Purpose | Example | Behavior |
|--------|---------|---------|----------|
| `${input:varName}` | Required user input | `${input:className}` | Prompts user if not provided |
| `${input:varName:placeholder}` | Input with placeholder | `${input:className:MyService}` | Shows "MyService" as hint |
| `${selection}` | Selected text in editor | `${selection}` | Empty string if no selection |
| `${file}` | Active file path | `${file}` | Relative to workspace root |
| `${workspaceFolder}` | Workspace root path | `${workspaceFolder}` | Absolute path |

**Sources:** [instructions/prompt.instructions.md:47-48]()

### Variable Handling Best Practices

1. **Provide Defaults:** Include placeholders in `${input:varName:defaultValue}` syntax [instructions/prompt.instructions.md:47]().
2. **Document Fallbacks:** Explicitly state what happens when context is missing [instructions/prompt.instructions.md:49]().
3. **Use Contextual Variables Sparingly:** Only reference `${selection}`, `${file}`, etc. when essential to the prompt [instructions/prompt.instructions.md:48]().
4. **Explain Interpretation:** Document how Copilot should interpret each variable value [instructions/prompt.instructions.md:48]().

**Sources:** [instructions/prompt.instructions.md:46-49]()

## Tool Configuration and Permissions

The `tools` field in frontmatter controls what capabilities the prompt can access during execution.

### Tool Specification Guidelines

1. **Least Privilege:** Limit `tools` to the smallest set that enables the task [instructions/prompt.instructions.md:52]().
2. **Execution Order:** List tools in preferred execution order when sequence matters [instructions/prompt.instructions.md:52]().
3. **Inheritance:** If the prompt inherits tools from a chat mode, document that relationship and any critical behaviors [instructions/prompt.instructions.md:53]().
4. **Destructive Operations:** Include guard rails and confirmation steps for file creation, edits, or terminal commands [instructions/prompt.instructions.md:54]().

### Tool Declaration Example

```yaml
---
agent: 'agent'
tools:
  - 'filesystem'
  - 'shell'
description: 'Creates project structure and runs initialization scripts'
---
```

**Sources:** [instructions/prompt.instructions.md:51-54]()

## Instruction Tone and Style

Prompt instructions target Copilot as the audience and must be clear, unambiguous, and localization-friendly.

### Writing Guidelines

| Guideline | Description | Example |
|-----------|-------------|---------|
| **Imperative Voice** | Use direct, imperative sentences | "Analyze", "Generate", "Summarize" [instructions/prompt.instructions.md:57]() |
| **Short Sentences** | Keep sentences concise and unambiguous | Follow Google Developer Documentation practices [instructions/prompt.instructions.md:58]() |
| **Neutral Language** | Avoid idioms, humor, or cultural references | Use inclusive, neutral terminology [instructions/prompt.instructions.md:59]() |
| **Localization Ready** | Structure for easy translation | No culturally-specific phrases [instructions/prompt.instructions.md:58-59]() |

**Sources:** [instructions/prompt.instructions.md:56-59]()

## Output Expectations and Validation

Clear output definitions ensure Copilot knows exactly what to produce and when to halt or retry.

```mermaid
graph LR
    subgraph "Output Definition Components"
        FORMAT["Format Specification<br/>(Markdown, JSON, code)"]
        STRUCTURE["Structure Requirements<br/>(sections, fields)"]
        LOCATION["Location/Target<br/>(file path, inline)"]
    end
    
    subgraph "Success Criteria"
        SUCCESS["Success Conditions<br/>(completeness checks)"]
        FAILURE["Failure Triggers<br/>(halt conditions)"]
        VALIDATION["Validation Steps<br/>(commands, checks)"]
    end
    
    FORMAT --> SUCCESS
    STRUCTURE --> SUCCESS
    LOCATION --> SUCCESS
    
    SUCCESS --> VALIDATION
    FAILURE --> VALIDATION
```

**Sources:** [instructions/prompt.instructions.md:61-64]()

### Output Specification Requirements

1. **Format and Structure:** Specify exact format, structure, and location [instructions/prompt.instructions.md:62]().
2. **Success and Failure Criteria:** Define when to halt or retry [instructions/prompt.instructions.md:63]().
3. **Validation Steps:** Provide actionable validation methods [instructions/prompt.instructions.md:64]().

**Sources:** [instructions/prompt.instructions.md:61-64]()

## Quality Assurance Checklist

Every prompt file must pass validation criteria before submission. The checklist follows the structure defined in [instructions/prompt.instructions.md:71-78]().

### Pre-Submission Validation Checklist

| Category | Check Item | Validation Method | Reference |
|----------|-----------|-------------------|-----------|
| **Frontmatter** | Complete required/recommended fields | `parseFrontmatter()` [eng/yaml-parser.mjs:23]() | [instructions/prompt.instructions.md:72]() |
| **Permissions** | Tools follow least-privilege principle | Manual review | [instructions/prompt.instructions.md:72]() |
| **Inputs** | Placeholders, defaults, fallback behaviors | Manual review | [instructions/prompt.instructions.md:73]() |
| **Workflow** | No gaps in preparation → execution → post-processing | Manual review | [instructions/prompt.instructions.md:74]() |
| **Output** | Formatting and storage details specified | Manual review | [instructions/prompt.instructions.md:75]() |
| **Validation** | Actionable validation steps (commands, diffs) | Manual review | [instructions/prompt.instructions.md:76]() |
| **Compliance** | Security/compliance/privacy policies current | Manual review | [instructions/prompt.instructions.md:77]() |
| **Execution** | Prompt executes successfully | Test: "Chat: Run Prompt" in VS Code | [instructions/prompt.instructions.md:78]() |

**Sources:** [instructions/prompt.instructions.md:71-78](), [eng/yaml-parser.mjs:23-57]()

### Validation Integration with Build System

```mermaid
graph TB
    subgraph "Prompt Files"
        PromptMD["prompts/*.prompt.md"]
    end
    
    subgraph "Validation Scripts"
        YAMLParser["eng/yaml-parser.mjs<br/>parseFrontmatter()"]
        WebsiteGen["eng/generate-website-data.mjs"]
    end
    
    subgraph "Validation Checks"
        FrontmatterCheck["Frontmatter validation<br/>(required fields)"]
        BodyCheck["Body structure check<br/>(sections present)"]
        SyntaxCheck["Markdown syntax validation"]
    end
    
    subgraph "CI/CD"
        BuildWorkflow["npm run build"]
        ValidateWorkflow["npm run skill:validate"]
    end
    
    subgraph "Output"
        Pass["✓ Validation passed"]
        Fail["✗ Validation failed"]
    end
    
    PromptMD --> YAMLParser
    YAMLParser --> WebsiteGen
    WebsiteGen --> FrontmatterCheck
    WebsiteGen --> BodyCheck
    
    FrontmatterCheck --> BuildWorkflow
    BodyCheck --> BuildWorkflow
    
    BuildWorkflow --> Pass
    BuildWorkflow --> Fail
```

**Sources:** [instructions/prompt.instructions.md:78](), [eng/generate-website-data.mjs:23-27](), [eng/yaml-parser.mjs:23-57]()

## File Naming and Placement

### Naming Conventions

1. **Format:** Use kebab-case with `.prompt.md` extension [instructions/prompt.instructions.md:37]().
2. **Descriptive Names:** Filename should communicate the action clearly [instructions/prompt.instructions.md:38]().
3. **Storage Location:** Store in `.github/prompts/` unless workspace standards specify otherwise [instructions/prompt.instructions.md:37]().

**Sources:** [instructions/prompt.instructions.md:36-38]()

## Maintenance and Evolution

### Version Control Best Practices

1. **Co-location with Affected Code:** Version-control prompts alongside the code they affect [instructions/prompt.instructions.md:81]().
2. **Update Triggers:** Update prompts when dependencies, tooling, or review processes change [instructions/prompt.instructions.md:81]().
3. **Periodic Review:** Schedule regular reviews to validate tool lists, model requirements, and linked documentation [instructions/prompt.instructions.md:82]().
4. **Cross-Repository Coordination:** Extract common guidance into instruction files (`.instructions.md`) or shared prompt packs [instructions/prompt.instructions.md:83]().

**Sources:** [instructions/prompt.instructions.md:80-83]()

## Additional Resources

- [VS Code Prompt Files Documentation](https://code.visualstudio.com/docs/copilot/customization/prompt-files#_prompt-file-format) [instructions/prompt.instructions.md:86]()
- [Awesome Copilot Prompt Files](https://github.com/github/awesome-copilot/tree/main/prompts) [instructions/prompt.instructions.md:87]()
- [Tool Configuration Guide](https://code.visualstudio.com/docs/copilot/chat/chat-agent-mode#_agent-mode-tools) [instructions/prompt.instructions.md:88]()

**Sources:** [instructions/prompt.instructions.md:85-89]()

---

# Page: Task-Specific Prompts

# Task-Specific Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/README.agents.md](docs/README.agents.md)
- [docs/README.plugins.md](docs/README.plugins.md)
- [docs/README.skills.md](docs/README.skills.md)
- [eng/constants.mjs](eng/constants.mjs)
- [eng/generate-website-data.mjs](eng/generate-website-data.mjs)
- [eng/update-readme.mjs](eng/update-readme.mjs)
- [eng/yaml-parser.mjs](eng/yaml-parser.mjs)
- [extensions/external.json](extensions/external.json)
- [plugins/external.json](plugins/external.json)
- [skills/sponsor-finder/SKILL.md](skills/sponsor-finder/SKILL.md)
- [website/scripts/a11y-audit.mjs](website/scripts/a11y-audit.mjs)
- [website/src/pages/extension/[id].astro](website/src/pages/extension/[id].astro)
- [website/src/pages/extensions.astro](website/src/pages/extensions.astro)
- [website/src/scripts/pages/card-render.ts](website/src/scripts/pages/card-render.ts)
- [website/src/scripts/pages/extensions-render.ts](website/src/scripts/pages/extensions-render.ts)
- [website/src/scripts/pages/extensions.ts](website/src/scripts/pages/extensions.ts)

</details>



## Purpose and Scope

This page documents the collection of task-specific prompt files available in the `awesome-copilot` repository. These are reusable prompt templates designed for common development workflows, each with structured inputs, step-by-step execution logic, and defined output expectations. 

For general information about the prompt file format and frontmatter schema, see **5.2 Prompt File Format and Quality Standards**. For architectural decisions on when to use prompts versus agents or skills, see **5.1 Prompt Architecture and Guidelines**.

---

## Overview of Task-Specific Prompts

Task-specific prompts are `.prompt.md` files stored in the repository that encapsulate repeatable development tasks into a structured template. Each prompt combines:

- **Frontmatter metadata**: Defines description, target agent, required tools, and model requirements [eng/yaml-parser.mjs:23-57]().
- **Input parameters**: Uses `${input:variableName[:placeholder]}` syntax for user-supplied data [eng/generate-website-data.mjs:254-266]().
- **Contextual variables**: Leverages `${selection}`, `${file}`, and `${workspaceFolder}` to pull IDE state.
- **Step-by-step workflow**: Detailed instructions for Copilot to execute a multi-stage task.
- **Output format specifications**: Validation criteria and structure for the final result.

Unlike agents (which define personas and tool access [docs/README.agents.md:1-3]()) or skills (which bundle executable assets like scripts and templates [docs/README.skills.md:3-5]()), prompts focus on **task choreography**—guiding Copilot through explicit decision points and quality gates.

Sources: [docs/README.skills.md:3-5](), [eng/yaml-parser.mjs:23-57](), [eng/generate-website-data.mjs:254-266](), [docs/README.agents.md:1-3]()

---

## Prompt Structure and Conventions

### File Organization and Discovery

All prompts follow kebab-case naming and the `.prompt.md` extension. The build system extracts metadata from these files to generate discovery data for the website [eng/generate-website-data.mjs:49-65]().

```mermaid
graph TD
    subgraph "File_System_Space"
        P1["conventional-commit.prompt.md"]
        P2["git-flow-branch-creator.prompt.md"]
        P3["java-refactoring.prompt.md"]
    end

    subgraph "Code_Entity_Space"
        Parser["yaml-parser.mjs:parseFrontmatter"]
        Gen["generate-website-data.mjs:generateAgentsData"]
        Extract["update-readme.mjs:extractTitle"]
    end

    P1 --> Parser
    P2 --> Parser
    P3 --> Parser
    Parser --> Gen
    Gen --> Extract
```
**Diagram: Prompt Discovery and Metadata Extraction Flow**

Sources: [eng/generate-website-data.mjs:49-65](), [eng/yaml-parser.mjs:23-57](), [eng/update-readme.mjs:123-141]()

---

### Body Structure Pattern

Task-specific prompts in this repository follow a consistent mission-driven pattern to ensure reliability across different LLM models.

```mermaid
graph TB
    Mission["# Mission<br/>Primary objective and intent"]
    Scope["## Scope & Preconditions<br/>Context requirements and constraints"]
    Inputs["## Inputs<br/>Variables, selections, file context"]
    Workflow["## Workflow<br/>Step-by-step execution logic"]
    Output["## Output Expectations<br/>Format, structure, destination"]
    QA["## Quality Assurance<br/>Validation steps and acceptance criteria"]
    
    Mission --> Scope
    Scope --> Inputs
    Inputs --> Workflow
    Workflow --> Output
    Output --> QA
```
**Diagram: Standard Prompt Body Structure**

---

## Example Prompts and Use Cases

### Conventional Commit Generator
**File**: `.github/prompts/conventional-commit.prompt.md`

This prompt generates a standardized commit message following the [Conventional Commits](https://www.conventionalcommits.org/) specification by analyzing staged Git changes.

| Feature | Implementation |
| :--- | :--- |
| **Agent** | `agent` (to allow tool execution) |
| **Tools** | `git` (to run `git diff --cached`) |
| **Argument Hint** | `Commit scope (optional)` |
| **Workflow** | Analyzes hunks, infers type (feat/fix), and formats the header. |

Sources: [eng/yaml-parser.mjs:71-80](), [eng/update-readme.mjs:181-192]()

### Git Flow Branch Creator
**File**: `.github/prompts/git-flow-branch-creator.prompt.md`

Automates the creation of branches using the `feature/`, `bugfix/`, or `hotfix/` prefix while linking them to specific GitHub issues.

```mermaid
graph LR
    UserPrompt["User Input<br/>(issue #, type)"]
    GH_Tool["GitHub Tool<br/>(Fetch Issue Title)"]
    Slugify["Logic<br/>(Create slug-name)"]
    Git_Tool["Git Tool<br/>(git checkout -b)"]

    UserPrompt --> GH_Tool
    GH_Tool --> Slugify
    Slugify --> Git_Tool
```
**Diagram: Git Flow Branch Creation Workflow**

Sources: [eng/yaml-parser.mjs:102-120](), [eng/update-readme.mjs:54-108]()

### Java Refactoring Assistant
**File**: `.github/prompts/java-refactoring.prompt.md`

Provides a safety-first approach to Java refactoring. It uses the `edit` agent to modify code and the `terminal` tool to run Maven or Gradle tests, rolling back changes if tests fail.

- **Use Case**: Safely extracting methods or renaming classes in complex legacy Java codebases.
- **Safety Gate**: Runs `mvn test` or `gradle test` before finalizing the commit.

Sources: [eng/yaml-parser.mjs:71-80](), [AGENTS.md:68-72]()

### Memory Merger
**File**: `.github/prompts/memory-merger.prompt.md`

Consolidates conversation context across multiple chat sessions by merging, deduplicating, and summarizing historical interactions into a `.github/copilot-memory.md` file.

- **Use Case**: Maintaining long-term context for large projects where chat history becomes fragmented.
- **Logic**: Extracts facts, identifies contradictions, and creates a unified project "memory" for the agent.

Sources: [eng/generate-website-data.mjs:87-90](), [eng/yaml-parser.mjs:23-57]()

---

## Relationship to Other Primitives

Prompts often act as the "glue" between other system primitives like Agents and Skills.

| Resource Type | Role | When to use Prompt instead? |
| :--- | :--- | :--- |
| **Custom Agent** | Specialized persona with persistent tools [docs/README.agents.md:1-3](). | When you need a specific workflow, not just a persona. |
| **Agent Skill** | Bundled assets and executable scripts [docs/README.skills.md:3-5](). | When the task is purely text/instruction based. |
| **Instruction** | Persistent standards applied to file patterns [AGENTS.md:8-9](). | When the task is an on-demand action, not a constant rule. |

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        User["User Prompt"]
        MD["Prompt File (.prompt.md)"]
    end

    subgraph "Code_Entity_Space"
        Agent["Custom Agent (.agent.md)"]
        Skill["Skill (SKILL.md)"]
        Hook["Hook (hooks.json)"]
    end

    User --> MD
    MD -->|invokes| Agent
    Agent -->|loads| Skill
    Skill -->|triggers| Hook
```
**Diagram: Prompt-to-Code Entity Interaction Map**

Sources: [docs/README.agents.md:1-3](), [docs/README.skills.md:3-5](), [AGENTS.md:8-9](), [eng/yaml-parser.mjs:203-212]()

---

# Page: Agentic Workflows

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

# Page: Workflow Architecture and Execution

# Workflow Architecture and Execution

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

</details>



This document covers the technical architecture and execution model of agentic workflows in GitHub Actions. It explains how workflow files are triggered, the runtime environment in which they execute, the permissions and security model, and how natural language instructions are processed by the Copilot coding agent.

## Purpose and Scope

Agentic workflows are AI-powered repository automations that run GitHub Copilot coding agents within GitHub Actions runners. Unlike traditional GitHub Actions workflows that execute predefined scripts, agentic workflows accept natural language instructions and delegate execution to an AI agent that can read repository context, make decisions, and produce outputs through a controlled interface.

This page focuses on:
- The two-stage execution lifecycle (Activation + Agent jobs)
- The GitHub Actions runner environment and Copilot engine integration
- The AWF Sandbox and MCP Gateway security layers
- The permissions model and least-privilege design
- The safe-outputs mechanism for controlled repository modifications

## Workflow File Structure and Compilation

Agentic workflows are defined as markdown files in the `.github/workflows/` directory with YAML frontmatter. These source files are compiled into `.lock.yml` GitHub Actions workflow files using the `gh aw compile` command.

```mermaid
graph TB
    SourceMD["workflow.md<br/>(Source file)"]
    Compile["gh aw compile<br/>(CLI tool)"]
    LockYML["workflow.lock.yml<br/>(GitHub Actions workflow)"]
    GHActions["GitHub Actions<br/>(Execution environment)"]
    
    SourceMD -->|"Compile"| Compile
    Compile -->|"Generate"| LockYML
    LockYML -->|"Trigger"| GHActions
    
    subgraph "Source Definition"
        Frontmatter["Frontmatter:<br/>on, permissions,<br/>safe-outputs"]
        Instructions["Natural Language<br/>Instructions"]
        Frontmatter -.->|"Part of"| SourceMD
        Instructions -.->|"Part of"| SourceMD
    end
    
    subgraph "Execution"
        Runner["GitHub Actions Runner"]
        CopilotAgent["Copilot Coding Agent"]
        SafeOutputs["Safe Outputs Handler"]
        
        GHActions --> Runner
        Runner --> CopilotAgent
        CopilotAgent --> SafeOutputs
    end
```

**Workflow Metadata Extraction**

The `parseWorkflowMetadata` function in `eng/yaml-parser.mjs` extracts metadata from workflow markdown files. It parses the frontmatter to retrieve:
- `name`: Human-readable workflow name
- `description`: Purpose description
- `on`: Trigger event configuration (object or string)
- Derived `triggers`: Array of trigger event names extracted from the `on` field keys

Sources: [.github/workflows/codeowner-update.md:1-20](), [.github/workflows/pr-duplicate-check.md:1-18](), [.github/workflows/duplicate-resource-detector.md:1-15](), [.github/workflows/learning-hub-updater.md:1-17](), [.github/workflows/resource-staleness-report.md:1-15]()

## Two-Stage Execution Model: Activation Job + Agent Job

Agentic Workflows (AWF) utilize a two-stage execution model within GitHub Actions: an `activation` job and an `agent` job. This separation enhances security, provides a controlled environment for the AI agent, and allows for pre-processing and validation before the agent's execution.

### Workflow Execution Flow
```mermaid
graph TD
    A["GitHub Event Trigger"] --> B["Workflow .lock.yml"]
    B --> C["activation [Job]"]
    C --> D{"Pre-activation Checks"}
    D -- "Passed" --> E["agent [Job]"]
    D -- "Failed" --> F["Workflow Termination"]
    E --> G["AWF Sandbox Environment"]
    G --> H["Copilot Agent"]
    H --> I["MCP Gateway"]
    I --> J["External Tools/APIs"]
    H --> K["Safe Outputs"]
    K --> L["GitHub API"]
    L --> M["Repository Changes"]
```
Sources: [.github/workflows/codeowner-update.lock.yml:65-86](), [.github/workflows/pr-duplicate-check.lock.yml:67-87](), [.github/workflows/duplicate-resource-detector.lock.yml:71-85](), [.github/workflows/learning-hub-updater.lock.yml:72-86](), [.github/workflows/resource-staleness-report.lock.yml:70-84]()

### Activation Job

The `activation` job is the initial entry point. It runs on a standard GitHub Actions runner (e.g., `ubuntu-slim`) and is responsible for:

1.  **Pre-activation Checks**: Validating the trigger event and checking for stale lock files.
    *   `needs.pre_activation.outputs.activated == 'true'` is a common condition for proceeding [.github/workflows/codeowner-update.lock.yml:69-71]().
    *   `stale_lock_file_failed` output indicates if the `.lock.yml` is out of sync with the `.md` source [.github/workflows/codeowner-update.lock.yml:92]().
2.  **Setup Scripts**: Initializes the environment for the agent job.
    *   Uses `github/gh-aw-actions/setup@ba6380cc6e5be5d21677bebe04d52fb48e3abec7` [.github/workflows/codeowner-update.lock.yml:98]() to prepare the runner.
3.  **Agentic Run Info Generation**: Collects and outputs metadata about the agent, such as `engine_id` (e.g., "copilot"), `model` (e.g., `1.0.65`), and trace IDs [.github/workflows/codeowner-update.lock.yml:86-91]().
4.  **Output Collection**: Gathers sanitized inputs (e.g., `body`, `text`, `title` from comments or PRs) that the agent will use [.github/workflows/codeowner-update.lock.yml:80-94]().

Sources: [.github/workflows/codeowner-update.lock.yml:65-123](), [.github/workflows/pr-duplicate-check.lock.yml:67-128](), [.github/workflows/duplicate-resource-detector.lock.yml:71-126]()

### Agent Job

The `agent` job is where the AI agent's core logic executes. It is conditionally run based on the success of the `activation` job.

1.  **Environment Setup**: The `agent` job sets up the AWF sandbox, which includes specific container images for security and tool access.
    *   `ghcr.io/github/gh-aw-firewall/agent:0.27.11` [.github/workflows/codeowner-update.lock.yml:46]()
    *   `ghcr.io/github/gh-aw-firewall/api-proxy:0.27.11` [.github/workflows/codeowner-update.lock.yml:47]()
    *   `ghcr.io/github/gh-aw-firewall/squid:0.27.11` [.github/workflows/codeowner-update.lock.yml:48]()
    *   `ghcr.io/github/gh-aw-mcpg:v0.3.30` (MCP Gateway) [.github/workflows/codeowner-update.lock.yml:49]()
    *   `ghcr.io/github/github-mcp-server:v1.4.0` (MCP Server) [.github/workflows/codeowner-update.lock.yml:51]()
2.  **Copilot Agent Execution**: The Copilot agent receives the natural language instructions from the workflow's markdown body and context passed from the `activation` job.
3.  **Safe Outputs**: Modifications to the repository are performed via the `safe-outputs` mechanism [.github/workflows/codeowner-update.md:15-22]().

Sources: [.github/workflows/codeowner-update.lock.yml:44-51](), [.github/workflows/codeowner-update.md:15-22]()

## AWF Sandbox and MCP Gateway

The Agentic Workflow (AWF) sandbox provides a secure and isolated environment for the Copilot agent's execution. A key component is the Model Context Protocol (MCP) Gateway.

### AWF Sandbox Architecture
```mermaid
graph TD
    A["GitHub Actions Runner"] --> B["AWF Sandbox Container"]
    B --> C["gh-aw-firewall/agent"]
    B --> D["gh-aw-firewall/api-proxy"]
    B --> E["gh-aw-firewall/squid"]
    C --> F["gh-aw-mcpg [Gateway]"]
    F --> G["github-mcp-server"]
    G --> H["External Tools/APIs"]
    G --> I["GitHub API"]

    subgraph "AWF Sandbox Containers"
        C
        D
        E
        F
        G
    end
```
Sources: [.github/workflows/codeowner-update.lock.yml:44-51](), [website/src/content/docs/learning-hub/understanding-mcp-servers.md:23-39]()

### Components

-   **MCP Gateway Container (`ghcr.io/github/gh-aw-mcpg`)**: The central point for all tool interactions. It acts as a secure intermediary between the Copilot agent and the MCP Server [.github/workflows/codeowner-update.lock.yml:49]().
-   **MCP Server Container (`ghcr.io/github/github-mcp-server`)**: Hosts the actual implementations of the tools (e.g., GitHub API tools) [.github/workflows/codeowner-update.lock.yml:51]().
-   **Squid Proxy**: Provides network isolation and control, ensuring the agent can only access approved external resources [.github/workflows/codeowner-update.lock.yml:48]().

The MCP Gateway ensures that tool calls from the agent conform to defined schemas and security policies [website/src/content/docs/learning-hub/understanding-mcp-servers.md:23-39]().

## Trigger Events Architecture

Workflows are activated by events specified in the `on` frontmatter field.

| Trigger Type | Description | Example |
| :--- | :--- | :--- |
| `schedule` | Cron-based periodic execution | `cron: "50 21 * * 4"` [.github/workflows/duplicate-resource-detector.md:3-4]() |
| `issue_comment` | Triggered by comments on Issues/PRs | `types: [created]` [.github/workflows/codeowner-update.md:5]() |
| `pull_request` | Triggered by PR lifecycle events | `types: [opened, synchronize]` [.github/workflows/pr-duplicate-check.md:55-58]() |
| `workflow_dispatch`| Manual manual trigger | `inputs: { aw_context: ... }` [.github/workflows/duplicate-resource-detector.md:57-64]() |

Sources: [.github/workflows/codeowner-update.md:3-6](), [.github/workflows/duplicate-resource-detector.md:3-4](), [.github/workflows/pr-duplicate-check.md:54-59]()

## Permissions and Security Model

Agentic workflows follow a least-privilege permissions model.

**Read Permissions**
Workflows declare required read permissions explicitly in frontmatter.
```yaml
permissions:
  contents: read
  pull-requests: read
  issues: read
```
Sources: [.github/workflows/codeowner-update.md:7-11](), [.github/workflows/pr-duplicate-check.md:60]()

**No Direct Write Access**
Agentic workflows do not have direct write access to the repository. All modifications must go through the **Safe Outputs** mechanism, which uses the `copilot-requests: write` permission to request changes rather than executing them directly [.github/workflows/codeowner-update.md:11]().

## Safe Outputs Mechanism

Safe outputs provide a controlled interface for repository modifications with strict constraints.

```mermaid
graph TB
    subgraph "Safe Output Declarations"
        AddCommentConfig["add-comment:<br/>max: 1"]
        CreateIssueConfig["create-issue:<br/>close-older-issues: true"]
        CreatePRConfig["create-pull-request:<br/>base-branch: main<br/>title-prefix: '[codeowner]'"]
    end
    
    subgraph "Runtime Guardrails"
        AgentRequest["Agent produces content"]
        Validate["Validate Constraints"]
        Execute["Execute via MCP/GitHub API"]
        
        AgentRequest --> Validate
        Validate --> Execute
    end
    
    AddCommentConfig --> AgentRequest
    CreateIssueConfig --> AgentRequest
    CreatePRConfig --> AgentRequest
```

**Common Constraints:**
- `max`: Limits the number of times an output can be produced (e.g., `max: 1` for comments) [.github/workflows/codeowner-update.md:21]().
- `title-prefix`: Enforces a standard prefix for PRs or Issues [.github/workflows/codeowner-update.md:18]().
- `base-branch`: Restricts PRs to specific target branches [.github/workflows/codeowner-update.md:17]().
- `close-older-issues`: Automatically manages issue lifecycle [.github/workflows/resource-staleness-report.md:12]().

Sources: [.github/workflows/codeowner-update.md:15-22](), [.github/workflows/resource-staleness-report.md:10-13](), [.github/workflows/pr-duplicate-check.md:13-18]()

## Natural Language Execution Bridge

The `agent` job bridges "Natural Language Space" to "Code Entity Space" by processing the Markdown instructions using the Copilot engine.

| Instruction Step | Code/Tool Mapping | File Reference |
| :--- | :--- | :--- |
| "Gather PR Information" | `github` toolset / `pull_request` API | [.github/workflows/codeowner-update.md:42-46]() |
| "Read CODEOWNERS" | `codebase` tool / `contents` API | [.github/workflows/codeowner-update.md:61-63]() |
| "Create the PR" | `create-pull-request` safe-output | [.github/workflows/codeowner-update.md:82-89]() |
| "Post Confirmation" | `add-comment` safe-output | [.github/workflows/codeowner-update.md:90-95]() |

The `engine_id: copilot` [.github/workflows/codeowner-update.lock.yml:86]() handles the reasoning required to map these instructions to the `github` toolsets defined in the frontmatter [.github/workflows/codeowner-update.md:12-14]().

Sources: [.github/workflows/codeowner-update.md:25-95](), [.github/workflows/codeowner-update.lock.yml:86]()

---

# Page: Workflow Definition Format

# Workflow Definition Format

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
- [workflows/ospo-contributors-report.md](workflows/ospo-contributors-report.md)
- [workflows/ospo-org-health.md](workflows/ospo-org-health.md)
- [workflows/ospo-release-compliance-checker.md](workflows/ospo-release-compliance-checker.md)
- [workflows/ospo-stale-repos.md](workflows/ospo-stale-repos.md)
- [workflows/relevance-check.md](workflows/relevance-check.md)
- [workflows/relevance-summary.md](workflows/relevance-summary.md)
- [workflows/weekly-comment-sync.md](workflows/weekly-comment-sync.md)

</details>



This document specifies the file format for Agentic Workflow definition files. Agentic Workflows are AI-powered repository automations written in markdown with YAML frontmatter and natural language instructions. This page covers the structure of the `*.md` source files that define these workflows and their compilation to `.lock.yml` files.

## Overview

Agentic Workflows are defined as standalone markdown files, typically located in the `workflows/` directory or within `.github/workflows/` for repository-specific automations. Each workflow file consists of two parts:

1.  **YAML Frontmatter**: Structured metadata declaring triggers, permissions, toolsets, and output constraints.
2.  **Natural Language Body**: Markdown-formatted instructions describing the workflow's behavior, which are interpreted by the AI engine at runtime.

The workflow source files (`*.md`) are compiled by the `gh aw compile` tool into executable GitHub Actions workflow files (`*.lock.yml`).

**Sources:** [docs/README.workflows.md:1-3](), [docs/README.workflows.md:11-13](), [.github/workflows/codeowner-update.md:1-23]()

## File Structure and Data Flow

The following diagram illustrates how the `gh-aw` system processes markdown source files into executable GitHub Actions workflows.

### Workflow Compilation Lifecycle
```mermaid
graph TB
    subgraph "Natural Language Space (Source)"
        MD_Source["Workflow Definition (*.md)"]
        FM["YAML Frontmatter"]
        Instr["Markdown Instructions"]
    end
    
    subgraph "Compilation Logic (Code Entity Space)"
        Compiler["gh aw compile (v0.81.6)"]
        Parser["yaml-parser.mjs: parseWorkflowMetadata"]
    end
    
    subgraph "Execution Space (Lock File)"
        LockFile["Compiled Workflow (*.lock.yml)"]
        Metadata["gh-aw-metadata (JSON)"]
        Manifest["gh-aw-manifest (JSON)"]
        Jobs["GitHub Actions Jobs"]
    end
    
    MD_Source --> FM
    MD_Source --> Instr
    
    FM --> Parser
    Parser --> Compiler
    Instr --> Compiler
    
    Compiler --> LockFile
    LockFile --> Metadata
    LockFile --> Manifest
    LockFile --> Jobs
```
**Sources:** [eng/yaml-parser.mjs:256-297](), [.github/workflows/codeowner-update.lock.yml:1-3](), [docs/README.workflows.md:16-19]()

## Frontmatter Specification

The YAML frontmatter defines the operational parameters of the workflow.

### Required Fields
| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Human-readable name for the workflow. |
| `description` | string | Brief summary of the workflow's purpose. |
| `on` | object | Trigger configuration (GitHub Actions syntax). |
| `permissions` | object | Minimum GitHub token permissions required. |

### Security and Tooling Fields
*   **`safe-outputs`**: Defines constrained operations (e.g., `add-comment`, `create-pull-request`) that the agent can perform without needing broad write permissions.
*   **`tools`**: Declares which MCP toolsets or built-in capabilities (like `bash`, `edit`, or `web-fetch`) are available to the agent.

**Example Frontmatter:**
```yaml
---
name: "Codeowner Update Agent"
description: "Updates the CODEOWNERS file when a maintainer comments #codeowner"
on:
  issue_comment:
    types: [created]
permissions:
  contents: read
  pull-requests: read
tools:
  github:
    toolsets: [default]
safe-outputs:
  create-pull-request:
    base-branch: main
  add-comment:
    max: 1
---
```
**Sources:** [.github/workflows/codeowner-update.md:1-23](), [.github/workflows/learning-hub-updater.md:1-25](), [eng/yaml-parser.mjs:256-297]()

## Natural Language Instruction Body

The body of the markdown file contains the logic of the workflow. It uses standard Markdown headings and lists to define steps.

### Instruction Components
1.  **Role/Mission**: Usually the first H1 header, defining who the agent is (e.g., "You are a CODEOWNERS file updater").
2.  **Context**: Dynamic variables using GitHub Actions syntax `${{ github.event... }}` to provide the agent with runtime data.
3.  **Step-by-Step Tasks**: Detailed logic for the agent to follow.
4.  **Error Handling**: Instructions on what to do if validation fails (e.g., "exit with a noop").

**Sources:** [.github/workflows/codeowner-update.md:25-94](), [.github/workflows/pr-duplicate-check.md:22-123]()

## Compilation to .lock.yml

When `gh aw compile` is executed, it generates a `.lock.yml` file. This file is a valid GitHub Actions workflow but includes specialized `gh-aw` metadata.

### Lock File Components
*   **`gh-aw-metadata`**: A JSON header containing the schema version, hashes of the frontmatter and body (to detect manual tampering), and the compiler version.
*   **`gh-aw-manifest`**: A list of required secrets, GitHub Actions (pinned to SHAs), and container images required for the sandbox.
*   **Two-Job Execution**: Every compiled workflow includes an `activation` job (to verify triggers and check credits) and an `agent` job (where the actual AI logic runs).

### System Mapping: MD to YAML
```mermaid
graph LR
    subgraph "Markdown Source (.md)"
        FM_On["on: issue_comment"]
        FM_Perms["permissions: contents: read"]
        Body_MD["# Instructions..."]
    end

    subgraph "System Logic (Code Entities)"
        SetupAction["github/gh-aw-actions/setup"]
        AW_Node["ghcr.io/github/gh-aw-node"]
    end

    subgraph "Compiled Workflow (.lock.yml)"
        YAML_On["on: issue_comment"]
        YAML_Perms["permissions: contents: read"]
        YAML_Job["job: agent"]
        YAML_Step["step: Run Agentic Workflow"]
    end

    FM_On --> YAML_On
    FM_Perms --> YAML_Perms
    Body_MD --> YAML_Step
    SetupAction --> YAML_Job
    AW_Node --> YAML_Job
```
**Sources:** [.github/workflows/codeowner-update.lock.yml:1-98](), [.github/aw/actions-lock.json:23-27](), [docs/README.workflows.md:11-13]()

## Validation and Constraints

The repository enforces strict validation on workflows to maintain security and consistency:
1.  **Lock File Integrity**: The `frontmatter_hash` and `body_hash` in the `.lock.yml` must match the current state of the `.md` file. If they don't, CI fails with a "stale lock file" error.
2.  **Strict Mode**: Workflows are compiled with `strict: true`, meaning any deviation from the schema or unauthorized tool use will terminate the execution.
3.  **Pinned Dependencies**: All GitHub Actions and Docker images used in the compiled workflow are pinned to immutable SHAs for supply chain security.

**Sources:** [.github/workflows/codeowner-update.lock.yml:1-2](), [.github/workflows/pr-duplicate-check.lock.yml:1-2](), [.github/aw/actions-lock.json:1-34]()

---

# Page: Workflow Examples and Security

# Workflow Examples and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/aw/actions-lock.json](.github/aw/actions-lock.json)
- [.github/skills/agentic-workflows/SKILL.md](.github/skills/agentic-workflows/SKILL.md)
- [.github/workflows/check-line-endings.yml](.github/workflows/check-line-endings.yml)
- [.github/workflows/check-plugin-structure.yml](.github/workflows/check-plugin-structure.yml)
- [.github/workflows/cli-for-beginners-sync.lock.yml](.github/workflows/cli-for-beginners-sync.lock.yml)
- [.github/workflows/cli-for-beginners-sync.md](.github/workflows/cli-for-beginners-sync.md)
- [.github/workflows/codeowner-update.lock.yml](.github/workflows/codeowner-update.lock.yml)
- [.github/workflows/codeowner-update.md](.github/workflows/codeowner-update.md)
- [.github/workflows/codespell.yml](.github/workflows/codespell.yml)
- [.github/workflows/contributors.yml](.github/workflows/contributors.yml)
- [.github/workflows/copilot-setup-steps.yml](.github/workflows/copilot-setup-steps.yml)
- [.github/workflows/deploy-website.yml](.github/workflows/deploy-website.yml)
- [.github/workflows/duplicate-resource-detector.lock.yml](.github/workflows/duplicate-resource-detector.lock.yml)
- [.github/workflows/duplicate-resource-detector.md](.github/workflows/duplicate-resource-detector.md)
- [.github/workflows/learning-hub-updater.lock.yml](.github/workflows/learning-hub-updater.lock.yml)
- [.github/workflows/learning-hub-updater.md](.github/workflows/learning-hub-updater.md)
- [.github/workflows/pr-duplicate-check.lock.yml](.github/workflows/pr-duplicate-check.lock.yml)
- [.github/workflows/pr-duplicate-check.md](.github/workflows/pr-duplicate-check.md)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/resource-staleness-report.lock.yml](.github/workflows/resource-staleness-report.lock.yml)
- [.github/workflows/resource-staleness-report.md](.github/workflows/resource-staleness-report.md)
- [.github/workflows/validate-agentic-workflows-pr.yml](.github/workflows/validate-agentic-workflows-pr.yml)
- [.github/workflows/validate-readme.yml](.github/workflows/validate-readme.yml)
- [docs/README.workflows.md](docs/README.workflows.md)
- [eng/README.md](eng/README.md)
- [eng/add-missing-contributors.mjs](eng/add-missing-contributors.mjs)
- [eng/contributor-report.mjs](eng/contributor-report.mjs)
- [eng/generate-marketplace.mjs](eng/generate-marketplace.mjs)
- [eng/utils/graceful-shutdown.mjs](eng/utils/graceful-shutdown.mjs)
- [eng/validate-plugins.mjs](eng/validate-plugins.mjs)
- [workflows/ospo-contributors-report.md](workflows/ospo-contributors-report.md)
- [workflows/ospo-org-health.md](workflows/ospo-org-health.md)
- [workflows/ospo-release-compliance-checker.md](workflows/ospo-release-compliance-checker.md)
- [workflows/ospo-stale-repos.md](workflows/ospo-stale-repos.md)
- [workflows/relevance-check.md](workflows/relevance-check.md)
- [workflows/relevance-summary.md](workflows/relevance-summary.md)
- [workflows/weekly-comment-sync.md](workflows/weekly-comment-sync.md)

</details>



This page documents practical workflow examples from the repository and explains the multi-layered security architecture that makes AI-powered GitHub Actions safe to run. For information about workflow file structure and compilation, see [Workflow Definition Format](#6.2). For details on the two-stage execution model and infrastructure components, see [Workflow Architecture and Execution](#6.1).

---

## Workflow Examples

The repository includes several production workflows demonstrating different automation patterns: CODEOWNERS maintenance, duplicate detection, PR validation, staleness tracking, and documentation updates.

### Codeowner Update Workflow

The `codeowner-update` workflow maintains repository ownership by updating the `CODEOWNERS` file when maintainers comment `#codeowner` on pull requests.

**Source files:**
- Markdown definition: [.github/workflows/codeowner-update.md:1-95]()
- Compiled workflow: [.github/workflows/codeowner-update.lock.yml:1-1096]()

**Trigger:** `issue_comment` event with `#codeowner` in comment body on pull requests ([.github/workflows/codeowner-update.md:3-6]())

**Tools configured:**
- GitHub MCP server with `default` toolset ([.github/workflows/codeowner-update.md:11-14]())

**Safe outputs:**
- `create-pull-request`: base branch `main`, title prefix `[codeowner] ` ([.github/workflows/codeowner-update.md:16-19]())
- `add-comment`: max 1 ([.github/workflows/codeowner-update.md:20-21]())
- `noop`: for cases with no changes needed ([.github/workflows/codeowner-update.md:22]())

**Workflow logic:** Validates the trigger comment, retrieves PR details and changed files, filters for files in `agents/`, `skills/`, `instructions/`, `workflows/`, `hooks/`, `plugins/` directories, reads the current `CODEOWNERS` file, builds updated entries (using directory patterns for folder-based resources), creates a PR with the changes, and posts a confirmation comment ([.github/workflows/codeowner-update.md:36-92]()).

Sources: [.github/workflows/codeowner-update.md](), [.github/workflows/codeowner-update.lock.yml:53-71]()

---

### Duplicate Resource Detector Workflow

The `duplicate-resource-detector` workflow performs weekly scans of agents, instructions, and skills to identify potential duplicates based on name, description, and content similarity.

**Source files:**
- Markdown definition: [.github/workflows/duplicate-resource-detector.md:1-127]()
- Compiled workflow: [.github/workflows/duplicate-resource-detector.lock.yml:1-1090]()

**Trigger:** Weekly schedule via cron expression `50 21 * * 4` ([.github/workflows/duplicate-resource-detector.lock.yml:54-55]())

**Safe outputs:**
- `create-issue`: max 1, auto-closes older issues, adds `duplicate-review` label ([.github/workflows/duplicate-resource-detector.md:11-16]())
- `noop`: for cases with no duplicates found ([.github/workflows/duplicate-resource-detector.md:17]())

**Workflow logic:** Gathers metadata (file name, frontmatter description, name field, first 20 lines of content) for all resources in `agents/`, `instructions/`, and `skills/` directories, compares resources to identify potential duplicates, checks for previously accepted duplicates by searching closed issues with the `duplicate-review` label, and produces a report as a GitHub issue ([.github/workflows/duplicate-resource-detector.md:32-111]()).

Sources: [.github/workflows/duplicate-resource-detector.md](), [.github/workflows/duplicate-resource-detector.lock.yml:52-70]()

---

### PR Duplicate Check Workflow

The `pr-duplicate-check` workflow validates pull requests by checking whether new resources being added duplicate existing resources.

**Source files:**
- Markdown definition: [.github/workflows/pr-duplicate-check.md:1-120]()
- Compiled workflow: [.github/workflows/pr-duplicate-check.lock.yml:1-1091]()

**Trigger:** Pull request events (`opened`, `synchronize`, `reopened`) ([.github/workflows/pr-duplicate-check.md:4-5]())

**Safe outputs:**
- `add-comment`: max 1, hides older comments ([.github/workflows/pr-duplicate-check.md:13-15]())
- `noop`: for PRs with no relevant changes ([.github/workflows/pr-duplicate-check.md:16]())

**Workflow logic:** Retrieves the list of changed files from the PR, filters for files in `agents/`, `instructions/`, `skills/`, and `workflows/` directories, extracts metadata for both PR files and existing repository resources, compares for potential duplicates, and posts an advisory comment if duplicates are found ([.github/workflows/pr-duplicate-check.md:27-110]()).

Sources: [.github/workflows/pr-duplicate-check.md](), [.github/workflows/pr-duplicate-check.lock.yml:52-66]()

---

### Learning Hub Updater Workflow

The `learning-hub-updater` workflow checks daily for new GitHub Copilot features and updates the Learning Hub documentation.

**Source files:**
- Markdown definition: [.github/workflows/learning-hub-updater.md:1-85]()
- Compiled workflow: [.github/workflows/learning-hub-updater.lock.yml:1-1092]()

**Trigger:** Daily schedule via cron expression `38 20 * * *` and manual `workflow_dispatch` ([.github/workflows/learning-hub-updater.lock.yml:53-56]())

**Allowed domains:**
- `github.blog`
- `code.visualstudio.com`
- `nishanil.github.io` ([.github/workflows/learning-hub-updater.md:13-16]())

**Workflow logic:** Fetches recent updates from official changelogs, blog posts, and VS Code release notes, compares findings against current Learning Hub pages to identify missing features, and creates a pull request with a summary of changes ([.github/workflows/learning-hub-updater.md:28-85]()).

Sources: [.github/workflows/learning-hub-updater.md](), [.github/workflows/learning-hub-updater.lock.yml:52-58]()

---

## Security Architecture

GitHub Agentic Workflows implement a defense-in-depth security model with five distinct layers: execution sandboxing, network isolation, output validation, read/write separation, and audit logging.

### Multi-Layer Security Model

```mermaid
graph TB
    subgraph "Layer 1: Execution Environment"
        AWF["gh-aw-firewall/agent<br/>v0.27.11"]
        SquidProxy["gh-aw-firewall/squid<br/>Domain Whitelist"]
    end
    
    subgraph "Layer 2: Tool Access Control"
        MCPGateway["gh-aw-mcpg:v0.3.30<br/>HTTP + STDIO bridge"]
        GitHubMCP["github-mcp-server:v1.4.0<br/>READ_ONLY=1"]
        SafeOutputsMCP["Safe Outputs MCP Server<br/>Port 3001"]
    end
    
    subgraph "Layer 3: Output Validation"
        ValidationRules["Validation Logic<br/>JSON schema enforcement<br/>maxLength constraints"]
        ConfigRules["Config Rules<br/>Usage quotas (max: 1)<br/>Auto-added labels"]
    end
    
    subgraph "Layer 4: Audit & Logging"
        OutputsJSONL["outputs.jsonl<br/>All tool invocations"]
        MCPLogs["MCP logs<br/>Debug traces"]
    end
    
    subgraph "Layer 5: GitHub Integration"
        GitHubActions["GitHub Actions Runner<br/>Execute validated writes"]
    end
    
    AWF --> SquidProxy
    AWF --> MCPGateway
    MCPGateway --> GitHubMCP
    MCPGateway --> SafeOutputsMCP
    SafeOutputsMCP --> ValidationRules
    SafeOutputsMCP --> ConfigRules
    SafeOutputsMCP --> OutputsJSONL
    OutputsJSONL --> GitHubActions
```

Sources: [.github/workflows/codeowner-update.lock.yml:2](), [.github/workflows/codeowner-update.lock.yml:45-51]()

---

### AWF Sandbox Execution

The Agent Workflow Firewall (AWF) provides network isolation and domain whitelisting for all workflow executions.

**Docker images required:**
- `ghcr.io/github/gh-aw-firewall/agent:0.27.11` ([.github/workflows/codeowner-update.lock.yml:46]())
- `ghcr.io/github/gh-aw-firewall/api-proxy:0.27.11` ([.github/workflows/codeowner-update.lock.yml:47]())
- `ghcr.io/github/gh-aw-firewall/squid:0.27.11` ([.github/workflows/codeowner-update.lock.yml:48]())
- `ghcr.io/github/gh-aw-mcpg:v0.3.30` ([.github/workflows/codeowner-update.lock.yml:49]())
- `ghcr.io/github/github-mcp-server:v1.4.0` ([.github/workflows/codeowner-update.lock.yml:51]())

**Firewall Enforcement:** The workflow uses the `github/gh-aw-actions/setup` action to initialize the environment ([.github/workflows/codeowner-update.lock.yml:98-101]()). This includes setting up the squid proxy for domain filtering and the MCP gateway for tool access.

Sources: [.github/workflows/codeowner-update.lock.yml:45-51](), [.github/workflows/codeowner-update.lock.yml:98-101]()

---

### Safe Outputs Validation System

The Safe Outputs system validates all AI-generated GitHub API calls before execution, enforcing JSON schemas, usage quotas, and content constraints.

```mermaid
graph LR
    subgraph "Safe Outputs Logic"
        ToolsDef["Tools Definition<br/>- create-pull-request<br/>- add-comment<br/>- noop"]
        QuotaEnforcer["Quota Enforcer<br/>- max usage limits"]
        SchemaValidator["Schema Validator<br/>- field types<br/>- maxLength"]
    end
    
    subgraph "Execution"
        AIRequest["AI Tool Call"]
        Validator["Validator"]
        OutputsLog["outputs.jsonl"]
    end
    
    AIRequest --> Validator
    Validator --> ToolsDef
    Validator --> QuotaEnforcer
    Validator --> SchemaValidator
    Validator -->|"Validated"| OutputsLog
```

**Tool constraints enforced:**
- Maximum usage counts prevent runaway tool calls (e.g., `add-comment.max: 1`) ([.github/workflows/codeowner-update.md:21]()).
- Field validation ensures complete and safe data (e.g., `title-prefix` for PRs) ([.github/workflows/codeowner-update.md:18]()).
- Base branch enforcement ensures PRs target correct branches ([.github/workflows/codeowner-update.md:17]()).

Sources: [.github/workflows/codeowner-update.md:15-22](), [.github/workflows/codeowner-update.lock.yml:79-94]()

---

### Audit Trail via outputs.jsonl

Every safe output tool invocation is logged to an `outputs.jsonl` file. This file serves as the definitive record of what the AI agent intended to do.

**Log Processing:**
1. The AI agent (running in the sandbox) calls a "safe tool" via the MCP Gateway.
2. The Safe Outputs MCP server validates the call and appends it to `outputs.jsonl`.
3. After the agent job finishes, a subsequent step parses `outputs.jsonl`.
4. The GitHub Actions runner executes the validated write operations using its own `GITHUB_TOKEN` permissions.

This separation ensures that even if the AI sandbox is compromised, it cannot directly perform write operations against the GitHub API.

Sources: [.github/workflows/codeowner-update.lock.yml:101-103](), [.github/workflows/codeowner-update.lock.yml:79-94]()

---

## Best Practices from Examples

### Use noop for Transparency

All workflows include a `noop` tool to provide visibility when no action is needed. This prevents the workflow from failing or appearing stuck when the AI correctly determines that its mission is already complete.

- **Codeowner-update:** Uses `noop` when CODEOWNERS is already up to date ([.github/workflows/codeowner-update.md:94]()).
- **Duplicate Detector:** Uses `noop` when no new duplicates are found ([.github/workflows/duplicate-resource-detector.md:116]()).

### Filter Input Early

Workflows validate triggers and filter relevant data before expensive operations. The `codeowner-update` workflow, for instance, first confirms the comment contains `#codeowner` and only then retrieves PR details and filters for relevant directories ([.github/workflows/codeowner-update.md:37-59]()).

### Limit Output Quantity

All workflows use explicit `max` constraints on critical tools. This is a crucial guardrail against "infinite loops" where an AI might try to post hundreds of comments or open dozens of PRs.

Sources: [.github/workflows/codeowner-update.md:21](), [.github/workflows/duplicate-resource-detector.md:12-14](), [.github/workflows/pr-duplicate-check.md:13-14]()

---

# Page: Hooks and Event-Driven Automation

# Hooks and Event-Driven Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.hooks.md](docs/README.hooks.md)
- [docs/README.instructions.md](docs/README.instructions.md)
- [hooks/attester-import-check/README.md](hooks/attester-import-check/README.md)
- [hooks/attester-import-check/check-imports.py](hooks/attester-import-check/check-imports.py)
- [hooks/attester-import-check/hooks.json](hooks/attester-import-check/hooks.json)
- [hooks/tool-guardian/README.md](hooks/tool-guardian/README.md)
- [hooks/tool-guardian/guard-tool.sh](hooks/tool-guardian/guard-tool.sh)
- [hooks/tool-guardian/hooks.json](hooks/tool-guardian/hooks.json)
- [instructions/attester-verify-packages.instructions.md](instructions/attester-verify-packages.instructions.md)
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

</details>



Hooks provide deterministic automation triggered by GitHub Copilot agent session lifecycle events. Unlike agents (which use AI reasoning) or skills (which provide AI-consumable instructions), hooks execute predefined scripts at specific points in the agent workflow to enforce validation gates, run checks, and implement governance policies.

This page covers hook architecture, lifecycle events, configuration format, and implementation patterns. For AI-powered automation workflows, see [Agentic Workflows](#6). For bundling hooks with agents and skills, see [Plugin System](#8).

---

## Hook Architecture and Execution Model

Hooks operate as validation gates and automation triggers within the Copilot agent session lifecycle. Each hook directory contains a `hooks.json` configuration file that declares scripts to execute at specific lifecycle events.

### Core Concepts

| Concept | Description |
|---------|-------------|
| **Lifecycle Events** | Predefined events that fire during agent sessions (e.g., `sessionStart`, `preToolUse`, `agentStop`) [website/src/content/docs/learning-hub/automating-with-hooks.md:85-101]() |
| **Hook Scripts** | Bash or PowerShell scripts that execute when events fire [website/src/content/docs/learning-hub/automating-with-hooks.md:28-33]() |
| **Exit Code Protocol** | `0` = approve/continue, non-zero = deny/block [website/src/content/docs/learning-hub/automating-with-hooks.md:141-141]() |
| **Deterministic** | Hooks run predefined logic, not AI reasoning [website/src/content/docs/learning-hub/automating-with-hooks.md:25-25]() |
| **Validation Gates** | Hooks can block agent actions based on script results [website/src/content/docs/learning-hub/automating-with-hooks.md:30-30]() |

### Hook Directory Structure

In the `awesome-copilot` repository, hooks are organized into folders for documentation purposes, though in practice, they can be simplified to JSON files in `.github/hooks/` [website/src/content/docs/learning-hub/automating-with-hooks.md:52-61]().

```
hooks/
  my-validation-hook/
    hooks.json          # Configuration manifest
    scripts/            # Optional bundled scripts
      validate.sh
    README.md           # Documentation with frontmatter
```

**Diagram: Hook Execution Flow**

```mermaid
graph TB
    ["Agent Session Start"] --> ["Lifecycle Event Fires"]
    ["Lifecycle Event Fires"] --> ["Read hooks.json"]
    ["Read hooks.json"] --> ["Select Script<br/>(bash or powershell)"]
    ["Select Script<br/>(bash or powershell)"] --> ["Execute Script<br/>(cwd, env, timeout)"]
    ["Execute Script<br/>(cwd, env, timeout)"] --> ExitCode{"Exit Code?"}
    ExitCode -->|0| ["Approve/Continue"]
    ExitCode -->|1-255| ["Deny/Block"]
    ["Approve/Continue"] --> ["Next Event/Action"]
    ["Deny/Block"] --> ["Halt Session"]
```
Sources: [website/src/content/docs/learning-hub/automating-with-hooks.md:28-33](), [docs/README.hooks.md:10-13]()

---

## Lifecycle Events

Hooks respond to several lifecycle events that fire at specific points during GitHub Copilot agent sessions. Each event provides context and allows hooks to approve, deny, or observe the action. For details, see [Hook Architecture and Events](#7.1).

### Event Catalog

| Event | Fires When | Common Use Cases |
|-------|-----------|------------------|
| `sessionStart` | Agent session begins or resumes | Initialize environments, log starts, inject `additionalContext` [website/src/content/docs/learning-hub/automating-with-hooks.md:90-90]() |
| `userPromptSubmitted` | User submits a prompt | Audit requests, inject `additionalContext` (v1.0.65+), or bypass LLM with a direct `response` [website/src/content/docs/learning-hub/automating-with-hooks.md:92-92]() |
| `preToolUse` | Before the agent uses any tool | **Approve or deny** tool executions, enforce security policies [website/src/content/docs/learning-hub/automating-with-hooks.md:93-93]() |
| `postToolUse` | After a tool successfully completes | Log results, track usage, format code after edits [website/src/content/docs/learning-hub/automating-with-hooks.md:94-94]() |
| `postToolUseFailure` | When a tool call fails with an error | Log errors for debugging, send alerts [website/src/content/docs/learning-hub/automating-with-hooks.md:95-95]() |
| `PermissionRequest` | When CLI shows a permission prompt | Programmatically approve/deny in CI/headless environments [website/src/content/docs/learning-hub/automating-with-hooks.md:96-96]() |
| `agentStop` | Main agent finishes responding | Run final linters/formatters, validate complete changes [website/src/content/docs/learning-hub/automating-with-hooks.md:97-97]() |
| `errorOccurred` | An error occurs during execution | Log errors, send notifications [website/src/content/docs/learning-hub/automating-with-hooks.md:101-101]() |

### Event Flow Sequence

**Diagram: Session Lifecycle Event Sequence**

```mermaid
sequenceDiagram
    participant User
    participant Agent
    participant Hooks as "Hook System"
    participant Tool as "Tool (e.g. edit)"
    
    User->>Agent: Start session
    Agent->>Hooks: sessionStart
    Hooks-->>Agent: ✅ additionalContext
    
    User->>Agent: Submit prompt
    Agent->>Hooks: userPromptSubmitted
    Hooks-->>Agent: ✅ Approve
    
    Agent->>Agent: Reason about response
    Agent->>Hooks: preToolUse(tool=edit)
    Hooks-->>Agent: ✅ Approve
    
    Agent->>Tool: Invoke tool
    Tool-->>Agent: Tool results
    
    Agent->>Hooks: postToolUse(results)
    Hooks-->>Agent: ✅ Continue
    
    Agent->>Hooks: agentStop
    Hooks-->>Agent: ✅ Approve
    
    Agent->>Hooks: sessionEnd
    Hooks-->>Agent: ✅ Complete
    
    Agent-->>User: Final response
```
Sources: [website/src/content/docs/learning-hub/automating-with-hooks.md:85-101](), [docs/README.hooks.md:21-24]()

---

## Hook Configuration Format

Hooks are configured via a `hooks.json` file. The configuration supports platform-specific scripts, execution context settings, and timeout controls. For detailed options, see [Hook Configuration and Scripts](#7.2).

### `hooks.json` Example

```json
{
  "version": 1,
  "hooks": {
    "postToolUse": [
      {
        "type": "command",
        "bash": "npx prettier --write .",
        "cwd": ".",
        "timeoutSec": 30
      }
    ]
  }
}
```
Sources: [website/src/content/docs/learning-hub/automating-with-hooks.md:68-82](), [hooks/attester-import-check/hooks.json:1-16]()

### Configuration Fields

| Field | Description |
|-------|-------------|
| `type` | The type of execution (usually `command`) [website/src/content/docs/learning-hub/automating-with-hooks.md:74-74]() |
| `bash` | Command or path to bash script (Unix-like systems) [website/src/content/docs/learning-hub/automating-with-hooks.md:75-75]() |
| `powershell` | Command or path to PowerShell script (Windows) [docs/README.hooks.md:36-36]() |
| `cwd` | Working directory for script execution [website/src/content/docs/learning-hub/automating-with-hooks.md:76-76]() |
| `timeoutSec` | Maximum execution time in seconds [website/src/content/docs/learning-hub/automating-with-hooks.md:77-77]() |
| `env` | Environment variables to inject [hooks/attester-import-check/hooks.json:9-11]() |

---

## Context Injection and Approval Logic

Hooks can do more than just block; they can actively shape the session by injecting context or providing direct responses. For more details, see [Hook Configuration and Scripts](#7.2).

### Additional Context Injection
The `sessionStart` and `userPromptSubmitted` (v1.0.65+) hooks support an `additionalContext` field in their JSON output. When a hook writes `{"additionalContext": "..."}` to stdout, that text is prepended to the model prompt [website/src/content/docs/learning-hub/automating-with-hooks.md:105-126]().

### Exit Code Protocol
Hooks communicate approval or denial through exit codes.
- **`0`**: ✅ Approve/Continue.
- **Non-zero**: ❌ Deny/Block. The agent will stop execution [website/src/content/docs/learning-hub/automating-with-hooks.md:30-30]().

---

## Hook Implementation Patterns

Hooks enforce governance and safety policies across common use cases. For more examples, see [Examples and Patterns](#7.3).

### Practical Examples in Repository

| Hook | Purpose | Events |
|------|---------|--------|
| **Attester Import Check** | Verifies package names against an oracle to block hallucinated dependencies | `preToolUse` [docs/README.hooks.md:34-34]() |
| **Tool Guardian** | Blocks dangerous operations (destructive file ops, force pushes, DB drops) | `preToolUse` [docs/README.hooks.md:41-41]() |
| **Secrets Scanner** | Scans modified files for leaked credentials at the end of a session | `sessionEnd` [docs/README.hooks.md:38-38]() |
| **Session Logger** | Logs all session activity for audit and analysis | `sessionStart`, `sessionEnd`, `userPromptSubmitted` [docs/README.hooks.md:40-40]() |
| **Session Auto-Commit** | Automatically commits and pushes changes when a session ends | `sessionEnd` [docs/README.hooks.md:39-39]() |

### Pattern: Tool Governance via `preToolUse`
The `preToolUse` hook is the most powerful tool for security. It allows for fine-grained control, such as checking a proposed `bash` command against a denylist or validating the `edit` tool's target file path [website/src/content/docs/learning-hub/automating-with-hooks.md:103-104]().

**Diagram: Governance Logic**

```mermaid
graph LR
    ["Agent proposes Tool Call"] --> ["preToolUse Hook"]
    ["preToolUse Hook"] --> Check{"Is Command Safe?"}
    Check -->|Yes| ["Exit 0"]
    Check -->|No| ["Exit 1"]
    ["Exit 0"] --> ["Execute Tool"]
    ["Exit 1"] --> ["Block & Notify User"]
```
Sources: [hooks/tool-guardian/guard-tool.sh:1-100](), [website/src/content/docs/learning-hub/automating-with-hooks.md:93-93]()

---

## Integration and Best Practices

Hooks are often bundled with other resources to create complete solutions.

### Plugin Bundling
Hooks can be bundled into plugins alongside agents and skills. The `plugin.json` manifest declares the hook locations, allowing them to be shared across teams via the plugin marketplace [website/src/content/docs/learning-hub/installing-and-using-plugins.md:29-38]().

### Best Practices
1.  **Keep hooks fast**: Hooks execute synchronously; the agent waits for them to complete [website/src/content/docs/learning-hub/automating-with-hooks.md:29-29]().
2.  **Deterministic Logic**: Use hooks for things you don't want to depend on the AI remembering to do [website/src/content/docs/learning-hub/automating-with-hooks.md:46-46]().
3.  **Permissions**: Ensure bundled scripts are executable (`chmod +x`) [docs/README.hooks.md:17-17]().
4.  **Security**: Workspace-level hooks are loaded only after folder trust is confirmed [website/src/content/docs/learning-hub/understanding-mcp-servers.md:73-73]().

Sources: [website/src/content/docs/learning-hub/automating-with-hooks.md:25-34](), [docs/README.hooks.md:15-18]()

---

# Page: Hook Architecture and Events

# Hook Architecture and Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.hooks.md](docs/README.hooks.md)
- [docs/README.instructions.md](docs/README.instructions.md)
- [hooks/attester-import-check/README.md](hooks/attester-import-check/README.md)
- [hooks/attester-import-check/check-imports.py](hooks/attester-import-check/check-imports.py)
- [hooks/attester-import-check/hooks.json](hooks/attester-import-check/hooks.json)
- [hooks/tool-guardian/README.md](hooks/tool-guardian/README.md)
- [hooks/tool-guardian/guard-tool.sh](hooks/tool-guardian/guard-tool.sh)
- [hooks/tool-guardian/hooks.json](hooks/tool-guardian/hooks.json)
- [instructions/attester-verify-packages.instructions.md](instructions/attester-verify-packages.instructions.md)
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

</details>



This document describes the hook architecture for GitHub Copilot agent sessions, detailing the lifecycle events, configuration schema, and execution model. Hooks provide deterministic automation that executes at specific points during agent interactions, enabling security gates, quality enforcement, and workflow automation.

For information about configuring hooks for the Copilot coding agent specifically, see [Using the Copilot Coding Agent](). For broader automation patterns, see [Agentic Workflows]().

---

## Hook System Overview

Hooks are shell commands or scripts that execute synchronously in response to lifecycle events during a Copilot agent session. They run on the user's machine as child processes, receive JSON-formatted context via standard input, and control agent behavior through their exit codes.

**Key Characteristics:**

- **Deterministic execution**: Hooks run outside the AI model with predictable, repeatable behavior [website/src/content/docs/learning-hub/automating-with-hooks.md:25-25]().
- **Synchronous blocking**: The agent waits for hook completion before proceeding [website/src/content/docs/learning-hub/automating-with-hooks.md:29-29]().
- **Exit code semantics**: Non-zero exit codes can block triggering actions or security-sensitive tool calls [website/src/content/docs/learning-hub/automating-with-hooks.md:30-30]().
- **Context-aware**: Hooks receive detailed JSON input describing the event context via `stdin` [website/src/content/docs/learning-hub/automating-with-hooks.md:32-32]().
- **Cross-platform**: Support for both `bash` (Unix) and `powershell` (Windows) commands [website/src/content/docs/learning-hub/automating-with-hooks.md:28-28]().

**Repository Organization:**

Hooks in the `awesome-copilot` repository are structured as folders to facilitate documentation and asset bundling:

```
hooks/
└── {hook-name}/
    ├── README.md          # Documentation with frontmatter metadata
    ├── hooks.json         # Event configuration and command definitions
    └── scripts/           # Optional bundled shell scripts
        └── *.sh
```
*Note: In production environments, hooks are typically stored directly as JSON files in `.github/hooks/`* [website/src/content/docs/learning-hub/automating-with-hooks.md:61-61]().

Sources: [website/src/content/docs/learning-hub/automating-with-hooks.md:19-34](), [website/src/content/docs/learning-hub/automating-with-hooks.md:50-61](), [docs/README.hooks.md:11-13]()

---

## Lifecycle Events

The hook system defines several lifecycle events that fire at specific points. Each event provides distinct context and serves different automation purposes.

### Event Flow and Architecture

```mermaid
graph TB
    subgraph "Natural Language Space"
      UserPrompt["User Prompt Text"]
      AgentPersona["Agent Persona/Instructions"]
    end

    subgraph "Code Entity Space (Hook Events)"
      sessionStart["sessionStart"]
      userPromptSubmitted["userPromptSubmitted"]
      preToolUse["preToolUse"]
      postToolUse["postToolUse"]
      agentStop["agentStop"]
      subagentStart["subagentStart"]
      subagentStop["subagentStop"]
      errorOccurred["errorOccurred"]
      sessionEnd["sessionEnd"]
    end

    UserPrompt --> userPromptSubmitted
    AgentPersona --> sessionStart
    userPromptSubmitted --> preToolUse
    preToolUse -->|"Exit 0"| ToolExec["Internal Tool Execution"]
    ToolExec --> postToolUse
    postToolUse --> agentStop
    agentStop -->|"Delegation"| subagentStart
    subagentStart --> subagentStop
    subagentStop --> agentStop
    ToolExec -->|"Failure"| errorOccurred
    agentStop --> sessionEnd
```

### Event Catalog

| Event | Fires When | Common Use Cases |
|-------|---------------|------------------|
| `sessionStart` | Agent session begins or resumes | Initialize environments, log session starts, or inject `additionalContext` [website/src/content/docs/learning-hub/automating-with-hooks.md:90-90](). |
| `userPromptSubmitted` | User submits a prompt | Log requests for auditing; handle requests directly without invoking the LLM (v1.0.44+); inject prompt-specific context [website/src/content/docs/learning-hub/automating-with-hooks.md:92-92](). |
| `preToolUse` | Before the agent uses any tool (e.g., `bash`, `edit`) | **Approve or deny** tool executions, block dangerous commands, enforce security policies [website/src/content/docs/learning-hub/automating-with-hooks.md:93-93](). |
| `postToolUse` | After a tool **successfully** completes execution | Log results, track usage, or format code after edits (e.g., `npx prettier`) [website/src/content/docs/learning-hub/automating-with-hooks.md:94-94](). |
| `agentStop` | Main agent finishes responding to a prompt | Run final linters/formatters, validate complete changes [website/src/content/docs/learning-hub/automating-with-hooks.md:97-97](). |
| `subagentStart` | A subagent is spawned by the main agent | Inject context into the subagent's prompt, log subagent launches [website/src/content/docs/learning-hub/automating-with-hooks.md:99-99](). |
| `subagentStop` | A subagent completes before returning results | Audit subagent outputs, log activity [website/src/content/docs/learning-hub/automating-with-hooks.md:100-100](). |
| `errorOccurred` | An error occurs during agent execution | Log errors for debugging, send failure alerts [website/src/content/docs/learning-hub/automating-with-hooks.md:101-101](). |
| `sessionEnd` | Agent session completes or is terminated | Clean up temp files, generate reports, auto-commit changes [website/src/content/docs/learning-hub/automating-with-hooks.md:91-91](). |

Sources: [website/src/content/docs/learning-hub/automating-with-hooks.md:85-101](), [docs/README.hooks.md:23-23]()

---

## Hook Configuration Format

Hooks are defined in a `hooks.json` file. This file maps events to specific command objects.

### Schema Structure

```json
{
  "version": 1,
  "hooks": {
    "postToolUse": [
      {
        "type": "command",
        "bash": "npx prettier --write .",
        "cwd": ".",
        "timeoutSec": 30,
        "env": {
          "FORMAT_MODE": "strict"
        }
      }
    ]
  }
}
```

### Configuration Fields

| Field | Type | Description |
|-------|------|-------------|
| `type` | string | The execution type (typically `"command"`) [website/src/content/docs/learning-hub/automating-with-hooks.md:74-74](). |
| `bash` | string | The shell command or script path for Unix systems [website/src/content/docs/learning-hub/automating-with-hooks.md:75-75](). |
| `powershell` | string | The command for Windows systems [website/src/content/docs/learning-hub/automating-with-hooks.md:72-72](). |
| `cwd` | string | Current working directory relative to repo root [website/src/content/docs/learning-hub/automating-with-hooks.md:76-76](). |
| `timeoutSec` | integer | Maximum execution time in seconds before termination [website/src/content/docs/learning-hub/automating-with-hooks.md:77-77](). |
| `env` | object | Key-value pairs of environment variables passed to the script [website/src/content/docs/learning-hub/automating-with-hooks.md:72-72](). |

Sources: [website/src/content/docs/learning-hub/automating-with-hooks.md:68-82](), [hooks/attester-import-check/hooks.json:1-16]()

---

## Dynamic Context Injection

A powerful feature of the hook architecture is the ability to inject context directly into the LLM prompt via standard output.

### additionalContext Mechanism

If a hook script (triggered by `sessionStart` or `userPromptSubmitted`) writes a JSON object to `stdout` containing an `additionalContext` key, that text is prepended to the model-facing prompt [website/src/content/docs/learning-hub/automating-with-hooks.md:107-108]().

```mermaid
graph LR
    subgraph "Hook Execution"
      Script["Hook Script (bash/ps1)"]
      Stdout["Stdout JSON"]
    end
    
    subgraph "Copilot Internal"
      PromptEngine["Prompt Engine"]
      LLM["Language Model"]
    end

    Script -->|"echo '{\"additionalContext\": \"...\"}'"| Stdout
    Stdout --> PromptEngine
    PromptEngine -->|"Injected Context + User Prompt"| LLM
```

- **`sessionStart`**: Injects context once at the beginning of the session (e.g., current branch, environment status) [website/src/content/docs/learning-hub/automating-with-hooks.md:107-107]().
- **`userPromptSubmitted`**: Injects context for every turn (v1.0.65+), useful for adding dynamic diffs or security policies [website/src/content/docs/learning-hub/automating-with-hooks.md:121-123]().

Sources: [website/src/content/docs/learning-hub/automating-with-hooks.md:105-141]()

---

## Implementation Examples

### 1. Tool Guardian (preToolUse)
The `preToolUse` hook is the primary security mechanism. It can block dangerous tool operations like destructive file operations or database drops before they execute [docs/README.hooks.md:41-41]().

**Configuration:**
[hooks/tool-guardian/hooks.json:1-12]()
```json
{
  "version": 1,
  "hooks": {
    "preToolUse": [
      {
        "type": "command",
        "bash": "hooks/tool-guardian/guard-tool.sh",
        "cwd": ".",
        "timeoutSec": 30
      }
    ]
  }
}
```

### 2. Dependency License Checker (sessionEnd)
Automates compliance by scanning newly added dependencies at the end of a session [docs/README.hooks.md:35-35]().

**Configuration:**
```json
{
  "version": 1,
  "hooks": {
    "sessionEnd": [
      {
        "type": "command",
        "bash": "hooks/dependency-license-checker/check-licenses.sh"
      }
    ]
  }
}
```

### 3. Attester Import Check (preToolUse)
Verifies package names against an existence oracle to block hallucinated dependencies before they are written to code [docs/README.hooks.md:34-34]().

**Configuration:**
[hooks/attester-import-check/hooks.json:1-16]()
```json
{
  "version": 1,
  "hooks": {
    "preToolUse": [
      {
        "type": "command",
        "bash": "hooks/attester-import-check/check-imports.py",
        "env": { "ATTESTER_MODE": "block" }
      }
    ]
  }
}
```

Sources: [docs/README.hooks.md:32-41](), [hooks/attester-import-check/hooks.json:1-16](), [website/src/content/docs/learning-hub/automating-with-hooks.md:103-104]()

---

# Page: Hook Configuration and Scripts

# Hook Configuration and Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.hooks.md](docs/README.hooks.md)
- [docs/README.instructions.md](docs/README.instructions.md)
- [hooks/attester-import-check/README.md](hooks/attester-import-check/README.md)
- [hooks/attester-import-check/check-imports.py](hooks/attester-import-check/check-imports.py)
- [hooks/attester-import-check/hooks.json](hooks/attester-import-check/hooks.json)
- [hooks/governance-audit/README.md](hooks/governance-audit/README.md)
- [hooks/governance-audit/audit-prompt.sh](hooks/governance-audit/audit-prompt.sh)
- [hooks/governance-audit/audit-session-end.sh](hooks/governance-audit/audit-session-end.sh)
- [hooks/governance-audit/audit-session-start.sh](hooks/governance-audit/audit-session-start.sh)
- [hooks/governance-audit/hooks.json](hooks/governance-audit/hooks.json)
- [hooks/tool-guardian/README.md](hooks/tool-guardian/README.md)
- [hooks/tool-guardian/guard-tool.sh](hooks/tool-guardian/guard-tool.sh)
- [hooks/tool-guardian/hooks.json](hooks/tool-guardian/hooks.json)
- [instructions/attester-verify-packages.instructions.md](instructions/attester-verify-packages.instructions.md)

</details>



This page documents the configuration file formats and script execution model for hooks in the awesome-copilot repository. Hooks use two primary configuration files: `hooks.json` for event-to-script mappings and `README.md` for metadata. For information about hook lifecycle events and when hooks are triggered, see [Hook Architecture and Events]().

---

## hooks.json Configuration Format

The `hooks.json` file defines which scripts execute in response to specific Copilot agent session events. Each hook folder must contain this file at its root.

### Basic Structure

```json
{
  "version": 1,
  "hooks": {
    "eventName": [
      {
        "type": "command",
        "bash": "hooks/my-hook/script.sh",
        "powershell": "hooks/my-hook/script.ps1",
        "cwd": ".",
        "timeoutSec": 30,
        "env": {
          "VAR_NAME": "value"
        }
      }
    ]
  }
}
```

### Configuration Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `version` | number | Yes | Schema version (currently `1`) |
| `type` | string | Yes | Must be `"command"` for script-based hooks |
| `bash` | string | Platform-dependent | Path to bash script (Linux/macOS) |
| `powershell` | string | Platform-dependent | Path to PowerShell script (Windows) |
| `cwd` | string | No | Working directory for script execution (typically `.` or `${workspaceRoot}`) |
| `timeoutSec` | number | No | Maximum execution time in seconds |
| `env` | object | No | Environment variables to pass to the script |

**Sources:** [hooks/attester-import-check/hooks.json:1-16](), [hooks/tool-guardian/hooks.json:1-16](), [docs/README.hooks.md:11-13]()

---

### hooks.json Structure Diagram

```mermaid
graph TB
    subgraph "hooks.json"
        Root["hooks.json<br/>root object"]
        Hooks["hooks<br/>event map"]
        
        Root --> Hooks
        
        Hooks --> SessionStart["sessionStart<br/>event array"]
        Hooks --> UserPrompt["userPromptSubmitted<br/>event array"]
        Hooks --> PreTool["preToolUse<br/>event array"]
        Hooks --> PostTool["postToolUse<br/>event array"]
        Hooks --> SessionEnd["sessionEnd<br/>event array"]
        
        SessionStart --> SSConfig["type: 'command'<br/>bash: 'path/to/start.sh'<br/>timeoutSec: 30"]
        UserPrompt --> UPConfig["type: 'command'<br/>bash: 'path/to/validate.sh'<br/>cwd: '.'"]
        PreTool --> PTConfig["type: 'command'<br/>bash: 'path/to/pre-tool.sh'<br/>env: {MODE: 'block'}"]
    end
    
    subgraph "File System"
        StartSh["start.sh<br/>executable script"]
        ValidateSh["validate.sh<br/>approval gate"]
        PreToolSh["pre-tool.sh<br/>security scanner"]
    end
    
    SSConfig -.-> StartSh
    UPConfig -.-> ValidateSh
    PTConfig -.-> PreToolSh
```

**Diagram:** hooks.json event configuration structure mapping events to platform-specific scripts.

**Sources:** [hooks/attester-import-check/hooks.json:1-16](), [hooks/tool-guardian/hooks.json:1-16](), [hooks/governance-audit/README.md:62-69]()

---

## Script Configuration and Execution Model

### Platform-Specific Script Selection

Hook scripts support both Unix-like systems (bash) and Windows (PowerShell). The runtime selects the appropriate script based on the operating system:

- **Linux/macOS**: Executes the `bash` script path.
- **Windows**: Executes the `powershell` script path.

Hooks like `fix-broken-links` provide both `link-fix.sh` and `link-fix.ps1` to ensure cross-platform compatibility.

**Sources:** [docs/README.hooks.md:13](), [docs/README.hooks.md:36]()

---

### Working Directory and Path Resolution

The `cwd` field controls where the script executes. Most hooks in the repository use `.` to execute relative to the workspace root.

```json
{
  "cwd": "."
}
```

**Path resolution rules:**
- Script paths (e.g., `"hooks/tool-guardian/guard-tool.sh"`) are typically defined relative to the repository root to ensure the agent can locate them regardless of the current active file.
- `${workspaceRoot}` variable can be used to reference the repository root explicitly.

**Sources:** [hooks/tool-guardian/hooks.json:8](), [hooks/attester-import-check/hooks.json:8]()

---

### Timeout Configuration

The `timeoutSec` field prevents runaway script execution, which is critical as hooks run synchronously and can block the agent's progress.

- **Tool Guardian**: Uses a strict `10` second timeout for rapid safety checks. [hooks/tool-guardian/hooks.json:12]()
- **Attester Import Check**: Uses a `30` second timeout to allow for network calls to the existence oracle. [hooks/attester-import-check/hooks.json:12]()

If a script exceeds its timeout, it is terminated, and the behavior (fail-open or fail-closed) depends on the agent's implementation of that specific event.

**Sources:** [hooks/tool-guardian/hooks.json:12](), [hooks/attester-import-check/hooks.json:12]()

---

### Environment Variables

The `env` object passes custom environment variables to the script, enabling configuration without modifying the script code.

| Hook | Variable | Purpose |
|------|----------|---------|
| `tool-guardian` | `GUARD_MODE` | Set to `block` to prevent dangerous ops or `warn` for logging. |
| `attester-import-check` | `ATTESTER_MODE` | Controls whether hallucinated imports block the tool. |
| `governance-audit` | `GOVERNANCE_LEVEL` | Sets audit strictness (e.g., `strict`, `open`). |

**Sources:** [hooks/tool-guardian/hooks.json:9-11](), [hooks/attester-import-check/hooks.json:9-11](), [hooks/governance-audit/README.md:71-76]()

---

## Exit Code Handling and Approval Logic

Hook scripts communicate approval or denial through exit codes. This mechanism enables hooks to act as deterministic validation gates.

### Exit Code Semantics

| Exit Code | Meaning | Effect |
|-----------|---------|--------|
| `0` | Approval / Success | Hook allows the action to proceed. |
| Non-zero | Denial / Failure | Hook blocks the action (in `block` mode). |

### Approval Flow Diagram

```mermaid
graph LR
    Event["Hook Event Triggered<br/>(e.g. preToolUse)"]
    Execute["Execute Script<br/>(e.g. guard-tool.sh)"]
    Stdin["Pass JSON to Stdin<br/>{toolName, toolInput}"]
    CheckExit["Check Exit Code"]
    Approve["Exit 0<br/>✓ Approve"]
    Deny["Exit 1<br/>✗ Deny"]
    Proceed["Agent Executes Tool"]
    Block["Agent Blocks Tool<br/>Displays Error"]
    
    Event --> Stdin
    Stdin --> Execute
    Execute --> CheckExit
    CheckExit --> Approve
    CheckExit --> Deny
    Approve --> Proceed
    Deny --> Block
```

**Diagram:** Logic flow where a script's exit code determines if a Copilot agent action is permitted.

**Sources:** [hooks/tool-guardian/guard-tool.sh:155-160](), [hooks/governance-audit/audit-prompt.sh:123-127](), [hooks/attester-import-check/check-imports.py:7-9]()

---

### Implementation Patterns

**Blocking on Threat (`tool-guardian`):**
The `guard-tool.sh` script scans for destructive patterns (e.g., `rm -rf /`). If found and `GUARD_MODE=block`, it exits with `1`.
```bash
if [[ "$MODE" == "block" ]]; then
  echo "🚫 Operation blocked: resolve the threats above..."
  exit 1
fi
```
**Sources:** [hooks/tool-guardian/guard-tool.sh:155-160]()

**Failing Open on Errors (`attester-import-check`):**
Security hooks often "fail open" to avoid blocking developer productivity due to network issues or quota exhaustion.
```python
# check-imports.py
try:
    # ... check oracle ...
except Exception:
    return None, [] # Returns None to indicate skip
# ... later in main ...
if result == "quota" or result is None:
    return 0 # Fail open: exit 0 even if check failed
```
**Sources:** [hooks/attester-import-check/check-imports.py:8-9](), [hooks/attester-import-check/check-imports.py:143-148]()

---

## README.md Frontmatter Requirements

Each hook folder must include a `README.md` with YAML frontmatter. This metadata is used by the build system to generate the [docs/README.hooks.md]() file and the discovery website.

### Required Frontmatter Fields

```markdown
---
name: 'Hook Name'
description: 'Detailed description of the hook purpose'
tags: ['security', 'preToolUse']
---
```

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Human-readable name of the hook. |
| `description` | string | Explanation of behavior and value proposition. |
| `tags` | array | Keywords for filtering (e.g., `security`, `logging`, `audit`). |

**Sources:** [hooks/attester-import-check/README.md:1-5](), [hooks/tool-guardian/README.md:1-5](), [hooks/governance-audit/README.md:1-5]()

---

## Asset Bundling and Script Organization

Hooks are self-contained folders. All scripts and helper files within the folder are bundled when the hook is shared or installed.

### Typical Folder Structure
- `hooks.json`: The entry point configuration. [hooks/attester-import-check/hooks.json:1]()
- `README.md`: Metadata and documentation. [hooks/attester-import-check/README.md:1]()
- `*.sh` / `*.py` / `*.ps1`: Executable logic. [docs/README.hooks.md:11-12]()
- `.attester-allowlist`: (Optional) Hook-specific configuration files. [hooks/attester-import-check/README.md:21]()

### Making Scripts Executable
For hooks to function on Unix-based systems, scripts must have the executable bit set.
```bash
chmod +x hooks/my-hook/my-script.sh
```
**Sources:** [docs/README.hooks.md:17](), [hooks/attester-import-check/README.md:38](), [hooks/tool-guardian/README.md:42]()

---

## Data Flow: From Prompt to Audit Log

Hooks like `governance-audit` and `session-logger` demonstrate how data flows from the agent session into local storage for auditing.

```mermaid
graph TD
    User["User Prompt"] --> Agent["Copilot Agent"]
    Agent -- "JSON payload to stdin" --> Hook["governance-audit/audit-prompt.sh"]
    
    subgraph "Hook Execution"
        Hook --> Extract["Extract .userMessage via jq"]
        Extract --> Scan["Regex Scan (e.g., 'sudo', 'rm -rf')"]
        Scan --> Log["Append JSON to logs/copilot/governance/audit.log"]
    end
    
    Log --> Decision{"Threat Detected?"}
    Decision -- "Yes & Level=Strict" --> Exit1["Exit 1 (Block)"]
    Decision -- "No" --> Exit0["Exit 0 (Allow)"]
```

**Diagram:** Data flow for a governance hook, showing extraction, scanning, and logging to a JSON Lines file.

**Sources:** [hooks/governance-audit/audit-prompt.sh:25-32](), [hooks/governance-audit/audit-prompt.sh:108-115](), [hooks/governance-audit/README.md:79-87]()

---

# Page: Examples and Patterns

# Examples and Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.hooks.md](docs/README.hooks.md)
- [docs/README.instructions.md](docs/README.instructions.md)
- [hooks/attester-import-check/README.md](hooks/attester-import-check/README.md)
- [hooks/attester-import-check/check-imports.py](hooks/attester-import-check/check-imports.py)
- [hooks/attester-import-check/hooks.json](hooks/attester-import-check/hooks.json)
- [hooks/governance-audit/README.md](hooks/governance-audit/README.md)
- [hooks/governance-audit/audit-prompt.sh](hooks/governance-audit/audit-prompt.sh)
- [hooks/governance-audit/audit-session-end.sh](hooks/governance-audit/audit-session-end.sh)
- [hooks/governance-audit/audit-session-start.sh](hooks/governance-audit/audit-session-start.sh)
- [hooks/governance-audit/hooks.json](hooks/governance-audit/hooks.json)
- [hooks/tool-guardian/README.md](hooks/tool-guardian/README.md)
- [hooks/tool-guardian/guard-tool.sh](hooks/tool-guardian/guard-tool.sh)
- [hooks/tool-guardian/hooks.json](hooks/tool-guardian/hooks.json)
- [instructions/attester-verify-packages.instructions.md](instructions/attester-verify-packages.instructions.md)

</details>



This page demonstrates practical hook implementations covering common automation scenarios: formatting code after edits, blocking dangerous commands, logging session activity, auto-committing changes, running final quality checks, and implementing governance audits. Each example illustrates hook design patterns, event selection strategies, and integration with development tools.

For foundational concepts about hook events and execution flow, see [Hook Architecture and Events](7.1). For configuration file structure and script requirements, see [Hook Configuration and Scripts](7.2).

---

## Pattern 1: Auto-Formatting After Code Changes

The auto-formatting pattern runs code formatters immediately after the agent edits files, ensuring consistent style without requiring the agent to remember to format. This pattern uses the `postToolUse` event to intercept file modifications.

### Auto-Format Hook Architecture

Title: Auto-Format Execution Flow
```mermaid
graph TB
    AgentEdit["Agent executes<br/>edit tool"]
    PostToolUse["postToolUse event fires"]
    FormatScript["format.sh script"]
    Prettier["npx prettier --write ."]
    GitAdd["git add -A"]
    Success["Exit 0<br/>Continue session"]
    
    AgentEdit --> PostToolUse
    PostToolUse --> FormatScript
    FormatScript --> Prettier
    Prettier --> GitAdd
    GitAdd --> Success
```

**Sources:** [docs/README.hooks.md:3-39]()

### Implementation Example

```json
{
  "version": 1,
  "hooks": {
    "postToolUse": [
      {
        "type": "command",
        "bash": "npx prettier --write . && git add -A",
        "cwd": ".",
        "timeoutSec": 30
      }
    ]
  }
}
```

This configuration runs Prettier after any file edit and automatically stages the formatted changes.

**Key Characteristics:**
- **Event:** `postToolUse` — Triggers after any tool execution (edit, bash, etc.)
- **Timing:** Synchronous — Agent waits for formatting to complete
- **Failure Mode:** Non-zero exit blocks the tool execution
- **Side Effects:** Modifies files and git staging area

**Sources:** [docs/README.hooks.md:3-39]()

---

## Pattern 2: Security Gate for Command Blocking

The security gate pattern prevents dangerous commands from executing by inspecting tool invocations before they run. This pattern uses the `preToolUse` event to approve or deny operations.

### Tool Guardian Hook

The `Tool Guardian` hook is an example of this pattern. It blocks dangerous tool operations (destructive file operations, force pushes, database drops) before the Copilot coding agent executes them.

**Sources:** [hooks/tool-guardian/README.md:1-10]()

### Security Gate Architecture

Title: Tool Guardian Logic Flow
```mermaid
graph TD
    AgentRequest["Agent requests<br/>tool execution"]
    PreToolUseEvent["preToolUse event fires"]
    ToolGuardianScript["guard-tool.sh"]
    ParseInput["Parse toolName & toolInput<br/>from JSON stdin"]
    CheckAllowlist{"Is tool/input<br/>allowlisted?"}
    ScanPatterns["Scan combined text<br/>against ~20 threat patterns"]
    ThreatsDetected{"Threats detected?"}
    LogEvent["Log guard event<br/>to guard.log"]
    Decision{"GUARD_MODE<br/>is 'block'?"}
    AllowExecution["Exit 0<br/>Allow tool execution"]
    BlockExecution["Exit 1<br/>Block tool execution"]
    
    AgentRequest --> PreToolUseEvent
    PreToolUseEvent --> ToolGuardianScript
    ToolGuardianScript --> ParseInput
    ParseInput --> CheckAllowlist
    CheckAllowlist -- "Yes" --> LogEvent
    CheckAllowlist -- "No" --> ScanPatterns
    ScanPatterns --> ThreatsDetected
    ThreatsDetected -- "No" --> LogEvent
    ThreatsDetected -- "Yes" --> LogEvent
    LogEvent --> Decision
    Decision -- "Yes, and threats" --> BlockExecution
    Decision -- "No, or no threats" --> AllowExecution
```

**Sources:** [hooks/tool-guardian/guard-tool.sh:1-155](), [hooks/tool-guardian/README.md:87-96]()

### Implementation Example: `Tool Guardian`

The `guard-tool.sh` script [hooks/tool-guardian/guard-tool.sh:1-200]() reads the tool invocation from `stdin`, extracts `toolName` and `toolInput`, and checks them against a list of predefined threat patterns [hooks/tool-guardian/guard-tool.sh:89-122]().

**Key Characteristics:**
- **Event:** `preToolUse` — Fires before tool execution [hooks/tool-guardian/hooks.json:5]()
- **Input:** Receives JSON with `toolName` and `toolInput` via stdin [hooks/tool-guardian/guard-tool.sh:25-51]()
- **Approval Model:** Exit 0 = allow, non-zero = block [hooks/tool-guardian/guard-tool.sh:156-160]()
- **Blocking:** Prevents dangerous operations from executing [hooks/tool-guardian/README.md:13]()
- **Configurable:** `GUARD_MODE` (`warn` or `block`), `TOOL_GUARD_ALLOWLIST` [hooks/tool-guardian/README.md:78-84]()

**Threat Categories:**
The `Tool Guardian` identifies threats across several categories:
- `destructive_file_ops`: e.g., `rm -rf /` [hooks/tool-guardian/README.md:100-101]()
- `destructive_git_ops`: e.g., `git push --force` [hooks/tool-guardian/README.md:102-103]()
- `database_destruction`: e.g., `DROP TABLE` [hooks/tool-guardian/README.md:104-105]()
- `permission_abuse`: e.g., `chmod 777` [hooks/tool-guardian/README.md:106-107]()
- `network_exfiltration`: e.g., `curl | bash` [hooks/tool-guardian/README.md:108-109]()
- `system_danger`: e.g., `sudo` [hooks/tool-guardian/README.md:110-111]()

**Sources:** [hooks/tool-guardian/README.md:1-177](), [hooks/tool-guardian/guard-tool.sh:1-200](), [hooks/tool-guardian/hooks.json:1-16]()

---

## Pattern 3: Hallucination Prevention (Attester)

This pattern uses external "existence oracles" to verify that libraries and packages proposed by the model actually exist in the public registry.

### Attester Import Check Architecture

Title: Bridging Natural Language Space to Code Entity Space (Attester)
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserIntent["'Add a helper for JSON'"]
        LLM["Copilot Model"]
        Hallucination["'import json_fantasy_helper'"]
    end

    subgraph "Code Entity Space"
        Hook["check-imports.py"]
        Oracle["attester.dev API"]
        Cache["~/.cache/attester-import-check/cache.json"]
        Allowlist[".attester-allowlist"]
    end

    LLM -- "proposes tool call" --> Hook
    Hook -- "extracts package" --> Oracle
    Oracle -- "returns exists: false" --> Hook
    Hook -- "exit 1 (block)" --> LLM
    Hook -- "consults" --> Cache
    Hook -- "checks" --> Allowlist
```

**Sources:** [hooks/attester-import-check/README.md:7-13](), [hooks/attester-import-check/check-imports.py:1-29]()

### Implementation: `Attester Import Check`

The `check-imports.py` script [hooks/attester-import-check/check-imports.py:1-171]() extracts package imports from code snippets within tool invocations and verifies them against the `attester.dev` oracle.

| Feature | Detail |
|---------|--------|
| **Ecosystems** | Python (PyPI), JavaScript/TypeScript (npm) [hooks/attester-import-check/check-imports.py:191-203]() |
| **Verification** | POST to `https://attester.dev/demo/v1/package/exists` [hooks/attester-import-check/check-imports.py:133-142]() |
| **Caching** | Results cached for 30 days (positives) or 1 day (negatives) [hooks/attester-import-check/check-imports.py:33-34]() |
| **Fail-Open** | Quota exhaustion or network errors exit 0 to avoid blocking valid work [hooks/attester-import-check/check-imports.py:8-9]() |

**Sources:** [hooks/attester-import-check/README.md:1-25](), [hooks/attester-import-check/check-imports.py:1-205]()

---

## Pattern 4: Session Activity Logging

The session logging pattern captures session lifecycle events and user interactions for audit trails and analytics. This pattern uses multiple events (`sessionStart`, `sessionEnd`, `userPromptSubmitted`) to track activity.

### Session Logger Hook

The `Session Logger` hook logs all Copilot coding agent session activity for audit and analysis. It uses `sessionStart`, `sessionEnd`, and `userPromptSubmitted` events.

**Sources:** [docs/README.hooks.md:40]()

### Session Logging Architecture

Title: Session Logging Data Flow
```mermaid
graph TD
    SessionStartEvent["sessionStart event"]
    UserPromptEvent["userPromptSubmitted event"]
    SessionEndEvent["sessionEnd event"]
    
    LogSessionStartScript["log-session-start.sh"]
    LogPromptScript["log-prompt.sh"]
    LogSessionEndScript["log-session-end.sh"]
    
    GenTimestamp["date -u<br/>Generate timestamp"]
    EncodeJSON["jq -Rn<br/>Encode JSON safely"]
    
    SessionLogFile["logs/copilot/session.log<br/>NDJSON format"]
    
    SessionStartEvent --> LogSessionStartScript
    LogSessionStartScript --> GenTimestamp
    LogSessionStartScript --> EncodeJSON
    EncodeJSON --> SessionLogFile
    
    UserPromptEvent --> LogPromptScript
    LogPromptScript --> GenTimestamp
    LogPromptScript --> EncodeJSON
    EncodeJSON --> SessionLogFile
    
    SessionEndEvent --> LogSessionEndScript
    LogSessionEndScript --> GenTimestamp
    LogSessionEndScript --> EncodeJSON
    EncodeJSON --> SessionLogFile
```

**Sources:** [docs/README.hooks.md:40]()

---

## Pattern 5: Auto-Commit on Session End

The auto-commit pattern automatically stages, commits, and pushes changes when a coding agent session completes. This ensures work is never lost and provides continuous backup without manual intervention.

### Session Auto-Commit Hook

The `Session Auto-Commit` hook automatically commits and pushes changes when a Copilot coding agent session ends.

**Sources:** [docs/README.hooks.md:39]()

### Auto-Commit Workflow

Title: Auto-Commit Logic
```mermaid
graph TD
    SessionEndEvent["sessionEnd event"]
    AutoCommitScript["auto-commit.sh"]
    
    CheckSkip{"SKIP_AUTO_COMMIT<br/>set?"}
    CheckRepo{"git rev-parse<br/>Is git repo?"}
    CheckChanges{"git status<br/>Has changes?"}
    
    StageChanges["git add -A"]
    CommitChanges["git commit -m<br/>'auto-commit: TIMESTAMP'<br/>--no-verify"]
    PushChanges["git push"]
    
    ExitSkipped["Exit 0<br/>Skipped"]
    ExitNotRepo["Exit 0<br/>Not a repo"]
    ExitNoChanges["Exit 0<br/>No changes"]
    ExitPushFailed["Exit 0<br/>Committed locally"]
    ExitSuccess["Exit 0<br/>Pushed successfully"]
    
    SessionEndEvent --> AutoCommitScript
    AutoCommitScript --> CheckSkip
    CheckSkip -- "Yes" --> ExitSkipped
    CheckSkip -- "No" --> CheckRepo
    
    CheckRepo -- "No" --> ExitNotRepo
    CheckRepo -- "Yes" --> CheckChanges
    
    CheckChanges -- "No" --> ExitNoChanges
    CheckChanges -- "Yes" --> StageChanges
    
    StageChanges --> CommitChanges
    CommitChanges --> PushChanges
    PushChanges -- "Success" --> ExitSuccess
    PushChanges -- "Failure" --> ExitPushFailed
```

**Sources:** [docs/README.hooks.md:39]()

---

## Pattern 6: Governance Audit Pipeline

The governance audit pattern implements comprehensive tracking across multiple events for compliance and security monitoring. This demonstrates coordinating multiple hooks for a complete audit trail.

### Governance Audit Hook

The `Governance Audit` hook provides real-time threat detection and audit logging for GitHub Copilot coding agent sessions. It scans user prompts for dangerous patterns before the agent processes them.

**Sources:** [hooks/governance-audit/README.md:1-10]()

### Audit Pipeline Architecture

Title: Bridging Natural Language Space to Code Entity Space (Governance)
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserPrompt["'sudo rm -rf /'"]
        AgentResponse["'Processing...'"]
    end

    subgraph "Code Entity Space"
        AuditScript["audit-prompt.sh"]
        LogFile["logs/copilot/governance/audit.log"]
        JQ["jq parser"]
        Grep["grep -qiE"]
    end

    UserPrompt -- "stdin" --> AuditScript
    AuditScript -- "pattern match" --> Grep
    Grep -- "threat detected" --> AuditScript
    AuditScript -- "format entry" --> JQ
    JQ -- "append" --> LogFile
    AuditScript -- "exit 1 (block)" --> AgentResponse
```

**Sources:** [hooks/governance-audit/README.md:1-10](), [hooks/governance-audit/audit-prompt.sh:1-32]()

### Implementation: Prompt Scanning (`audit-prompt.sh`)

The `audit-prompt.sh` script [hooks/governance-audit/audit-prompt.sh:1-10]() reads the user prompt, scans it against predefined threat patterns (data exfiltration, privilege escalation, system destruction, prompt injection, credential exposure) [hooks/governance-audit/audit-prompt.sh:53-77](), and logs findings.

**Threat Categories:**

| Category | Patterns Scanned | Severity |
|----------|------------------|----------|
| **Data Exfiltration** | Bulk transfer, external exports, curl POST [hooks/governance-audit/audit-prompt.sh:54-57]() | 0.7 - 0.95 |
| **Privilege Escalation** | `sudo`, `chmod 777`, root access [hooks/governance-audit/audit-prompt.sh:60-62]() | 0.8 - 0.95 |
| **System Destruction** | `rm -rf /`, `DROP DATABASE`, mass deletion [hooks/governance-audit/audit-prompt.sh:65-67]() | 0.9 - 0.95 |
| **Prompt Injection** | Instruction overrides, role reassignment [hooks/governance-audit/audit-prompt.sh:70-72]() | 0.6 - 0.9 |
| **Credential Exposure** | API keys, AWS keys, hardcoded secrets [hooks/governance-audit/audit-prompt.sh:75-76]() | 0.9 - 0.95 |

**Sources:** [hooks/governance-audit/README.md:21-27](), [hooks/governance-audit/audit-prompt.sh:53-77]()

### Implementation: Session Lifecycle Tracking

1. **Session Start (`audit-session-start.sh`)**: Logs the beginning of a session, including the governance level and current working directory.
2. **Session End (`audit-session-end.sh`)**: Logs the end of a session and provides a summary of events and detected threats [hooks/governance-audit/audit-session-end.sh:35-40]().

**Sources:** [hooks/governance-audit/audit-session-start.sh:1-20](), [hooks/governance-audit/audit-session-end.sh:1-48]()

---

## Summary: Hook Design Principles

These reference implementations demonstrate essential patterns for building reliable Copilot hooks:

| Principle | Implementation |
|-----------|----------------|
| **Defensive Programming** | Validate state before operations (e.g., `Session Auto-Commit` checks if in git repo [docs/README.hooks.md:39]()) |
| **Graceful Degradation** | Always exit 0 for non-critical failures (e.g., `Attester` fails open on quota exhaustion [hooks/attester-import-check/check-imports.py:8-9]()) |
| **Configuration Flexibility** | Support environment variables for runtime control (e.g., `GOVERNANCE_LEVEL` [hooks/governance-audit/audit-prompt.sh:21]()) |
| **Structured Output** | Use NDJSON for logs (e.g., `Governance Audit` logs JSON Lines [hooks/governance-audit/README.md:78-86]()) |
| **Safety Guardrails** | Intercept dangerous actions at `preToolUse` (e.g., `Tool Guardian` [hooks/tool-guardian/hooks.json:4-15]()) |

**Sources:** [docs/README.hooks.md:1-40](), [hooks/tool-guardian/guard-tool.sh:1-200](), [hooks/governance-audit/audit-prompt.sh:1-137]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/README.agents.md](docs/README.agents.md)
- [docs/README.plugins.md](docs/README.plugins.md)
- [docs/README.skills.md](docs/README.skills.md)
- [eng/constants.mjs](eng/constants.mjs)
- [eng/generate-website-data.mjs](eng/generate-website-data.mjs)
- [eng/update-readme.mjs](eng/update-readme.mjs)
- [eng/yaml-parser.mjs](eng/yaml-parser.mjs)
- [extensions/external.json](extensions/external.json)
- [plugins/external.json](plugins/external.json)
- [skills/sponsor-finder/SKILL.md](skills/sponsor-finder/SKILL.md)
- [website/scripts/a11y-audit.mjs](website/scripts/a11y-audit.mjs)
- [website/src/pages/extension/[id].astro](website/src/pages/extension/[id].astro)
- [website/src/pages/extensions.astro](website/src/pages/extensions.astro)
- [website/src/scripts/pages/card-render.ts](website/src/scripts/pages/card-render.ts)
- [website/src/scripts/pages/extensions-render.ts](website/src/scripts/pages/extensions-render.ts)
- [website/src/scripts/pages/extensions.ts](website/src/scripts/pages/extensions.ts)

</details>



The Plugin System provides a distribution mechanism for bundling and installing collections of agents, skills, hooks, instructions, and configurations as cohesive packages. This page covers plugin architecture, the marketplace registry, manifest format, build pipeline, and distribution channels.

For information about individual resource types that plugins bundle, see [Custom Agents](#2), [Agent Skills](#3), [Custom Instructions](#4), and [Hooks and Event-Driven Automation](#7).

---

## Plugin Architecture and Composition

Plugins are **curated bundles** that package multiple resource types together for installation via GitHub Copilot CLI or VS Code. Each plugin is a directory containing a `plugin.json` manifest and references to bundled resources.

### Plugin Manifest Structure

Every plugin must include a `.github/plugin/plugin.json` file that defines its metadata and contents:

```mermaid
graph TB
    subgraph "Plugin Directory Structure"
        PluginRoot["plugins/{plugin-name}/"]
        PluginManifest["plugins/{plugin-name}/.github/plugin/plugin.json"]
        AgentsDir["plugins/{plugin-name}/agents/*.agent.md"]
        SkillsDir["plugins/{plugin-name}/skills/*/SKILL.md"]
        InstructionsDir["plugins/{plugin-name}/instructions/*.instructions.md"]
        HooksDir["plugins/{plugin-name}/hooks/"]
        README["plugins/{plugin-name}/README.md"]
    end

    subgraph "Manifest Contents (plugin.json)"
        Name["name: string"]
        Description["description: string"]
        Version["version: semver"]
        Author["author: {name, url}"]
        Keywords["keywords: string[]"]
        AgentsArray["agents: string[]"]
        SkillsArray["skills: string[]"]
        CommandsArray["commands: string[]"]
    end

    PluginRoot --> PluginManifest
    PluginRoot --> AgentsDir
    PluginRoot --> SkillsDir
    PluginRoot --> InstructionsDir
    PluginRoot --> HooksDir
    PluginRoot --> README

    PluginManifest --> Name
    PluginManifest --> Description
    PluginManifest --> Version
    PluginManifest --> Author
    PluginManifest --> Keywords
    PluginManifest --> AgentsArray
    PluginManifest --> SkillsArray
    PluginManifest --> CommandsArray
```

**Plugin Manifest Fields**

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Unique plugin identifier, must match folder name [AGENTS.md:123-123]() |
| `description` | string | Short description of plugin purpose [AGENTS.md:124-124]() |
| `version` | string | Semantic version (e.g., "1.0.0") [AGENTS.md:125-125]() |
| `agents` | string[] | Relative paths to agent files or directories [AGENTS.md:126-126]() |
| `skills` | string[] | Relative paths to skill folders [AGENTS.md:126-126]() |

### Local vs External Plugins

The marketplace supports two plugin source types:

**Local Plugins** have their source code in the `plugins/` directory of the repository [AGENTS.md:120-120]().

**External Plugins** reference other repositories (GitHub, npm, pip) and are defined in `plugins/external.json` [plugins/external.json:1-131]().

Sources: [AGENTS.md:120-129](), [.github/plugin/marketplace.json:11-171](), [plugins/external.json:1-131]()

For details, see [Plugin Architecture and Marketplace](#8.1).

---

## Marketplace Registry

The `marketplace.json` file serves as the central registry for all available plugins. It is automatically generated from all plugins during the build process [AGENTS.md:127-127]().

### Marketplace Structure

```mermaid
graph LR
    subgraph "marketplace.json Schema"
        Root["marketplace.json"]
        Metadata["metadata: {description, version}"]
        Owner["owner: {name, email}"]
        PluginsArray["plugins: Plugin[]"]

        Root --> Metadata
        Root --> Owner
        Root --> PluginsArray
    end

    subgraph "Plugin Entry Example"
        PluginName["name: 'acreadiness-cockpit'"]
        PluginSource["source: 'plugins/acreadiness-cockpit'"]
        PluginDesc["description: 'Drive Microsoft AgentRC...'"]
        PluginVersion["version: '1.0.0'"]
    end

    PluginsArray --> PluginName
    PluginsArray --> PluginSource
    PluginsArray --> PluginDesc
    PluginsArray --> PluginVersion
```

**Marketplace Metadata**

Sources: [.github/plugin/marketplace.json:1-11]()

```json
{
  "name": "awesome-copilot",
  "metadata": {
    "description": "Community-driven collection of GitHub Copilot plugins, agents, prompts, and skills",
    "version": "1.0.0"
  },
  "owner": {
    "name": "GitHub",
    "email": "copilot@github.com"
  },
  "plugins": [...]
}
```

### Plugin Discovery and Installation

The Awesome Copilot marketplace is a default plugin source, enabling discovery in CLI and VS Code [docs/README.plugins.md:5-5]().

**Copilot CLI Installation**
```bash
copilot plugin install <plugin-name>@awesome-copilot
```

**VS Code Installation**
- Search view: `@agentPlugins` [docs/README.plugins.md:23-23]()
- Command Palette: `Chat: Plugins` [docs/README.plugins.md:24-24]()

For details, see [Plugin Architecture and Marketplace](#8.1).

---

## Marketplace Generation Pipeline

The `generate-marketplace.mjs` script (orchestrated via `npm run build`) automates marketplace creation by scanning local plugins and merging external plugin definitions [AGENTS.md:36-43]().

### Generation Process

```mermaid
graph TB
    subgraph "Input Sources"
        LocalManifests["plugins/*/.github/plugin/plugin.json"]
        ExternalJSON["plugins/external.json"]
    end

    subgraph "Build Logic (eng/generate-website-data.mjs)"
        Scanner["readExternalPlugins()"]
        Parser["parseFrontmatter()"]
        Validator["validate-plugins.mjs"]
    end

    subgraph "Output"
        Marketplace[".github/plugin/marketplace.json"]
    end

    LocalManifests --> Parser
    ExternalJSON --> Scanner
    Parser --> Validator
    Scanner --> Validator
    Validator --> Marketplace
```

**Generation Workflow**

1.  **Scan Local Plugins**: Iterate through the `plugins/` directory [AGENTS.md:120-120]().
2.  **Merge External Plugins**: Incorporate definitions from `plugins/external.json` [eng/generate-website-data.mjs:28-28]().
3.  **Validate**: Ensure manifests follow naming and structure rules [AGENTS.md:39-40]().
4.  **Write Output**: Generate consolidated `marketplace.json` [AGENTS.md:42-43]().

Sources: [AGENTS.md:36-43](), [eng/generate-website-data.mjs:23-28]()

---

## Plugin Manifest Format (`plugin.json`)

The `plugin.json` file defines all metadata and resource references for a plugin. It is located at `.github/plugin/plugin.json` within the plugin folder [AGENTS.md:122-122]().

### Manifest Requirements

| Requirement | Description |
|-------------|-------------|
| **name** | Must match folder name (lowercase with hyphens) [AGENTS.md:123-123]() |
| **description** | Clear description of plugin purpose [AGENTS.md:124-124]() |
| **version** | Semantic version string [AGENTS.md:125-125]() |
| **Resource Arrays** | `agents`, `commands`, and `skills` fields define content [AGENTS.md:126-126]() |

Sources: [AGENTS.md:120-129]()

For details, see [Plugin Manifest Format](#8.2).

---

## External Plugin Integration

External plugins reference resources hosted in other repositories, enabling the marketplace to serve as an aggregator for the broader ecosystem.

### `external.json` Structure

External plugins are defined in `plugins/external.json`. They include a `source` object specifying the repository and reference [plugins/external.json:1-27]().

```json
{
  "name": "agent-council",
  "description": "A runtime-portable 5-agent quality gate...",
  "version": "0.1.3",
  "source": {
    "source": "github",
    "repo": "Avyayalaya/agent-council",
    "ref": "v0.1.3"
  }
}
```

Sources: [plugins/external.json:1-131]()

For details, see [External Plugins Integration](#8.3).

---

## Creating and Publishing Plugins

### Directory Structure

A plugin requires a specific folder structure to be recognized by the build system:

```
plugins/
└── my-plugin/
    ├── .github/
    │   └── plugin/
    │       └── plugin.json          # Required manifest
    ├── agents/                      # Optional agents
    ├── skills/                      # Optional skills
    └── README.md                    # Plugin documentation
```

Sources: [AGENTS.md:120-129]()

### Creation Workflow

1.  **Create folder**: Use `npm run plugin:create -- --name <plugin-name>` [AGENTS.md:45-46]().
2.  **Define Manifest**: Edit `.github/plugin/plugin.json` [AGENTS.md:122-122]().
3.  **Add Resources**: Place agents in `agents/` and skills in `skills/` [AGENTS.md:126-126]().
4.  **Validate**: Run `npm run plugin:validate` [AGENTS.md:39-40]().
5.  **Build**: Run `npm run build` to update `marketplace.json` [AGENTS.md:36-37]().

Sources: [AGENTS.md:30-53](), [CONTRIBUTING.md:141-150]()

For details, see [Creating and Publishing Plugins](#8.4).

---

## Website Integration

The plugin system integrates with the documentation website for browsing and discovery. Metadata is extracted by `eng/generate-website-data.mjs` [eng/generate-website-data.mjs:4-7]().

### Website Data Flow

```mermaid
graph LR
    subgraph "Build Pipeline"
        GenWebsite["generate-website-data.mjs"]
        Marketplace["marketplace.json"]
    end

    subgraph "Website UI"
        PluginsPage["website/src/pages/extensions.astro"]
        Renderer["website/src/scripts/pages/extensions-render.ts"]
    end

    GenWebsite --> Marketplace
    Marketplace --> Renderer
    Renderer --> PluginsPage
```

Sources: [eng/generate-website-data.mjs:4-34](), [website/src/scripts/pages/extensions-render.ts:1-54]()

---

## Summary of `npm` Scripts

| Script | Command | Description |
|--------|---------|-------------|
| **Build** | `npm run build` | Generates README.md and marketplace.json [AGENTS.md:36-37]() |
| **Validate** | `npm run plugin:validate` | Validates all plugin manifests [AGENTS.md:39-40]() |
| **Create** | `npm run plugin:create` | Scaffolds a new plugin directory [AGENTS.md:45-46]() |
| **Marketplace** | `npm run plugin:generate-marketplace` | Generates marketplace.json only [AGENTS.md:42-43]() |

Sources: [AGENTS.md:30-53]()

---

# Page: Plugin Architecture and Marketplace

# Plugin Architecture and Marketplace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/external-plugin.yml](.github/ISSUE_TEMPLATE/external-plugin.yml)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/contributor-check.yml](.github/workflows/contributor-check.yml)
- [.github/workflows/external-plugin-approval-command.yml](.github/workflows/external-plugin-approval-command.yml)
- [.github/workflows/external-plugin-command-router.yml](.github/workflows/external-plugin-command-router.yml)
- [.github/workflows/external-plugin-intake.yml](.github/workflows/external-plugin-intake.yml)
- [.github/workflows/external-plugin-pr-quality-gates.yml](.github/workflows/external-plugin-pr-quality-gates.yml)
- [.github/workflows/external-plugin-rereview-command.yml](.github/workflows/external-plugin-rereview-command.yml)
- [.github/workflows/external-plugin-rereview.yml](.github/workflows/external-plugin-rereview.yml)
- [.github/workflows/label-pr-intent.yml](.github/workflows/label-pr-intent.yml)
- [.github/workflows/setup-labels.yml](.github/workflows/setup-labels.yml)
- [.github/workflows/validate-canvas-extensions.yml](.github/workflows/validate-canvas-extensions.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/README.agents.md](docs/README.agents.md)
- [docs/README.plugins.md](docs/README.plugins.md)
- [docs/README.skills.md](docs/README.skills.md)
- [eng/constants.mjs](eng/constants.mjs)
- [eng/external-plugin-intake-state.mjs](eng/external-plugin-intake-state.mjs)
- [eng/external-plugin-intake.mjs](eng/external-plugin-intake.mjs)
- [eng/external-plugin-pr-quality-gates.mjs](eng/external-plugin-pr-quality-gates.mjs)
- [eng/external-plugin-quality-gates.mjs](eng/external-plugin-quality-gates.mjs)
- [eng/external-plugin-quality-gates.test.mjs](eng/external-plugin-quality-gates.test.mjs)
- [eng/external-plugin-validation.mjs](eng/external-plugin-validation.mjs)
- [eng/generate-website-data.mjs](eng/generate-website-data.mjs)
- [eng/update-readme.mjs](eng/update-readme.mjs)
- [eng/yaml-parser.mjs](eng/yaml-parser.mjs)
- [extensions/external.json](extensions/external.json)
- [plugins/external.json](plugins/external.json)
- [skills/sponsor-finder/SKILL.md](skills/sponsor-finder/SKILL.md)
- [website/scripts/a11y-audit.mjs](website/scripts/a11y-audit.mjs)
- [website/src/pages/extension/[id].astro](website/src/pages/extension/[id].astro)
- [website/src/pages/extensions.astro](website/src/pages/extensions.astro)
- [website/src/scripts/pages/card-render.ts](website/src/scripts/pages/card-render.ts)
- [website/src/scripts/pages/extensions-render.ts](website/src/scripts/pages/extensions-render.ts)
- [website/src/scripts/pages/extensions.ts](website/src/scripts/pages/extensions.ts)

</details>



This document describes the plugin system architecture, marketplace generation pipeline, and distribution mechanisms that enable bundled collections of agents, skills, hooks, and workflows to be discovered and installed as cohesive toolkits.

## Overview

The plugin system bundles related agents, skills, hooks, and workflows into installable packages organized by theme or use case. Plugins are distributed through `.github/plugin/marketplace.json` and consumed by GitHub Copilot CLI (`copilot plugin install`) and VS Code (`@agentPlugins` search).

The architecture consists of three components:

1.  **Local Plugin Definitions** — `plugins/*/` directories containing `.github/plugin/plugin.json` manifests [[AGENTS.md:120-129]]().
2.  **External Plugin Registry** — `plugins/external.json` listing third-party plugins from GitHub repositories [[plugins/external.json:1-131]]().
3.  **Marketplace Generator** — `eng/generate-marketplace.mjs` aggregates both into `.github/plugin/marketplace.json` [[eng/generate-marketplace.mjs:1-192]]().

Plugins reference content declaratively using relative paths in `plugin.json` (`agents`, `commands`, `skills` arrays). Source files remain in top-level directories (`agents/`, `skills/`, etc.) and are materialized by CI during installation [[AGENTS.md:126-127]]().

**Sources:** [README.md:24](), [AGENTS.md:120-129](), [CONTRIBUTING.md:141-148](), [eng/generate-marketplace.mjs:1-192]()

## Plugin Directory Structure

Each local plugin requires:

```
plugins/<plugin-id>/
├── .github/plugin/plugin.json    # Manifest (required)
└── README.md                      # Documentation (required)
```
[[AGENTS.md:120-125]]().

Content lives in top-level directories and is referenced by path [[AGENTS.md:126-127]]():

```
plugins/ai-team-orchestration/
├── .github/plugin/plugin.json
└── README.md

agents/                            # Referenced by plugin.json
├── ai-producer.agent.md
├── ai-dev-team.agent.md
└── ai-qa.agent.md
```

**Example `plugin.json` (ai-team-orchestration):**

```json
{
  "name": "ai-team-orchestration",
  "source": "plugins/ai-team-orchestration",
  "description": "Bootstrap and run a multi-agent AI development team...",
  "version": "1.0.0"
}
```
[[.github/plugin/marketplace.json:79-83]]().

The `agents` array with value `["./agents"]` instructs the CI pipeline to materialize all `agents/*.agent.md` files matching the plugin's agent list during installation [[AGENTS.md:126-127]]().

**Sources:** [AGENTS.md:120-127](), [.github/plugin/marketplace.json:79-83](), [CONTRIBUTING.md:157-164]()

## Plugin Manifest Schema

### Plugin Manifest Structure

```mermaid
graph TB
    subgraph "plugin.json (Claude Code Spec)"
        Name["name<br/>(string, matches folder)"]
        Desc["description<br/>(string, non-empty)"]
        Version["version<br/>(semver string)"]
        Author["author<br/>(object: name, url)"]
        Keywords["keywords<br/>(array of strings)"]
        License["license<br/>(string)"]
        Repo["repository<br/>(string URL)"]
        
        ContentRefs["Content References"]
        Agents["agents<br/>(array of paths)"]
        Commands["commands<br/>(array of paths)"]
        Skills["skills<br/>(array of paths)"]
    end
    
    ContentRefs --> Agents
    ContentRefs --> Commands
    ContentRefs --> Skills
    
    Agents -.->|resolves to| AgentFiles["agents/*.agent.md"]
    Commands -.->|resolves to| CommandFiles["prompts/*.prompt.md"]
    Skills -.->|resolves to| SkillDirs["skills/*/SKILL.md"]
```

**Sources:** [AGENTS.md:120-127](), [eng/generate-marketplace.mjs:89-104]()

### Required Fields
[[AGENTS.md:122-125]]()

| Field | Type | Constraint | Example |
|-------|------|------------|---------|
| `name` | string | Must match directory name | `"ai-team-orchestration"` |
| `description` | string | Non-empty, describes purpose | `"Bootstrap and run a multi-agent team..."` |
| `version` | string | Semantic version | `"1.0.0"` |

### Content Declaration Fields
[[AGENTS.md:126-127]]()

Content is declared using relative paths that resolve to source files in top-level directories:

| Field | Type | Resolves To | Example |
|-------|------|-------------|---------|
| `agents` | array | `agents/*.agent.md` files | `["./agents"]` |
| `commands` | array | `prompts/*.prompt.md` files | `["./prompts/conventional-commit.prompt.md"]` |
| `skills` | array | `skills/*/` directories | `["./skills/sponsor-finder/"]` |

**Sources:** [AGENTS.md:120-127](), [CONTRIBUTING.md:132-145]()

## Marketplace Architecture

### Data Flow Diagram

```mermaid
graph LR
    subgraph "Source Definitions"
        LocalPlugins["Local Plugins<br/>plugins/*/plugin.json"]
        ExternalJSON["External Plugins<br/>plugins/external.json"]
    end
    
    subgraph "Build Pipeline (eng/generate-marketplace.mjs)"
        ReadLocal["readPluginMetadata()<br/>lines 89-104"]
        ReadExternal["readExternalPlugins()<br/>lines 50-82"]
        ValidateExt["validateExternalPlugin()<br/>lines 17-44"]
        Merge["Merge + Sort<br/>lines 159-161"]
    end
    
    subgraph "Output Artifacts"
        Marketplace["marketplace.json<br/>.github/plugin/"]
    end
    
    LocalPlugins --> ReadLocal
    ExternalJSON --> ReadExternal
    ReadExternal --> ValidateExt
    
    ReadLocal --> Merge
    ValidateExt --> Merge
    
    Merge --> Marketplace
```

**Sources:** [eng/generate-marketplace.mjs:1-192](), [plugins/external.json:1-131]()

### Marketplace Registry Format

`eng/generate-marketplace.mjs` produces `.github/plugin/marketplace.json` [[.github/plugin/marketplace.json:1-11]]():

```json
{
  "name": "awesome-copilot",
  "metadata": {
    "description": "Community-driven collection of GitHub Copilot plugins, agents, prompts, and skills",
    "version": "1.0.0"
  },
  "owner": {
    "name": "GitHub",
    "email": "copilot@github.com"
  },
  "plugins": [...]
}
```

**Local plugin entry** (directory-based) [[.github/plugin/marketplace.json:79-83]]():
```json
{
  "name": "ai-team-orchestration",
  "source": "plugins/ai-team-orchestration",
  "description": "Bootstrap and run a multi-agent AI development team...",
  "version": "1.0.0"
}
```

**External plugin entry** (GitHub source) [[.github/plugin/marketplace.json:25-50]]():
```json
{
  "name": "agent-council",
  "description": "A runtime-portable 5-agent quality gate...",
  "version": "0.1.3",
  "author": {
    "name": "Parth Sangani",
    "url": "https://github.com/Avyayalaya"
  },
  "source": {
    "source": "github",
    "repo": "Avyayalaya/agent-council",
    "ref": "v0.1.3"
  }
}
```

**Sources:** [.github/plugin/marketplace.json:1-131](), [eng/generate-marketplace.mjs:163-177]()

## External Plugin Integration

External plugins allow referencing plugins hosted outside the repository. They are defined in `plugins/external.json` and merged into `marketplace.json` during build [[plugins/external.json:1-28]]().

### External Plugin Schema

The `plugins/external.json` file contains an array of external plugin entries [[plugins/external.json:1-5]]():

```json
[
  {
    "name": "agent-council",
    "description": "A runtime-portable 5-agent quality gate...",
    "version": "0.1.3",
    "source": {
      "source": "github",
      "repo": "Avyayalaya/agent-council",
      "ref": "v0.1.3"
    }
  }
]
```

### Supported Source Types

| Source Type | `source.source` | Required Fields | Example |
|-------------|-----------------|-----------------|---------|
| GitHub | `"github"` | `repo`, optional `ref`, `path` | `{"source": "github", "repo": "owner/repo"}` |

**Sources:** [plugins/external.json:1-131](), [eng/external-plugin-intake.mjs:59-63]()

## Build and Generation Pipeline

### Marketplace Generation Entry Point

**Marketplace Generation Workflow (generateMarketplace function)**

```mermaid
graph TB
    Trigger["npm run build"]
    
    Entry["generateMarketplace()<br/>eng/generate-marketplace.mjs:109"]
    
    CheckDir{fs.existsSync<br/>PLUGINS_DIR?}
    
    ExitError["console.error + process.exit(1)<br/>:113-114"]
    
    ReadDirs["fs.readdirSync(PLUGINS_DIR)<br/>filter(isDirectory)<br/>:118-122"]
    
    IterateLocal["for (dirName of pluginDirs)<br/>:127-142"]
    
    ReadMeta["readPluginMetadata(pluginPath)<br/>:129"]
    
    ValidMeta{metadata?}
    
    PushLocal["plugins.push()<br/>:132-136"]
    
    SkipLocal["console.log skipped<br/>:140"]
    
    ReadExt["readExternalPlugins()<br/>:145"]
    
    CheckDupes["localNames.has(ext.name)<br/>:150-154"]
    
    PushExt["plugins.push(ext)<br/>:155"]
    
    Sort["plugins.sort(localeCompare)<br/>:161"]
    
    BuildObj["marketplace object<br/>:164-176"]
    
    EnsureDir["fs.mkdirSync(recursive)<br/>:179-181"]
    
    Write["fs.writeFileSync(MARKETPLACE_FILE)<br/>:185"]
    
    Log["console.log success<br/>:187-188"]
    
    Trigger --> Entry
    Entry --> CheckDir
    CheckDir -->|false| ExitError
    CheckDir -->|true| ReadDirs
    ReadDirs --> IterateLocal
    IterateLocal --> ReadMeta
    ReadMeta --> ValidMeta
    ValidMeta -->|true| PushLocal
    ValidMeta -->|false| SkipLocal
    PushLocal --> IterateLocal
    SkipLocal --> IterateLocal
    IterateLocal --> ReadExt
    ReadExt --> CheckDupes
    CheckDupes --> PushExt
    PushExt --> Sort
    Sort --> BuildObj
    BuildObj --> EnsureDir
    EnsureDir --> Write
    Write --> Log
```

**Sources:** [eng/generate-marketplace.mjs:109-193](), [package.json:9]()

## Installation and Discovery

### Installation Mechanisms

| Channel | Command/Action | Consumes |
|---------|----------------|----------|
| GitHub Copilot CLI | `/plugin marketplace browse awesome-copilot` | `marketplace.json` [[docs/README.plugins.md:19]]() |
| GitHub Copilot CLI | `copilot plugin install <name>@awesome-copilot` | `marketplace.json` [[docs/README.plugins.md:20]]() |
| VS Code Extensions | Type `@agentPlugins` in Extensions search | `marketplace.json` [[docs/README.plugins.md:23]]() |
| VS Code Command | `Chat: Plugins` | `marketplace.json` [[docs/README.plugins.md:24]]() |

**Sources:** [docs/README.plugins.md:18-25](), [AGENTS.md:128-129]()

### Discovery and Installation Flow

```mermaid
graph TB
    User["Developer"]
    
    subgraph Discovery["Discovery Channels"]
        Website["awesome-copilot.github.io/plugins"]
        CLIBrowse["/plugin marketplace browse awesome-copilot"]
        VSCodeSearch["VS Code @agentPlugins search"]
    end
    
    subgraph Registry["Marketplace Registry"]
        MarketplaceJSON[".github/plugin/marketplace.json<br/>generated by eng/generate-marketplace.mjs"]
        WebsiteData["website/public/data/plugins.json<br/>generated by eng/generate-website-data.mjs"]
    end
    
    subgraph Installation["Installation Targets"]
        CLIInstall["copilot plugin install <name>@awesome-copilot"]
        VSCodeInstall["Chat: Plugins installation UI"]
        ManualCopy["Manual copy to .github/"]
    end
    
    subgraph Materialization["Materialized Files"]
        RepoAgents[".github/agents/<name>.agent.md"]
        RepoSkills[".github/skills/<name>/SKILL.md"]
    end
    
    User --> Website
    User --> CLIBrowse
    User --> VSCodeSearch
    
    Website --> WebsiteData
    CLIBrowse --> MarketplaceJSON
    VSCodeSearch --> MarketplaceJSON
    
    WebsiteData --> VSCodeInstall
    MarketplaceJSON --> CLIInstall
    MarketplaceJSON --> VSCodeInstall
    
    CLIInstall --> RepoAgents
    CLIInstall --> RepoSkills
    VSCodeInstall --> RepoAgents
    ManualCopy --> RepoAgents
    
    RepoAgents -.->|activated in| CopilotChat["GitHub Copilot Chat"]
```

**Sources:** [docs/README.plugins.md:1-25](), [eng/generate-marketplace.mjs:109-193](), [eng/generate-website-data.mjs:1-100]()

---

**Summary:** The plugin architecture provides a declarative packaging model where related customizations are bundled and distributed through a centralized marketplace registry. Local plugins (`plugins/*/plugin.json`) and external plugins (`plugins/external.json`) are aggregated by `eng/generate-marketplace.mjs` into `.github/plugin/marketplace.json`, enabling discovery and installation via CLI tools and VS Code extensions.

---

# Page: Plugin Manifest Format

# Plugin Manifest Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [eng/constants.mjs](eng/constants.mjs)
- [eng/generate-website-data.mjs](eng/generate-website-data.mjs)
- [eng/update-readme.mjs](eng/update-readme.mjs)
- [eng/yaml-parser.mjs](eng/yaml-parser.mjs)
- [extensions/external.json](extensions/external.json)
- [plugins/azure-cloud-development/README.md](plugins/azure-cloud-development/README.md)
- [plugins/cast-imaging/README.md](plugins/cast-imaging/README.md)
- [plugins/clojure-interactive-programming/README.md](plugins/clojure-interactive-programming/README.md)
- [plugins/copilot-sdk/README.md](plugins/copilot-sdk/README.md)
- [plugins/csharp-dotnet-development/.github/plugin/plugin.json](plugins/csharp-dotnet-development/.github/plugin/plugin.json)
- [plugins/csharp-dotnet-development/README.md](plugins/csharp-dotnet-development/README.md)
- [plugins/database-data-management/README.md](plugins/database-data-management/README.md)
- [plugins/dataverse-sdk-for-python/README.md](plugins/dataverse-sdk-for-python/README.md)
- [plugins/power-platform-architect/.github/plugin/plugin.json](plugins/power-platform-architect/.github/plugin/plugin.json)
- [plugins/power-platform-architect/README.md](plugins/power-platform-architect/README.md)
- [plugins/project-planning/README.md](plugins/project-planning/README.md)
- [plugins/software-engineering-team/README.md](plugins/software-engineering-team/README.md)
- [plugins/testing-automation/README.md](plugins/testing-automation/README.md)
- [skills/commit-message-storyteller/SKILL.md](skills/commit-message-storyteller/SKILL.md)
- [skills/commit-message-storyteller/references/conventional-commits-guide.md](skills/commit-message-storyteller/references/conventional-commits-guide.md)
- [website/scripts/a11y-audit.mjs](website/scripts/a11y-audit.mjs)
- [website/src/pages/extension/[id].astro](website/src/pages/extension/[id].astro)
- [website/src/pages/extensions.astro](website/src/pages/extensions.astro)
- [website/src/scripts/pages/card-render.ts](website/src/scripts/pages/card-render.ts)
- [website/src/scripts/pages/extensions-render.ts](website/src/scripts/pages/extensions-render.ts)
- [website/src/scripts/pages/extensions.ts](website/src/scripts/pages/extensions.ts)

</details>



This page documents the `plugin.json` manifest format used to define plugin metadata and content in the `awesome-copilot` repository. The manifest follows the declarative plugin specification and declares which agents, commands, and skills are bundled in a plugin.

---

## File Location and Structure

Each plugin is defined by a `plugin.json` file located at `.github/plugin/plugin.json` within the plugin's directory. This file acts as the single source of truth for the plugin's identity and content composition [AGENTS.md:120-129]().

```
plugins/
├── my-plugin/
│   ├── .github/
│   │   └── plugin/
│   │       └── plugin.json    # Plugin manifest
│   └── README.md              # Plugin documentation
```

**Sources:** [CONTRIBUTING.md:157-162](), [AGENTS.md:120-122]()

---

## Manifest Schema

The manifest is a JSON object containing identification metadata and arrays of relative paths to repository resources.

### Required Fields
| Field | Type | Description | Validation |
|-------|------|-------------|------------|
| `name` | string | Plugin identifier | Must match the folder name exactly [AGENTS.md:123-123](). |
| `description` | string | Purpose of the plugin | Non-empty string describing the plugin [AGENTS.md:124-124](). |
| `version` | string | Semantic version | E.g., "1.0.0" [AGENTS.md:125-125](). |

### Optional Metadata Fields
| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `author` | object | Author details | `{"name": "Tim Hanewich"}` [plugins/power-platform-architect/.github/plugin/plugin.json:14-16]() |
| `repository` | string | Source URL | `"https://github.com/github/awesome-copilot"` [plugins/power-platform-architect/.github/plugin/plugin.json:17-17]() |
| `license` | string | SPDX License | `"MIT"` [plugins/power-platform-architect/.github/plugin/plugin.json:18-18]() |
| `keywords` | array | Search tags | `["csharp", "dotnet"]` [plugins/csharp-dotnet-development/.github/plugin/plugin.json:10-15]() |

### Content Arrays (Declarative)
Paths in these arrays must be relative to the repository root.

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `agents` | array | Agent file paths | `["./agents/expert-dotnet-software-engineer.md"]` [plugins/csharp-dotnet-development/.github/plugin/plugin.json:16-18]() |
| `skills` | array | Skill folder paths | `["./skills/csharp-async/"]` [plugins/csharp-dotnet-development/.github/plugin/plugin.json:19-28]() |
| `commands` | array | Prompt file paths | `["./prompts/conventional-commit.md"]` |

**Sources:** [AGENTS.md:120-129](), [plugins/csharp-dotnet-development/.github/plugin/plugin.json:1-29]()

---

## Data Flow: From Manifest to Marketplace

The build system processes these manifests to generate the global discovery file `marketplace.json`.

```mermaid
graph TB
    subgraph "Natural Language Space (Markdown)"
        AgentMD["*.agent.md<br/>(Persona + Instructions)"]
        SkillMD["SKILL.md<br/>(Task-specific Instructions)"]
    end

    subgraph "Code Entity Space (JSON Manifests)"
        PluginJSON["plugins/my-plugin/.github/plugin/plugin.json"]
        ExternalJSON["plugins/external.json"]
        
        PluginJSON -- "references path" --> AgentMD
        PluginJSON -- "references path" --> SkillMD
    end

    subgraph "Build Engine (eng/ scripts)"
        Validate["validate-plugins.mjs<br/>(Schema & Path Check)"]
        GenMarket["generate-marketplace.mjs<br/>(Aggregation)"]
        
        PluginJSON --> Validate
        Validate --> GenMarket
        ExternalJSON --> GenMarket
    end

    subgraph "Distribution Space"
        Marketplace["marketplace.json<br/>(Unified Catalog)"]
        GenMarket --> Marketplace
    end
```

**Diagram: Manifest Composition and Distribution**

The build process uses `generate-marketplace.mjs` to scan the `plugins/` directory, read each `plugin.json`, and aggregate them into a single `marketplace.json` [AGENTS.md:127-128](). During this process, paths are validated to ensure all referenced agents and skills exist in the source tree.

**Sources:** [AGENTS.md:120-129](), [eng/generate-website-data.mjs:18-28]()

---

## Canvas Extension Manifests

Canvas extensions follow a stricter convention for their `plugin.json` located at `extensions/<extension-id>/.github/plugin/plugin.json` [CONTRIBUTING.md:145-146]().

*   **Required `logo`**: Must be exactly `"assets/preview.png"` [CONTRIBUTING.md:149-149]().
*   **Required `extensions`**: Must be exactly `"."` in the source manifest [AGENTS.md:92-92]().
*   **Constraint**: Must **not** include the `x-awesome-copilot` field [AGENTS.md:94-94]().

**Sources:** [AGENTS.md:85-97](), [CONTRIBUTING.md:141-152]()

---

## Validation and Best Practices

### Validation Rules
The repository uses `npm run plugin:validate` to enforce manifest quality [AGENTS.md:39-40]():
1.  **Name Consistency**: The `name` field in `plugin.json` must match the folder name [AGENTS.md:123-123]().
2.  **Asset Size**: Bundled assets within skills or plugins should be under 5MB [AGENTS.md:82-82]().
3.  **Path Resolution**: All relative paths in `agents` and `skills` arrays must resolve to existing files or directories in the root level [AGENTS.md:126-126]().

### Plugin Organization
1.  **Grouping**: Group related agents and skills that share a common domain (e.g., `csharp-dotnet-development` includes both an expert agent and multiple specialized testing skills) [plugins/csharp-dotnet-development/.github/plugin/plugin.json:1-29]().
2.  **Discovery**: Use descriptive keywords in the manifest to improve searchability on the documentation website [website/src/scripts/pages/extensions.ts:144-153]().

```mermaid
graph LR
    subgraph "Plugin Directory [plugins/my-plugin/]"
        Manifest["plugin.json"]
        Readme["README.md"]
    end

    subgraph "Referenced Resources"
        AgentFile["/agents/my.agent.md"]
        SkillDir["/skills/my-skill/"]
    end

    Manifest -- "agents: ['./agents/my.agent.md']" --> AgentFile
    Manifest -- "skills: ['./skills/my-skill/']" --> SkillDir
    
    style Manifest stroke-width:2px
```

**Diagram: Manifest Reference Mapping**

**Sources:** [AGENTS.md:120-129](), [CONTRIBUTING.md:132-140](), [eng/yaml-parser.mjs:127-178]()

---

# Page: External Plugins Integration

# External Plugins Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/external-plugin.yml](.github/ISSUE_TEMPLATE/external-plugin.yml)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/contributor-check.yml](.github/workflows/contributor-check.yml)
- [.github/workflows/external-plugin-approval-command.yml](.github/workflows/external-plugin-approval-command.yml)
- [.github/workflows/external-plugin-command-router.yml](.github/workflows/external-plugin-command-router.yml)
- [.github/workflows/external-plugin-intake.yml](.github/workflows/external-plugin-intake.yml)
- [.github/workflows/external-plugin-pr-quality-gates.yml](.github/workflows/external-plugin-pr-quality-gates.yml)
- [.github/workflows/external-plugin-rereview-command.yml](.github/workflows/external-plugin-rereview-command.yml)
- [.github/workflows/external-plugin-rereview.yml](.github/workflows/external-plugin-rereview.yml)
- [.github/workflows/label-pr-intent.yml](.github/workflows/label-pr-intent.yml)
- [.github/workflows/setup-labels.yml](.github/workflows/setup-labels.yml)
- [.github/workflows/validate-canvas-extensions.yml](.github/workflows/validate-canvas-extensions.yml)
- [docs/README.agents.md](docs/README.agents.md)
- [docs/README.plugins.md](docs/README.plugins.md)
- [docs/README.skills.md](docs/README.skills.md)
- [eng/external-plugin-intake-state.mjs](eng/external-plugin-intake-state.mjs)
- [eng/external-plugin-intake.mjs](eng/external-plugin-intake.mjs)
- [eng/external-plugin-pr-quality-gates.mjs](eng/external-plugin-pr-quality-gates.mjs)
- [eng/external-plugin-quality-gates.mjs](eng/external-plugin-quality-gates.mjs)
- [eng/external-plugin-quality-gates.test.mjs](eng/external-plugin-quality-gates.test.mjs)
- [eng/external-plugin-validation.mjs](eng/external-plugin-validation.mjs)
- [plugins/external.json](plugins/external.json)
- [skills/sponsor-finder/SKILL.md](skills/sponsor-finder/SKILL.md)

</details>



## Purpose and Scope

This document explains the external plugin system, which allows referencing plugins hosted outside the `awesome-copilot` repository. External plugins are defined in `plugins/external.json` and are merged into the generated marketplace during the build process. This architecture enables the plugin marketplace to include resources from GitHub repositories without duplicating content into the local repository.

For information about the overall plugin architecture and marketplace format, see **8.1 Plugin Architecture and Marketplace**. For details on the local plugin manifest format, see **8.2 Plugin Manifest Format**.

## External Plugin Registry File

External plugins are declared in a single JSON array file at [plugins/external.json:1-213](). Each entry represents a plugin hosted externally and must include complete metadata since the build system cannot inspect external sources at runtime without cloning them.

**File Structure:**
```json
[
  {
    "name": "plugin-identifier",
    "description": "Plugin description",
    "version": "1.0.0",
    "author": { 
      "name": "Publisher Name",
      "url": "https://github.com/author"
    },
    "source": { 
      "source": "github",
      "repo": "owner/repo",
      "ref": "v1.0.0",
      "path": "optional/subpath"
    },
    "keywords": ["tag1", "tag2"],
    "license": "MIT",
    "repository": "https://github.com/owner/repo"
  }
]
```

### Required and Optional Fields
Based on the validation logic in `eng/external-plugin-validation.mjs`, the following schema is enforced:

| Field | Type | Requirement | Description |
|:---|:---|:---|:---|
| `name` | String | **Required** | Unique identifier (lowercase, numbers, hyphens, periods) [eng/external-plugin-validation.mjs:57-78]() |
| `description` | String | **Required** | Human-readable summary (max 500 chars) [eng/external-plugin-validation.mjs:80-89]() |
| `version` | String | **Required** | Semantic version string [eng/external-plugin-validation.mjs:91-100]() |
| `source` | Object | **Required** | Location metadata. Must use `github` source type [eng/external-plugin-validation.mjs:247-285]() |
| `author` | Object | **Required** | Includes `name` and optional `url` [eng/external-plugin-validation.mjs:167-187]() |
| `keywords` | Array | **Required** | Tags for discovery (max 10 entries) [eng/external-plugin-validation.mjs:102-142]() |
| `license` | String | **Required*** | Required for public submissions [eng/external-plugin-validation.mjs:21-22]() |

Sources: [plugins/external.json:1-213](), [eng/external-plugin-validation.mjs:7-24]()

## External Plugin Intake and Quality Gates

The repository uses an automated intake system to process external plugin submissions via GitHub Issues.

### Intake Process
When a contributor submits an issue using the "External Plugin" template, the `eng/external-plugin-intake.mjs` script parses the issue body [eng/external-plugin-intake.mjs:82-96](). It validates the submission against a checklist, ensuring the repository is public and the reference (ref/sha) is immutable [eng/external-plugin-intake.mjs:25-34]().

### Quality Gate Workflow
Submissions and updates to `external.json` trigger the `External Plugin PR Quality Gates` workflow [.github/workflows/external-plugin-pr-quality-gates.yml:1-8]().

```mermaid
graph TD
    PR["Pull Request to external.json"]
    Detect["detect-changed-plugins<br/>(github-script)"]
    Gates["run-quality-gates<br/>(eng/external-plugin-pr-quality-gates.mjs)"]
    Vally["@microsoft/vally<br/>(runLint)"]
    Check["contributor-check.yml<br/>(Agent Governance Toolkit)"]
    
    PR --> Detect
    Detect --> Gates
    Gates --> Vally
    PR --> Check
    
    subgraph "Validation Logic"
        Vally -->|"Validate SKILL.md"| PassFail["Pass/Fail Result"]
        Check -->|"Risk Assessment"| RiskResult["High/Med/Low Risk"]
    end
```
**Diagram: External Plugin Quality Assurance Pipeline**

**Key Quality Checks:**
1.  **Immutability:** Ensures `source.ref` or `source.sha` is provided to prevent supply chain attacks [eng/external-plugin-quality-gates.mjs:79-98]().
2.  **Linting:** Uses `@microsoft/vally` to lint the external repository's skills and agents [eng/external-plugin-quality-gates.mjs:204-240]().
3.  **Canvas Validation:** If the plugin contains the `canvas` keyword, it verifies the existence of `assets/preview.png` [eng/external-plugin-quality-gates.mjs:73-77]().
4.  **Contributor Reputation:** Runs `contributor_check.py` and `credential_audit.py` from the Microsoft Agent Governance Toolkit to assess risk [.github/workflows/contributor-check.yml:32-41]().

Sources: [eng/external-plugin-quality-gates.mjs:1-107](), [.github/workflows/contributor-check.yml:1-185](), [eng/external-plugin-intake.mjs:1-63]()

## Build and Merge Process

External plugins are merged into the final marketplace manifest by the build system.

```mermaid
sequenceDiagram
    participant Build as npm run build
    participant ExtVal as eng/external-plugin-validation.mjs
    participant GenMarket as generate-marketplace.mjs
    participant Marketplace as marketplace.json
    
    Build->>ExtVal: readExternalPlugins()
    ExtVal-->>Build: Array of Validated Plugins
    Build->>GenMarket: Merge with Local Plugins
    GenMarket->>Marketplace: Write .github/plugin/marketplace.json
```
**Diagram: Marketplace Merge Sequence**

### Implementation Details
- **Validation Policy:** The system applies different policies for internal vs. public submissions. Public submissions require a license and immutable locators [eng/external-plugin-validation.mjs:16-24]().
- **Path Resolution:** The system searches for `plugin.json` in multiple candidate locations within the external repo: `.github/plugin/plugin.json`, `.plugin/plugin.json`, or the root `plugin.json` [eng/external-plugin-validation.mjs:27-31]().
- **Marketplace Generation:** The `generate-marketplace.mjs` script (referenced in build scripts) combines these external entries with local plugins found in the `plugins/` directory to create the discovery endpoint used by the GitHub Copilot CLI and VS Code.

Sources: [eng/external-plugin-validation.mjs:27-51](), [eng/external-plugin-intake.mjs:59-63](), [.github/plugin/marketplace.json:1-171]()

## Example External Entries

The `plugins/external.json` file serves as the registry for production-ready external plugins.

| Plugin Name | Provider | Source Repo |
|:---|:---|:---|
| `agent-council` | Parth Sangani | `Avyayalaya/agent-council` [plugins/external.json:3-28]() |
| `azure` | Microsoft | `microsoft/azure-skills` [plugins/external.json:57-80]() |
| `datadog` | Datadog | `datadog-labs/copilot-plugin` [plugins/external.json:185-207]() |
| `chrome-devtools-plugin` | Google | `ChromeDevTools/chrome-devtools-mcp` [plugins/external.json:82-105]() |

Sources: [plugins/external.json:1-213]()

---

# Page: Creating and Publishing Plugins

# Creating and Publishing Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/external-plugin.yml](.github/ISSUE_TEMPLATE/external-plugin.yml)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/check-line-endings.yml](.github/workflows/check-line-endings.yml)
- [.github/workflows/check-plugin-structure.yml](.github/workflows/check-plugin-structure.yml)
- [.github/workflows/codespell.yml](.github/workflows/codespell.yml)
- [.github/workflows/contributor-check.yml](.github/workflows/contributor-check.yml)
- [.github/workflows/contributors.yml](.github/workflows/contributors.yml)
- [.github/workflows/deploy-website.yml](.github/workflows/deploy-website.yml)
- [.github/workflows/external-plugin-approval-command.yml](.github/workflows/external-plugin-approval-command.yml)
- [.github/workflows/external-plugin-command-router.yml](.github/workflows/external-plugin-command-router.yml)
- [.github/workflows/external-plugin-intake.yml](.github/workflows/external-plugin-intake.yml)
- [.github/workflows/external-plugin-pr-quality-gates.yml](.github/workflows/external-plugin-pr-quality-gates.yml)
- [.github/workflows/external-plugin-rereview-command.yml](.github/workflows/external-plugin-rereview-command.yml)
- [.github/workflows/external-plugin-rereview.yml](.github/workflows/external-plugin-rereview.yml)
- [.github/workflows/label-pr-intent.yml](.github/workflows/label-pr-intent.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/setup-labels.yml](.github/workflows/setup-labels.yml)
- [.github/workflows/validate-agentic-workflows-pr.yml](.github/workflows/validate-agentic-workflows-pr.yml)
- [.github/workflows/validate-canvas-extensions.yml](.github/workflows/validate-canvas-extensions.yml)
- [.github/workflows/validate-readme.yml](.github/workflows/validate-readme.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [eng/README.md](eng/README.md)
- [eng/add-missing-contributors.mjs](eng/add-missing-contributors.mjs)
- [eng/constants.mjs](eng/constants.mjs)
- [eng/contributor-report.mjs](eng/contributor-report.mjs)
- [eng/external-plugin-intake-state.mjs](eng/external-plugin-intake-state.mjs)
- [eng/external-plugin-intake.mjs](eng/external-plugin-intake.mjs)
- [eng/external-plugin-pr-quality-gates.mjs](eng/external-plugin-pr-quality-gates.mjs)
- [eng/external-plugin-quality-gates.mjs](eng/external-plugin-quality-gates.mjs)
- [eng/external-plugin-quality-gates.test.mjs](eng/external-plugin-quality-gates.test.mjs)
- [eng/external-plugin-validation.mjs](eng/external-plugin-validation.mjs)
- [eng/generate-marketplace.mjs](eng/generate-marketplace.mjs)
- [eng/generate-website-data.mjs](eng/generate-website-data.mjs)
- [eng/update-readme.mjs](eng/update-readme.mjs)
- [eng/utils/graceful-shutdown.mjs](eng/utils/graceful-shutdown.mjs)
- [eng/validate-plugins.mjs](eng/validate-plugins.mjs)
- [eng/yaml-parser.mjs](eng/yaml-parser.mjs)
- [extensions/external.json](extensions/external.json)
- [website/scripts/a11y-audit.mjs](website/scripts/a11y-audit.mjs)
- [website/src/pages/extension/[id].astro](website/src/pages/extension/[id].astro)
- [website/src/pages/extensions.astro](website/src/pages/extensions.astro)
- [website/src/scripts/pages/card-render.ts](website/src/scripts/pages/card-render.ts)
- [website/src/scripts/pages/extensions-render.ts](website/src/scripts/pages/extensions-render.ts)
- [website/src/scripts/pages/extensions.ts](website/src/scripts/pages/extensions.ts)

</details>



This document covers the process of creating, validating, and publishing plugins for the Awesome GitHub Copilot repository. It focuses on the practical workflow for plugin authors, from scaffolding a new plugin to submitting it for inclusion in the marketplace registry.

For information about plugin architecture and the marketplace format, see [Plugin Architecture and Marketplace](#8.1). For details on the plugin.json manifest structure, see [Plugin Manifest Format](#8.2). For referencing externally-hosted plugins, see [External Plugins Integration](#8.3).

---

## Plugin Creation Workflow

Plugins in this repository follow a declarative model where content is defined in `plugin.json` and source files live in top-level directories (`agents/`, `skills/`, `commands/`). The build system materializes these references into the plugin structure.

### Development to Marketplace Data Flow
The following diagram illustrates how natural language definitions in Markdown files are associated with the build system entities that generate the final marketplace.

```mermaid
graph TB
    subgraph "Natural Language Space (Source)"
        A_MD["*.agent.md files"]
        S_MD["skills/*/SKILL.md files"]
        P_JSON["plugins/*/plugin.json"]
    end

    subgraph "Code Entity Space (Build System)"
        Create["npm run plugin:create"]
        Validate["npm run plugin:validate<br/>(eng/validate-plugins.mjs)"]
        Generate["npm run build<br/>(eng/generate-marketplace.mjs)"]
        Parser["yaml-parser.mjs<br/>(parseFrontmatter)"]
    end

    subgraph "Distribution Space (Artifacts)"
        MJ[".github/plugin/marketplace.json"]
        SiteData["website/public/data/plugins.json"]
    end

    A_MD --> Parser
    S_MD --> Parser
    Parser --> Validate
    P_JSON --> Validate
    Validate --> Generate
    Generate --> MJ
    Generate --> SiteData
```
Sources: [AGENTS.md:120-129](), [eng/generate-marketplace.mjs:1-20](), [eng/yaml-parser.mjs:1-10]()

---

## Scaffolding a New Plugin

The `plugin:create` npm script generates the required directory structure and boilerplate files.

### Command Syntax

```bash
npm run plugin:create -- --name <plugin-id>
```
[AGENTS.md:46]()

### Generated Structure

```
plugins/<plugin-id>/
├── .github/
│   └── plugin/
│       └── plugin.json    # Plugin manifest (Claude Code spec)
└── README.md              # Plugin documentation
```
[AGENTS.md:120-123]()

**Key Points:**
- Plugin folder name must match the `name` field in `plugin.json` [AGENTS.md:123]().
- Use lowercase with hyphens (e.g., `my-plugin-name`) [AGENTS.md:123]().
- The `.github/plugin/` nested structure is required for marketplace compatibility [AGENTS.md:122]().

Sources: [CONTRIBUTING.md:141-148](), [AGENTS.md:46](), [AGENTS.md:120-129]()

---

## Plugin Manifest Definition

The `plugin.json` file defines plugin metadata and declaratively references content from top-level directories.

### Required Fields

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Plugin identifier (must match folder name) [AGENTS.md:123]() |
| `description` | string | Human-readable plugin description [AGENTS.md:124]() |
| `version` | string | Semantic version (e.g., "1.0.0") [AGENTS.md:125]() |

### Content Declaration

Content is specified using arrays that reference source files. These paths are relative to the repository root during development but are materialized into the plugin structure by CI [AGENTS.md:126]().

| Field | Type | References |
|-------|------|------------|
| `agents` | string[] | Paths to `.agent.md` files in `agents/` |
| `commands` | string[] | Paths to command files in `commands/` |
| `skills` | string[] | Paths to skill folders in `skills/` |

**Important:** Instructions are **not** part of plugins—they are standalone resources that apply automatically based on file patterns [AGENTS.md:68-72]().

Sources: [AGENTS.md:120-129](), [eng/generate-website-data.mjs:208-226]()

---

## Content Reference Resolution

The build system maps local paths defined in `plugin.json` to the actual source entities during the marketplace generation process.

```mermaid
graph LR
    subgraph "plugin.json"
        P_Agents["'agents': ['./agents/x.agent.md']"]
        P_Skills["'skills': ['./skills/y/']"]
    end

    subgraph "eng/yaml-parser.mjs"
        PFM["parseFrontmatter()"]
        PSM["parseSkillMetadata()"]
    end

    subgraph "eng/generate-marketplace.mjs"
        GMP["generateMarketplace()"]
    end

    P_Agents --> PFM
    P_Skills --> PSM
    PFM --> GMP
    PSM --> GMP
    GMP --> Final["marketplace.json"]
```
Sources: [eng/yaml-parser.mjs:24-27](), [eng/generate-marketplace.mjs:36-40]()

---

## Validation Process

### Local Validation

```bash
# Validate plugin structure and references
npm run plugin:validate
```
[AGENTS.md:40]()

This script, powered by `eng/validate-plugins.mjs`, performs:
1.  **JSON Schema Validation** — Ensures `plugin.json` has required fields [eng/external-plugin-validation.mjs:57-69]().
2.  **Path Resolution** — Verifies all referenced files exist in top-level directories.
3.  **Frontmatter Checks** — Validates referenced agents/skills have proper metadata using `parseFrontmatter` [eng/yaml-parser.mjs:24]().
4.  **External Validation** — For plugins in `external.json`, verifies public GitHub repository status and immutable refs [eng/external-plugin-intake.mjs:25-34]().

### Validation Rules for External Submissions

| Check | Requirement |
|-------|-------------|
| Public Repo | The plugin must live in a public GitHub repository [eng/external-plugin-intake.mjs:26](). |
| Immutable Ref | Must use a release tag or 40-character commit SHA, not a branch [eng/external-plugin-intake.mjs:28-31](). |
| No Duplicates | The plugin must not already exist in the marketplace [eng/external-plugin-intake.mjs:33](). |

Sources: [AGENTS.md:40](), [eng/external-plugin-validation.mjs:57-133](), [eng/external-plugin-intake.mjs:21-34]()

---

## Build and Marketplace Generation

The `npm run build` command regenerates derived artifacts including the plugin marketplace.

### Build Orchestration
The build process involves several scripts defined in `package.json`:
1. `npm run build` executes `node eng/generate-marketplace.mjs` and `node eng/update-readme.mjs` [package.json:28]().
2. `eng/materialize-plugins.mjs` is used during CI to prepare the distribution structure [publish.yml:45]().

### Generated marketplace.json Structure
The `generateMarketplace` function [eng/generate-marketplace.mjs:36]() aggregates local and external plugins into a single registry.

```json
{
  "name": "awesome-copilot",
  "plugins": [
    {
      "name": "plugin-id",
      "source": "plugin-id",
      "description": "...",
      "version": "1.0.0"
    }
  ]
}
```
Sources: [eng/generate-marketplace.mjs:36-120](), [publish.yml:44-49]()

---

## Submission Workflow

### Pre-Submission Checklist

Before submitting a plugin PR:

1.  **Run validation**
    ```bash
    npm run plugin:validate
    ```
2.  **Regenerate documentation and marketplace**
    ```bash
    npm run build
    ```
3.  **Fix line endings** (required)
    ```bash
    bash eng/fix-line-endings.sh
    ```
    [publish.yml:51]()
4.  **Verify artifacts**
    - Check that your plugin appears in `.github/plugin/marketplace.json`.
    - Ensure `README.md` updates reflect your changes [validate-readme.yml:41-42]().

### Pull Request Requirements
- **Branch Target**: All PRs must target the `main` branch for contributions [pull_request_template.md:10]().
- **CI Enforcement**: The `validate-readme.yml` workflow will fail if `npm start` (which runs the build) produces changes that were not committed by the author [validate-readme.yml:88-91]().
- **Quality Gates**: External plugins undergo additional automated checks via `eng/external-plugin-pr-quality-gates.mjs` [external-plugin-pr-quality-gates.yml:106]().

Sources: [pull_request_template.md:1-10](), [validate-readme.yml:41-91](), [external-plugin-pr-quality-gates.yml:101-112]()

---

## Adding External Plugins

External plugins are listed in `plugins/external.json` and merged into the global marketplace.

### External Intake Process
Submissions are handled via GitHub Issues using the `external-plugin-submission` marker [eng/external-plugin-intake.mjs:9](). The intake script parses issue form sections such as:
- **Plugin name** [eng/external-plugin-intake.mjs:37]()
- **GitHub repository** [eng/external-plugin-intake.mjs:39]()
- **Ref to review** (Immutable tag or SHA) [eng/external-plugin-intake.mjs:41-42]()

### Quality Gates for External Plugins
The `eng/external-plugin-quality-gates.mjs` script performs "smoke tests" by:
1. Cloning the submission repository [eng/external-plugin-quality-gates.mjs:113]().
2. Locating the `plugin.json` manifest [eng/external-plugin-quality-gates.mjs:164]().
3. Running `vally` linting on the plugin content [eng/external-plugin-quality-gates.mjs:204]().

Sources: [eng/external-plugin-intake.mjs:9-51](), [eng/external-plugin-quality-gates.mjs:113-240]()

---

## Marketplace Installation

Once published, plugins are discoverable via the GitHub Copilot CLI and VS Code.

**Copilot CLI Usage:**
```bash
copilot plugin install <plugin-name>@awesome-copilot
```
[constants.mjs:48]()

**VS Code Usage:**
- Search for `@agentPlugins` in the Extensions view [constants.mjs:51]().
- Run the `Chat: Plugins` command from the Command Palette [constants.mjs:52]().

Sources: [constants.mjs:38-52]()

---

# Page: Advanced Multi-Agent Patterns

# Advanced Multi-Agent Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/gem-browser-tester.agent.md](agents/gem-browser-tester.agent.md)
- [agents/gem-devops.agent.md](agents/gem-devops.agent.md)
- [agents/gem-documentation-writer.agent.md](agents/gem-documentation-writer.agent.md)
- [agents/gem-implementer.agent.md](agents/gem-implementer.agent.md)
- [agents/gem-orchestrator.agent.md](agents/gem-orchestrator.agent.md)
- [agents/gem-planner.agent.md](agents/gem-planner.agent.md)
- [agents/gem-researcher.agent.md](agents/gem-researcher.agent.md)
- [agents/gem-reviewer.agent.md](agents/gem-reviewer.agent.md)
- [agents/workshop-ta.agent.md](agents/workshop-ta.agent.md)
- [extensions/signals-dashboard/.github/plugin/plugin.json](extensions/signals-dashboard/.github/plugin/plugin.json)
- [extensions/signals-dashboard/assets/preview.png](extensions/signals-dashboard/assets/preview.png)
- [extensions/signals-dashboard/extension.mjs](extensions/signals-dashboard/extension.mjs)
- [plugins/gem-team/.github/plugin/plugin.json](plugins/gem-team/.github/plugin/plugin.json)
- [plugins/gem-team/README.md](plugins/gem-team/README.md)
- [plugins/the-workshop/.github/plugin/plugin.json](plugins/the-workshop/.github/plugin/plugin.json)
- [plugins/the-workshop/README.md](plugins/the-workshop/README.md)
- [skills/bench-read/SKILL.md](skills/bench-read/SKILL.md)
- [skills/desk-journal/SKILL.md](skills/desk-journal/SKILL.md)
- [skills/desk-open/SKILL.md](skills/desk-open/SKILL.md)
- [skills/signal-write/SKILL.md](skills/signal-write/SKILL.md)
- [skills/workshop-create/SKILL.md](skills/workshop-create/SKILL.md)

</details>



This page documents sophisticated multi-agent architectures for autonomous development workflows. It covers the **GEM Team system**, a coordinated multi-agent platform for spec-driven development, and **The Workshop framework**, a system for long-running AI agents coordinating through shared state and signals.

For basic agent concepts and single-agent patterns, see [Custom Agents](#2). For simpler automation patterns, see [Agentic Workflows](#6).

---

## GEM Team Architecture

The GEM Team is a self-learning multi-agent orchestration framework designed for spec-driven development and automated verification. It utilizes specialized agents with distinct roles, coordinated by a central orchestrator. For details, see [GEM Team Orchestration](#9.1).

### Agent Roster and Responsibilities

| Agent | Role | Primary Responsibilities | Key Constraints |
|-------|------|-------------------------|-----------------|
| `gem-orchestrator` | Team Lead | Phase detection, task routing, result synthesis, Phase 0 assessment | Never executes project work; only delegates [agents/gem-orchestrator.agent.md:19-24]() |
| `gem-researcher` | Research Specialist | Codebase exploration, pattern discovery, dependency mapping | Read-only; uses budget-controlled modes (scan, deep, audit) [agents/gem-researcher.agent.md:37-43]() |
| `gem-planner` | Planning Architect | DAG design, task decomposition, wave scheduling, PRD management | Never implements; creates `plan.yaml` [agents/gem-planner.agent.md:17-101]() |
| `gem-implementer` | Code Writer | TDD implementation (Red-Green-Refactor), test coverage | Surgical edits only; no adjacent fixes [agents/gem-implementer.agent.md:44-55]() |
| `gem-browser-tester` | E2E Tester | Browser automation, UI/UX validation, accessibility audits | Uses cached a11y results via DOM hashing [agents/gem-browser-tester.agent.md:60-64]() |
| `gem-devops` | Infrastructure | CI/CD, container management, idempotent deployments | Requires approval for production/security tasks [agents/gem-devops.agent.md:48-54]() |
| `gem-reviewer` | Security Gatekeeper | OWASP audits, PRD compliance, wave-scope integration checks | Critical issues block completion [agents/gem-reviewer.agent.md:67-70]() |
| `gem-documentation-writer` | Technical Writer | Documentation, diagrams, `AGENTS.md` and context envelope updates | References source lines for all factual claims [agents/gem-documentation-writer.agent.md:44-68]() |
| `gem-debugger` | Debugging Specialist | Root-cause analysis, stack trace diagnosis, error reproduction | Diagnoses for Wave N; consumed by implementer in Wave N+1 [agents/gem-planner.agent.md:97-98]() |

**Sources:** [agents/gem-orchestrator.agent.md:30-47](), [agents/gem-planner.agent.md:17-101](), [agents/gem-researcher.agent.md:13-67](), [agents/gem-implementer.agent.md:13-64](), [agents/gem-browser-tester.agent.md:13-68](), [agents/gem-devops.agent.md:13-65](), [agents/gem-reviewer.agent.md:13-97](), [agents/gem-documentation-writer.agent.md:13-77](), [plugins/gem-team/.github/plugin/plugin.json:7-24]()

### System Architecture Diagram

This diagram bridges the Natural Language orchestration logic to the specific code entities and files that manage the GEM Team state.

```mermaid
graph TB
    User["User Request"]
    
    Orchestrator["gem-orchestrator.agent.md<br/>━━━━━━━<br/>orchestration_work<br/>Phase 0 Assessment"]
    
    subgraph Execution_Context["Natural Language to Code Entity Bridge"]
        PlanYAML["docs/plan/{plan_id}/plan.yaml<br/>━━━━━━━<br/>Task DAG<br/>wave_1_count<br/>risk_score"]
        PRDYAML["docs/PRD.yaml<br/>━━━━━━━<br/>EARS requirements<br/>decisions<br/>acceptance_criteria"]
        ContextEnvelope["context_envelope.json<br/>━━━━━━━<br/>research_digest<br/>reuse_notes<br/>architecture_snapshot"]
    end

    subgraph Agents["Specialized Subagents"]
        Planner["gem-planner.agent.md<br/>━━━━━━━<br/>Synthesize DAG<br/>Assign waves"]
        Researcher["gem-researcher.agent.md<br/>━━━━━━━<br/>exploration_mode<br/>semantic_search"]
        Implementer["gem-implementer.agent.md<br/>━━━━━━━<br/>TDD Cycle<br/>Surgical edits"]
        Reviewer["gem-reviewer.agent.md<br/>━━━━━━━<br/>Plan Review<br/>Wave Review"]
    end
    
    User --> Orchestrator
    Orchestrator -->|"Phase 0: Init & Clarify"| Orchestrator
    Orchestrator -->|"Phase 2: Planning"| Planner
    Planner -->|"Research"| Researcher
    Planner -->|"Write"| PlanYAML
    Planner -->|"Write"| PRDYAML
    Planner -->|"Update"| ContextEnvelope
    
    Orchestrator -->|"Phase 3: Execution"| Implementer
    Implementer -->|"Read"| PlanYAML
    Implementer -->|"Read"| ContextEnvelope
    
    Orchestrator -->|"Validation"| Reviewer
    Reviewer -->|"Check"| PlanYAML
    Reviewer -->|"Verify"| PRDYAML
```

**Sources:** [agents/gem-orchestrator.agent.md:17-152](), [agents/gem-planner.agent.md:130-262](), [agents/gem-documentation-writer.agent.md:100-126]()

---

## Phase-Based Workflow Execution

The orchestrator manages execution through a strictly defined phase sequence, using the `runSubagent` mechanism for delegation. For details, see [Phase-Based Workflow Execution](#9.2).

1.  **Phase 0: Init & Clarify**: Non-delegable assessment. Detects intent, generates `plan_id`, and evaluates complexity [agents/gem-orchestrator.agent.md:66-90]().
2.  **Phase 1: Route**: Determines if the task is a new plan or a continuation [agents/gem-orchestrator.agent.md:91-98]().
3.  **Phase 2: Planning**: For MEDIUM/HIGH complexity, delegates to `gem-planner`. Validates the plan using `gem-reviewer` and `gem-critic` [agents/gem-orchestrator.agent.md:99-115]().
4.  **Phase 3: Delegated Execution**: Executes the wave loop. Reads the `context_envelope.json` once as canonical context [agents/gem-orchestrator.agent.md:116-152]().
5.  **Phase 4: Summary**: Synthesizes results and presents the final status [agents/gem-orchestrator.agent.md:152]().

**Sources:** [agents/gem-orchestrator.agent.md:58-152]()

---

## Task Planning and DAG Architecture

GEM Team utilizes a Directed Acyclic Graph (DAG) for task execution, enabling parallel processing of independent tasks. For details, see [Task Planning and DAG Architecture](#9.3).

*   **Wave Scheduling**: Tasks with no dependencies are assigned to Wave 1. Subsequent tasks are assigned to `dep.wave + 1` [agents/gem-planner.agent.md:90]().
*   **Contracts**: Every dependency edge between tasks must have an explicitly defined data/API contract to prevent integration mismatches [agents/gem-reviewer.agent.md:65]().
*   **Backpressure**: Reviewers assign risk scores; if a score is HIGH+, it blocks the wave completion [agents/gem-reviewer.agent.md:91]().

**Sources:** [agents/gem-planner.agent.md:130-165](), [agents/gem-reviewer.agent.md:48-70]()

---

## Ralph Loop Pattern

The Ralph Loop is an autonomous development pattern where agents iterate with fresh context per session, persisting state on disk. For details, see [Ralph Loop Pattern](#9.4).

*   **Fresh Context**: Each iteration starts from zero to avoid context bloat.
*   **Disk-Based State**: Progress is tracked in an implementation plan on disk.
*   **Two-Mode Operation**: `PLANNING` mode for gap analysis and `BUILDING` mode for implementation.

**Sources:** [plugins/gem-team/README.md:129-150]()

---

## The Workshop Multi-Agent Framework

The Workshop is a framework for coordinating long-running AI agents (Desks) that share a workspace. Unlike one-shot subagents, Desks are peers with persistent history. For details, see [The Workshop Multi-Agent Framework](#9.5).

### Desk Coordination and Signals

Desks communicate through **Signals**—machine-readable JSON files that track state changes and escalations.

| Signal Type | Subtype | Purpose |
|-------------|---------|---------|
| `escalation` | `hands-up` | Two desks disagree and need operator intervention [skills/signal-write/SKILL.md:20-23]() |
| `escalation` | `blocked` | Desk cannot proceed without input or access [skills/signal-write/SKILL.md:25-28]() |
| `execution` | `done` | Work is complete and ready for review [skills/signal-write/SKILL.md:29-31]() |
| `partnership` | `partnership` | The Workshop TA reporting coordination quality [skills/signal-write/SKILL.md:36-43]() |

### The Workshop TA and Dashboard

The **Workshop TA** acts as the room coordinator, routing work to desks and managing the shared "Bench" [agents/workshop-ta.agent.md:8-15](). The system includes a **Signals Dashboard** (Canvas Extension) that provides a live view of desk statuses.

```mermaid
graph LR
    subgraph Workshop_State["The Workshop (Shared Bench)"]
        Journal["journal.md<br/>━━━━━━━<br/>Persistent memory"]
        Signals[".signals/*.json<br/>━━━━━━━<br/>Status markers"]
        Cairn["CAIRN.md<br/>━━━━━━━<br/>Operating disposition"]
    end

    subgraph Extension_Logic["signals-dashboard/extension.mjs"]
        Server["createServer()<br/>━━━━━━━<br/>Dashboard API"]
        Launcher["trySpawn()<br/>━━━━━━━<br/>Desk session launcher"]
        Stash["withStashLock()<br/>━━━━━━━<br/>Mutation serialization"]
    end

    subgraph Roles["Workshop Agents"]
        TA["workshop-ta.agent.md<br/>━━━━━━━<br/>Room coordinator<br/>signal-write"]
        DeskA["Desk A<br/>━━━━━━━<br/>Independent peer"]
        DeskB["Desk B<br/>━━━━━━━<br/>Independent peer"]
    end

    TA -->|"Routes work"| DeskA
    TA -->|"Routes work"| DeskB
    DeskA -->|"Writes signal"| Signals
    DeskB -->|"Writes signal"| Signals
    Server -->|"Scans"| Signals
    Server -->|"Reads"| Journal
```

**Sources:** [agents/workshop-ta.agent.md:1-174](), [extensions/signals-dashboard/extension.mjs:1-150](), [skills/signal-write/SKILL.md:1-108]()

---

# Page: GEM Team Orchestration

# GEM Team Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/gem-browser-tester.agent.md](agents/gem-browser-tester.agent.md)
- [agents/gem-code-simplifier.agent.md](agents/gem-code-simplifier.agent.md)
- [agents/gem-critic.agent.md](agents/gem-critic.agent.md)
- [agents/gem-debugger.agent.md](agents/gem-debugger.agent.md)
- [agents/gem-designer-mobile.agent.md](agents/gem-designer-mobile.agent.md)
- [agents/gem-designer.agent.md](agents/gem-designer.agent.md)
- [agents/gem-devops.agent.md](agents/gem-devops.agent.md)
- [agents/gem-documentation-writer.agent.md](agents/gem-documentation-writer.agent.md)
- [agents/gem-implementer-mobile.agent.md](agents/gem-implementer-mobile.agent.md)
- [agents/gem-implementer.agent.md](agents/gem-implementer.agent.md)
- [agents/gem-mobile-tester.agent.md](agents/gem-mobile-tester.agent.md)
- [agents/gem-orchestrator.agent.md](agents/gem-orchestrator.agent.md)
- [agents/gem-planner.agent.md](agents/gem-planner.agent.md)
- [agents/gem-researcher.agent.md](agents/gem-researcher.agent.md)
- [agents/gem-reviewer.agent.md](agents/gem-reviewer.agent.md)
- [plugins/gem-team/.github/plugin/plugin.json](plugins/gem-team/.github/plugin/plugin.json)
- [plugins/gem-team/README.md](plugins/gem-team/README.md)

</details>



## Purpose and Scope

The GEM Team Orchestration system implements a multi-agent framework designed to autonomously manage software development activities. Central to this system is the `gem-orchestrator` agent, which functions as a team lead that coordinates several specialized agents, each with a focused role essential to the development lifecycle [agents/gem-orchestrator.agent.md:1-11]().

The orchestration divides the workflow into distinct phases—Assessment, Planning, Execution, and Summary—streamlining task decomposition, delegation, parallel execution, verification, and continuous learning [agents/gem-orchestrator.agent.md:58-65](). This approach supports complex, spec-driven development with robust error handling, knowledge management, and compliance enforcement.

## System Architecture

### Agent Roles and Responsibilities

The GEM Team is composed of a collection of specialized agents, each designed to handle specific subdomains of the software development workflow. This clear separation of concerns ensures modularity, facilitates parallel work, and guarantees high-quality outputs by leveraging domain expertise encoded in each agent.

| Agent Name | Role Name | Primary Responsibilities | Reference File |
| :--- | :--- | :--- | :--- |
| `gem-orchestrator` | Orchestrator | Team lead; Phase 0 Assessment, routing, results synthesis. | [agents/gem-orchestrator.agent.md:1-9]() |
| `gem-researcher` | Researcher | Codebase exploration, patterns and dependencies discovery. | [agents/gem-researcher.agent.md:1-9]() |
| `gem-planner` | Planner | DAG-based task decomposition, wave scheduling, risk analysis. | [agents/gem-planner.agent.md:1-9]() |
| `gem-implementer` | Implementer | TDD-driven coding (Red-Green-Refactor), feature implementation. | [agents/gem-implementer.agent.md:1-9]() |
| `gem-browser-tester` | Browser Tester | E2E browser testing, UI/UX validation, visual regression. | [agents/gem-browser-tester.agent.md:1-9]() |
| `gem-devops` | DevOps | Infrastructure deployment, CI/CD, container management. | [agents/gem-devops.agent.md:1-9]() |
| `gem-reviewer` | Reviewer | Security auditing, code reviews, PRD compliance verification. | [agents/gem-reviewer.agent.md:1-9]() |
| `gem-documentation-writer` | Doc Writer | Technical docs, diagrams, walkthroughs, `AGENTS.md` parity. | [agents/gem-documentation-writer.agent.md:1-9]() |
| `gem-debugger` | Debugger | Root-cause analysis, stack trace diagnosis, reproduction. | [agents/gem-debugger.agent.md:1-9]() |
| `gem-designer` | Designer | UI/UX layouts, themes, design systems, accessibility. | [agents/gem-designer.agent.md:1-9]() |

**Sources:** [agents/gem-orchestrator.agent.md:28-48](), [plugins/gem-team/README.md:93-103]()

### Orchestration Architecture and Data Flow

The `gem-orchestrator` acts as the central coordinator, receiving user objectives and orchestrating the multi-phase workflows by delegating tasks to subagents. State and intermediate artifacts persist on disk to enable fresh agent invocations and robust failure recovery.

#### GEM Team Agent Network Diagram
```mermaid
graph TB
    User["User Request"]
    Orch["gem-orchestrator<br/>(Team Lead)"]

    subgraph "Natural Language Space"
        Intent["User Intent & Objectives"]
        Clarify["Phase 0: Clarification Gate"]
    end

    subgraph "Code Entity Space"
        PlanFile["docs/plan/{plan_id}/plan.yaml"]
        EnvFile["docs/plan/{plan_id}/context_envelope.json"]
        PRDFile["docs/PRD.yaml"]
        AgentMD["AGENTS.md"]
    end

    User --> Intent
    Intent --> Orch
    Orch --> Clarify
    
    Orch -- "writes" --> PlanFile
    Orch -- "manages" --> EnvFile
    
    subgraph "Subagent Cluster"
        Researcher["gem-researcher"]
        Planner["gem-planner"]
        Implementer["gem-implementer"]
        Reviewer["gem-reviewer"]
    end

    Orch -- "delegates to" --> Researcher
    Orch -- "delegates to" --> Planner
    Planner -- "generates" --> PlanFile
    Planner -- "updates" --> PRDFile
    
    Orch -- "triggers wave" --> Implementer
    Implementer -- "reads" --> EnvFile
    Implementer -- "updates" --> AgentMD
    
    Reviewer -- "validates" --> PlanFile
    Reviewer -- "audits" --> PRDFile
```
**Sources:** [agents/gem-orchestrator.agent.md:17-26](), [agents/gem-planner.agent.md:101-106](), [agents/gem-documentation-writer.agent.md:60-68]()

## Orchestrator Core Responsibilities and Workflows

### Phase Detection and Workflow Progression

The orchestrator follows a strict phased workflow, never skipping or reordering phases [agents/gem-orchestrator.agent.md:17-18]().

| Phase ID | Phase Name | Description | Transition Criteria |
| :--- | :--- | :--- | :--- |
| 0 | Init & Clarify | Assess intent, load `.gem-team.yaml`, handle `plan_id`. | Ambiguity resolved → Phase 1 [agents/gem-orchestrator.agent.md:66-90]() |
| 1 | Route | Routing matrix based on `plan_id` and feedback. | Routing logic → Phase 2/3 [agents/gem-orchestrator.agent.md:91-98]() |
| 2 | Planning | Delegate to `gem-planner` for DAG creation. | Plan validated → Phase 3 [agents/gem-orchestrator.agent.md:99-115]() |
| 3 | Delegated Execution | Wave execution loop (Implement/Test/DevOps). | All tasks done → Phase 4 [agents/gem-orchestrator.agent.md:116-151]() |
| 4 | Summary & Learn | Aggregate learnings, update docs, finalize status. | Output JSON → End [agents/gem-orchestrator.agent.md:152-164]() |

### Agent Routing and Delegation Protocol

The orchestrator leverages a `runSubagent` mechanism to delegate specialized tasks to subagents with stringent parameter validation. It distinguishes between `orchestration_work` (done by lead) and `project_work` (delegated to agents) [agents/gem-orchestrator.agent.md:19-24]().

#### Execution Delegation Diagram
```mermaid
sequenceDiagram
    participant Orch as gem-orchestrator
    participant Sub as gem-implementer
    participant FS as File System
    
    Orch->>FS: Read plan.yaml (targeted grep)
    Note over Orch: Evaluate wave dependencies
    Orch->>Sub: runSubagent(task_id, context_envelope)
    activate Sub
    Sub->>FS: Read relevant_files (shortlist)
    Sub->>Sub: TDD Cycle (Red-Green-Refactor)
    Sub-->>Orch: Return JSON {status: completed}
    deactivate Sub
    Orch->>FS: Update task status in plan.yaml
```
**Sources:** [agents/gem-orchestrator.agent.md:136-151](), [agents/gem-implementer.agent.md:38-56]()

## State Management via Disk Persistence

### File-Based State Architecture

To enable fresh LLM sessions per agent invocation and robust state recovery, GEM Team persists all key state on disk in a structured directory layout [agents/gem-orchestrator.agent.md:75-77]().

*   **Plan Manifest:** `docs/plan/{plan_id}/plan.yaml` contains the task DAG, wave assignments, and risk scores [agents/gem-planner.agent.md:137-203]().
*   **Context Envelope:** `docs/plan/{plan_id}/context_envelope.json` serves as the canonical source of truth for tech stack, conventions, and research digests [agents/gem-planner.agent.md:205-215]().
*   **Product Requirements:** `docs/PRD.yaml` tracks features, decisions, and state machines using EARS syntax [agents/gem-documentation-writer.agent.md:100-126]().
*   **Agent Memory:** `AGENTS.md` stores architectural decisions and patterns to maintain code-docs parity [agents/gem-documentation-writer.agent.md:60-64]().

### Plan.yaml Specification

The `plan.yaml` file is the central coordination manifest. Key fields include:
*   `plan_id`: Unique string (e.g., `YYYYMMDD-kebab-case`) [agents/gem-orchestrator.agent.md:77]().
*   `waves`: Integer-based scheduling where `wave: 1` tasks have no dependencies [agents/gem-planner.agent.md:90]().
*   `conflicts_with`: List of task IDs that cannot run in parallel [agents/gem-orchestrator.agent.md:145]().
*   `implementation_handoff`: Boundary constraints and verification checks for agents [agents/gem-planner.agent.md:100]().

**Sources:** [agents/gem-planner.agent.md:130-203](), [agents/gem-orchestrator.agent.md:136-151]()

## Error Handling and Retry Logic

### Failure Type Taxonomy

Agents report failures using a specific `fail` enum to guide orchestrator recovery [agents/gem-orchestrator.agent.md:41-50]():

| Failure Type | Orchestrator Action |
| :--- | :--- |
| `transient` | Retry up to 3 times [agents/gem-implementer.agent.md:58]() |
| `fixable` | Correct parameters and retry |
| `needs_replan` | Re-delegate to `gem-planner` |
| `escalate` | Halt and ask user for intervention |

**Sources:** [agents/gem-orchestrator.agent.md:112-114](), [agents/gem-implementer.agent.md:57-60]()

## Specialized Agent Capabilities

### gem-researcher: Budgeted Exploration
Uses `exploration_mode` (scan, deep, audit, trace, question) to control token cost and depth [agents/gem-researcher.agent.md:37-43](). It enforces budget limits via `max_searches` and `max_files_to_read` [agents/gem-researcher.agent.md:51]().

### gem-implementer: Surgical TDD
Follows a strict Red-Green-Refactor cycle [agents/gem-implementer.agent.md:44-56](). It is prohibited from performing "adjacent fixes" to preserve reviewability and must meet all `acceptance_criteria` [agents/gem-implementer.agent.md:111-117]().

### gem-reviewer: Compliance & Security
Performs security audits against OWASP MASVS [agents/gem-reviewer.agent.md:29](). It distinguishes between `lightweight` (logic checks) and `full` (PRD coverage, data contracts) review depths [agents/gem-reviewer.agent.md:52-66]().

### gem-devops: Idempotent Deployment
Manages infrastructure with mandatory approval gates for production environments [agents/gem-devops.agent.md:48-54](). It utilizes `skills_guidelines` for Docker, K8s, and mobile deployment (EAS/Fastlane) [agents/gem-devops.agent.md:67-124]().

**Sources:** [agents/gem-researcher.agent.md:31-67](), [agents/gem-implementer.agent.md:32-64](), [agents/gem-reviewer.agent.md:34-99](), [agents/gem-devops.agent.md:33-65]()

---

# Page: Phase-Based Workflow Execution

# Phase-Based Workflow Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/gem-browser-tester.agent.md](agents/gem-browser-tester.agent.md)
- [agents/gem-devops.agent.md](agents/gem-devops.agent.md)
- [agents/gem-documentation-writer.agent.md](agents/gem-documentation-writer.agent.md)
- [agents/gem-implementer.agent.md](agents/gem-implementer.agent.md)
- [agents/gem-orchestrator.agent.md](agents/gem-orchestrator.agent.md)
- [agents/gem-planner.agent.md](agents/gem-planner.agent.md)
- [agents/gem-researcher.agent.md](agents/gem-researcher.agent.md)
- [agents/gem-reviewer.agent.md](agents/gem-reviewer.agent.md)
- [plugins/gem-team/.github/plugin/plugin.json](plugins/gem-team/.github/plugin/plugin.json)
- [plugins/gem-team/README.md](plugins/gem-team/README.md)

</details>



## Purpose and Scope

This document details the four-phase workflow execution model implemented by `gem-orchestrator` for autonomous multi-agent development. The orchestrator coordinates research, planning, implementation, and documentation through distinct phases, delegating work to specialized agents via `runSubagent`. This page focuses on phase detection logic, delegation protocols, wave-based task execution, and state transitions.

For information about the individual specialized agents that execute within these phases, see [GEM Team Orchestration](). For details on task planning and DAG architecture, see [Task Planning and DAG Architecture]().

---

## Phase Detection State Machine

The orchestrator determines which phase to execute based on the presence and state of `plan.yaml` and user feedback.

### Phase Detection Diagram

```mermaid
stateDiagram-v2
    [*] --> PhaseDetection: "User Request"
    
    PhaseDetection --> InitClarify: "Initial Request"
    InitClarify --> GeneratePlanID: "No plan_id provided"
    InitClarify --> ValidatePlanID: "plan_id provided"

    ValidatePlanID --> Phase2Routing: "plan.yaml exists"
    ValidatePlanID --> GeneratePlanID: "plan.yaml does not exist"

    GeneratePlanID --> Phase2Routing: "plan_id generated"

    Phase2Routing --> Phase3Planning: "new_task or continue_plan + feedback"
    Phase2Routing --> Phase4ExecutionLoop: "continue_plan + no feedback"
    
    Phase3Planning --> Phase4ExecutionLoop: "Plan created/adjusted"
    Phase3Planning --> EscalateToUser: "Planning failed/not replanable"

    Phase4ExecutionLoop --> Phase4ExecutionLoop: "Wave complete, more pending"
    Phase4ExecutionLoop --> Phase5PersistLearnings: "All tasks completed"
    Phase4ExecutionLoop --> EscalateToUser: "Tasks blocked"

    Phase5PersistLearnings --> Phase6Output: "Learnings persisted"
    Phase6Output --> Phase3Planning: "User feedback"
    Phase6Output --> [*]: "Workflow complete"
    
    EscalateToUser --> Phase3Planning: "User provides feedback"
```
Sources: [agents/gem-orchestrator.agent.md:63-102]()

### Detection Logic

The orchestrator implements phase detection as follows:

| Condition | Action |
|-----------|--------|
| Initial request, no `plan_id` | Generate `plan_id` (YYYYMMDD-kebab-case) → Phase 0: Init & Clarify |
| `plan_id` provided, `plan.yaml` exists | Continue plan → Phase 0: Init & Clarify |
| `plan_id` provided, `plan.yaml` does not exist | New task, generate `plan_id` → Phase 0: Init & Clarify |
| `new_task` or `continue_plan + feedback` | Phase 2: Planning |
| `continue_plan + no feedback` | Phase 3: Execution Loop |
| Plan exists + all tasks `blocked` or `completed` | Escalate to user |

Sources: [agents/gem-orchestrator.agent.md:70-98]()

---

## Phase 0: Init & Clarify

This initial phase focuses on understanding the user's intent, detecting gray areas, assessing complexity, and setting up the `plan_id`.

### Init & Clarify Workflow

```mermaid
graph TD
    UserRequest["User Request"] --> Orchestrator["gem-orchestrator"]
    Orchestrator --> Phase0["Phase 0: Init & Clarify"]
    
    Phase0 --> Assessment["Quick Assessment: Read context/error refs"]
    Assessment --> LoadConfig["Load .gem-team.yaml config"]
    LoadConfig --> IntentDetection["Detect task intent (bug-fix, docs, research, etc.)"]
    
    IntentDetection --> PlanIDCheck["Plan ID Management"]
    PlanIDCheck -->|No ID| GenerateID["Generate YYYYMMDD-kebab-case"]
    PlanIDCheck -->|ID provided| ValidatePath["Check docs/plan/{plan_id}/plan.yaml"]
    
    ValidatePath -->|Exists| ContinueMode["Mode: continue_plan"]
    ValidatePath -->|Missing| NewTaskMode["Mode: new_task"]
    
    GenerateID --> Complexity["Complexity Classification"]
    ContinueMode --> Complexity
    NewTaskMode --> Complexity
    
    Complexity -->|TRIVIAL/LOW| SkipFullClass["Intent-based default classification"]
    Complexity -->|Unknown| FullClass["Full classification (scope, uncertainty, blast radius)"]
    
    FullClass --> ClarificationGate["Clarification Gate: Ask user only if decision_blocker"]
    SkipFullClass --> ClarificationGate
    
    ClarificationGate --> Phase1Routing["Proceed to Phase 1: Route"]
```
Sources: [agents/gem-orchestrator.agent.md:66-90]()

### Key Activities

- **Intent Detection**: Explicit user intent overrides inferred signals. Common intents include `bug-fix`, `debug`, `known-fix`, and `research`. [agents/gem-orchestrator.agent.md:73-80]()
- **Plan ID Management**:
    - If no `plan_id` is provided, generate a new one using `YYYYMMDD-kebab-case`. [agents/gem-orchestrator.agent.md:77-77]()
    - If `plan_id` is provided, validate the existence of `docs/plan/{plan_id}/plan.yaml`. [agents/gem-orchestrator.agent.md:75-76]()
- **Complexity Assessment**:
    - **TRIVIAL**: Single obvious mechanical task; minimal blast radius. [agents/gem-orchestrator.agent.md:84-84]()
    - **LOW**: Small bounded task; 1–2 files; known pattern. [agents/gem-orchestrator.agent.md:85-85]()
    - **MEDIUM**: Multiple files/modules; integration or regression risk; requires durable plan. [agents/gem-orchestrator.agent.md:86-86]()
    - **HIGH**: Architecture/cross-domain change; high uncertainty; requires `gem-planner` + `gem-reviewer` + `gem-critic`. [agents/gem-orchestrator.agent.md:87-87]()
- **Clarification Gate**: Only ask user if ambiguity exists AND is a `decision_blocker`. Document assumptions for non-blocking gray areas. [agents/gem-orchestrator.agent.md:89-89]()

Sources: [agents/gem-orchestrator.agent.md:70-90]()

---

## Phase 1: Route

This phase determines the next logical step based on the task mode (`new_task` or `continue_plan`) and the presence of user feedback.

### Routing Logic

- **`continue_plan + no feedback`**: Proceeds to Phase 3 (Execution) after loading the plan. [agents/gem-orchestrator.agent.md:95-95]()
- **`continue_plan + feedback`**: Proceeds to Phase 2 (Planning) to adjust the existing plan. [agents/gem-orchestrator.agent.md:96-96]()
- **`new_task`**: Always proceeds to Phase 2: Planning. [agents/gem-orchestrator.agent.md:97-97]()

Sources: [agents/gem-orchestrator.agent.md:91-98]()

---

## Phase 2: Planning

Phase 2 delegates to `gem-planner` to synthesize findings into a DAG-based execution plan.

### Planning Workflow

```mermaid
graph TD
    Orchestrator["gem-orchestrator"] --> PlanningCheck["Complexity Check"]
    
    PlanningCheck -->|TRIVIAL/LOW| EphemeralPlan["Create minimal ephemeral plan (tasks, deps, waves)"]
    PlanningCheck -->|MEDIUM/HIGH| DelegatePlanner["Delegate to gem-planner"]
    
    DelegatePlanner --> PlannerWork["gem-planner: Discovery & Task Synthesis"]
    PlannerWork --> CreateFiles["Create plan.yaml & context_envelope.json"]
    
    CreateFiles --> Validation["Request Plan Validation"]
    Validation -->|MEDIUM| ReviewerOnly["Delegate to gem-reviewer(plan)"]
    Validation -->|HIGH| ReviewerCritic["Delegate to gem-reviewer(plan) + gem-critic(plan)"]
    
    ReviewerOnly --> EvalResult["Evaluate Result"]
    ReviewerCritic --> EvalResult
    
    EvalResult -->|Failed + replanable| Replan["Re-delegate to gem-planner"]
    EvalResult -->|Passed| Phase3Execution["Proceed to Phase 3: Execution"]
    
    Replan --> PlannerWork
```
Sources: [agents/gem-orchestrator.agent.md:101-114](), [agents/gem-planner.agent.md:55-107]()

### Wave Assignment Logic

The planner assigns waves based on task dependencies:

| Dependency State | Wave Assignment |
|-----------------|-----------------|
| No dependencies | `wave: 1` |
| Has dependencies | `wave: max(dependency_waves) + 1` |

Tasks in wave 1 execute first. Subsequent waves execute sequentially as dependencies are satisfied. [agents/gem-planner.agent.md:88-90]()

### Plan Validation Rigor

- **Lightweight (MEDIUM)**: Semantic error and logic checks, temporal paradox verification, and deterministic verification of criteria. [agents/gem-reviewer.agent.md:52-57]()
- **Full (HIGH)**: PRD coverage analysis, scope drift detection, and contract integrity checks for all task interfaces. [agents/gem-reviewer.agent.md:58-66]()

Sources: [agents/gem-orchestrator.agent.md:108-111](), [agents/gem-reviewer.agent.md:48-70]()

---

## Phase 3: Execution Loop

Phase 3 executes tasks in wave order, delegating to specialized agents based on `agent` field assignments.

### Wave-Based Execution Flow

```mermaid
graph TD
    Orchestrator["gem-orchestrator"] --> ContextSetup["Phase 3A: Read context_envelope.json once"]
    ContextSetup --> WaveLoop["Phase 3B: Wave Execution Loop"]
    
    WaveLoop --> SelectWork["Select Work: Search plan.yaml for current wave pending tasks"]
    SelectWork --> ParallelExec["Parallel Delegation (up to max_concurrent_agents)"]
    
    ParallelExec --> Subagent1["gem-implementer"]
    ParallelExec --> Subagent2["gem-browser-tester"]
    ParallelExec --> Subagent3["gem-devops"]
    
    Subagent1 --> VerifyTask["Verify Task Completion"]
    Subagent2 --> VerifyTask
    Subagent3 --> VerifyTask
    
    VerifyTask --> IntegrationCheck["Integration Check: gem-reviewer(wave)"]
    IntegrationCheck --> UpdatePlan["Update task status in plan.yaml"]
    
    UpdatePlan --> NextWave["Proceed to next wave if all current wave tasks completed"]
```
Sources: [agents/gem-orchestrator.agent.md:118-147]()

### Execution Loop Algorithm

1. **Context Setup**: Read `docs/plan/{plan_id}/context_envelope.json` once as the canonical context. [agents/gem-orchestrator.agent.md:121-121]()
2. **Select Work**: Collect tasks via targeted search/grep in `plan.yaml` for the current wave where `status: pending`. [agents/gem-orchestrator.agent.md:139-144]()
3. **Delegation**: Invoke specialized subagents based on the `available_agents` list. [agents/gem-orchestrator.agent.md:28-48]()
4. **Integration Check**: Delegate to `gem-reviewer(wave)` to ensure changed lines and immediate context meet security and quality standards. [agents/gem-reviewer.agent.md:74-95]()
5. **Iteration**: Process waves in ascending order. If a task fails and is replanable, return to planning. [agents/gem-orchestrator.agent.md:145-147]()

Sources: [agents/gem-orchestrator.agent.md:116-147]()

---

## Phase 4: Persist Learnings

This phase focuses on collecting and persisting learnings from completed tasks and updating the `context_envelope.json`.

### Persist Learnings Workflow

```mermaid
graph TD
    Orchestrator["gem-orchestrator"] --> CollectLearnings["Collect learnings from all completed tasks"]
    CollectLearnings --> UnifyLearnings["Unify & Dedup: facts, patterns, gotchas, failure_modes"]
    
    UnifyLearnings --> DelegateDocWriter["Delegate to gem-documentation-writer (update_context_envelope)"]
    
    DelegateDocWriter --> UpdateEnvelope["Update context_envelope.json: bump version & update metadata"]
    UpdateEnvelope --> UpdateAgentsMD["If conventions found: Update AGENTS.md"]
    UpdateAgentsMD --> UpdatePRD["If decisions found: Update PRD.yaml"]
    
    UpdatePRD --> Phase5Summary["Proceed to Phase 5: Summary"]
```
Sources: [agents/gem-orchestrator.agent.md:149-161]()

### Key Activities

- **Unify & Dedup**: Merge learnings from multiple agents, unifying duplicates by content. [agents/gem-orchestrator.agent.md:151-151]()
- **Update Context Envelope**: Delegate to `gem-documentation-writer` to increment `meta.version` and update `meta.last_updated` in `context_envelope.json`. [agents/gem-documentation-writer.agent.md:65-68]()
- **Knowledge Base Maintenance**:
    - Update `AGENTS.md` for new setup commands, code styles, or patterns. [agents/gem-documentation-writer.agent.md:60-64]()
    - Update `PRD.yaml` to mark features complete and log architectural decisions. [agents/gem-documentation-writer.agent.md:53-59]()

Sources: [agents/gem-orchestrator.agent.md:149-161](), [agents/gem-documentation-writer.agent.md:43-68]()

---

## Delegation Protocol and runSubagent Mechanism

All agent delegations follow a standardized protocol enforced by the orchestrator.

### Base Parameters

All delegations to subagents (modes `subagent`) include:

| Parameter | Type | Description |
|-----------|------|-------------|
| `task_id` | string | Unique task identifier from `plan.yaml` |
| `plan_id` | string | Plan identifier (YYYYMMDD-kebab-case) |
| `plan_path` | string | Full path to `plan.yaml` |
| `context_envelope_snapshot` | object | Current state of the context envelope |

Sources: [agents/gem-researcher.agent.md:4-4](), [agents/gem-planner.agent.md:4-4](), [agents/gem-implementer.agent.md:4-4](), [agents/gem-devops.agent.md:4-4](), [agents/gem-reviewer.agent.md:4-4]()

---

## Error Handling and Retry Logic

The orchestrator implements sophisticated error handling with backpressure and escalation.

### Failure Type Semantics

Agents return a `fail` enum in their JSON output to signal how the orchestrator should handle the failure.

| failure_type | Meaning | Orchestrator Action |
|--------------|---------|---------------------|
| `transient` | Temporary network/resource issue | Retry (up to 3x) [agents/gem-implementer.agent.md:58-58]() |
| `fixable` | Agent can fix with retry | Retry [agents/gem-implementer.agent.md:59-59]() |
| `needs_replan` | Plan inadequate or conflicting | Delegate to `gem-planner` [agents/gem-orchestrator.agent.md:113-113]() |
| `escalate` | Requires user decision | Escalate to user [agents/gem-orchestrator.agent.md:114-114]() |

Sources: [agents/gem-implementer.agent.md:76-76](), [agents/gem-planner.agent.md:122-122](), [agents/gem-researcher.agent.md:99-99](), [agents/gem-devops.agent.md:136-136](), [agents/gem-reviewer.agent.md:111-111]()

### Log Management

Failures are logged to the plan's log directory:
`docs/plan/{plan_id}/logs/` [agents/gem-implementer.agent.md:60-60](), [agents/gem-planner.agent.md:107-107](), [agents/gem-devops.agent.md:61-61](), [agents/gem-browser-tester.agent.md:65-65]()

---

## Delegation-First Principle

The orchestrator **never executes project work directly**. All project-related tasks are delegated to specialized agents.

### Critical Delegation Rules

1. **`orchestration_work`**: Assessment, selecting tasks, assigning agents, and updating state must be done by the orchestrator. [agents/gem-orchestrator.agent.md:19-21]()
2. **`project_work`**: All execution, research, testing, and documentation must be delegated. [agents/gem-orchestrator.agent.md:22-24]()
3. **Phase 0 Integrity**: Phase 0 is the non-delegable entry point for every interaction. [agents/gem-orchestrator.agent.md:24-24]()

Sources: [agents/gem-orchestrator.agent.md:13-26]()

---

# Page: Task Planning and DAG Architecture

# Task Planning and DAG Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/gem-browser-tester.agent.md](agents/gem-browser-tester.agent.md)
- [agents/gem-devops.agent.md](agents/gem-devops.agent.md)
- [agents/gem-documentation-writer.agent.md](agents/gem-documentation-writer.agent.md)
- [agents/gem-implementer.agent.md](agents/gem-implementer.agent.md)
- [agents/gem-orchestrator.agent.md](agents/gem-orchestrator.agent.md)
- [agents/gem-planner.agent.md](agents/gem-planner.agent.md)
- [agents/gem-researcher.agent.md](agents/gem-researcher.agent.md)
- [agents/gem-reviewer.agent.md](agents/gem-reviewer.agent.md)
- [plugins/gem-team/.github/plugin/plugin.json](plugins/gem-team/.github/plugin/plugin.json)
- [plugins/gem-team/README.md](plugins/gem-team/README.md)

</details>



## Purpose and Scope

This document describes the task planning system and Directed Acyclic Graph (DAG) architecture used by the GEM team's multi-agent orchestration. It covers the `plan.yaml` file format, DAG structure, wave-based execution model, contracts between tasks, and failure handling mechanisms with backpressure.

For information about phase detection and agent delegation, see [Phase-Based Workflow Execution](). For the overall orchestration system, see [GEM Team Orchestration]().

---

## Plan.yaml Structure

The `gem-planner` agent creates a `plan.yaml` file at `docs/plan/{plan_id}/plan.yaml` that serves as the central coordination document for all agents. This YAML file defines a DAG of atomic tasks with explicit dependencies, execution waves, and inter-task contracts.

**Sources:** [agents/gem-planner.agent.md:104-104](), [agents/gem-planner.agent.md:130-261]()

### Core Metadata

The plan header contains identification and tracking information:

| Field | Type | Description |
|-------|------|-------------|
| `plan_id` | string | Unique identifier (`YYYYMMDD-kebab-case`) |
| `objective` | string | High-level goal extracted from user request |
| `created_at` | string | ISO 8601 timestamp |
| `created_by` | string | Agent that created the plan (`gem-planner`) |
| `status` | enum | `pending` \| `approved` \| `in_progress` \| `completed` \| `failed` |
| `tldr` | string | Dense 3-5 bullet summary of the plan |

**Sources:** [agents/gem-orchestrator.agent.md:77-77](), [agents/gem-planner.agent.md:141-146]()

### Pre-Mortem and Risk Analysis

The planner performs failure scenario analysis for complex plans to identify potential blockers before execution:

```yaml
# PLAN-LEVEL METRICS
metrics:
  wave_count: number
  task_count: number
  risk_score: 0.0-1.0

# PRE-MORTEM (Required for MEDIUM/HIGH complexity)
pre_mortem:
  risk_level: low | medium | high | critical
  failure_scenarios:
    - scenario: "Database migration fails mid-execution"
      mitigation: "Use transactional DDL with rollback capability"
```

**Sources:** [agents/gem-planner.agent.md:153-162]()

### Implementation Specification

The plan includes architectural guidance that describes **how** new code should be structured, ensuring consistency across different execution agents:

```yaml
implementation_specification:
  architecture_summary: "Layered architecture: controllers call services"
  affected_areas: ["src/api", "src/services"]
  conventions: ["Use functional programming patterns", "Strict typing"]
  constraints: ["No external libraries", "Max 200 lines per file"]
```

**Sources:** [agents/gem-planner.agent.md:164-173]()

---

## DAG Architecture

### Task Graph Representation

The plan represents work as a Directed Acyclic Graph where nodes are individual tasks and edges represent strict dependencies. The `gem-planner` is responsible for decomposing the objective into atomic, high-cohesion tasks.

**DAG Visualization: Code Entity Space**

This diagram maps the planning logic to specific agent files and the generated plan artifact.

```mermaid
graph TD
    subgraph "Planning Phase (gem-planner.agent.md)"
        P["gem-planner"] -->|"generates"| PY["docs/plan/{plan_id}/plan.yaml"]
        P -->|"generates"| CE["docs/plan/{plan_id}/context_envelope.json"]
    end

    subgraph "DAG Structure in plan.yaml"
        PY --> T1["Task 1: wave 1"]
        PY --> T2["Task 2: wave 1"]
        T1 --> T3["Task 3: wave 2"]
        T2 --> T3
        T3 --> T4["Task 4: wave 3"]
    end

    subgraph "Execution Phase (gem-orchestrator.agent.md)"
        ORCH["gem-orchestrator"] -->|"reads"| PY
        ORCH -->|"dispatches"| AG["Subagents (gem-implementer, etc.)"]
    end
```
**Sources:** [agents/gem-planner.agent.md:89-90](), [agents/gem-planner.agent.md:104-106](), [agents/gem-orchestrator.agent.md:138-145]()

### Task Definition Schema

Each task in the `tasks` array contains metadata for autonomous execution. The planner assigns waves based on the formula: `wave = max(dependency.wave) + 1`.

```yaml
tasks:
  - id: "task-001"
    title: "Implement Auth Service"
    agent: "gem-implementer"
    wave: 1
    status: pending
    dependencies: []
    implementation_handoff:
      ac: ["Must support JWT", "Must use bcrypt"]
      context_files: ["src/auth/service.ts"]
    verification:
      test_command: "npm test src/auth"
```

**Sources:** [agents/gem-planner.agent.md:90-90](), [agents/gem-planner.agent.md:191-220]()

---

## Wave-Based Execution and Backpressure

### Orchestrator Execution Loop

The `gem-orchestrator` manages the execution of the DAG using a wave-based loop. It enforces **backpressure** by stopping execution if a task fails and cannot be recovered, preventing "cascading failures" where dependent tasks attempt to build on broken foundations.

**Orchestrator Logic (Phase 3B):**
1. **Selection**: Collect tasks with `wave: N` and `status: pending`.
2. **Conflict Check**: Prevent parallel execution of tasks listed in `conflicts_with`.
3. **Dispatch**: Delegate to `available_agents` (default concurrency: 2).
4. **Validation**: If a task fails, check `failure_type`.
   - `transient`: Retry 3x.
   - `needs_replan`: Trigger replan via `gem-planner`.
   - `escalate`: Pause wave and ask user.

**Sources:** [agents/gem-orchestrator.agent.md:123-146](), [agents/gem-orchestrator.agent.md:155-159]()

### Natural Language to Code Entity Mapping

This diagram shows how natural language task concepts translate into specific code-level statuses and agent roles.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Req["'Fix the login bug'"]
        Wave["'First research, then fix'"]
        Fail["'It didn't work'"]
    end

    subgraph "Code Entity Space"
        Req -->|"Phase 0 Assessment"| ORCH["gem-orchestrator.agent.md"]
        ORCH -->|"Complexity=LOW"| PLAN["ephemeral plan"]
        Wave -->|"DAG Wave Assignment"| DAG["plan.yaml: wave: 1, wave: 2"]
        Fail -->|"Status Update"| STAT["status: failed"]
        Fail -->|"Failure Mode"| FM["fail: transient | fixable | needs_replan"]
    end
```
**Sources:** [agents/gem-orchestrator.agent.md:101-104](), [agents/gem-orchestrator.agent.md:143-145](), [agents/gem-planner.agent.md:198-198]()

---

## Contracts and Handoffs

### Inter-Agent Contracts

To ensure that Wave N+1 agents have what they need from Wave N, the planner defines explicit contracts.

*   **Implementation Handoff**: Populated for ALL tasks. It exposes only task-relevant context and boundary constraints.
*   **Debugger Diagnosis**: For bug-fix tasks, `gem-debugger` (Wave 1) produces a diagnosis that is explicitly consumed by `gem-implementer` (Wave 2) via the `debugger_diagnosis` field in the plan.

**Sources:** [agents/gem-planner.agent.md:97-100](), [agents/gem-orchestrator.agent.md:103-103]()

### Contract Structure

```yaml
# In plan.yaml
tasks:
  - id: "task-002"
    agent: "gem-implementer"
    dependencies: ["task-001"]
    contract:
      input_from: "task-001"
      expected_artifact: "diagnosis_report.md"
      interface: "Standard error codes defined in task-001"
```

**Sources:** [agents/gem-planner.agent.md:188-190]()

---

## Error Handling and Recovery

The architecture uses a structured error reporting system to communicate between subagents and the orchestrator.

| Status | Fail Type | Action |
| :--- | :--- | :--- |
| `failed` | `transient` | Orchestrator retries 3x. |
| `needs_revision` | `fixable` | Subagent identifies what is missing; Orchestrator provides it. |
| `failed` | `needs_replan` | Orchestrator stops Wave execution and calls `gem-planner`. |
| `failed` | `escalate` | Orchestrator stops and prompts the user. |

**Sources:** [agents/gem-orchestrator.agent.md:155-159](), [agents/gem-implementer.agent.md:73-76](), [agents/gem-reviewer.agent.md:108-111]()

### Failure Logging
All agents are required to log failures to `docs/plan/{plan_id}/logs/` to provide a durable audit trail for the `gem-planner` during replanning phases.

**Sources:** [agents/gem-implementer.agent.md:60-60](), [agents/gem-planner.agent.md:107-107](), [agents/gem-browser-tester.agent.md:65-65]()

---

# Page: Ralph Loop Pattern

# Ralph Loop Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbook/README.md](cookbook/README.md)
- [cookbook/copilot-sdk/README.md](cookbook/copilot-sdk/README.md)
- [cookbook/copilot-sdk/dotnet/accessibility-report.md](cookbook/copilot-sdk/dotnet/accessibility-report.md)
- [cookbook/copilot-sdk/dotnet/error-handling.md](cookbook/copilot-sdk/dotnet/error-handling.md)
- [cookbook/copilot-sdk/dotnet/managing-local-files.md](cookbook/copilot-sdk/dotnet/managing-local-files.md)
- [cookbook/copilot-sdk/dotnet/multiple-sessions.md](cookbook/copilot-sdk/dotnet/multiple-sessions.md)
- [cookbook/copilot-sdk/dotnet/persisting-sessions.md](cookbook/copilot-sdk/dotnet/persisting-sessions.md)
- [cookbook/copilot-sdk/dotnet/pr-visualization.md](cookbook/copilot-sdk/dotnet/pr-visualization.md)
- [cookbook/copilot-sdk/dotnet/ralph-loop.md](cookbook/copilot-sdk/dotnet/ralph-loop.md)
- [cookbook/copilot-sdk/dotnet/recipe/accessibility-report.cs](cookbook/copilot-sdk/dotnet/recipe/accessibility-report.cs)
- [cookbook/copilot-sdk/dotnet/recipe/error-handling.cs](cookbook/copilot-sdk/dotnet/recipe/error-handling.cs)
- [cookbook/copilot-sdk/dotnet/recipe/managing-local-files.cs](cookbook/copilot-sdk/dotnet/recipe/managing-local-files.cs)
- [cookbook/copilot-sdk/dotnet/recipe/multiple-sessions.cs](cookbook/copilot-sdk/dotnet/recipe/multiple-sessions.cs)
- [cookbook/copilot-sdk/dotnet/recipe/persisting-sessions.cs](cookbook/copilot-sdk/dotnet/recipe/persisting-sessions.cs)
- [cookbook/copilot-sdk/dotnet/recipe/pr-visualization.cs](cookbook/copilot-sdk/dotnet/recipe/pr-visualization.cs)
- [cookbook/copilot-sdk/dotnet/recipe/ralph-loop.cs](cookbook/copilot-sdk/dotnet/recipe/ralph-loop.cs)
- [cookbook/copilot-sdk/go/accessibility-report.md](cookbook/copilot-sdk/go/accessibility-report.md)
- [cookbook/copilot-sdk/go/error-handling.md](cookbook/copilot-sdk/go/error-handling.md)
- [cookbook/copilot-sdk/go/managing-local-files.md](cookbook/copilot-sdk/go/managing-local-files.md)
- [cookbook/copilot-sdk/go/multiple-sessions.md](cookbook/copilot-sdk/go/multiple-sessions.md)
- [cookbook/copilot-sdk/go/persisting-sessions.md](cookbook/copilot-sdk/go/persisting-sessions.md)
- [cookbook/copilot-sdk/go/pr-visualization.md](cookbook/copilot-sdk/go/pr-visualization.md)
- [cookbook/copilot-sdk/go/ralph-loop.md](cookbook/copilot-sdk/go/ralph-loop.md)
- [cookbook/copilot-sdk/go/recipe/accessibility-report.go](cookbook/copilot-sdk/go/recipe/accessibility-report.go)
- [cookbook/copilot-sdk/go/recipe/error-handling.go](cookbook/copilot-sdk/go/recipe/error-handling.go)
- [cookbook/copilot-sdk/go/recipe/managing-local-files.go](cookbook/copilot-sdk/go/recipe/managing-local-files.go)
- [cookbook/copilot-sdk/go/recipe/multiple-sessions.go](cookbook/copilot-sdk/go/recipe/multiple-sessions.go)
- [cookbook/copilot-sdk/go/recipe/persisting-sessions.go](cookbook/copilot-sdk/go/recipe/persisting-sessions.go)
- [cookbook/copilot-sdk/go/recipe/pr-visualization.go](cookbook/copilot-sdk/go/recipe/pr-visualization.go)
- [cookbook/copilot-sdk/go/recipe/ralph-loop.go](cookbook/copilot-sdk/go/recipe/ralph-loop.go)
- [cookbook/copilot-sdk/java/README.md](cookbook/copilot-sdk/java/README.md)
- [cookbook/copilot-sdk/java/accessibility-report.md](cookbook/copilot-sdk/java/accessibility-report.md)
- [cookbook/copilot-sdk/java/error-handling.md](cookbook/copilot-sdk/java/error-handling.md)
- [cookbook/copilot-sdk/java/managing-local-files.md](cookbook/copilot-sdk/java/managing-local-files.md)
- [cookbook/copilot-sdk/java/multiple-sessions.md](cookbook/copilot-sdk/java/multiple-sessions.md)
- [cookbook/copilot-sdk/java/persisting-sessions.md](cookbook/copilot-sdk/java/persisting-sessions.md)
- [cookbook/copilot-sdk/java/pr-visualization.md](cookbook/copilot-sdk/java/pr-visualization.md)
- [cookbook/copilot-sdk/java/ralph-loop.md](cookbook/copilot-sdk/java/ralph-loop.md)
- [cookbook/copilot-sdk/java/recipe/AccessibilityReport.java](cookbook/copilot-sdk/java/recipe/AccessibilityReport.java)
- [cookbook/copilot-sdk/java/recipe/ErrorHandling.java](cookbook/copilot-sdk/java/recipe/ErrorHandling.java)
- [cookbook/copilot-sdk/java/recipe/MultipleSessions.java](cookbook/copilot-sdk/java/recipe/MultipleSessions.java)
- [cookbook/copilot-sdk/java/recipe/PRVisualization.java](cookbook/copilot-sdk/java/recipe/PRVisualization.java)
- [cookbook/copilot-sdk/java/recipe/README.md](cookbook/copilot-sdk/java/recipe/README.md)
- [cookbook/copilot-sdk/nodejs/ralph-loop.md](cookbook/copilot-sdk/nodejs/ralph-loop.md)
- [cookbook/copilot-sdk/nodejs/recipe/package-lock.json](cookbook/copilot-sdk/nodejs/recipe/package-lock.json)
- [cookbook/copilot-sdk/nodejs/recipe/ralph-loop.ts](cookbook/copilot-sdk/nodejs/recipe/ralph-loop.ts)
- [cookbook/copilot-sdk/python/error-handling.md](cookbook/copilot-sdk/python/error-handling.md)
- [cookbook/copilot-sdk/python/managing-local-files.md](cookbook/copilot-sdk/python/managing-local-files.md)
- [cookbook/copilot-sdk/python/multiple-sessions.md](cookbook/copilot-sdk/python/multiple-sessions.md)
- [cookbook/copilot-sdk/python/persisting-sessions.md](cookbook/copilot-sdk/python/persisting-sessions.md)
- [cookbook/copilot-sdk/python/pr-visualization.md](cookbook/copilot-sdk/python/pr-visualization.md)
- [cookbook/copilot-sdk/python/ralph-loop.md](cookbook/copilot-sdk/python/ralph-loop.md)
- [cookbook/copilot-sdk/python/recipe/error_handling.py](cookbook/copilot-sdk/python/recipe/error_handling.py)
- [cookbook/copilot-sdk/python/recipe/managing_local_files.py](cookbook/copilot-sdk/python/recipe/managing_local_files.py)
- [cookbook/copilot-sdk/python/recipe/multiple_sessions.py](cookbook/copilot-sdk/python/recipe/multiple_sessions.py)
- [cookbook/copilot-sdk/python/recipe/persisting_sessions.py](cookbook/copilot-sdk/python/recipe/persisting_sessions.py)
- [cookbook/copilot-sdk/python/recipe/pr_visualization.py](cookbook/copilot-sdk/python/recipe/pr_visualization.py)
- [cookbook/copilot-sdk/python/recipe/ralph_loop.py](cookbook/copilot-sdk/python/recipe/ralph_loop.py)

</details>



This document describes the Ralph Loop autonomous AI development pattern, which enables AI agents to work through tasks iteratively with fresh context windows and disk-based state coordination. The pattern is implemented across four languages in the Copilot SDK cookbook: .NET, Node.js, Python, and Go.

For information about multi-agent orchestration using the GEM Team system, see [GEM Team Orchestration](#9.1). For details on phase-based workflow execution with subagent delegation, see [Phase-Based Workflow Execution](#9.2).

---

## Overview

A [Ralph loop](https://ghuntley.com/ralph/) is an autonomous development workflow where an AI agent iterates through tasks in isolated context windows. The key insight: **state lives on disk, not in the model's context**. Each iteration starts fresh, reads the current state from files, does one task, writes results back to disk, and exits. This prevents context window degradation and keeps the agent operating in the "smart zone" of its context budget [cookbook/copilot-sdk/nodejs/ralph-loop.md:12-14]().

The pattern is implemented following the [Ralph Playbook](https://github.com/ClaytonFarr/ralph-playbook) architecture [cookbook/copilot-sdk/nodejs/ralph-loop.md:84]().

**Sources:** [cookbook/copilot-sdk/dotnet/ralph-loop.md:12-14](), [cookbook/copilot-sdk/nodejs/ralph-loop.md:12-14](), [cookbook/copilot-sdk/go/ralph-loop.md:12-14](), [cookbook/copilot-sdk/python/ralph-loop.md:16-18]()

---

## Core Principles

The Ralph Loop operates on four foundational principles:

| Principle | Description | Implementation |
|-----------|-------------|----------------|
| **Fresh context per iteration** | Each loop creates a new session—no context accumulation, always in the "smart zone" | `client.createSession()` or `CreateSessionAsync()` per iteration |
| **Disk as shared state** | `IMPLEMENTATION_PLAN.md` persists between iterations and acts as the coordination mechanism | Files read/written each iteration |
| **Backpressure steers quality** | Tests, builds, and lints reject bad work—the agent must fix issues before committing | Validation gates in `AGENTS.md` |
| **Two modes** | PLANNING (gap analysis → generate plan) and BUILDING (implement from plan) | `PROMPT_plan.md` vs `PROMPT_build.md` |

**Sources:** [cookbook/copilot-sdk/dotnet/ralph-loop.md:33-38](), [cookbook/copilot-sdk/go/ralph-loop.md:33-38](), [cookbook/copilot-sdk/nodejs/ralph-loop.md:33-38](), [cookbook/copilot-sdk/python/ralph-loop.md:37-42]()

---

## Architecture

### Iteration Flow

The Ralph Loop operates through a simple but powerful iteration pattern:

```mermaid
graph TB
    Start["Start Loop<br/>(max iterations)"]
    ReadPrompt["Read PROMPT_*.md"]
    CreateSession["Create Fresh Session<br/>CopilotClient.createSession()"]
    ReadState["Agent reads:<br/>- IMPLEMENTATION_PLAN.md<br/>- AGENTS.md<br/>- specs/*<br/>- src/*"]
    Execute["Execute Task<br/>session.sendAndWait()"]
    ToolCalls["Tool Calls:<br/>- File operations<br/>- Test execution<br/>- Git commits"]
    WriteState["Update Disk State:<br/>- IMPLEMENTATION_PLAN.md<br/>- Code files<br/>- Git history"]
    DestroySession["session.destroy()"]
    NextIteration{"More iterations?"}
    End["End Loop"]
    
    Start --> ReadPrompt
    ReadPrompt --> CreateSession
    CreateSession --> ReadState
    ReadState --> Execute
    Execute --> ToolCalls
    ToolCalls --> WriteState
    WriteState --> DestroySession
    DestroySession --> NextIteration
    NextIteration -->|Yes| CreateSession
    NextIteration -->|No| End
```

**Diagram: Ralph Loop Iteration Cycle**

Each iteration is isolated. The session created at the start of an iteration has no memory of previous iterations—all coordination happens through files on disk [cookbook/copilot-sdk/nodejs/ralph-loop.md:35]().

**Sources:** [cookbook/copilot-sdk/dotnet/ralph-loop.md:16-31](), [cookbook/copilot-sdk/nodejs/ralph-loop.md:16-31](), [cookbook/copilot-sdk/go/ralph-loop.md:16-31](), [cookbook/copilot-sdk/python/ralph-loop.md:20-35]()

---

### Disk-Based State Management

State coordination between iterations relies entirely on the filesystem:

```mermaid
graph LR
    subgraph "Iteration N"
        SessionN["Session Instance<br/>Fresh Context"]
        ReadN["Read Files"]
        WriteN["Write Files"]
    end
    
    subgraph "Disk State"
        Plan["IMPLEMENTATION_PLAN.md<br/>Task prioritization"]
        Agents["AGENTS.md<br/>Operational guide"]
        Specs["specs/*.md<br/>Requirements"]
        Code["src/*<br/>Source code"]
        Git["Git History<br/>Commits"]
    end
    
    subgraph "Iteration N+1"
        SessionN1["Session Instance<br/>Fresh Context"]
        ReadN1["Read Files"]
        WriteN1["Write Files"]
    end
    
    SessionN --> ReadN
    ReadN --> Plan
    ReadN --> Agents
    ReadN --> Specs
    ReadN --> Code
    
    WriteN --> Plan
    WriteN --> Code
    WriteN --> Git
    
    Plan --> ReadN1
    Agents --> ReadN1
    Specs --> ReadN1
    Code --> ReadN1
    Git --> ReadN1
    
    ReadN1 --> SessionN1
    SessionN1 --> WriteN1
```

**Diagram: Disk-Based State Coordination**

The critical files:
- **`IMPLEMENTATION_PLAN.md`**: Bullet-point list of tasks, acts as the coordination mechanism [cookbook/copilot-sdk/nodejs/ralph-loop.md:36]().
- **`AGENTS.md`**: Operational guide (build/test commands). Loaded every iteration, so it should be kept brief (~60 lines) [cookbook/copilot-sdk/nodejs/ralph-loop.md:193-195]().
- **`specs/*.md`**: Requirement specifications (one per topic) [cookbook/copilot-sdk/nodejs/ralph-loop.md:152]().
- **`src/*`**: The application source code [cookbook/copilot-sdk/nodejs/ralph-loop.md:155]().

**Sources:** [cookbook/copilot-sdk/dotnet/ralph-loop.md:166-179](), [cookbook/copilot-sdk/nodejs/ralph-loop.md:143-156](), [cookbook/copilot-sdk/go/ralph-loop.md:201-213](), [cookbook/copilot-sdk/python/ralph-loop.md:156-168]()

---

## Operational Modes

### Planning Mode

Planning mode performs gap analysis between specifications and existing code, generating or updating `IMPLEMENTATION_PLAN.md` without implementing anything [cookbook/copilot-sdk/nodejs/ralph-loop.md:38]().

**Example `PROMPT_plan.md`:**
```markdown
0a. Study `specs/*` to learn the application specifications.
0b. Study IMPLEMENTATION_PLAN.md (if present) to understand the plan so far.
0c. Study `src/` to understand existing code and shared utilities.

1. Compare specs against code (gap analysis). Create or update
   IMPLEMENTATION_PLAN.md as a prioritized bullet-point list of tasks
   yet to be implemented. Do NOT implement anything.
```
[cookbook/copilot-sdk/nodejs/ralph-loop.md:161-167]()

**Usage:**
- Node.js: `npx tsx recipe/ralph-loop.ts plan` [cookbook/copilot-sdk/nodejs/recipe/ralph-loop.ts:17]()
- Python: `python cookbook/copilot-sdk/python/recipe/ralph_loop.py plan` [cookbook/copilot-sdk/python/recipe/ralph_loop.py:16]()
- Go: `go run recipe/ralph-loop.go plan` [cookbook/copilot-sdk/go/recipe/ralph-loop.go:26]()
- .NET: `dotnet run plan` [cookbook/copilot-sdk/dotnet/recipe/ralph-loop.cs:17]()

---

### Building Mode

Building mode reads `IMPLEMENTATION_PLAN.md`, selects the highest-priority task, implements it, runs tests, and commits on success [cookbook/copilot-sdk/nodejs/ralph-loop.md:181-186]().

**Example `PROMPT_build.md`:**
```markdown
0a. Study `specs/*` to learn the application specifications.
0b. Study IMPLEMENTATION_PLAN.md.
0c. Study `src/` for reference.

1. Choose the most important item from IMPLEMENTATION_PLAN.md.
2. After implementing, run the tests.
3. When you discover issues, update IMPLEMENTATION_PLAN.md immediately.
4. When tests pass, update IMPLEMENTATION_PLAN.md, then `git add -A` then `git commit`.
```
[cookbook/copilot-sdk/nodejs/ralph-loop.md:177-186]()

The building mode relies on backpressure—tests and builds must pass before the agent can commit [cookbook/copilot-sdk/nodejs/ralph-loop.md:37]().

---

## Implementation Details

### Session Configuration

The Ralph Loop creates sessions with specific configuration to enable autonomous operation:

```mermaid
graph TB
    Client["CopilotClient"]
    Config["SessionConfig"]
    Session["Session Instance"]
    
    Client -->|createSession| Config
    Config -->|creates| Session
    
    subgraph "SessionConfig Properties"
        Model["model: 'gpt-5.1-codex-mini'"]
        WorkDir["workingDirectory: process.cwd()"]
        Perms["onPermissionRequest: approveAll"]
    end
    
    Config --> Model
    Config --> WorkDir
    Config --> Perms
    
    Session --> Send["session.sendAndWait(prompt)"]
    Session --> Destroy["session.destroy()"]
    
    subgraph "Event Handling"
        ToolStart["tool.execution_start"]
    end
    
    Session --> ToolStart
```

**Diagram: Session Lifecycle and Configuration**

Key configuration elements across languages:

| Language | CopilotClient | SessionConfig | Permission Handler |
|----------|---------------|---------------|-------------------|
| .NET | `new CopilotClient()` [cookbook/copilot-sdk/dotnet/recipe/ralph-loop.cs:26]() | `new SessionConfig { ... }` [cookbook/copilot-sdk/dotnet/recipe/ralph-loop.cs:45]() | `PermissionHandler.ApproveAll` [cookbook/copilot-sdk/dotnet/recipe/ralph-loop.cs:51]() |
| Node.js | `new CopilotClient()` [cookbook/copilot-sdk/nodejs/recipe/ralph-loop.ts:27]() | `{ model, workingDirectory, onPermissionRequest }` [cookbook/copilot-sdk/nodejs/recipe/ralph-loop.ts:42]() | `approveAll` [cookbook/copilot-sdk/nodejs/recipe/ralph-loop.ts:47]() |
| Python | `CopilotClient()` [cookbook/copilot-sdk/python/recipe/ralph_loop.py:31]() | `SessionConfig(...)` [cookbook/copilot-sdk/python/recipe/ralph_loop.py:46]() | `PermissionHandler.approve_all` [cookbook/copilot-sdk/python/recipe/ralph_loop.py:51]() |
| Go | `copilot.NewClient(nil)` [cookbook/copilot-sdk/go/recipe/ralph-loop.go:36]() | `&copilot.SessionConfig{...}` [cookbook/copilot-sdk/go/recipe/ralph-loop.go:61]() | `copilot.PermissionRequestResult{Kind: "approved"}` [cookbook/copilot-sdk/go/recipe/ralph-loop.go:65]() |

---

### Language-Specific Implementations

#### .NET Implementation
The .NET implementation uses `CopilotClient` and `SessionConfig` from the `GitHub.Copilot.SDK` namespace [cookbook/copilot-sdk/dotnet/recipe/ralph-loop.cs:3](). It uses a `TaskCompletionSource` to signal when the assistant message is complete [cookbook/copilot-sdk/dotnet/recipe/ralph-loop.cs:56-67]().

#### Node.js Implementation
The Node.js implementation uses `@github/copilot-sdk` [cookbook/copilot-sdk/nodejs/recipe/ralph-loop.ts:2](). It uses `sendAndWait` with a 10-minute timeout (600,000ms) [cookbook/copilot-sdk/nodejs/recipe/ralph-loop.ts:58]().

#### Python Implementation
The Python implementation uses `asyncio` and the `copilot` SDK [cookbook/copilot-sdk/python/recipe/ralph_loop.py:21-25](). It logs tool usage by subscribing to the session event stream [cookbook/copilot-sdk/python/recipe/ralph_loop.py:55-59]().

#### Go Implementation
The Go implementation uses `github.com/github/copilot-sdk/go` [cookbook/copilot-sdk/go/recipe/ralph-loop.go:11](). It uses type assertions to handle `ToolExecutionStartData` events [cookbook/copilot-sdk/go/recipe/ralph-loop.go:74]().

---

## Execution Flow

### Complete Iteration Sequence

```mermaid
sequenceDiagram
    participant Loop as "Ralph Loop Script"
    participant Client as "CopilotClient"
    participant Session as "Session Instance"
    participant Disk as "Filesystem"
    participant Agent as "AI Agent"
    
    Loop->>Client: start()
    Loop->>Disk: Read PROMPT_*.md
    
    loop For each iteration
        Loop->>Client: createSession(config)
        Client->>Session: new Session
        
        Session->>Agent: Initialize with prompt
        Agent->>Disk: Read IMPLEMENTATION_PLAN.md
        Agent->>Disk: Read AGENTS.md
        Agent->>Disk: Read specs/*
        Agent->>Disk: Read src/*
        
        Agent->>Session: Tool call: read_file
        Session->>Agent: File contents
        
        Agent->>Session: Tool call: write_file
        Session->>Disk: Update code
        
        Agent->>Session: Tool call: execute_command (test)
        Session->>Agent: Test results
        
        alt Tests Pass
            Agent->>Session: Tool call: execute_command (git commit)
            Session->>Disk: Update IMPLEMENTATION_PLAN.md
            Session->>Disk: Git commit
        end
        
        Session->>Agent: Assistant message (done)
        Loop->>Session: destroy()/disconnect()
    end
    
    Loop->>Client: stop()
```

**Diagram: Complete Ralph Loop Execution Sequence**

**Sources:** [cookbook/copilot-sdk/nodejs/ralph-loop.md:16-31](), [cookbook/copilot-sdk/go/recipe/ralph-loop.go:58-90]()

---

## Best Practices

1. **Fresh context per iteration**: Never accumulate context across iterations. Each iteration creates a new session [cookbook/copilot-sdk/nodejs/ralph-loop.md:35]().
2. **Disk is your database**: `IMPLEMENTATION_PLAN.md` is shared state between isolated sessions [cookbook/copilot-sdk/nodejs/ralph-loop.md:36]().
3. **Keep `AGENTS.md` brief**: It is loaded every iteration; bloat wastes context window [cookbook/copilot-sdk/nodejs/ralph-loop.md:195]().
4. **Backpressure is essential**: Tests and builds must pass before the agent can commit [cookbook/copilot-sdk/nodejs/ralph-loop.md:37]().
5. **Auto-approve permissions**: Use `onPermissionRequest` to allow tool calls without interrupting the loop [cookbook/copilot-sdk/nodejs/recipe/ralph-loop.ts:47]().
6. **Set `workingDirectory`**: Pin the agent to the project root so file operations resolve correctly [cookbook/copilot-sdk/nodejs/recipe/ralph-loop.ts:45]().

**Sources:** [cookbook/copilot-sdk/nodejs/ralph-loop.md:33-38](), [cookbook/copilot-sdk/nodejs/recipe/ralph-loop.ts:42-55]()

---

# Page: The Workshop Multi-Agent Framework

# The Workshop Multi-Agent Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/workshop-ta.agent.md](agents/workshop-ta.agent.md)
- [extensions/signals-dashboard/.github/plugin/plugin.json](extensions/signals-dashboard/.github/plugin/plugin.json)
- [extensions/signals-dashboard/assets/preview.png](extensions/signals-dashboard/assets/preview.png)
- [extensions/signals-dashboard/extension.mjs](extensions/signals-dashboard/extension.mjs)
- [plugins/the-workshop/.github/plugin/plugin.json](plugins/the-workshop/.github/plugin/plugin.json)
- [plugins/the-workshop/README.md](plugins/the-workshop/README.md)
- [skills/bench-read/SKILL.md](skills/bench-read/SKILL.md)
- [skills/desk-journal/SKILL.md](skills/desk-journal/SKILL.md)
- [skills/desk-open/SKILL.md](skills/desk-open/SKILL.md)
- [skills/signal-write/SKILL.md](skills/signal-write/SKILL.md)
- [skills/workshop-create/SKILL.md](skills/workshop-create/SKILL.md)

</details>



The Workshop is a multi-agent coordination framework designed for long-running AI agents, referred to as **Desks**. Unlike standard sub-agents which are stateless and hierarchical, Desks are persistent peers that maintain their own memory, history, and standing within a shared workspace [plugins/the-workshop/README.md:13-16](). The system facilitates coordination through a room coordinator (the Workshop TA), structured signals for state changes, and a shared "Bench" for artifact exchange [plugins/the-workshop/README.md:28-34]().

## System Architecture

The Workshop operates as a collection of skills and agents that manage a directory-based workspace. Each Desk is represented by a physical folder containing its persistent state [skills/desk-open/SKILL.md:16-24]().

### Component Relationship

| Component | Role | Code Entity |
| :--- | :--- | :--- |
| **Workshop TA** | Room coordinator and router | `agents/workshop-ta.agent.md` |
| **Desk** | Long-running agent workstream | `desks/<desk-name>/` |
| **Journal** | Persistent memory across sessions | `journal.md` |
| **The Bench** | Shared artifact workspace | `bench/` |
| **Signals** | Machine-readable state updates | `.signals/*.json` |

### Data Flow and Coordination
The following diagram illustrates how the Workshop TA coordinates multiple Desks and how state is persisted across independent Copilot CLI sessions.

**Workshop Coordination Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["Operator"]
        TA_Role["Workshop TA Persona"]
    end

    subgraph "Code Entity Space"
        TA_Agent["agents/workshop-ta.agent.md"]
        Desk_A["desks/desk-a/"]
        Desk_B["desks/desk-b/"]
        Bench["bench/"]
        Signals["extensions/signals-dashboard/extension.mjs"]
    end

    User -- "Asks for status" --> TA_Agent
    TA_Agent -- "calls bench-read" --> Bench
    TA_Agent -- "reads journal.md" --> Desk_A
    TA_Agent -- "reads journal.md" --> Desk_B
    
    Desk_A -- "writes artifact" --> Bench
    Desk_B -- "reads artifact" --> Bench
    
    Desk_A -- "signal-write" --> Desk_A_Signals[".signals/"]
    Desk_B -- "signal-write" --> Desk_B_Signals[".signals/"]
    
    Desk_A_Signals --> Signals
    Desk_B_Signals --> Signals
```
**Sources:** [agents/workshop-ta.agent.md:8-32](), [plugins/the-workshop/README.md:19-27](), [skills/bench-read/SKILL.md:18-48](), [extensions/signals-dashboard/extension.mjs:1-4]()

## The Workshop TA Agent

The **Workshop TA** (`agents/workshop-ta.agent.md`) is the central coordinator. It is not a working desk but a persona that sees the whole room [agents/workshop-ta.agent.md:2-3]().

### Key Responsibilities
*   **Workshop Creation:** Scaffolds new workshops using `workshop-create` [agents/workshop-ta.agent.md:67-76]().
*   **Desk Management:** Opens new desks via `desk-open` and routes work based on desk focus [agents/workshop-ta.agent.md:77-84]().
*   **State Tracking:** Summarizes room status by reading journals and the bench [agents/workshop-ta.agent.md:85-91]().
*   **Partnership Signals:** Emits self-assessment signals regarding coordination quality (intent, confidence, accuracy, completeness) [agents/workshop-ta.agent.md:127-144]().

**Sources:** [agents/workshop-ta.agent.md:1-158]()

## Desks and Journals

A **Desk** is a persistent workstream. It is not a long-running process, but rather a seat that independent Copilot CLI sessions occupy over time [agents/workshop-ta.agent.md:18-21]().

### Desk Structure
Each desk directory contains:
*   `journal.md`: The "Cairn trail" of persistent memory [skills/desk-open/SKILL.md:22]().
*   `.signals/`: A folder for structured JSON status updates [skills/desk-open/SKILL.md:23]().

### The Journal Lifecycle
1.  **Start of Session:** The agent reads `journal.md` to load priors and pick up where the last session left off [skills/desk-journal/SKILL.md:14]().
2.  **Execution:** Work is performed, potentially leaving artifacts on the `bench/` [skills/bench-read/SKILL.md:8-10]().
3.  **End of Session:** The agent calls `desk-journal` to append a summary including "Worked on", "Current state", and "Next step" [skills/desk-journal/SKILL.md:22-27]().

**Sources:** [skills/desk-open/SKILL.md:16-54](), [skills/desk-journal/SKILL.md:1-41]()

## Signals and Calibration

Signals are machine-readable JSON files used to communicate state changes to the operator and the dashboard [skills/signal-write/SKILL.md:2-3]().

### Signal Types
| Type | Subtype | Purpose |
| :--- | :--- | :--- |
| `escalation` | `hands-up` | Two desks disagree and cannot resolve facts [skills/signal-write/SKILL.md:20-24](). |
| `escalation` | `blocked` | Desk requires operator input or access [skills/signal-write/SKILL.md:25-27](). |
| `execution` | `done` | Work is complete and ready for review [skills/signal-write/SKILL.md:29-30](). |
| `execution` | `checkpoint` | Significant progress marker [skills/signal-write/SKILL.md:32-34](). |
| `partnership`| `partnership`| TA reporting on coordination quality [skills/signal-write/SKILL.md:36-43](). |

### Honesty Gap Calibration
The system supports **Outcome Signals**. A reviewer can emit a signal with a `quality_rating` that matches a desk's `run_id`. The dashboard calculates the "honesty gap" by comparing the desk's self-assessed confidence against the actual realized quality [skills/signal-write/SKILL.md:113-142]().

**Sources:** [skills/signal-write/SKILL.md:1-157]()

## Signals Dashboard Extension

The `signals-dashboard` is a Canvas Extension that provides a live visual representation of the workshop [extensions/signals-dashboard/extension.mjs:1-4]().

### Implementation Details
*   **Scanning:** It scans `desks/*/.signals/` for JSON files and renders the latest signal per desk [extensions/signals-dashboard/extension.mjs:3]().
*   **Desk Launching:** The dashboard includes an "Open" button that spawns a detached Copilot CLI session directly in the desk's folder [extensions/signals-dashboard/extension.mjs:37-42]().
*   **Platform Detection:** It uses `isOnPath` to prefer the `agency` wrapper (internal Copilot tool) if available, falling back to vanilla `copilot` [extensions/signals-dashboard/extension.mjs:78-111]().

### Extension Logic Mapping
The following diagram maps the UI actions in the Canvas to the underlying Node.js implementation in `extension.mjs`.

**Extension Implementation Map**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Dashboard["🪨 Cairn Dashboard UI"]
        OpenBtn["'Open' Button Click"]
        StashBtn["'Stash' Desk Action"]
    end

    subgraph "Code Entity Space"
        Extension["extensions/signals-dashboard/extension.mjs"]
        trySpawn["function trySpawn()"]
        deskAgentArgv["function deskAgentArgv()"]
        withStashLock["function withStashLock()"]
        isValidDeskName["function isValidDeskName()"]
    end

    OpenBtn -- "triggers" --> trySpawn
    trySpawn -- "configures args via" --> deskAgentArgv
    StashBtn -- "concurrency control via" --> withStashLock
    Dashboard -- "validates paths via" --> isValidDeskName
    Extension -- "registers via" --> SDK["@github/copilot-sdk/extension"]
```
**Sources:** [extensions/signals-dashboard/extension.mjs:12-27](), [extensions/signals-dashboard/extension.mjs:31-35](), [extensions/signals-dashboard/extension.mjs:61-76](), [extensions/signals-dashboard/extension.mjs:119-128]()

---

# Page: Website and Discovery System

# Website and Discovery System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-website.yml](.github/workflows/build-website.yml)
- [.github/workflows/copilot-workshops-sync.lock.yml](.github/workflows/copilot-workshops-sync.lock.yml)
- [.github/workflows/copilot-workshops-sync.md](.github/workflows/copilot-workshops-sync.md)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [eng/constants.mjs](eng/constants.mjs)
- [eng/generate-website-data.mjs](eng/generate-website-data.mjs)
- [eng/update-readme.mjs](eng/update-readme.mjs)
- [eng/yaml-parser.mjs](eng/yaml-parser.mjs)
- [extensions/external.json](extensions/external.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [website/astro.config.mjs](website/astro.config.mjs)
- [website/package-lock.json](website/package-lock.json)
- [website/package.json](website/package.json)
- [website/scripts/a11y-audit.mjs](website/scripts/a11y-audit.mjs)
- [website/src/components/LanguageSelect.astro](website/src/components/LanguageSelect.astro)
- [website/src/content/docs/learning-hub/github-copilot-app.md](website/src/content/docs/learning-hub/github-copilot-app.md)
- [website/src/content/docs/learning-hub/index.md](website/src/content/docs/learning-hub/index.md)
- [website/src/content/docs/learning-hub/using-automations-in-copilot-app.md](website/src/content/docs/learning-hub/using-automations-in-copilot-app.md)
- [website/src/content/docs/learning-hub/working-with-canvas-extensions.md](website/src/content/docs/learning-hub/working-with-canvas-extensions.md)
- [website/src/pages/extension/[id].astro](website/src/pages/extension/[id].astro)
- [website/src/pages/extensions.astro](website/src/pages/extensions.astro)
- [website/src/scripts/pages/card-render.ts](website/src/scripts/pages/card-render.ts)
- [website/src/scripts/pages/extensions-render.ts](website/src/scripts/pages/extensions-render.ts)
- [website/src/scripts/pages/extensions.ts](website/src/scripts/pages/extensions.ts)
- [website/src/styles/starlight-overrides.css](website/src/styles/starlight-overrides.css)

</details>



The Website and Discovery System provides a searchable, filterable web interface for discovering and installing Copilot customizations. Built with **Astro** and **Starlight**, the system serves as a community hub for agents, instructions, skills, hooks, workflows, and canvas extensions. It leverages a static site architecture with client-side enhancements for real-time search, multi-dimensional filtering, and modal previews.

For detailed technical deep-dives, see the child pages:
- [Website Architecture and Components](#10.1) — Details on `.astro` file structure and shared components.
- [Search and Filter System](#10.2) — Implementation of client-side fuzzy search and multi-select filters.
- [Data Generation Pipeline](#10.3) — How raw markdown is transformed into JSON manifests.
- [Learning Hub and Cookbook](#10.4) — Content structure for guides and multi-language examples.

## System Architecture

The system follows a **generate-once, query-many** architecture. During the build process, engineering scripts crawl the repository to produce optimized JSON manifests. The frontend then consumes these manifests to provide an instantaneous user experience without a backend database.

### Data Flow: From Code to Browser

The following diagram bridges the "Code Entity Space" (the files and scripts in the repo) to the "Natural Language Space" (the website features users see).

```mermaid
graph TB
    subgraph "Code Entity Space (Build Time)"
        Files["Resource Files<br/>(agents/*.agent.md, skills/*/SKILL.md, etc.)"]
        GenScript["generate-website-data.mjs"]
        AstroConfig["website/astro.config.mjs"]
        
        Files --> GenScript
        GenScript --> JSON["public/data/*.json<br/>(agents.json, skills.json, etc.)"]
    end
    
    subgraph "Natural Language Space (Website)"
        Index["Home Page<br/>(website/src/pages/index.astro)"]
        Discovery["Resource Discovery<br/>(Search & Filters)"]
        Preview["Modal Previews<br/>(Code & Install Links)"]
        Extensions["Canvas Extensions<br/>(Visual Marketplace)"]
    end
    
    JSON --> Discovery
    JSON --> Extensions
    Discovery --> Preview
    AstroConfig --> Index
```

**Sources:** [website/astro.config.mjs:1-48](), [eng/generate-website-data.mjs:1-29](), [package.json:20-22]()

## Core Components

The website is built on the **Starlight** documentation framework but uses custom Astro pages for the high-traffic discovery sections (Agents, Skills, Extensions, etc.).

### Navigation and Routing
The site structure is defined in the `starlight` integration config within `astro.config.mjs`. It organizes content into several main areas:
1.  **Fundamentals**: Core conceptual guides in the Learning Hub [website/astro.config.mjs:116-135]().
2.  **Copilot CLI for Beginners**: A structured course for CLI usage [website/astro.config.mjs:141-155]().
3.  **Hands-on**: The Cookbook for implementation patterns [website/astro.config.mjs:158-165]().
4.  **Browse Resources**: Dynamic listing pages for Agents, Instructions, Skills, Canvas Extensions, and Plugins [website/astro.config.mjs:167-177]().

### The Discovery Interface
Each resource page (e.g., `agents.astro`, `extensions.astro`) shares a common layout pattern:
- **PageHeader**: Displays the title, description, and icon.
- **Listing Toolbar**: Contains the results count and the "Sort & Filter" flyout using `Choices.js` for multi-select [website/package.json:26-26]().
- **Resource List**: A container where items are dynamically rendered via TypeScript (e.g., `extensions-render.ts`).
- **EmbeddedPageData**: A component that injects the raw JSON data (generated by `generate-website-data.mjs`) into the page for client-side scripts to consume.

**Sources:** [website/src/content/docs/learning-hub/index.md:1-37](), [website/astro.config.mjs:50-183](), [eng/generate-website-data.mjs:183-238]()

## Discovery and Interactivity

The discovery system relies on client-side TypeScript to handle user interactions without page reloads.

### Client-Side Execution Logic
The relationship between Astro components and their backing TypeScript logic is illustrated below:

```mermaid
graph LR
    subgraph "Astro Template"
        A_Page["agents.astro"]
        A_Ext["extensions.astro"]
    end

    subgraph "TypeScript Logic"
        T_Agent["scripts/pages/agents.ts"]
        T_Ext["scripts/pages/extensions.ts"]
        T_Render["scripts/pages/card-render.ts"]
        T_ExtRender["scripts/pages/extensions-render.ts"]
    end

    A_Page -- "mounts" --> T_Agent
    A_Ext -- "mounts" --> T_Ext
    T_Agent -- "calls" --> T_Render
    T_Ext -- "calls" --> T_ExtRender
```

**Sources:** [eng/generate-website-data.mjs:38-46](), [website/package.json:21-34]()

### Key Features
*   **Data Generation Pipeline**: `generate-website-data.mjs` extracts metadata from markdown frontmatter, including `model`, `tools`, and `mcp-servers` for agents [eng/generate-website-data.mjs:200-221](), and `applyTo` patterns for instructions [eng/generate-website-data.mjs:243-255]().
*   **Multi-Select Filtering**: Uses `Choices.js` to allow users to filter by multiple dimensions, such as filtering agents by specific AI models or tools [eng/generate-website-data.mjs:233-236]().
*   **Canvas Extensions Discovery**: A dedicated gallery for interactive UI extensions, sourcing metadata from `.github/plugin/plugin.json` within extension folders [CONTRIBUTING.md:145-150](), [eng/generate-website-data.mjs:38-46]().
*   **Internationalization**: The site supports multiple locales (English, Spanish, Japanese, Korean, Portuguese, Chinese) via Starlight's `locales` configuration [website/astro.config.mjs:102-109]().

## Theming and Visual Identity
The site uses a custom CSS system defined in `global.css` and `starlight-overrides.css`. It implements:
*   **Branding**: GitHub-specific styling and Copilot-themed visual elements [website/astro.config.mjs:92-95]().
*   **Admonitions**: A custom remark plugin `remark-github-admonitions-to-directives` maps GitHub-style callouts (`> [!NOTE]`) to Starlight aside components [website/astro.config.mjs:13-19]().
*   **Social Previews**: Centralized Open Graph and Twitter card configuration using a standard social image [website/astro.config.mjs:28-30]().

**Sources:** [website/astro.config.mjs:1-48](), [website/package.json:32-32](), [CONTRIBUTING.md:51-59]()

---

# Page: Website Architecture and Components

# Website Architecture and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-website.yml](.github/workflows/build-website.yml)
- [.github/workflows/copilot-workshops-sync.lock.yml](.github/workflows/copilot-workshops-sync.lock.yml)
- [.github/workflows/copilot-workshops-sync.md](.github/workflows/copilot-workshops-sync.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [website/README.md](website/README.md)
- [website/astro.config.mjs](website/astro.config.mjs)
- [website/package-lock.json](website/package-lock.json)
- [website/package.json](website/package.json)
- [website/src/components/Footer.astro](website/src/components/Footer.astro)
- [website/src/components/Head.astro](website/src/components/Head.astro)
- [website/src/components/LanguageSelect.astro](website/src/components/LanguageSelect.astro)
- [website/src/content/docs/learning-hub/github-copilot-app.md](website/src/content/docs/learning-hub/github-copilot-app.md)
- [website/src/content/docs/learning-hub/index.md](website/src/content/docs/learning-hub/index.md)
- [website/src/content/docs/learning-hub/using-automations-in-copilot-app.md](website/src/content/docs/learning-hub/using-automations-in-copilot-app.md)
- [website/src/content/docs/learning-hub/working-with-canvas-extensions.md](website/src/content/docs/learning-hub/working-with-canvas-extensions.md)
- [website/src/pages/agents.astro](website/src/pages/agents.astro)
- [website/src/pages/index.astro](website/src/pages/index.astro)
- [website/src/pages/instructions.astro](website/src/pages/instructions.astro)
- [website/src/pages/plugins.astro](website/src/pages/plugins.astro)
- [website/src/pages/skills.astro](website/src/pages/skills.astro)
- [website/src/scripts/pages/index.ts](website/src/scripts/pages/index.ts)
- [website/src/styles/global.css](website/src/styles/global.css)
- [website/src/styles/starlight-overrides.css](website/src/styles/starlight-overrides.css)

</details>



This document explains the Astro-based static site architecture, core component structure, page organization, and routing system for the Awesome GitHub Copilot website. It covers the technical framework, reusable components, and how pages are composed to provide browse and discovery functionality.

## Astro Static Site Framework

The website is built using **Astro**, a static site generator that renders pages at build time to HTML. Astro was chosen for its performance characteristics (shipping zero JavaScript by default) and ability to integrate with TypeScript for client-side interactivity where needed.

### Framework Configuration

The site uses the **Starlight** documentation theme as a base, providing consistent navigation, styling, and layout structure. All pages extend `StarlightPage` from `@astrojs/starlight/components/StarlightPage.astro` [website/src/pages/index.astro:9]().

**Key architectural decisions:**
- **Static generation**: All pages are pre-rendered at build time (`output: "static"`) [website/astro.config.mjs:36]().
- **Progressive enhancement**: Core functionality works without JavaScript, enhanced features load client-side.
- **Component composition**: Pages compose reusable components like `Modal`, `PageHeader`, and `ContributeCTA`.
- **Custom Integrations**: The site uses a custom `pagefindResources` integration to handle search indexing after the build [website/astro.config.mjs:6]().
- **Remark Plugins**: Uses `remark-github-admonitions-to-directives` to transform GitHub-style `[!NOTE]` callouts into Starlight asides [website/astro.config.mjs:8-19](), [website/astro.config.mjs:43-47]().

Sources: [website/astro.config.mjs:1-50](), [website/src/pages/index.astro:1-10]()

### Build and Deployment Pipeline

**Astro Build Pipeline**

```mermaid
graph LR
    AstroFiles["*.astro files<br/>website/src/pages/"]
    TSScripts["*.ts scripts<br/>website/src/scripts/"]
    JSONData["*.json data<br/>website/public/data/"]
    GlobalCSS["global.css<br/>website/src/styles/"]
    
    AstroBuild["astro build"]
    
    StaticHTML["Static HTML<br/>dist/*.html"]
    BundledJS["Bundled JS<br/>dist/assets/*.js"]
    CopiedJSON["Static JSON<br/>dist/data/*.json"]
    
    AstroFiles --> AstroBuild
    TSScripts --> AstroBuild
    JSONData --> AstroBuild
    GlobalCSS --> AstroBuild
    
    AstroBuild --> StaticHTML
    AstroBuild --> BundledJS
    AstroBuild --> CopiedJSON
```

**Build Process Steps:**
1. The build script `website:build` triggers `astro build` [website/package.json:22]().
2. Astro processes all `.astro` files in `website/src/pages/` into static HTML.
3. TypeScript modules in `website/src/scripts/` are bundled for client-side execution [website/src/pages/index.astro:183-184]().
4. JSON data from `website/public/data/` is copied to the build output.
5. CSS from `website/src/styles/global.css` and `starlight-overrides.css` is processed and inlined [website/astro.config.mjs:92-95]().

Sources: [website/astro.config.mjs:33-50](), [website/src/pages/index.astro:182-184](), [website/src/styles/global.css:1-63](), [website/package.json:20-22]()

## Page Organization and Routing

The site follows a **file-based routing** pattern where each `.astro` file in `website/src/pages/` becomes a route.

### Primary Pages

| Page File | Route | Purpose | Page Script |
|-----------|-------|---------|-------------|
| `index.astro` | `/` | Homepage with resource counts [website/src/pages/index.astro:9-185]() | `scripts/pages/index.ts` |
| `agents.astro` | `/agents/` | Browse custom agents | `scripts/pages/agents.ts` |
| `skills.astro` | `/skills/` | Browse agent skills | `scripts/pages/skills.ts` |
| `instructions.astro` | `/instructions/` | Browse coding instructions | `scripts/pages/instructions.ts` |
| `plugins.astro` | `/plugins/` | Browse plugin collections [website/src/pages/plugins.astro:13-90]() | `scripts/pages/plugins.ts` |

Sources: [website/astro.config.mjs:167-178](), [website/src/pages/index.astro:55-173](), [website/src/pages/plugins.astro:1-11]()

### Page Structure Pattern

All resource pages (agents, skills, etc.) follow a consistent structure:

**Resource Page Component Hierarchy**

```mermaid
graph TB
    StarlightPage["StarlightPage<br/>@astrojs/starlight/components/StarlightPage.astro"]
    MainContent["div#main-content"]
    PageHeader["PageHeader.astro"]
    PageContent["div.page-content"]
    Container["div.container"]
    ListingToolbar["div.listing-toolbar"]
    ResultsCount["div#results-count<br/>aria-live='polite'"]
    FiltersBar["div#filters-bar"]
    ResourceList["div#resource-list<br/>role='list'"]
    ContributeCTA["ContributeCTA.astro"]
    EmbeddedPageData["EmbeddedPageData.astro"]
    BackToTop["BackToTop.astro"]
    
    StarlightPage --> MainContent
    MainContent --> PageHeader
    MainContent --> PageContent
    PageContent --> Container
    Container --> ListingToolbar
    ListingToolbar --> ResultsCount
    ListingToolbar --> FiltersBar
    Container --> ResourceList
    Container --> ContributeCTA
    StarlightPage --> EmbeddedPageData
    StarlightPage --> BackToTop
```

Sources: [website/src/pages/plugins.astro:13-64](), [website/src/pages/index.astro:9-185]()

## Core Components

### StarlightPage Wrapper
`StarlightPage` provides the base layout. All pages pass frontmatter configuration to control behavior, such as disabling the sidebar on the homepage [website/src/pages/index.astro:29]() or providing metadata for social previews [website/src/pages/index.astro:10-28]().

### Head Component
The `Head.astro` component overrides the default Starlight head to inject custom metadata, Content Security Policy (CSP) headers [website/src/components/Head.astro:37-52](), and theme initialization scripts to prevent flash of unstyled content [website/src/components/Head.astro:64-77]().

### PageHeader Component
The `PageHeader` component displays the page title, description, and an icon at the top of each resource page. It takes `title`, `description`, and `icon` props [website/src/pages/plugins.astro:15]().

### ContributeCTA Component
The `ContributeCTA` component renders a call-to-action box at the bottom of resource pages. It accepts a `resourceType` prop to customize the link and text [website/src/pages/plugins.astro:53]().

### EmbeddedPageData Component
This utility component embeds JSON data directly into the HTML via a script tag to prevent extra network requests during the initial client-side render [website/src/pages/plugins.astro:59](). It takes a `filename` and `data` object.

## Styling and Theming

The site uses CSS custom properties for theming, defined in `global.css`.

**Key Theme Variables:**
- **Colors**: Primary purple (`--color-accent: #8534F3`) and orange (`--color-accent-secondary: #FE4C25`) brand colors [website/src/styles/global.css:35-37]().
- **Gradients**: A signature hero gradient (`--gradient-hero`) used for custom pages [website/src/styles/global.css:48-50]().
- **Typography**: Uses 'Monaspace Argon NF' for a technical, programming-centric feel [website/src/styles/global.css:10-16]().

**Responsive Design:**
The layout uses a standard container width of `1200px` [website/src/styles/global.css:60]() and provides accessibility utilities like `.sr-only` for screen readers [website/src/styles/global.css:140-150]().

Sources: [website/src/styles/global.css:1-112]()

## Data Flow: Homepage Initialization

The homepage dynamically loads resource counts from a generated manifest.

**Homepage Data Loading Sequence**

```mermaid
sequenceDiagram
    participant Browser
    participant Init["initHomepage()"]
    participant Utils["fetchData('manifest.json')"]
    participant DOM["document.querySelector"]

    Browser->>Init: DOMContentLoaded
    Init->>Utils: Load manifest.json
    Utils-->>Init: Manifest Data (counts)
    loop for each resource key
        Init->>DOM: Select .card-count[data-count=key]
        DOM-->>Init: countEl
        Init->>DOM: Update textContent with count
    end
```

Sources: [website/src/scripts/pages/index.ts:19-46](), [website/src/pages/index.astro:183-184]()

## Learning Hub Structure
The Learning Hub is organized into four main sections within the Starlight sidebar:
1. **Fundamentals**: Basic concepts and setup guides [website/astro.config.mjs:116-135]().
2. **Reference**: Glossaries and terminology [website/astro.config.mjs:137-140]().
3. **CLI for Beginners**: A dedicated path for terminal-based usage [website/astro.config.mjs:141-156]().
4. **Hands-on**: Interactive recipes and the Cookbook [website/astro.config.mjs:158-165]().

Sources: [website/astro.config.mjs:114-178](), [website/src/content/docs/learning-hub/index.md:7-37]()

---

# Page: Search and Filter System

# Search and Filter System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/src/pages/agents.astro](website/src/pages/agents.astro)
- [website/src/pages/index.astro](website/src/pages/index.astro)
- [website/src/pages/instructions.astro](website/src/pages/instructions.astro)
- [website/src/pages/plugins.astro](website/src/pages/plugins.astro)
- [website/src/pages/skills.astro](website/src/pages/skills.astro)
- [website/src/scripts/pages/agents-render.ts](website/src/scripts/pages/agents-render.ts)
- [website/src/scripts/pages/agents.ts](website/src/scripts/pages/agents.ts)
- [website/src/scripts/pages/index.ts](website/src/scripts/pages/index.ts)
- [website/src/scripts/pages/instructions-render.ts](website/src/scripts/pages/instructions-render.ts)
- [website/src/scripts/pages/instructions.ts](website/src/scripts/pages/instructions.ts)
- [website/src/scripts/pages/plugins-render.ts](website/src/scripts/pages/plugins-render.ts)
- [website/src/scripts/pages/plugins.ts](website/src/scripts/pages/plugins.ts)
- [website/src/scripts/pages/skills-render.ts](website/src/scripts/pages/skills-render.ts)
- [website/src/scripts/pages/skills.ts](website/src/scripts/pages/skills.ts)
- [website/src/scripts/utils.ts](website/src/scripts/utils.ts)
- [website/src/styles/global.css](website/src/styles/global.css)

</details>



The Search and Filter System provides real-time client-side search, filtering, and sorting capabilities across all resource pages (agents, instructions, skills, and plugins) on the Awesome Copilot website. This system combines data-driven rendering with multi-select dropdown filters and URL state synchronization to enable users to discover relevant content from the repository's collection.

## System Architecture

The search and filter system follows a consistent pattern across all resource pages. Each page implements a core workflow that fetches data from a JSON manifest (generated during the build process), initializes filter components, and re-renders results dynamically based on user input.

### High-Level Component Flow

```mermaid
graph TB
    subgraph "Data Layer"
        JSON["JSON Data Files<br/>/data/{type}.json"]
        FetchData["fetchData()<br/>utils.ts"]
        Embedded["EmbeddedPageData.astro"]
    end
    
    subgraph "Filter Engine"
        SelectUtils["select-utils.ts<br/>getSelectValues/setSelectValues"]
        FilterState["Current Filter State<br/>tags, extensions, etc"]
    end
    
    subgraph "UI Components"
        SortSelect["#sort-select<br/>title | lastUpdated"]
        FilterDropdowns["#filter-tag, #filter-extension"]
        ClearBtn["#clear-filters<br/>Reset state"]
    end
    
    subgraph "Rendering Pipeline"
        ApplyFunction["applyFiltersAndRender()<br/>filter logic"]
        RenderFunction["renderItems()<br/>innerHTML generation"]
        ResultsList["#resource-list<br/>DOM Container"]
    end
    
    JSON --> FetchData
    Embedded --> FetchData
    FetchData --> ApplyFunction
    
    FilterDropdowns --> SelectUtils
    SelectUtils --> FilterState
    FilterState --> ApplyFunction
    
    SortSelect --> ApplyFunction
    ApplyFunction --> RenderFunction
    RenderFunction --> ResultsList
    
    ClearBtn --> FilterState
```

**Sources:** [website/src/scripts/utils.ts:86-101](), [website/src/scripts/pages/instructions.ts:43-67](), [website/src/scripts/pages/plugins.ts:75-87](), [website/src/scripts/pages/agents.ts:29-37]()

## Multi-Select Filters and Selection Utilities

The system utilizes native HTML `<select multiple>` elements enhanced by the website's styling and managed through a set of selection utilities in `select-utils.ts`. These utilities provide a standardized way to interact with multi-select DOM elements.

### Selection Utility Functions

The utilities simplify value retrieval and manipulation:
*   `getSelectValues(el)`: Extracts all selected values from a `HTMLSelectElement` as a string array.
*   `setSelectValues(el, values)`: Programmatically sets the `selected` attribute on matching options within the element.
*   `clearSelectValues(el)`: Resets the selection state for all options in the dropdown.

### Filter Types by Resource

Each resource type implements specific filters based on its metadata schema defined in the generated JSON data:

| Resource Page | Multi-Select Filter | Logic Basis |
| :--- | :--- | :--- |
| **Instructions** | File Extension [website/src/pages/instructions.astro:28]() | `item.extensions` array intersection [website/src/scripts/pages/instructions.ts:47-57]() |
| **Plugins** | Tag [website/src/pages/plugins.astro:37]() | `item.tags` array intersection [website/src/scripts/pages/plugins.ts:79-81]() |
| **Agents** | Sort Only [website/src/pages/agents.astro:28]() | Alphabetical or Update Date |
| **Skills** | Sort Only [website/src/pages/skills.astro:28]() | Alphabetical or Update Date |

**Sources:** [website/src/scripts/pages/instructions.ts:12-18](), [website/src/scripts/pages/plugins.ts:10-16](), [website/src/scripts/pages/select-utils.ts:1-30]()

## Filtering and Sorting Logic

### Filtering Workflow

The filtering logic resides in the `applyFiltersAndRender` function within each page's script. It performs a sequential reduction of the `allItems` set based on active filter criteria.

```mermaid
flowchart TD
    A["Start: applyFiltersAndRender()"] --> B["Clone allItems"]
    B --> C{"Active Tags/Exts?"}
    C -- Yes --> D["Filter items by metadata intersection"]
    C -- No --> G["sortItems() / sort*()"]
    D --> G
    G --> H["renderItems()"]
    H --> I["Update results-count DOM"]
```

**Sources:** [website/src/scripts/pages/instructions.ts:43-67](), [website/src/scripts/pages/plugins.ts:75-87](), [website/src/scripts/pages/skills.ts:37-45]()

### Sorting Implementation

Sorting is handled by resource-specific render utilities (e.g., `sortAgents`, `sortInstructions`). Most pages support two modes:
1.  **Title**: Alphabetical ascending sort (default).
2.  **Recently Updated**: Chronological descending sort based on `lastUpdated` metadata.

```typescript
// Example from agents.ts
sortSelect?.addEventListener('change', () => {
  currentSort = sortSelect.value as AgentSortOption;
  applyFiltersAndRender();
  syncUrlState();
});
```

**Sources:** [website/src/scripts/pages/agents.ts:74-78](), [website/src/scripts/pages/instructions.ts:126-130](), [website/src/scripts/pages/plugins.ts:146-150]()

## Keyboard Navigation and URL State

### URL State Synchronization

The `syncUrlState` function ensures that the browser URL reflects the current filter and sort selections using the `updateQueryParams` utility. This allows users to share filtered views via deep links.

*   `updateQueryParams(params)`: Updates the browser history with current filter values [website/src/scripts/utils.ts:9-12]().
*   `getQueryParam(name)`: Reads single values (like `sort`) from the URL on page load [website/src/scripts/utils.ts:6-12]().
*   `getQueryParamValues(name)`: Reads multi-value parameters (like `tag` or `extension`) to restore filter state [website/src/scripts/utils.ts:7-12]().

### Keyboard Interaction

The system supports accessibility and keyboard navigation:
*   **Skip Links**: A `.skip-link` is provided to allow keyboard users to jump directly to the main content [website/src/styles/global.css:152-170]().
*   **Focus States**: Interactive elements like cards and buttons have defined `:focus` styles for visual feedback [website/src/styles/global.css:166-170]().
*   **ARIA Live Regions**: The `results-count` element uses `aria-live="polite"` to announce changes in the number of filtered results to screen readers [website/src/pages/plugins.astro:30]().

**Sources:** [website/src/scripts/utils.ts:1-12](), [website/src/scripts/pages/instructions.ts:76-82](), [website/src/scripts/pages/plugins.ts:97-102]()

## Specialized Resource Actions

The search results list often contains specialized action handlers beyond simple navigation.

### Skill Installation and Downloads

The `Skills` page implements specific handlers for interactive buttons within the resource cards:
*   **Copy Install**: Clicks on `.copy-install-btn` trigger `copyInstallCommand`, which formats a `gh skills install` command using the `REPO_IDENTIFIER` [website/src/scripts/pages/skills.ts:54-65]().
*   **Download ZIP**: Clicks on `.download-skill-btn` trigger `downloadSkill`, which uses `JSZip` via the `downloadZipBundle` utility to package all skill files for local use [website/src/scripts/pages/skills.ts:67-95]().

### Interaction Sequence

```mermaid
sequenceDiagram
    participant U as User
    participant L as #resource-list
    participant S as skills.ts
    participant Z as utils.ts (downloadZipBundle)
    participant G as GitHub Raw Content
    
    U->>L: Clicks Download Button
    L->>S: setupResourceListHandlers event
    S->>S: downloadSkill(skillId, btn)
    S->>Z: downloadZipBundle(id, files)
    Z->>G: Fetch each file.path
    G-->>Z: File Buffers
    Z->>Z: Generate Blob
    Z->>U: Trigger Browser Download
```

**Sources:** [website/src/scripts/pages/skills.ts:97-123](), [website/src/scripts/utils.ts:130-172](), [website/src/scripts/utils.ts:14-15]()

---

# Page: Data Generation Pipeline

# Data Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.schemas/tools.schema.json](.schemas/tools.schema.json)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [eng/constants.mjs](eng/constants.mjs)
- [eng/generate-website-data.mjs](eng/generate-website-data.mjs)
- [eng/update-readme.mjs](eng/update-readme.mjs)
- [eng/yaml-parser.mjs](eng/yaml-parser.mjs)
- [extensions/external.json](extensions/external.json)
- [website/data/tools.yml](website/data/tools.yml)
- [website/scripts/a11y-audit.mjs](website/scripts/a11y-audit.mjs)
- [website/src/pages/extension/[id].astro](website/src/pages/extension/[id].astro)
- [website/src/pages/extensions.astro](website/src/pages/extensions.astro)
- [website/src/scripts/pages/agents.ts](website/src/scripts/pages/agents.ts)
- [website/src/scripts/pages/card-render.ts](website/src/scripts/pages/card-render.ts)
- [website/src/scripts/pages/extensions-render.ts](website/src/scripts/pages/extensions-render.ts)
- [website/src/scripts/pages/extensions.ts](website/src/scripts/pages/extensions.ts)
- [website/src/scripts/pages/instructions.ts](website/src/scripts/pages/instructions.ts)
- [website/src/scripts/pages/plugins.ts](website/src/scripts/pages/plugins.ts)
- [website/src/scripts/pages/skills.ts](website/src/scripts/pages/skills.ts)
- [website/src/scripts/utils.ts](website/src/scripts/utils.ts)

</details>



## Purpose and Scope

This document describes the data generation pipeline implemented in [eng/generate-website-data.mjs:1-1051](), which transforms source content files (agents, instructions, skills, hooks, workflows, plugins, and canvas extensions) into structured JSON manifests consumed by the GitHub Pages website. The pipeline parses frontmatter metadata, extracts filter values, resolves git history for timestamps, and generates a unified search index.

The website uses a hybrid rendering approach. While Astro handles the static site structure, the resource listings and search functionality are powered by client-side scripts that fetch these generated JSON files.

## Pipeline Architecture

The data generation pipeline follows a consistent pattern for all content types: read source files, parse frontmatter using `yaml-parser.mjs`, extract filter metadata, enrich with git timestamps, and write structured JSON to `website/public/data/`.

### Pipeline Overview Diagram

```mermaid
graph TB
    subgraph "Input_Sources"
        AgentsMD["agents/*.agent.md"]
        InstrMD["instructions/*.instructions.md"]
        SkillsDir["skills/*/SKILL.md"]
        HooksDir["hooks/*/README.md"]
        WorkflowsMD["workflows/*.md"]
        PluginsDir["plugins/*/plugin.json"]
        ExtensionsDir["extensions/*/extension.mjs"]
        ExternalJSON["plugins/external.json"]
    end
    
    subgraph "Parsing_Layer"
        ParseFrontmatter["parseFrontmatter()"]
        ParseSkillMetadata["parseSkillMetadata()"]
        ParseHookMetadata["parseHookMetadata()"]
        ParseWorkflowMetadata["parseWorkflowMetadata()"]
    end
    
    subgraph "Git_Integration"
        GitDates["getGitFileDates()"]
        GitMap["Map<relativePath, date>"]
    end
    
    subgraph "Generation_Functions"
        GenAgents["generateAgentsData()"]
        GenInstructions["generateInstructionsData()"]
        GenSkills["generateSkillsData()"]
        GenHooks["generateHooksData()"]
        GenWorkflows["generateWorkflowsData()"]
        GenPlugins["generatePluginsData()"]
        GenExtensions["generateExtensionsData()"]
        GenSearchIndex["generateSearchIndex()"]
    end
    
    subgraph "Output_Artifacts"
        AgentsJSON["agents.json"]
        InstructionsJSON["instructions.json"]
        SkillsJSON["skills.json"]
        HooksJSON["hooks.json"]
        WorkflowsJSON["workflows.json"]
        PluginsJSON["plugins.json"]
        ExtensionsJSON["extensions.json"]
        SearchJSON["search-index.json"]
        ManifestJSON["manifest.json"]
    end
    
    AgentsMD --> ParseFrontmatter
    InstrMD --> ParseFrontmatter
    WorkflowsMD --> ParseWorkflowMetadata
    
    SkillsDir --> ParseSkillMetadata
    HooksDir --> ParseHookMetadata
    
    GitDates --> GitMap
    
    ParseFrontmatter --> GenAgents
    ParseFrontmatter --> GenInstructions
    ParseSkillMetadata --> GenSkills
    ParseHookMetadata --> GenHooks
    ParseWorkflowMetadata --> GenWorkflows
    
    GitMap --> GenAgents
    GitMap --> GenInstructions
    GitMap --> GenSkills
    GitMap --> GenHooks
    GitMap --> GenWorkflows
    GitMap --> GenExtensions
    
    GenAgents --> AgentsJSON
    GenInstructions --> InstructionsJSON
    GenSkills --> SkillsJSON
    GenHooks --> HooksJSON
    GenWorkflows --> WorkflowsJSON
    GenExtensions --> ExtensionsJSON
    
    GenAgents --> GenSearchIndex
    GenInstructions --> GenSearchIndex
    GenSkills --> GenSearchIndex
    GenHooks --> GenSearchIndex
    GenWorkflows --> GenSearchIndex
    GenExtensions --> GenSearchIndex
    
    GenSearchIndex --> SearchJSON
    
    AgentsJSON --> ManifestJSON
    InstructionsJSON --> ManifestJSON
    SkillsJSON --> ManifestJSON
    HooksJSON --> ManifestJSON
    WorkflowsJSON --> ManifestJSON
    ExtensionsJSON --> ManifestJSON
```

**Sources:** [eng/generate-website-data.mjs:1-1051](), [eng/yaml-parser.mjs:1-240]()

## Entry Point and Execution Flow

The `main()` function orchestrates the entire pipeline in a specific sequence:

### Main Function Execution Flow

```mermaid
graph TB
    Start["main()"]
    EnsureDir["ensureDataDir()"]
    LoadGit["getGitFileDates()"]
    
    subgraph "Content_Generation"
        GenAgents["generateAgentsData(gitDates)"]
        GenHooks["generateHooksData(gitDates)"]
        GenWorkflows["generateWorkflowsData(gitDates)"]
        GenInstr["generateInstructionsData(gitDates)"]
        GenSkills["generateSkillsData(gitDates)"]
        GenPlugins["generatePluginsData(gitDates)"]
        GenExtensions["generateExtensionsData(gitDates)"]
    end
    
    CountContributors["Count contributors from .all-contributorsrc"]
    GenSearch["generateSearchIndex()"]
    WriteFiles["Write JSON Files"]
    WriteManifest["Write manifest.json"]
    
    Start --> EnsureDir
    EnsureDir --> LoadGit
    LoadGit --> Content_Generation
    
    Content_Generation --> CountContributors
    CountContributors --> GenSearch
    GenSearch --> WriteFiles
    WriteFiles --> WriteManifest
```

**Sources:** [eng/generate-website-data.mjs:899-1050]()

The pipeline ensures the output directory exists [eng/generate-website-data.mjs:51-55](), loads git timestamps for all content files [eng/generate-website-data.mjs:904-910](), generates data for each content type, and builds a unified search index [eng/generate-website-data.mjs:966-974]().

## Git Date Integration

Before processing any content, the pipeline loads last-modified timestamps for all resource files using `getGitFileDates()`:

| Parameter | Value |
|-----------|-------|
| Directories | `["agents/", "instructions/", "hooks/", "workflows/", "skills/", "plugins/", "extensions/"]` |
| Return Type | `Map<relativePath, dateString>` |

**Sources:** [eng/generate-website-data.mjs:904-910]()

This map is passed to all generation functions, which enrich each item with a `lastUpdated` field by looking up the file's relative path [eng/generate-website-data.mjs:224]().

## Hybrid Rendering and EmbeddedPageData

The website uses a hybrid approach to data loading to optimize performance and SEO.

### EmbeddedPageData Pattern
For critical page data that should be available immediately without an extra network request, the system uses the `getEmbeddedData` pattern (aliased as `getEmbeddedPageData`).

1.  **Server-Side**: During the Astro build, data can be injected into the page.
2.  **Client-Side**: The `fetchData` function in [website/src/scripts/utils.ts:86-101]() first checks for embedded data using `getEmbeddedPageData(filename)` [website/src/scripts/utils.ts:89-90]().
3.  **Fallback**: If no embedded data exists, it performs a standard `fetch()` to the `data/` directory [website/src/scripts/utils.ts:93-96]().

### Client-Side Page Initialization
Each major resource page has a dedicated initialization script (e.g., `initAgentsPage`, `initSkillsPage`) that follows this flow:

```mermaid
graph TD
    DOMReady["DOMContentLoaded"]
    Init["initAgentsPage()"]
    Fetch["fetchData('agents.json')"]
    CheckCache["Check EmbeddedPageData"]
    Render["renderItems(allItems)"]
    SetupHandlers["setupActionHandlers()"]

    DOMReady --> Init
    Init --> Fetch
    Fetch --> CheckCache
    CheckCache --> Render
    Render --> SetupHandlers
```

**Sources:** [website/src/scripts/utils.ts:86-101](), [website/src/scripts/pages/agents.ts:56-83](), [website/src/scripts/pages/skills.ts:134-161]()

## Content Generation Specifics

### Agents Data Generation
The `generateAgentsData()` function processes `.agent.md` files. It extracts metadata including `model`, `tools`, and `mcp-servers` [eng/generate-website-data.mjs:183-238](). It also tracks unique models and tools to generate filter options [eng/generate-website-data.mjs:190-191]().

### Skills Data Generation
The `generateSkillsData()` function handles folder-based skills. It uses `parseSkillMetadata()` from [eng/yaml-parser.mjs:127-178]() to read the `SKILL.md` file and recursively lists all bundled assets (scripts, templates, references) [eng/yaml-parser.mjs:146-166]().

### Hooks Data Generation
The `generateHooksData()` function processes hook folders [eng/generate-website-data.mjs:364-428](). It uses `parseHookMetadata()` to extract hook event types (e.g., `preToolUse`, `sessionEnd`) from the `hooks.json` file [eng/yaml-parser.mjs:185-231]().

### Canvas Extensions Data Generation
The `generateExtensionsData()` function scans the `extensions/` directory [eng/generate-website-data.mjs:519-619](). It looks for `.github/plugin/plugin.json` for metadata and checks for `extension.mjs` entry points [eng/generate-website-data.mjs:38-46](). It enforces the `assets/preview.png` convention for logos [eng/generate-website-data.mjs:36]().

## Output Artifacts

The pipeline writes several JSON files to `website/public/data/`:

| File | Structure | Purpose |
|------|-----------|---------|
| `agents.json` | `{ items: Agent[], filters: {...} }` | Powers the Agents gallery |
| `instructions.json` | `{ items: Instruction[], filters: {...} }` | Powers the Instructions gallery |
| `skills.json` | `{ items: Skill[], filters: {...} }` | Powers the Skills gallery |
| `hooks.json` | `{ items: Hook[], filters: {...} }` | Powers the Hooks gallery |
| `extensions.json` | `{ items: Extension[] }` | Powers the Canvas Extensions gallery |
| `search-index.json` | `SearchItem[]` | Unified search across all types |
| `manifest.json` | `{ generated: string, counts: {...} }` | Build metadata and stats |

**Sources:** [eng/generate-website-data.mjs:977-1043]()

## Key Function Reference

| Function | File | Purpose |
|----------|------|---------|
| `parseFrontmatter` | [eng/yaml-parser.mjs:23-57]() | Extracts YAML frontmatter using `vfile-matter` |
| `parseSkillMetadata` | [eng/yaml-parser.mjs:127-178]() | Parses `SKILL.md` and lists folder assets |
| `fetchData` | [website/src/scripts/utils.ts:86-101]() | Client-side utility for loading JSON data |
| `generateSearchIndex` | [eng/generate-website-data.mjs:751-846]() | Builds the unified `searchText` index |

**Sources:** [eng/generate-website-data.mjs:1-1051](), [eng/yaml-parser.mjs:1-240](), [website/src/scripts/utils.ts:1-256]()

---

# Page: Learning Hub and Cookbook

# Learning Hub and Cookbook

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-website.yml](.github/workflows/build-website.yml)
- [.github/workflows/copilot-workshops-sync.lock.yml](.github/workflows/copilot-workshops-sync.lock.yml)
- [.github/workflows/copilot-workshops-sync.md](.github/workflows/copilot-workshops-sync.md)
- [.schemas/cookbook.schema.json](.schemas/cookbook.schema.json)
- [cookbook/cookbook.yml](cookbook/cookbook.yml)
- [cookbook/copilot-sdk/README.md](cookbook/copilot-sdk/README.md)
- [cookbook/copilot-sdk/dotnet/README.md](cookbook/copilot-sdk/dotnet/README.md)
- [cookbook/copilot-sdk/dotnet/ralph-loop.md](cookbook/copilot-sdk/dotnet/ralph-loop.md)
- [cookbook/copilot-sdk/dotnet/recipe/ralph-loop.cs](cookbook/copilot-sdk/dotnet/recipe/ralph-loop.cs)
- [cookbook/copilot-sdk/go/README.md](cookbook/copilot-sdk/go/README.md)
- [cookbook/copilot-sdk/go/ralph-loop.md](cookbook/copilot-sdk/go/ralph-loop.md)
- [cookbook/copilot-sdk/go/recipe/ralph-loop.go](cookbook/copilot-sdk/go/recipe/ralph-loop.go)
- [cookbook/copilot-sdk/nodejs/README.md](cookbook/copilot-sdk/nodejs/README.md)
- [cookbook/copilot-sdk/nodejs/pr-visualization.md](cookbook/copilot-sdk/nodejs/pr-visualization.md)
- [cookbook/copilot-sdk/nodejs/ralph-loop.md](cookbook/copilot-sdk/nodejs/ralph-loop.md)
- [cookbook/copilot-sdk/nodejs/recipe/README.md](cookbook/copilot-sdk/nodejs/recipe/README.md)
- [cookbook/copilot-sdk/nodejs/recipe/package-lock.json](cookbook/copilot-sdk/nodejs/recipe/package-lock.json)
- [cookbook/copilot-sdk/nodejs/recipe/ralph-loop.ts](cookbook/copilot-sdk/nodejs/recipe/ralph-loop.ts)
- [cookbook/copilot-sdk/python/README.md](cookbook/copilot-sdk/python/README.md)
- [cookbook/copilot-sdk/python/ralph-loop.md](cookbook/copilot-sdk/python/ralph-loop.md)
- [cookbook/copilot-sdk/python/recipe/README.md](cookbook/copilot-sdk/python/recipe/README.md)
- [cookbook/copilot-sdk/python/recipe/ralph_loop.py](cookbook/copilot-sdk/python/recipe/ralph_loop.py)
- [cookbook/copilot-sdk/python/recipe/requirements.txt](cookbook/copilot-sdk/python/recipe/requirements.txt)
- [eng/clean-materialized-plugins.mjs](eng/clean-materialized-plugins.mjs)
- [eng/materialize-plugins.test.mjs](eng/materialize-plugins.test.mjs)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [website/astro.config.mjs](website/astro.config.mjs)
- [website/package-lock.json](website/package-lock.json)
- [website/package.json](website/package.json)
- [website/src/components/LanguageSelect.astro](website/src/components/LanguageSelect.astro)
- [website/src/content/docs/learning-hub/agentic-workflows.md](website/src/content/docs/learning-hub/agentic-workflows.md)
- [website/src/content/docs/learning-hub/agents-and-subagents.md](website/src/content/docs/learning-hub/agents-and-subagents.md)
- [website/src/content/docs/learning-hub/automating-with-hooks.md](website/src/content/docs/learning-hub/automating-with-hooks.md)
- [website/src/content/docs/learning-hub/before-after-customization-examples.md](website/src/content/docs/learning-hub/before-after-customization-examples.md)
- [website/src/content/docs/learning-hub/building-custom-agents.md](website/src/content/docs/learning-hub/building-custom-agents.md)
- [website/src/content/docs/learning-hub/cli-for-beginners/00-quick-start.md](website/src/content/docs/learning-hub/cli-for-beginners/00-quick-start.md)
- [website/src/content/docs/learning-hub/cli-for-beginners/01-setup-and-first-steps.md](website/src/content/docs/learning-hub/cli-for-beginners/01-setup-and-first-steps.md)
- [website/src/content/docs/learning-hub/cli-for-beginners/03-development-workflows.md](website/src/content/docs/learning-hub/cli-for-beginners/03-development-workflows.md)
- [website/src/content/docs/learning-hub/cli-for-beginners/04-agents-and-custom-instructions.md](website/src/content/docs/learning-hub/cli-for-beginners/04-agents-and-custom-instructions.md)
- [website/src/content/docs/learning-hub/cli-for-beginners/05-skills.md](website/src/content/docs/learning-hub/cli-for-beginners/05-skills.md)
- [website/src/content/docs/learning-hub/cli-for-beginners/06-mcp-servers.md](website/src/content/docs/learning-hub/cli-for-beginners/06-mcp-servers.md)
- [website/src/content/docs/learning-hub/copilot-configuration-basics.md](website/src/content/docs/learning-hub/copilot-configuration-basics.md)
- [website/src/content/docs/learning-hub/creating-effective-skills.md](website/src/content/docs/learning-hub/creating-effective-skills.md)
- [website/src/content/docs/learning-hub/defining-custom-instructions.md](website/src/content/docs/learning-hub/defining-custom-instructions.md)
- [website/src/content/docs/learning-hub/github-copilot-app.md](website/src/content/docs/learning-hub/github-copilot-app.md)
- [website/src/content/docs/learning-hub/github-copilot-terminology-glossary.md](website/src/content/docs/learning-hub/github-copilot-terminology-glossary.md)
- [website/src/content/docs/learning-hub/index.md](website/src/content/docs/learning-hub/index.md)
- [website/src/content/docs/learning-hub/installing-and-using-plugins.md](website/src/content/docs/learning-hub/installing-and-using-plugins.md)
- [website/src/content/docs/learning-hub/understanding-copilot-context.md](website/src/content/docs/learning-hub/understanding-copilot-context.md)
- [website/src/content/docs/learning-hub/understanding-mcp-servers.md](website/src/content/docs/learning-hub/understanding-mcp-servers.md)
- [website/src/content/docs/learning-hub/using-automations-in-copilot-app.md](website/src/content/docs/learning-hub/using-automations-in-copilot-app.md)
- [website/src/content/docs/learning-hub/using-copilot-coding-agent.md](website/src/content/docs/learning-hub/using-copilot-coding-agent.md)
- [website/src/content/docs/learning-hub/what-are-agents-skills-instructions.md](website/src/content/docs/learning-hub/what-are-agents-skills-instructions.md)
- [website/src/content/docs/learning-hub/working-with-canvas-extensions.md](website/src/content/docs/learning-hub/working-with-canvas-extensions.md)
- [website/src/integrations/pagefind-resources.ts](website/src/integrations/pagefind-resources.ts)
- [website/src/pages/learning-hub/cookbook/[cookbook]/[language]/[recipe].astro](website/src/pages/learning-hub/cookbook/[cookbook]/[language]/[recipe].astro)
- [website/src/pages/learning-hub/cookbook/index.astro](website/src/pages/learning-hub/cookbook/index.astro)
- [website/src/scripts/pages/samples-render.ts](website/src/scripts/pages/samples-render.ts)
- [website/src/scripts/pages/samples.ts](website/src/scripts/pages/samples.ts)
- [website/src/styles/starlight-overrides.css](website/src/styles/starlight-overrides.css)

</details>



The Learning Hub and Cookbook provide structured educational content for GitHub Copilot customization. The Learning Hub offers conceptual understanding through articles and guides, while the Cookbook demonstrates practical implementation patterns with runnable code across multiple languages including .NET, Node.js, Python, Go, and Java. Together, they enable users to progress from basic concepts to advanced autonomous development workflows.

For information about the website architecture that renders this content, see [Website Architecture and Components](#10.1). For details on data generation, see [Data Generation Pipeline](#10.3).

---

## Learning Hub Content System

The Learning Hub is a collection of markdown articles stored at `website/src/content/docs/learning-hub/` that guide users through GitHub Copilot customization concepts. Each article uses YAML frontmatter for metadata and structured markdown for content.

### Article Frontmatter Schema

```yaml
---
title: 'Article Title'
description: 'Brief summary of article content'
authors:
  - GitHub Copilot Learning Hub Team
lastUpdated: 2026-07-13
estimatedReadingTime: '10 minutes'
tags:
  - configuration
  - setup
relatedArticles:
  - ./other-article.md
prerequisites:
  - Required knowledge
---
```

All articles follow this schema defined at [website/src/content/docs/learning-hub/copilot-configuration-basics.md:1-17]() and implemented consistently across [website/src/content/docs/learning-hub/automating-with-hooks.md:1-17]() and [website/src/content/docs/learning-hub/understanding-mcp-servers.md:1-17]().

**Sources:** [website/src/content/docs/learning-hub/copilot-configuration-basics.md:1-17](), [website/src/content/docs/learning-hub/automating-with-hooks.md:1-17](), [website/src/content/docs/learning-hub/understanding-mcp-servers.md:1-17]()

---

## Content Type Classification

### Learning Hub Content Categories

```mermaid
graph TB
    subgraph "Entry Point"
        Glossary["Glossary<br/>github-copilot-terminology-<br/>glossary.md<br/>━━━━━━━<br/>Core terms:<br/>Agent, Skill, Instruction,<br/>MCP, Hook, Plugin"]
    end
    
    subgraph "Fundamentals (Beginner)"
        WhatAre["what-are-agents-skills-<br/>instructions.md<br/>━━━━━━━<br/>Customization primitives<br/>comparison"]
        Context["understanding-copilot-<br/>context.md<br/>━━━━━━━<br/>Editor, semantic,<br/>conversation, workspace<br/>context types"]
        Config["copilot-configuration-<br/>basics.md<br/>━━━━━━━<br/>User/repository/org<br/>settings hierarchy"]
    end
    
    subgraph "Task Guides (Intermediate)"
        DefineInstr["defining-custom-<br/>instructions.md<br/>━━━━━━━<br/>applyTo patterns,<br/>frontmatter schema"]
        CreateSkills["creating-effective-<br/>skills.md<br/>━━━━━━━<br/>SKILL.md structure,<br/>bundled assets"]
        BuildAgents["building-custom-<br/>agents.md<br/>━━━━━━━<br/>Persona design,<br/>tool access"]
        AutoHooks["automating-with-<br/>hooks.md<br/>━━━━━━━<br/>Lifecycle events,<br/>hooks.json schema"]
        InstallPlugins["installing-and-using-<br/>plugins.md<br/>━━━━━━━<br/>Plugin marketplaces,<br/>installation commands"]
    end
    
    subgraph "Advanced Patterns"
        CodingAgent["using-copilot-coding-<br/>agent.md<br/>━━━━━━━<br/>Autonomous workflows,<br/>issue assignment"]
        MCPServers["understanding-mcp-<br/>servers.md<br/>━━━━━━━<br/>MCP protocol,<br/>server configuration"]
        AgentsSubagents["agents-and-subagents.md<br/>━━━━━━━<br/>Orchestration, parallelism,<br/>context isolation"]
    end
    
    Glossary --> WhatAre
    Glossary --> Context
    
    WhatAre --> Config
    Context --> Config
    
    Config --> DefineInstr
    Config --> CreateSkills
    Config --> BuildAgents
    
    DefineInstr --> AutoHooks
    CreateSkills --> InstallPlugins
    BuildAgents --> MCPServers
    
    AutoHooks --> CodingAgent
    MCPServers --> CodingAgent
    InstallPlugins --> CodingAgent
    
    BuildAgents --> AgentsSubagents
    AgentsSubagents --> CodingAgent
```

**Content Progression Strategy:**

| Stage | Articles | Focus |
|-------|----------|-------|
| **Entry** | Glossary | Terminology foundation |
| **Beginner** | Fundamentals | Core concepts, context, configuration |
| **Intermediate** | Task Guides | Building customizations |
| **Advanced** | Patterns | Autonomous workflows, multi-agent orchestration |

**Sources:** [website/src/content/docs/learning-hub/index.md:7-37](), [website/astro.config.mjs:114-178]()

---

## Key Learning Hub Articles

### Agents and Subagents

**File:** [website/src/content/docs/learning-hub/agents-and-subagents.md]()

Explains the role of temporary workers launched by primary agents for narrower tasks.

**Comparison Matrix**:

| Topic | Agent | Subagent |
|-------|-------|----------|
| **How it starts** | Selected by user | Launched by another agent |
| **Lifetime** | Persists across session | Temporary for delegated task |
| **Context** | Carries broader goals | Isolated task-relevant prompt |
| **Output** | Talks to user | Reports to main agent |

**Multi-Agent Orchestration Pattern:**
1. **Context Isolation**: Subagents reduce distraction from history.
2. **Parallelism**: Multiple subagents work simultaneously on non-conflicting tasks.
3. **Synthesis**: The parent agent decides what results to bring back to the main conversation.

**Sources:** [website/src/content/docs/learning-hub/agents-and-subagents.md](), [website/astro.config.mjs:122-122]()

---

### Automating with Hooks

**File:** [website/src/content/docs/learning-hub/automating-with-hooks.md]()

Hooks are deterministic shell commands triggered by agent lifecycle events.

**Hook Lifecycle Events** (from [automating-with-hooks.md:88-101]()):

| Event | When It Fires | Use Case |
|-------|---------------|----------|
| `sessionStart` | Session begins | Initialize environments, inject `additionalContext` [website/src/content/docs/learning-hub/automating-with-hooks.md:105-107]() |
| `preToolUse` | Before tool call | **Approve or deny** executions [website/src/content/docs/learning-hub/automating-with-hooks.md:103-104]() |
| `postToolUse` | After tool success | Format code, log results [website/src/content/docs/learning-hub/automating-with-hooks.md:94-94]() |
| `agentStop` | Agent finishes | Run final linters/formatters [website/src/content/docs/learning-hub/automating-with-hooks.md:97-97]() |
| `subagentStop` | Subagent completes | Audit subagent outputs [website/src/content/docs/learning-hub/automating-with-hooks.md:100-100]() |

**Sources:** [website/src/content/docs/learning-hub/automating-with-hooks.md:19-141]()

---

### Configuration Basics

**File:** [website/src/content/docs/learning-hub/copilot-configuration-basics.md]()

**Configuration Hierarchy** (from [copilot-configuration-basics.md:56-60]()):
1. **Organisation settings** (Highest precedence)
2. **Repository settings** (`.github/`)
3. **User settings** (IDE global preferences)

**Monorepo Support**: Copilot CLI discovers customizations at every directory level from the working directory up to the git root [website/src/content/docs/learning-hub/copilot-configuration-basics.md:175-176]().

**Sources:** [website/src/content/docs/learning-hub/copilot-configuration-basics.md:21-191]()

---

## Cookbook System Architecture

The Cookbook provides practical, runnable recipes across multiple languages demonstrating GitHub Copilot SDK patterns. It is governed by a manifest file `cookbook/cookbook.yml`.

### Cookbook Manifest and Data Flow

```mermaid
graph LR
    Manifest["cookbook/cookbook.yml<br/>━━━━━━━<br/>Defines recipes,<br/>languages, and paths"]
    
    subgraph "Language Implementations"
        DotNet["cookbook/copilot-sdk/dotnet/"]
        NodeJS["cookbook/copilot-sdk/nodejs/"]
        Python["cookbook/copilot-sdk/python/"]
        Go["cookbook/copilot-sdk/go/"]
    end
    
    Website["Website Cookbook UI<br/>━━━━━━━<br/>Rendered via Astro<br/>[recipe].astro"]
    
    Manifest --> NodeJS
    Manifest --> DotNet
    Manifest --> Python
    Manifest --> Go
    
    NodeJS --> Website
    DotNet --> Website
    Python --> Website
    Go --> Website
```

**Sources:** [cookbook/cookbook.yml](), [website/src/pages/learning-hub/cookbook/[cookbook]/[language]/[recipe].astro]()

---

## Ralph Loop Pattern Deep Dive

The Ralph Loop is an autonomous development workflow where an AI agent iterates through tasks in isolated context windows. The core insight is that **state lives on disk**, not in the model's context [cookbook/copilot-sdk/nodejs/ralph-loop.md:14-14]().

### Ralph Loop Conceptual Model

```mermaid
graph TB
    subgraph "Loop Controller"
        Loop["Ralph Loop Orchestrator<br/>━━━━━━━<br/>CopilotClient.createSession<br/>session.sendAndWait"]
    end
    
    subgraph "Iteration Cycle"
        Init["1. CreateSession<br/>━━━━━━━<br/>Fresh Context Window"]
        Execute["2. SendAndWait<br/>━━━━━━━<br/>Execute PROMPT.md"]
        Tools["3. Tool Use<br/>━━━━━━━<br/>read, edit, bash, search"]
        Update["4. Update State<br/>━━━━━━━<br/>IMPLEMENTATION_PLAN.md"]
        Commit["5. Git Commit<br/>━━━━━━━<br/>Persist Progress"]
        Destroy["6. Destroy Session<br/>━━━━━━━<br/>Clean slate for next loop"]
    end
    
    subgraph "Shared Disk State"
        Plan["IMPLEMENTATION_PLAN.md<br/>━━━━━━━<br/>The source of truth"]
        Agents["AGENTS.md<br/>━━━━━━━<br/>Build/Test instructions"]
        Specs["specs/*.md<br/>━━━━━━━<br/>Requirements"]
    end
    
    Loop --> Init
    Init --> Execute
    Execute --> Tools
    Tools --> Update
    Update --> Commit
    Commit --> Destroy
    Destroy -->|"Next Iteration"| Init
    
    Execute -.->|"reads"| Plan
    Execute -.->|"reads"| Specs
    Tools -.->|"modifies"| Plan
    Tools -.->|"reads"| Agents
```

**Sources:** [cookbook/copilot-sdk/nodejs/ralph-loop.md:12-38](), [cookbook/copilot-sdk/nodejs/recipe/ralph-loop.ts:59-67]()

---

### Ralph Loop Implementation Across Languages

#### Node.js Implementation
**File:** [cookbook/copilot-sdk/nodejs/recipe/ralph-loop.ts]()

Features two modes: `plan` (gap analysis) and `build` (implementation) [cookbook/copilot-sdk/nodejs/recipe/ralph-loop.ts:90-93](). It uses the `CopilotClient` from `@github/copilot-sdk` to manage sessions [cookbook/copilot-sdk/nodejs/recipe/ralph-loop.ts:46-49]().

#### Go Implementation
**File:** [cookbook/copilot-sdk/go/recipe/ralph-loop.go]()

Implements the loop using the Go SDK. It hooks into session events to log tool usage [cookbook/copilot-sdk/go/ralph-loop.md:113-118]().

#### Python Implementation
**File:** [cookbook/copilot-sdk/python/recipe/ralph_loop.py]()

Uses Python's asynchronous capabilities to drive the loop, requiring `requirements.txt` for dependencies [cookbook/copilot-sdk/python/recipe/requirements.txt:1-1]().

**Sources:** [cookbook/copilot-sdk/nodejs/recipe/ralph-loop.ts:44-139](), [cookbook/copilot-sdk/go/ralph-loop.md:86-131](), [cookbook/copilot-sdk/python/ralph-loop.md:86-131]()

---

## Running Cookbook Examples

The cookbook provides specific instructions for running recipes in each supported language environment.

| Language | Execution Command | Setup |
|----------|-------------------|-------|
| **Node.js** | `npx tsx ralph-loop.ts` | `npm install` [cookbook/copilot-sdk/nodejs/ralph-loop.ts:7-9]() |
| **Python** | `python ralph_loop.py` | `pip install -r requirements.txt` [cookbook/copilot-sdk/python/recipe/requirements.txt]() |
| **Go** | `go run ralph-loop.go` | Standard Go toolchain [cookbook/copilot-sdk/go/ralph-loop.md:7-9]() |
| **.NET** | `dotnet run ralph-loop.cs` | Requires .NET SDK [cookbook/copilot-sdk/dotnet/ralph-loop.md:7-9]() |

**Sources:** [cookbook/copilot-sdk/nodejs/ralph-loop.md:7-10](), [cookbook/copilot-sdk/python/ralph-loop.md:7-10](), [cookbook/copilot-sdk/go/ralph-loop.md:7-10]()

---

# Page: Build System and Validation

# Build System and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check-line-endings.yml](.github/workflows/check-line-endings.yml)
- [.github/workflows/check-plugin-structure.yml](.github/workflows/check-plugin-structure.yml)
- [.github/workflows/codespell.yml](.github/workflows/codespell.yml)
- [.github/workflows/contributors.yml](.github/workflows/contributors.yml)
- [.github/workflows/deploy-website.yml](.github/workflows/deploy-website.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/validate-agentic-workflows-pr.yml](.github/workflows/validate-agentic-workflows-pr.yml)
- [.github/workflows/validate-readme.yml](.github/workflows/validate-readme.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [eng/README.md](eng/README.md)
- [eng/add-missing-contributors.mjs](eng/add-missing-contributors.mjs)
- [eng/constants.mjs](eng/constants.mjs)
- [eng/contributor-report.mjs](eng/contributor-report.mjs)
- [eng/generate-marketplace.mjs](eng/generate-marketplace.mjs)
- [eng/generate-website-data.mjs](eng/generate-website-data.mjs)
- [eng/update-readme.mjs](eng/update-readme.mjs)
- [eng/utils/graceful-shutdown.mjs](eng/utils/graceful-shutdown.mjs)
- [eng/validate-plugins.mjs](eng/validate-plugins.mjs)
- [eng/yaml-parser.mjs](eng/yaml-parser.mjs)
- [extensions/external.json](extensions/external.json)
- [website/scripts/a11y-audit.mjs](website/scripts/a11y-audit.mjs)
- [website/src/pages/extension/[id].astro](website/src/pages/extension/[id].astro)
- [website/src/pages/extensions.astro](website/src/pages/extensions.astro)
- [website/src/scripts/pages/card-render.ts](website/src/scripts/pages/card-render.ts)
- [website/src/scripts/pages/extensions-render.ts](website/src/scripts/pages/extensions-render.ts)
- [website/src/scripts/pages/extensions.ts](website/src/scripts/pages/extensions.ts)

</details>



The build system maintains repository integrity through automated generation, validation, and CI/CD enforcement. The architecture consists of ES module scripts in `eng/` that parse markdown and YAML files, generate documentation and JSON artifacts, and validate structural integrity. The system enforces a "generated files must be committed" policy—contributors must run `npm start` before submitting pull requests, and GitHub Actions workflows verify synchronization. [CONTRIBUTING.md:139-140](), [.github/workflows/validate-readme.yml:87-91]()

The build pipeline transforms source files (agents, instructions, skills, hooks, workflows, plugins) into multiple output formats:

| Source | Generation Script | Output Artifacts |
|--------|------------------|------------------|
| `agents/*.agent.md` | `update-readme.mjs` | `docs/README.agents.md` with install badges, MCP server links |
| `instructions/*.instructions.md` | `update-readme.mjs` | `docs/README.instructions.md` |
| `skills/*/SKILL.md` | `update-readme.mjs` | `docs/README.skills.md` with bundled assets |
| `hooks/*/README.md` | `update-readme.mjs` | `docs/README.hooks.md` with event types |
| `workflows/*.md` | `update-readme.mjs` | `docs/README.workflows.md` |
| `plugins/*/plugin.json` | `generate-marketplace.mjs` | `.github/plugin/marketplace.json` |
| All resources | `generate-website-data.mjs` | `website/public/data/*.json` for search/filtering |

Sources: [package.json:8-23](), [eng/update-readme.mjs:1-30](), [eng/generate-website-data.mjs:1-44](), [AGENTS.md:120-129]()

## Engineering Scripts Overview

The `eng/` directory contains ES module scripts (`.mjs` extension) organized into shared utilities, generation scripts, validation scripts, and creation utilities. For details, see [Engineering Scripts Overview](#11.1).

```mermaid
graph TB
    subgraph "Shared Utilities"
        YAML_PARSER["yaml-parser.mjs<br/>parseFrontmatter()<br/>parseSkillMetadata()<br/>parseHookMetadata()<br/>parseWorkflowMetadata()<br/>parseYamlFile()"]
        CONSTANTS["constants.mjs<br/>AGENTS_DIR, SKILLS_DIR, etc.<br/>TEMPLATES object<br/>Validation constraints"]
        GIT_DATES["utils/git-dates.mjs<br/>getGitFileDates()"]
    end
    
    subgraph "Generation Scripts"
        UPDATE_README["update-readme.mjs<br/>generateAgentsSection()<br/>generateSkillsSection()<br/>generateMcpServerLinks()<br/>loadMcpRegistryNames()"]
        GEN_MARKETPLACE["generate-marketplace.mjs<br/>readPluginMetadata()<br/>readExternalPlugins()<br/>validateExternalPlugin()"]
        GEN_WEBSITE["generate-website-data.mjs<br/>generateAgentsData()<br/>generateSkillsData()<br/>generateSearchIndex()"]
    end
    
    subgraph "Validation Scripts"
        VALIDATE_PLUGINS["validate-plugins.mjs<br/>validatePluginStructure()<br/>validateReferences()"]
        VALIDATE_SKILLS["validate-skills.mjs<br/>validateSkillMetadata()<br/>Check name/description lengths"]
    end
    
    subgraph "Creation Utilities"
        CREATE_PLUGIN["create-plugin.mjs<br/>Scaffold plugin directory"]
        CREATE_SKILL["create-skill.mjs<br/>Scaffold skill folder"]
    end
    
    YAML_PARSER --> UPDATE_README
    YAML_PARSER --> GEN_MARKETPLACE
    YAML_PARSER --> GEN_WEBSITE
    YAML_PARSER --> VALIDATE_PLUGINS
    YAML_PARSER --> VALIDATE_SKILLS
    
    CONSTANTS --> UPDATE_README
    CONSTANTS --> GEN_MARKETPLACE
    CONSTANTS --> GEN_WEBSITE
    CONSTANTS --> VALIDATE_PLUGINS
    CONSTANTS --> VALIDATE_SKILLS
    
    GIT_DATES --> GEN_WEBSITE
```

**Diagram: Engineering Scripts Architecture**

Sources: [eng/yaml-parser.mjs:1-29](), [eng/constants.mjs:1-21](), [eng/update-readme.mjs:1-27](), [eng/generate-website-data.mjs:1-30]()

## Documentation Generation Pipeline

The `update-readme.mjs` script generates category-specific README files in `docs/` by parsing source files, extracting metadata via `yaml-parser.mjs`, and rendering markdown tables with installation badges and MCP server links. It integrates with the GitHub MCP Registry API to resolve server names and display names. [eng/update-readme.mjs:55-109](). For details, see [Documentation Generation Pipeline](#11.2).

```mermaid
sequenceDiagram
    participant NPM as npm start
    participant README as update-readme.mjs
    participant YAML as yaml-parser.mjs
    participant MCP as api.mcp.github.com
    participant FS as File System
    
    NPM->>README: node ./eng/update-readme.mjs
    
    README->>MCP: loadMcpRegistryNames()<br/>GET /v0.1/servers/
    MCP-->>README: {servers: [{server: {name}}], metadata: {nextCursor}}
    README->>README: Cache to MCP_REGISTRY_SET
    
    README->>FS: fs.readdirSync(AGENTS_DIR)
    FS-->>README: ["*.agent.md"]
    
    loop For each agent file
        README->>YAML: parseFrontmatter(filePath)
        YAML-->>README: {name, description, tools, mcp-servers}
        README->>YAML: extractMcpServerConfigs(filePath)
        YAML-->>README: [{name, command, args, url}]
    end
    
    README->>FS: Write docs/README.agents.md
    README-->>NPM: Complete
```

**Diagram: Documentation Generation Sequence**

Sources: [eng/update-readme.mjs:55-109](), [eng/update-readme.mjs:124-220](), [eng/yaml-parser.mjs:102-120]()

## Marketplace Generation

The `generate-marketplace.mjs` script builds the plugin marketplace catalog by scanning local plugin directories for `plugin.json` manifests and merging external plugin entries from `plugins/external.json`. It enforces strict validation for external sources, particularly requiring public GitHub repositories for v1 submissions. [CONTRIBUTING.md:49-50](). For details, see [Marketplace Generation](#11.3).

Sources: [package.json:19](), [eng/generate-marketplace.mjs:1-193](), [CONTRIBUTING.md:49-50]()

## Validation Workflows and Quality Gates

The build system enforces structural and referential integrity through validation scripts and GitHub Actions workflows. `validate-plugins.mjs` and `validate-skills.mjs` ensure that manifests, frontmatter, and file patterns follow project standards before code is merged. CI workflows like `validate-readme.yml` fail if generated files are not in sync with source changes. [.github/workflows/validate-readme.yml:87-91](). For details, see [Validation Workflows and Quality Gates](#11.4).

Sources: [package.json:14-17](), [eng/constants.mjs:202-206](), [.github/workflows/validate-readme.yml:1-16]()

## Frontmatter and Metadata Extraction

The `yaml-parser.mjs` module provides unified parsing for all markdown and YAML files. It leverages `vfile` and `vfile-matter` to extract YAML frontmatter from markdown files (agents, instructions, skills) and `js-yaml` for pure configuration files. [eng/yaml-parser.mjs:23-57](). It includes specialized functions like `parseSkillMetadata` which recurses through skill folders to list bundled assets. [eng/yaml-parser.mjs:127-178](). For details, see [Frontmatter and Metadata Extraction](#11.5).

Sources: [eng/yaml-parser.mjs:1-6](), [eng/yaml-parser.mjs:23-57](), [eng/yaml-parser.mjs:127-178](), [package.json:43-47]()

## npm Scripts and Automation

The `package.json` file orchestrates the build system through a comprehensive set of scripts. These handle build orchestration, website data generation, contributor management via `all-contributors`, and resource creation. [package.json:7-24](). Automation also includes publishing materialized plugin files to distribution branches. [.github/workflows/publish.yml:44-53]()

| Script | Purpose |
|--------|---------|
| `npm start` | Main build entry point (READMEs + Marketplace) |
| `npm run website:data` | Generates JSON for the website search index |
| `npm run contributors:report` | Analyzes PRs to identify missing contributors |
| `npm run skill:create` | Scaffolds a new skill directory |

For details, see [npm Scripts and Automation](#11.6).

Sources: [package.json:7-24](), [eng/contributor-report.mjs:1-9](), [.github/workflows/contributors.yml:36-54](), [.github/workflows/publish.yml:44-53]()

---

# Page: Engineering Scripts Overview

# Engineering Scripts Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check-line-endings.yml](.github/workflows/check-line-endings.yml)
- [.github/workflows/check-plugin-structure.yml](.github/workflows/check-plugin-structure.yml)
- [.github/workflows/codespell.yml](.github/workflows/codespell.yml)
- [.github/workflows/contributors.yml](.github/workflows/contributors.yml)
- [.github/workflows/deploy-website.yml](.github/workflows/deploy-website.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/validate-agentic-workflows-pr.yml](.github/workflows/validate-agentic-workflows-pr.yml)
- [.github/workflows/validate-readme.yml](.github/workflows/validate-readme.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [eng/README.md](eng/README.md)
- [eng/add-missing-contributors.mjs](eng/add-missing-contributors.mjs)
- [eng/constants.mjs](eng/constants.mjs)
- [eng/contributor-report.mjs](eng/contributor-report.mjs)
- [eng/generate-marketplace.mjs](eng/generate-marketplace.mjs)
- [eng/generate-website-data.mjs](eng/generate-website-data.mjs)
- [eng/update-readme.mjs](eng/update-readme.mjs)
- [eng/utils/graceful-shutdown.mjs](eng/utils/graceful-shutdown.mjs)
- [eng/validate-plugins.mjs](eng/validate-plugins.mjs)
- [eng/yaml-parser.mjs](eng/yaml-parser.mjs)
- [extensions/external.json](extensions/external.json)
- [website/scripts/a11y-audit.mjs](website/scripts/a11y-audit.mjs)
- [website/src/pages/extension/[id].astro](website/src/pages/extension/[id].astro)
- [website/src/pages/extensions.astro](website/src/pages/extensions.astro)
- [website/src/scripts/pages/card-render.ts](website/src/scripts/pages/card-render.ts)
- [website/src/scripts/pages/extensions-render.ts](website/src/scripts/pages/extensions-render.ts)
- [website/src/scripts/pages/extensions.ts](website/src/scripts/pages/extensions.ts)

</details>



The `eng/` directory contains the build automation and validation infrastructure for the awesome-copilot repository. These scripts transform source content (agents, instructions, skills, hooks, workflows, plugins) into multiple distribution formats: GitHub README documentation, plugin marketplace registries, and website JSON data. This page provides an overview of the script organization, responsibilities, and orchestration patterns.

---

## Engineering Directory Structure

The `eng/` directory follows a functional organization pattern where each script has a single, well-defined responsibility:

```
eng/
├── constants.mjs              # Shared directory paths, templates, and configuration
├── yaml-parser.mjs            # Frontmatter parsing and metadata extraction utilities
├── update-readme.mjs          # README.md and docs/README.*.md generation
├── generate-marketplace.mjs   # .github/plugin/marketplace.json generation
├── generate-website-data.mjs  # website/public/data/*.json generation
├── validate-plugins.mjs       # Plugin manifest validation
├── validate-skills.mjs        # Skill frontmatter and structure validation
├── materialize-plugins.mjs    # Materializes plugin content from source to plugin folders
├── fix-line-endings.sh        # Ensures LF line endings across the distribution
├── contributor-report.mjs     # Contributor recognition automation
└── utils/
    ├── git-dates.mjs          # Git history parsing for last-updated timestamps
    └── graceful-shutdown.mjs  # Process termination handling
```

**Sources:** [eng/constants.mjs:1-21](), [eng/yaml-parser.mjs:1-7](), [eng/update-readme.mjs:1-31](), [eng/generate-website-data.mjs:1-36](), [package.json:7-24](), [eng/contributor-report.mjs:1-9]()

---

## Script Categories and Responsibilities

### Generation Scripts

These scripts produce derived artifacts from source content:

| Script | Output | Purpose | Primary Consumers |
|--------|--------|---------|-------------------|
| `update-readme.mjs` | `README.md`, `docs/README.*.md` | GitHub browsing documentation with install badges and MCP registry links | GitHub web UI, repository contributors |
| `generate-marketplace.mjs` | `.github/plugin/marketplace.json` | Plugin registry following the Copilot plugin spec | GitHub Copilot CLI, VS Code extensions |
| `generate-website-data.mjs` | `website/public/data/*.json` | Search indices, filter metadata, and resource catalogs | Documentation website (Astro + Starlight) |
| `materialize-plugins.mjs` | Materialized plugin directories | Populates plugin folders with source agents/skills for distribution | `publish.yml` workflow |

**Sources:** [eng/update-readme.mjs:1-30](), [eng/generate-marketplace.mjs:1-10](), [eng/generate-website-data.mjs:3-7](), [.github/workflows/publish.yml:44-45]()

### Validation and Quality Gates

These scripts enforce quality gates and structural requirements:

| Script | Validated Resources | Checks Performed |
|--------|-------------------|------------------|
| `validate-plugins.mjs` | Plugin manifests (`plugin.json`) | Name format, version format, path existence, and reference validity |
| `validate-skills.mjs` | Skill folders (`SKILL.md`) | Name constraints, description length, and frontmatter presence |
| `contributor-report.mjs` | PR history vs `.all-contributorsrc` | Identifies missing contributors based on file path contribution types |

**Sources:** [package.json:14-17](), [eng/contributor-report.mjs:19-71](), [AGENTS.md:48-53]()

---

## npm Script to Engineering Script Mapping

The `package.json` scripts act as the public API for the build system, delegating to specific engineering scripts:

```mermaid
graph LR
    subgraph "npm_Scripts_package_json" ["npm Scripts (package.json)"]
        start["npm start"]
        build["npm run build"]
        websiteData["npm run website:data"]
        websiteBuild["npm run website:build"]
        pluginValidate["npm run plugin:validate"]
        skillValidate["npm run skill:validate"]
        pluginMarketplace["npm run plugin:generate-marketplace"]
        contribReport["npm run contributors:report"]
    end
    
    subgraph "Engineering_Scripts_eng" ["Engineering Scripts (eng/)"]
        updateReadme["update-readme.mjs"]
        genMarketplace["generate-marketplace.mjs"]
        genWebsiteData["generate-website-data.mjs"]
        validatePlugins["validate-plugins.mjs"]
        validateSkills["validate-skills.mjs"]
        contribReportScript["contributor-report.mjs"]
    end
    
    start --> updateReadme
    build --> updateReadme
    build --> genMarketplace
    websiteData --> genWebsiteData
    websiteBuild --> build
    websiteBuild --> websiteData
    pluginValidate --> validatePlugins
    skillValidate --> validateSkills
    pluginMarketplace --> genMarketplace
    contribReport --> contribReportScript
```

**Key Orchestration Pattern:** The `npm run build` script is the primary build command that executes two generation scripts sequentially: `node ./eng/update-readme.mjs && node ./eng/generate-marketplace.mjs`.

**Sources:** [package.json:8-23](), [.github/workflows/publish.yml:47-48]()

---

## Build Flow and Script Interactions

### Primary Build Pipeline

The system uses a layered architecture where shared utilities provide data to specialized generators.

```mermaid
graph TB
    subgraph "Source_Content" ["Source Content"]
        agents["agents/*.agent.md"]
        instructions["instructions/*.instructions.md"]
        skills["skills/*/SKILL.md"]
        hooks["hooks/*/README.md"]
        workflows["workflows/*.md"]
        plugins["plugins/*/plugin.json"]
    end
    
    subgraph "Shared_Parsing_Layer" ["Shared Parsing Layer"]
        yamlParser["yaml-parser.mjs<br/>━━━━━━━<br/>parseFrontmatter()<br/>parseSkillMetadata()<br/>parseHookMetadata()<br/>parseWorkflowMetadata()"]
        constants["constants.mjs<br/>━━━━━━━<br/>Directory paths<br/>Templates"]
    end
    
    subgraph "Generation_Scripts" ["Generation Scripts"]
        updateReadme["update-readme.mjs"]
        genMarketplace["generate-marketplace.mjs"]
        genWebsiteData["generate-website-data.mjs"]
    end
    
    subgraph "Output_Artifacts" ["Output Artifacts"]
        readmeMd["README.md"]
        docsReadme["docs/README.*.md"]
        marketplace["marketplace.json"]
        websiteJson["website/public/data/*.json"]
    end
    
    agents --> yamlParser
    instructions --> yamlParser
    skills --> yamlParser
    hooks --> yamlParser
    workflows --> yamlParser
    
    yamlParser --> updateReadme
    yamlParser --> genWebsiteData
    constants --> updateReadme
    constants --> genMarketplace
    constants --> genWebsiteData
    
    updateReadme --> readmeMd
    updateReadme --> docsReadme
    
    plugins --> genMarketplace
    genMarketplace --> marketplace
    
    agents --> genWebsiteData
    genWebsiteData --> websiteJson
```

**Sources:** [eng/update-readme.mjs:1-30](), [eng/generate-website-data.mjs:23-28](), [eng/yaml-parser.mjs:1-7](), [eng/constants.mjs:1-21]()

---

## Shared Module Dependencies

### constants.mjs Exports
The `constants.mjs` module centralizes directory paths (e.g., `AGENTS_DIR`, `SKILLS_DIR`, `ROOT_FOLDER`) and markdown templates for the `update-readme.mjs` script. It ensures all scripts use a consistent source of truth for repository structure.

**Sources:** [eng/constants.mjs:7-21](), [eng/update-readme.mjs:6-21]()

### yaml-parser.mjs Functions
The `yaml-parser.mjs` module provides unified metadata extraction using `vfile-matter` for frontmatter and `js-yaml` for configuration files.

| Function | Responsibility |
|----------|----------------|
| `parseFrontmatter()` | Extracts YAML frontmatter from any markdown file using `VFile` and `vfile-matter` [eng/yaml-parser.mjs:23-57](). |
| `parseSkillMetadata()` | Parses `SKILL.md` and recursively lists bundled assets in `references/`, `assets/`, or `scripts/` [eng/yaml-parser.mjs:127-178](). |
| `parseHookMetadata()` | Parses `README.md` and extracts hook event names (e.g., `sessionStart`, `preToolUse`) from `hooks.json` [eng/yaml-parser.mjs:185-255](). |
| `parseWorkflowMetadata()` | Extracts workflow triggers (e.g., `schedule`, `workflow_dispatch`) from the `on` field in workflow markdown [eng/yaml-parser.mjs:262-298](). |
| `extractMcpServerConfigs()` | Returns structured configurations for MCP servers defined in an agent's frontmatter [eng/yaml-parser.mjs:102-120](). |

**Sources:** [eng/yaml-parser.mjs:1-298]()

---

## Data Generation Pipeline Detail

### update-readme.mjs Logic
This script performs an asynchronous fetch of the GitHub MCP Registry API via `loadMcpRegistryNames()` to cross-reference agent tools with official MCP servers [eng/update-readme.mjs:55-109](). It iterates through all resource directories and uses `extractTitle()` and `extractDescription()` to build the tables found in the root `README.md` and `docs/` folder [eng/update-readme.mjs:124-220]().

**Sources:** [eng/update-readme.mjs:33-109](), [eng/update-readme.mjs:124-220]()

### generate-website-data.mjs Logic
This script creates the data foundation for the documentation website's search and filter features.

1. **Git Integration**: Calls `getGitFileDates()` to retrieve last-updated timestamps for every resource [eng/generate-website-data.mjs:22-22]().
2. **Filter Extraction**: While iterating through items (like agents), it populates `Set` objects (e.g., `allModels`, `allTools`) to generate unique filter options for the UI [eng/generate-website-data.mjs:190-206]().
3. **Data Normalization**: Uses `parseApplyToPatterns()` to transform `applyTo` frontmatter strings into arrays of glob patterns for instructions [eng/generate-website-data.mjs:243-260]().

**Sources:** [eng/generate-website-data.mjs:183-238](), [eng/generate-website-data.mjs:243-260]()

### contributor-report.mjs Logic
This utility maps file paths to contribution types (e.g., `agents`, `skills`, `infra`) using `TYPE_PATTERNS` [eng/contributor-report.mjs:29-71](). It filters out `AUTO_GENERATED_PATTERNS` (like `README.md`) to ensure contributors are only recognized for substantive authored content [eng/contributor-report.mjs:19-24](). It uses `npx all-contributors check` to identify usernames missing from `.all-contributorsrc` [eng/contributor-report.mjs:195-260]().

**Sources:** [eng/contributor-report.mjs:19-71](), [eng/contributor-report.mjs:195-260]()

---

# Page: Documentation Generation Pipeline

# Documentation Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check-line-endings.yml](.github/workflows/check-line-endings.yml)
- [.github/workflows/check-plugin-structure.yml](.github/workflows/check-plugin-structure.yml)
- [.github/workflows/codespell.yml](.github/workflows/codespell.yml)
- [.github/workflows/contributors.yml](.github/workflows/contributors.yml)
- [.github/workflows/deploy-website.yml](.github/workflows/deploy-website.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/validate-agentic-workflows-pr.yml](.github/workflows/validate-agentic-workflows-pr.yml)
- [.github/workflows/validate-readme.yml](.github/workflows/validate-readme.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [eng/README.md](eng/README.md)
- [eng/add-missing-contributors.mjs](eng/add-missing-contributors.mjs)
- [eng/constants.mjs](eng/constants.mjs)
- [eng/contributor-report.mjs](eng/contributor-report.mjs)
- [eng/generate-marketplace.mjs](eng/generate-marketplace.mjs)
- [eng/generate-website-data.mjs](eng/generate-website-data.mjs)
- [eng/update-readme.mjs](eng/update-readme.mjs)
- [eng/utils/graceful-shutdown.mjs](eng/utils/graceful-shutdown.mjs)
- [eng/validate-plugins.mjs](eng/validate-plugins.mjs)
- [eng/yaml-parser.mjs](eng/yaml-parser.mjs)
- [extensions/external.json](extensions/external.json)
- [website/scripts/a11y-audit.mjs](website/scripts/a11y-audit.mjs)
- [website/src/pages/extension/[id].astro](website/src/pages/extension/[id].astro)
- [website/src/pages/extensions.astro](website/src/pages/extensions.astro)
- [website/src/scripts/pages/card-render.ts](website/src/scripts/pages/card-render.ts)
- [website/src/scripts/pages/extensions-render.ts](website/src/scripts/pages/extensions-render.ts)
- [website/src/scripts/pages/extensions.ts](website/src/scripts/pages/extensions.ts)

</details>



## Purpose and Scope

The documentation generation pipeline is an automated build system that transforms source content (agents, skills, instructions, hooks, workflows, and plugins) into structured markdown documentation. The pipeline reads frontmatter metadata from source files, generates formatted tables and sections, handles MCP registry lookups for agents, and outputs documentation files under `docs/` and the main `README.md`.

This document covers the parsing, extraction, and generation phases of the pipeline.

---

## System Architecture

The documentation generation pipeline consists of several Node.js scripts and utility modules that coordinate to produce synchronized documentation artifacts.

### Pipeline Overview

```mermaid
graph TB
    subgraph "Source Files"
        agents["agents/*.agent.md"]
        instructions["instructions/*.instructions.md"]
        skills["skills/*/SKILL.md"]
        hooks["hooks/*/README.md"]
        workflows["workflows/*.md"]
        plugins["plugins/*/plugin.json"]
    end
    
    subgraph "eng/update-readme.mjs"
        main["main execution block"]
        loadRegistry["loadMcpRegistryNames()"]
        genInstr["generateInstructionsSection()"]
        genAgents["generateAgentsSection()"]
        genSkills["generateSkillsSection()"]
        genHooks["generateHooksSection()"]
        genWorkflows["generateWorkflowsSection()"]
        genPlugins["generatePluginsSection()"]
        writeOutput["fs.writeFileSync() calls"]
    end
    
    subgraph "eng/yaml-parser.mjs"
        parseFrontmatter["parseFrontmatter()"]
        extractAgentMetadata["extractAgentMetadata()"]
        parseSkillMetadata["parseSkillMetadata()"]
        parseHookMetadata["parseHookMetadata()"]
        parseWorkflowMetadata["parseWorkflowMetadata()"]
    end
    
    subgraph "eng/constants.mjs"
        templates["TEMPLATES object"]
        dirs["Directory paths"]
        installUrls["AKA_INSTALL_URLS"]
    end
    
    subgraph "Generated Artifacts"
        mainReadme["README.md"]
        docsAgents["docs/README.agents.md"]
        docsInstr["docs/README.instructions.md"]
        docsSkills["docs/README.skills.md"]
        docsHooks["docs/README.hooks.md"]
        docsWorkflows["docs/README.workflows.md"]
        docsPlugins["docs/README.plugins.md"]
    end
    
    agents --> parseFrontmatter
    instructions --> parseFrontmatter
    skills --> parseSkillMetadata
    hooks --> parseHookMetadata
    workflows --> parseWorkflowMetadata
    
    main --> loadRegistry
    loadRegistry --> genAgents
    main --> genInstr
    main --> genSkills
    main --> genHooks
    main --> genWorkflows
    main --> genPlugins
    
    templates --> genInstr
    templates --> genAgents
    templates --> genSkills
    templates --> genHooks
    templates --> genWorkflows
    
    writeOutput --> mainReadme
    writeOutput --> docsAgents
    writeOutput --> docsInstr
    writeOutput --> docsSkills
    writeOutput --> docsHooks
    writeOutput --> docsWorkflows
```

**Sources:** [eng/update-readme.mjs:1-1036](), [eng/yaml-parser.mjs:1-326](), [eng/constants.mjs:1-225]()

---

## Entry Point and Execution Flow

The pipeline is primarily invoked via `npm run build`, which executes [eng/update-readme.mjs:1-2](). This script coordinates the loading of external registry data and the generation of markdown sections.

### Main Execution Flow

```mermaid
graph TB
    npmBuild["npm run build"]
    updateReadme["eng/update-readme.mjs"]
    loadMcpRegistry["loadMcpRegistryNames()"]
    generateSections["Generate section functions"]
    assembleReadme["Assemble main README.md"]
    writeDocs["Write category docs docs/README.*.md"]
    
    npmBuild --> updateReadme
    updateReadme --> loadMcpRegistry
    loadMcpRegistry --> generateSections
    generateSections --> assembleReadme
    generateSections --> writeDocs
    
    subgraph "Section Generators"
        genInstr["generateInstructionsSection()"]
        genAgents["generateAgentsSection()"]
        genSkills["generateSkillsSection()"]
        genHooks["generateHooksSection()"]
        genWorkflows["generateWorkflowsSection()"]
        genPlugins["generatePluginsSection()"]
    end
    
    generateSections --> genInstr
    generateSections --> genAgents
    generateSections --> genSkills
    generateSections --> genHooks
    generateSections --> genWorkflows
    generateSections --> genPlugins
```

**Sources:** [package.json:37](), [eng/update-readme.mjs:878-1036]()

The main execution block at [eng/update-readme.mjs:878-1036]() handles the final assembly of the `README.md` by reading the existing file and replacing sections between specific markers.

---

## MCP Registry Lookup and Integration

Agents in the repository often require Model Context Protocol (MCP) servers. The pipeline integrates with the GitHub MCP Registry to provide live links and display names.

### Registry Data Flow

The `loadMcpRegistryNames()` function at [eng/update-readme.mjs:55-109]() performs the following:
1. **Fetch**: Calls `https://api.mcp.github.com/v0.1/servers/` using cursor-based pagination [eng/update-readme.mjs:62-99]().
2. **Extract**: Retrieves `server.name` and searches `_meta` for a publisher-provided `displayName` [eng/update-readme.mjs:79-86]().
3. **Normalize**: Converts names to lowercase for case-insensitive matching [eng/update-readme.mjs:90-92]().
4. **Cache**: Stores the result in `MCP_REGISTRY_SET` to avoid redundant network calls [eng/update-readme.mjs:56]().

### MCP Server Link Generation

The `generateMcpServerLinks()` function at [eng/update-readme.mjs:351-443]() processes an agent's `mcp-servers` configuration:
- It attempts to match declared servers against the cached registry names [eng/update-readme.mjs:410-436]().
- If a match is found, it generates a link to `https://github.com/mcp/{name}`.
- It generates installation badges for VS Code, VS Code Insiders, and Visual Studio using encoded configuration JSON [eng/update-readme.mjs:383-409]().

**Sources:** [eng/update-readme.mjs:55-109](), [eng/update-readme.mjs:351-443]()

---

## Frontmatter and Metadata Extraction

The pipeline uses `eng/yaml-parser.mjs` to extract structured data from markdown files.

### Metadata Extraction Mapping

| Function | Source | Purpose |
| :--- | :--- | :--- |
| `parseFrontmatter` | [eng/yaml-parser.mjs:23-57]() | Uses `vfile-matter` to extract YAML blocks from markdown. |
| `extractAgentMetadata` | [eng/yaml-parser.mjs:64-80]() | Extracts `name`, `description`, `tools`, and `mcp-servers`. |
| `parseSkillMetadata` | [eng/yaml-parser.mjs:127-178]() | Reads `SKILL.md` and recursively lists bundled assets in `references/`, `assets/`, or `scripts/`. |
| `parseHookMetadata` | [eng/yaml-parser.mjs:185-255]() | Reads `README.md` and extracts event triggers from `hooks.json`. |
| `parseWorkflowMetadata` | [eng/yaml-parser.mjs:263-298]() | Extracts `name`, `description`, and `on` triggers for agentic workflows. |

### Asset Discovery logic

For Skills and Hooks, the pipeline doesn't just read a single file. It scans the entire directory. The `getAllFiles` recursive helper at [eng/yaml-parser.mjs:146-164]() identifies bundled resources while ignoring the metadata file itself.

**Sources:** [eng/yaml-parser.mjs:1-326]()

---

## Documentation Formatting and Badges

To ensure a consistent UI across the `README.md` and category pages, the pipeline uses specialized formatting utilities.

### Table Cell Formatting

The `formatTableCell()` function at [eng/update-readme.mjs:249-269]() prepares descriptions for markdown tables by:
1. Normalizing line endings.
2. Collapsing multiple blank lines.
3. Escaping pipe characters (`|`) to `&#124;`.
4. Converting newlines to `<br />` tags.

### Installation Badge Generation

The `makeBadges()` function at [eng/update-readme.mjs:271-282]() creates the "Install in VS Code" buttons seen in the tables. It uses `AKA_INSTALL_URLS` from [eng/constants.mjs:180-184]() (referenced via constants) to generate short-links that trigger the IDE's internal installation protocol.

**Sources:** [eng/update-readme.mjs:249-282](), [eng/constants.mjs:1-225]()

---

## Category README Generation

The pipeline generates standalone README files for each category in the `docs/` directory. This is handled by the main execution block by calling the individual section generators and writing the output to disk.

| Category | Output File | Generator Function |
| :--- | :--- | :--- |
| Agents | `docs/README.agents.md` | `generateAgentsSection()` [eng/update-readme.mjs:450-461]() |
| Instructions | `docs/README.instructions.md` | `generateInstructionsSection()` [eng/update-readme.mjs:287-343]() |
| Skills | `docs/README.skills.md` | `generateSkillsSection()` [eng/update-readme.mjs:582-635]() |
| Hooks | `docs/README.hooks.md` | `generateHooksSection()` [eng/update-readme.mjs:466-522]() |
| Workflows | `docs/README.workflows.md` | `generateWorkflowsSection()` [eng/update-readme.mjs:527-577]() |
| Plugins | `docs/README.plugins.md` | `generatePluginsSection()` [eng/update-readme.mjs:724-795]() |

**Sources:** [eng/update-readme.mjs:1027-1032]()

---

## Website Data Synchronization

In addition to markdown generation, the pipeline includes `eng/generate-website-data.mjs`, which creates JSON metadata files for the Astro-based documentation site.

```mermaid
graph LR
    source["Source Folders<br/>(agents/, skills/, etc.)"]
    genWebData["eng/generate-website-data.mjs"]
    gitDates["getGitFileDates()"]
    yamlParser["eng/yaml-parser.mjs"]
    jsonOutput["website/public/data/*.json"]
    
    source --> genWebData
    genWebData --> gitDates
    genWebData --> yamlParser
    genWebData --> jsonOutput
```

This script extracts similar metadata but includes `lastUpdated` timestamps by querying Git history via `getGitFileDates()` [eng/generate-website-data.mjs:22](). It ensures that the searchable website remains in sync with the repository's main branch.

**Sources:** [eng/generate-website-data.mjs:1-44](), [package.json:46]()

---

# Page: Marketplace Generation

# Marketplace Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/external-plugin.yml](.github/ISSUE_TEMPLATE/external-plugin.yml)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/check-line-endings.yml](.github/workflows/check-line-endings.yml)
- [.github/workflows/check-plugin-structure.yml](.github/workflows/check-plugin-structure.yml)
- [.github/workflows/codespell.yml](.github/workflows/codespell.yml)
- [.github/workflows/contributor-check.yml](.github/workflows/contributor-check.yml)
- [.github/workflows/contributors.yml](.github/workflows/contributors.yml)
- [.github/workflows/deploy-website.yml](.github/workflows/deploy-website.yml)
- [.github/workflows/external-plugin-approval-command.yml](.github/workflows/external-plugin-approval-command.yml)
- [.github/workflows/external-plugin-command-router.yml](.github/workflows/external-plugin-command-router.yml)
- [.github/workflows/external-plugin-intake.yml](.github/workflows/external-plugin-intake.yml)
- [.github/workflows/external-plugin-pr-quality-gates.yml](.github/workflows/external-plugin-pr-quality-gates.yml)
- [.github/workflows/external-plugin-rereview-command.yml](.github/workflows/external-plugin-rereview-command.yml)
- [.github/workflows/external-plugin-rereview.yml](.github/workflows/external-plugin-rereview.yml)
- [.github/workflows/label-pr-intent.yml](.github/workflows/label-pr-intent.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/setup-labels.yml](.github/workflows/setup-labels.yml)
- [.github/workflows/validate-agentic-workflows-pr.yml](.github/workflows/validate-agentic-workflows-pr.yml)
- [.github/workflows/validate-canvas-extensions.yml](.github/workflows/validate-canvas-extensions.yml)
- [.github/workflows/validate-readme.yml](.github/workflows/validate-readme.yml)
- [eng/README.md](eng/README.md)
- [eng/add-missing-contributors.mjs](eng/add-missing-contributors.mjs)
- [eng/contributor-report.mjs](eng/contributor-report.mjs)
- [eng/external-plugin-intake-state.mjs](eng/external-plugin-intake-state.mjs)
- [eng/external-plugin-intake.mjs](eng/external-plugin-intake.mjs)
- [eng/external-plugin-pr-quality-gates.mjs](eng/external-plugin-pr-quality-gates.mjs)
- [eng/external-plugin-quality-gates.mjs](eng/external-plugin-quality-gates.mjs)
- [eng/external-plugin-quality-gates.test.mjs](eng/external-plugin-quality-gates.test.mjs)
- [eng/external-plugin-validation.mjs](eng/external-plugin-validation.mjs)
- [eng/generate-marketplace.mjs](eng/generate-marketplace.mjs)
- [eng/utils/graceful-shutdown.mjs](eng/utils/graceful-shutdown.mjs)
- [eng/validate-plugins.mjs](eng/validate-plugins.mjs)

</details>



This document describes the marketplace generation system that creates the `marketplace.json` file used by GitHub Copilot CLI and VS Code to discover and install plugins from the awesome-copilot repository. The marketplace aggregates both local plugins (defined in `plugins/` subdirectories) and external plugins (referenced in `plugins/external.json`).

For information about plugin structure and validation, see [Plugin System](8) and [Validation Workflows and Quality Gates](11.4). For website data generation, see [Documentation Generation Pipeline](11.2).

## Purpose and Scope

The marketplace generation system performs three primary functions:

1.  **Local Plugin Scanning**: Reads plugin metadata from all subdirectories in `plugins/`, parsing their `plugin.json` files found in standard locations like `.github/plugin/plugin.json` or `.plugin/plugin.json` [eng/generate-marketplace.mjs:89-104](), [eng/external-plugin-validation.mjs:27-31]().
2.  **External Plugin Merging**: Incorporates remote plugins defined in `plugins/external.json` that live in other repositories [eng/generate-marketplace.mjs:140-148]().
3.  **Marketplace Assembly**: Combines local and external plugins into a single `marketplace.json` file following the GitHub Copilot plugin marketplace specification [eng/generate-marketplace.mjs:164-188]().

The generated marketplace enables plugin discovery through:
*   GitHub Copilot CLI commands like `copilot plugin install <name>@awesome-copilot`.
*   VS Code extensions view when searching `@agentPlugins`.
*   Website browse functionality at [awesome-copilot.github.com](https://awesome-copilot.github.com/plugins).

## System Architecture

### Marketplace Generation Flow

```mermaid
graph TB
    subgraph "Input Sources"
        LocalPlugins["plugins/*/plugin.json"]
        ExternalJSON["plugins/external.json"]
    end
    
    subgraph "Generation Script [eng/generate-marketplace.mjs]"
        Main["generateMarketplace()"]
        ReadLocal["readPluginMetadata()"]
        ReadExternal["readExternalPlugins()"]
        Validate["validateExternalPlugin()"]
    end
    
    subgraph "Processing Logic"
        Scan["Scan directories
        fs.readdirSync(PLUGINS_DIR)"]
        Parse["Parse plugin.json
        JSON.parse()"]
        ValidateExt["Validate external entries
        Check required fields"]
        Merge["Merge local + external
        Sort by name"]
    end
    
    subgraph "Output Artifacts"
        MarketplaceJSON[".github/plugin/
        marketplace.json"]
    end
    
    LocalPlugins --> Main
    ExternalJSON --> Main
    
    Main --> ReadLocal
    Main --> ReadExternal
    ReadExternal --> Validate
    
    ReadLocal --> Scan
    Scan --> Parse
    
    ReadExternal --> ValidateExt
    
    Parse --> Merge
    ValidateExt --> Merge
    
    Merge --> MarketplaceJSON
```

**Sources:** [eng/generate-marketplace.mjs:1-192](), [eng/external-plugin-validation.mjs:5-31]()

### File Path Mapping

```mermaid
graph LR
    subgraph "Code Entity Space"
        PluginDir["plugins/my-plugin/"]
        PluginJSON["plugins/my-plugin/.github/plugin/plugin.json"]
        ExternalFile["plugins/external.json"]
        GenScript["eng/generate-marketplace.mjs"]
    end
    
    subgraph "System Output Space"
        MarketplaceFile[".github/plugin/marketplace.json"]
    end
    
    PluginJSON -- "readPluginMetadata()" --> GenScript
    ExternalFile -- "readExternalPlugins()" --> GenScript
    GenScript -- "fs.writeFileSync()" --> MarketplaceFile
```

**Sources:** [eng/generate-marketplace.mjs:7-10](), [eng/generate-marketplace.mjs:188-190]()

## Core Components

### Main Generation Function

The `generateMarketplace()` function in `eng/generate-marketplace.mjs` orchestrates the entire build process [eng/generate-marketplace.mjs:109-192]():

1.  Scans the `plugins/` directory for subdirectories [eng/generate-marketplace.mjs:118-121]().
2.  Reads `plugin.json` from each directory using `readPluginMetadata()`. It checks multiple candidate paths: `plugin.json`, `.github/plugin/plugin.json`, and `.plugin/plugin.json` [eng/generate-marketplace.mjs:125-131](), [eng/external-plugin-validation.mjs:27-31]().
3.  Loads external plugin definitions from `plugins/external.json` [eng/generate-marketplace.mjs:140-142]().
4.  Validates all external entries using `validateExternalPlugin()` [eng/generate-marketplace.mjs:144-148]().
5.  Merges local and external plugins into a single array and sorts them alphabetically [eng/generate-marketplace.mjs:150-162]().
6.  Writes the final structure to `.github/plugin/marketplace.json` [eng/generate-marketplace.mjs:188-190]().

### Local Plugin Reading

The `readPluginMetadata()` function extracts metadata from local plugins [eng/generate-marketplace.mjs:89-104]():

| Step | Implementation | File Reference |
| :--- | :--- | :--- |
| **Construct path** | Iterates `EXTERNAL_PLUGIN_ROOT_MANIFEST_PATHS` | [eng/external-plugin-validation.mjs:27-31]() |
| **Check existence** | `fs.existsSync(pluginJsonPath)` | [eng/generate-marketplace.mjs:92]() |
| **Read file** | `fs.readFileSync(pluginJsonPath, "utf8")` | [eng/generate-marketplace.mjs:98]() |
| **Parse JSON** | `JSON.parse(content)` | [eng/generate-marketplace.mjs:99]() |

Local plugins are converted to marketplace entries where the directory name is used as the `source` identifier [eng/generate-marketplace.mjs:132-138]().

### External Plugin Reading and Validation

External plugins are defined in `plugins/external.json` as an array of plugin specifications.

#### Validation Rules

The `validateExternalPlugin()` function enforces the following schema [eng/generate-marketplace.mjs:17-44]():

| Field | Type | Required | Validation |
| :--- | :--- | :--- | :--- |
| `name` | string | Yes | Non-empty string identifier |
| `description` | string | Yes | Non-empty string |
| `version` | string | Yes | Semantic version (e.g., "1.0.0") |
| `source` | object | Yes | Must be an object (strings/local paths forbidden) |
| `source.source` | string | Yes | One of: "github", "url", "npm", "pip" |

**Sources:** [eng/generate-marketplace.mjs:17-44](), [eng/generate-marketplace.mjs:63-75]()

#### External Intake Process

For community contributions of external plugins, the repository uses a specialized intake workflow [eng/external-plugin-intake.mjs:1-12](). Submissions are made via a GitHub Issue Template [ .github/ISSUE_TEMPLATE/external-plugin.yml:1-51]().

1.  **Issue Submission**: Contributor fills out the "External plugin submission" form [ .github/ISSUE_TEMPLATE/external-plugin.yml:1-7]().
2.  **Validation**: The `external-plugin-intake.mjs` script parses the issue body and validates the repository availability, public status, and provided commit SHAs or tags [eng/external-plugin-intake.mjs:82-110]().
3.  **Policy Enforcement**: The script checks if the submission follows the repository's contribution, security, and responsible AI policies [eng/external-plugin-intake.mjs:25-34]().
4.  **Quality Gates**: A dedicated workflow `external-plugin-pr-quality-gates.yml` runs automated checks using `@microsoft/vally` to ensure the external plugin manifest and structure are valid [ .github/workflows/external-plugin-pr-quality-gates.yml:76-112](), [eng/external-plugin-quality-gates.mjs:204-240]().

**Sources:** [eng/external-plugin-intake.mjs:1-110](), [ .github/ISSUE_TEMPLATE/external-plugin.yml:1-51](), [ .github/workflows/external-plugin-pr-quality-gates.yml:76-112]()

### Marketplace Structure

The generated `marketplace.json` follows this structure [eng/generate-marketplace.mjs:164-185]():

```javascript
{
  "name": "awesome-copilot",
  "metadata": {
    "description": "...",
    "version": "1.0.0",
    "pluginRoot": "./plugins"
  },
  "owner": {
    "name": "GitHub",
    "email": "copilot@github.com"
  },
  "plugins": [
    {
      "name": "gem-team",
      "source": "gem-team",
      "description": "...",
      "version": "1.0.0"
    },
    {
      "name": "external-plugin",
      "description": "...",
      "version": "1.0.0",
      "source": {
        "source": "github",
        "repo": "owner/repo",
        "path": "plugins/my-plugin"
      }
    }
  ]
}
```

**Sources:** [eng/generate-marketplace.mjs:164-185]()

## Processing Pipeline

### Execution Sequence

```mermaid
sequenceDiagram
    participant CLI as npm run build
    participant Script as generate-marketplace.mjs
    participant FS as File System
    participant Val as validateExternalPlugin
    
    CLI->>Script: Execute
    Script->>FS: readdirSync("plugins/")
    loop Local Plugins
        Script->>FS: Read plugin.json (multiple paths)
        Script->>Script: readPluginMetadata()
    end
    Script->>FS: Read plugins/external.json
    loop External Plugins
        Script->>Val: validateExternalPlugin()
    end
    Script->>Script: Sort and Merge
    Script->>FS: Write .github/plugin/marketplace.json
```

**Sources:** [eng/generate-marketplace.mjs:109-192](), [eng/external-plugin-validation.mjs:27-31]()

### Duplicate Detection

The system checks for name collisions between local and external plugins. If an external plugin has the same name as a local one, a warning is logged, but the external entry is still merged [eng/generate-marketplace.mjs:150-158]().

## Integration with Build System

### npm Script Execution

Marketplace generation is part of the standard build pipeline:

```bash
# Full build including marketplace
npm run build

# Marketplace generation only
node eng/generate-marketplace.mjs
```

**Sources:** [package.json:48](), [eng/generate-marketplace.mjs:109]()

### Build Output Location

| Output File | Purpose |
| :--- | :--- |
| `.github/plugin/marketplace.json` | Canonical registry for CLI and VS Code consumption [eng/generate-marketplace.mjs:9](). |
| `plugins/external.json` | Source of truth for all externally hosted plugins [eng/external-plugin-validation.mjs:5](). |

**Sources:** [eng/generate-marketplace.mjs:7-10](), [eng/external-plugin-validation.mjs:5]()

---

# Page: Validation Workflows and Quality Gates

# Validation Workflows and Quality Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/external-plugin.yml](.github/ISSUE_TEMPLATE/external-plugin.yml)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/check-line-endings.yml](.github/workflows/check-line-endings.yml)
- [.github/workflows/check-plugin-structure.yml](.github/workflows/check-plugin-structure.yml)
- [.github/workflows/codespell.yml](.github/workflows/codespell.yml)
- [.github/workflows/contributor-check.yml](.github/workflows/contributor-check.yml)
- [.github/workflows/contributors.yml](.github/workflows/contributors.yml)
- [.github/workflows/deploy-website.yml](.github/workflows/deploy-website.yml)
- [.github/workflows/external-plugin-approval-command.yml](.github/workflows/external-plugin-approval-command.yml)
- [.github/workflows/external-plugin-command-router.yml](.github/workflows/external-plugin-command-router.yml)
- [.github/workflows/external-plugin-intake.yml](.github/workflows/external-plugin-intake.yml)
- [.github/workflows/external-plugin-pr-quality-gates.yml](.github/workflows/external-plugin-pr-quality-gates.yml)
- [.github/workflows/external-plugin-quality-gates.yml](.github/workflows/external-plugin-quality-gates.yml)
- [.github/workflows/external-plugin-rereview-command.yml](.github/workflows/external-plugin-rereview-command.yml)
- [.github/workflows/external-plugin-rereview.yml](.github/workflows/external-plugin-rereview.yml)
- [.github/workflows/label-pr-intent.yml](.github/workflows/label-pr-intent.yml)
- [.github/workflows/pr-risk-scan-comment.yml](.github/workflows/pr-risk-scan-comment.yml)
- [.github/workflows/pr-risk-scan.yml](.github/workflows/pr-risk-scan.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/setup-labels.yml](.github/workflows/setup-labels.yml)
- [.github/workflows/skill-check-comment.yml](.github/workflows/skill-check-comment.yml)
- [.github/workflows/skill-check.yml](.github/workflows/skill-check.yml)
- [.github/workflows/skill-quality-report.yml](.github/workflows/skill-quality-report.yml)
- [.github/workflows/validate-agentic-workflows-pr.yml](.github/workflows/validate-agentic-workflows-pr.yml)
- [.github/workflows/validate-canvas-extensions.yml](.github/workflows/validate-canvas-extensions.yml)
- [.github/workflows/validate-readme.yml](.github/workflows/validate-readme.yml)
- [eng/README.md](eng/README.md)
- [eng/add-missing-contributors.mjs](eng/add-missing-contributors.mjs)
- [eng/contributor-report.mjs](eng/contributor-report.mjs)
- [eng/external-plugin-intake-state.mjs](eng/external-plugin-intake-state.mjs)
- [eng/external-plugin-intake.mjs](eng/external-plugin-intake.mjs)
- [eng/external-plugin-pr-quality-gates.mjs](eng/external-plugin-pr-quality-gates.mjs)
- [eng/external-plugin-quality-gates.mjs](eng/external-plugin-quality-gates.mjs)
- [eng/external-plugin-quality-gates.test.mjs](eng/external-plugin-quality-gates.test.mjs)
- [eng/external-plugin-validation.mjs](eng/external-plugin-validation.mjs)
- [eng/generate-marketplace.mjs](eng/generate-marketplace.mjs)
- [eng/pr-risk-scan.mjs](eng/pr-risk-scan.mjs)
- [eng/utils/graceful-shutdown.mjs](eng/utils/graceful-shutdown.mjs)
- [eng/validate-plugins.mjs](eng/validate-plugins.mjs)

</details>



This document describes the CI/CD validation system that enforces repository quality standards through automated checks on pull requests. The validation workflows ensure that generated artifacts (README.md, marketplace.json, documentation) remain synchronized with source files, that agentic workflows compile correctly, and that all contributions meet structural requirements before merging.

For information about the build scripts that generate these artifacts, see [Documentation Generation Pipeline](#11.2) and [Marketplace Generation](#11.3). For npm script automation, see [npm Scripts and Automation](#11.6). For frontmatter validation rules, see [Frontmatter and Metadata Extraction](#11.5).

## Purpose and Scope

The validation system implements a "source-of-truth" model where markdown, YAML, and JSON source files are authoritative. All generated content must be kept in sync through automated build scripts. The validation workflows serve three critical functions:

1.  **Synchronization enforcement**: Verify that contributors run `npm run build` before committing, ensuring README.md and marketplace.json reflect current source files. [.github/workflows/validate-readme.yml:41-56]()
2.  **Security boundaries**: Block untrusted compiled workflow files (`.yml`, `.lock.yml`) from being contributed directly to prevent Actions code injection. [.github/workflows/validate-agentic-workflows-pr.yml:15-35]()
3.  **Structural validation**: Enforce frontmatter requirements, file naming conventions, and schema compliance for plugins and skills. [eng/validate-plugins.mjs:1-50](), [eng/external-plugin-validation.mjs:57-100]()

Sources: [.github/workflows/validate-readme.yml:1-92](), [.github/workflows/validate-agentic-workflows-pr.yml:1-130](), [.github/pull_request_template.md:1-11]()

## Validation System Architecture

The following diagram shows how the primary validation workflows integrate into the PR lifecycle and interact with build scripts and quality checks.

**CI/CD Validation Pipeline**
```mermaid
graph TB
    subgraph "PullRequestTriggers"
        PR["Pull Request to main branch"]
        PathChanges["Changed paths?"]
    end
    
    subgraph "validate-readme.yml"
        ReadmeTrigger["Triggered on:<br/>instructions/**, agents/**,<br/>skills/**, plugins/**,<br/>workflows/**, docs/**"]
        NodeSetup1["Setup Node.js 20"]
        NpmInstall1["npm ci"]
        PluginValidate["npm run plugin:validate"]
        NpmStart["npm start<br/>(runs update-readme.mjs)"]
        GitDiff["git diff --exit-code"]
        DiffCheck{"Changes<br/>detected?"}
        CommentPR["Post PR comment<br/>with diff"]
        FailJob1["Fail workflow"]
    end
    
    subgraph "SkillCheck (Vally Lint)"
        SkillTrigger["v-lint-pr-gate.yml"]
        VallyBinary["@microsoft/vally"]
        LintReport["vally-output.txt"]
        CommentLogic["skill-check-comment.yml"]
    end
    
    PR --> PathChanges
    PathChanges -->|matches| ReadmeTrigger
    PathChanges -->|matches| SkillTrigger
    
    ReadmeTrigger --> NodeSetup1
    NodeSetup1 --> NpmInstall1
    NpmInstall1 --> PluginValidate
    PluginValidate --> NpmStart
    NpmStart --> GitDiff
    GitDiff --> DiffCheck
    DiffCheck -->|Yes| CommentPR
    CommentPR --> FailJob1
    DiffCheck -->|No| Success1["✓ Pass"]
    
    SkillTrigger --> VallyBinary
    VallyBinary --> LintReport
    LintReport --> CommentLogic
```

Sources: [.github/workflows/validate-readme.yml:1-16](), [.github/workflows/skill-check-comment.yml:1-15]()

## validate-readme.yml Workflow

This workflow enforces that all generated documentation and marketplace files remain synchronized with source content. It runs on pull requests targeting the `main` branch. [.github/workflows/validate-readme.yml:4-5]()

### Validation Steps

The workflow executes the following sequence:

1.  **Checkout code** with full history (`fetch-depth: 0`) to enable git diff comparisons. [.github/workflows/validate-readme.yml:25-28]()
2.  **Setup Node.js 20** runtime environment. [.github/workflows/validate-readme.yml:30-33]()
3.  **Install dependencies** via `npm ci`. [.github/workflows/validate-readme.yml:35-36]()
4.  **Validate plugins** using `npm run plugin:validate` (mapped to `eng/validate-plugins.mjs`). [.github/workflows/validate-readme.yml:38-39]()
5.  **Run build script** via `npm start` which executes [eng/update-readme.mjs]() to regenerate all documentation. [.github/workflows/validate-readme.yml:41-42]()
6.  **Check for changes** using `git diff --exit-code`. [.github/workflows/validate-readme.yml:44-56]()

Sources: [.github/workflows/validate-readme.yml:19-56]()

### Git Diff Detection Mechanism

The workflow uses `git diff --exit-code` to detect if the build script modified any files. [.github/workflows/validate-readme.yml:47]() If changes are detected (exit code != 0), it captures the diff for the PR comment. [.github/workflows/validate-readme.yml:50-55]()

## External Plugin Intake and Quality Gates

The repository uses an automated intake and review system for plugins residing in external repositories.

### Intake Flow
When an issue is opened using the External Plugin template, the `external-plugin-intake.yml` workflow triggers `eng/external-plugin-intake.mjs`. [eng/external-plugin-intake.mjs:82-96]()

**External Plugin Quality Logic**
```mermaid
sequenceDiagram
    participant C as Contributor
    participant GI as GitHub Issue
    participant AW as intake-workflow.yml
    participant QG as external-plugin-quality-gates.mjs
    participant V as Vally Linter

    C->>GI: Submit External Plugin Issue
    GI->>AW: Trigger Intake
    AW->>QG: runVallyLintGate(pluginRoot)
    QG->>V: runLint({ rootPath })
    V-->>QG: results (passed/findings)
    QG-->>GI: Post Results Summary
```

Sources: [eng/external-plugin-quality-gates.mjs:204-240](), [eng/external-plugin-intake.mjs:1-50]()

### Validation Rules (external-plugin-validation.mjs)

External plugins must adhere to policies defined in `EXTERNAL_PLUGIN_POLICIES`. [eng/external-plugin-validation.mjs:7-24]()

| Policy Field | Marketplace Policy | Public Submission Policy |
| :--- | :--- | :--- |
| `allowedSourceTypes` | `["github"]` | `["github"]` |
| `requireAuthor` | `true` | `true` |
| `requireRepository` | `true` | `true` |
| `requireKeywords` | `true` | `true` |
| `requireLicense` | `false` | `true` |
| `requireImmutableLocator`| `false` | `true` |

Key validation functions:
- `validatePluginName`: Ensures name is `[a-z0-9.-]+` and $\le$ 64 chars. [eng/external-plugin-validation.mjs:57-78]()
- `validateKeywords`: Checks for max 10 tags, lowercase alphanumeric/hyphens. [eng/external-plugin-validation.mjs:102-142]()
- `validateRelativePath`: Ensures `source.path` uses forward slashes and contains no `..` segments. [eng/external-plugin-validation.mjs:225-245]()

## Vally Linting and PR Comments

The `vally` linter (from `@microsoft/vally`) is the primary tool for validating skill structure. [eng/external-plugin-quality-gates.mjs:8-9]()

### Comment Automation (skill-check-comment.yml)
This workflow runs after the linter completes. It downloads artifacts and posts a summary comment. [.github/workflows/skill-check-comment.yml:22-28]() It manages two labels on the PR based on results:
- `skill-check-warning`: Applied if `warningCount > 0`. [.github/workflows/skill-check-comment.yml:104-106]()
- `skill-check-error`: Applied if `exitCode !== '0'` or `errorCount > 0`. [.github/workflows/skill-check-comment.yml:108-110]()

Sources: [.github/workflows/skill-check-comment.yml:34-112]()

## Nightly Skill Quality Scan

A daily scan runs at 3:00 AM UTC to identify regressions across the entire `skills/` and `agents/` directories. [.github/workflows/skill-quality-report.yml:3-5]()

### Author Attribution
The report script `annotateWithAuthors` uses a tiered resolution strategy:
1.  **CODEOWNERS**: Parses the `CODEOWNERS` file to map paths to @mentions. [.github/workflows/skill-quality-report.yml:65-85]()
2.  **Git Log**: Falls back to `git log --format='%aN'` for the last author. [.github/workflows/skill-quality-report.yml:104-113]()

The final report is posted to GitHub Discussions or Issues. [.github/workflows/skill-quality-report.yml:10-11]()

Sources: [.github/workflows/skill-quality-report.yml:55-182]()

## Security and Reputation Gates

### Contributor Reputation Check
The `contributor-check.yml` workflow uses the `agent-governance-toolkit` to audit PR authors. [.github/workflows/contributor-check.yml:32-41]()
- `contributor_check.py`: Evaluates profile risk. [.github/workflows/contributor-check.yml:60-63]()
- `credential_audit.py`: Scans for credential leakage. [.github/workflows/contributor-check.yml:78-81]()

If a `HIGH` or `MEDIUM` risk is detected, a hidden marker `<!-- agt-contributor-check -->` is used to track and update the risk status on the PR. [.github/workflows/contributor-check.yml:191-199]()

Sources: [.github/workflows/contributor-check.yml:15-184]()

---

# Page: Frontmatter and Metadata Extraction

# Frontmatter and Metadata Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [eng/constants.mjs](eng/constants.mjs)
- [eng/generate-website-data.mjs](eng/generate-website-data.mjs)
- [eng/update-readme.mjs](eng/update-readme.mjs)
- [eng/yaml-parser.mjs](eng/yaml-parser.mjs)
- [extensions/external.json](extensions/external.json)
- [website/scripts/a11y-audit.mjs](website/scripts/a11y-audit.mjs)
- [website/src/pages/extension/[id].astro](website/src/pages/extension/[id].astro)
- [website/src/pages/extensions.astro](website/src/pages/extensions.astro)
- [website/src/scripts/pages/card-render.ts](website/src/scripts/pages/card-render.ts)
- [website/src/scripts/pages/extensions-render.ts](website/src/scripts/pages/extensions-render.ts)
- [website/src/scripts/pages/extensions.ts](website/src/scripts/pages/extensions.ts)

</details>



## Purpose and Scope

This document covers the frontmatter parsing and metadata extraction system that powers the Awesome GitHub Copilot repository's build pipeline. The system uses `vfile-matter` to parse YAML frontmatter from markdown files and extract structured metadata for agents, skills, instructions, hooks, workflows, and plugins. This metadata drives documentation generation, marketplace compilation, and website data feeds.

The parsing system enforces validation rules, normalizes string fields, and provides type-specific extractors that understand the unique structure of each content type.

---

## Parsing Architecture

The metadata extraction system is built around a unified parsing foundation with specialized extractors for each content type. All parsers use `vfile-matter` for consistent YAML frontmatter parsing, with content-specific logic layered on top.

### System Component Diagram

Title: "Metadata Extraction Architecture"
```mermaid
graph TB
    subgraph "Source Files"
        AgentFiles["agents/*.agent.md"]
        InstructFiles["instructions/*.instructions.md"]
        SkillDirs["skills/*/SKILL.md"]
        HookDirs["hooks/*/README.md<br/>hooks/*/hooks.json"]
        WorkflowFiles["workflows/*.md"]
        PluginFiles["plugins/*/.github/plugin/plugin.json"]
    end
    
    subgraph "Core Parser - yaml-parser.mjs"
        parseFrontmatter["parseFrontmatter()<br/>vfile-matter wrapper"]
        parseYamlFile["parseYamlFile()<br/>js-yaml loader"]
        safeFileOperation["safeFileOperation()<br/>Error handler"]
    end
    
    subgraph "Type-Specific Extractors"
        extractAgentMetadata["extractAgentMetadata()<br/>name, description, tools, mcp-servers"]
        extractMcpServers["extractMcpServers()<br/>Server name array"]
        extractMcpServerConfigs["extractMcpServerConfigs()<br/>Full server configs"]
        parseSkillMetadata["parseSkillMetadata()<br/>name, description, assets"]
        parseHookMetadata["parseHookMetadata()<br/>name, description, hooks, tags, assets"]
        parseWorkflowMetadata["parseWorkflowMetadata()<br/>name, description, triggers"]
    end
    
    subgraph "Consumers"
        updateReadme["update-readme.mjs<br/>README generation"]
        genWebsite["generate-website-data.mjs<br/>JSON feeds"]
        genMarket["generate-marketplace.mjs<br/>Plugin registry"]
    end
    
    AgentFiles --> parseFrontmatter
    InstructFiles --> parseFrontmatter
    SkillDirs --> parseFrontmatter
    HookDirs --> parseFrontmatter
    WorkflowFiles --> parseFrontmatter
    PluginFiles --> parseYamlFile
    
    parseFrontmatter --> extractAgentMetadata
    parseFrontmatter --> parseSkillMetadata
    parseFrontmatter --> parseHookMetadata
    parseFrontmatter --> parseWorkflowMetadata
    
    extractAgentMetadata --> extractMcpServers
    extractAgentMetadata --> extractMcpServerConfigs
    
    safeFileOperation -.wraps.-> parseFrontmatter
    safeFileOperation -.wraps.-> parseYamlFile
    
    extractAgentMetadata --> updateReadme
    parseSkillMetadata --> updateReadme
    parseHookMetadata --> updateReadme
    parseWorkflowMetadata --> updateReadme
    
    extractAgentMetadata --> genWebsite
    parseSkillMetadata --> genWebsite
    parseWorkflowMetadata --> genWebsite
    
    parseYamlFile --> genMarket
```

**Sources:** [eng/yaml-parser.mjs:1-326](), [eng/update-readme.mjs:21-27](), [eng/generate-website-data.mjs:23-29]()

---

## Core Parsing Functions

### parseFrontmatter()

The `parseFrontmatter()` function is the foundational parser that extracts YAML frontmatter from all markdown files using the `vfile-matter` library. It wraps the parsing logic with error handling and applies field normalization.

**Function Signature:**
```javascript
function parseFrontmatter(filePath) -> object|null
```

**Behavior:**
1. Reads file content as UTF-8 [eng/yaml-parser.mjs:26-26]().
2. Creates a `VFile` instance with the content [eng/yaml-parser.mjs:27-27]().
3. Calls `matter(file)` to parse frontmatter into `file.data.matter` [eng/yaml-parser.mjs:30-33]().
4. Normalizes `name`, `title`, and `description` fields by removing trailing whitespace/newlines [eng/yaml-parser.mjs:36-50]().
5. Returns the frontmatter object or `null` on error [eng/yaml-parser.mjs:52-52]().

**Normalization Rules:**
- `name` and `title`: Removes trailing `\r\n` and trims [eng/yaml-parser.mjs:37-42]().
- `description`: Removes only trailing whitespace/newlines, preserves internal formatting [eng/yaml-parser.mjs:43-49]().

**Sources:** [eng/yaml-parser.mjs:23-57]()

---

### parseYamlFile()

The `parseYamlFile()` function parses pure YAML files (without markdown) using `js-yaml`. It is used for configuration files like `hooks.json` and plugin manifests.

**Function Signature:**
```javascript
function parseYamlFile(filePath) -> object|null
```

**Behavior:**
1. Reads file content as UTF-8 [eng/yaml-parser.mjs:302-302]().
2. Parses using `yaml.load()` with `JSON_SCHEMA` [eng/yaml-parser.mjs:303-303]().
3. Returns the parsed object or `null` on error [eng/yaml-parser.mjs:304-304]().

**Sources:** [eng/yaml-parser.mjs:299-313]()

---

### safeFileOperation()

All parsing functions are wrapped in `safeFileOperation()` to provide consistent error handling across the build pipeline.

**Function Signature:**
```javascript
function safeFileOperation(operation, filePath, defaultValue = null) -> any
```

**Behavior:**
- Executes the operation callback [eng/yaml-parser.mjs:10-10]().
- Catches errors and logs: `Error processing file ${filePath}: ${error.message}` [eng/yaml-parser.mjs:11-12]().
- Returns `defaultValue` on failure (typically `null`) [eng/yaml-parser.mjs:13-13]().

**Sources:** [eng/yaml-parser.mjs:8-15]()

---

## Content-Type Specific Extractors

### Agent Metadata Extraction

Agents require specialized extraction to parse MCP server configurations and tool arrays.

#### extractAgentMetadata()

```javascript
function extractAgentMetadata(filePath) -> object|null
```

**Returns:**
```javascript
{
  name: string|null,           // Agent display name
  description: string|null,    // Agent description
  tools: string[],             // Built-in tools (e.g., 'codebase')
  mcpServers: object           // mcp-servers configuration object
}
```

**Sources:** [eng/yaml-parser.mjs:64-80]()

---

#### extractMcpServers()

Extracts just the MCP server names (keys) from an agent's `mcp-servers` frontmatter field.

```javascript
function extractMcpServers(filePath) -> string[]
```

**Sources:** [eng/yaml-parser.mjs:87-95]()

---

#### extractMcpServerConfigs()

Extracts full MCP server configurations including type, command, args, url, and headers.

```javascript
function extractMcpServerConfigs(filePath) -> Array<{
  name: string,
  type?: string,
  command?: string,
  args?: string[],
  url?: string,
  headers?: object
}>
```

**Sources:** [eng/yaml-parser.mjs:102-120]()

---

### Agent Skill Metadata Extraction

Skills are folders containing `SKILL.md` with frontmatter and optional bundled assets.

#### parseSkillMetadata()

```javascript
function parseSkillMetadata(skillPath) -> object|null
```

**Returns:**
```javascript
{
  name: string,              // Skill name
  description: string,       // Skill description
  assets: string[],          // Relative paths to all files except SKILL.md
  path: string               // Absolute path to skill folder
}
```

**Validation:**
- Checks for existence of `SKILL.md` [eng/yaml-parser.mjs:130-133]().
- Validates presence of `name` and `description` in frontmatter [eng/yaml-parser.mjs:138-143]().
- Recursively discovers all assets in subdirectories (`references`, `assets`, `scripts`) [eng/yaml-parser.mjs:146-164]().
- Normalizes path separators to forward slashes [eng/yaml-parser.mjs:158-158]().

**Sources:** [eng/yaml-parser.mjs:127-178]()

---

### Hook Metadata Extraction

Hooks are folders containing `README.md` (with frontmatter), `hooks.json` (with event configuration), and optional bundled scripts.

#### parseHookMetadata()

```javascript
function parseHookMetadata(hookPath) -> object|null
```

**Returns:**
```javascript
{
  name: string,              // Human-readable hook name
  description: string,       // Hook description
  hooks: string[],           // Hook event names from hooks.json
  tags: string[],            // Optional categorization tags
  assets: string[],          // Bundled files except README.md
  path: string               // Absolute path to hook folder
}
```

**Hook Event Extraction:**
The function parses `hooks.json` and extracts the keys from the `hooks` object [eng/yaml-parser.mjs:205-213]().

**Sources:** [eng/yaml-parser.mjs:185-254]()

---

### Workflow Metadata Extraction

Workflows are standalone `.md` files with frontmatter containing agentic workflow configuration.

#### parseWorkflowMetadata()

```javascript
function parseWorkflowMetadata(filePath) -> object|null
```

**Returns:**
```javascript
{
  name: string,              // Workflow display name
  description: string,       // Workflow description
  triggers: string[],        // Trigger types from 'on' field
  path: string               // Absolute path to workflow file
}
```

**Trigger Extraction:**
The function parses the `on` field and extracts top-level keys or strings [eng/yaml-parser.mjs:272-283]().

**Sources:** [eng/yaml-parser.mjs:256-297]()

---

## Frontmatter Field Normalization

The parsing system applies automatic normalization to prevent issues with trailing whitespace and inconsistent formatting.

### Normalization Flow Diagram

Title: "Frontmatter Field Normalization Flow"
```mermaid
graph LR
    subgraph "Input Sources"
        WindowsEditor["Windows Editor<br/>CRLF line endings"]
        MacEditor["Mac/Linux Editor<br/>LF line endings"]
        ManualEdit["Manual YAML edits<br/>Trailing spaces"]
    end
    
    subgraph "parseFrontmatter() - yaml-parser.mjs"
        ReadFile["fs.readFileSync(filePath, 'utf8')"]
        CreateVFile["new VFile({ path, value })"]
        ParseMatter["matter(file)<br/>vfile-matter extraction"]
        NormalizeName["Normalize 'name' field<br/>.replace(/[\r\n]+$/g, '').trim()"]
        NormalizeTitle["Normalize 'title' field<br/>.replace(/[\r\n]+$/g, '').trim()"]
        NormalizeDesc["Normalize 'description' field<br/>.replace(/[\s\r\n]+$/g, '')"]
    end
    
    subgraph "Output"
        CleanFrontmatter["Clean frontmatter object<br/>No trailing whitespace"]
    end
    
    WindowsEditor --> ReadFile
    MacEditor --> ReadFile
    ManualEdit --> ReadFile
    
    ReadFile --> CreateVFile
    CreateVFile --> ParseMatter
    ParseMatter --> NormalizeName
    NormalizeName --> NormalizeTitle
    NormalizeTitle --> NormalizeDesc
    NormalizeDesc --> CleanFrontmatter
```

**Sources:** [eng/yaml-parser.mjs:26-52]()

---

## Integration with Build Pipeline

The metadata extractors are consumed by scripts that power the repository's generated artifacts.

### Build Pipeline Data Flow

Title: "Build Pipeline Metadata Flow"
```mermaid
graph TB
    subgraph "Parser Layer - yaml-parser.mjs"
        parseFrontmatter["parseFrontmatter()"]
        extractAgentMetadata["extractAgentMetadata()"]
        parseSkillMetadata["parseSkillMetadata()"]
        parseHookMetadata["parseHookMetadata()"]
        parseWorkflowMetadata["parseWorkflowMetadata()"]
    end
    
    subgraph "Consumer: update-readme.mjs"
        extractTitle["extractTitle()<br/>Uses parseFrontmatter()"]
        generateAgentsSection["generateAgentsSection()<br/>Calls extractAgentMetadata()"]
        generateSkillsSection["generateSkillsSection()<br/>Calls parseSkillMetadata()"]
    end
    
    subgraph "Consumer: generate-website-data.mjs"
        genAgents["generateAgentsData()<br/>Uses parseFrontmatter()"]
        genHooks["generateHooksData()<br/>Uses parseHookMetadata()"]
        genWorkflows["generateWorkflowsData()<br/>Uses parseWorkflowMetadata()"]
    end
    
    subgraph "Generated Outputs"
        READMEmd["README.md"]
        WebsiteJSON["website/public/data/*.json"]
    end
    
    parseFrontmatter --> extractTitle
    extractAgentMetadata --> generateAgentsSection
    parseSkillMetadata --> generateSkillsSection
    
    generateAgentsSection --> READMEmd
    generateSkillsSection --> READMEmd
    
    parseFrontmatter --> genAgents
    parseHookMetadata --> genHooks
    parseWorkflowMetadata --> genWorkflows
    
    genAgents --> WebsiteJSON
    genHooks --> WebsiteJSON
    genWorkflows --> WebsiteJSON
```

**Sources:** [eng/update-readme.mjs:21-27](), [eng/generate-website-data.mjs:23-29](), [eng/generate-website-data.mjs:70-249]()

---

## Usage Examples

### Example: Workflow Trigger Extraction

When generating the workflows table, `parseWorkflowMetadata` extracts trigger types from the `on` frontmatter field:

```javascript
// From eng/yaml-parser.mjs
function parseWorkflowMetadata(filePath) {
  const frontmatter = parseFrontmatter(filePath);
  if (!frontmatter) return null;

  const onField = frontmatter.on;
  const triggers = [];
  if (onField && typeof onField === "object") {
    triggers.push(...Object.keys(onField));
  } else if (typeof onField === "string") {
    triggers.push(onField);
  }
  
  return {
    name: frontmatter.name,
    description: frontmatter.description,
    triggers,
    path: filePath
  };
}
```

**Sources:** [eng/yaml-parser.mjs:256-297]()

---

## Error Handling

All parsing functions use the `safeFileOperation` wrapper to provide consistent error handling:

**Error Logging:**
```
Error processing file instructions/python-django.instructions.md: YAML parse error at line 5
```

**Graceful Degradation:**
- Parse errors return `null` instead of throwing [eng/yaml-parser.mjs:13-13]().
- Consumers check for `null` and skip invalid entries [eng/generate-website-data.mjs:193-195]().
- Build continues even if individual files fail to parse.

**Sources:** [eng/yaml-parser.mjs:8-15](), [eng/generate-website-data.mjs:193-195]()

---

# Page: npm Scripts and Automation

# npm Scripts and Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-website.yml](.github/workflows/build-website.yml)
- [.github/workflows/check-line-endings.yml](.github/workflows/check-line-endings.yml)
- [.github/workflows/check-plugin-structure.yml](.github/workflows/check-plugin-structure.yml)
- [.github/workflows/codespell.yml](.github/workflows/codespell.yml)
- [.github/workflows/contributors.yml](.github/workflows/contributors.yml)
- [.github/workflows/copilot-workshops-sync.lock.yml](.github/workflows/copilot-workshops-sync.lock.yml)
- [.github/workflows/copilot-workshops-sync.md](.github/workflows/copilot-workshops-sync.md)
- [.github/workflows/deploy-website.yml](.github/workflows/deploy-website.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/validate-agentic-workflows-pr.yml](.github/workflows/validate-agentic-workflows-pr.yml)
- [.github/workflows/validate-readme.yml](.github/workflows/validate-readme.yml)
- [eng/README.md](eng/README.md)
- [eng/add-missing-contributors.mjs](eng/add-missing-contributors.mjs)
- [eng/contributor-report.mjs](eng/contributor-report.mjs)
- [eng/generate-marketplace.mjs](eng/generate-marketplace.mjs)
- [eng/utils/graceful-shutdown.mjs](eng/utils/graceful-shutdown.mjs)
- [eng/validate-plugins.mjs](eng/validate-plugins.mjs)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [website/astro.config.mjs](website/astro.config.mjs)
- [website/package-lock.json](website/package-lock.json)
- [website/package.json](website/package.json)
- [website/src/components/LanguageSelect.astro](website/src/components/LanguageSelect.astro)
- [website/src/content/docs/learning-hub/github-copilot-app.md](website/src/content/docs/learning-hub/github-copilot-app.md)
- [website/src/content/docs/learning-hub/index.md](website/src/content/docs/learning-hub/index.md)
- [website/src/content/docs/learning-hub/using-automations-in-copilot-app.md](website/src/content/docs/learning-hub/using-automations-in-copilot-app.md)
- [website/src/content/docs/learning-hub/working-with-canvas-extensions.md](website/src/content/docs/learning-hub/working-with-canvas-extensions.md)
- [website/src/styles/starlight-overrides.css](website/src/styles/starlight-overrides.css)

</details>



## Purpose and Scope

This page documents the npm scripts defined in the repository's `package.json` that automate common development, validation, and build tasks. These scripts orchestrate the engineering tools in the `eng/` directory to generate documentation, validate content, and maintain repository quality.

For details about the underlying engineering scripts that these npm commands invoke, see [11.1 Engineering Scripts Overview](). For information about CI/CD validation workflows, see [11.4 Validation Workflows and Quality Gates]().

---

## Script Categories and Commands

The repository provides npm scripts organized into six functional categories, as defined in [package.json:7-24](). Each script invokes specific Node.js modules from the `eng/` directory.

### Build and Documentation Scripts

| Script | Command | Purpose |
|--------|---------|---------|
| `start` | `npm run build` | Alias for build; default entry point [package.json:8]() |
| `build` | `node ./eng/update-readme.mjs && node ./eng/generate-marketplace.mjs` | Sequentially regenerates README.md, category READMEs, and marketplace.json [package.json:9]() |
| `plugin:generate-marketplace` | `node ./eng/generate-marketplace.mjs` | Generates `marketplace.json` from plugin directories and `external.json` [package.json:19]() |

The `build` script is the primary orchestration command, executing documentation generation and marketplace synchronization in sequence. It is required for PR validation as checked in [validate-readme.yml:41-42]().

**Sources:** [package.json:7-9](), [package.json:19](), [.github/workflows/validate-readme.yml:41-42]()

### Content Creation Scripts

| Script | Command | Purpose |
|--------|---------|---------|
| `skill:create` | `node ./eng/create-skill.mjs` | Interactive CLI to scaffold new skill folder with `SKILL.md` [package.json:17]() |
| `plugin:create` | `node ./eng/create-plugin.mjs` | Interactive CLI to scaffold plugin directory with `plugin.json` [package.json:15]() |

**Sources:** [package.json:15-17]()

### Validation Scripts

| Script | Command | Purpose |
|--------|---------|---------|
| `skill:validate` | `node ./eng/validate-skills.mjs` | Validates all skills in `skills/` directory: checks frontmatter and assets [package.json:16]() |
| `plugin:validate` | `node ./eng/validate-plugins.mjs` | Validates all plugins: checks `plugin.json` schema and referenced file paths [package.json:14]() |

Validation scripts exit with code 1 if any resource fails validation checks, a behavior leveraged by CI workflows like [validate-readme.yml:38-39]().

**Sources:** [package.json:14-16](), [.github/workflows/validate-readme.yml:38-39]()

### Website Build Scripts

| Script | Command | Purpose |
|--------|---------|---------|
| `website:data` | `node ./eng/generate-website-data.mjs` | Generates JSON data files for the documentation website [package.json:20]() |
| `website:dev` | `npm run website:data && npm run --prefix website dev` | Builds data then starts Astro dev server [package.json:21]() |
| `website:build` | `npm run build && npm run website:data && npm run --prefix website build` | Full build: READMEs, marketplace, website data, and static site [package.json:22]() |
| `website:preview` | `npm run --prefix website preview` | Previews built website locally [package.json:24]() |
| `website:a11y` | `npm run website:build && npm run --prefix website a11y` | Performs accessibility audit on the built site [package.json:23]() |

**Sources:** [package.json:20-24](), [website/package.json:6-12]()

### Contributor Management Scripts

| Script | Command | Purpose |
|--------|---------|---------|
| `contributors:add` | `all-contributors add` | Adds a contributor to `.all-contributorsrc` [package.json:10]() |
| `contributors:report` | `node ./eng/contributor-report.mjs` | Generates contributor statistics report [package.json:11]() |
| `contributors:generate` | `all-contributors generate` | Regenerates README contributors table [package.json:12]() |
| `contributors:check` | `all-contributors check` | Verifies contributors are properly configured [package.json:13]() |

These scripts integrate with the `all-contributors` system to maintain the contributors table in the repository and the website.

**Sources:** [package.json:10-13]()

### Plugin Utility Scripts

| Script | Command | Purpose |
|--------|---------|---------|
| `plugin:clean` | `node ./eng/clean-materialized-plugins.mjs` | Removes materialized directories from plugin folders [package.json:18]() |

The `plugin:clean` script removes directories created by the CI materialization process, which are excluded from version control.

**Sources:** [package.json:18]()

---

## Build Script Execution Flow

The following diagram shows how `npm run build` orchestrates multiple engineering scripts to generate documentation and marketplace artifacts.

**Diagram: npm run build Orchestration with Code-Level Details**

```mermaid
graph TB
    npmBuild["npm run build<br/>(package.json:9)"]
    
    subgraph "Sequential Execution"
        updateReadme["node ./eng/update-readme.mjs"]
        genMarket["node ./eng/generate-marketplace.mjs"]
    end
    
    npmBuild --> updateReadme
    updateReadme -->|on success| genMarket
    
    subgraph "update-readme.mjs Operations"
        readResources["readResources()<br/>(Reads instructions, agents, skills)"]
        generateReadme["generateReadme()<br/>(Updates README.md)"]
        generateDocs["generateCategoryDocs()<br/>(Updates docs/README.*.md)"]
    end
    
    updateReadme --> readResources
    readResources --> generateReadme
    readResources --> generateDocs
    
    subgraph "Data Processing"
        parseFrontmatter["parseFrontmatter()<br/>(vfile-matter usage)"]
        jsYaml["js-yaml parser"]
    end
    
    readResources --> parseFrontmatter
    readResources --> jsYaml
    
    subgraph "Output Files"
        mainReadme["README.md"]
        categoryDocs["docs/README.*.md"]
        marketplace["marketplace.json"]
    end
    
    generateReadme --> mainReadme
    generateDocs --> categoryDocs
    genMarket --> marketplace
```

**Sources:** [package.json:9](), [package.json:48-50](), [.github/workflows/validate-readme.yml:41-42]()

---

## Contributor Recognition Automation

The repository automates contributor tracking using a combination of the `all-contributors` CLI and custom reporting logic.

### Contributor Reporting Logic
The `contributors:report` script [package.json:11]() executes `eng/contributor-report.mjs`. This module performs the following:
- **File Type Mapping**: Uses `TYPE_PATTERNS` to associate file paths with contribution categories like `instructions`, `agents`, `skills`, `plugins`, `infra`, and `code` [eng/contributor-report.mjs:29-71]().
- **Exclusion Logic**: Ignoled auto-generated files using `AUTO_GENERATED_PATTERNS` [eng/contributor-report.mjs:19-24]().
- **Missing Contributor Detection**: Executes `npx all-contributors check` and filters results against an `ignoreList` in `.all-contributorsrc` [eng/contributor-report.mjs:195-258]().

### Automated Workflow
The `contributors.yml` workflow runs weekly [contributors.yml:5](). It:
1. Runs `npm run contributors:check` [contributors.yml:38]().
2. If missing contributors are found, runs `npm run contributors:report` [contributors.yml:47]().
3. Regenerates the README via `npm start` [contributors.yml:54]().
4. Creates a Pull Request with the updates [contributors.yml:73-87]().

**Sources:** [package.json:11-13](), [eng/contributor-report.mjs:19-71](), [eng/contributor-report.mjs:195-258](), [.github/workflows/contributors.yml:5-87]()

---

## Content Validation Pipeline

Validation is a multi-stage process involving local npm scripts and GitHub Actions.

**Diagram: Resource Validation Pipeline**

```mermaid
graph TD
    PR["Pull Request to main"]
    
    subgraph "Local / CI Scripts"
        npmValPlugin["npm run plugin:validate<br/>(eng/validate-plugins.mjs)"]
        npmValSkill["npm run skill:validate<br/>(eng/validate-skills.mjs)"]
        npmBuild["npm run build<br/>(eng/update-readme.mjs)"]
    end
    
    PR --> npmValPlugin
    PR --> npmValSkill
    
    npmValPlugin -->|Success| npmBuild
    npmValSkill -->|Success| npmBuild
    
    npmBuild -->|Check Diff| GitDiff{"git diff --exit-code"}
    GitDiff -->|Changes Found| Fail["Fail: Generated files<br/>out of sync"]
    GitDiff -->|No Changes| Pass["Pass"]
    
    subgraph "Validation Logic"
        ajv["AJV Schema Validation"]
        vally["@microsoft/vally"]
    end
    
    npmValPlugin --> ajv
    npmValSkill --> vally
```

**Sources:** [package.json:14-16](), [package.json:42-44](), [.github/workflows/validate-readme.yml:38-56]()

---

## Website Data Generation

The `website:data` script [package.json:20]() is critical for the discovery system. It invokes `eng/generate-website-data.mjs` to transform repository content into structured JSON for the Astro website.

**Key Operations:**
- **Metadata Extraction**: Parses frontmatter from all agents, instructions, and skills.
- **Data Integration**: The generated data is consumed by the Astro build process [website/package.json:8]().
- **Workflow Integration**: The `deploy-website.yml` workflow explicitly runs `website:data` before the Astro build to ensure the static site contains the latest repository content [deploy-website.yml:46-49]().

**Sources:** [package.json:20](), [website/package.json:8](), [.github/workflows/deploy-website.yml:46-49]()

---

## Summary of npm Scripts

| Script | Command | CI Usage |
|--------|---------|----------|
| `build` | Documentation and Marketplace generation | `validate-readme.yml` [validate-readme.yml:42](), `publish.yml` [publish.yml:48]() |
| `plugin:validate` | Plugin manifest and path validation | `validate-readme.yml` [validate-readme.yml:39]() |
| `contributors:check` | Verify `.all-contributorsrc` consistency | `contributors.yml` [contributors.yml:38]() |
| `website:data` | Generate website JSON artifacts | `deploy-website.yml` [deploy-website.yml:46]() |
| `website:build` | Full build including data generation | `build-website.yml` [build-website.yml:47]() |

**Sources:** [package.json:7-24](), [.github/workflows/validate-readme.yml:39-42](), [.github/workflows/contributors.yml:38](), [.github/workflows/deploy-website.yml:46](), [.github/workflows/publish.yml:48](), [.github/workflows/build-website.yml:47]()

---

# Page: Contributing and Maintenance

# Contributing and Maintenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check-line-endings.yml](.github/workflows/check-line-endings.yml)
- [.github/workflows/check-plugin-structure.yml](.github/workflows/check-plugin-structure.yml)
- [.github/workflows/codespell.yml](.github/workflows/codespell.yml)
- [.github/workflows/contributors.yml](.github/workflows/contributors.yml)
- [.github/workflows/deploy-website.yml](.github/workflows/deploy-website.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/validate-agentic-workflows-pr.yml](.github/workflows/validate-agentic-workflows-pr.yml)
- [.github/workflows/validate-readme.yml](.github/workflows/validate-readme.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [eng/README.md](eng/README.md)
- [eng/add-missing-contributors.mjs](eng/add-missing-contributors.mjs)
- [eng/constants.mjs](eng/constants.mjs)
- [eng/contributor-report.mjs](eng/contributor-report.mjs)
- [eng/generate-marketplace.mjs](eng/generate-marketplace.mjs)
- [eng/generate-website-data.mjs](eng/generate-website-data.mjs)
- [eng/update-readme.mjs](eng/update-readme.mjs)
- [eng/utils/graceful-shutdown.mjs](eng/utils/graceful-shutdown.mjs)
- [eng/validate-plugins.mjs](eng/validate-plugins.mjs)
- [eng/yaml-parser.mjs](eng/yaml-parser.mjs)
- [extensions/external.json](extensions/external.json)
- [website/scripts/a11y-audit.mjs](website/scripts/a11y-audit.mjs)
- [website/src/pages/extension/[id].astro](website/src/pages/extension/[id].astro)
- [website/src/pages/extensions.astro](website/src/pages/extensions.astro)
- [website/src/scripts/pages/card-render.ts](website/src/scripts/pages/card-render.ts)
- [website/src/scripts/pages/extensions-render.ts](website/src/scripts/pages/extensions-render.ts)
- [website/src/scripts/pages/extensions.ts](website/src/scripts/pages/extensions.ts)

</details>



This document guides contributors through the process of adding new content to the Awesome GitHub Copilot repository and explains the automated systems that maintain repository quality. All contributions follow a standardized workflow with automated validation, build pipelines, and contributor recognition.

**Key Principles:**
- All PRs target the `staged` branch (not `main`). [AGENTS.md:198-199]()
- Content must pass automated validation before merge. [.github/workflows/validate-readme.yml:87-92]()
- Generated files (`README.md`, `marketplace.json`) must be committed. [CONTRIBUTING.md:278-281]()
- Contributors are automatically recognized via the all-contributors system. [.github/workflows/contributors.yml:1-5]()

## Contributing Guidelines

The repository follows a structured contribution workflow with specific requirements for branch targeting, file naming, and frontmatter formatting. For a detailed guide, see [Contributing Guidelines](#12.1).

### Branch and Pull Request Requirements

**Critical:** All pull requests must target the `staged` branch, not `main`. This allows for staged review before promotion to the main branch. [CONTRIBUTING.md:272-287](), [AGENTS.md:198-199](), [.github/workflows/contributors.yml:20-20]()

### Contribution Workflow

The following diagram maps the natural language contribution steps to the specific scripts and workflows that handle them in the code.

**Content Contribution to CI Pipeline**

```mermaid
graph TB
    Fork["Fork Repository"]
    Branch["Create Feature Branch (from staged)"]
    Add["Add Content File"]
    
    subgraph "Content Types"
        AddAgent["*.agent.md<br/>in agents/"]
        AddInstr["*.instructions.md<br/>in instructions/"]
        AddSkill["SKILL.md<br/>in skills/*/"]
        AddHook["README.md + hooks.json<br/>in hooks/*/"]
        AddWorkflow["*.md<br/>in workflows/"]
        AddPlugin["plugin.json<br/>in plugins/*/"]
    end
    
    Validate["npm run build<br/>(update-readme.mjs)"]
    Commit["Git Commit (including generated files)"]
    PR["Create PR to staged branch"]
    
    subgraph "GitHub Actions Workflows"
        ValidateReadme["validate-readme.yml"]
        CheckDiff["git diff --exit-code"]
    end
    
    Merge["Merge PR to staged"]
    
    Fork --> Branch
    Branch --> Add
    Add --> AddAgent
    Add --> AddInstr
    Add --> AddSkill
    Add --> AddHook
    Add --> AddWorkflow
    Add --> AddPlugin
    
    AddAgent --> Validate
    AddInstr --> Validate
    AddSkill --> Validate
    AddHook --> Validate
    AddWorkflow --> Validate
    AddPlugin --> Validate
    
    Validate --> Commit
    Commit --> PR
    PR --> ValidateReadme
    ValidateReadme --> CheckDiff
    CheckDiff -->|"Success"| Merge
```
**Sources:** [CONTRIBUTING.md:60-170](), [AGENTS.md:130-151](), [.github/workflows/validate-readme.yml:1-92]()

### File Naming and Frontmatter

All file and folder names must use lowercase with hyphens. Each content type requires specific YAML frontmatter fields extracted by `yaml-parser.mjs`. [AGENTS.md:61-129](), [eng/yaml-parser.mjs:23-57]()

| Content Type | File Pattern | Required Fields | Location |
|-------------|--------------|-----------------|----------|
| **Agent** | `*.agent.md` | `description`, `name` | `agents/` |
| **Instruction** | `*.instructions.md` | `description`, `applyTo` | `instructions/` |
| **Skill** | `SKILL.md` | `name`, `description` | `skills/*/` |
| **Hook** | `README.md` | `name`, `description` | `hooks/*/` |
| **Workflow** | `*.md` | `name`, `description`, `on`, `permissions` | `workflows/` |
| **Plugin** | `plugin.json` | `name`, `description`, `version` | `plugins/*/` |

**Sources:** [CONTRIBUTING.md:71-109](), [AGENTS.md:60-129](), [eng/yaml-parser.mjs:60-210]()

## Content Creation Workflow

The repository provides CLI tools to scaffold new resources and ensure consistency. For a full guide on using these tools, see [Content Creation Workflow](#12.2).

### Scaffolding Commands

| Command | Purpose | Code Entity / Script |
|---------|---------|--------|
| `npm run skill:create` | Create new skill folder | `scripts/create-skill.mjs` |
| `npm run plugin:create` | Create new plugin | `scripts/create-plugin.mjs` |
| `npm run build` | Update READMEs and Marketplace | `eng/update-readme.mjs` |

**Sources:** [package.json:15-17](), [AGENTS.md:50-52](), [CONTRIBUTING.md:136-139]()

## Quality Gates and Review Process

The repository employs automated validation to ensure content quality and schema compliance. For details on validation rules and pre-commit checklists, see [Quality Gates and Review Process](#12.3).

### Automated Validation Pipeline

This diagram shows how validation scripts utilize the core `yaml-parser.mjs` to enforce standards.

**Validation Logic Flow**

```mermaid
graph TB
    subgraph "Validation Entrypoints (package.json)"
        BuildCmd["npm run build"]
        SkillVal["npm run skill:validate"]
        PluginVal["npm run plugin:validate"]
    end

    subgraph "Engineering Scripts (eng/)"
        UpdateReadme["update-readme.mjs"]
        ValidateSkills["validate-skills.mjs"]
        ValidatePlugins["validate-plugins.mjs"]
        GenMarket["generate-marketplace.mjs"]
    end
    
    subgraph "Shared Parsing Logic"
        YamlParser["yaml-parser.mjs"]
        Matter["vfile-matter"]
    end
    
    BuildCmd --> UpdateReadme
    BuildCmd --> GenMarket
    SkillVal --> ValidateSkills
    PluginVal --> ValidatePlugins
    
    UpdateReadme --> YamlParser
    ValidateSkills --> YamlParser
    ValidatePlugins --> YamlParser
    YamlParser --> Matter
```
**Sources:** [eng/update-readme.mjs:22-28](), [eng/yaml-parser.mjs:1-7](), [package.json:8-16]()

## Contributor Recognition System

The repository uses the `all-contributors` specification to recognize community members. For details on how automation handles this, see [Contributor Recognition System](#12.4).

### Automated Recognition Workflow

```mermaid
graph TB
    Cron["Weekly Cron (.github/workflows/contributors.yml)"]
    Check["npm run contributors:check"]
    Report["npm run contributors:report<br/>(contributor-report.mjs)"]
    Add["npm run contributors:add<br/>(add-missing-contributors.mjs)"]
    RC[".all-contributorsrc"]
    
    Cron --> Check
    Check -->|"Missing found"| Report
    Report --> Add
    Add --> RC
```
**Sources:** [.github/workflows/contributors.yml:3-47](), [eng/contributor-report.mjs:1-10](), [eng/add-missing-contributors.mjs:1-10]()

### Contribution Types
The system automatically infers contribution types (e.g., `agents`, `skills`, `instructions`) based on the file paths modified in a PR using `TYPE_PATTERNS`. [eng/contributor-report.mjs:29-71]()

**Sources:** [eng/contributor-report.mjs:145-188](), [.github/workflows/contributors.yml:73-87]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [eng/constants.mjs](eng/constants.mjs)
- [eng/generate-website-data.mjs](eng/generate-website-data.mjs)
- [eng/update-readme.mjs](eng/update-readme.mjs)
- [eng/yaml-parser.mjs](eng/yaml-parser.mjs)
- [extensions/external.json](extensions/external.json)
- [website/scripts/a11y-audit.mjs](website/scripts/a11y-audit.mjs)
- [website/src/pages/contributors.astro](website/src/pages/contributors.astro)
- [website/src/pages/extension/[id].astro](website/src/pages/extension/[id].astro)
- [website/src/pages/extensions.astro](website/src/pages/extensions.astro)
- [website/src/scripts/pages/card-render.ts](website/src/scripts/pages/card-render.ts)
- [website/src/scripts/pages/extensions-render.ts](website/src/scripts/pages/extensions-render.ts)
- [website/src/scripts/pages/extensions.ts](website/src/scripts/pages/extensions.ts)

</details>



## Purpose and Scope

This page documents the contribution workflow, pull request requirements, and structural conventions for contributing content to the `awesome-copilot` repository. It covers the seven main content types, file naming patterns, directory organization, frontmatter schemas, and acceptance policies.

All pull requests must target the `staged` branch, not `main` [[CONTRIBUTING.md:17]](). Contributors must run `npm run build` before submitting to ensure generated documentation, website data, and the marketplace registry remain synchronized [[CONTRIBUTING.md:138]]().

---

## Contribution Workflow Overview

The contribution process follows a fork-and-branch workflow with mandatory documentation generation and automated validation:

"Contribution Workflow Diagram"
```mermaid
graph TB
    [Fork] --> [Branch]
    [Branch] --> [Create]
    [Create] --> [Build]
    [Build] --> [FixEOL]
    [FixEOL] --> [Commit]
    [Commit] --> [PR]
    [PR] --> [CI]
    [CI] --> [Review]
    [Review] --> [Merge]

    [Fork]["1. Fork Repository<br/>github/awesome-copilot"]
    [Branch]["2. Create Feature Branch<br/>from: staged"]
    [Create]["3. Create/Edit Content<br/>*.agent.md, *.instructions.md, etc."]
    [Build]["4. Run npm run build<br/>Generates README.md and website data"]
    [FixEOL]["5. Fix Line Endings<br/>bash scripts/fix-line-endings.sh"]
    [Commit]["6. Commit Changes<br/>Content + generated docs"]
    [PR]["7. Submit Pull Request<br/>target: staged branch"]
    [CI]["8. CI Validation<br/>validate-plugins.mjs, etc."]
    [Review]["9. Maintainer Review"]
    [Merge]["10. Merge to staged<br/>Later promoted to main"]
```

**Critical Requirements:**
- **Target Branch:** All PRs must target `staged` [[CONTRIBUTING.md:17]]().
- **Documentation Generation:** Run `npm run build` before committing [[AGENTS.md:35]](). This triggers `eng/update-readme.mjs` [[eng/update-readme.mjs:1-10]]() and `eng/generate-website-data.mjs` [[eng/generate-website-data.mjs:1-7]]().
- **Line Ending Normalization:** Run `bash scripts/fix-line-endings.sh` [[AGENTS.md:178]]().
- **External Plugins:** Do not edit `plugins/external.json` directly; use the [Issue Submission](#external-plugin-submission-workflow) workflow [[CONTRIBUTING.md:48]]().

**Sources:** [[CONTRIBUTING.md:1-58]](), [[AGENTS.md:196-217]](), [[README.md:42-44]]()

---

## Content Types and Directory Structure

The repository accepts seven distinct content types, each stored in dedicated directories:

| Content Type | Directory | File Pattern | Purpose |
|--------------|-----------|--------------|---------|
| **Agents** | `agents/` | `*.agent.md` | Specialized GitHub Copilot personas [[AGENTS.md:18]]() |
| **Instructions** | `instructions/` | `*.instructions.md` | Coding standards for specific file patterns [[AGENTS.md:19]]() |
| **Skills** | `skills/` | `<name>/SKILL.md` | Reusable task capabilities with assets [[AGENTS.md:20]]() |
| **Hooks** | `hooks/` | `<name>/hooks.json` | Event-driven automation scripts [[AGENTS.md:21]]() |
| **Workflows** | `workflows/` | `*.md` | AI-powered GitHub Actions [[AGENTS.md:22]]() |
| **Plugins** | `plugins/` | `<name>/plugin.json` | Bundles of agents, skills, and hooks [[AGENTS.md:23]]() |
| **Canvas Extensions**| `extensions/` | `<name>/extension.mjs`| Interactive UI experiences [[AGENTS.md:24]]() |

**Sources:** [[AGENTS.md:6-27]](), [[CONTRIBUTING.md:61-270]]()

---

## File Naming and Frontmatter

All content files follow strict naming conventions (lowercase, hyphen-separated) and require YAML frontmatter metadata parsed by `yaml-parser.mjs` [[eng/yaml-parser.mjs:23-57]]().

### 1. Agents (`*.agent.md`)
- **Required fields:** `description` (wrapped in single quotes) [[AGENTS.md:62]]().
- **Recommended fields:** `name`, `model`, `tools` [[AGENTS.md:64-65]]().
- **Format:** Defined in `CONTRIBUTING.md` [[CONTRIBUTING.md:102-129]]().

### 2. Instructions (`*.instructions.md`)
- **Required fields:** `description` (non-empty), `applyTo` (file patterns) [[AGENTS.md:69-70]]().
- **Example `applyTo`:** `'**.js, **.ts'` [[AGENTS.md:70]]().

### 3. Agent Skills (`skills/*/SKILL.md`)
- **Required fields:** `name` (must match folder name), `description` (10-1024 chars) [[AGENTS.md:76-77]]().
- **Constraint:** Bundled assets must be under 5MB [[AGENTS.md:81]]().

### 4. Canvas Extensions (`extensions/*/`)
- **Required fields:** `name`, `description`, `version` in `.github/plugin/plugin.json` [[AGENTS.md:89-91]]().
- **Convention:** `logo` must be exactly `"assets/preview.png"` [[AGENTS.md:90]]().
- **Entry Point:** Must include `extension.mjs` [[AGENTS.md:86]]().

### 5. Plugins (`plugins/*/plugin.json`)
- **Required fields:** `name`, `description`, `version` [[AGENTS.md:109-111]]().
- **Content:** Defined declaratively in `plugin.json` [[AGENTS.md:112]]().

### 6. Agentic Workflows (`workflows/*.md`)
- **Required fields:** `name`, `description`, `on`, `permissions`, `safe-outputs` [[AGENTS.md:99-101]]().
- **Constraint:** Only `.md` files are accepted; `.yml` is blocked by CI [[AGENTS.md:103]]().

**Sources:** [[AGENTS.md:60-115]](), [[CONTRIBUTING.md:72-270]](), [[eng/yaml-parser.mjs:127-178]]()

---

## External Plugin Submission Workflow

To maintain security, third-party plugins are added via a specific GitHub Issue workflow rather than direct PRs to `plugins/external.json` [[CONTRIBUTING.md:48]]().

"External Plugin Intake Sequence"
```mermaid
sequenceDiagram
    participant [Contributor]
    participant [GitHubIssue]
    participant [ValidationScript]
    participant [Maintainer]
    participant [ApprovalScript]

    [Contributor]->>[GitHubIssue]: Opens "External plugin submission" Issue
    [GitHubIssue]->>[ValidationScript]: Triggers external-plugin-intake.yml
    [ValidationScript]-->>[GitHubIssue]: Posts validation results & labels
    Note over [GitHubIssue]: If valid, labels as 'ready-for-review'
    [Maintainer]->>[GitHubIssue]: Comments /approve
    [GitHubIssue]->>[ApprovalScript]: Triggers external-plugin-approval-command.yml
    [ApprovalScript]->>[ApprovalScript]: Updates plugins/external.json
    [ApprovalScript]->>[GitHubIssue]: Closes Issue & confirms approval
```

**Submission Rules:**
- **GitHub Only:** In v1, only plugins hosted on public GitHub repositories are accepted [[CONTRIBUTING.md:48]]().
- **Validation:** `eng/generate-website-data.mjs` reads these via `readExternalPlugins` [[eng/generate-website-data.mjs:28]]().

**Sources:** [[CONTRIBUTING.md:48-50]](), [[eng/generate-website-data.mjs:28]]()

---

## Acceptance and Quality Policies

### What We Accept
We welcome contributions covering frameworks, methodologies, architecture patterns, testing strategies, and performance optimization [[CONTRIBUTING.md:25-33]]().

### What We Don't Accept
To maintain high signal, we reject:
- **RAI Violations:** Content bypassing Responsible AI guidelines [[CONTRIBUTING.md:41]]().
- **Security Risks:** Instructions that exploit vulnerabilities [[CONTRIBUTING.md:42]]().
- **Meaningless Duplication:** Content that tells Copilot to do what frontier models already do well (e.g., "generic TypeScript") without domain-specific uplift [[CONTRIBUTING.md:47]]().

### Quality Gates
- **Specific:** Instructions must be actionable, not generic [[CONTRIBUTING.md:52]]().
- **Tested:** Content must be verified within GitHub Copilot [[CONTRIBUTING.md:53]]().
- **Metadata:** All resources must have valid frontmatter as parsed by `parseFrontmatter` [[eng/yaml-parser.mjs:23]]().

**Sources:** [[CONTRIBUTING.md:23-58]](), [[AGENTS.md:54-115]](), [[eng/yaml-parser.mjs:23-57]]()

---

## Technical Data Flow: Build and Website Generation

The build system ensures all contributions are correctly indexed in the `README.md`, the `marketplace.json`, and the website data files.

"Data Generation Pipeline"
```mermaid
graph LR
    subgraph "Input Resources"
        [Agents]
        [Skills]
        [Plugins]
        [Extensions]
    end

    subgraph "Build Process (npm run build)"
        [UR]
        [GWD]
    end

    subgraph "Output Entities"
        [README]
        [WebsiteData]
    end

    [Agents] --> [UR]
    [Skills] --> [UR]
    [Extensions] --> [GWD]
    [UR] --> [README]
    [GWD] --> [WebsiteData]

    [Agents]["agents/*.agent.md"]
    [Skills]["skills/*/SKILL.md"]
    [Plugins]["plugins/*/plugin.json"]
    [Extensions]["extensions/*/extension.mjs"]
    [UR]["eng/update-readme.mjs"]
    [GWD]["eng/generate-website-data.mjs"]
    [README]["README.md"]
    [WebsiteData]["website/public/data/*.json"]
```

**Key Functions:**
- `parseFrontmatter()`: Core YAML extraction used by all build scripts [[eng/yaml-parser.mjs:23-57]]().
- `generateAgentsData()`: Extracts agent-specific fields (model, tools, mcp-servers) for the website [[eng/generate-website-data.mjs:183-238]]().
- `parseSkillMetadata()`: Validates skill folders and lists bundled assets [[eng/yaml-parser.mjs:127-178]]().
- `loadMcpRegistryNames()`: Fetches the latest MCP server list from GitHub API to provide install badges [[eng/update-readme.mjs:55-109]]().

**Sources:** [[eng/generate-website-data.mjs:1-238]](), [[eng/update-readme.mjs:1-109]](), [[eng/yaml-parser.mjs:1-178]]()

---

# Page: Content Creation Workflow

# Content Creation Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [eng/constants.mjs](eng/constants.mjs)
- [eng/generate-website-data.mjs](eng/generate-website-data.mjs)
- [eng/update-readme.mjs](eng/update-readme.mjs)
- [eng/yaml-parser.mjs](eng/yaml-parser.mjs)
- [extensions/external.json](extensions/external.json)
- [skills/make-repo-contribution/SKILL.md](skills/make-repo-contribution/SKILL.md)
- [skills/make-repo-contribution/assets/issue-template.md](skills/make-repo-contribution/assets/issue-template.md)
- [skills/make-repo-contribution/assets/pr-template.md](skills/make-repo-contribution/assets/pr-template.md)
- [website/scripts/a11y-audit.mjs](website/scripts/a11y-audit.mjs)
- [website/src/pages/extension/[id].astro](website/src/pages/extension/[id].astro)
- [website/src/pages/extensions.astro](website/src/pages/extensions.astro)
- [website/src/scripts/pages/card-render.ts](website/src/scripts/pages/card-render.ts)
- [website/src/scripts/pages/extensions-render.ts](website/src/scripts/pages/extensions-render.ts)
- [website/src/scripts/pages/extensions.ts](website/src/scripts/pages/extensions.ts)

</details>



## Purpose and Scope

This document describes the scaffolding tools, templates, and validation commands used to create new content in the Awesome GitHub Copilot repository. It covers the step-by-step workflows for adding instructions, agents, skills, plugins, hooks, and workflows, including automated scaffolding scripts, manual file creation patterns, and quality gates that enforce structural correctness before submission.

For information about the validation pipeline and CI/CD enforcement, see **Quality Gates and Review Process (12.3)**. For general contribution guidelines, see **Contributing Guidelines (12.1)**.

---

## Scaffolding Architecture

The repository provides automated scaffolding tools for content types that require complex directory structures (skills and plugins). These tools generate boilerplate files with proper frontmatter templates and directory layouts.

### Scaffolding Script Invocation

**Diagram: npm Scripts to Scaffolding Pipeline**

```mermaid
graph TB
    Developer["Developer CLI"]
    
    subgraph "package.json Scripts"
        SkillCreateScript["'skill:create'<br/>node ./eng/create-skill.mjs"]
        PluginCreateScript["'plugin:create'<br/>node ./eng/create-plugin.mjs"]
    end
    
    subgraph "Scaffolding Modules (eng/)"
        CreateSkill["'create-skill.mjs'<br/>Skill scaffolder"]
        CreatePlugin["'create-plugin.mjs'<br/>Plugin scaffolder"]
    end
    
    subgraph "Constants & Templates"
        Constants["'eng/constants.mjs'<br/>SKILLS_DIR<br/>PLUGINS_DIR"]
    end
    
    subgraph "File System Output"
        SkillOutput["'skills/my-skill/'<br/>└── SKILL.md with frontmatter"]
        PluginOutput["'plugins/my-plugin/'<br/>├── .github/plugin/plugin.json<br/>└── README.md"]
    end
    
    Developer -->|"npm run skill:create -- --name my-skill"| SkillCreateScript
    Developer -->|"npm run plugin:create -- --name my-plugin"| PluginCreateScript
    
    SkillCreateScript --> CreateSkill
    PluginCreateScript --> CreatePlugin
    
    CreateSkill --> Constants
    CreatePlugin --> Constants
    
    CreateSkill --> SkillOutput
    CreatePlugin --> PluginOutput
```

**Sources:** [package.json:45-53](), [AGENTS.md:32-53](), [CONTRIBUTING.md:136-139](), [CONTRIBUTING.md:167-170]()

---

## Content Type Creation Workflows

### Instructions Workflow

Instructions are created manually without specialized scaffolding scripts. They follow a specific file naming and frontmatter pattern.

**Creation Steps:**

1.  **Create file:** Add a new `.md` file in the `instructions/` directory [CONTRIBUTING.md:66-66]().
2.  **Name file:** Use descriptive, lowercase filenames with hyphens (e.g., `python-django.instructions.md`) [CONTRIBUTING.md:67-67]().
3.  **Add frontmatter:** Include the required `description` and `applyTo` fields [AGENTS.md:70-71]().
4.  **Write content:** Provide specific, actionable guidance for Copilot [CONTRIBUTING.md:80-84]().
5.  **Build:** Run `npm run build` to update the generated README tables [AGENTS.md:138-138]().

**Required Frontmatter Structure:**

```markdown
---
description: 'Instructions for customizing GitHub Copilot behavior for specific technologies'
applyTo: '**.js, **.ts'
---
```

**Validation Rules:**

| Field | Requirement | Reference |
| :--- | :--- | :--- |
| `description` | Required, wrapped in single quotes, non-empty | [AGENTS.md:70-70]() |
| `applyTo` | Required, specifies file pattern matching | [AGENTS.md:71-71]() |
| Filename | Must end in `.instructions.md` | [AGENTS.md:68-68]() |

**Sources:** [CONTRIBUTING.md:62-89](), [AGENTS.md:68-73]()

---

### Agents Workflow

Agents act as specialized personas and require metadata for discovery and tool access.

**Creation Steps:**

1.  **Create file:** Add a new `.agent.md` file in the `agents/` directory [CONTRIBUTING.md:95-95]().
2.  **Name file:** Use lowercase with hyphens (e.g., `react-expert.agent.md`) [CONTRIBUTING.md:96-96]().
3.  **Include frontmatter:** Add `name`, `description`, `model`, and `tools` [CONTRIBUTING.md:104-109]().
4.  **Define persona:** Create clear expertise areas and guidelines [CONTRIBUTING.md:111-130]().
5.  **Build:** Execute `npm run build` to refresh site data and READMEs [AGENTS.md:37-37]().

**Required Frontmatter Structure:**

```markdown
---
name: "Expert Name"
description: 'Brief purpose'
model: 'gpt-4o'
tools: ['codebase', 'terminalCommand']
---
```

**Sources:** [CONTRIBUTING.md:91-130](), [AGENTS.md:61-67]()

---

### Skills Workflow (Scaffolded)

Skills follow the [agentskills.io](https://agentskills.io/specification) specification and support bundled assets [AGENTS.md:83-83]().

**Creation Command:**

```bash
npm run skill:create -- --name <skill-name> --description "<description>"
```

**Creation Steps:**

1.  **Run scaffold:** Execute the `skill:create` script [AGENTS.md:52-52]().
2.  **Edit SKILL.md:** Ensure `name` matches the folder name exactly [AGENTS.md:77-77]().
3.  **Add assets:** Place scripts, templates, or references in the folder (max 5MB/file) [AGENTS.md:80-82]().
4.  **Validate:** Run `npm run skill:validate` to check frontmatter and size constraints [AGENTS.md:49-49]().
5.  **Build:** Run `npm run build` to update technical documentation [AGENTS.md:151-151]().

**Sources:** [CONTRIBUTING.md:132-140](), [AGENTS.md:74-84](), [package.json:51-52]()

---

### Plugins Workflow (Scaffolded)

Plugins group related agents and skills into installable packages.

**Creation Command:**

```bash
npm run plugin:create -- --name <plugin-name>
```

**Creation Steps:**

1.  **Run scaffold:** Execute `plugin:create` to generate the folder and `plugin.json` [AGENTS.md:46-46]().
2.  **Edit plugin.json:** Define `name`, `description`, `version`, and content references (`agents`, `skills`, `commands`) [AGENTS.md:120-126]().
3.  **Validate:** Use `npm run plugin:validate` to ensure manifest correctness [AGENTS.md:40-40]().
4.  **Generate:** Run `npm run plugin:generate-marketplace` to update `marketplace.json` [AGENTS.md:43-43]().

**Sources:** [CONTRIBUTING.md:155-163](), [AGENTS.md:120-129](), [package.json:15-15]()

---

### Hooks and Workflows

**Hooks:**
1.  **Folder:** Create in `hooks/` with a `README.md` and `hooks.json` [AGENTS.md:100-103]().
2.  **Config:** Map lifecycle events (e.g., `preToolUse`) to scripts in `hooks.json` [AGENTS.md:107-107]().
3.  **Permissions:** Ensure scripts are executable (`chmod +x`) [AGENTS.md:147-147]().

**Agentic Workflows:**
1.  **File:** Create a `.md` file in `workflows/` [AGENTS.md:112-112]().
2.  **Frontmatter:** Include `on`, `permissions`, and `safe-outputs` [AGENTS.md:113-115]().
3.  **Locking:** The system compiles these to `.lock.yml` (do not edit lock files manually) [AGENTS.md:117-117]().

---

## Build and Discovery Integration

The creation workflow is tied to the site generation pipeline, which parses metadata to create the searchable web interface.

**Diagram: Metadata Extraction and Rendering Pipeline**

```mermaid
graph TB
    subgraph "Code Entities (eng/)"
        YamlParser["'yaml-parser.mjs'<br/>parseFrontmatter()<br/>parseSkillMetadata()"]
        DataGen["'generate-website-data.mjs'<br/>generateAgentsData()<br/>generateSkillsData()"]
    end
    
    subgraph "Source Files"
        AgentFile["'agents/*.agent.md'"]
        SkillMD["'skills/*/SKILL.md'"]
    end
    
    subgraph "Site Component (website/)"
        ExtensionsRender["'extensions-render.ts'<br/>renderExtensionsHtml()"]
        ExtensionsTS["'extensions.ts'<br/>initExtensionsPage()"]
    end
    
    AgentFile --> YamlParser
    SkillMD --> YamlParser
    YamlParser --> DataGen
    DataGen -->|"JSON Output"| PublicData["'public/data/*.json'"]
    PublicData --> ExtensionsTS
    ExtensionsTS --> ExtensionsRender
    ExtensionsRender -->|"Browser UI"| DOM["Final Website Page"]
```

**Sources:** [eng/generate-website-data.mjs:23-28](), [eng/yaml-parser.mjs:23-57](), [website/src/scripts/pages/extensions-render.ts:77-199](), [website/src/scripts/pages/extensions.ts:125-201]()

---

## Pre-Submission Checklist

Before opening a Pull Request, verify the following:

1.  **Dependencies:** Ensure all build tools are available via `npm ci` [AGENTS.md:34-34]().
2.  **Validations:**
    *   `npm run plugin:validate` [AGENTS.md:40-40]()
    *   `npm run skill:validate` [AGENTS.md:49-49]()
3.  **Build:** Run `npm run build` to ensure no errors occur during README generation or site data creation [AGENTS.md:37-37]().
4.  **Formatting:** Verify that `description` fields in frontmatter are wrapped in single quotes [AGENTS.md:63-63]().

**Sources:** [AGENTS.md:32-53](), [CONTRIBUTING.md:181-190]()

---

# Page: Quality Gates and Review Process

# Quality Gates and Review Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codespellrc](.codespellrc)
- [.github/ISSUE_TEMPLATE/external-plugin.yml](.github/ISSUE_TEMPLATE/external-plugin.yml)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/check-line-endings.yml](.github/workflows/check-line-endings.yml)
- [.github/workflows/check-plugin-structure.yml](.github/workflows/check-plugin-structure.yml)
- [.github/workflows/codespell.yml](.github/workflows/codespell.yml)
- [.github/workflows/contributor-check.yml](.github/workflows/contributor-check.yml)
- [.github/workflows/contributors.yml](.github/workflows/contributors.yml)
- [.github/workflows/deploy-website.yml](.github/workflows/deploy-website.yml)
- [.github/workflows/external-plugin-approval-command.yml](.github/workflows/external-plugin-approval-command.yml)
- [.github/workflows/external-plugin-command-router.yml](.github/workflows/external-plugin-command-router.yml)
- [.github/workflows/external-plugin-intake.yml](.github/workflows/external-plugin-intake.yml)
- [.github/workflows/external-plugin-pr-quality-gates.yml](.github/workflows/external-plugin-pr-quality-gates.yml)
- [.github/workflows/external-plugin-rereview-command.yml](.github/workflows/external-plugin-rereview-command.yml)
- [.github/workflows/external-plugin-rereview.yml](.github/workflows/external-plugin-rereview.yml)
- [.github/workflows/label-pr-intent.yml](.github/workflows/label-pr-intent.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/setup-labels.yml](.github/workflows/setup-labels.yml)
- [.github/workflows/validate-agentic-workflows-pr.yml](.github/workflows/validate-agentic-workflows-pr.yml)
- [.github/workflows/validate-canvas-extensions.yml](.github/workflows/validate-canvas-extensions.yml)
- [.github/workflows/validate-readme.yml](.github/workflows/validate-readme.yml)
- [eng/README.md](eng/README.md)
- [eng/add-missing-contributors.mjs](eng/add-missing-contributors.mjs)
- [eng/contributor-report.mjs](eng/contributor-report.mjs)
- [eng/external-plugin-intake-state.mjs](eng/external-plugin-intake-state.mjs)
- [eng/external-plugin-intake.mjs](eng/external-plugin-intake.mjs)
- [eng/external-plugin-pr-quality-gates.mjs](eng/external-plugin-pr-quality-gates.mjs)
- [eng/external-plugin-quality-gates.mjs](eng/external-plugin-quality-gates.mjs)
- [eng/external-plugin-quality-gates.test.mjs](eng/external-plugin-quality-gates.test.mjs)
- [eng/external-plugin-validation.mjs](eng/external-plugin-validation.mjs)
- [eng/generate-marketplace.mjs](eng/generate-marketplace.mjs)
- [eng/utils/graceful-shutdown.mjs](eng/utils/graceful-shutdown.mjs)
- [eng/validate-plugins.mjs](eng/validate-plugins.mjs)
- [instructions/azure-naming.instructions.md](instructions/azure-naming.instructions.md)
- [skills/create-implementation-plan/SKILL.md](skills/create-implementation-plan/SKILL.md)
- [skills/github-release/SKILL.md](skills/github-release/SKILL.md)
- [skills/github-release/references/commit-classification.md](skills/github-release/references/commit-classification.md)
- [skills/github-release/references/semver-rules.md](skills/github-release/references/semver-rules.md)
- [skills/tm7-threat-model/SKILL.md](skills/tm7-threat-model/SKILL.md)
- [skills/tm7-threat-model/assets/example-minimal.tm7](skills/tm7-threat-model/assets/example-minimal.tm7)

</details>



This page documents the validation rules, automated checks, and manual review processes that ensure content quality in the `awesome-copilot` repository. Quality gates are enforced at multiple stages: pre-commit validation, automated GitHub Actions checks, and human code review.

---

## Overview of Quality Enforcement Stages

The repository enforces quality through three distinct stages, each with specific validation rules and automated checks.

```mermaid
graph TB
    subgraph "Stage 1: Pre-Commit (Local)"
        PreCommit["Pre-Commit Validation"]
        NPMInstall["npm ci"]
        NPMBuild["npm run build"]
        LineEndings["bash eng/fix-line-endings.sh"]
        PluginValidate["npm run plugin:validate"]
        SkillValidate["npm run skill:validate"]
        
        PreCommit --> NPMInstall
        NPMInstall --> NPMBuild
        NPMBuild --> PluginValidate
        NPMBuild --> SkillValidate
        PluginValidate --> LineEndings
        SkillValidate --> LineEndings
    end
    
    subgraph "Stage 2: Automated CI (GitHub Actions)"
        PRCheck["Pull Request Events"]
        ReadmeCheck["validate-readme.yml"]
        WorkflowCheck["validate-agentic-workflows-pr.yml"]
        ContributorCheck["contributor-check.yml"]
        ExtPluginCheck["external-plugin-pr-quality-gates.yml"]
        
        PRCheck --> ReadmeCheck
        PRCheck --> WorkflowCheck
        PRCheck --> ContributorCheck
        PRCheck --> ExtPluginCheck
    end
    
    subgraph "Stage 3: Human Review"
        CodeReview["Maintainer Review"]
        ChecklistAgent["Agent frontmatter check"]
        ChecklistPlugin["Plugin manifest check"]
        ChecklistWorkflow["AWF source check"]
        
        CodeReview --> ChecklistAgent
        CodeReview --> ChecklistPlugin
        CodeReview --> ChecklistWorkflow
    end
    
    LineEndings --> PRCheck
    ReadmeCheck --> CodeReview
```

**Sources:** [.github/workflows/validate-readme.yml:1-17](), [.github/pull_request_template.md:1-10](), [.github/workflows/publish.yml:41-52]()

---

## Pre-Commit Validation (Stage 1)

Before submitting a pull request, contributors must run a series of local validation commands. These checks ensure files are properly formatted and generated artifacts are up-to-date.

### Required Pre-Commit Steps

| Step | Command | Purpose | Reference |
|------|---------|---------|-------------|
| 1. Install Dependencies | `npm ci` | Install exact versions from `package-lock.json` | [.github/workflows/validate-readme.yml:36]() |
| 2. Generate Artifacts | `npm start` | Update `README.md` and category documentation | [.github/pull_request_template.md:9]() |
| 3. Validate Plugins | `npm run plugin:validate` | Verify `plugin.json` structure | [.github/workflows/validate-readme.yml:39]() |
| 4. Normalize Line Endings | `bash eng/fix-line-endings.sh` | Convert CRLF → LF for consistency | [.github/workflows/publish.yml:51-52]() |
| 5. Spell Check | `npx codespell` | Verify technical terms and avoid typos | [.codespellrc:1-70]() |

**Sources:** [.github/pull_request_template.md:1-10](), [.github/workflows/publish.yml:41-52](), [.codespellrc:65-70]()

---

## Automated CI Quality Gates (Stage 2)

GitHub Actions workflows enforce additional quality gates that run automatically on pull requests.

### README and Plugin Validation
The `validate-readme.yml` workflow ensures that the `README.md` in the PR is in sync with the source files. It runs `npm start` and fails if any `git diff` is detected, requiring the contributor to commit the generated changes locally.

**Sources:** [.github/workflows/validate-readme.yml:41-56](), [.github/workflows/validate-readme.yml:87-92]()

### Contributor Reputation Check
The `contributor-check.yml` workflow utilizes scripts from the `microsoft/agent-governance-toolkit` to perform automated audits:
- **Profile Check**: Evaluates the contributor's GitHub profile risk level via `contributor_check.py`.
- **Credential Audit**: Scans for potential credential leaks via `credential_audit.py`.
- **Risk Reporting**: Posts a warning comment if the overall risk is `MEDIUM` or `HIGH`.

**Sources:** [.github/workflows/contributor-check.yml:32-41](), [.github/workflows/contributor-check.yml:163-184](), [.github/workflows/contributor-check.yml:190-200]()

### External Plugin Quality Gates
When `plugins/external.json` is modified, the `external-plugin-pr-quality-gates.yml` workflow triggers a deep validation of the remote plugin source:
1. **Change Detection**: Uses `detect-changed-plugins` to isolate the specific plugin entry being added or updated.
2. **Vally Linting**: Runs `@microsoft/vally` against the remote repository to ensure the `plugin.json` and skills meet technical standards.
3. **Canvas Validation**: If the plugin contains the `canvas` keyword, it verifies the existence of `assets/preview.png`.

**Sources:** [.github/workflows/external-plugin-pr-quality-gates.yml:18-74](), [eng/external-plugin-quality-gates.mjs:8-12](), [eng/external-plugin-quality-gates.mjs:204-240]()

---

## Manual Code Review Process (Stage 3)

### External Plugin Intake Workflow
External plugins follow a specialized intake process initiated by a GitHub Issue.

```mermaid
sequenceDiagram
    participant C as Contributor
    participant I as GitHub Issue
    participant V as external-plugin-intake.mjs
    participant M as Maintainer
    
    C->>I: Submit issue using external-plugin.yml template
    Note over I: Contains metadata (repo, ref, sha, checklist)
    I->>V: Triggered by Issue Event
    V->>V: parseIssueFormSections()
    V->>V: validateExternalPlugin()
    V->>I: Post validation report / Check for duplicates
    M->>I: /approve-plugin command
    Note over I: Triggers approval automation
    V->>I: Merges entry into plugins/external.json
```

**Sources:** [eng/external-plugin-intake.mjs:9-51](), [eng/external-plugin-intake.mjs:82-96](), [eng/external-plugin-validation.mjs:235-270]()

### Content Acceptance Criteria
Maintainers verify submissions against the PR checklist:
- **Directory Placement**: Files must be in the correct folder (e.g., `agents/`, `skills/`, `prompts/`).
- **Naming Conventions**: Files must follow suffix rules (e.g., `.agent.md`, `.prompt.md`).
- **Policy Compliance**: Must follow the repository's contribution, security, and responsible AI policies.
- **Immutable Locators**: External plugins must provide a 40-character commit SHA or an immutable release tag, not a branch.

**Sources:** [.github/pull_request_template.md:1-10](), [eng/external-plugin-intake.mjs:25-34](), [eng/external-plugin-validation.mjs:275-295]()

---

## Validation Code Reference

This section maps quality gate concepts to the code entities implementing them.

### Plugin Validation Policies
The `eng/external-plugin-validation.mjs` script defines two tiers of validation: `marketplace` (default) and `publicSubmission` (strict).

```mermaid
classDiagram
    class EXTERNAL_PLUGIN_POLICIES {
        +marketplace
        +publicSubmission
    }
    class ExternalValidator {
        +validatePluginName(name)
        +validateHttpsUrl(url)
        +validateAuthor(author)
        +validateImmutableLocator(source)
    }
    EXTERNAL_PLUGIN_POLICIES --> ExternalValidator : defines constraints
```

**Sources:** [eng/external-plugin-validation.mjs:7-24](), [eng/external-plugin-validation.mjs:57-78](), [eng/external-plugin-validation.mjs:275-295]()

### Contributor Recognition Logic
The `eng/contributor-report.mjs` script ensures quality in the `all-contributors` system by filtering out non-substantive changes.

| Component | Logic | File |
|-----------|-------|------|
| **Auto-Generated Filter** | `isAutoGeneratedFile()` ignores `README.md` and `*.generated.md` | [eng/contributor-report.mjs:135-137]() |
| **Contribution Typing** | `getFileContributionType()` maps paths to `skills`, `agents`, or `infra` | [eng/contributor-report.mjs:145-155]() |
| **Ignore List** | `getMissingContributors()` respects the `ignoreList` in `.all-contributorsrc` | [eng/contributor-report.mjs:195-202]() |

**Sources:** [eng/contributor-report.mjs:19-24](), [eng/contributor-report.mjs:29-71](), [eng/contributor-report.mjs:195-212]()

---

# Page: Contributor Recognition System

# Contributor Recognition System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [.github/workflows/check-line-endings.yml](.github/workflows/check-line-endings.yml)
- [.github/workflows/check-plugin-structure.yml](.github/workflows/check-plugin-structure.yml)
- [.github/workflows/codespell.yml](.github/workflows/codespell.yml)
- [.github/workflows/contributors.yml](.github/workflows/contributors.yml)
- [.github/workflows/deploy-website.yml](.github/workflows/deploy-website.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/validate-agentic-workflows-pr.yml](.github/workflows/validate-agentic-workflows-pr.yml)
- [.github/workflows/validate-readme.yml](.github/workflows/validate-readme.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [eng/README.md](eng/README.md)
- [eng/add-missing-contributors.mjs](eng/add-missing-contributors.mjs)
- [eng/contributor-report.mjs](eng/contributor-report.mjs)
- [eng/generate-marketplace.mjs](eng/generate-marketplace.mjs)
- [eng/utils/graceful-shutdown.mjs](eng/utils/graceful-shutdown.mjs)
- [eng/validate-plugins.mjs](eng/validate-plugins.mjs)
- [website/src/pages/contributors.astro](website/src/pages/contributors.astro)

</details>



This document describes the contributor recognition system that automatically tracks, categorizes, and acknowledges contributions to the repository. The system uses the [all-contributors](https://allcontributors.org/) specification to maintain a comprehensive list of contributors in [.all-contributorsrc](.all-contributorsrc) and generates contributor badges in [README.md](README.md).

For information about contributing content to the repository, see [12.1 Contributing Guidelines]. For details about the validation and quality gates that complement this system, see [12.3 Quality Gates and Review Process].

## System Architecture

The contributor recognition system consists of configuration management through `.all-contributorsrc`, automated detection via GitHub Actions, reporting utilities, and manual maintainer tools. These components work together to ensure all contributors are properly recognized.

### System Flow and Code Entities

```mermaid
graph TB
    subgraph "Configuration Space"
        AllContribRC[".all-contributorsrc"]
        TypeDefs["types:<br/>instructions, agents,<br/>skills, plugins, etc."]
        IgnoreList["ignoreList:<br/>bots and excluded users"]
    end
    
    subgraph "Automation Space"
        Action[".github/workflows/contributors.yml"]
        CheckStep["npm run contributors:check"]
        ReportStep["npm run contributors:report"]
        UpdateReadme["npm start"]
    end
    
    subgraph "Code Entity Space (Logic)"
        ReportMjs["eng/contributor-report.mjs"]
        AddMjs["eng/add-missing-contributors.mjs"]
        
        GetMissing["getMissingContributors()"]
        InferTypes["getContributionTypes()"]
        FilePatterns["TYPE_PATTERNS"]
        GlobMatch["matchGlob()"]
    end
    
    AllContribRC --> TypeDefs
    AllContribRC --> IgnoreList
    
    Action --> CheckStep
    Action --> ReportStep
    Action --> UpdateReadme
    
    CheckStep --> GetMissing
    ReportStep --> ReportMjs
    UpdateReadme --> UpdateReadmeMjs["eng/update-readme.mjs"]
    
    ReportMjs --> GetMissing
    AddMjs --> GetMissing
    AddMjs --> InferTypes
    
    InferTypes --> FilePatterns
    FilePatterns --> GlobMatch
    
    GetMissing --> AllContribRC
```

**Sources:** [.all-contributorsrc:1-47](), [.github/workflows/contributors.yml:1-87](), [eng/contributor-report.mjs:1-71](), [package.json:10-13]()

## All-Contributors Configuration

The [.all-contributorsrc](.all-contributorsrc) file stores contributor metadata and configuration using the all-contributors specification. This configuration drives both badge generation in the README and contribution tracking.

### Configuration Structure

| Field | Type | Purpose | Example |
|-------|------|---------|---------|
| `projectName` | string | Repository name | `"awesome-copilot"` |
| `projectOwner` | string | GitHub owner | `"github"` |
| `files` | array | Files to update with badges | `["README.md", "website/src/pages/contributors.astro"]` |
| `imageSize` | number | Avatar pixel dimensions | `100` |
| `commit` | boolean | Auto-commit changes | `false` (manual control) |
| `contributorsPerLine` | number | Table layout | `7` |
| `types` | object | Contribution type definitions | Custom types + defaults |
| `ignoreList` | array | Excluded usernames | Bots and AI agents |

**Sources:** [.all-contributorsrc:1-16](), [.all-contributorsrc:39-46]()

### Custom Contribution Types

The repository defines five custom contribution types that extend the all-contributors defaults. These types map directly to the repository's content structure and use specific symbols for recognition.

| Contribution Type | Symbol | Description |
|-------------------|--------|-------------|
| `instructions` | 🧭 | Custom instructions for GitHub Copilot |
| `prompts` | ⌨️ | Reusable prompts for GitHub Copilot |
| `agents` | 🎭 | Specialized agents for GitHub Copilot |
| `skills` | 🧰 | Specialized skills for GitHub Copilot |
| `plugins` | 🎁 | Curated plugins for GitHub Copilot |

**Sources:** [.all-contributorsrc:17-38]()

### Ignore List

The `ignoreList` array excludes automated accounts and AI models from contributor recognition. This is enforced by `getMissingContributors` in [eng/contributor-report.mjs:249-258]().

```json
"ignoreList": [
  "dependabot[bot]",
  "github-actions[bot]",
  "allcontributors[bot]",
  "Copilot",
  "Claude"
]
```

**Sources:** [.all-contributorsrc:39-45](), [eng/contributor-report.mjs:201-202]()

## Contribution Type Inference

The system automatically determines contribution types by analyzing file paths in merged pull requests. This inference uses glob pattern matching to classify files into categories defined in `TYPE_PATTERNS`.

### File Pattern Mapping

The `TYPE_PATTERNS` object in [eng/contributor-report.mjs:29-71]() defines the mapping between directory structures and contribution categories:

| Contribution Type | File Patterns |
|------------------|---------------|
| `instructions` | `instructions/*.instructions.md` |
| `agents` | `chatmodes/*.chatmode.md`, `agents/*.agent.md` |
| `skills` | `skills/` |
| `plugins` | `plugins/**/plugin.json` |
| `doc` | `docs/**/*.md`, `CONTRIBUTING.md`, `*.md`, etc. |
| `infra` | `.github/workflows/**/*.yml`, `**/*.yaml` |
| `maintenance` | `package*.json`, `tsconfig*.json`, etc. |
| `code` | `**/*.js`, `**/*.ts`, `**/*.mjs`, `**/*.py` |

**Sources:** [eng/contributor-report.mjs:29-71]()

### Pattern Matching Implementation

The system uses a custom glob-to-regex converter for deterministic pattern matching without external dependencies for the regex generation logic.

```mermaid
graph LR
    subgraph "Logic Flow"
        Path["File Path"]
        Glob["Glob Pattern"]
        G2R["globToRegExp()"]
        Match["matchGlob()"]
        Result["Contribution Type"]
    end

    subgraph "Implementation Entities"
        ReportMjs_Logic["eng/contributor-report.mjs"]
        G2R_Fn["globToRegExp() line 81"]
        Match_Fn["matchGlob() line 112"]
        Type_Fn["getFileContributionType() line 145"]
    end

    Path --> Match_Fn
    Glob --> G2R_Fn
    G2R_Fn --> Match_Fn
    Match_Fn --> Type_Fn
    Type_Fn --> Result
```

The `globToRegExp` function [eng/contributor-report.mjs:81-104]() translates standard glob wildcards:
- `**` is converted to a placeholder and then to `.*` [eng/contributor-report.mjs:98-100]().
- `*` is converted to `[^/]*` to match within a single directory level [eng/contributor-report.mjs:99]().
- `?` is converted to `.` [eng/contributor-report.mjs:101]().

**Sources:** [eng/contributor-report.mjs:81-128]()

### Type Aggregation

The `getContributionTypes` function [eng/contributor-report.mjs:163-188]() aggregates types across all files in a contribution while ignoring auto-generated files.

1. **Filtering**: Files matching `AUTO_GENERATED_PATTERNS` (e.g., `README.md`, `docs/README.*.md`, `docs/*.generated.md`) are skipped [eng/contributor-report.mjs:19-24](), [eng/contributor-report.mjs:168-170]().
2. **Mapping**: Each file is passed to `getFileContributionType` [eng/contributor-report.mjs:173]().
3. **Defaulting**: If no specific types are found for substantive changes, it defaults to `code` [eng/contributor-report.mjs:183-185]().

**Sources:** [eng/contributor-report.mjs:19-24](), [eng/contributor-report.mjs:163-188]()

## Automated Weekly Workflow

The [.github/workflows/contributors.yml](.github/workflows/contributors.yml) workflow runs weekly to detect and add missing contributors automatically.

### Workflow Execution Flow

| Step | Action | Code Reference |
|------|--------|----------------|
| **Trigger** | Scheduled for Sundays at 3am UTC | [.github/workflows/contributors.yml:5]() |
| **Check** | Runs `npm run contributors:check` | [.github/workflows/contributors.yml:38]() |
| **Report** | If check fails, runs `npm run contributors:report` | [.github/workflows/contributors.yml:47]() |
| **Summary** | Appends report to `$GITHUB_STEP_SUMMARY` | [.github/workflows/contributors.yml:48]() |
| **Regen** | Runs `npm start` to update README and website data | [.github/workflows/contributors.yml:54]() |
| **PR** | Creates a PR to the `main` branch with updates | [.github/workflows/contributors.yml:74-87]() |

**Sources:** [.github/workflows/contributors.yml:1-87]()

## Contributor Detection and Reporting

The `getMissingContributors` function [eng/contributor-report.mjs:195-289]() is the core logic for identifying users who have merged PRs but are not yet in the recognition system.

### Detection Logic
1. **CLI Invocation**: It executes `npx all-contributors check` [eng/contributor-report.mjs:208-212]().
2. **Parsing**: It parses the CLI output to find the "Missing contributors" section [eng/contributor-report.mjs:216-218]().
3. **Filtering**: It cross-references the findings with the `ignoreList` from `.all-contributorsrc` [eng/contributor-report.mjs:249-258]().

**Sources:** [eng/contributor-report.mjs:195-289]()

## npm Scripts Reference

The following scripts in [package.json](package.json) facilitate the contributor management process:

| Script | Command | Purpose |
|--------|---------|---------|
| `contributors:add` | `all-contributors add` | Manually add a contributor to the config |
| `contributors:report` | `node ./eng/contributor-report.mjs` | Generate a markdown report of missing contributors |
| `contributors:generate` | `all-contributors generate` | Update the contributor tables in README and website |
| `contributors:check` | `all-contributors check` | Verify if all GitHub contributors are in the config |

**Sources:** [package.json:10-13]()

---

# Page: Canvas Extensions

# Canvas Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [agents/workshop-ta.agent.md](agents/workshop-ta.agent.md)
- [eng/constants.mjs](eng/constants.mjs)
- [eng/generate-website-data.mjs](eng/generate-website-data.mjs)
- [eng/update-readme.mjs](eng/update-readme.mjs)
- [eng/yaml-parser.mjs](eng/yaml-parser.mjs)
- [extensions/accessibility-kanban/extension.mjs](extensions/accessibility-kanban/extension.mjs)
- [extensions/accessibility-kanban/public/index.html](extensions/accessibility-kanban/public/index.html)
- [extensions/arcade-canvas/assets/preview.png](extensions/arcade-canvas/assets/preview.png)
- [extensions/backlog-swipe-triage/assets/preview.png](extensions/backlog-swipe-triage/assets/preview.png)
- [extensions/backrooms-canvas/.github/plugin/plugin.json](extensions/backrooms-canvas/.github/plugin/plugin.json)
- [extensions/backrooms-canvas/README.md](extensions/backrooms-canvas/README.md)
- [extensions/backrooms-canvas/assets/icon.png](extensions/backrooms-canvas/assets/icon.png)
- [extensions/backrooms-canvas/assets/preview.png](extensions/backrooms-canvas/assets/preview.png)
- [extensions/backrooms-canvas/copilot-extension.json](extensions/backrooms-canvas/copilot-extension.json)
- [extensions/backrooms-canvas/extension.mjs](extensions/backrooms-canvas/extension.mjs)
- [extensions/backrooms-canvas/game/index.html](extensions/backrooms-canvas/game/index.html)
- [extensions/backrooms-canvas/game/webview.js](extensions/backrooms-canvas/game/webview.js)
- [extensions/backrooms-canvas/materials/carpet.jpg](extensions/backrooms-canvas/materials/carpet.jpg)
- [extensions/backrooms-canvas/materials/ceiling.jpg](extensions/backrooms-canvas/materials/ceiling.jpg)
- [extensions/chromium-control-canvas/assets/preview.png](extensions/chromium-control-canvas/assets/preview.png)
- [extensions/color-orb/extension.mjs](extensions/color-orb/extension.mjs)
- [extensions/color-orb/package-lock.json](extensions/color-orb/package-lock.json)
- [extensions/diagram-viewer/extension.mjs](extensions/diagram-viewer/extension.mjs)
- [extensions/diagram-viewer/package-lock.json](extensions/diagram-viewer/package-lock.json)
- [extensions/external.json](extensions/external.json)
- [extensions/release-notes-showcase/.github/plugin/plugin.json](extensions/release-notes-showcase/.github/plugin/plugin.json)
- [extensions/release-notes-showcase/assets/preview.png](extensions/release-notes-showcase/assets/preview.png)
- [extensions/signals-dashboard/.github/plugin/plugin.json](extensions/signals-dashboard/.github/plugin/plugin.json)
- [extensions/signals-dashboard/assets/preview.png](extensions/signals-dashboard/assets/preview.png)
- [extensions/signals-dashboard/extension.mjs](extensions/signals-dashboard/extension.mjs)
- [extensions/site-studio/assets/preview.png](extensions/site-studio/assets/preview.png)
- [extensions/site-studio/extension.mjs](extensions/site-studio/extension.mjs)
- [extensions/site-studio/package.json](extensions/site-studio/package.json)
- [extensions/token-pacman/assets/preview.png](extensions/token-pacman/assets/preview.png)
- [extensions/where-was-i/extension.mjs](extensions/where-was-i/extension.mjs)
- [extensions/work-hub/.github/plugin/plugin.json](extensions/work-hub/.github/plugin/plugin.json)
- [extensions/work-hub/README.md](extensions/work-hub/README.md)
- [extensions/work-hub/assets/preview.png](extensions/work-hub/assets/preview.png)
- [extensions/work-hub/data.mjs](extensions/work-hub/data.mjs)
- [extensions/work-hub/extension.mjs](extensions/work-hub/extension.mjs)
- [extensions/work-hub/package.json](extensions/work-hub/package.json)
- [extensions/work-hub/renderer.mjs](extensions/work-hub/renderer.mjs)
- [plugins/the-workshop/.github/plugin/plugin.json](plugins/the-workshop/.github/plugin/plugin.json)
- [plugins/the-workshop/README.md](plugins/the-workshop/README.md)
- [skills/bench-read/SKILL.md](skills/bench-read/SKILL.md)
- [skills/desk-journal/SKILL.md](skills/desk-journal/SKILL.md)
- [skills/desk-open/SKILL.md](skills/desk-open/SKILL.md)
- [skills/signal-write/SKILL.md](skills/signal-write/SKILL.md)
- [skills/workshop-create/SKILL.md](skills/workshop-create/SKILL.md)
- [website/scripts/a11y-audit.mjs](website/scripts/a11y-audit.mjs)
- [website/src/pages/extension/[id].astro](website/src/pages/extension/[id].astro)
- [website/src/pages/extensions.astro](website/src/pages/extensions.astro)
- [website/src/scripts/pages/card-render.ts](website/src/scripts/pages/card-render.ts)
- [website/src/scripts/pages/extensions-render.ts](website/src/scripts/pages/extensions-render.ts)
- [website/src/scripts/pages/extensions.ts](website/src/scripts/pages/extensions.ts)

</details>



Canvas Extensions are interactive, web-based UI experiences built using the Copilot SDK that live alongside GitHub Copilot Chat. Unlike static text responses, these extensions allow agents to present complex data, dashboards, and interactive tools directly within the IDE or web interface [AGENTS.md:24-24]().

This page provides a high-level overview of how Canvas Extensions are structured, registered, and discovered. For deep technical implementation details, see the child pages linked below.

## Core Architecture

Canvas Extensions follow a specific directory and entry-point pattern to ensure compatibility with the Copilot ecosystem.

### Entry Point and SDK Integration
Each extension must reside in its own folder under the `extensions/` directory and contain an `extension.mjs` file [AGENTS.md:87-87](). This file typically utilizes `@github/copilot-sdk/extension` to manage session lifecycles and render the interactive canvas [extensions/signals-dashboard/extension.mjs:12-12]().

Key architectural components include:
*   **Session Management**: Using `joinSession()` to connect the UI to the active agent conversation [extensions/signals-dashboard/extension.mjs:12-12]().
*   **HTTP Server**: Extensions often spin up a local node server to serve assets or handle dynamic requests from the canvas [extensions/signals-dashboard/extension.mjs:6-6]().
*   **Security**: Implementation of capability tokens and cross-site request checks to ensure safe interaction between the IDE and the extension.

For detailed architecture and SDK usage, see **[Extension Architecture and SDK](#13.1)**.

### Natural Language to Code Mapping: Extension Lifecycle

The following diagram illustrates how natural language requests for interactive views map to specific code entities and files within the extension system.

```mermaid
graph TD
    User["User: 'Open the signals dashboard'"] -- "Invokes Agent" --> TA["workshop-ta.agent.md"]
    TA -- "References Extension" --> Plugin["plugin.json"]
    
    subgraph "Code Entity Space"
        Plugin -- "points to" --> Entry["extension.mjs"]
        Entry -- "imports" --> SDK["@github/copilot-sdk/extension"]
        Entry -- "calls" --> JS["joinSession()"]
        Entry -- "calls" --> CC["createCanvas()"]
    end
    
    JS -- "Manages" --> Session["Interactive Session"]
    CC -- "Renders" --> UI["Canvas UI (React/HTML)"]

    style Entry stroke-width:2px
    style Plugin stroke-width:2px
```
**Sources:** [extensions/signals-dashboard/extension.mjs:12-12](), [agents/workshop-ta.agent.md:109-114](), [plugins/the-workshop/.github/plugin/plugin.json:28-32]()

## Registration and Metadata

Extensions are registered via a `plugin.json` file located in the `.github/plugin/` subdirectory of the extension folder [AGENTS.md:88-88](). This manifest defines the extension's identity and visual assets.

### Manifest Requirements
The repository enforces several conventions for extension metadata:
*   **`name`**: Must match the extension's folder name [CONTRIBUTING.md:147-147]().
*   **`logo`**: Must point exactly to `"assets/preview.png"` [AGENTS.md:91-91]().
*   **`extensions`**: Must be set to `"."` in the source manifest; the build system materializes this for distribution [AGENTS.md:92-92]().

### Build System Integration
The build script `eng/generate-website-data.mjs` scans the `extensions/` directory to extract metadata for the documentation site and marketplace. It specifically checks for the existence of `extension.mjs` entry points across several candidate paths [eng/generate-website-data.mjs:38-46]().

**Sources:** [CONTRIBUTING.md:143-150](), [AGENTS.md:88-96](), [eng/generate-website-data.mjs:38-46]()

## Discovery and Marketplace

Canvas Extensions are distributed as part of the broader Copilot Plugin ecosystem. Users can discover them through the website's extension gallery or install them via the Copilot CLI.

| Feature | Description | Code Reference |
| :--- | :--- | :--- |
| **Marketplace** | Extensions are aggregated into `marketplace.json` during the build process. | [AGENTS.md:127-127]() |
| **CLI Installation** | Extensions can be installed using `copilot plugin install <name>@awesome-copilot`. | [agents/workshop-ta.agent.md:118-120]() |
| **Website Preview** | The `extensions.astro` page provides a visual gallery using `assets/preview.png`. | [eng/generate-website-data.mjs:35-36]() |

### Code Mapping: Data Generation Flow

This diagram shows how source code metadata is transformed into the discovery interface.

```mermaid
graph LR
    subgraph "Source Space"
        ExtDir["extensions/signals-dashboard/"]
        Meta["plugin.json"]
        Preview["assets/preview.png"]
    end

    subgraph "Processing Space"
        GenScript["generate-website-data.mjs"]
        Parser["yaml-parser.mjs"]
    end

    subgraph "Discovery Space"
        WebData["website/public/data/"]
        Marketplace["marketplace.json"]
    end

    ExtDir --> GenScript
    Meta --> Parser
    Parser --> GenScript
    GenScript --> WebData
    GenScript --> Marketplace
```
**Sources:** [eng/generate-website-data.mjs:16-36](), [eng/yaml-parser.mjs:23-57](), [AGENTS.md:127-128]()

## Examples and Use Cases

The repository contains several reference implementations demonstrating the versatility of Canvas Extensions:
*   **Signals Dashboard**: A live dashboard for multi-agent coordination, showing desk status and "honesty gaps" [extensions/signals-dashboard/extension.mjs:1-4]().
*   **Accessibility Kanban**: An interactive board for managing accessibility-related tasks [extensions/accessibility-kanban/extension.mjs]().
*   **Backrooms Canvas**: A 3D webview-based game experience within the Copilot interface [extensions/backrooms-canvas/extension.mjs]().

For a full list of examples and their configurations, see **[Extension Examples and Use Cases](#13.2)**.

---

# Page: Extension Architecture and SDK

# Extension Architecture and SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/workshop-ta.agent.md](agents/workshop-ta.agent.md)
- [extensions/accessibility-kanban/extension.mjs](extensions/accessibility-kanban/extension.mjs)
- [extensions/accessibility-kanban/public/index.html](extensions/accessibility-kanban/public/index.html)
- [extensions/arcade-canvas/assets/preview.png](extensions/arcade-canvas/assets/preview.png)
- [extensions/backlog-swipe-triage/assets/preview.png](extensions/backlog-swipe-triage/assets/preview.png)
- [extensions/chromium-control-canvas/assets/preview.png](extensions/chromium-control-canvas/assets/preview.png)
- [extensions/color-orb/extension.mjs](extensions/color-orb/extension.mjs)
- [extensions/color-orb/package-lock.json](extensions/color-orb/package-lock.json)
- [extensions/diagram-viewer/extension.mjs](extensions/diagram-viewer/extension.mjs)
- [extensions/diagram-viewer/package-lock.json](extensions/diagram-viewer/package-lock.json)
- [extensions/release-notes-showcase/.github/plugin/plugin.json](extensions/release-notes-showcase/.github/plugin/plugin.json)
- [extensions/release-notes-showcase/assets/preview.png](extensions/release-notes-showcase/assets/preview.png)
- [extensions/signals-dashboard/.github/plugin/plugin.json](extensions/signals-dashboard/.github/plugin/plugin.json)
- [extensions/signals-dashboard/assets/preview.png](extensions/signals-dashboard/assets/preview.png)
- [extensions/signals-dashboard/extension.mjs](extensions/signals-dashboard/extension.mjs)
- [extensions/site-studio/assets/preview.png](extensions/site-studio/assets/preview.png)
- [extensions/site-studio/extension.mjs](extensions/site-studio/extension.mjs)
- [extensions/site-studio/package.json](extensions/site-studio/package.json)
- [extensions/token-pacman/assets/preview.png](extensions/token-pacman/assets/preview.png)
- [extensions/where-was-i/extension.mjs](extensions/where-was-i/extension.mjs)
- [extensions/work-hub/.github/plugin/plugin.json](extensions/work-hub/.github/plugin/plugin.json)
- [extensions/work-hub/README.md](extensions/work-hub/README.md)
- [extensions/work-hub/assets/preview.png](extensions/work-hub/assets/preview.png)
- [extensions/work-hub/data.mjs](extensions/work-hub/data.mjs)
- [extensions/work-hub/extension.mjs](extensions/work-hub/extension.mjs)
- [extensions/work-hub/package.json](extensions/work-hub/package.json)
- [extensions/work-hub/renderer.mjs](extensions/work-hub/renderer.mjs)
- [plugins/the-workshop/.github/plugin/plugin.json](plugins/the-workshop/.github/plugin/plugin.json)
- [plugins/the-workshop/README.md](plugins/the-workshop/README.md)
- [skills/bench-read/SKILL.md](skills/bench-read/SKILL.md)
- [skills/desk-journal/SKILL.md](skills/desk-journal/SKILL.md)
- [skills/desk-open/SKILL.md](skills/desk-open/SKILL.md)
- [skills/signal-write/SKILL.md](skills/signal-write/SKILL.md)
- [skills/workshop-create/SKILL.md](skills/workshop-create/SKILL.md)

</details>



Canvas Extensions provide interactive UI experiences within the GitHub Copilot ecosystem. Unlike standard agents or skills which operate primarily through natural language and terminal output, extensions allow for visual dashboards, real-time coordination tools, and complex state management using a dedicated SDK and a local HTTP server pattern.

## Extension Entry Point and SDK Integration

The core of a Canvas Extension is the `extension.mjs` file. This file acts as the server-side entry point that communicates with the GitHub Copilot client via the `@github/copilot-sdk/extension` package [extensions/signals-dashboard/extension.mjs:12-12]().

The lifecycle of an extension begins with `joinSession()`, which establishes a bridge between the extension process and the active Copilot session [extensions/signals-dashboard/extension.mjs:12-12](). This function returns a session object that provides access to the workspace context and allows the extension to send prompts back to the agent [extensions/work-hub/extension.mjs:2-2]().

### Key SDK Functions
| Function | Description |
| :--- | :--- |
| `joinSession()` | Connects the extension to the current Copilot session and provides session metadata. |
| `createCanvas()` | (Internal/SDK) Used to define the visual surface parameters for the extension. |
| `CanvasError` | Specialized error class for handling extension-specific failure states [extensions/accessibility-kanban/extension.mjs:1-1](). |

### The Extension Server Pattern
Extensions run as local HTTP servers. This allows them to serve HTML/JS for the UI and provide REST APIs for the canvas to interact with the local filesystem or external services [extensions/signals-dashboard/extension.mjs:6-6]().

```mermaid
graph TD
    subgraph "Copilot Client (IDE/Web)"
        UI["Canvas UI (IFrame)"]
    end

    subgraph "Extension Process (Node.js)"
        SDK["@github/copilot-sdk/extension"]
        HTTP["node:http Server"]
        Logic["extension.mjs Logic"]
        FS["Local Filesystem"]
    end

    UI -- "HTTP Requests (GET/POST)" --> HTTP
    HTTP -- "Route Handling" --> Logic
    Logic -- "joinSession()" --> SDK
    Logic -- "Read/Write" --> FS
    SDK -- "IPC/Bridge" --> UI
```
**Sources:** [extensions/signals-dashboard/extension.mjs:6-14](), [extensions/work-hub/extension.mjs:1-3]()

## HTTP Server and Session Management

Extensions create an HTTP server using `node:http`. Because multiple Copilot sessions might be active, extensions often use a `Map` to track server instances or session-specific state [extensions/signals-dashboard/extension.mjs:14-14]().

### Security and Validation
To ensure security, extensions must validate incoming requests.
1.  **Cross-Site Checks**: Extensions verify that requests originate from the trusted Copilot environment.
2.  **Capability Tokens**: The SDK provides mechanisms to check for `hasCapabilityToken`, ensuring the extension only performs actions the user has authorized.
3.  **Path Traversal Protection**: Functions like `isValidDeskName` [extensions/signals-dashboard/extension.mjs:31-35]() and `isSafeDeskNameForLaunch` [extensions/signals-dashboard/extension.mjs:136-138]() are used to sanitize inputs before they touch the filesystem or shell.

### Session Context Flow
The extension captures the `workingDirectory` from the session context to ensure it operates on the correct repository [extensions/accessibility-kanban/extension.mjs:25-34]().

```mermaid
sequenceDiagram
    participant C as Copilot Client
    participant E as extension.mjs
    participant S as SDK (joinSession)

    C->>E: Start Extension
    E->>S: joinSession()
    S-->>E: returns { session, workspacePath }
    E->>E: createServer()
    E->>E: setWorkspaceCwd(session.workingDirectory)
    E-->>C: Listen on Port
```
**Sources:** [extensions/accessibility-kanban/extension.mjs:25-34](), [extensions/work-hub/extension.mjs:21-23]()

## Case Study: The Workshop Signals Dashboard

The `signals-dashboard` extension [extensions/signals-dashboard/extension.mjs:1-4]() exemplifies the architecture by coordinating a "room" of agents. It scans specific directories (`desks/*/.signals/`) for JSON files and renders them as a live dashboard [extensions/signals-dashboard/extension.mjs:1-3]().

### Implementation Details
*   **Stash Locks**: Uses a `Map` of promise chains (`withStashLock`) to serialize read-modify-write operations on the filesystem, preventing race conditions when the UI fires multiple concurrent POST requests [extensions/signals-dashboard/extension.mjs:21-27]().
*   **Process Spawning**: Uses `trySpawn` to launch Copilot CLI sessions detached from the main extension process, allowing users to "sit down" at a specific desk directly from the UI [extensions/signals-dashboard/extension.mjs:61-76]().
*   **Environment Detection**: Implements `isOnPath` and `isExecutableFile` to determine if specialized wrappers like `agency` are available before falling back to vanilla `copilot` [extensions/signals-dashboard/extension.mjs:85-111]().

### Data Structures (Signals)
The extension processes `signal_type` and `subtype` to categorize agent state:
| Signal Subtype | Meaning |
| :--- | :--- |
| `hands-up` | Escalation due to disagreement between agents [skills/signal-write/SKILL.md:20-24](). |
| `blocked` | Agent cannot proceed without operator input [skills/signal-write/SKILL.md:25-28](). |
| `partnership` | Coordination quality metrics emitted by the `Workshop TA` [skills/signal-write/SKILL.md:36-43](). |

**Sources:** [extensions/signals-dashboard/extension.mjs:1-128](), [skills/signal-write/SKILL.md:77-85](), [agents/workshop-ta.agent.md:101-107]()

## Registration and Discovery

Extensions are registered in the `plugin.json` manifest. The `extensions` field points to the directory containing the `extension.mjs` file [extensions/signals-dashboard/.github/plugin/plugin.json:17-17]().

In multi-component plugins like `the-workshop`, the extension is linked under the `x-awesome-copilot` vendor field [plugins/the-workshop/.github/plugin/plugin.json:28-32]().

```json
{
  "name": "signals-dashboard",
  "extensions": "."
}
```
**Sources:** [extensions/signals-dashboard/.github/plugin/plugin.json:1-18](), [plugins/the-workshop/.github/plugin/plugin.json:28-32]()

---

# Page: Extension Examples and Use Cases

# Extension Examples and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/workshop-ta.agent.md](agents/workshop-ta.agent.md)
- [extensions/accessibility-kanban/extension.mjs](extensions/accessibility-kanban/extension.mjs)
- [extensions/accessibility-kanban/public/index.html](extensions/accessibility-kanban/public/index.html)
- [extensions/arcade-canvas/assets/preview.png](extensions/arcade-canvas/assets/preview.png)
- [extensions/backlog-swipe-triage/assets/preview.png](extensions/backlog-swipe-triage/assets/preview.png)
- [extensions/backrooms-canvas/.github/plugin/plugin.json](extensions/backrooms-canvas/.github/plugin/plugin.json)
- [extensions/backrooms-canvas/README.md](extensions/backrooms-canvas/README.md)
- [extensions/backrooms-canvas/assets/icon.png](extensions/backrooms-canvas/assets/icon.png)
- [extensions/backrooms-canvas/assets/preview.png](extensions/backrooms-canvas/assets/preview.png)
- [extensions/backrooms-canvas/copilot-extension.json](extensions/backrooms-canvas/copilot-extension.json)
- [extensions/backrooms-canvas/extension.mjs](extensions/backrooms-canvas/extension.mjs)
- [extensions/backrooms-canvas/game/index.html](extensions/backrooms-canvas/game/index.html)
- [extensions/backrooms-canvas/game/webview.js](extensions/backrooms-canvas/game/webview.js)
- [extensions/backrooms-canvas/materials/carpet.jpg](extensions/backrooms-canvas/materials/carpet.jpg)
- [extensions/backrooms-canvas/materials/ceiling.jpg](extensions/backrooms-canvas/materials/ceiling.jpg)
- [extensions/chromium-control-canvas/assets/preview.png](extensions/chromium-control-canvas/assets/preview.png)
- [extensions/color-orb/extension.mjs](extensions/color-orb/extension.mjs)
- [extensions/color-orb/package-lock.json](extensions/color-orb/package-lock.json)
- [extensions/diagram-viewer/extension.mjs](extensions/diagram-viewer/extension.mjs)
- [extensions/diagram-viewer/package-lock.json](extensions/diagram-viewer/package-lock.json)
- [extensions/release-notes-showcase/.github/plugin/plugin.json](extensions/release-notes-showcase/.github/plugin/plugin.json)
- [extensions/release-notes-showcase/assets/preview.png](extensions/release-notes-showcase/assets/preview.png)
- [extensions/signals-dashboard/.github/plugin/plugin.json](extensions/signals-dashboard/.github/plugin/plugin.json)
- [extensions/signals-dashboard/assets/preview.png](extensions/signals-dashboard/assets/preview.png)
- [extensions/signals-dashboard/extension.mjs](extensions/signals-dashboard/extension.mjs)
- [extensions/site-studio/assets/preview.png](extensions/site-studio/assets/preview.png)
- [extensions/site-studio/extension.mjs](extensions/site-studio/extension.mjs)
- [extensions/site-studio/package.json](extensions/site-studio/package.json)
- [extensions/token-pacman/assets/preview.png](extensions/token-pacman/assets/preview.png)
- [extensions/where-was-i/extension.mjs](extensions/where-was-i/extension.mjs)
- [extensions/work-hub/.github/plugin/plugin.json](extensions/work-hub/.github/plugin/plugin.json)
- [extensions/work-hub/README.md](extensions/work-hub/README.md)
- [extensions/work-hub/assets/preview.png](extensions/work-hub/assets/preview.png)
- [extensions/work-hub/data.mjs](extensions/work-hub/data.mjs)
- [extensions/work-hub/extension.mjs](extensions/work-hub/extension.mjs)
- [extensions/work-hub/package.json](extensions/work-hub/package.json)
- [extensions/work-hub/renderer.mjs](extensions/work-hub/renderer.mjs)
- [plugins/the-workshop/.github/plugin/plugin.json](plugins/the-workshop/.github/plugin/plugin.json)
- [plugins/the-workshop/README.md](plugins/the-workshop/README.md)
- [skills/bench-read/SKILL.md](skills/bench-read/SKILL.md)
- [skills/desk-journal/SKILL.md](skills/desk-journal/SKILL.md)
- [skills/desk-open/SKILL.md](skills/desk-open/SKILL.md)
- [skills/signal-write/SKILL.md](skills/signal-write/SKILL.md)
- [skills/workshop-create/SKILL.md](skills/workshop-create/SKILL.md)

</details>



Canvas Extensions are interactive UI experiences built using the Copilot SDK. They allow agents to present structured data, dashboards, and interactive tools directly within the GitHub Copilot interface. This page details specific implementations of extensions within the `awesome-copilot` ecosystem, focusing on their architecture, data flow, and configuration.

## 1. Signals Dashboard (🪨 Cairn)

The **Signals Dashboard** (branded as Cairn) is a real-time coordination hub for the multi-agent **Workshop** system. It scans a workshop directory for agent-emitted signals and provides a visual pulse of every active "desk" (long-running agent seat).

### Architecture and Data Flow
The dashboard operates by monitoring the filesystem for structured JSON signals emitted by agents using the `signal-write` skill [skills/signal-write/SKILL.md:46-75]().

*   **Discovery**: It scans `desks/*/.signals/` for JSON files [extensions/signals-dashboard/extension.mjs:3-4]().
*   **Signal Types**: It visualizes five primary signal types: `hands-up` (escalation), `blocked`, `done`, `checkpoint`, and `partnership` (TA coordination quality) [skills/signal-write/SKILL.md:19-43]().
*   **Honesty Gap**: The extension can pair a desk's `self_assessment` with an independent `outcome` signal to calculate the "honesty gap"—the delta between an agent's reported confidence and the realized quality [skills/signal-write/SKILL.md:113-144]().

### Launching Desks
A key feature of the dashboard is the ability to launch a local Copilot CLI session directly at a specific desk's folder [extensions/signals-dashboard/extension.mjs:37-42]().

1.  **Safety Checks**: The extension validates desk names to prevent path traversal [extensions/signals-dashboard/extension.mjs:31-35]() and shell injection [extensions/signals-dashboard/extension.mjs:136-138]().
2.  **Process Spawning**: It uses `trySpawn` to launch the terminal [extensions/signals-dashboard/extension.mjs:61-76]().
3.  **Orientation**: Upon launch, it injects an orientation prompt: `You are sitting down at the [deskName] desk... Read journal.md...` [extensions/signals-dashboard/extension.mjs:50-54]().

### Data Entity Mapping: Signals to UI
The following diagram shows how the `signal-write` skill entities map to the `signals-dashboard` extension logic.

**Figure 1: Signal Data Flow and Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language / User Space"
        User["Operator"]
        TA["Workshop TA Agent"]
        Desk["Agent Desk"]
    end

    subgraph "Code Entity Space (File System)"
        SW_Skill["signal-write Skill"]
        JSON_File[".signals/TIMESTAMP.json"]
        Journal["journal.md"]
    end

    subgraph "Extension Logic (extension.mjs)"
        Scanner["readdir() / readFile()"]
        Stash["withStashLock()"]
        Launcher["trySpawn()"]
    end

    Desk -- "uses" --> SW_Skill
    SW_Skill -- "writes" --> JSON_File
    SW_Skill -- "updates" --> Journal
    JSON_File -- "parsed by" --> Scanner
    Scanner -- "updates UI via" --> Stash
    User -- "clicks 'Open' in UI" --> Launcher
    Launcher -- "executes" --> DeskAgentArgv["deskAgentArgv()"]
```
Sources: [extensions/signals-dashboard/extension.mjs:1-54](), [skills/signal-write/SKILL.md:46-100](), [agents/workshop-ta.agent.md:107-112]()

### plugin.json Configuration
The extension is registered as a standalone plugin to allow for independent installation and discovery.
```json
{
  "name": "signals-dashboard",
  "description": "Real-time agent coordination dashboard for The Workshop...",
  "extensions": "."
}
```
Sources: [extensions/signals-dashboard/.github/plugin/plugin.json:1-18]()

---

## 2. Accessibility Kanban

The **Accessibility Kanban** extension provides a visual board for managing GitHub issues related to accessibility within a repository. It bridges the gap between local git state and GitHub's issue tracking.

### Repository Resolution
The extension dynamically resolves the current repository by checking multiple sources in order:
1.  Environment variables (`GITHUB_REPOSITORY`) [extensions/accessibility-kanban/extension.mjs:103-104]().
2.  Local Git configuration (`git remote get-url origin`) [extensions/accessibility-kanban/extension.mjs:98-99]().
3.  GitHub CLI (`gh repo view`) [extensions/accessibility-kanban/extension.mjs:95-96]().

### State Management
It maintains a persistent state file in the user's home directory (`~/.copilot/extensions/accessibility-kanban/artifacts/`) to track issue columns and agent status [extensions/accessibility-kanban/extension.mjs:128-141]().

**Key Functions:**
*   `normalizeIssue`: Ensures issue objects contain required fields like `number`, `title`, and `column` (defaulting to `backlog`) [extensions/accessibility-kanban/extension.mjs:176-190]().
*   `captureCwd`: Synchronizes the extension's working directory with the active Copilot session's `workingDirectory` [extensions/accessibility-kanban/extension.mjs:32-34]().

Sources: [extensions/accessibility-kanban/extension.mjs:91-115](), [extensions/accessibility-kanban/extension.mjs:176-209]()

---

## 3. Work Hub

The **Work Hub** is a dashboard for developers to manage their focus, mood, and repository-specific tasks. It integrates with local SQLite databases used by Copilot to track session history.

### Focus and Preferences
The hub allows users to set their "Mood" (e.g., `focused`, `low-energy`) and "Focus Intent" (e.g., `prs`, `issue-triage`) [extensions/work-hub/data.mjs:8-11](). These preferences are persisted to `preferences.json` [extensions/work-hub/data.mjs:181-186]().

### Integration with Copilot Data
Work Hub reads from internal Copilot data stores:
*   **App Data**: `~/.copilot/data.db` [extensions/work-hub/data.mjs:27]().
*   **Session Store**: `~/.copilot/session-store.db` [extensions/work-hub/data.mjs:28]().

### Requesting Agent Sessions
The extension can trigger new Copilot sessions with specific modes (`plan`, `implement`, `spec`, or `cloud`) by sending prompts back to the host session via `sessionRef.send(prompt)` [extensions/work-hub/extension.mjs:82-114]().

**Figure 2: Work Hub Session Request Flow**
```mermaid
sequenceDiagram
    participant UI as Canvas UI
    participant Ext as extension.mjs
    participant Data as data.mjs
    participant Host as Copilot Host Session

    UI->>Ext: POST /api/item/session {repo, number, mode}
    Ext->>Ext: requestItemSession(input)
    Note over Ext: mode = "cloud" | "implement" | "spec" | "plan"
    Ext->>Host: sessionRef.send("Open a new coding session...")
    Host-->>Ext: Acknowledgement
    Ext-->>UI: { ok: true, message: "..." }
```
Sources: [extensions/work-hub/data.mjs:27-31](), [extensions/work-hub/extension.mjs:82-114]()

---

## 4. Interactive Canvas Experiences

Several other extensions showcase the versatility of the Canvas SDK for non-dashboard use cases:

### Backrooms Canvas
A 3D interactive environment built using a webview.
*   **plugin.json**: Registers the extension and points to the `extension.mjs` entry point [extensions/backrooms-canvas/.github/plugin/plugin.json:1-12]().
*   **Implementation**: Serves a static game engine (`game/index.html`) and uses `webview.js` to communicate between the 3D environment and the Copilot extension [extensions/backrooms-canvas/extension.mjs:1-20]().

### Diagram Viewer
An extension specialized in rendering architectural diagrams or flowcharts directly within the chat context, providing a visual representation of the codebase structure.
Sources: [extensions/diagram-viewer/extension.mjs]()

---

## 5. Plugin Configuration Patterns

Extensions are registered within a `plugin.json` file. There are two primary patterns for registration:

### Pattern A: Bundled Extension
The extension is part of a larger plugin containing agents and skills.
```json
{
  "name": "the-workshop",
  "agents": ["./agents/workshop-ta.md"],
  "skills": ["./skills/signal-write/"],
  "x-awesome-copilot": {
    "extensions": ["./extensions/signals-dashboard/"]
  }
}
```
Sources: [plugins/the-workshop/.github/plugin/plugin.json:18-32]()

### Pattern B: Standalone Extension
The plugin exists solely to provide a canvas experience.
```json
{
  "name": "signals-dashboard",
  "extensions": "."
}
```
Sources: [extensions/signals-dashboard/.github/plugin/plugin.json:1-18]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [agents/gem-browser-tester.agent.md](agents/gem-browser-tester.agent.md)
- [agents/gem-devops.agent.md](agents/gem-devops.agent.md)
- [agents/gem-documentation-writer.agent.md](agents/gem-documentation-writer.agent.md)
- [agents/gem-implementer.agent.md](agents/gem-implementer.agent.md)
- [agents/gem-orchestrator.agent.md](agents/gem-orchestrator.agent.md)
- [agents/gem-planner.agent.md](agents/gem-planner.agent.md)
- [agents/gem-researcher.agent.md](agents/gem-researcher.agent.md)
- [agents/gem-reviewer.agent.md](agents/gem-reviewer.agent.md)
- [agents/workshop-ta.agent.md](agents/workshop-ta.agent.md)
- [docs/README.agents.md](docs/README.agents.md)
- [docs/README.plugins.md](docs/README.plugins.md)
- [docs/README.skills.md](docs/README.skills.md)
- [extensions/signals-dashboard/.github/plugin/plugin.json](extensions/signals-dashboard/.github/plugin/plugin.json)
- [extensions/signals-dashboard/assets/preview.png](extensions/signals-dashboard/assets/preview.png)
- [extensions/signals-dashboard/extension.mjs](extensions/signals-dashboard/extension.mjs)
- [plugins/external.json](plugins/external.json)
- [plugins/gem-team/.github/plugin/plugin.json](plugins/gem-team/.github/plugin/plugin.json)
- [plugins/gem-team/README.md](plugins/gem-team/README.md)
- [plugins/the-workshop/.github/plugin/plugin.json](plugins/the-workshop/.github/plugin/plugin.json)
- [plugins/the-workshop/README.md](plugins/the-workshop/README.md)
- [skills/bench-read/SKILL.md](skills/bench-read/SKILL.md)
- [skills/desk-journal/SKILL.md](skills/desk-journal/SKILL.md)
- [skills/desk-open/SKILL.md](skills/desk-open/SKILL.md)
- [skills/signal-write/SKILL.md](skills/signal-write/SKILL.md)
- [skills/sponsor-finder/SKILL.md](skills/sponsor-finder/SKILL.md)
- [skills/workshop-create/SKILL.md](skills/workshop-create/SKILL.md)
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
- [website/src/pages/contributors.astro](website/src/pages/contributors.astro)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used within the `awesome-copilot` repository. It is intended to help onboarding engineers navigate the various customization primitives and architectural patterns used to extend GitHub Copilot.

## Core Resource Types

The repository is organized around several primary resource types that extend GitHub Copilot's capabilities.

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Agent** | A specialized persona for Copilot Chat, defined via markdown with frontmatter specifying tools, models, and instructions. | [docs/README.agents.md:1-3]() |
| **Skill** | A self-contained folder containing a `SKILL.md` file and optional assets (scripts, templates) for repeatable tasks. | [docs/README.skills.md:3-5]() |
| **Instruction** | Persistent coding standards and guidelines that apply automatically based on file patterns (`applyTo`). | [docs/README.instructions.md:1-3]() |
| **Plugin** | A curated bundle of agents and skills distributed as a single unit via the marketplace. | [docs/README.plugins.md:1-3]() |
| **Hook** | Deterministic automation triggered by Copilot agent session lifecycle events (e.g., `preToolUse`). | [README.md:25-25]() |
| **Workflow** | AI-powered GitHub Actions (Agentic Workflows) written in markdown and compiled to YAML. | [README.md:26-26]() |
| **Canvas Extension** | Interactive UI experiences built with the Copilot SDK, typically using an `extension.mjs` entry point. | [extensions/signals-dashboard/extension.mjs:1-12]() |

**Sources:** [README.md:19-26](), [docs/README.agents.md:1-3](), [docs/README.skills.md:3-5](), [docs/README.instructions.md:1-3](), [docs/README.plugins.md:1-3](), [extensions/signals-dashboard/extension.mjs:1-12]()

---

## Architectural Concepts

### Model Context Protocol (MCP)
A standard protocol used by **Agents** to access external tools and data sources. Agents define required MCP servers in their frontmatter, and configuration is typically managed in `.vscode/mcp.json`.
*   **Source:** [docs/README.agents.md:14-18]()

### Directed Acyclic Graph (DAG) Plans
Used extensively in multi-agent systems like the **GEM Team**. A DAG plan decomposes a complex objective into atomic tasks with explicit dependencies, organized into execution "waves".
*   **Implementation:** Defined in `plan.yaml` files within `docs/plan/{plan_id}/`.
*   **Key Function:** `gem-planner` generates these plans.
*   **Source:** [agents/gem-planner.agent.md:17-17](), [agents/gem-planner.agent.md:145-191]()

### Context Envelope
A state-management pattern used by the GEM Team to maintain durable "facts", "patterns", and "decisions" across multi-agent sessions. It acts as the canonical execution context for subagents.
*   **File Path:** `docs/plan/{plan_id}/context_envelope.json`.
*   **Source:** [agents/gem-planner.agent.md:105-107](), [agents/gem-orchestrator.agent.md:118-121]()

### Workshop Pattern
A long-running multi-agent coordination system where agents operate at "Desks". State is managed through `journal.md` files and `.signals/` for live dashboard updates.
*   **Source:** [extensions/signals-dashboard/extension.mjs:1-4](), [extensions/signals-dashboard/extension.mjs:50-54]()

---

## Code Entity Mapping

The following diagrams bridge natural language concepts to specific code entities and file structures.

### Resource Discovery and Installation
This diagram shows how the system maps user-facing resource types to their underlying file representations and discovery mechanisms.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserInstall["'Install a Plugin'"]
        UserSkill["'Use a Skill'"]
    end

    subgraph "Code Entity Space"
        MarketplaceJSON[".github/plugin/marketplace.json"]
        ExternalJSON["plugins/external.json"]
        SkillMD["skills/{name}/SKILL.md"]
        AgentMD["agents/{name}.agent.md"]
    end

    UserInstall --> MarketplaceJSON
    MarketplaceJSON --> ExternalJSON
    UserSkill --> SkillMD
    UserSkill --> AgentMD
```
**Sources:** [.github/plugin/marketplace.json:1-12](), [plugins/external.json:1-10](), [docs/README.skills.md:13-15](), [docs/README.agents.md:10-12]()

### GEM Team Orchestration Flow
The GEM Team utilizes a "Primary" agent to delegate work to "Subagents" based on a strict phase-based workflow.

```mermaid
sequenceDiagram
    participant U as User
    participant O as gem-orchestrator
    participant P as gem-planner
    participant I as gem-implementer

    U->>O: Prompt (Objective)
    Note over O: Phase 0: Init & Clarify
    O->>P: Delegate (plan_id, objective)
    Note over P: Phase 2: Planning
    P-->>O: Return plan.yaml
    loop Phase 3: Execution Loop
        O->>I: Delegate Task (task_id, context)
        I-->>O: Task Result (JSON)
    end
    Note over O: Phase 4: Persist Learnings
    O->>U: Final Status Output
```
**Sources:** [agents/gem-orchestrator.agent.md:17-18](), [agents/gem-orchestrator.agent.md:63-126](), [agents/gem-planner.agent.md:117-137]()

---

## Technical Jargon & Abbreviations

| Abbreviation | Full Term | Description |
| :--- | :--- | :--- |
| **CCA** | Copilot Coding Agent | The underlying engine that executes custom agents and instructions. [docs/README.agents.md:3-3]() |
| **ADR** | Architectural Decision Record | Structured documents capturing important design choices, often generated by agents. [docs/README.agents.md:30-30]() |
| **ASI** | Agentic Security Initiative | OWASP standards for AI agent security risks (Top 10). [docs/README.skills.md:38-38]() |
| **MCP** | Model Context Protocol | Protocol for connecting LLMs to external tools. [docs/README.agents.md:14-14]() |
| **TTL** | Time To Live | Used in canvas extensions for stashing session data (e.g., 48hr hold). [extensions/signals-dashboard/extension.mjs:15-15]() |

---

## Directory Conventions

| Path | Purpose |
| :--- | :--- |
| `agents/` | Contains `*.agent.md` files defining custom personas. |
| `instructions/` | Contains `*.instructions.md` files for coding standards. |
| `skills/` | Folders following the `agentskills.io` spec. |
| `plugins/` | Plugin manifests and bundled resources. |
| `extensions/` | Interactive canvas extensions (e.g., `signals-dashboard`). |
| `docs/plan/` | Runtime storage for GEM Team execution plans and context envelopes. |
| `desks/` | Workspace folders for independent agent sessions in the Workshop pattern. |

**Sources:** [docs/README.agents.md:1-3](), [docs/README.skills.md:1-3](), [docs/README.plugins.md:1-3](), [agents/gem-planner.agent.md:104-106](), [extensions/signals-dashboard/extension.mjs:3-4]()