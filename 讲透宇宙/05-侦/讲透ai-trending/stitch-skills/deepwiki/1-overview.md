<!-- source: DeepWiki mcp.deepwiki.com · repo google-labs-code/stitch-skills · page 1 Overview · fetched 2026-12-01 -->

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

