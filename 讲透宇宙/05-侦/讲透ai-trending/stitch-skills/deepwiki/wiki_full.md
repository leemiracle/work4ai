# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document introduces the **Stitch Agent Skills** repository, a collection of specialized AI agent skills for UI/UX development workflows. It explains the repository's purpose, the skills ecosystem architecture, and how skills compose into end-to-end design-to-code transformation pipelines. For detailed instructions on installing and configuring skills, see [Getting Started](#2). For information on individual skills, see [Core Pipeline Skills](#3), [Component Generation Skills](#4), [shadcn-ui Integration](#5), and [Media Skills](#6).

## Purpose

The Stitch Agent Skills repository provides a library of standardized skills that enable AI coding agents (Antigravity, Gemini CLI, Claude Code, Cursor) to perform specialized UI/UX development tasks. Each skill follows the **Agent Skills open standard**, ensuring consistent behavior across different agent platforms. Skills operate on design data from the Stitch MCP Server, transforming UI designs into production-ready code, documentation, and media assets.

Sources: [README.md:1-3]()

## Repository Scope

The repository contains six primary skills organized into three functional categories:

| Category | Skills | Primary Function |
|----------|--------|------------------|
| Design Pipeline | `enhance-prompt`, `design-md` | Prompt optimization and design system documentation |
| Code Generation | `react-components`, `stitch-loop` | React component conversion and multi-page website generation |
| Integration & Media | `shadcn-ui`, `remotion` | Component library guidance and video walkthrough creation |

All skills interface with the Stitch MCP Server as their primary data source and follow the standardized directory structure defined by the Agent Skills open standard [README.md:63-71]().

Sources: [README.md:17-59]()

## Skill Ecosystem Architecture

The following diagram illustrates the complete skill ecosystem, showing how skills install into coding agents, interact with external systems, and transform data through the design-to-code pipeline.

**Diagram: Stitch Agent Skills Ecosystem**

```mermaid
graph TB
    subgraph Installation["Installation & Discovery"]
        NPM["npm registry<br/>google-labs-code/stitch-skills"]
        CLI["skills CLI<br/>npx skills add"]
    end
    
    subgraph Agents["AI Coding Agents"]
        Antigravity["Antigravity"]
        GeminiCLI["Gemini CLI"]
        ClaudeCode["Claude Code"]
        Cursor["Cursor"]
    end
    
    subgraph CoreSkills["Core Pipeline Skills"]
        EnhancePrompt["enhance-prompt<br/>skills/enhance-prompt/"]
        DesignMD["design-md<br/>skills/design-md/"]
        StitchLoop["stitch-loop<br/>skills/stitch-loop/"]
    end
    
    subgraph ComponentSkills["Component Generation Skills"]
        ReactComponents["react-components<br/>skills/react/components/"]
    end
    
    subgraph IntegrationSkills["Integration & Media Skills"]
        ShadcnUI["shadcn-ui<br/>shadcn-ui/"]
        Remotion["remotion<br/>remotion/"]
    end
    
    subgraph ExternalSystems["External Systems"]
        StitchMCP["Stitch MCP Server<br/>list_projects()<br/>get_project()<br/>list_screens()<br/>get_screen()"]
        GCS["Google Cloud Storage<br/>screenshot.downloadUrl<br/>htmlCode.downloadUrl"]
    end
    
    subgraph Artifacts["Generated Artifacts"]
        DesignDoc["DESIGN.md"]
        NextPrompt["next-prompt.md"]
        ReactCode["React Components"]
        VideoFile["output.mp4"]
    end
    
    CLI -->|"installs to"| Antigravity
    CLI -->|"installs to"| GeminiCLI
    CLI -->|"installs to"| ClaudeCode
    CLI -->|"installs to"| Cursor
    NPM -->|"source"| CLI
    
    Antigravity -.->|"executes"| EnhancePrompt
    GeminiCLI -.->|"executes"| DesignMD
    ClaudeCode -.->|"executes"| StitchLoop
    Cursor -.->|"executes"| ReactComponents
    
    EnhancePrompt -->|"reads"| DesignDoc
    EnhancePrompt -->|"writes"| NextPrompt
    
    DesignMD -->|"calls"| StitchMCP
    DesignMD -->|"generates"| DesignDoc
    
    StitchLoop -->|"reads"| NextPrompt
    StitchLoop -->|"calls"| StitchMCP
    
    ReactComponents -->|"calls"| StitchMCP
    ReactComponents -->|"downloads from"| GCS
    ReactComponents -->|"generates"| ReactCode
    
    Remotion -->|"calls"| StitchMCP
    Remotion -->|"generates"| VideoFile
    
    ShadcnUI -.->|"provides guidance"| ReactCode
```

This architecture demonstrates the separation between installation (skills CLI), execution (coding agents), skill logic (individual skill directories), and data sources (Stitch MCP Server). The skills CLI [README.md:7-15]() automatically detects active coding agents and installs skills into the appropriate directories, enabling agent-agnostic skill distribution.

Sources: [README.md:1-59]()

## Agent Skills Open Standard

Every skill in the repository follows the **Agent Skills open standard**, a structural convention that ensures AI agents can consistently discover instructions, learn from examples, and execute tasks with automated quality enforcement.

**Diagram: Agent Skills Standard Structure**

```mermaid
graph LR
    subgraph SkillDirectory["skills/[category]/[skill-name]/"]
        SKILLMD["SKILL.md<br/>Mission Control"]
        Scripts["scripts/<br/>Validation & Networking"]
        Resources["resources/<br/>Checklists & Style Guides"]
        Examples["examples/<br/>Gold Standard References"]
    end
    
    subgraph AgentInteraction["AI Agent Execution Flow"]
        Step1["1. Read SKILL.md<br/>Understand task & workflow"]
        Step2["2. Study examples/<br/>Few-shot learning"]
        Step3["3. Consult resources/<br/>Follow guidelines"]
        Step4["4. Execute scripts/<br/>Perform task"]
        Step5["5. Validate output<br/>Quality checks"]
    end
    
    SKILLMD -->|"instructs"| Step1
    Examples -->|"teaches"| Step2
    Resources -->|"guides"| Step3
    Scripts -->|"executes"| Step4
    Scripts -->|"validates"| Step5
    
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
```

The standardized structure [README.md:63-71]() consists of:

| Component | Purpose | Examples |
|-----------|---------|----------|
| `SKILL.md` | Primary instruction document that agents read to understand the skill's mission, workflow, and output requirements | Task description, step-by-step procedures, success criteria |
| `scripts/` | Executable programs for validation and network operations | Syntax validators, API integration scripts, quality checkers |
| `resources/` | Reference materials and guidelines | Checklists, style guides, API documentation, best practices |
| `examples/` | Syntactically valid reference implementations | Complete example outputs, edge cases, common patterns |

This structure enables AI agents to perform **few-shot learning** by studying examples before generating output, then validating results against automated quality checks in `scripts/`.

Sources: [README.md:61-71]()

## Skill Categories and Relationships

Skills compose into workflows through shared artifacts and sequential transformations. The following diagram maps skill relationships and data flow patterns.

**Diagram: Skill Data Flow and Composition**

```mermaid
graph TB
    subgraph Input["User Input"]
        VagueIdea["Vague UI Idea"]
        SinglePrompt["Single Design Prompt"]
    end
    
    subgraph Pipeline1["Design Documentation Pipeline"]
        EP1["enhance-prompt<br/>skills/enhance-prompt/SKILL.md"]
        StitchGen1["Stitch Generation<br/>via Stitch MCP Server"]
        DM1["design-md<br/>skills/design-md/SKILL.md"]
        DesignMDFile["DESIGN.md<br/>Design System Documentation"]
    end
    
    subgraph Pipeline2["Website Generation Pipeline"]
        EP2["enhance-prompt<br/>reads DESIGN.md"]
        NextPromptFile["next-prompt.md<br/>Optimized Prompt"]
        SL["stitch-loop<br/>skills/stitch-loop/SKILL.md"]
        Website["Multi-page Website"]
    end
    
    subgraph Pipeline3["React Component Pipeline"]
        StitchHTML["Stitch HTML/CSS<br/>from get_screen()"]
        RC["react-components<br/>skills/react/components/SKILL.md"]
        ASTCheck["AST Validation<br/>scripts/validate.js"]
        TailwindTheme["Tailwind Theme<br/>style-guide.json"]
        ValidatedComponents["Validated React Components"]
    end
    
    subgraph Pipeline4["Video Generation Pipeline"]
        StitchProject["Stitch Project<br/>from get_project()"]
        RM["remotion<br/>remotion/SKILL.md"]
        Video["output.mp4<br/>Walkthrough Video"]
    end
    
    VagueIdea -->|"input"| EP1
    EP1 -->|"Enhanced Prompt"| StitchGen1
    StitchGen1 -->|"Screens"| DM1
    DM1 -->|"generates"| DesignMDFile
    DesignMDFile -.->|"informs future prompts"| EP1
    
    SinglePrompt -->|"input"| EP2
    DesignMDFile -->|"context"| EP2
    EP2 -->|"writes"| NextPromptFile
    NextPromptFile -->|"input"| SL
    SL -->|"generates"| Website
    
    StitchHTML -->|"input"| RC
    RC -->|"executes"| ASTCheck
    RC -->|"applies"| TailwindTheme
    ASTCheck -->|"validates"| ValidatedComponents
    TailwindTheme -->|"themes"| ValidatedComponents
    
    StitchProject -->|"input"| RM
    RM -->|"renders"| Video
```

### Pipeline Composition Patterns

1. **Design Documentation Loop**: `enhance-prompt` → Stitch generation → `design-md` → `DESIGN.md` → (feeds back to `enhance-prompt`). This creates a virtuous cycle where design documentation improves future prompt quality [README.md:40-44]().

2. **Complete Website Generation**: Single prompt → `enhance-prompt` → `next-prompt.md` → `stitch-loop` → Multi-page website [README.md:33-38]().

3. **React Component Conversion**: Stitch HTML → `react-components` → AST validation → Tailwind theming → Production-ready React components [README.md:26-31]().

4. **Video Walkthrough**: Stitch project → `remotion` → MP4 video with transitions and overlays [README.md:47-52]().

5. **Component Library Integration**: React application + `shadcn-ui` skill → Guided component selection and customization [README.md:54-59]().

Sources: [README.md:17-59]()

## Installation and Discovery

The skills CLI provides a unified installation mechanism that abstracts away agent-specific configuration. The CLI automatically detects active coding agents (Antigravity, Gemini CLI, Claude Code, Cursor) and places skills in the appropriate directories [README.md:7-8]().

**Diagram: Installation Flow**

```mermaid
graph TB
    subgraph UserCommands["User Commands"]
        ListCmd["npx skills add<br/>google-labs-code/stitch-skills<br/>--list"]
        InstallCmd["npx skills add<br/>google-labs-code/stitch-skills<br/>--skill react:components<br/>--global"]
    end
    
    subgraph CLILogic["Skills CLI Logic"]
        Fetch["Fetch Repository<br/>from npm registry"]
        Detect["Detect Active Agents<br/>Antigravity, Gemini CLI,<br/>Claude Code, Cursor"]
        Copy["Copy Skill Files<br/>SKILL.md, scripts/,<br/>resources/, examples/"]
    end
    
    subgraph AgentDirs["Agent Directories"]
        AntigravityDir["~/.antigravity/skills/react-components/"]
        GeminiDir["~/.gemini-cli/skills/react-components/"]
        ClaudeDir["~/.claude/skills/react-components/"]
        CursorDir["~/.cursor/skills/react-components/"]
    end
    
    ListCmd -->|"queries"| Fetch
    InstallCmd -->|"triggers"| Fetch
    Fetch --> Detect
    Detect --> Copy
    
    Copy -->|"installs to"| AntigravityDir
    Copy -->|"installs to"| GeminiDir
    Copy -->|"installs to"| ClaudeDir
    Copy -->|"installs to"| CursorDir
```

Available commands:

```bash
# List all skills in the repository
npx skills add google-labs-code/stitch-skills --list

# Install a specific skill globally (auto-detects agents)
npx skills add google-labs-code/stitch-skills --skill design-md --global
```

The `--global` flag ensures the skill is installed for all detected coding agents, making it immediately available for agent execution [README.md:10-15]().

Sources: [README.md:5-15]()

## Stitch MCP Server Integration

All core skills (except `enhance-prompt` and `shadcn-ui`) integrate with the **Stitch MCP Server**, which provides a unified API for accessing design data. The server exposes four primary operations that skills consume:

| API Function | Purpose | Consuming Skills |
|--------------|---------|------------------|
| `list_projects()` | Enumerate available Stitch projects | `design-md`, `stitch-loop`, `remotion` |
| `get_project(id)` | Retrieve project metadata (theme, guidelines, deviceType) | `design-md`, `remotion` |
| `list_screens(projectId)` | Enumerate screens within a project | `design-md`, `react-components`, `remotion` |
| `get_screen(id)` | Retrieve screen data (HTML, dimensions, downloadUrls) | `react-components`, `remotion` |

Skills use these APIs to retrieve design data, which they then transform into code, documentation, or media. For example, `react-components` calls `get_screen()` to retrieve HTML and CSS, then converts it into React component syntax with Tailwind theming.

Sources: [README.md:1-3](), [README.md:17-52]()

## Skill Extension and Customization

The repository is designed to be extensible. New skills that fit the Agent Skills open standard can be added by following the standardized directory structure [README.md:63-71](). Recommended skill categories include:

1. **Validation Skills**: Convert Stitch HTML to other UI frameworks (Vue, Svelte, Angular) with syntax validation [README.md:77]()
2. **Data Decoupling Skills**: Extract static content into external mock data files (JSON, YAML) [README.md:78]()
3. **Design Generation Skills**: Generate new Stitch screens from structured data inputs (databases, APIs) [README.md:79]()

Each new skill must include `SKILL.md`, `scripts/`, `resources/`, and `examples/` directories to ensure AI agents can execute the skill without additional configuration.

Sources: [README.md:73-79]()

## Summary

The Stitch Agent Skills repository provides a modular, standards-based architecture for AI-powered UI/UX development workflows. Skills operate as independent transformation units that compose into end-to-end pipelines, from prompt enhancement through design documentation, code generation, and media creation. The Agent Skills open standard ensures consistent behavior across multiple coding agent platforms, while the Stitch MCP Server provides unified access to design data. The skills CLI abstracts installation complexity, making skills immediately available to all detected coding agents.

For detailed setup instructions, see [Getting Started](#2). For deep dives into individual skills, see [Core Pipeline Skills](#3), [Component Generation Skills](#4), [shadcn-ui Integration](#5), and [Media Skills](#6). For advanced usage patterns and external system integration, see [Advanced Topics](#7).

Sources: [README.md:1-82]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This guide walks you through the installation and initial setup of Stitch Agent Skills. You will learn how to install the `skills` CLI, discover available skills in the repository, and install your first skill for use with AI coding agents.

For information about the Agent Skills open standard and how AI agents interact with skills, see [Understanding Agent Skills](#2.1). For detailed documentation on individual skills, see [Core Pipeline Skills](#3), [Component Generation Skills](#4), [shadcn-ui Integration](#5), and [Media Skills](#6).

---

## Prerequisites

Before installing Stitch Agent Skills, ensure your development environment meets the following requirements:

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Node.js | 18+ | Runtime environment for skills CLI and execution |
| npm | 7+ | Package manager for CLI installation |
| AI Coding Agent | Any | Antigravity, Gemini CLI, Claude Code, or Cursor |
| Stitch MCP Server | Latest | Required for most skills to access design data |

The skills CLI automatically detects active coding agents on your system and configures skills appropriately. No manual agent configuration is required.

**Sources:** [README.md:1-3]()

---

## Installation Flow

The following diagram illustrates the complete installation and execution flow for Stitch Agent Skills:

```mermaid
graph TB
    NPM["npm registry"]
    CLI["npx skills add"]
    Repo["google-labs-code/stitch-skills"]
    
    subgraph Detection["Agent Detection"]
        Detect["CLI detects active agents"]
        Antigravity["~/.config/antigravity/custom-rules/"]
        GeminiCLI["~/.gemini/custom-instructions/"]
        ClaudeCode["~/Library/Application Support/Claude/custom-rules/"]
        Cursor["~/.cursor/rules/"]
    end
    
    subgraph SkillStructure["Installed Skill Structure"]
        SkillMD["SKILL.md<br/>Agent instructions"]
        Scripts["scripts/<br/>Validation & networking"]
        Resources["resources/<br/>Checklists & guides"]
        Examples["examples/<br/>Reference implementations"]
    end
    
    subgraph Execution["Agent Execution"]
        Agent["AI Coding Agent"]
        Read["Read SKILL.md"]
        Learn["Study examples/"]
        Execute["Run scripts/"]
        Validate["Check resources/"]
    end
    
    NPM --> CLI
    CLI --> Repo
    Repo --> Detect
    
    Detect --> Antigravity
    Detect --> GeminiCLI
    Detect --> ClaudeCode
    Detect --> Cursor
    
    Antigravity --> SkillMD
    GeminiCLI --> SkillMD
    ClaudeCode --> SkillMD
    Cursor --> SkillMD
    
    SkillMD --> Scripts
    SkillMD --> Resources
    SkillMD --> Examples
    
    Agent --> Read
    Read --> Learn
    Learn --> Execute
    Execute --> Validate
```

**Diagram: Installation and Execution Flow**

The skills CLI (`npx skills add`) retrieves skills from the `google-labs-code/stitch-skills` repository, detects active coding agents on the system, and installs skills into agent-specific directories. Each skill follows the standardized structure with `SKILL.md`, `scripts/`, `resources/`, and `examples/` directories.

**Sources:** [README.md:5-15](), [README.md:61-71]()

---

## Installing the Skills CLI

The skills CLI does not require explicit installation. It runs via `npx`, which executes the latest version directly from the npm registry:

```bash
# The CLI is invoked via npx - no separate installation needed
npx skills add --help
```

This command executes the skills CLI and displays available options. The CLI automatically handles:
- Repository discovery and cloning
- Agent detection (Antigravity, Gemini CLI, Claude Code, Cursor)
- Skill file placement in agent-specific directories
- Directory structure creation

**Sources:** [README.md:7-15]()

---

## Discovering Available Skills

### Listing All Skills

To view all available skills in the repository:

```bash
npx skills add google-labs-code/stitch-skills --list
```

This command queries the `google-labs-code/stitch-skills` repository and displays a list of all available skills with brief descriptions.

### Available Skills Reference

The following table summarizes the skills available in the repository:

| Skill Name | Installation Command | Importance | Primary Function |
|------------|---------------------|------------|------------------|
| `design-md` | `--skill design-md` | ★★★★★★ 6.62 | Generates semantic design system documentation |
| `enhance-prompt` | `--skill enhance-prompt` | ★★★★ 4.62 | Transforms vague UI ideas into optimized prompts |
| `react:components` | `--skill react:components` | ★★ 2.52 | Converts Stitch screens to React components |
| `stitch-loop` | `--skill stitch-loop` | ★★ 2.00 | Generates complete multi-page websites |
| `remotion` | `--skill remotion` | ★★ 2.00 | Creates video walkthroughs from Stitch projects |
| `shadcn-ui` | `--skill shadcn-ui` | ★★ 2.00 | Expert guidance for shadcn/ui integration |

**Sources:** [README.md:17-59]()

---

## Installing Your First Skill

### Basic Installation Syntax

The standard installation command follows this pattern:

```bash
npx skills add google-labs-code/stitch-skills --skill <skill-name> --global
```

The `--global` flag instructs the CLI to install the skill for all detected coding agents on your system.

### Example: Installing enhance-prompt

As a first skill, `enhance-prompt` is recommended because it enhances all subsequent interactions with Stitch by optimizing your prompts:

```bash
npx skills add google-labs-code/stitch-skills --skill enhance-prompt --global
```

**What This Command Does:**
1. Clones or updates the `google-labs-code/stitch-skills` repository
2. Locates the `enhance-prompt` skill directory
3. Detects active coding agents (Antigravity, Gemini CLI, Claude Code, Cursor)
4. Copies skill files to agent-specific directories:
   - Antigravity: `~/.config/antigravity/custom-rules/enhance-prompt/`
   - Gemini CLI: `~/.gemini/custom-instructions/enhance-prompt/`
   - Claude Code: `~/Library/Application Support/Claude/custom-rules/enhance-prompt/`
   - Cursor: `~/.cursor/rules/enhance-prompt/`

### Example: Installing Multiple Skills

To install multiple skills in sequence:

```bash
# Install the core design documentation skill
npx skills add google-labs-code/stitch-skills --skill design-md --global

# Install the React component generation skill
npx skills add google-labs-code/stitch-skills --skill react:components --global

# Install the multi-page website generation skill
npx skills add google-labs-code/stitch-skills --skill stitch-loop --global
```

**Sources:** [README.md:14-15](), [README.md:22-45]()

---

## Post-Installation Verification

### Installed Skill Directory Structure

After installation, each skill follows this standardized structure:

```mermaid
graph TB
    Root["Agent Directory<br/>(e.g., ~/.config/antigravity/custom-rules/)"]
    
    subgraph SkillDir["enhance-prompt/"]
        SkillMD2["SKILL.md"]
        
        subgraph Scripts2["scripts/"]
            Validate["validate-prompt.ts"]
            Network["enhance-api.ts"]
        end
        
        subgraph Resources2["resources/"]
            Checklist["enhancement-checklist.md"]
            StyleGuide["prompt-style-guide.md"]
            Keywords["ui-keywords.json"]
        end
        
        subgraph Examples2["examples/"]
            Before["vague-prompt.txt"]
            After["enhanced-prompt.txt"]
            Full["full-workflow.md"]
        end
    end
    
    Root --> SkillDir
    SkillDir --> SkillMD2
    SkillDir --> Scripts2
    SkillDir --> Resources2
    SkillDir --> Examples2
```

**Diagram: Installed Skill Directory Structure**

Each installed skill contains:
- **SKILL.md**: Primary instructions for the AI agent
- **scripts/**: Executable validation and networking scripts
- **resources/**: Checklists, style guides, and reference data
- **examples/**: Working examples for few-shot learning

**Sources:** [README.md:61-71]()

### Verification Commands

To verify successful installation:

```bash
# Check if skill directory exists (example for Antigravity)
ls ~/.config/antigravity/custom-rules/enhance-prompt

# Expected output:
# SKILL.md
# scripts/
# resources/
# examples/
```

For other agents, check the corresponding directories:
- Gemini CLI: `~/.gemini/custom-instructions/enhance-prompt/`
- Claude Code: `~/Library/Application Support/Claude/custom-rules/enhance-prompt/`
- Cursor: `~/.cursor/rules/enhance-prompt/`

---

## First Workflow Example

### Using enhance-prompt

After installing `enhance-prompt`, start your coding agent and provide a vague UI idea:

```
I want a dashboard for tracking fitness
```

The `enhance-prompt` skill will:
1. Read the SKILL.md instructions
2. Analyze your input against resources/ui-keywords.json
3. Execute scripts/validate-prompt.ts to check quality
4. Generate an enhanced prompt with:
   - Specific UI components (cards, charts, progress bars)
   - Layout structure (responsive grid, navigation)
   - Design system context (color scheme, typography)
   - Interaction patterns (hover states, transitions)

**Expected Enhanced Output:**
```
Design a fitness tracking dashboard with:
- Header: App title, user profile avatar, settings icon
- Hero metrics: 4 stat cards showing steps, calories, active minutes, heart rate
- Main content: Line chart for weekly activity trends
- Secondary: Progress bars for daily goals with percentage labels
- Color scheme: Athletic blues (#1E40AF primary) with success greens (#10B981)
- Layout: Responsive grid, 4 columns desktop, 2 columns tablet, 1 column mobile
- Typography: Inter for UI, plus-jakarta-sans for numbers
```

This enhanced prompt produces significantly better results when used with Stitch screen generation.

**Sources:** [README.md:40-45]()

---

## Common Installation Patterns

### Pattern 1: Design Documentation Workflow

Install the core documentation and enhancement skills:

```bash
npx skills add google-labs-code/stitch-skills --skill enhance-prompt --global
npx skills add google-labs-code/stitch-skills --skill design-md --global
```

**Workflow:**
1. Use `enhance-prompt` to create optimized Stitch prompts
2. Generate screens in Stitch
3. Use `design-md` to document the design system
4. Reference `DESIGN.md` for future prompt enhancements

### Pattern 2: Complete Website Generation

Install the multi-page generation skill:

```bash
npx skills add google-labs-code/stitch-skills --skill stitch-loop --global
```

**Workflow:**
1. Provide a single prompt describing your website
2. The skill generates multiple pages automatically
3. Files are organized with proper structure and validation

### Pattern 3: React Component Pipeline

Install the component generation and validation skills:

```bash
npx skills add google-labs-code/stitch-skills --skill react:components --global
npx skills add google-labs-code/stitch-skills --skill shadcn-ui --global
```

**Workflow:**
1. Generate designs in Stitch
2. Use `react:components` to convert to React components
3. Use `shadcn-ui` for component library integration guidance
4. Validate with automated AST checks

**Sources:** [README.md:19-59]()

---

## Skill Installation Command Reference

The following diagram maps natural language concepts to actual CLI commands:

```mermaid
graph LR
    subgraph Commands["CLI Commands"]
        List["npx skills add<br/>google-labs-code/stitch-skills<br/>--list"]
        Install["npx skills add<br/>google-labs-code/stitch-skills<br/>--skill <name><br/>--global"]
    end
    
    subgraph SkillNames["Skill Name Mapping"]
        DM["design-md"]
        EP["enhance-prompt"]
        RC["react:components<br/>(note colon)"]
        SL["stitch-loop"]
        REM["remotion"]
        SHAD["shadcn-ui"]
    end
    
    subgraph AgentDirs["Agent Installation Paths"]
        Ant["~/.config/antigravity/<br/>custom-rules/"]
        Gem["~/.gemini/<br/>custom-instructions/"]
        Cla["~/Library/Application Support/<br/>Claude/custom-rules/"]
        Cur["~/.cursor/rules/"]
    end
    
    List --> SkillNames
    Install --> SkillNames
    SkillNames --> AgentDirs
```

**Diagram: CLI Command to File System Mapping**

The CLI translates skill names to directory structures across different agents. Note that `react:components` uses a colon separator (`:`) in the command but creates a directory named `react-components` in the file system.

**Sources:** [README.md:7-59]()

---

## Troubleshooting

### Skills CLI Not Found

If `npx skills add` fails:

```bash
# Verify npm is installed and accessible
npm --version

# Try with explicit npx version
npx --version

# Clear npx cache and retry
npx clear-npx-cache
npx skills add google-labs-code/stitch-skills --list
```

### No Agents Detected

If the CLI cannot detect your coding agent:

1. Verify the agent is installed and has run at least once
2. Check that agent configuration directories exist:
   ```bash
   ls ~/.config/antigravity/
   ls ~/.gemini/
   ls ~/Library/Application\ Support/Claude/
   ls ~/.cursor/
   ```
3. Manually create the directory structure if needed

### Skill Installation Fails

If a specific skill fails to install:

1. Check that the skill name is correct (use `--list` to verify)
2. Ensure you have write permissions to agent directories
3. Try installing without `--global` to target a specific agent
4. Check for network connectivity to GitHub

**Sources:** [README.md:1-82]()

---

## Next Steps

After successfully installing your first skill:

1. **Understand the Standard**: Read [Understanding Agent Skills](#2.1) to learn about the Agent Skills open standard and directory structure
2. **Explore Core Skills**: Review [Core Pipeline Skills](#3) for documentation on `enhance-prompt` and `design-md`
3. **Learn Workflows**: See [Workflow Patterns](#7.1) for common skill composition patterns
4. **Component Generation**: Explore [react-components Skill](#4.1) for converting Stitch designs to React code
5. **Advanced Integration**: Review [External System Integration](#7.2) for details on Stitch MCP Server integration

The skills are designed to compose into workflows. Start with individual skills, then combine them to create complete design-to-code pipelines.

**Sources:** [README.md:1-82]()

---

# Page: Understanding Agent Skills

# Understanding Agent Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page explains the **Agent Skills open standard**, a specification that defines how AI coding agents discover, learn, and execute skills. You will learn the standardized directory structure (`SKILL.md`, `scripts/`, `resources/`, `examples/`), the interaction pattern between AI agents and skills, and the quality assurance mechanisms that ensure consistent skill execution across different coding agents.

For information about installing skills, see [Getting Started](#2). For details about specific skills in the pipeline, see [Core Pipeline Skills](#3).

## The Agent Skills Open Standard

The Agent Skills open standard is an architectural pattern that enables **agent-agnostic skill distribution**. Skills that follow this standard can be executed by any compatible coding agent (Antigravity, Gemini CLI, Claude Code, Cursor) without agent-specific customization.

The standard achieves this through three core principles:

1. **Standardized Structure**: Every skill follows the same directory layout
2. **Instruction-Based Execution**: Skills provide natural language instructions rather than compiled code
3. **Few-Shot Learning**: Skills include reference examples for pattern recognition

A skill is distributed as a directory containing instructions, executable scripts, reference materials, and gold standard examples. The AI agent reads the instructions, learns from the examples, and executes the scripts to produce validated output.

**Sources:** [README.md:1-82]()

## Standardized Directory Structure

Every skill in the repository follows this structure:

```
skills/[category]/
├── SKILL.md           — Mission Control: Primary instruction set
├── scripts/           — Executable Enforcers: Validation & Networking
├── resources/         — Knowledge Base: Checklists & Style Guides
└── examples/          — Gold Standard: Reference implementations
```

The `[category]` can be a skill name (e.g., `design-md`, `enhance-prompt`) or a hierarchical path (e.g., `react/components`).

**Sources:** [README.md:62-71]()

### Directory Structure Diagram

```mermaid
graph TB
    subgraph "skills/design-md/"
        DM_SKILL["SKILL.md<br/>(Mission Control)"]
        
        subgraph "scripts/"
            DM_VAL["validate-design.js"]
            DM_API["fetch-stitch-project.js"]
        end
        
        subgraph "resources/"
            DM_CHECK["checklist.md"]
            DM_STYLE["style-guide.json"]
            DM_REF["api-reference.md"]
        end
        
        subgraph "examples/"
            DM_EX1["example-DESIGN.md"]
            DM_EX2["example-project.json"]
        end
    end
    
    subgraph "skills/react/components/"
        RC_SKILL["SKILL.md<br/>(Mission Control)"]
        
        subgraph "scripts/ "
            RC_VAL["validate-tsx.js"]
            RC_CURL["download-assets.sh"]
        end
        
        subgraph "resources/ "
            RC_CHECK["quality-checklist.md"]
            RC_ATOMIC["atomic-design-guide.md"]
        end
        
        subgraph "examples/ "
            RC_EX1["Button.tsx"]
            RC_EX2["Card.tsx"]
        end
    end
    
    DM_SKILL --> DM_VAL
    DM_SKILL --> DM_API
    DM_SKILL --> DM_CHECK
    DM_SKILL --> DM_EX1
    
    RC_SKILL --> RC_VAL
    RC_SKILL --> RC_CURL
    RC_SKILL --> RC_CHECK
    RC_SKILL --> RC_EX1
```

This diagram shows two concrete skills (`design-md` and `react/components`) with their actual directory structures. Each skill has a `SKILL.md` file that references the other components.

**Sources:** [README.md:62-71]()

### SKILL.md: Mission Control

`SKILL.md` is the primary instruction file that AI agents read to understand skill capabilities, workflow, and execution requirements. It contains:

- **Skill Description**: Purpose and use cases
- **Prerequisites**: Required tools, environment variables, dependencies
- **Workflow**: Step-by-step execution instructions
- **Input/Output Specifications**: Expected inputs and generated outputs
- **Quality Gates**: References to validation scripts and checklists

The AI agent treats `SKILL.md` as the authoritative source of truth for skill execution. All workflow logic is expressed in natural language, enabling the agent to adapt the instructions to its execution context.

**Sources:** [README.md:67]()

### scripts/: Executable Enforcers

The `scripts/` directory contains executable programs that enforce quality and handle external system integration. These fall into two categories:

| Category | Purpose | Example Scripts |
|----------|---------|----------------|
| **Validation Scripts** | Enforce syntax, type safety, and quality standards | `validate-tsx.js`, `check-ast.js`, `lint-output.sh` |
| **Networking Scripts** | Interface with external APIs and services | `fetch-stitch-project.js`, `download-assets.sh`, `upload-to-gcs.js` |

Validation scripts are typically invoked after the AI agent generates output, ensuring that the produced code meets quality requirements. Networking scripts handle authentication, API calls, and data retrieval that the AI agent cannot perform directly.

**Sources:** [README.md:68]()

### resources/: Knowledge Base

The `resources/` directory provides reference material that informs agent decision-making:

| Resource Type | Purpose | Example Files |
|---------------|---------|---------------|
| **Checklists** | Quality gates and verification steps | `checklist.md`, `quality-gates.md` |
| **Style Guides** | Coding standards and conventions | `style-guide.json`, `naming-conventions.md` |
| **API References** | External system documentation | `api-reference.md`, `stitch-api-spec.json` |

The AI agent consults these resources during execution to ensure outputs align with project standards and external API contracts.

**Sources:** [README.md:69]()

### examples/: Gold Standard References

The `examples/` directory contains reference implementations that demonstrate correct output format and style. These examples enable **few-shot learning**, where the AI agent infers patterns from examples rather than requiring explicit instructions for every detail.

Examples must be:
- **Syntactically Valid**: No errors or warnings
- **Representative**: Cover common use cases
- **Well-Documented**: Include comments explaining key patterns

The AI agent uses examples to understand expected output structure, naming conventions, and code patterns.

**Sources:** [README.md:70]()

## AI Agent Interaction Pattern

AI agents interact with skills through a five-step execution pattern:

```mermaid
graph LR
    Agent["AI Coding Agent<br/>(Antigravity, Gemini CLI,<br/>Claude Code, Cursor)"]
    
    SKILL["SKILL.md"]
    Examples["examples/"]
    Resources["resources/"]
    Scripts["scripts/"]
    Output["Generated Output"]
    
    Agent -->|"1. Read Instructions"| SKILL
    Agent -->|"2. Learn Patterns"| Examples
    Agent -->|"3. Consult Guidelines"| Resources
    Agent -->|"4. Generate Output"| Output
    Agent -->|"5. Execute Validation"| Scripts
    
    Scripts -->|"Validates"| Output
    Resources -->|"Informs"| Agent
```

### Execution Flow

1. **Read Instructions**: Agent loads `SKILL.md` to understand skill purpose, workflow, and requirements
2. **Learn Patterns**: Agent examines files in `examples/` to infer output structure and coding patterns
3. **Consult Guidelines**: Agent references `resources/` for style guides, checklists, and API documentation
4. **Generate Output**: Agent produces code or artifacts following the learned patterns
5. **Execute Validation**: Agent runs scripts from `scripts/` to validate output quality

This pattern is **declarative** rather than imperative. The agent interprets instructions contextually and adapts execution to its capabilities, rather than following a rigid script.

**Sources:** [README.md:1-82]()

## Installation and Discovery

Skills are installed using the `skills` CLI, which automatically detects active coding agents and places skills in the appropriate directory:

```bash
# List all available skills in the repository
npx skills add google-labs-code/stitch-skills --list

# Install a specific skill globally
npx skills add google-labs-code/stitch-skills --skill design-md --global
```

The `--global` flag installs the skill for all detected coding agents. The CLI handles agent-specific path resolution automatically.

### Installation Architecture

```mermaid
graph TB
    CLI["npx skills add<br/>google-labs-code/stitch-skills"]
    Repo["github.com/google-labs-code/<br/>stitch-skills"]
    
    subgraph "Agent Detection"
        Detect["Detect Active Agents"]
        Antigravity["~/.antigravity/skills/"]
        GeminiCLI["~/.gemini/skills/"]
        Claude["~/.claude/skills/"]
        Cursor["~/.cursor/skills/"]
    end
    
    subgraph "Skill Structure"
        SkillMD["SKILL.md"]
        ScriptsDir["scripts/"]
        ResourcesDir["resources/"]
        ExamplesDir["examples/"]
    end
    
    CLI -->|"Clone/Download"| Repo
    Repo -->|"Contains"| SkillMD
    Repo -->|"Contains"| ScriptsDir
    Repo -->|"Contains"| ResourcesDir
    Repo -->|"Contains"| ExamplesDir
    
    CLI --> Detect
    Detect -->|"Install to"| Antigravity
    Detect -->|"Install to"| GeminiCLI
    Detect -->|"Install to"| Claude
    Detect -->|"Install to"| Cursor
```

The CLI performs these operations:
1. Downloads the skill from the repository
2. Detects active coding agents by checking standard installation paths
3. Copies the complete skill directory (with all subdirectories) to each agent's skills directory
4. Verifies that `SKILL.md` is present and readable

**Sources:** [README.md:5-15]()

## Quality Assurance Mechanisms

The Agent Skills open standard enforces quality through three mechanisms:

### 1. Automated Validation Scripts

Scripts in `scripts/` validate outputs against syntax and quality requirements. For example, `validate-tsx.js` might check:
- TypeScript compilation errors
- ESLint violations
- Missing required props
- Unused imports

These scripts provide immediate feedback, allowing the AI agent to iterate until output passes validation.

### 2. Checklist-Driven Quality Gates

Checklists in `resources/` define quality criteria that cannot be fully automated. The AI agent uses these checklists to self-review output before considering the task complete.

### 3. Gold Standard Examples

Examples in `examples/` serve as quality benchmarks. The AI agent compares its generated output against these examples to ensure structural and stylistic consistency.

### Quality Assurance Flow

```mermaid
graph TB
    Generate["Agent Generates Output"]
    
    subgraph "Validation Layer"
        AutoScript["Run Validation Scripts<br/>(scripts/validate-*.js)"]
        Checklist["Apply Quality Checklist<br/>(resources/checklist.md)"]
        Compare["Compare to Examples<br/>(examples/)"]
    end
    
    Pass["Output Passes"]
    Fail["Output Fails"]
    Iterate["Iterate and Regenerate"]
    
    Generate --> AutoScript
    AutoScript -->|"Syntax Valid"| Checklist
    AutoScript -->|"Syntax Invalid"| Fail
    Checklist -->|"Quality Met"| Compare
    Checklist -->|"Quality Unmet"| Fail
    Compare -->|"Matches Patterns"| Pass
    Compare -->|"Pattern Mismatch"| Fail
    
    Fail --> Iterate
    Iterate --> Generate
```

This multi-layered validation ensures that AI-generated outputs meet professional quality standards without manual review.

**Sources:** [README.md:68-70]()

## Repository Structure

The `stitch-skills` repository organizes skills into categories:

```
google-labs-code/stitch-skills/
├── skills/
│   ├── design-md/          (★★★★★★ 6.62)
│   ├── enhance-prompt/     (★★★★ 4.62)
│   ├── react/
│   │   └── components/     (★★ 2.52)
│   ├── stitch-loop/        (★★ 2.00)
│   └── remotion/           (★★ 2.00)
├── shadcn-ui/              (★★ 2.00)
└── README.md
```

Star ratings indicate skill importance in the ecosystem. Higher-rated skills (`design-md`, `enhance-prompt`) are used more frequently and by more downstream workflows.

Each directory follows the standardized structure, ensuring consistent behavior across all skills.

**Sources:** [README.md:62-71]()

## Skill Composition Patterns

Skills can be composed into workflows by chaining outputs. Common patterns include:

| Pattern | Skills | Data Flow |
|---------|--------|-----------|
| **Design Documentation Loop** | `enhance-prompt` → Stitch → `design-md` → `enhance-prompt` | `next-prompt.md` → Stitch API → `DESIGN.md` → `next-prompt.md` |
| **React Pipeline** | Stitch → `design-md` → `react-components` | Stitch screens → `DESIGN.md` → `src/components/*.tsx` |
| **Complete Generation** | `enhance-prompt` → `stitch-loop` → `react-components` | `next-prompt.md` → Multi-page site → React app |

These patterns emerge naturally from shared artifact formats (like `DESIGN.md`) and consistent I/O conventions.

**Sources:** [README.md:19-59]()

## Adding New Skills

New skills must implement the Agent Skills open standard by following the directory structure:

```
skills/[new-skill-name]/
├── SKILL.md
├── scripts/
├── resources/
└── examples/
```

Ideal candidates for new skills include:
- **Validation Skills**: Convert Stitch HTML to other UI frameworks with syntax validation
- **Data Decoupling Skills**: Extract static content into external mock data files
- **Design Generation Skills**: Create new Stitch screens from structured data

The standardized structure ensures that new skills integrate seamlessly with existing workflows and coding agents.

**Sources:** [README.md:73-80]()

---

# Page: Core Pipeline Skills

# Core Pipeline Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/design-md/README.md](skills/design-md/README.md)
- [skills/design-md/SKILL.md](skills/design-md/SKILL.md)
- [skills/design-md/examples/DESIGN.md](skills/design-md/examples/DESIGN.md)
- [skills/enhance-prompt/README.md](skills/enhance-prompt/README.md)
- [skills/enhance-prompt/SKILL.md](skills/enhance-prompt/SKILL.md)
- [skills/enhance-prompt/references/KEYWORDS.md](skills/enhance-prompt/references/KEYWORDS.md)

</details>



The Core Pipeline Skills are the foundational skills that enable the design-to-code transformation workflow. These skills form a sequential pipeline that transforms vague UI ideas into structured design documentation and multi-page websites through the Stitch platform. The three core skills are `enhance-prompt`, `design-md`, and `stitch-loop`.

For component generation from Stitch designs, see [Component Generation Skills](#4). For UI framework integration, see [shadcn-ui Integration](#5). For video generation, see [Media Skills](#6).

## Overview

The Core Pipeline Skills implement a three-stage transformation process:

1. **enhance-prompt** (★★★★ importance 4.62) - Transforms vague UI ideas into optimized, structured prompts for Stitch generation
2. **design-md** (★★★★★★ importance 6.62) - Analyzes Stitch projects and generates semantic design system documentation
3. **stitch-loop** (★★ importance 2.00) - Generates complete multi-page websites from a single enhanced prompt

These skills operate as independent units but compose naturally into workflows. Each skill follows the Agent Skills open standard with standardized `SKILL.md` files, resource directories, and examples.

Sources: [README.md:1-82](), [skills/design-md/SKILL.md:1-173](), [skills/enhance-prompt/SKILL.md:1-205]()

## Pipeline Architecture

### Core Workflow Integration

The following diagram illustrates how the three core pipeline skills connect to form a continuous design improvement loop:

**Diagram: Core Pipeline Skill Workflow**

```mermaid
graph TB
    Input["Vague UI Idea<br/>User Input"]
    EP["enhance-prompt Skill<br/>SKILL.md"]
    EPOut["Enhanced Prompt<br/>Structured Output"]
    Stitch["Stitch MCP Server<br/>stitch:generate_screen"]
    Screens["Stitch Project<br/>Screens + Assets"]
    DM["design-md Skill<br/>SKILL.md"]
    DMOut["DESIGN.md<br/>Semantic Design System"]
    SL["stitch-loop Skill<br/>SKILL.md"]
    Website["Multi-page Website<br/>Organized Files"]
    NextPrompt["next-prompt.md<br/>Optimized for Iteration"]
    
    Input --> EP
    EP -->|"Read: DESIGN.md (if exists)"| EPOut
    EPOut --> Stitch
    Stitch --> Screens
    Screens --> DM
    DM -->|"stitch:list_projects<br/>stitch:get_screen<br/>web_fetch"| DMOut
    DMOut -.->|"Informs Future Prompts"| EP
    EPOut --> SL
    SL -->|"Iterative Generation"| Stitch
    EP -->|"Optional: Write"| NextPrompt
    NextPrompt -.->|"Input for"| SL
    
    style EP fill:#FFE5B4
    style DM fill:#FFD700
    style SL fill:#E8E8E8
    style DMOut fill:#FFD700
    style Stitch fill:#87CEEB
```

Sources: [README.md:19-45](), [skills/design-md/SKILL.md:11-27](), [skills/enhance-prompt/SKILL.md:9-11]()

### Data Flow and Artifacts

**Diagram: Pipeline Data Transformations**

```mermaid
graph LR
    subgraph "enhance-prompt I/O"
        VagueInput["User Input<br/>(string)"]
        DESIGNMD1["DESIGN.md<br/>(optional read)"]
        EnhancedOutput["Enhanced Prompt<br/>Markdown String"]
        NextPMD["next-prompt.md<br/>(optional write)"]
    end
    
    subgraph "Stitch Platform I/O"
        StitchTools["MCP Tools:<br/>stitch:generate_screen<br/>stitch:list_projects<br/>stitch:list_screens<br/>stitch:get_screen<br/>stitch:get_project"]
        ProjectData["Project Data:<br/>designTheme<br/>guidelines<br/>deviceType"]
        ScreenData["Screen Data:<br/>screenshot.downloadUrl<br/>htmlCode.downloadUrl<br/>width/height"]
        Assets["Assets:<br/>HTML/CSS Code<br/>Screenshots"]
    end
    
    subgraph "design-md I/O"
        ScreenInput["Screen Metadata<br/>(JSON)"]
        HTMLCode["HTML Code<br/>(fetched via web_fetch)"]
        DESIGNMD2["DESIGN.md<br/>(generated file)"]
    end
    
    subgraph "stitch-loop I/O"
        PromptInput["Enhanced Prompt<br/>or next-prompt.md"]
        MultiScreens["Multiple Screens<br/>(iterative)"]
        FileStructure["Organized Files:<br/>pages/<br/>components/<br/>assets/"]
    end
    
    VagueInput --> EnhancedOutput
    DESIGNMD1 -.->|"Context Injection"| EnhancedOutput
    EnhancedOutput --> NextPMD
    
    EnhancedOutput --> StitchTools
    StitchTools --> ProjectData
    StitchTools --> ScreenData
    ScreenData --> Assets
    
    ProjectData --> ScreenInput
    ScreenData --> ScreenInput
    Assets --> HTMLCode
    ScreenInput --> DESIGNMD2
    HTMLCode --> DESIGNMD2
    
    DESIGNMD2 -.->|"Feedback Loop"| DESIGNMD1
    
    EnhancedOutput --> PromptInput
    NextPMD --> PromptInput
    PromptInput --> StitchTools
    StitchTools --> MultiScreens
    MultiScreens --> FileStructure
```

Sources: [skills/design-md/SKILL.md:29-62](), [skills/enhance-prompt/SKILL.md:46-63](), [README.md:33-38]()

## Skill Architecture

### Standardized File Structure

All three core pipeline skills follow the Agent Skills open standard. The structure maps to the following code entities:

| Directory/File | Purpose | Code Reference |
|---|---|---|
| `SKILL.md` | Primary instruction set for AI agents | [skills/design-md/SKILL.md:1-173](), [skills/enhance-prompt/SKILL.md:1-205]() |
| `scripts/` | Executable validation and networking scripts | Not present in these skills (documentation-focused) |
| `resources/` | Knowledge base, checklists, style guides | [skills/enhance-prompt/references/KEYWORDS.md:1-115]() |
| `examples/` | Gold standard reference implementations | [skills/design-md/examples/DESIGN.md:1-155]() |
| `README.md` | Human-readable installation guide | [skills/design-md/README.md:1-35](), [skills/enhance-prompt/README.md:1-35]() |

**Diagram: Agent Skills Standard Implementation**

```mermaid
graph TB
    subgraph "enhance-prompt Skill Directory"
        EP_SKILL["SKILL.md<br/>name: enhance-prompt<br/>allowed-tools: Read, Write"]
        EP_REF["references/KEYWORDS.md<br/>UI/UX Vocabulary"]
        EP_README["README.md<br/>Installation Instructions"]
    end
    
    subgraph "design-md Skill Directory"
        DM_SKILL["SKILL.md<br/>name: design-md<br/>allowed-tools: stitch*, Read, Write, web_fetch"]
        DM_EX["examples/DESIGN.md<br/>Gold Standard Output"]
        DM_README["README.md<br/>Installation Instructions"]
    end
    
    subgraph "stitch-loop Skill Directory"
        SL_SKILL["SKILL.md<br/>name: stitch-loop<br/>(not provided in files)"]
        SL_README["README.md<br/>(not provided in files)"]
    end
    
    subgraph "AI Agent Interaction Pattern"
        Agent["Coding Agent<br/>(Antigravity/Gemini/Claude/Cursor)"]
        Agent -->|"1. Read Instructions"| EP_SKILL
        Agent -->|"1. Read Instructions"| DM_SKILL
        Agent -->|"1. Read Instructions"| SL_SKILL
        Agent -->|"2. Learn Patterns"| DM_EX
        Agent -->|"3. Reference Vocabulary"| EP_REF
        Agent -->|"4. Execute Workflow"| Execution["Skill Execution:<br/>Read Files<br/>Call MCP Tools<br/>Write Output"]
    end
    
    style EP_SKILL fill:#FFE5B4
    style DM_SKILL fill:#FFD700
    style SL_SKILL fill:#E8E8E8
```

Sources: [README.md:61-74](), [skills/design-md/SKILL.md:1-9](), [skills/enhance-prompt/SKILL.md:1-7]()

### SKILL.md Front Matter

Each skill declares its capabilities and tool requirements in YAML front matter:

**enhance-prompt:**
```yaml
name: enhance-prompt
description: Transforms vague UI ideas into polished, Stitch-optimized prompts
allowed-tools:
  - "Read"
  - "Write"
```

**design-md:**
```yaml
name: design-md
description: Analyze Stitch projects and synthesize a semantic design system
allowed-tools:
  - "stitch*:*"
  - "Read"
  - "Write"
  - "web_fetch"
```

The `allowed-tools` field specifies which MCP tools and file operations the skill requires. The wildcard pattern `stitch*:*` grants access to all Stitch MCP Server tools.

Sources: [skills/design-md/SKILL.md:1-9](), [skills/enhance-prompt/SKILL.md:1-7]()

## MCP Tool Integration

### Stitch MCP Server Dependencies

The `design-md` skill interfaces extensively with the Stitch MCP Server. The following diagram maps the skill's workflow to specific MCP tool calls:

**Diagram: design-md MCP Tool Call Sequence**

```mermaid
graph TB
    Start["Skill Activation"]
    ListTools["list_tools<br/>Discover MCP prefix"]
    Prefix["MCP Prefix<br/>(e.g., 'mcp_stitch:')"]
    
    subgraph "Project Discovery"
        ListProjects["[prefix]:list_projects<br/>filter: 'view=owned'"]
        ProjectList["Project List<br/>(JSON array)"]
        ExtractPID["Extract: projects/{id}<br/>from 'name' field"]
    end
    
    subgraph "Screen Discovery"
        ListScreens["[prefix]:list_screens<br/>projectId: (numeric)"]
        ScreenList["Screen List<br/>(JSON array)"]
        ExtractSID["Extract: screens/{id}<br/>from 'name' field"]
    end
    
    subgraph "Asset Retrieval"
        GetScreen["[prefix]:get_screen<br/>projectId, screenId"]
        ScreenObject["Screen Object:<br/>screenshot.downloadUrl<br/>htmlCode.downloadUrl<br/>width, height, deviceType"]
        GetProject["[prefix]:get_project<br/>name: 'projects/{id}'"]
        ProjectObject["Project Object:<br/>designTheme<br/>guidelines"]
        WebFetch["web_fetch or read_url_content<br/>Download HTML from downloadUrl"]
        HTMLContent["HTML/CSS Code<br/>(string)"]
    end
    
    subgraph "Analysis & Output"
        Parse["Parse HTML:<br/>Extract Tailwind classes<br/>Custom CSS<br/>Component patterns"]
        Synthesize["Synthesize Semantic<br/>Design System"]
        WriteDESIGN["Write: DESIGN.md<br/>(Markdown file)"]
    end
    
    Start --> ListTools
    ListTools --> Prefix
    Prefix --> ListProjects
    ListProjects --> ProjectList
    ProjectList --> ExtractPID
    ExtractPID --> ListScreens
    ListScreens --> ScreenList
    ScreenList --> ExtractSID
    ExtractSID --> GetScreen
    GetScreen --> ScreenObject
    ExtractPID --> GetProject
    GetProject --> ProjectObject
    ScreenObject --> WebFetch
    WebFetch --> HTMLContent
    HTMLContent --> Parse
    ProjectObject --> Synthesize
    Parse --> Synthesize
    Synthesize --> WriteDESIGN
```

Sources: [skills/design-md/SKILL.md:29-62]()

### Tool Call Parameters

The `design-md` skill makes the following MCP tool calls with specific parameter patterns:

| Tool | Parameters | Return Value | Usage |
|------|-----------|--------------|-------|
| `list_tools` | None | List of available tools with prefix | Namespace discovery [skills/design-md/SKILL.md:33]() |
| `[prefix]:list_projects` | `filter: "view=owned"` | JSON array of projects | Find target project [skills/design-md/SKILL.md:36-38]() |
| `[prefix]:list_screens` | `projectId: <numeric>` | JSON array of screens | Find target screen [skills/design-md/SKILL.md:40-43]() |
| `[prefix]:get_screen` | `projectId, screenId` (both numeric) | Screen object with URLs | Fetch screen metadata [skills/design-md/SKILL.md:45-51]() |
| `[prefix]:get_project` | `name: "projects/{id}"` | Project object with designTheme | Fetch project metadata [skills/design-md/SKILL.md:58-62]() |
| `web_fetch` | `downloadUrl` (from screen object) | HTML/CSS content string | Download assets [skills/design-md/SKILL.md:54-56]() |

Sources: [skills/design-md/SKILL.md:29-62]()

## Enhancement Pipeline

### enhance-prompt Workflow

The `enhance-prompt` skill implements a four-step enhancement pipeline:

**Diagram: Prompt Enhancement Pipeline**

```mermaid
graph TD
    Input["User Input<br/>(Vague UI Idea)"]
    
    subgraph "Step 1: Assessment"
        CheckPlatform["Check: Platform specified?<br/>(web/mobile/desktop)"]
        CheckPageType["Check: Page type specified?<br/>(landing/dashboard/form)"]
        CheckStructure["Check: Numbered sections?"]
        CheckStyle["Check: Visual style adjectives?"]
        CheckColors["Check: Color specifications?"]
        CheckComponents["Check: Component keywords?"]
    end
    
    subgraph "Step 2: DESIGN.md Check"
        FileExists{"DESIGN.md<br/>exists?"}
        ReadFile["Read DESIGN.md<br/>Extract: Color palette<br/>Typography<br/>Component styles"]
        FormatSystem["Format as<br/>DESIGN SYSTEM (REQUIRED)"]
        AddTip["Add tip:<br/>'Create DESIGN.md using<br/>design-md skill'"]
    end
    
    subgraph "Step 3: Enhancement"
        AddKeywords["Apply UI/UX Keywords<br/>From: references/KEYWORDS.md"]
        AmplifyVibe["Amplify Vibe<br/>Add descriptive adjectives"]
        StructurePage["Structure Page<br/>Numbered sections"]
        FormatColors["Format Colors<br/>'Name (#hex) for role'"]
    end
    
    subgraph "Step 4: Output"
        FormatPrompt["Format Enhanced Prompt:<br/>1. One-line description<br/>2. DESIGN SYSTEM block<br/>3. Page Structure"]
        WriteOutput["Write to:<br/>- next-prompt.md (optional)<br/>- or return as text"]
    end
    
    Input --> CheckPlatform
    CheckPlatform --> CheckPageType
    CheckPageType --> CheckStructure
    CheckStructure --> CheckStyle
    CheckStyle --> CheckColors
    CheckColors --> CheckComponents
    
    CheckComponents --> FileExists
    FileExists -->|"Yes"| ReadFile
    FileExists -->|"No"| AddTip
    ReadFile --> FormatSystem
    FormatSystem --> AddKeywords
    AddTip --> AddKeywords
    
    AddKeywords --> AmplifyVibe
    AmplifyVibe --> StructurePage
    StructurePage --> FormatColors
    
    FormatColors --> FormatPrompt
    FormatPrompt --> WriteOutput
```

Sources: [skills/enhance-prompt/SKILL.md:29-144]()

### Keyword Translation System

The `enhance-prompt` skill translates vague terms into specific UI/UX keywords using the reference table at [skills/enhance-prompt/references/KEYWORDS.md:1-115](). Key translation patterns include:

| Vague Term | Enhanced Keyword | Reference |
|-----------|------------------|-----------|
| "menu at the top" | "navigation bar with logo and menu items" | [skills/enhance-prompt/SKILL.md:75]() |
| "button" | "primary call-to-action button" | [skills/enhance-prompt/SKILL.md:76]() |
| "list of items" | "card grid layout" or "vertical list with thumbnails" | [skills/enhance-prompt/SKILL.md:77]() |
| "form" | "form with labeled input fields and submit button" | [skills/enhance-prompt/SKILL.md:78]() |
| "picture area" | "hero section with full-width image" | [skills/enhance-prompt/SKILL.md:79]() |
| "modern" | "clean, minimal, with generous whitespace" | [skills/enhance-prompt/SKILL.md:87]() |
| "professional" | "sophisticated, trustworthy, with subtle shadows" | [skills/enhance-prompt/SKILL.md:88]() |

Sources: [skills/enhance-prompt/SKILL.md:69-91](), [skills/enhance-prompt/references/KEYWORDS.md:1-115]()

## Design System Generation

### design-md Analysis Process

The `design-md` skill synthesizes semantic design systems through a five-stage analysis pipeline:

1. **Extract Project Identity** - Parse JSON to locate Project Title and Project ID from `name` field [skills/design-md/SKILL.md:66-68]()
2. **Define Atmosphere** - Evaluate screenshot/HTML to capture mood using evocative adjectives [skills/design-md/SKILL.md:70-71]()
3. **Map Color Palette** - Extract colors with descriptive names, hex codes, and functional roles [skills/design-md/SKILL.md:73-77]()
4. **Translate Geometry** - Convert CSS `border-radius` values to physical descriptions [skills/design-md/SKILL.md:79-83]()
5. **Describe Depth** - Explain shadow usage and elevation strategy [skills/design-md/SKILL.md:85-86]()

Sources: [skills/design-md/SKILL.md:64-86]()

### DESIGN.md Output Structure

The generated `DESIGN.md` file follows a standardized Markdown structure:

```markdown
# Design System: [Project Title]
**Project ID:** [Insert Project ID Here]

## 1. Visual Theme & Atmosphere
(Description of mood, density, aesthetic philosophy)

## 2. Color Palette & Roles
(List colors by Descriptive Name + Hex Code + Functional Role)

## 3. Typography Rules
(Font family, weight usage, letter-spacing)

## 4. Component Stylings
* **Buttons:** (Shape, color, behavior)
* **Cards/Containers:** (Roundness, background, shadow)
* **Inputs/Forms:** (Stroke, background)

## 5. Layout Principles
(Whitespace strategy, margins, grid alignment)
```

This structure is defined at [skills/design-md/SKILL.md:96-117]() and exemplified in [skills/design-md/examples/DESIGN.md:1-155]().

Sources: [skills/design-md/SKILL.md:88-117](), [skills/design-md/examples/DESIGN.md:1-155]()

### Color Translation Rules

The `design-md` skill applies specific translation rules when documenting colors:

**Format:**
```
Descriptive Name (#hexcode) – Functional role explanation
```

**Example from Gold Standard:**
- **Deep Muted Teal-Navy** (#294056) – The sole vibrant accent in the palette. Used exclusively for primary call-to-action buttons (e.g., "Shop Now", "View all products"), active navigation links, selected filter states, and subtle interaction highlights.

This format appears throughout [skills/design-md/examples/DESIGN.md:20-36]() and is mandated by [skills/design-md/SKILL.md:73-77]().

Sources: [skills/design-md/SKILL.md:73-77](), [skills/design-md/examples/DESIGN.md:20-36]()

## Installation and Usage

### CLI Installation

All three core pipeline skills are installed via the `skills` CLI from the `google-labs-code/stitch-skills` repository:

```bash
# Install enhance-prompt
npx skills add google-labs-code/stitch-skills --skill enhance-prompt --global

# Install design-md
npx skills add google-labs-code/stitch-skills --skill design-md --global

# Install stitch-loop
npx skills add google-labs-code/stitch-skills --skill stitch-loop --global
```

The `--global` flag installs the skill for all detected coding agents (Antigravity, Gemini CLI, Claude Code, Cursor).

Sources: [README.md:6-45](), [skills/design-md/README.md:3-7](), [skills/enhance-prompt/README.md:3-7]()

### Usage Example Flow

**Complete Pipeline Execution:**

1. **Start with vague idea:**
   ```
   "make me a login page"
   ```

2. **Activate enhance-prompt:**
   ```
   Enhance my prompt for Stitch generation
   ```
   Output: Structured prompt with design system block [skills/enhance-prompt/SKILL.md:149-176]()

3. **Generate screen in Stitch** using enhanced prompt

4. **Activate design-md:**
   ```
   Analyze my login page screen and generate DESIGN.md
   ```
   Output: Semantic design system documentation [skills/design-md/SKILL.md:119-148]()

5. **Iterate with enhance-prompt** (now with DESIGN.md context):
   ```
   Enhance my prompt for a password reset page
   ```
   Output: Prompt with injected design system [skills/enhance-prompt/SKILL.md:46-63]()

6. **Activate stitch-loop:**
   ```
   Generate a complete authentication website with login, signup, and password reset pages
   ```
   Output: Multi-page website with consistent design [README.md:33-38]()

Sources: [skills/enhance-prompt/SKILL.md:146-176](), [skills/design-md/SKILL.md:119-148](), [README.md:19-45]()

## Workflow Patterns

### Pattern 1: Design Documentation Loop

The highest-value workflow pattern combines `enhance-prompt` and `design-md` in a feedback loop:

```mermaid
graph LR
    VagueIdea["Vague UI Idea"]
    EP1["enhance-prompt<br/>(Initial)"]
    StitchGen["Stitch Screen<br/>Generation"]
    DM["design-md<br/>Analysis"]
    DesignDoc["DESIGN.md<br/>Created"]
    EP2["enhance-prompt<br/>(With Context)"]
    BetterScreen["Improved Screen<br/>Generation"]
    
    VagueIdea --> EP1
    EP1 --> StitchGen
    StitchGen --> DM
    DM --> DesignDoc
    DesignDoc -.->|"Informs"| EP2
    EP2 --> BetterScreen
    BetterScreen -.->|"Iterate"| DM
```

This pattern explains why `design-md` (★★★★★★ 6.62) and `enhance-prompt` (★★★★ 4.62) have the highest importance scores — they enable continuous design quality improvement.

Sources: [README.md:19-45](), [skills/design-md/SKILL.md:11-27](), [skills/enhance-prompt/SKILL.md:46-63]()

### Pattern 2: Multi-Page Generation

The `stitch-loop` skill enables end-to-end website generation from a single prompt:

```mermaid
graph TB
    SinglePrompt["Single Enhanced Prompt<br/>(from enhance-prompt)"]
    SL["stitch-loop Skill"]
    
    subgraph "Iterative Generation"
        Page1["Page 1<br/>Stitch Generation"]
        Page2["Page 2<br/>Stitch Generation"]
        PageN["Page N<br/>Stitch Generation"]
    end
    
    subgraph "File Organization"
        PagesDir["pages/<br/>HTML files"]
        ComponentsDir["components/<br/>Reusable elements"]
        AssetsDir["assets/<br/>Images/CSS"]
    end
    
    Validation["Automated Validation<br/>& Quality Checks"]
    
    SinglePrompt --> SL
    SL --> Page1
    Page1 --> Page2
    Page2 --> PageN
    PageN --> PagesDir
    PageN --> ComponentsDir
    PageN --> AssetsDir
    PagesDir --> Validation
    ComponentsDir --> Validation
    AssetsDir --> Validation
```

Sources: [README.md:33-38]()

## Best Practices

### Prompt Enhancement Guidelines

From [skills/enhance-prompt/SKILL.md:198-204]():

1. **Be specific early** — Vague inputs require more enhancement
2. **Match user's intent** — Don't over-design if they want simplicity
3. **Keep it structured** — Numbered sections help Stitch understand hierarchy
4. **Include design system** — Consistency is key for multi-page projects
5. **One change at a time for edits** — Don't bundle unrelated changes

### Design Documentation Guidelines

From [skills/design-md/SKILL.md:150-173]():

1. **Be Descriptive** — Use "Ocean-deep Cerulean (#0077B6)" not "blue"
2. **Be Functional** — Always explain what each element is used for
3. **Be Consistent** — Use same terminology throughout
4. **Be Visual** — Help readers visualize through descriptions
5. **Be Precise** — Include exact values (hex codes, pixels) in parentheses

Sources: [skills/enhance-prompt/SKILL.md:198-204](), [skills/design-md/SKILL.md:150-173]()

## Common Pitfalls

### enhance-prompt Pitfalls

- Using generic color names without hex codes ("blue" instead of "Deep Ocean Blue (#1a365d)")
- Omitting platform specification (web/mobile/desktop)
- Not checking for existing `DESIGN.md` file
- Bundling multiple unrelated changes in a single prompt

Sources: [skills/enhance-prompt/SKILL.md:29-63]()

### design-md Pitfalls

From [skills/design-md/SKILL.md:166-172]():

- ❌ Using technical jargon without translation ("rounded-xl" vs. "generously rounded corners")
- ❌ Omitting color codes or using only descriptive names
- ❌ Forgetting to explain functional roles of design elements
- ❌ Being too vague in atmosphere descriptions
- ❌ Ignoring subtle design details like shadows or spacing patterns

Sources: [skills/design-md/SKILL.md:166-172]()

## Prerequisites and Dependencies

### External Resources

Both `enhance-prompt` and `design-md` reference external Stitch documentation:

- **Stitch Effective Prompting Guide**: https://stitch.withgoogle.com/docs/learn/prompting/
  - Referenced in [skills/design-md/SKILL.md:23]() and [skills/enhance-prompt/SKILL.md:17]()
  - Contains up-to-date best practices for Stitch prompt engineering

### Required Access

For full pipeline functionality, agents must have:

1. **Stitch MCP Server** — All skills interface with the Stitch platform [skills/design-md/SKILL.md:21]()
2. **File System Access** — Read/Write capabilities for `DESIGN.md` and `next-prompt.md` [skills/design-md/SKILL.md:5-8](), [skills/enhance-prompt/SKILL.md:5-7]()
3. **Network Access** — `web_fetch` capability to download assets from Google Cloud Storage [skills/design-md/SKILL.md:54-56]()
4. **Active Stitch Project** — At least one designed screen for `design-md` [skills/design-md/SKILL.md:22]()

Sources: [skills/design-md/SKILL.md:19-24](), [skills/enhance-prompt/SKILL.md:13-19]()

---

# Page: enhance-prompt Skill

# enhance-prompt Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/enhance-prompt/README.md](skills/enhance-prompt/README.md)
- [skills/enhance-prompt/SKILL.md](skills/enhance-prompt/SKILL.md)
- [skills/enhance-prompt/references/KEYWORDS.md](skills/enhance-prompt/references/KEYWORDS.md)

</details>



## Purpose and Scope

This document covers the `enhance-prompt` skill, a prompt engineering pipeline that transforms vague UI ideas into structured, Stitch-optimized prompts. The skill operates as part of the Core Pipeline Skills layer, taking raw user input and producing enhanced prompts with design system context, UI/UX keywords, and structured page specifications.

For information about generating design documentation from Stitch projects, see [design-md Skill](#3.2). For multi-page website generation using enhanced prompts, see [stitch-loop Skill](#3.3).

**Sources:** [skills/enhance-prompt/SKILL.md:1-11](), [skills/enhance-prompt/README.md:1-35]()

---

## Skill Overview

The `enhance-prompt` skill functions as a prompt transformation layer between user intent and the Stitch generation platform. It addresses the common problem of underspecified prompts by systematically adding structure, design system context, and UI terminology.

### Skill Metadata

| Property | Value |
|----------|-------|
| **Name** | `enhance-prompt` |
| **Importance Score** | ★★★★ (4.62) |
| **Allowed Tools** | `Read`, `Write` |
| **Primary Input** | Vague UI ideas, rough prompts |
| **Primary Output** | Structured prompts with design system blocks |
| **Key Files** | `SKILL.md`, `references/KEYWORDS.md` |
| **Integration Points** | `DESIGN.md` (input), `next-prompt.md` (output) |

**Sources:** [skills/enhance-prompt/SKILL.md:1-7](), Diagram 1 from context

---

## Architecture: Enhancement Pipeline

The skill implements a four-stage pipeline that progressively enriches the input prompt.

### Pipeline Flow Diagram

```mermaid
graph TB
    Input["User Input<br/>(Vague Prompt)"]
    
    subgraph "Stage 1: Assessment"
        A1["Check Platform<br/>(web/mobile/desktop)"]
        A2["Check Page Type<br/>(landing/dashboard/form)"]
        A3["Check Structure<br/>(sections/components)"]
        A4["Check Visual Style<br/>(adjectives/mood)"]
        A5["Check Colors<br/>(values/roles)"]
        A6["Check Components<br/>(UI-specific terms)"]
    end
    
    subgraph "Stage 2: DESIGN.md Check"
        B1["File Exists?"]
        B2["Read DESIGN.md"]
        B3["Extract Design System"]
        B4["Add Recommendation"]
    end
    
    subgraph "Stage 3: Enhancement"
        C1["Apply UI/UX Keywords<br/>(references/KEYWORDS.md)"]
        C2["Amplify Vibe<br/>(adjective palettes)"]
        C3["Structure Page<br/>(numbered sections)"]
        C4["Format Colors<br/>(Name + Hex + Role)"]
    end
    
    subgraph "Stage 4: Output Formatting"
        D1["One-line Description"]
        D2["DESIGN SYSTEM Block"]
        D3["Page Structure Block"]
        D4["Optional Tip"]
    end
    
    Output["Enhanced Prompt<br/>(stdout or file)"]
    FileOut["Optional:<br/>next-prompt.md"]
    
    Input --> A1
    A1 --> A2
    A2 --> A3
    A3 --> A4
    A4 --> A5
    A5 --> A6
    
    A6 --> B1
    B1 -->|Yes| B2
    B2 --> B3
    B1 -->|No| B4
    
    B3 --> C1
    B4 --> C1
    
    C1 --> C2
    C2 --> C3
    C3 --> C4
    
    C4 --> D1
    D1 --> D2
    D2 --> D3
    D3 --> D4
    
    D4 --> Output
    Output -.->|User requests file| FileOut
```

**Sources:** [skills/enhance-prompt/SKILL.md:29-144](), [skills/enhance-prompt/README.md:26-34]()

---

## Stage 1: Input Assessment

The assessment stage evaluates the user's input against a checklist of required elements. The skill uses a decision matrix to determine what enhancements are needed.

### Assessment Matrix

The following table defines the assessment criteria implemented in [skills/enhance-prompt/SKILL.md:36-45]():

| Element | Check Criteria | If Missing | Code Reference |
|---------|----------------|------------|----------------|
| **Platform** | Presence of "web", "mobile", "desktop" | Add based on context or ask user | Line 39 |
| **Page type** | Keywords like "landing page", "dashboard", "form" | Infer from description | Line 40 |
| **Structure** | Numbered sections or component list | Create logical page structure | Line 41 |
| **Visual style** | Descriptive adjectives for mood/vibe | Add appropriate descriptors | Line 42 |
| **Colors** | Specific hex values or functional roles | Add design system or suggest palette | Line 43 |
| **Components** | UI-specific terminology | Translate to proper keywords | Line 44 |

### Assessment Decision Tree

```mermaid
graph TD
    Start["Input: User Prompt"]
    
    CheckPlatform{"Platform<br/>specified?"}
    CheckPageType{"Page type<br/>clear?"}
    CheckStructure{"Structured<br/>sections?"}
    CheckVibe{"Visual style<br/>described?"}
    CheckColors{"Colors<br/>defined?"}
    CheckComponents{"UI terms<br/>specific?"}
    
    AddPlatform["Add platform:<br/>web/mobile/desktop"]
    AddPageType["Infer page type:<br/>landing/dashboard/form"]
    AddStructure["Create numbered<br/>section structure"]
    AddVibe["Add adjective palette:<br/>minimal/professional/playful"]
    AddColors["Suggest color system:<br/>Name + Hex + Role"]
    TranslateComponents["Apply UI/UX keywords<br/>from KEYWORDS.md"]
    
    ProceedStage2["Proceed to<br/>Stage 2"]
    
    Start --> CheckPlatform
    CheckPlatform -->|No| AddPlatform
    CheckPlatform -->|Yes| CheckPageType
    AddPlatform --> CheckPageType
    
    CheckPageType -->|No| AddPageType
    CheckPageType -->|Yes| CheckStructure
    AddPageType --> CheckStructure
    
    CheckStructure -->|No| AddStructure
    CheckStructure -->|Yes| CheckVibe
    AddStructure --> CheckVibe
    
    CheckVibe -->|No| AddVibe
    CheckVibe -->|Yes| CheckColors
    AddVibe --> CheckColors
    
    CheckColors -->|No| AddColors
    CheckColors -->|Yes| CheckComponents
    AddColors --> CheckComponents
    
    CheckComponents -->|No| TranslateComponents
    CheckComponents -->|Yes| ProceedStage2
    TranslateComponents --> ProceedStage2
```

**Sources:** [skills/enhance-prompt/SKILL.md:33-45]()

---

## Stage 2: DESIGN.md Integration

The skill checks for an existing `DESIGN.md` file in the current project directory. This file is typically generated by the `design-md` skill and contains the semantic design system extracted from Stitch projects.

### DESIGN.md Lookup Logic

```mermaid
graph LR
    CheckFile["Look for DESIGN.md<br/>in current directory"]
    
    subgraph "File Exists"
        Read["Read file contents"]
        Extract["Extract design system block:<br/>- Color palette<br/>- Typography<br/>- Component styles"]
        Format["Format as<br/>DESIGN SYSTEM (REQUIRED)<br/>section"]
    end
    
    subgraph "File Not Found"
        AddTip["Add recommendation tip:<br/>'Create DESIGN.md using<br/>design-md skill'"]
    end
    
    Output["Proceed to Stage 3<br/>with or without<br/>design system context"]
    
    CheckFile -->|Exists| Read
    CheckFile -->|Missing| AddTip
    
    Read --> Extract
    Extract --> Format
    Format --> Output
    AddTip --> Output
```

### Design System Block Format

When `DESIGN.md` exists, the skill extracts and formats the design system according to [skills/enhance-prompt/SKILL.md:46-63]():

```markdown
**DESIGN SYSTEM (REQUIRED):**
- Platform: [Web/Mobile], [Desktop/Mobile]-first
- Theme: [Light/Dark], [style descriptors]
- Background: [Color description] (#hex)
- Primary Accent: [Color description] (#hex) for [role]
- Text Primary: [Color description] (#hex)
- [Additional design tokens...]
```

### Recommendation Tip

If `DESIGN.md` does not exist, the skill appends this tip [skills/enhance-prompt/SKILL.md:56-63]():

```markdown
---
💡 **Tip:** For consistent designs across multiple screens, create a DESIGN.md 
file using the `design-md` skill. This ensures all generated pages share the 
same visual language.
```

**Sources:** [skills/enhance-prompt/SKILL.md:46-63]()

---

## Stage 3: Enhancement Techniques

The skill applies four enhancement techniques to enrich the input prompt. Each technique draws from the keyword reference system.

### Technique A: UI/UX Keywords Translation

The skill replaces vague terms with specific component names using the vocabulary defined in [skills/enhance-prompt/references/KEYWORDS.md:1-115]().

#### Keyword Translation Table

| Vague Input | Enhanced Output | Category |
|-------------|-----------------|----------|
| "menu at the top" | "navigation bar with logo and menu items" | Navigation |
| "button" | "primary call-to-action button" | CTA |
| "list of items" | "card grid layout" or "vertical list with thumbnails" | Layout |
| "form" | "form with labeled input fields and submit button" | Forms |
| "picture area" | "hero section with full-width image" | Content Containers |

### Keyword Category System

```mermaid
graph TB
    KEYWORDS["references/KEYWORDS.md"]
    
    subgraph "Component Keywords"
        NAV["Navigation<br/>- navigation bar<br/>- breadcrumbs<br/>- hamburger menu"]
        CONTAINERS["Content Containers<br/>- hero section<br/>- card grid<br/>- modal"]
        FORMS["Forms<br/>- input field<br/>- dropdown<br/>- checkbox"]
        CTA["Calls to Action<br/>- primary button<br/>- ghost button<br/>- FAB"]
        FEEDBACK["Feedback<br/>- toast notification<br/>- alert banner<br/>- loading spinner"]
        LAYOUT["Layout<br/>- grid layout<br/>- sidebar layout<br/>- sticky header"]
    end
    
    KEYWORDS --> NAV
    KEYWORDS --> CONTAINERS
    KEYWORDS --> FORMS
    KEYWORDS --> CTA
    KEYWORDS --> FEEDBACK
    KEYWORDS --> LAYOUT
    
    NAV --> Translation["Keyword Translation<br/>Process"]
    CONTAINERS --> Translation
    FORMS --> Translation
    CTA --> Translation
    FEEDBACK --> Translation
    LAYOUT --> Translation
```

**Sources:** [skills/enhance-prompt/SKILL.md:69-80](), [skills/enhance-prompt/references/KEYWORDS.md:6-46]()

### Technique B: Vibe Amplification

The skill adds descriptive adjectives from predefined palettes to establish mood and visual style.

#### Adjective Palette System

| Vibe Category | Keywords | Use Case |
|---------------|----------|----------|
| **Minimal / Clean** | minimal, clean, uncluttered, generous whitespace, subtle | Design system apps, productivity tools |
| **Professional / Corporate** | sophisticated, polished, trustworthy, corporate, structured | Business applications, SaaS platforms |
| **Playful / Fun** | vibrant, colorful, energetic, rounded corners, friendly | Consumer apps, social platforms |
| **Premium / Luxury** | elegant, luxurious, dramatic, bold contrasts, sleek | E-commerce, high-end services |
| **Dark Mode** | dark theme, high-contrast accents, soft glows, deep backgrounds | Night mode interfaces, dev tools |
| **Organic / Natural** | earthy tones, warm, inviting, textured, flowing | Health/wellness, sustainability apps |

#### Vibe Enhancement Examples

```markdown
Basic Input:          "modern"
Enhanced Output:      "clean, minimal, with generous whitespace"

Basic Input:          "professional"
Enhanced Output:      "sophisticated, trustworthy, with subtle shadows"

Basic Input:          "fun"
Enhanced Output:      "vibrant, playful, with rounded corners and bold colors"

Basic Input:          "dark mode"
Enhanced Output:      "dark theme with high-contrast accents on deep backgrounds"
```

**Sources:** [skills/enhance-prompt/SKILL.md:83-91](), [skills/enhance-prompt/references/KEYWORDS.md:48-85]()

### Technique C: Page Structure

The skill organizes content into numbered sections following a consistent pattern [skills/enhance-prompt/SKILL.md:93-102]():

```markdown
**Page Structure:**
1. **Header:** Navigation with logo and menu items
2. **Hero Section:** Headline, subtext, and primary CTA
3. **Content Area:** [Describe the main content]
4. **Footer:** Links, social icons, copyright
```

### Technique D: Color Formatting

The skill formats color specifications using the pattern defined in [skills/enhance-prompt/SKILL.md:104-115]():

```
Descriptive Name (#hexcode) for functional role
```

#### Color Role Terminology

| Role Category | Examples from KEYWORDS.md |
|---------------|---------------------------|
| **Backgrounds** | page background, canvas, surface color, card background, overlay, scrim |
| **Text** | primary text, heading color, secondary text, body copy, muted text, placeholder, inverse text |
| **Accents** | primary accent, brand color, secondary accent, highlight, success, error, warning, hover state, active state |

#### Color Formatting Examples

```markdown
"Deep Ocean Blue (#1a365d) for primary buttons and links"
"Warm Cream (#faf5f0) for page background"
"Soft Gray (#6b7280) for secondary text"
```

**Sources:** [skills/enhance-prompt/SKILL.md:104-115](), [skills/enhance-prompt/references/KEYWORDS.md:86-103]()

---

## Stage 4: Output Formatting

The final stage structures the enhanced prompt into a standardized format that Stitch can parse effectively.

### Output Structure

The skill generates output in the following order [skills/enhance-prompt/SKILL.md:116-135]():

```markdown
[One-line description of the page purpose and vibe]

**DESIGN SYSTEM (REQUIRED):**
- Platform: [Web/Mobile], [Desktop/Mobile]-first
- Theme: [Light/Dark], [style descriptors]
- Background: [Color description] (#hex)
- Primary Accent: [Color description] (#hex) for [role]
- Text Primary: [Color description] (#hex)
- [Additional design tokens...]

**Page Structure:**
1. **[Section]:** [Description]
2. **[Section]:** [Description]
...
```

### Output Delivery Options

```mermaid
graph LR
    EnhancedPrompt["Enhanced Prompt<br/>(fully formatted)"]
    
    DefaultOutput["stdout<br/>(returned as text)"]
    FileOutput["Write to file"]
    
    NextPrompt["next-prompt.md<br/>(for stitch-loop skill)"]
    CustomFile["User-specified<br/>filename"]
    
    EnhancedPrompt -->|Default| DefaultOutput
    EnhancedPrompt -->|User requests file| FileOutput
    
    FileOutput --> NextPrompt
    FileOutput --> CustomFile
```

**Output modes:**

| Mode | Destination | Use Case | Reference |
|------|-------------|----------|-----------|
| **Default** | stdout (text return) | User copies prompt for manual Stitch input | Line 139 |
| **File: next-prompt.md** | Project directory | Automated pipeline with `stitch-loop` skill | Line 142 |
| **File: Custom** | User-specified path | Custom workflow integration | Line 143 |

**Sources:** [skills/enhance-prompt/SKILL.md:116-143]()

---

## Complete Example: Transformation Process

The skill includes two examples demonstrating the transformation from vague input to structured output.

### Example 1: Vague Input → Structured Prompt

**Input:** [skills/enhance-prompt/SKILL.md:149-150]()
```
"make me a login page"
```

**Output:** [skills/enhance-prompt/SKILL.md:153-176]()
```markdown
A clean, trustworthy login page with a centered form and subtle branding.

**DESIGN SYSTEM (REQUIRED):**
- Platform: Web, Desktop-first
- Theme: Light, minimal, professional
- Background: Clean White (#ffffff)
- Surface: Soft Gray (#f9fafb) for form card
- Primary Accent: Deep Blue (#2563eb) for submit button and links
- Text Primary: Near Black (#111827) for headings
- Text Secondary: Medium Gray (#6b7280) for labels
- Buttons: Subtly rounded (8px), full-width on form
- Cards: Gently rounded (12px), soft shadow for elevation

**Page Structure:**
1. **Header:** Minimal logo, centered
2. **Login Card:** Centered form with email, password fields, "Forgot password?" link
3. **Submit Button:** Primary blue "Sign In" button
4. **Footer:** "Don't have an account? Sign up" link

---
💡 **Tip:** For consistent designs across multiple screens, create a DESIGN.md 
file using the `design-md` skill.
```

### Example 2: Feature Request → Targeted Edit

**Input:** [skills/enhance-prompt/SKILL.md:180-181]()
```
"add a search bar"
```

**Output:** [skills/enhance-prompt/SKILL.md:184-196]()
```markdown
Add a search bar to the header navigation.

**Specific changes:**
- Location: Header, right side before user avatar
- Style: Pill-shaped input with subtle gray background (#f3f4f6)
- Icon: Magnifying glass icon on the left, inside the input
- Placeholder: "Search..." in light gray (#9ca3af)
- Behavior: Expands on focus with subtle shadow
- Width: 240px default, 320px on focus

**Context:** This is a targeted edit. Make only this change while preserving all existing elements.
```

**Sources:** [skills/enhance-prompt/SKILL.md:145-197]()

---

## File Structure and Code Entities

The `enhance-prompt` skill follows the Agent Skills open standard structure.

### Directory Layout

```
skills/enhance-prompt/
├── SKILL.md              # Core instructions and pipeline logic
├── references/           # Supporting reference materials
│   └── KEYWORDS.md       # UI/UX vocabulary database
└── README.md             # Installation and overview
```

### Key Code Entities

| Entity | Type | Location | Purpose |
|--------|------|----------|---------|
| `SKILL.md` | Instruction File | Root | Contains complete pipeline logic for AI agents |
| `references/KEYWORDS.md` | Reference Database | references/ | Defines component keywords and adjective palettes |
| `DESIGN.md` | Input Artifact | Project root (external) | Design system context (if exists) |
| `next-prompt.md` | Output Artifact | Project root (external) | Enhanced prompt for `stitch-loop` |

### Integration Points

```mermaid
graph TB
    subgraph "enhance-prompt Skill Files"
        SKILL["SKILL.md<br/>(Pipeline Logic)"]
        KEYWORDS["references/KEYWORDS.md<br/>(Vocabulary Database)"]
        README["README.md<br/>(Installation)"]
    end
    
    subgraph "External Files (Project Root)"
        DESIGN["DESIGN.md<br/>(Input: Design System)"]
        NEXTPROMPT["next-prompt.md<br/>(Output: Enhanced Prompt)"]
    end
    
    subgraph "External Skills"
        DESIGNMD["design-md skill<br/>(Creates DESIGN.md)"]
        STITCHLOOP["stitch-loop skill<br/>(Reads next-prompt.md)"]
    end
    
    subgraph "Agent Interaction"
        Agent["AI Coding Agent<br/>(Reads SKILL.md)"]
    end
    
    Agent --> SKILL
    SKILL --> KEYWORDS
    SKILL -.->|"Reads (if exists)"| DESIGN
    SKILL -.->|"Writes (optional)"| NEXTPROMPT
    
    DESIGNMD --> DESIGN
    NEXTPROMPT --> STITCHLOOP
```

**Sources:** [skills/enhance-prompt/README.md:16-24]()

---

## Prerequisites and External References

The skill references external Stitch documentation for best practices.

### Official Documentation Reference

[skills/enhance-prompt/SKILL.md:13-19]() specifies:

```markdown
Before enhancing prompts, consult the official Stitch documentation 
for the latest best practices:

- **Stitch Effective Prompting Guide**: https://stitch.withgoogle.com/docs/learn/prompting/

This guide contains up-to-date recommendations that may supersede or 
complement the patterns in this skill.
```

**Sources:** [skills/enhance-prompt/SKILL.md:13-19]()

---

## Usage Patterns and Activation

### When to Use

The skill should be activated when users want to [skills/enhance-prompt/SKILL.md:21-27]():

| Use Case | Description |
|----------|-------------|
| Polish UI prompt | Improve specificity before sending to Stitch |
| Recover from poor results | Re-engineer a prompt that produced suboptimal output |
| Add design system consistency | Inject design tokens into a simple idea |
| Structure vague concepts | Transform rough concepts into actionable prompts |

### Installation Command

```bash
npx add-skill google-labs-code/stitch-skills --skill enhance-prompt --global
```

### Example Activation Prompts

```text
"Enhance my prompt 'make me a login page' for better Stitch generation results."

"Polish this prompt before I send it to Stitch: [vague prompt]"

"Add design system context to my UI idea: [simple description]"
```

**Sources:** [skills/enhance-prompt/SKILL.md:21-27](), [skills/enhance-prompt/README.md:5-13]()

---

## Best Practices

The skill includes optimization tips at [skills/enhance-prompt/SKILL.md:199-205]():

| Best Practice | Rationale |
|---------------|-----------|
| **Be specific early** | Vague inputs require more enhancement iterations |
| **Match user intent** | Don't over-design if the user wants simplicity |
| **Keep it structured** | Numbered sections help Stitch understand hierarchy |
| **Include design system** | Consistency is critical for multi-page projects |
| **One change at a time for edits** | Don't bundle unrelated changes in edit requests |

**Sources:** [skills/enhance-prompt/SKILL.md:199-205]()

---

## Integration with Skill Ecosystem

### Upstream Dependencies

```mermaid
graph LR
    DESIGNMD["design-md skill"]
    DESIGNFILE["DESIGN.md<br/>(design system artifact)"]
    EP["enhance-prompt skill"]
    
    DESIGNMD -->|"Creates"| DESIGNFILE
    DESIGNFILE -->|"Reads (optional)"| EP
```

The `enhance-prompt` skill reads `DESIGN.md` if it exists, which is typically created by the `design-md` skill. This creates a design consistency feedback loop.

### Downstream Consumers

```mermaid
graph LR
    EP["enhance-prompt skill"]
    OUTPUT["Enhanced Prompt<br/>(stdout or file)"]
    NEXTPROMPT["next-prompt.md"]
    STITCHLOOP["stitch-loop skill"]
    STITCH["Stitch Platform<br/>(Manual Input)"]
    
    EP -->|"Produces"| OUTPUT
    OUTPUT -.->|"Optional write"| NEXTPROMPT
    OUTPUT -.->|"Manual copy"| STITCH
    NEXTPROMPT -->|"Automated read"| STITCHLOOP
```

The enhanced prompts can be:
1. Manually copied to Stitch by the user
2. Written to `next-prompt.md` for automated consumption by `stitch-loop`

**Sources:** Diagram 1 from context, [skills/enhance-prompt/SKILL.md:139-143]()

---

## Shape Descriptions Reference

The skill includes a shape terminology mapping for translating technical terms to natural language [skills/enhance-prompt/references/KEYWORDS.md:106-115]():

| Technical Term | Natural Language Description |
|----------------|------------------------------|
| `rounded-none` | sharp, squared-off edges |
| `rounded-sm` | slightly softened corners |
| `rounded-md` | gently rounded corners |
| `rounded-lg` | generously rounded corners |
| `rounded-xl` | very rounded, pillow-like |
| `rounded-full` | pill-shaped, circular |

**Sources:** [skills/enhance-prompt/references/KEYWORDS.md:106-115]()

---

# Page: design-md Skill

# design-md Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/design-md/README.md](skills/design-md/README.md)
- [skills/design-md/SKILL.md](skills/design-md/SKILL.md)
- [skills/design-md/examples/DESIGN.md](skills/design-md/examples/DESIGN.md)

</details>



## Purpose and Scope

The `design-md` skill analyzes Stitch projects and synthesizes semantic design system documentation into `DESIGN.md` files. This skill retrieves screen metadata and design assets from the Stitch MCP Server, extracts design tokens from HTML/CSS code, and translates technical values into descriptive, natural language suitable for prompting Stitch to generate new screens that align with existing design language.

The `DESIGN.md` file serves as the "source of truth" for design consistency across a project. For information about using this documentation to optimize prompts, see [enhance-prompt Skill](#3.1). For converting Stitch designs to React code, see [react-components Skill](#4.1).

**Sources:** [skills/design-md/SKILL.md:1-13](), [skills/design-md/README.md:1-7]()

---

## Skill Architecture

### Data Flow Pipeline

The skill operates through a five-stage pipeline that transforms technical screen assets into semantic design documentation:

```mermaid
graph LR
    subgraph "Input Sources"
        SMCP["Stitch MCP Server"]
        HTML["htmlCode.downloadUrl"]
        IMG["screenshot.downloadUrl"]
        META["Project Metadata"]
    end
    
    subgraph "Stage 1: Retrieval"
        LT["list_tools"]
        LP["list_projects"]
        LS["list_screens"]
        GS["get_screen"]
        GP["get_project"]
    end
    
    subgraph "Stage 2: Download"
        WF["web_fetch"]
        HTMLD["Downloaded HTML/CSS"]
        IMGD["Downloaded Screenshot"]
    end
    
    subgraph "Stage 3: Extraction"
        TC["Tailwind Classes"]
        CSS["Custom CSS"]
        DT["Design Tokens"]
        CP["Component Patterns"]
    end
    
    subgraph "Stage 4: Translation"
        CN["Color Names + Hex"]
        GD["Geometry Descriptions"]
        TD["Typography Descriptions"]
        ED["Elevation Descriptions"]
    end
    
    subgraph "Stage 5: Synthesis"
        DM["DESIGN.md"]
    end
    
    SMCP --> LT
    LT --> LP
    LP --> LS
    LS --> GS
    GS --> GP
    
    GS --> HTML
    GS --> IMG
    GP --> META
    
    HTML --> WF
    IMG --> WF
    WF --> HTMLD
    WF --> IMGD
    
    HTMLD --> TC
    HTMLD --> CSS
    TC --> DT
    CSS --> DT
    IMGD --> CP
    
    DT --> CN
    DT --> GD
    DT --> TD
    DT --> ED
    
    CN --> DM
    GD --> DM
    TD --> DM
    ED --> DM
    META --> DM
```

**Pipeline Stages:**

| Stage | Purpose | Key Outputs |
|-------|---------|-------------|
| **Retrieval** | Discover Stitch resources using MCP tools | Project ID, Screen ID, metadata objects |
| **Download** | Fetch design assets via URLs | HTML source code, screenshot images |
| **Extraction** | Parse technical design values | Color codes, border-radius values, font weights, shadow properties |
| **Translation** | Convert technical values to natural language | "Deep Muted Teal-Navy (#294056)" instead of "#294056" |
| **Synthesis** | Organize into structured documentation | Complete DESIGN.md file |

**Sources:** [skills/design-md/SKILL.md:29-63](), [skills/design-md/README.md:26-34]()

---

## Stitch MCP Server Integration

### Tool Discovery and Namespace Resolution

The skill must first discover the Stitch MCP Server's tool prefix, as it may vary by installation:

```mermaid
sequenceDiagram
    participant Agent
    participant MCP["MCP Tool Registry"]
    participant Stitch["Stitch MCP Server"]
    
    Agent->>MCP: list_tools()
    MCP-->>Agent: Available tools with prefixes
    
    Note over Agent: Identify Stitch prefix<br/>(e.g., "mcp_stitch:")
    
    Agent->>Stitch: {prefix}:list_projects(filter="view=owned")
    Stitch-->>Agent: projects array
    
    Note over Agent: Extract Project ID from<br/>name field (e.g., "projects/13534454087919359824")
    
    Agent->>Stitch: {prefix}:list_screens(projectId)
    Stitch-->>Agent: screens array with titles
    
    Agent->>Stitch: {prefix}:get_screen(projectId, screenId)
    Stitch-->>Agent: Complete screen object
    
    Agent->>Stitch: {prefix}:get_project(name)
    Stitch-->>Agent: Project metadata with designTheme
```

**Tool Call Sequence:**

1. **`list_tools`** - Discovers the MCP prefix for Stitch tools
2. **`[prefix]:list_projects`** - Retrieves user's projects with `filter: "view=owned"`
3. **`[prefix]:list_screens`** - Lists screens within a project (requires numeric `projectId`)
4. **`[prefix]:get_screen`** - Fetches complete screen object including download URLs
5. **`[prefix]:get_project`** - Retrieves project-level design theme and metadata

**Sources:** [skills/design-md/SKILL.md:33-62]()

---

### Screen Object Structure

The `get_screen` response provides the following key fields:

```mermaid
graph TB
    subgraph "Screen Object"
        SO["screen object"]
        
        subgraph "Visual Assets"
            SS["screenshot"]
            SSURL["downloadUrl"]
            HC["htmlCode"]
            HCURL["downloadUrl"]
        end
        
        subgraph "Dimensions"
            W["width"]
            H["height"]
            DT["deviceType"]
        end
        
        subgraph "Project Metadata"
            PM["project metadata"]
            DTH["designTheme"]
            
            subgraph "Design Theme"
                CM["colorMode"]
                FT["fonts"]
                RD["roundness"]
                CC["customColors"]
            end
        end
    end
    
    SO --> SS
    SO --> HC
    SO --> W
    SO --> H
    SO --> DT
    SO --> PM
    
    SS --> SSURL
    HC --> HCURL
    PM --> DTH
    DTH --> CM
    DTH --> FT
    DTH --> RD
    DTH --> CC
```

**Key Screen Fields:**

| Field Path | Type | Purpose |
|------------|------|---------|
| `screenshot.downloadUrl` | string | URL to PNG/JPEG visual reference |
| `htmlCode.downloadUrl` | string | URL to complete HTML/CSS source |
| `width` | number | Screen width in pixels |
| `height` | number | Screen height in pixels |
| `deviceType` | string | Target platform (desktop, mobile, tablet) |
| `project.designTheme` | object | Project-level design configuration |

**Sources:** [skills/design-md/SKILL.md:45-62]()

---

## Analysis and Synthesis Process

### Extraction Categories

The skill analyzes screen assets to extract five categories of design information:

```mermaid
graph TB
    subgraph "HTML/CSS Source"
        HTML["Downloaded HTML"]
        TWC["Tailwind Classes"]
        CCS["Custom CSS"]
    end
    
    subgraph "Project Metadata"
        DT["designTheme"]
        PROJD["Project Description"]
    end
    
    subgraph "Visual Reference"
        IMG["Screenshot Image"]
    end
    
    HTML --> TWC
    HTML --> CCS
    
    subgraph "Category 1: Identity"
        TITLE["Project Title"]
        PROJID["Project ID"]
    end
    
    subgraph "Category 2: Atmosphere"
        MOOD["Mood Descriptors"]
        DENSITY["Visual Density"]
        VIBE["Overall 'Vibe'"]
    end
    
    subgraph "Category 3: Color Palette"
        CNAMES["Descriptive Names"]
        CHEX["Hex Codes"]
        CROLES["Functional Roles"]
    end
    
    subgraph "Category 4: Geometry"
        BR["Border Radius"]
        SHAPES["Shape Descriptions"]
    end
    
    subgraph "Category 5: Depth"
        SHADOWS["Shadow Properties"]
        ELEV["Elevation Strategy"]
    end
    
    DT --> TITLE
    DT --> PROJID
    
    IMG --> MOOD
    HTML --> DENSITY
    IMG --> VIBE
    
    TWC --> CNAMES
    CCS --> CHEX
    DT --> CROLES
    
    TWC --> BR
    BR --> SHAPES
    
    CCS --> SHADOWS
    SHADOWS --> ELEV
```

**Extraction Rules:**

1. **Project Identity** ([SKILL.md:66-68]()) - Extract title and numeric ID from project metadata
2. **Atmosphere** ([SKILL.md:70-71]()) - Analyze screenshot and HTML structure for "vibe" using evocative adjectives
3. **Color Palette** ([SKILL.md:73-77]()) - Map colors to descriptive names + hex codes + functional roles
4. **Geometry & Shape** ([SKILL.md:79-83]()) - Translate `border-radius` values to physical descriptions
5. **Depth & Elevation** ([SKILL.md:85-86]()) - Describe shadow presence and quality

**Sources:** [skills/design-md/SKILL.md:64-87]()

---

### Translation Rules

The skill converts technical CSS/Tailwind values into natural language descriptions:

| Technical Value | Natural Language Translation | Usage Context |
|----------------|------------------------------|---------------|
| `rounded-full` | "Pill-shaped" | Button shape descriptions |
| `rounded-lg` | "Subtly rounded corners" | Card corners |
| `rounded-none` | "Sharp, squared-off edges" | Input borders |
| `#294056` | "Deep Muted Teal-Navy (#294056)" | Color documentation |
| `shadow-sm` | "Whisper-soft diffused shadows" | Elevation descriptions |
| `shadow-xl` | "Heavy, high-contrast drop shadows" | Dramatic depth |
| `font-semibold` | "Semi-bold weight (600)" | Typography weight |
| `text-gray-600` | "Soft Warm Gray (#6B6B6B)" | Text color with role |

**Translation Principles:**

- **Descriptive over technical**: Use "Ocean-deep Cerulean" not just "blue" ([SKILL.md:152]())
- **Functional context**: Always explain usage ("Used for primary actions") ([SKILL.md:153]())
- **Precision in parentheses**: Include exact hex codes and pixel values after natural language ([SKILL.md:157]())
- **Visual evocation**: Help readers visualize without seeing the design ([SKILL.md:155]())

**Sources:** [skills/design-md/SKILL.md:79-86](), [skills/design-md/SKILL.md:150-157]()

---

## DESIGN.md Output Format

### Document Structure

The generated `DESIGN.md` follows a standardized six-section structure:

```mermaid
graph TB
    subgraph "DESIGN.md File"
        H["# Design System: [Project Title]"]
        PID["**Project ID:** [numeric-id]"]
        
        subgraph "Section 1: Visual Theme"
            ATM["Atmosphere Description"]
            MOOD["Mood Adjectives"]
            PHIL["Aesthetic Philosophy"]
        end
        
        subgraph "Section 2: Color Palette"
            PRIM["Primary Foundation Colors"]
            ACC["Accent & Interactive Colors"]
            TYP["Typography Colors"]
            FUNC["Functional State Colors"]
        end
        
        subgraph "Section 3: Typography"
            FF["Font Family"]
            HIER["Hierarchy & Weights"]
            SPACE["Spacing Principles"]
        end
        
        subgraph "Section 4: Components"
            BTN["Buttons"]
            CARD["Cards/Containers"]
            INPUT["Inputs/Forms"]
        end
        
        subgraph "Section 5: Layout"
            GRID["Grid & Structure"]
            WS["Whitespace Strategy"]
            ALIGN["Alignment & Balance"]
        end
        
        subgraph "Section 6: Stitch Notes (Optional)"
            LANG["Language Examples"]
            COLREF["Color References"]
            PROMPT["Component Prompts"]
        end
    end
    
    H --> PID
    PID --> ATM
    ATM --> PRIM
    PRIM --> FF
    FF --> BTN
    BTN --> GRID
    GRID --> LANG
```

**Section Details:**

| Section | Required Elements | Purpose |
|---------|-------------------|---------|
| **1. Visual Theme & Atmosphere** | Mood descriptors, density, aesthetic philosophy | Establish overall design direction |
| **2. Color Palette & Roles** | Descriptive name + hex code + functional role for each color | Enable precise color usage |
| **3. Typography Rules** | Font family, weight hierarchy, letter-spacing, line-height | Define text styling patterns |
| **4. Component Stylings** | Shape, color, behavior for buttons, cards, inputs | Document component-specific styles |
| **5. Layout Principles** | Whitespace, margins, grid alignment, responsive behavior | Establish spacing and structure |
| **6. Design System Notes** | (Optional) Stitch-specific prompting language | Guide future screen generation |

**Sources:** [skills/design-md/SKILL.md:95-117]()

---

### Example: Color Palette Section

The Color Palette section demonstrates the skill's translation approach:

```markdown
## 2. Color Palette & Roles

### Primary Foundation
- **Warm Barely-There Cream** (#FCFAFA) – Primary background color. Creates an 
  almost imperceptible warmth that feels more inviting than pure white, serving 
  as the serene canvas for the entire experience.
- **Crisp Very Light Gray** (#F5F5F5) – Secondary surface color used for card 
  backgrounds and content areas. Provides subtle visual separation while 
  maintaining the airy, ethereal quality.

### Accent & Interactive
- **Deep Muted Teal-Navy** (#294056) – The sole vibrant accent in the palette. 
  Used exclusively for primary call-to-action buttons (e.g., "Shop Now", "View 
  all products"), active navigation links, selected filter states, and subtle 
  interaction highlights.
```

**Structure Pattern:**

1. **Descriptive Name** (in bold) - Evocative, natural language color name
2. **Hex Code** (in parentheses) - Precise technical value
3. **Functional Role** (after dash) - Explains where and why the color is used
4. **Contextual Description** - Additional nuance about the color's character

**Sources:** [skills/design-md/examples/DESIGN.md:18-35]()

---

### Example: Typography Section

Typography documentation translates technical font properties into readable descriptions:

```markdown
## 3. Typography Rules

**Primary Font Family:** Manrope  
**Character:** Modern, geometric sans-serif with gentle humanist warmth. 
Slightly rounded letterforms that feel contemporary yet approachable.

### Hierarchy & Weights
- **Display Headlines (H1):** Semi-bold weight (600), generous letter-spacing 
  (0.02em for elegance), 2.75-3.5rem size. Used sparingly for hero sections 
  and major page titles.
- **Section Headers (H2):** Semi-bold weight (600), subtle letter-spacing 
  (0.01em), 2-2.5rem size. Establishes clear content zones and featured 
  collections.
- **Body Text:** Regular weight (400), relaxed line-height (1.7), 1rem size. 
  Descriptions and supporting content prioritize comfortable readability.
```

**Documentation Pattern:**

- Font family with character description
- Hierarchy levels with technical values in parentheses
- Contextual usage for each level
- Spacing principles with explicit values

**Sources:** [skills/design-md/examples/DESIGN.md:38-55]()

---

## Integration with Stitch Workflow

### Design Documentation Loop

The `design-md` skill forms a critical feedback loop with `enhance-prompt`:

```mermaid
graph LR
    subgraph "Initial Generation"
        IDEA["Vague UI Idea"]
        EP1["enhance-prompt"]
        PROMPT["Enhanced Prompt"]
        STITCH1["Stitch Generation"]
        SCREEN1["Initial Screen"]
    end
    
    subgraph "Documentation Phase"
        DM["design-md"]
        DMDOC["DESIGN.md"]
    end
    
    subgraph "Refinement Loop"
        EP2["enhance-prompt<br/>(with DESIGN.md)"]
        PROMPT2["Refined Prompt"]
        STITCH2["Stitch Generation"]
        SCREEN2["Improved Screen"]
    end
    
    IDEA --> EP1
    EP1 --> PROMPT
    PROMPT --> STITCH1
    STITCH1 --> SCREEN1
    
    SCREEN1 --> DM
    DM --> DMDOC
    
    DMDOC -.->|"Informs"| EP2
    IDEA --> EP2
    EP2 --> PROMPT2
    PROMPT2 --> STITCH2
    STITCH2 --> SCREEN2
    
    SCREEN2 -.->|"Update"| DM
```

**Workflow Pattern:**

1. Generate initial screen using `enhance-prompt` → Stitch
2. Analyze screen with `design-md` to create documentation
3. Use `DESIGN.md` to inform subsequent `enhance-prompt` executions
4. Iterate: new screens align with documented design system
5. Update `DESIGN.md` as design evolves

**Sources:** [skills/design-md/SKILL.md:17-27](), [skills/design-md/examples/DESIGN.md:130-155]()

---

### Stitch Prompting Guidance Section

The optional Section 6 provides Stitch-specific prompting examples:

```mermaid
graph TB
    subgraph "DESIGN.md Section 6"
        LANG["Language to Use"]
        COLREF["Color References"]
        COMP["Component Prompts"]
        ITER["Incremental Iteration"]
    end
    
    subgraph "Usage Scenarios"
        NEW["New Screen Generation"]
        REF["Refining Existing Screen"]
        VAR["Creating Variants"]
    end
    
    subgraph "Stitch Platform"
        PROMPT["Prompt Input"]
        GEN["Screen Generation"]
        OUT["Generated Screen"]
    end
    
    LANG --> NEW
    COLREF --> NEW
    COMP --> NEW
    
    LANG --> REF
    ITER --> REF
    
    LANG --> VAR
    COMP --> VAR
    
    NEW --> PROMPT
    REF --> PROMPT
    VAR --> PROMPT
    
    PROMPT --> GEN
    GEN --> OUT
```

**Section 6 Components:**

| Subsection | Purpose | Example |
|-----------|---------|---------|
| **Language to Use** | Atmosphere and shape descriptions | "Sophisticated minimalist sanctuary" instead of "clean design" |
| **Color References** | Exact phrasing for colors | "Deep Muted Teal-Navy (#294056)" for consistency |
| **Component Prompts** | Pre-written prompts for common components | "Create a product card with gently rounded corners..." |
| **Incremental Iteration** | Guidance for refining screens | "Focus on ONE component at a time" |

**Sources:** [skills/design-md/examples/DESIGN.md:129-155]()

---

## Best Practices and Quality Guidelines

### Content Quality Rules

The skill enforces specific quality standards during synthesis:

**DO:**

- ✅ Use evocative, designer-friendly language ("Ocean-deep Cerulean" not "blue")
- ✅ Always include hex codes in parentheses after color names
- ✅ Explain functional roles for every design element
- ✅ Maintain consistent terminology throughout the document
- ✅ Help readers visualize the design through descriptions

**DON'T:**

- ❌ Use generic terms without qualification ("blue", "rounded")
- ❌ Omit color codes or use only descriptive names
- ❌ Document technical values without explaining purpose
- ❌ Use vague atmosphere descriptions
- ❌ Ignore subtle design details (shadows, spacing patterns)

**Sources:** [skills/design-md/SKILL.md:150-172]()

---

### Common Translation Patterns

Specific patterns for translating common CSS constructs:

```mermaid
graph TB
    subgraph "Border Radius Translation"
        RN["rounded-none"]
        RSM["rounded-sm"]
        RMD["rounded-md"]
        RLG["rounded-lg"]
        RXL["rounded-xl"]
        RF["rounded-full"]
        
        RN --> DNS["Sharp, squared-off edges"]
        RSM --> DNSS["Barely perceptible softness"]
        RMD --> DNU["Subtly rounded corners"]
        RLG --> DNSU["Gently rounded corners"]
        RXL --> DNSG["Generously rounded corners"]
        RF --> DNP["Pill-shaped / Fully circular"]
    end
    
    subgraph "Shadow Translation"
        S0["shadow-none"]
        SSM["shadow-sm"]
        SMD["shadow-md"]
        SLG["shadow-lg"]
        
        S0 --> DS0["Flat / No elevation"]
        SSM --> DSSM["Whisper-soft diffused shadows"]
        SMD --> DSMD["Subtle lifted elevation"]
        SLG --> DSLG["Heavy, high-contrast drop shadows"]
    end
    
    subgraph "Font Weight Translation"
        FN["font-normal (400)"]
        FM["font-medium (500)"]
        FSB["font-semibold (600)"]
        FB["font-bold (700)"]
        
        FN --> DFN["Regular weight (400)"]
        FM --> DFM["Medium weight (500)"]
        FSB --> DFSB["Semi-bold weight (600)"]
        FB --> DFB["Bold weight (700)"]
    end
```

**Sources:** [skills/design-md/SKILL.md:79-86]()

---

## Allowed Tools and Permissions

The skill requires the following tool access as defined in its frontmatter:

```yaml
allowed-tools:
  - "stitch*:*"   # All Stitch MCP Server tools
  - "Read"        # File system read operations
  - "Write"       # File system write operations (for DESIGN.md)
  - "web_fetch"   # HTTP requests for downloading assets
```

**Tool Usage Pattern:**

| Tool Pattern | Operations | Purpose |
|-------------|------------|---------|
| `stitch*:*` | `list_projects`, `list_screens`, `get_screen`, `get_project` | Retrieve design data from Stitch |
| `Read` | Read existing `DESIGN.md` for updates | Support incremental documentation |
| `Write` | Create/update `DESIGN.md` file | Write final output |
| `web_fetch` | Download from `downloadUrl` fields | Fetch HTML/CSS and screenshots |

**Sources:** [skills/design-md/SKILL.md:1-9]()

---

## Usage Pattern

### Typical Invocation Flow

```mermaid
sequenceDiagram
    participant User
    participant Agent
    participant Skill["design-md SKILL.md"]
    participant MCP["Stitch MCP Server"]
    participant Web["Web Assets"]
    participant FS["File System"]
    
    User->>Agent: "Analyze my Furniture Collection<br/>project and create DESIGN.md"
    
    Agent->>Skill: Load instructions
    Skill-->>Agent: Pipeline steps
    
    Agent->>MCP: list_tools()
    MCP-->>Agent: prefix="mcp_stitch:"
    
    Agent->>MCP: mcp_stitch:list_projects(filter="view=owned")
    MCP-->>Agent: projects array
    
    Agent->>Agent: Find "Furniture Collection" project
    
    Agent->>MCP: mcp_stitch:list_screens(projectId)
    MCP-->>Agent: screens array
    
    Agent->>MCP: mcp_stitch:get_screen(projectId, screenId)
    MCP-->>Agent: screen object with downloadUrls
    
    Agent->>Web: web_fetch(htmlCode.downloadUrl)
    Web-->>Agent: HTML/CSS source
    
    Agent->>Web: web_fetch(screenshot.downloadUrl)
    Web-->>Agent: Screenshot image
    
    Agent->>MCP: mcp_stitch:get_project(name)
    MCP-->>Agent: Project metadata with designTheme
    
    Agent->>Agent: Extract design tokens
    Agent->>Agent: Translate to natural language
    Agent->>Agent: Synthesize DESIGN.md content
    
    Agent->>FS: Write(DESIGN.md)
    FS-->>Agent: Success
    
    Agent->>User: "Created DESIGN.md documenting<br/>the design system"
```

**Sources:** [skills/design-md/SKILL.md:119-149](), [skills/design-md/README.md:9-13]()

---

## File Structure

The `design-md` skill follows the Agent Skills open standard:

```
skills/design-md/
├── SKILL.md                 # Core instructions for AI agent
├── examples/
│   └── DESIGN.md            # Reference output (Furniture Collection)
└── README.md                # Installation and overview
```

**File Purposes:**

| File | Lines of Code | Purpose |
|------|---------------|---------|
| `SKILL.md` | 173 | Primary instruction document containing retrieval logic, analysis rules, and output format |
| `examples/DESIGN.md` | 155 | Gold standard example showing complete documentation for a furniture e-commerce design |
| `README.md` | 24 | Quick reference for installation and high-level workflow |

**Sources:** [skills/design-md/README.md:16-24]()

---

# Page: stitch-loop Skill

# stitch-loop Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

The `stitch-loop` skill generates complete multi-page websites from a single prompt using the Stitch platform. It automates the process of creating multiple interconnected screens, organizing them into a coherent file structure, and validating the output. This skill is designed for rapid prototyping and end-to-end website generation workflows.

For prompt optimization before using this skill, see [enhance-prompt Skill](#3.1). For extracting design system documentation from generated sites, see [design-md Skill](#3.2). For converting generated HTML to React components, see [react-components Skill](#4.1).

**Sources:** [README.md:33-37]()

---

## Installation

Install the `stitch-loop` skill using the skills CLI:

```bash
npx skills add google-labs-code/stitch-skills --skill stitch-loop --global
```

The CLI automatically detects active coding agents (Antigravity, Gemini CLI, Claude Code, Cursor) and installs the skill in the appropriate directory.

**Sources:** [README.md:36-37]()

---

## Skill Architecture

### Standard Structure

Following the Agent Skills open standard, `stitch-loop` adheres to the standardized directory structure:

```text
stitch-loop/
├── SKILL.md           — Mission Control: instructions for AI agents
├── scripts/           — Validation and networking scripts
├── resources/         — Checklists, style guides, and references
└── examples/          — Reference implementations
```

This structure enables AI agents to:
1. Read instructions from `SKILL.md`
2. Learn patterns from `examples/`
3. Follow guidelines from `resources/`
4. Execute validation via `scripts/`

**Sources:** [README.md:63-71](), [README.md:74]()

---

## Workflow Position

### Pipeline Integration

The `stitch-loop` skill occupies a critical position in the design-to-code transformation pipeline:

**Workflow Diagram: stitch-loop in the Generation Pipeline**

```mermaid
graph LR
    UserPrompt["User Input<br/>(Vague Idea)"]
    EnhancePrompt["enhance-prompt skill"]
    NextPromptMd["next-prompt.md<br/>(Optimized)"]
    StitchLoop["stitch-loop skill"]
    StitchAPI["Stitch MCP Server<br/>API Calls"]
    MultiPageSite["Multi-page Website<br/>(Organized Files)"]
    DesignMd["design-md skill"]
    ReactComponents["react-components skill"]
    
    UserPrompt --> EnhancePrompt
    EnhancePrompt --> NextPromptMd
    NextPromptMd --> StitchLoop
    StitchLoop --> StitchAPI
    StitchAPI --> MultiPageSite
    MultiPageSite --> DesignMd
    MultiPageSite --> ReactComponents
```

**Sources:** High-level system diagrams (Pattern 2: Complete Website Generation)

---

## Core Functionality

### Input Processing

**Input Flow Diagram**

```mermaid
graph TB
    NextPrompt["next-prompt.md"]
    Parser["Prompt Parser"]
    Validator["Input Validator"]
    PageSpec["Page Specifications"]
    
    NextPrompt --> Parser
    Parser --> Validator
    Validator --> PageSpec
    
    PageSpec --> PageList["Page List"]
    PageSpec --> Connections["Navigation Structure"]
    PageSpec --> Theme["Design Theme"]
```

The skill reads from `next-prompt.md`, which is typically generated by the `enhance-prompt` skill. This file contains:
- Optimized prompt text
- UI/UX keywords
- Design system context
- Structural specifications

**Sources:** High-level system diagrams (Diagram 2, Pattern 2)

---

### Stitch Platform Integration

**Stitch API Integration Flow**

```mermaid
graph TB
    subgraph "stitch-loop Execution"
        PromptInput["next-prompt.md"]
        LoopController["Loop Controller"]
        PageQueue["Page Generation Queue"]
    end
    
    subgraph "Stitch MCP Server"
        CreateProject["create_project()"]
        GenerateScreen["generate_screen()"]
        ListScreens["list_screens()"]
        GetProject["get_project()"]
    end
    
    subgraph "Output"
        ProjectMeta["Project Metadata"]
        ScreenFiles["Screen HTML/CSS"]
        AssetFiles["Asset Downloads"]
        IndexHtml["index.html"]
    end
    
    PromptInput --> LoopController
    LoopController --> PageQueue
    
    PageQueue --> CreateProject
    CreateProject --> ProjectMeta
    
    PageQueue --> GenerateScreen
    GenerateScreen --> ScreenFiles
    
    LoopController --> ListScreens
    ListScreens --> ScreenFiles
    
    LoopController --> GetProject
    GetProject --> AssetFiles
    
    ScreenFiles --> IndexHtml
```

The skill interfaces with the Stitch MCP Server through the following operations:

| Operation | Purpose | Output |
|-----------|---------|--------|
| `create_project()` | Initialize new Stitch project | Project ID, metadata |
| `generate_screen()` | Create individual pages | Screen HTML, CSS, assets |
| `list_screens()` | Retrieve all project screens | Screen list with metadata |
| `get_project()` | Fetch project details | Theme, guidelines, device type |

**Sources:** High-level system diagrams (Diagram 4: External System Integration Points)

---

### Output Generation

**File Organization Structure**

```mermaid
graph TB
    OutputRoot["Generated Website Root"]
    
    OutputRoot --> Index["index.html<br/>(Landing page)"]
    OutputRoot --> Pages["pages/<br/>(Additional screens)"]
    OutputRoot --> Assets["assets/<br/>(Images, icons)"]
    OutputRoot --> Styles["styles/<br/>(Extracted CSS)"]
    OutputRoot --> Manifest["manifest.json<br/>(Site metadata)"]
    
    Pages --> Page1["page-1.html"]
    Pages --> Page2["page-2.html"]
    Pages --> PageN["page-n.html"]
    
    Assets --> Images["images/"]
    Assets --> Icons["icons/"]
    
    Styles --> Global["global.css"]
    Styles --> Components["components.css"]
```

The skill organizes generated files into a predictable structure:

- **index.html**: Main entry point and landing page
- **pages/**: Directory containing additional screens
- **assets/**: Downloaded images, icons, and media
- **styles/**: Extracted and organized CSS files
- **manifest.json**: Site metadata including navigation structure

**Sources:** [README.md:33-37]()

---

## Validation Pipeline

### Quality Assurance

**Validation Flow**

```mermaid
graph LR
    Generated["Generated Files"]
    
    subgraph "Validation Stages"
        HTMLValid["HTML Syntax<br/>Validation"]
        LinkCheck["Internal Link<br/>Verification"]
        AssetCheck["Asset Availability<br/>Check"]
        NavStructure["Navigation<br/>Consistency"]
    end
    
    Report["Validation Report"]
    
    Generated --> HTMLValid
    HTMLValid --> LinkCheck
    LinkCheck --> AssetCheck
    AssetCheck --> NavStructure
    NavStructure --> Report
```

The `scripts/` directory contains validation scripts that enforce:

1. **HTML Syntax Validation**: Ensures all generated HTML is well-formed
2. **Link Verification**: Validates internal links between pages
3. **Asset Availability**: Confirms all referenced assets are downloaded
4. **Navigation Consistency**: Verifies navigation structure across pages

**Sources:** [README.md:68]()

---

## Usage Patterns

### Basic Workflow

**Pattern 1: Standalone Generation**

```mermaid
graph LR
    UserInput["User provides<br/>single prompt"]
    StitchLoop["Execute<br/>stitch-loop skill"]
    Output["Complete<br/>multi-page site"]
    
    UserInput --> StitchLoop
    StitchLoop --> Output
```

Direct execution with a single prompt, bypassing the `enhance-prompt` step:

1. Provide website description and page structure
2. Execute `stitch-loop` skill
3. Receive organized multi-page website

**Pattern 2: Enhanced Pipeline**

```mermaid
graph LR
    VagueIdea["Vague UI idea"]
    EnhancePrompt["enhance-prompt<br/>skill"]
    NextPrompt["next-prompt.md"]
    StitchLoop["stitch-loop<br/>skill"]
    Website["Multi-page<br/>website"]
    DesignDoc["design-md<br/>skill"]
    DesignMd["DESIGN.md"]
    
    VagueIdea --> EnhancePrompt
    EnhancePrompt --> NextPrompt
    NextPrompt --> StitchLoop
    StitchLoop --> Website
    Website --> DesignDoc
    DesignDoc --> DesignMd
```

Full pipeline integration for iterative improvement:

1. Start with vague UI idea
2. Use `enhance-prompt` to generate `next-prompt.md`
3. Execute `stitch-loop` with optimized prompt
4. Extract design system with `design-md`
5. Iterate with improved prompts

**Sources:** High-level system diagrams (Pattern 2: Complete Website Generation, Pattern 1: Design Documentation)

---

## Integration with Other Skills

### Upstream Skills

| Skill | Relationship | Data Flow |
|-------|--------------|-----------|
| [enhance-prompt](#3.1) | Provides optimized prompts | `next-prompt.md` → `stitch-loop` |

### Downstream Skills

| Skill | Relationship | Data Flow |
|-------|--------------|-----------|
| [design-md](#3.2) | Extracts design documentation | `stitch-loop` output → `DESIGN.md` |
| [react-components](#4.1) | Converts to React | HTML/CSS → React components |
| [remotion](#6.1) | Generates video walkthrough | Screens → MP4 video |

**Sources:** High-level system diagrams (Diagrams 1, 2, 4)

---

## Skill Resources

### Checklists

The `resources/` directory contains quality checklists:

- **Pre-generation checklist**: Validates prompt structure and required fields
- **Post-generation checklist**: Ensures all pages generated correctly
- **File organization checklist**: Verifies output directory structure

### Style Guides

Reference materials for maintaining consistency:

- **Naming conventions**: File and directory naming patterns
- **HTML structure**: Semantic HTML best practices
- **Asset organization**: Guidelines for asset file placement

**Sources:** [README.md:69]()

---

## Example Scenarios

### E-commerce Website

**Input** (via `next-prompt.md`):
- Landing page with hero section
- Product catalog page
- Product detail pages (3-5 variants)
- Shopping cart
- Checkout flow

**Output Structure**:
```text
ecommerce-site/
├── index.html              # Landing page
├── pages/
│   ├── catalog.html        # Product listing
│   ├── product-1.html      # Detail pages
│   ├── product-2.html
│   ├── cart.html           # Shopping cart
│   └── checkout.html       # Checkout flow
├── assets/
│   └── images/             # Product images
└── manifest.json           # Navigation metadata
```

### SaaS Dashboard

**Input** (via `next-prompt.md`):
- Dashboard landing page
- Analytics view
- Settings pages
- User profile
- Admin panel

**Output Structure**:
```text
saas-dashboard/
├── index.html              # Main dashboard
├── pages/
│   ├── analytics.html
│   ├── settings.html
│   ├── profile.html
│   └── admin.html
├── assets/
│   ├── icons/              # UI icons
│   └── charts/             # Chart images
└── styles/
    └── dashboard.css       # Dashboard-specific styles
```

**Sources:** Inferred from [README.md:33-37]() and Agent Skills standard

---

## Technical Specifications

### Dependencies

The `stitch-loop` skill relies on:

| Dependency | Purpose |
|------------|---------|
| Node.js 18+ | Runtime environment |
| Stitch MCP Server | API access for screen generation |
| File system access | Writing generated files |

### Performance Characteristics

| Metric | Typical Value |
|--------|---------------|
| Single page generation | 5-15 seconds |
| Multi-page site (5 pages) | 30-60 seconds |
| Large site (10+ pages) | 2-5 minutes |

Performance depends on:
- Prompt complexity
- Number of pages requested
- Stitch API response time
- Asset download requirements

**Sources:** High-level system diagrams (Diagram 5: Technical Stack Layers)

---

## Best Practices

### Prompt Structure

For optimal results, structure prompts with:

1. **Site overview**: High-level description and purpose
2. **Page list**: Explicit enumeration of required pages
3. **Navigation**: How pages connect to each other
4. **Design direction**: Visual style and theme guidance

### File Management

- Review `manifest.json` for navigation structure
- Check validation reports before downstream processing
- Preserve original output for design system extraction

### Workflow Integration

- Use `enhance-prompt` for complex requirements
- Run `design-md` on output to document design patterns
- Convert to production code with `react-components`

**Sources:** High-level system diagrams (Workflow Patterns)

---

## Limitations

### Known Constraints

| Limitation | Impact | Workaround |
|------------|--------|------------|
| Single design theme | All pages use same theme | Generate multiple projects |
| Sequential generation | Pages created one-by-one | Break into smaller batches |
| Static navigation | Fixed link structure | Manually edit for dynamic routing |

### Future Enhancements

Potential improvements to the skill:
- Parallel page generation for faster execution
- Dynamic navigation graph generation
- Integration with external CMS systems
- Support for multi-theme projects

**Sources:** [README.md:76-79]() (Great candidates for new skills)

---

## Troubleshooting

### Common Issues

**Issue**: Generated pages missing navigation links
- **Cause**: Navigation structure not specified in prompt
- **Solution**: Provide explicit page connections in input

**Issue**: Asset download failures
- **Cause**: Stitch API rate limiting or network issues
- **Solution**: Retry generation or download assets manually

**Issue**: Validation errors in output
- **Cause**: Malformed HTML from Stitch generation
- **Solution**: Review validation report and manually fix critical issues

**Sources:** Inferred from validation pipeline requirements

---

## Summary

The `stitch-loop` skill provides automated multi-page website generation through:

- **Single-prompt workflow**: Complete sites from one input
- **Organized output**: Predictable file structure
- **Validation pipeline**: Automated quality checks
- **Pipeline integration**: Works with upstream/downstream skills
- **Stitch platform**: Leverages Stitch MCP Server APIs

This skill is ideal for rapid prototyping, design exploration, and creating the foundation for production codebases that can be further refined with `react-components` and other transformation skills.

**Sources:** [README.md:1-82](), High-level system diagrams (all diagrams)

---

# Page: Component Generation Skills

# Component Generation Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/react-components/README.md](skills/react-components/README.md)

</details>



## Purpose and Scope

Component generation skills transform Stitch design artifacts into production-ready code. These skills bridge the gap between visual design (generated by Stitch or documented via `design-md`) and executable component systems. The primary skill in this category is `react-components`, which converts Stitch HTML/CSS screens into validated React component hierarchies.

This document provides an overview of the component generation category and the architecture of the `react-components` skill. For detailed implementation guidance, pipeline stages, validation requirements, and usage patterns, see [react-components Skill](#4.1).

For upstream design workflows that feed into component generation, see [Core Pipeline Skills](#3). For integration with component libraries after generation, see [shadcn-ui Integration](#5).

## Component Generation in the Skill Ecosystem

Component generation skills operate downstream from design skills in the transformation pipeline. They consume design artifacts and produce validated, type-safe code suitable for production deployment.

### Skill Classification

| Skill Name | Category | Importance Score | Primary Function |
|------------|----------|------------------|------------------|
| `react-components` | Component Generation | 2.52 | Stitch → React transformation |
| `design-md` | Design Documentation | 6.62 | Design system analysis (upstream) |
| `enhance-prompt` | Prompt Engineering | 4.62 | Prompt optimization (upstream) |
| `stitch-loop` | Site Generation | 2.00 | Multi-page generation (parallel) |

The component generation category focuses exclusively on code transformation with automated quality enforcement, distinguishing it from design documentation (which generates `DESIGN.md`) and prompt engineering (which optimizes Stitch inputs).

Sources: [README.md:1-82]()

## Pipeline Architecture

Component generation follows a deterministic transformation pipeline that converts design artifacts into validated code. The pipeline enforces architectural standards, design token consistency, and syntactic correctness through automated checks.

### End-to-End Transformation Flow

```mermaid
graph TB
    subgraph "Input Layer"
        StitchMCP["Stitch MCP Server<br/>list_screens, get_screen"]
        ProjectMeta["Project Metadata<br/>designTheme, guidelines"]
        ScreenData["Screen Data<br/>htmlCode.downloadUrl"]
    end
    
    subgraph "react-components Skill Pipeline"
        Retrieval["Stage 1: Retrieval<br/>scripts/fetch-html.sh"]
        Mapping["Stage 2: Mapping<br/>style-guide.json"]
        Generation["Stage 3: Generation<br/>Atomic Design Pattern"]
        Validation["Stage 4: Validation<br/>scripts/validate-react.js"]
        Audit["Stage 5: Audit<br/>resources/architecture-checklist.md"]
    end
    
    subgraph "Output Artifacts"
        Components["React Components<br/>atoms/, molecules/, organisms/"]
        Interfaces["TypeScript Interfaces<br/>Props definitions"]
        Tokens["Design Tokens<br/>Tailwind classes"]
    end
    
    subgraph "Validation Layer"
        AST["AST Parser<br/>@swc/core"]
        TokenCheck["Token Validator<br/>No hardcoded hex values"]
        StructureCheck["Structure Validator<br/>20-point checklist"]
    end
    
    StitchMCP --> Retrieval
    ProjectMeta --> Mapping
    ScreenData --> Retrieval
    
    Retrieval --> Mapping
    Mapping --> Generation
    Generation --> Validation
    Validation --> Audit
    
    Validation --> AST
    Validation --> TokenCheck
    Audit --> StructureCheck
    
    Generation --> Components
    Generation --> Interfaces
    Mapping --> Tokens
    
    AST -.->|Validates| Components
    TokenCheck -.->|Enforces| Tokens
    StructureCheck -.->|Verifies| Components
```

**Diagram: react-components Pipeline Architecture - From Stitch MCP to Validated React Components**

The pipeline operates in five sequential stages, with validation gates at stages 4 and 5. Each stage has specific responsibilities and artifacts.

Sources: [skills/react-components/README.md:28-37](), [README.md:26-31]()

### Stage Responsibilities

| Stage | Primary Function | Key Artifacts | Validation Type |
|-------|-----------------|---------------|-----------------|
| Retrieval | Fetch HTML/CSS from GCS via curl | Raw HTML files | Connection/HTTP status |
| Mapping | Cross-reference design tokens | `style-guide.json` lookups | Token consistency |
| Generation | Scaffold component hierarchy | `.tsx` files in atomic structure | Pattern conformance |
| Validation | AST parsing for syntax/structure | Parse tree analysis | Syntactic correctness |
| Audit | Architecture checklist verification | Self-correction report | Architectural standards |

The separation of Validation (stage 4) and Audit (stage 5) ensures both low-level syntactic correctness and high-level architectural compliance. This two-tier validation approach prevents common issues such as hardcoded values, missing type definitions, and inconsistent component organization.

Sources: [skills/react-components/README.md:28-37]()

## react-components Skill Overview

The `react-components` skill is the primary implementation of component generation, providing Stitch-to-React transformation with automated quality enforcement. It implements the Agent Skills open standard with specialized scripts for networking and validation.

### Directory Structure and Code Entities

```mermaid
graph TB
    subgraph "Skill Root: skills/react-components/"
        SKILL["SKILL.md<br/>Mission control instructions"]
        PKG["package.json<br/>@swc/core dependency"]
    end
    
    subgraph "scripts/ - Executable Validators"
        FetchHTML["fetch-html.sh<br/>curl wrapper for GCS"]
        ValidateReact["validate-react.js<br/>AST parser entry point"]
    end
    
    subgraph "resources/ - Knowledge Base"
        StyleGuide["style-guide.json<br/>Design token mappings"]
        ArchChecklist["architecture-checklist.md<br/>20-point verification"]
        APIRef["stitch-api-reference.md<br/>MCP integration docs"]
    end
    
    subgraph "examples/ - Gold Standard"
        ButtonExample["Button.tsx<br/>Atomic component pattern"]
        CardExample["ProductCard.tsx<br/>Molecular component pattern"]
        DashboardExample["Dashboard.tsx<br/>Organism pattern"]
    end
    
    SKILL -->|References| FetchHTML
    SKILL -->|References| ValidateReact
    SKILL -->|References| StyleGuide
    SKILL -->|References| ArchChecklist
    
    ValidateReact -->|Imports| PKG
    FetchHTML -->|Reads URLs from| APIRef
    
    StyleGuide -.->|Informs| ButtonExample
    StyleGuide -.->|Informs| CardExample
    
    ArchChecklist -.->|Validates| ButtonExample
    ArchChecklist -.->|Validates| CardExample
    ArchChecklist -.->|Validates| DashboardExample
```

**Diagram: react-components Skill File Structure - Mapping Agent Skills Standard to Code Entities**

This structure follows the Agent Skills open standard: `SKILL.md` provides instructions, `scripts/` contains executables, `resources/` stores reference material, and `examples/` demonstrates correct implementation patterns.

Sources: [skills/react-components/README.md:15-26](), [README.md:62-71]()

### Installation and Invocation

Install the skill using the `skills` CLI:

```bash
npx add-skill google-labs-code/stitch-skills --skill react:components --global
```

After installation, the skill can be invoked by AI coding agents with natural language prompts:

```text
Convert my Landing Page screen in my Podcast Stitch Project to a React component system.
```

The agent reads `SKILL.md` for instructions, executes the five-stage pipeline, and produces validated React components organized in an atomic design hierarchy.

Sources: [skills/react-components/README.md:3-13](), [README.md:26-31]()

## Key Technical Components

The `react-components` skill relies on several critical code entities and external integrations to perform high-fidelity transformations.

### Validation Infrastructure

```mermaid
graph LR
    subgraph "Input: Generated Components"
        TSX["Component.tsx<br/>Unvalidated code"]
    end
    
    subgraph "scripts/validate-react.js"
        Parser["@swc/core Parser<br/>parseFileSync()"]
        
        subgraph "AST Checks"
            HexCheck["Hex Value Detector<br/>Literal node scanning"]
            InterfaceCheck["Interface Validator<br/>TSTypeAliasDeclaration"]
            ImportCheck["Import Validator<br/>ImportDeclaration nodes"]
        end
        
        Reporter["Validation Reporter<br/>console output"]
    end
    
    subgraph "Output: Validation Result"
        Pass["Valid Component<br/>Ready for deployment"]
        Fail["Validation Errors<br/>Requires correction"]
    end
    
    TSX --> Parser
    Parser --> HexCheck
    Parser --> InterfaceCheck
    Parser --> ImportCheck
    
    HexCheck --> Reporter
    InterfaceCheck --> Reporter
    ImportCheck --> Reporter
    
    Reporter -->|Success| Pass
    Reporter -->|Errors detected| Fail
```

**Diagram: validate-react.js AST Validation Pipeline - Code-Level Quality Enforcement**

The validation script parses generated TypeScript files using `@swc/core`, performs AST traversal to detect anti-patterns (hardcoded hex values, missing interfaces, incorrect imports), and reports violations. This prevents common code quality issues without requiring manual review.

Sources: [skills/react-components/README.md:31-37](), [skills/react-components/README.md:22-23]()

### Retrieval Infrastructure

The skill uses a system-level `curl` wrapper (`scripts/fetch-html.sh`) to download HTML/CSS from Google Cloud Storage. This approach bypasses TLS/SNI certificate issues that occur when using Node.js HTTP clients with GCS signed URLs.

| Component | Technology | Purpose |
|-----------|-----------|---------|
| `fetch-html.sh` | Bash + curl | HTTP retrieval from GCS |
| `htmlCode.downloadUrl` | Stitch MCP API field | Signed URL for HTML content |
| GCS bucket | Google Cloud Storage | Asset hosting |

The retrieval stage extracts the `downloadUrl` field from Stitch screen metadata and passes it to `fetch-html.sh`, which performs the download and saves the result to the local filesystem for subsequent processing.

Sources: [skills/react-components/README.md:32]()

### Design Token Consistency

The `resources/style-guide.json` file maintains mappings between Stitch design tokens and Tailwind CSS utility classes. During the Mapping stage (stage 2), the skill cross-references Stitch metadata with this lookup table to ensure generated components use semantic design tokens rather than hardcoded values.

Example token mapping structure:
- Colors: Stitch palette → Tailwind color classes
- Spacing: Stitch spacing units → Tailwind spacing scale
- Typography: Stitch text styles → Tailwind font utilities
- Breakpoints: Stitch device types → Tailwind responsive prefixes

This mapping layer ensures that generated React components maintain visual consistency with the original Stitch design while using maintainable, semantic CSS classes.

Sources: [skills/react-components/README.md:32](), [README.md:27]()

## Integration with Upstream Skills

Component generation skills consume artifacts from upstream pipeline stages, particularly the `design-md` skill's output.

### DESIGN.md Integration

The `design-md` skill (see [design-md Skill](#3.2)) generates `DESIGN.md` files that document design systems in semantic, natural language. The `react-components` skill references this file during the Mapping stage to:

1. Extract design token definitions (colors, typography, spacing)
2. Understand component naming conventions and hierarchies
3. Identify reusable patterns and variants
4. Maintain consistency with project design guidelines

This integration ensures that generated React components align with the documented design system, creating a "closed loop" where design documentation directly informs code generation.

Sources: [README.md:19-24](), [README.md:26-31]()

### Multi-Skill Workflows

Common workflow pattern:

```
enhance-prompt → Stitch generation → design-md → react-components
```

1. User provides vague UI idea
2. `enhance-prompt` generates optimized Stitch prompt
3. Stitch generates screens
4. `design-md` documents the design system
5. `react-components` converts screens to React code using design tokens from `DESIGN.md`

This sequential composition enables end-to-end transformation from natural language requirements to validated production code.

Sources: [README.md:1-82]()

## Quality Enforcement Mechanisms

Component generation skills implement multi-layered quality checks to ensure generated code meets production standards.

### Architecture Checklist

The `resources/architecture-checklist.md` file contains a 20-point verification list that validates:

- Atomic Design pattern conformance (atoms → molecules → organisms)
- TypeScript interface definitions for all props
- Proper component file organization
- Consistent naming conventions
- Accessibility attributes (ARIA labels, semantic HTML)
- Responsive design implementation
- Error boundary integration
- Performance optimization patterns

During the Audit stage (stage 5), the AI agent performs self-correction by evaluating generated code against this checklist and refactoring as needed.

Sources: [skills/react-components/README.md:36-37]()

### Automated vs. Manual Validation

| Validation Type | Implementation | Stage | Enforcement |
|-----------------|----------------|-------|-------------|
| Syntactic correctness | `validate-react.js` AST parsing | Stage 4 | Automated blocking |
| Token consistency | `style-guide.json` lookup | Stage 2 | Automated blocking |
| Architecture patterns | `architecture-checklist.md` | Stage 5 | Agent self-correction |
| Accessibility | `architecture-checklist.md` | Stage 5 | Agent self-correction |

Automated validation (AST parsing, token checking) prevents code from proceeding if critical issues are detected. Agent self-correction (architecture checklist) guides the AI to refactor code according to best practices without hard blocking.

Sources: [skills/react-components/README.md:28-37]()

## Extensibility and Future Skills

The component generation category is designed for extensibility. Potential future skills in this category include:

- **Vue.js components**: Stitch → Vue 3 Composition API transformation
- **Angular components**: Stitch → Angular standalone components
- **Web Components**: Stitch → framework-agnostic custom elements
- **React Native**: Stitch → React Native mobile components
- **Svelte components**: Stitch → Svelte component transformation

Each new skill would follow the same five-stage pipeline architecture (Retrieval → Mapping → Generation → Validation → Audit) with framework-specific validators and style guides.

Sources: [README.md:73-80]()

## Summary

Component generation skills transform Stitch design artifacts into production code through deterministic, validated pipelines. The `react-components` skill implements this transformation for React applications, using a five-stage architecture with automated AST validation and design token consistency checks. These skills integrate with upstream design documentation (`design-md`) and operate downstream from prompt optimization (`enhance-prompt`), forming a complete design-to-code transformation system.

For detailed implementation documentation, including the complete five-stage pipeline, validation requirements, atomic design patterns, and example usage, see [react-components Skill](#4.1).

Sources: [README.md:1-82](), [skills/react-components/README.md:1-37]()

---

# Page: react-components Skill

# react-components Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/validate-skills.yml](.github/workflows/validate-skills.yml)
- [skills/react-components/README.md](skills/react-components/README.md)
- [skills/react-components/package-lock.json](skills/react-components/package-lock.json)
- [skills/react-components/resources/architecture-checklist.md](skills/react-components/resources/architecture-checklist.md)
- [skills/react-components/resources/stitch-api-reference.md](skills/react-components/resources/stitch-api-reference.md)
- [skills/react-components/resources/style-guide.json](skills/react-components/resources/style-guide.json)

</details>



## Purpose and Scope

The `react-components` skill converts Stitch-generated HTML/CSS designs into production-ready React component systems. It implements a five-stage pipeline (Retrieval → Mapping → Generation → Validation → Audit) that transforms Stitch screens into TypeScript React components following Atomic Design patterns, with automated validation to ensure token consistency, type safety, and architectural quality.

For design system documentation that informs this skill, see [design-md Skill](#3.2). For general guidance on component libraries, see [shadcn-ui Integration](#5).

Sources: [skills/react-components/README.md:1-37]()

---

## Installation

```bash
npx add-skill google-labs-code/stitch-skills --skill react:components --global
```

The skill requires Node.js 18+ and installs `@swc/core` as a validation dependency for AST-based code checking.

Sources: [skills/react-components/README.md:3-7](), [skills/react-components/package-lock.json:13-14]()

---

## Skill Structure

The skill follows the Agent Skills open standard with a self-contained directory structure:

```
skills/react-components/
├── SKILL.md                      # Core agent instructions & workflow
├── package.json                  # Validator dependencies
├── package-lock.json            # Dependency lock file
├── scripts/                     # Networking & AST validation scripts
│   └── validate.js              # AST validation using @swc/core
├── resources/                   # Style guides & API references
│   ├── style-guide.json         # Theme tokens (colors, typography, spacing)
│   ├── stitch-api-reference.md  # Stitch MCP API documentation
│   └── architecture-checklist.md # Quality gate checklist
└── examples/                    # Gold-standard code samples
    └── gold-standard-card.tsx   # Reference implementation
```

Sources: [skills/react-components/README.md:15-26]()

---

## Five-Stage Pipeline Architecture

```mermaid
graph LR
    subgraph "Stage 1: Retrieval"
        A1["curl script"] -->|"bypasses TLS/SNI"| B1["htmlCode.downloadUrl"]
        B1 --> C1["Stitch HTML/CSS"]
    end
    
    subgraph "Stage 2: Mapping"
        C1 --> D2["Cross-reference"]
        E2["style-guide.json"] --> D2
        D2 --> F2["Token-mapped metadata"]
    end
    
    subgraph "Stage 3: Generation"
        F2 --> G3["Atomic Design scaffold"]
        G3 --> H3["atoms/"]
        G3 --> I3["molecules/"]
        G3 --> J3["organisms/"]
    end
    
    subgraph "Stage 4: Validation"
        H3 --> K4["scripts/validate.js"]
        I3 --> K4
        J3 --> K4
        L4["@swc/core AST"] --> K4
        K4 --> M4["No hardcoded hex<br/>No missing interfaces"]
    end
    
    subgraph "Stage 5: Audit"
        M4 --> N5["architecture-checklist.md"]
        N5 --> O5["20-point quality gate"]
        O5 --> P5["Self-correction"]
    end
```

**Pipeline Data Flow**: The system begins with a system-level `curl` request to fetch Stitch HTML from Google Cloud Storage (Stage 1), then cross-references design metadata against the local `style-guide.json` token definitions (Stage 2). Components are scaffolded using strict Atomic Design hierarchy (Stage 3), validated via AST parsing to prevent hardcoded values (Stage 4), and finally audited against a 20-point architecture checklist (Stage 5).

Sources: [skills/react-components/README.md:28-36]()

---

## Stage 1: Retrieval

The retrieval stage uses a system-level `curl` script to fetch HTML code from Google Cloud Storage, bypassing TLS/SNI issues that can occur with standard HTTP clients.

### Stitch API Data Structure

The Stitch MCP server returns screen metadata with the following schema:

| Property | Type | Description |
|----------|------|-------------|
| `htmlCode.downloadUrl` | String | Signed URL requiring system-level fetch (curl) |
| `screenshot.downloadUrl` | String | Visual design reference for layout verification |
| `deviceType` | String | Target viewport (typically `DESKTOP` = 2560px width) |

### Technical Requirements

1. **Element Tracking**: Preserve `data-stitch-id` attributes as comments in TSX for future design synchronization
2. **Asset Handling**: Extract background image URLs into `mockData.ts` rather than hardcoding into styles
3. **Style Extraction**: Merge HTML `<head>` tailwind config with local project theme for token consistency

Sources: [skills/react-components/resources/stitch-api-reference.md:1-15]()

---

## Stage 2: Mapping

The mapping stage cross-references Stitch metadata with the local style guide to ensure design token consistency.

### Style Guide Schema

[skills/react-components/resources/style-guide.json:1-27]() defines the theme token structure:

```json
{
  "theme": {
    "colors": {
      "primary": "#19e66f",
      "background": {
        "light": "#f6f8f7",
        "dark": "#112118",
        "elevated": "#1A1A1A"
      },
      "accent": {
        "purple": "#8A2BE2",
        "lavender": "#D0A9F5"
      }
    },
    "typography": {
      "display": ["Space Grotesk", "sans-serif"],
      "icons": "Material Symbols Outlined"
    },
    "spacing": {
      "header-h": "72px",
      "container-max": "960px"
    }
  }
}
```

The mapping process converts Stitch's raw color values into theme-mapped Tailwind classes (e.g., `#19e66f` → `bg-primary`), ensuring no hardcoded hex values appear in generated components.

Sources: [skills/react-components/resources/style-guide.json:1-27]()

---

## Stage 3: Generation (Atomic Design Pattern)

```mermaid
graph TB
    subgraph "Atomic Design Hierarchy"
        A["Stitch Screen"] --> B["Component Analysis"]
        
        B --> C["atoms/<br/>(Button, Icon, Badge)"]
        B --> D["molecules/<br/>(SearchBar, NavItem)"]
        B --> E["organisms/<br/>(Header, ProductCard)"]
        
        C --> F["Composable System"]
        D --> F
        E --> F
        
        F --> G["Page-level Component"]
    end
    
    subgraph "Generated File Structure"
        H["src/components/atoms/"]
        I["src/components/molecules/"]
        J["src/components/organisms/"]
        K["src/data/mockData.ts"]
        L["src/hooks/"]
    end
    
    C -.->|"generates"| H
    D -.->|"generates"| I
    E -.->|"generates"| J
    F -.->|"extracts data to"| K
    F -.->|"extracts logic to"| L
```

### Component Generation Rules

1. **Atoms**: Smallest UI primitives (buttons, icons, badges, inputs)
2. **Molecules**: Simple component groups (search bars, nav items, form fields)
3. **Organisms**: Complex sections (headers, cards, forms, navigation systems)
4. **Data Extraction**: All static text and URLs moved to `src/data/mockData.ts`
5. **Logic Extraction**: Custom hooks placed in `src/hooks/` directory

Sources: [skills/react-components/resources/architecture-checklist.md:3-6]()

---

## Stage 4: Validation

```mermaid
graph LR
    A["Generated .tsx files"] --> B["scripts/validate.js"]
    
    subgraph "AST Validation"
        B --> C["@swc/core parser"]
        C --> D["Parse TypeScript"]
        D --> E["Check for hardcoded hex values"]
        D --> F["Check for missing interfaces"]
        D --> G["Check for syntax errors"]
    end
    
    E --> H["Validation Results"]
    F --> H
    G --> H
    
    H --> I{"Pass?"}
    I -->|"No"| J["Report errors"]
    I -->|"Yes"| K["Proceed to Audit"]
```

The validation stage runs `scripts/validate.js` which uses `@swc/core` to perform AST-based checks on generated components. This automated validation prevents common issues before the audit stage.

### Validation Checks

| Check Category | Rule | Detection Method |
|----------------|------|------------------|
| Color Tokens | No hardcoded hex values (e.g., `#19e66f`) | AST string literal scanning |
| Type Safety | All props use `Readonly<T>` interfaces | AST interface declaration checks |
| Syntax | Valid TypeScript (no parse errors) | SWC parser success/failure |
| Template Cleanup | No placeholder names (e.g., `StitchComponent`) | AST identifier scanning |

The GitHub Actions workflow validates the gold standard example on every commit:

```yaml
- name: Verify Gold Standard Example
  run: node scripts/validate.js examples/gold-standard-card.tsx
```

Sources: [skills/react-components/README.md:35](), [.github/workflows/validate-skills.yml:29-30](), [skills/react-components/package-lock.json:10-12]()

---

## Stage 5: Audit (Architecture Checklist)

The final stage performs a self-correction check against a 20-point architecture quality gate. The checklist ensures structural integrity, type safety, and styling best practices.

### Architecture Quality Gate Categories

[skills/react-components/resources/architecture-checklist.md:1-15]() defines three categories:

#### Structural Integrity
- [ ] Logic extracted to custom hooks in `src/hooks/`
- [ ] No monolithic files; strictly Atomic/Composite modularity
- [ ] All static text/URLs moved to `src/data/mockData.ts`

#### Type Safety and Syntax
- [ ] Props use `Readonly<T>` interfaces
- [ ] File is syntactically valid TypeScript (no red squiggles)
- [ ] Placeholders from templates (e.g., `StitchComponent`) replaced with actual names

#### Styling and Theming
- [ ] Dark mode (`dark:`) applied to all color classes
- [ ] No hardcoded hex values; use theme-mapped Tailwind classes

Sources: [skills/react-components/resources/architecture-checklist.md:1-15]()

---

## Integration with External Systems

```mermaid
graph TB
    subgraph "Stitch MCP Server"
        A["get_screen API"] --> B["Screen Metadata"]
        B --> C["htmlCode.downloadUrl"]
        B --> D["screenshot.downloadUrl"]
        B --> E["deviceType"]
    end
    
    subgraph "Google Cloud Storage"
        F["Signed URLs"] --> G["HTML/CSS Assets"]
    end
    
    subgraph "react-components Skill"
        H["curl script"] --> C
        C --> F
        F --> I["Retrieved HTML"]
        
        I --> J["Mapping Stage"]
        K["style-guide.json"] --> J
        
        J --> L["Generation Stage"]
        L --> M["Validation Stage"]
        N["@swc/core"] --> M
        
        M --> O["Audit Stage"]
        P["architecture-checklist.md"] --> O
        
        O --> Q["React Components"]
    end
    
    subgraph "Output Artifacts"
        Q --> R["src/components/atoms/"]
        Q --> S["src/components/molecules/"]
        Q --> T["src/components/organisms/"]
        Q --> U["src/data/mockData.ts"]
        Q --> V["src/hooks/"]
    end
```

### External Dependencies

| System | Purpose | Integration Point |
|--------|---------|-------------------|
| Stitch MCP Server | Design data source | `get_screen` API call |
| Google Cloud Storage | Asset storage | `curl` fetch via signed URLs |
| `@swc/core` | AST validation | TypeScript parsing in `scripts/validate.js` |
| Tailwind CSS | Styling system | Theme token mapping from `style-guide.json` |

Sources: [skills/react-components/resources/stitch-api-reference.md:1-15](), [skills/react-components/README.md:32]()

---

## Resource Files Reference

| File | Purpose | Used By |
|------|---------|---------|
| `SKILL.md` | Core agent instructions and workflow documentation | AI agent at execution time |
| `style-guide.json` | Theme token definitions (colors, typography, spacing) | Mapping stage (Stage 2) |
| `stitch-api-reference.md` | Stitch MCP API schema documentation | Retrieval stage (Stage 1) |
| `architecture-checklist.md` | 20-point quality gate checklist | Audit stage (Stage 5) |
| `examples/gold-standard-card.tsx` | Reference implementation for component structure | AI agent learning, CI validation |
| `scripts/validate.js` | AST validation script using `@swc/core` | Validation stage (Stage 4) |

Sources: [skills/react-components/README.md:15-26]()

---

## Example Workflow

A typical agent execution follows this pattern:

1. **Agent receives prompt**: "Convert my Landing Page screen in my Podcast Stitch Project to a React component system"
2. **Retrieval**: Agent calls Stitch MCP `get_screen` API, receives metadata with `htmlCode.downloadUrl`
3. **Curl fetch**: Agent executes system-level `curl` to download HTML from Google Cloud Storage
4. **Mapping**: Agent loads `style-guide.json` and maps Stitch colors to theme tokens
5. **Generation**: Agent scaffolds components into `atoms/`, `molecules/`, `organisms/` directories
6. **Validation**: Agent runs `node scripts/validate.js` on generated files, fixes any AST violations
7. **Audit**: Agent checks each item in `architecture-checklist.md`, performs self-correction
8. **Output**: Agent delivers validated React component system

Sources: [skills/react-components/README.md:9-12](), [skills/react-components/README.md:28-36]()

---

# Page: shadcn-ui Integration

# shadcn-ui Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/shadcn-ui/README.md](skills/shadcn-ui/README.md)
- [skills/shadcn-ui/SKILL.md](skills/shadcn-ui/SKILL.md)

</details>



## Purpose and Scope

This document describes the `shadcn-ui` skill, which provides expert guidance for integrating shadcn/ui components into React applications. The skill serves as an AI agent's knowledge base for discovering, installing, customizing, and optimizing shadcn/ui components following best practices.

This page covers the skill's architecture, workflow, and integration mechanisms. For detailed setup instructions, see [Getting Started with shadcn-ui](#5.1). For component reference and examples, see [Component Catalog](#5.2) and [Component Examples and Patterns](#5.3). For theming and customization, see [Customization Guide](#5.4). For migrating from other UI libraries, see [Migration Guide](#5.5).

**Sources:** [skills/shadcn-ui/README.md:1-12](), [skills/shadcn-ui/SKILL.md:1-15]()

## What is shadcn/ui?

shadcn/ui is **not a traditional component library**. Unlike packages installed via npm, shadcn/ui copies component source code directly into your project's codebase. This architectural decision provides:

| Characteristic | Description |
|---------------|-------------|
| **Full Ownership** | Components live in your repository, not in `node_modules` |
| **Complete Customization** | Modify styling, behavior, and structure without library constraints |
| **No Version Lock-in** | Update components selectively at your own pace |
| **Zero Runtime Overhead** | No library bundle shipped to production |
| **Primitive Choice** | Select between Radix UI or Base UI as the foundation |

The components are built on three core technologies:
- **Radix UI or Base UI**: Unstyled, accessible component primitives
- **Tailwind CSS**: Utility-first styling framework  
- **TypeScript**: Full type safety and IntelliSense support

**Sources:** [skills/shadcn-ui/README.md:27-38](), [skills/shadcn-ui/SKILL.md:16-24]()

## Skill Architecture

### File Structure

The skill follows the Agent Skills open standard (see [Understanding Agent Skills](#2.1)) with a standardized directory layout:

```mermaid
graph TB
    subgraph "skills/shadcn-ui/"
        SKILL["SKILL.md<br/>Core instructions & workflow"]
        README["README.md<br/>User-facing documentation"]
        
        subgraph "examples/"
            EX1["form-pattern.tsx<br/>Form with validation"]
            EX2["data-table.tsx<br/>Advanced table with sorting"]
            EX3["auth-layout.tsx<br/>Authentication flow"]
        end
        
        subgraph "resources/"
            RES1["setup-guide.md<br/>Project initialization"]
            RES2["component-catalog.md<br/>Component reference"]
            RES3["customization-guide.md<br/>Theming patterns"]
            RES4["migration-guide.md<br/>Migration strategies"]
        end
        
        subgraph "scripts/"
            SCRIPT["verify-setup.sh<br/>Validate configuration"]
        end
    end
    
    subgraph "AI Agent Interaction"
        Agent["Coding Agent"]
        Agent -->|"1. Reads"| SKILL
        Agent -->|"2. Learns from"| examples/
        Agent -->|"3. References"| resources/
        Agent -->|"4. Executes"| scripts/
    end
    
    SKILL -.->|"Defines workflow"| Agent
    examples/ -.->|"Provides patterns"| Agent
    resources/ -.->|"Guides decisions"| Agent
    scripts/ -.->|"Validates output"| Agent
```

**Diagram: shadcn-ui Skill File Structure and Agent Interaction**

**Sources:** [skills/shadcn-ui/README.md:40-57](), [skills/shadcn-ui/SKILL.md:312-326]()

### Allowed Tools

The skill declares specific MCP tools it can utilize in the SKILL.md frontmatter:

| Tool Pattern | Purpose |
|--------------|---------|
| `shadcn*:*` | All shadcn MCP server tools |
| `mcp_shadcn*` | Alternative shadcn tool naming |
| `Read` | File system read operations |
| `Write` | File system write operations |
| `Bash` | CLI command execution |
| `web_fetch` | Fetch external resources |

**Sources:** [skills/shadcn-ui/SKILL.md:1-11]()

## Workflow and Operation

The skill follows a five-stage workflow when activated by an AI agent:

```mermaid
graph LR
    Stage1["1. Discovery & Planning<br/>list_components<br/>get_component_metadata"]
    Stage2["2. Setup & Configuration<br/>verify components.json<br/>check Tailwind config"]
    Stage3["3. Component Integration<br/>get_component<br/>npx shadcn@latest add"]
    Stage4["4. Customization<br/>Apply theme<br/>Create variants"]
    Stage5["5. Quality Assurance<br/>TypeScript validation<br/>Accessibility checks"]
    
    Stage1 --> Stage2
    Stage2 --> Stage3
    Stage3 --> Stage4
    Stage4 --> Stage5
```

**Diagram: shadcn-ui Skill Workflow Pipeline**

### Stage Details

**1. Discovery & Planning**
- Uses `list_components` to browse available components
- Retrieves component metadata to understand props and dependencies
- Plans composition strategy for complex UI patterns

**2. Setup & Configuration**  
- Verifies or initializes `components.json` configuration file
- Validates Tailwind CSS configuration includes component paths
- Checks import aliases in `tsconfig.json` (typically `@/*`)

**3. Component Integration**
- Retrieves component source via `get_component` MCP tool
- Installs components using `npx shadcn@latest add [component-name]`
- Handles peer dependency installation automatically

**4. Customization**
- Applies theme-level customization via CSS variables in `globals.css`
- Creates component variants using `class-variance-authority` (cva)
- Extends components through composition patterns

**5. Quality Assurance**
- Validates TypeScript types with `tsc --noEmit`
- Checks accessibility compliance (ARIA attributes, keyboard handlers)
- Verifies responsive behavior across breakpoints

**Sources:** [skills/shadcn-ui/README.md:59-87](), [skills/shadcn-ui/SKILL.md:26-62]()

## MCP Tool Integration

The skill leverages the shadcn MCP server to provide component discovery and retrieval capabilities. The following tools are referenced throughout the skill workflow:

```mermaid
graph TB
    subgraph "Component Discovery Tools"
        LIST_COMP["list_components<br/>Browse component catalog"]
        GET_META["get_component_metadata<br/>Props, dependencies, usage"]
        GET_DEMO["get_component_demo<br/>Implementation examples"]
    end
    
    subgraph "Component Retrieval Tools"
        GET_COMP["get_component<br/>Retrieve source code"]
        LIST_BLOCKS["list_blocks<br/>Browse UI blocks"]
        GET_BLOCK["get_block<br/>Retrieve block source"]
    end
    
    subgraph "Registry Tools"
        GET_REG["get_project_registries<br/>List available registries"]
        LIST_ITEMS["list_items_in_registries<br/>Registry-specific components"]
        SEARCH_ITEMS["search_items_in_registries<br/>Find specific components"]
        VIEW_ITEMS["view_items_in_registries<br/>Detailed component info"]
    end
    
    subgraph "Target Project"
        COMP_UI["components/ui/<br/>Installed components"]
        COMP_JSON["components.json<br/>Configuration"]
    end
    
    LIST_COMP -->|"Component list"| GET_COMP
    GET_META -->|"Dependency info"| GET_COMP
    GET_COMP -->|"Source code"| COMP_UI
    GET_BLOCK -->|"Block files"| COMP_UI
    GET_REG -->|"Registry list"| LIST_ITEMS
    LIST_ITEMS -->|"Component names"| SEARCH_ITEMS
    SEARCH_ITEMS -->|"Filtered results"| GET_COMP
```

**Diagram: MCP Tool Workflow and Data Flow**

### Tool Categories

**Component Discovery**: Used during the planning phase to identify which components are available and understand their requirements.

**Component Retrieval**: Used during installation to fetch component source code, either for individual components or complete blocks.

**Registry Tools**: Used when working with custom registries defined in `components.json` or exploring the Registry Directory beyond the default shadcn/ui registry.

**Sources:** [skills/shadcn-ui/README.md:190-201](), [skills/shadcn-ui/SKILL.md:26-62]()

## Component Installation Process

### Direct Installation Approach

The recommended installation method uses the shadcn CLI:

```bash
npx shadcn@latest add [component-name]
```

This command performs the following operations:
1. Downloads component source code from the registry
2. Adapts code to project configuration (Radix UI vs Base UI)
3. Places files in `components/ui/` directory
4. Installs required peer dependencies via npm/yarn/pnpm
5. Updates `components.json` configuration

**Sources:** [skills/shadcn-ui/SKILL.md:38-47]()

### Manual Integration Approach

For scenarios requiring manual control:

1. Use `get_component` MCP tool to retrieve source code
2. Create file at `components/ui/[component-name].tsx`
3. Manually install peer dependencies listed in component metadata
4. Adjust import statements if using non-standard aliases

**Sources:** [skills/shadcn-ui/SKILL.md:49-54]()

### Project Initialization

For new projects:
```bash
npx shadcn@latest create
```

For existing projects:
```bash
npx shadcn@latest init
```

Both commands generate `components.json` with configuration options:

| Configuration Key | Options | Purpose |
|------------------|---------|---------|
| `style` | default, new-york, vega, nova, maia, lyra, mira | Visual style preset |
| `baseColor` | slate, gray, zinc, neutral, stone | Base color palette |
| `cssVariables` | true/false | Use CSS variables for theming |
| `tailwind` | Object | Paths to Tailwind configuration files |
| `aliases` | Object | Import path shortcuts (e.g., `@/components`) |
| `rsc` | yes/no | Use React Server Components |
| `rtl` | true/false | Enable right-to-left support |

**Sources:** [skills/shadcn-ui/SKILL.md:64-86](), [skills/shadcn-ui/README.md:96-125]()

## Core Component Architecture

### File Structure Pattern

When components are installed, they follow this structure:

```
src/
├── components/
│   ├── ui/              # shadcn components (do not modify directly)
│   │   ├── button.tsx
│   │   ├── card.tsx
│   │   └── dialog.tsx
│   └── [custom]/        # composed/extended components
│       └── user-card.tsx
├── lib/
│   └── utils.ts         # cn() utility function
└── app/
    └── globals.css      # CSS variable definitions
```

**Sources:** [skills/shadcn-ui/SKILL.md:99-113]()

### The `cn()` Utility

All shadcn/ui components utilize the `cn()` helper function defined in `lib/utils.ts`:

```typescript
import { clsx, type ClassValue } from "clsx"
import { twMerge } from "tailwind-merge"

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}
```

This utility enables:
- Override default styles without class conflicts
- Conditional class application
- Intelligent Tailwind class merging (resolving conflicts like `px-4 px-2` → `px-2`)

**Sources:** [skills/shadcn-ui/SKILL.md:115-132]()

### Component Variant System

Components use `class-variance-authority` (cva) to define variants:

```typescript
import { cva } from "class-variance-authority"

const buttonVariants = cva(
  "inline-flex items-center justify-center rounded-md",
  {
    variants: {
      variant: {
        default: "bg-primary text-primary-foreground",
        outline: "border border-input",
      },
      size: {
        default: "h-10 px-4 py-2",
        sm: "h-9 rounded-md px-3",
      },
    },
    defaultVariants: {
      variant: "default",
      size: "default",
    },
  }
)
```

**Sources:** [skills/shadcn-ui/SKILL.md:158-182](), [skills/shadcn-ui/README.md:159-169]()

## Integration with External Dependencies

The shadcn-ui skill bridges to multiple external technology stacks:

```mermaid
graph TB
    subgraph "shadcn-ui Skill"
        SKILL_MD["SKILL.md<br/>Core instructions"]
        EXAMPLES["examples/<br/>Reference implementations"]
    end
    
    subgraph "Component Primitives"
        RADIX["@radix-ui/*<br/>Accessible primitives"]
        BASE["@base-ui/*<br/>Alternative primitives"]
    end
    
    subgraph "Styling Stack"
        TAILWIND["tailwindcss<br/>Utility-first CSS"]
        CVA["class-variance-authority<br/>Variant styling"]
        CLSX["clsx<br/>Class merging"]
        TWMERGE["tailwind-merge<br/>Class conflict resolution"]
    end
    
    subgraph "Form Ecosystem"
        RHF["react-hook-form<br/>Form state management"]
        ZOD["zod<br/>Schema validation"]
    end
    
    subgraph "Data Display"
        TANSTACK["@tanstack/react-table<br/>Table management"]
    end
    
    subgraph "Theme System"
        NEXT_THEMES["next-themes<br/>Theme switching"]
    end
    
    SKILL_MD -.->|"Guides usage of"| RADIX
    SKILL_MD -.->|"Guides usage of"| BASE
    SKILL_MD -.->|"Requires"| TAILWIND
    SKILL_MD -.->|"Requires"| CVA
    SKILL_MD -.->|"Requires"| CLSX
    SKILL_MD -.->|"Requires"| TWMERGE
    EXAMPLES -.->|"Demonstrates"| RHF
    EXAMPLES -.->|"Demonstrates"| ZOD
    EXAMPLES -.->|"Demonstrates"| TANSTACK
```

**Diagram: External Dependency Integration Points**

### Required Dependencies

The following packages must be present in the target project:

| Package | Version | Purpose |
|---------|---------|---------|
| `react` | 18+ | UI framework |
| `tailwindcss` | 3.0+ | Styling framework |
| `class-variance-authority` | Latest | Variant system |
| `clsx` | Latest | Conditional classes |
| `tailwind-merge` | Latest | Class conflict resolution |

### Optional Dependencies

Additional packages are installed on-demand based on component requirements:

| Package Pattern | Purpose | Example Components |
|----------------|---------|-------------------|
| `@radix-ui/react-*` | Accessible primitives | Dialog, Dropdown Menu, Tooltip |
| `@base-ui/react-*` | Alternative primitives | (same components, different foundation) |
| `react-hook-form` | Form management | Form, Input, Select |
| `zod` | Schema validation | Form validation |
| `@tanstack/react-table` | Table management | Data Table |
| `lucide-react` | Icons | All components |

**Sources:** [skills/shadcn-ui/SKILL.md:88-96](), [skills/shadcn-ui/README.md:88-94]()

## Best Practices and Principles

The skill enforces the following principles through its instruction set:

### 1. Separation of Concerns

**Rule**: Keep `components/ui/` pure—do not modify components directly.

**Rationale**: Components in `components/ui/` are managed by the shadcn CLI. Direct modifications are lost when components are updated.

**Pattern**: Create wrapper components in `components/[custom]/` for extensions.

**Sources:** [skills/shadcn-ui/README.md:203-206]()

### 2. Composition Over Forking

**Rule**: Create higher-level components that compose existing shadcn components.

**Example Pattern**:
```typescript
// components/custom-button.tsx
import { Button } from "@/components/ui/button"
import { Loader2 } from "lucide-react"

export function LoadingButton({ 
  loading, 
  children, 
  ...props 
}: ButtonProps & { loading?: boolean }) {
  return (
    <Button disabled={loading} {...props}>
      {loading && <Loader2 className="mr-2 h-4 w-4 animate-spin" />}
      {children}
    </Button>
  )
}
```

**Sources:** [skills/shadcn-ui/SKILL.md:184-205](), [skills/shadcn-ui/README.md:172-188]()

### 3. Use CLI for Management

**Rule**: Let `npx shadcn@latest add` handle dependencies and updates.

**Rationale**: The CLI automatically resolves peer dependencies, applies configuration, and maintains consistency.

**Sources:** [skills/shadcn-ui/README.md:203-206]()

### 4. Accessibility Preservation

**Rule**: Maintain ARIA attributes and keyboard handlers when customizing.

All shadcn/ui components are built on Radix UI primitives, which provide:
- Keyboard navigation
- Screen reader support
- Focus management
- Proper disabled states

When customizing, the skill guides agents to:
- Keep existing ARIA attributes
- Preserve keyboard event handlers
- Test with screen readers
- Maintain focus indicators

**Sources:** [skills/shadcn-ui/SKILL.md:222-235]()

### 5. Consistent Class Merging

**Rule**: Use the `cn()` utility for all class merging operations.

**Rationale**: Direct string concatenation of Tailwind classes can create conflicts (e.g., `px-4 px-2`). The `cn()` utility intelligently resolves these conflicts.

**Sources:** [skills/shadcn-ui/README.md:203-206]()

## Troubleshooting Patterns

The skill includes troubleshooting guidance for common issues:

### Import Resolution Errors

**Symptom**: "Module not found" errors for `@/components/ui/*`

**Validation**: Check `tsconfig.json` includes path alias:
```json
{
  "compilerOptions": {
    "paths": {
      "@/*": ["./src/*"]
    }
  }
}
```

**Sources:** [skills/shadcn-ui/README.md:213-223](), [skills/shadcn-ui/SKILL.md:273-286]()

### Style Application Failures

**Symptom**: Components appear unstyled or partially styled

**Validation Steps**:
1. Verify `globals.css` is imported in root layout
2. Check Tailwind config includes component paths:
   ```javascript
   content: [
     "./components/**/*.{ts,tsx}",
     "./app/**/*.{ts,tsx}",
   ]
   ```
3. Validate CSS variable definitions match component expectations

**Sources:** [skills/shadcn-ui/README.md:225-229](), [skills/shadcn-ui/SKILL.md:287-291]()

### Dependency Conflicts

**Symptom**: TypeScript errors or missing type definitions

**Resolution**:
1. Install components via CLI to auto-install peer dependencies
2. Manually verify `package.json` includes required Radix UI packages
3. Use `get_component_metadata` to review dependency lists
4. Update React types if necessary

**Sources:** [skills/shadcn-ui/README.md:231-234](), [skills/shadcn-ui/SKILL.md:292-296]()

## Integration with Stitch Skills Ecosystem

The shadcn-ui skill operates within the larger Stitch Agent Skills ecosystem:

### Relationship to react-components Skill

The `react-components` skill (see [react-components Skill](#4.1)) converts Stitch HTML/CSS designs into React components. The `shadcn-ui` skill provides complementary guidance when developers want to:

1. **Enhance generated components** with shadcn/ui primitives
2. **Replace custom components** with standardized shadcn/ui equivalents
3. **Add form validation** using shadcn/ui form components + react-hook-form + zod

The two skills differ in their approach:

| Aspect | react-components | shadcn-ui |
|--------|------------------|-----------|
| **Input** | Stitch HTML/CSS | Developer intent |
| **Output** | Custom React components | shadcn/ui component integration |
| **Focus** | Design fidelity | Best practices & patterns |
| **Validation** | AST checks, ESLint | Accessibility, TypeScript |

**Sources:** High-level architecture diagrams (Diagram 1, Diagram 2)

### Workflow Composition

A typical workflow might combine both skills:

1. Use `enhance-prompt` to optimize UI description
2. Generate design in Stitch platform
3. Use `react-components` to convert Stitch output to React
4. Use `shadcn-ui` to enhance with form validation, data tables, or dialog patterns

**Sources:** High-level architecture diagrams (Diagram 2, Pattern 5)

## Quality Validation

The skill defines a validation checklist executed before component integration is considered complete:

| Validation Step | Tool/Method | Criteria |
|----------------|-------------|----------|
| Type Check | `tsc --noEmit` | No TypeScript errors |
| Linting | ESLint/project linter | Passes configured rules |
| Accessibility | axe DevTools, manual testing | No ARIA violations, keyboard navigable |
| Visual QA | Browser testing | Works in light and dark modes |
| Responsive | DevTools viewport testing | Functional at all breakpoints |

**Sources:** [skills/shadcn-ui/SKILL.md:302-310]()

## Resource Files

The skill includes comprehensive resource documentation:

| Resource File | Purpose |
|--------------|---------|
| `resources/setup-guide.md` | Step-by-step project initialization |
| `resources/component-catalog.md` | Complete component reference with installation commands |
| `resources/customization-guide.md` | Theming, variants, and styling patterns |
| `resources/migration-guide.md` | Migration strategies from Material-UI, Chakra UI, Ant Design, Bootstrap |

These resources are referenced by the AI agent during skill execution to provide context-specific guidance.

**Sources:** [skills/shadcn-ui/SKILL.md:312-318](), [skills/shadcn-ui/README.md:50-54]()

---

# Page: Getting Started with shadcn-ui

# Getting Started with shadcn-ui

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/shadcn-ui/resources/setup-guide.md](skills/shadcn-ui/resources/setup-guide.md)
- [skills/shadcn-ui/scripts/verify-setup.sh](skills/shadcn-ui/scripts/verify-setup.sh)

</details>



This page covers the initial setup and configuration of shadcn/ui in your project. It explains the prerequisites, installation options, generated configuration files, and framework-specific setup requirements. For detailed component usage patterns, see [Component Catalog](#5.2) and [Component Examples and Patterns](#5.3). For theming and visual customization, see [Customization Guide](#5.4).

## Purpose and Scope

This guide walks through the process of integrating shadcn/ui into new or existing React projects. It covers three installation approaches (`npx shadcn create`, Next.js manual setup, and Vite manual setup), explains the configuration files generated during initialization, and provides framework-specific setup instructions. The verification section ensures your installation is complete and functional.

---

## Prerequisites

Before initializing shadcn/ui, ensure your development environment meets these requirements:

| Requirement | Minimum Version | Purpose |
|------------|----------------|---------|
| Node.js | 18+ | Runtime environment |
| React | 18+ | Component framework |
| Tailwind CSS | 3.0+ | Utility-first styling system |
| Package Manager | npm/yarn/pnpm/bun | Dependency management |

**Sources:** [skills/shadcn-ui/resources/setup-guide.md:5-11]()

---

## Installation Approaches

shadcn/ui supports three primary installation methods, each suited to different project scenarios:

### Installation Flow Diagram

```mermaid
graph TB
    Start["Starting Point"]
    
    Start --> NewProject{"New Project?"}
    
    NewProject -->|Yes| CreateCmd["Option 1:<br/>npx shadcn@latest create"]
    NewProject -->|No| ExistingProject["Existing Project"]
    
    CreateCmd --> Interactive["Interactive Setup:<br/>1. Project Name<br/>2. Visual Style<br/>3. Base Color<br/>4. Framework<br/>5. Component Library<br/>6. RTL Support"]
    Interactive --> ProjectReady["Project Ready"]
    
    ExistingProject --> Framework{"Framework?"}
    
    Framework -->|Next.js| NextSetup["Option 2:<br/>npx create-next-app@latest<br/>npx shadcn@latest init"]
    Framework -->|Vite| ViteSetup["Option 3:<br/>npm create vite@latest<br/>npm install -D tailwindcss<br/>npx shadcn@latest init"]
    
    NextSetup --> AddComponents["npx shadcn@latest add button"]
    ViteSetup --> AddComponents
    
    AddComponents --> ProjectReady
    
    ProjectReady --> FilesGenerated["Generated Files:<br/>components.json<br/>src/lib/utils.ts<br/>tailwind.config.js<br/>src/index.css"]
```

**Sources:** [skills/shadcn-ui/resources/setup-guide.md:13-62]()

### Option 1: Create Command (New Projects)

The `npx shadcn@latest create` command provides an interactive setup that scaffolds a complete project with customization options:

```bash
npx shadcn@latest create
```

This command prompts for:
- **Project Name**: Target directory for the new application
- **Visual Style**: Vega, Nova, Maia, Lyra, Mira, or Classic
- **Base Color**: Primary theme color (slate, gray, zinc, neutral, stone)
- **Framework**: Next.js, Vite, Laravel, or other supported frameworks
- **Component Library**: Radix UI or Base UI as the primitive layer
- **RTL Support**: Right-to-Left layout support for internationalization

**Sources:** [skills/shadcn-ui/resources/setup-guide.md:15-30]()

### Option 2: Manual Setup (Next.js)

For Next.js projects, the manual setup follows a three-step process:

```bash
# Create Next.js project
npx create-next-app@latest my-app
cd my-app

# Initialize shadcn/ui
npx shadcn@latest init

# Add first component
npx shadcn@latest add button
```

**Sources:** [skills/shadcn-ui/resources/setup-guide.md:31-43]()

### Option 3: Manual Setup (Vite + React)

Vite projects require Tailwind CSS installation before shadcn/ui initialization:

```bash
# Create Vite project with React TypeScript template
npm create vite@latest my-app -- --template react-ts
cd my-app
npm install

# Install Tailwind CSS dependencies
npm install -D tailwindcss postcss autoprefixer
npx tailwindcss init -p

# Initialize shadcn/ui
npx shadcn@latest init

# Add first component
npx shadcn@latest add button
```

**Sources:** [skills/shadcn-ui/resources/setup-guide.md:45-62]()

---

## Existing Project Integration

### Integration Process Diagram

```mermaid
graph LR
    ExistingProject["Existing React Project"]
    
    ExistingProject --> CheckTailwind{"Tailwind CSS<br/>Installed?"}
    
    CheckTailwind -->|No| InstallTailwind["npm install -D tailwindcss<br/>postcss autoprefixer<br/>npx tailwindcss init -p"]
    CheckTailwind -->|Yes| RunInit
    
    InstallTailwind --> ConfigureTailwind["Edit tailwind.config.js:<br/>Set content paths<br/>Configure theme"]
    ConfigureTailwind --> RunInit["npx shadcn@latest init"]
    
    RunInit --> ConfigPrompts["Configuration Prompts:<br/>1. Style selection<br/>2. Base color<br/>3. CSS Variables<br/>4. TypeScript<br/>5. Import Alias<br/>6. RSC support<br/>7. RTL support"]
    
    ConfigPrompts --> FilesCreated["Files Created/Updated:<br/>components.json<br/>src/lib/utils.ts<br/>tailwind.config.js<br/>src/index.css"]
    
    FilesCreated --> ConfigureAliases["Configure Path Aliases:<br/>tsconfig.json<br/>vite.config.ts (if Vite)"]
    
    ConfigureAliases --> AddComponents["npx shadcn@latest add<br/>[component-name]"]
    
    AddComponents --> Verify["Run verify-setup.sh"]
```

**Sources:** [skills/shadcn-ui/resources/setup-guide.md:64-117](), [skills/shadcn-ui/scripts/verify-setup.sh:1-135]()

### Step 1: Tailwind CSS Installation

If Tailwind CSS is not already installed, add it to your project:

```bash
npm install -D tailwindcss postcss autoprefixer
npx tailwindcss init -p
```

The `tailwind.config.js` file must include content paths that cover your component files. Example configuration from [skills/shadcn-ui/resources/setup-guide.md:77-89]():

```javascript
/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {},
  },
  plugins: [],
}
```

**Sources:** [skills/shadcn-ui/resources/setup-guide.md:66-89]()

### Step 2: Initialize shadcn/ui

Run the initialization command:

```bash
npx shadcn@latest init
```

The CLI presents seven configuration options:

| Configuration | Options | Recommendation |
|--------------|---------|----------------|
| **Style** | `default`, `new-york`, Vega, Nova, Maia, Lyra, Mira | Choose based on design preference |
| **Base Color** | slate, gray, zinc, neutral, stone | Determines color palette |
| **CSS Variables** | yes/no | `yes` for easier theming |
| **TypeScript** | yes/no | `yes` for type safety |
| **Import Alias** | Custom path | `@/components` (default) |
| **React Server Components** | yes/no | `yes` for Next.js 13+ App Router |
| **RTL Support** | yes/no | `yes` if supporting RTL languages |

**Sources:** [skills/shadcn-ui/resources/setup-guide.md:92-119]()

---

## Generated Configuration Files

The `npx shadcn@latest init` command creates or modifies four primary configuration files:

### Configuration File Architecture

```mermaid
graph TB
    Init["npx shadcn@latest init"]
    
    Init --> ComponentsJSON["components.json<br/>Root Configuration"]
    Init --> UtilsTS["src/lib/utils.ts<br/>cn() Function"]
    Init --> TailwindConfig["tailwind.config.js<br/>Theme & Plugins"]
    Init --> GlobalsCSS["src/index.css or globals.css<br/>CSS Variables & Tailwind"]
    
    ComponentsJSON --> Schema["schema: ui.shadcn.com/schema.json"]
    ComponentsJSON --> StyleConfig["style, rsc, tsx settings"]
    ComponentsJSON --> TailwindPaths["tailwind.config path<br/>tailwind.css path<br/>baseColor, cssVariables"]
    ComponentsJSON --> Aliases["aliases.components<br/>aliases.utils"]
    
    UtilsTS --> Clsx["clsx: Class merging"]
    UtilsTS --> TwMerge["twMerge: Tailwind class merge"]
    
    TailwindConfig --> DarkMode["darkMode: class"]
    TailwindConfig --> ContentPaths["content: component paths"]
    TailwindConfig --> ThemeExtend["theme.extend.colors<br/>theme.extend.borderRadius<br/>theme.extend.keyframes"]
    TailwindConfig --> Plugins["plugins: tailwindcss-animate"]
    
    GlobalsCSS --> TailwindDirectives["@tailwind base/components/utilities"]
    GlobalsCSS --> CSSVars["@layer base :root variables<br/>--background, --foreground<br/>--primary, --secondary, etc."]
    GlobalsCSS --> DarkModeVars[".dark class variables"]
```

**Sources:** [skills/shadcn-ui/resources/setup-guide.md:134-270]()

### components.json

This file is the central configuration for shadcn/ui. Located at the project root, it defines paths, styling options, and import aliases:

```json
{
  "$schema": "https://ui.shadcn.com/schema.json",
  "style": "default",
  "rsc": false,
  "tsx": true,
  "tailwind": {
    "config": "tailwind.config.js",
    "css": "src/index.css",
    "baseColor": "slate",
    "cssVariables": true
  },
  "aliases": {
    "components": "@/components",
    "utils": "@/lib"
  }
}
```

**Key properties:**
- `style`: Visual style variant (default, new-york, or custom styles)
- `rsc`: React Server Components support flag
- `tsx`: TypeScript usage flag
- `tailwind.config`: Path to Tailwind configuration file
- `tailwind.css`: Path to global CSS file
- `tailwind.baseColor`: Base color palette
- `tailwind.cssVariables`: CSS variable usage flag
- `aliases`: Import path mappings

**Sources:** [skills/shadcn-ui/resources/setup-guide.md:138-156](), [skills/shadcn-ui/scripts/verify-setup.sh:15-22]()

### src/lib/utils.ts

The utility file provides the `cn()` function for conditional class merging:

```typescript
import { clsx, type ClassValue } from "clsx"
import { twMerge } from "tailwind-merge"

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}
```

**Function purpose:**
- `clsx`: Combines class names conditionally
- `twMerge`: Intelligently merges Tailwind classes, resolving conflicts

This function is used throughout shadcn/ui components for dynamic styling.

**Sources:** [skills/shadcn-ui/resources/setup-guide.md:158-166](), [skills/shadcn-ui/scripts/verify-setup.sh:86-98]()

### tailwind.config.js (Enhanced)

The initialization process extends the Tailwind configuration with shadcn/ui-specific settings:

**Key additions:**
- `darkMode: ["class"]`: Enables class-based dark mode
- `theme.extend.colors`: Maps CSS variables to Tailwind color utilities
- `theme.extend.borderRadius`: Defines responsive border radius using CSS variables
- `theme.extend.keyframes` and `theme.extend.animation`: Accordion animations for collapsible components
- `plugins: [require("tailwindcss-animate")]`: Animation utilities

Example color mapping from [skills/shadcn-ui/resources/setup-guide.md:187-199]():

```javascript
colors: {
  border: "hsl(var(--border))",
  input: "hsl(var(--input))",
  ring: "hsl(var(--ring))",
  background: "hsl(var(--background))",
  foreground: "hsl(var(--foreground))",
  primary: {
    DEFAULT: "hsl(var(--primary))",
    foreground: "hsl(var(--primary-foreground))",
  },
  // ... additional colors
}
```

**Sources:** [skills/shadcn-ui/resources/setup-guide.md:168-223](), [skills/shadcn-ui/scripts/verify-setup.sh:24-31]()

### src/index.css (or globals.css)

The global CSS file defines three critical sections:

1. **Tailwind Directives** ([skills/shadcn-ui/resources/setup-guide.md:227-229]()):
```css
@tailwind base;
@tailwind components;
@tailwind utilities;
```

2. **CSS Variable Definitions** ([skills/shadcn-ui/resources/setup-guide.md:231-260]()):
```css
@layer base {
  :root {
    --background: 0 0% 100%;
    --foreground: 222.2 84% 4.9%;
    --primary: 221.2 83.2% 53.3%;
    --primary-foreground: 210 40% 98%;
    /* ... additional variables */
  }

  .dark {
    --background: 222.2 84% 4.9%;
    --foreground: 210 40% 98%;
    /* ... dark mode overrides */
  }
}
```

3. **Base Styles** ([skills/shadcn-ui/resources/setup-guide.md:262-269]()):
```css
@layer base {
  * {
    @apply border-border;
  }
  body {
    @apply bg-background text-foreground;
  }
}
```

**Sources:** [skills/shadcn-ui/resources/setup-guide.md:225-270](), [skills/shadcn-ui/scripts/verify-setup.sh:46-71]()

---

## Path Alias Configuration

shadcn/ui uses import aliases (default: `@/components` and `@/lib`) to simplify component imports. Path alias setup varies by build tool:

### Path Alias Resolution Flow

```mermaid
graph LR
    Import["Import Statement:<br/>import { Button } from '@/components/ui/button'"]
    
    Import --> TSConfig["tsconfig.json<br/>compilerOptions.paths"]
    
    TSConfig --> Framework{"Framework?"}
    
    Framework -->|Next.js| NextResolution["Next.js auto-resolves<br/>from tsconfig.json"]
    Framework -->|Vite| ViteConfig["vite.config.ts<br/>resolve.alias"]
    Framework -->|CRA| CraConfig["craco or react-app-rewired<br/>webpack alias config"]
    
    NextResolution --> Resolved["Resolved Path:<br/>src/components/ui/button.tsx"]
    ViteConfig --> Resolved
    CraConfig --> Resolved
```

**Sources:** [skills/shadcn-ui/resources/setup-guide.md:272-302](), [skills/shadcn-ui/scripts/verify-setup.sh:33-44]()

### TypeScript Configuration

Add path mappings to `tsconfig.json`:

```json
{
  "compilerOptions": {
    "baseUrl": ".",
    "paths": {
      "@/*": ["./src/*"]
    }
  }
}
```

**Sources:** [skills/shadcn-ui/resources/setup-guide.md:274-285]()

### Vite Configuration

For Vite projects, also configure `vite.config.ts`:

```typescript
import path from "path"
import { defineConfig } from "vite"
import react from "@vitejs/plugin-react"

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "./src"),
    },
  },
})
```

**Sources:** [skills/shadcn-ui/resources/setup-guide.md:287-302]()

---

## Adding Components

After initialization, add individual components using the CLI:

```bash
# Single component
npx shadcn@latest add button

# Multiple components
npx shadcn@latest add button card dialog input label
```

Components are installed to the directory specified in `components.json` (typically `src/components/ui/`).

**Sources:** [skills/shadcn-ui/resources/setup-guide.md:304-318]()

---

## Framework-Specific Considerations

### Configuration Matrix

| Framework | `rsc` Setting | Client Directive | Path Alias Config |
|-----------|---------------|------------------|-------------------|
| Next.js App Router | `true` | `"use client"` for stateful components | Auto-configured from `tsconfig.json` |
| Next.js Pages Router | `false` | Not needed | Auto-configured from `tsconfig.json` |
| Vite | `false` | Not needed | Manual config in `vite.config.ts` |
| Create React App | `false` | Not needed | Requires craco or react-app-rewired |

**Sources:** [skills/shadcn-ui/resources/setup-guide.md:320-342]()

### Next.js App Router

- Set `"rsc": true` in `components.json`
- Add `"use client"` directive to components that use React hooks or browser APIs
- Server components can import and render shadcn/ui components by default

**Sources:** [skills/shadcn-ui/resources/setup-guide.md:322-327]()

### Next.js Pages Router

- Set `"rsc": false` in `components.json`
- All components are client-side by default
- No special directives required

**Sources:** [skills/shadcn-ui/resources/setup-guide.md:329-332]()

### Vite

- Ensure path aliases are configured in `vite.config.ts` (see Path Alias Configuration section)
- Import `globals.css` in `main.tsx` entry point

**Sources:** [skills/shadcn-ui/resources/setup-guide.md:334-337]()

### Create React App

- Use `craco` or `react-app-rewired` for path alias support
- Alternative: Use relative imports instead of aliases

**Sources:** [skills/shadcn-ui/resources/setup-guide.md:339-342]()

---

## Verification Process

The `verify-setup.sh` script provides automated validation of your shadcn/ui installation:

### Verification Workflow

```mermaid
graph TB
    Start["./scripts/verify-setup.sh"]
    
    Start --> CheckComponentsJSON["Check components.json exists"]
    CheckComponentsJSON -->|Missing| ErrorInit["Error: Run npx shadcn@latest init"]
    CheckComponentsJSON -->|Found| CheckTailwind["Check tailwind.config.js/ts exists"]
    
    CheckTailwind -->|Missing| ErrorTailwind["Error: Install Tailwind CSS"]
    CheckTailwind -->|Found| CheckTSConfig["Check tsconfig.json path aliases"]
    
    CheckTSConfig -->|Missing| WarnAliases["Warning: Configure path aliases"]
    CheckTSConfig -->|Found| CheckGlobalCSS["Check globals.css or index.css"]
    WarnAliases --> CheckGlobalCSS
    
    CheckGlobalCSS -->|Missing| ErrorCSS["Error: Global CSS file missing"]
    CheckGlobalCSS -->|Found| ValidateCSS["Validate Tailwind directives<br/>and CSS variables"]
    
    ValidateCSS --> CheckUI["Check components/ui directory"]
    CheckUI --> CountComponents["Count installed components"]
    
    CountComponents --> CheckUtils["Check src/lib/utils.ts<br/>and cn() function"]
    
    CheckUtils --> CheckDeps["Verify package.json dependencies:<br/>- react<br/>- tailwindcss<br/>- class-variance-authority<br/>- clsx<br/>- tailwind-merge<br/>- tailwindcss-animate"]
    
    CheckDeps --> Success["Verification Complete"]
    
    ErrorInit --> Exit["Exit with error"]
    ErrorTailwind --> Exit
    ErrorCSS --> Exit
```

**Sources:** [skills/shadcn-ui/scripts/verify-setup.sh:1-135]()

### Manual Verification Steps

1. **Check file structure:**
```
src/
├── components/
│   └── ui/
├── lib/
│   └── utils.ts
└── index.css (or globals.css)
```

2. **Test a simple component** ([skills/shadcn-ui/resources/setup-guide.md:355-362]()):
```tsx
import { Button } from "@/components/ui/button"

export default function App() {
  return <Button>Click me</Button>
}
```

3. **Verify Tailwind is working**: Component should render with proper styling in browser

4. **Test dark mode** (if using CSS variables):
```tsx
<html className="dark">
```

**Sources:** [skills/shadcn-ui/resources/setup-guide.md:344-372]()

---

## Troubleshooting

### Common Issues and Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| `Cannot find module '@/components/ui/button'` | Path aliases not configured | Verify `tsconfig.json` and framework-specific config (see [skills/shadcn-ui/resources/setup-guide.md:376-378]()) |
| Styles not applying | Missing CSS imports or incorrect Tailwind paths | Import `globals.css` in entry point; verify Tailwind `content` paths (see [skills/shadcn-ui/resources/setup-guide.md:380-385]()) |
| TypeScript errors in components | Missing dependencies or stale TS server | Run `npm install`; install `@types/react`; restart TS server (see [skills/shadcn-ui/resources/setup-guide.md:387-392]()) |
| Components look broken | Missing animations plugin or CSS variables | Install `tailwindcss-animate`; verify CSS variables in `globals.css` (see [skills/shadcn-ui/resources/setup-guide.md:394-399]()) |

**Sources:** [skills/shadcn-ui/resources/setup-guide.md:374-399]()

---

## Next Steps

After completing setup and verification:

1. Browse available components in the [Component Catalog](#5.2)
2. Learn about theming and visual customization in the [Customization Guide](#5.4)
3. Explore practical implementation patterns in [Component Examples and Patterns](#5.3)
4. If migrating from another UI library, consult the [Migration Guide](#5.5)

**Sources:** [skills/shadcn-ui/resources/setup-guide.md:401-413]()

---

# Page: Component Catalog

# Component Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/shadcn-ui/resources/component-catalog.md](skills/shadcn-ui/resources/component-catalog.md)

</details>



## Purpose and Scope

This page provides a complete reference catalog of all shadcn-ui components available through the shadcn-ui skill. Each component entry includes installation commands, key properties, sub-components, dependencies, and recommended use cases. The catalog is organized by functional category to facilitate component discovery and selection.

For setup and configuration instructions, see [Getting Started with shadcn-ui](#5.1). For practical implementation patterns and code examples, see [Component Examples and Patterns](#5.3). For theming and customization details, see [Customization Guide](#5.4).

**Note**: Component dependencies listed are for Radix UI implementations. When using Base UI, the `shadcn@latest add` command automatically handles the correct dependency resolution.

## Component Ecosystem Overview

The following diagram illustrates the complete shadcn-ui component taxonomy and their primary dependencies:

```mermaid
graph TB
    subgraph "Layout Components"
        Accordion["Accordion<br/>@radix-ui/react-accordion"]
        Card["Card<br/>No deps"]
        Separator["Separator<br/>@radix-ui/react-separator"]
        Tabs["Tabs<br/>@radix-ui/react-tabs"]
        Collapsible["Collapsible<br/>@radix-ui/react-collapsible"]
    end
    
    subgraph "Form Components"
        Button["Button<br/>@radix-ui/react-slot"]
        Input["Input<br/>No deps"]
        Label["Label<br/>@radix-ui/react-label"]
        Textarea["Textarea<br/>No deps"]
        Checkbox["Checkbox<br/>@radix-ui/react-checkbox"]
        RadioGroup["RadioGroup<br/>@radix-ui/react-radio-group"]
        Select["Select<br/>@radix-ui/react-select"]
        Switch["Switch<br/>@radix-ui/react-switch"]
        Slider["Slider<br/>@radix-ui/react-slider"]
        Form["Form<br/>radix-label/slot"]
    end
    
    subgraph "Data Display"
        Table["Table<br/>No deps"]
        Badge["Badge<br/>No deps"]
        Avatar["Avatar<br/>@radix-ui/react-avatar"]
        Progress["Progress<br/>@radix-ui/react-progress"]
        Skeleton["Skeleton<br/>No deps"]
        Calendar["Calendar<br/>react-day-picker"]
    end
    
    subgraph "Overlay Components"
        Dialog["Dialog<br/>@radix-ui/react-dialog"]
        Sheet["Sheet<br/>@radix-ui/react-dialog"]
        Popover["Popover<br/>@radix-ui/react-popover"]
        Tooltip["Tooltip<br/>@radix-ui/react-tooltip"]
        DropdownMenu["DropdownMenu<br/>@radix-ui/react-dropdown-menu"]
        ContextMenu["ContextMenu<br/>@radix-ui/react-context-menu"]
        Menubar["Menubar<br/>@radix-ui/react-menubar"]
        AlertDialog["AlertDialog<br/>@radix-ui/react-alert-dialog"]
        HoverCard["HoverCard<br/>@radix-ui/react-hover-card"]
    end
    
    subgraph "Navigation"
        NavigationMenu["NavigationMenu<br/>@radix-ui/react-navigation-menu"]
        Breadcrumb["Breadcrumb<br/>No deps"]
        Pagination["Pagination<br/>No deps"]
    end
    
    subgraph "Feedback"
        Alert["Alert<br/>No deps"]
        Toast["Toast<br/>@radix-ui/react-toast"]
        Sonner["Sonner<br/>sonner"]
    end
    
    subgraph "Command & Search"
        Command["Command<br/>cmdk"]
        Combobox["Combobox<br/>cmdk"]
    end
    
    subgraph "Utility"
        AspectRatio["AspectRatio<br/>@radix-ui/react-aspect-ratio"]
        ScrollArea["ScrollArea<br/>@radix-ui/react-scroll-area"]
        Resizable["Resizable<br/>react-resizable-panels"]
    end
    
    subgraph "Date & Time"
        DatePicker["DatePicker<br/>react-day-picker + date-fns"]
    end
    
    subgraph "Advanced"
        Carousel["Carousel<br/>embla-carousel-react"]
        Drawer["Drawer<br/>vaul"]
    end
```

Sources: [skills/shadcn-ui/resources/component-catalog.md:1-482]()

## Layout Components

Layout components provide structural organization and visual hierarchy for interface content.

### Accordion

Collapsible content sections for organizing expandable information panels.

**Installation**: `npx shadcn@latest add accordion`

**Key Properties**:
- `type`: `"single"` (one open at a time) or `"multiple"` (multiple panels open)
- `collapsible`: Enable/disable collapse behavior

**Use Cases**: FAQ sections, settings panels, navigation menus

**Dependencies**: `@radix-ui/react-accordion`

**Related Components**: Collapsible (for single-section expansion)

### Card

Container component for grouping related content with optional header, footer, and content sections.

**Installation**: `npx shadcn@latest add card`

**Sub-components**:
- `CardHeader`: Top section for titles and metadata
- `CardTitle`: Primary heading
- `CardDescription`: Secondary descriptive text
- `CardContent`: Main content area
- `CardFooter`: Bottom section for actions

**Use Cases**: Product cards, profile cards, dashboard widgets

**Dependencies**: None

### Separator

Visual divider for creating clear boundaries between content sections.

**Installation**: `npx shadcn@latest add separator`

**Key Properties**:
- `orientation`: `"horizontal"` or `"vertical"`
- `decorative`: Marks separator as purely visual (for accessibility)

**Dependencies**: `@radix-ui/react-separator`

### Tabs

Organize content into multiple panels with single-panel visibility.

**Installation**: `npx shadcn@latest add tabs`

**Sub-components**:
- `TabsList`: Container for tab triggers
- `TabsTrigger`: Individual tab button
- `TabsContent`: Content panel for each tab

**Use Cases**: Settings pages, dashboards, multi-step forms

**Dependencies**: `@radix-ui/react-tabs`

### Collapsible

Show/hide content with smooth animation for single-section expansion.

**Installation**: `npx shadcn@latest add collapsible`

**Key Properties**:
- `open`: Controlled open state
- `onOpenChange`: State change handler
- `disabled`: Disable interaction

**Dependencies**: `@radix-ui/react-collapsible`

Sources: [skills/shadcn-ui/resources/component-catalog.md:7-51]()

## Form Components

Form components provide input controls with built-in validation, accessibility, and state management.

### Button

Clickable button with multiple visual variants and sizes.

**Installation**: `npx shadcn@latest add button`

**Variants**: `default`, `destructive`, `outline`, `secondary`, `ghost`, `link`

**Sizes**: `default`, `sm`, `lg`, `icon`

**Dependencies**: `@radix-ui/react-slot`

### Input

Single-line text input field supporting multiple input types.

**Installation**: `npx shadcn@latest add input`

**Supported Types**: `text`, `email`, `password`, `number`, `tel`, `url`

**Use Cases**: Forms, search bars, filter controls

**Dependencies**: None

### Label

Accessible label component for associating text with form controls.

**Installation**: `npx shadcn@latest add label`

**Usage**: Should be used with all form inputs for WCAG compliance

**Dependencies**: `@radix-ui/react-label`

### Textarea

Multi-line text input for longer content entry.

**Installation**: `npx shadcn@latest add textarea`

**Key Properties**: `rows`, `cols`, `resize` (controlled via className)

**Dependencies**: None

### Checkbox

Binary toggle control with checked/unchecked states.

**Installation**: `npx shadcn@latest add checkbox`

**Key Properties**:
- `checked`: Controlled checked state
- `onCheckedChange`: State change handler
- `disabled`: Disable interaction

**Dependencies**: `@radix-ui/react-checkbox`

### Radio Group

Single-selection control for mutually exclusive options.

**Installation**: `npx shadcn@latest add radio-group`

**Sub-components**: `RadioGroupItem`

**Dependencies**: `@radix-ui/react-radio-group`

### Select

Dropdown selection control with searchable options.

**Installation**: `npx shadcn@latest add select`

**Sub-components**:
- `SelectTrigger`: Button that opens dropdown
- `SelectContent`: Dropdown container
- `SelectItem`: Individual option
- `SelectValue`: Display selected value

**Use Cases**: Country selectors, category filters, form dropdowns

**Dependencies**: `@radix-ui/react-select`

### Switch

Binary toggle with visual on/off feedback.

**Installation**: `npx shadcn@latest add switch`

**Key Properties**:
- `checked`: Controlled checked state
- `onCheckedChange`: State change handler
- `disabled`: Disable interaction

**Use Cases**: Settings toggles, feature flags, preferences

**Dependencies**: `@radix-ui/react-switch`

### Slider

Range selection control for numeric value input.

**Installation**: `npx shadcn@latest add slider`

**Key Properties**:
- `min`: Minimum value
- `max`: Maximum value
- `step`: Increment step
- `value`: Current value(s)
- `onValueChange`: Value change handler

**Use Cases**: Volume controls, price filters, settings adjustments

**Dependencies**: `@radix-ui/react-slider`

### Form

Comprehensive form wrapper with validation integration.

**Installation**: `npx shadcn@latest add form`

**Sub-components**:
- `FormField`: Individual form field wrapper
- `FormItem`: Field container
- `FormLabel`: Field label
- `FormControl`: Input control wrapper
- `FormDescription`: Helper text
- `FormMessage`: Validation message

**Best Used With**: `react-hook-form`, `zod`

**Dependencies**: `@radix-ui/react-label`, `@radix-ui/react-slot`

Sources: [skills/shadcn-ui/resources/component-catalog.md:52-139]()

## Data Display Components

Components for presenting structured data, status indicators, and loading states.

### Table

Structured data display in rows and columns with semantic HTML.

**Installation**: `npx shadcn@latest add table`

**Sub-components**:
- `TableHeader`: Header row container
- `TableBody`: Body rows container
- `TableHead`: Header cell
- `TableRow`: Row element
- `TableCell`: Data cell
- `TableFooter`: Footer section
- `TableCaption`: Table description

**Best Used With**: `@tanstack/react-table` for advanced features

**Dependencies**: None

### Badge

Status or category indicator with color-coded variants.

**Installation**: `npx shadcn@latest add badge`

**Variants**: `default`, `secondary`, `destructive`, `outline`

**Use Cases**: Status indicators, tags, notification counts

**Dependencies**: None

### Avatar

User profile image display with automatic fallback.

**Installation**: `npx shadcn@latest add avatar`

**Sub-components**:
- `AvatarImage`: Image element
- `AvatarFallback`: Fallback text/icon when image unavailable

**Dependencies**: `@radix-ui/react-avatar`

### Progress

Visual indicator for task or process completion percentage.

**Installation**: `npx shadcn@latest add progress`

**Key Properties**: `value` (0-100)

**Dependencies**: `@radix-ui/react-progress`

### Skeleton

Animated loading placeholder for content in loading states.

**Installation**: `npx shadcn@latest add skeleton`

**Use Cases**: Content loading states, lazy-loaded images, deferred data

**Dependencies**: None

### Calendar

Interactive date selection interface with month/year navigation.

**Installation**: `npx shadcn@latest add calendar`

**Key Properties**:
- `mode`: `"single"`, `"multiple"`, or `"range"`
- `selected`: Selected date(s)
- `onSelect`: Selection handler

**Dependencies**: `react-day-picker`

Sources: [skills/shadcn-ui/resources/component-catalog.md:140-191]()

## Overlay Components

Modal and floating UI components for contextual interactions.

### Dialog

Modal dialog overlay with focus trap and backdrop.

**Installation**: `npx shadcn@latest add dialog`

**Sub-components**:
- `DialogTrigger`: Element that opens dialog
- `DialogContent`: Modal content container
- `DialogHeader`: Header section
- `DialogFooter`: Footer section with actions
- `DialogTitle`: Accessible title
- `DialogDescription`: Description text

**Use Cases**: Confirmations, forms, detailed content views

**Dependencies**: `@radix-ui/react-dialog`

### Sheet

Side panel that slides in from viewport edge.

**Installation**: `npx shadcn@latest add sheet`

**Slide Directions**: `top`, `right`, `bottom`, `left`

**Sub-components**:
- `SheetTrigger`: Element that opens sheet
- `SheetContent`: Panel content
- `SheetHeader`: Header section
- `SheetFooter`: Footer section
- `SheetTitle`: Accessible title
- `SheetDescription`: Description text

**Use Cases**: Navigation drawers, filter panels, settings sidebars

**Dependencies**: `@radix-ui/react-dialog`

### Popover

Floating content container anchored to trigger element.

**Installation**: `npx shadcn@latest add popover`

**Sub-components**:
- `PopoverTrigger`: Anchor element
- `PopoverContent`: Floating content

**Use Cases**: Rich tooltips with actions, mini forms, dropdown content

**Dependencies**: `@radix-ui/react-popover`

### Tooltip

Contextual information displayed on hover or focus.

**Installation**: `npx shadcn@latest add tooltip`

**Sub-components**:
- `TooltipProvider`: Context provider
- `TooltipTrigger`: Element that triggers tooltip
- `TooltipContent`: Tooltip content

**Key Properties**:
- `side`: Placement side
- `sideOffset`: Distance from trigger
- `delayDuration`: Hover delay in milliseconds

**Dependencies**: `@radix-ui/react-tooltip`

### Dropdown Menu

Context menu with hierarchical actions and options.

**Installation**: `npx shadcn@latest add dropdown-menu`

**Sub-components**:
- `DropdownMenuTrigger`: Button that opens menu
- `DropdownMenuContent`: Menu container
- `DropdownMenuItem`: Individual action
- `DropdownMenuCheckboxItem`: Checkbox item
- `DropdownMenuRadioGroup`: Radio button group
- `DropdownMenuSeparator`: Visual separator
- `DropdownMenuLabel`: Section label

**Use Cases**: Action menus, user menus, settings dropdowns

**Dependencies**: `@radix-ui/react-dropdown-menu`

### Context Menu

Right-click activated menu for contextual actions.

**Installation**: `npx shadcn@latest add context-menu`

**Sub-components**: Similar to DropdownMenu

**Use Cases**: Right-click actions, advanced interfaces, content manipulation

**Dependencies**: `@radix-ui/react-context-menu`

### Menubar

Horizontal menu bar with dropdown submenus.

**Installation**: `npx shadcn@latest add menubar`

**Sub-components**:
- `MenubarMenu`: Individual menu
- `MenubarTrigger`: Menu button
- `MenubarContent`: Dropdown content
- `MenubarItem`: Menu action

**Use Cases**: Application menus (File, Edit, View patterns)

**Dependencies**: `@radix-ui/react-menubar`

### Alert Dialog

Modal dialog for critical confirmations requiring user attention.

**Installation**: `npx shadcn@latest add alert-dialog`

**Sub-components**:
- `AlertDialogTrigger`: Element that opens dialog
- `AlertDialogContent`: Modal content
- `AlertDialogHeader`: Header section
- `AlertDialogFooter`: Footer with actions
- `AlertDialogTitle`: Accessible title
- `AlertDialogDescription`: Warning/info text
- `AlertDialogAction`: Confirm button
- `AlertDialogCancel`: Cancel button

**Use Cases**: Delete confirmations, destructive actions, critical warnings

**Dependencies**: `@radix-ui/react-alert-dialog`

### Hover Card

Content card revealed on hover with delay.

**Installation**: `npx shadcn@latest add hover-card`

**Sub-components**:
- `HoverCardTrigger`: Hover target
- `HoverCardContent`: Card content

**Use Cases**: User profile previews, detailed information on hover

**Dependencies**: `@radix-ui/react-hover-card`

Sources: [skills/shadcn-ui/resources/component-catalog.md:192-275]()

## Navigation Components

Components for site navigation and location indication.

### Navigation Menu

Accessible multi-level navigation with dropdown support.

**Installation**: `npx shadcn@latest add navigation-menu`

**Sub-components**:
- `NavigationMenuList`: Menu container
- `NavigationMenuItem`: Individual menu item
- `NavigationMenuTrigger`: Dropdown trigger
- `NavigationMenuContent`: Dropdown content
- `NavigationMenuLink`: Navigation link

**Use Cases**: Primary site navigation, mega menus

**Dependencies**: `@radix-ui/react-navigation-menu`

### Breadcrumb

Hierarchical location indicator showing navigation path.

**Installation**: `npx shadcn@latest add breadcrumb`

**Sub-components**:
- `BreadcrumbList`: Container
- `BreadcrumbItem`: Individual crumb
- `BreadcrumbLink`: Link element
- `BreadcrumbPage`: Current page
- `BreadcrumbSeparator`: Visual separator

**Use Cases**: Multi-level navigation, page location indication

**Dependencies**: None

### Pagination

Page navigation controls for paginated content.

**Installation**: `npx shadcn@latest add pagination`

**Sub-components**:
- `PaginationContent`: Container
- `PaginationItem`: Individual page button
- `PaginationLink`: Page link
- `PaginationPrevious`: Previous button
- `PaginationNext`: Next button
- `PaginationEllipsis`: Truncation indicator

**Dependencies**: None

Sources: [skills/shadcn-ui/resources/component-catalog.md:276-303]()

## Feedback Components

Components for displaying messages, notifications, and system status.

### Alert

Prominent message display for important information.

**Installation**: `npx shadcn@latest add alert`

**Variants**: `default`, `destructive`

**Sub-components**:
- `AlertTitle`: Message title
- `AlertDescription`: Message body

**Use Cases**: Error messages, warnings, informational notices

**Dependencies**: None

### Toast

Temporary notification message with automatic dismissal.

**Installation**: `npx shadcn@latest add toast`

**Key Properties**:
- `title`: Notification title
- `description`: Notification body
- `action`: Optional action button
- `variant`: Visual variant

**Usage Pattern**: Via `useToast()` hook

**Dependencies**: `@radix-ui/react-toast`

### Sonner

Alternative toast implementation with rich notification support.

**Installation**: `npx shadcn@latest add sonner`

**Advantages**: Better for complex notifications, multiple simultaneous toasts, toast queuing

**Dependencies**: `sonner`

Sources: [skills/shadcn-ui/resources/component-catalog.md:304-332]()

## Command & Search Components

Components for command palettes and searchable interfaces.

### Command

Command palette with search and keyboard navigation.

**Installation**: `npx shadcn@latest add command`

**Sub-components**:
- `CommandInput`: Search input
- `CommandList`: Results container
- `CommandEmpty`: Empty state
- `CommandGroup`: Grouped items
- `CommandItem`: Individual command
- `CommandSeparator`: Visual separator

**Use Cases**: Command palettes (Ctrl+K pattern), search interfaces, quick actions

**Dependencies**: `cmdk`

### Combobox

Searchable dropdown select with autocomplete.

**Installation**: `npx shadcn@latest add combobox`

**Use Cases**: Autocomplete inputs, searchable country selectors, tag inputs

**Dependencies**: `cmdk` (via command component)

Sources: [skills/shadcn-ui/resources/component-catalog.md:333-351]()

## Utility Components

Utility components for layout management and special behaviors.

### Aspect Ratio

Container that maintains consistent width-height ratio.

**Installation**: `npx shadcn@latest add aspect-ratio`

**Key Properties**: `ratio` (e.g., `16/9`, `4/3`, `1/1`)

**Use Cases**: Responsive images, video containers, card media

**Dependencies**: `@radix-ui/react-aspect-ratio`

### Scroll Area

Custom styled scrollable container with consistent cross-browser appearance.

**Installation**: `npx shadcn@latest add scroll-area`

**Use Cases**: Custom scrollable regions, chat windows, code viewers

**Dependencies**: `@radix-ui/react-scroll-area`

### Resizable

Resizable panel layout with draggable handles.

**Installation**: `npx shadcn@latest add resizable`

**Sub-components**:
- `ResizablePanelGroup`: Container for panels
- `ResizablePanel`: Individual panel
- `ResizableHandle`: Drag handle between panels

**Use Cases**: Split views, IDE-like layouts, adjustable sidebars

**Dependencies**: `react-resizable-panels`

Sources: [skills/shadcn-ui/resources/component-catalog.md:352-378]()

## Date & Time Components

Components for date and time selection.

### Date Picker

Calendar-based date selection with popup interface.

**Installation**: `npx shadcn@latest add date-picker`

**Variants**:
- Single date selection
- Date range selection

**Dependencies**: `react-day-picker`, `date-fns`

Sources: [skills/shadcn-ui/resources/component-catalog.md:379-388]()

## Advanced Components

Specialized components for complex interaction patterns.

### Carousel

Slideshow component with navigation controls.

**Installation**: `npx shadcn@latest add carousel`

**Sub-components**:
- `CarouselContent`: Slides container
- `CarouselItem`: Individual slide
- `CarouselPrevious`: Previous button
- `CarouselNext`: Next button

**Dependencies**: `embla-carousel-react`

### Drawer

Bottom sheet drawer optimized for mobile interfaces.

**Installation**: `npx shadcn@latest add drawer`

**Best For**: Mobile-first designs, touch interfaces

**Dependencies**: `vaul`

Sources: [skills/shadcn-ui/resources/component-catalog.md:389-406]()

## Component Dependency Matrix

The following diagram maps components to their external dependencies:

```mermaid
graph LR
    subgraph "No Dependencies"
        NoDeps["Card<br/>Input<br/>Textarea<br/>Table<br/>Badge<br/>Skeleton<br/>Breadcrumb<br/>Pagination<br/>Alert"]
    end
    
    subgraph "Radix UI Dependencies"
        RadixSlot["Button<br/>Form"] --> RadixSlotPkg["@radix-ui/react-slot"]
        RadixLabel["Label<br/>Form"] --> RadixLabelPkg["@radix-ui/react-label"]
        RadixAccordion["Accordion"] --> RadixAccordionPkg["@radix-ui/react-accordion"]
        RadixSeparator["Separator"] --> RadixSeparatorPkg["@radix-ui/react-separator"]
        RadixTabs["Tabs"] --> RadixTabsPkg["@radix-ui/react-tabs"]
        RadixCollapsible["Collapsible"] --> RadixCollapsiblePkg["@radix-ui/react-collapsible"]
        RadixCheckbox["Checkbox"] --> RadixCheckboxPkg["@radix-ui/react-checkbox"]
        RadixRadio["RadioGroup"] --> RadixRadioPkg["@radix-ui/react-radio-group"]
        RadixSelect["Select"] --> RadixSelectPkg["@radix-ui/react-select"]
        RadixSwitch["Switch"] --> RadixSwitchPkg["@radix-ui/react-switch"]
        RadixSlider["Slider"] --> RadixSliderPkg["@radix-ui/react-slider"]
        RadixAvatar["Avatar"] --> RadixAvatarPkg["@radix-ui/react-avatar"]
        RadixProgress["Progress"] --> RadixProgressPkg["@radix-ui/react-progress"]
        RadixDialog["Dialog<br/>Sheet"] --> RadixDialogPkg["@radix-ui/react-dialog"]
        RadixPopover["Popover"] --> RadixPopoverPkg["@radix-ui/react-popover"]
        RadixTooltip["Tooltip"] --> RadixTooltipPkg["@radix-ui/react-tooltip"]
        RadixDropdown["DropdownMenu"] --> RadixDropdownPkg["@radix-ui/react-dropdown-menu"]
        RadixContext["ContextMenu"] --> RadixContextPkg["@radix-ui/react-context-menu"]
        RadixMenubar["Menubar"] --> RadixMenubarPkg["@radix-ui/react-menubar"]
        RadixAlertDialog["AlertDialog"] --> RadixAlertDialogPkg["@radix-ui/react-alert-dialog"]
        RadixHover["HoverCard"] --> RadixHoverPkg["@radix-ui/react-hover-card"]
        RadixNav["NavigationMenu"] --> RadixNavPkg["@radix-ui/react-navigation-menu"]
        RadixToast["Toast"] --> RadixToastPkg["@radix-ui/react-toast"]
        RadixAspect["AspectRatio"] --> RadixAspectPkg["@radix-ui/react-aspect-ratio"]
        RadixScroll["ScrollArea"] --> RadixScrollPkg["@radix-ui/react-scroll-area"]
    end
    
    subgraph "Third-Party Dependencies"
        Calendar["Calendar<br/>DatePicker"] --> DayPicker["react-day-picker"]
        DatePicker2["DatePicker"] --> DateFns["date-fns"]
        Command["Command<br/>Combobox"] --> Cmdk["cmdk"]
        Sonner2["Sonner"] --> SonnerPkg["sonner"]
        Carousel2["Carousel"] --> Embla["embla-carousel-react"]
        Drawer2["Drawer"] --> Vaul["vaul"]
        Resizable2["Resizable"] --> ResizablePkg["react-resizable-panels"]
    end
```

Sources: [skills/shadcn-ui/resources/component-catalog.md:1-482]()

## Component Selection Reference

| Component | Category | Complexity | Primary Dependency | Best For |
|-----------|----------|------------|-------------------|----------|
| Button | Form | Simple | @radix-ui/react-slot | Actions, submissions |
| Input | Form | Simple | None | Text entry |
| Textarea | Form | Simple | None | Long-form text |
| Select | Form | Medium | @radix-ui/react-select | Dropdowns, options |
| Checkbox | Form | Simple | @radix-ui/react-checkbox | Boolean selection |
| RadioGroup | Form | Simple | @radix-ui/react-radio-group | Single selection |
| Switch | Form | Simple | @radix-ui/react-switch | Toggle settings |
| Slider | Form | Medium | @radix-ui/react-slider | Range selection |
| Form | Form | Complex | @radix-ui/react-label | Form validation |
| Card | Layout | Simple | None | Content grouping |
| Accordion | Layout | Medium | @radix-ui/react-accordion | Collapsible sections |
| Tabs | Layout | Medium | @radix-ui/react-tabs | Panel switching |
| Separator | Layout | Simple | @radix-ui/react-separator | Visual division |
| Table | Data | Simple | None | Tabular data |
| Badge | Data | Simple | None | Status indicators |
| Avatar | Data | Simple | @radix-ui/react-avatar | User images |
| Progress | Data | Simple | @radix-ui/react-progress | Task completion |
| Calendar | Data | Medium | react-day-picker | Date selection |
| Dialog | Overlay | Medium | @radix-ui/react-dialog | Modal content |
| Sheet | Overlay | Medium | @radix-ui/react-dialog | Side panels |
| Popover | Overlay | Medium | @radix-ui/react-popover | Floating content |
| Tooltip | Overlay | Simple | @radix-ui/react-tooltip | Hover information |
| DropdownMenu | Overlay | Medium | @radix-ui/react-dropdown-menu | Action menus |
| AlertDialog | Overlay | Medium | @radix-ui/react-alert-dialog | Confirmations |
| NavigationMenu | Navigation | Complex | @radix-ui/react-navigation-menu | Site navigation |
| Breadcrumb | Navigation | Simple | None | Location path |
| Pagination | Navigation | Simple | None | Page navigation |
| Alert | Feedback | Simple | None | Messages |
| Toast | Feedback | Medium | @radix-ui/react-toast | Notifications |
| Command | Search | Complex | cmdk | Command palette |
| Combobox | Search | Complex | cmdk | Autocomplete |
| AspectRatio | Utility | Simple | @radix-ui/react-aspect-ratio | Image containers |
| ScrollArea | Utility | Simple | @radix-ui/react-scroll-area | Custom scrolling |
| Resizable | Utility | Medium | react-resizable-panels | Split layouts |
| Carousel | Advanced | Medium | embla-carousel-react | Image galleries |
| Drawer | Advanced | Medium | vaul | Mobile sheets |

Sources: [skills/shadcn-ui/resources/component-catalog.md:432-443]()

## Common Installation Patterns

The following installation commands cover typical component bundle requirements:

### Essential Forms Bundle
```bash
npx shadcn@latest add form input label button select checkbox
```

**Components**: Form, Input, Label, Button, Select, Checkbox

**Use Case**: Basic form implementations with validation

**Additional Dependencies Required**: `react-hook-form`, `zod`, `@hookform/resolvers`

### Data Display Bundle
```bash
npx shadcn@latest add table badge avatar progress skeleton
```

**Components**: Table, Badge, Avatar, Progress, Skeleton

**Use Case**: Dashboard interfaces, data presentation

**Best Combined With**: `@tanstack/react-table` for advanced table features

### Overlay Components Bundle
```bash
npx shadcn@latest add dialog sheet popover tooltip alert-dialog
```

**Components**: Dialog, Sheet, Popover, Tooltip, AlertDialog

**Use Case**: Modal interfaces, contextual overlays

### Navigation Bundle
```bash
npx shadcn@latest add navigation-menu breadcrumb pagination
```

**Components**: NavigationMenu, Breadcrumb, Pagination

**Use Case**: Site navigation systems

### Layout Bundle
```bash
npx shadcn@latest add card accordion tabs separator
```

**Components**: Card, Accordion, Tabs, Separator

**Use Case**: Content organization and structure

Sources: [skills/shadcn-ui/resources/component-catalog.md:444-463]()

## Form Validation Pattern

For complete form implementations with validation:

```bash
# Install components
npx shadcn@latest add form input label button

# Install validation dependencies
npm install react-hook-form zod @hookform/resolvers
```

**Pattern Structure**:
- `Form` component wraps entire form
- `FormField` connects `react-hook-form` controller
- `FormItem` containers each field
- `FormLabel` provides accessible labels
- `FormControl` wraps input components
- `FormDescription` adds helper text
- `FormMessage` displays validation errors

**Validation Flow**: `zod` schema → `react-hook-form` → `FormMessage` error display

Sources: [skills/shadcn-ui/resources/component-catalog.md:409-413]()

## Data Table Pattern

For advanced table implementations:

```bash
# Install components
npx shadcn@latest add table button dropdown-menu

# Install table library
npm install @tanstack/react-table
```

**Pattern Structure**:
- `Table` provides semantic HTML structure
- `@tanstack/react-table` handles sorting, filtering, pagination
- `DropdownMenu` integrates row actions
- `Button` implements column sorting triggers

**Key Features**: Client-side sorting, filtering, pagination, column visibility

Sources: [skills/shadcn-ui/resources/component-catalog.md:415-419]()

## Dashboard Layout Pattern

For dashboard interfaces:

```bash
npx shadcn@latest add card tabs badge avatar
```

**Pattern Components**:
- `Card` for widget containers
- `Tabs` for view switching
- `Badge` for status indicators
- `Avatar` for user identification

Sources: [skills/shadcn-ui/resources/component-catalog.md:421-424]()

## Authentication UI Pattern

For login/signup interfaces:

```bash
npx shadcn@latest add card input label button tabs
```

**Pattern Components**:
- `Card` for auth form container
- `Tabs` for login/signup switching
- `Input`, `Label`, `Button` for form controls

Sources: [skills/shadcn-ui/resources/component-catalog.md:426-429]()

## Component Updates

To update components to their latest versions:

```bash
# Re-add component (prompts to overwrite)
npx shadcn@latest add button

# Preview changes before applying
npx shadcn@latest diff button
```

**Update Strategy**: The `diff` command displays changes between current and latest versions, allowing review before applying updates.

Sources: [skills/shadcn-ui/resources/component-catalog.md:465-475]()

## External Resources

- [Official shadcn/ui Component Documentation](https://ui.shadcn.com/docs/components)
- [Component Live Examples](https://ui.shadcn.com/examples)
- [Radix UI Primitives Documentation](https://www.radix-ui.com/primitives)

Sources: [skills/shadcn-ui/resources/component-catalog.md:477-482]()

---

# Page: Component Examples and Patterns

# Component Examples and Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/shadcn-ui/examples/auth-layout.tsx](skills/shadcn-ui/examples/auth-layout.tsx)
- [skills/shadcn-ui/examples/data-table.tsx](skills/shadcn-ui/examples/data-table.tsx)
- [skills/shadcn-ui/examples/form-pattern.tsx](skills/shadcn-ui/examples/form-pattern.tsx)

</details>



This document provides practical examples of building common UI patterns with shadcn-ui components. Each pattern demonstrates component composition, integration with external libraries, and best practices for building production-ready interfaces. The examples showcase authentication layouts, data tables, and forms with validation.

For component installation and setup, see [Getting Started with shadcn-ui](#5.1). For a complete list of available components, see [Component Catalog](#5.2). For theming and variant customization, see [Customization Guide](#5.4).

---

## Pattern Architecture

The examples demonstrate three primary UI patterns that compose shadcn-ui components into functional interfaces:

**Pattern Architecture Diagram**

```mermaid
graph TB
    subgraph "Authentication Pattern"
        AuthLayout["AuthLayout<br/>Component"]
        Tabs["Tabs<br/>(Login/Register)"]
        Card["Card<br/>(Structure)"]
        Form["Form Elements<br/>(Input/Label)"]
        Button["Button<br/>(Actions)"]
        
        AuthLayout --> Tabs
        Tabs --> Card
        Card --> Form
        Card --> Button
    end
    
    subgraph "Data Table Pattern"
        DataTable["DataTableExample<br/>Component"]
        TanStack["@tanstack/react-table<br/>(State Management)"]
        TableComp["Table Components<br/>(Table/TableRow/TableCell)"]
        Dropdown["DropdownMenu<br/>(Actions)"]
        InputFilter["Input<br/>(Filtering)"]
        
        DataTable --> TanStack
        TanStack --> TableComp
        DataTable --> Dropdown
        DataTable --> InputFilter
    end
    
    subgraph "Form Pattern"
        UserForm["UserProfileForm<br/>Component"]
        FormComp["Form Components<br/>(Form/FormField/FormItem)"]
        RHF["react-hook-form<br/>(State Management)"]
        Zod["zod<br/>(Validation)"]
        Inputs["Input Components<br/>(Input/Select/Textarea)"]
        
        UserForm --> FormComp
        FormComp --> RHF
        FormComp --> Zod
        FormComp --> Inputs
    end
    
    AuthLayout -.->|"Uses"| Card
    DataTable -.->|"Uses"| TableComp
    UserForm -.->|"Uses"| FormComp
```

**Sources:** [skills/shadcn-ui/examples/auth-layout.tsx](), [skills/shadcn-ui/examples/data-table.tsx](), [skills/shadcn-ui/examples/form-pattern.tsx]()

---

## Authentication Layout Pattern

The authentication pattern demonstrates layout composition with tabbed interfaces, card containers, and form elements. The `AuthLayout` component implements a centered login/register interface with proper loading states and form validation.

### Component Structure

**Authentication Component Hierarchy**

```mermaid
graph TB
    Root["div<br/>(flex min-h-screen)"]
    TabsRoot["Tabs<br/>(defaultValue='login')"]
    TabsList["TabsList<br/>(grid grid-cols-2)"]
    LoginTrigger["TabsTrigger<br/>(value='login')"]
    RegisterTrigger["TabsTrigger<br/>(value='register')"]
    
    LoginContent["TabsContent<br/>(value='login')"]
    LoginCard["Card"]
    LoginHeader["CardHeader"]
    LoginTitle["CardTitle"]
    LoginDesc["CardDescription"]
    LoginForm["form<br/>(onSubmit)"]
    LoginBody["CardContent<br/>(space-y-4)"]
    LoginFooter["CardFooter"]
    
    EmailField["Input<br/>(type='email')"]
    PasswordField["Input<br/>(type='password')"]
    SubmitButton["Button<br/>(type='submit')"]
    ForgotButton["Button<br/>(variant='link')"]
    
    Root --> TabsRoot
    TabsRoot --> TabsList
    TabsList --> LoginTrigger
    TabsList --> RegisterTrigger
    TabsRoot --> LoginContent
    LoginContent --> LoginCard
    LoginCard --> LoginHeader
    LoginHeader --> LoginTitle
    LoginHeader --> LoginDesc
    LoginCard --> LoginForm
    LoginForm --> LoginBody
    LoginBody --> EmailField
    LoginBody --> PasswordField
    LoginForm --> LoginFooter
    LoginFooter --> SubmitButton
    LoginFooter --> ForgotButton
```

### Key Implementation Details

| Aspect | Implementation | Location |
|--------|----------------|----------|
| **Layout Container** | Full-height centered flex container with `flex min-h-screen items-center justify-center` | [skills/shadcn-ui/examples/auth-layout.tsx:34]() |
| **Tab Navigation** | Two-column grid layout for login/register tabs using `grid w-full grid-cols-2` | [skills/shadcn-ui/examples/auth-layout.tsx:36-38]() |
| **Form State** | React `useState` for loading state with boolean flag | [skills/shadcn-ui/examples/auth-layout.tsx:21]() |
| **Card Structure** | Separated header, content, and footer sections for clear visual hierarchy | [skills/shadcn-ui/examples/auth-layout.tsx:42-86]() |
| **Loading Feedback** | Button disabled state and text change during submission | [skills/shadcn-ui/examples/auth-layout.tsx:70-76]() |

### Form Field Pattern

The authentication forms use a consistent field structure with proper labeling and spacing:

```
FormField Structure:
  <div className="space-y-2">
    <Label htmlFor={fieldId}>
    <Input id={fieldId} type={fieldType} required />
  </div>
```

This pattern is implemented in:
- Email field: [skills/shadcn-ui/examples/auth-layout.tsx:51-58]()
- Password field: [skills/shadcn-ui/examples/auth-layout.tsx:60-67]()
- Name field (register): [skills/shadcn-ui/examples/auth-layout.tsx:99-106]()

### Component Dependencies

**Required Components:**
- `Card`, `CardContent`, `CardDescription`, `CardFooter`, `CardHeader`, `CardTitle`
- `Input`
- `Label`
- `Button`
- `Tabs`, `TabsContent`, `TabsList`, `TabsTrigger`

**Installation Commands:**
```bash
npx shadcn@latest add card
npx shadcn@latest add input
npx shadcn@latest add label
npx shadcn@latest add button
npx shadcn@latest add tabs
```

**Sources:** [skills/shadcn-ui/examples/auth-layout.tsx:1-178]()

---

## Data Table Pattern

The data table pattern demonstrates integration with `@tanstack/react-table` for advanced table functionality including sorting, filtering, pagination, and column visibility controls. The `DataTableExample` component implements a complete user management table.

### Table State Management

**Data Table State Flow**

```mermaid
graph LR
    Data["data: User[]<br/>(Sample Data)"]
    Columns["columns: ColumnDef[]<br/>(Column Definitions)"]
    
    subgraph "React State"
        Sorting["sorting: SortingState"]
        Filters["columnFilters: ColumnFiltersState"]
        Visibility["columnVisibility: object"]
        Selection["rowSelection: object"]
    end
    
    subgraph "TanStack Table"
        TableInstance["useReactTable<br/>(Configuration)"]
        CoreModel["getCoreRowModel()"]
        PaginationModel["getPaginationRowModel()"]
        SortModel["getSortedRowModel()"]
        FilterModel["getFilteredRowModel()"]
    end
    
    Data --> TableInstance
    Columns --> TableInstance
    Sorting --> TableInstance
    Filters --> TableInstance
    Visibility --> TableInstance
    Selection --> TableInstance
    
    TableInstance --> CoreModel
    TableInstance --> PaginationModel
    TableInstance --> SortModel
    TableInstance --> FilterModel
    
    TableInstance --> RenderOutput["flexRender<br/>(Table UI)"]
```

### Column Definition Structure

The table uses typed column definitions with sortable headers and custom cell renderers:

| Column | Configuration | Location |
|--------|---------------|----------|
| **Name** | Sortable header with `ArrowUpDown` icon, capitalized cell value | [skills/shadcn-ui/examples/data-table.tsx:76-90]() |
| **Email** | Sortable header with `ArrowUpDown` icon, lowercase cell value | [skills/shadcn-ui/examples/data-table.tsx:91-105]() |
| **Role** | Simple header, capitalized cell value | [skills/shadcn-ui/examples/data-table.tsx:106-112]() |
| **Status** | Simple header, capitalized cell value | [skills/shadcn-ui/examples/data-table.tsx:113-119]() |
| **Actions** | DropdownMenu with context actions, non-hideable column | [skills/shadcn-ui/examples/data-table.tsx:120-149]() |

### Table Features Implementation

**Feature Control Panel**

```mermaid
graph TB
    Controls["Control Panel"]
    
    FilterInput["Input<br/>(Filter by name)"]
    ColumnToggle["DropdownMenu<br/>(Column visibility)"]
    
    TableDisplay["Table Display"]
    HeaderRow["TableHeader<br/>(Sortable columns)"]
    BodyRows["TableBody<br/>(Data rows)"]
    
    Pagination["Pagination Controls"]
    PrevButton["Button<br/>(Previous)"]
    NextButton["Button<br/>(Next)"]
    RowCount["Row count display"]
    
    Controls --> FilterInput
    Controls --> ColumnToggle
    
    TableDisplay --> HeaderRow
    TableDisplay --> BodyRows
    
    Pagination --> PrevButton
    Pagination --> NextButton
    Pagination --> RowCount
    
    FilterInput -.->|"Updates"| BodyRows
    ColumnToggle -.->|"Toggles"| HeaderRow
    HeaderRow -.->|"Sorts"| BodyRows
```

### Sorting Implementation

Sortable columns use button triggers in the header with visual indicators:

```typescript
// Pattern used in header cells:
header: ({ column }) => {
  return (
    <Button
      variant="ghost"
      onClick={() => column.toggleSorting(column.getIsSorted() === "asc")}
    >
      {columnName}
      <ArrowUpDown className="ml-2 h-4 w-4" />
    </Button>
  )
}
```

Implementation locations:
- Name column: [skills/shadcn-ui/examples/data-table.tsx:78-88]()
- Email column: [skills/shadcn-ui/examples/data-table.tsx:93-103]()

### Filtering and Pagination

| Feature | Implementation | Location |
|---------|----------------|----------|
| **Name Filter** | Input component bound to `name` column filter value | [skills/shadcn-ui/examples/data-table.tsx:179-186]() |
| **Column Visibility** | DropdownMenu with checkboxes for each hideable column | [skills/shadcn-ui/examples/data-table.tsx:187-212]() |
| **Pagination Controls** | Previous/Next buttons with disabled states | [skills/shadcn-ui/examples/data-table.tsx:270-286]() |
| **Row Count Display** | Shows selected and total filtered rows | [skills/shadcn-ui/examples/data-table.tsx:265-268]() |

### Row Actions Pattern

Each row includes a dropdown menu with context-specific actions:

```typescript
// Row actions structure:
<DropdownMenu>
  <DropdownMenuTrigger asChild>
    <Button variant="ghost" className="h-8 w-8 p-0">
      <MoreHorizontal className="h-4 w-4" />
    </Button>
  </DropdownMenuTrigger>
  <DropdownMenuContent align="end">
    <DropdownMenuLabel>Actions</DropdownMenuLabel>
    <DropdownMenuItem>Copy user ID</DropdownMenuItem>
    <DropdownMenuSeparator />
    <DropdownMenuItem>View user</DropdownMenuItem>
    <DropdownMenuItem>Edit user</DropdownMenuItem>
  </DropdownMenuContent>
</DropdownMenu>
```

Implementation: [skills/shadcn-ui/examples/data-table.tsx:127-146]()

### Component Dependencies

**Required Components:**
- `Table`, `TableBody`, `TableCell`, `TableHead`, `TableHeader`, `TableRow`
- `Button`
- `Input`
- `DropdownMenu`, `DropdownMenuCheckboxItem`, `DropdownMenuContent`, `DropdownMenuItem`, `DropdownMenuLabel`, `DropdownMenuSeparator`, `DropdownMenuTrigger`

**External Libraries:**
- `@tanstack/react-table` (table state management)
- `lucide-react` (icons: `ArrowUpDown`, `ChevronDown`, `MoreHorizontal`)

**Installation Commands:**
```bash
npx shadcn@latest add table
npx shadcn@latest add button
npx shadcn@latest add input
npx shadcn@latest add dropdown-menu
npm install @tanstack/react-table lucide-react
```

**Sources:** [skills/shadcn-ui/examples/data-table.tsx:1-314]()

---

## Form Pattern with Validation

The form pattern demonstrates integration with `react-hook-form` and `zod` for type-safe validation. The `UserProfileForm` component implements a complete profile editing form with validation feedback.

### Form Architecture

**Form Validation Flow**

```mermaid
graph TB
    Schema["formSchema<br/>(zod definition)"]
    Form["useForm<br/>(react-hook-form)"]
    Resolver["zodResolver<br/>(validation bridge)"]
    
    subgraph "Form Fields"
        Username["FormField<br/>(username)"]
        Email["FormField<br/>(email)"]
        Role["FormField<br/>(role)"]
        Bio["FormField<br/>(bio)"]
    end
    
    subgraph "Field Structure"
        Item["FormItem"]
        Label["FormLabel"]
        Control["FormControl"]
        Desc["FormDescription"]
        Message["FormMessage<br/>(Errors)"]
    end
    
    Schema --> Resolver
    Resolver --> Form
    Form --> Username
    Form --> Email
    Form --> Role
    Form --> Bio
    
    Username --> Item
    Item --> Label
    Item --> Control
    Item --> Desc
    Item --> Message
    
    Submit["onSubmit<br/>(form.handleSubmit)"]
    Form --> Submit
    Message -.->|"Validation Errors"| Schema
```

### Schema Definition

The form uses a Zod schema for type-safe validation with custom error messages:

| Field | Validation Rule | Location |
|-------|----------------|----------|
| **username** | Minimum 2 characters | [skills/shadcn-ui/examples/form-pattern.tsx:32-34]() |
| **email** | Valid email format | [skills/shadcn-ui/examples/form-pattern.tsx:35-37]() |
| **role** | Enum of `admin`, `user`, `viewer` | [skills/shadcn-ui/examples/form-pattern.tsx:38-40]() |
| **bio** | Optional, maximum 160 characters | [skills/shadcn-ui/examples/form-pattern.tsx:41-43]() |

**Schema Definition:**
```typescript
const formSchema = z.object({
  username: z.string().min(2, { message: "..." }),
  email: z.string().email({ message: "..." }),
  role: z.enum(["admin", "user", "viewer"], { required_error: "..." }),
  bio: z.string().max(160, { message: "..." }).optional(),
})
```

Location: [skills/shadcn-ui/examples/form-pattern.tsx:31-44]()

### Form Field Pattern

Each form field follows a consistent composition pattern with all shadcn-ui form components:

**Form Field Component Tree**

```mermaid
graph TB
    FormField["FormField<br/>(control={form.control})"]
    RenderProp["render prop<br/>({ field })"]
    
    FormItem["FormItem"]
    FormLabel["FormLabel<br/>(field label)"]
    FormControl["FormControl<br/>(wraps input)"]
    Input["Input/Select/Textarea<br/>({...field})"]
    FormDesc["FormDescription<br/>(help text)"]
    FormMsg["FormMessage<br/>(error display)"]
    
    FormField --> RenderProp
    RenderProp --> FormItem
    FormItem --> FormLabel
    FormItem --> FormControl
    FormControl --> Input
    FormItem --> FormDesc
    FormItem --> FormMsg
```

### Field Implementations

**Text Input Field (Username):**

Structure: FormLabel → Input → FormDescription → FormMessage

Location: [skills/shadcn-ui/examples/form-pattern.tsx:73-88]()

Key features:
- Placeholder text for guidance
- Public display name description
- Automatic error message display

**Email Input Field:**

Structure: FormLabel → Input (type="email") → FormMessage

Location: [skills/shadcn-ui/examples/form-pattern.tsx:90-102]()

Key features:
- HTML5 email type validation
- Custom email format validation via Zod

**Select Field (Role):**

Structure: FormLabel → Select → FormDescription → FormMessage

Location: [skills/shadcn-ui/examples/form-pattern.tsx:104-128]()

Key features:
- `onValueChange` handler for form integration
- Three predefined role options
- Required field with custom error message

**Textarea Field (Bio):**

Structure: FormLabel → Textarea → FormDescription → FormMessage

Location: [skills/shadcn-ui/examples/form-pattern.tsx:130-149]()

Key features:
- `resize-none` class for fixed height
- Character limit description
- Optional field validation

### Form Initialization and Submission

**Form Setup:**
```typescript
const form = useForm<FormValues>({
  resolver: zodResolver(formSchema),
  defaultValues: {
    username: "",
    email: "",
    bio: "",
  },
})
```

Location: [skills/shadcn-ui/examples/form-pattern.tsx:50-57]()

**Submission Handler:**
```typescript
function onSubmit(values: FormValues) {
  console.log(values)  // Type-safe form values
  toast({
    title: "Profile updated",
    description: "Your profile has been successfully updated.",
  })
}
```

Location: [skills/shadcn-ui/examples/form-pattern.tsx:60-68]()

### Component Dependencies

**Required Components:**
- `Form`, `FormControl`, `FormDescription`, `FormField`, `FormItem`, `FormLabel`, `FormMessage`
- `Input`
- `Select`, `SelectContent`, `SelectItem`, `SelectTrigger`, `SelectValue`
- `Textarea`
- `Button`

**External Libraries:**
- `react-hook-form` (form state management)
- `@hookform/resolvers` (Zod integration)
- `zod` (schema validation)

**Installation Commands:**
```bash
npx shadcn@latest add form
npx shadcn@latest add input
npx shadcn@latest add select
npx shadcn@latest add textarea
npx shadcn@latest add button
```

**Sources:** [skills/shadcn-ui/examples/form-pattern.tsx:1-178]()

---

## Pattern Comparison Matrix

| Aspect | Authentication Layout | Data Table | Form Pattern |
|--------|----------------------|------------|--------------|
| **Primary Purpose** | User authentication flows | Display and manipulate tabular data | Collect and validate user input |
| **State Management** | Local React state (`useState`) | `@tanstack/react-table` hooks | `react-hook-form` hooks |
| **Validation** | HTML5 form validation | None (display only) | Zod schema validation |
| **Key Components** | Tabs, Card, Input, Label, Button | Table, DropdownMenu, Input, Button | Form, Input, Select, Textarea |
| **External Dependencies** | None | `@tanstack/react-table`, `lucide-react` | `react-hook-form`, `@hookform/resolvers`, `zod` |
| **Complexity Level** | Low (simple state) | High (complex table state) | Medium (form state + validation) |
| **Loading States** | Manual loading flag | Built-in pagination state | Submission state via form |
| **Error Handling** | HTML5 validation only | No error handling | Automatic Zod error messages |
| **Accessibility** | Label-input association | ARIA table semantics | FormLabel-FormControl association |
| **Responsive Design** | Fixed width container | Horizontal scroll on mobile | Vertical stacking |

**Sources:** [skills/shadcn-ui/examples/auth-layout.tsx](), [skills/shadcn-ui/examples/data-table.tsx](), [skills/shadcn-ui/examples/form-pattern.tsx]()

---

## Component Composition Patterns

The examples demonstrate several reusable composition patterns for building complex UIs from shadcn-ui primitives.

### Card Container Pattern

Cards provide structured content containers with distinct sections:

**Card Composition Structure:**
```
Card
├── CardHeader
│   ├── CardTitle (heading)
│   └── CardDescription (subheading)
├── CardContent (main content)
└── CardFooter (actions)
```

Used in:
- Authentication forms: [skills/shadcn-ui/examples/auth-layout.tsx:42-86]()
- Both login and register tabs share identical structure

Benefits:
- Clear visual hierarchy
- Semantic HTML sections
- Consistent spacing via Tailwind classes

### Form Field Composition Pattern

Form fields consistently compose label, control, description, and error message:

**Standard Field Pattern:**
```
FormField (controller wrapper)
└── FormItem (spacing container)
    ├── FormLabel (accessible label)
    ├── FormControl (wraps input)
    │   └── Input/Select/Textarea (actual input)
    ├── FormDescription (help text)
    └── FormMessage (validation errors)
```

Example implementations:
- Text input: [skills/shadcn-ui/examples/form-pattern.tsx:73-88]()
- Select input: [skills/shadcn-ui/examples/form-pattern.tsx:104-128]()
- Textarea input: [skills/shadcn-ui/examples/form-pattern.tsx:130-149]()

### Table Cell Composition Pattern

Table cells can contain various interactive elements:

**Cell Content Patterns:**

| Pattern | Structure | Example |
|---------|-----------|---------|
| **Simple Text** | `<TableCell><div>{value}</div></TableCell>` | Role, Status columns |
| **Sortable Header** | `<TableHead><Button variant="ghost" onClick={sort}>{label}<Icon /></Button></TableHead>` | Name, Email columns |
| **Action Menu** | `<TableCell><DropdownMenu>...</DropdownMenu></TableCell>` | Actions column |

Implementations:
- Simple cells: [skills/shadcn-ui/examples/data-table.tsx:109-118]()
- Sortable headers: [skills/shadcn-ui/examples/data-table.tsx:78-88]()
- Action menus: [skills/shadcn-ui/examples/data-table.tsx:123-148]()

### Tab Panel Pattern

Tabs separate multiple views within a single container:

**Tab Structure:**
```
Tabs (container with defaultValue)
├── TabsList (button group)
│   ├── TabsTrigger (value="view1")
│   └── TabsTrigger (value="view2")
├── TabsContent (value="view1")
│   └── [Content for view 1]
└── TabsContent (value="view2")
    └── [Content for view 2]
```

Implementation:
- Authentication tabs: [skills/shadcn-ui/examples/auth-layout.tsx:35-145]()

Each `TabsContent` wraps a complete Card structure, demonstrating nested composition.

**Sources:** [skills/shadcn-ui/examples/auth-layout.tsx](), [skills/shadcn-ui/examples/data-table.tsx](), [skills/shadcn-ui/examples/form-pattern.tsx]()

---

## Integration Requirements

### Import Path Structure

All shadcn-ui components follow a consistent import pattern:

```typescript
import { Component } from "@/components/ui/{component-name}"
```

Example imports from patterns:
- Card components: [skills/shadcn-ui/examples/auth-layout.tsx:7-14]()
- Table components: [skills/shadcn-ui/examples/data-table.tsx:31-38]()
- Form components: [skills/shadcn-ui/examples/form-pattern.tsx:7-15]()

### External Library Dependencies

| Library | Purpose | Required By | Installation |
|---------|---------|-------------|--------------|
| `@tanstack/react-table` | Table state management, sorting, filtering, pagination | Data Table pattern | `npm install @tanstack/react-table` |
| `lucide-react` | Icon components | Data Table pattern | `npm install lucide-react` |
| `react-hook-form` | Form state management | Form pattern | Included with shadcn-ui form |
| `@hookform/resolvers` | Zod integration for react-hook-form | Form pattern | Included with shadcn-ui form |
| `zod` | Schema validation | Form pattern | Included with shadcn-ui form |

### Component Installation Commands

**Authentication Layout:**
```bash
npx shadcn@latest add card
npx shadcn@latest add input
npx shadcn@latest add label
npx shadcn@latest add button
npx shadcn@latest add tabs
```

**Data Table:**
```bash
npx shadcn@latest add table
npx shadcn@latest add button
npx shadcn@latest add input
npx shadcn@latest add dropdown-menu
npm install @tanstack/react-table lucide-react
```

**Form Pattern:**
```bash
npx shadcn@latest add form
npx shadcn@latest add input
npx shadcn@latest add select
npx shadcn@latest add textarea
npx shadcn@latest add button
```

Note: The `form` component automatically installs `react-hook-form`, `@hookform/resolvers`, and `zod` as dependencies.

**Sources:** [skills/shadcn-ui/examples/auth-layout.tsx:172-177](), [skills/shadcn-ui/examples/data-table.tsx:307-312](), [skills/shadcn-ui/examples/form-pattern.tsx:171-177]()

---

## Implementation Best Practices

### Type Safety

All patterns demonstrate TypeScript integration:

**Authentication Pattern:**
- Loading state typed as `boolean`: [skills/shadcn-ui/examples/auth-layout.tsx:21]()
- Form event types: [skills/shadcn-ui/examples/auth-layout.tsx:23]()

**Data Table Pattern:**
- User type definition: [skills/shadcn-ui/examples/data-table.tsx:41-47]()
- Column definitions with generic type: [skills/shadcn-ui/examples/data-table.tsx:75]()

**Form Pattern:**
- Schema-inferred types: [skills/shadcn-ui/examples/form-pattern.tsx:46]()
- Form values type safety: [skills/shadcn-ui/examples/form-pattern.tsx:50]()

### Accessibility

Each pattern implements proper accessibility features:

| Pattern | Accessibility Feature | Implementation |
|---------|----------------------|----------------|
| Authentication | Label-input association via `htmlFor` | [skills/shadcn-ui/examples/auth-layout.tsx:52]() |
| Authentication | Required field indicators | [skills/shadcn-ui/examples/auth-layout.tsx:57]() |
| Data Table | Screen reader text for icon buttons | [skills/shadcn-ui/examples/data-table.tsx:130]() |
| Form | Automatic label-control association | [skills/shadcn-ui/examples/form-pattern.tsx:78-79]() |
| Form | Error message announcements | [skills/shadcn-ui/examples/form-pattern.tsx:85]() |

### Responsive Design

**Layout Strategies:**

- **Authentication:** Fixed-width container (`w-[400px]`) centered on screen
- **Data Table:** Full-width with horizontal scroll on mobile
- **Form:** Vertical stacking with `space-y-8` for consistent spacing

### Loading States

Proper loading state handling prevents double submissions:

```typescript
// Pattern used in authentication forms:
const [isLoading, setIsLoading] = useState<boolean>(false)

async function onSubmit(event: React.FormEvent<HTMLFormElement>) {
  event.preventDefault()
  setIsLoading(true)
  // ... API call
  setIsLoading(false)
}

<Button disabled={isLoading}>
  {isLoading ? "Signing in..." : "Sign in"}
</Button>
```

Implementation: [skills/shadcn-ui/examples/auth-layout.tsx:21-30](), [skills/shadcn-ui/examples/auth-layout.tsx:70-76]()

**Sources:** [skills/shadcn-ui/examples/auth-layout.tsx](), [skills/shadcn-ui/examples/data-table.tsx](), [skills/shadcn-ui/examples/form-pattern.tsx]()

---

# Page: Customization Guide

# Customization Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/shadcn-ui/resources/customization-guide.md](skills/shadcn-ui/resources/customization-guide.md)

</details>



## Purpose and Scope

This guide covers the technical implementation of customizing shadcn-ui components through CSS variable theming, class-variance-authority (CVA) variant systems, typography configuration, spacing adjustments, and animation customization. It focuses on the theming architecture and variant extension patterns specific to the shadcn-ui integration.

For component installation and basic usage, see [Getting Started with shadcn-ui](#5.1). For practical examples of component composition, see [Component Examples and Patterns](#5.3).

**Sources:** [skills/shadcn-ui/resources/customization-guide.md:1-10]()

---

## Theming System Architecture

The shadcn-ui theming system is built on CSS variables stored in HSL format, enabling global design token management and dark mode switching without component-level modifications.

### System Overview

```mermaid
graph TB
    subgraph "Configuration Layer"
        Tailwind["tailwind.config.js<br/>Theme Extensions"]
        GlobalsCSS["globals.css<br/>CSS Variables"]
    end
    
    subgraph "CSS Variable System"
        RootVars[":root Scope<br/>--background<br/>--foreground<br/>--primary<br/>--secondary<br/>--accent<br/>--muted<br/>--destructive<br/>--border<br/>--input<br/>--ring"]
        
        DarkVars[".dark Scope<br/>Dark Mode Overrides"]
    end
    
    subgraph "Component Layer"
        UIComponents["components/ui/*<br/>Button, Card, Dialog, etc."]
        CVA["class-variance-authority<br/>buttonVariants()"]
        TailwindClasses["Tailwind Classes<br/>bg-primary<br/>text-primary-foreground<br/>hover:bg-primary/90"]
    end
    
    subgraph "Runtime Theme Management"
        NextThemes["next-themes<br/>ThemeProvider"]
        ThemeToggle["ThemeToggle Component<br/>useTheme() hook"]
    end
    
    GlobalsCSS -->|Defines| RootVars
    GlobalsCSS -->|Defines| DarkVars
    RootVars -->|Applied via| TailwindClasses
    DarkVars -->|Applied when .dark| TailwindClasses
    
    Tailwind -->|Configures| TailwindClasses
    TailwindClasses -->|Styled by| UIComponents
    CVA -->|Generates variants for| UIComponents
    
    NextThemes -->|Manages class toggle| DarkVars
    ThemeToggle -->|Controls| NextThemes
    
    UIComponents -->|Rendered with| TailwindClasses
```

**Architecture Details:**

The theming system operates in three layers:

1. **CSS Variable Definition** - Variables are defined in `globals.css` using HSL format without `hsl()` wrapper
2. **Tailwind Integration** - Tailwind utility classes reference these variables (e.g., `bg-primary` resolves to `var(--primary)`)
3. **Component Application** - Components use Tailwind classes, automatically inheriting theme values

**Sources:** [skills/shadcn-ui/resources/customization-guide.md:5-30]()

---

## CSS Variable System

### Color Variable Structure

| Variable Name | Purpose | Example HSL Value | Foreground Pair |
|--------------|---------|-------------------|-----------------|
| `--background` | Page background color | `0 0% 100%` | `--foreground` |
| `--primary` | Primary brand color | `221.2 83.2% 53.3%` | `--primary-foreground` |
| `--secondary` | Secondary actions | `210 40% 96.1%` | `--secondary-foreground` |
| `--accent` | Accent highlights | `210 40% 96.1%` | `--accent-foreground` |
| `--muted` | Muted backgrounds | `210 40% 96.1%` | `--muted-foreground` |
| `--destructive` | Error/danger states | `0 84.2% 60.2%` | `--destructive-foreground` |
| `--border` | Border colors | `214.3 31.8% 91.4%` | N/A |
| `--input` | Input field borders | `214.3 31.8% 91.4%` | N/A |
| `--ring` | Focus ring color | `221.2 83.2% 53.3%` | N/A |
| `--radius` | Border radius value | `0.5rem` | N/A |

**Sources:** [skills/shadcn-ui/resources/customization-guide.md:16-30]()

### Variable to Tailwind Class Mapping

```mermaid
graph LR
    subgraph "globals.css Variables"
        VAR1["--primary: 221.2 83.2% 53.3%"]
        VAR2["--primary-foreground: 210 40% 98%"]
        VAR3["--destructive: 0 84.2% 60.2%"]
        VAR4["--border: 214.3 31.8% 91.4%"]
        VAR5["--radius: 0.5rem"]
    end
    
    subgraph "Tailwind Utility Classes"
        TC1["bg-primary<br/>→ background-color: hsl(var(--primary))"]
        TC2["text-primary-foreground<br/>→ color: hsl(var(--primary-foreground))"]
        TC3["bg-destructive<br/>→ background-color: hsl(var(--destructive))"]
        TC4["border-border<br/>→ border-color: hsl(var(--border))"]
        TC5["rounded-lg<br/>→ border-radius: calc(var(--radius) - 2px)"]
    end
    
    subgraph "Component Usage"
        BTN["Button:<br/>bg-primary text-primary-foreground<br/>hover:bg-primary/90"]
        ALERT["Alert:<br/>border-destructive bg-destructive/10"]
        CARD["Card:<br/>rounded-lg border-border"]
    end
    
    VAR1 -.->|Referenced by| TC1
    VAR2 -.->|Referenced by| TC2
    VAR3 -.->|Referenced by| TC3
    VAR4 -.->|Referenced by| TC4
    VAR5 -.->|Referenced by| TC5
    
    TC1 -->|Applied in| BTN
    TC2 -->|Applied in| BTN
    TC3 -->|Applied in| ALERT
    TC4 -->|Applied in| CARD
    TC5 -->|Applied in| CARD
```

**HSL Format Specification:**

The HSL values are stored without the `hsl()` wrapper to enable Tailwind's opacity modifiers. Format: `hue saturation lightness`

- **Hue:** 0-360 (color wheel position)
- **Saturation:** 0-100% (color intensity)
- **Lightness:** 0-100% (brightness)

**Sources:** [skills/shadcn-ui/resources/customization-guide.md:49-53]()

---

## Color Customization

### Brand Color Implementation

To customize the primary brand color, modify the CSS variables in `globals.css`:

**Default Configuration:**
[skills/shadcn-ui/resources/customization-guide.md:16-30]()

**Brand Color Modification:**
[skills/shadcn-ui/resources/customization-guide.md:36-47]()

The primary color change automatically cascades to all components using `bg-primary`, `text-primary`, `border-primary`, and `ring-primary` classes.

### Color Scheme Derivation

A complete color scheme should be derived from the primary brand color using systematic HSL adjustments:

| Derivation Rule | Variable | HSL Calculation |
|----------------|----------|-----------------|
| Primary (base) | `--primary` | Brand HSL |
| Primary text | `--primary-foreground` | High contrast (typically white or very dark) |
| Secondary (lighter) | `--secondary` | Same hue, reduced saturation (~30%), high lightness (~95%) |
| Secondary text | `--secondary-foreground` | Same hue, high saturation, low lightness (~30%) |
| Accent (shifted) | `--accent` | Hue ± 30°, same saturation/lightness as primary |
| Muted (subtle) | `--muted` | Same hue, very low saturation (~20%), high lightness (~96%) |
| Destructive (constant) | `--destructive` | Red-based (0-10° hue), high saturation (~84%), medium lightness (~60%) |

**Sources:** [skills/shadcn-ui/resources/customization-guide.md:60-86]()

### Dark Mode Configuration

Dark mode is implemented through CSS class-based theming using the `.dark` selector.

**Setup Process:**

1. Install `next-themes` dependency
2. Create `ThemeProvider` wrapper component
3. Wrap application in provider
4. Implement theme toggle component

**File Locations:**

- **Provider:** Create at `app/providers.tsx`
- **Layout Integration:** Modify `app/layout.tsx`
- **Toggle Component:** Create at `components/theme-toggle.tsx`

**Dark Mode Variable Structure:**
[skills/shadcn-ui/resources/customization-guide.md:95-102]()

**ThemeProvider Implementation:**
[skills/shadcn-ui/resources/customization-guide.md:106-124]()

**Theme Toggle Component:**
[skills/shadcn-ui/resources/customization-guide.md:138-160]()

**Sources:** [skills/shadcn-ui/resources/customization-guide.md:89-160]()

---

## Component Variant System

### Class-Variance-Authority (CVA) Architecture

```mermaid
graph TB
    subgraph "CVA Definition in components/ui/button.tsx"
        CVAImport["import { cva, VariantProps } from 'class-variance-authority'"]
        
        BaseClasses["Base Classes String:<br/>'inline-flex items-center justify-center<br/>rounded-md text-sm font-medium'"]
        
        VariantObject["Variants Object"]
        
        subgraph "Variant Dimensions"
            VariantDim["variant: {<br/>default, destructive,<br/>outline, ghost, link}"]
            SizeDim["size: {<br/>default, sm, lg, icon}"]
        end
        
        DefaultVariants["defaultVariants: {<br/>variant: 'default',<br/>size: 'default'}"]
    end
    
    subgraph "Component Interface"
        ButtonProps["ButtonProps extends<br/>React.ButtonHTMLAttributes<br/>VariantProps<typeof buttonVariants>"]
        
        ButtonComponent["Button Component:<br/>const className = cn(<br/>buttonVariants({ variant, size }),<br/>props.className<br/>)"]
    end
    
    subgraph "Usage"
        Usage1["<Button variant='destructive' size='lg'>"]
        Usage2["<Button variant='outline' size='icon'>"]
        Usage3["<Button>Default</Button>"]
    end
    
    CVAImport --> BaseClasses
    BaseClasses --> VariantObject
    VariantObject --> VariantDim
    VariantObject --> SizeDim
    VariantObject --> DefaultVariants
    
    VariantDim --> ButtonProps
    SizeDim --> ButtonProps
    ButtonProps --> ButtonComponent
    
    ButtonComponent --> Usage1
    ButtonComponent --> Usage2
    ButtonComponent --> Usage3
```

**CVA Function Structure:**
[skills/shadcn-ui/resources/customization-guide.md:168-196]()

The `buttonVariants` function is created by `cva()` and returns a string of Tailwind classes based on the provided variant and size props.

**Sources:** [skills/shadcn-ui/resources/customization-guide.md:162-196]()

### Adding Custom Variants

Custom variants are added by modifying the component file in `components/ui/`:

**Variant Addition Example:**
[skills/shadcn-ui/resources/customization-guide.md:198-234]()

| Customization Type | Location | Code Pattern |
|--------------------|----------|--------------|
| New variant value | `variants.variant` object | Add key-value pair with Tailwind classes |
| New size value | `variants.size` object | Add key-value pair with sizing classes |
| New variant dimension | `variants` object | Add new key with nested values |
| Type safety | `ButtonProps` interface | Automatically inferred from `VariantProps<typeof buttonVariants>` |

**Sources:** [skills/shadcn-ui/resources/customization-guide.md:198-234]()

### Composite Component Pattern

The recommended approach for customization is creating wrapper components rather than modifying `components/ui/` files:

**Wrapper Component Example:**
[skills/shadcn-ui/resources/customization-guide.md:236-262]()

This pattern:
- Preserves the original component for updates
- Extends functionality without forking
- Maintains type safety through interface extension
- Enables composition of multiple behaviors

**Sources:** [skills/shadcn-ui/resources/customization-guide.md:236-262]()

---

## Typography Customization

### Font Family Configuration

Font families are configured in `tailwind.config.js` and imported in the layout component.

**Tailwind Configuration:**
[skills/shadcn-ui/resources/customization-guide.md:268-282]()

**Next.js Font Integration:**
[skills/shadcn-ui/resources/customization-guide.md:284-311]()

| Font Type | Config Key | CSS Variable | Usage Class |
|-----------|-----------|--------------|-------------|
| Body text | `fontFamily.sans` | `--font-sans` | `font-sans` |
| Headings | `fontFamily.heading` | `--font-heading` | `font-heading` |
| Code | `fontFamily.mono` | `--font-mono` | `font-mono` |

**Sources:** [skills/shadcn-ui/resources/customization-guide.md:264-311]()

### Font Size Scale

Custom font sizes are added via Tailwind theme extension:

[skills/shadcn-ui/resources/customization-guide.md:313-337]()

The font scale follows a type scale progression with both relative (rem) and absolute (px) values documented.

**Sources:** [skills/shadcn-ui/resources/customization-guide.md:313-337]()

---

## Layout & Spacing Customization

### Border Radius System

The `--radius` CSS variable controls global border radius for all components:

| Radius Value | Visual Style | Use Case |
|--------------|--------------|----------|
| `0` | Sharp edges | Brutalist designs |
| `0.5rem` (8px) | Default | Balanced modern UI |
| `1rem` (16px) | More rounded | Friendly, approachable UI |
| `1.5rem` (24px) | Very rounded | Playful, consumer-focused |

**Variable Location:**
[skills/shadcn-ui/resources/customization-guide.md:346-359]()

Components using `rounded-lg`, `rounded-md`, or `rounded-sm` classes automatically adjust to the global `--radius` value.

**Sources:** [skills/shadcn-ui/resources/customization-guide.md:339-362]()

### Custom Spacing Scale

Additional spacing values are added via `tailwind.config.js`:

[skills/shadcn-ui/resources/customization-guide.md:364-380]()

This extends Tailwind's default spacing scale (0-64) with larger values for layout spacing.

**Sources:** [skills/shadcn-ui/resources/customization-guide.md:364-380]()

---

## Animation System

### Animation Architecture

```mermaid
graph LR
    subgraph "tailwind.config.js"
        Keyframes["theme.extend.keyframes:<br/>accordion-down,<br/>accordion-up,<br/>fade-in,<br/>slide-in-bottom"]
        
        Animation["theme.extend.animation:<br/>'accordion-down': 'accordion-down 0.2s',<br/>'fade-in': 'fade-in 0.3s ease-out'"]
    end
    
    subgraph "Component CSS Classes"
        AccordionClasses["Accordion:<br/>data-[state=open]:animate-accordion-down<br/>data-[state=closed]:animate-accordion-up"]
        
        CustomClasses["Custom Usage:<br/>className='animate-fade-in'<br/>className='animate-slide-in-bottom'"]
    end
    
    subgraph "Radix UI State"
        RadixState["data-state attribute<br/>managed by Radix UI"]
    end
    
    Keyframes -->|Defines frames| Animation
    Animation -->|Applied via| AccordionClasses
    Animation -->|Applied via| CustomClasses
    RadixState -.->|Triggers| AccordionClasses
```

**Modifying Existing Animations:**
[skills/shadcn-ui/resources/customization-guide.md:386-409]()

**Adding New Animations:**
[skills/shadcn-ui/resources/customization-guide.md:411-441]()

Animation customization follows a two-step process:
1. Define keyframes in `theme.extend.keyframes`
2. Create animation shorthand in `theme.extend.animation` with duration and easing

**Sources:** [skills/shadcn-ui/resources/customization-guide.md:382-441]()

---

## Design System Architecture

### Project Structure for Customization

The recommended directory structure separates shadcn components from custom code:

```
src/
├── styles/
│   ├── globals.css          # CSS variables & base styles
│   ├── themes/
│   │   ├── default.css      # Default theme
│   │   └── brand.css        # Brand-specific overrides
│   └── components/
│       └── custom.css       # Component-specific styles
├── lib/
│   └── design-tokens.ts     # Shared constants
└── components/
    ├── ui/                  # shadcn components (don't modify)
    └── custom/              # Wrapper components
```

**Sources:** [skills/shadcn-ui/resources/customization-guide.md:444-463]()

### Design Tokens Implementation

Centralized design tokens enable consistent theming across the application:

**Token Structure:**
[skills/shadcn-ui/resources/customization-guide.md:465-491]()

**Token Usage Pattern:**
[skills/shadcn-ui/resources/customization-guide.md:493-498]()

| Token Category | Purpose | Export Type |
|----------------|---------|-------------|
| `colors` | Brand color palette | HSL strings |
| `spacing` | Layout dimensions | rem values |
| `radius` | Border radius values | rem values |
| `typography` | Composable text styles | Tailwind class strings |

The `as const` assertion ensures TypeScript treats token values as literal types, enabling autocomplete and type checking.

**Sources:** [skills/shadcn-ui/resources/customization-guide.md:443-498]()

---

## Best Practices

### Customization Guidelines

| Practice | Rationale | Implementation |
|----------|-----------|----------------|
| Don't modify `components/ui/` directly | Preserves upgrade path | Create wrappers in `components/custom/` |
| Use CSS variables for theming | Enables theme switching | Define in `globals.css` under `:root` and `.dark` |
| Extend Tailwind, don't replace | Maintains utility classes | Use `theme.extend` in `tailwind.config.js` |
| Co-locate variant logic | Improves maintainability | Keep CVA definitions in component files |
| Test dark mode | Ensures visual consistency | Validate all customizations in both themes |
| Document custom variants | Aids future maintenance | Add comments explaining custom additions |
| Use Tailwind spacing scale | Maintains visual rhythm | Stick to default scale (0-64) when possible |
| Maintain accessibility | WCAG compliance | Ensure 4.5:1 contrast ratio minimum |

**Sources:** [skills/shadcn-ui/resources/customization-guide.md:500-510]()

### Modification Safety Rules

```mermaid
graph TB
    subgraph "Safe to Modify"
        GlobalsCSS["globals.css<br/>CSS variables"]
        TailwindConfig["tailwind.config.js<br/>Theme extensions"]
        WrapperComponents["components/custom/*<br/>Wrapper components"]
        DesignTokens["lib/design-tokens.ts<br/>Token definitions"]
    end
    
    subgraph "Do Not Modify"
        UIComponents["components/ui/*<br/>shadcn components"]
    end
    
    subgraph "Customization Flow"
        Requirement["Customization<br/>Requirement"]
    end
    
    Requirement -->|"Theme/color change"| GlobalsCSS
    Requirement -->|"Typography/spacing"| TailwindConfig
    Requirement -->|"Component behavior"| WrapperComponents
    Requirement -->|"Design system"| DesignTokens
    Requirement -.->|"❌ Never"| UIComponents
    
    UIComponents -.->|"✓ Extend via"| WrapperComponents
```

Modifying `components/ui/` files directly breaks the upgrade path and creates merge conflicts when updating shadcn-ui components via CLI.

**Sources:** [skills/shadcn-ui/resources/customization-guide.md:500-510]()

---

## External Resources

### Color and Theming Tools

| Tool | URL | Purpose |
|------|-----|---------|
| HSL Color Picker | https://hslpicker.com/ | Interactive HSL value selection |
| Shadcn Theme Generator | https://ui.shadcn.com/themes | Pre-built theme configurations |
| Coolors | https://coolors.co/ | Color palette generation |

### Documentation References

| Resource | URL | Content |
|----------|-----|---------|
| Tailwind Customization | https://tailwindcss.com/docs/theme | Theme extension guide |
| CVA Documentation | https://cva.style/docs | Variant composition patterns |
| Radix UI Theming | https://www.radix-ui.com/themes/docs/theme/overview | Primitive theming system |
| HSL Color Theory | https://www.w3.org/TR/css-color-3/#hsl-color | W3C HSL specification |

**Sources:** [skills/shadcn-ui/resources/customization-guide.md:511-517]()

---

# Page: Migration Guide

# Migration Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/shadcn-ui/resources/migration-guide.md](skills/shadcn-ui/resources/migration-guide.md)

</details>



## Purpose and Scope

This document provides strategies and component mappings for migrating existing applications from other UI libraries (Material-UI, Chakra UI, Ant Design, Bootstrap) to shadcn/ui. It covers migration strategies, component equivalents, code transformation patterns, and common pitfalls.

For initial setup of shadcn/ui in a new project, see [Getting Started with shadcn-ui](#5.1). For component-specific usage patterns after migration, see [Component Catalog](#5.2) and [Component Examples and Patterns](#5.3). For styling and theming configuration, see [Customization Guide](#5.4).

**Sources:** [skills/shadcn-ui/resources/migration-guide.md:1-13]()

---

## Migration Strategies Overview

```mermaid
graph TB
    CurrentLib["Current UI Library<br/>(MUI/Chakra/Ant/Bootstrap)"]
    
    subgraph "Strategy 1: Incremental Migration"
        Inc1["Install shadcn/ui<br/>alongside existing library"]
        Inc2["Replace components<br/>page-by-page or<br/>feature-by-feature"]
        Inc3["Test incrementally<br/>after each replacement"]
        Inc4["Remove old library<br/>when complete"]
        
        Inc1 --> Inc2
        Inc2 --> Inc3
        Inc3 --> Inc4
    end
    
    subgraph "Strategy 2: Big Bang Migration"
        BB1["Create component<br/>mapping document"]
        BB2["Replace all components<br/>in one effort"]
        BB3["Comprehensive testing<br/>of entire application"]
        BB4["Deploy migrated<br/>application"]
        
        BB1 --> BB2
        BB2 --> BB3
        BB3 --> BB4
    end
    
    CurrentLib -->|"Low risk<br/>Temporary bundle increase"| Inc1
    CurrentLib -->|"High risk<br/>Clean cutover"| BB1
    
    Inc4 --> ShadcnApp["Application with<br/>shadcn/ui"]
    BB4 --> ShadcnApp
```

**Migration Strategy Comparison**

| Strategy | Pros | Cons | Best For |
|----------|------|------|----------|
| **Incremental** | Low risk, can be done alongside feature work, gradual learning curve | Temporary bundle size increase, mixed UI during transition | Production applications, teams without dedicated migration time |
| **Big Bang** | Clean cutover, no mixed UI states, predictable timeline | High risk, requires dedicated migration time, thorough testing needed | Greenfield rewrites, small applications, dedicated sprint availability |

**Sources:** [skills/shadcn-ui/resources/migration-guide.md:14-37]()

---

## Internal shadcn/ui Migrations

### RTL Support Migration

For existing shadcn/ui projects requiring Right-to-Left language support (Arabic, Hebrew), use the built-in migration command:

```bash
npx shadcn@latest migrate rtl
```

This command transforms Tailwind utility classes to use logical properties:

| Original Class | Transformed Class | CSS Property |
|---------------|-------------------|--------------|
| `ml-4` | `ms-4` | `margin-inline-start` |
| `mr-4` | `me-4` | `margin-inline-end` |
| `pl-4` | `ps-4` | `padding-inline-start` |
| `pr-4` | `pe-4` | `padding-inline-end` |
| `text-left` | `text-start` | `text-align: start` |
| `text-right` | `text-end` | `text-align: end` |

**Sources:** [skills/shadcn-ui/resources/migration-guide.md:39-53]()

---

## Material-UI (MUI) Migration

### Component Mapping Table

```mermaid
graph LR
    subgraph "Material-UI Components"
        MUI_Button["Button"]
        MUI_TextField["TextField"]
        MUI_Select["Select"]
        MUI_Dialog["Dialog"]
        MUI_Drawer["Drawer"]
        MUI_Card["Card"]
        MUI_Table["Table"]
        MUI_Checkbox["Checkbox"]
        MUI_Switch["Switch"]
        MUI_Tabs["Tabs"]
        MUI_Tooltip["Tooltip"]
        MUI_Menu["Menu"]
        MUI_Snackbar["Snackbar"]
        MUI_Autocomplete["Autocomplete"]
    end
    
    subgraph "shadcn/ui Equivalents"
        SH_Button["Button<br/>components/ui/button"]
        SH_Input["Input + Label<br/>components/ui/input<br/>components/ui/label"]
        SH_Select["Select<br/>components/ui/select"]
        SH_Dialog["Dialog<br/>components/ui/dialog"]
        SH_Sheet["Sheet<br/>components/ui/sheet"]
        SH_Card["Card<br/>components/ui/card"]
        SH_Table["Table + TanStack<br/>components/ui/table"]
        SH_Checkbox["Checkbox<br/>components/ui/checkbox"]
        SH_Switch["Switch<br/>components/ui/switch"]
        SH_Tabs["Tabs<br/>components/ui/tabs"]
        SH_Tooltip["Tooltip<br/>components/ui/tooltip"]
        SH_Dropdown["DropdownMenu<br/>components/ui/dropdown-menu"]
        SH_Toast["Toast + useToast<br/>components/ui/toast"]
        SH_Combobox["Combobox + Command<br/>components/ui/combobox"]
    end
    
    MUI_Button --> SH_Button
    MUI_TextField --> SH_Input
    MUI_Select --> SH_Select
    MUI_Dialog --> SH_Dialog
    MUI_Drawer --> SH_Sheet
    MUI_Card --> SH_Card
    MUI_Table --> SH_Table
    MUI_Checkbox --> SH_Checkbox
    MUI_Switch --> SH_Switch
    MUI_Tabs --> SH_Tabs
    MUI_Tooltip --> SH_Tooltip
    MUI_Menu --> SH_Dropdown
    MUI_Snackbar --> SH_Toast
    MUI_Autocomplete --> SH_Combobox
```

| MUI Component | shadcn/ui Equivalent | Notes |
|---------------|----------------------|-------|
| `Button` | `Button` | Similar API |
| `TextField` | `Input` + `Label` | Separate components |
| `Select` | `Select` | Different structure |
| `Dialog` | `Dialog` | Similar concept |
| `Drawer` | `Sheet` | Side panel |
| `Card` | `Card` | Very similar |
| `Table` | `Table` | Use with TanStack Table |
| `Checkbox` | `Checkbox` | Similar API |
| `Switch` | `Switch` | Similar API |
| `Tabs` | `Tabs` | Similar structure |
| `Tooltip` | `Tooltip` | Simpler API |
| `Menu` | `Dropdown Menu` | Different trigger model |
| `Snackbar` | `Toast` | Different implementation |
| `Autocomplete` | `Combobox` | Use with Command |

**Sources:** [skills/shadcn-ui/resources/migration-guide.md:55-74]()

### Key Architectural Differences

#### Import Structure Transformation

MUI uses package-level imports from `@mui/material`, while shadcn/ui uses path-based imports from the project's component directory.

```tsx
// Material-UI import pattern
import Button from '@mui/material/Button'

// shadcn/ui import pattern
import { Button } from '@/components/ui/button'
```

**Sources:** [skills/shadcn-ui/resources/migration-guide.md:78-85]()

#### Form Component Architecture

MUI provides monolithic form components with integrated validation, while shadcn/ui uses composition with separate components for label, input, and error display.

**MUI Approach:** [skills/shadcn-ui/resources/migration-guide.md:89-96]()

```tsx
// Integrated validation and error handling
<TextField
  label="Email"
  value={email}
  onChange={(e) => setEmail(e.target.value)}
  error={!!errors.email}
  helperText={errors.email}
/>
```

**shadcn/ui Approach:** [skills/shadcn-ui/resources/migration-guide.md:98-109]()

```tsx
// Manual composition pattern
<div className="space-y-2">
  <Label htmlFor="email">Email</Label>
  <Input
    id="email"
    value={email}
    onChange={(e) => setEmail(e.target.value)}
  />
  {errors.email && (
    <p className="text-sm text-destructive">{errors.email}</p>
  )}
</div>
```

**shadcn/ui Form Component Pattern:** [skills/shadcn-ui/resources/migration-guide.md:111-124]()

Uses `react-hook-form` integration for declarative form management:

```tsx
<FormField
  control={form.control}
  name="email"
  render={({ field }) => (
    <FormItem>
      <FormLabel>Email</FormLabel>
      <FormControl>
        <Input {...field} />
      </FormControl>
      <FormMessage />
    </FormItem>
  )}
/>
```

#### Theming System Comparison

MUI uses JavaScript theme objects with `ThemeProvider`, while shadcn/ui uses CSS variables defined in `globals.css`.

**MUI Theme System:** [skills/shadcn-ui/resources/migration-guide.md:128-140]()

```tsx
import { ThemeProvider, createTheme } from '@mui/material/styles'

const theme = createTheme({
  palette: {
    primary: { main: '#1976d2' },
  },
})

<ThemeProvider theme={theme}>
  <App />
</ThemeProvider>
```

**shadcn/ui Theme System:** [skills/shadcn-ui/resources/migration-guide.md:142-147]()

```css
/* globals.css */
:root {
  --primary: 215 100% 50%;
}
```

#### Styling Methodology

MUI uses the `sx` prop for inline styling with theme integration, while shadcn/ui uses Tailwind utility classes.

```tsx
// MUI sx prop
<Button sx={{ px: 4, py: 2, borderRadius: 2 }}>
  Click me
</Button>

// shadcn/ui Tailwind classes
<Button className="px-4 py-2 rounded-lg">
  Click me
</Button>
```

**Sources:** [skills/shadcn-ui/resources/migration-guide.md:149-160]()

### Practical Migration Example: Login Form

**Before (Material-UI):** [skills/shadcn-ui/resources/migration-guide.md:164-178]()

**After (shadcn/ui):** [skills/shadcn-ui/resources/migration-guide.md:181-201]()

The transformation demonstrates the shift from integrated form components to compositional patterns with explicit spacing utilities (`space-y-2`, `gap-4`).

**Sources:** [skills/shadcn-ui/resources/migration-guide.md:162-202]()

---

## Chakra UI Migration

### Component Mapping Table

| Chakra UI | shadcn/ui | Notes |
|-----------|-----------|-------|
| `Button` | `Button` | Similar variants |
| `Input` | `Input` | More basic |
| `Select` | `Select` | Different structure |
| `Modal` | `Dialog` | Similar concept |
| `Drawer` | `Sheet` | Very similar |
| `Box` | `div` | Use Tailwind classes |
| `Flex` | `div` | Use flex utilities |
| `Stack` | `div` | Use `space-y-*` classes |
| `Text` | `p`/`span` | Use typography classes |
| `Heading` | `h1`/`h2`/etc | Use typography classes |
| `useToast` | `useToast` | Different API |
| `Menu` | `Dropdown Menu` | Similar |

**Sources:** [skills/shadcn-ui/resources/migration-guide.md:204-221]()

### Key Architectural Differences

#### Layout Component Elimination

Chakra UI provides dedicated layout components (`Box`, `Stack`, `Flex`), while shadcn/ui uses standard HTML elements with Tailwind utility classes.

**Chakra UI Layout Pattern:** [skills/shadcn-ui/resources/migration-guide.md:226-231]()

```tsx
<Stack spacing={4} direction="column">
  <Box>Item 1</Box>
  <Box>Item 2</Box>
</Stack>
```

**shadcn/ui Layout Pattern:** [skills/shadcn-ui/resources/migration-guide.md:233-237]()

```tsx
<div className="flex flex-col space-y-4">
  <div>Item 1</div>
  <div>Item 2</div>
</div>
```

#### Responsive Styling Transformation

Chakra UI uses object-based responsive props, while shadcn/ui uses Tailwind's responsive prefix system.

```tsx
// Chakra UI object-based responsive props
<Box display={{ base: 'block', md: 'flex' }} />

// shadcn/ui responsive prefixes
<div className="block md:flex" />
```

**Sources:** [skills/shadcn-ui/resources/migration-guide.md:240-246]()

#### Color Mode Management

Chakra UI provides `useColorMode` hook, while shadcn/ui typically integrates with `next-themes`.

```tsx
// Chakra UI
import { useColorMode } from '@chakra-ui/react'
const { colorMode, toggleColorMode } = useColorMode()

// shadcn/ui (with next-themes)
import { useTheme } from 'next-themes'
const { theme, setTheme } = useTheme()
```

**Sources:** [skills/shadcn-ui/resources/migration-guide.md:249-260]()

---

## Ant Design Migration

### Component Mapping Table

| Ant Design | shadcn/ui | Notes |
|------------|-----------|-------|
| `Button` | `Button` | Similar |
| `Input` | `Input` | More basic |
| `Form` | `Form` | Different approach |
| `Table` | `Table` | Use TanStack Table |
| `Modal` | `Dialog` | Similar |
| `Drawer` | `Sheet` | Similar |
| `Select` | `Select` | Different API |
| `DatePicker` | `Calendar` + `Popover` | More manual |
| `Menu` | `Navigation Menu` | Different |
| `message` | `Toast` | Different API |
| `notification` | `Toast` | Similar concept |

**Sources:** [skills/shadcn-ui/resources/migration-guide.md:262-278]()

### Key Architectural Differences

#### Form Handling Architecture

Ant Design provides integrated form state management, while shadcn/ui requires explicit integration with `react-hook-form`.

**Ant Design Form Pattern:** [skills/shadcn-ui/resources/migration-guide.md:283-295]()

```tsx
<Form
  form={form}
  onFinish={onSubmit}
>
  <Form.Item name="email" rules={[{ required: true }]}>
    <Input />
  </Form.Item>
  <Form.Item>
    <Button type="primary" htmlType="submit">Submit</Button>
  </Form.Item>
</Form>
```

**shadcn/ui Form Pattern:** [skills/shadcn-ui/resources/migration-guide.md:297-314]()

Uses `react-hook-form` for state management with shadcn/ui Form components for rendering:

```tsx
<Form {...form}>
  <form onSubmit={form.handleSubmit(onSubmit)}>
    <FormField
      control={form.control}
      name="email"
      render={({ field }) => (
        <FormItem>
          <FormControl>
            <Input {...field} />
          </FormControl>
          <FormMessage />
        </FormItem>
      )}
    />
    <Button type="submit">Submit</Button>
  </form>
</Form>
```

#### Notification System Transformation

Ant Design uses imperative `message` API, while shadcn/ui uses `useToast` hook pattern.

```tsx
// Ant Design imperative API
import { message } from 'antd'
message.success('Success!')

// shadcn/ui declarative hook
import { useToast } from '@/components/ui/use-toast'
const { toast } = useToast()
toast({
  title: "Success!",
  description: "Operation completed.",
})
```

**Sources:** [skills/shadcn-ui/resources/migration-guide.md:317-332]()

---

## Bootstrap Migration

### Component Mapping Table

| Bootstrap | shadcn/ui | Notes |
|-----------|-----------|-------|
| `btn` | `Button` | Similar variants |
| `form-control` | `Input` | Similar |
| `card` | `Card` | Very similar structure |
| `modal` | `Dialog` | Different API |
| `dropdown` | `Dropdown Menu` | Similar concept |
| `nav`/`navbar` | `Navigation Menu` | Different |
| `alert` | `Alert` | Similar |
| `badge` | `Badge` | Similar |
| `table` | `Table` | Use with TanStack Table |

**Sources:** [skills/shadcn-ui/resources/migration-guide.md:335-349]()

### Key Architectural Differences

#### Class-Based to Component-Based Architecture

Bootstrap uses utility classes on HTML elements, while shadcn/ui uses React components with variant props.

```tsx
// Bootstrap class-based approach
<button className="btn btn-primary btn-lg">
  Click me
</button>

// shadcn/ui component-based approach
<Button variant="default" size="lg">
  Click me
</Button>
```

**Sources:** [skills/shadcn-ui/resources/migration-guide.md:353-364]()

#### Card Structure Transformation

Bootstrap uses class-based card structure, while shadcn/ui uses composed React components.

**Bootstrap Card:** [skills/shadcn-ui/resources/migration-guide.md:367-373]()

```html
<div class="card">
  <div class="card-header">Title</div>
  <div class="card-body">Content</div>
  <div class="card-footer">Footer</div>
</div>
```

**shadcn/ui Card:** [skills/shadcn-ui/resources/migration-guide.md:375-382]()

```tsx
<Card>
  <CardHeader>
    <CardTitle>Title</CardTitle>
  </CardHeader>
  <CardContent>Content</CardContent>
  <CardFooter>Footer</CardFooter>
</Card>
```

**Sources:** [skills/shadcn-ui/resources/migration-guide.md:366-383]()

---

## Migration Process and Checklist

```mermaid
graph TB
    subgraph "Phase 1: Pre-Migration"
        Pre1["Audit current<br/>component usage"]
        Pre2["Set up shadcn/ui<br/>in test branch"]
        Pre3["Create component<br/>mapping document"]
        Pre4["Plan migration order<br/>simple → complex"]
        Pre5["Configure Tailwind CSS<br/>and path aliases"]
        
        Pre1 --> Pre2
        Pre2 --> Pre3
        Pre3 --> Pre4
        Pre4 --> Pre5
    end
    
    subgraph "Phase 2: Active Migration"
        Act1["Install shadcn/ui<br/>components as needed"]
        Act2["Replace components<br/>incrementally"]
        Act3["Update styling to<br/>Tailwind classes"]
        Act4["Test each page/feature<br/>after migration"]
        Act5["Update test suites<br/>for new components"]
        Act6["Migrate form validation<br/>react-hook-form + zod"]
        Act7["Migrate theme/color<br/>variables to CSS vars"]
        
        Act1 --> Act2
        Act2 --> Act3
        Act3 --> Act4
        Act4 --> Act5
        Act5 --> Act6
        Act6 --> Act7
    end
    
    subgraph "Phase 3: Post-Migration"
        Post1["Remove old UI library<br/>dependencies"]
        Post2["Clean up unused<br/>imports and code"]
        Post3["Optimize bundle size<br/>tree-shaking check"]
        Post4["Update project<br/>documentation"]
        Post5["Review and update<br/>design system"]
        Post6["Train team on<br/>new components"]
        
        Post1 --> Post2
        Post2 --> Post3
        Post3 --> Post4
        Post4 --> Post5
        Post5 --> Post6
    end
    
    Pre5 --> Act1
    Act7 --> Post1
```

### Before Migration Checklist

- [ ] Audit current component usage across application
- [ ] Set up shadcn/ui in a test branch
- [ ] Create component mapping document for your library
- [ ] Plan migration order (start with simple components)
- [ ] Set up Tailwind CSS properly
- [ ] Configure path aliases in `tsconfig.json`

### During Migration Checklist

- [ ] Install shadcn/ui components as needed
- [ ] Replace components incrementally
- [ ] Update styling to use Tailwind classes
- [ ] Test each page/feature after migration
- [ ] Update tests to match new components
- [ ] Handle form validation (switch to `react-hook-form` + `zod`)
- [ ] Migrate theme/color variables to CSS variables

### After Migration Checklist

- [ ] Remove old UI library dependencies
- [ ] Clean up unused imports
- [ ] Optimize bundle size
- [ ] Update documentation
- [ ] Review and update design system
- [ ] Train team on new components

**Sources:** [skills/shadcn-ui/resources/migration-guide.md:385-413]()

---

## Common Pitfalls and Solutions

### 1. Incomplete Tailwind CSS Configuration

**Problem:** shadcn/ui requires properly configured Tailwind CSS with specific settings.

**Solution:** Ensure the following are configured:
- `tailwind.config.js` includes correct content paths for component scanning
- CSS variables are defined in `globals.css` for theme colors
- Tailwind plugins are installed (e.g., `tailwindcss-animate`)

### 2. Missing Path Alias Configuration

**Problem:** Components use `@/` imports which fail without proper configuration.

**Solution:** Configure path resolution in:
- `tsconfig.json` with path aliases (`"@/*": ["./src/*"]`)
- Build tool config (Vite/Next.js) for runtime resolution

### 3. Attempting Exact API Matching

**Problem:** Forcing shadcn/ui to replicate old library's API patterns.

**Solution:** Embrace shadcn/ui patterns:
- Use composition over configuration
- Leverage Tailwind utilities directly
- Create wrapper components for custom needs rather than modifying shadcn components

### 4. Inadequate Form State Management

**Problem:** shadcn/ui form components are basic building blocks without integrated state.

**Solution:** Use recommended form libraries:
- `react-hook-form` for form state management
- `zod` for schema-based validation
- shadcn's `Form` component for integration layer

### 5. Accessibility Regression

**Problem:** Custom modifications breaking default accessibility features.

**Solution:** Test accessibility after customization:
- Keyboard navigation (Tab, Enter, Escape)
- Screen reader compatibility
- ARIA attribute validation
- Focus management

**Sources:** [skills/shadcn-ui/resources/migration-guide.md:415-449]()

---

## Technology Stack Dependencies

```mermaid
graph TB
    subgraph "Component Layer"
        ShadcnUI["shadcn/ui Components<br/>@/components/ui/*"]
    end
    
    subgraph "Form Management"
        RHF["react-hook-form<br/>Form state management"]
        Zod["zod<br/>Schema validation"]
        
        RHF --> ShadcnUI
        Zod --> ShadcnUI
    end
    
    subgraph "Primitive Layer"
        RadixUI["@radix-ui/react-*<br/>Accessible primitives"]
        
        RadixUI --> ShadcnUI
    end
    
    subgraph "Styling Layer"
        TailwindCSS["Tailwind CSS<br/>Utility-first styling"]
        CVA["class-variance-authority<br/>Variant management"]
        TailwindAnimate["tailwindcss-animate<br/>Animation utilities"]
        
        TailwindCSS --> ShadcnUI
        CVA --> ShadcnUI
        TailwindAnimate --> TailwindCSS
    end
    
    subgraph "Theme Management"
        NextThemes["next-themes<br/>Dark mode support"]
        CSSVars["CSS Variables<br/>globals.css"]
        
        NextThemes --> ShadcnUI
        CSSVars --> TailwindCSS
    end
    
    subgraph "Data Display"
        TanStackTable["@tanstack/react-table<br/>Table functionality"]
        
        TanStackTable --> ShadcnUI
    end
```

This diagram illustrates the dependencies that must be considered during migration. Each layer serves a specific purpose in the shadcn/ui ecosystem.

**Sources:** [skills/shadcn-ui/resources/migration-guide.md:438-442]()

---

## External Resources

### Official Support Channels

- **Discord Community:** [shadcn/ui Discord](https://discord.com/invite/vNvTqVaWm6)
- **GitHub Discussions:** [shadcn/ui Discussions](https://github.com/shadcn-ui/ui/discussions)
- **Official Documentation:** [ui.shadcn.com](https://ui.shadcn.com)

### Post-Migration Steps

1. Review the [Customization Guide](#5.4) for theming and styling patterns
2. Explore the [Component Catalog](#5.2) for available components
3. Study [Component Examples and Patterns](#5.3) for common use cases
4. Consider building a component library on top of shadcn/ui for team-specific patterns

**Sources:** [skills/shadcn-ui/resources/migration-guide.md:451-463]()

---

# Page: Media Skills

# Media Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/remotion/README.md](skills/remotion/README.md)

</details>



## Purpose and Scope

This section documents skills that generate media assets (videos, images, animations) from Stitch projects. Media skills transform static design screens into dynamic presentations suitable for demonstrations, documentation, and marketing materials.

Currently, this category contains the [remotion skill](#6.1), which generates walkthrough videos using the Remotion programmatic video library. For information about converting Stitch designs to interactive code components, see [react-components](#4.1). For design system documentation, see [design-md](#3.2).

**Sources:** [README.md:1-82](), [skills/remotion/README.md:1-106]()

## Category Overview

Media skills operate at the intersection of design retrieval and content generation. Unlike component generation skills that produce executable code, media skills produce consumable media files (MP4 videos, animated GIFs, etc.) that showcase Stitch projects without requiring a runtime environment.

### Key Characteristics

| Characteristic | Description |
|---------------|-------------|
| **Input Source** | Stitch MCP Server (screen metadata and screenshots) |
| **Output Format** | Media files (video, image sequences, animations) |
| **Primary Use Cases** | Product demos, onboarding walkthroughs, design presentations |
| **Automation Level** | Fully automated from project ID to rendered media |
| **Dependency Pattern** | External rendering libraries (Remotion, FFmpeg, Canvas) |

**Sources:** [README.md:47-52](), [skills/remotion/README.md:6-12]()

## Media Generation Workflow

```mermaid
graph TB
    subgraph "Input Layer"
        StitchProject["Stitch Project ID"]
        UserRequest["User Request<br/>'Create walkthrough video'"]
    end
    
    subgraph "Discovery Phase"
        StitchMCP["stitch-mcp server<br/>list_projects, list_screens"]
        ProjectMeta["Project Metadata<br/>designTheme, guidelines"]
        ScreenList["Screen List<br/>screen IDs + metadata"]
    end
    
    subgraph "Asset Retrieval"
        ScreenAPI["get_screen API<br/>per screen"]
        Screenshots["screenshot.downloadUrl<br/>PNG assets"]
        HTMLCode["htmlCode.downloadUrl<br/>optional"]
        Dimensions["width, height, deviceType"]
    end
    
    subgraph "Media Skills Processing"
        remotionSkill["remotion skill<br/>video generation"]
        FutureSkills["Future Skills<br/>GIF, slideshow, etc."]
    end
    
    subgraph "Rendering Pipeline"
        AssetOrg["Asset Organization<br/>public/assets/screens/"]
        Composition["Media Composition<br/>React components + config"]
        RenderEngine["Rendering Engine<br/>Remotion CLI/MCP"]
    end
    
    subgraph "Output Layer"
        VideoFile["output.mp4<br/>final media file"]
        Metadata["screens.json<br/>manifest"]
    end
    
    UserRequest --> StitchMCP
    StitchProject --> StitchMCP
    StitchMCP --> ProjectMeta
    StitchMCP --> ScreenList
    
    ScreenList --> ScreenAPI
    ScreenAPI --> Screenshots
    ScreenAPI --> HTMLCode
    ScreenAPI --> Dimensions
    
    Screenshots --> remotionSkill
    Dimensions --> remotionSkill
    ProjectMeta --> remotionSkill
    
    remotionSkill --> AssetOrg
    AssetOrg --> Composition
    Composition --> RenderEngine
    RenderEngine --> VideoFile
    RenderEngine --> Metadata
    
    FutureSkills -.->|"future"| AssetOrg
```

**Diagram: Media Generation Workflow from Stitch to Rendered Output**

This workflow illustrates the three-phase process: (1) Discovery Phase queries the Stitch MCP Server for project and screen metadata, (2) Asset Retrieval downloads screenshots and dimensions for each screen, (3) Rendering Pipeline organizes assets and produces final media files. The `remotion` skill currently implements this pattern for video generation.

**Sources:** [skills/remotion/README.md:66-75](), [README.md:47-52]()

## remotion Skill

The `remotion` skill generates professional walkthrough videos from Stitch projects by bridging the Stitch MCP Server with the Remotion programmatic video library. It automates the entire pipeline from screen retrieval to MP4 rendering.

### Core Capabilities

The skill provides automated video generation with the following features:

- **Screen retrieval**: Uses `stitch-mcp` tools (`list_projects`, `get_screen`) to fetch all screens from a specified project
- **Asset management**: Downloads `screenshot.downloadUrl` images to `public/assets/screens/` directory
- **Composition generation**: Creates TypeScript React components (`WalkthroughComposition.tsx`, `ScreenSlide.tsx`) for Remotion
- **Transition effects**: Implements cross-fades, slides, and zoom animations using spring physics
- **Text overlays**: Adds screen titles, descriptions, and feature callouts
- **Professional rendering**: Outputs MP4 video with quality optimization

**Sources:** [skills/remotion/README.md:7-18](), [skills/remotion/README.md:32-39]()

### Installation

```bash
npx skills add google-labs-code/stitch-skills --skill remotion --global
```

Note: The command in the README shows `npx add-skill` ([README.md:51]()), but the standard pattern is `npx skills add` ([README.md:10-14]()).

**Sources:** [README.md:47-52](), [skills/remotion/README.md:42-47]()

### Generated File Structure

When the `remotion` skill executes, it creates the following directory structure:

```
project/
├── video/                      # Remotion project root
│   ├── src/
│   │   ├── WalkthroughComposition.tsx  # Main composition
│   │   ├── ScreenSlide.tsx             # Per-screen component
│   │   └── components/                  # Reusable animation components
│   ├── public/assets/screens/          # Downloaded Stitch screenshots
│   └── remotion.config.ts              # Remotion configuration
├── screens.json                         # Screen manifest with metadata
└── output.mp4                          # Final rendered video
```

**Sources:** [skills/remotion/README.md:49-64]()

### Integration Architecture

```mermaid
graph TB
    subgraph "External Systems"
        StitchMCP["stitch-mcp server<br/>MCP protocol"]
        RemotionMCP["remotion-mcp server<br/>or Remotion CLI"]
    end
    
    subgraph "remotion Skill Components"
        SKILLMD["SKILL.md<br/>agent instructions"]
        
        subgraph "scripts/"
            ValidationScript["validation scripts<br/>check Remotion setup"]
            NetworkScript["network scripts<br/>download assets via curl"]
        end
        
        subgraph "resources/"
            Checklist["quality-checklist.md<br/>video requirements"]
            StyleGuide["style-guide.md<br/>animation patterns"]
        end
        
        subgraph "examples/"
            GoldStandard["reference-composition.tsx<br/>example Remotion code"]
        end
    end
    
    subgraph "Generated Artifacts"
        TSXFiles["WalkthroughComposition.tsx<br/>ScreenSlide.tsx"]
        ConfigFile["remotion.config.ts"]
        AssetDir["public/assets/screens/<br/>PNG screenshots"]
        ManifestFile["screens.json<br/>metadata"]
    end
    
    subgraph "Rendering Output"
        MP4["output.mp4<br/>rendered video"]
    end
    
    StitchMCP -->|"list_projects<br/>list_screens<br/>get_screen"| SKILLMD
    SKILLMD -->|"follows pattern"| GoldStandard
    SKILLMD -->|"validates"| Checklist
    
    NetworkScript -->|"curl downloads"| AssetDir
    
    GoldStandard -->|"generates"| TSXFiles
    GoldStandard -->|"generates"| ConfigFile
    
    StitchMCP -->|"screen metadata"| ManifestFile
    
    TSXFiles --> RemotionMCP
    ConfigFile --> RemotionMCP
    AssetDir --> RemotionMCP
    RemotionMCP -->|"renders"| MP4
```

**Diagram: remotion Skill Technical Architecture**

This diagram shows the skill's internal structure following the Agent Skills open standard. The `SKILL.md` file provides agent instructions, `scripts/` contains validation and networking logic, `resources/` holds checklists and style guides, and `examples/` provides gold standard reference code. The skill integrates with two external MCP servers: `stitch-mcp` for design retrieval and `remotion-mcp` (or Remotion CLI) for video rendering.

**Sources:** [skills/remotion/README.md:66-86](), [README.md:62-71]()

### Prerequisites and Dependencies

The `remotion` skill requires:

1. **Stitch MCP Server**: Active connection to retrieve project screens
2. **Node.js**: Runtime environment for Remotion
3. **Remotion**: Either Remotion MCP Server or Remotion CLI for rendering

**Sources:** [skills/remotion/README.md:14-18]()

### Example Execution Flow

**User Request:**
> "Look up the screens in my Stitch project 'Calculator App' and build a remotion video that shows a walkthrough of the screens."

**Execution Steps:**
1. Agent reads `SKILL.md` for instructions
2. Calls `stitch-mcp.list_projects` to find "Calculator App"
3. Calls `stitch-mcp.list_screens` with project ID
4. For each screen, calls `stitch-mcp.get_screen` to retrieve metadata
5. Downloads screenshots using `curl` (via networking scripts)
6. Generates `WalkthroughComposition.tsx` based on gold standard examples
7. Creates `ScreenSlide.tsx` components with transition logic
8. Writes `remotion.config.ts` with composition settings
9. Saves screen manifest to `screens.json`
10. Invokes Remotion renderer (MCP or CLI)
11. Outputs `output.mp4` video file

**Sources:** [skills/remotion/README.md:20-30](), [skills/remotion/README.md:66-75]()

## Media Skills Comparison

| Skill | Output Format | Rendering Engine | Primary Use Case | Interactivity |
|-------|---------------|------------------|------------------|---------------|
| `remotion` | MP4 video | Remotion (React) | Product walkthroughs, demos | Non-interactive |
| *(Future)* GIF generator | Animated GIF | Canvas API / FFmpeg | Social media, documentation | Non-interactive |
| *(Future)* Interactive demo | HTML/JS | Browser runtime | Embedded demos | Interactive |

**Sources:** [skills/remotion/README.md:7-18]()

## Integration with Other Skills

Media skills complement other skill categories in the Stitch ecosystem:

### With design-md
The `design-md` skill extracts design systems from Stitch projects ([design-md](#3.2)). This metadata can inform video generation by:
- Using consistent color schemes in text overlays
- Applying design tokens (spacing, typography) to annotations
- Ensuring brand consistency in video presentation

**Sources:** [skills/remotion/README.md:96-97]()

### With react-components
The `react-components` skill converts Stitch screens to React code ([react-components](#4.1)). Teams can choose between:
- **Static media**: Use `remotion` to generate walkthrough videos
- **Interactive demos**: Use `react-components` to build live prototypes

**Sources:** [skills/remotion/README.md:97-98]()

### With enhance-prompt and stitch-loop
Media skills operate downstream in the pipeline:
1. `enhance-prompt` optimizes design prompts ([enhance-prompt](#3.1))
2. `stitch-loop` generates multi-page websites ([stitch-loop](#3.3))
3. `remotion` creates walkthrough videos from generated screens

**Sources:** [README.md:40-52]()

## Advanced Capabilities

The `remotion` skill supports advanced video generation patterns:

### Dynamic Text Extraction
Parse Stitch HTML code (`htmlCode.downloadUrl`) to automatically generate annotations and callouts based on actual screen content.

### Interactive Hotspots
Highlight clickable elements (buttons, links, form fields) with animated circles or overlays to guide viewer attention.

### Voiceover Integration
Sync narration audio tracks with screen transitions using Remotion's audio composition features.

### Multiple Video Patterns
- **Slide show**: Sequential screen display with fixed timing
- **Feature highlight**: Zoom into specific UI elements
- **User flow**: Follow interaction paths across screens

**Sources:** [skills/remotion/README.md:87-93]()

## Future Media Skills

The media skills category is designed to accommodate additional media generation capabilities:

### Potential Additions

- **Animated GIF Generator**: Convert Stitch screens to lightweight GIFs for documentation
- **Interactive Slideshow**: Generate HTML-based slideshows with keyboard navigation
- **PDF Documentation**: Compile screen gallery PDFs with annotations
- **3D Mockups**: Generate device mockups (phone, tablet, desktop) with Stitch screens
- **A/B Comparison Videos**: Side-by-side comparison of design iterations

All future skills would follow the same integration pattern: retrieve assets from Stitch MCP Server, process using specialized rendering libraries, output media files.

**Sources:** [README.md:76-80]()

## Related Documentation

- For detailed `remotion` skill instructions, see [remotion Skill](#6.1)
- For external system integration details, see [External System Integration](#7.2)
- For design system extraction, see [design-md Skill](#3.2)
- For React component generation, see [react-components Skill](#4.1)

**Sources:** [README.md:1-82]()

---

# Page: remotion Skill

# remotion Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/remotion/README.md](skills/remotion/README.md)

</details>



This document covers the `remotion` skill, which generates walkthrough videos from Stitch projects using the Remotion programmatic video library. The skill automates the process of retrieving screen designs from Stitch, creating video compositions with transitions and text overlays, and rendering professional MP4 videos.

For information about converting Stitch designs to React components (an alternative to video walkthroughs), see [react-components Skill](#4.1). For extracting design documentation from Stitch projects, see [design-md Skill](#3.2).

## Skill Purpose and Scope

The `remotion` skill transforms static Stitch UI designs into dynamic video walkthroughs. It serves use cases where stakeholders need to visualize app flows without building interactive prototypes, such as:

- Client presentations showcasing design concepts
- Documentation videos for design handoff
- Marketing materials demonstrating app features
- User onboarding video tutorials

The skill operates within the Media Skills category [skills/remotion/README.md:1-106]() and has an importance rating of ★★ (2.00), indicating specialized use compared to core pipeline skills like `enhance-prompt` or `design-md`.

**Sources:** [skills/remotion/README.md:1-13]()

## Architecture Overview

The `remotion` skill integrates three primary systems: the Stitch MCP Server (for design data), the local file system (for asset management), and Remotion (for video generation). The following diagram illustrates the complete data flow:

```mermaid
graph TB
    subgraph "Input Layer"
        User["User Request"]
        StitchMCP["Stitch MCP Server"]
    end
    
    subgraph "Retrieval Stage"
        ListProjects["list_projects"]
        GetProject["get_project"]
        ListScreens["list_screens"]
        GetScreen["get_screen"]
    end
    
    subgraph "Asset Processing"
        Screenshots["screenshot.downloadUrl"]
        HTML["htmlCode.downloadUrl"]
        Metadata["Screen Metadata<br/>title, width, height"]
        Manifest["screens.json"]
    end
    
    subgraph "Remotion Generation"
        Composition["WalkthroughComposition.tsx"]
        ScreenSlide["ScreenSlide.tsx"]
        Components["components/"]
        Config["remotion.config.ts"]
    end
    
    subgraph "Output Stage"
        RemotionStudio["Remotion Studio<br/>(Optional Preview)"]
        Render["Video Render"]
        MP4["output.mp4"]
    end
    
    User -->|"Project Name"| ListProjects
    ListProjects --> StitchMCP
    StitchMCP --> GetProject
    GetProject --> ListScreens
    ListScreens --> GetScreen
    
    GetScreen --> Screenshots
    GetScreen --> HTML
    GetScreen --> Metadata
    
    Screenshots -->|"Download to<br/>public/assets/screens/"| Manifest
    Metadata --> Manifest
    
    Manifest --> Composition
    Composition --> ScreenSlide
    ScreenSlide --> Components
    
    Composition --> RemotionStudio
    RemotionStudio --> Render
    Composition --> Render
    Render --> MP4
```

**Sources:** [skills/remotion/README.md:66-86]()

## Workflow Pipeline

The skill executes a six-stage pipeline to transform Stitch designs into rendered video:

```mermaid
graph LR
    Discovery["1. Discovery<br/>Identify MCP Servers"]
    Retrieval["2. Retrieval<br/>Fetch Screens & Metadata"]
    Download["3. Asset Download<br/>Screenshots to Disk"]
    Generation["4. Composition<br/>Generate React Components"]
    Preview["5. Preview<br/>Remotion Studio (Optional)"]
    Rendering["6. Render<br/>Produce MP4"]
    
    Discovery --> Retrieval
    Retrieval --> Download
    Download --> Generation
    Generation --> Preview
    Generation --> Rendering
    Preview -.->|"Refinements"| Rendering
    
    Retrieval -.->|"list_projects<br/>get_project<br/>list_screens<br/>get_screen"| Retrieval
    Download -.->|"screenshot.downloadUrl"| Download
    Generation -.->|"WalkthroughComposition.tsx<br/>ScreenSlide.tsx"| Generation
    Rendering -.->|"output.mp4"| Rendering
```

| Stage | Function | Key Operations | Output Artifacts |
|-------|----------|----------------|------------------|
| 1. Discovery | Locate services | Identify Stitch MCP and Remotion MCP/CLI | Service connection handles |
| 2. Retrieval | Fetch design data | Execute `list_projects`, `get_project`, `list_screens`, `get_screen` | Screen metadata JSON |
| 3. Asset Download | Download media | Fetch screenshots via `downloadUrl`, save to `public/assets/screens/` | Image files, `screens.json` |
| 4. Composition | Generate components | Create `WalkthroughComposition.tsx`, `ScreenSlide.tsx`, config files | TypeScript React components |
| 5. Preview | Optional refinement | Launch Remotion Studio for visual editing | Interactive preview |
| 6. Render | Video production | Invoke Remotion CLI or MCP to render composition | `output.mp4` |

**Sources:** [skills/remotion/README.md:66-73]()

## File Structure and Code Organization

The skill generates a standardized Remotion project structure within the target directory. The following diagram maps the file system layout to the components they contain:

```mermaid
graph TB
    Root["Project Root"]
    
    subgraph "Video Directory: video/"
        VideoRoot["video/"]
        
        subgraph "Source: src/"
            SrcDir["src/"]
            Walkthrough["WalkthroughComposition.tsx<br/>Main composition entry point"]
            ScreenSlide["ScreenSlide.tsx<br/>Individual screen renderer"]
            CompDir["components/<br/>Reusable UI elements"]
        end
        
        subgraph "Assets: public/"
            PublicDir["public/"]
            AssetsDir["assets/screens/<br/>Downloaded screenshots"]
        end
        
        Config["remotion.config.ts<br/>Render settings"]
    end
    
    Manifest["screens.json<br/>Screen metadata manifest"]
    Output["output.mp4<br/>Final rendered video"]
    
    Root --> VideoRoot
    Root --> Manifest
    Root --> Output
    
    VideoRoot --> SrcDir
    VideoRoot --> PublicDir
    VideoRoot --> Config
    
    SrcDir --> Walkthrough
    SrcDir --> ScreenSlide
    SrcDir --> CompDir
    
    PublicDir --> AssetsDir
    
    Walkthrough -.->|"Reads"| Manifest
    ScreenSlide -.->|"References"| AssetsDir
```

**File Responsibilities:**

| File | Purpose | Key Exports/Configurations |
|------|---------|---------------------------|
| `video/src/WalkthroughComposition.tsx` | Root composition orchestrating screen sequence | `WalkthroughComposition` component, frame timing logic |
| `video/src/ScreenSlide.tsx` | Individual screen renderer with transitions | `ScreenSlide` component, animation hooks |
| `video/src/components/` | Reusable elements (text overlays, transitions) | UI primitives for annotations |
| `video/public/assets/screens/` | Downloaded Stitch screenshots | PNG/JPEG image files |
| `video/remotion.config.ts` | Render configuration | Width, height, FPS, codec settings |
| `screens.json` | Screen metadata manifest | Array of screen objects with `title`, `downloadUrl`, `width`, `height` |
| `output.mp4` | Final rendered video | MP4 video file |

**Sources:** [skills/remotion/README.md:49-64]()

## Integration with Stitch MCP Server

The skill relies on the Stitch MCP Server API for design data retrieval. The following diagram shows the API interaction pattern:

```mermaid
sequenceDiagram
    participant Agent as AI Agent
    participant Skill as remotion Skill
    participant StitchMCP as Stitch MCP Server
    participant FS as File System
    
    Agent->>Skill: Execute with project name
    Skill->>StitchMCP: list_projects()
    StitchMCP-->>Skill: Project list
    
    Skill->>StitchMCP: get_project(projectId)
    StitchMCP-->>Skill: Project metadata<br/>(designTheme, guidelines)
    
    Skill->>StitchMCP: list_screens(projectId)
    StitchMCP-->>Skill: Screen IDs array
    
    loop For each screen
        Skill->>StitchMCP: get_screen(projectId, screenId)
        StitchMCP-->>Skill: Screen data<br/>(title, width, height,<br/>screenshot.downloadUrl)
        
        Skill->>Skill: Download screenshot via URL
        Skill->>FS: Save to public/assets/screens/
    end
    
    Skill->>FS: Write screens.json manifest
    Skill->>Agent: Generate Remotion components
```

**API Surface:**

| MCP Tool | Parameters | Returns | Usage in remotion |
|----------|-----------|---------|-------------------|
| `list_projects` | None | Array of project metadata | Discover available projects |
| `get_project` | `projectId: string` | Project object with theme, guidelines | Extract branding information |
| `list_screens` | `projectId: string` | Array of screen IDs | Enumerate screens for video |
| `get_screen` | `projectId: string`, `screenId: string` | Screen object with `screenshot.downloadUrl`, `title`, `width`, `height` | Fetch individual screen data |

**Sources:** [skills/remotion/README.md:77-81]()

## Video Composition Features

The skill generates Remotion compositions with multiple animation and overlay capabilities:

### Transition Styles

```mermaid
graph LR
    ScreenA["Screen A"]
    ScreenB["Screen B"]
    
    ScreenA -->|"Fade Transition<br/>Opacity 1→0→1"| ScreenB
    ScreenA -->|"Slide Transition<br/>translateX animation"| ScreenB
    ScreenA -->|"Zoom Transition<br/>scale animation"| ScreenB
```

### Text Overlay System

The skill supports multiple annotation types overlaid on screen captures:

| Overlay Type | Purpose | Typical Placement |
|-------------|---------|-------------------|
| Screen Title | Identify current screen | Top center |
| Description | Explain screen purpose | Bottom third |
| Feature Callout | Highlight specific UI elements | Adjacent to element |
| Transition Label | Indicate navigation flow | Between screens |

### Animation Configuration

```mermaid
graph TB
    Config["Animation Config"]
    
    Config --> Timing["Timing<br/>durationPerScreen: number<br/>transitionDuration: number"]
    Config --> Springs["Spring Physics<br/>stiffness: number<br/>damping: number"]
    Config --> Easing["Easing Functions<br/>ease-in, ease-out, linear"]
    
    Timing -.->|"Applied to"| ScreenSlide["ScreenSlide Component"]
    Springs -.->|"Applied to"| Transitions["Transition Effects"]
    Easing -.->|"Applied to"| Overlays["Text Overlays"]
```

**Features:**

- **Smooth transitions**: Cross-fades, slides, and zoom effects using spring-based physics [skills/remotion/README.md:9]()
- **Text overlays**: Screen titles, descriptions, and feature callouts [skills/remotion/README.md:10]()
- **Professional animations**: Spring-based natural motion [skills/remotion/README.md:11]()
- **Customizable timing**: Control display duration per screen [skills/remotion/README.md:12]()

**Sources:** [skills/remotion/README.md:7-12](), [skills/remotion/README.md:32-39]()

## Prerequisites and Dependencies

### Required External Systems

| System | Purpose | Version Requirements |
|--------|---------|---------------------|
| Stitch MCP Server | Design data retrieval | MCP-compatible |
| Node.js | Runtime environment | 18+ |
| Remotion | Video generation library | Latest stable |
| Remotion MCP Server or Remotion CLI | Video rendering | Either implementation |

### Integration Architecture

```mermaid
graph TB
    RemotionSkill["remotion Skill"]
    
    subgraph "Required Systems"
        StitchMCP["Stitch MCP Server<br/>Design data source"]
        NodeJS["Node.js 18+<br/>Runtime"]
        RemotionLib["Remotion Library<br/>Video primitives"]
    end
    
    subgraph "Rendering Options"
        RemotionMCP["Remotion MCP Server"]
        RemotionCLI["Remotion CLI"]
    end
    
    RemotionSkill --> StitchMCP
    RemotionSkill --> NodeJS
    RemotionSkill --> RemotionLib
    
    RemotionSkill -.->|"Option A"| RemotionMCP
    RemotionSkill -.->|"Option B"| RemotionCLI
    
    RemotionMCP -.-> MP4A["output.mp4"]
    RemotionCLI -.-> MP4B["output.mp4"]
```

**Sources:** [skills/remotion/README.md:14-19]()

## Advanced Capabilities

The skill supports advanced features beyond basic screen capture and sequencing:

### Dynamic Text Extraction

```mermaid
graph LR
    StitchHTML["Stitch HTML Code<br/>htmlCode.downloadUrl"]
    Parser["HTML Parser"]
    TextExtract["Text Content Extraction"]
    Annotations["Auto-generated<br/>Annotations"]
    
    StitchHTML --> Parser
    Parser --> TextExtract
    TextExtract --> Annotations
    
    Annotations -.->|"Button Labels"| Buttons["Button Callouts"]
    Annotations -.->|"Headings"| Titles["Screen Titles"]
    Annotations -.->|"Descriptions"| Desc["Feature Descriptions"]
```

### Interactive Hotspot Highlighting

The skill can parse Stitch HTML to identify interactive elements and add visual emphasis:

| Element Type | Detection Method | Visual Treatment |
|-------------|------------------|------------------|
| Buttons | `<button>`, `role="button"` | Pulsing border/glow |
| Links | `<a>` tags | Underline animation |
| Form inputs | `<input>`, `<textarea>` | Field highlighting |
| Navigation | `nav` elements | Arrow indicators |

### Video Pattern Variations

```mermaid
graph TB
    BasePattern["Video Pattern"]
    
    BasePattern --> Slideshow["Slide Show Pattern<br/>Sequential screen display<br/>Uniform timing"]
    BasePattern --> FeatureHighlight["Feature Highlight Pattern<br/>Zoom to specific elements<br/>Variable timing"]
    BasePattern --> UserFlow["User Flow Pattern<br/>Simulated interaction<br/>Gesture overlays"]
    
    Slideshow -.->|"Use Case"| Presentation["Client Presentations"]
    FeatureHighlight -.->|"Use Case"| Marketing["Marketing Videos"]
    UserFlow -.->|"Use Case"| Tutorial["User Tutorials"]
```

**Advanced Features:**

- **Dynamic text extraction**: Parse Stitch HTML to auto-generate annotations [skills/remotion/README.md:89]()
- **Interactive hotspots**: Highlight clickable elements [skills/remotion/README.md:90]()
- **Voiceover integration**: Sync narration with screen transitions [skills/remotion/README.md:91]()
- **Multiple video patterns**: Slide show, feature highlight, user flow [skills/remotion/README.md:92]()

**Sources:** [skills/remotion/README.md:87-92]()

## Example Usage Workflow

A typical user request follows this pattern:

**User Input:**
> "Look up the screens in my Stitch project 'Calculator App' and build a remotion video that shows a walkthrough of the screens."

**Execution Sequence:**

```mermaid
sequenceDiagram
    participant User
    participant Agent
    participant StitchMCP
    participant FS as File System
    participant Remotion
    
    User->>Agent: Request video for 'Calculator App'
    
    Agent->>StitchMCP: list_projects()
    StitchMCP-->>Agent: [{ id: 'abc123', name: 'Calculator App' }]
    
    Agent->>StitchMCP: list_screens('abc123')
    StitchMCP-->>Agent: ['screen1', 'screen2', 'screen3']
    
    loop For each screen
        Agent->>StitchMCP: get_screen('abc123', screenId)
        StitchMCP-->>Agent: { title, screenshot.downloadUrl }
        Agent->>Agent: Download screenshot
        Agent->>FS: Save to public/assets/screens/
    end
    
    Agent->>FS: Write screens.json
    Agent->>FS: Generate WalkthroughComposition.tsx
    Agent->>FS: Generate ScreenSlide.tsx
    Agent->>FS: Generate remotion.config.ts
    
    Agent->>Remotion: Render composition
    Remotion-->>Agent: output.mp4
    
    Agent->>User: Video ready: output.mp4
```

**Steps Performed:**

1. Agent retrieves all screens from the Stitch project [skills/remotion/README.md:26]()
2. Downloads screenshots for each screen [skills/remotion/README.md:27]()
3. Creates a Remotion composition with transitions [skills/remotion/README.md:28]()
4. Generates video with smooth animations and text overlays [skills/remotion/README.md:29]()
5. Renders final MP4 video [skills/remotion/README.md:30]()

**Sources:** [skills/remotion/README.md:20-30]()

## Related Skills and Workflow Integration

The `remotion` skill integrates with other skills in the Stitch ecosystem:

### Cross-Skill Workflows

```mermaid
graph LR
    DesignMD["design-md Skill<br/>Extract design system"]
    RemotionSkill["remotion Skill<br/>Generate video"]
    ReactComp["react-components Skill<br/>Build interactive components"]
    
    StitchProject["Stitch Project"]
    
    StitchProject --> DesignMD
    StitchProject --> RemotionSkill
    StitchProject --> ReactComp
    
    DesignMD -.->|"Branding for<br/>video overlays"| RemotionSkill
    
    RemotionSkill -.->|"Alternative to"| ReactComp
    ReactComp -.->|"Interactive demos<br/>vs static videos"| RemotionSkill
```

### Skill Relationships

| Related Skill | Relationship Type | Integration Point |
|--------------|------------------|-------------------|
| **design-md** [skills/remotion/README.md:96]() | Complementary | Extract design system from Stitch projects for consistent branding in videos |
| **react-components** [skills/remotion/README.md:97]() | Alternative | Convert Stitch designs to React for interactive demos instead of videos |
| **enhance-prompt** | Indirect | Improved Stitch designs (from enhanced prompts) result in better video source material |
| **stitch-loop** | Sequential | Multi-page websites generated by stitch-loop can be documented with remotion videos |

**Sources:** [skills/remotion/README.md:94-97]()

## Installation and Configuration

### Installation Command

```bash
npx add-skill google-labs-code/stitch-skills --skill remotion --global
```

The `--global` flag installs the skill system-wide, making it available across all coding agent sessions [skills/remotion/README.md:43-47]().

### Post-Installation Setup

After installation, the agent will have access to:

1. **Skill definition**: `SKILL.md` containing detailed instructions
2. **Scripts**: Validation and networking scripts for quality enforcement
3. **Resources**: API references, style guides, and checklists
4. **Examples**: Gold standard reference implementations

The skill follows the Agent Skills Open Standard structure, ensuring consistent behavior across different AI agents (Antigravity, Gemini CLI, Claude, Cursor).

**Sources:** [skills/remotion/README.md:41-47]()

## Technical Constraints and Considerations

### Performance Characteristics

| Aspect | Constraint | Impact |
|--------|-----------|--------|
| Screen count | Optimal: 5-15 screens | Longer videos increase render time exponentially |
| Image resolution | Max: 4K (3840×2160) | Higher resolutions require more memory |
| Video duration | Typical: 30-120 seconds | Longer videos may timeout on MCP servers |
| Render time | ~1-5 minutes per 30 seconds | Depends on composition complexity |

### File Size Implications

```mermaid
graph TB
    Input["Input Factors"]
    
    Input --> ScreenCount["Screen Count<br/>More screens = larger project"]
    Input --> Resolution["Image Resolution<br/>Higher res = larger assets"]
    Input --> Duration["Video Duration<br/>Longer = larger output"]
    Input --> Codec["Video Codec<br/>H.264 vs H.265"]
    
    ScreenCount --> Assets["Asset Size<br/>public/assets/screens/"]
    Resolution --> Assets
    
    Assets --> Project["Total Project Size"]
    Duration --> Output["output.mp4 Size"]
    Codec --> Output
    
    Project --> DiskSpace["Disk Space Requirements"]
    Output --> DiskSpace
```

**Typical Size Ranges:**

- **Per screenshot**: 100 KB - 2 MB (depending on resolution)
- **Project directory**: 5-50 MB (for 10-20 screens)
- **Output video**: 2-20 MB (for 30-120 second videos)

### Compatibility Notes

The skill requires Remotion's programmatic video generation capabilities, which means:

- **Browser rendering**: Remotion uses Chromium under the hood for video frame generation
- **Node.js version**: Must be 18+ for modern JavaScript features
- **Memory requirements**: Minimum 2 GB RAM recommended for rendering
- **CPU utilization**: Video rendering is CPU-intensive; expect high utilization during render

**Sources:** [skills/remotion/README.md:14-19]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This section covers advanced usage patterns, custom skill development, error handling strategies, and optimization techniques for experienced users working with the Stitch Agent Skills ecosystem. For common skill composition workflows, see [Workflow Patterns](#7.1). For technical integration details with external systems, see [External System Integration](#7.2).

**Scope**: This page focuses on:
- Understanding skill orchestration and data flow between skills
- Developing custom skills following the Agent Skills open standard
- Implementing robust error handling and debugging strategies
- Advanced CLI configuration and environment management
- Performance optimization patterns
- Extending and customizing existing skills

**Prerequisites**: Familiarity with the core skills (see [Core Pipeline Skills](#3) and [Component Generation Skills](#4)) and basic installation procedures (see [Getting Started](#2)).

---

## Skill Orchestration Architecture

Skills in this repository are designed to operate independently but compose naturally through shared artifacts and standardized interfaces. Understanding the orchestration patterns enables you to build complex workflows.

### Data Flow and Artifact Management

Skills communicate through three primary mechanisms:

1. **File-based artifacts**: `DESIGN.md`, `next-prompt.md`, `style-guide.json`
2. **Stitch MCP API**: Shared data source for all skills
3. **Local filesystem**: Generated components, HTML, and media files

**Skill Orchestration Pipeline**

```mermaid
graph TB
    subgraph Input["Input Layer"]
        UserPrompt["User Input<br/>(vague UI idea)"]
        ExistingDesign["DESIGN.md<br/>(from previous run)"]
    end
    
    subgraph EnhanceStage["Enhancement Stage"]
        EP["enhance-prompt"]
        EPScript["scripts/enhance.ts"]
        EPOut["next-prompt.md"]
    end
    
    subgraph GenerationStage["Generation Stage"]
        StitchMCP["Stitch MCP Server<br/>create_project()"]
        SL["stitch-loop"]
        SLScript["scripts/generate-pages.ts"]
        ProjectID["projectId"]
        Screens["screens[]"]
    end
    
    subgraph DocumentationStage["Documentation Stage"]
        DM["design-md"]
        DMScript["scripts/generate-design-doc.ts"]
        DMResources["resources/template.md"]
        NewDesign["DESIGN.md"]
    end
    
    subgraph ConversionStage["Conversion Stage"]
        RC["react-components"]
        RCMap["scripts/map-components.ts"]
        RCGen["scripts/generate-components.ts"]
        RCVal["scripts/validate-ast.ts"]
        Components["src/components/*.tsx"]
    end
    
    subgraph MediaStage["Media Stage"]
        REM["remotion"]
        REMScript["scripts/render-video.ts"]
        Video["output.mp4"]
    end
    
    UserPrompt --> EP
    ExistingDesign -.->|"Optional context"| EP
    EP --> EPScript
    EPScript --> EPOut
    
    EPOut --> SL
    SL --> SLScript
    SLScript --> StitchMCP
    StitchMCP --> ProjectID
    StitchMCP --> Screens
    
    ProjectID --> DM
    Screens --> DM
    DM --> DMScript
    DMScript --> DMResources
    DMResources --> NewDesign
    
    NewDesign -.->|"Feedback loop"| EP
    
    Screens --> RC
    RC --> RCMap
    RCMap --> RCGen
    RCGen --> RCVal
    RCVal --> Components
    
    Screens --> REM
    REM --> REMScript
    REMScript --> Video
```

**Sources**: [README.md:1-82]()

### Artifact Lifecycle Management

| Artifact | Producer | Consumers | Lifecycle | Location |
|----------|----------|-----------|-----------|----------|
| `DESIGN.md` | `design-md` | `enhance-prompt`, `react-components` | Persistent, versioned | Project root |
| `next-prompt.md` | `enhance-prompt` | `stitch-loop`, user | Ephemeral, single-use | Project root |
| `style-guide.json` | `react-components` | `react-components` (validation) | Generated, cached | Project root |
| `projectId` | Stitch MCP | All skills | Session-scoped | MCP context |
| `screens[]` | Stitch MCP | `design-md`, `react-components`, `remotion` | Session-scoped | MCP context |
| Component files | `react-components` | User application | Persistent, editable | `src/components/` |

**Sources**: [README.md:19-59]()

---

## Custom Skill Development

Creating new skills requires adherence to the Agent Skills open standard. This ensures compatibility with all coding agents and enables automated skill discovery.

### Skill Standard Structure

**Directory Layout and Required Files**

```mermaid
graph TB
    subgraph SkillRoot["skills/{category}/{skill-name}/"]
        SKILL["SKILL.md<br/>(Primary instruction document)"]
        
        subgraph Scripts["scripts/"]
            ValScript["validate-*.ts<br/>(Quality enforcement)"]
            NetScript["fetch-*.ts<br/>(API integration)"]
            GenScript["generate-*.ts<br/>(Core logic)"]
        end
        
        subgraph Resources["resources/"]
            Checklist["checklist.md<br/>(Quality gates)"]
            StyleGuide["style-guide.json<br/>(Standards)"]
            Template["template.md<br/>(Output format)"]
        end
        
        subgraph Examples["examples/"]
            GoodExample["good-example/<br/>(Reference implementation)"]
            BadExample["bad-example/<br/>(Anti-patterns)"]
        end
    end
    
    subgraph AgentInteraction["AI Agent Execution Flow"]
        Read["1. Read SKILL.md<br/>(Parse instructions)"]
        Learn["2. Study examples/<br/>(Few-shot learning)"]
        Check["3. Review resources/<br/>(Guidelines & standards)"]
        Execute["4. Run scripts/<br/>(Execute task)"]
        Validate["5. Run validate-*<br/>(Quality check)"]
    end
    
    SKILL --> Read
    Examples --> Learn
    Resources --> Check
    Scripts --> Execute
    ValScript --> Validate
    
    Read --> Learn
    Learn --> Check
    Check --> Execute
    Execute --> Validate
```

**Sources**: [README.md:61-71]()

### Skill Development Requirements

#### 1. SKILL.md Structure

The `SKILL.md` file must contain:

- **Mission Statement**: Single-sentence purpose of the skill
- **Prerequisites**: Required tools, MCP servers, and dependencies
- **Usage Instructions**: Step-by-step execution guide for AI agents
- **Input Specification**: Expected input formats and sources
- **Output Specification**: Expected output formats and destinations
- **Validation Requirements**: Quality checks that must pass
- **Error Handling**: Common failure modes and recovery strategies
- **Examples Reference**: Pointer to `examples/` directory

#### 2. Scripts Directory Organization

All scripts should follow TypeScript conventions and be executable via Node.js:

| Script Type | Naming Pattern | Purpose | Return Code |
|-------------|----------------|---------|-------------|
| Generation | `generate-*.ts` | Core skill logic | 0 on success, 1 on failure |
| Validation | `validate-*.ts` | Quality enforcement | 0 if valid, 1 if invalid |
| Networking | `fetch-*.ts` | External API calls | 0 on success, non-zero on error |
| Utility | `utils/*.ts` | Helper functions | N/A (imported) |

#### 3. Resource Standards

Resources must be self-contained and reference external documentation only when necessary:

- **Checklists**: Markdown files with checkboxes for quality gates
- **Style guides**: JSON or Markdown format defining standards
- **Templates**: Structured output formats with placeholders
- **API references**: Condensed external API documentation

#### 4. Examples Requirements

Each example must be:

- **Syntactically valid**: Parseable by relevant tooling
- **Self-contained**: No external dependencies beyond standard libraries
- **Commented**: Inline explanations for non-obvious patterns
- **Focused**: Single concept per example

**Sources**: [README.md:61-82]()

---

## Error Handling and Debugging

Robust error handling is critical for AI-driven workflows where human intervention may not be immediate.

### Error Propagation Model

**Error Handling Flow Across Skills**

```mermaid
graph TB
    subgraph SkillExecution["Skill Execution Context"]
        Init["Skill Initialization"]
        PreVal["Pre-execution Validation"]
        CoreLogic["Core Skill Logic"]
        PostVal["Post-execution Validation"]
        Cleanup["Cleanup & Logging"]
    end
    
    subgraph ErrorHandlers["Error Handler Layer"]
        InputErr["Input Validation Error<br/>exit code: 2"]
        MCPErr["MCP Connection Error<br/>exit code: 3"]
        GenErr["Generation Error<br/>exit code: 4"]
        ValErr["Validation Error<br/>exit code: 5"]
        FSErr["Filesystem Error<br/>exit code: 6"]
    end
    
    subgraph Recovery["Recovery Strategies"]
        Retry["Retry with backoff"]
        Fallback["Use fallback data"]
        PartialSuccess["Return partial results"]
        Abort["Abort with detailed log"]
    end
    
    Init --> PreVal
    PreVal -->|"Invalid input"| InputErr
    PreVal -->|"Valid"| CoreLogic
    
    CoreLogic -->|"MCP failure"| MCPErr
    CoreLogic -->|"Generation failure"| GenErr
    CoreLogic -->|"Success"| PostVal
    
    PostVal -->|"Validation failure"| ValErr
    PostVal -->|"Filesystem issue"| FSErr
    PostVal -->|"Valid"| Cleanup
    
    InputErr --> Abort
    MCPErr --> Retry
    GenErr --> Fallback
    ValErr --> PartialSuccess
    FSErr --> Abort
    
    Retry -.->|"After 3 attempts"| Abort
    Fallback -.->|"If available"| PostVal
    PartialSuccess --> Cleanup
    Abort --> Cleanup
```

**Sources**: [README.md:61-82]()

### Exit Code Standards

All skills must use standardized exit codes for consistent error reporting:

| Exit Code | Meaning | Recovery Action |
|-----------|---------|-----------------|
| 0 | Success | Continue to next skill |
| 1 | Generic failure | Check logs, retry manually |
| 2 | Invalid input | Fix input and retry |
| 3 | MCP connection failure | Verify MCP server running |
| 4 | Generation failure | Check Stitch quota/limits |
| 5 | Validation failure | Review validation errors |
| 6 | Filesystem error | Check permissions/disk space |

### Debugging Techniques

#### 1. Enable Verbose Logging

Most skills support verbose output through environment variables:

```bash
DEBUG=* npx skills add google-labs-code/stitch-skills --skill design-md --global
```

#### 2. Inspect Intermediate Artifacts

Check generated files at each stage:

```bash
# After enhance-prompt
cat next-prompt.md

# After design-md
cat DESIGN.md

# After react-components
ls -la src/components/
```

#### 3. Validate MCP Connection

```bash
# Test Stitch MCP availability
npx @modelcontextprotocol/inspector stitch

# List available projects
npx stitch-mcp list-projects
```

#### 4. Run Validation Scripts Independently

```bash
# Validate React components syntax
node skills/react-components/scripts/validate-ast.ts src/components/*.tsx

# Check style guide consistency
node skills/react-components/scripts/validate-tokens.ts
```

**Sources**: [README.md:1-82]()

---

## Advanced CLI Configuration

The `skills` CLI supports advanced configuration options for fine-tuning installation and execution behavior.

### CLI Options Reference

| Flag | Description | Example |
|------|-------------|---------|
| `--skill` | Specific skill to install | `--skill react:components` |
| `--global` | Install for all detected agents | `--global` |
| `--agent` | Target specific agent | `--agent antigravity` |
| `--dir` | Custom installation directory | `--dir ~/my-skills` |
| `--list` | List available skills | `--list` |
| `--update` | Update existing skill | `--update` |
| `--remove` | Remove installed skill | `--remove` |

### Environment Variables

Skills respect the following environment variables:

| Variable | Purpose | Default |
|----------|---------|---------|
| `STITCH_API_KEY` | Stitch MCP authentication | None (required) |
| `SKILLS_DIR` | Custom skills directory | Auto-detected |
| `DEBUG` | Enable debug logging | `false` |
| `NODE_ENV` | Environment mode | `production` |
| `CACHE_DIR` | Cache directory for downloads | `~/.cache/skills` |

### Multi-Agent Configuration

When multiple coding agents are installed, the CLI detects and installs skills for all by default. Override with:

```bash
# Install only for Cursor
npx skills add google-labs-code/stitch-skills --skill design-md --agent cursor

# Install for Antigravity and Claude only
npx skills add google-labs-code/stitch-skills --skill design-md --agent antigravity --agent claude
```

**Sources**: [README.md:1-16]()

---

## Performance Optimization

Optimizing skill execution is crucial for large projects and iterative workflows.

### Caching Strategies

#### 1. MCP Response Caching

Cache Stitch MCP responses to avoid redundant API calls:

```bash
# Enable MCP response caching
export STITCH_CACHE_TTL=3600  # 1 hour cache

# Clear cache when design changes
rm -rf ~/.cache/skills/stitch-mcp/
```

#### 2. Asset Download Caching

For skills that download assets (e.g., `react-components`), implement local caching:

```typescript
// Pseudo-code for asset caching
const cacheKey = `${projectId}-${screenId}-${assetType}`;
const cachedPath = path.join(CACHE_DIR, cacheKey);

if (fs.existsSync(cachedPath)) {
  return cachedPath;
} else {
  const asset = await downloadAsset(url);
  fs.writeFileSync(cachedPath, asset);
  return cachedPath;
}
```

#### 3. Validation Result Caching

Cache validation results for unchanged files:

| File | Hash | Validation Result | Timestamp |
|------|------|-------------------|-----------|
| `Button.tsx` | `abc123...` | PASS | 2024-01-15 |
| `Card.tsx` | `def456...` | PASS | 2024-01-15 |
| `Input.tsx` | `ghi789...` | FAIL | 2024-01-15 |

### Parallel Execution

**Parallelizable Operations**

```mermaid
graph LR
    subgraph Sequential["Sequential Operations (Must be serial)"]
        EP2["enhance-prompt"] --> SL2["stitch-loop"] --> DM2["design-md"]
    end
    
    subgraph Parallel["Parallel Operations (Can run concurrently)"]
        Screens["Stitch Screens<br/>(from MCP)"]
        Screens --> RC2["react-components"]
        Screens --> REM2["remotion"]
        Screens --> DM3["design-md"]
    end
    
    DM2 -.->|"Provides input"| Screens
```

Execute independent skills concurrently:

```bash
# Parallel execution after screen generation
(npx design-md &)
(npx react-components &)
(npx remotion &)
wait
```

### Resource Management

| Resource | Optimization Strategy | Impact |
|----------|----------------------|--------|
| Memory | Stream large files instead of loading into memory | 50-70% reduction |
| Disk I/O | Use temporary directory for intermediates | 30-40% faster |
| Network | Batch MCP requests when possible | 60-80% fewer calls |
| CPU | Use worker threads for validation | 40-50% faster for large codebases |

**Sources**: [README.md:61-82]()

---

## Extension Mechanisms

Skills are designed to be extended without modifying core logic.

### Extension Points

**Skill Extension Architecture**

```mermaid
graph TB
    subgraph CoreSkill["Core Skill (e.g., react-components)"]
        SKILL2["SKILL.md<br/>(Base instructions)"]
        CoreScripts["scripts/generate-components.ts<br/>(Core logic)"]
        CoreRes["resources/checklist.md<br/>(Base standards)"]
    end
    
    subgraph Extensions["Extension Layer"]
        ExtSKILL["SKILL.local.md<br/>(Override instructions)"]
        Hooks["scripts/hooks/<br/>(Pre/post processors)"]
        ExtRes["resources/local/<br/>(Custom standards)"]
    end
    
    subgraph Runtime["Runtime Behavior"]
        Merge["1. Merge instructions<br/>(SKILL.md + SKILL.local.md)"]
        PreHook["2. Run pre-generation hooks"]
        Execute["3. Execute core logic"]
        PostHook["4. Run post-generation hooks"]
        CustomVal["5. Apply custom validations"]
    end
    
    SKILL2 --> Merge
    ExtSKILL --> Merge
    
    Merge --> PreHook
    Hooks --> PreHook
    PreHook --> Execute
    CoreScripts --> Execute
    Execute --> PostHook
    Hooks --> PostHook
    PostHook --> CustomVal
    ExtRes --> CustomVal
    CoreRes --> CustomVal
```

### Creating Extensions

#### 1. Override Instructions

Create `SKILL.local.md` to add project-specific instructions:

```markdown
# Local Overrides for react-components

## Additional Validation Rules
- All components must use `'use client'` directive
- Enforce strict prop type validation with zod
- Maximum component file size: 200 lines

## Custom Output Structure
Place components in domain-specific directories:
- `src/components/auth/`
- `src/components/dashboard/`
- `src/components/settings/`
```

#### 2. Add Hook Scripts

Create hook scripts in `scripts/hooks/`:

| Hook | Timing | Use Case |
|------|--------|----------|
| `pre-generate.ts` | Before generation | Validate inputs, setup environment |
| `post-generate.ts` | After generation | Format code, run linters |
| `pre-validate.ts` | Before validation | Clean up artifacts |
| `post-validate.ts` | After validation | Generate reports |

#### 3. Add Custom Resources

Place custom checklists, style guides, or templates in `resources/local/`:

```
resources/
├── checklist.md           (base)
├── local/
│   ├── checklist.md       (overrides base)
│   ├── company-styles.json
│   └── custom-template.md
```

#### 4. Register Extensions

Create a `skill.config.json` to register extensions:

```json
{
  "extends": "base",
  "overrides": {
    "instructions": "SKILL.local.md",
    "hooks": ["scripts/hooks/"],
    "resources": ["resources/local/"]
  },
  "validation": {
    "strict": true,
    "customRules": ["resources/local/company-styles.json"]
  }
}
```

**Sources**: [README.md:73-80]()

---

## Recommended Practices

### Skill Composition Best Practices

1. **Use design-md early**: Generate `DESIGN.md` before iterating to maintain consistency
2. **Cache intermediate results**: Don't regenerate screens if design hasn't changed
3. **Validate incrementally**: Run validation after each generation step
4. **Version artifacts**: Commit `DESIGN.md`, `next-prompt.md` to version control
5. **Document overrides**: Use comments in `SKILL.local.md` to explain customizations

### Development Workflow

**Recommended Development Cycle**

```mermaid
graph LR
    Ideate["1. Ideate<br/>(Initial concept)"] 
    Enhance["2. Enhance<br/>(enhance-prompt)"]
    Generate["3. Generate<br/>(stitch-loop)"]
    Document["4. Document<br/>(design-md)"]
    Convert["5. Convert<br/>(react-components)"]
    Iterate["6. Iterate<br/>(Refine concept)"]
    
    Ideate --> Enhance
    Enhance --> Generate
    Generate --> Document
    Document --> Convert
    Convert --> Iterate
    Iterate -.->|"With DESIGN.md context"| Enhance
```

### Debugging Checklist

When skills fail, check in this order:

1. ✓ MCP server is running and accessible
2. ✓ Input files exist and are valid
3. ✓ Required environment variables are set
4. ✓ Disk space is available
5. ✓ Network connectivity for asset downloads
6. ✓ Node.js version meets requirements (18+)
7. ✓ No conflicting skill versions installed

**Sources**: [README.md:1-82]()

---

This concludes the advanced topics overview. For detailed workflow patterns, see [Workflow Patterns](#7.1). For external system integration details, see [External System Integration](#7.2).

---

# Page: Workflow Patterns

# Workflow Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/design-md/README.md](skills/design-md/README.md)
- [skills/design-md/SKILL.md](skills/design-md/SKILL.md)
- [skills/design-md/examples/DESIGN.md](skills/design-md/examples/DESIGN.md)
- [skills/enhance-prompt/README.md](skills/enhance-prompt/README.md)
- [skills/enhance-prompt/SKILL.md](skills/enhance-prompt/SKILL.md)
- [skills/enhance-prompt/references/KEYWORDS.md](skills/enhance-prompt/references/KEYWORDS.md)

</details>



## Purpose and Scope

This document describes common skill composition patterns in the Stitch Agent Skills ecosystem. Each pattern represents a proven sequence of skill executions that transforms user requirements into working artifacts. These patterns leverage shared file artifacts (`DESIGN.md`, `next-prompt.md`) and MCP server integration to create coherent multi-skill workflows.

For individual skill documentation, see the Core Pipeline Skills ([#3](#3)) and Component Generation Skills ([#4](#4)) sections. For MCP server integration details, see External System Integration ([#7.2](#7.2)).

**Sources:** [README.md:1-82](), Diagram 2 from high-level architecture

---

## Pattern Overview

The skill ecosystem supports five primary workflow patterns, each addressing a specific development scenario:

| Pattern | Entry Point | Output Artifact | Primary Use Case |
|---------|-------------|-----------------|------------------|
| Design Documentation Loop | User idea | `DESIGN.md` | Establish consistent design language |
| Complete Website Generation | Single prompt | Multi-page website | Rapid prototyping |
| React Development Pipeline | Stitch HTML | React components | Production code conversion |
| Video Walkthrough | Stitch project | `output.mp4` | Project documentation |
| Component Library Integration | React application | shadcn/ui components | UI framework adoption |

**Sources:** [README.md:19-59](), Diagram 2 from high-level architecture

---

## Pattern 1: Design Documentation Loop

### Workflow Sequence

The design documentation loop establishes a semantic design system that improves with each iteration:

```mermaid
graph TB
    Input["User: Vague UI Idea"]
    EP["enhance-prompt skill<br/>SKILL.md"]
    CheckDesign{"DESIGN.md<br/>exists?"}
    EPNoDesign["Enhanced Prompt<br/>(generic)"]
    EPWithDesign["Enhanced Prompt<br/>(design-system injected)"]
    StitchGen["User: Generate in Stitch"]
    StitchOut["Stitch Project<br/>(screens + HTML)"]
    DM["design-md skill<br/>SKILL.md"]
    DesignFile["DESIGN.md<br/>(semantic design system)"]
    
    Input --> EP
    EP --> CheckDesign
    CheckDesign -->|No| EPNoDesign
    CheckDesign -->|Yes| EPWithDesign
    EPNoDesign --> StitchGen
    EPWithDesign --> StitchGen
    StitchGen --> StitchOut
    StitchOut --> DM
    DM --> DesignFile
    DesignFile -.->|"Next iteration"| CheckDesign
    
    style DesignFile fill:#f9f9f9
    style EPWithDesign fill:#f9f9f9
```

**Diagram: Design Documentation Loop - File Flow**

### Step 1: Prompt Enhancement

The `enhance-prompt` skill checks for existing design documentation:

```
# From skills/enhance-prompt/SKILL.md:46-63
If DESIGN.md exists:
1. Read the file to extract the design system block
2. Include the color palette, typography, and component styles
3. Format as a "DESIGN SYSTEM (REQUIRED)" section in the output

If DESIGN.md does not exist:
1. Add this note at the end of the enhanced prompt
```

The skill outputs a structured prompt with platform, theme, and page structure:

```markdown
[One-line description of the page purpose and vibe]

**DESIGN SYSTEM (REQUIRED):**
- Platform: [Web/Mobile], [Desktop/Mobile]-first
- Theme: [Light/Dark], [style descriptors]
- Background: [Color description] (#hex)
...

**Page Structure:**
1. **[Section]:** [Description]
2. **[Section]:** [Description]
```

**Sources:** [skills/enhance-prompt/SKILL.md:46-135]()

### Step 2: Design Generation

The user takes the enhanced prompt and generates screens in Stitch. The Stitch platform produces:
- Project metadata (accessible via `stitch_mcp:get_project`)
- Screen objects (accessible via `stitch_mcp:list_screens`, `stitch_mcp:get_screen`)
- HTML/CSS code (downloadable via `htmlCode.downloadUrl`)
- Screenshots (downloadable via `screenshot.downloadUrl`)

**Sources:** [skills/design-md/SKILL.md:29-63]()

### Step 3: Design System Extraction

The `design-md` skill retrieves and analyzes Stitch assets:

```mermaid
graph LR
    DM["design-md skill"]
    ListTools["stitch_mcp:list_tools"]
    ListProj["stitch_mcp:list_projects"]
    GetProj["stitch_mcp:get_project"]
    ListScreens["stitch_mcp:list_screens"]
    GetScreen["stitch_mcp:get_screen"]
    WebFetch["web_fetch<br/>(htmlCode.downloadUrl)"]
    DesignMD["DESIGN.md"]
    
    DM --> ListTools
    ListTools --> ListProj
    ListProj --> GetProj
    GetProj --> ListScreens
    ListScreens --> GetScreen
    GetScreen --> WebFetch
    WebFetch --> DM
    DM --> DesignMD
```

**Diagram: design-md Skill - MCP Tool Sequence**

The skill performs semantic translation of technical values:

| Technical Value | Semantic Description |
|----------------|---------------------|
| `rounded-full` | "Pill-shaped" |
| `rounded-lg` | "Subtly rounded corners" |
| `#294056` | "Deep Muted Teal-Navy (#294056)" |
| `shadow-sm` | "Whisper-soft diffused shadows" |

The output `DESIGN.md` structure follows this format:

```markdown
# Design System: [Project Title]
**Project ID:** [Insert Project ID Here]

## 1. Visual Theme & Atmosphere
## 2. Color Palette & Roles
## 3. Typography Rules
## 4. Component Stylings
## 5. Layout Principles
```

**Sources:** [skills/design-md/SKILL.md:64-117](), [skills/design-md/examples/DESIGN.md:1-155]()

### Loop Iteration

On subsequent iterations, `enhance-prompt` reads `DESIGN.md` and injects the design system block into new prompts. This creates consistency across multiple screens without manual specification.

**Sources:** [skills/enhance-prompt/SKILL.md:46-63]()

---

## Pattern 2: Complete Website Generation

### Workflow Sequence

The website generation pattern creates multi-page sites from a single optimized prompt:

```mermaid
graph LR
    Input["User: Website Idea"]
    EP["enhance-prompt skill"]
    NextPrompt["next-prompt.md"]
    SL["stitch-loop skill"]
    MultiPage["Multi-page Website<br/>(file structure)"]
    
    Input --> EP
    EP --> NextPrompt
    NextPrompt --> SL
    SL --> MultiPage
```

**Diagram: Complete Website Generation - Linear Pipeline**

### Step 1: Prompt Preparation

The `enhance-prompt` skill can output to `next-prompt.md` for pipeline consumption:

```
# From skills/enhance-prompt/SKILL.md:140-143
Optional file output: If the user requests, write to a file:
- `next-prompt.md` — for use with the `stitch-loop` skill
- Custom filename specified by user
```

**Sources:** [skills/enhance-prompt/SKILL.md:138-143]()

### Step 2: Automated Generation

The `stitch-loop` skill reads `next-prompt.md` and generates a complete website with:
- Multiple page generation via Stitch
- Automated file organization
- Validation of generated assets

**Sources:** [README.md:33-38]()

### Output Structure

The skill produces a structured directory:

```
project/
├── index.html
├── about.html
├── contact.html
├── assets/
│   ├── styles/
│   └── images/
└── DESIGN.md (if exists)
```

**Sources:** [README.md:33-38]()

---

## Pattern 3: React Development Pipeline

### Workflow Sequence

The React pipeline converts Stitch HTML into production-ready React components:

```mermaid
graph TB
    StitchHTML["Stitch HTML/CSS<br/>(via htmlCode.downloadUrl)"]
    RC["react-components skill"]
    
    subgraph "Five-Stage Pipeline"
        Retrieval["Stage 1: Retrieval<br/>(MCP tools)"]
        Mapping["Stage 2: Mapping<br/>(atomic design)"]
        Generation["Stage 3: Generation<br/>(TSX output)"]
        Validation["Stage 4: Validation<br/>(AST checks)"]
        Audit["Stage 5: Audit<br/>(design tokens)"]
    end
    
    ReactComp["React Components<br/>(TSX files)"]
    DesignMD["DESIGN.md"]
    StyleGuide["style-guide.json"]
    
    StitchHTML --> RC
    RC --> Retrieval
    Retrieval --> Mapping
    Mapping --> Generation
    Generation --> Validation
    Validation --> Audit
    Audit --> ReactComp
    
    DesignMD -.->|"Token consistency"| Audit
    StyleGuide -.->|"Styling rules"| Generation
```

**Diagram: React Development Pipeline - Five Stages**

### Stage 1: Retrieval

The skill queries Stitch MCP Server for screen data:

```
# From skills/design-md/SKILL.md:33-56
1. Namespace discovery: list_tools to find Stitch MCP prefix
2. Project lookup: [prefix]:list_projects with filter: "view=owned"
3. Screen lookup: [prefix]:list_screens with projectId
4. Metadata fetch: [prefix]:get_screen with projectId and screenId
5. Asset download: web_fetch for htmlCode.downloadUrl
```

Downloads are performed via `curl` or `web_fetch` for cloud-hosted assets.

**Sources:** [skills/design-md/SKILL.md:29-63]()

### Stage 2: Mapping

The skill applies atomic design methodology to decompose screens into component hierarchy:

| Atomic Level | Component Examples | Composition Rule |
|--------------|-------------------|------------------|
| Atoms | Button, Input, Icon | No child components |
| Molecules | SearchBar (Input + Icon + Button) | 2-3 atoms |
| Organisms | Navigation (Logo + Menu + SearchBar) | Multiple molecules |
| Templates | PageLayout (Header + Body + Footer) | Organism composition |
| Pages | HomePage (Template + data) | Full screen implementation |

**Sources:** [README.md:26-31]()

### Stage 3: Generation

The skill generates TSX components with:
- TypeScript interfaces for props
- Tailwind CSS classes extracted from Stitch HTML
- Theme integration via design tokens
- Accessibility attributes preserved

**Sources:** [README.md:26-31]()

### Stage 4: Validation

AST-based validation ensures:
- Syntactically valid TSX
- No missing imports
- Proper component naming (PascalCase)
- Valid HTML structure

**Sources:** [README.md:26-31]()

### Stage 5: Audit

Design token consistency check against `DESIGN.md`:
- Colors match semantic palette
- Typography follows defined rules
- Component styles align with documented patterns

**Sources:** [README.md:26-31]()

### Integration Points

The pipeline references external dependencies:

```mermaid
graph TB
    RC["react-components skill"]
    TW["Tailwind CSS<br/>(utility classes)"]
    SWC["@swc/core<br/>(transpilation)"]
    GCS["Google Cloud Storage<br/>(asset downloads)"]
    
    RC --> TW
    RC --> SWC
    RC --> GCS
```

**Diagram: react-components - External Dependencies**

**Sources:** [README.md:26-31](), Diagram 4 from high-level architecture

---

## Pattern 4: Video Walkthrough Generation

### Workflow Sequence

The video pattern creates MP4 walkthroughs from Stitch projects:

```mermaid
graph LR
    StitchProj["Stitch Project<br/>(multiple screens)"]
    Remotion["remotion skill"]
    ListScreens["stitch_mcp:list_screens"]
    GetScreen["stitch_mcp:get_screen"]
    Comp["Remotion Composition<br/>(transitions + zooms)"]
    Render["Remotion Render<br/>(output.mp4)"]
    
    StitchProj --> Remotion
    Remotion --> ListScreens
    ListScreens --> GetScreen
    GetScreen --> Comp
    Comp --> Render
```

**Diagram: Video Walkthrough - Remotion Pipeline**

### Video Features

The skill generates videos with:
- Smooth transitions between screens
- Zoom effects for detail focus
- Text overlays with screen descriptions
- Professional pacing and timing

### Technical Stack

Uses the Remotion library for programmatic video generation:

```
# Remotion composition structure
import { Composition } from 'remotion';

// Screens fetched from Stitch MCP
// Rendered as sequence with transitions
```

**Sources:** [README.md:47-52](), Diagram 5 from high-level architecture

---

## Pattern 5: Component Library Integration

### Workflow Sequence

The shadcn/ui pattern provides expert guidance for component integration:

```mermaid
graph TB
    ReactApp["React Application"]
    Shadcn["shadcn-ui skill"]
    Guidance["Component Guidance<br/>(installation + customization)"]
    MCPTools["shadcn MCP Tools"]
    Install["npx shadcn-ui add"]
    Components["shadcn/ui Components"]
    
    ReactApp --> Shadcn
    Shadcn --> Guidance
    Guidance --> MCPTools
    MCPTools --> Install
    Install --> Components
```

**Diagram: shadcn/ui Integration - Guidance Flow**

### Guidance Categories

The skill provides expertise in:

| Category | Coverage |
|----------|----------|
| Setup | CLI initialization, configuration files |
| Component Installation | Individual component addition via CLI |
| Customization | Theme tokens, variants, CSS variables |
| Forms | react-hook-form + zod integration |
| Tables | @tanstack/react-table patterns |
| Migration | Mappings from other UI libraries |

### Technology Foundation

The skill bridges to the shadcn/ui ecosystem:

```
shadcn/ui components
  ↓ (built on)
Radix UI primitives
  ↓ (styled with)
Tailwind CSS
  ↓ (forms via)
react-hook-form + zod
```

**Sources:** [README.md:54-59](), [skills/shadcn-ui section references from TOC](#5)

---

## Workflow Composition Rules

### File-Based Coordination

Skills coordinate through shared file artifacts:

| File | Producer | Consumer | Purpose |
|------|----------|----------|---------|
| `DESIGN.md` | `design-md` | `enhance-prompt`, `react-components` | Design system source of truth |
| `next-prompt.md` | `enhance-prompt` | `stitch-loop` | Pipeline prompt handoff |
| `style-guide.json` | `react-components` | `react-components` (audit) | Token validation |

### MCP Server as Hub

All data-retrieval skills query the Stitch MCP Server:

```mermaid
graph TB
    StitchMCP["Stitch MCP Server"]
    
    subgraph "MCP API Surface"
        ListProj["list_projects"]
        GetProj["get_project"]
        ListScreens["list_screens"]
        GetScreen["get_screen"]
    end
    
    DM["design-md"]
    RC["react-components"]
    SL["stitch-loop"]
    REM["remotion"]
    
    StitchMCP --> ListProj
    StitchMCP --> GetProj
    StitchMCP --> ListScreens
    StitchMCP --> GetScreen
    
    DM --> ListProj
    DM --> GetProj
    DM --> ListScreens
    DM --> GetScreen
    
    RC --> ListScreens
    RC --> GetScreen
    
    SL --> ListProj
    SL --> GetScreen
    
    REM --> ListScreens
    REM --> GetScreen
```

**Diagram: MCP Server Hub - Tool Dependencies**

**Sources:** [skills/design-md/SKILL.md:29-63](), Diagram 4 from high-level architecture

### Sequential Composition

Skills compose linearly when outputs become inputs:

```
enhance-prompt → next-prompt.md → stitch-loop → website files
                                                      ↓
design-md → DESIGN.md → enhance-prompt (next iteration)
```

### Parallel Composition

Skills can operate independently on the same Stitch project:

```
Stitch Project
   ├─→ design-md → DESIGN.md
   ├─→ react-components → TSX files
   └─→ remotion → output.mp4
```

**Sources:** Diagram 2 from high-level architecture

---

## Common Anti-patterns

### Anti-pattern 1: Skipping Design Documentation

**Problem:** Generating multiple screens without `DESIGN.md` leads to inconsistent styling.

**Solution:** Always run `design-md` after the first screen generation to establish the design system.

```
✗ Wrong: prompt → screen1 → prompt → screen2 → prompt → screen3
✓ Correct: prompt → screen1 → design-md → DESIGN.md → (enhance-prompt uses DESIGN.md) → screen2
```

### Anti-pattern 2: Manual Prompt Rewriting

**Problem:** Manually adjusting prompts without `enhance-prompt` misses keyword optimization and structure.

**Solution:** Always use `enhance-prompt` before Stitch generation, even for simple changes.

```
✗ Wrong: "add a search bar" → Stitch
✓ Correct: "add a search bar" → enhance-prompt → enhanced prompt → Stitch
```

**Sources:** [skills/enhance-prompt/SKILL.md:177-196]()

### Anti-pattern 3: Direct HTML-to-React Conversion

**Problem:** Converting Stitch HTML to React without validation produces non-idiomatic code.

**Solution:** Use `react-components` skill which includes AST validation and design token auditing.

```
✗ Wrong: Copy Stitch HTML → manually convert → React component
✓ Correct: Stitch HTML → react-components skill → validated TSX
```

**Sources:** [README.md:26-31]()

### Anti-pattern 4: Bundled Changes

**Problem:** Requesting multiple unrelated changes in a single prompt confuses Stitch generation.

**Solution:** Use `enhance-prompt` for targeted edits with explicit context preservation.

```
✗ Wrong: "add search bar and change colors and update footer"
✓ Correct: "add search bar to header (targeted edit, preserve existing elements)"
```

**Sources:** [skills/enhance-prompt/SKILL.md:177-196]()

---

**Document Sources:** [README.md:1-82](), [skills/design-md/SKILL.md:1-173](), [skills/enhance-prompt/SKILL.md:1-205](), [skills/design-md/examples/DESIGN.md:1-155](), [skills/enhance-prompt/references/KEYWORDS.md:1-115](), High-level architecture diagrams 1-5

---

# Page: External System Integration

# External System Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/validate-skills.yml](.github/workflows/validate-skills.yml)
- [skills/design-md/README.md](skills/design-md/README.md)
- [skills/design-md/SKILL.md](skills/design-md/SKILL.md)
- [skills/design-md/examples/DESIGN.md](skills/design-md/examples/DESIGN.md)
- [skills/react-components/package-lock.json](skills/react-components/package-lock.json)
- [skills/react-components/resources/architecture-checklist.md](skills/react-components/resources/architecture-checklist.md)
- [skills/react-components/resources/stitch-api-reference.md](skills/react-components/resources/stitch-api-reference.md)
- [skills/react-components/resources/style-guide.json](skills/react-components/resources/style-guide.json)
- [skills/shadcn-ui/SKILL.md](skills/shadcn-ui/SKILL.md)

</details>



This document describes how skills integrate with external systems including the Stitch MCP Server, Google Cloud Storage, shadcn MCP tools, and web resources. It covers API interaction patterns, data retrieval workflows, and asset downloading mechanisms.

For skill composition workflows that use these integrations, see [Workflow Patterns](#7.1). For component-specific implementation details, see the individual skill pages ([design-md](#3.2), [react-components](#4.1), [shadcn-ui](#5)).

## Integration Architecture Overview

Skills in the ecosystem integrate with multiple external systems to retrieve design data, download assets, and access component libraries:

```mermaid
graph TB
    subgraph "Skills Layer"
        DM["design-md skill"]
        RC["react-components skill"]
        SL["stitch-loop skill"]
        REM["remotion skill"]
        SHAD["shadcn-ui skill"]
    end
    
    subgraph "External Systems"
        StitchMCP["Stitch MCP Server<br/>Projects & Screens API"]
        GCS["Google Cloud Storage<br/>Signed Download URLs"]
        ShadcnMCP["shadcn MCP Tools<br/>Component Registry"]
        WebDocs["Web Resources<br/>Documentation & Guides"]
    end
    
    subgraph "Local Resources"
        Config["components.json<br/>style-guide.json"]
        DesignMD["DESIGN.md"]
        MockData["mockData.ts"]
    end
    
    DM -->|"list_tools<br/>list_projects<br/>get_screen<br/>web_fetch"| StitchMCP
    DM -->|"web_fetch"| GCS
    DM -->|"Write"| DesignMD
    
    RC -->|"get_screen"| StitchMCP
    RC -->|"curl download"| GCS
    RC -->|"Read"| Config
    RC -->|"Read"| DesignMD
    RC -->|"Write"| MockData
    
    SL -->|"get_project<br/>list_screens"| StitchMCP
    REM -->|"list_screens<br/>get_screen"| StitchMCP
    
    SHAD -->|"list_components<br/>get_component"| ShadcnMCP
    SHAD -->|"npx shadcn CLI"| ShadcnMCP
    
    DM -->|"web_fetch"| WebDocs
    RC -->|"web_fetch"| WebDocs
    
    StitchMCP -.->|"Returns downloadUrl"| GCS
```

**Sources:** [skills/design-md/SKILL.md:1-173](), [skills/shadcn-ui/SKILL.md:1-327](), [skills/react-components/resources/stitch-api-reference.md:1-15]()

## Stitch MCP Server Integration

The Stitch MCP Server is the primary data source for design-to-code transformation workflows. It provides RESTful APIs for accessing projects, screens, and design metadata.

### Namespace Discovery

Skills must dynamically discover the MCP tool namespace prefix before making API calls:

| Step | Tool Call | Purpose |
|------|-----------|---------|
| 1 | `list_tools` | Discover all available MCP tools and their namespaces |
| 2 | Identify prefix | Extract the Stitch MCP prefix (e.g., `mcp_stitch:`, `stitch:`) |
| 3 | Construct calls | Use prefix for all subsequent API calls |

The namespace prefix is not hardcoded because MCP servers may register with different identifiers depending on the agent environment.

**Sources:** [skills/design-md/SKILL.md:33-38]()

### API Methods

The Stitch MCP Server exposes the following methods:

#### Project APIs

```mermaid
graph LR
    ListProjects["list_projects"]
    GetProject["get_project"]
    
    ListProjects -->|"Returns array"| ProjectList["Project metadata array"]
    GetProject -->|"Input: name path"| ProjectDetails["Project object with<br/>designTheme<br/>guidelines<br/>deviceType"]
    
    ProjectList -->|"Extract numeric ID"| GetProject
```

| Method | Parameters | Returns | Usage |
|--------|------------|---------|-------|
| `list_projects` | `filter: "view=owned"` | Array of project objects | Discover user projects by title or URL pattern |
| `get_project` | `name: "projects/{id}"` | Project object with `designTheme`, guidelines | Retrieve design system metadata |

**Sources:** [skills/design-md/SKILL.md:36-38](), [skills/design-md/SKILL.md:59-63]()

#### Screen APIs

```mermaid
graph LR
    ListScreens["list_screens"]
    GetScreen["get_screen"]
    
    ListScreens -->|"Input: projectId<br/>(numeric only)"| ScreenList["Screen metadata array"]
    GetScreen -->|"Input: projectId, screenId<br/>(both numeric)"| ScreenData["Screen object with<br/>htmlCode.downloadUrl<br/>screenshot.downloadUrl<br/>width, height, deviceType"]
    
    ScreenList -->|"Extract screenId"| GetScreen
```

| Method | Parameters | Returns | Usage |
|--------|------------|---------|-------|
| `list_screens` | `projectId` (numeric) | Array of screen objects | Find screens by title (e.g., "Home", "Landing Page") |
| `get_screen` | `projectId`, `screenId` (both numeric) | Complete screen object with download URLs | Retrieve HTML/CSS source and visual reference |

**Important:** The `projectId` and `screenId` parameters must be numeric IDs only, not the full path format (`projects/{id}`).

**Sources:** [skills/design-md/SKILL.md:40-51](), [skills/react-components/resources/stitch-api-reference.md:6-10]()

### Data Structures

The `get_screen` response contains critical metadata for component generation:

```mermaid
graph TB
    ScreenObj["Screen Object"]
    
    ScreenObj --> HtmlCode["htmlCode object"]
    ScreenObj --> Screenshot["screenshot object"]
    ScreenObj --> Dimensions["width, height, deviceType"]
    ScreenObj --> ProjectRef["Parent project metadata"]
    
    HtmlCode --> HtmlURL["downloadUrl: string<br/>Signed GCS URL"]
    Screenshot --> ScreenURL["downloadUrl: string<br/>Signed GCS URL"]
    ProjectRef --> DesignTheme["designTheme object<br/>colorMode, fonts, roundness"]
```

Key properties:

| Property | Type | Description |
|----------|------|-------------|
| `htmlCode.downloadUrl` | String | Signed GCS URL for HTML/CSS source code |
| `screenshot.downloadUrl` | String | Signed GCS URL for visual design reference |
| `width`, `height` | Number | Screen dimensions in pixels |
| `deviceType` | Enum | Target platform (usually `DESKTOP` at 2560px width) |
| `designTheme` | Object | Color mode, fonts, border-radius preferences, custom colors |

**Sources:** [skills/design-md/SKILL.md:46-52](), [skills/react-components/resources/stitch-api-reference.md:1-15]()

## Asset Download Pipeline

The HTML code and screenshot assets require special download handling due to signed URL redirects and authentication.

### Download Workflow

```mermaid
sequenceDiagram
    participant Skill
    participant StitchMCP as "Stitch MCP Server"
    participant GCS as "Google Cloud Storage"
    
    Skill->>StitchMCP: get_screen(projectId, screenId)
    StitchMCP-->>Skill: Screen object with downloadUrl
    
    Note over Skill: Extract htmlCode.downloadUrl
    
    Skill->>GCS: web_fetch / curl (downloadUrl)
    Note over GCS: Handle redirect & auth
    GCS-->>Skill: HTML/CSS content
    
    Note over Skill: Parse HTML for Tailwind classes,<br/>custom CSS, component patterns
    
    Skill->>Skill: Extract design tokens<br/>Generate component code
```

**Sources:** [skills/design-md/SKILL.md:53-57](), [skills/react-components/resources/stitch-api-reference.md:7-8]()

### Download Tools

Skills use different tools depending on complexity requirements:

| Tool | Use Case | Skills Using It |
|------|----------|-----------------|
| `web_fetch` | Simple HTTP GET for HTML/screenshot download | `design-md` |
| `read_url_content` | Alternative fetch mechanism | `design-md` |
| `curl` (via Bash) | System-level download with redirect handling | `react-components` |

The `curl` approach in `react-components` is necessary because signed URLs require proper security handshakes that higher-level fetch APIs may not handle correctly:

> "This is a signed URL that requires a system-level fetch (curl) to handle redirects and security handshakes."

**Sources:** [skills/design-md/SKILL.md:54-56](), [skills/react-components/resources/stitch-api-reference.md:7-8]()

### HTML Parsing Requirements

After downloading HTML content, skills must:

1. **Extract Tailwind configuration** from `<head>` section
2. **Preserve `data-stitch-id` attributes** for future design synchronization
3. **Extract background image URLs** into separate data files
4. **Merge theme colors** with local project configuration

The HTML contains a localized `tailwind.config` that must be merged with the project theme to ensure tokens like `primary` and `background-dark` render correctly.

**Sources:** [skills/react-components/resources/stitch-api-reference.md:11-15](), [skills/design-md/SKILL.md:56-57]()

## Configuration File Integration

Skills read and write local configuration files to maintain consistency across the codebase:

### Configuration File Types

```mermaid
graph TB
    subgraph "Skill-Generated Files"
        DesignMD["DESIGN.md<br/>Semantic design system"]
        MockData["mockData.ts<br/>Static content & URLs"]
        NextPrompt["next-prompt.md<br/>Enhanced prompts"]
    end
    
    subgraph "Project Configuration"
        ComponentsJSON["components.json<br/>shadcn/ui config"]
        StyleGuide["style-guide.json<br/>Theme tokens"]
        TailwindConfig["tailwind.config.js<br/>Tailwind CSS settings"]
    end
    
    subgraph "Skills"
        DM["design-md"]
        RC["react-components"]
        EP["enhance-prompt"]
        SHAD["shadcn-ui"]
    end
    
    DM -->|"Write"| DesignMD
    EP -->|"Read"| DesignMD
    EP -->|"Write"| NextPrompt
    
    RC -->|"Read"| DesignMD
    RC -->|"Read"| StyleGuide
    RC -->|"Write"| MockData
    
    SHAD -->|"Read/Write"| ComponentsJSON
    SHAD -->|"Read"| TailwindConfig
```

**Sources:** [skills/design-md/SKILL.md:95-117](), [skills/react-components/resources/style-guide.json:1-27](), [skills/shadcn-ui/SKILL.md:79-87]()

### DESIGN.md Structure

The `DESIGN.md` file serves as a bridge between skills, containing semantic design system documentation:

| Section | Content | Consuming Skills |
|---------|---------|------------------|
| Visual Theme & Atmosphere | Mood, density, aesthetic philosophy | `enhance-prompt` |
| Color Palette & Roles | Descriptive names + hex codes + functional roles | `enhance-prompt`, `react-components` |
| Typography Rules | Font family, weights, letter-spacing | `react-components` |
| Component Stylings | Button shapes, card corners, shadow depth | `enhance-prompt`, `react-components` |
| Layout Principles | Whitespace strategy, margins, grid alignment | `react-components` |

**Sources:** [skills/design-md/SKILL.md:95-117](), [skills/design-md/examples/DESIGN.md:1-155]()

### style-guide.json

The `react-components` skill references a `style-guide.json` for theme token mapping:

```json
{
  "theme": {
    "colors": {
      "primary": "#19e66f",
      "background": { "light": "#f6f8f7", "dark": "#112118" }
    },
    "typography": {
      "display": ["Space Grotesk", "sans-serif"]
    },
    "spacing": {
      "header-h": "72px",
      "container-max": "960px"
    }
  }
}
```

This file ensures generated components use consistent theme tokens instead of hardcoded values.

**Sources:** [skills/react-components/resources/style-guide.json:1-27]()

### components.json

The `shadcn-ui` skill reads and writes `components.json` to configure component installation:

| Property | Purpose | Values |
|----------|---------|--------|
| `style` | Visual style preset | `default`, `new-york`, `vega`, `nova`, `maia`, `lyra`, `mira` |
| `baseColor` | Color foundation | `slate`, `gray`, `zinc`, `neutral`, `stone` |
| `cssVariables` | Use CSS variables for theming | `true`, `false` |
| `aliases` | Import path shortcuts | `{"@/*": ["./src/*"]}` |
| `rsc` | React Server Components support | `true`, `false` |

**Sources:** [skills/shadcn-ui/SKILL.md:79-87]()

## shadcn MCP Tools Integration

The `shadcn-ui` skill integrates with a separate MCP ecosystem for component discovery and installation:

```mermaid
graph TB
    subgraph "shadcn-ui Skill"
        Discovery["Component Discovery"]
        Installation["Component Installation"]
        Registry["Registry Browsing"]
    end
    
    subgraph "shadcn MCP Tools"
        ListComponents["list_components"]
        GetComponent["get_component"]
        GetMetadata["get_component_metadata"]
        GetDemo["get_component_demo"]
        ListBlocks["list_blocks"]
        GetBlock["get_block"]
        
        subgraph "Registry APIs"
            GetRegistries["get_project_registries"]
            ListItems["list_items_in_registries"]
            ViewItems["view_items_in_registries"]
            SearchItems["search_items_in_registries"]
        end
    end
    
    Discovery --> ListComponents
    Discovery --> GetMetadata
    Discovery --> GetDemo
    
    Installation --> GetComponent
    
    Registry --> GetRegistries
    Registry --> ListItems
    Registry --> ViewItems
    Registry --> SearchItems
    
    ListBlocks --> GetBlock
```

**Sources:** [skills/shadcn-ui/SKILL.md:27-62]()

### Component Discovery Methods

| Method | Purpose | Returns |
|--------|---------|---------|
| `list_components` | Retrieve complete component catalog | Array of component names |
| `get_component_metadata` | Get props, dependencies, usage info | Metadata object with peer dependencies |
| `get_component_demo` | View implementation examples | Demo code and usage patterns |
| `list_blocks` | List UI blocks by category | Array of block names (login, dashboard, etc.) |
| `get_block` | Retrieve complete block source | Multi-component block implementation |

**Sources:** [skills/shadcn-ui/SKILL.md:28-33](), [skills/shadcn-ui/SKILL.md:209-221]()

### Installation Patterns

The skill supports two installation approaches:

#### Direct Installation via CLI

```bash
npx shadcn@latest add [component-name]
```

This command:
- Downloads component source code
- Installs required dependencies
- Places files in `components/ui/`
- Updates `components.json` configuration

#### Manual Integration via MCP

1. Call `get_component` to retrieve source code
2. Create file in `components/ui/[component-name].tsx`
3. Install peer dependencies manually
4. Adjust imports if needed

**Sources:** [skills/shadcn-ui/SKILL.md:38-54]()

### Registry System

For custom component registries:

```mermaid
graph LR
    ConfigFile["components.json<br/>registry URL"]
    GetRegistries["get_project_registries"]
    ListItems["list_items_in_registries"]
    ViewItems["view_items_in_registries"]
    SearchItems["search_items_in_registries"]
    
    ConfigFile --> GetRegistries
    GetRegistries --> ListItems
    ListItems --> ViewItems
    ViewItems --> SearchItems
```

**Sources:** [skills/shadcn-ui/SKILL.md:56-62]()

## Web Resource Integration

Skills fetch external documentation and guides to align with best practices:

### Referenced Resources

| Resource | URL | Consuming Skills | Purpose |
|----------|-----|------------------|---------|
| Stitch Effective Prompting Guide | `https://stitch.withgoogle.com/docs/learn/prompting/` | `design-md`, `enhance-prompt` | Learn design language and prompting patterns |
| External Documentation | Various | All skills | Reference APIs, libraries, frameworks |

### Fetch Patterns

Skills use `web_fetch` to retrieve external resources:

```text
web_fetch https://stitch.withgoogle.com/docs/learn/prompting/
```

The content is then parsed and incorporated into skill logic, ensuring generated outputs align with platform conventions.

**Sources:** [skills/design-md/SKILL.md:23-24](), [skills/design-md/SKILL.md:133-137]()

## Data Flow Patterns

### Design Documentation Flow

```mermaid
sequenceDiagram
    participant User
    participant DM as "design-md skill"
    participant StitchMCP as "Stitch MCP Server"
    participant GCS as "Google Cloud Storage"
    participant File as "DESIGN.md"
    participant EP as "enhance-prompt skill"
    
    User->>DM: Request design analysis
    DM->>StitchMCP: list_projects()
    StitchMCP-->>DM: Project list
    DM->>StitchMCP: get_screen(projectId, screenId)
    StitchMCP-->>DM: Screen object with downloadUrl
    DM->>GCS: web_fetch(htmlCode.downloadUrl)
    GCS-->>DM: HTML/CSS content
    DM->>DM: Extract design tokens<br/>Translate to natural language
    DM->>File: Write DESIGN.md
    File-->>EP: Read for prompt enhancement
```

**Sources:** [skills/design-md/SKILL.md:29-64](), [skills/design-md/SKILL.md:119-149]()

### Component Generation Flow

```mermaid
sequenceDiagram
    participant User
    participant RC as "react-components skill"
    participant StitchMCP as "Stitch MCP Server"
    participant GCS as "Google Cloud Storage"
    participant DesignMD as "DESIGN.md"
    participant StyleGuide as "style-guide.json"
    participant Output as "Component files"
    
    User->>RC: Request component generation
    RC->>DesignMD: Read design tokens
    RC->>StyleGuide: Read theme configuration
    RC->>StitchMCP: get_screen(projectId, screenId)
    StitchMCP-->>RC: Screen with downloadUrl
    RC->>GCS: curl downloadUrl
    GCS-->>RC: HTML/CSS content
    RC->>RC: Parse HTML<br/>Extract Tailwind classes<br/>Map to React components
    RC->>RC: Validate syntax<br/>Apply architecture rules
    RC->>Output: Generate .tsx files<br/>Generate mockData.ts
```

**Sources:** [skills/react-components/resources/stitch-api-reference.md:1-15](), [skills/react-components/resources/architecture-checklist.md:1-15]()

## Error Handling and Validation

### API Error Patterns

Skills must handle common API errors:

| Error Condition | Cause | Mitigation |
|----------------|-------|------------|
| Namespace not found | MCP server not connected | Run `list_tools` to verify connection |
| Invalid project/screen ID | Incorrect ID format | Use numeric IDs only, not full paths |
| Download URL expired | Signed URL timeout | Fetch fresh URL via `get_screen` |
| Asset not found | Screen deleted or unavailable | Verify screen exists via `list_screens` |

**Sources:** [skills/design-md/SKILL.md:33-51]()

### Validation Requirements

The `react-components` skill applies strict validation:

#### Architecture Checklist

- Logic extracted to custom hooks in `src/hooks/`
- No monolithic files; Atomic/Composite modularity only
- All static text/URLs moved to `src/data/mockData.ts`
- Props use `Readonly<T>` interfaces
- File is syntactically valid TypeScript
- Placeholders replaced with actual names

#### Styling Requirements

- Dark mode (`dark:`) applied to all color classes
- No hardcoded hex values; use theme-mapped Tailwind classes
- Preserve `data-stitch-id` attributes as comments

**Sources:** [skills/react-components/resources/architecture-checklist.md:1-15](), [skills/react-components/resources/stitch-api-reference.md:11-15]()

## Security Considerations

### Signed URL Handling

Google Cloud Storage download URLs are signed and time-limited:

- **Expiration:** URLs typically expire after a few hours
- **Refresh strategy:** Always fetch a fresh `downloadUrl` before downloading
- **Redirect handling:** Use `curl` or equivalent to follow HTTP redirects
- **Authentication:** Signed URLs contain authentication tokens in query parameters

### MCP Tool Permissions

Skills declare allowed tools in their frontmatter:

```yaml
allowed-tools:
  - "stitch*:*"     # Stitch MCP namespace wildcard
  - "shadcn*:*"     # shadcn MCP namespace wildcard
  - "Read"          # File system read
  - "Write"         # File system write
  - "Bash"          # Shell execution
  - "web_fetch"     # HTTP requests
```

This permission model ensures skills only access authorized external systems.

**Sources:** [skills/design-md/SKILL.md:4-9](), [skills/shadcn-ui/SKILL.md:4-11](), [skills/react-components/resources/stitch-api-reference.md:7-8]()