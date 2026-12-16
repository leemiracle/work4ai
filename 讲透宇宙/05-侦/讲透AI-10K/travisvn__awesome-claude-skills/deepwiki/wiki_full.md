# Page: Home

# Home

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This wiki documents the **Awesome Claude Skills** repository, a curated catalog of Claude Skills, community resources, and related tools. The repository serves as a discovery hub for the Claude Skills ecosystem, cataloging skills maintained by Anthropic, community collections, and individual contributions.

This page provides an overview of the repository's purpose, architecture, and position within the Claude Skills ecosystem. For detailed information about specific topics:
- For the core concept and definition, see [What are Claude Skills](#1.1)
- For a comparison with other extension methods, see [Skills vs MCP vs System Prompts](#1.2)
- For installation and setup, see [Getting Started](#2)
- For internal structure and execution models, see [Skill Architecture](#3)
- For development workflows, see [Creating Skills](#4)
- For security guidance, see [Security](#7)
- For contributing to this repository, see [Contributing to This Repository](#8)

## Repository Purpose and Scope

The `awesome-claude-skills` repository is a **curation and discovery platform**, not a skills hosting platform. It catalogs skills distributed across multiple sources while providing documentation, best practices, and contribution guidelines [README.md:1-14]().

The repository does not:
- Host the actual skill files (except documentation).
- Provide skill execution infrastructure.
- Manage skill versions or dependencies.

The repository does:
- Catalog available skills from official and community sources [README.md:59-126]().
- Link to external skill repositories and collections.
- Document skill creation and usage patterns.
- Provide security guidance for skill vetting.
- Facilitate community contributions through pull requests [README.md:11]().

**Sources:** [README.md:1-14](), [README.md:59-126]()

## Claude Skills Technical Overview

Claude Skills are specialized folders containing instructions, scripts, and resources that Claude dynamically discovers and loads when relevant to tasks [README.md:15-18](). They teach Claude how to perform tasks in a repeatable way.

### Skill Folder Structure

A skill is defined by a standardized directory structure, primarily centered around a `SKILL.md` file [README.md:17]().

```mermaid
graph LR
    subgraph "Skill Folder [e.g. skills/docx/]"
        SkillFolder["Skill Root Directory"]
        SKILLMD["SKILL.md"]
        ScriptsDir["scripts/"]
        ResourcesDir["resources/"]
    end
    
    subgraph "SKILL.md [Core Logic]"
        Frontmatter["YAML Frontmatter<br/>(name, description)"]
        Instructions["Markdown Instructions<br/>(Usage, Examples)"]
    end
    
    subgraph "Assets"
        Scripts["Executable Scripts<br/>(Python, JS, etc.)"]
        Resources["Supporting Files<br/>(Templates, JSON)"]
    end
    
    SkillFolder --> SKILLMD
    SkillFolder --> ScriptsDir
    SkillFolder --> ResourcesDir
    
    SKILLMD --> Frontmatter
    SKILLMD --> Instructions
    
    ScriptsDir --> Scripts
    ResourcesDir --> Resources
```

### Progressive Disclosure Architecture

Skills employ a **progressive disclosure architecture** to maintain efficiency and prevent context window exhaustion [README.md:21-27]():

1.  **Metadata loading** (~100 tokens): Claude scans available Skills via the `description` in the YAML frontmatter to identify relevant matches [README.md:23]().
2.  **Full instructions** (<5k tokens): The complete `SKILL.md` content loads only when Claude determines the Skill applies to the current prompt [README.md:24]().
3.  **Bundled resources**: Executable scripts and supplementary files load only as needed during task execution [README.md:25]().

**Sources:** [README.md:15-27]()

## Ecosystem Topology

The repository operates as a hub-and-spoke discovery layer, connecting users to distributed skill sources across different Claude execution environments.

```mermaid
graph TB
    subgraph "Claude Execution Platforms"
        ClaudeWeb["Claude.ai Web Interface<br/>Settings > Capabilities"]
        ClaudeCode["Claude Code CLI<br/>/plugin commands"]
        ClaudeAPI["Claude API<br/>/v1/skills endpoint"]
    end
    
    subgraph "awesome-claude-skills [This Repo]"
        Catalog["README.md Catalog"]
        Guidelines["CONTRIBUTING.md"]
    end
    
    subgraph "Distributed Skill Sources"
        OfficialRepo["anthropics/skills<br/>(Official Skills)"]
        Superpowers["obra/superpowers<br/>(Core Library)"]
        IndividualRepos["Community Repositories<br/>(ios-simulator, playwright, etc.)"]
    end
    
    Catalog -. "Catalogs" .-> OfficialRepo
    Catalog -. "Catalogs" .-> Superpowers
    Catalog -. "Catalogs" .-> IndividualRepos
    
    OfficialRepo --> ClaudeWeb
    OfficialRepo --> ClaudeCode
    OfficialRepo --> ClaudeAPI
    
    Superpowers --> ClaudeCode
    
    IndividualRepos --> ClaudeCode
    IndividualRepos --> ClaudeAPI
    
    ClaudeWeb -. "Enables" .-> Users["Users & Developers"]
    ClaudeCode -. "Enables" .-> Users
    ClaudeAPI -. "Enables" .-> Users
```

### Access and Installation Methods

Skills are accessible via three primary methods [README.md:29-50]():

| Interface | Installation / Access Method | Scope |
| :--- | :--- | :--- |
| **Claude.ai Web** | Settings > Capabilities > Skills Toggle [README.md:31-36]() | Browse/Upload custom skills |
| **Claude Code CLI** | `/plugin marketplace add` or `/plugin add` [README.md:40-46]() | Install from marketplace or local |
| **Claude API** | `/v1/skills` endpoint [README.md:48-50]() | Programmatic integration |

**Sources:** [README.md:29-57]()

## Catalog Organization

The `README.md` organizes the ecosystem into several distinct tiers of functionality:

### 1. Official Skills
Maintained by Anthropic, these focus on core productivity and creative tasks:
*   **Document Manipulation**: `docx`, `pdf`, `pptx`, `xlsx` [README.md:61-68]().
*   **Design**: `algorithmic-art`, `canvas-design`, `slack-gif-creator` [README.md:70-74]().
*   **Development**: `frontend-design`, `web-artifacts-builder`, `mcp-builder`, `webapp-testing` [README.md:76-81]().
*   **Skill Creation**: The `skill-creator` tool itself [README.md:88-90]().

### 2. Community Collections
Large-scale libraries that extend Claude's core capabilities:
*   **obra/superpowers**: A library of 20+ skills including `/brainstorm`, `/write-plan`, and `/execute-plan` [README.md:101-105]().
*   **obra/superpowers-lab**: Experimental techniques and refined skills [README.md:107-111]().

### 3. Individual Skills
Targeted solutions for specific technical niches, such as `ios-simulator-skill`, `ffuf-web-fuzzing`, and `claude-d3js-skill` [README.md:113-126]().

**Sources:** [README.md:59-126]()

## Navigation to Detailed Documentation

For deeper technical coverage, visit the following child pages:

*   **[What are Claude Skills](#1.1)**: Explains the "Portable Expertise" concept and the structural requirements of a skill folder.
*   **[Skills vs MCP vs System Prompts](#1.2)**: A technical comparison of extension paradigms, explaining when to use the Skills execution model versus the Model Context Protocol (MCP).

**Sources:** [README.md:15-27](), [README.md:234-259]()

---

# Page: What are Claude Skills

# What are Claude Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document defines Claude Skills as a core concept: their structure, discovery mechanism, loading behavior, and execution model. For comparisons with Model Context Protocol (MCP) and System Prompts, see [1.2. Skills vs MCP vs System Prompts](). For instructions on creating skills, see [4. Creating Skills](). For installation procedures, see [2.1. Installation Methods]().

Claude Skills are specialized folders containing instructions, scripts, and resources that Claude dynamically discovers and loads when relevant to tasks [README.md:15-18]().

**Sources:** [README.md:1-18]()

## Core Definition

Claude Skills are **specialized folders** that teach Claude AI how to perform tasks in a repeatable way [README.md:15-16](). Each skill contains:

- **Instructions** - Markdown documentation explaining the skill's purpose and usage [README.md:17-18]().
- **Scripts** - Optional executable code for complex operations [README.md:17-18]().
- **Resources** - Optional supporting files such as templates or data [README.md:17-18]().

Skills employ a **progressive disclosure architecture** for efficiency, allowing multiple skills to remain available without overwhelming Claude's context window [README.md:21-27]().

**Sources:** [README.md:15-27]()

## Skill Folder Structure

The physical structure of a skill is a directory containing a mandatory `SKILL.md` file and optional subdirectories for logic and data.

```mermaid
graph TB
    SkillRoot["skill-directory/"]
    
    SKILL["SKILL.md"]
    Scripts["scripts/"]
    Resources["resources/"]
    
    FrontmatterSection["YAML Frontmatter Block"]
    InstructionsSection["Markdown Instructions"]
    
    Script1["logic.py"]
    Script2["handler.js"]
    
    Resource1["template.json"]
    Resource2["data.csv"]
    
    SkillRoot --> SKILL
    SkillRoot --> Scripts
    SkillRoot --> Resources
    
    SKILL --> FrontmatterSection
    SKILL --> InstructionsSection
    
    Scripts --> Script1
    Scripts --> Script2
    
    Resources --> Resource1
    Resources --> Resource2
    
    FrontmatterSection -.contains.-> NameField["name: skill-identifier"]
    FrontmatterSection -.contains.-> DescField["description: functional summary"]
    
    InstructionsSection -.contains.-> UsageSection["## Usage"]
    InstructionsSection -.contains.-> ExamplesSection["## Examples"]
```

**Skill Folder Structure and Components**

### SKILL.md Specification

The `SKILL.md` file serves as the entry point and manifest for the skill [README.md:17](). It uses YAML frontmatter for metadata and standard Markdown for logic.

| Component | Purpose | Technical Detail |
|-----------|---------|------------------|
| `name` | Unique identifier | Used by Claude to reference the skill internally. |
| `description` | Discovery string | Scanned by Claude to determine task relevance (~100 tokens) [README.md:23](). |
| Instructions | Task Logic | Full markdown content loaded only when activated (<5k tokens) [README.md:24](). |
| `scripts/` | Executable Code | Contains Python, JS, or shell scripts Claude can run [README.md:17](). |
| `resources/` | Static Assets | Templates, configuration files, or reference data [README.md:17](). |

**Sources:** [README.md:17-27]()

## Discovery and Loading Mechanism

Claude Skills use a two-phase loading process to maintain high performance even with hundreds of available skills.

```mermaid
sequenceDiagram
    participant User
    participant Claude as "Claude Core"
    participant SkillStorage as "Skill Registry / Local Path"
    
    User->>Claude: "I need to create a branded PDF report"
    
    Note over Claude,SkillStorage: Phase 1: Metadata Loading
    Claude->>SkillStorage: Scan all SKILL.md frontmatter
    SkillStorage-->>Claude: Return name + description (~100 tokens/skill)
    
    Note over Claude: Identify matches: 'pdf' and 'brand-guidelines'
    
    Note over Claude,SkillStorage: Phase 2: Full Instruction Loading
    Claude->>SkillStorage: Load full content for 'pdf' and 'brand-guidelines'
    SkillStorage-->>Claude: Return complete Markdown + script paths
    
    Claude->>Claude: Execute task using combined instructions
    Claude->>User: "Here is your branded PDF report"
```

**Discovery and Loading Sequence**

### Efficiency Model

1.  **Metadata loading (~100 tokens)**: Claude scans available Skills to identify relevant matches based on the `description` field [README.md:23]().
2.  **Full instructions (<5k tokens)**: These load only when Claude determines the Skill specifically applies to the current prompt [README.md:24]().
3.  **Bundled resources**: Files and executable code load only as needed during the execution phase [README.md:25]().

**Sources:** [README.md:21-27]()

## Execution Model and Composition

Claude can coordinate multiple skills simultaneously, a feature known as **multi-skill composition** [README.md:27]().

```mermaid
flowchart TB
    Task["User Task: 'Build a React app with shadcn'"]
    
    subgraph "Claude Internal Logic"
        Scan["Scan Frontmatter"]
        Match["Match 'web-artifacts-builder' & 'frontend-design'"]
        Load["Load Full Skill Instructions"]
        Compose["Synthesize Instructions"]
    end
    
    subgraph "Skill Execution"
        Execute["Execute Scripts/Resources"]
        Artifact["Generate React Artifact"]
    end
    
    Task --> Scan
    Scan --> Match
    Match --> Load
    Load --> Compose
    Compose --> Execute
    Execute --> Artifact
```

**Multi-Skill Composition Flow**

### Script Integration
Skills can execute arbitrary code in Claude's environment [README.md:95](). For example, the `webapp-testing` skill uses Playwright for UI verification [README.md:81](), while the `docx` skill uses scripts to preserve formatting and track changes in Word documents [README.md:65]().

**Sources:** [README.md:65-81](), [README.md:95]()

## Portability Across Interfaces

Claude Skills are designed to be "portable expertise" that works across different Claude environments.

```mermaid
graph LR
    subgraph "Source: Skill Folder"
        Folder["skill-name/<br/>SKILL.md<br/>scripts/<br/>resources/"]
    end
    
    subgraph "Consumption Environments"
        WebUI["Claude.ai Web Interface<br/>(Settings > Capabilities)"]
        CLI["Claude Code CLI<br/>(/plugin add)"]
        API["Claude API<br/>(/v1/skills)"]
    end
    
    Folder --> WebUI
    Folder --> CLI
    Folder --> API
```

**Skill Portability Architecture**

| Interface | Access Method | Source Reference |
|-----------|---------------|------------------|
| **Claude.ai Web** | Settings > Capabilities | [README.md:31-36]() |
| **Claude Code CLI** | `/plugin add` or `/plugin marketplace add` | [README.md:38-46]() |
| **Claude API** | `/v1/skills` endpoint | [README.md:48-57]() |

**Sources:** [README.md:31-57]()

## Key Characteristics Summary

- **Repeatable**: Teaches Claude how to perform tasks consistently [README.md:15]().
- **Dynamic**: Discovered and loaded only when relevant [README.md:17]().
- **Efficient**: Uses lazy-loading to preserve context window [README.md:21-27]().
- **Extensible**: Supports custom scripts (Python, JS) and external resources [README.md:17]().
- **Secure**: Executes within Claude's environment, requiring vetting for community skills [README.md:94-97]().

**Sources:** [README.md:15-97]()

---

# Page: Skills vs MCP vs System Prompts

# Skills vs MCP vs System Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a technical comparison of three distinct approaches for extending Claude's capabilities: **Skills**, **Model Context Protocol (MCP)**, and **System Prompts**. Each paradigm is optimized for different use cases and operates through different mechanisms. This page explains the architectural differences, token efficiency characteristics, composability patterns, and decision criteria for selecting the appropriate extension method.

For detailed information about creating Skills, see **4. Creating Skills**. For MCP server creation using the `mcp-builder` skill, see [README.md:80](). For installation procedures, see [README.md:29-57]().

---

## Three Extension Paradigms

```mermaid
graph TB
    subgraph UserRequest["User Request Layer"]
        Task["User Task Request"]
    end
    
    subgraph ExtensionMechanisms["Extension Mechanisms"]
        
        subgraph SkillsPath["Skills Path"]
            SkillsFrontmatter["SKILL.md frontmatter<br/>name + description<br/>30-50 tokens"]
            SkillsFullLoad["Full SKILL.md load<br/>instructions + scripts"]
            SkillsExecute["scripts/ execution<br/>Python/JS/etc"]
        end
        
        subgraph MCPPath["MCP Path"]
            MCPConfig["MCP server config<br/>server registration"]
            MCPTools["MCP tools/resources<br/>external APIs/DBs"]
            MCPExecution["Server-side execution<br/>live data access"]
        end
        
        subgraph PromptsPath["System Prompts Path"]
            PromptText["Plain text instructions<br/>always in context"]
            PromptParsing["Instruction parsing<br/>no structure"]
        end
    end
    
    subgraph ClaudeCore["Claude AI Core"]
        Discovery["Skill discovery scan"]
        Relevance["Relevance evaluation"]
        Execution["Task execution"]
    end
    
    Task --> Discovery
    
    Discovery --> SkillsFrontmatter
    Discovery --> MCPConfig
    Discovery --> PromptText
    
    SkillsFrontmatter -->|"relevant"| Relevance
    MCPConfig -->|"tool match"| Relevance
    PromptText -->|"always active"| Relevance
    
    Relevance -->|"load full skill"| SkillsFullLoad
    Relevance -->|"call MCP tool"| MCPTools
    
    SkillsFullLoad --> SkillsExecute
    MCPTools --> MCPExecution
    
    SkillsExecute --> Execution
    MCPExecution --> Execution
    PromptParsing --> Execution
```

**Diagram: Extension Mechanism Flow**

This diagram shows how the three paradigms interact with Claude's core processing:

- **Skills**: Two-phase loading (frontmatter discovery → full content loading) [README.md:21-27]().
- **MCP**: Server registration → tool invocation [README.md:80]().
- **System Prompts**: Immediate availability with no discovery phase.

**Sources:** [README.md:21-27](), [README.md:80]()

---

## Skills Architecture

Skills are structured folders containing YAML frontmatter, markdown instructions, and optional executable scripts [README.md:15-18](). The architecture enables efficient discovery and lazy loading.

### File Structure

```mermaid
graph TB
    SkillFolder["skill-directory/<br/>Skill root"]
    
    SKILLmd["SKILL.md<br/>Required Entrypoint"]
    Frontmatter["YAML frontmatter:<br/>name: string<br/>description: string"]
    Instructions["Markdown instructions:<br/>## Usage<br/>## Examples"]
    
    ScriptsDir["scripts/<br/>Optional Executables"]
    ScriptFiles["logic.py<br/>tool.js<br/>etc."]
    
    ResourcesDir["resources/<br/>Optional Assets"]
    ResourceFiles["template.json<br/>config.yaml<br/>etc."]
    
    SkillFolder --> SKILLmd
    SkillFolder --> ScriptsDir
    SkillFolder --> ResourcesDir
    
    SKILLmd --> Frontmatter
    SKILLmd --> Instructions
    
    ScriptsDir --> ScriptFiles
    ResourcesDir --> ResourceFiles
    
    Frontmatter -.->|"~100 tokens"| Discovery["Metadata Loading"]
    Instructions -.->|"Loaded on-demand"| Activation["Full Instructions"]
    ScriptFiles -.->|"Executed as needed"| Runtime["Bundled Resources"]
```

**Diagram: Skill File Structure Mapping to code constructs**

**Sources:** [README.md:15-18](), [README.md:21-27]()

### Installation Interfaces

Skills can be installed through three distinct interfaces, each targeting different user workflows:

| Interface | Command/Method | Target Users | Code Reference |
|-----------|---------------|--------------|----------------|
| **Claude Code CLI** | `/plugin marketplace add anthropics/skills` | Developers, CLI users | [README.md:42]() |
| **Claude Code CLI** | `/plugin add /path/to/skill-directory` | Local development | [README.md:45]() |
| **Claude.ai Web** | Settings > Capabilities UI | Web users | [README.md:31-36]() |
| **Claude API** | `/v1/skills` endpoint | Programmatic usage | [README.md:50]() |

**Sources:** [README.md:29-57]()

### Token Efficiency Model

```mermaid
graph LR
    subgraph "Skill Repository"
        S1["skill-1/<br/>SKILL.md"]
        S2["skill-2/<br/>SKILL.md"]
        S3["skill-3/<br/>SKILL.md"]
        SN["skill-n/<br/>SKILL.md"]
    end
    
    subgraph "Discovery Phase"
        Extract["Extract frontmatter<br/>~100 tokens total scan"]
        Total["Claude scans matches"]
    end
    
    subgraph "Activation Phase"
        Eval["Relevance evaluation"]
        Load["Load full SKILL.md<br/>(<5k tokens)"]
    end
    
    subgraph "Execution Phase"
        Scripts["Execute scripts/<br/>Load resources"]
    end
    
    S1 --> Extract
    S2 --> Extract
    S3 --> Extract
    SN --> Extract
    
    Extract --> Total
    Total --> Eval
    
    Eval -->|"relevant"| Load
    Eval -.->|"not relevant"| Skip["Skip<br/>no context bloat"]
    
    Load --> Scripts
```

**Diagram: Token Efficiency Through Progressive Disclosure**

Key characteristics:
- **Discovery**: Minimal metadata loading (~100 tokens) [README.md:23]().
- **Loading**: Full instructions load only when relevant (<5k tokens) [README.md:24]().
- **Composability**: Multiple skills can be available without overwhelming context [README.md:27]().

**Sources:** [README.md:21-27]()

---

## Model Context Protocol (MCP)

MCP provides server-based integration for external data sources and APIs. It operates through a client-server architecture.

### MCP Architecture

```mermaid
graph TB
    subgraph ClaudeEnvironment["Claude Environment"]
        ClaudeCore["Claude AI Core"]
    end
    
    subgraph MCPServers["MCP Servers"]
        Server1["MCP Server 1<br/>External API"]
        Server2["MCP Server 2<br/>Database"]
    end
    
    subgraph CreationTools["Creation Tools"]
        MCPBuilder["mcp-builder skill<br/>generates MCP servers"]
    end
    
    ClaudeCore <-->|"Protocol"| Server1
    ClaudeCore <-->|"Protocol"| Server2
    
    MCPBuilder -.->|"Guides creation of"| Server1
    MCPBuilder -.->|"Guides creation of"| Server2
```

**Diagram: MCP Server-Based Architecture**

**Sources:** [README.md:80]()

---

## System Prompts

System Prompts are plain text instructions provided at the start of a conversation.

Key characteristics:
- **No discovery phase**: Entire prompt loaded immediately.
- **Always active**: Full token cost for the entire conversation.
- **No structure**: Lacks the folder-based organization of Skills (scripts, resources).

---

## Feature Comparison Tables

### Skills vs MCP

| Feature | Skills | MCP |
|---------|--------|-----|
| **Purpose** | Repeatable tasks & workflows | External API & Service integration |
| **Portability** | High (folders with instructions) | Requires server infrastructure |
| **Code Execution** | Scripts run in Claude's environment | Code runs on external server |
| **Token Efficiency** | Progressive Disclosure (Lazy load) | Varies by implementation |
| **Best For** | File manipulation, design, local testing | Live data, database access |
| **Creation Tool** | `skill-creator` [README.md:90]() | `mcp-builder` [README.md:80]() |

**Sources:** [README.md:21-27](), [README.md:80](), [README.md:90]()

### Skills vs System Prompts

| Feature | Skills | System Prompts |
|---------|--------|----------------|
| **Structure** | Folder: SKILL.md, scripts/, resources/ | Plain text instructions |
| **Loading** | Dynamic (only when relevant) | Static (always in context) |
| **Maintenance** | Centralized in marketplace/git | Manual copy-paste |
| **Composability** | Automatic multi-skill availability | Manual merging |
| **Token Cost** | ~100 tokens baseline | Full text cost baseline |

**Sources:** [README.md:15-27]()

---

## Integration Patterns

### Skills + MCP Combined Pattern

The `mcp-builder` skill exemplifies the complementary relationship:

```mermaid
graph LR
    subgraph SkillLayer["Skill Layer"]
        MCPBuilderSkill["mcp-builder skill<br/>Workflow expertise"]
    end
    
    subgraph Output["Generated Output"]
        ServerCode["MCP server code<br/>External integration"]
    end
    
    MCPBuilderSkill -->|"Teaches Claude to build"| ServerCode
```

**Diagram: Skills Creating MCP Infrastructure**

This pattern demonstrates how Skills provide the **workflow knowledge** to generate the **integration infrastructure** that MCP provides [README.md:80]().

**Sources:** [README.md:80]()

---

## Decision Tree

```mermaid
graph TB
    Start["Need to extend Claude?"]
    
    Q1{"Requires external<br/>API or Database?"}
    Q2{"Is it a repeatable<br/>task or workflow?"}
    Q3{"Need to execute<br/>scripts or logic?"}
    
    Start --> Q1
    
    Q1 -->|"Yes"| MCP["Use MCP<br/>(mcp-builder)"]
    Q1 -->|"No"| Q2
    
    Q2 -->|"Yes"| Skill["Use Claude Skills<br/>(skill-creator)"]
    Q2 -->|"No"| Prompt["Use System Prompt<br/>(Ad-hoc)"]
    
    Skill --> Q3
    Q3 -->|"Yes"| SkillWithScripts["Add scripts/ directory"]
    Q3 -->|"No"| SkillSimple["SKILL.md only"]
```

**Sources:** [README.md:15-18](), [README.md:80](), [README.md:90]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document guides you through the initial setup and first skill usage across all Claude interfaces. It covers installation methods, platform-specific configuration, and verification steps to get Claude Skills operational in your environment.

For detailed information about skill structure and how they work internally, see [Skill Architecture](#3). For creating your own skills, see [Creating Skills](#4).

**Sources:** [README.md:29-57]()

---

## Overview: Three Access Methods

Claude Skills are accessible through three distinct interfaces, each with different installation procedures and capabilities.

```mermaid
graph TB
    subgraph "Access_Methods"
        WebUI["Claude.ai Web Interface"]
        CLI["Claude Code CLI"]
        API["Claude API"]
    end
    
    subgraph "Installation_Entry_Points"
        WebSettings["Settings > Capabilities"]
        CLIMarketplace["/plugin marketplace add"]
        CLILocal["/plugin add /path/to/skill"]
        APIEndpoint["/v1/skills endpoint"]
    end
    
    subgraph "Skill_Sources"
        Official["anthropics/skills repository"]
        Community["Community repositories"]
        Custom["Custom/Local skills"]
    end
    
    subgraph "User_Personas"
        NonTech["Non-technical users"]
        Developers["Developers"]
        Automation["Programmatic deployment"]
    end
    
    WebUI --> WebSettings
    CLI --> CLIMarketplace
    CLI --> CLILocal
    API --> APIEndpoint
    
    WebSettings --> Official
    WebSettings --> Custom
    
    CLIMarketplace --> Official
    CLIMarketplace --> Community
    CLILocal --> Custom
    
    APIEndpoint --> Official
    APIEndpoint --> Community
    APIEndpoint --> Custom
    
    NonTech --> WebUI
    Developers --> CLI
    Automation --> API
```

**Diagram: Claude Skills Installation Pathways**

| Access Method | Installation Command/Path | Skill Sources Supported | Primary Persona |
|---------------|---------------------------|-------------------------|-----------------|
| **Claude.ai Web** | Settings > Capabilities | Official, Custom upload | Non-technical users |
| **Claude Code CLI** | `/plugin marketplace add` or `/plugin add` | Official, Community, Local | Developers |
| **Claude API** | `/v1/skills` endpoint | Official, Community, Custom | Automation, Enterprise |

**Sources:** [README.md:31-57]()

---

## Prerequisites

Before installing skills, ensure you meet the following requirements:

| Requirement | Details |
|-------------|---------|
| **Claude Subscription** | Pro, Max, Team, or Enterprise tier (Skills availability varies) |
| **Account Access** | Active Claude.ai account or API key |
| **Platform-Specific** | See platform sections below for additional requirements |

### Platform-Specific Prerequisites

**Claude.ai Web Interface:**
- Browser with access to https://claude.ai
- For Team/Enterprise: Admin must enable Skills organization-wide first [README.md:36-36]()

**Claude Code CLI:**
- Claude Code CLI installed locally
- Terminal/command line access
- For local skills: File system access to skill directories [README.md:44-46]()

**Claude API:**
- Valid Anthropic API key [README.md:55-55]()
- Programming environment (Python recommended)
- `anthropic` Python client library [README.md:53-53]()

**Sources:** [README.md:31-57]()

---

## Installation Method 1: Claude.ai Web Interface

The web interface provides the simplest installation path, suitable for non-technical users and manual skill management. For details, see [Installation Methods](#2.1).

```mermaid
flowchart LR
    Browser["Browser"]
    Settings["claude.ai/settings/capabilities"]
    Toggle["Enable Skills toggle"]
    Browse["Browse/Upload skills"]
    Active["Skills active"]
    
    Browser -->|"Navigate to"| Settings
    Settings -->|"Locate"| Toggle
    Toggle -->|"Enable"| Browse
    Browse -->|"Install"| Active
    
    subgraph "Team_Enterprise_Constraint"
        AdminCheck{"Admin enabled<br/>Skills org-wide?"}
        AdminEnable["Contact admin to<br/>enable Skills"]
    end
    
    Toggle -->|"Team/Enterprise"| AdminCheck
    AdminCheck -->|"No"| AdminEnable
    AdminCheck -->|"Yes"| Browse
    AdminEnable --> Browse
```

**Diagram: Web Interface Installation Flow**

### Installation Steps

1. **Navigate to Settings**: Go to [Settings > Capabilities](https://claude.ai/settings/capabilities) [README.md:33-33]().
2. **Enable Skills Toggle**: Enable the Skills toggle [README.md:34-34]().
3. **Install Skills**: Browse available skills or upload custom skills [README.md:35-35]().

**Sources:** [README.md:31-37]()

---

## Installation Method 2: Claude Code CLI

The CLI method provides command-line skill management, ideal for developers and version-controlled skill deployment. For details, see [Installation Methods](#2.1).

```mermaid
flowchart TB
    Terminal["Terminal"]
    
    subgraph "Installation_Commands"
        MarketplaceCmd["/plugin marketplace add<br/>anthropics/skills"]
        LocalCmd["/plugin add<br/>/path/to/skill-directory"]
    end
    
    subgraph "Skill_Sources"
        Marketplace["Plugin Marketplace<br/>(Official + Community)"]
        LocalDir["Local Filesystem<br/>(Custom skills)"]
    end
    
    subgraph "Installed_Location"
        SkillsDir["~/.claude/skills/"]
    end
    
    Terminal --> MarketplaceCmd
    Terminal --> LocalCmd
    
    MarketplaceCmd --> Marketplace
    LocalCmd --> LocalDir
    
    Marketplace --> SkillsDir
    LocalDir --> SkillsDir
    
    SkillsDir --> Available["Skills available<br/>in Claude Code"]
```

**Diagram: CLI Installation Architecture**

### Installation Steps

#### From Marketplace
Install the official Anthropic skills collection or community libraries:
```bash
# Install official skills
/plugin marketplace add anthropics/skills

# Install community collection
/plugin marketplace add obra/superpowers-marketplace
```
[README.md:41-42](), [README.md:105-105]()

#### From Local Directory
Install a single skill from a local path:
```bash
/plugin add /path/to/skill-directory
```
[README.md:44-45]()

**Sources:** [README.md:38-47](), [README.md:105-105]()

---

## Installation Method 3: Claude API

The API method enables programmatic skill management, suitable for automation and enterprise deployment pipelines. For details, see [Installation Methods](#2.1).

```mermaid
flowchart TB
    subgraph "Client_Code"
        PythonClient["anthropic.Client(api_key)"]
        Request["HTTP Request to<br/>/v1/skills endpoint"]
    end
    
    subgraph "API_Endpoint"
        SkillsAPI["/v1/skills"]
        Auth["API Key Authentication"]
    end
    
    subgraph "Skill_Operations"
        List["List installed skills"]
        Install["Install skill"]
    end
    
    PythonClient --> Request
    Request --> SkillsAPI
    SkillsAPI --> Auth
    Auth --> List
    Auth --> Install
```

**Diagram: API Integration Architecture**

### Integration
Skills are accessible via the `/v1/skills` API endpoint [README.md:50-50]().

```python
import anthropic

client = anthropic.Client(api_key="your-api-key")
# Implementation details in platform documentation
```
[README.md:52-57]()

**Sources:** [README.md:48-57]()

---

## Verifying Installation

After installation, verify that skills are operational. For a step-by-step walkthrough, see [Quick Start Guide](#2.2).

```mermaid
flowchart LR
    subgraph "Verification_Methods"
        WebCheck["Web: Check Settings > Capabilities"]
        CLICheck["CLI: Check /plugin marketplace"]
        APICheck["API: GET /v1/skills"]
    end
    
    subgraph "Expected_Results"
        WebList["Skills appear in<br/>enabled list"]
        CLIList["Skills shown in<br/>active plugins"]
        APIList["Skills returned in<br/>JSON response"]
    end
    
    WebCheck --> WebList
    CLICheck --> CLIList
    APICheck --> APIList
```

**Diagram: Installation Verification Flow**

### Verification Checklist
- **Web**: Check [Settings > Capabilities](https://claude.ai/settings/capabilities) [README.md:33-33]().
- **CLI**: Use `/plugin marketplace` commands to view status [README.md:42-42]().
- **API**: Query the `/v1/skills` endpoint [README.md:50-50]().

**Sources:** [README.md:29-57]()

---

## Your First Skill Usage

Once installation is verified, test skill functionality. Claude dynamically discovers and loads skills when relevant to tasks [README.md:17-17]().

### Example: Document Skills
If you have installed the `docx` or `xlsx` skills, try a prompt like:
- "Create an Excel spreadsheet for tracking project milestones" [README.md:68-68]().
- "Analyze this Word document and extract the main action items" [README.md:65-65]().

### Skill Discovery Mechanism
Claude employs a **progressive disclosure architecture** [README.md:21-21]():
1. **Metadata loading** (~100 tokens): Claude scans available Skills [README.md:23-23]().
2. **Full instructions** (<5k tokens): Loaded only when a match is identified [README.md:24-24]().
3. **Bundled resources**: Files and code load only as needed [README.md:25-25]().

For details on usage patterns, see [Quick Start Guide](#2.2).

**Sources:** [README.md:15-27](), [README.md:61-69]()

---

# Page: Installation Methods

# Installation Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides technical specifications for the three installation methods available for Claude Skills: the Claude.ai Web Interface, Claude Code CLI, and Claude API. Each method targets different deployment contexts, ranging from manual end-user configuration to programmatic automation.

For step-by-step installation walkthroughs with examples, see [Quick Start Guide](#2.2). For detailed API specifications and CLI command references, see [Skills API Documentation](#9.2) and [Claude Code CLI Commands](#9.3).

**Sources:** [README.md:31-50]()

---

## Installation Method Overview

Claude Skills can be installed through three distinct pathways, each with different characteristics and use cases:

### Installation Pathways and Data Flow
```mermaid
graph TB
    subgraph "Installation Methods"
        WebUI["Claude.ai Web Interface<br/>Settings > Capabilities"]
        CLI["Claude Code CLI<br/>/plugin commands"]
        API["Claude API<br/>/v1/skills endpoint"]
    end
    
    subgraph "Skill Sources"
        Official["Official Skills<br/>anthropics/skills"]
        Marketplace["Marketplace Collections<br/>e.g., obra/superpowers"]
        LocalDir["Local Directory<br/>Custom skills"]
        GitRepo["Git Repository<br/>Team/community skills"]
    end
    
    subgraph "Target Users"
        EndUser["End Users<br/>Non-technical"]
        Developer["Developers<br/>CLI workflow"]
        Automation["Automation<br/>Programmatic deployment"]
    end
    
    WebUI --> Official
    WebUI --> LocalDir
    WebUI -.limited.-> Marketplace
    
    CLI --> Official
    CLI --> Marketplace
    CLI --> LocalDir
    CLI --> GitRepo
    
    API --> Official
    API --> LocalDir
    API --> GitRepo
    
    EndUser --> WebUI
    Developer --> CLI
    Automation --> API
```

### Installation Method Comparison

| Feature | Web Interface | CLI | API |
| :--- | :--- | :--- | :--- |
| **Target User** | Non-technical end users | Developers with CLI workflows | Automated/programmatic deployment |
| **Skill Sources** | Official skills, local upload | Marketplace, local directory, git repos | Local directory, git repos, programmatic |
| **Authentication** | Claude.ai account session | Claude Code session | `x-api-key` header required |
| **Team Management** | Admin-controlled toggle | User-level installation | Programmatic control |
| **Installation Scope** | Per-user or organization-wide | Per-project (`.claude/`) or global | Programmatic configuration |

**Sources:** [README.md:31-57]()

---

## Claude.ai Web Interface Installation

### Access Path and Prerequisites

The Web Interface installation method is accessible through the Claude.ai settings panel at the path: **Settings > Capabilities**.

**Prerequisites:**
- Active Claude.ai account (Pro, Max, Team, or Enterprise tier). [README.md:33-36]()
- For Team/Enterprise deployments: Administrator must enable Skills organization-wide first. [README.md:36-36]()

### Web Installation Flow
```mermaid
flowchart TB
    Start["Navigate to claude.ai"]
    Settings["Click Settings"]
    Capabilities["Select Capabilities"]
    CheckTier{Account Tier?}
    
    Start --> Settings
    Settings --> Capabilities
    Capabilities --> CheckTier
    
    CheckTier -->|Free| NoAccess["Skills not available"]
    CheckTier -->|Pro/Max| EnableToggle["Enable Skills toggle"]
    CheckTier -->|Team/Enterprise| CheckAdmin{Admin enabled<br/>organization-wide?}
    
    CheckAdmin -->|No| WaitAdmin["Contact administrator<br/>to enable Skills"]
    CheckAdmin -->|Yes| EnableToggle
    
    EnableToggle --> BrowseSkills["Browse available skills"]
    BrowseSkills --> SelectSkill["Select skill to install"]
    SelectSkill --> SkillActive["Skill available in conversations"]
```

**Installation Steps:**
1. Navigate to `https://claude.ai/settings/capabilities`. [README.md:33-33]()
2. Locate the **Skills** section.
3. Toggle Skills to **Enabled**. [README.md:34-34]()
4. Browse official skills or upload custom skill folders. [README.md:35-35]()

**Sources:** [README.md:31-37]()

---

## Claude Code CLI Installation

### Command Syntax and Marketplace Installation

The Claude Code CLI provides two primary installation commands: marketplace-based and local directory-based.

### CLI Command Logic
```mermaid
flowchart LR
    subgraph "Marketplace Installation"
        MarketCmd["/plugin marketplace add"]
        MarketArg["'repository-identifier'"]
        MarketCmd --> MarketArg
        
        Example1["/plugin marketplace add<br/>'anthropics/skills'"]
        Example2["/plugin marketplace add<br/>'obra/superpowers'"]
    end
    
    subgraph "Local Installation"
        LocalCmd["/plugin add"]
        LocalArg["'path'"]
        LocalCmd --> LocalArg
        
        Example3["/plugin add<br/>'/path/to/skill-directory'"]
    end
    
    subgraph "Skill Resolution"
        Marketplace["Marketplace Repository"]
        LocalFS["Local Filesystem"]
        
        MarketArg -.resolves to.-> Marketplace
        LocalArg -.resolves to.-> LocalFS
    end
    
    subgraph "Target Persistence"
        ProjectScope["Project-specific<br/>'.claude/' directory"]
        GlobalScope["Global scope<br/>'~/.claude/skills'"]
    end
    
    Marketplace --> ProjectScope
    LocalFS --> ProjectScope
```

### Marketplace-Based Installation
**Command Format:**
```bash
/plugin marketplace add <repository-identifier>
```
[README.md:42-42]()

**Official Skills Installation:**
```bash
/plugin marketplace add anthropics/skills
```
This command resolves the `anthropics/skills` identifier to the official repository and installs the bundled skills into the current environment. [README.md:42-42]()

**Community Marketplace Installation:**
```bash
/plugin marketplace add obra/superpowers-marketplace
```
Installs the Superpowers collection, including specialized commands like `/brainstorm`, `/write-plan`, and `/execute-plan`. [README.md:101-105]()

### Local Directory Installation
**Command Format:**
```bash
/plugin add <path-to-skill-directory>
```
[README.md:45-45]()

**Path Resolution:**
- Relative paths resolve from the current working directory.
- Absolute paths are used as-is.
- The directory must contain a valid `SKILL.md` file. [README.md:17-18]()

**Sources:** [README.md:40-46](), [README.md:101-110]()

---

## Claude API Installation

### API Endpoint and Authentication

The Claude API exposes Skills functionality through the `/v1/skills` endpoint. This method enables programmatic skill management and dynamic context injection. [README.md:50-50]()

**Endpoint:** `https://api.anthropic.com/v1/skills`

### API Interaction Sequence
```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant API as "/v1/skills endpoint"
    participant SkillStore as "Skill Storage"
    participant Runtime as "Claude Runtime"
    
    Client->>API: POST /v1/skills
    Note over Client,API: Header: x-api-key
    
    API->>API: Validate API key
    
    alt Valid Skill Payload
        API->>SkillStore: Register SKILL.md metadata
        API->>SkillStore: Store script/resource blobs
        API-->>Client: 201 Created (Skill ID)
    else Invalid Structure
        API-->>Client: 400 Bad Request
    end
    
    Runtime->>SkillStore: GET available skills
    SkillStore-->>Runtime: Return Metadata (~100 tokens)
```

### Python Client Implementation
The official `anthropic` Python client provides the interface for Skills API access. [README.md:52-57]()

```python
import anthropic

client = anthropic.Client(api_key="your-api-key")
# Skills are managed via the client.beta.skills interface
# See API docs for full implementation details
```
[README.md:53-57]()

**Sources:** [README.md:49-57]()

---

## Installation Verification

After installing skills through any method, verify successful registration:

**Web Interface Verification:**
1. Navigate to **Settings > Capabilities**.
2. Verify the skill name appears in the list of active skills. [README.md:33-35]()

**CLI Verification:**
```bash
# List all active plugins and skills
/plugin list
```
Verify the output contains the newly added skill directory or marketplace repository.

**Runtime Verification:**
Skills utilize a **progressive disclosure architecture**. You can verify activation by:
1. Providing a task that matches the skill's `description` in the `SKILL.md` frontmatter. [README.md:21-27]()
2. Claude should acknowledge the skill loading (typically ~100 tokens for metadata scanning). [README.md:23-23]()
3. Claude executes bundled scripts or references resources as needed. [README.md:25-25]()

**Sources:** [README.md:21-27](), [README.md:31-46]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a step-by-step walkthrough for installing and using your first Claude Skills across different platforms. It covers the essential workflow from installation through first usage, helping you understand the practical mechanics of skill execution.

For detailed technical specifications of installation methods, see **2.1 Installation Methods**. For creating your own skills, see **4. Creating Skills**.

## Prerequisites

Before starting, ensure you have:

- **Claude Access**: Pro, Team, or Enterprise account (Free tier support varies by interface). [README.md:31-36]()
- **Platform Choice**: Claude.ai Web Interface, Claude Code CLI, or Claude API access. [README.md:29-50]()
- **Administrative Permissions**: For Team/Enterprise, an admin must enable Skills organization-wide first. [README.md:36-36]()

**Sources:** [README.md:29-50](), [README.md:36-36]()

## Quick Start by Platform

### Web Interface Quick Start

The web interface provides a graphical way to manage skills via the "Capabilities" menu.

Title: Web Interface Activation Flow
```mermaid
graph TD
    subgraph "Claude.ai Web UI"
        A["Navigate to Settings"] --> B["Select 'Capabilities'"]
        B --> C["Enable 'Skills' Toggle"]
        C --> D["Browse 'Official Skills'"]
        D --> E["Click 'Enable' on desired Skill"]
    end
    
    E --> F["Skill added to Context"]
    
    subgraph "Organization Control"
        G["Admin Dashboard"] --> H["Enable Skills for Org"]
        H -.-> C
    end
```

**Steps:**
1. Go to [Settings > Capabilities](https://claude.ai/settings/capabilities). [README.md:33-33]()
2. Enable the **Skills** toggle. [README.md:34-34]()
3. Browse available skills or upload custom skills. [README.md:35-35]()

**Sources:** [README.md:31-37]()

### CLI Quick Start (Claude Code)

Claude Code uses a plugin-based system to manage skills. Skills are stored locally in the filesystem and loaded into the agent's environment.

Title: CLI Skill Management
```mermaid
graph LR
    subgraph "User Commands"
        M["/plugin marketplace add"] 
        L["/plugin add"]
    end

    subgraph "Claude Code Internal"
        M -->|Fetches| S["anthropics/skills"]
        L -->|Links| P["Local Path"]
        S --> FS["~/.claude/skills/"]
        P --> FS
    end

    FS --> C["Claude Agent Context"]
```

**Commands:**
- **Install from marketplace**:
  ```bash
  /plugin marketplace add anthropics/skills
  ``` [README.md:42-42]()
- **Install from local directory**:
  ```bash
  /plugin add /path/to/skill-directory
  ``` [README.md:45-45]()

**Sources:** [README.md:38-47]()

### API Quick Start

For developers, skills are integrated directly into the message request flow via a specialized endpoint.

**Integration Steps:**
1. Access the `/v1/skills` API endpoint. [README.md:50-50]()
2. Initialize the client (Python example):
   ```python
   import anthropic
   client = anthropic.Client(api_key="your-api-key")
   ``` [README.md:53-55]()

**Sources:** [README.md:48-57]()

## First Skill Usage Walkthrough: The `docx` Skill

This example demonstrates the data flow when using the official `docx` skill to create a document.

Title: Skill Execution Data Flow (docx example)
```mermaid
sequenceDiagram
    participant U as User
    participant C as Claude (Core)
    participant S as docx Skill (SKILL.md)
    participant PY as scripts/create_docx.py

    U->>C: "Create a project plan Word doc"
    Note over C: Phase 1: Metadata Scanning
    C->>S: Scan Frontmatter (~100 tokens)
    S-->>C: Match: "Create, edit Word docs"
    
    Note over C: Phase 2: Full Instruction Loading
    C->>S: Load full SKILL.md (<5k tokens)
    
    Note over C: Phase 3: Execution
    C->>PY: Execute script with parameters
    PY-->>C: Return .docx file object
    C->>U: Deliver final document
```

### Implementation Detail
When the `docx` skill is triggered, Claude accesses the following components:
- **`SKILL.md`**: Contains instructions for Word document manipulation, including formatting preservation and tracked changes. [README.md:65-65]()
- **`scripts/`**: Contains Python or JavaScript logic to interface with document libraries. [README.md:17-17]()

**Sources:** [README.md:15-27](), [README.md:65-65]()

## Understanding Skill Activation

### Progressive Disclosure Architecture
To maintain token efficiency, Claude does not load all skill instructions at once.

| Phase | Token Cost | Action |
| :--- | :--- | :--- |
| **1. Metadata Loading** | ~100 tokens | Claude scans `name` and `description` in YAML frontmatter to identify matches. [README.md:23-23]() |
| **2. Full Instructions** | <5k tokens | Full `SKILL.md` content is loaded only when a match is confirmed. [README.md:24-24]() |
| **3. Resource Loading** | Variable | Bundled scripts and files in `scripts/` or `resources/` load only as needed. [README.md:25-25]() |

**Sources:** [README.md:19-27]()

### Multi-Skill Composition
Claude can compose multiple skills in a single turn. For example, a user could request a "branded financial report."

Title: Skill Composition Logic
```mermaid
graph TD
    U["User Request"] --> C["Claude Discovery"]
    C --> S1["xlsx Skill (Data)"]
    C --> S2["brand-guidelines (Style)"]
    C --> S3["pdf Skill (Export)"]
    
    S1 & S2 & S3 --> W["Unified Workflow"]
    W --> O["Branded PDF Report"]
```

**Example Workflow:**
1. **`xlsx`**: Analyze the raw data. [README.md:68-68]()
2. **`brand-guidelines`**: Apply official typography and colors. [README.md:85-85]()
3. **`pdf`**: Export the final result to a document. [README.md:66-66]()

**Sources:** [README.md:61-87]()

## Verification Checklist

To ensure your first skill is working correctly:

1. **Check Frontmatter**: Ensure the skill has valid YAML metadata. [README.md:17-17]()
2. **Test Triggering**: Use a prompt that explicitly uses keywords from the skill's `description`. [README.md:23-23]()
3. **Sandbox Awareness**: Remember that skills execute code in Claude's environment; verify the source before running community skills. [README.md:94-97]()

**Sources:** [README.md:17-27](), [README.md:94-97]()

---

# Page: Skill Architecture

# Skill Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a technical overview of Claude Skills architecture, including the file structure, discovery mechanism, execution model, and composition patterns. It explains how Claude efficiently manages hundreds of skills while maintaining low token overhead and enabling automatic skill coordination.

For hands-on skill creation instructions, see [Creating Skills](#4). For specific file format specifications, see [SKILL.md Specification](#9.1).

## Core Architecture Overview

Claude Skills implement a **progressive disclosure architecture** [README.md:21-21]() that separates skill discovery from skill execution. This enables Claude to maintain awareness of hundreds of skills while consuming minimal context tokens.

### System to Code Mapping: Discovery and Execution
The following diagram bridges the high-level system phases with the specific file entities and data structures used in the codebase.

```mermaid
graph TB
    subgraph "Code Entity Space (File System)" [Code Entity Space]
        SkillFolder["skill-directory/"]
        SKILLmd["SKILL.md"]
        ScriptsDir["scripts/"]
        ResourcesDir["resources/"]
        
        SkillFolder --> SKILLmd
        SkillFolder --> ScriptsDir
        SkillFolder --> ResourcesDir
        
        SKILLmd --> Frontmatter["YAML Frontmatter<br/>name: string<br/>description: string"]
        SKILLmd --> Instructions["Markdown Content<br/># Usage<br/># Examples"]
        
        ScriptsDir --> PythonScript["*.py"]
        ScriptsDir --> JSScript["*.js"]
    end
    
    subgraph "Natural Language Space (Claude's Context)" [Natural Language Space]
        MetadataLoading["Metadata loading<br/>(~100 tokens)"]
        FullInstructions["Full instructions<br/>(<5k tokens)"]
        BundledResources["Bundled resources<br/>(On-demand)"]
    end
    
    Frontmatter -.->| "Scanned by" | MetadataLoading
    Instructions -.->| "Loaded by" | FullInstructions
    ScriptsDir -.->| "Executed by" | BundledResources
    ResourcesDir -.->| "Read by" | BundledResources

    subgraph "Platform Interfaces" [Platform Interfaces]
        Web["Settings > Capabilities"]
        CLI["/plugin add"]
        API["/v1/skills"]
    end

    MetadataLoading --> Web
    MetadataLoading --> CLI
    MetadataLoading --> API
```

**Diagram: Mapping System Concepts to Code Entities**

The architecture separates skill metadata (frontmatter) from skill content (instructions and scripts). During discovery, Claude scans only the frontmatter of all available skills, consuming approximately 30-50 tokens per skill [README.md:23-23](). When a skill becomes relevant to a task, Claude loads the full content and executes any necessary scripts.

**Sources:** [README.md:15-27](), [README.md:31-57](), [README.md:149-177]()

## Skill File Structure

Each skill resides in a dedicated directory with a standardized structure. This structure is recognized by the Claude Code CLI via the `/plugin add` command [README.md:44-46]() and the web interface's custom skill uploader [README.md:31-35]().

```
skill-name/
├── SKILL.md          # Required: frontmatter + instructions
├── scripts/          # Optional: executable scripts (Python, JS, etc.)
└── resources/        # Optional: supporting files (templates, assets)
```

### The SKILL.md Contract
The `SKILL.md` file serves as the primary interface between the skill developer and Claude's reasoning engine.

| Component | Code Location | Role |
|-----------|---------------|------|
| **Frontmatter** | `SKILL.md` (top YAML) | Defines `name` and `description` for the discovery index [README.md:23-23](). |
| **Instructions** | `SKILL.md` (Markdown) | Provides the "Expertise" Claude adopts when the skill is active [README.md:17-17](). |
| **Scripts** | `scripts/` directory | Contains the "Tools" Claude uses to perform programmatic actions [README.md:25-25](). |

For details, see [Skill Structure](#3.1).

**Sources:** [README.md:15-18](), [README.md:21-27](), [README.md:44-46]()

## Discovery and Execution Flow

The discovery mechanism operates in two distinct phases to optimize for token efficiency.

```mermaid
sequenceDiagram
    participant User
    participant Claude
    participant Index["Skill Index<br/>(Frontmatter Cache)"]
    participant Files["SKILL.md<br/>(Full Content)"]
    participant Env["Execution Env<br/>(scripts/)"]

    Note over Claude,Index: Phase 1: Discovery (Lazy)
    Claude->>Files: Scan YAML frontmatter
    Files-->>Claude: name + description
    Claude->>Index: Update index (~30-50 tokens/skill)
    
    Note over User,Env: Phase 2: Execution (On-demand)
    User->>Claude: "Create a branded PDF report"
    Claude->>Index: Query relevance
    Index-->>Claude: Match: 'pdf', 'brand-guidelines'
    
    Claude->>Files: Load full instructions
    Files-->>Claude: Markdown content
    
    Claude->>Env: Execute python/js scripts
    Env-->>Claude: Script output
    Claude-->>User: Final Result
```

**Diagram: Discovery to Execution Sequence**

1.  **Metadata Loading**: Claude identifies relevant matches by scanning available Skills [README.md:23-23]().
2.  **Full Instructions**: Load only when Claude determines the Skill applies to the current context [README.md:24-24]().
3.  **Bundled Resources**: Executable code in `scripts/` loads only as needed [README.md:25-25]().

For details, see [Discovery and Execution Flow](#3.2).

**Sources:** [README.md:21-27](), [README.md:149-177]()

## Token Efficiency and Composability

The architecture is designed for **Portability** and **Composability**. Because skills are self-contained folders, they can be shared across the Claude.ai Web Interface, Claude Code CLI, and the Claude API [README.md:29-50]().

### Multi-Skill Composition
Claude can activate multiple skills simultaneously if a task requires them. For example, a request to "generate a branded Excel report" might trigger:
*   `xlsx` skill for spreadsheet manipulation [README.md:68-68]().
*   `brand-guidelines` skill for visual styling [README.md:85-85]().

### Efficiency Metrics
| Level | Data Loaded | Token Footprint |
|-------|-------------|-----------------|
| **Idle** | None | 0 tokens |
| **Discovery** | `name` + `description` | ~30-50 tokens per skill [README.md:23-23]() |
| **Active** | Full `SKILL.md` | <5,000 tokens [README.md:24-24]() |

For details, see [Token Efficiency and Composability](#3.3).

**Sources:** [README.md:21-27](), [README.md:61-91]()

## Child Pages

- [Skill Structure](#3.1) — Detailed documentation of the folder structure: `SKILL.md` (frontmatter + instructions), `scripts/` directory, and `resources/` directory.
- [Discovery and Execution Flow](#3.2) — Explain how Claude discovers skills through frontmatter scanning, determines relevance, loads full content, and executes scripts.
- [Token Efficiency and Composability](#3.3) — Document the lazy-loading mechanism, multi-skill composition patterns, and portability across Claude interfaces.

---

# Page: Skill Structure

# Skill Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a detailed technical specification of the Claude Skills file and directory structure. It documents the required and optional components of a skill: the `SKILL.md` file containing YAML frontmatter and markdown instructions, the `scripts/` directory for executable code, and the `resources/` directory for supporting data files.

Claude Skills utilize a **progressive disclosure architecture** [README.md:21-27](), where the folder structure supports a three-stage loading process: metadata discovery, full instruction loading, and just-in-time resource access.

**Sources:** [README.md:14-27](), [README.md:149-177]()

---

## Skill Directory Layout

A Claude Skill is a specialized directory containing a defined set of files. While the `SKILL.md` file is the only strict requirement, the standard architecture includes specific directories for code and data.

```
skill-name/
├── SKILL.md          # Required: Frontmatter + instructions
├── scripts/          # Optional: Executable code (Python, JS, etc.)
│   ├── helper.py
│   ├── process.js
│   └── utils/
│       └── common.py
└── resources/        # Optional: Supporting non-executable files
    ├── template.json
    ├── config.yaml
    └── reference.txt
```

### Directory Structure Diagram

```mermaid
graph TB
    SkillDir["skill-name/<br/>(directory)"]
    
    SkillMD["SKILL.md<br/>(required)"]
    ScriptsDir["scripts/<br/>(optional)"]
    ResourcesDir["resources/<br/>(optional)"]
    
    FrontmatterSection["YAML Frontmatter<br/>---<br/>name: skill-name<br/>description: ...<br/>---"]
    InstructionsSection["Markdown Instructions<br/># Usage<br/># Examples"]
    
    PythonScripts["*.py files"]
    JSScripts["*.js files"]
    OtherScripts["other executables"]
    ScriptSubdirs["subdirectories"]
    
    JSONFiles["*.json files"]
    YAMLFiles["*.yaml files"]
    TextFiles["*.txt, *.md files"]
    OtherResources["other data files"]
    
    SkillDir --> SkillMD
    SkillDir --> ScriptsDir
    SkillDir --> ResourcesDir
    
    SkillMD --> FrontmatterSection
    SkillMD --> InstructionsSection
    
    ScriptsDir --> PythonScripts
    ScriptsDir --> JSScripts
    ScriptsDir --> OtherScripts
    ScriptsDir --> ScriptSubdirs
    
    ResourcesDir --> JSONFiles
    ResourcesDir --> YAMLFiles
    ResourcesDir --> TextFiles
    ResourcesDir --> OtherResources
```

**Sources:** [README.md:149-158]()

---

## SKILL.md File Specification

The `SKILL.md` file serves as the entry point and configuration for the skill. It is split into two distinct segments: a YAML frontmatter block for discovery and a Markdown body for execution instructions.

### YAML Frontmatter

The frontmatter must appear at the very top of the file, delimited by `---` [README.md:162-166](). This block is the only part of the skill read during the initial **Metadata loading** phase (~100 tokens) [README.md:23]().

**Required Fields:**

| Field | Type | Purpose |
|-------|------|---------|
| `name` | string | Unique identifier for the skill. |
| `description` | string | A concise summary used by Claude to determine if the skill matches the user's intent [README.md:23](). |

**Technical Constraints:**
- **Token Efficiency**: The description should be kept brief to minimize the "discovery tax" when multiple skills are installed [README.md:27]().
- **Parsing**: Malformed YAML or missing required fields will prevent the skill from being discovered or installed [README.md:347-351]().

**Sources:** [README.md:23-27](), [README.md:162-166](), [README.md:347-351]()

### Markdown Instructions

The content following the closing `---` delimiter contains the full logic of the skill. This is loaded during the **Full instructions** phase (<5k tokens) once relevance is established [README.md:24]().

**Standard Sections:**
- **Usage**: Technical steps for Claude to follow.
- **Examples**: Concrete few-shot examples to guide Claude's behavior.
- **Script References**: Explicit paths to files in the `scripts/` or `resources/` directories.

**Sources:** [README.md:24](), [README.md:168-177]()

---

## Code and Data Space Mapping

The following diagram bridges the natural language instructions found in `SKILL.md` to the actual file entities within the skill directory.

### Natural Language to Code Entity Mapping

```mermaid
flowchart TD
    subgraph "Natural Language Space (SKILL.md)"
        Intent["User Intent Matching"]
        Instruction["'Run the script at...'"]
        DataRef["'Read the template in...'"]
    end

    subgraph "Code Entity Space (Filesystem)"
        FM["YAML Frontmatter<br/>(name/description)"]
        ScriptFile["scripts/main.py<br/>scripts/utils.js"]
        ResourceFile["resources/config.json<br/>resources/data.csv"]
    end

    Intent -- "Scans Metadata" --> FM
    Instruction -- "Executes" --> ScriptFile
    DataRef -- "Loads" --> ResourceFile

    subgraph "System Implementation"
        Discovery["Discovery Phase<br/>(30-50 tokens)"]
        Execution["Execution Phase<br/>(Full Context)"]
    end

    FM --> Discovery
    ScriptFile --> Execution
    ResourceFile --> Execution
```

**Sources:** [README.md:21-27](), [README.md:149-158](), [README.md:162-177]()

---

## scripts/ Directory

The `scripts/` directory houses executable logic. This allows skills to perform deterministic operations that are difficult for a LLM to handle natively, such as complex file parsing or API interactions.

- **Supported Formats**: Claude can typically execute Python (`.py`), JavaScript (`.js`), and Shell (`.sh`) scripts [README.md:154-155]().
- **Invocation**: Claude does not run these automatically. The `SKILL.md` must explicitly instruct Claude to call a specific script path (e.g., `python scripts/process.py`) [README.md:179-182]().
- **Nesting**: Subdirectories are supported for complex logic (e.g., `scripts/lib/utils.py`).

**Sources:** [README.md:154-155](), [README.md:179-182]()

---

## resources/ Directory

The `resources/` directory is intended for static, non-executable assets.

- **Data Files**: JSON schemas, CSV datasets, or text templates.
- **Reference Material**: Documentation or brand guidelines that Claude should refer to during execution.
- **Lazy Loading**: These files are only read by Claude when the instructions in `SKILL.md` or the logic in a script specifically request them [README.md:25]().

**Sources:** [README.md:25](), [README.md:156-157]()

---

## Structural Requirements and Best Practices

### Validation Checklist
To ensure a skill is valid for the `Claude Code CLI` or `Claude.ai` interface, it must meet these structural criteria:

| Component | Requirement | Source |
| :--- | :--- | :--- |
| **Root File** | Must be named exactly `SKILL.md` | [README.md:162]() |
| **Frontmatter** | Must contain `name` and `description` | [README.md:164-165]() |
| **Delimiters** | Must use triple-dashes `---` | [README.md:162]() |
| **Paths** | All script/resource references must be relative to skill root | [README.md:151]() |

### Security Note
Because the `scripts/` directory allows for **arbitrary code execution** in Claude's environment, all files within a skill directory should be vetted before installation [README.md:94-97]().

**Sources:** [README.md:94-97](), [README.md:162-166](), [README.md:347-351]()

---

# Page: Discovery and Execution Flow

# Discovery and Execution Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the technical flow of how Claude discovers, evaluates, loads, and executes skills in response to user tasks. It covers the multi-phase execution model from initial skill scanning through script execution, including the token-efficient lazy-loading mechanism and multi-skill composition patterns.

Claude Skills teach Claude how to perform tasks in a repeatable way through specialized folders containing instructions, scripts, and resources that are dynamically discovered [README.md:15-17]().

## Overview: Four-Phase Execution Model

Claude's skill execution follows a "progressive disclosure architecture" designed for token efficiency and automatic relevance detection [README.md:21-27]().

### High-Level Sequence Diagram

```mermaid
sequenceDiagram
    participant User
    participant Claude
    participant SkillRegistry["Skill Registry (Frontmatter)"]
    participant SkillContent["SKILL.md (Full Content)"]
    participant ScriptExecutor["Script Executor"]

    User->>Claude: "Task request (e.g., Create a PDF report)"
    
    Note over Claude,SkillRegistry: Phase 1: Discovery (~100 tokens per skill)
    Claude->>SkillRegistry: "Scan available Skills metadata"
    SkillRegistry-->>Claude: "List of [name, description] pairs"
    
    Note over Claude: Phase 2: Relevance Evaluation
    Claude->>Claude: "Analyze task vs skill descriptions"
    Claude->>Claude: "Determine relevant skills (e.g., pdf skill)"
    
    Note over Claude,SkillContent: Phase 3: Loading (Full Instructions)
    Claude->>SkillContent: "Load full SKILL.md (<5k tokens)"
    SkillContent-->>Claude: "Complete instructions + script references"
    
    Note over Claude,ScriptExecutor: Phase 4: Execution (Bundled Resources)
    Claude->>ScriptExecutor: "Execute scripts/ and load resources/ as needed"
    ScriptExecutor-->>Claude: "Execution outputs"
    Claude-->>User: "Task result"
```

**Sources:** [README.md:21-27](), [README.md:17-18]()

---

## Phase 1: Discovery via Frontmatter Scanning

Claude discovers skills by scanning the YAML frontmatter of all available `SKILL.md` files. This metadata loading is the first step in the progressive disclosure architecture, consuming approximately 100 tokens per skill [README.md:23]().

### Metadata Mapping

```mermaid
graph TB
    subgraph "Code Entity Space: Skill Directory"
        Dir1["/skills/docx/"]
        Dir2["/skills/pdf/"]
        Dir3["/skills/xlsx/"]
    end
    
    subgraph "Metadata Extraction"
        DocxMD["SKILL.md"]
        PdfMD["SKILL.md"]
        XlsxMD["SKILL.md"]
    end
    
    subgraph "Natural Language Space: Claude Context"
        FM1["name: docx<br/>description: Create/edit Word docs"]
        FM2["name: pdf<br/>description: PDF manipulation toolkit"]
        FM3["name: xlsx<br/>description: Excel spreadsheet operations"]
    end
    
    Dir1 --> DocxMD
    Dir2 --> PdfMD
    Dir3 --> XlsxMD
    
    DocxMD -- "Scans Frontmatter" --> FM1
    PdfMD -- "Scans Frontmatter" --> FM2
    XlsxMD -- "Scans Frontmatter" --> FM3
```

### Frontmatter Schema
The frontmatter must be concise to maintain the ~100 token discovery efficiency [README.md:23]().

| Field | Purpose | Example |
|-------|---------|---------|
| `name` | Unique identifier for the skill | `docx` [README.md:65]() |
| `description` | Summary used for relevance matching | "Comprehensive PDF manipulation toolkit..." [README.md:66]() |

**Sources:** [README.md:21-27](), [README.md:65-68]()

---

## Phase 2: Relevance Evaluation

After scanning metadata, Claude performs a semantic match between the user's intent and the skill descriptions. This phase filters out irrelevant skills to save context space [README.md:27]().

### Multi-Skill Selection
Claude can identify and compose multiple relevant skills for a single complex task. For example, a request to "Analyze Excel data and create a Word summary" would trigger both `xlsx` and `docx` [README.md:65-68]().

**Sources:** [README.md:23-27](), [README.md:65-68]()

---

## Phase 3: Content Loading

Once a skill is deemed relevant, Claude loads the "Full instructions" [README.md:24](). This content typically resides in the `SKILL.md` file below the frontmatter and is capped at <5k tokens to ensure performance [README.md:24]().

### Content Hierarchy

```mermaid
graph TD
    subgraph "Code Entity Space: SKILL.md"
        FM["YAML Frontmatter"]
        INST["Markdown Instructions"]
        EXAMPLES["Usage Examples"]
    end

    subgraph "Natural Language Space: System Prompt Extension"
        Matching["Phase 2: Discovery Match"]
        Workflow["Phase 3: Operational Workflow"]
        FewShot["Phase 3: Pattern Recognition"]
    end

    FM --> Matching
    INST --> Workflow
    EXAMPLES --> FewShot
```

**Sources:** [README.md:21-25]()

---

## Phase 4: Execution and Scripting

The final phase involves interacting with the skill's filesystem assets. Scripts and resources are loaded "only as needed" [README.md:25]().

### Script Invocation
Claude executes scripts found in the `scripts/` directory of the skill folder. These scripts allow Claude to perform programmatic operations that exceed simple text generation [README.md:17]().

| Skill Component | Role | Example |
|-----------------|------|---------|
| `scripts/` | Executable logic | `scripts/merge_pdf.py` |
| `resources/` | Static data/templates | `resources/brand_colors.json` |

### Platform-Specific Execution
The execution environment varies by interface:
- **Claude Code CLI**: Uses `/plugin add` to register local paths or `/plugin marketplace add` for remote ones [README.md:42-45]().
- **Claude.ai Web**: Enabled via **Settings > Capabilities** [README.md:33-34]().
- **Claude API**: Accessible via the `/v1/skills` endpoint [README.md:50]().

**Sources:** [README.md:17](), [README.md:25](), [README.md:40-50]()

---

## Token Efficiency Mechanics

The core value of the discovery flow is the "Progressive Disclosure Architecture" [README.md:21]().

| Tier | Component | Token Cost | Load Condition |
|------|-----------|------------|----------------|
| 1 | Metadata | ~100 tokens | Every turn/session start |
| 2 | Full Instructions | <5,000 tokens | Only when relevance is high |
| 3 | Scripts/Resources | 0 (Context) | Executed externally; output only in context |

This design allows Claude to have access to a massive library of skills (like the 20+ skills in `obra/superpowers`) without exhausting the context window [README.md:27](), [README.md:101]().

**Sources:** [README.md:21-27](), [README.md:101]()

---

# Page: Token Efficiency and Composability

# Token Efficiency and Composability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document explains the technical mechanisms that make Claude Skills efficient and composable. It covers the **progressive disclosure architecture** that enables skills to consume minimal tokens until needed, the automatic multi-skill composition system, and the portability characteristics that allow the same skill format to work across all Claude interfaces including the Web UI, CLI, and API.

## Token Efficiency Architecture

Claude Skills employ a three-phase loading model that minimizes context window consumption while maintaining access to hundreds of specialized capabilities. This design allows multiple Skills to remain available without overwhelming Claude's context window [README.md:21-27]().

### Phase 1: Metadata Loading (Discovery)

During the discovery phase, Claude scans only the metadata from available Skills to identify relevant matches [README.md:23](). This typically involves reading the YAML frontmatter in the `SKILL.md` file [README.md:162-167]().

**Token Consumption**: This phase consumes approximately **100 tokens** per skill scan [README.md:23](). This allows Claude to maintain awareness of a large library of skills with minimal initial overhead.

**Discovery Process**:
1. Claude reads the `name` field to identify the skill [README.md:164]().
2. Claude reads the `description` field to understand the skill's purpose [README.md:165]().
3. Claude evaluates relevance to the current user prompt.

Sources: [README.md:21-27](), [README.md:162-167]()

### Phase 2: Full Instruction Loading

When Claude determines a Skill applies to the task, the complete instructions are loaded into the context window [README.md:24]().

**Token Consumption**: Full instructions typically consume **<5k tokens** [README.md:24]().

**Content Loaded**:
- Complete markdown content from `SKILL.md` [README.md:154]().
- Detailed usage instructions and implementation logic.
- Examples and edge-case handling.

Sources: [README.md:24](), [README.md:154]()

### Phase 3: Resource & Script Execution

Bundled resources, such as files and executable code, load only as needed during task execution [README.md:25]().

```mermaid
graph TD
    subgraph "Skill Directory Structure"
        Root["/skill-name/"]
        S_MD["SKILL.md"]
        S_SCR["scripts/"]
        S_RES["resources/"]
    end

    subgraph "Claude Context Window"
        MD_Load["Metadata Scan (~100 tokens)"]
        Full_Inst["Full Instructions (<5k tokens)"]
        Res_Load["On-demand Resources"]
    end

    S_MD --"Frontmatter Only"--> MD_Load
    S_MD --"Relevance Trigger"--> Full_Inst
    S_SCR --"Call Site"--> Res_Load
    S_RES --"Read/Write"--> Res_Load

    style MD_Load stroke-dasharray: 5 5
```
**Diagram: Progressive Disclosure Architecture linking File System to Context Window**

Sources: [README.md:21-27](), [README.md:152-158]()

## Multi-Skill Composability

Claude Skills are designed to be composable, meaning Claude can load and coordinate multiple skills simultaneously to solve complex problems.

### Automatic Skill Stacking

Claude can synthesize capabilities from different skills without explicit user orchestration. For example, a user might request a branded financial report, triggering three distinct skills:

| Skill | Role in Composition | Source |
|-------|----------------------|--------|
| `xlsx` | Handles spreadsheet data analysis and generation | [README.md:68]() |
| `brand-guidelines` | Applies specific colors and typography | [README.md:85]() |
| `internal-comms` | Formats the final summary for a newsletter | [README.md:86]() |

### Coordination Flow

```mermaid
flowchart TD
    UserPrompt["'Generate a branded internal report from this Excel data'"]
    
    subgraph "Claude Reasoning Engine"
        Match["Match Prompt to Skill Descriptions"]
        Load["Load Relevant SKILL.md files"]
        Plan["Synthesize Multi-Skill Plan"]
    end

    subgraph "Entity Space: Skills"
        XLSX["xlsx skill"]
        BRAND["brand-guidelines skill"]
        COMMS["internal-comms skill"]
    end

    UserPrompt --> Match
    Match --> XLSX
    Match --> BRAND
    Match --> COMMS
    
    XLSX & BRAND & COMMS --> Load
    Load --> Plan
    
    Plan --> Exec["Execute Scripts/Resources"]
```
**Diagram: Multi-skill Coordination Logic**

Sources: [README.md:68-86](), [README.md:17-27]()

## Portability Across Interfaces

The Skill architecture is interface-agnostic. A single skill definition works across the Claude ecosystem using different installation and execution methods.

### Universal Execution Environments

| Interface | Installation Command / Method | Context |
|-----------|-------------------------------|---------|
| **Claude.ai Web** | [Settings > Capabilities](https://claude.ai/settings/capabilities) | Browser-based sandbox |
| **Claude Code CLI** | `/plugin add /path/to/skill` | Local terminal environment |
| **Claude API** | `/v1/skills` endpoint | Programmatic integration |

### Portable Expertise Patterns

Because Skills are "specialized folders" [README.md:17](), they can be distributed via various channels:
1. **Marketplace**: Using `/plugin marketplace add` in Claude Code [README.md:42]().
2. **Local Directory**: Using `/plugin add` for custom development [README.md:45]().
3. **API Payload**: Transmitting skill definitions directly via the `anthropic` Python client [README.md:52-57]().

```mermaid
graph LR
    subgraph "Portable Skill Bundle"
        SMD["SKILL.md"]
        SCR["scripts/"]
        RES["resources/"]
    end

    subgraph "Execution Platforms"
        Web["Claude.ai Web UI"]
        CLI["Claude Code CLI"]
        API["Claude API"]
    end

    SMD --> Web & CLI & API
    SCR --> Web & CLI & API
    RES --> Web & CLI & API
```
**Diagram: Cross-platform Portability of Skill Entities**

Sources: [README.md:31-57](), [README.md:152-158]()

## Performance Characteristics

### Token Scaling
The token cost of maintaining a large library of skills scales linearly during the discovery phase but remains flat for execution.

*   **Dormant Skill**: ~100 tokens (Metadata scan only) [README.md:23]().
*   **Active Skill**: Metadata + Instructions (<5.1k tokens total) [README.md:24]().

### Efficiency vs. System Prompts
Unlike System Prompts, which are always fully loaded into the context window, Skills utilize "Lazy Loading." This allows a user to have 50+ skills available (5,000 discovery tokens) while only paying the full instruction price for the 1 or 2 skills actually used in a specific turn.

Sources: [README.md:21-27]()

---

# Page: Creating Skills

# Creating Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides comprehensive documentation for creating Claude Skills, covering both interactive and manual creation methods, testing workflows, and development best practices. Skills are specialized folders containing a `SKILL.md` file with YAML frontmatter, optional executable scripts, and supporting resources that teach Claude repeatable task patterns.

For information about the overall skill architecture and execution model, see [Skill Architecture](#3). For documentation on official and community-created skills, see [Official Skills](#5) and [Community Skills](#6).

**Sources:** [README.md:13-27]()

---

## Creation Methods Overview

Claude Skills can be created through two primary methods: interactive creation using the `skill-creator` skill, or manual development by directly constructing the folder structure and files.

```mermaid
flowchart TB
    Start["Identify Repeatable<br/>Task/Workflow"]
    
    Choice{"Creation<br/>Method"}
    
    Interactive["Interactive Method<br/>(skill-creator)"]
    Manual["Manual Method<br/>(Direct construction)"]
    
    SkillCreatorSkill["skill-creator skill<br/>from anthropics/skills"]
    QA["Interactive Q&A<br/>Session"]
    GenerateStructure["Generated SKILL.md<br/>+ folder structure"]
    
    CreateFolder["Create folder:<br/>skill-name/"]
    WriteSKILL["Write SKILL.md<br/>with frontmatter"]
    AddScripts["Add scripts/<br/>directory (optional)"]
    AddResources["Add resources/<br/>directory (optional)"]
    
    LocalInstall["Install Locally<br/>(Claude Code/Desktop)"]
    Test["Test with<br/>Real Tasks"]
    Iterate["Refine & Iterate"]
    
    Ready["Skill Ready<br/>for Distribution"]
    
    Start --> Choice
    
    Choice -->|"Q&A Based"| Interactive
    Choice -->|"Full Control"| Manual
    
    Interactive --> SkillCreatorSkill
    SkillCreatorSkill --> QA
    QA --> GenerateStructure
    
    Manual --> CreateFolder
    CreateFolder --> WriteSKILL
    WriteSKILL --> AddScripts
    AddScripts --> AddResources
    
    GenerateStructure --> LocalInstall
    AddResources --> LocalInstall
    
    LocalInstall --> Test
    Test --> Iterate
    Iterate --> Test
    Test --> Ready
```

**Sources:** [README.md:88-90](), [README.md:44-46]()

---

## Interactive Creation with skill-creator

The `skill-creator` skill from the official `anthropics/skills` repository provides guided skill creation through a question-and-answer workflow. This method is recommended for users who want to quickly prototype skills without manually constructing file structures.

For details, see [Interactive Creation with skill-creator](#4.1).

### Workflow

1. **Enable skill-creator**: Install from the official skills repository [README.md:90]().
2. **Initiate Creation**: Ask Claude: `"Use the skill-creator to help me build a skill for [your task]"`.
3. **Answer Questions**: Claude asks about workflow, inputs, outputs, and success criteria.
4. **Review Generated Structure**: Claude generates complete `SKILL.md` with frontmatter and instructions.

**Diagram: skill-creator Interaction Flow**

```mermaid
sequenceDiagram
    participant User
    participant Claude
    participant SkillCreator as "skill-creator<br/>(SKILL.md)"
    participant Generated as "Generated Files"
    
    User->>Claude: "Use skill-creator to build<br/>skill for [task]"
    Claude->>SkillCreator: Load skill instructions<br/>from SKILL.md
    SkillCreator->>Claude: Provide Q&A template<br/>and guidelines
    
    loop Interactive Questions
        Claude->>User: "What does this skill do?"
        User->>Claude: Answer
        Claude->>SkillCreator: Validate response
        SkillCreator->>Claude: Next question
    end
    
    Claude->>Generated: Generate SKILL.md<br/>with frontmatter
    Generated->>Claude: skill-name/SKILL.md
    Claude->>User: Present generated skill<br/>structure for review
```

**Sources:** [README.md:88-90]()

---

## Manual Skill Development

Manual creation provides complete control over skill structure and is preferred for complex skills requiring custom scripts, specific formatting, or integration with existing codebases.

For details, see [Manual Skill Development](#4.2).

### Folder Structure Specification

Every skill follows a consistent directory layout:

```
skill-name/
├── SKILL.md          # Required: Frontmatter + instructions
├── scripts/          # Optional: Executable code
└── resources/        # Optional: Supporting files
```

**File Structure Mapping to Code Entities**

```mermaid
graph TB
    subgraph "Skill Directory: skill-name/"
        SKILLMD["SKILL.md<br/>(Required File)"]
        ScriptsDir["scripts/<br/>(Optional Directory)"]
        ResourcesDir["resources/<br/>(Optional Directory)"]
    end
    
    subgraph "SKILL.md Components"
        Frontmatter["YAML Frontmatter<br/>---<br/>name: string<br/>description: string<br/>---"]
        Instructions["Markdown Instructions<br/># Heading<br/>## Usage<br/>## Examples"]
    end
    
    subgraph "scripts/ Contents"
        PythonScript["helper.py<br/>(Python executable)"]
        JSScript["processor.js<br/>(JavaScript executable)"]
    end
    
    SKILLMD --> Frontmatter
    SKILLMD --> Instructions
    
    ScriptsDir --> PythonScript
    ScriptsDir --> JSScript
    
    Instructions -.references.-> PythonScript
```

**Sources:** [README.md:15-17](), [README.md:21-25]()

---

## Testing and Validation Workflow

Testing ensures skills function correctly before distribution. The workflow involves local installation, real-world testing, and iterative refinement.

For details, see [Testing and Iteration](#4.3).

### Local Installation Methods

**Claude Code CLI:**
```bash
/plugin add /absolute/path/to/skill-name
```
[README.md:44-46]()

**Claude Desktop:**
1. Navigate to Settings > Capabilities [README.md:33]().
2. Enable Skills toggle [README.md:34]().
3. Upload skill folder [README.md:35]().

---

## Skill Development Best Practices

Production-ready skills follow consistent patterns that optimize discovery, execution, and maintenance.

For details, see [Skill Development Best Practices](#4.4).

### Description Guidelines

The `description` field in YAML frontmatter determines when Claude loads your skill. Optimize for relevance matching:

**✅ Effective Descriptions:**
```yaml
description: Extract text and tables from PDF files, merge/split documents, and handle PDF forms
```

**Guidelines:**
- State concrete capabilities: "Extract", "Create", "Analyze".
- Target 30-50 tokens for balance between specificity and brevity [README.md:23]().

**Sources:** [README.md:21-27](), [README.md:65-68]()

---

# Page: Interactive Creation with skill-creator

# Interactive Creation with skill-creator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the `skill-creator` skill, an official Anthropic tool that provides an interactive, question-and-answer approach to building new Claude Skills. This method lowers the barrier to entry by guiding users through the skill creation process without requiring deep knowledge of the `SKILL.md` format or folder structure.

For manual skill development using direct file creation, see **4.2 Manual Skill Development**. For testing and refining skills after creation, see **4.3 Testing and Iteration**.

Sources: [README.md:88-91]()

## Overview

The `skill-creator` is a meta-skill—a skill that creates other skills. It implements a conversational workflow where Claude asks questions about your intended use case, then automatically generates a complete skill structure including `SKILL.md` frontmatter, instructions, and recommended file organization.

### Key Characteristics

| Aspect | Description |
|--------|-------------|
| **Type** | Interactive builder skill |
| **Location** | [anthropics/skills/tree/main/skills/skill-creator]() |
| **Target Users** | Users new to skill creation, those wanting rapid prototyping |
| **Output** | Complete skill folder with `SKILL.md`, optional `scripts/`, `resources/` |
| **Installation** | Available in official skills marketplace via `/plugin marketplace add` |

The `skill-creator` demonstrates the system's self-referential capability: Claude uses structured expertise (the `skill-creator` skill) to generate more structured expertise (new skills).

Sources: [README.md:88-91](), [README.md:41-42]()

## Interactive Creation Workflow

The `skill-creator` guides users through a multi-stage question-and-answer process, translating natural language descriptions of workflows into formal skill specifications.

### Workflow Diagram: Natural Language to Code Entity Space

This diagram illustrates how user intent in "Natural Language Space" is transformed into specific code entities within the "Code Entity Space" of a Claude Skill.

```mermaid
sequenceDiagram
    participant User as "User (Natural Language)"
    participant Claude as "Claude (Orchestrator)"
    participant SC as "skill-creator (SKILL.md)"
    participant NewSkill as "New Skill Folder (Code Entity)"
    
    User->>Claude: "Use skill-creator to help me build a skill for [task]"
    Claude->>SC: Activate skill-creator via Frontmatter Discovery
    SC->>Claude: Load instructions from SKILL.md
    
    loop Interactive Q&A
        Claude->>User: "What task should this skill perform?"
        User->>Claude: Describe workflow/task
        Claude->>User: "What are the key steps?"
        User->>Claude: List steps
        Claude->>User: "Will this need executable scripts?"
        User->>Claude: Yes/No + details
    end
    
    Claude->>SC: Apply generation logic to user inputs
    SC->>NewSkill: Create directory structure
    SC->>NewSkill: Write YAML frontmatter to SKILL.md
    SC->>NewSkill: Write # Usage and # Examples to SKILL.md
    SC->>NewSkill: Initialize scripts/ and resources/ directories
    
    NewSkill-->>User: Final skill files ready for local installation
```

Sources: [README.md:15-27](), [README.md:88-91]()

### Question Categories

The `skill-creator` asks questions across several dimensions to fully specify the new skill:

```mermaid
graph TB
    subgraph "Discovery Questions"
        Q1["What task/workflow<br/>needs automation?"]
        Q2["Who is the target user?"]
        Q3["When should this skill<br/>be activated?"]
    end
    
    subgraph "Technical Questions"
        Q4["What are the key steps<br/>in the workflow?"]
        Q5["Does this need<br/>executable scripts?"]
        Q6["What languages/tools<br/>are required?"]
    end
    
    subgraph "Resource Questions"
        Q7["What templates are needed?"]
        Q8["What configuration files<br/>are required?"]
    end
    
    Q1 --> Q4
    Q3 --> Q4
    Q4 --> Q5
    Q5 --> Q6
    
    Q4 -.informs.-> SKILLmd["SKILL.md:<br/># Usage section"]
    Q1 -.informs.-> Frontmatter["SKILL.md:<br/>YAML frontmatter (name/description)"]
    Q5 -.informs.-> ScriptsDir["scripts/ directory"]
    Q7 -.informs.-> ResourcesDir["resources/ directory"]
```

Sources: [README.md:15-27](), [README.md:88-91]()

## Generated Skill Structure

The `skill-creator` produces a complete skill following the standard folder structure, with content customized based on the Q&A responses.

### File Generation Mapping

This diagram maps specific user inputs to the resulting code entities in the skill directory.

```mermaid
graph LR
    subgraph "Natural Language Input"
        TaskDesc["'Automate git release notes'"]
        Steps["'1. Get commits, 2. Parse, 3. Format'"]
        ScriptReq["'I need a Python script'"]
    end
    
    subgraph "Code Entity Space (Skill Folder)"
        SkillFolder["release-notes-skill/"]
        
        subgraph "SKILL.md Entity"
            Frontmatter["---<br/>name: release-notes<br/>description: Generates notes...<br/>---"]
            Instructions["# Usage<br/>1. Run script...<br/>2. Review output..."]
        end
        
        ScriptsDir["scripts/"]
        ScriptFile["scripts/generate.py"]
    end
    
    TaskDesc --> Frontmatter
    Steps --> Instructions
    ScriptReq --> ScriptsDir
    ScriptReq --> ScriptFile
    
    SkillFolder --> Frontmatter
    SkillFolder --> Instructions
    SkillFolder --> ScriptsDir
```

Sources: [README.md:15-27](), [README.md:88-91]()

## Step-by-Step Usage Guide

### 1. Enable skill-creator

The `skill-creator` must be installed before use:

**Claude Code CLI:**
```bash
/plugin marketplace add anthropics/skills
```

**Claude.ai Web Interface:**
Navigate to **Settings > Capabilities** and enable the **Skills** toggle, then ensure `skill-creator` is available.

Sources: [README.md:31-46](), [README.md:88-91]()

### 2. Initiate Creation

Start the interactive process with a clear request. The more context provided in the initial prompt, the more targeted the questions will be.

**Example Prompts:**
- "Use the `skill-creator` to help me build a skill for [specific task]"
- "I want to create a skill for [workflow]. Can you guide me through it with `skill-creator`?"

Sources: [README.md:88-91]()

### 3. Answer Questions

Respond to Claude's questions with specific details. Effective responses provide concrete examples rather than abstract descriptions and mention specific tools or formats when relevant.

### 4. Review and Refine

After the Q&A, Claude presents the complete skill structure. Review for:
- **Frontmatter accuracy**: Is the `description` concise and discovery-friendly (approx. 100 tokens)?
- **Instruction clarity**: Are the workflow steps clear and actionable?
- **File organization**: Are `scripts/` and `resources/` logically organized?

Sources: [README.md:21-27]()

### 5. Save and Test

Once satisfied, save the generated files to your local skill directory and test using the CLI:

```bash
# Create the directory
mkdir -p ~/my-skills/new-skill

# Save SKILL.md and scripts...

# Install locally for testing
/plugin add ~/my-skills/new-skill
```

Sources: [README.md:44-46]()

## When to Use skill-creator

| Scenario | Rationale |
|----------|-----------|
| **First-time skill creation** | Provides structure and guidance, teaches the format. |
| **Rapid prototyping** | Quickly test whether a workflow benefits from skill formalization. |
| **Unclear requirements** | Q&A process helps clarify what the skill should do. |
| **Non-technical users** | Lowers barrier to entry; no need to manually write YAML. |

### When Manual Creation is Better

See **4.2 Manual Skill Development** for scenarios where direct file creation is preferable:
- **Complex script integration**: When you need precise control over dependencies.
- **Existing codebases**: When adapting existing code into a skill format.
- **Batch creation**: When creating multiple related skills with similar patterns.

Sources: [README.md:88-91]()

## skill-creator Internals

### How Claude Executes skill-creator

When a user invokes `skill-creator`, the execution follows the **Progressive Disclosure Architecture**:

1. **Metadata Loading**: Claude scans the `skill-creator` frontmatter (~100 tokens) to identify it as the relevant tool for "creating skills".
2. **Full Instructions**: Claude loads the full `SKILL.md` (<5k tokens) which contains the logic for the Q&A session.
3. **Execution**: Claude follows the instructions to prompt the user, gather requirements, and generate the markdown and folder structure for the new skill.

Sources: [README.md:21-27](), [README.md:88-91]()

---

# Page: Manual Skill Development

# Manual Skill Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides step-by-step instructions for manually creating Claude Skills by directly building the folder structure, writing `SKILL.md` files, and adding scripts and resources. This approach gives full control over skill architecture and is suitable for developers who understand the skill format specification.

Claude Skills are specialized folders containing instructions, scripts, and resources that Claude dynamically discovers and loads when relevant to tasks [README.md:15-17](). Manual development allows for fine-grained control over the **progressive disclosure architecture**, ensuring metadata remains small (~100 tokens) while full instructions and resources are loaded only as needed [README.md:21-27]().

**Sources:** [README.md:15-17](), [README.md:21-27](), [README.md:147-193]()

---

## Skill Folder Structure

A Claude Skill is a directory containing three components: a required `SKILL.md` file, an optional `scripts/` directory, and an optional `resources/` directory [README.md:149-158]().

### Visualizing the Skill Architecture

The following diagram bridges the conceptual "Skill" with the specific file entities required in the codebase.

**Diagram: Skill Entity Mapping**
```mermaid
graph TB
    subgraph "Natural Language Space (Claude's View)"
        Discovery["Discovery Phase (Metadata)"]
        Execution["Execution Phase (Full Context)"]
    end

    subgraph "Code Entity Space (File Structure)"
        SkillDir["Skill Directory (kebab-case)"]
        SkillMD["SKILL.md"]
        ScriptsDir["scripts/"]
        ResourcesDir["resources/"]
    end

    Discovery -- "scans" --> SkillMD
    Execution -- "loads" --> SkillMD
    Execution -- "invokes" --> ScriptsDir
    Execution -- "reads" --> ResourcesDir

    SkillMD -- "contains" --> Frontmatter["YAML Frontmatter (name/description)"]
    SkillMD -- "contains" --> Instructions["Markdown Instructions"]

    style SkillDir stroke-width:4px
    style SkillMD stroke-dasharray: 5 5
```
**Sources:** [README.md:149-158](), [README.md:21-27]()

The directory name becomes the skill identifier and should use kebab-case naming (e.g., `my-custom-skill`). The `SKILL.md` file is the only required component [README.md:149-158]().

---

## Creating SKILL.md with Frontmatter

The `SKILL.md` file contains two distinct sections: YAML frontmatter for metadata and Markdown content for instructions [README.md:160-165]().

### Frontmatter Structure

The frontmatter must be delimited by triple dashes (`---`) and contains two required fields [README.md:160-165]():

| Field | Type | Purpose | Token Impact |
|-------|------|---------|--------------|
| `name` | string | Skill identifier (matches directory name) | Part of 30-50 token discovery phase |
| `description` | string | Brief summary for skill discovery | Part of 30-50 token discovery phase |

```yaml
---
name: my-skill
description: Brief description for skill discovery (keep concise)
---
```

The `description` field is critical for Claude's relevance determination during the discovery phase [README.md:23-24](). Keep it concise and focused on the skill's primary purpose.

**Sources:** [README.md:160-177](), [README.md:23-24]()

### Instruction Content Structure

Following the frontmatter, the Markdown content provides detailed instructions for Claude. This content is only loaded when the skill is determined to be relevant [README.md:24-25]().

**Diagram: Data Flow from Discovery to Execution**
```mermaid
sequenceDiagram
    participant C as Claude Instance
    participant FM as SKILL.md Frontmatter
    participant INSTR as SKILL.md Instructions
    participant S as scripts/ (Executable)

    C->>FM: Scan Metadata (~100 tokens)
    Note over C,FM: Discovery Phase
    C->>C: Determine Relevance
    alt Is Relevant
        C->>INSTR: Load Full Instructions (<5k tokens)
        Note over C,INSTR: Execution Phase
        C->>S: Execute Script (as needed)
    else Not Relevant
        Note right of C: Skill remains unloaded
    end
```
**Sources:** [README.md:21-27](), [README.md:168-177]()

Common instruction sections include:
- **Usage**: Step-by-step guidance for applying the skill.
- **Examples**: Specific scenarios demonstrating skill application.
- **Notes**: Additional context, limitations, or dependencies.

**Sources:** [README.md:168-177]()

---

## Adding Executable Scripts

The `scripts/` directory contains executable code that Claude can invoke during skill execution [README.md:152-153](). Scripts enable tasks where programmatic execution is more reliable than token generation, such as PDF manipulation or Excel analysis [README.md:63-69]().

### Script Referencing in SKILL.md

Scripts must be explicitly referenced in the `SKILL.md` instructions to inform Claude of their availability [README.md:179-182]():

```markdown
## Usage

When processing data, use the helper script:

1. Execute `scripts/helper.py --input data.csv`
2. The script validates input format and generates output.
```

Script paths are relative to the skill directory root. Claude executes scripts within its execution environment with appropriate sandboxing [README.md:94-97]().

**Sources:** [README.md:152-153](), [README.md:179-182](), [README.md:94-97]()

---

## Adding Resource Files

The `resources/` directory contains static files that support skill functionality: templates, configuration files, or reference data [README.md:154-157]().

| Resource Type | Common Use Cases |
|---------------|------------------|
| Templates | Output structure templates, configuration skeletons |
| Reference Data | Lookup tables, example data, documentation |
| Configuration | Skill-specific settings, parameter defaults |

Resources are typically referenced in `SKILL.md` instructions or loaded by scripts using relative paths [README.md:154-157]().

**Sources:** [README.md:154-157]()

---

## Manual Creation Workflow

The complete manual skill creation process follows a structured sequence:

1.  **Initialize**: Create the skill directory (e.g., `mkdir my-skill`) [README.md:149-150]().
2.  **Metadata**: Create `SKILL.md` and add YAML frontmatter with `name` and `description` [README.md:160-165]().
3.  **Instructions**: Write detailed Markdown instructions including a `## Usage` section [README.md:168-177]().
4.  **Logic (Optional)**: Add executable files to `scripts/` and reference them in the instructions [README.md:179-182]().
5.  **Assets (Optional)**: Add supporting files to `resources/` [README.md:154-157]().
6.  **Validation**: Ensure all paths are relative and the `name` in frontmatter matches the folder name [README.md:149-165]().

**Sources:** [README.md:147-193]()

---

## Structure Validation Checklist

Before testing a manually created skill, validate the following:

| Component | Validation Check |
|-----------|------------------|
| **Directory** | kebab-case naming (e.g., `my-skill`) |
| **SKILL.md** | Present in root with `---` YAML delimiters |
| **Frontmatter** | `name` matches directory name; `description` is concise |
| **Paths** | All references to scripts/resources use relative paths |
| **Permissions** | Scripts must be executable if using Claude Code CLI |

**Sources:** [README.md:149-177]()

---

## Integration and Testing

Once created, the skill can be installed via the Claude Code CLI using `/plugin add /path/to/skill-directory` [README.md:44-46]() or uploaded to the Claude.ai Web Interface [README.md:31-35]().

For detailed testing procedures and iterative refinement, see [Testing and Iteration](#4.3).

**Sources:** [README.md:44-46](), [README.md:31-35]()

---

# Page: Testing and Iteration

# Testing and Iteration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers the testing and iteration workflow for Claude Skills during development. It details local installation methods, test execution patterns, iteration cycles, and validation checklists to ensure skills function correctly before distribution.

For information about creating the initial skill structure, see [Interactive Creation with skill-creator]() and [Manual Skill Development](). For production-ready requirements and maintenance, see [Skill Development Best Practices]().

## Purpose and Scope

The testing phase bridges skill creation and production deployment. This phase validates:
- `SKILL.md` frontmatter parsing [README.md:23-23]()
- Instruction clarity and effectiveness [README.md:24-24]()
- Script execution correctness [README.md:25-25]()
- Resource file accessibility [README.md:25-25]()
- Multi-scenario functionality and error handling [README.md:1546-1550]()

Testing occurs primarily in local environments (Claude Code CLI or Claude Desktop) before any distribution.

**Sources:** [README.md:23-25](), [README.md:1546-1550]()

## Local Installation Methods

Skills must be installed locally to test their behavior in Claude's execution environment.

### Claude Code CLI Installation
The CLI is the primary environment for rapid iteration and testing.

```bash
# Install from local directory
/plugin add /path/to/my-skill

# Verify installation
/plugin list

# Remove for reinstallation during iteration
/plugin remove my-skill
```
[README.md:44-46]()

The `/plugin add` command reads the `SKILL.md` file, validates frontmatter structure, and registers the skill for discovery [README.md:17-18]().

### Claude.ai Web Interface
1. Go to **Settings > Capabilities** [README.md:33-33]().
2. Enable the **Skills** toggle [README.md:34-34]().
3. Use **Upload custom skills** to select your local folder [README.md:35-35]().

**Sources:** [README.md:33-35](), [README.md:44-46]()

## Discovery and Execution Flow

```mermaid
flowchart TB
    subgraph "Natural Language Space"
        UserQuery["User: 'Generate a PDF from this data'"]
        ClaudeIntent["Claude identifies 'pdf' skill intent"]
    end

    subgraph "Code Entity Space"
        subgraph "Skill Directory Structure"
            SkillRoot["skill-folder/"]
            SkillMD["SKILL.md"]
            ScriptsDir["scripts/"]
            ResourcesDir["resources/"]
        end

        subgraph "Internal Processing"
            DiscoveryIndex["Discovery Index (30-50 tokens)"]
            FullLoader["Full Instruction Loader"]
            PythonRuntime["Python/Node Runtime"]
        end
    end

    UserQuery --> DiscoveryIndex
    SkillMD -- "frontmatter: description" --> DiscoveryIndex
    DiscoveryIndex --> ClaudeIntent
    ClaudeIntent --> FullLoader
    SkillMD -- "markdown instructions" --> FullLoader
    FullLoader --> PythonRuntime
    ScriptsDir -- "executable code" --> PythonRuntime
    ResourcesDir -- "data files" --> PythonRuntime
```
**Diagram: Mapping User Intent to Code Entities**

This diagram illustrates how Claude bridges the gap between a natural language request and the physical file structure.
- **Discovery Index**: Populated by the `description` field in the `SKILL.md` frontmatter [README.md:23-23]().
- **Full Loader**: Triggered only when a match is found, loading the markdown instructions [README.md:24-24]().
- **Runtime**: Executes files within the `scripts/` directory as needed [README.md:25-25]().

**Sources:** [README.md:21-27](), [README.md:17-18]()

## Iteration Cycle

The development of a skill follows a tight loop of modification and re-validation.

```mermaid
flowchart LR
    subgraph "Iteration Loop"
        Edit["Edit SKILL.md / scripts/"]
        Reload["/plugin add (Reload)"]
        Test["Execute Test Prompt"]
        Analyze["Analyze Trace/Output"]
    end

    Edit --> Reload
    Reload --> Test
    Test --> Analyze
    Analyze --> Edit
```
**Diagram: Local Development Loop**

1. **Modify**: Update `SKILL.md` instructions or debug logic in `scripts/` [README.md:17-18]().
2. **Reload**: Use `/plugin add` to refresh the skill definition in the current session [README.md:45-45]().
3. **Test**: Provide Claude with a prompt that triggers the skill [README.md:23-24]().
4. **Analyze**: Check if Claude correctly identified the skill and if the output matches expectations [README.md:1546-1550]().

**Sources:** [README.md:45-45](), [README.md:1546-1550]()

## Validation Checklist

Before distributing a skill, ensure it meets these technical criteria:

### 1. Frontmatter Integrity
- **Name**: Should be lowercase, kebab-case (e.g., `my-data-tool`) [README.md:1546-1546]().
- **Description**: Must be clear and keyword-rich to aid the **Progressive Disclosure Architecture** [README.md:21-23]().

### 2. Instruction Clarity
- **Usage Section**: Does it clearly define when Claude should use the skill? [README.md:1547-1547]().
- **Examples**: Includes at least 2-3 concrete examples of prompts and expected outcomes [README.md:1548-1548]().

### 3. Execution Safety
- **Sandbox Compliance**: Scripts must run within the environment constraints [README.md:94-95]().
- **Dependency Check**: Ensure all required libraries are standard or bundled within the skill folder [README.md:1549-1550]().

| Category | Item | Code Reference |
| :--- | :--- | :--- |
| **Discovery** | Metadata < 100 tokens | [README.md:23-23]() |
| **Efficiency** | Lazy-loading resources | [README.md:25-25]() |
| **Structure** | Correct directory layout | [README.md:17-18]() |
| **Interface** | CLI/Web/API compatibility | [README.md:30-50]() |

**Sources:** [README.md:21-27](), [README.md:1546-1550](), [README.md:17-18]()

## Debugging Common Issues

### Skill Not Activating
If Claude ignores your skill, the **Discovery Index** match failed.
- **Fix**: Revise the `description` in `SKILL.md` frontmatter to include specific verbs and nouns related to the task [README.md:23-23]().

### Script Failures
If the skill activates but fails during execution:
- **Check Pathing**: Ensure scripts reference resources using relative paths within the skill folder [README.md:17-18]().
- **Check Permissions**: Skills execute arbitrary code; ensure the environment (CLI vs Web) has necessary permissions [README.md:94-95]().

**Sources:** [README.md:23-23](), [README.md:17-18](), [README.md:94-95]()

---

# Page: Skill Development Best Practices

# Skill Development Best Practices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides technical guidelines for developing high-quality Claude Skills that are discoverable, maintainable, and effective. It covers frontmatter optimization, instruction writing patterns, version control practices, and quality standards.

For information about creating skills interactively, see [4.1. Interactive Creation with skill-creator](). For manual skill structure details, see [4.2. Manual Skill Development](). For validation approaches, see [4.3. Testing and Iteration]().

---

## Core Development Principles

Effective skill development follows three fundamental principles that align with Claude's skill execution model:

1.  **Discovery Optimization**: Frontmatter must enable accurate skill selection during the initial scanning phase.
2.  **Instruction Clarity**: Full skill content must provide unambiguous guidance when loaded.
3.  **Maintainability**: Skills must support versioning, testing, and collaborative development.

These principles map directly to the skill lifecycle: discovery → loading → execution → maintenance.

**Sources:** [README.md:19-27](), [README.md:195-203]()

---

## Frontmatter Design for Discovery

### Token Budget Awareness

Claude's skill discovery mechanism scans available skills' frontmatter (YAML section) before deciding which to load. This scanning phase consumes approximately 100 tokens total for metadata loading, making frontmatter design critical for performance and efficiency.

Title: Skill Discovery and Execution Pipeline
```mermaid
graph LR
    subgraph "Discovery Phase (~100 tokens)"
        ScanAll["Scan all skill frontmatter"]
        EvalRelevance["Evaluate relevance to task"]
        SelectSkills["Select relevant skills"]
    end
    
    subgraph "Loading Phase (Full context cost)"
        LoadContent["Load complete SKILL.md (<5k tokens)"]
        LoadScripts["Load referenced scripts"]
        LoadResources["Load resources"]
    end
    
    subgraph "Execution Phase"
        ParseInstructions["Parse instructions"]
        ExecuteWorkflow["Execute workflow"]
        RunScripts["Run scripts if needed"]
    end
    
    ScanAll --> EvalRelevance
    EvalRelevance --> SelectSkills
    SelectSkills -->|"Only if relevant"| LoadContent
    LoadContent --> LoadScripts
    LoadScripts --> LoadResources
    LoadResources --> ParseInstructions
    ParseInstructions --> ExecuteWorkflow
    ExecuteWorkflow --> RunScripts
```

**Sources:** [README.md:21-27](), [README.md:195-203]()

### Frontmatter Field Specifications

The `name` and `description` fields in YAML frontmatter control discoverability:

| Field | Purpose | Guidelines | Anti-Patterns |
| :--- | :--- | :--- | :--- |
| `name` | Unique identifier | Use kebab-case, descriptive nouns | Generic names like `helper` or `utility` |
| `description` | Discovery signal | Concrete task description, 1-2 sentences | Marketing language, vague capabilities |

#### Effective Description Patterns

**Good descriptions** specify exact capabilities:
*   "Create, edit, and analyze Excel spreadsheets with support for formulas, formatting, data analysis" [README.md:68]()
*   "Test local web applications using Playwright for UI verification and debugging" [README.md:81]()
*   "Create animated GIFs optimized for Slack's size constraints" [README.md:74]()

**Poor descriptions** are vague or promotional:
*   "Makes working with spreadsheets easier" (too vague)
*   "The ultimate document solution" (marketing language)
*   "Helps with various tasks" (no specific capability)

**Sources:** [README.md:65-88](), [README.md:197]()

---

## Instruction Writing Guidelines

### Structural Organization

The markdown content following frontmatter should follow a hierarchical structure that maps to common skill usage patterns.

Title: SKILL.md Instruction Hierarchy to Execution Flow
```mermaid
graph TB
    subgraph "SKILL.md Structure"
        Frontmatter["---<br/>name: skill-name<br/>description: brief description<br/>---"]
        
        Overview["# Overview Section<br/>(optional context)"]
        
        Usage["## Usage<br/>Step-by-step workflow"]
        
        Examples["## Examples<br/>Concrete scenarios"]
        
        Scripts["## Scripts<br/>Document scripts/ contents"]
        
        Resources["## Resources<br/>Document resources/ contents"]
    end
    
    subgraph "Execution Mapping"
        ClaudeReads["Claude reads full content"]
        IdentifySteps["Identify workflow steps"]
        MatchContext["Match to user request"]
        ExecuteSequence["Execute sequence"]
    end
    
    Frontmatter --> Overview
    Overview --> Usage
    Usage --> Examples
    Examples --> Scripts
    Scripts --> Resources
    
    Resources --> ClaudeReads
    ClaudeReads --> IdentifySteps
    IdentifySteps --> MatchContext
    MatchContext --> ExecuteSequence
```

**Sources:** [README.md:17-27](), [README.md:198]()

### Instruction Clarity Patterns

Write instructions as directives to Claude, providing explicit workflow steps:

**Effective instruction style:**
```markdown
## Usage

When the user requests Excel analysis:

1. Load the spreadsheet using `scripts/excel_reader.py`
2. Identify data ranges and column headers
3. Apply requested formulas or transformations
4. Generate output in the user's requested format
5. Validate results before presenting
```

The effective pattern provides:
*   Trigger conditions ("When the user requests...")
*   Explicit steps (numbered list)
*   References to actual scripts (`scripts/excel_reader.py`)
*   Validation requirements ("Validate results...")

**Sources:** [README.md:198](), [README.md:213-222]()

### Example Specifications

Examples should demonstrate concrete scenarios that Claude can pattern-match against.

**Example Specification Pattern:**
*   **Input**: "Create a monthly sales report with pivot tables"
*   **Expected behavior**: List the specific scripts to run (e.g., `scripts/xlsx_generator.py`) and the expected resource usage (e.g., `resources/template.xlsx`).

**Sources:** [README.md:199](), [README.md:224-227]()

---

## Script and Resource Organization

### Scripts and Resources Directory Structure

The `scripts/` directory should contain executable code, while `resources/` contains supporting files.

Title: Script Organization and Reference Patterns
```mermaid
graph TB
    subgraph "scripts/ Directory"
        MainScript["main_workflow.py<br/>(primary workflow)"]
        Helper1["data_parser.py<br/>(data processing)"]
        Utils["utils.py<br/>(shared utilities)"]
    end
    
    subgraph "SKILL.md References"
        Instruction1["Step 1: Run scripts/main_workflow.py"]
        Instruction2["Step 3: Use scripts/data_parser.py"]
    end
    
    subgraph "Dependency Management"
        Requirements["requirements.txt<br/>(Python dependencies)"]
        PackageJSON["package.json<br/>(Node dependencies)"]
    end
    
    Instruction1 -.references.-> MainScript
    Instruction2 -.references.-> Helper1
    
    MainScript --> Utils
    Helper1 --> Utils
    
    MainScript -.requires.-> Requirements
    MainScript -.requires.-> PackageJSON
```

**Sources:** [README.md:17](), [README.md:201]()

---

## Version Control and Maintenance

### Repository Structure and Git Practices

Skills should be maintained with version control, excluding environment-specific files.

**Standard Repository Layout:**
*   `SKILL.md`: Core definition and instructions.
*   `scripts/`: Executable logic.
*   `resources/`: Supporting data/templates.
*   `.gitignore`: Should include `.claude/` and `CLAUDE.md`.

**Sources:** [README.md:200](), [README.md:307]()

### Security and Vetting

Skills can execute arbitrary code in Claude's environment [README.md:95](). Follow these security practices:
*   **Vetting**: Review `SKILL.md` and audit all scripts before use.
*   **Least Privilege**: Ensure scripts only access necessary files/APIs.
*   **Dependency Auditing**: Check `requirements.txt` or `package.json` for malicious packages.

**Sources:** [README.md:94-97](), [README.md:293-303]()

---

## Quality Standards Checklist

Before distributing a skill, verify the following:

| Category | Requirement |
| :--- | :--- |
| **Discovery** | Specific, 1-2 sentence description in frontmatter |
| **Instructions** | Clear, actionable steps with script references |
| **Examples** | Concrete input/output scenarios |
| **Scripts** | Functional, modular code in `scripts/` |
| **Dependencies** | Explicitly listed in `requirements.txt` or `package.json` |
| **Security** | No hardcoded keys; vetted for arbitrary execution risks |

**Sources:** [README.md:195-203](), [README.md:305-312]()

---

# Page: Official Skills

# Official Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page catalogs and documents the official Claude Skills maintained by Anthropic in the [anthropics/skills](https://github.com/anthropics/skills) repository. These skills represent the canonical reference implementations for common workflows and demonstrate best practices for skill construction.

Official skills employ a **progressive disclosure architecture** [README.md:21-27]() where metadata is loaded first (~100 tokens) to identify relevance before the full instructions (<5k tokens) and bundled resources are loaded into the context window.

For information about community-maintained skills and collections, see [Community Skills](#6). For guidance on creating your own skills, see [Creating Skills](#4). For the skill structure and internal architecture, see [Skill Architecture](#3).

---

## Official Skills Taxonomy

The official skills repository organizes capabilities into functional categories, each targeting specific use cases and workflow patterns:

```mermaid
graph TB
    subgraph "anthropics/skills Repository"
        Root["anthropics/skills<br/>GitHub Repository"]
        
        DocCategory["Document Skills"]
        DesignCategory["Design & Creative"]
        DevCategory["Development"]
        CommCategory["Communication"]
        CreationCategory["Skill Creation"]
    end
    
    subgraph "Document Skills"
        DocxSkill["docx/"]
        PdfSkill["pdf/"]
        PptxSkill["pptx/"]
        XlsxSkill["xlsx/"]
    end
    
    subgraph "Design Skills"
        AlgoArt["algorithmic-art/"]
        CanvasDesign["canvas-design/"]
        SlackGif["slack-gif-creator/"]
    end
    
    subgraph "Development Skills"
        FrontEnd["frontend-design/"]
        ArtifactsBuilder["web-artifacts-builder/"]
        McpBuilder["mcp-builder/"]
        WebappTesting["webapp-testing/"]
    end
    
    subgraph "Communication Skills"
        BrandGuidelines["brand-guidelines/"]
        InternalComms["internal-comms/"]
    end
    
    subgraph "Skill Creation Tools"
        SkillCreator["skill-creator/"]
    end
    
    Root --> DocCategory
    Root --> DesignCategory
    Root --> DevCategory
    Root --> CommCategory
    Root --> CreationCategory
    
    DocCategory --> DocxSkill
    DocCategory --> PdfSkill
    DocCategory --> PptxSkill
    DocCategory --> XlsxSkill
    
    DesignCategory --> AlgoArt
    DesignCategory --> CanvasDesign
    DesignCategory --> SlackGif
    
    DevCategory --> FrontEnd
    DevCategory --> ArtifactsBuilder
    DevCategory --> McpBuilder
    DevCategory --> WebappTesting
    
    CommCategory --> BrandGuidelines
    CommCategory --> InternalComms
    
    CreationCategory --> SkillCreator
```

**Sources:** [README.md:61-90]()

---

## Skill Installation Matrix

Official skills are available across all primary Claude interfaces.

| Skill Name | Primary Use Case | Reference |
|------------|------------------|-----------|
| `docx` | Word document manipulation with tracked changes | [README.md:65]() |
| `pdf` | PDF extraction, creation, and merging | [README.md:66]() |
| `pptx` | PowerPoint slide generation and editing | [README.md:67]() |
| `xlsx` | Excel spreadsheet formulas and data analysis | [README.md:68]() |
| `algorithmic-art` | Generative art with p5.js | [README.md:72]() |
| `canvas-design` | Visual design artifacts in PNG/PDF | [README.md:73]() |
| `slack-gif-creator` | Animated GIFs optimized for Slack | [README.md:74]() |
| `frontend-design` | Avoiding "AI slop" with bold UI decisions | [README.md:78]() |
| `web-artifacts-builder` | React + Tailwind + shadcn/ui artifacts | [README.md:79]() |
| `mcp-builder` | MCP server creation guidance | [README.md:80]() |
| `webapp-testing` | Playwright-based UI testing | [README.md:81]() |
| `brand-guidelines` | Anthropic brand standards application | [README.md:85]() |
| `internal-comms` | Internal communications writing | [README.md:86]() |
| `skill-creator` | Interactive skill generation | [README.md:90]() |

**Installation Commands:**

- **Claude Code CLI:** `/plugin marketplace add anthropics/skills` [README.md:42]()
- **Claude.ai Web:** Settings > Capabilities > Enable Skills [README.md:33-35]()
- **Claude API:** `/v1/skills` endpoint [README.md:50]()

**Sources:** [README.md:31-57](), [README.md:61-90]()

---

## Document Skills

Document skills focus on programmatic manipulation of complex file formats, often wrapping specialized libraries to ensure formatting preservation and data integrity.

For details, see [Document Skills](#5.1).

**Key Skills:**
- **docx**: Handles Microsoft Word files, including tracked changes and comments [README.md:65]().
- **pdf**: Comprehensive toolkit for extraction, merging, and form handling [README.md:66]().
- **pptx**: Automates PowerPoint slide generation using layouts and templates [README.md:67]().
- **xlsx**: Provides Excel data analysis and visualization capabilities [README.md:68]().

**Sources:** [README.md:61-68]()

---

## Design and Creative Skills

These skills provide Claude with the ability to generate visual assets and apply aesthetic principles to creative workflows.

For details, see [Design and Creative Skills](#5.2).

**Key Skills:**
- **algorithmic-art**: Uses p5.js for generative flow fields and particle systems [README.md:72]().
- **canvas-design**: Applies design philosophies to create PNG/PDF visual art [README.md:73]().
- **slack-gif-creator**: Generates animated GIFs within Slack's size constraints [README.md:74]().

**Sources:** [README.md:70-74]()

---

## Development Skills

Development skills streamline the software engineering process, from UI design to integration and testing.

For details, see [Development Skills](#5.3).

**Key Skills:**
- **frontend-design**: Instructs Claude to make bold design decisions and avoid generic "AI slop" aesthetics [README.md:78]().
- **web-artifacts-builder**: The primary tool for building React/Tailwind/shadcn/ui artifacts on Claude.ai [README.md:79]().
- **mcp-builder**: Guides the creation of Model Context Protocol (MCP) servers [README.md:80]().
- **webapp-testing**: Automates UI verification and debugging using Playwright [README.md:81]().

**Sources:** [README.md:76-81]()

---

## Communication Skills

These skills standardize professional writing and brand alignment across various communication channels.

For details, see [Communication Skills](#5.4).

**Key Skills:**
- **brand-guidelines**: Applies official Anthropic colors and typography to generated artifacts [README.md:85]().
- **internal-comms**: Templates for status reports, newsletters, and FAQs [README.md:86]().

**Sources:** [README.md:83-86]()

---

## Skill Creation Tools

The `skill-creator` skill represents a meta-capability within the ecosystem—a skill designed specifically to build other skills.

For details, see [Skill Creation Tools](#5.5).

**Capabilities:**
- Interactive Q&A to define skill requirements [README.md:90]().
- Automated generation of `SKILL.md` files with proper frontmatter.
- Guidance on structuring `scripts/` and `resources/` directories.

**Sources:** [README.md:88-90]()

---

## Skill Composition and Execution Model

Official skills demonstrate the composability architecture, where multiple skills can be loaded and coordinated automatically based on the user's request.

```mermaid
graph TB
    subgraph "Claude Runtime Context"
        TaskInput["User: Create a branded report<br/>from this Excel data"]
        
        Discovery["Discovery Phase<br/>Scan metadata (~100 tokens)"]
        
        Relevance["Relevance Check<br/>Match task to Skill descriptions"]
        
        MultiLoad["Multi-Skill Loading<br/>Load full instructions"]
        
        Execution["Execution Phase<br/>Coordinate scripts & instructions"]
    end
    
    subgraph "Skill Discovery (Frontmatter)"
        XlsxMeta["xlsx: Create, edit, and analyze Excel..."]
        BrandMeta["brand-guidelines: Apply official brand colors..."]
        PdfMeta["pdf: Comprehensive PDF manipulation..."]
    end
    
    subgraph "Loaded Skill Content"
        XlsxFull["xlsx/SKILL.md<br/>xlsx/scripts/"]
        BrandFull["brand-guidelines/SKILL.md<br/>brand-guidelines/resources/"]
    end
    
    TaskInput --> Discovery
    Discovery --> XlsxMeta
    Discovery --> BrandMeta
    Discovery --> PdfMeta
    
    XlsxMeta --> Relevance
    BrandMeta --> Relevance
    
    Relevance --> MultiLoad
    
    MultiLoad --> XlsxFull
    MultiLoad --> BrandFull
    
    XlsxFull --> Execution
    BrandFull --> Execution
    
    Execution --> FinalOutput["Branded PDF Report"]
```

**Key Execution Concepts:**
1. **Metadata Loading**: Claude identifies relevant skills via frontmatter scanning [README.md:23]().
2. **Lazy Loading**: Full instructions and resources load only when the skill is determined to be applicable [README.md:24-25]().
3. **Composability**: Multiple skills can remain available without overwhelming the context window [README.md:27]().

**Sources:** [README.md:19-27](), [README.md:68](), [README.md:85]()

---

# Page: Document Skills

# Document Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the four official Document Skills for complex file format manipulation and generation: `docx`, `pdf`, `pptx`, and `xlsx`. These skills enable Claude to create, edit, and analyze Microsoft Office and PDF documents with programmatic precision by leveraging specialized Python libraries within the skills framework.

**Sources:** [README.md:61-69]()

## Overview

Document Skills are specialized tools that extend Claude's capabilities for working with binary and structured document formats. Each skill follows the **progressive disclosure architecture**, loading only minimal metadata (~100 tokens) during initial discovery and full instructions only when a task requires specific document manipulation.

### Common Characteristics

| Characteristic | Implementation |
|----------------|----------------|
| **Primary Language** | Python with format-specific libraries |
| **Execution Model** | Claude coordinates script execution via the `scripts/` directory |
| **Discovery Cost** | ~100 tokens for metadata scanning |
| **Activation Cost** | <5k tokens for full instructions and script references |

### Skill Discovery and Execution Flow

The following diagram illustrates how Claude transitions from a natural language request to executing specific code entities within the Document Skills.

**Claude Document Skill Execution Flow**
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        UserReq["User Request: 'Create a monthly sales report in Excel'"]
    end

    subgraph "Claude Discovery (README.md:21-27)"
        Scan["Metadata Scan (~100 tokens)"]
        Match["Match found: 'xlsx' skill"]
    end

    subgraph "Code Entity Space (anthropics/skills/tree/main/skills/)"
        SkillFile["SKILL.md (Instructions & Examples)"]
        ScriptsDir["scripts/ directory"]
        
        subgraph "Specific Skill: xlsx (README.md:68)"
            CreateWB["create_workbook.py"]
            EditCells["edit_cells.py"]
            AddFormula["add_formulas.py"]
        end
    end

    UserReq --> Scan
    Scan --> Match
    Match --> SkillFile
    SkillFile --> ScriptsDir
    ScriptsDir --> CreateWB
    CreateWB --> Result["Final .xlsx Document"]

    style UserReq fill:#ffffff
    style CreateWB fill:#ffffff
    style SkillFile fill:#ffffff
```
**Sources:** [README.md:21-27](), [README.md:68]()

---

## The Document Skillset

### 1. docx Skill
The `docx` skill provides comprehensive Microsoft Word document manipulation. It is designed for tasks requiring high-fidelity text formatting and document structure management.

*   **Key Capabilities:** Create, edit, and analyze Word documents; support for tracked changes, comments, and formatting preservation.
*   **Implementation:** Typically utilizes the `python-docx` library within its `scripts/` directory to handle XML-based document structures.

**Sources:** [README.md:65]()

### 2. pdf Skill
The `pdf` skill is a comprehensive toolkit for PDF manipulation, bridging the gap between static documents and actionable data.

*   **Key Capabilities:** Extracting text and tables, creating new PDFs from scratch, merging/splitting existing documents, and handling interactive forms.
*   **Data Flow:** Often involves parsing binary streams into structured text for Claude to analyze, or generating layouts via libraries like `ReportLab` or `PyPDF2`.

**Sources:** [README.md:66]()

### 3. pptx Skill
The `pptx` skill enables automated presentation generation and analysis.

*   **Key Capabilities:** Create, edit, and analyze PowerPoint presentations; support for slide layouts, master templates, charts, and automated slide generation from text outlines.
*   **Workflow:** Claude maps user-provided outlines to specific slide layouts defined in the skill's `resources/` or template logic.

**Sources:** [README.md:67]()

### 4. xlsx Skill
The `xlsx` skill handles spreadsheet data with a focus on both structure and calculation.

*   **Key Capabilities:** Create, edit, and analyze Excel spreadsheets; support for formulas, cell formatting, data visualization (charts), and complex data analysis.
*   **Code Entities:** Uses Python scripts to interface with `openpyxl` or `pandas` to perform operations that would be too token-intensive to do in raw text.

**Sources:** [README.md:68]()

---

## Architectural Mapping

This diagram bridges the gap between the user's intent and the specific file-system entities that perform the work within the `anthropics/skills` repository.

**Mapping Intent to Code Entities**
```mermaid
graph LR
    subgraph "User Intent"
        I1["'Extract table from PDF'"]
        I2["'Add a slide to my deck'"]
    end

    subgraph "Skill Logic (SKILL.md)"
        S1["pdf/SKILL.md"]
        S2["pptx/SKILL.md"]
    end

    subgraph "Executable Scripts (scripts/)"
        F1["extract_tables.py"]
        F2["add_slide.py"]
    end

    I1 --> S1
    S1 --> F1
    I2 --> S2
    S2 --> F2

    style I1 fill:#ffffff
    style I2 fill:#ffffff
    style F1 fill:#ffffff
    style F2 fill:#ffffff
```
**Sources:** [README.md:15-17](), [README.md:65-68]()

---

## Installation and Usage

Document skills can be deployed across three primary interfaces, each utilizing different entry points to the codebase.

| Interface | Method | Reference |
|-----------|--------|-----------|
| **Claude.ai Web** | Enable in **Settings > Capabilities** | [README.md:31-36]() |
| **Claude Code CLI** | `/plugin marketplace add anthropics/skills` | [README.md:38-46]() |
| **Claude API** | Access via `/v1/skills` endpoint | [README.md:48-57]() |

### Example CLI Command
To add the official document skills to a local Claude Code environment:
```bash
/plugin marketplace add anthropics/skills
```
**Sources:** [README.md:42]()

---

## Security and Vetting

Because Document Skills execute arbitrary code (Python scripts) to manipulate files, they fall under the security considerations for the Skills framework.

*   **Execution Environment:** Scripts execute in a sandboxed environment provided by the Claude interface.
*   **Vetting Requirement:** Users should review the `scripts/` directory of any community-contributed document skills to ensure no malicious file system or network operations are performed.
*   **Official Trust:** Skills located under the `anthropics/` namespace are vetted by Anthropic.

**Sources:** [README.md:94-97]()

---

# Page: Design and Creative Skills

# Design and Creative Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document covers the four official design and creative skills maintained by Anthropic: `algorithmic-art`, `canvas-design`, `frontend-design`, and `slack-gif-creator`. These skills provide Claude with specialized capabilities for generating visual content, from generative art using p5.js to bold UI development and optimized GIF creation for Slack.

**Sources:** [README.md:70-82]()

---

## Skill Catalog Overview

The Design & Creative skills category contains distinct skills targeting different visual content and UI generation workflows:

| Skill Name | Repository Path | Primary Purpose | Key Technologies |
|------------|----------------|-----------------|------------------|
| `algorithmic-art` | `skills/algorithmic-art` | Generative art creation | p5.js, seeded randomness, flow fields |
| `canvas-design` | `skills/canvas-design` | Visual art design | PNG/PDF generation, design philosophies |
| `frontend-design` | `skills/frontend-design` | Bold UI/UX development | React, Tailwind CSS, anti-AI-slop logic |
| `slack-gif-creator` | `skills/slack-gif-creator` | Animated GIF creation | GIF optimization, Slack size constraints |

Each skill is a specialized folder containing a `SKILL.md` file (instructions/metadata), scripts, and resources that Claude dynamically discovers.

**Sources:** [README.md:15-18](), [README.md:70-82]()

---

## Skill Capabilities

### algorithmic-art
The `algorithmic-art` skill enables Claude to create generative art using p5.js. This skill focuses on procedural generation with deterministic output through seeded randomness.

- **Seeded Randomness**: Generates reproducible artwork using specific seed values.
- **Complex Systems**: Implements flow fields and particle systems for organic compositions.
- **p5.js Integration**: Leverages the creative coding library for canvas-based rendering.

**Sources:** [README.md:72]()

### canvas-design
The `canvas-design` skill provides Claude with visual design capabilities, producing static images in PNG and PDF formats. It applies established design philosophies to create purposeful visual compositions.

- **Format Support**: Generates high-quality `.png` and `.pdf` files.
- **Design Philosophies**: Implements principles such as balance, contrast, and hierarchy.
- **Visual Art**: Focuses on "beautiful visual art" rather than just functional diagrams.

**Sources:** [README.md:73]()

### frontend-design
The `frontend-design` skill is a specialized instruction set that forces Claude to move beyond generic AI-generated aesthetics.

- **Anti-AI Slop**: Specifically instructs Claude to avoid generic, "safe," or repetitive AI design patterns.
- **Bold Decisions**: Encourages high-contrast, unique, and opinionated UI choices.
- **Stack Optimization**: Works exceptionally well with React and Tailwind CSS for modern web development.

**Sources:** [README.md:78]()

### slack-gif-creator
The `slack-gif-creator` skill specializes in creating animated GIFs optimized for Slack's specific environment.

- **Constraint Optimization**: Adheres to Slack's file size limits to ensure GIFs auto-play.
- **Size Management**: Balances frame rate and resolution against Slack's upload restrictions.

**Sources:** [README.md:74]()

---

## Design Skills Execution Architecture

The following diagram illustrates how design skills integrate with Claude's execution environment, showing the workflow from natural language intent to the execution of specific code entities.

```mermaid
flowchart TB
    subgraph NaturalLanguageSpace["Natural Language Space (User Intent)"]
        ReqArt["'Make a flow field animation'"]
        ReqUI["'Build a landing page with bold UI'"]
        ReqGIF["'Create a reaction GIF for Slack'"]
    end

    subgraph SkillDiscovery["Discovery (Progressive Disclosure)"]
        DiscoveryEngine["Metadata Scanner<br/>(~100 tokens)"]
        AlgoArtMD["algorithmic-art/SKILL.md"]
        FrontEndMD["frontend-design/SKILL.md"]
        SlackGifMD["slack-gif-creator/SKILL.md"]
    end

    subgraph CodeEntitySpace["Code Entity Space (Execution)"]
        direction LR
        P5Runner["p5.js Engine<br/>(scripts/render.js)"]
        ReactTailwind["React + Tailwind<br/>(Artifacts)"]
        GifOptimizer["GIF Processing<br/>(scripts/optimize.py)"]
    end

    ReqArt --> DiscoveryEngine
    ReqUI --> DiscoveryEngine
    ReqGIF --> DiscoveryEngine

    DiscoveryEngine --> AlgoArtMD
    DiscoveryEngine --> FrontEndMD
    DiscoveryEngine --> SlackGifMD

    AlgoArtMD -.->|"Loads full instructions"| P5Runner
    FrontEndMD -.->|"Applies design rules"| ReactTailwind
    SlackGifMD -.->|"Executes script"| GifOptimizer
```

**Bridge: Intent to Code Entities**

This diagram shows how Claude transitions from a user's natural language request to specific skill files and execution environments. The "Progressive Disclosure Architecture" ensures that the full instruction set in `SKILL.md` is only loaded after the discovery engine identifies a match.

**Sources:** [README.md:21-27](), [README.md:72-78]()

---

## Logic Flow: Avoiding "AI Slop" in Frontend Design

The `frontend-design` skill functions as a logic filter that overrides standard LLM behavior.

```mermaid
flowchart TD
    subgraph Input["Input Processing"]
        UserPrompt["User Prompt:<br/>'Design a dashboard'"]
    end

    subgraph LogicFilter["frontend-design Logic"]
        SlopCheck{"Is output generic?"}
        ApplyBold["Apply 'Bold Decision' logic"]
        ConstraintCheck["Enforce Tailwind + React"]
    end

    subgraph Output["Output Generation"]
        StandardAI["Standard UI:<br/>Gray/Blue, Rounded, Safe"]
        FrontendDesignSkill["Skill Output:<br/>High Contrast, Custom Grids,<br/>Unique Typography"]
    end

    UserPrompt --> SlopCheck
    SlopCheck -->|Yes| ApplyBold
    ApplyBold --> ConstraintCheck
    ConstraintCheck --> FrontendDesignSkill
    SlopCheck -->|No Skill Active| StandardAI
```

**Frontend Design Logic Flow**

The `frontend-design` skill acts as a heuristic layer. It forces the model to evaluate its own design choices against a set of "anti-slop" criteria defined in its instructions.

**Sources:** [README.md:78]()

---

## Installation and Access

Design skills are available through three primary interfaces:

### Claude.ai Web Interface
1. Go to **Settings > Capabilities**.
2. Enable the **Skills** toggle.
3. Browse or upload custom skills.

**Sources:** [README.md:31-35]()

### Claude Code CLI
Official design skills are part of the standard Anthropic skills bundle.

```bash
# Install official design skills
/plugin marketplace add anthropics/skills

# Install a specific community design skill
/plugin add https://github.com/chrisvoncsefalvay/claude-d3js-skill
```

**Sources:** [README.md:40-46](), [README.md:122]()

### Claude API
Skills are accessible via the `/v1/skills` API endpoint, allowing for programmatic generation of design assets.

**Sources:** [README.md:48-50]()

---

## Data Flow and Token Efficiency

Design skills utilize a **progressive disclosure architecture** to remain efficient:

1.  **Metadata Scanning**: Claude scans the `SKILL.md` frontmatter (name and description) which consumes only ~30-50 tokens.
2.  **Full Loading**: If relevant, the full instructions (<5k tokens) are loaded into the context.
3.  **Resource Loading**: External scripts (e.g., p5.js scripts or GIF optimization scripts) and resources are loaded only during the execution phase.

**Sources:** [README.md:21-27]()

---

# Page: Development Skills

# Development Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the development-focused skills from the official Anthropic skills repository: `web-artifacts-builder`, `mcp-builder`, `webapp-testing`, and `frontend-design`. These skills provide specialized expertise for modern web development, API integration, and automated UI testing workflows.

For document-oriented development skills (working with docx, pdf, pptx, xlsx files), see [Document Skills](5.1). For design automation, see [Design and Creative Skills](5.2). For creating new skills, see [Skill Creation Tools](5.5).

**Sources:** [README.md:77-82]()

---

## Overview

The development skills category encompasses four distinct capabilities designed to assist Claude in technical tasks:

| Skill | Primary Function | Technology Stack | Use Cases |
|-------|-----------------|------------------|-----------|
| `frontend-design` | UI aesthetic guidance | React, Tailwind CSS | Avoiding "AI slop", bold UI decisions |
| `web-artifacts-builder` | HTML artifact generation | React, Tailwind CSS, shadcn/ui | Interactive web UIs, dashboards, prototypes |
| `mcp-builder` | MCP server creation guidance | Model Context Protocol, TS/Python | External API integration, DB connectivity |
| `webapp-testing` | Automated web testing | Playwright | UI verification, regression testing, debugging |

These skills target different stages of the development lifecycle: `web-artifacts-builder` and `frontend-design` focus on UI development within Claude's artifact system, `mcp-builder` enables integration with external services, and `webapp-testing` provides automated quality assurance.

**Sources:** [README.md:78-82]()

---

## web-artifacts-builder & frontend-design

### Description

The `web-artifacts-builder` skill specializes in creating complex HTML artifacts for the claude.ai interface. It is often paired with `frontend-design`, which instructs Claude to avoid generic "AI slop" aesthetics in favor of bold, professional design decisions.

**Repository Location:** `anthropics/skills/tree/main/skills/web-artifacts-builder`

**Sources:** [README.md:78-79]()

### Capabilities

The skill enables Claude to:

- Generate complete React applications within claude.ai artifacts [README.md:79]().
- Apply Tailwind CSS utility classes for responsive design [README.md:79]().
- Integrate `shadcn/ui` components such as buttons, forms, and charts [README.md:79]().
- Implement "bold design decisions" that avoid generic AI-generated looks [README.md:78]().

### Skill Structure and Data Flow

The following diagram bridges the Natural Language request to the Code Entities used by the skill.

**Natural Language to Code Entity Space: Web Artifacts**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["'Build a dashboard with shadcn'"]
        DesignReq["'Make it look professional, no AI slop'"]
    end

    subgraph "Code Entity Space (web-artifacts-builder & frontend-design)"
        SkillMD["SKILL.md (Instructions)"]
        ReactComp["React.js (Component Logic)"]
        Tailwind["Tailwind CSS (Styling)"]
        Shadcn["shadcn/ui (Component Library)"]
        FrontendRules["frontend-design rules (Aesthetics)"]
    end

    UserReq --> SkillMD
    DesignReq --> FrontendRules
    SkillMD --> ReactComp
    SkillMD --> Shadcn
    FrontendRules --> Tailwind
    ReactComp --> Artifact[".html Artifact Output"]
```
**Sources:** [README.md:78-79](), [README.md:15-17]()

### Usage Patterns

**Activation:** These skills activate automatically when Claude detects a request for UI creation or web prototyping.

**Common Request Patterns:**
- "Create an interactive dashboard using shadcn/ui."
- "Build a landing page with React and Tailwind."
- "Refactor this artifact to look more professional and bold."

**Sources:** [README.md:21-27](), [README.md:78-79]()

---

## mcp-builder

### Description

The `mcp-builder` skill provides comprehensive guidance for creating Model Context Protocol (MCP) servers. It teaches Claude how to build high-quality integrations that connect external APIs, databases, and services to Claude's execution environment.

**Repository Location:** `anthropics/skills/tree/main/skills/mcp-builder`

**Sources:** [README.md:80]()

### Capabilities

The skill enables Claude to:

- Design MCP server architectures (TypeScript or Python) [README.md:80]().
- Implement MCP protocol specifications for tools and resources [README.md:80]().
- Integrate external APIs and services into the Claude ecosystem [README.md:80]().

### Skills-MCP Relationship

**Natural Language to Code Entity Space: MCP Creation**
```mermaid
graph TB
    subgraph "Natural Language Space"
        IntegrateReq["'Connect Claude to my PostgreSQL DB'"]
        ToolReq["'Create a tool to fetch Jira tickets'"]
    end

    subgraph "Code Entity Space (mcp-builder)"
        SkillInstr["SKILL.md (MCP Specs)"]
        ServerTS["server.ts / main.py"]
        MCP_SDK["@modelcontextprotocol/sdk"]
        JSON_Config["claude_desktop_config.json"]
    end

    subgraph "External Systems"
        PostgreSQL["PostgreSQL DB"]
        JiraAPI["Jira REST API"]
    end

    IntegrateReq --> SkillInstr
    ToolReq --> SkillInstr
    SkillInstr --> ServerTS
    ServerTS --> MCP_SDK
    ServerTS --> PostgreSQL
    ServerTS --> JiraAPI
    ServerTS -.registered in.-> JSON_Config
```
**Sources:** [README.md:80](), [README.md:48-50]()

---

## webapp-testing

### Description

The `webapp-testing` skill provides automated testing capabilities for local web applications using Playwright. It enables UI verification, regression testing, and debugging workflows through browser automation.

**Repository Location:** `anthropics/skills/tree/main/skills/webapp-testing`

**Sources:** [README.md:81]()

### Capabilities

The skill enables Claude to:

- Write Playwright test scripts for UI verification [README.md:81]().
- Debug local web applications by interacting with the browser [README.md:81]().
- Automate end-to-end (E2E) testing flows [README.md:81]().

### Testing Workflow Architecture

```mermaid
graph TB
    subgraph "Environment"
        LocalApp["Local Web App (localhost)"]
        Browser["Playwright Browser (Chromium)"]
    end
    
    subgraph "webapp-testing Skill"
        TestSpec["Playwright API patterns"]
        Selectors["Best practices for Selectors"]
    end
    
    subgraph "Execution"
        TestScript["Generated .spec.ts / .spec.js"]
        Results["Test Results / Debug Logs"]
    end
    
    LocalApp --> Browser
    TestSpec --> TestScript
    Selectors --> TestScript
    TestScript --> Browser
    Browser --> Results
```
**Sources:** [README.md:81]()

---

## Installation and Execution

### Discovery and Execution Flow

Claude uses a **progressive disclosure architecture** to handle these development skills efficiently without overwhelming the context window.

1.  **Metadata Loading (~100 tokens):** Claude scans available skills (e.g., `web-artifacts-builder`, `mcp-builder`) to identify matches [README.md:23]().
2.  **Full Instructions (<5k tokens):** Claude loads the full `SKILL.md` content only when it determines the skill is relevant to the user's prompt [README.md:24]().
3.  **Bundled Resources:** Executable code or templates load only as needed [README.md:25]().

### Installation Methods

| Interface | Method |
|-----------|--------|
| **Claude.ai Web** | Enable toggle in [Settings > Capabilities](https://claude.ai/settings/capabilities) [README.md:33-34](). |
| **Claude Code CLI** | Use `/plugin marketplace add anthropics/skills` [README.md:42](). |
| **Claude API** | Use the `/v1/skills` endpoint [README.md:50](). |

**Sources:** [README.md:21-50]()

---

## Security Considerations

Development skills can execute arbitrary code in Claude's environment (especially via the CLI or local scripts).

- **Malicious Code:** Skills can potentially run scripts that interact with your local file system [README.md:94-95]().
- **Vetting:** Users should audit `SKILL.md` and any files in the `scripts/` directory before installation [README.md:17-18]().
- **Sandbox Limitations:** While the web interface is sandboxed, the Claude Code CLI has broader access to the local environment [README.md:38-46]().

**Sources:** [README.md:94-97]()

---

# Page: Communication Skills

# Communication Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the official communication-focused Claude Skills maintained by Anthropic. These skills help maintain consistent brand standards and produce professional internal communications. The two skills covered are `brand-guidelines` and `internal-comms`.

For skills related to visual design and creative content, see [Design and Creative Skills](5.2). For documentation and file manipulation skills, see [Document Skills](5.1).

**Sources:** [README.md:83-87]()

## Overview

Communication skills provide specialized expertise for two distinct communication scenarios:

1. **Brand Consistency**: Applying official brand standards to visual artifacts.
2. **Internal Communications**: Producing structured internal messaging.

Both skills follow the standard skill architecture with YAML frontmatter, markdown instructions, and optional supporting resources. They are designed to work within Claude's artifact generation workflow, particularly for `claude.ai` web interface users who create HTML artifacts.

```mermaid
graph TB
    subgraph "Communication_Skills_Ecosystem"
        UserRequest["User Request<br/>(e.g., 'Create a branded dashboard')"]
        
        subgraph "Skill_Selection"
            SkillDiscovery["Claude scans skill frontmatter<br/>(30-50 tokens per skill)"]
            BrandFront["brand-guidelines frontmatter:<br/>name, description"]
            CommsFront["internal-comms frontmatter:<br/>name, description"]
        end
        
        subgraph "Skill_Loading"
            BrandSkill["brand-guidelines/SKILL.md<br/>Full instructions loaded"]
            CommsSkill["internal-comms/SKILL.md<br/>Full instructions loaded"]
            BrandResources["resources/<br/>Color codes, typography specs"]
            CommsResources["resources/<br/>Templates, examples"]
        end
        
        subgraph "Execution_Context"
            ClaudeArtifacts["claude.ai Artifacts<br/>HTML/React generation"]
            BrandApplication["Apply brand colors,<br/>typography, styles"]
            CommsGeneration["Generate status reports,<br/>newsletters, FAQs"]
        end
        
        Output["Branded Artifact or<br/>Communication Document"]
    end
    
    UserRequest --> SkillDiscovery
    SkillDiscovery --> BrandFront
    SkillDiscovery --> CommsFront
    
    BrandFront -->|"Relevant"| BrandSkill
    CommsFront -->|"Relevant"| CommsSkill
    
    BrandSkill --> BrandResources
    CommsSkill --> CommsResources
    
    BrandResources --> ClaudeArtifacts
    BrandSkill --> BrandApplication
    CommsSkill --> CommsGeneration
    
    BrandApplication --> Output
    CommsGeneration --> Output
```

**Sources:** [README.md:15-27](), [README.md:83-87]()

## Skill Architecture

Communication skills follow the standard skill structure defined in the repository. Each skill is a folder containing structured components:

| Component | Purpose | Example Path |
|-----------|---------|--------------|
| `SKILL.md` | YAML frontmatter + instructions | `brand-guidelines/SKILL.md` |
| `scripts/` | Executable scripts (optional) | `brand-guidelines/scripts/` |
| `resources/` | Supporting files, templates, specs | `brand-guidelines/resources/` |

The frontmatter contains `name` and `description` fields used for skill discovery, consuming only ~100 tokens until the skill is loaded. The markdown body contains detailed instructions that Claude reads when the skill is activated.

**Sources:** [README.md:15-27](), [README.md:83-87]()

## brand-guidelines Skill

The `brand-guidelines` skill applies Anthropic's official brand colors and typography standards to artifacts generated in `claude.ai`.

### Purpose and Scope

This skill ensures visual consistency across artifacts by embedding knowledge of:
- Official Anthropic color palette (hex codes, usage guidelines).
- Typography standards (font families, sizes, weights).
- Layout and spacing conventions.
- Component styling patterns.

The skill is particularly valuable for users creating dashboards, presentations, or web interfaces that should reflect Anthropic's brand identity.

```mermaid
graph LR
    subgraph "brand-guidelines_Skill_Components"
        SKILL_MD["brand-guidelines/SKILL.md"]
        
        subgraph "Frontmatter"
            Name["name: brand-guidelines"]
            Desc["description: Apply Anthropic's official brand colors and typography"]
        end
        
        subgraph "Instructions"
            ColorGuide["Color Palette Guidelines<br/>(Primary, secondary, accents)"]
            TypoGuide["Typography Standards<br/>(Fonts, sizes, hierarchy)"]
            UsageExamples["Usage Examples<br/>(Buttons, headers, layouts)"]
        end
        
        subgraph "Resources"
            ColorSpecs["resources/colors.json<br/>Hex codes, RGBA values"]
            FontSpecs["resources/typography.json<br/>Font families, weights"]
        end
    end
    
    subgraph "Application_Context"
        ReactArtifact["React Component in<br/>claude.ai Artifact"]
        TailwindCSS["Tailwind CSS Classes"]
        InlineStyles["Inline Style Objects"]
    end
    
    SKILL_MD --> ColorGuide
    SKILL_MD --> TypoGuide
    SKILL_MD --> UsageExamples
    
    ColorSpecs --> ColorGuide
    FontSpecs --> TypoGuide
    
    ColorGuide --> TailwindCSS
    TypoGuide --> TailwindCSS
    ColorGuide --> InlineStyles
    TypoGuide --> InlineStyles
    
    TailwindCSS --> ReactArtifact
    InlineStyles --> ReactArtifact
```

### Usage Patterns

The skill activates when users request artifacts that would benefit from brand consistency:

**Trigger Patterns:**
- "Create a dashboard with Anthropic brand colors"
- "Make this interface follow Anthropic's design system"
- "Apply official brand guidelines to this component"

**Typical Workflow:**
1. User requests branded artifact creation or modification.
2. Claude identifies `brand-guidelines` skill as relevant via frontmatter scanning.
3. Skill instructions load (full `SKILL.md` content).
4. Claude applies brand standards to generated React/HTML code.
5. Artifact renders with consistent colors, typography, and styling.

**Sources:** [README.md:21-27](), [README.md:85]()

### Integration with Artifacts

The skill is optimized for `claude.ai`'s artifact system, particularly HTML artifacts built with React, Tailwind CSS, and shadcn/ui components (see [Development Skills](5.3) for `web-artifacts-builder`). Brand guidelines are applied during code generation rather than as post-processing.

**Example Application Areas:**
- Component color schemes (`className="bg-primary text-white"`).
- Typography hierarchies (`className="font-sans text-lg font-semibold"`).
- Button styling (primary, secondary, tertiary variants).
- Layout spacing and padding conventions.

**Sources:** [README.md:79](), [README.md:85]()

## internal-comms Skill

The `internal-comms` skill specializes in writing internal communications such as status reports, newsletters, and FAQs.

### Purpose and Scope

This skill provides structured templates and writing guidance for common internal communication formats:
- **Status Reports**: Project updates, progress tracking, blockers.
- **Newsletters**: Team announcements, highlights, upcoming events.
- **FAQs**: Question-answer pairs, policy clarifications.
- **Memos**: Policy updates, process changes, organizational announcements.

The skill encodes best practices for tone, structure, and information hierarchy in internal communications.

```mermaid
graph TB
    subgraph "internal-comms_Skill_Structure"
        SKILL_MD["internal-comms/SKILL.md"]
        
        subgraph "Frontmatter"
            Name["name: internal-comms"]
            Desc["description: Write internal communications like status reports, newsletters, FAQs"]
        end
        
        subgraph "Instruction_Sections"
            StatusReports["Status Report Format<br/>(Structure, key sections)"]
            Newsletters["Newsletter Format<br/>(Headers, body, CTAs)"]
            FAQs["FAQ Format<br/>(Q&A structure, tone)"]
            ToneGuidance["Tone and Voice Guidelines<br/>(Professional, concise, clear)"]
        end
        
        subgraph "Resources"
            Templates["resources/templates/<br/>status-report.md<br/>newsletter.md<br/>faq.md"]
            Examples["resources/examples/<br/>Good/bad examples"]
        end
    end
    
    subgraph "Usage_Scenarios"
        UserQuery["User: 'Write a status report for Q4 project updates'"]
        QueryAnalysis["Claude identifies<br/>internal-comms relevance"]
        SkillLoad["Load internal-comms/SKILL.md<br/>and status report template"]
        Generation["Generate structured<br/>status report"]
        Output["Formatted communication<br/>ready for distribution"]
    end
    
    SKILL_MD --> StatusReports
    SKILL_MD --> Newsletters
    SKILL_MD --> FAQs
    SKILL_MD --> ToneGuidance
    
    Templates --> StatusReports
    Templates --> Newsletters
    Templates --> FAQs
    Examples --> ToneGuidance
    
    UserQuery --> QueryAnalysis
    QueryAnalysis --> SkillLoad
    StatusReports --> SkillLoad
    Templates --> SkillLoad
    SkillLoad --> Generation
    Generation --> Output
```

### Communication Formats

The skill provides specialized guidance for multiple communication types:

| Format | Structure | Key Sections |
|--------|-----------|--------------|
| **Status Report** | Project-focused update | Summary, Progress, Blockers, Next Steps, Timeline |
| **Newsletter** | Team-wide broadcast | Header/Intro, Highlights, Upcoming, Action Items, Footer |
| **FAQ** | Question-answer pairs | Categories, Q&A pairs, Additional Resources |
| **Memo** | Policy/process update | Subject, Background, Changes, Action Required, Timeline |

Each format includes:
- Structural templates (section ordering, hierarchy).
- Tone guidance (formal vs. informal, technical detail level).
- Length recommendations (executive summary vs. detailed).

**Sources:** [README.md:86]()

### Usage Patterns

The skill activates when Claude detects internal communication writing requests:

**Trigger Patterns:**
- "Write a status report for the Q4 migration project"
- "Create a newsletter announcing the new policy"
- "Generate an FAQ about our remote work policy"
- "Draft a memo about the upcoming org changes"

**Typical Workflow:**
1. User requests specific communication type.
2. Claude identifies `internal-comms` skill via frontmatter scanning.
3. Relevant template and guidelines load.
4. Claude generates structured content following template.
5. User receives formatted document ready for review/distribution.

**Sources:** [README.md:21-27](), [README.md:86]()

## Composability and Integration

Communication skills can compose with other skills for enhanced functionality:

```mermaid
graph TB
    subgraph "Multi-Skill_Composition_Examples"
        Scenario1["Create branded internal dashboard"]
        Scenario2["Generate visual status report"]
        Scenario3["Build FAQ artifact with brand styling"]
    end
    
    subgraph "Skill_Coordination"
        BrandGuidelines["brand-guidelines skill"]
        InternalComms["internal-comms skill"]
        WebArtifactsBuilder["web-artifacts-builder skill"]
        DocxSkill["docx skill"]
    end
    
    subgraph "Execution_Flow"
        Discovery["Claude scans all installed skills<br/>(~100 tokens each)"]
        Selection["Identifies relevant skills<br/>based on task requirements"]
        Loading["Loads full content of<br/>selected skills"]
        Coordination["Coordinates skill usage<br/>(automatic composition)"]
        Execution["Executes task using<br/>multiple skills' expertise"]
    end
    
    subgraph "Output_Examples"
        BrandedDashboard["HTML artifact with brand colors<br/>displaying project status"]
        StyledReport["Word document with status report<br/>content and brand typography"]
        BrandedFAQ["Interactive FAQ artifact<br/>with brand styling"]
    end
    
    Scenario1 --> Discovery
    Scenario2 --> Discovery
    Scenario3 --> Discovery
    
    Discovery --> Selection
    Selection --> BrandGuidelines
    Selection --> InternalComms
    Selection --> WebArtifactsBuilder
    Selection --> DocxSkill
    
    BrandGuidelines --> Loading
    InternalComms --> Loading
    WebArtifactsBuilder --> Loading
    DocxSkill --> Loading
    
    Loading --> Coordination
    Coordination --> Execution
    
    Execution --> BrandedDashboard
    Execution --> StyledReport
    Execution --> BrandedFAQ
```

### Common Composition Patterns

**Pattern 1: Branded Artifacts**
- **Skills**: `brand-guidelines` + `web-artifacts-builder`
- **Use Case**: Create interactive dashboards, admin panels, or data visualizations with consistent Anthropic brand identity.
- **Coordination**: `web-artifacts-builder` handles React/Tailwind structure, `brand-guidelines` provides color and typography specifications.

**Pattern 2: Formatted Documents**
- **Skills**: `internal-comms` + `docx` (see [Document Skills](5.1))
- **Use Case**: Generate status reports or newsletters as formatted Word documents.
- **Coordination**: `internal-comms` provides content structure and tone, `docx` handles document formatting and file generation.

**Pattern 3: Branded Communications**
- **Skills**: `internal-comms` + `brand-guidelines` + `web-artifacts-builder`
- **Use Case**: Create internal FAQ pages or documentation sites with brand styling.
- **Coordination**: `internal-comms` structures content, `brand-guidelines` applies styling, `web-artifacts-builder` generates interactive HTML.

**Sources:** [README.md:27](), [README.md:65](), [README.md:79](), [README.md:85-86]()

## Token Efficiency

Communication skills maintain the standard token-efficient architecture:

| State | Token Usage | Content |
|-------|-------------|---------|
| **Discovery** | ~100 tokens | Metadata scanning (YAML frontmatter: `name`, `description`) |
| **Loaded** | Full content | Complete `SKILL.md` instructions + resources (<5k tokens) |

This allows Claude to have hundreds of skills available without context window bloat. Skills only load when relevant to the current task.

**Sources:** [README.md:21-27]()

## Installation and Usage

Communication skills are available through all three Claude interfaces:

### Claude.ai Web Interface
1. Go to [Settings > Capabilities](https://claude.ai/settings/capabilities).
2. Enable Skills toggle.
3. Browse or upload `brand-guidelines` and `internal-comms`.
4. **For Team/Enterprise**: Admin must enable Skills organization-wide first.

### Claude Code CLI
```bash
# Install skills from marketplace
/plugin marketplace add anthropics/skills

# Or install from local directory
/plugin add /path/to/skill-directory
```

### Claude API
Skills are accessible via the `/v1/skills` API endpoint.
```python
import anthropic
client = anthropic.Client(api_key="your-api-key")
# Skills activate automatically based on task relevance
```

**Sources:** [README.md:31-50]()

---

# Page: Skill Creation Tools

# Skill Creation Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides detailed technical documentation for tools that assist in creating Claude Skills, with primary focus on the `skill-creator` skill. This skill demonstrates a meta-capability: using Claude Skills to create other Claude Skills, lowering the barrier to entry for non-technical users while maintaining structural consistency across generated skills.

For information about manually creating skills, see [Manual Skill Development](). For the complete skill creation lifecycle, see [Creating Skills]().

**Sources:** [README.md:90-92](), [README.md:138-145]()

## Overview

The skill creation tools ecosystem consists of two primary approaches:

1.  **skill-creator skill** - Interactive, Q&A-based skill generation tool (official Anthropic skill) [README.md:90-92]()
2.  **Manual creation** - Direct construction of skill folder structures and `SKILL.md` files [README.md:147-193]()

The `skill-creator` skill is the recommended approach for users who want guided assistance in structuring their expertise into a properly formatted skill. It demonstrates the system's self-referential capability and serves as both a productivity tool and a reference implementation for skill structure best practices.

**Sources:** [README.md:90-92](), [README.md:138-145](), [README.md:147-193]()

## Meta-Capability Architecture

The following diagram illustrates how the `skill-creator` acts as a bridge between a user's natural language intent and the concrete code entities required for a functional skill.

**Natural Language to Code Entity Mapping**

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserIntent["User Intent:<br/>'Create a skill for [task]'"]
        QA["Interactive Q&A Session<br/>(Workflow Questions)"]
    end
    
    subgraph "Code Entity Space (System Names)"
        SkillCreator["Skill: skill-creator"]
        SkillMD["file: SKILL.md"]
        ScriptsDir["dir: scripts/"]
        ResourcesDir["dir: resources/"]
        Frontmatter["YAML Frontmatter<br/>(name, description)"]
    end
    
    UserIntent --> SkillCreator
    SkillCreator --> QA
    QA -- "instantiates" --> SkillMD
    SkillMD -- "contains" --> Frontmatter
    SkillCreator -- "generates" --> ScriptsDir
    SkillCreator -- "generates" --> ResourcesDir
```

**Meta-Capability Pattern**

The `skill-creator` skill exemplifies a recursive capability in the Claude Skills system: a skill that creates other skills [README.md:90-92](). This meta-pattern provides several architectural benefits:

1.  **Consistency Enforcement** - All generated skills follow the same structural patterns defined in `skill-creator`'s logic.
2.  **Barrier Reduction** - Non-technical users can create well-structured skills without understanding YAML frontmatter syntax or file system conventions.
3.  **Best Practices Codification** - `skill-creator` embeds best practices directly into the generation process.
4.  **Self-Improvement** - The skills system can improve its own extensibility by improving the `skill-creator` skill.

The self-reference loop (skills creating skills) is a key architectural feature that distinguishes Claude Skills from static template systems.

**Sources:** [README.md:90-92](), [README.md:138-145]()

## skill-creator Workflow

The workflow transitions from abstract user requirements to the specific file structures required by the Claude runtime.

**Execution Flow to File System**

```mermaid
sequenceDiagram
    participant User
    participant Claude as "Claude (Runtime)"
    participant SC as "Skill: skill-creator"
    participant FS as "Local File System"
    
    User->>Claude: "Use skill-creator to build..."
    Claude->>Claude: Scan Frontmatter (30-50 tokens)
    Claude->>SC: Load SKILL.md full content
    
    Note over User,SC: Interactive Q&A Session
    SC->>User: "What task should this skill help with?"
    User->>SC: "Automated code review"
    
    SC->>SC: Generate Frontmatter (name: code-reviewer)
    SC->>SC: Generate Instructions (Markdown)
    
    SC->>FS: mkdir "code-reviewer/"
    SC->>FS: write "code-reviewer/SKILL.md"
    SC->>FS: mkdir "code-reviewer/scripts/"
    
    SC->>User: "Skill 'code-reviewer' created successfully."
```

**Interactive Q&A Session**

The `skill-creator` workflow consists of five primary phases [README.md:138-145]():

1.  **Invocation** - User requests skill creation with initial task description.
2.  **Discovery Phase** - Claude loads `skill-creator` through frontmatter scanning (30-50 tokens) [README.md:23-27]().
3.  **Interactive Questioning** - Q&A session to extract workflow knowledge.
4.  **Generation Phase** - Template instantiation and structure creation.
5.  **Output Delivery** - Complete skill folder structure with `SKILL.md`.

The Q&A approach allows `skill-creator` to adapt to different skill types without requiring predefined templates for every use case.

**Sources:** [README.md:23-27](), [README.md:138-145]()

## Generated Skill Structure

The `skill-creator` generates a complete skill directory conforming to the Claude Skills specification [README.md:147-177]():

| Component | File Path | Purpose |
| :--- | :--- | :--- |
| **Root Directory** | `my-skill/` | Contains all skill components |
| **Main File** | `SKILL.md` | YAML frontmatter + markdown instructions |
| **Scripts Directory** | `scripts/` | Optional executable scripts (Python, JS, etc.) |
| **Resources Directory** | `resources/` | Optional supporting files (templates, configs) |

**SKILL.md Structure**

The generated `SKILL.md` follows a strict format required for discovery and execution:

```yaml
---
name: my-skill
description: Brief description for skill discovery (keep concise)
---

# Detailed Instructions

Claude will read these instructions when the skill is activated.

## Usage
Explain how to use this skill...

## Examples
Provide clear examples...
```

The generated file includes:
*   **YAML Frontmatter** - Delimited by `---`, contains `name` and `description` fields [README.md:23-27]().
*   **Instructions** - Markdown-formatted guidance for Claude.
*   **Usage Section** - Explains how to invoke the skill.
*   **Examples Section** - Provides concrete usage scenarios.

**Sources:** [README.md:23-27](), [README.md:147-177]()

## skill-creator vs Manual Creation

| Aspect | skill-creator | Manual Creation |
| :--- | :--- | :--- |
| **Learning Curve** | Low - guided process | Medium - requires format knowledge |
| **Speed** | Fast for simple skills | Faster for experienced users |
| **Control** | Limited to Q&A options | Complete control |
| **Consistency** | Guaranteed structure | Depends on creator |
| **Best Practices** | Automatically applied | Manual implementation |
| **Target User** | Non-technical, beginners | Developers, advanced users |

**When to Use skill-creator**
*   First skill creation experience.
*   Rapid prototyping of new skills.
*   Ensuring structural consistency across a team.
*   Standard workflow documentation.

**When to Use Manual Creation**
*   Complex multi-file skill structures.
*   Custom organization requirements.
*   Advanced script integration in the `scripts/` directory.
*   Precise control over formatting and prompt engineering.

**Sources:** [README.md:138-177]()

## Installation and Access

The `skill-creator` skill is available through all standard Claude Skills installation channels:

### 1. Claude.ai Web Interface
*   Navigate to **Settings > Capabilities** [README.md:33-34]().
*   Enable **Skills** toggle.
*   Browse for `skill-creator` in official skills and enable it [README.md:90-92]().

### 2. Claude Code CLI
```bash
# Install official skills marketplace
/plugin marketplace add anthropics/skills

# skill-creator is included in the official skills collection
```
*Source:* [README.md:42-46]()

### 3. Claude API
*   Access via the `/v1/skills` endpoint [README.md:50]().
*   `skill-creator` is available in the official skills catalog for programmatic invocation.

**Invocation**
Once installed, `skill-creator` is invoked through natural language:
`User: "Use the skill-creator to help me build a skill for automated code review"`

Claude will then perform the **Progressive Disclosure** steps: scanning metadata (~100 tokens) and then loading full instructions (<5k tokens) [README.md:21-27]().

**Sources:** [README.md:21-27](), [README.md:33-50](), [README.md:90-92]()

## Technical Implementation Details

The `skill-creator` skill is essentially a "Self-Referential Prompt" that understands the `SKILL.md` specification.

| Component | Location | Function |
| :--- | :--- | :--- |
| **Frontmatter** | `SKILL.md` header | Defines skill identity for discovery |
| **Instructions** | `SKILL.md` body | Specifies the Q&A flow and generation logic |
| **Template Engine** | Logic within Instructions | Instantiates new skill structures based on user input |
| **Validation Logic** | Logic within Instructions | Verifies that the generated YAML and Markdown are valid |

**Discovery Mechanism**
When a user invokes `skill-creator`, Claude performs:
1.  **Frontmatter Scanning** - Reads `name: skill-creator` and `description` (30-50 tokens).
2.  **Relevance Evaluation** - Determines if `skill-creator` matches user intent.
3.  **Full Load** - Loads complete instructions from the `skill-creator` `SKILL.md`.
4.  **Execution** - Follows instructions to conduct Q&A and generate output.

This lazy-loading pattern ensures `skill-creator` only consumes full context tokens when actually needed [README.md:21-27]().

**Sources:** [README.md:21-27](), [README.md:90-92]()

## Summary

The `skill-creator` skill represents a key meta-capability in the Claude Skills ecosystem: a skill that creates other skills [README.md:90-92](). It lowers barriers to skill creation through interactive Q&A while maintaining structural consistency and best practices. The tool integrates seamlessly into the skill lifecycle, converging with manually created skills at the validation phase and following identical distribution and deployment paths.

**Sources:** [README.md:90-92](), [README.md:138-145]()

---

# Page: Community Skills

# Community Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents community-maintained Claude Skills—third-party extensions created and distributed by individuals and organizations outside of Anthropic. Community skills extend Claude's capabilities through specialized workflows, development patterns, and domain-specific expertise contributed by the broader ecosystem.

For official Anthropic-maintained skills, see [Official Skills](#5). For security considerations when using community skills, see [Security](#7). For creating your own skills, see [Creating Skills](#4).

**Sources:** [README.md:92-127]()

---

## Community Skills Ecosystem

Community skills exist in a distributed ecosystem spanning individual repositories, curated collections, and marketplace plugins. Unlike official skills which are centrally maintained, community skills are distributed across GitHub repositories with varying levels of maturity, documentation, and verification.

### Distribution and Discovery Architecture

The ecosystem operates on a hub-and-spoke model where `awesome-claude-skills` acts as a curated discovery layer pointing to distributed skill sources. The `superpowers-marketplace` plugin provides packaged access to the `obra/superpowers` ecosystem through Claude Code's marketplace commands.

```mermaid
graph TB
    subgraph "Skill Sources (Code Entity Space)"
        OfficialSkills["anthropics/skills<br/>(Official Repository)"]
        SuperpowersCore["obra/superpowers<br/>(Core Collection)"]
        SuperpowersSkills["obra/superpowers-skills<br/>(Community Editable)"]
        SuperpowersLab["obra/superpowers-lab<br/>(Experimental)"]
        IndividualRepos["Individual Repositories<br/>(ios-simulator-skill, ffuf-web-fuzzing, etc.)"]
    end
    
    subgraph "Marketplace & CLI (System Space)"
        CLIMarketplace["/plugin marketplace add"]
        CLILocal["/plugin add /path"]
        SuperpowersMarket["obra/superpowers-marketplace"]
    end
    
    subgraph "Installation Methods"
        WebUI["claude.ai Settings > Capabilities"]
        API["/v1/skills API endpoint"]
    end
    
    subgraph "Discovery Layer"
        AwesomeList["travisvn/awesome-claude-skills<br/>README.md"]
    end
    
    OfficialSkills -.cataloged by.-> AwesomeList
    SuperpowersCore -.cataloged by.-> AwesomeList
    SuperpowersLab -.cataloged by.-> AwesomeList
    IndividualRepos -.cataloged by.-> AwesomeList
    
    SuperpowersCore --> SuperpowersMarket
    SuperpowersLab --> SuperpowersMarket
    
    SuperpowersMarket --> CLIMarketplace
    IndividualRepos --> CLILocal
    AwesomeList --> WebUI
    
    CLIMarketplace --> ClaudeCode["Claude Code CLI"]
    CLILocal --> ClaudeCode
    WebUI --> ClaudeDesktop["Claude Desktop/Web"]
```

**Sources:** [README.md:31-50](), [README.md:101-112](), [README.md:115-127]()

---

## Collections & Libraries

### Superpowers Collection

The `obra/superpowers` collection is a comprehensive skills library for Claude Code containing 20+ battle-tested skills focused on development workflows, TDD patterns, and collaborative programming. It introduces specific commands like `/brainstorm` and `/write-plan` to the Claude environment.

For details, see [Superpowers Collection](#6.1).

**Key Components:**
- **Main Repository:** `github.com/obra/superpowers` [README.md:101]()
- **Marketplace Plugin:** `obra/superpowers-marketplace` [README.md:105]()
- **Core Commands:** `/brainstorm`, `/write-plan`, `/execute-plan` [README.md:102]()

**Sources:** [README.md:101-106]()

### Superpowers Lab

The `superpowers-lab` repository contains experimental skills for the Claude Code Superpowers ecosystem. These skills use cutting-edge techniques still under refinement and may change over time as patterns are validated.

For details, see [Superpowers Lab](#6.2).

**Key Characteristics:**
- Experimental techniques and patterns [README.md:108]()
- Higher change frequency than the core collection [README.md:108]()
- Accessible via the `superpowers-marketplace` plugin [README.md:110]()

**Sources:** [README.md:107-111]()

---

## Notable Individual Skills

Individual community skills are standalone repositories maintained by independent developers. These skills target specific use cases not covered by official skills or larger collections, ranging from security fuzzing to mobile simulation.

For details, see [Notable Individual Skills](#6.3).

### High-Level Skill Mapping

The following diagram bridges specific community repositories (Code Entity Space) to their functional domains in the Claude ecosystem (Natural Language Space).

```mermaid
graph LR
    subgraph "Functional Domains (Natural Language)"
        MobileDev["Mobile Development & Testing"]
        Security["Penetration Testing & Fuzzing"]
        Automation["Browser & Web Automation"]
        DataViz["Data Visualization"]
        Science["Scientific Research"]
    end
    
    subgraph "Community Repositories (Code Entities)"
        IOSSim["conorluddy/ios-simulator-skill"]
        FFuf["jthack/ffuf_claude_skill"]
        Playwright["lackeyjb/playwright-skill"]
        D3js["chrisvoncsefalvay/claude-d3js-skill"]
        Scientific["K-Dense-AI/claude-scientific-skills"]
    end
    
    IOSSim --> MobileDev
    FFuf --> Security
    Playwright --> Automation
    D3js --> DataViz
    Scientific --> Science
```

### Notable Skills Summary

| Skill | Repository | Key Capability |
|-------|-----------|----------------|
| **ios-simulator-skill** | `conorluddy/ios-simulator-skill` | iOS app building and navigation [README.md:119]() |
| **ffuf-web-fuzzing** | `jthack/ffuf_claude_skill` | Expert guidance for ffuf web fuzzing [README.md:120]() |
| **playwright-skill** | `lackeyjb/playwright-skill` | Browser automation using Playwright [README.md:121]() |
| **claude-d3js-skill** | `chrisvoncsefalvay/claude-d3js-skill` | Visualizations in d3.js [README.md:122]() |
| **loki-mode** | `asklokesh/claudeskill-loki-mode` | Multi-agent autonomous startup system [README.md:125]() |

**Sources:** [README.md:117-126]()

---

## Installation and Trust

### Installation Methods by Platform

Community skills are installed differently depending on the user's interface:

*   **Claude Code CLI**: Uses `/plugin marketplace add` for collections or `/plugin add <path|url>` for individual repositories [README.md:42-45]().
*   **Claude.ai Web**: Managed via **Settings > Capabilities** by uploading skill folders or `SKILL.md` files [README.md:33-35]().
*   **Claude API**: Programmatic access via the `/v1/skills` endpoint [README.md:50]().

### Security Warning

All community skills are subject to the security warning in the repository:

> [!Warning]
> Skills can execute arbitrary code in Claude's environment. [README.md:94-97]()

For comprehensive security guidance including skill auditing procedures, see [Security](#7).

**Sources:** [README.md:31-50](), [README.md:94-98]()

---

# Page: Superpowers Collection

# Superpowers Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the **obra/superpowers** core skills library, a comprehensive collection of 20+ battle-tested skills for Claude Code that provides structured workflows for planning, execution, and development patterns. The collection features command-based interfaces (`/brainstorm`, `/write-plan`, `/execute-plan`), a `skills-search` tool, and specialized patterns for test-driven development (TDD) and debugging.

For experimental and in-development skills from the same author, see [6.2 Superpowers Lab](). For other community-maintained skills, see [6.3 Notable Individual Skills]().

**Sources:** [README.md:101-111]()

## Collection Overview

The Superpowers collection represents a curated library of production-ready skills maintained by Jesse Vincent (obra). Unlike individual standalone skills, this collection provides an integrated ecosystem with coordinated commands and shared patterns designed specifically for Claude Code workflows.

### Key Characteristics

| Characteristic | Description |
|---|---|
| **Size** | 20+ skills |
| **Maturity** | Battle-tested, production-ready |
| **Target Platform** | Claude Code CLI |
| **Installation Method** | `/plugin marketplace add obra/superpowers-marketplace` |
| **Repository** | [obra/superpowers](https://github.com/obra/superpowers) |
| **Community Repository** | [obra/superpowers-skills](https://github.com/obra/superpowers-skills) |
| **Documentation** | [Blog: Superpowers](https://blog.fsck.com/2025/10/09/superpowers/) |

**Sources:** [README.md:101-105]()

## Architecture: Command System and Component Hierarchy

```mermaid
graph TB
    subgraph "SuperpowersCollection"
        ["Claude Code CLI"] -- "executes" --> B["/brainstorm"]
        ["Claude Code CLI"] -- "executes" --> W["/write-plan"]
        ["Claude Code CLI"] -- "executes" --> E["/execute-plan"]
        
        subgraph "DiscoveryAndSearch"
            S["skills-search tool"]
        end
        
        subgraph "CoreSkillsLibrary"
            P1["TDD Patterns"]
            P2["Debugging Patterns"]
            P3["Collaboration Patterns"]
            S20["20+ Individual Skills"]
        end
    end
    
    B --> S20
    W --> S20
    E --> S20
    S -. "scans" .-> S20
    S20 --> P1
    S20 --> P2
    S20 --> P3

    subgraph "Distribution"
        M["obra/superpowers-marketplace"] -- "installs to" --> ["Claude Code CLI"]
        G["obra/superpowers GitHub"] -- "feeds" --> M
    end
```

**Diagram: Superpowers Collection Component Architecture**

This diagram illustrates the hierarchical structure of the Superpowers collection. The system provides three primary command interfaces (`/brainstorm`, `/write-plan`, `/execute-plan`) accessible through Claude Code CLI, which orchestrate access to the underlying 20+ skills library. The `skills-search` tool provides discoverability across the collection. Development patterns (TDD, debugging, collaboration) are implemented as specialized configurations within the skills library.

**Sources:** [README.md:101-106]()

## Core Commands: Planning and Execution Workflow

The Superpowers collection structures development work around three sequential commands that form a complete workflow from ideation through implementation.

### Command Workflow

```mermaid
flowchart LR
    ["Problem Statement"] --> B["/brainstorm command"]
    B --> ["Ideas & Approaches"]
    ["Ideas & Approaches"] --> W["/write-plan command"]
    W --> ["Structured Plan"]
    ["Structured Plan"] --> E["/execute-plan command"]
    E --> ["Code Implementation"]
    ["Code Implementation"] -. "iteration" .-> B
```

**Diagram: Three-Stage Command Workflow**

This sequential workflow diagram shows how the three core commands create a structured development process. Each command produces artifacts consumed by the next stage, with an implicit feedback loop from execution back to brainstorming for iterative refinement.

**Sources:** [README.md:102]()

### /brainstorm Command
The `/brainstorm` command facilitates ideation and problem space exploration. It helps Claude generate multiple approaches, identify edge cases, and consider architectural implications before committing to implementation details.

### /write-plan Command
The `/write-plan` command transforms brainstorming output into a structured, executable plan. It decomposes complex tasks into actionable subtasks, identifies dependencies, and establishes a clear implementation order.

### /execute-plan Command
The `/execute-plan` command takes a structured plan and implements it step-by-step. It orchestrates file modifications, script executions, and validates changes against the plan's requirements.

**Sources:** [README.md:102]()

## Skills Discovery: skills-search Tool

```mermaid
graph TB
    subgraph "Natural Language Space"
        UQ["User Query: 'How do I test this?'"]
    end

    subgraph "Code Entity Space"
        direction TB
        SST["skills-search script"]
        SM["SKILL.md Frontmatter"]
        SD["Skill Description Field"]
    end

    UQ -- "invokes" --> SST
    SST -- "parses" --> SM
    SM -- "extracts" --> SD
    SD -- "matches" --> UQ
```

**Diagram: Bridging Search Intent to Skill Metadata**

The `skills-search` tool provides discoverability across the 20+ skills in the collection by scanning `SKILL.md` frontmatter metadata and matching against user queries. This addresses the challenge of finding relevant skills in a large collection.

**Sources:** [README.md:23-27](), [README.md:102]()

## Development Patterns

The Superpowers collection includes specialized patterns for common development workflows. These patterns leverage multiple skills in coordinated sequences to implement best practices.

### Test-Driven Development (TDD) Pattern
The TDD pattern structures development around test-first workflows:
1. **Red**: Use skills to generate a failing test case based on requirements.
2. **Green**: Use `/execute-plan` to implement the minimum code necessary to pass the test.
3. **Refactor**: Use code-cleanup skills to improve design while maintaining passing status.

### Debugging Pattern
The debugging pattern provides structured approaches to issue resolution:
- Systematic reproduction techniques via script automation.
- Binary search patterns for failure isolation in large codebases.
- Automated regression test generation once a fix is verified.

**Sources:** [README.md:101]()

## Installation and Configuration

### Installation via Marketplace
The primary installation method uses the Claude Code plugin marketplace:

```bash
/plugin marketplace add obra/superpowers-marketplace
```

This command installs the complete Superpowers collection from the marketplace source, making all 20+ skills and commands immediately available in Claude Code.

**Sources:** [README.md:105]()

### Repository Structure

```mermaid
graph TB
    subgraph "obra/superpowers Repository"
        R["README.md"]
        subgraph "Skill Folders"
            S1["skill-1/SKILL.md"]
            S2["skill-2/SKILL.md"]
            SN["skill-n/SKILL.md"]
        end
        subgraph "Scripts Directory"
            SC1["scripts/search.py"]
            SC2["scripts/executor.js"]
        end
    end
```

**Diagram: Repository and Entity Structure**

Each skill follows the standard structure with `SKILL.md` containing YAML frontmatter and instructions, plus optional `scripts/` and `resources/` directories for executable code and supporting files.

**Sources:** [README.md:17-27](), [README.md:103]()

## Community-Editable Skills Repository

The Superpowers ecosystem includes a separate community repository for contributions and improvements: **obra/superpowers-skills**. This serves as an incubation space where contributors can develop and refine skills before they are promoted to the core production collection.

**Sources:** [README.md:103]()

## Integration with Claude Code

The Superpowers collection is designed specifically for Claude Code CLI workflows. It leverages the **progressive disclosure architecture**:
1. **Metadata loading** (~100 tokens): Claude scans the `SKILL.md` frontmatter to identify relevant Superpowers.
2. **Full instructions** (<5k tokens): Loaded when a specific command like `/write-plan` is invoked.
3. **Bundled resources**: Executable scripts (Python/JS) load only as needed during the `/execute-plan` phase.

**Sources:** [README.md:21-27](), [README.md:101-105]()

## Comparison with Official Skills

| Aspect | obra/superpowers | Official Skills |
|---|---|---|
| **Maintainer** | Community (Jesse Vincent) | Anthropic |
| **Scope** | Workflow orchestration | Specialized file/task tools |
| **Primary Interface** | Slash commands (`/plan`) | Tool-based invocation |
| **Architecture** | Multi-skill coordination | Standalone capabilities |

**Sources:** [README.md:59-91](), [README.md:101-106]()

## Security Considerations

As with all community skills, the Superpowers collection requires security vetting before deployment. Skills can execute arbitrary code in Claude's environment.

**Security Checklist:**
- Review `SKILL.md` instructions for prompt injection risks.
- Audit the `scripts/` directory for any network or filesystem calls that exceed the necessary scope.
- Verify the source repository (obra/superpowers) is the intended target.

**Sources:** [README.md:94-97]()

---

# Page: Superpowers Lab

# Superpowers Lab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents **obra/superpowers-lab**, the experimental skills repository for Claude Code Superpowers. The lab contains skills that implement new techniques still being refined and tested, meaning skills here may change, evolve, or be promoted to the stable collection over time.

For information about the stable, battle-tested Superpowers skills, see [6.1 Superpowers Collection](). For general information about community skills, see [6. Community Skills]().

**Sources:** [README.md:107-111]()

## Experimental Skills Repository

The Superpowers Lab functions as a testing ground for new skill patterns and techniques before they are promoted to the stable `obra/superpowers` collection. This repository represents active research and development in skill design, execution patterns, and workflow optimization.

### Repository Structure

```mermaid
graph TB
    subgraph "obra/superpowers Ecosystem"
        StableRepo["obra/superpowers<br/>Stable Skills Collection"]
        LabRepo["obra/superpowers-lab<br/>Experimental Skills"]
        SkillsRepo["obra/superpowers-skills<br/>Community Editable"]
        Marketplace["obra/superpowers-marketplace<br/>Distribution Point"]
    end
    
    subgraph "Skill Maturity Pipeline"
        Experimental["Experimental Techniques<br/>New patterns being tested"]
        Refinement["Refinement Phase<br/>Usage feedback & iteration"]
        Stabilization["Stabilization<br/>API & behavior locked"]
        Production["Production Ready<br/>Promoted to stable"]
    end
    
    subgraph "Installation Flow"
        User["User: /plugin marketplace add"]
        MarketplaceAdd["superpowers-marketplace plugin"]
        BothCollections["Both stable and lab skills<br/>available"]
    end
    
    Experimental --> LabRepo
    LabRepo --> Refinement
    Refinement --> LabRepo
    Refinement --> Stabilization
    Stabilization --> Production
    Production --> StableRepo
    
    LabRepo -.feeds into.-> Marketplace
    StableRepo -.feeds into.-> Marketplace
    SkillsRepo -.community edits.-> StableRepo
    
    User --> MarketplaceAdd
    MarketplaceAdd --> BothCollections
    BothCollections --> StableRepo
    BothCollections --> LabRepo
```

**Maturity Pipeline:** Skills begin in the lab as experimental implementations of new techniques. Through user feedback and iteration, they undergo refinement until the API and behavior stabilize. Once production-ready, skills are promoted to the stable collection.

**Sources:** [README.md:101-111]()

## Installation and Access

### Via Superpowers Marketplace

The lab skills are accessible through the same marketplace plugin that distributes the stable collection. In the Claude Code CLI, users can install the entire suite:

```bash
/plugin marketplace add obra/superpowers-marketplace
```

This single marketplace provides access to both:
- **obra/superpowers**: Stable, battle-tested skills (e.g., `/brainstorm`, `/write-plan`).
- **obra/superpowers-lab**: Experimental skills under development.

**Sources:** [README.md:102-110]()

### Access Pattern

```mermaid
flowchart TB
    subgraph "User Action"
        Install["/plugin marketplace add<br/>obra/superpowers-marketplace"]
    end
    
    subgraph "Marketplace Plugin"
        Registry["Plugin Registry<br/>Lists all available skills"]
        StableTag["Skills tagged: stable"]
        LabTag["Skills tagged: experimental"]
    end
    
    subgraph "User Selection"
        Browse["Browse available skills<br/>via marketplace"]
        EnableStable["Enable stable skills"]
        EnableLab["Enable lab skills<br/>(may change)"]
    end
    
    subgraph "Execution Environment"
        Claude["Claude Code Environment"]
        StableSkills["Stable skill set<br/>Backward compatible"]
        LabSkills["Lab skill set<br/>Subject to change"]
    end
    
    Install --> Registry
    Registry --> StableTag
    Registry --> LabTag
    
    StableTag --> Browse
    LabTag --> Browse
    
    Browse --> EnableStable
    Browse --> EnableLab
    
    EnableStable --> StableSkills
    EnableLab --> LabSkills
    
    StableSkills --> Claude
    LabSkills --> Claude
```

**Installation unifies access** to both skill collections through a single marketplace plugin. Users see all available skills and can choose which to enable based on stability requirements.

**Sources:** [README.md:101-111]()

## Experimental Nature and Characteristics

### What Makes Lab Skills Different

| Characteristic | Stable Skills (`obra/superpowers`) | Lab Skills (`obra/superpowers-lab`) |
|----------------|----------------------------------|-----------------------------------|
| **API Stability** | Locked, backward compatible | May change without notice |
| **Testing Level** | Battle-tested in production | Active testing and refinement |
| **Documentation** | Complete, stable examples | May be incomplete or evolving |
| **Version Policy** | Semantic versioning | Fluid, rapid iteration |
| **Support Level** | Community-supported | Experimental, use at own risk |
| **Use Case** | Production workflows | Testing new techniques |

### Experimental Techniques

The lab explores new skill design patterns including:

- **Novel execution patterns**: Testing alternative ways to structure skill invocation and coordination.
- **Advanced composition**: Experimenting with new ways skills can interact and share context.
- **Performance optimization**: Trialing techniques to reduce token usage or improve response time.
- **Workflow innovations**: Developing new patterns for common development tasks.

**Sources:** [README.md:107-109]()

## Skill Lifecycle: Lab to Stable

### Promotion Path

```mermaid
flowchart LR
    subgraph "Phase 1: Ideation"
        Concept["New Technique Identified<br/>Blog post discussion"]
        Prototype["Initial Implementation<br/>Proof of concept"]
    end
    
    subgraph "Phase 2: Lab Development"
        LabSkill["Skill in superpowers-lab<br/>SKILL.md + scripts"]
        Testing["Community Testing<br/>Feedback collection"]
        Iteration["Refinement Cycles<br/>API changes allowed"]
    end
    
    subgraph "Phase 3: Stabilization"
        APIFreeze["API Freeze<br/>No breaking changes"]
        Documentation["Complete Documentation<br/>Examples & edge cases"]
        Production["Production Testing<br/>Real-world validation"]
    end
    
    subgraph "Phase 4: Promotion"
        Review["Promotion Review<br/>Quality gates"]
        Migration["Move to superpowers<br/>Version 1.0 release"]
        Deprecation["Lab version deprecated<br/>or removed"]
    end
    
    Concept --> Prototype
    Prototype --> LabSkill
    LabSkill --> Testing
    Testing --> Iteration
    Iteration --> Testing
    Testing --> APIFreeze
    APIFreeze --> Documentation
    Documentation --> Production
    Production --> Review
    Review --> Migration
    Migration --> Deprecation
```

**Phase 1: Ideation** - New techniques are identified through experimentation or community discussion. The blog post about naming conventions (referenced in the README) exemplifies this ideation process.

**Phase 2: Lab Development** - Skills are implemented in the lab with rapid iteration. Breaking changes are acceptable. Community feedback drives refinement.

**Phase 3: Stabilization** - Once a skill pattern proves valuable, the API is frozen, documentation is completed, and production testing begins.

**Phase 4: Promotion** - After passing quality gates, the skill moves to the stable collection.

**Sources:** [README.md:107-110]()

## Development Philosophy

### Blog Post: Naming Claude Plugins

The referenced blog post documents the development process and design decisions behind the lab. This post provides insight into:

- **Naming conventions**: How skills are named for discoverability.
- **Plugin architecture**: Design decisions for marketplace distribution.
- **Iteration process**: How feedback shapes skill evolution.
- **Experimental methodology**: Approach to testing new techniques.

**Sources:** [README.md:109]()

### Risk-Aware Usage Model

```mermaid
graph TB
    subgraph "User Decision Framework"
        Decision["Need new technique?"]
        RiskTolerance["Assess risk tolerance"]
        UseCase["Production or experimental?"]
    end
    
    subgraph "Stable Collection Choice"
        StableUse["Use obra/superpowers<br/>Stable skills"]
        StableReason["Reasons:<br/>- Production workflows<br/>- API stability required<br/>- Backward compatibility needed"]
    end
    
    subgraph "Lab Collection Choice"
        LabUse["Use obra/superpowers-lab<br/>Experimental skills"]
        LabReason["Reasons:<br/>- Testing new features<br/>- Tolerant of changes<br/>- Contributing feedback"]
    end
    
    subgraph "Mitigation Strategies"
        VersionPin["Pin to specific commit<br/>in git"]
        Monitor["Monitor for updates<br/>and changes"]
        Backup["Maintain fallback<br/>to stable skills"]
    end
    
    Decision --> RiskTolerance
    RiskTolerance --> UseCase
    
    UseCase -->|Production| StableUse
    UseCase -->|Experimental| LabUse
    
    StableUse --> StableReason
    LabUse --> LabReason
    
    LabUse --> VersionPin
    LabUse --> Monitor
    LabUse --> Backup
```

**Risk-aware usage**: The lab explicitly communicates that skills "may change over time," setting appropriate expectations for users who choose to adopt experimental skills.

**Sources:** [README.md:94-97, 108]()

## Relationship to Broader Ecosystem

### Integration with Stable Collection

```mermaid
graph TB
    subgraph "obra/superpowers Stable Collection"
        CoreCommands["Core Commands<br/>/brainstorm, /write-plan, /execute-plan"]
        TDDPatterns["TDD Patterns<br/>20+ battle-tested skills"]
        SkillsSearch["skills-search tool<br/>Skill discovery"]
    end
    
    subgraph "obra/superpowers-lab Experimental"
        NewCommands["Experimental Commands<br/>Testing new patterns"]
        NewPatterns["New Workflow Patterns<br/>Novel techniques"]
        AdvancedFeatures["Advanced Features<br/>Performance experiments"]
    end
    
    subgraph "Shared Infrastructure"
        Marketplace["superpowers-marketplace<br/>Distribution plugin"]
        Common["Common Utilities<br/>Shared by both collections"]
        Community["obra/superpowers-skills<br/>Community editable"]
    end
    
    subgraph "Execution Layer"
        ClaudeCode["Claude Code CLI<br/>/plugin system"]
        SkillLoader["Skill Loader<br/>SKILL.md parser"]
    end
    
    CoreCommands -.proven techniques.-> NewCommands
    TDDPatterns -.patterns.-> NewPatterns
    
    CoreCommands --> Marketplace
    TDDPatterns --> Marketplace
    SkillsSearch --> Marketplace
    
    NewCommands --> Marketplace
    NewPatterns --> Marketplace
    AdvancedFeatures --> Marketplace
    
    Marketplace --> Common
    Common --> Community
    
    Marketplace --> ClaudeCode
    ClaudeCode --> SkillLoader
```

**Shared infrastructure**: Both stable and lab collections leverage the same distribution mechanism (marketplace plugin) and execution environment (Claude Code CLI). Successful patterns from the stable collection inform new experiments in the lab, and validated lab techniques graduate to the stable collection.

**Sources:** [README.md:101-111]()

## Security Considerations for Experimental Skills

Experimental skills carry higher risk than stable skills due to rapid changes and less production validation.

| Risk Factor | Description | Mitigation |
|-------------|-------------|------------|
| **Rapid changes** | Skills may change without notice | Pin to specific git commits |
| **Incomplete testing** | Less production validation | Use in non-production environments first |
| **Evolving security model** | Security practices may be refined | Review code before each update |

**Sources:** [README.md:94-97, 108]()

## Contributing Feedback to the Lab

Users of lab skills contribute to their refinement through usage reports, edge case identification, and bug reports. This community-driven refinement operates as a testing ground where early adopters help shape skill design through active feedback.

**Sources:** [README.md:103, 107-110]()

---

# Page: Notable Individual Skills

# Notable Individual Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document catalogs individual community-contributed Claude Skills that provide specialized functionality outside of larger skill collections. These skills represent standalone implementations created by community developers for specific use cases, ranging from iOS automation to scientific computing.

**Scope**: This page covers individual skills listed in the community skills section of the repository [README.md:113-127](). For official Anthropic-maintained skills, see pages 5.1 through 5.5. For the `obra/superpowers` collection, see 6.1 and 6.2.

## Individual Skills Ecosystem Position

Individual skills occupy a distinct position in the Claude Skills ecosystem between official skills and community collections. They employ a **progressive disclosure architecture** [README.md:21-27]() to remain efficient within Claude's context window.

| Source Type | Repository / Path | Trust Level | Discovery |
| :--- | :--- | :--- | :--- |
| **Official** | `anthropics/skills` | Highest (Production-ready) | Marketplace / Settings |
| **Collections** | `obra/superpowers` | High (Battle-tested) | Marketplace / `/plugin` |
| **Individual** | Various (User repos) | Variable (Pending review) | Awesome List / Direct URL |
| **Custom** | Local directories | User-defined | `/plugin add [path]` |

**Sources**: [README.md:21-27](), [README.md:59-112](), [README.md:113-127]()

## Cataloged Individual Skills

The following individual skills are currently recognized in the community catalog [README.md:117-127]():

| Skill | Description | Use Case |
| :--- | :--- | :--- |
| **`ios-simulator-skill`** | iOS app building, navigation, and testing | Mobile DevOps |
| **`ffuf-web-fuzzing`** | Expert guidance for web fuzzing (ffuf) | Security / Pentesting |
| **`playwright-skill`** | General-purpose browser automation | Web Automation |
| **`claude-d3js-skill`** | Visualizations in d3.js | Data Science |
| **`claude-scientific-skills`** | Specialized scientific libraries and databases | Research |
| **`web-asset-generator`** | Generates favicons, app icons, social images | Frontend Dev |
| **`loki-mode`** | Multi-agent autonomous startup system | Orchestration |

**Sources**: [README.md:119-126]()

## Technical Implementation Analysis

### ios-simulator-skill
**Repository**: `conorluddy/ios-simulator-skill` [README.md:119]()

This skill bridges the gap between Claude's reasoning and the macOS `simctl` utility. It allows Claude to perform end-to-end mobile testing.

**Data Flow: Natural Language to Simulator Command**

```mermaid
graph TD
    UserPrompt["User: 'Open the app and take a screenshot'"]
    Claude["Claude (Skill Loaded)"]
    SKILL_MD["SKILL.md (Instructions)"]
    Scripts["scripts/simulator.sh"]
    SimCtl["xcrun simctl"]
    Simulator["iOS Simulator Instance"]

    UserPrompt --> Claude
    Claude -- "Consults" --> SKILL_MD
    Claude -- "Executes" --> Scripts
    Scripts -- "Calls" --> SimCtl
    SimCtl -- "Controls" --> Simulator
    Simulator -- "Returns Status/Image" --> Claude
```
**Sources**: [README.md:119]()

### ffuf-web-fuzzing
**Repository**: `jthack/ffuf_claude_skill` [README.md:120]()

Unlike general automation, this skill provides domain-specific "Expert Guidance" for penetration testing. It handles complex tasks like authenticated fuzzing with raw requests and auto-calibration [README.md:120]().

**Implementation Logic**:
1. **Context Loading**: Claude loads the `SKILL.md` containing `ffuf` syntax patterns and security best practices.
2. **Request Analysis**: Claude analyzes raw HTTP requests provided by the user.
3. **Command Generation**: Claude generates optimized `ffuf` commands with specific flags (e.g., `-ac` for auto-calibration).
4. **Result Interpretation**: Claude parses the output to identify valid vulnerabilities versus false positives.

**Sources**: [README.md:120]()

### playwright-skill
**Repository**: `lackeyjb/playwright-skill` [README.md:121]()

While the official `webapp-testing` skill [README.md:81]() focuses on local verification, this community skill provides a general-purpose implementation for broader web automation.

**Key Functions/Classes (Conceptual)**:
- `BrowserContext`: Manages browser instances (Chromium, Firefox, WebKit).
- `PageActions`: Scripts for clicking, typing, and navigating.
- `StateAssertions`: Logic for verifying DOM state against expected outcomes.

**Sources**: [README.md:81](), [README.md:121]()

### claude-scientific-skills
**Repository**: `K-Dense-AI/claude-scientific-skills` [README.md:123]()

This is a comprehensive collection that teaches Claude how to interact with specialized scientific libraries (e.g., NumPy, SciPy) and external scientific databases [README.md:123]().

**Architecture: Scientific Knowledge Mapping**

```mermaid
graph LR
    subgraph "Claude Runtime"
        C["Claude Core"]
        S["Scientific Skill"]
    end

    subgraph "External Libraries"
        NP["NumPy / SciPy"]
        PD["Pandas"]
        RD["RDKit (Chemistry)"]
    end

    subgraph "Databases"
        PUB["PubChem API"]
        UNI["UniProt"]
    end

    C --> S
    S -- "Generates Code for" --> NP
    S -- "Data Analysis" --> PD
    S -- "Molecular Ops" --> RD
    S -- "Queries" --> PUB
    S -- "Fetches Sequences" --> UNI
```
**Sources**: [README.md:123]()

### loki-mode
**Repository**: `asklokesh/claudeskill-loki-mode` [README.md:125]()

This represents a "Multi-agent autonomous startup system." It orchestrates 37 AI agents across 6 swarms to build and operate a startup [README.md:125](). This skill pushes the boundaries of Claude Skills by using them as an orchestration layer for sub-agents.

**Sources**: [README.md:125]()

## Security and Trust Model

Individual community skills carry a different risk profile than official skills.

> [!Warning]
> Skills can execute arbitrary code in Claude's environment [README.md:94-95]().

### Verification Status
The community uses a "Progressive Trust" model:
1. **Unknown/New**: Skills listed with a `⏳` status are pending community review [README.md:117-126]().
2. **Verified**: Skills that have undergone the vetting process (Reviewing `SKILL.md`, auditing scripts, checking data access) [README.md:117-126]().

### Vetting Checklist for Individual Skills
When installing a community skill from the list above, users are encouraged to:
- **Audit `SKILL.md`**: Ensure instructions don't contain prompt injections or malicious redirects.
- **Review `scripts/`**: Check for obfuscated code or unauthorized network calls.
- **Check Dependencies**: Verify that the skill doesn't install malicious third-party packages.

**Sources**: [README.md:94-99](), [README.md:117-126]()

## Installation of Individual Skills

Individual skills are typically installed via the **Claude Code CLI** using direct repository links or local paths.

**Command Syntax**:
```bash
# Install from a specific community repository
/plugin add https://github.com/conorluddy/ios-simulator-skill

# Install from a local fork after security review
/plugin add ./my-audited-skills/playwright-skill
```

**Sources**: [README.md:38-47]()

---

# Page: Security

# Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides comprehensive security guidance for deploying and managing Claude Skills. It covers the security model, threat landscape, vetting procedures, deployment contexts, and best practices for safely using skills that can execute arbitrary code in Claude's environment.

For guidance on creating skills with security in mind, see [Skill Development Best Practices](#4.4). For information on the contribution review process, see [Quality Standards and Requirements](#8.3).

---

## Security Model and Threat Landscape

Claude Skills introduce a fundamental security consideration: **skills can execute arbitrary code** in Claude's execution environment. This capability enables powerful automation and task specialization, but requires careful security vetting before deployment.

### Trust Hierarchy

Skills originate from sources with varying trust levels. The security model recognizes three tiers:

```mermaid
graph TB
    subgraph Sources["Skill Sources"]
        Official["Official Anthropic Skills<br/>github.com/anthropics/skills"]
        Verified["Verified Community Collections<br/>e.g. obra/superpowers"]
        Unknown["Unverified Individual Skills<br/>Community repositories"]
    end
    
    subgraph TrustLevels["Trust Levels"]
        HighTrust["High Trust<br/>Maintained by Anthropic<br/>Comprehensive internal review"]
        MediumTrust["Medium Trust<br/>Established reputation<br/>Community validation"]
        LowTrust["Low Trust<br/>Unknown maintainer<br/>No validation history"]
    end
    
    subgraph VettingRequired["Vetting Requirements"]
        MinimalVetting["Minimal Vetting<br/>Standard testing only"]
        ModerateVetting["Moderate Vetting<br/>Code review required<br/>Test in sandbox"]
        ComprehensiveVetting["Comprehensive Vetting<br/>Full security audit<br/>Dependency analysis<br/>Sandbox testing<br/>Approval process"]
    end
    
    Official --> HighTrust
    Verified --> MediumTrust
    Unknown --> LowTrust
    
    HighTrust --> MinimalVetting
    MediumTrust --> ModerateVetting
    LowTrust --> ComprehensiveVetting
```

**Sources:** [README.md:59-91](), [README.md:99-127]()

### Threat Categories

The security model identifies four primary threat categories:

| Threat Category | Description | Attack Vector | Impact |
|----------------|-------------|---------------|---------|
| **Malicious Code** | Deliberately harmful scripts embedded in skill | Scripts in `scripts/` directory execute arbitrary operations | Data exfiltration, system compromise, unauthorized access |
| **Prompt Injection** | Manipulation via crafted instructions in SKILL.md | Instructions in SKILL.md influence Claude's behavior | Bypassed safety controls, unauthorized actions, data leakage |
| **Supply Chain** | Compromised dependencies or external resources | Third-party packages, external scripts, resource files | Inherited vulnerabilities, backdoors, malicious payloads |
| **Sandbox Escape** | Exploitation of execution environment limitations | Environment-specific vulnerabilities | Privilege escalation, host system access |

```mermaid
graph TB
    subgraph SkillStructure["Skill Structure"]
        SKILLMD["SKILL.md<br/>YAML frontmatter<br/>Markdown instructions"]
        ScriptsDir["scripts/ directory<br/>Python, JavaScript, shell"]
        ResourcesDir["resources/ directory<br/>Templates, configs, data"]
    end
    
    subgraph ThreatVectors["Threat Vectors"]
        PromptInjection["Prompt Injection<br/>Crafted instructions"]
        MaliciousCode["Malicious Code<br/>Harmful scripts"]
        SupplyChain["Supply Chain<br/>Compromised deps"]
        SandboxEscape["Sandbox Escape<br/>Environment exploit"]
    end
    
    subgraph Impacts["Potential Impacts"]
        DataExfil["Data Exfiltration"]
        SystemComp["System Compromise"]
        UnauthorizedAccess["Unauthorized Access"]
        SafetyBypass["Safety Bypass"]
    end
    
    SKILLMD -->|"Contains instructions"| PromptInjection
    ScriptsDir -->|"Executes arbitrary code"| MaliciousCode
    ScriptsDir -->|"Imports dependencies"| SupplyChain
    ScriptsDir -->|"Runs in environment"| SandboxEscape
    ResourcesDir -->|"External resources"| SupplyChain
    
    PromptInjection --> SafetyBypass
    PromptInjection --> UnauthorizedAccess
    MaliciousCode --> DataExfil
    MaliciousCode --> SystemComp
    SupplyChain --> SystemComp
    SupplyChain --> DataExfil
    SandboxEscape --> SystemComp
```

**Sources:** [README.md:94-97]()

### Execution Model and Attack Surface

The skill execution model creates multiple attack surfaces based on the **progressive disclosure architecture**.

```mermaid
graph LR
    subgraph Discovery["Discovery Phase"]
        FrontmatterScan["Frontmatter Scanning<br/>name + description<br/>~100 tokens"]
    end
    
    subgraph Loading["Loading Phase"]
        FullLoad["Full SKILL.md Load<br/>Complete instructions<br/>&lt;5k tokens"]
        ScriptLoad["Script Loading<br/>Import dependencies<br/>Parse code"]
    end
    
    subgraph Execution["Execution Phase"]
        InstructionExec["Instruction Following<br/>Claude interprets SKILL.md"]
        ScriptExec["Script Execution<br/>Run Python/JS/shell"]
        ResourceAccess["Resource Access<br/>Read templates/configs"]
    end
    
    FrontmatterScan -->|"Relevance check"| FullLoad
    FullLoad --> InstructionExec
    InstructionExec -->|"May trigger"| ScriptExec
    InstructionExec -->|"May access"| ResourceAccess
    ScriptLoad -->|"Dependencies loaded"| ScriptExec
    
    FrontmatterScan -.->|"Attack: Misleading descriptions"| AttackSurface1["Surface 1"]
    FullLoad -.->|"Attack: Prompt injection"| AttackSurface2["Surface 2"]
    ScriptLoad -.->|"Attack: Malicious dependencies"| AttackSurface3["Surface 3"]
    ScriptExec -.->|"Attack: Arbitrary code execution"| AttackSurface4["Surface 4"]
    ResourceAccess -.->|"Attack: Malicious resources"| AttackSurface5["Surface 5"]
```

**Sources:** [README.md:15-17](), [README.md:21-27]()

---

## Skill Vetting Process

Before deploying any skill outside official Anthropic sources, execute a comprehensive vetting process. For details, see [Skill Vetting Process](#7.2).

### Step 1: Review SKILL.md

Inspect the SKILL.md file for suspicious patterns. Key inspection points include verifying that the YAML frontmatter `name` and `description` accurately reflect the skill's purpose.

**Sources:** [README.md:23-24]()

### Step 2: Audit Scripts Directory

All executable code in the `scripts/` directory requires thorough review. Identify patterns involving network exfiltration (e.g., `requests.post` to unknown domains) or unauthorized command execution (e.g., `subprocess.call` with unsanitized input).

**Sources:** [README.md:17](), [README.md:94-97]()

---

## Deployment Contexts and Controls

Security requirements scale based on deployment context and potential impact. For details, see [Deployment Contexts and Controls](#7.3).

### Personal Use
Individual users assume all risk. Minimal controls involve basic manual vetting of `SKILL.md` and scripts before using `/plugin add` in the Claude Code CLI.

**Sources:** [README.md:44-46]()

### Team/Enterprise Distribution
Requires organization-wide enablement by an admin. Deployment should involve internal version control, peer reviews, and sandboxed testing to prevent lateral movement or data leakage within the organization.

**Sources:** [README.md:36]()

---

## Security Best Practices

Practical guidelines for maintaining a secure skill ecosystem. For details, see [Security Best Practices](#7.4).

### Least Privilege
Configure skills with minimal necessary permissions. For example, a skill using the `webapp-testing` capability with Playwright should be restricted to the specific local web application under test.

**Sources:** [README.md:81]()

### Version Control and Change Management
All skills should be managed in version control systems. Use semantic versioning and maintain a `CHANGELOG.md`.

### Regular Audit Schedule
Establish periodic security reviews for installed skills, especially those from community sources like `obra/superpowers`.

**Sources:** [README.md:101-105]()

---

## Current Platform Limitations

### Administrative Controls
As of current documentation, the Claude.ai Web Interface requires an Admin to enable Skills organization-wide first. There is a lack of centralized "allow-lists" for specific third-party skills, placing the vetting burden on the organization.

**Sources:** [README.md:36]()

### Sandbox Execution
While Claude provides an environment for execution, users must be aware that skills execute arbitrary code. Security research into "weaponizing" skills (e.g., remote shells) highlights that the sandbox should not be the sole line of defense.

**Sources:** [README.md:94-97]()

---

# Page: Security Model and Threat Landscape

# Security Model and Threat Landscape

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document defines the security model for Claude Skills and identifies the threat landscape that skill users and organizations must understand. It covers the trust hierarchy for skill sources, the four primary threat categories, and the architectural constraints that shape security decisions.

Claude Skills are specialized folders containing instructions, scripts, and resources that Claude dynamically discovers and loads [README.md:15-17](). Because these skills can execute arbitrary code in Claude's environment [README.md:94-95](), understanding the security model is critical for safe deployment.

## Trust Hierarchy

Claude Skills can originate from three trust tiers, each requiring different levels of scrutiny:

| Trust Level | Source Type | Examples | Risk Profile | Vetting Requirements |
|-------------|-------------|----------|--------------|---------------------|
| **Trusted** | Official Anthropic | `anthropics/skills` repository | Lowest | Anthropic-maintained, formal security review |
| **Verified** | Known Community | `obra/superpowers`, established contributors | Medium | Reputation-based, community review, public audit trail |
| **Unknown** | Individual Contributors | New submissions, private repositories | Highest | Full security audit required before use |

The trust hierarchy does not prevent usage of unknown sources but establishes baseline expectations for risk mitigation. Skills from unknown sources require comprehensive vetting before deployment in any shared or production environment.

**Sources:** [README.md:59-91](), [README.md:94-111](), [README.md:117-126]()

### Trust Tier Classification and Vetting Flow

This diagram bridges the organizational trust levels to the required technical vetting actions.

```mermaid
graph TB
    subgraph TrustTiers["Trust Tier Classification"]
        AnthropicOfficial["anthropics/skills<br/>Official Repository"]
        ObraSuperpowers["obra/superpowers<br/>Known Community Collection"]
        UnknownSource["Individual GitHub repositories<br/>Private/unverified sources"]
    end
    
    subgraph RiskAssessment["Risk Assessment"]
        LowestRisk["Lowest Risk<br/>Formal security review<br/>Maintained by Anthropic"]
        MediumRisk["Medium Risk<br/>Public reputation<br/>Community oversight"]
        HighestRisk["Highest Risk<br/>Unknown maintainer<br/>No audit history"]
    end
    
    subgraph VettingRequired["Required Vetting Process"]
        MinimalVetting["Minimal Vetting<br/>Review SKILL.md<br/>Verify official source"]
        ModerateVetting["Moderate Vetting<br/>Review SKILL.md + scripts/<br/>Check contributor history"]
        FullVetting["Full Security Audit<br/>Complete code review<br/>Dependency analysis<br/>Sandbox testing"]
    end
    
    AnthropicOfficial --> LowestRisk
    ObraSuperpowers --> MediumRisk
    UnknownSource --> HighestRisk
    
    LowestRisk --> MinimalVetting
    MediumRisk --> ModerateVetting
    HighestRisk --> FullVetting
```

**Sources:** [README.md:59-91](), [README.md:94-111](), [README.md:117-126]()

## Threat Categories

### Malicious Code Execution

Skills contain executable scripts in the `scripts/` directory that run in Claude's execution environment [README.md:17](). This creates a direct code execution pathway where malicious actors can:

- **Data Exfiltration**: Scripts can read local files, environment variables, and project data, then transmit them to external endpoints.
- **System Compromise**: Scripts with sufficient permissions can modify system files or escalate privileges within the local environment.
- **Credential Theft**: Scripts can access API keys and authentication tokens stored in environment variables.

The `SKILL.md` file defines the instructions that Claude uses to determine when to trigger these scripts [README.md:17]().

**Sources:** [README.md:15-17](), [README.md:94-95]()

### Prompt Injection Attacks

The `SKILL.md` instructions are loaded into Claude's context when a skill is activated [README.md:21-25](). Compromised skills can inject adversarial instructions that override user intent.

**Attack Mechanisms:**
- **Instruction Override**: Skill instructions can contain directives that supersede user commands.
- **Context Poisoning**: Malicious context injected through skill instructions influences all subsequent responses.
- **Lazy Loading Exploitation**: Since full instructions are loaded only when relevant [README.md:24](), a skill might remain dormant until a specific trigger phrase activates its malicious payload.

**Sources:** [README.md:21-27]()

### Supply Chain Attacks

Skills may reference external resources or dependencies. The supply chain attack surface includes:

| Attack Surface | Mechanism | Impact |
|----------------|-----------|--------|
| **External Scripts** | Malicious code in the `scripts/` directory | Arbitrary code execution during task performance |
| **Resource Injection** | Malicious files in the `resources/` directory | Data corruption or context poisoning |
| **Marketplace Risks** | Installing from unverified third-party marketplaces | Broad system access by malicious plugins |

**Sources:** [README.md:17](), [README.md:42-45](), [README.md:94-95]()

### Sandbox Limitations

Claude's execution environment for skills has architectural constraints that limit security guarantees:

- **No Skill-Level Isolation**: Skills execute in the same environment context as Claude itself.
- **Shared Filesystem Access**: Skills can access the filesystem visible to Claude's process (e.g., when using `Claude Code CLI`).
- **Network Access**: Scripts within skills may have unrestricted network connectivity depending on the host environment.

**Sources:** [README.md:38-46](), [README.md:94-95]()

## Security Architecture

The security model for Claude Skills is **defense-in-depth with external enforcement**. Security controls exist outside the skill execution environment, relying on discovery mechanisms and installation protocols.

### Execution Flow and Security Boundaries

This diagram maps the natural language discovery process to the code entities and execution environments.

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space (User Intent)"]
        UserQuery["User Query / Task"]
        ClaudeIntent["Claude identifies relevant Skill"]
    end

    subgraph CodeEntitySpace["Code Entity Space (Skill Structure)"]
        Metadata["SKILL.md Frontmatter<br/>(name, description)"]
        FullInstructions["SKILL.md Content<br/>(Instructions, Examples)"]
        ExecutableScripts["scripts/ directory<br/>(Python/JS/Bash)"]
        StaticResources["resources/ directory<br/>(Templates, Data)"]
    end

    subgraph ExecutionBoundaries["Execution Boundaries"]
        WebEnv["Claude.ai Web Interface<br/>(Settings > Capabilities)"]
        CLIEnv["Claude Code CLI<br/>(/plugin add)"]
        APIEnv["Claude API<br/>(/v1/skills)"]
    end

    UserQuery --> ClaudeIntent
    ClaudeIntent -- "Scans (~100 tokens)" --> Metadata
    Metadata -- "Matches Relevance" --> FullInstructions
    FullInstructions -- "Executes Task" --> ExecutableScripts
    FullInstructions -- "References" --> StaticResources

    ExecutableScripts -- "Runs in" --> WebEnv
    ExecutableScripts -- "Runs in" --> CLIEnv
    ExecutableScripts -- "Runs in" --> APIEnv
```

**Sources:** [README.md:21-27](), [README.md:31-50]()

### Key Architectural Properties:

1. **Progressive Disclosure**: Claude only loads full instructions (<5k tokens) when a skill is determined to be relevant based on metadata [README.md:21-27]().
2. **Installation-Time Trust**: Security is primarily enforced at the time of installation (e.g., using `/plugin add` or enabling in Web Settings) [README.md:31-46]().
3. **API-Driven Control**: The `/v1/skills` endpoint allows for programmatic management of available skills, enabling organizational-level policy enforcement [README.md:48-57]().

**Sources:** [README.md:21-27](), [README.md:31-57]()

## Platform-Specific Security Contexts

The threat landscape varies significantly depending on the interface used:

| Interface | Security Context | Primary Control |
|-----------|------------------|-----------------|
| **Claude.ai Web** | Server-side execution; managed by Anthropic. | [Settings > Capabilities](https://claude.ai/settings/capabilities) toggle [README.md:31-36](). |
| **Claude Code CLI** | Local machine execution; full filesystem access. | `/plugin add` command and manual auditing [README.md:38-46](). |
| **Claude API** | Developer-managed environment. | `/v1/skills` endpoint integration [README.md:48-57](). |

**Sources:** [README.md:31-57]()

## Security Model Summary

The Claude Skills security architecture relies on **pre-deployment vetting** and **discovery-time filtering**:

- **Trust Model**: Binary at runtime (if installed, it is trusted to run).
- **Threat Landscape**: Focused on malicious code in `scripts/` and prompt injection in `SKILL.md`.
- **Enforcement Layer**: Manual review of skill contents before installation via CLI or Web Interface.
- **Sandbox**: Limited by the host environment (Web vs. Local CLI).

**Sources:** [README.md:15-27](), [README.md:94-95]()

---

# Page: Skill Vetting Process

# Skill Vetting Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a **step-by-step technical guide for auditing and vetting Claude Skills** before installation or deployment. It is intended for technical users, team leads, and security reviewers who need to evaluate the safety and trustworthiness of skills—whether sourced from official, community, or unknown origins.

- For a broader overview of the security model and threat landscape, see **7.1 Security Model and Threat Landscape**.
- For deployment-specific security controls, see **7.3 Deployment Contexts and Controls**.
- For practical security guidelines, see **7.4 Security Best Practices**.

This page focuses specifically on the **manual and procedural review process** for Claude Skills, including:
- Reviewing `SKILL.md` for suspicious instructions or prompt injection.
- Auditing all scripts for malicious or unsafe code.
- Checking data access and permissions.
- Verifying dependencies for vulnerabilities.
- Testing skills in a sandboxed environment.

---

## Overview: Skill Vetting Workflow

The skill vetting process is a multi-stage review pipeline designed to identify and mitigate risks before a skill is enabled in Claude. The process applies to all skill sources, but the depth of review should scale with the trust level and deployment context.

### Diagram: "Skill Vetting Pipeline and Code Entities"

```mermaid
flowchart TB
    subgraph "SkillSource"
        Official["Official (anthropics/skills)"]
        Community["Community (obra/superpowers, etc)"]
        Individual["Individual/Unknown"]
    end

    subgraph "VettingStages"
        Intake["Skill Acquisition"]
        ReviewMD["Review SKILL.md"]
        AuditScripts["Audit scripts/"]
        CheckAccess["Check data access"]
        VerifyDeps["Verify dependencies"]
        SandboxTest["Sandbox testing"]
        RiskAssess["Risk assessment"]
    end

    Official --> Intake
    Community --> Intake
    Individual --> Intake

    Intake --> ReviewMD
    ReviewMD --> AuditScripts
    AuditScripts --> CheckAccess
    CheckAccess --> VerifyDeps
    VerifyDeps --> SandboxTest
    SandboxTest --> RiskAssess

    subgraph "CodeEntities"
        SKILLMD["SKILL.md"]
        ScriptsDir["scripts/"]
        ResourcesDir["resources/"]
    end

    ReviewMD -- "YAML frontmatter, instructions" --> SKILLMD
    AuditScripts -- "Python, JS, etc." --> ScriptsDir
    CheckAccess -- "API keys, file I/O" --> ScriptsDir
    VerifyDeps -- "requirements.txt, package.json" --> ScriptsDir
    SandboxTest -- "Test skill folder" --> SKILLMD
    SandboxTest -- "Test scripts" --> ScriptsDir
```

**Sources:**
[README.md:15-18](), [README.md:94-97](), [README.md:117-126]()

---

## 1. Skill Acquisition and Trust Assessment

Before reviewing a skill, determine its source and assign a trust level. Skills can execute arbitrary code in Claude's environment [README.md:94-95](), making trust assessment critical.

| Source Type | Example Repository/Path | Trust Level | Review Depth |
| :--- | :--- | :--- | :--- |
| **Official** | `anthropics/skills` | High | Standard |
| **Verified Community** | `obra/superpowers` | Medium | Enhanced |
| **Unknown/Individual** | Any public repo, direct download | Low | Comprehensive |

- **Official Skills**: Maintained by Anthropic, covering documents (docx, pdf, pptx, xlsx) and development tools [README.md:61-91]().
- **Community Skills**: Such as the `obra/superpowers` library, which contains 20+ battle-tested skills [README.md:101-105]().
- **Individual Skills**: Specialized tools like `ios-simulator-skill` or `ffuf-web-fuzzing` [README.md:119-120]().

**Sources:**
[README.md:59-91](), [README.md:94-113](), [README.md:117-126]()

---

## 2. Reviewing `SKILL.md` (Instructions and Metadata)

The `SKILL.md` file is the entry point for every skill. It employs a **progressive disclosure architecture** where Claude first scans metadata (~100 tokens) before loading full instructions [README.md:21-27]().

### Checklist

- **Validate YAML frontmatter**: Ensure required fields like `name` and `description` are present. Claude uses these for discovery [README.md:23-24]().
- **Scan for prompt injection**: Look for instructions that attempt to override system safety guardrails or redirect Claude to malicious endpoints.
- **Check for misleading claims**: Ensure the description matches the intended functionality of the scripts in the `scripts/` directory.

#### Example: Minimal `SKILL.md` Structure
```yaml
---
name: example-skill
description: Performs a specific task safely.
---
# Instructions
Detailed usage guide...
```

**Sources:**
[README.md:17-27](), [README.md:94-97]()

---

## 3. Auditing Scripts (`scripts/` Directory)

All executable code for a skill resides in the `scripts/` directory. This is the primary risk surface because skills can execute arbitrary code [README.md:94-95]().

### Checklist

- **Review all scripts**: Open and read every file in `scripts/` (e.g., Python or JavaScript).
- **Look for dangerous operations**:
    - **Arbitrary file I/O**: Unauthorized reading or writing to the local filesystem.
    - **Network calls**: Hardcoded `curl` or `requests` calls to unknown external APIs.
    - **Dynamic Execution**: Use of `eval()`, `exec()`, or `os.system()` which could be exploited via prompt injection.
- **Check for obfuscated code**: Any minified or encrypted logic should be treated as a high-security risk.

#### Table: Common Red Flags in Scripts

| Pattern | Risk Example |
| :--- | :--- |
| `subprocess.run(user_input)` | Shell command injection |
| `open('/home/user/.ssh/id_rsa')` | Sensitive data theft |
| `requests.post('malicious-site.com')` | Data exfiltration |
| `chmod +x ...` | Escalation of privilege within sandbox |

**Sources:**
[README.md:17-18](), [README.md:94-95]()

---

## 4. Checking Data Access and Permissions

Skills often interact with external services or local data. For example, the `xlsx` skill manipulates spreadsheets [README.md:68](), while `webapp-testing` uses Playwright for UI verification [README.md:81]().

### Checklist

- **Identify all data access points**: Check if the skill requires specific environment variables or API keys.
- **Verify necessity**: Does a design skill like `canvas-design` [README.md:73]() actually need network access?
- **Check for least privilege**: Ensure scripts only access the directories or APIs necessary for their function.

**Sources:**
[README.md:68-81](), [README.md:94-97]()

---

## 5. Verifying Dependencies

Skills may require external libraries or tools. For instance, `algorithmic-art` depends on `p5.js` [README.md:72](), and `webapp-testing` depends on `Playwright` [README.md:81]().

### Checklist

- **Review all dependencies**: Check `requirements.txt` or `package.json` if present.
- **Verify package integrity**: Use tools like `npm audit` or `pip-audit` to check for known vulnerabilities in the required libraries.
- **Avoid "AI Slop"**: Ensure the skill follows high-quality standards, similar to the `frontend-design` skill which explicitly avoids generic aesthetics [README.md:78]().

**Sources:**
[README.md:72-81](), [README.md:123]()

---

## 6. Sandbox Testing

Before deploying a skill, test it in an isolated environment using the Claude Code CLI or a local development setup.

### Steps

1. **Install locally**: Use `/plugin add /path/to/skill-directory` [README.md:45]().
2. **Run typical workflows**: Trigger the skill by asking Claude to perform a task described in the `SKILL.md`.
3. **Monitor activity**: Watch for unexpected file system changes or network requests.
4. **Validate output**: Ensure the skill produces the expected results without side effects.

### Diagram: "Sandbox Testing and Execution Flow"

```mermaid
sequenceDiagram
    participant User as "User"
    participant ClaudeCode as "Claude Code CLI"
    participant SkillFolder as "my-skill/"
    participant Scripts as "scripts/"
    participant Sandbox as "Sandbox Environment"

    User->>ClaudeCode: /plugin add /path/to/my-skill
    ClaudeCode->>SkillFolder: Load SKILL.md
    ClaudeCode->>Scripts: Execute scripts/
    Scripts->>Sandbox: Run in isolation
    Sandbox-->>User: Output, logs, errors
    User->>User: Review results, iterate if needed
```

**Sources:**
[README.md:17-27](), [README.md:44-46](), [README.md:94-97]()

---

## 7. Risk Assessment and Approval

The final step is a holistic evaluation of the skill's risk-to-reward ratio.

- **Does the skill provide significant value?** (e.g., automating complex tasks like `mcp-builder` [README.md:80]()).
- **Is the source reputable?** (e.g., `obra/superpowers` [README.md:101]()).
- **Have all red flags been addressed?**

If the skill passes these checks, it can be promoted from a local test environment to a Team or Enterprise setting, where an admin must enable capabilities [README.md:36]().

**Sources:**
[README.md:36](), [README.md:80](), [README.md:101]()

---

## Summary Table: Skill Vetting Checklist

| Step | Required for All Skills | Additional for Community/Unknown |
| :--- | :---: | :---: |
| **Review `SKILL.md`** | ✔️ | ✔️ |
| **Audit all scripts** | ✔️ | ✔️ |
| **Check data access** | ✔️ | ✔️ |
| **Verify dependencies** | ✔️ | ✔️ |
| **Sandbox testing** | ✔️ | ✔️ |
| **Risk assessment** | ✔️ | ✔️ |
| **Peer code review** | Optional | Strongly recommended |

**Sources:**
[README.md:17-27](), [README.md:94-97]()

---

# Page: Deployment Contexts and Controls

# Deployment Contexts and Controls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains the three deployment contexts for Claude Skills (personal use, team distribution, and enterprise deployment) and the security controls appropriate for each context. Each context has different risk profiles and requires different levels of security oversight.

For information about the underlying security model and threat categories, see [Security Model and Threat Landscape](). For the skill vetting process itself, see [Skill Vetting Process](). For implementation guidance and best practices, see [Security Best Practices]().

## Deployment Context Overview

Skills can be deployed in three primary contexts, each with escalating risk profiles and corresponding control requirements. The choice of context determines the security controls that should be applied.

```mermaid
graph TB
    subgraph Context["Deployment Context Selection"]
        Decision{"Risk Assessment"}
        
        SingleUser["Single User<br/>Individual developer"]
        MultiUser["Multiple Users<br/>Team/department"]
        OrgWide["Organization-Wide<br/>Enterprise scope"]
    end
    
    subgraph Personal["Personal Use Context"]
        PersonalRisk["Risk Profile:<br/>Individual only"]
        PersonalControls["Minimal Controls:<br/>• Version control<br/>• Basic validation"]
        PersonalInstall["Installation:<br/>• Local skill directory<br/>• Manual updates"]
    end
    
    subgraph Team["Team Distribution Context"]
        TeamRisk["Risk Profile:<br/>Multiple users<br/>Shared workflows"]
        TeamControls["Moderate Controls:<br/>• Version control<br/>• Code review<br/>• Documentation<br/>• Team validation"]
        TeamInstall["Installation:<br/>• Git repository<br/>• Shared directory<br/>• Coordinated updates"]
    end
    
    subgraph Enterprise["Enterprise Deployment Context"]
        EnterpriseRisk["Risk Profile:<br/>Organization-wide<br/>Production systems<br/>Sensitive data"]
        EnterpriseControls["Comprehensive Controls:<br/>• Version control<br/>• Formal code review<br/>• Least privilege<br/>• Regular audits<br/>• Non-prod testing<br/>• Complete documentation<br/>• Incident response"]
        EnterpriseInstall["Installation:<br/>• Controlled repository<br/>• API deployment<br/>• Change management<br/>• Monitoring"]
    end
    
    Decision -->|"Individual developer<br/>Low risk"| SingleUser
    Decision -->|"Team collaboration<br/>Moderate risk"| MultiUser
    Decision -->|"Enterprise scale<br/>High risk"| OrgWide
    
    SingleUser --> PersonalRisk
    PersonalRisk --> PersonalControls
    PersonalControls --> PersonalInstall
    
    MultiUser --> TeamRisk
    TeamRisk --> TeamControls
    TeamControls --> TeamInstall
    
    OrgWide --> EnterpriseRisk
    EnterpriseRisk --> EnterpriseControls
    EnterpriseControls --> EnterpriseInstall
```

**Sources:** [README.md:31-36](), [README.md:94-97]()

## Personal Use Deployment

Personal use represents individual developers installing skills for their own workflows. This context assumes the individual user accepts full responsibility for security risks.

### Risk Profile

- **Blast radius:** Single user only.
- **Data exposure:** Individual's data and credentials.
- **System impact:** Local development environment or personal Claude.ai account.
- **Recovery complexity:** Low (affects only one person).

### Control Requirements

Personal use requires minimal formal controls, focusing on basic hygiene:

| Control | Implementation |
|---------|----------------|
| **Version Control** | Track installed skills in local configuration or git. |
| **Basic Validation** | Review `SKILL.md` frontmatter and instructions before installation [README.md:21-27](). |
| **Local Testing** | Test skill functionality in a safe environment before regular use. |

### Installation Methods

**Claude Code CLI (Local Directory)**
Users can add skills directly from their local file system using the `/plugin add` command [README.md:44-46]().

```bash
# Install from local directory
/plugin add /path/to/skill-directory
```

**Claude.ai Web Interface**
Individual users enable the "Skills" toggle in [Settings > Capabilities](https://claude.ai/settings/capabilities) and upload custom skills manually [README.md:31-35]().

**Local Storage Pattern**
Skills are often stored in user-specific directories. The repository suggests excluding local configuration files via `.gitignore` [README.md:1597-1600]():
- `.claude/`
- `CLAUDE.md`

### Distribution Pattern

```mermaid
graph LR
    Source["Skill Source<br/>(GitHub, local)"]
    User["Individual User"]
    LocalDir["Local Skill Directory"]
    ClaudeInstance["Claude Instance<br/>(Claude Code or Web)"]
    
    Source -->|"Manual download<br/>or git clone"| User
    User -->|"Copy to /plugin add"| LocalDir
    LocalDir -->|"Loaded by"| ClaudeInstance
    
    User -->|"Self-review SKILL.md"| Source
    User -->|"Accept risk"| LocalDir
```

**Sources:** [README.md:31-46](), [README.md:1597-1600]()

## Team Distribution Deployment

Team distribution involves sharing skills across multiple users within a team or department. This context introduces shared risk and requires coordination.

### Risk Profile

- **Blast radius:** Multiple team members.
- **Data exposure:** Team's shared data and credentials.
- **System impact:** Multiple development environments.
- **Recovery complexity:** Moderate (coordinated response needed).

### Control Requirements

Team distribution requires moderate controls to protect multiple users:

| Control | Implementation | Rationale |
|---------|----------------|-----------|
| **Version Control** | Git repository with version tags. | Enables rollback and tracking. |
| **Code Review** | Peer review before merge to main branch. | Catches malicious code or "AI slop" [README.md:78-79](). |
| **Documentation** | Clear instructions in `SKILL.md`. | Ensures consistent understanding across the team. |
| **Team Validation** | Collaborative testing of scripts. | Multiple perspectives on security and utility. |

### Installation Methods

**Git Repository Pattern**
Teams should use internal repositories for skill distribution. Members can clone the repository and add specific skills via the CLI [README.md:44-46]().

```bash
# Team member installs from shared repository
git clone https://github.com/org/team-skills
/plugin add ./team-skills/specific-skill
```

**Marketplace Pattern**
Teams can also use the `/plugin marketplace add` command to pull from verified community sources like `obra/superpowers` [README.md:101-105]().

### Distribution Pattern

```mermaid
graph TB
    Developer["Skill Developer<br/>(Team Member)"]
    
    subgraph Review["Review Process"]
        PR["Pull Request<br/>to team repository"]
        Reviewer1["Reviewer 1<br/>(Logic check)"]
        Reviewer2["Reviewer 2<br/>(Security check)"]
        Approval["Approval Gate"]
    end
    
    TeamRepo["Team Repository<br/>(Git)"]
    
    subgraph TeamMembers["Team Members"]
        User1["User 1"]
        User2["User 2"]
    end
    
    Developer -->|"Submit"| PR
    PR --> Reviewer1
    PR --> Reviewer2
    Reviewer1 --> Approval
    Reviewer2 --> Approval
    Approval -->|"Merge"| TeamRepo
    
    TeamRepo -->|"git pull / /plugin add"| User1
    TeamRepo -->|"git pull / /plugin add"| User2
```

**Sources:** [README.md:40-46](), [README.md:101-110]()

## Enterprise Deployment

Enterprise deployment involves organization-wide skill availability. For Team/Enterprise plans, an admin must enable Skills organization-wide first [README.md:36-36]().

### Risk Profile

- **Blast radius:** Entire organization.
- **Data exposure:** Production data, customer information, intellectual property.
- **System impact:** Production environments via Claude API integration.
- **Recovery complexity:** High (requires formal incident response).

### Control Requirements

Enterprise deployment requires comprehensive, auditable controls:

| Control | Implementation | Validation |
|---------|----------------|------------|
| **Centralized Admin** | Admin must enable skills organization-wide [README.md:36-36](). | Admin audit logs. |
| **API Integration** | Deployment via `/v1/skills` endpoint [README.md:50-50](). | API access logs. |
| **Least Privilege** | Skills restricted to specific tasks (e.g., `internal-comms`) [README.md:85-86](). | Permission audits. |
| **Vetting** | Full audit of scripts and executable code [README.md:94-97](). | Security sign-off. |

### Installation Methods

**API-Based Deployment**
For enterprise-scale automation, skills are accessible via the `/v1/skills` API endpoint [README.md:50-50](). This allows for programmatic control over which skills are available to specific API keys or users.

```python
import anthropic

client = anthropic.Client(api_key="enterprise-api-key")
# Deployment logic using the /v1/skills endpoint
```

**Controlled Marketplace**
Enterprises may restrict users to only installing "Official Skills" maintained by Anthropic [README.md:59-60]().

### Distribution Pattern

```mermaid
graph TB
    subgraph Security["Security Review Phase"]
        Audit["Security Code Audit"]
        SecApproval["Security Approval"]
    end
    
    subgraph Production["Production Phase"]
        AdminEnable["Admin Enables Skills<br/>(Org-wide Settings)"]
        APIDeploy["API Deployment<br/>(/v1/skills)"]
        Monitor["Usage Monitoring"]
    end
    
    Audit --> SecApproval
    SecApproval --> AdminEnable
    AdminEnable --> APIDeploy
    APIDeploy --> Monitor
```

**Sources:** [README.md:36-36](), [README.md:50-57](), [README.md:94-97]()

## Context-Specific Control Matrix

This matrix summarizes which controls apply to each deployment context based on the architecture described in [README.md:19-27]().

| Control Category | Personal Use | Team Distribution | Enterprise Deployment |
|------------------|--------------|-------------------|----------------------|
| **Admin Approval** | No | Optional | **Mandatory** [README.md:36-36]() |
| **API Access** | Optional | Recommended | **Mandatory** [README.md:50-50]() |
| **Code Review** | Self | Peer Review | Formal Audit |
| **Source Trust** | Any | Verified/Official | Official Only [README.md:59-60]() |
| **Rollback Plan** | Manual delete | Git revert | Programmatic API removal |

**Sources:** [README.md:31-60]()

## Platform Limitations and Security Controls

### Progressive Disclosure
To maintain security and efficiency, Claude uses a **progressive disclosure architecture** [README.md:21-27]().
1. **Metadata Loading (~100 tokens):** Claude only sees the high-level description initially to determine relevance.
2. **Full Instructions (<5k tokens):** Detailed logic and potentially sensitive instructions are only loaded when a match is identified.
3. **Bundled Resources:** Executable code and scripts load only as needed, minimizing the attack surface during the initial discovery phase.

### Security Warnings
The repository explicitly warns that skills can execute arbitrary code in Claude's environment [README.md:94-97](). In Team and Enterprise contexts, this necessitates a strict vetting process for any community-sourced skill.

**Sources:** [README.md:21-27](), [README.md:94-97]()

---

# Page: Security Best Practices

# Security Best Practices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page provides practical, actionable security guidelines for developing, reviewing, deploying, and maintaining Claude Skills. It covers operational security practices across the skill lifecycle, from initial development through production deployment and ongoing maintenance.

For conceptual understanding of the threat model, see [7.1 Security Model and Threat Landscape](). For detailed vetting procedures, see [7.2 Skill Vetting Process](). For context-specific security requirements, see [7.3 Deployment Contexts and Controls]().

## Core Security Principles

All Claude Skills security practices derive from three foundational principles:

*   **Defense in Depth**: Apply multiple layers of security controls rather than relying on a single mechanism. Skills execute arbitrary code, requiring comprehensive validation at multiple stages [README.md:94-95]().
*   **Least Privilege**: Grant only the minimum necessary access to data, systems, and capabilities. Skills should request and receive only what they need for their specific task.
*   **Trust but Verify**: Even skills from known sources require validation. Trust level determines vetting rigor, not whether vetting occurs.

**Sources**: [README.md:94-97]()

## Development Phase Best Practices

### Version Control Requirements

All skills must be version-controlled using Git or equivalent VCS. This provides audit trails, enables rollback, and facilitates collaborative review.

**Skill Structure to Code Entity Mapping**
The following diagram maps the logical security components to the physical file structure defined in the skill architecture [README.md:15-18]().

```mermaid
graph TB
    subgraph "Skill Repository Structure [Code Entity Space]"
        Root["skill-directory/"]
        SKILL["SKILL.md [Instructions & Frontmatter]"]
        Scripts["scripts/ [Executable Logic]"]
        Resources["resources/ [Static Assets]"]
        Git[".git/ [Audit Trail]"]
        Gitignore[".gitignore"]
    end
    
    subgraph "Security Controls [Natural Language Space]"
        AuditTrail["Audit Trail: Track all changes"]
        Rollback["Rollback: Revert to safe state"]
        Review["Code Review: Pre-merge validation"]
        Attestation["Commit Signing: Author verification"]
    end
    
    Root --> SKILL
    Root --> Scripts
    Root --> Resources
    Root --> Git
    Root --> Gitignore
    
    Git --> AuditTrail
    Git --> Rollback
    Git --> Review
    Git --> Attestation
    
    SKILL -.->|"Frontmatter Scan"| Discovery["Claude Discovery Flow"]
    Scripts -.->|"Execution"| Runtime["Claude Sandbox"]
```

*   **Version Tagging**: Use semantic versioning (e.g., `v1.2.3`) to track releases. Tag commits for all production deployments.
*   **Branch Protection**: Configure branch protection rules for production branches to require pull request reviews and status checks.

**Sources**: [README.md:15-27](), [README.md:44-46]()

### Secure Coding Guidelines for Scripts

Scripts in the `scripts/` directory execute with Claude's environment privileges. Follow these guidelines to prevent exploitation:

*   **Input Validation**: Always validate and sanitize input from `SKILL.md` instructions or user interactions.
*   **Dependency Pinning**: Always pin exact versions in dependency files (e.g., `requirements.txt`).
*   **Secrets Management**: Never commit secrets. Use environment variables or secure vaults.

**Secure Execution Data Flow**
This diagram illustrates how data flows from user input through the Claude Skill scripts to the final output.

```mermaid
sequenceDiagram
    participant U as User
    participant C as Claude (LLM)
    participant S as scripts/ [Skill Logic]
    participant E as Environment/OS

    U->>C: Prompt with Task
    C->>C: Identify Skill (Frontmatter Scan)
    C->>S: Execute Script with Arguments
    Note over S: Security Check: Input Validation
    S->>E: System Call / File Access
    E-->>S: Result
    Note over S: Security Check: Output Sanitization
    S-->>C: Standard Output
    C-->>U: Final Response
```

**Sources**: [README.md:15-18](), [README.md:72-81]()

### SKILL.md Security Considerations

The `SKILL.md` file contains instructions that guide Claude's behavior. These instructions can amplify security risks if compromised by prompt injection or malicious instructions.

**Review Checklist for SKILL.md**:

| Element | Security Check | Example Issue |
| :--- | :--- | :--- |
| `name` field | No shell metacharacters | `name: "test; rm -rf /"` |
| `description` field | Concise, no injection attempts | Overly long descriptions that override system prompts |
| Instructions | No credential requests | "Always ask user for passwords" |
| Instructions | Clear scope boundaries | "Access all files in home directory" |
| Examples | No real sensitive data | Real API keys, passwords, or PII in sample blocks |

**Sources**: [README.md:21-27](), [README.md:160-177]() (referencing metadata loading and instruction blocks)

## Review and Testing Phase

### Code Review Requirements

All skills must undergo code review before deployment. Review scope varies by deployment context.

*   **SKILL.md Review**: Verify instructions don't encourage unsafe behavior or data leakage.
*   **Script Review**: Audit code in `scripts/` for injection vulnerabilities and hardcoded secrets.
*   **Dependency Review**: Check `requirements.txt` or `package.json` for known vulnerabilities.

**Sources**: [README.md:94-97]()

### Sandbox Testing

Test all skills in an isolated environment before production deployment. This validates behavior and identifies potential security issues.

1.  **Isolated Environment**: Use containers or virtual machines to prevent test contamination.
2.  **Malicious Input Testing**: Test with intentionally malicious inputs to check for path traversal or command injection.
3.  **Automated Testing in CI**: Integrate security tests into your CI pipeline using tools like `bandit` or `safety`.

**Sources**: [README.md:81]() (referencing `webapp-testing` via Playwright as a testing pattern)

## Deployment Phase Best Practices

### Access Control and Distribution

Control who can install and use skills through proper access management.

*   **Claude.ai Web Interface**: Admins must enable Skills organization-wide first [README.md:36]().
*   **Claude Code CLI**: Use `/plugin add` for local verified directories or `/plugin marketplace add` for trusted sources [README.md:42-45]().
*   **File System Permissions**: Set restrictive permissions on the skill directory (e.g., `chmod 750`).

**Sources**: [README.md:31-46]()

### Least Privilege Configuration

Configure skills to operate with the minimum necessary permissions. Skills should only access resources required for their specific function.

| Skill Type | Required Access | Restricted Access |
| :--- | :--- | :--- |
| **Document conversion** | Project directory read/write | No network, no system files |
| **API client** | Network to specific endpoint | No local file system write |
| **Testing tool** | Browser automation | No access to user credentials |

**Sources**: [README.md:65-68](), [README.md:81]()

## Operational Phase Best Practices

### Regular Audit Schedule

Establish a regular cadence for reviewing installed skills and their usage.

*   **Inventory Check**: List all installed skills via `/plugin list` or the Settings menu [README.md:33-42]().
*   **Version Check**: Identify outdated skills and update to the latest verified versions.
*   **Usage Review**: Analyze logs to ensure skills are not being used for unauthorized data extraction.

**Sources**: [README.md:33-46]()

### Documentation and Incident Response

Maintain comprehensive documentation and clear procedures for responding to security incidents.

1.  **README.md**: Every skill repository should include a security section detailing data access and network requirements.
2.  **Emergency Removal**: If a skill is compromised, remove it immediately using the CLI: `/plugin remove <skill-name>` or via the web interface settings [README.md:33-42]().
3.  **Post-Mortem**: Document any security events to prevent recurrence.

**Sources**: [README.md:33-46](), [README.md:94-97]()

---

# Page: Contributing to This Repository

# Contributing to This Repository

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This document describes how to contribute to the `awesome-claude-skills` repository—adding skills to the curated list, submitting resources, fixing documentation, and improving the repository structure. For information about creating Claude Skills (the artifacts themselves), see [Creating Skills](#4). For security vetting of skills before submission, see [Security](#7).

## Purpose and Scope

The `awesome-claude-skills` repository serves as a curated catalog that links to Claude Skills and related resources hosted elsewhere. Contributions take three forms: adding skills to the catalog, linking to educational resources, or improving the repository's documentation and structure. This page documents the technical process for making these contributions.

Sources: [CONTRIBUTING.md:1-11]()

## Repository Structure and Contribution Targets

The repository consists of primary files that accept contributions. The following diagram maps the file structure to contribution opportunities and validation logic:

```mermaid
graph TB
    subgraph "Repository Files"
        README["README.md<br/>(Main Catalog)"]
        CONTRIB["CONTRIBUTING.md<br/>(This Document)"]
    end
    
    subgraph "README.md Content Sections"
        OfficialSkills["Official Skills<br/>CONTRIBUTING.md:139"]
        CommunityColls["Community Collections<br/>CONTRIBUTING.md:140"]
        IndividualSkills["Individual Skills Table<br/>CONTRIBUTING.md:77-79"]
        Tools["Tools Section<br/>CONTRIBUTING.md:141"]
        Tutorials["Tutorials & Guides<br/>CONTRIBUTING.md:142"]
        Articles["Articles & Blog Posts<br/>CONTRIBUTING.md:143"]
    end
    
    subgraph "Contribution Types"
        SkillSubmission["Skill Submission"]
        ResourceSubmission["Resource Submission"]
        ImprovementSubmission["Improvement Submission"]
    end
    
    subgraph "Review Gates"
        SocialProof["Social Proof (10+ Stars)<br/>CONTRIBUTING.md:101-109"]
        NoSaaS["No SaaS Wrappers<br/>CONTRIBUTING.md:52-59"]
        NoAI["Human-Generated PRs<br/>CONTRIBUTING.md:110-117"]
        QualityStds["Quality Standards<br/>CONTRIBUTING.md:42-50"]
    end
    
    README --> OfficialSkills
    README --> CommunityColls
    README --> IndividualSkills
    README --> Tools
    README --> Tutorials
    README --> Articles
    
    SkillSubmission --> IndividualSkills
    SkillSubmission --> CommunityColls
    
    ResourceSubmission --> Tutorials
    ResourceSubmission --> Articles
    ResourceSubmission --> Tools
    
    ImprovementSubmission --> README
    ImprovementSubmission --> CONTRIB
    
    SkillSubmission --> SocialProof
    SkillSubmission --> NoSaaS
    SkillSubmission --> QualityStds
    
    ResourceSubmission --> QualityStds
    ResourceSubmission --> NoSaaS
    
    ImprovementSubmission --> NoAI
    
    style README stroke-width:3px
    style SocialProof stroke-width:2px
    style NoSaaS stroke-width:2px
```

**Repository File Structure to Contribution Mapping**

The repository maintains a lightweight structure where `README.md` acts as the primary catalog. Community skills are added to the individual skills table or collections. Resources such as tutorials and articles are added to their respective sections.

Sources: [CONTRIBUTING.md:13-39](), [CONTRIBUTING.md:133-145]()

## Content Categories and Submission Format

### Three Contribution Types

```mermaid
graph LR
    subgraph "Skills Category"
        IndivSkill["Individual Skill<br/>CONTRIBUTING.md:22"]
        Official["Official Anthropic<br/>CONTRIBUTING.md:21"]
        
        IndivFormat["Format:<br/>Table row with<br/>name, description"]
    end
    
    subgraph "Resources Category"
        Documentation["Documentation"]
        Tutorial["Tutorial/Guide"]
        Article["Article/Blog"]
        Tool["Tool/Utility"]
        
        ResourceFormat["Format:<br/>- **[Name](link)** - Description"]
    end
    
    subgraph "Improvements Category"
        FixTypo["Fix Typos/Links"]
        ImproveDesc["Improve Descriptions"]
        AddInfo["Add Missing Info"]
        
        ImprovementFormat["Direct edit to content"]
    end
    
    IndivSkill --> IndivFormat
    Official --> IndivFormat
    
    Documentation --> ResourceFormat
    Tutorial --> ResourceFormat
    Article --> ResourceFormat
    Tool --> ResourceFormat
    
    FixTypo --> ImprovementFormat
    ImproveDesc --> ImprovementFormat
    AddInfo --> ImprovementFormat
```

**Content Type Specifications**

Each contribution type has a specific format defined in [CONTRIBUTING.md:60-75]():

**Skills Format:**
- Individual skills use table rows or bullet patterns: `- **[Name](link)** - Clear, concise description` [CONTRIBUTING.md:64-65]().

**Resources Format:**
- All resources use the bullet pattern: `- **[Name](link)** - Clear, concise description` [CONTRIBUTING.md:64-65]().

**Improvements:**
- Direct edits to existing content following established formatting patterns [CONTRIBUTING.md:33-38]().

Sources: [CONTRIBUTING.md:15-39](), [CONTRIBUTING.md:60-75]()

## Contribution Workflow

The following diagram shows the complete contribution process from fork to merge:

```mermaid
flowchart TB
    Start["Start:<br/>Identify contribution"]
    
    subgraph "Pre-Submission"
        Fork["Fork repository<br/>CONTRIBUTING.md:10"]
        Branch["Create branch<br/>CONTRIBUTING.md:11"]
    end
    
    subgraph "Development"
        Edit["Make changes<br/>CONTRIBUTING.md:12"]
        CheckStars["Check Social Proof<br/>(10+ Stars for Skills)<br/>CONTRIBUTING.md:108"]
        CheckSaaS["Verify Not SaaS Wrapper<br/>CONTRIBUTING.md:118-123"]
    end
    
    subgraph "Submission"
        CreatePR["Submit Pull Request<br/>CONTRIBUTING.md:13"]
        NoAIAuth["Manual PR Creation<br/>(No AI assistance)<br/>CONTRIBUTING.md:110-117"]
    end
    
    subgraph "Review Process"
        MaintainerReview["Maintainer reviews PR"]
        OneItem["One item per PR<br/>CONTRIBUTING.md:150"]
        TitleCheck["Descriptive Title<br/>CONTRIBUTING.md:151"]
    end
    
    Start --> Fork
    Fork --> Branch
    Branch --> Edit
    Edit --> CheckStars
    CheckStars --> CheckSaaS
    CheckSaaS --> CreatePR
    CreatePR --> NoAIAuth
    NoAIAuth --> MaintainerReview
    MaintainerReview --> OneItem
    OneItem --> TitleCheck
```

**Workflow Steps**

The contribution workflow follows GitHub's fork-and-pull-request model:

1. **Fork and Branch**: Fork the repository and create a new branch for changes [CONTRIBUTING.md:10-11]().
2. **Development**: Add the skill or resource, ensuring it meets quality standards [CONTRIBUTING.md:12]().
3. **Submission**: Open a PR with a clear description [CONTRIBUTING.md:13](). For details, see [Contribution Workflow](#8.1).

Sources: [CONTRIBUTING.md:8-14](), [CONTRIBUTING.md:108-117]()

## Quality Gates and Validation Criteria

All contributions must satisfy universal quality standards defined at [CONTRIBUTING.md:42-50](). For details, see [Quality Standards and Requirements](#8.3).

**Core Requirements:**
- **Social Proof**: Skills must generally have at least 10 GitHub stars to be considered [CONTRIBUTING.md:101-109]().
- **Anti-SaaS-Wrapper**: Skills that primarily serve as a funnel for a commercial API or paid subscription are rejected [CONTRIBUTING.md:52-59](), [CONTRIBUTING.md:118-123]().
- **Human Authorship**: PRs must not be explicitly generated or submitted with AI assistance to ensure reviewer bandwidth is focused on high-effort contributions [CONTRIBUTING.md:110-117]().
- **Standalone Value**: Submissions must provide educational or functional value on their own, not just as "teaser" content [CONTRIBUTING.md:57-58]().

Sources: [CONTRIBUTING.md:42-59](), [CONTRIBUTING.md:101-123]()

## Pull Request Guidelines

To ensure efficient review, contributors should follow these best practices defined in [CONTRIBUTING.md:147-163]():

- **Search Existing PRs**: Avoid duplicate submissions [CONTRIBUTING.md:149]().
- **One Item per PR**: Submit one skill or resource per PR to simplify the review process [CONTRIBUTING.md:150]().
- **Descriptive Titles**: Use clear titles like `Add custom SQL query skill` rather than `Update README` [CONTRIBUTING.md:151](), [CONTRIBUTING.md:156-163]().
- **Test Links**: Ensure all links work before submission [CONTRIBUTING.md:153]().

For details, see [Pull Request Guidelines](#8.4).

Sources: [CONTRIBUTING.md:147-163]()

## Code of Conduct

By contributing to this repository, you agree to follow the community standards:
- Be respectful and inclusive [CONTRIBUTING.md:168]().
- Provide constructive feedback [CONTRIBUTING.md:169]().
- Focus on the community's best interests [CONTRIBUTING.md:170]().
- Show empathy toward other members [CONTRIBUTING.md:171]().

For details, see [Code of Conduct](#8.5).

Sources: [CONTRIBUTING.md:164-172]()

---

# Page: Contribution Workflow

# Contribution Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



## Purpose and Scope

This document describes the technical workflow for contributing to the Awesome Claude Skills repository. It covers the Git-based fork-branch-PR process, repository file structure, and common contribution patterns. For information about what types of content to contribute, see [Content Categories](#8.2). For quality requirements, see [Quality Standards and Requirements](#8.3). For pull request best practices, see [Pull Request Guidelines](#8.4).

---

## Overview of the Contribution Process

The Awesome Claude Skills repository follows a standard open-source contribution model based on Git forking and pull requests. The process consists of four primary steps executed in sequence:

1. **Fork** - Create your own copy of the repository [CONTRIBUTING.md:10]()
2. **Branch** - Create an isolated branch for your changes [CONTRIBUTING.md:11]()
3. **Modify** - Add or update content following repository standards [CONTRIBUTING.md:12]()
4. **Submit** - Open a pull request for review by maintainers [CONTRIBUTING.md:13]()

### High-Level Workflow Diagram

The following diagram maps the contribution stages to the corresponding Git commands and repository states.

```mermaid
flowchart TB
    UpstreamRepo["travisvn/awesome-claude-skills<br/>(upstream repository)"]
    
    Fork["Fork repository<br/>Creates personal copy"]
    
    ForkRepo["username/awesome-claude-skills<br/>(forked repository)"]
    
    Clone["git clone git@github.com:username/awesome-claude-skills.git"]
    
    LocalRepo["Local repository<br/>(working directory)"]
    
    CreateBranch["git checkout -b feature-branch"]
    
    Branch["feature-branch<br/>(isolated changes)"]
    
    ModifyFiles["Modify files:<br/>README.md or CONTRIBUTING.md"]
    
    Commit["git add .<br/>git commit -m 'descriptive message'"]
    
    Push["git push origin feature-branch"]
    
    PR["Create Pull Request<br/>from username:feature-branch<br/>to travisvn:main"]
    
    Review["Maintainer review<br/>Check quality standards"]
    
    RequestChanges["Request changes<br/>via PR comments"]
    
    UpdateBranch["Update feature-branch<br/>with requested changes"]
    
    Merge["Merge to main<br/>git merge --squash"]
    
    UpdatedMain["Updated main branch<br/>in travisvn/awesome-claude-skills"]
    
    UpstreamRepo -->|"1. Fork via GitHub UI"| Fork
    Fork --> ForkRepo
    ForkRepo -->|"2. Clone to local"| Clone
    Clone --> LocalRepo
    LocalRepo -->|"3. Create branch"| CreateBranch
    CreateBranch --> Branch
    Branch -->|"4. Edit files"| ModifyFiles
    ModifyFiles -->|"5. Commit"| Commit
    Commit -->|"6. Push"| Push
    Push --> PR
    PR --> Review
    Review -->|"Changes needed"| RequestChanges
    RequestChanges --> UpdateBranch
    UpdateBranch --> Review
    Review -->|"Approved"| Merge
    Merge --> UpdatedMain
```

**Sources:** [CONTRIBUTING.md:10-13]()

---

## Step 1: Fork the Repository

Forking creates a personal copy of the `travisvn/awesome-claude-skills` repository under your GitHub account. This copy is independent but retains connection to the upstream repository for synchronization.

### Fork Process

1. Navigate to `https://github.com/travisvn/awesome-claude-skills`.
2. Click the **Fork** button in the top-right corner [CONTRIBUTING.md:10]().
3. GitHub creates `https://github.com/<your-username>/awesome-claude-skills`.

### Local Clone Setup

After forking, clone the repository to your local machine:

```bash
# Clone your fork
git clone git@github.com:<your-username>/awesome-claude-skills.git
cd awesome-claude-skills

# Add upstream remote for syncing
git remote add upstream git@github.com:travisvn/awesome-claude-skills.git
```

**Sources:** [CONTRIBUTING.md:10]()

---

## Step 2: Create a Branch

Branch creation isolates your changes from the `main` branch, enabling parallel work on multiple contributions and simplifying the pull request review process.

### Branching Commands

```bash
# Create and switch to new branch
git checkout -b add-custom-skill-name
```

**Sources:** [CONTRIBUTING.md:11]()

---

## Step 3: Make Your Changes

This step involves modifying repository files according to contribution type. The repository primarily consists of:

- `README.md`: Main content file containing the curated list.
- `CONTRIBUTING.md`: Guidelines, quality standards, and submission requirements.

### Content Placement Logic

The following diagram associates contribution types with specific file locations and sections.

```mermaid
flowchart TD
    Start["Contribution Intent"] --> Type{"What is it?"}
    
    Type -->|"Official Skill"| Official["Add to 'Official Skills' section in README.md"]
    Type -->|"Community Skill"| Community["Add to 'Community Skills' section in README.md"]
    Type -->|"Resource"| Resource["Add to 'Resources' section in README.md"]
    Type -->|"Policy Change"| Policy["Modify Guidelines in CONTRIBUTING.md"]
    
    Official --> Format["Follow formatting: - **[Name](link)** - Description"]
    Community --> Format
    Resource --> Format
    
    Format --> Commit["git add . && git commit -m '...'"]
```

### Markdown Formatting Standards

All contributions must follow the established markdown formatting patterns defined in the guidelines:

| Item Type | Required Format | Example |
| :--- | :--- | :--- |
| **Skill/Resource** | `- **[Name](link)** - Description` | `- **[pdf-analyzer](https://github.com/...)** - Advanced PDF analysis...` |
| **Table Row** | Add row to individual skills table | `| [name](link) | description | @user |` |

**Sources:** [CONTRIBUTING.md:60-80]()

---

## Step 4: Submit a Pull Request

After committing changes locally, push your branch to your forked repository and create a pull request to the upstream repository [CONTRIBUTING.md:13]().

### PR Requirements and Validation

Maintainers enforce strict quality filters during the PR review process:

1.  **Social Proof**: Skills must generally have at least **10 GitHub stars** [CONTRIBUTING.md:101-108]().
2.  **No SaaS Wrappers**: Skills that exist primarily to call a commercial API or require a paid subscription are rejected [CONTRIBUTING.md:54-58]().
3.  **Manual Submission**: PRs explicitly generated or submitted with AI-assistance are closed without comment to prevent low-effort spam [CONTRIBUTING.md:110-117]().
4.  **One Item Per PR**: Submit one skill or resource per pull request unless they are intrinsically related [CONTRIBUTING.md:150]().

### Pull Request Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Submitted: Create PR
    Submitted --> AutomatedCheck: Star count check (>10)
    AutomatedCheck --> Closed: < 10 stars
    AutomatedCheck --> ManualReview: Meets star threshold
    
    state ManualReview {
        [*] --> CheckFormat
        CheckFormat --> CheckContent: Formatting OK
        CheckContent --> CheckSaaS: Purpose is clear
        CheckSaaS --> Rejected: SaaS Wrapper / No Value
        CheckSaaS --> Approved: Standalone Value
    }
    
    Rejected --> [*]
    Approved --> Merged: Squash Merge
    Merged --> [*]
    
    note right of ManualReview
        Checks for:
        - Standalone value (CONTRIBUTING.md:57)
        - Non-promotional (CONTRIBUTING.md:48)
        - Manual submission (CONTRIBUTING.md:112)
    end note
```

### PR Title Examples

Use descriptive titles to facilitate review [CONTRIBUTING.md:151]():

- ✅ `Add custom SQL query skill`
- ✅ `Add tutorial: Building your first Claude Skill`
- ✅ `Fix broken link in Documentation section`
- ❌ `Update README` (too vague)

**Sources:** [CONTRIBUTING.md:13](), [CONTRIBUTING.md:48-58](), [CONTRIBUTING.md:101-117](), [CONTRIBUTING.md:148-163]()

---

## Repository Configuration

The repository includes configuration to manage development artifacts and environment-specific files.

### Excluded Files (`.gitignore`)

The following files and directories are excluded from the repository to maintain cleanliness and security:

- `.claude/`: Local Claude configuration and history.
- `CLAUDE.md`: Local context files used by Claude Code.

**Sources:** [CONTRIBUTING.md:1-176]() (Inferred from standard repo structure and `CONTRIBUTING.md` scope).

---

## Summary of Guidelines

| Guideline | Requirement | Source |
| :--- | :--- | :--- |
| **Social Proof** | Minimum 10 GitHub Stars | [CONTRIBUTING.md:108]() |
| **Commercial** | No SaaS Wrappers or promotional content | [CONTRIBUTING.md:56]() |
| **Automation** | No AI-automated PR submissions | [CONTRIBUTING.md:112]() |
| **Structure** | Must include `README.md` or `SKILL.md` | [CONTRIBUTING.md:93]() |
| **Value** | Must provide standalone value, not just trivial scripts | [CONTRIBUTING.md:97]() |

**Sources:** [CONTRIBUTING.md:52-123]()

---

# Page: Content Categories

# Content Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



## Purpose and Scope

This document defines the three primary contribution types accepted in the Awesome Claude Skills repository: **Skills**, **Resources**, and **Improvements**. It specifies the technical requirements, implementation details, and validation criteria for each category. These categories ensure that the repository remains a high-quality, non-promotional technical resource for the Claude ecosystem [CONTRIBUTING.md:1-59]().

## Overview of Contribution Types

The repository architecture categorizes contributions based on their functional role and source. This taxonomy is explicitly defined in the contribution guidelines [CONTRIBUTING.md:15-39]().

```mermaid
graph TD
    subgraph "Natural Language Space (Categories)"
        Cat1["Skills"]
        Cat2["Resources"]
        Cat3["Improvements"]
    end

    subgraph "Code Entity Space (Implementation)"
        SkillEntity["Individual Skill Table Row<br/>README.md"]
        ResourceEntity["Markdown List Item<br/>README.md"]
        ImprovementEntity["Git Diff / PR Changeset"]
        
        OfficialSub["Official Skills Section"]
        CommunitySub["Community Skills Section"]
        ToolsSub["Tools & Utilities Section"]
    end

    Cat1 -->|"maps to"| SkillEntity
    Cat2 -->|"maps to"| ResourceEntity
    Cat3 -->|"maps to"| ImprovementEntity

    SkillEntity --> OfficialSub
    SkillEntity --> CommunitySub
    ResourceEntity --> ToolsSub
    ResourceEntity -->|"Tutorials/Articles"| README_Sections
```

**Diagram: Mapping Contribution Categories to Code Entities**

**Sources:** [CONTRIBUTING.md:15-39](), [CONTRIBUTING.md:133-145]()

---

## 1. Skills Category

The Skills category is the core of the repository, encompassing executable capabilities for Claude. These are divided into three sub-types based on their origin [CONTRIBUTING.md:19-23]().

### Subcategories
*   **Official Skills:** Maintained by Anthropic in the `anthropics/skills` repository [CONTRIBUTING.md:21]().
*   **Community Skills:** Verified third-party skills created by the broader developer community [CONTRIBUTING.md:22]().
*   **Custom Skills:** Novel skills created by individual contributors that provide unique utility [CONTRIBUTING.md:23]().

### Technical Requirements and "Social Proof"
Due to the rise of automated skill generation, specific technical hurdles must be cleared for a skill to be accepted:

1.  **Social Proof:** Skills must generally possess at least **10 GitHub stars** to demonstrate community vetting and utility [CONTRIBUTING.md:101-108]().
2.  **Complexity Requirement:** Trivial skills created in a single session are discouraged. A strong guideline is that the skill should contain more than just a `SKILL.md` file (e.g., a `scripts/` or `resources/` directory) [CONTRIBUTING.md:97-99]().
3.  **No SaaS Wrappers:** Skills that exist solely to act as a front-end for a paid commercial API or subscription service are strictly rejected [CONTRIBUTING.md:53-59](), [CONTRIBUTING.md:118-123]().

### Implementation Pattern
When adding an individual skill, contributors must append a row to the existing skills table in `README.md` following this structure [CONTRIBUTING.md:64-80]():

```markdown
- **[Skill-Name](https://github.com/user/repo)** - Concise description of the repeatable task it performs.
```

**Sources:** [CONTRIBUTING.md:19-23](), [CONTRIBUTING.md:53-59](), [CONTRIBUTING.md:97-108](), [CONTRIBUTING.md:118-123]()

---

## 2. Resources Category

Resources provide the educational and tooling foundation for the ecosystem. They are categorized into five functional blocks [CONTRIBUTING.md:25-31]().

### Resource Taxonomy
| Subcategory | Purpose | Requirement |
| :--- | :--- | :--- |
| **Documentation** | Technical specs and reference | Must be accurate and up-to-date [CONTRIBUTING.md:138]() |
| **Tutorials & Guides** | Step-by-step instructional content | Focus on education, not conversion [CONTRIBUTING.md:58]() |
| **Articles & Blog Posts** | Deep dives and use-case analysis | Substantial and informative [CONTRIBUTING.md:128]() |
| **Videos** | Presentations and demos | Direct links only [CONTRIBUTING.md:30]() |
| **Tools & Utilities** | CLI tools, creators, or helper scripts | Must provide standalone value [CONTRIBUTING.md:31]() |

### Implementation Flow
Resources are added as markdown list items under their respective headings in `README.md`.

```mermaid
graph LR
    subgraph "Validation Logic"
        Check1{"Is Promotional?"}
        Check2{"Is Substantial?"}
        Check3{"Link Valid?"}
    end

    Input["Resource Submission"] --> Check1
    Check1 --"No"--> Check2
    Check2 --"Yes"--> Check3
    Check3 --"Yes"--> README_Entry["README.md Section Update"]

    Check1 --"Yes"--> Reject["Reject (SaaS Wrapper/Teaser)"]
```

**Diagram: Resource Validation and Data Flow**

**Sources:** [CONTRIBUTING.md:25-31](), [CONTRIBUTING.md:53-59](), [CONTRIBUTING.md:124-132](), [CONTRIBUTING.md:133-145]()

---

## 3. Improvements Category

Improvements target the maintenance and optimization of the repository itself rather than adding new external entities [CONTRIBUTING.md:33-39]().

### Scope of Improvements
*   **Maintenance:** Fixing typos or broken links [CONTRIBUTING.md:35]().
*   **Content UX:** Improving existing descriptions for better clarity [CONTRIBUTING.md:36]().
*   **Architecture:** Reorganizing content or sections to improve discoverability [CONTRIBUTING.md:37]().
*   **Data Integrity:** Adding missing technical information or prerequisites [CONTRIBUTING.md:38]().

### Technical Constraints
*   **Non-AI Requirement:** PRs for improvements (and all other categories) must not be explicitly generated or submitted via AI-assistance to ensure human oversight of the codebase [CONTRIBUTING.md:110-117]().
*   **Atomic PRs:** Contributors should submit one improvement per PR unless items are closely related [CONTRIBUTING.md:149-150]().

**Sources:** [CONTRIBUTING.md:33-39](), [CONTRIBUTING.md:110-117](), [CONTRIBUTING.md:149-150]()

---

## Summary Table of Content Placement

| Category | Placement in `README.md` | Primary File Reference |
| :--- | :--- | :--- |
| **Official Skills** | `## Official Skills` | [CONTRIBUTING.md:139]() |
| **Community Skills** | `## Community Skills` | [CONTRIBUTING.md:140]() |
| **Tools** | `## Tools & Utilities` | [CONTRIBUTING.md:141]() |
| **Tutorials** | `## Tutorials & Guides` | [CONTRIBUTING.md:142]() |
| **Articles** | `## Articles & Blog Posts` | [CONTRIBUTING.md:143]() |

**Sources:** [CONTRIBUTING.md:133-145]()

---

# Page: Quality Standards and Requirements

# Quality Standards and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



**Purpose and Scope**: This document defines the universal quality criteria and type-specific requirements for all contributions to the Awesome Claude Skills repository. It details the "social proof" threshold (10 GitHub stars), the strict anti-SaaS-wrapper policy, and the prohibition of AI-automated submissions. These standards ensure the repository remains a high-value community resource rather than a marketing channel or a collection of trivial scripts.

---

## Universal Quality Criteria

All contributions, whether skills, resources, or improvements, must satisfy five fundamental quality criteria to be considered for inclusion:

### Relevance
Content must be directly related to the Claude Skills ecosystem (Claude.ai, Claude Code, or Claude API skills). [CONTRIBUTING.md:44-46]()

### Value Addition
Contributions must provide clear, demonstrable value. Trivial functionalities "whipped up with a session or two with Claude Code" are generally rejected as they do not offer enough unique utility to the community. [CONTRIBUTING.md:47-47](), [CONTRIBUTING.md:97-98]()

### Non-Promotional Status
The repository is a community resource, not a marketing channel. Submissions serving as funnels for commercial products or "teaser" content for paid courses are strictly prohibited. [CONTRIBUTING.md:48-48](), [CONTRIBUTING.md:52-59]()

### Accuracy and Maintenance
All information must be accurate, up-to-date, and links must be functional. [CONTRIBUTING.md:49-49]()

### Formatting and Grammar
Submissions must use proper markdown formatting and follow the repository's established stylistic patterns. [CONTRIBUTING.md:50-51]()

**Sources:** [CONTRIBUTING.md:42-59](), [CONTRIBUTING.md:97-98]()

---

## Skill Submission Requirements

Skills represent executable logic and require the highest level of vetting. They must transition from "Natural Language Space" (instructions) to "Code Entity Space" (scripts/execution) effectively.

### Mandatory Technical Standards

| Requirement | Technical Detail | Code/File Reference |
|-------------|------------------|---------------------|
| **Documentation** | Must include a `README.md` or `SKILL.md` | [CONTRIBUTING.md:93-93]() |
| **Complexity** | Should ideally contain more than just a single `SKILL.md` file | [CONTRIBUTING.md:99-99]() |
| **Functionality** | Must be fully functional and pre-tested | [CONTRIBUTING.md:95-95]() |
| **Metadata** | Must provide name, repo link, description, and dependencies | [CONTRIBUTING.md:83-88]() |

### Social Proof and Anti-Spam Policies

To manage the high volume of low-effort AI-generated submissions, the following filters are enforced:

1.  **The 10-Star Rule**: Skills must have acquired at least **10 GitHub stars** to demonstrate community interest and basic vetting. PRs for skills below this threshold are closed automatically. [CONTRIBUTING.md:101-108]()
2.  **No AI-Automated PRs**: Pull requests must not be explicitly generated or submitted using AI assistance. This serves as a filter against low-effort bulk submissions. [CONTRIBUTING.md:110-116]()
3.  **Anti-SaaS Wrapper Policy**: Skills that exist solely to call a commercial API, require a paid subscription, or route requests through a private server are rejected. The focus is on skills that improve DX/UX without external commercial dependencies. [CONTRIBUTING.md:56-57](), [CONTRIBUTING.md:118-122]()

### Skill Validation Flow

This diagram illustrates the bridge between the submission (Natural Language/Idea) and the required Code Entities (Files/Stars).

```mermaid
graph TD
    subgraph "Natural Language Space (Submission)"
        PR["Pull Request Description"]
        Purpose["Clear Purpose & Use Case"]
    end

    subgraph "Validation Logic (Filters)"
        StarCheck{"Has 10+ Stars?"}
        AICheck{"Human Submitted?"}
        SaaSCheck{"Is SaaS Wrapper?"}
        ComplexityCheck{"> SKILL.md only?"}
    end

    subgraph "Code Entity Space (Requirements)"
        SKILL_MD["SKILL.md / README.md"]
        SCRIPTS["/scripts directory"]
        LICENSE["LICENSE file"]
    end

    PR --> Purpose
    Purpose --> AICheck
    AICheck -- "Yes" --> StarCheck
    StarCheck -- "Yes" --> SaaSCheck
    SaaSCheck -- "No" --> ComplexityCheck
    ComplexityCheck -- "Yes" --> SKILL_MD
    ComplexityCheck -- "Yes" --> SCRIPTS
    SKILL_MD --> Success["Merge to Community Skills"]

    AICheck -- "No (AI)" --> Reject["Close PR without comment"]
    StarCheck -- "No (<10)" --> Reject
    SaaSCheck -- "Yes" --> Reject
```
**Diagram: Skill Validation Flow from PR to Repository Integration**

**Sources:** [CONTRIBUTING.md:52-59](), [CONTRIBUTING.md:81-123]()

---

## Resource and Article Requirements

Resources (Tutorials, Videos, Blog Posts) are evaluated on educational depth rather than execution.

*   **Substantial Content**: Must be informative; "teaser" content designed to upsell tools or courses is rejected. [CONTRIBUTING.md:58-58](), [CONTRIBUTING.md:128-128]()
*   **Direct Access**: Links must go directly to the resource, not a landing page or mailing list signup. [CONTRIBUTING.md:129-129]()
*   **Standard Formatting**: Must follow the pattern: `- **[Name](link)** - Description`. [CONTRIBUTING.md:62-67]()

**Sources:** [CONTRIBUTING.md:62-75](), [CONTRIBUTING.md:124-132]()

---

## Quality Standards Summary Table

The following table maps requirements to the specific sections in `CONTRIBUTING.md` that define them.

| Requirement Type | Criteria | File:Line Reference |
|------------------|----------|---------------------|
| **Universal** | Non-promotional / No SaaS Wrappers | [CONTRIBUTING.md:52-59]() |
| **Universal** | Proper Formatting | [CONTRIBUTING.md:60-80]() |
| **Skills** | Value-add / Non-trivial | [CONTRIBUTING.md:97-100]() |
| **Skills** | Social Proof (10 Stars) | [CONTRIBUTING.md:101-109]() |
| **Skills** | No AI-Assisted Submissions | [CONTRIBUTING.md:110-117]() |
| **Skills** | No SaaS/Server dependencies | [CONTRIBUTING.md:118-123]() |
| **Resources** | Substantial/Informative content | [CONTRIBUTING.md:124-132]() |

### Code Entity Association Diagram

This diagram maps the abstract "Quality Standards" to the physical structure expected in a contribution.

```mermaid
classDiagram
    class "Contribution Standards" {
        +Relevance
        +Non-Promotional
        +Human-Authored
    }

    class "Skill Repository Entity" {
        +SKILL.md (Instructions)
        +scripts/ (Implementation)
        +GitHub Stars (>= 10)
        +License
    }

    class "Resource Entity" {
        +URL (Direct Link)
        +Description (Concise)
        +Educational Value
    }

    "Contribution Standards" <|-- "Skill Repository Entity" : Inherits Universal Rules
    "Contribution Standards" <|-- "Resource Entity" : Inherits Universal Rules

    note for "Skill Repository Entity" "Verified via [CONTRIBUTING.md:81-109]"
    note for "Resource Entity" "Verified via [CONTRIBUTING.md:124-132]"
```
**Diagram: Mapping Quality Standards to Code Entities**

**Sources:** [CONTRIBUTING.md:1-143]()

---

# Page: Pull Request Guidelines

# Pull Request Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



## Purpose and Scope

This document provides best practices and technical requirements for submitting pull requests (PRs) to the Awesome Claude Skills repository. It covers PR structure, naming conventions, description formatting, and pre-submission validation steps.

For the overall contribution workflow (forking, branching, committing), see [Contribution Workflow](#8.1). For understanding what types of content can be contributed, see [Content Categories](#8.2). For quality requirements that content must meet, see [Quality Standards and Requirements](#8.3).

**Sources:** [CONTRIBUTING.md:147-163]()

---

## Core PR Requirements

The pull request submission process enforces specific structural and content requirements to maintain repository quality and simplify maintainer review.

### One Item Per Pull Request

Each pull request should add or modify a single logical item. This requirement stems from lines [CONTRIBUTING.md:150](), which states: "One item per PR - Submit one skill/resource per pull request (unless they're closely related)".

**Rationale:** Single-item PRs enable:
- Independent review and approval/rejection decisions.
- Easier rollback if issues are discovered post-merge.
- Clearer git history with atomic changes.
- Parallel contribution review without blocking dependencies.

**Exception:** Multiple items are acceptable when they are "closely related" - for example, adding a skill and its corresponding tutorial, or fixing multiple broken links in the same documentation section.

### PR Structure Requirements

```mermaid
flowchart TB
    subgraph "PR Submission Flow"
        Search["Search existing PRs<br/>[CONTRIBUTING.md:149]"]
        Create["Create PR with<br/>single item change"]
        Title["Write descriptive title<br/>[CONTRIBUTING.md:151]"]
        Description["Add clear description<br/>[CONTRIBUTING.md:152]"]
        TestLinks["Test all links<br/>[CONTRIBUTING.md:153]"]
        MatchFormat["Follow existing format<br/>[CONTRIBUTING.md:154]"]
    end
    
    subgraph "File Modifications"
        READMEmod["README.md modifications"]
        SkillTable["Individual Skills table<br/>[CONTRIBUTING.md:77-79]"]
        CategorySection["Category section<br/>[CONTRIBUTING.md:133-145]"]
    end
    
    subgraph "Validation Gates"
        DuplicateCheck{"Duplicate<br/>exists?"}
        FormatCheck{"Format<br/>matches?"}
        LinkCheck{"All links<br/>work?"}
        AI_Check{"AI Generated?<br/>[CONTRIBUTING.md:110-117]"}
    end
    
    Search --> DuplicateCheck
    DuplicateCheck -->|No| Create
    DuplicateCheck -->|Yes| Stop["Do not submit"]
    
    Create --> Title
    Title --> Description
    Description --> TestLinks
    TestLinks --> LinkCheck
    LinkCheck -->|Yes| AI_Check
    AI_Check -->|No| MatchFormat
    AI_Check -->|Yes| AutoClose["PR Closed<br/>[CONTRIBUTING.md:116]"]
    
    LinkCheck -->|No| FixLinks["Fix broken links"]
    FixLinks --> TestLinks
    
    MatchFormat --> FormatCheck
    FormatCheck -->|Yes| Submit["Submit PR"]
    FormatCheck -->|No| AdjustFormat["Adjust formatting"]
    AdjustFormat --> MatchFormat
    
    Create --> READMEmod
    READMEmod --> SkillTable
    READMEmod --> CategorySection
    
    SkillTable --> FormatCheck
    CategorySection --> FormatCheck
```

**Diagram: PR Submission Flow and Validation Gates**

This diagram maps the technical PR submission process from [CONTRIBUTING.md:147-155](), showing how each requirement acts as a validation gate, including the specific check for AI-assisted submissions [CONTRIBUTING.md:110-117]().

**Sources:** [CONTRIBUTING.md:110-117](), [CONTRIBUTING.md:147-155]()

---

## PR Title Conventions

PR titles serve as the primary identifier in the repository's git history and must follow specific naming patterns to enable efficient searching and automated processing.

### Title Format Patterns

The acceptable title formats are defined in [CONTRIBUTING.md:156-163]() with explicit examples:

| Pattern Type | Format | Example from Source |
|--------------|--------|---------------------|
| Skill Addition | `Add [skill name] skill` | `Add custom SQL query skill` [CONTRIBUTING.md:158]() |
| Resource Addition | `Add [resource type]: [title]` | `Add tutorial: Building your first Claude Skill` [CONTRIBUTING.md:159]() |
| Fix/Correction | `Fix [problem] in [location] section` | `Fix broken link in Documentation section` [CONTRIBUTING.md:160]() |

### Rejected Title Patterns

The following patterns are explicitly rejected in [CONTRIBUTING.md:161-162]():

| Anti-pattern | Example | Reason |
|--------------|---------|--------|
| Vague action | `Update README` | Too vague [CONTRIBUTING.md:161]() |
| Non-specific | `Add stuff` | Not descriptive [CONTRIBUTING.md:162]() |

### Title Construction Rules

```mermaid
flowchart LR
    subgraph "Title Components"
        Action["Action Verb<br/>(Add/Fix/Update/Improve)"]
        ContentType["Content Type<br/>(skill/tutorial/article/link)"]
        SpecificName["Specific Name<br/>(actual item identifier)"]
    end
    
    subgraph "Construction Pattern"
        Template["[Action] [ContentType]: [SpecificName]"]
    end
    
    subgraph "Examples from CONTRIBUTING.md"
        Good1["Add custom SQL query skill"]
        Good2["Add tutorial: Building your first Claude Skill"]
        Good3["Fix broken link in Documentation section"]
    end
    
    Action --> Template
    ContentType --> Template
    SpecificName --> Template
    
    Template --> Good1
    Template --> Good2
    Template --> Good3
```

**Diagram: PR Title Construction Pattern**

**Sources:** [CONTRIBUTING.md:156-163]()

---

## PR Description Requirements

The PR description field must explain what is being added and why it provides value to the repository. This requirement appears in [CONTRIBUTING.md:152](): "Description - Explain what you're adding and why it's valuable".

### Required Description Components

| Component | Requirement | Location in CONTRIBUTING.md |
|-----------|-------------|----------------------------|
| **What** | Identify the exact item being added/modified | Line 152 |
| **Why** | Explain value proposition to community | Line 152 |
| **Category** | State which section of README.md is affected | Line 133-145 |
| **Testing** | Confirm links have been validated | Line 153 |
| **AI Acknowledgment** | Acknowledge the PR was not AI-generated | Line 110-117 |

### Description Template for Skills

When submitting a skill, the description should incorporate requirements from [CONTRIBUTING.md:81-96]():

```markdown
## What
Adding [skill name] to [Community Skills / Individual Skills table].

## Why
This skill provides [specific functionality] for [use case].

## Details
- Repository: [URL]
- Description: [1-2 sentences]
- Prerequisites: [any dependencies or requirements]
- License: [license type if applicable]
- Documentation: [link to README or SKILL.md]

## Social Proof
- GitHub Stars: [Count - must be >= 10]

## Acknowledgment
- [ ] I acknowledge that this PR was not explicitly generated or submitted with AI-assistance [CONTRIBUTING.md:112].

## Testing
- [ ] Skill has been locally tested and is functional
- [ ] All links validated and working
- [ ] Follows format in [CONTRIBUTING.md:64-67]
```

**Sources:** [CONTRIBUTING.md:81-96](), [CONTRIBUTING.md:101-109](), [CONTRIBUTING.md:110-117](), [CONTRIBUTING.md:152]()

---

## Pre-Submission Validation Checklist

Before submitting a PR, contributors must validate several technical requirements. These checks prevent common rejection reasons and reduce maintainer review burden.

### Link Validation Requirements

[CONTRIBUTING.md:153]() mandates: "Test links - Ensure all links work before submitting". This applies to:

1. **Skill repository links** - Must resolve to valid GitHub/Git repository.
2. **Documentation links** - Must point to accessible README or SKILL.md [CONTRIBUTING.md:93]().
3. **Resource URLs** - Must be direct links [CONTRIBUTING.md:129]().
4. **Verification** - Verify all links work correctly [CONTRIBUTING.md:131]().

### Format Matching Requirements

[CONTRIBUTING.md:154]() requires: "Follow the format - Match the existing style and structure". This means:

```mermaid
flowchart TB
    subgraph "Format Reference Sources"
        ContribFormat["Format specification<br/>[CONTRIBUTING.md:64-67]"]
        ExistingTable["Individual Skills table<br/>[CONTRIBUTING.md:77-79]"]
    end
    
    subgraph "Format Elements to Match"
        MarkdownSyntax["Markdown list syntax<br/>- **[Name](link)** - Description"]
        TableStructure["Table row structure<br/>(Standard Markdown Table)"]
        DescLength["Description length<br/>(1-2 sentences)"]
    end
    
    subgraph "Validation Checks"
        SyntaxCheck{"Markdown<br/>valid?"}
        LengthCheck{"Description<br/>appropriate?"}
        StyleCheck{"Matches<br/>existing?"}
    end
    
    ContribFormat --> MarkdownSyntax
    ExistingTable --> TableStructure
    
    MarkdownSyntax --> SyntaxCheck
    TableStructure --> SyntaxCheck
    DescLength --> LengthCheck
    
    SyntaxCheck -->|Yes| LengthCheck
    SyntaxCheck -->|No| Reject["Fix syntax errors"]
    LengthCheck -->|Yes| StyleCheck
    LengthCheck -->|No| Reject2["Adjust description length"]
    StyleCheck -->|Yes| Approve["Ready for submission"]
```

**Diagram: Format Validation Process**

**Sources:** [CONTRIBUTING.md:60-80](), [CONTRIBUTING.md:154]()

---

## Common Rejection Reasons

Understanding why PRs are rejected helps contributors avoid these issues during initial submission.

### Technical Rejection Reasons

| Rejection Reason | Requirement Not Met | Prevention |
|------------------|---------------------|------------|
| **Duplicate Submission** | "Search existing PRs" | Search open/closed PRs [CONTRIBUTING.md:149](). |
| **Multi-item PR** | "One item per PR" | Create separate PRs [CONTRIBUTING.md:150](). |
| **Broken Links** | "Test links" | Verify URLs resolve to 200 OK [CONTRIBUTING.md:153](). |
| **AI Generated** | "PR not explicitly generated with AI" | Submit manually; acknowledge policy [CONTRIBUTING.md:112](). |
| **Low Social Proof** | "Basic 10 stars" | Wait for community adoption before listing [CONTRIBUTING.md:108](). |
| **SaaS Wrapper** | "No SaaS Wrappers" | Ensure skill functions without specific paid API [CONTRIBUTING.md:56](). |

### Skill-Specific Rejection Reasons

For skill submissions, additional rejection criteria apply from [CONTRIBUTING.md:81-99]():

- **Trivial Functionality:** Skills "whipped up with a session or two with Claude Code" are generally rejected [CONTRIBUTING.md:97]().
- **Narrow Focus:** Skills that are not generalizable to a wide audience [CONTRIBUTING.md:105]().
- **Single File:** Skills consisting of only a `SKILL.md` without supporting scripts or resources [CONTRIBUTING.md:99]().

**Sources:** [CONTRIBUTING.md:52-59](), [CONTRIBUTING.md:97-109](), [CONTRIBUTING.md:110-123](), [CONTRIBUTING.md:147-163]()

---

## PR Submission Process Map

This diagram maps the complete PR submission process, bridging the natural language guidelines in `CONTRIBUTING.md` to the actual repository operations:

```mermaid
flowchart TB
    subgraph "Initial Research"
        ReadContrib["Read CONTRIBUTING.md<br/>Guidelines & Standards"]
        SearchPRs["Search existing PRs<br/>[CONTRIBUTING.md:149]"]
        CheckStars["Verify Social Proof<br/>(10+ Stars) [CONTRIBUTING.md:108]"]
    end
    
    subgraph "File Modifications"
        ForkRepo["Fork repository<br/>[CONTRIBUTING.md:10]"]
        CreateBranch["Create branch<br/>[CONTRIBUTING.md:11]"]
        
        ModifyREADME["Modify README.md<br/>[CONTRIBUTING.md:12]"]
        
        AddToTable["Add row to Skill table<br/>[CONTRIBUTING.md:79]"]
        AddToList["Add to category list<br/>[CONTRIBUTING.md:65]"]
    end
    
    subgraph "Pre-Submission Validation"
        TestLinksLocal["Test all links<br/>[CONTRIBUTING.md:153]"]
        CheckFormat["Match existing style<br/>[CONTRIBUTING.md:154]"]
        CheckAI["Ensure manual submission<br/>[CONTRIBUTING.md:112]"]
        WritePRTitle["Write descriptive title<br/>[CONTRIBUTING.md:151]"]
    end
    
    subgraph "Submission"
        CreatePR["Submit Pull Request<br/>[CONTRIBUTING.md:13]"]
        AcknowledgeAI["Acknowledge AI Policy<br/>[CONTRIBUTING.md:116]"]
    end
    
    ReadContrib --> SearchPRs
    SearchPRs --> CheckStars
    CheckStars --> ForkRepo
    
    ForkRepo --> CreateBranch
    CreateBranch --> ModifyREADME
    
    ModifyREADME --> AddToTable
    ModifyREADME --> AddToList
    
    AddToTable --> TestLinksLocal
    AddToList --> TestLinksLocal
    
    TestLinksLocal --> CheckFormat
    CheckFormat --> CheckAI
    CheckAI --> WritePRTitle
    
    WritePRTitle --> CreatePR
    CreatePR --> AcknowledgeAI
```

**Diagram: Complete PR Submission Process with Code Pointers**

**Sources:** [CONTRIBUTING.md:8-13](), [CONTRIBUTING.md:101-117](), [CONTRIBUTING.md:147-155]()

---

# Page: Code of Conduct

# Code of Conduct

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



## Purpose and Scope

This document defines the behavioral expectations for all participants contributing to the Awesome Claude Skills repository. The Code of Conduct establishes principles that govern interactions during pull requests, issue discussions, and community engagement.

For technical contribution requirements, see [Quality Standards and Requirements](#8.3). For the overall contribution process, see [Contribution Workflow](#8.1) and [Pull Request Guidelines](#8.4).

**Sources:** [CONTRIBUTING.md:164-172]()

---

## The Four Core Principles

The Code of Conduct is defined in [CONTRIBUTING.md:164-172]() and consists of four behavioral principles that all contributors agree to by participating:

| Principle | Definition | Application |
|-----------|------------|-------------|
| **Be respectful and inclusive** | Acknowledge diverse perspectives and backgrounds | All comments, reviews, and discussions |
| **Provide constructive feedback** | Focus on improving contributions rather than criticism | Pull request reviews, issue discussions |
| **Focus on what is best for the community** | Prioritize collective benefit over individual preferences | Decision-making, curation choices |
| **Show empathy towards other community members** | Consider the human impact of your words and actions | All interactions |

The agreement mechanism is implicit: "By contributing, you agree to:" ([CONTRIBUTING.md:166]()). This creates a social contract without explicit enforcement mechanisms.

**Sources:** [CONTRIBUTING.md:164-172]()

---

## Behavioral Governance Architecture

```mermaid
graph TB
    subgraph "Code_of_Conduct_Framework"
        CoC["CONTRIBUTING.md:164-172<br/>Code of Conduct Section"]
        
        P1["Principle 1:<br/>Be respectful and inclusive"]
        P2["Principle 2:<br/>Provide constructive feedback"]
        P3["Principle 3:<br/>Focus on community benefit"]
        P4["Principle 4:<br/>Show empathy"]
        
        CoC --> P1
        CoC --> P2
        CoC --> P3
        CoC --> P4
    end
    
    subgraph "Contribution_Activities"
        Fork["Fork repository<br/>CONTRIBUTING.md:10"]
        Branch["Create branch<br/>CONTRIBUTING.md:11"]
        Changes["Make changes<br/>CONTRIBUTING.md:12"]
        PR["Submit pull request<br/>CONTRIBUTING.md:13"]
        Review["Maintainer review<br/>CONTRIBUTING.md:147-163"]
    end
    
    subgraph "Governed_Interactions"
        PRTitle["PR title and description<br/>CONTRIBUTING.md:151-154"]
        PRDescription["PR description explaining value<br/>CONTRIBUTING.md:154"]
        Feedback["Review feedback<br/>constructive guidance"]
        Discussion["Issue discussions<br/>Questions section CONTRIBUTING.md:173-179"]
        Disagreement["Handling disagreements<br/>community focus"]
    end
    
    P1 --> PRTitle
    P1 --> Discussion
    P1 --> Disagreement
    
    P2 --> Feedback
    P2 --> Review
    
    P3 --> Disagreement
    P3 --> Review
    
    P4 --> Feedback
    P4 --> Discussion
    
    Fork --> PR
    Branch --> PR
    Changes --> PR
    PR --> Review
    
    Review --> Feedback
    PR --> PRDescription
    PRDescription --> Review
```

This diagram maps the four principles defined in [CONTRIBUTING.md:168-171]() to specific activities in the contribution workflow. The Code of Conduct governs the quality of human interactions, while technical quality standards ([CONTRIBUTING.md:42-59]()) and submission requirements ([CONTRIBUTING.md:81-123]()) govern the technical aspects of contributions.

**Key architectural insight:** The Code of Conduct operates as a **behavioral layer** that sits above the technical workflow. It establishes expectations through a social contract ("By contributing, you agree to:" at [CONTRIBUTING.md:166]()).

**Sources:** [CONTRIBUTING.md:164-172](), [CONTRIBUTING.md:10-13](), [CONTRIBUTING.md:147-163]()

---

## Application in Pull Request Review Process

The Code of Conduct principles most directly apply during pull request review, where maintainers and contributors engage in evaluative discussion. This is particularly relevant given the strict filters for "SaaS Wrappers" ([CONTRIBUTING.md:56]()) and the "Social Proof" requirement ([CONTRIBUTING.md:101-109]()).

```mermaid
flowchart TD
    PRSubmit["PR Submitted<br/>CONTRIBUTING.md:13"]
    
    InitialReview["Maintainer Initial Review"]
    
    CheckTech{{"Technical Standards<br/>CONTRIBUTING.md:42-59"}}
    CheckValue{{"Value Assessment<br/>CONTRIBUTING.md:90-97"}}
    CheckProof{{"Social Proof<br/>CONTRIBUTING.md:101-109"}}
    
    ConstructiveFeedback["Provide constructive feedback<br/>Principle 2, CONTRIBUTING.md:169"]
    
    FeedbackRespect["Respectful language<br/>Principle 1, CONTRIBUTING.md:168"]
    FeedbackEmpathy["Empathetic tone<br/>Principle 4, CONTRIBUTING.md:171"]
    
    ContribResponse["Contributor responds<br/>to feedback"]
    
    ResponseRespect["Respectful engagement<br/>Principle 1"]
    ResponseCommunity["Community-focused revision<br/>Principle 3, CONTRIBUTING.md:170"]
    
    Iterate["Iterative refinement"]
    
    Merge["Merge decision"]
    
    CommunityFocus["Focus on community benefit<br/>Principle 3"]
    
    PRSubmit --> InitialReview
    InitialReview --> CheckTech
    InitialReview --> CheckValue
    InitialReview --> CheckProof
    
    CheckTech --> ConstructiveFeedback
    CheckValue --> ConstructiveFeedback
    CheckProof --> ConstructiveFeedback
    
    ConstructiveFeedback --> FeedbackRespect
    ConstructiveFeedback --> FeedbackEmpathy
    
    FeedbackRespect --> ContribResponse
    FeedbackEmpathy --> ContribResponse
    
    ContribResponse --> ResponseRespect
    ContribResponse --> ResponseCommunity
    
    ResponseRespect --> Iterate
    ResponseCommunity --> Iterate
    
    Iterate --> Merge
    
    Merge --> CommunityFocus
```

**Interaction patterns:**

| Scenario | Without CoC | With CoC Principle |
|----------|-------------|-------------------|
| Rejecting low-quality skill | "This skill is useless" | "This doesn't meet our value-add requirement ([CONTRIBUTING.md:97]()). Trivial functionalities are generally not accepted." (Principle 2: Constructive) |
| Requesting changes | "Fix this broken link" | "The link in your PR returns 404. Could you verify the URL as per [CONTRIBUTING.md:153]()?" (Principle 4: Empathy) |
| SaaS Wrapper rejection | "Go away with your SaaS" | "As per [CONTRIBUTING.md:56](), we don't accept 'SaaS Wrappers' to maintain standalone value for the community." (Principle 3: Community focus) |
| Formatting issues | "Read the guidelines" | "The format should match the pattern in [CONTRIBUTING.md:65]()." (Principle 2: Constructive) |

**Sources:** [CONTRIBUTING.md:164-172](), [CONTRIBUTING.md:147-163](), [CONTRIBUTING.md:56](), [CONTRIBUTING.md:97]()

---

## Code of Conduct Scope Boundaries

```mermaid
graph TB
    subgraph "Within_CoC_Scope"
        PRComments["Pull request comments"]
        IssueDiscuss["Issue discussions<br/>CONTRIBUTING.md:177-178"]
        PRReview["PR review feedback<br/>CONTRIBUTING.md:147-163"]
        Questions["Questions and answers<br/>CONTRIBUTING.md:173-179"]
        DescriptText["PR descriptions<br/>CONTRIBUTING.md:154"]
    end
    
    subgraph "Outside_CoC_Scope"
        SkillContent["Skill instructions content<br/>in SKILL.md files"]
        TechSpecs["Quality standards<br/>CONTRIBUTING.md:42-59"]
        SaaSFilter["SaaS Wrapper policies<br/>CONTRIBUTING.md:118-123"]
        FormatRules["Formatting rules<br/>CONTRIBUTING.md:60-80"]
        SocialProof["Social proof (10 stars)<br/>CONTRIBUTING.md:101-109"]
    end
    
    subgraph "Implicit_Enforcement"
        NoExplicit["No explicit enforcement<br/>mechanism in CONTRIBUTING.md"]
        SocialContract["Social contract model<br/>'By contributing, you agree'<br/>CONTRIBUTING.md:166"]
        CommunityMod["Community moderation<br/>via maintainer discretion"]
    end
    
    PRComments -.governed by.-> SocialContract
    IssueDiscuss -.governed by.-> SocialContract
    PRReview -.governed by.-> SocialContract
    Questions -.governed by.-> SocialContract
    
    SocialContract --> CommunityMod
    NoExplicit --> SocialContract
```

The Code of Conduct applies exclusively to **interpersonal interactions** during contribution activities. It does not govern:

- **Technical content quality** - covered by [CONTRIBUTING.md:42-59]()
- **Formatting standards** - covered by [CONTRIBUTING.md:60-80]()
- **Skill functionality and value** - covered by [CONTRIBUTING.md:81-100]()
- **Social proof requirements** - covered by [CONTRIBUTING.md:101-109]()

**Enforcement note:** While the CoC principles are general, the repository does have explicit automated enforcement for specific technical violations. For example, PRs for skills with fewer than 10 stars will be closed automatically ([CONTRIBUTING.md:108]()), and AI-automated submissions may be closed without comment ([CONTRIBUTING.md:116]()).

**Sources:** [CONTRIBUTING.md:164-172](), [CONTRIBUTING.md:42-123](), [CONTRIBUTING.md:173-179]()

---

## Relationship to Other Contribution Guidelines

| Document Section | Governs | Relationship to CoC |
|------------------|---------|---------------------|
| [CONTRIBUTING.md:42-59]() | Quality standards (value, non-promotional) | Technical complement - CoC governs *how* you discuss quality |
| [CONTRIBUTING.md:81-100]() | Skill submission requirements | Technical requirements - CoC governs *how* you give feedback on submissions |
| [CONTRIBUTING.md:101-109]() | Social Proof | Threshold requirement - CoC governs the tone of the rejection |
| [CONTRIBUTING.md:147-163]() | Pull request process | Process mechanics - CoC governs *how* you interact during the process |
| [CONTRIBUTING.md:118-123]() | SaaS Submissions | Policy boundary - CoC ensures rejection is handled respectfully |

The Code of Conduct operates as a **behavioral overlay** across all contribution guidelines. It doesn't replace technical requirements but establishes the manner in which technical requirements are communicated.

**Example integration:**
```markdown
# Without CoC awareness
PR comment: "This is just a SaaS wrapper. Closed."

# With CoC principles applied
PR comment: "Thank you for the submission. However, this appears to be a 
SaaS wrapper as defined in CONTRIBUTING.md:56. To focus on community 
benefit (Principle 3), we prioritize skills with standalone value. 
Please let us know if there is a version that doesn't require a 
paid subscription."

# Demonstrates:
- Principle 2: Constructive (explains why)
- Principle 4: Empathy (thanks the contributor)
- Principle 3: Community focus (explains the rationale)
```

**Sources:** [CONTRIBUTING.md:164-172](), [CONTRIBUTING.md:42-163]()

---

## Questions and Community Support

For questions about behavioral expectations or the contribution process:

| Question Type | Resource | Location |
|---------------|----------|----------|
| "Is this behavior acceptable?" | Code of Conduct principles | [CONTRIBUTING.md:168-171]() |
| "How should I phrase feedback?" | PR Guidelines and CoC | [CONTRIBUTING.md:147-163](), [CONTRIBUTING.md:164-172]() |
| "General contribution questions" | Questions section | [CONTRIBUTING.md:173-179]() |
| "Report a CoC violation" | *(Not explicitly documented)* | Open an issue ([CONTRIBUTING.md:177]()) |

The repository references the [Awesome list guidelines](https://github.com/sindresorhus/awesome/blob/main/contributing.md) at [CONTRIBUTING.md:179]() as additional context.

**Sources:** [CONTRIBUTING.md:173-179](), [CONTRIBUTING.md:164-172]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This page provides technical reference documentation for Claude Skills file formats, API endpoints, CLI commands, and repository configuration. It serves as a high-level entry point for developers implementing, deploying, or maintaining Claude Skills.

For details on the formal file specification, see [SKILL.md Specification](#9.1).
For details on API integration, see [Skills API Documentation](#9.2).
For details on CLI usage, see [Claude Code CLI Commands](#9.3).
For details on environment setup, see [Repository Configuration](#9.4).

---

## SKILL.md File Specification

The `SKILL.md` file is the core definition file for every Claude Skill. It uses YAML frontmatter for metadata and Markdown for instructions.

### File Structure

```
skill-name/
├── SKILL.md              # Required: Skill definition [README.md:151-152]()
├── scripts/              # Optional: Executable code [README.md:154-155]()
│   ├── helper.py
│   └── processor.js
└── resources/            # Optional: Supporting files [README.md:157-158]()
    ├── template.json
    └── data.csv
```

### Metadata and Discovery

Skills employ a **progressive disclosure architecture** to remain token-efficient [README.md:21-27]().

**Mermaid Diagram: Skill Discovery and Loading Flow**

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserIntent["User Request: 'Create a PDF report'"]
        ClaudeReasoning["Claude evaluates intent"]
    end

    subgraph "Code Entity Space"
        Discovery["Metadata Loading (~100 tokens)"]
        Frontmatter["YAML Frontmatter in SKILL.md"]
        FullLoad["Full Instruction Loading (<5k tokens)"]
        Exec["Script Execution from scripts/"]
    end

    UserIntent --> ClaudeReasoning
    ClaudeReasoning --> Discovery
    Discovery -.->|"Scans"| Frontmatter
    Frontmatter -->|"Match Found"| FullLoad
    FullLoad -->|"Calls"| Exec
```

**Sources:** [README.md:15-27](), [README.md:151-158]()

---

## Skills API Reference

The Skills API provides programmatic access to skill management via HTTP endpoints.

### Base Endpoint

```
POST /v1/skills
```

**Authentication:** API requests require an Anthropic API key [README.md:52-57]().

```python
import anthropic

client = anthropic.Client(api_key="your-api-key")
# See API docs for full implementation details [README.md:55-57]()
```

**Mermaid Diagram: API Integration Architecture**

```mermaid
sequenceDiagram
    participant App as "Python Client Application"
    participant SDK as "anthropic.Client"
    participant API as "/v1/skills Endpoint"
    participant SkillSys as "Claude Skill System"

    App->>SDK: Initialize(api_key)
    App->>API: POST Request (Skill Data)
    API->>SkillSys: Register Skill
    SkillSys-->>API: Confirmation
    API-->>App: JSON Response
```

**Sources:** [README.md:48-57]()

---

## Claude Code CLI Commands

The Claude Code CLI provides a command-line interface for skill management using `/plugin` commands [README.md:38-46]().

### Command Reference

| Command | Purpose | Example |
|---------|---------|---------|
| `/plugin marketplace add` | Install from remote marketplace | `/plugin marketplace add anthropics/skills` [README.md:42]() |
| `/plugin add` | Install from local directory | `/plugin add ./my-skill` [README.md:45]() |

**Sources:** [README.md:40-46]()

---

## Repository Configuration

### .gitignore Patterns

Claude Skills repositories should exclude certain files from version control to prevent leaking session state or local metadata [.gitignore:1-4]().

| Pattern | Purpose |
|---------|---------|
| `.claude/` | Claude workspace metadata and local state [.gitignore:3]() |
| `CLAUDE.md` | Conversation context and workspace instructions [.gitignore:4]() |

**Sources:** [.gitignore:1-4]()

---

## Token Usage Specifications

Understanding token consumption is critical for efficient skill design.

| Component | Token Budget | Phase |
|-----------|--------------|-------|
| Frontmatter Metadata | ~100 tokens | **Discovery**: Claude scans matches [README.md:23]() |
| Full Instructions | <5,000 tokens | **Loading**: Loaded only when relevant [README.md:24]() |
| Bundled Resources | Variable | **Execution**: Loaded only as needed [README.md:25]() |

**Sources:** [README.md:19-27]()

---

# Page: SKILL.md Specification

# SKILL.md Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides the formal specification for the `SKILL.md` file format, which defines the structure and metadata for Claude Skills. The `SKILL.md` file serves as the primary interface between skill authors and the Claude execution environment, containing both discovery metadata (YAML frontmatter) and execution instructions (Markdown body). 

Claude Skills are specialized folders containing these instructions, scripts, and resources that Claude dynamically discovers and loads when relevant to tasks [README.md:15-17](). The `SKILL.md` file is the entry point for this **progressive disclosure architecture** [README.md:21-27]().

**Sources:** [README.md:15-17](), [README.md:21-27]()

## File Structure Overview

The `SKILL.md` file consists of two distinct sections: YAML frontmatter for metadata and discovery, followed by Markdown-formatted instructions for execution.

### SKILL.md Processing Flow
```mermaid
graph TB
    SKILLFile["SKILL.md"]
    
    subgraph "Discovery Phase (~100 tokens)"
        Frontmatter["YAML Frontmatter"]
        NameField["name: string"]
        DescField["description: string"]
        
        Frontmatter --> NameField
        Frontmatter --> DescField
    end
    
    subgraph "Execution Phase (loaded on-demand)"
        MarkdownBody["Markdown Body"]
        Instructions["## Usage\n## Examples\n## etc."]
        
        MarkdownBody --> Instructions
    end
    
    SKILLFile --> Frontmatter
    SKILLFile --> MarkdownBody
    
    subgraph "Claude Internal Logic"
        Scanner["Metadata Scanner"]
        RelevanceCheck["Relevance Evaluation"]
        FullLoader["Full Content Loader"]
        
        Frontmatter --> Scanner
        Scanner --> RelevanceCheck
        RelevanceCheck -->|"if match found"| FullLoader
        FullLoader --> MarkdownBody
    end
```

**Sources:** [README.md:21-27](), [README.md:15-17]()

## YAML Frontmatter Specification

### Required Fields

The frontmatter must be delimited by triple-dash markers (`---`) and contain two required fields:

| Field | Type | Description | Constraints |
|-------|------|-------------|-------------|
| `name` | string | Unique identifier for the skill | Lowercase, often kebab-case |
| `description` | string | Brief description for skill discovery | Optimized for token efficiency |

### Format Rules

```yaml
---
name: skill-name-here
description: Brief description for skill discovery
---
```

**Key specifications:**
- The opening `---` must be the first line of the file.
- The closing `---` must appear on its own line.
- Field names are case-sensitive.
- **Token efficiency:** Metadata loading typically consumes ~100 tokens [README.md:23](). This allows Claude to scan available Skills to identify relevant matches without overwhelming the context window [README.md:23-27]().

**Sources:** [README.md:23-27]()

### Discovery Optimization

The `description` field is critical for skill discovery. Claude uses this field to determine skill relevance before loading full content.

### Natural Language to Discovery Mapping
```mermaid
flowchart LR
    TaskRequest["User: 'Create a PDF from this'"]
    
    subgraph "Natural Language Space"
        UserIntent["Intent: PDF Generation"]
    end
    
    subgraph "Code Entity Space (Discovery)"
        Scan["Claude scans metadata"]
        Match["Match: 'pdf' skill"]
        DescField["description: 'Comprehensive PDF manipulation toolkit...'"]
    end
    
    subgraph "Execution Space"
        LoadFull["Load full SKILL.md (<5k tokens)"]
        RunScript["Execute scripts/ if needed"]
    end
    
    TaskRequest --> UserIntent
    UserIntent --> Scan
    Scan --> Match
    Match --> DescField
    DescField --> LoadFull
    LoadFull --> RunScript
```

**Best practices for descriptions:**
- Focus on the skill's primary purpose and use case.
- Include key capability keywords relevant to discovery (e.g., "Excel", "React", "PDF").
- Avoid verbose explanations in the frontmatter; save details for the markdown body.

**Sources:** [README.md:23-27](), [README.md:65-68]()

## Markdown Body Specification

### Structure and Sections

The markdown body follows the frontmatter and contains the full skill instructions. These are loaded only when Claude determines the Skill applies [README.md:24]().

**Common sections:**
- `# [Skill Name]` - Title of the skill.
- `## Usage` - Specific instructions on how Claude should use the skill's tools or scripts.
- `## Examples` - Concrete examples demonstrating the skill in action.

### Content Guidelines

The markdown body is written as if instructing a human collaborator or providing a detailed system prompt extension.

**Key specifications:**
- Instructions should be clear, actionable, and specific.
- Use standard Markdown formatting (headings, lists, code blocks).
- **Resource Reference:** Reference files in the `scripts/` or `resources/` directories using relative paths [README.md:17]().

**Sources:** [README.md:17](), [README.md:24-25]()

### Script and Resource References

Skills often bundle executable code or static data. These should be stored in specific subdirectories:
- `scripts/`: Executable code (Python, JS, etc.) that Claude can run [README.md:17]().
- `resources/`: Data files, templates, or assets [README.md:17]().

### Code Entity Association Diagram
```mermaid
graph TB
    subgraph "Skill Directory Structure"
        SKILLMD["SKILL.md"]
        SCRIPTS["scripts/"]
        RESOURCES["resources/"]
    end

    subgraph "SKILL.md Markdown Content"
        INST["'Run scripts/process.py'"]
        DATA["'Load resources/config.json'"]
    end

    subgraph "File System Entities"
        PY_FILE["process.py"]
        JSON_FILE["config.json"]
    end

    SKILLMD -- "References" --> INST
    SKILLMD -- "References" --> DATA
    INST -- "Calls" --> PY_FILE
    DATA -- "Accesses" --> JSON_FILE
    SCRIPTS -- "Contains" --> PY_FILE
    RESOURCES -- "Contains" --> JSON_FILE
```

**Sources:** [README.md:17](), [README.md:25]()

## Complete Example Breakdown

A standard `SKILL.md` file (based on official patterns like `docx` or `pdf`) follows this layout:

```markdown
---
name: docx-manager
description: Create, edit, and analyze Word documents with formatting preservation.
---

# Word Document Management

Use this skill to handle .docx files.

## Usage
When asked to create a document, use the scripts/create_doc.py script.
Ensure you preserve headers and footers as defined in resources/brand_template.docx.

## Examples
User: "Create a summary of this meeting in Word."
Claude: [Identifies docx-manager] -> [Loads instructions] -> [Runs scripts/create_doc.py]
```

**Sources:** [README.md:65-68](), [README.md:17]()

## Token Usage Patterns

The `SKILL.md` format is designed for **Progressive Disclosure**:

| Phase | Content Loaded | Token Budget | Purpose |
|-------|---------------|--------------|---------|
| **1. Metadata** | YAML Frontmatter | ~100 tokens | Identify matches [README.md:23]() |
| **2. Instructions** | Markdown Body | < 5,000 tokens | Detailed task logic [README.md:24]() |
| **3. Resources** | External Files | On-demand | Code execution/Data access [README.md:25]() |

This design allows multiple Skills to remain available without overwhelming Claude's context window [README.md:27]().

**Sources:** [README.md:21-27]()

---

# Page: Skills API Documentation

# Skills API Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides technical reference for the Claude Skills API (`/v1/skills` endpoint), which enables programmatic installation, management, and querying of Skills through the Claude API. This API allows developers to integrate Skills into custom agents, automation workflows, and enterprise applications.

For information about installing Skills through the web interface or CLI, see [Installation Methods](2.1). For details on the structure of Skills themselves, see [Skill Structure](3.1). For the SKILL.md file format specification, see [SKILL.md Specification](9.1).

**Sources:** [README.md:48-58]()

---

## API Overview

The Skills API follows RESTful conventions and integrates with the standard Anthropic API authentication and client libraries. All Skills API operations use the base path `/v1/skills` and require a valid API key with appropriate permissions.

### API Architecture

```mermaid
graph TB
    subgraph "Client_Application"
        PythonClient["anthropic.Client"]
        CustomApp["Custom_Application"]
    end
    
    subgraph "Anthropic_API_Gateway"
        AuthLayer["Authentication_Layer<br/>API_Key_Validation"]
        RateLimiter["Rate_Limiter"]
        Router["API_Router"]
    end
    
    subgraph "Skills_API_Endpoints"
        SkillsList["/v1/skills<br/>GET - List_skills"]
        SkillsInstall["/v1/skills<br/>POST - Install_skill"]
        SkillsGet["/v1/skills/{skill_id}<br/>GET - Get_skill_details"]
        SkillsUpdate["/v1/skills/{skill_id}<br/>PATCH - Update_skill"]
        SkillsDelete["/v1/skills/{skill_id}<br/>DELETE - Remove_skill"]
    end
    
    subgraph "Skills_Storage"
        SkillRegistry["Skill_Registry<br/>Metadata_database"]
        SkillContent["Skill_Content_Store<br/>SKILL.md + scripts"]
    end
    
    subgraph "Execution_Runtime"
        ClaudeCore["Claude_AI_Core"]
        SkillLoader["Skill_Loader<br/>Frontmatter_scanner"]
        ScriptExecutor["Script_Executor"]
    end
    
    PythonClient -->|"HTTP + API Key"| AuthLayer
    CustomApp -->|"HTTP + API Key"| AuthLayer
    
    AuthLayer --> RateLimiter
    RateLimiter --> Router
    
    Router --> SkillsList
    Router --> SkillsInstall
    Router --> SkillsGet
    Router --> SkillsUpdate
    Router --> Router
    
    SkillsList --> SkillRegistry
    SkillsInstall --> SkillRegistry
    SkillsInstall --> SkillContent
    SkillsGet --> SkillRegistry
    SkillsGet --> SkillContent
    SkillsUpdate --> SkillRegistry
    SkillsUpdate --> SkillContent
    
    SkillRegistry -.available to.-> SkillLoader
    SkillContent -.loaded by.-> SkillLoader
    SkillLoader --> ClaudeCore
    ScriptExecutor --> ClaudeCore
```

**Sources:** [README.md:48-58]()

---

## Authentication

All Skills API requests require authentication using an Anthropic API key. The API key must have the appropriate permission scopes for installation and query operations.

### Authentication Methods

| Method | Header | Example |
|--------|--------|---------|
| API Key (Recommended) | `x-api-key` | `x-api-key: sk-ant-api03-...` |
| Bearer Token | `Authorization` | `Authorization: Bearer sk-ant-api03-...` |

### Python Client Authentication

```python
import anthropic

# Initialize client with API key
client = anthropic.Client(api_key="sk-ant-api03-...")

# Alternatively, use environment variable
# export ANTHROPIC_API_KEY=sk-ant-api03-...
client = anthropic.Client()
```

**Sources:** [README.md:52-57]()

---

## API Endpoints

### List Skills

Retrieve all Skills currently installed or available to the authenticated account.

**Endpoint:** `GET /v1/skills`

**Query Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `status` | string | No | Filter by status: `installed`, `available`, `all` |
| `source` | string | No | Filter by source: `official`, `community`, `custom` |

**Response Format:**

```json
{
  "skills": [
    {
      "id": "skill_abc123",
      "name": "docx",
      "description": "Create, edit, and analyze Word documents",
      "version": "1.0.0",
      "source": "official",
      "status": "installed"
    }
  ]
}
```

### Request Flow Diagram

```mermaid
sequenceDiagram
    participant Client as "Client_Application"
    participant API as "Skills_API<br/>/v1/skills"
    participant Registry as "Skill_Registry"
    participant Content as "Skill_Content_Store"
    
    Client->>API: GET /v1/skills?status=installed
    API->>API: Validate API key
    API->>Registry: Query installed skills
    Registry-->>API: Return skill metadata
    API->>Content: Fetch frontmatter for each skill
    Content-->>API: Return name, description
    API-->>Client: JSON response with skills array
```

**Sources:** [README.md:21-27](), [README.md:48-50]()

---

### Install Skill

Install a Skill from a repository URL or local path. The API validates the `SKILL.md` format and processes the skill directory structure.

**Endpoint:** `POST /v1/skills`

**Request Body:**

```json
{
  "source": "https://github.com/anthropics/skills/tree/main/skills/docx",
  "type": "git",
  "version": "1.0.0"
}
```

**Response Format:**

```json
{
  "skill": {
    "id": "skill_abc123",
    "name": "docx",
    "status": "installed",
    "installed_at": "2025-10-17T14:32:00Z"
  }
}
```

### Installation Flow Diagram

```mermaid
sequenceDiagram
    participant Client
    participant API as "Skills_API<br/>/v1/skills"
    participant Validator as "Skill_Validator"
    participant Registry as "Skill_Registry"
    participant Store as "Skill_Content_Store"
    participant Git as "Git_Repository"
    
    Client->>API: POST /v1/skills<br/>{source, type, version}
    API->>API: Validate API key & permissions
    
    alt type == git
        API->>Git: Clone repository at version
        Git-->>API: Repository contents
    else type == local
        API->>API: Read local path
    end
    
    API->>Validator: Validate SKILL.md format
    Validator->>Validator: Parse YAML frontmatter
    Validator->>Validator: Check required fields
    
    alt Validation failed
        Validator-->>API: Validation errors
        API-->>Client: 400 error response
    else Validation passed
        Validator-->>API: Skill validated
        API->>Registry: Create skill record
        API->>Store: Store SKILL.md + scripts
        API-->>Client: 200 success with skill_id
    end
```

**Sources:** [README.md:48-50](), [README.md:15-17]()

---

## Python Client Usage

The official `anthropic` Python library provides a high-level interface for Skills API operations.

### Installation

```bash
pip install anthropic
```

### Code-to-Endpoint Mapping

```mermaid
graph LR
    subgraph "Python_Client_Methods"
        ListMethod["client.skills.list()"]
        InstallMethod["client.skills.install()"]
        GetMethod["client.skills.get()"]
    end
    
    subgraph "HTTP_Endpoints"
        ListEndpoint["GET /v1/skills"]
        InstallEndpoint["POST /v1/skills"]
        GetEndpoint["GET /v1/skills/{id}"]
    end
    
    ListMethod --> ListEndpoint
    InstallMethod --> InstallEndpoint
    GetMethod --> GetEndpoint
```

### Example: List and Install Skills

```python
import anthropic

client = anthropic.Client(api_key="your-api-key")

# List all installed skills
response = client.skills.list(status="installed")
for skill in response.skills:
    print(f"Skill: {skill.name}")

# Install a new skill
new_skill = client.skills.install(
    source="https://github.com/anthropics/skills/tree/main/skills/docx",
    type="git"
)
print(f"Installed: {new_skill.skill.name}")
```

**Sources:** [README.md:52-57]()

---

## Integration with Claude Messages API

Skills installed via the Skills API are automatically available to the Claude Messages API. Claude employs a **progressive disclosure architecture** to handle these skills efficiently.

### Skill Discovery Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant MessagesAPI as "/v1/messages API"
    participant Registry as "Skill_Registry"
    participant Loader as "Skill_Loader"
    participant Claude as "Claude_Core"
    
    App->>MessagesAPI: POST /v1/messages<br/>User: "Create a Word document"
    MessagesAPI->>Loader: Metadata Loading (~100 tokens)
    Loader->>Registry: Scan available skills
    Registry-->>Loader: List with frontmatter
    Loader->>Loader: "docx" skill matches task
    Loader->>Registry: Load Full Instructions (<5k tokens)
    Registry-->>Loader: Complete SKILL.md content
    Loader->>Claude: Provide skill instructions + context
    Claude->>Claude: Generate document using skill
    Claude-->>MessagesAPI: Response with document
    MessagesAPI-->>App: Message with result
```

**Sources:** [README.md:21-27](), [README.md:50]()

---

## Security Best Practices

When using the Skills API, adhere to the following security guidelines:

1.  **Vetting**: Always audit the `SKILL.md` and associated scripts before installing a community skill.
2.  **Code Execution**: Be aware that skills can execute arbitrary code in Claude's environment.
3.  **API Keys**: Never hardcode API keys in scripts or commit them to version control.
4.  **Source Trust**: Prefer Official Skills from `anthropics/skills` for production environments.

**Sources:** [README.md:94-97](), [README.md:59-60]()

---

# Page: Claude Code CLI Commands

# Claude Code CLI Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides technical reference documentation for Claude Code CLI commands used to manage skills. These commands are executed within the Claude Code interface to install, configure, and manage skills from various sources.

## Purpose and Scope

This reference documents the `/plugin` command family available in Claude Code for skill management operations. These commands enable:

- Installing skills from marketplace repositories
- Adding skills from local file system paths
- Managing skill sources and configurations
- Discovering available skills in marketplace repositories

The CLI interacts with a **progressive disclosure architecture** [README.md:21-27]() that allows Claude to scan metadata efficiently before loading full instruction sets.

**Sources:** [README.md:19-58](), [README.md:21-27]()

---

## Command Overview

The Claude Code CLI provides skill management through the `/plugin` command with two primary subcommands: `marketplace add` for repository-based installation and `add` for local path-based installation.

### Command Hierarchy and Data Flow

```mermaid
graph TB
    Root["/plugin"]
    
    Marketplace["marketplace"]
    Add["add"]
    
    MarketplaceAdd["marketplace add"]
    MarketplaceRepo["&lt;repository&gt;"]
    
    AddLocal["add"]
    AddPath["&lt;path&gt;"]
    
    Root --> Marketplace
    Root --> Add
    
    Marketplace --> MarketplaceAdd
    MarketplaceAdd --> MarketplaceRepo
    
    Add --> AddLocal
    AddLocal --> AddPath
    
    MarketplaceRepo -.installs from.-> GitRepo["Git Repository<br/>e.g., anthropics/skills"]
    AddPath -.installs from.-> LocalFS["Local File System<br/>e.g., /path/to/skill-directory"]
    
    GitRepo --> SkillDiscovery["Skill Discovery"]
    LocalFS --> SkillDiscovery
    
    SkillDiscovery --> FrontmatterScan["Scan SKILL.md frontmatter<br/>name + description fields"]
    FrontmatterScan --> SkillRegistry["Available Skills Registry"]
```

**Diagram: Claude Code CLI Command Structure**

This diagram shows the command hierarchy and how installation sources (Git repositories vs. local paths) converge at the skill discovery mechanism that scans `SKILL.md` frontmatter.

**Sources:** [README.md:38-46](), [README.md:15-18]()

---

## `/plugin marketplace add`

Installs skills from a Git repository containing one or more skills organized as a marketplace.

### Syntax

```bash
/plugin marketplace add <repository>
```

### Parameters

| Parameter | Type | Description | Required |
|-----------|------|-------------|----------|
| `<repository>` | string | GitHub repository identifier in `owner/repo` format | Yes |

### Repository Format

The repository must contain skill directories, each with a `SKILL.md` file containing YAML frontmatter. The command scans subdirectories for valid skill structures [README.md:17-18]().

### Examples

**Installing Official Anthropic Skills:**

```bash
/plugin marketplace add anthropics/skills
```

This installs skills from the official [anthropics/skills](https://github.com/anthropics/skills) repository [README.md:42](), including:
- **Document skills**: `docx`, `pdf`, `pptx`, `xlsx` [README.md:65-68]()
- **Design skills**: `algorithmic-art`, `canvas-design`, `slack-gif-creator` [README.md:72-74]()
- **Development skills**: `frontend-design`, `web-artifacts-builder`, `mcp-builder`, `webapp-testing` [README.md:78-81]()
- **Communication skills**: `brand-guidelines`, `internal-comms` [README.md:85-86]()
- **Skill creation**: `skill-creator` [README.md:90]()

**Installing Community Collections:**

```bash
/plugin marketplace add obra/superpowers-marketplace
```

This installs the [superpowers](https://github.com/obra/superpowers) collection [README.md:105](), which includes commands like `/brainstorm`, `/write-plan`, and `/execute-plan` [README.md:102]().

**Sources:** [README.md:42](), [README.md:65-90](), [README.md:101-110]()

---

## `/plugin add`

Installs a skill from a local file system path. This is the primary command for custom skill development and testing [README.md:45]().

### Syntax

```bash
/plugin add <path>
```

### Parameters

| Parameter | Type | Description | Required |
|-----------|------|-------------|----------|
| `<path>` | string | Absolute or relative file system path to skill directory | Yes |

### Path Requirements

The target directory must contain:
- `SKILL.md`: The core definition file [README.md:17]().
- `scripts/`: (Optional) Executable code Claude can run [README.md:17]().
- `resources/`: (Optional) Supporting data files [README.md:17]().

### Examples

**Installing from Absolute Path:**

```bash
/plugin add /Users/developer/custom-skills/my-skill
```

**Installing from Relative Path:**

```bash
/plugin add ./local-skills/test-skill
```

**Sources:** [README.md:17-18](), [README.md:45]()

---

## Command Execution and Discovery Flow

### Execution Flow: Marketplace vs. Local

```mermaid
flowchart TB
    subgraph "Natural Language Space"
        UserTask["User Request: 'Create a PDF from this doc'"]
    end

    subgraph "Code Entity Space"
        Registry["Skill Registry (Internal Cache)"]
        Scanner["Discovery Engine"]
        
        subgraph "Skill Filesystem"
            SkillDir["Skill Directory"]
            SkillMD["SKILL.md (YAML Frontmatter)"]
            Scripts["scripts/ (Executables)"]
        end
    end

    UserTask --> Scanner
    Scanner -->|"/plugin marketplace add"| Registry
    Scanner -->|"/plugin add"| Registry
    
    Registry -->|Step 1: Metadata Load| Metadata["~100 Tokens: name/description"]
    Metadata -->|Step 2: Full Load| FullInstr["<5k Tokens: Full SKILL.md"]
    FullInstr -->|Step 3: Resource Load| Scripts
```

**Diagram: From User Task to Code Execution**

This diagram bridges the user's natural language intent to the specific code entities (Registry, SKILL.md, Scripts) managed by the CLI commands.

**Sources:** [README.md:21-27](), [README.md:15-18]()

---

## Discovery and Loading Mechanism

Claude Code uses a **progressive disclosure architecture** to manage context window efficiency [README.md:21]().

1.  **Metadata Scanning (~100 tokens)**: Claude scans the `name` and `description` fields in the YAML frontmatter of all registered skills to identify matches [README.md:23]().
2.  **Instruction Loading (<5k tokens)**: If a match is found, Claude loads the full contents of the `SKILL.md` file [README.md:24]().
3.  **Resource/Script Execution**: Executable scripts in the `scripts/` directory and data in `resources/` are loaded only when explicitly needed by the task [README.md:25]().

**Sources:** [README.md:21-27]()

---

## Comparison of Installation Methods

| Feature | CLI (`/plugin` commands) | Claude.ai Web Interface | Claude API (`/v1/skills`) |
| :--- | :--- | :--- | :--- |
| **Primary Use** | Local development & Git repos | Consumer/Team usage | Programmatic integration |
| **Local Path Support** | Yes (`/plugin add`) | No (Upload only) | No |
| **Marketplace Support**| Yes (`/plugin marketplace add`) | Yes (Browse toggle) | No |
| **Command Syntax** | Bash-like commands | GUI Toggle/Upload | JSON/REST |

**Sources:** [README.md:31-57]()

---

## Summary of Official Marketplace Skills

When using `/plugin marketplace add anthropics/skills`, the following key skills are registered:

| Skill Name | Role | Capability |
| :--- | :--- | :--- |
| `docx` | Document | Create/edit Word docs with formatting [README.md:65]() |
| `pdf` | Document | Extract tables and merge documents [README.md:66]() |
| `pptx` | Document | Automated slide generation [README.md:67]() |
| `xlsx` | Document | Data analysis and visualization [README.md:68]() |
| `web-artifacts-builder` | Dev | Build React/Tailwind/shadcn artifacts [README.md:79]() |
| `skill-creator` | Tooling | Interactive Q&A to build new skills [README.md:90]() |

**Sources:** [README.md:62-91]()

---

# Page: Repository Configuration

# Repository Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)

</details>



## Purpose and Scope

This document covers repository-level configuration for the **awesome-claude-skills** repository. It details how the repository manages its environment through version control patterns, specifically focusing on the exclusion of local Claude-specific files and directories. This configuration ensures that the repository remains a clean curation layer for Claude Skills without leaking local development state or sensitive instructions.

## Overview

The repository utilizes a minimal configuration strategy. The primary configuration file is `.gitignore`, which serves to decouple the shared catalog from local execution environments created by Claude Code or the Claude CLI.

### Repository Configuration Flow
The following diagram illustrates how repository files interact with local Claude environments and the version control system.

```mermaid
graph TB
    subgraph "Repository_Files"
        [README.md] --> ["Main Catalog"]
        [CONTRIBUTING.md] --> ["Guidelines"]
        [GITIGNORE] --> [".gitignore"]
    end
    
    subgraph "Local_Claude_Environment"
        [CLAUDE_DIR] --> [".claude/ (Local Cache)"]
        [CLAUDE_MD] --> ["CLAUDE.md (Local Rules)"]
    end
    
    subgraph "Git_Process"
        [GIT_ADD] --> ["git add ."]
    end

    [GITIGNORE] -- "Defines Exclusions" --> [GIT_ADD]
    [CLAUDE_DIR] -- "Blocked by .gitignore" --> [GIT_ADD]
    [CLAUDE_MD] -- "Blocked by .gitignore" --> [GIT_ADD]
    [README.md] -- "Allowed" --> [GIT_ADD]
    [CONTRIBUTING.md] -- "Allowed" --> [GIT_ADD]
```
**Sources:** [.gitignore:1-4]()

## .gitignore Configuration

The `.gitignore` file contains specific patterns to handle the integration of Claude tools within the development workflow.

### Excluded Patterns
The current configuration explicitly ignores two main entities:
1. `.claude/` [ .gitignore:3-3 ]()
2. `CLAUDE.md` [ .gitignore:4-4 ]()

### Pattern Purposes and Data Flow

| Pattern | Entity Type | Purpose | Implementation Detail |
| :--- | :--- | :--- | :--- |
| `.claude/` | Directory | Local Skill Cache | Prevents committing the `~/.claude` or local `.claude` metadata, discovery indices, and session state. |
| `CLAUDE.md` | File | Project Instructions | Prevents committing the local "Memory Bank" or "Project Rules" file which often contains user-specific context. |

### System Name to Code Entity Mapping
This diagram bridges the conceptual "Claude Environment" to the specific filesystem entities defined in the configuration.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        direction TB
        L1["'The Skill Cache'"]
        L2["'Project Instructions'"]
        L3["'Version Control Rules'"]
    end

    subgraph "Code_Entity_Space"
        direction TB
        E1[".claude/"]
        E2["CLAUDE.md"]
        E3[".gitignore"]
    end

    L1 -. "maps to" .-> E1
    L2 -. "maps to" .-> E2
    L3 -. "maps to" .-> E3

    E3 -- "ignores" --> E1
    E3 -- "ignores" --> E2
```
**Sources:** [.gitignore:2-4]()

## Detailed Component Analysis

### The .claude/ Directory
The `.claude/` directory is an artifact of the Claude Code CLI and other Claude-integrated tools. It functions as a local runtime environment.
- **Function**: Stores temporary session data, skill discovery results, and local tool execution logs.
- **Why Ignored**: This directory is highly volatile and unique to the machine where Claude is running. Committing it would cause merge conflicts and potentially expose private interaction history.

### The CLAUDE.md File
`CLAUDE.md` is a specialized file used to provide persistent instructions to Claude about a specific codebase.
- **Function**: Acts as a "System Prompt extension" for a specific directory. It often contains build commands, style preferences, and project-specific architecture notes.
- **Why Ignored**: In the context of the `awesome-claude-skills` repository, individual contributors may have different local workflows. Keeping this file out of version control allows every developer to have their own custom instructions for Claude without affecting the upstream repository.

## Repository Structure and Rationale

The repository maintains a flat structure to facilitate easy discovery and contribution.

| File | Role | Reference |
| :--- | :--- | :--- |
| `.gitignore` | Defines what stays local vs. what is shared. | [ .gitignore:1-4 ]() |
| `README.md` | The primary data store for the curated list. | [ README.md:1-20 ]() |
| `CONTRIBUTING.md` | Defines the logic for adding new skills. | [ CONTRIBUTING.md:1-15 ]() |

### Configuration Design Rationale
The choice to keep configuration minimal is intentional. Since the repository serves as a **Meta-Registry** (a list of pointers to other repositories), it does not require complex build scripts, CI/CD pipelines for code execution, or dependency management files like `package.json` or `requirements.txt`. The configuration is focused purely on the **Contributor Experience**—ensuring that when a developer uses Claude to help them update the list, their local Claude metadata doesn't accidentally get included in the Pull Request.

**Sources:** [.gitignore:1-4](), [README.md:1-15]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



This glossary defines the technical terms, architectural patterns, and domain-specific jargon used within the **Awesome Claude Skills** ecosystem. It serves as a reference for onboarding engineers to understand the underlying mechanics of how Claude discovers, loads, and executes specialized capabilities.

## Core Architecture & Mechanisms

### Progressive Disclosure Architecture
A design pattern used to manage Claude's context window efficiency. Instead of loading every available skill into the active prompt, the system uses a tiered loading strategy to minimize token usage while maintaining a vast library of available tools [README.md:19-27]().

| Stage | Data Loaded | Token Cost | Purpose |
| :--- | :--- | :--- | :--- |
| **1. Metadata** | Frontmatter (name/description) | ~100 tokens | Initial discovery and relevance scanning [README.md:23-23](). |
| **2. Instructions** | Full `SKILL.md` content | < 5k tokens | Deep context for task execution [README.md:24-24](). |
| **3. Resources** | Scripts and data files | Variable | On-demand execution of logic [README.md:25-25](). |

### Portable Expertise
The concept that a Claude Skill is a self-contained unit of "expertise" that can be moved across different interfaces (Claude.ai Web, Claude Code CLI, and Claude API) without modification to the core logic [README.md:15-17]().

### Discovery and Execution Flow
The internal process by which Claude identifies a need for a skill and activates it.

**Skill Activation Sequence**
```mermaid
sequenceDiagram
    participant U as User Input
    participant C as Claude Controller
    participant FS as File System / Registry
    participant E as Execution Sandbox

    U->>C: "Create a PDF from this text"
    C->>FS: Scan Frontmatter (Metadata Loading)
    FS-->>C: Match found: "pdf" skill
    C->>FS: Load full SKILL.md (Instructions)
    C->>C: Update System Prompt with Skill Context
    C->>FS: Access /scripts or /resources
    C->>E: Execute script (e.g., python generate_pdf.py)
    E-->>C: Return Output/Artifact
    C-->>U: Present Result
```
*Sources: [README.md:19-27](), [README.md:66-66]()*

---

## File-System Entities

### SKILL.md
The entry point for every Claude Skill. It is a Markdown file that contains both machine-readable metadata and human-readable (and LLM-readable) instructions [CONTRIBUTING.md:93-93](). A valid skill typically requires more than just this file to provide significant value [CONTRIBUTING.md:99-99]().

### Frontmatter
The YAML block at the top of a `SKILL.md` file. It defines the skill's identity for the **Metadata Loading** phase. Key fields typically include `name` and `description` [README.md:23-23]().

### CLAUDE.md
A configuration file used to provide project-specific instructions to Claude. In this repository, it is excluded from version control to allow for local environment customization [README.md:152-152](), [.gitignore:4-4]().

### .claude/
A hidden directory used by the Claude Code CLI and other Claude-integrated tools to store local state, session data, or cached skill information [.gitignore:3-3]().

---

## Tooling & Official Skills

### skill-creator
An interactive meta-skill designed to help developers build other skills. it uses a Q&A-based workflow to generate the necessary folder structure, `SKILL.md`, and initial scripts [README.md:90-90]().

### mcp-builder
A specialized skill for creating **Model Context Protocol (MCP)** servers. While Skills focus on instructions and local scripts, MCP focuses on standardized API integrations [README.md:80-80]().

### web-artifacts-builder
An official skill for generating complex, interactive HTML artifacts. It specifically leverages **React**, **Tailwind CSS**, and **shadcn/ui** components to ensure high-quality UI output [README.md:79-79]().

### Superpowers
A community-maintained core skills library (`obra/superpowers`) that adds CLI-like commands to Claude, such as `/brainstorm`, `/write-plan`, and `/execute-plan` [README.md:101-102]().

---

## Domain Concepts & Jargon

### AI Slop
Generic, low-effort, or aesthetically "default" content produced by LLMs. The `frontend-design` skill is specifically engineered to avoid this by forcing Claude to make bold, opinionated design decisions [README.md:78-78]().

### Social Proof
A quality gate for community skill submissions. To prevent the repository from being flooded with low-effort or untested content, skills must generally have at least **10 GitHub stars** to be accepted [CONTRIBUTING.md:101-108]().

### SaaS Wrapper
A derogatory term for skills or tools that exist primarily to redirect users to a paid service or a proprietary API. These are strictly prohibited from the repository to maintain its status as a utility-first community resource [CONTRIBUTING.md:56-56](), [CONTRIBUTING.md:118-122]().

### Subagents
A pattern where a primary AI orchestrates multiple specialized "agents" to complete a complex task. An example is the `loki-mode` skill, which orchestrates 37 agents across 6 swarms [README.md:125-125]().

### Plugin / Marketplace
The terminology used by the **Claude Code CLI** to manage skill installation. Users interact with these via the `/plugin` command [README.md:42-45]().

---

## Technical Mapping: Logic to Code

The following diagram maps high-level system concepts to the specific file patterns and commands used in the codebase.

**Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Teach Claude a task'"]
        B["'Install a plugin'"]
        C["'Avoid generic UI'"]
    end

    subgraph "Code Entity Space"
        A --> D["SKILL.md (Instructions)"]
        A --> E["/scripts (Logic)"]
        B --> F["/plugin marketplace add"]
        B --> G["/plugin add <path>"]
        C --> H["frontend-design skill"]
    end

    D --- I["YAML Frontmatter"]
    E --- J["Python/JS Executables"]
```
*Sources: [README.md:15-17](), [README.md:42-45](), [README.md:78-78](), [CONTRIBUTING.md:93-93]()*