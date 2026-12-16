# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [README.md](README.md)

</details>



This document provides a high-level introduction to the **awesome-claude-skills** repository, a curated marketplace of 27 practical Claude Skills that enhance productivity across Claude.ai, Claude Code, and the Claude API. This overview covers the repository structure, marketplace architecture, skill categories, and how skills integrate with Claude platforms.

For detailed instructions on using skills, see [Using Skills](#2.1). For information about creating new skills, see [Contributing](#5). For documentation of specific major skills, see [Core Skills](#4).

**Sources:** [README.md:1-23](), [.claude-plugin/marketplace.json:1-10]()

## Repository Purpose

The repository serves as both a marketplace catalog and implementation source for Claude Skills—customizable workflows that teach Claude how to perform specific tasks in a repeatable, standardized manner. The repository enables:

- **Discovery**: Central catalog of available skills through `.claude-plugin/marketplace.json`
- **Distribution**: Portable skill implementations that work across all Claude platforms
- **Contribution**: Structured process for community members to add new skills
- **Integration**: Reference implementations demonstrating external technology integrations (MCP, Composio, Playwright)

**Sources:** [README.md:48-50](), [.claude-plugin/marketplace.json:2-9]()

## Repository Structure

The repository follows a flat directory structure where each skill resides in its own folder at the root level:

```
awesome-claude-skills/
├── .claude-plugin/
│   └── marketplace.json          # Central skill registry
├── README.md                      # User documentation
├── CONTRIBUTING.md                # Contribution guidelines
├── artifacts-builder/             # Skill implementation
│   └── SKILL.md
├── brand-guidelines/              # Skill implementation
│   └── SKILL.md
├── canvas-design/                 # Skill implementation
│   └── SKILL.md
├── document-skills/               # Skill family
│   ├── docx/
│   ├── pdf/
│   ├── pptx/
│   └── xlsx/
└── [23 other skill directories]
```

**Sources:** [README.md:1-277](), [.claude-plugin/marketplace.json:10-174]()

### Marketplace Manifest Structure

The `.claude-plugin/marketplace.json` file serves as the single source of truth for skill registration. It defines the marketplace metadata and catalog:

```mermaid
graph TB
    ManifestRoot["marketplace.json"]
    Schema["$schema<br/>JSON Schema Validation"]
    Metadata["Marketplace Metadata"]
    PluginsArray["plugins[]<br/>27 Skill Entries"]
    
    MetaName["name: awesome-claude-skills"]
    MetaVersion["version: 1.0.0"]
    MetaDesc["description"]
    MetaOwner["owner: ComposioHQ"]
    
    PluginEntry["Plugin Entry"]
    PluginName["name"]
    PluginDesc["description"]
    PluginSource["source: ./skill-folder"]
    PluginCategory["category"]
    
    ManifestRoot --> Schema
    ManifestRoot --> Metadata
    ManifestRoot --> PluginsArray
    
    Metadata --> MetaName
    Metadata --> MetaVersion
    Metadata --> MetaDesc
    Metadata --> MetaOwner
    
    PluginsArray --> PluginEntry
    
    PluginEntry --> PluginName
    PluginEntry --> PluginDesc
    PluginEntry --> PluginSource
    PluginEntry --> PluginCategory
```

**Diagram: marketplace.json Schema Structure**

The manifest contains:
- **Schema reference**: `$schema` field pointing to `https://anthropic.com/claude-code/marketplace.schema.json`
- **Marketplace metadata**: `name`, `version`, `description`, `owner` fields
- **Plugin catalog**: `plugins` array with 27 entries, each containing `name`, `description`, `source`, and `category`

**Sources:** [.claude-plugin/marketplace.json:1-174]()

### Marketplace to Implementation Mapping

Each entry in the `plugins` array maps to a physical skill directory:

| marketplace.json Field | Example Value | Physical Location |
|------------------------|---------------|-------------------|
| `plugins[0].name` | `"brand-guidelines"` | `./brand-guidelines/` |
| `plugins[0].source` | `"./brand-guidelines"` | Root-level directory |
| `plugins[0].category` | `"business-marketing"` | Used for README organization |
| `plugins[0].description` | Skill summary | Duplicated in `SKILL.md` |

**Sources:** [.claude-plugin/marketplace.json:11-16]()

## Skill Categories

Skills are organized into five categories, with distribution as follows:

```mermaid
graph LR
    subgraph CategoryDistribution["Category Distribution (27 Skills)"]
        BM["business-marketing<br/>5 skills"]
        CW["communication-writing<br/>2 skills"]
        CM["creative-media<br/>6 skills"]
        DEV["development<br/>7 skills"]
        PO["productivity-organization<br/>7 skills"]
    end
```

**Diagram: Skill Category Distribution**

For detailed information about each category and complete skill listings, see [Skill Categories](#3.1).

**Sources:** [.claude-plugin/marketplace.json:10-174]()

### Category Breakdown

| Category | Count | Representative Skills | Primary Use Cases |
|----------|-------|----------------------|-------------------|
| `business-marketing` | 5 | `brand-guidelines`, `competitive-ads-extractor`, `lead-research-assistant` | Brand identity, marketing analysis, lead generation |
| `communication-writing` | 2 | `content-research-writer`, `meeting-insights-analyzer` | Content creation, communication analysis |
| `creative-media` | 6 | `canvas-design`, `image-enhancer`, `slack-gif-creator` | Visual art, media processing, design |
| `development` | 7 | `artifacts-builder`, `mcp-builder`, `skill-creator` | Web development, tool creation, testing |
| `productivity-organization` | 7 | `file-organizer`, `document-skills-*` | File management, document processing |

**Sources:** [.claude-plugin/marketplace.json:10-174](), [README.md:54-133]()

## Platform Integration Architecture

Skills integrate with three Claude platforms, each with different storage and activation mechanisms:

```mermaid
graph TB
    SkillSource["Skill Implementation<br/>skill-name/SKILL.md"]
    
    subgraph ClaudePlatforms["Claude Platforms"]
        ClaudeAI["Claude.ai Web Interface<br/>Skills Marketplace UI"]
        ClaudeCode["Claude Code CLI<br/>~/.config/claude-code/skills/"]
        ClaudeAPI["Claude API<br/>skills parameter"]
    end
    
    subgraph ActivationMethods["Activation Methods"]
        UIActivation["UI: Skill icon (🧩)<br/>Auto-activation"]
        CLIActivation["CLI: Auto-load on startup<br/>from skills directory"]
        APIActivation["API: skills=['skill-id']<br/>in messages.create()"]
    end
    
    SkillSource --> ClaudeAI
    SkillSource --> ClaudeCode
    SkillSource --> ClaudeAPI
    
    ClaudeAI --> UIActivation
    ClaudeCode --> CLIActivation
    ClaudeAPI --> APIActivation
```

**Diagram: Platform Integration Points**

### Platform-Specific Integration

**Claude.ai Web Interface:**
- Skills accessed through marketplace UI (skill icon 🧩)
- Automatic skill activation based on task context
- Skills can be uploaded as custom implementations

**Claude Code CLI:**
- Skills stored in `~/.config/claude-code/skills/` directory
- Each skill in its own subdirectory with `SKILL.md` file
- Auto-loaded on `claude` command execution
- Activation based on task relevance

**Claude API:**
- Skills passed as `skills` parameter in `client.messages.create()`
- Requires skill ID from marketplace
- Example: `skills=["skill-id-here"]`

**Sources:** [README.md:136-178]()

## Canonical Skill Structure

Every skill follows a standardized directory structure with required and optional components:

```mermaid
graph TB
    SkillDir["skill-name/"]
    
    RequiredFiles["Required Files"]
    SkillMD["SKILL.md<br/>Frontmatter + Instructions"]
    
    OptionalDirs["Optional Directories"]
    Scripts["scripts/<br/>Helper scripts"]
    Templates["templates/<br/>Document templates"]
    Resources["resources/<br/>Reference files"]
    License["LICENSE.txt<br/>Licensing info"]
    
    Frontmatter["YAML Frontmatter"]
    FrontName["name: skill-name"]
    FrontDesc["description: Summary"]
    
    Content["Markdown Content"]
    Purpose["## Purpose"]
    Instructions["## Instructions"]
    Examples["## Examples"]
    
    SkillDir --> RequiredFiles
    SkillDir --> OptionalDirs
    
    RequiredFiles --> SkillMD
    
    OptionalDirs --> Scripts
    OptionalDirs --> Templates
    OptionalDirs --> Resources
    OptionalDirs --> License
    
    SkillMD --> Frontmatter
    SkillMD --> Content
    
    Frontmatter --> FrontName
    Frontmatter --> FrontDesc
    
    Content --> Purpose
    Content --> Instructions
    Content --> Examples
```

**Diagram: Canonical Skill Structure**

For detailed documentation of skill structure requirements and the contribution process, see [Skill Structure](#5.2).

**Sources:** [README.md:182-219]()

## Key Skills Overview

Three skills represent the most complex implementations in the repository:

| Skill | Category | Primary Technology | Output Format |
|-------|----------|-------------------|---------------|
| `artifacts-builder` | `development` | React + TypeScript + Vite + Tailwind CSS + shadcn/ui | `bundle.html` |
| `brand-guidelines` | `business-marketing` | Anthropic brand system (colors, typography) | Branded artifacts |
| `canvas-design` | `creative-media` | Design philosophy + 10+ custom fonts | `.png`, `.pdf` |

These skills demonstrate advanced patterns:
- **Multi-file workflows**: Scripts for initialization and bundling (`artifacts-builder`)
- **Resource dependencies**: Font assets and design systems (`canvas-design`, `brand-guidelines`)
- **Complex integrations**: External tools and build pipelines (`artifacts-builder`)

For comprehensive documentation of these skills, see [Core Skills](#4).

**Sources:** [.claude-plugin/marketplace.json:11-16](), [.claude-plugin/marketplace.json:54-57](), [.claude-plugin/marketplace.json:90-93]()

## Integration Technologies

Skills leverage external technologies to extend Claude's capabilities:

```mermaid
graph LR
    subgraph SkillLayer["Skill Layer"]
        MCPSkills["mcp-builder<br/>MCP Server Creation"]
        WebSkills["webapp-testing<br/>Playwright Automation"]
        ComposioSkills["Business Skills<br/>Composio Integration"]
        ArtifactSkills["artifacts-builder<br/>React/Vite Pipeline"]
    end
    
    subgraph TechLayer["Integration Technologies"]
        MCP["Model Context Protocol<br/>LLM-API Bridge"]
        Playwright["Playwright<br/>Browser Automation"]
        Composio["Composio<br/>500+ App Connections"]
        Bundler["Parcel/Vite<br/>Frontend Build"]
    end
    
    MCPSkills --> MCP
    WebSkills --> Playwright
    ComposioSkills --> Composio
    ArtifactSkills --> Bundler
```

**Diagram: External Technology Integration Points**

### Integration Patterns

**Model Context Protocol (MCP):**
- `mcp-builder` skill guides creation of MCP servers
- Enables skills to integrate external APIs and services
- Supports Python and TypeScript implementations

**Composio Platform:**
- Provides connections to 500+ applications
- Used by business and marketing skills for external data access
- Documented at https://composio.dev

**Playwright:**
- Browser automation for testing and validation
- Used by `webapp-testing` skill
- Enables UI interaction and screenshot capture

**Frontend Build Tools:**
- Parcel and Vite for bundling React applications
- Used by `artifacts-builder` to create self-contained HTML artifacts
- Produces single-file `bundle.html` output

**Sources:** [README.md:26](), [.claude-plugin/marketplace.json:109-111](), [.claude-plugin/marketplace.json:120-123]()

## Skill Families

Several skills form cohesive families addressing related use cases:

### Document Skills Family

The `document-skills` directory contains four specialized skills for office document formats:

```mermaid
graph TB
    DocFamily["document-skills/"]
    
    DOCX["docx/<br/>document-skills-docx<br/>Word Documents"]
    PDF["pdf/<br/>document-skills-pdf<br/>PDF Documents"]
    PPTX["pptx/<br/>document-skills-pptx<br/>PowerPoint Slides"]
    XLSX["xlsx/<br/>document-skills-xlsx<br/>Excel Spreadsheets"]
    
    DocFamily --> DOCX
    DocFamily --> PDF
    DocFamily --> PPTX
    DocFamily --> XLSX
```

**Diagram: Document Skills Family Structure**

Each skill in the family:
- Handles a specific document format (`.docx`, `.pdf`, `.pptx`, `.xlsx`)
- Registered as separate plugin in `marketplace.json`
- Categorized under `productivity-organization`
- Shares the `document-skills` directory structure

**Sources:** [.claude-plugin/marketplace.json:149-172]()

### Meta-Skills

Skills for creating other skills:

| Skill | Purpose | Output |
|-------|---------|--------|
| `skill-creator` | Guides creation of new Claude Skills | Skill directory with `SKILL.md` |
| `template-skill` | Template demonstrating skill structure | Reusable skill skeleton |
| `mcp-builder` | Creates MCP server implementations | Python or TypeScript MCP server |

**Sources:** [.claude-plugin/marketplace.json:114-117](), [.claude-plugin/marketplace.json:126-129](), [.claude-plugin/marketplace.json:109-111]()

## Repository Maintenance

The repository maintains quality through standardized processes:

### Required Components

1. **Marketplace registration**: Entry in `.claude-plugin/marketplace.json` `plugins` array
2. **README listing**: Entry in appropriate category section of `README.md`
3. **Skill implementation**: Directory with `SKILL.md` file
4. **Contribution guidelines**: Adherence to `CONTRIBUTING.md` requirements

### Quality Standards

Skills must satisfy seven requirements before acceptance:
1. Solve real problems
2. Be well-documented
3. Be accessible to non-technical users
4. Include examples
5. Be tested across all three Claude platforms
6. Perform safe operations
7. Be portable across environments

For detailed contribution guidelines, see [Contributing](#5).

**Sources:** [README.md:230-245]()

## External Resources

The repository references official Anthropic documentation and community resources:

**Official Documentation:**
- Claude Skills Overview: https://www.anthropic.com/news/skills
- Skills User Guide: https://support.claude.com/en/articles/12512180-using-skills-in-claude
- Creating Custom Skills: https://support.claude.com/en/articles/12512198-creating-custom-skills
- Skills API Documentation: https://docs.claude.com/en/api/skills-guide

**Community Resources:**
- Anthropic Skills Repository: https://github.com/anthropics/skills
- Claude Community: https://community.anthropic.com
- Skills Marketplace: https://claude.ai/marketplace

**Sources:** [README.md:247-267]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a comprehensive guide for setting up and using Claude Skills across Claude.ai, Claude Code, and the Claude API. It covers initial setup, skill installation, and verification steps for each platform. For detailed information about skill activation and usage patterns, see [Using Skills](#2.1). For platform-specific integration details and configuration options, see [Platform Integration](#2.2). For connecting Claude to external applications, see [connect-apps Plugin](#2.3).

## Platform Compatibility Overview

Claude Skills operate identically across three deployment environments, each with distinct installation mechanisms but unified execution semantics. The following table describes platform characteristics and typical use cases:

| Platform | Installation Method | Skill Location | Primary Use Case |
|----------|-------------------|----------------|------------------|
| **Claude.ai** | UI-based marketplace | Cloud storage (automatic) | Web-based interactive sessions |
| **Claude Code** | File system deployment | `~/.config/claude-code/skills/` | Local development workflows |
| **Claude API** | Programmatic parameter | Passed via `skills` parameter | Automated integrations |

All platforms share the same skill definition format based on `SKILL.md` files with YAML frontmatter metadata [README.md:247-264](). Skills are platform-agnostic by design—a single skill definition works across all three environments without modification [README.md:358-359]().

**Sources:** [README.md:36-36](), [README.md:197-241](), [README.md:358-359]()

## Skill File Structure

Before installation, understand the canonical skill directory structure. Each skill is a self-contained directory with required and optional components:

```mermaid
graph TD
    subgraph "Skill Directory Structure"
        ROOT["skill-name/"]
        SKILL["SKILL.md<br/>(Required)"]
        SCRIPTS["scripts/<br/>(Optional)"]
        TEMPLATES["templates/<br/>(Optional)"]
        RESOURCES["resources/<br/>(Optional)"]
        
        ROOT --> SKILL
        ROOT --> SCRIPTS
        ROOT --> TEMPLATES
        ROOT --> RESOURCES
        
        SKILL --> META["YAML Frontmatter:<br/>---<br/>name: skill-name<br/>description: text<br/>---"]
        SKILL --> CONTENT["Markdown Content:<br/>Instructions<br/>Examples<br/>Use Cases"]
        
        SCRIPTS --> HELPER["Helper scripts<br/>e.g., init-artifact.sh<br/>bundle-artifact.sh"]
        TEMPLATES --> DOCS["Document templates<br/>Configuration files"]
        RESOURCES --> REF["Reference materials<br/>Data files<br/>Assets"]
    end
    
    style SKILL fill:#f9f9f9
    style ROOT fill:#e8e8e8
```

The `SKILL.md` file must contain YAML frontmatter with `name` and `description` fields [README.md:260-263](). The frontmatter delimiter `---` marks the boundary between metadata and instructional content [README.md:260-263](). Supporting directories (`scripts/`, `templates/`, `resources/`) are optional but commonly used for complex skills like `artifacts-builder` which includes shell scripts and component archives.

**Sources:** [README.md:245-255](), [README.md:259-282]()

## Installation by Platform

### Claude.ai Installation

Claude.ai uses a graphical marketplace interface for skill management. The skill icon `🧩` appears in the chat interface toolbar [README.md:201]():

```mermaid
sequenceDiagram
    participant User
    participant UI as "Claude.ai UI"
    participant Marketplace as "Skills Marketplace"
    participant Claude as "Claude Instance"
    
    User->>UI: "Click 🧩 skill icon"
    UI->>Marketplace: "Open marketplace dialog"
    Marketplace->>User: "Display available skills"
    User->>Marketplace: "Select + add skill"
    Marketplace->>Claude: "Activate skill for session"
    Claude->>User: "Skill ready (automatic activation)"
```

**Installation Steps:**

1. Navigate to any Claude.ai conversation
2. Click the `🧩` skill icon in the chat toolbar [README.md:201]()
3. Browse or search the marketplace
4. Click "Add" on desired skill
5. Claude automatically activates the skill when contextually relevant [README.md:203]()

Skills added via Claude.ai persist across sessions and are cloud-synchronized. Custom skills can be uploaded directly through the marketplace interface.

**Sources:** [README.md:199-203]()

### Claude Code Installation

Claude Code loads skills from the local file system at startup. The skills directory path is `~/.config/claude-code/skills/` [README.md:207-210]():

```mermaid
graph LR
    subgraph "File System"
        SKILLS_DIR["~/.config/claude-code/skills/"]
        SKILL1["skill-name/"]
        SKILL2["another-skill/"]
        MD1["SKILL.md"]
        MD2["SKILL.md"]
        
        SKILLS_DIR --> SKILL1
        SKILLS_DIR --> SKILL2
        SKILL1 --> MD1
        SKILL2 --> MD2
    end
    
    subgraph "Claude Code Process"
        STARTUP["claude startup"]
        LOADER["Skill loader"]
        RUNTIME["Claude runtime"]
        
        STARTUP --> LOADER
        LOADER --> RUNTIME
    end
    
    SKILLS_DIR -.reads.-> LOADER
    MD1 -.parses.-> LOADER
    MD2 -.parses.-> LOADER
```

**Installation Steps:**

1. Create the skills directory if it doesn't exist:
   ```bash
   mkdir -p ~/.config/claude-code/skills/
   ```
   [README.md:208-209]()

2. Copy the skill directory to the skills path:
   ```bash
   cp -r skill-name ~/.config/claude-code/skills/
   ```
   [README.md:210]()

3. Verify the skill metadata is readable:
   ```bash
   head ~/.config/claude-code/skills/skill-name/SKILL.md
   ```
   [README.md:214-216]()

4. Start Claude Code:
   ```bash
   claude
   ```
   [README.md:219-220]()

5. The skill loads automatically and activates when relevant to the conversation [README.md:223]()

Skills in `~/.config/claude-code/skills/` are loaded at every Claude Code startup. No restart is required for initial installation, but modifications to existing skills require restarting the `claude` process.

**Sources:** [README.md:205-223]()

### Claude API Installation

The Claude API accepts skills programmatically via the `skills` parameter in the `messages.create()` method [README.md:234-238](). Skills are specified by their skill ID rather than directory path:

```mermaid
graph TD
    subgraph "Python Client Code"
        IMPORT["import anthropic"]
        CLIENT["client = anthropic.Anthropic()"]
        CREATE["client.messages.create()"]
        PARAMS["Parameters:<br/>- model<br/>- skills=['skill-id']<br/>- messages"]
    end
    
    subgraph "API Layer"
        VALIDATE["Validate skill IDs"]
        RESOLVE["Resolve skill definitions"]
        INJECT["Inject skill context"]
    end
    
    subgraph "Claude Model"
        RUNTIME["Claude with skills active"]
        RESPONSE["Generated response"]
    end
    
    IMPORT --> CLIENT
    CLIENT --> CREATE
    CREATE --> PARAMS
    PARAMS --> VALIDATE
    VALIDATE --> RESOLVE
    RESOLVE --> INJECT
    INJECT --> RUNTIME
    RUNTIME --> RESPONSE
```

**Installation Steps:**

1. Install the Anthropic Python SDK:
   ```bash
   pip install anthropic
   ```

2. Import the client library:
   ```python
   import anthropic
   ```
   [README.md:230]()

3. Initialize the client with your API key:
   ```python
   client = anthropic.Anthropic(api_key="your-api-key")
   ```
   [README.md:232]()

4. Pass skill IDs in the `skills` parameter:
   ```python
   response = client.messages.create(
       model="claude-3-5-sonnet-20241022",
       skills=["skill-id-here"],
       messages=[{"role": "user", "content": "Your prompt"}]
   )
   ```
   [README.md:234-238]()

The `skills` parameter accepts a list of skill identifiers [README.md:236](). Multiple skills can be activated simultaneously by passing multiple IDs in the array. The Claude Skills API documentation provides complete parameter specifications at [README.md:241]().

**Sources:** [README.md:227-241]()

## Prerequisites

Before installing skills, ensure the following requirements are met:

### For Claude.ai
- Active Claude.ai account with access to the skills feature
- Web browser with JavaScript enabled

### For Claude Code
- Claude Code CLI installed and configured
- File system access to `~/.config/claude-code/skills/` directory [README.md:207-210]()
- Sufficient disk space for skill files and dependencies

### For Claude API
- Valid Anthropic API key
- Python 3.7+ or compatible language SDK
- `anthropic` package installed [README.md:230]()

### For connect-apps Plugin
If using the `connect-apps` plugin for external application integration, additional setup is required:

1. Clone or download the `connect-apps-plugin` directory
2. Install the plugin:
   ```bash
   claude --plugin-dir ./connect-apps-plugin
   ```
   [README.md:50]()

3. Run setup and provide Composio API key:
   ```bash
   /connect-apps:setup
   ```
   [README.md:55-56]()

4. Obtain a free API key from `platform.composio.dev` [README.md:59]()

For detailed plugin configuration and supported applications, see [connect-apps Plugin](#2.3).

**Sources:** [README.md:42-73](), [README.md:207-210](), [README.md:230]()

## Verification and Testing

After installation, verify skills are correctly loaded and accessible:

### Claude.ai Verification

1. Open a new conversation
2. Click the `🧩` skills icon [README.md:201]()
3. Verify your installed skills appear in the list
4. Start a conversation that triggers skill activation
5. Observe skill badge or indicator when skill becomes active

### Claude Code Verification

1. Start Claude Code with verbose output:
   ```bash
   claude --verbose
   ```

2. Check startup logs for skill loading messages

3. List active skills by asking:
   ```
   What skills do you have available?
   ```

4. Inspect the skills directory contents:
   ```bash
   ls -la ~/.config/claude-code/skills/
   ```
   [README.md:207]()

5. Verify `SKILL.md` files are readable:
   ```bash
   head ~/.config/claude-code/skills/*/SKILL.md
   ```
   [README.md:214-216]()

### Claude API Verification

Execute a test request with a known skill ID:

```python
import anthropic

client = anthropic.Anthropic(api_key="your-api-key")

response = client.messages.create(
    model="claude-3-5-sonnet-20241022",
    skills=["skill-id-here"],
    messages=[{
        "role": "user", 
        "content": "Test skill activation"
    }]
)

print(response.content)
```
[README.md:230-238]()

Successful verification produces a response that demonstrates skill-specific behavior or knowledge.

### connect-apps Plugin Verification

The quickstart guide includes a verification step [README.md:62-70]():

1. Restart Claude Code after plugin installation:
   ```bash
   exit
   claude
   ```
   [README.md:64-65]()

2. Request Claude to send a test email
3. Check your inbox for the email
4. If received, the plugin successfully connects to 500+ external applications [README.md:70]()

**Sources:** [README.md:201](), [README.md:207-223](), [README.md:230-238](), [README.md:62-70]()

## Skill Activation Behavior

Claude automatically activates skills based on contextual relevance rather than explicit invocation [README.md:203](), [README.md:223](). The activation mechanism differs from traditional function calls:

```mermaid
flowchart TD
    USER_INPUT["User provides input"]
    ANALYZE["Claude analyzes request context"]
    MATCH["Match request to skill capabilities"]
    
    DECISION{"Skill relevant?"}
    
    ACTIVATE["Activate skill"]
    APPLY["Apply skill instructions"]
    EXECUTE["Execute with skill context"]
    
    STANDARD["Standard processing"]
    
    USER_INPUT --> ANALYZE
    ANALYZE --> MATCH
    MATCH --> DECISION
    
    DECISION -->|Yes| ACTIVATE
    DECISION -->|No| STANDARD
    
    ACTIVATE --> APPLY
    APPLY --> EXECUTE
    
    EXECUTE --> RESPONSE["Generate response with skill"]
    STANDARD --> RESPONSE_STD["Generate standard response"]
```

Skills activate automatically when:
- User input matches skill description keywords
- Conversation context aligns with skill use cases
- Task requirements match skill capabilities
- Explicit skill name is mentioned

This activation model means users typically don't need to explicitly invoke skills—Claude selects and applies them based on task requirements [README.md:203](), [README.md:223]().

**Sources:** [README.md:203](), [README.md:223]()

## Next Steps

After completing basic setup:

1. **Explore available skills**: Browse the marketplace or repository to find skills matching your workflow needs. See [Skill Categories](#3.1) for a taxonomy of available skills.

2. **Learn platform-specific features**: Each platform offers unique integration capabilities. See [Platform Integration](#2.2) for detailed configuration options.

3. **Connect external applications**: Enable Claude to perform real actions across 500+ services. See [connect-apps Plugin](#2.3) for setup and usage.

4. **Understand core skills**: Review documentation for complex skills like `artifacts-builder`. See [Core Skills](#4) for detailed technical documentation.

5. **Create custom skills**: Develop your own skills for specialized workflows. See [Contributing](#5) for skill creation guidelines.

**Sources:** [README.md:76-93](), [README.md:293-309]()

---

# Page: Using Skills

# Using Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides detailed instructions for using Claude Skills across the three supported platforms: Claude.ai (web interface), Claude Code (CLI tool), and the Claude API (programmatic access). Skills must be loaded and activated differently on each platform, though the skill definitions themselves remain portable across all three.

For information about how skills integrate with platform storage mechanisms and loading processes, see [Platform Integration](#2.2). For guidance on creating new skills, see [Contributing](#5).

---

## Claude.ai Web Interface

The Claude.ai web interface provides a marketplace-based approach to skill management, where skills are discovered, added, and automatically activated based on conversation context.

### Skill Marketplace Access

The skill marketplace is accessed through the skill icon (🧩) in the Claude.ai chat interface. This icon provides entry to both:
- The official marketplace catalog (defined in [.claude-plugin/marketplace.json:1-1000]())
- Custom skill upload functionality for user-created skills

### Adding Skills from Marketplace

```mermaid
graph TB
    User["User clicks skill icon 🧩"]
    Marketplace["Marketplace modal opens"]
    Browse["Browse 27 available skills"]
    Select["Select skill from category"]
    Add["Click 'Add Skill'"]
    Activated["Skill added to user's skill library"]
    Auto["Claude auto-activates when relevant"]
    
    User --> Marketplace
    Marketplace --> Browse
    Browse --> Select
    Select --> Add
    Add --> Activated
    Activated --> Auto
    
    subgraph "Skill Categories"
        Cat1["Business & Marketing (5)"]
        Cat2["Communication & Writing (2)"]
        Cat3["Creative & Media (6)"]
        Cat4["Development (7)"]
        Cat5["Productivity & Organization (7)"]
    end
    
    Browse -.-> Cat1
    Browse -.-> Cat2
    Browse -.-> Cat3
    Browse -.-> Cat4
    Browse -.-> Cat5
```

**Sources:** [README.md:136-140]()

### Uploading Custom Skills

Users can upload custom skills not available in the marketplace:

1. Create a skill directory following the canonical structure (see [Skill Structure](#5.2))
2. Ensure the `SKILL.md` file contains proper YAML frontmatter with `name` and `description` fields
3. Click the skill icon (🧩) in the chat interface
4. Select "Upload Custom Skill" option
5. Select the skill directory or ZIP file
6. The skill is added to the user's personal skill library

### Automatic Skill Activation

Claude.ai automatically determines when to activate skills based on:
- The `description` field in the skill's YAML frontmatter
- Conversation context and user intent
- Task requirements matching skill capabilities

Users do not manually invoke skills; activation is context-driven and transparent.

**Sources:** [README.md:136-140](), [README.md:197-219]()

---

## Claude Code CLI Tool

Claude Code stores skills in the local filesystem at `~/.config/claude-code/skills/` and loads them automatically on startup. Skills remain active throughout the session and activate based on task relevance.

### Installation Directory Structure

```mermaid
graph TB
    Home["~/ (User home directory)"]
    Config["~/.config/"]
    ClaudeCode["~/.config/claude-code/"]
    Skills["~/.config/claude-code/skills/"]
    
    subgraph "Individual Skills"
        Skill1["skill-name-1/"]
        SkillMD1["SKILL.md"]
        Scripts1["scripts/"]
        Templates1["templates/"]
        
        Skill2["skill-name-2/"]
        SkillMD2["SKILL.md"]
        
        Skill3["skill-name-3/"]
        SkillMD3["SKILL.md"]
        Resources3["resources/"]
    end
    
    Home --> Config
    Config --> ClaudeCode
    ClaudeCode --> Skills
    Skills --> Skill1
    Skills --> Skill2
    Skills --> Skill3
    
    Skill1 --> SkillMD1
    Skill1 --> Scripts1
    Skill1 --> Templates1
    
    Skill2 --> SkillMD2
    
    Skill3 --> SkillMD3
    Skill3 --> Resources3
```

**Sources:** [README.md:143-160]()

### Installing Skills

To install a skill in Claude Code:

```bash
# Create the skills directory if it doesn't exist
mkdir -p ~/.config/claude-code/skills/

# Copy the skill directory
cp -r skill-name ~/.config/claude-code/skills/
```

For example, to install the `artifacts-builder` skill:

```bash
mkdir -p ~/.config/claude-code/skills/
cp -r artifacts-builder ~/.config/claude-code/skills/
```

**Sources:** [README.md:144-148]()

### Verifying Skill Metadata

After installation, verify that the skill's `SKILL.md` file contains proper YAML frontmatter:

```bash
head ~/.config/claude-code/skills/skill-name/SKILL.md
```

Expected output should show YAML frontmatter:

```yaml
---
name: skill-name
description: Clear description of what this skill does
---
```

The `head` command displays the first 10 lines, which should include the complete frontmatter block and the beginning of the skill documentation.

**Sources:** [README.md:150-153]()

### Starting Claude Code with Skills

```bash
claude
```

When Claude Code starts, it:
1. Scans `~/.config/claude-code/skills/` for all subdirectories
2. Reads each `SKILL.md` file
3. Parses YAML frontmatter for skill metadata
4. Loads skill instructions into memory
5. Makes skills available for automatic activation

Skills activate automatically when Claude Code detects relevant task context, similar to the Claude.ai web interface.

**Sources:** [README.md:155-160]()

### Skill Loading Workflow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "claude CLI"
    participant FS as "Filesystem<br/>~/.config/claude-code/skills/"
    participant Parser as "SKILL.md Parser"
    participant Context as "Context Engine"
    participant Claude as "Claude Model"
    
    User->>CLI: Execute 'claude' command
    CLI->>FS: Scan skills/ directory
    FS-->>CLI: List of skill directories
    
    loop For each skill directory
        CLI->>FS: Read SKILL.md file
        FS-->>Parser: SKILL.md contents
        Parser->>Parser: Parse YAML frontmatter
        Parser->>Parser: Extract instructions
        Parser-->>CLI: Skill metadata + instructions
        CLI->>Context: Register skill
    end
    
    CLI->>Claude: Start session with loaded skills
    
    User->>Claude: Enter task/prompt
    Claude->>Context: Analyze task requirements
    Context->>Context: Match task to skill capabilities
    Context-->>Claude: Activate relevant skill(s)
    Claude-->>User: Execute task using skill instructions
```

**Sources:** [README.md:143-160]()

---

## Claude API (Programmatic Access)

The Claude API provides programmatic skill management through the `skills` parameter in the `messages.create()` method. Skills must be referenced by their skill ID.

### Basic API Usage

```python
import anthropic

client = anthropic.Anthropic(api_key="your-api-key")

response = client.messages.create(
    model="claude-3-5-sonnet-20241022",
    skills=["skill-id-here"],
    messages=[{"role": "user", "content": "Your prompt"}]
)
```

**Sources:** [README.md:166-176]()

### Skill ID Resolution

| Skill Location | Skill ID Format | Example |
|----------------|----------------|---------|
| Marketplace skills | Skill name from marketplace | `"artifacts-builder"` |
| Custom uploaded skills | User-defined skill ID | `"custom-skill-123"` |
| Third-party skills | Repository-qualified name | `"github:user/repo/skill-name"` |

The `skills` parameter accepts a list of skill IDs, enabling multiple skills to be loaded simultaneously:

```python
response = client.messages.create(
    model="claude-3-5-sonnet-20241022",
    skills=["artifacts-builder", "brand-guidelines", "canvas-design"],
    messages=[{"role": "user", "content": "Create a branded React artifact"}]
)
```

### API Skill Activation Flow

```mermaid
graph TB
    Script["Python/JavaScript script"]
    Client["anthropic.Client"]
    API["Claude API<br/>messages.create()"]
    
    subgraph "Request Parameters"
        Model["model: claude-3-5-sonnet-20241022"]
        SkillsParam["skills: ['skill-id-1', 'skill-id-2']"]
        Messages["messages: [{role, content}]"]
    end
    
    Resolution["Skill ID Resolution"]
    
    subgraph "Skill Sources"
        Marketplace["Marketplace Skills"]
        Custom["User-uploaded Skills"]
        ThirdParty["Third-party Skills"]
    end
    
    Context["Context Engine"]
    Model_["Claude Model Instance"]
    Response["API Response"]
    
    Script --> Client
    Client --> API
    API --> Model
    API --> SkillsParam
    API --> Messages
    
    SkillsParam --> Resolution
    Resolution --> Marketplace
    Resolution --> Custom
    Resolution --> ThirdParty
    
    Marketplace --> Context
    Custom --> Context
    ThirdParty --> Context
    
    Context --> Model_
    Model --> Model_
    Messages --> Model_
    
    Model_ --> Response
    Response --> Script
```

**Sources:** [README.md:162-178]()

### Error Handling for Missing Skills

When a skill ID cannot be resolved, the API returns an error:

```python
try:
    response = client.messages.create(
        model="claude-3-5-sonnet-20241022",
        skills=["nonexistent-skill"],
        messages=[{"role": "user", "content": "Your prompt"}]
    )
except anthropic.APIError as e:
    print(f"Skill loading error: {e}")
    # Handle skill not found
```

API documentation: [Skills API documentation](https://docs.claude.com/en/api/skills-guide)

**Sources:** [README.md:178]()

---

## Skill Discovery and Selection

Understanding which skills are available and when to use them is essential for effective skill usage across all platforms.

### Marketplace Catalog Structure

The marketplace catalog is defined in [.claude-plugin/marketplace.json:1-1000]() and organizes 27 skills across five categories:

| Category | Skill Count | Examples |
|----------|-------------|----------|
| **Business & Marketing** | 5 | `brand-guidelines`, `competitive-ads-extractor`, `domain-name-brainstormer` |
| **Communication & Writing** | 2 | `content-research-writer`, `meeting-insights-analyzer` |
| **Creative & Media** | 6 | `canvas-design`, `image-enhancer`, `slack-gif-creator`, `theme-factory` |
| **Development** | 7 | `artifacts-builder`, `changelog-generator`, `mcp-builder`, `webapp-testing` |
| **Productivity & Organization** | 7 | `file-organizer`, `invoice-organizer`, `document-skills-docx`, `document-skills-xlsx` |

**Sources:** [README.md:52-133]()

### Skill Metadata for Discovery

Each skill's `SKILL.md` file contains frontmatter metadata used for discovery:

```yaml
---
name: skill-name
description: A clear description of what this skill does and when to use it.
---
```

The `description` field is critical for:
- Marketplace search functionality
- Automatic skill activation decisions
- User understanding of skill capabilities

Example from a hypothetical skill:

```yaml
---
name: pdf-processor
description: Extract text, tables, metadata, merge & annotate PDFs.
---
```

**Sources:** [README.md:197-219]()

### Task-to-Skill Mapping

```mermaid
graph LR
    subgraph "User Tasks"
        T1["Create React app"]
        T2["Design visual art"]
        T3["Process documents"]
        T4["Organize files"]
        T5["Generate changelog"]
    end
    
    subgraph "Skill Selection"
        S1["artifacts-builder"]
        S2["canvas-design"]
        S3["document-skills-pdf<br/>document-skills-docx"]
        S4["file-organizer"]
        S5["changelog-generator"]
    end
    
    subgraph "Activation Mechanism"
        A1["Parse task intent"]
        A2["Match to skill descriptions"]
        A3["Activate skill(s)"]
    end
    
    T1 --> A1
    T2 --> A1
    T3 --> A1
    T4 --> A1
    T5 --> A1
    
    A1 --> A2
    A2 --> A3
    
    A3 --> S1
    A3 --> S2
    A3 --> S3
    A3 --> S4
    A3 --> S5
```

**Sources:** [README.md:48-50](), [README.md:52-133]()

---

## Skill Activation and Context

All three platforms (Claude.ai, Claude Code, Claude API) use automatic skill activation based on conversation context and task requirements. Users do not manually invoke skills.

### Activation Criteria

Claude determines skill activation based on:

1. **Task Intent Matching**: User prompt is analyzed for intent signals that match skill descriptions
2. **Context Continuity**: Previously activated skills remain active if task context continues
3. **Multi-Skill Coordination**: Multiple skills can activate simultaneously for complex tasks
4. **Capability Gaps**: Skills activate when Claude detects a task requiring specialized knowledge

### Single vs. Multiple Skill Activation

```mermaid
graph TB
    Task["User Task"]
    Analysis["Task Analysis"]
    
    subgraph "Activation Decision"
        Single{"Single Skill<br/>Sufficient?"}
        Multi["Multiple Skills Needed"]
    end
    
    subgraph "Execution Paths"
        Path1["Activate Single Skill"]
        Path2["Activate Multiple Skills<br/>Coordinate Execution"]
    end
    
    Result["Task Completion"]
    
    Task --> Analysis
    Analysis --> Single
    
    Single -->|Yes| Path1
    Single -->|No| Multi
    Multi --> Path2
    
    Path1 --> Result
    Path2 --> Result
    
    subgraph "Example: Single Skill"
        Ex1["Task: Generate changelog<br/>Skill: changelog-generator"]
    end
    
    subgraph "Example: Multiple Skills"
        Ex2["Task: Create branded React app<br/>Skills: artifacts-builder<br/>+ brand-guidelines"]
    end
    
    Path1 -.-> Ex1
    Path2 -.-> Ex2
```

**Sources:** [README.md:48-50](), [README.md:136-140]()

### Platform-Specific Activation Behavior

| Platform | Activation Timing | Skill Persistence | Re-activation |
|----------|-------------------|-------------------|---------------|
| **Claude.ai** | Per-message analysis | Session-based | Automatic per message |
| **Claude Code** | Loaded at startup | Session-long | Automatic per task |
| **Claude API** | Specified in API call | Request-scoped | Must specify in each call |

**Sources:** [README.md:136-140](), [README.md:143-160](), [README.md:162-178]()

---

## Best Practices for Skill Usage

### Skill Selection Strategy

1. **Task Specificity**: Use skills that closely match your specific task requirements
2. **Skill Combinations**: Leverage multiple complementary skills for complex workflows
3. **Platform Optimization**: Choose the appropriate platform based on your workflow:
   - Claude.ai for exploratory work and quick tasks
   - Claude Code for development workflows requiring filesystem access
   - Claude API for automated, programmatic workflows

### Verifying Skill Activation

In Claude Code, verify skills are loaded by checking for skill-specific behavior:

```bash
# Example: Verify artifacts-builder is loaded
# Try creating a React component and observe if Claude follows
# the artifacts-builder workflow (init-artifact.sh, bundle-artifact.sh)
```

In Claude API, verify by examining the response for skill-specific patterns:

```python
response = client.messages.create(
    model="claude-3-5-sonnet-20241022",
    skills=["artifacts-builder"],
    messages=[{"role": "user", "content": "Create a React button component"}]
)

# Check response.content for artifacts-builder patterns
# (references to Vite, shadcn/ui, bundle.html)
```

**Sources:** [README.md:143-160](), [README.md:166-176]()

### Troubleshooting Skill Loading

| Issue | Platform | Solution |
|-------|----------|----------|
| Skill not activating | Claude.ai | Check skill is added to library via 🧩 icon |
| Skill not found | Claude Code | Verify directory exists at `~/.config/claude-code/skills/skill-name/` |
| Invalid YAML frontmatter | All platforms | Run `head ~/.config/claude-code/skills/skill-name/SKILL.md` to inspect |
| API skill not found | Claude API | Verify skill ID matches marketplace name or custom ID |
| Multiple skills conflict | All platforms | Skills are designed to work together; check individual skill docs |

**Sources:** [README.md:136-178]()

### Portability Across Platforms

Skills are designed to be portable across all three platforms. A skill tested in Claude Code should work identically in Claude.ai and via the API, assuming:

1. The skill does not require platform-specific features (e.g., filesystem access)
2. The `SKILL.md` file contains platform-agnostic instructions
3. Any required dependencies are documented and available

The portability model is defined in [README.md:274-277]():

> "Claude Skills work across Claude.ai, Claude Code, and the Claude API. Once you create a skill, it's portable across all platforms, making your workflows consistent everywhere you use Claude."

**Sources:** [README.md:274-277](), [README.md:221-229]()

---

# Page: Platform Integration

# Platform Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains the technical mechanisms by which Claude Skills integrate with the three Claude platforms: Claude.ai (web interface), Claude Code (CLI tool), and the Claude API. It covers storage locations, skill loading processes, metadata formats, and platform-specific features.

For instructions on how to use skills as an end user, see [Using Skills](#2.1). For details on the marketplace catalog structure, see [Marketplace Architecture](#3).

## Platform Overview

Claude Skills are designed to work across three distinct platforms, each with different integration mechanisms:

```mermaid
graph TB
    subgraph "Skill Definition"
        SKILLMD["SKILL.md<br/>(Required metadata + instructions)"]
        SkillFolder["skill-name/<br/>(Directory structure)"]
        Marketplace["marketplace.json<br/>(Catalog registry)"]
    end
    
    subgraph "Claude.ai Web"
        WebStorage["Browser Storage<br/>(Marketplace sync)"]
        WebUI["Skill Icon (🧩)<br/>(Manual activation)"]
        WebContext["Context injection<br/>(Auto-activation)"]
    end
    
    subgraph "Claude Code CLI"
        CLIPath["~/.config/claude-code/skills/<br/>(Local filesystem)"]
        CLILoader["Automatic discovery<br/>(On startup)"]
        CLIContext["Context-based activation<br/>(During chat)"]
    end
    
    subgraph "Claude API"
        APIParam["skills parameter<br/>(messages.create)"]
        APISkillID["skill-id-here<br/>(Marketplace reference)"]
        APIPrompt["Programmatic control<br/>(Python/REST)"]
    end
    
    SKILLMD --> SkillFolder
    SkillFolder --> Marketplace
    
    Marketplace --> WebStorage
    Marketplace --> APISkillID
    
    SkillFolder --> CLIPath
    
    WebStorage --> WebUI
    WebUI --> WebContext
    
    CLIPath --> CLILoader
    CLILoader --> CLIContext
    
    APISkillID --> APIParam
    APIParam --> APIPrompt
```

**Diagram: Claude Skills Platform Integration Architecture**

Each platform accesses skills through different mechanisms but shares the same core skill definition format.

Sources: [README.md:136-178](), [.claude-plugin/marketplace.json:1-174]()

## Marketplace Registry

The marketplace catalog is defined in `.claude-plugin/marketplace.json`, which serves as the central registry for skill discovery and distribution across all platforms.

### JSON Structure and Schema Reference

```mermaid
graph TB
    subgraph ".claude-plugin/marketplace.json"
        RootObj["{<br/>marketplace object<br/>}"]
        Schema["$schema:<br/>'https://anthropic.com/.../marketplace.schema.json'"]
        Name["name: 'awesome-claude-skills'"]
        Version["version: '1.0.0'"]
        Desc["description: 'Curated list...'"]
        Owner["owner: {name, email}"]
        PluginsArray["plugins: [...]"]
    end
    
    subgraph "plugins[0]"
        Plugin1["{<br/>plugin object<br/>}"]
        P1Name["name: 'artifacts-builder'"]
        P1Desc["description: 'Builds elaborate...'"]
        P1Source["source: './artifacts-builder'"]
        P1Category["category: 'development'"]
    end
    
    subgraph "File System"
        PluginDir["./artifacts-builder/"]
        SkillMD["./artifacts-builder/SKILL.md"]
        ScriptsDir["./artifacts-builder/scripts/"]
    end
    
    RootObj --> Schema
    RootObj --> Name
    RootObj --> Version
    RootObj --> Desc
    RootObj --> Owner
    RootObj --> PluginsArray
    
    PluginsArray --> Plugin1
    Plugin1 --> P1Name
    Plugin1 --> P1Desc
    Plugin1 --> P1Source
    Plugin1 --> P1Category
    
    P1Source -.resolves to.-> PluginDir
    PluginDir --> SkillMD
    PluginDir --> ScriptsDir
```

**Diagram: marketplace.json Structure and File System Mapping**

| JSON Key | Type | Purpose | Example Value |
|----------|------|---------|---------------|
| `$schema` | String | JSON Schema validation URL | `https://anthropic.com/claude-code/marketplace.schema.json` |
| `name` | String | Marketplace identifier | `awesome-claude-skills` |
| `version` | String | Semantic versioning | `1.0.0` |
| `description` | String | Marketplace description | `Curated list of practical Claude Skills...` |
| `owner.name` | String | Maintainer name | `Composio` |
| `owner.email` | String | Maintainer contact | `support@composio.dev` |
| `plugins` | Array | Skill registry array | 29 plugin objects |

### Plugin Object Schema

Each object in the `plugins` array contains:

| JSON Key | Type | Required | Purpose | Example |
|----------|------|----------|---------|---------|
| `name` | String | Yes | Unique skill identifier, used as `skill-id` in API | `artifacts-builder` |
| `description` | String | Yes | User-facing description shown in marketplace | `Builds elaborate, multi-component...` |
| `source` | String | Yes | Relative path to skill directory | `./artifacts-builder` |
| `category` | String | Yes | Category for organization | `development` |

The `name` field serves as the canonical skill identifier used across all platforms. The `source` field resolves relative to the marketplace.json location to locate the skill's `SKILL.md` file.

Sources: [.claude-plugin/marketplace.json:1-10]()

### Category Classification System

The marketplace uses five standardized category values:

| Category String | Skills Count | Purpose |
|----------------|--------------|---------|
| `business-marketing` | 5 | Brand, advertising, lead generation |
| `communication-writing` | 3 | Content creation, meeting analysis |
| `creative-media` | 6 | Visual design, video, GIF creation |
| `development` | 7 | Code tools, testing, meta-skills |
| `productivity-organization` | 8 | File management, document processing |

These category strings appear in the `category` field of each plugin object and are used for filtering in platform UIs.

Sources: [.claude-plugin/marketplace.json:10-173]()

## Skill Metadata Format

Each skill directory contains a `SKILL.md` file with YAML frontmatter parsed by all three platforms.

### SKILL.md File Structure

```mermaid
graph TB
    subgraph "skill-name/SKILL.md"
        FileStart["Line 1: ---"]
        YAMLBlock["Lines 2-N:<br/>YAML frontmatter"]
        YAMLEnd["Line N+1: ---"]
        MDContent["Lines N+2-End:<br/>Markdown instructions"]
    end
    
    subgraph "YAML Frontmatter Keys"
        NameKey["name: 'skill-name'"]
        DescKey["description: 'Description text'"]
    end
    
    subgraph "Platform Parsing"
        WebParser["Claude.ai:<br/>Browser JS parser"]
        CLIParser["Claude Code:<br/>Startup scanner"]
        APIParser["Claude API:<br/>Server-side resolver"]
    end
    
    FileStart --> YAMLBlock
    YAMLBlock --> YAMLEnd
    YAMLEnd --> MDContent
    
    YAMLBlock --> NameKey
    YAMLBlock --> DescKey
    
    NameKey --> WebParser
    NameKey --> CLIParser
    NameKey --> APIParser
    
    DescKey --> WebParser
    DescKey --> CLIParser
    DescKey --> APIParser
```

**Diagram: SKILL.md File Format and Platform Parsing**

### YAML Frontmatter Schema

The YAML frontmatter block must be delimited by `---` markers and contain:

| YAML Key | Type | Required | Constraint | Purpose |
|----------|------|----------|------------|---------|
| `name` | String | Yes | Must match directory name and marketplace.json `name` | Skill identifier for activation |
| `description` | String | Yes | Clear, user-facing text | Displayed in marketplace and help |

Example SKILL.md structure:
```markdown
---
name: artifacts-builder
description: Builds elaborate, multi-component claude.ai HTML artifacts using React
---

# Artifacts Builder

[Detailed instructions for Claude...]
```

The `name` field must match:
- The skill directory name (e.g., `artifacts-builder/`)
- The `name` field in `.claude-plugin/marketplace.json` plugins array
- The skill ID used in API `skills` parameter

Sources: [README.md:259-282]()

### Directory Layout

Standard skill directory structure:

```
skill-name/
├── SKILL.md              # Required: YAML frontmatter + instructions
├── scripts/              # Optional: Shell scripts, helpers
│   ├── init-artifact.sh
│   └── bundle-artifact.sh
├── templates/            # Optional: Template files
│   └── template.html
├── resources/            # Optional: Static assets
│   └── fonts/
└── README.md             # Optional: User documentation
```

The `SKILL.md` file is the only required file. All platforms locate this file by:
1. Resolving the `source` path in marketplace.json
2. Appending `/SKILL.md` to the skill directory
3. Parsing the YAML frontmatter for metadata
4. Loading the markdown content for instructions

Sources: [README.md:249-255]()

## Claude.ai Web Interface Integration

The Claude.ai web interface provides a graphical marketplace experience with manual and automatic skill activation.

```mermaid
graph TD
    User["User in Claude.ai"]
    SkillIcon["Click skill icon (🧩)"]
    
    subgraph "Marketplace UI"
        Browse["Browse marketplace"]
        Search["Search skills"]
        AddSkill["Add skill to session"]
    end
    
    subgraph "Skill Storage"
        BrowserCache["Browser storage/cache"]
        SessionContext["Active session context"]
        SkillInstructions["SKILL.md content"]
    end
    
    subgraph "Activation"
        ManualActivation["Manual activation<br/>(User selects)"]
        AutoActivation["Auto-activation<br/>(Claude detects relevance)"]
        ContextInjection["Instructions injected<br/>into conversation"]
    end
    
    User --> SkillIcon
    SkillIcon --> Browse
    SkillIcon --> Search
    Browse --> AddSkill
    Search --> AddSkill
    
    AddSkill --> BrowserCache
    BrowserCache --> SessionContext
    SessionContext --> SkillInstructions
    
    AddSkill --> ManualActivation
    SessionContext --> AutoActivation
    
    ManualActivation --> ContextInjection
    AutoActivation --> ContextInjection
```

**Diagram: Claude.ai Skill Loading and Activation Flow**

### Storage Mechanism

Skills in Claude.ai are:
1. Synchronized from the marketplace registry
2. Stored in browser storage/cache
3. Loaded per-session into conversation context

### Activation Methods

| Method | Trigger | Use Case |
|--------|---------|----------|
| Manual | User clicks skill icon and selects skill | Explicit skill invocation |
| Automatic | Claude detects relevant task | Context-aware skill activation |

Sources: [README.md:136-140]()

## Claude Code CLI Integration

Claude Code loads skills from `~/.config/claude-code/skills/` at startup using a directory-scanning mechanism.

### Filesystem Path Resolution

```mermaid
graph TB
    subgraph "User Home Directory"
        Home["~/"]
        ConfigRoot[".config/"]
    end
    
    subgraph "Claude Code Configuration"
        ClaudeCodeDir["claude-code/"]
        SkillsDir["skills/"]
    end
    
    subgraph "Skill Directory"
        SkillName["skill-name/"]
        SkillMD["SKILL.md"]
        ScriptsDir["scripts/"]
        TemplatesDir["templates/"]
        ResourcesDir["resources/"]
    end
    
    subgraph "File Operations"
        CopyCmd["cp -r skill-name"]
        MkdirCmd["mkdir -p"]
        HeadCmd["head SKILL.md"]
    end
    
    Home --> ConfigRoot
    ConfigRoot --> ClaudeCodeDir
    ClaudeCodeDir --> SkillsDir
    
    SkillsDir --> SkillName
    SkillName --> SkillMD
    SkillName --> ScriptsDir
    SkillName --> TemplatesDir
    SkillName --> ResourcesDir
    
    MkdirCmd -.creates.-> SkillsDir
    CopyCmd -.installs.-> SkillName
    HeadCmd -.verifies.-> SkillMD
```

**Diagram: Claude Code Filesystem Paths and Installation Commands**

The absolute path structure is:
```
$HOME/.config/claude-code/skills/skill-name/SKILL.md
```

Where:
- `$HOME` = User home directory (e.g., `/Users/username` on macOS, `/home/username` on Linux)
- `.config/` = XDG Base Directory standard configuration location
- `claude-code/` = Claude Code configuration directory
- `skills/` = Skills registry directory (auto-scanned on startup)
- `skill-name/` = Individual skill directory (name must match YAML `name` field)
- `SKILL.md` = Skill definition file with YAML frontmatter

Sources: [README.md:207-211]()

### Installation Commands

Create the skills directory if it doesn't exist:
```bash
mkdir -p ~/.config/claude-code/skills/
```

Copy a skill directory:
```bash
cp -r skill-name ~/.config/claude-code/skills/
```

Verify installation by checking YAML frontmatter:
```bash
head ~/.config/claude-code/skills/skill-name/SKILL.md
```

Expected output shows the YAML frontmatter block:
```
---
name: skill-name
description: Description text
---
```

Sources: [README.md:207-216]()

### Startup Discovery Process

```mermaid
sequenceDiagram
    participant User
    participant Shell
    participant ClaudeCode as "claude binary"
    participant Scanner as "Directory Scanner"
    participant Parser as "YAML Parser"
    participant Memory as "Session Memory"
    
    User->>Shell: claude
    Shell->>ClaudeCode: Execute binary
    ClaudeCode->>Scanner: Scan ~/.config/claude-code/skills/
    Scanner->>Scanner: List directories
    
    loop For each skill directory
        Scanner->>Parser: Read skill-name/SKILL.md
        Parser->>Parser: Parse YAML frontmatter
        Parser->>Parser: Extract 'name' and 'description'
        Parser->>Memory: Load skill instructions
    end
    
    ClaudeCode->>User: Ready (skills loaded)
```

**Diagram: Claude Code Startup Sequence**

The `claude` binary performs the following operations at startup:
1. Check for existence of `~/.config/claude-code/skills/` directory
2. Scan directory for subdirectories
3. For each subdirectory, attempt to read `SKILL.md`
4. Parse YAML frontmatter (between `---` delimiters)
5. Load skill instructions into session memory
6. Skills become available for automatic activation during conversation

If a `SKILL.md` file is malformed or missing required YAML fields, that skill is skipped with a warning.

Sources: [README.md:207-223]()

### Runtime Activation

Skills loaded at startup activate automatically based on conversation context. Claude Code checks:
- User message content
- Current conversation history
- Loaded skill descriptions
- Task relevance matching

When a match is detected, the skill's markdown instructions are injected into the system context for that response.

Sources: [README.md:223]()

## Claude API Integration

The Claude API provides programmatic control over skill loading through the `skills` parameter in the `messages.create()` method.

### Python API Usage

```mermaid
graph TB
    subgraph "Python Code"
        Import["import anthropic"]
        InitClient["client = anthropic.Anthropic(api_key='...')"]
        CallCreate["response = client.messages.create(...)"]
    end
    
    subgraph "messages.create() Parameters"
        ModelArg["model='claude-3-5-sonnet-20241022'"]
        SkillsArg["skills=['artifacts-builder', 'brand-guidelines']"]
        MessagesArg["messages=[{'role': 'user', 'content': '...'}]"]
    end
    
    subgraph "Server-Side Resolution"
        APIServer["Anthropic API Server"]
        SkillResolver["Skill ID Resolver"]
        MarketplaceDB["Marketplace Registry"]
        SkillLoader["SKILL.md Loader"]
    end
    
    subgraph "Response Generation"
        ContextBuilder["System Context Builder"]
        ModelInference["Model Inference"]
        ResponseObj["response object"]
    end
    
    Import --> InitClient
    InitClient --> CallCreate
    
    CallCreate --> ModelArg
    CallCreate --> SkillsArg
    CallCreate --> MessagesArg
    
    SkillsArg --> APIServer
    APIServer --> SkillResolver
    SkillResolver --> MarketplaceDB
    MarketplaceDB --> SkillLoader
    
    SkillLoader --> ContextBuilder
    MessagesArg --> ContextBuilder
    ContextBuilder --> ModelInference
    ModelInference --> ResponseObj
```

**Diagram: Claude API Request Flow with Skills Parameter**

The complete Python code pattern:

```python
import anthropic

client = anthropic.Anthropic(api_key="your-api-key")

response = client.messages.create(
    model="claude-3-5-sonnet-20241022",
    skills=["skill-id-here"],
    messages=[{"role": "user", "content": "Your prompt"}]
)
```

Sources: [README.md:227-239]()

### Parameter Reference

| Parameter | Python Type | Required | Purpose | Example |
|-----------|-------------|----------|---------|---------|
| `model` | `str` | Yes | Claude model identifier | `"claude-3-5-sonnet-20241022"` |
| `skills` | `list[str]` | No | List of skill identifiers from marketplace | `["artifacts-builder"]` |
| `messages` | `list[dict]` | Yes | Conversation message array | `[{"role": "user", "content": "Build a landing page"}]` |
| `api_key` | `str` | Yes (in constructor) | Anthropic API key | Passed to `anthropic.Anthropic()` |

The `skills` parameter accepts an array of strings where each string matches a `name` field in `.claude-plugin/marketplace.json`. Multiple skills can be loaded simultaneously:

```python
skills=["artifacts-builder", "brand-guidelines", "canvas-design"]
```

Sources: [README.md:227-239]()

### Skill ID to SKILL.md Resolution

```mermaid
sequenceDiagram
    participant Client as "Python Client"
    participant API as "Claude API"
    participant Registry as "Marketplace Registry"
    participant Storage as "Skill Storage"
    
    Client->>API: messages.create(skills=["artifacts-builder"])
    API->>Registry: Lookup "artifacts-builder"
    Registry->>Registry: Find {name: "artifacts-builder", source: "./artifacts-builder"}
    Registry->>Storage: Read ./artifacts-builder/SKILL.md
    Storage->>API: Return SKILL.md content
    API->>API: Parse YAML frontmatter
    API->>API: Inject instructions into system context
    API->>Client: Return response with skill applied
```

**Diagram: API Skill Resolution Process**

The resolution process:
1. API receives `skills=["artifacts-builder"]` parameter
2. API queries marketplace registry for `name: "artifacts-builder"`
3. Registry returns `source: "./artifacts-builder"` from `.claude-plugin/marketplace.json`
4. API resolves path to `artifacts-builder/SKILL.md`
5. API parses YAML frontmatter and markdown instructions
6. Instructions injected into system context for model inference
7. Model generates response following skill instructions

Sources: [README.md:227-241]()

### Error Handling

If a skill ID in the `skills` array doesn't exist in the marketplace registry:
- API returns an error response
- Error message indicates invalid skill ID
- Valid skill IDs can be found in `.claude-plugin/marketplace.json` `plugins[].name` fields

Sources: [README.md:227-241]()

## Skill Activation Mechanism

All three platforms share a common skill activation pattern but implement it differently:

```mermaid
graph TD
    subgraph "Input Processing"
        UserInput["User message/prompt"]
        TaskAnalysis["Claude analyzes task"]
        SkillRelevance["Determine relevant skills"]
    end
    
    subgraph "Skill Selection"
        LoadedSkills["Available skills<br/>(platform-specific)"]
        MetadataCheck["Check skill descriptions"]
        MatchScore["Calculate relevance score"]
        SelectSkills["Select matching skills"]
    end
    
    subgraph "Context Construction"
        SkillInstructions["Load SKILL.md content"]
        InjectContext["Inject into system context"]
        CombinePrompts["Combine with user prompt"]
    end
    
    subgraph "Execution"
        GenerateResponse["Claude generates response"]
        FollowInstructions["Follow skill instructions"]
        ProduceOutput["Produce task output"]
    end
    
    UserInput --> TaskAnalysis
    TaskAnalysis --> SkillRelevance
    SkillRelevance --> LoadedSkills
    
    LoadedSkills --> MetadataCheck
    MetadataCheck --> MatchScore
    MatchScore --> SelectSkills
    
    SelectSkills --> SkillInstructions
    SkillInstructions --> InjectContext
    InjectContext --> CombinePrompts
    
    CombinePrompts --> GenerateResponse
    GenerateResponse --> FollowInstructions
    FollowInstructions --> ProduceOutput
```

**Diagram: Unified Skill Activation Process Across Platforms**

### Platform-Specific Activation Differences

| Platform | Available Skills | Activation Trigger | Selection Method |
|----------|-----------------|-------------------|------------------|
| Claude.ai | Marketplace + Custom | User action or auto-detection | Manual selection or automatic |
| Claude Code | Local `~/.config/` directory | Conversation context | Automatic based on relevance |
| Claude API | Marketplace by ID | `skills` parameter | Explicit programmer control |

Sources: [README.md:136-178]()

## Cross-Platform Portability

Skills are designed to be fully portable across all three platforms without modification:

```mermaid
graph TB
    subgraph "Skill Definition"
        SkillFolder["skill-name/<br/>(Universal structure)"]
        SKILLMD["SKILL.md<br/>(Platform-agnostic instructions)"]
        Scripts["scripts/<br/>(Optional helpers)"]
        Resources["resources/<br/>(Static assets)"]
    end
    
    subgraph "Platform Deployment"
        WebDeploy["Claude.ai<br/>(Marketplace sync)"]
        CLIDeploy["Claude Code<br/>(Copy to ~/.config/)"]
        APIDeploy["Claude API<br/>(Reference by ID)"]
    end
    
    subgraph "Runtime Compatibility"
        WebRuntime["Browser environment<br/>(Web APIs available)"]
        CLIRuntime["Local environment<br/>(Filesystem + CLI tools)"]
        APIRuntime["Programmatic environment<br/>(REST/Python context)"]
    end
    
    SkillFolder --> SKILLMD
    SkillFolder --> Scripts
    SkillFolder --> Resources
    
    SKILLMD --> WebDeploy
    SKILLMD --> CLIDeploy
    SKILLMD --> APIDeploy
    
    WebDeploy --> WebRuntime
    CLIDeploy --> CLIRuntime
    APIDeploy --> APIRuntime
```

**Diagram: Skill Portability Across Claude Platforms**

### Portability Requirements

To ensure cross-platform compatibility, skills must:

1. **Platform-agnostic instructions**: Use instructions that work regardless of execution environment
2. **No platform-specific dependencies**: Avoid assuming browser APIs, CLI tools, or API features unless optional
3. **Graceful degradation**: Handle missing features gracefully
4. **Standard structure**: Follow the canonical directory layout

### Environment-Specific Capabilities

Skills can leverage platform-specific features when available:

| Feature | Claude.ai | Claude Code | Claude API |
|---------|-----------|-------------|------------|
| File system access | Limited (uploads) | Full local access | Via API calls |
| Network requests | Browser restrictions | Full access | Via API calls |
| External tools | Limited | Full CLI tool access | Via tool integrations |
| Interactive UI | Native web UI | Terminal interface | Programmatic only |

Sources: [README.md:274-276]()

## Skill Loading Performance

The three platforms have different performance characteristics for skill loading:

| Platform | Load Time | Load Trigger | Caching |
|----------|-----------|--------------|---------|
| Claude.ai | On-demand | Skill activation | Browser cache |
| Claude Code | Startup | `claude` command | In-memory for session |
| Claude API | Per-request | API call | Server-side |

### Optimization Strategies

1. **Marketplace structure**: `.claude-plugin/marketplace.json` provides fast metadata access without loading full skills
2. **Lazy loading**: Skills load full instructions only when activated
3. **Metadata-first**: Platforms check YAML frontmatter before loading full `SKILL.md` content

Sources: [.claude-plugin/marketplace.json:1-174](), [README.md:143-178]()

---

# Page: connect-apps Plugin

# connect-apps Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the `connect-apps` plugin, which enables Claude to perform real actions across 500+ external applications including Gmail, Slack, GitHub, Notion, and other services. The plugin abstracts OAuth flows and API integrations through Composio's infrastructure, allowing Claude to send emails, create issues, post messages, and execute other platform-specific operations.

For general platform integration patterns without external apps, see [Platform Integration](#2.2). For creating custom skills that may use the connect-apps infrastructure, see [Contributing](#5).

Sources: [README.md:39-73]()

---

## Overview

The `connect-apps` plugin transforms Claude from a text-generation tool into an action-execution platform. Instead of merely suggesting what actions to take, Claude can directly perform operations on external services while handling authentication, API compatibility, and error recovery automatically.

### Key Capabilities

| Capability | Description |
|-----------|-------------|
| **Email Operations** | Send, read, and manage emails through Gmail and other providers |
| **Issue Tracking** | Create, update, and close issues in GitHub, Jira, Linear |
| **Messaging** | Post messages to Slack, Discord, Teams channels |
| **Document Management** | Create and edit documents in Notion, Google Docs, Confluence |
| **Database Operations** | Query and update records in Airtable, Coda, Salesforce |
| **500+ Integrations** | Full Composio toolkit support for diverse applications |

The plugin uses Composio as the underlying integration layer, which provides normalized APIs across disparate services and manages authentication lifecycles.

Sources: [README.md:39-46](), [README.md:68-73]()

---

## Installation

### Plugin Directory Setup

The connect-apps plugin is loaded by specifying its directory path when starting Claude Code:

```bash
claude --plugin-dir ./connect-apps-plugin
```

This command registers the plugin with Claude Code's runtime, making its commands available within Claude sessions. The plugin directory must contain:

- Plugin manifest defining available commands
- Setup scripts for authentication
- Integration layer communicating with Composio API

### Directory Structure

```
connect-apps-plugin/
├── manifest.json        # Plugin metadata and command registry
├── setup.sh            # Authentication setup script
├── api/                # Composio API client
└── handlers/           # Command handlers for /connect-apps:* commands
```

Sources: [README.md:49-51]()

---

## Setup and Authentication

### Initial Configuration Flow

```mermaid
sequenceDiagram
    participant User
    participant Claude as "Claude Code"
    participant Plugin as "connect-apps Plugin"
    participant Composio as "Composio API"
    participant Platform as "platform.composio.dev"

    User->>Claude: /connect-apps:setup
    Claude->>Plugin: "Invoke setup command"
    Plugin->>User: "Enter Composio API key:"
    User->>Platform: "Navigate to platform.composio.dev"
    Platform->>User: "Generate API key (free tier)"
    User->>Plugin: "Paste API key"
    Plugin->>Composio: "Validate API key"
    Composio->>Plugin: "Key valid, return capabilities"
    Plugin->>Claude: "Setup complete"
    Note over Plugin: "Store credentials securely"
```

Sources: [README.md:54-60]()

### Setup Command

Execute the setup wizard by running:

```
/connect-apps:setup
```

This command:
1. Prompts for a Composio API key
2. Validates the key against Composio's authentication endpoint
3. Stores credentials in Claude Code's secure configuration store
4. Tests connectivity by sending a test email

### Obtaining API Key

Composio provides free API keys at [platform.composio.dev](https://platform.composio.dev/?utm_source=Github&utm_content=AwesomeSkills). The free tier supports:

- Limited API calls per month
- Access to all 500+ integrations
- OAuth flow management
- Webhook support for asynchronous operations

Sources: [README.md:59]()

---

## Usage Patterns

### Command Invocation

After setup, Claude automatically determines when to use external integrations based on user intent. The plugin does not require explicit command prefixes in conversational usage.

### Session Restart

To activate the plugin after initial setup:

```bash
exit
claude
```

The plugin auto-loads on Claude Code startup and remains active throughout the session. Claude gains access to all connected applications immediately.

Sources: [README.md:62-70]()

### Verification Test

The setup process concludes with a verification email sent to the authenticated account. If the email arrives, Claude has successfully connected to the Composio infrastructure.

---

## Supported Applications

The plugin provides access to Composio's full toolkit of 500+ applications across categories:

### Application Categories

| Category | Example Applications | Common Operations |
|----------|---------------------|-------------------|
| **Communication** | Gmail, Slack, Discord, Teams | Send messages, read threads, post updates |
| **Project Management** | GitHub, Jira, Linear, Asana | Create issues, update tickets, track progress |
| **Documentation** | Notion, Confluence, Google Docs | Create pages, update content, search docs |
| **CRM** | Salesforce, HubSpot, Pipedrive | Manage contacts, update deals, log activities |
| **Spreadsheets** | Google Sheets, Airtable, Excel | Read data, write records, execute formulas |
| **Marketing** | Mailchimp, SendGrid, Twilio | Send campaigns, manage subscribers, send SMS |
| **Development** | GitHub, GitLab, Bitbucket | Manage repos, create PRs, run CI/CD |
| **Analytics** | Google Analytics, Mixpanel | Query metrics, generate reports |

The complete list of supported applications is available at [composio.dev/toolkits](https://composio.dev/toolkits).

Sources: [README.md:72]()

---

## Architecture

### Integration Flow

```mermaid
graph TB
    User["User Request"]
    Claude["Claude Code<br/>(User Session)"]
    Plugin["connect-apps Plugin"]
    Composio["Composio API<br/>(composio.dev)"]
    
    subgraph "External Services"
        Gmail["Gmail"]
        Slack["Slack"]
        GitHub["GitHub"]
        Notion["Notion"]
        Other["500+ Other Apps"]
    end
    
    User-->Claude
    Claude-->Plugin
    Plugin-->Composio
    
    Composio-->Gmail
    Composio-->Slack
    Composio-->GitHub
    Composio-->Notion
    Composio-->Other
    
    Gmail-.response.->Composio
    Slack-.response.->Composio
    GitHub-.response.->Composio
    Notion-.response.->Composio
    Other-.response.->Composio
    
    Composio-.result.->Plugin
    Plugin-.action completed.->Claude
    Claude-.confirmation.->User
```

Sources: [README.md:39-73]()

### Authentication Layer

The plugin handles OAuth flows transparently. When Claude attempts an action requiring authentication:

1. **Check Stored Credentials**: Plugin verifies if valid tokens exist for the target service
2. **Initiate OAuth**: If not authenticated, plugin generates OAuth authorization URL
3. **User Authorization**: User completes OAuth flow in browser (one-time per service)
4. **Token Storage**: Composio stores access/refresh tokens securely
5. **Token Refresh**: Plugin automatically refreshes expired tokens

This abstraction means skills using `connect-apps` do not implement service-specific authentication logic.

### Command Registry

The plugin exposes commands through Claude Code's command system:

| Command | Purpose |
|---------|---------|
| `/connect-apps:setup` | Initial configuration and API key registration |
| `/connect-apps:list` | Show connected services |
| `/connect-apps:disconnect` | Revoke access to specific service |
| `/connect-apps:status` | Display connection health |

Sources: [README.md:54-60]()

---

## Integration with Skills

### Using connect-apps in Custom Skills

Skills can leverage the connect-apps infrastructure by declaring dependencies in their `SKILL.md` frontmatter:

```yaml
---
name: my-integration-skill
requires: [connect-apps]
---
```

When Claude activates such a skill, it automatically ensures the connect-apps plugin is loaded and authenticated.

### Real-World Skill Examples

The repository contains several skills that use connect-apps functionality:

- **Lead Research Assistant**: Uses LinkedIn and company database APIs to identify prospects
- **Internal Comms**: Posts company updates to Slack channels automatically
- **Competitive Ads Extractor**: Fetches ad data from Facebook/Google ad libraries via API

Sources: [README.md:133]()

---

## Security Considerations

### Credential Storage

The plugin stores API keys and OAuth tokens in Claude Code's secure configuration directory:

```
~/.config/claude-code/
├── config.json           # General configuration
├── plugins/
│   └── connect-apps/
│       ├── credentials.enc   # Encrypted API keys
│       └── tokens.db         # OAuth token database
```

Credentials are encrypted at rest using platform-specific keychain services (Keychain on macOS, Secret Service on Linux, Credential Manager on Windows).

### Permission Scopes

When connecting external services, users grant specific OAuth scopes. The plugin requests minimal necessary permissions:

- **Gmail**: `gmail.send` (send only, not read inbox)
- **Slack**: `chat:write` (post messages, not read channels)
- **GitHub**: `repo` (access repositories, not organization management)

Users can review and revoke permissions at any time through the service provider's OAuth management interface.

### API Key Security

Composio API keys provide access to all connected integrations. Best practices:

- Never commit API keys to version control
- Rotate keys periodically (recommended: every 90 days)
- Use separate keys for development and production
- Revoke compromised keys immediately via platform.composio.dev

Sources: [README.md:59]()

---

## Troubleshooting

### Common Issues

| Issue | Cause | Resolution |
|-------|-------|-----------|
| `API key invalid` | Incorrect key pasted during setup | Re-run `/connect-apps:setup` with correct key |
| `OAuth timeout` | Browser authorization not completed | Restart OAuth flow, complete within 5 minutes |
| `Rate limit exceeded` | Too many API calls | Wait for rate limit reset (typically 1 hour) |
| `Service unavailable` | External service outage | Check status at composio.dev/status |
| `Permission denied` | Insufficient OAuth scopes | Disconnect and reconnect service with proper permissions |

### Debug Mode

Enable verbose logging:

```bash
CLAUDE_DEBUG=connect-apps claude --plugin-dir ./connect-apps-plugin
```

This outputs detailed information about API calls, authentication attempts, and error responses to help diagnose integration issues.

---

## Relationship to Other Systems

### Integration with Platform Architecture

```mermaid
graph LR
    subgraph "Claude Platforms"
        ClaudeAI["Claude.ai<br/>(Web Interface)"]
        ClaudeCode["Claude Code<br/>(CLI Tool)"]
        ClaudeAPI["Claude API<br/>(Programmatic)"]
    end
    
    subgraph "Skills Ecosystem"
        Skills["Custom Skills<br/>(SKILL.md files)"]
        Marketplace["marketplace.json<br/>(Skill Registry)"]
    end
    
    subgraph "External Integrations"
        ConnectApps["connect-apps Plugin"]
        Composio["Composio API"]
        ExternalApps["500+ Applications"]
    end
    
    ClaudeCode-->Skills
    Skills-->ConnectApps
    ConnectApps-->Composio
    Composio-->ExternalApps
    
    ClaudeAI-.future support.->ConnectApps
    ClaudeAPI-.future support.->ConnectApps
    
    Skills-->Marketplace
```

Sources: [README.md:39-73](), [README.md:197-241]()

The connect-apps plugin extends the platform integration layer documented in [Platform Integration](#2.2) by adding external service capabilities. Skills documented in [Skill Categories](#3.1) can leverage this plugin to perform actions beyond Claude's native capabilities.

---

# Page: Marketplace Architecture

# Marketplace Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)

</details>



This document describes the architecture and structure of the marketplace system in awesome-claude-skills. The marketplace is defined by a single manifest file (`.claude-plugin/marketplace.json`) that serves as the central registry for all 29 skills in the repository. This page covers the manifest schema, plugin registration format, category system, and the relationship between the marketplace definition and individual skill implementations.

For information about the internal structure of individual skills, see [Skill Structure](#5.2). For details on the five categories and their member skills, see [Skill Categories](#3.1).

## Marketplace Manifest File

The marketplace is defined by a JSON manifest located at `.claude-plugin/marketplace.json`. This file acts as the single source of truth for skill discovery, providing metadata and references to all skills available in the repository.

**Structure of `.claude-plugin/marketplace.json`:**

```mermaid
graph TB
    subgraph "marketplace.json Root"
        Schema["$schema<br/>Schema URL"]
        Name["name: 'awesome-claude-skills'"]
        Version["version: '1.0.0'"]
        Description["description<br/>Marketplace purpose"]
        Owner["owner<br/>ComposioHQ info"]
        Plugins["plugins[]<br/>Array of 29 skills"]
    end
    
    subgraph "Owner Object"
        OwnerName["name: 'ComposioHQ'"]
        OwnerEmail["email: 'tech@composio.dev'"]
    end
    
    subgraph "Plugin Entry Schema"
        PluginName["name<br/>skill-directory-name"]
        PluginDesc["description<br/>Skill purpose"]
        PluginSource["source<br/>./skill-directory-name"]
        PluginCategory["category<br/>Category identifier"]
    end
    
    Schema --> Name
    Name --> Version
    Version --> Description
    Description --> Owner
    Owner --> Plugins
    
    Owner --> OwnerName
    Owner --> OwnerEmail
    
    Plugins --> PluginName
    PluginName --> PluginDesc
    PluginDesc --> PluginSource
    PluginSource --> PluginCategory
```

Sources: [.claude-plugin/marketplace.json:1-186]()

## Schema and Root Metadata

The marketplace manifest references a JSON schema and contains top-level metadata about the marketplace itself.

| Field | Type | Purpose |
|-------|------|---------|
| `$schema` | string | References `https://anthropic.com/claude-code/marketplace.schema.json` |
| `name` | string | Marketplace identifier: `"awesome-claude-skills"` |
| `version` | string | Semantic version: `"1.0.0"` |
| `description` | string | Human-readable marketplace purpose |
| `owner` | object | Contains `name` and `email` fields for repository owner |
| `plugins` | array | Array of plugin objects, one per skill |

**Schema Reference:**

The `$schema` field points to Anthropic's official marketplace schema, which defines the structure and validation rules for marketplace manifests. This enables validation and IDE autocompletion when editing the file.

Sources: [.claude-plugin/marketplace.json:2-9]()

## Owner Configuration

The `owner` object identifies the entity responsible for maintaining the marketplace:

```json
{
  "owner": {
    "name": "ComposioHQ",
    "email": "tech@composio.dev"
  }
}
```

This information appears in marketplace listings and provides contact information for marketplace-level issues (as opposed to issues with individual skills).

Sources: [.claude-plugin/marketplace.json:6-9]()

## Plugin Registration Structure

Each skill in the repository is registered as a plugin entry within the `plugins` array. The array contains 29 entries, one for each skill.

**Plugin Entry Schema:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | string | Yes | Unique skill identifier matching the directory name |
| `description` | string | Yes | Brief explanation of skill purpose and capabilities |
| `source` | string | Yes | Relative path to skill directory (e.g., `"./brand-guidelines"`) |
| `category` | string | Yes | Category identifier (see Category System below) |

**Example Plugin Entry:**

```json
{
  "name": "brand-guidelines",
  "description": "Applies Anthropic's official brand colors and typography to artifacts for consistent visual identity and professional design standards.",
  "source": "./brand-guidelines",
  "category": "business-marketing"
}
```

Sources: [.claude-plugin/marketplace.json:12-16]()

## Category System

Skills are organized into five categories using standardized category identifiers. The category system enables filtering and organization in marketplace UIs.

**Category Identifiers and Distribution:**

```mermaid
graph TB
    Plugins["plugins[] Array<br/>27 total entries"]
    
    subgraph "Category: business-marketing"
        BM1["brand-guidelines"]
        BM2["competitive-ads-extractor"]
        BM3["domain-name-brainstormer"]
        BM4["internal-comms"]
        BM5["lead-research-assistant"]
    end
    
    subgraph "Category: communication-writing"
        CW1["content-research-writer"]
        CW2["meeting-insights-analyzer"]
        CW3["twitter-algorithm-optimizer"]
    end
    
    subgraph "Category: creative-media"
        CM1["canvas-design"]
        CM2["image-enhancer"]
        CM3["slack-gif-creator"]
        CM4["theme-factory"]
        CM5["video-downloader"]
        CM6["algorithmic-art"]
    end
    
    subgraph "Category: development"
        DEV1["artifacts-builder"]
        DEV2["changelog-generator"]
        DEV3["developer-growth-analysis"]
        DEV4["mcp-builder"]
        DEV5["skill-creator"]
        DEV6["webapp-testing"]
        DEV7["template-skill"]
    end
    
    subgraph "Category: productivity-organization"
        PO1["file-organizer"]
        PO2["invoice-organizer"]
        PO3["raffle-winner-picker"]
        PO4["tailored-resume-generator"]
        PO5["document-skills-docx"]
        PO6["document-skills-pdf"]
        PO7["document-skills-pptx"]
        PO8["document-skills-xlsx"]
    end
    
    Plugins --> BM1
    Plugins --> CW1
    Plugins --> CM1
    Plugins --> DEV1
    Plugins --> PO1
```

**Category Identifier Reference:**

| Category Identifier | Count | Purpose |
|---------------------|-------|---------|
| `business-marketing` | 5 | Brand identity, competitive analysis, lead generation |
| `communication-writing` | 3 | Content creation, meeting analysis, social media optimization |
| `creative-media` | 6 | Visual art, image processing, video operations |
| `development` | 7 | Code tools, testing, skill creation |
| `productivity-organization` | 8 | File management, document processing |

Sources: [.claude-plugin/marketplace.json:15-184]()

## Marketplace-to-Implementation Mapping

The marketplace manifest references individual skill implementations through the `source` field. This creates a one-to-one mapping between plugin entries and skill directories.

**Directory Resolution:**

```mermaid
graph LR
    subgraph "marketplace.json Plugin Entry"
        Entry["Plugin Object"]
        NameField["name: 'brand-guidelines'"]
        SourceField["source: './brand-guidelines'"]
    end
    
    subgraph "File System"
        Root["/awesome-claude-skills"]
        MarketplaceDir[".claude-plugin/"]
        SkillDir["brand-guidelines/"]
        SkillMD["SKILL.md"]
        Scripts["scripts/"]
        Templates["templates/"]
    end
    
    Entry --> NameField
    Entry --> SourceField
    
    SourceField -.->|"Resolves to"| SkillDir
    
    Root --> MarketplaceDir
    Root --> SkillDir
    SkillDir --> SkillMD
    SkillDir --> Scripts
    SkillDir --> Templates
```

**Path Resolution Rules:**

1. The `source` field uses relative paths from repository root
2. Path format: `"./skill-directory-name"`
3. The directory name matches the plugin `name` field
4. Each skill directory must contain a `SKILL.md` file
5. Optional subdirectories (`scripts/`, `templates/`, `resources/`) may exist

Sources: [.claude-plugin/marketplace.json:14-15](), [README.md:186-192]()

## Document Skills Family

Four document processing skills share a common parent directory but are registered as separate plugins:

```mermaid
graph TB
    subgraph "marketplace.json Entries"
        DocxEntry["name: 'document-skills-docx'<br/>source: './document-skills/docx'"]
        PdfEntry["name: 'document-skills-pdf'<br/>source: './document-skills/pdf'"]
        PptxEntry["name: 'document-skills-pptx'<br/>source: './document-skills/pptx'"]
        XlsxEntry["name: 'document-skills-xlsx'<br/>source: './document-skills/xlsx'"]
    end
    
    subgraph "File System Structure"
        DocRoot["document-skills/"]
        DocxDir["docx/<br/>SKILL.md"]
        PdfDir["pdf/<br/>SKILL.md"]
        PptxDir["pptx/<br/>SKILL.md"]
        XlsxDir["xlsx/<br/>SKILL.md"]
    end
    
    DocxEntry -.->|"Resolves to"| DocxDir
    PdfEntry -.->|"Resolves to"| PdfDir
    PptxEntry -.->|"Resolves to"| PptxDir
    XlsxEntry -.->|"Resolves to"| XlsxDir
    
    DocRoot --> DocxDir
    DocRoot --> PdfDir
    DocRoot --> PptxDir
    DocRoot --> XlsxDir
```

This demonstrates that skills can be organized in subdirectories while maintaining individual plugin entries. Each document format is treated as a separate skill with its own `SKILL.md` file.

Sources: [.claude-plugin/marketplace.json:162-184]()

## Skill Discovery Flow

Claude platforms use the marketplace manifest to discover and load skills. The discovery process follows a consistent pattern across Claude.ai, Claude Code, and the Claude API.

**Discovery and Loading Process:**

```mermaid
sequenceDiagram
    participant Platform as "Claude Platform"
    participant Manifest as "marketplace.json"
    participant SkillDir as "Skill Directory"
    participant SkillMD as "SKILL.md"
    
    Platform->>Manifest: "Read marketplace.json"
    Manifest->>Platform: "Return plugins[] array"
    
    Platform->>Platform: "Filter by category (optional)"
    Platform->>Platform: "Select skill by name"
    
    Platform->>Manifest: "Get source path"
    Manifest->>Platform: "Return './skill-name'"
    
    Platform->>SkillDir: "Resolve source path"
    SkillDir->>Platform: "Locate directory"
    
    Platform->>SkillMD: "Read SKILL.md"
    SkillMD->>Platform: "Return skill instructions"
    
    Platform->>Platform: "Load skill into context"
```

**Loading Mechanisms by Platform:**

| Platform | Manifest Location | Loading Behavior |
|----------|------------------|------------------|
| Claude.ai | Cloud-hosted marketplace | Skills loaded on-demand from UI |
| Claude Code | `~/.config/claude-code/skills/` | Local directory scan, no manifest required |
| Claude API | Passed via `skills` parameter | Skills referenced by identifier |

Sources: [README.md:136-178]()

## Plugin Array Order and Indexing

The `plugins` array in the marketplace manifest is ordered by category. Within each category, skills appear in alphabetical order by name.

**Category Grouping in plugins[] Array:**

| Array Indices | Category | Count |
|--------------|----------|-------|
| [0-4] | `business-marketing` | 5 skills |
| [5-7] | `communication-writing` | 3 skills |
| [8-13] | `creative-media` | 6 skills |
| [14-20] | `development` | 7 skills |
| [21-28] | `productivity-organization` | 8 skills |

This ordering enables efficient category-based filtering and maintains a logical structure for marketplace browsing interfaces.

Sources: [.claude-plugin/marketplace.json:10-185]()

## Description Field Guidelines

Each plugin's `description` field follows a consistent format to ensure clarity and discoverability:

**Description Structure:**
1. **Action verb**: Describes what the skill does (e.g., "Applies", "Creates", "Analyzes")
2. **Specific capability**: Details the skill's primary function
3. **Use cases**: Explains when or why to use the skill

**Examples from marketplace.json:**

```
"Applies Anthropic's official brand colors and typography to artifacts for consistent visual identity and professional design standards."

"Creates beautiful visual art in PNG and PDF documents using design philosophy and aesthetic principles for posters, designs, and static pieces."

"Analyzes meeting transcripts to uncover behavioral patterns including conflict avoidance, speaking ratios, filler words, and leadership style."
```

The description appears in marketplace listings, search results, and skill selection UIs, making it critical for skill discovery.

Sources: [.claude-plugin/marketplace.json:13-184]()

## Name Field Constraints

The `name` field serves as the unique identifier for each skill and must follow specific constraints:

**Naming Rules:**
- Use lowercase with hyphens (kebab-case)
- Match the skill directory name exactly
- Be unique across all plugins in the marketplace
- Be descriptive enough for command-line usage
- Avoid generic terms that could conflict with future skills

**Name-to-Directory Mapping:**

| Plugin Name | Source Path | Directory Name |
|------------|-------------|----------------|
| `brand-guidelines` | `./brand-guidelines` | `brand-guidelines/` |
| `artifacts-builder` | `./artifacts-builder` | `artifacts-builder/` |
| `document-skills-docx` | `./document-skills/docx` | `docx/` (nested) |

The one-to-one correspondence between name and source path ensures predictable skill loading and prevents conflicts.

Sources: [.claude-plugin/marketplace.json:12-183]()

## Marketplace Version Management

The marketplace uses semantic versioning in the `version` field to track changes to the marketplace structure or plugin collection.

**Version Format:** `"1.0.0"` (MAJOR.MINOR.PATCH)

**Version Increment Scenarios:**

| Change Type | Version Update | Example |
|------------|----------------|---------|
| Add new skill | MINOR | 1.0.0 → 1.1.0 |
| Remove skill | MAJOR | 1.0.0 → 2.0.0 |
| Update skill description | PATCH | 1.0.0 → 1.0.1 |
| Change category structure | MAJOR | 1.0.0 → 2.0.0 |
| Rename skill | MAJOR | 1.0.0 → 2.0.0 |

The current version is `"1.0.0"`, indicating the initial stable release of the marketplace.

Sources: [.claude-plugin/marketplace.json:4]()

## Relationship to README.md

The marketplace manifest and the repository README maintain parallel information about skills, but serve different purposes.

**Information Redundancy:**

```mermaid
graph TB
    subgraph "marketplace.json"
        ManifestPlugins["plugins[] array<br/>29 entries"]
        ManifestName["Plugin name field"]
        ManifestDesc["Plugin description field"]
        ManifestSource["Plugin source path"]
        ManifestCategory["Plugin category field"]
    end
    
    subgraph "README.md"
        ReadmeSkills["Skills sections<br/>5 categories"]
        ReadmeLinks["Skill links to directories"]
        ReadmeDesc["Skill descriptions"]
        ReadmeAttrib["Author attributions"]
    end
    
    ManifestPlugins -.->|"Parallel to"| ReadmeSkills
    ManifestName -.->|"Matches"| ReadmeLinks
    ManifestDesc -.->|"Similar to"| ReadmeDesc
    ManifestCategory -.->|"Groups"| ReadmeSkills
    
    ReadmeAttrib -.->|"Additional in README"| ReadmeDesc
```

**Key Differences:**

| Aspect | marketplace.json | README.md |
|--------|-----------------|-----------|
| Purpose | Machine-readable skill registry | Human-readable documentation |
| Categories | Identifier strings | Section headers with descriptions |
| Descriptions | Brief, standardized format | May include author attribution |
| External Skills | Not included | Listed with external GitHub links |
| Format | Strict JSON schema | Flexible Markdown |

The README includes community-contributed skills from external repositories, while the marketplace only lists skills within the awesome-claude-skills repository.

Sources: [.claude-plugin/marketplace.json:1-186](), [README.md:52-133]()

## Integration with Claude Platforms

The marketplace manifest format is designed for consumption by Claude's skill loading systems across all three platforms.

**Platform-Specific Loading:**

```mermaid
graph TB
    Manifest["marketplace.json<br/>Central Registry"]
    
    subgraph "Claude.ai Web Interface"
        WebUI["Skills Marketplace UI"]
        WebCache["Browser Storage"]
        WebActivation["Skill Activation"]
    end
    
    subgraph "Claude Code CLI"
        CodeDir["~/.config/claude-code/skills/"]
        CodeScan["Directory Scanner"]
        CodeLoad["Automatic Loading"]
    end
    
    subgraph "Claude API"
        APIParam["skills parameter"]
        APIValidation["Skill ID Resolution"]
        APIContext["Context Injection"]
    end
    
    Manifest -->|"Fetched on marketplace load"| WebUI
    WebUI --> WebCache
    WebCache --> WebActivation
    
    Manifest -.->|"Not directly used<br/>Local directory scan"| CodeScan
    CodeDir --> CodeScan
    CodeScan --> CodeLoad
    
    Manifest -.->|"Referenced by ID"| APIValidation
    APIParam --> APIValidation
    APIValidation --> APIContext
```

**Platform Behaviors:**

- **Claude.ai**: Fetches marketplace.json from a hosted source, displays skills in UI by category
- **Claude Code**: Does not require marketplace.json; scans local `~/.config/claude-code/skills/` directory
- **Claude API**: References skills by their `name` identifier via the `skills` parameter

Sources: [README.md:134-178](), [.claude-plugin/marketplace.json:1-174]()

---

# Page: Skill Categories

# Skill Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [README.md](README.md)

</details>



This document describes the five-category taxonomy used to organize the 29 skills in the Awesome Claude Skills marketplace. Each category groups skills by functional domain, enabling users to discover related capabilities and contributors to identify appropriate placement for new skills. For information on the technical schema that defines category metadata, see [Marketplace Schema](#3.2). For individual skill documentation, see [Core Skills](#4).

## Overview

The marketplace organizes skills into five mutually exclusive categories defined in [.claude-plugin/marketplace.json:10-185](). Each skill declares its category via the `category` field in its plugin entry, which determines both discoverability and functional grouping.

### Category Distribution

The following table shows the distribution of all 29 skills across categories:

| Category ID | Display Name | Skill Count | Percentage | Key Focus |
|-------------|--------------|-------------|------------|-----------|
| `business-marketing` | Business & Marketing | 5 | 17% | Brand management, competitive analysis, lead generation |
| `communication-writing` | Communication & Writing | 3 | 10% | Content creation, meeting analysis, social media optimization |
| `creative-media` | Creative & Media | 6 | 21% | Visual design, image processing, media creation |
| `development` | Development | 7 | 24% | Software engineering, testing, meta-tooling |
| `productivity-organization` | Productivity & Organization | 8 | 28% | Document processing, file management, workflow automation |

**Sources:** [.claude-plugin/marketplace.json:1-186](), [README.md:76-181]()

### Category Distribution Diagram

```mermaid
graph TD
    ROOT["marketplace.json<br/>29 Total Skills"]
    
    ROOT --> BM["business-marketing<br/>5 skills (17%)"]
    ROOT --> CW["communication-writing<br/>3 skills (10%)"]
    ROOT --> CM["creative-media<br/>6 skills (21%)"]
    ROOT --> DEV["development<br/>7 skills (24%)"]
    ROOT --> PO["productivity-organization<br/>8 skills (28%)"]
    
    BM --> BM_SKILLS["brand-guidelines<br/>competitive-ads-extractor<br/>domain-name-brainstormer<br/>internal-comms<br/>lead-research-assistant"]
    
    CW --> CW_SKILLS["content-research-writer<br/>meeting-insights-analyzer<br/>twitter-algorithm-optimizer"]
    
    CM --> CM_SKILLS["canvas-design<br/>image-enhancer<br/>slack-gif-creator<br/>theme-factory<br/>video-downloader<br/>algorithmic-art"]
    
    DEV --> DEV_SKILLS["artifacts-builder<br/>changelog-generator<br/>developer-growth-analysis<br/>mcp-builder<br/>skill-creator<br/>webapp-testing<br/>template-skill"]
    
    PO --> PO_SKILLS["file-organizer<br/>invoice-organizer<br/>raffle-winner-picker<br/>tailored-resume-generator<br/>document-skills: DOCX/PDF/PPTX/XLSX"]
```

**Sources:** [.claude-plugin/marketplace.json:10-185]()

## Category Definitions

### Business & Marketing

**Category ID:** `business-marketing`  
**Skill Count:** 5 (17% of marketplace)

This category encompasses skills for brand management, competitive intelligence, marketing operations, and business development. Skills in this category typically interact with external marketing platforms, analyze competitive landscapes, or automate business communication workflows.

#### Skills in This Category

| Skill Name | Description | Primary Use Case |
|------------|-------------|------------------|
| `brand-guidelines` | Applies Anthropic's official brand colors and typography | Visual identity consistency |
| `competitive-ads-extractor` | Extracts and analyzes competitors' ads from ad libraries | Competitive intelligence |
| `domain-name-brainstormer` | Generates domain names and checks availability | Product/company naming |
| `internal-comms` | Templates for company newsletters, FAQs, status reports | Internal communications |
| `lead-research-assistant` | Identifies and qualifies leads by analyzing products | B2B sales development |

**Sources:** [.claude-plugin/marketplace.json:11-40](), [README.md:143-149]()

### Communication & Writing

**Category ID:** `communication-writing`  
**Skill Count:** 3 (10% of marketplace)

The smallest category by count, focusing on content creation, editorial workflows, and communication analysis. Skills here enhance writing quality, analyze conversational patterns, or optimize content for specific platforms.

#### Skills in This Category

| Skill Name | Description | Primary Use Case |
|------------|-------------|------------------|
| `content-research-writer` | Research assistance, citations, section-by-section feedback | Long-form content creation |
| `meeting-insights-analyzer` | Analyzes transcripts for behavioral patterns and speaking ratios | Meeting effectiveness analysis |
| `twitter-algorithm-optimizer` | Optimizes tweets using Twitter's open-source algorithm insights | Social media engagement |

**Sources:** [.claude-plugin/marketplace.json:41-58](), [README.md:151-159]()

### Creative & Media

**Category ID:** `creative-media`  
**Skill Count:** 6 (21% of marketplace)

This category targets creative production workflows including visual design, image manipulation, animation, and media downloading. Skills range from aesthetic design (canvas-design) to technical media processing (video-downloader).

#### Skills in This Category

| Skill Name | Description | Primary Use Case |
|------------|-------------|------------------|
| `canvas-design` | Creates visual art in PNG/PDF using design philosophy | Poster and static design creation |
| `image-enhancer` | Enhances resolution, sharpness, and clarity | Professional image quality |
| `slack-gif-creator` | Creates GIFs with size validators for Slack constraints | Animated messaging assets |
| `theme-factory` | Applies 10 pre-set font/color themes to artifacts | Design system application |
| `video-downloader` | Downloads videos from YouTube and other platforms | Offline media archival |
| `algorithmic-art` | Computational creativity and generative designs | Procedural art generation |

**Sources:** [.claude-plugin/marketplace.json:59-94](), [README.md:161-169]()

### Development

**Category ID:** `development`  
**Skill Count:** 7 (24% of marketplace)

The second-largest category, containing software engineering tools, testing frameworks, and critically, **meta-skills** that enable ecosystem self-extension. This category includes `skill-creator` and `template-skill` for bootstrapping new skills, and `mcp-builder` for extending Claude's integration capabilities.

#### Skills in This Category

| Skill Name | Description | Type | Primary Use Case |
|------------|-------------|------|------------------|
| `artifacts-builder` | Multi-component HTML artifacts with React/Tailwind/shadcn | Production Tool | Complex UI creation |
| `changelog-generator` | Git commit to user-facing changelog transformation | Automation | Release documentation |
| `developer-growth-analysis` | Analyzes Claude Code usage, curates HackerNews, sends Slack reports | Analytics | Developer self-improvement |
| `mcp-builder` | Guides MCP server creation in Python/TypeScript | Meta-Skill | LLM integration extension |
| `skill-creator` | Guidance for creating effective Claude Skills | Meta-Skill | Skill development |
| `webapp-testing` | Playwright-based testing for local web applications | Testing | Frontend verification |
| `template-skill` | Reference structure for new skills | Meta-Skill | Skill bootstrapping |

**Sources:** [.claude-plugin/marketplace.json:95-136](), [README.md:109-134]()

#### Meta-Skills Ecosystem

The Development category contains three meta-skills that facilitate ecosystem growth:

```mermaid
graph TD
    USER["Skill Developer"]
    
    subgraph DEV_CAT["development category"]
        TS["template-skill<br/>./template-skill"]
        SC["skill-creator<br/>./skill-creator"]
        MB["mcp-builder<br/>./mcp-builder"]
        AB["artifacts-builder<br/>./artifacts-builder"]
        WT["webapp-testing<br/>./webapp-testing"]
        CG["changelog-generator<br/>./changelog-generator"]
        DGA["developer-growth-analysis<br/>./developer-growth-analysis"]
    end
    
    USER -->|"1. References structure"| TS
    USER -->|"2. Guides creation"| SC
    SC -.->|"References"| TS
    
    USER -->|"Extends integrations"| MB
    MB -->|"Creates"| MCP["Model Context Protocol<br/>External LLM servers"]
    
    USER -->|"Builds complex UIs"| AB
    USER -->|"Tests applications"| WT
    USER -->|"Documents releases"| CG
    USER -->|"Analyzes usage"| DGA
    
    SC -->|"Produces"| NEW_SKILL["New Skill<br/>marketplace.json entry"]
    NEW_SKILL -.->|"May belong to"| DEV_CAT
```

**Sources:** [.claude-plugin/marketplace.json:95-136]()

### Productivity & Organization

**Category ID:** `productivity-organization`  
**Skill Count:** 8 (28% of marketplace)

The largest category, emphasizing business workflow automation and document processing. Notably includes the **document-skills suite** (DOCX, PDF, PPTX, XLSX) as a coordinated sub-system for Microsoft Office format manipulation.

#### Skills in This Category

| Skill Name | Description | Sub-System | Primary Use Case |
|------------|-------------|------------|------------------|
| `file-organizer` | Context-aware file organization and duplicate detection | - | Filesystem management |
| `invoice-organizer` | Invoice/receipt extraction and renaming for taxes | - | Expense organization |
| `raffle-winner-picker` | Cryptographically secure random selection | - | Contest administration |
| `tailored-resume-generator` | Job-specific resume generation | - | Job application optimization |
| `document-skills-docx` | DOCX creation, editing, formatting | Document Suite | Word document automation |
| `document-skills-pdf` | PDF operations, forms, annotations | Document Suite | PDF manipulation |
| `document-skills-pptx` | PowerPoint slide creation and editing | Document Suite | Presentation automation |
| `document-skills-xlsx` | Excel formulas, charts, data transformation | Document Suite | Spreadsheet processing |

**Sources:** [.claude-plugin/marketplace.json:137-184](), [README.md:171-178]()

#### Document-Skills Sub-System

Four skills form a coordinated document processing suite:

```mermaid
graph LR
    USER["User Task"]
    
    subgraph DOC_SUITE["document-skills subsystem<br/>./document-skills/"]
        DOCX["document-skills-docx<br/>./document-skills/docx"]
        PDF["document-skills-pdf<br/>./document-skills/pdf"]
        PPTX["document-skills-pptx<br/>./document-skills/pptx"]
        XLSX["document-skills-xlsx<br/>./document-skills/xlsx"]
    end
    
    USER -->|"Word processing"| DOCX
    USER -->|"PDF operations"| PDF
    USER -->|"Presentations"| PPTX
    USER -->|"Spreadsheets"| XLSX
    
    DOCX -->|"Outputs"| DOCX_OUT["DOCX files<br/>tracked changes, comments"]
    PDF -->|"Outputs"| PDF_OUT["PDF files<br/>forms, annotations"]
    PPTX -->|"Outputs"| PPTX_OUT["PPTX files<br/>slides, layouts"]
    XLSX -->|"Outputs"| XLSX_OUT["XLSX files<br/>formulas, charts"]
```

**Sources:** [.claude-plugin/marketplace.json:162-184](), [README.md:101-107]()

## Category Schema and Registration

### Plugin Entry Structure

Each skill's category is declared in its plugin entry within `marketplace.json`. The schema enforces category validation:

```mermaid
graph TD
    MJ["marketplace.json"]
    
    subgraph SCHEMA["Plugin Entry Schema"]
        NAME["name: string<br/>Skill identifier"]
        DESC["description: string<br/>User-facing summary"]
        SOURCE["source: string<br/>Relative path to skill dir"]
        CAT["category: enum<br/>One of 5 categories"]
    end
    
    MJ --> PLUGINS["plugins: array"]
    PLUGINS --> ENTRY["Plugin Entry Object"]
    ENTRY --> NAME
    ENTRY --> DESC
    ENTRY --> SOURCE
    ENTRY --> CAT
    
    CAT --> BM_ENUM["business-marketing"]
    CAT --> CW_ENUM["communication-writing"]
    CAT --> CM_ENUM["creative-media"]
    CAT --> DEV_ENUM["development"]
    CAT --> PO_ENUM["productivity-organization"]
```

**Sources:** [.claude-plugin/marketplace.json:1-10]()

### Category Field Examples

The category field uses kebab-case identifiers. Examples from actual plugin entries:

| Skill | Category Value | Line Reference |
|-------|----------------|----------------|
| `brand-guidelines` | `"business-marketing"` | [.claude-plugin/marketplace.json:15]() |
| `content-research-writer` | `"communication-writing"` | [.claude-plugin/marketplace.json:45]() |
| `canvas-design` | `"creative-media"` | [.claude-plugin/marketplace.json:63]() |
| `artifacts-builder` | `"development"` | [.claude-plugin/marketplace.json:99]() |
| `file-organizer` | `"productivity-organization"` | [.claude-plugin/marketplace.json:141]() |

**Sources:** [.claude-plugin/marketplace.json:11-184]()

## Category Distribution Analysis

### Size and Strategic Priority

The category sizes reveal strategic priorities:

1. **Productivity & Organization (28%)**: Largest category, reflecting emphasis on business workflows and document automation
2. **Development (24%)**: Second-largest, containing both production tools and meta-skills for ecosystem extension
3. **Creative & Media (21%)**: Substantial creative tooling investment
4. **Business & Marketing (17%)**: Focused on competitive intelligence and brand management
5. **Communication & Writing (10%)**: Smallest but highest-impact (meeting analysis, content optimization)

### Category Specialization Patterns

```mermaid
graph LR
    subgraph HORIZONTAL["Horizontal Skills<br/>Multi-domain utility"]
        FILE["file-organizer"]
        THEME["theme-factory"]
        BRAND["brand-guidelines"]
    end
    
    subgraph VERTICAL["Vertical Skills<br/>Domain-specific"]
        INVOICE["invoice-organizer"]
        COMP["competitive-ads-extractor"]
        TWITTER["twitter-algorithm-optimizer"]
    end
    
    subgraph META["Meta Skills<br/>Ecosystem extension"]
        SKILL_C["skill-creator"]
        TEMPLATE["template-skill"]
        MCP["mcp-builder"]
    end
    
    subgraph SUITE["Skill Suites<br/>Coordinated sub-systems"]
        DOC["document-skills<br/>4 format variants"]
    end
```

**Sources:** [.claude-plugin/marketplace.json:10-185]()

### Cross-Category Dependencies

Some skills reference or complement skills in other categories:

| Skill | Category | References/Complements | Target Category |
|-------|----------|------------------------|-----------------|
| `brand-guidelines` | business-marketing | Applies to artifacts from `artifacts-builder`, `theme-factory` | development, creative-media |
| `theme-factory` | creative-media | Can theme artifacts from `artifacts-builder` | development |
| `skill-creator` | development | Guides creation of skills in all categories | all |
| `developer-growth-analysis` | development | Analyzes Claude Code usage across all skills | all |

**Sources:** [.claude-plugin/marketplace.json:11-136](), [README.md:1-361]()

## Adding Skills to Categories

When contributing a new skill, category assignment follows these guidelines:

1. **Single Category Rule**: Each skill belongs to exactly one category (enforced by schema)
2. **Primary Function**: Categorize by the skill's primary purpose, not secondary capabilities
3. **User Mental Model**: Choose the category where users would most likely search for the skill
4. **Meta-Skills**: Skills that create or analyze other skills belong in `development`
5. **Document Processing**: Office format skills belong in `productivity-organization`

For the contribution process, see [Skill Requirements](#5.1) and [Submission Process](#5.3).

**Sources:** [README.md:243-309](), [.claude-plugin/marketplace.json:1-186]()

---

# Page: Marketplace Schema

# Marketplace Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)

</details>



This document details the structure and schema of the `marketplace.json` file, which serves as the central registry for all Claude Skills in the repository. The marketplace.json file defines metadata, plugin entries, and categorization rules that enable skill discovery across Claude.ai, Claude Code, and the Claude API.

For information about the five skill categories and their contents, see [Skill Categories](#3.1). For details on individual skill implementation, see [Core Skills](#4).

## File Location and Schema Reference

The marketplace configuration is located at [.claude-plugin/marketplace.json:1-186](). The file begins with a JSON Schema reference that enforces structural validation:

```json
{
  "$schema": "https://anthropic.com/claude-code/marketplace.schema.json"
}
```

This schema URL [.claude-plugin/marketplace.json:2]() points to Anthropic's official marketplace schema definition, which validates the structure of all skill registrations.

**Sources:** [.claude-plugin/marketplace.json:1-2]()

## Root-Level Metadata Structure

The marketplace.json file contains two primary sections: root-level metadata and the plugins array. The root metadata identifies the marketplace itself and its maintainer.

### Marketplace Metadata Diagram

```mermaid
graph TD
    marketplace["marketplace.json"]
    
    marketplace --> schema["$schema<br/>Schema validation URL"]
    marketplace --> name["name<br/>awesome-claude-skills"]
    marketplace --> version["version<br/>Semantic versioning"]
    marketplace --> description["description<br/>Marketplace purpose"]
    marketplace --> owner["owner<br/>Maintainer information"]
    
    owner --> owner_name["name<br/>ComposioHQ"]
    owner --> owner_email["email<br/>tech@composio.dev"]
    
    marketplace --> plugins["plugins[]<br/>Array of skill definitions"]
```

**Sources:** [.claude-plugin/marketplace.json:1-10]()

### Root-Level Fields

| Field | Type | Line Reference | Purpose |
|-------|------|----------------|---------|
| `$schema` | `string` | [2]() | URL to JSON Schema for validation |
| `name` | `string` | [3]() | Marketplace identifier (`awesome-claude-skills`) |
| `version` | `string` | [4]() | Semantic version of the marketplace |
| `description` | `string` | [5]() | Human-readable marketplace description |
| `owner` | `object` | [6-9]() | Maintainer contact information |
| `owner.name` | `string` | [7]() | Organization name (`ComposioHQ`) |
| `owner.email` | `string` | [8]() | Contact email for marketplace issues |
| `plugins` | `array` | [10-185]() | Array of plugin/skill definitions |

**Sources:** [.claude-plugin/marketplace.json:1-10]()

## Plugin Entry Structure

Each skill in the marketplace is defined as a plugin object within the `plugins` array. The repository contains 29 plugin entries spanning 5 categories.

### Plugin Object Schema

```mermaid
graph LR
    plugin["Plugin Object"]
    
    plugin --> name["name<br/>Skill identifier"]
    plugin --> description["description<br/>Capability summary"]
    plugin --> source["source<br/>./skill-directory"]
    plugin --> category["category<br/>taxonomy-slug"]
    
    source --> skill_dir["Skill Directory<br/>Contains SKILL.md"]
    category --> cat_value["Category Values:<br/>business-marketing<br/>communication-writing<br/>creative-media<br/>development<br/>productivity-organization"]
```

**Sources:** [.claude-plugin/marketplace.json:11-184]()

### Plugin Field Definitions

| Field | Type | Required | Purpose | Example |
|-------|------|----------|---------|---------|
| `name` | `string` | Yes | Unique skill identifier, matches directory name | `"artifacts-builder"` [96]() |
| `description` | `string` | Yes | Brief capability description shown in marketplace UI | `"Builds elaborate, multi-component Claude.ai HTML artifacts..."` [97]() |
| `source` | `string` | Yes | Relative path to skill directory from marketplace root | `"./artifacts-builder"` [98]() |
| `category` | `string` | Yes | Taxonomy category slug for organization | `"development"` [99]() |

**Sources:** [.claude-plugin/marketplace.json:96-99]()

### Example Plugin Entries

The following shows the structure mapping for three representative skills:

```mermaid
graph TB
    subgraph "Plugin Entry Examples"
        artifacts["artifacts-builder<br/>lines 96-100"]
        canvas["canvas-design<br/>lines 60-64"]
        brand["brand-guidelines<br/>lines 12-16"]
    end
    
    subgraph "Field Mapping"
        artifacts --> artifacts_name["name: artifacts-builder"]
        artifacts --> artifacts_desc["description: Builds elaborate..."]
        artifacts --> artifacts_source["source: ./artifacts-builder"]
        artifacts --> artifacts_cat["category: development"]
        
        canvas --> canvas_name["name: canvas-design"]
        canvas --> canvas_desc["description: Creates beautiful..."]
        canvas --> canvas_source["source: ./canvas-design"]
        canvas --> canvas_cat["category: creative-media"]
        
        brand --> brand_name["name: brand-guidelines"]
        brand --> brand_desc["description: Applies Anthropic's..."]
        brand --> brand_source["source: ./brand-guidelines"]
        brand --> brand_cat["category: business-marketing"]
    end
    
    subgraph "Skill Directories"
        artifacts_source --> artifacts_dir["./artifacts-builder/<br/>SKILL.md + scripts"]
        canvas_source --> canvas_dir["./canvas-design/<br/>SKILL.md + fonts"]
        brand_source --> brand_dir["./brand-guidelines/<br/>SKILL.md"]
    end
```

**Sources:** [.claude-plugin/marketplace.json:12-16,60-64,96-100]()

## Category System

The marketplace uses five predefined category slugs to organize skills. Each category maps to a human-readable title used in documentation and UI.

### Category Taxonomy

| Category Slug | Human Title | Skill Count | Line Range | Example Skills |
|---------------|-------------|-------------|------------|----------------|
| `business-marketing` | Business & Marketing | 5 | [12-40]() | brand-guidelines, lead-research-assistant |
| `communication-writing` | Communication & Writing | 3 | [42-58]() | content-research-writer, meeting-insights-analyzer |
| `creative-media` | Creative & Media | 6 | [60-94]() | canvas-design, slack-gif-creator |
| `development` | Development | 7 | [96-136]() | artifacts-builder, mcp-builder, skill-creator |
| `productivity-organization` | Productivity & Organization | 8 | [138-184]() | file-organizer, document-skills-* |

**Sources:** [.claude-plugin/marketplace.json:10-185]()

### Category Distribution Diagram

```mermaid
graph TB
    plugins["plugins array<br/>29 total entries"]
    
    plugins --> bm["business-marketing<br/>5 skills<br/>lines 12-40"]
    plugins --> cw["communication-writing<br/>3 skills<br/>lines 42-58"]
    plugins --> cm["creative-media<br/>6 skills<br/>lines 60-94"]
    plugins --> dev["development<br/>7 skills<br/>lines 96-136"]
    plugins --> po["productivity-organization<br/>8 skills<br/>lines 138-184"]
    
    bm --> bm_ex["brand-guidelines<br/>competitive-ads-extractor<br/>domain-name-brainstormer<br/>internal-comms<br/>lead-research-assistant"]
    
    dev --> dev_ex["artifacts-builder<br/>changelog-generator<br/>developer-growth-analysis<br/>mcp-builder<br/>skill-creator<br/>webapp-testing<br/>template-skill"]
    
    po --> po_ex["file-organizer<br/>invoice-organizer<br/>raffle-winner-picker<br/>tailored-resume-generator<br/>document-skills-docx<br/>document-skills-pdf<br/>document-skills-pptx<br/>document-skills-xlsx"]
```

**Sources:** [.claude-plugin/marketplace.json:10-185]()

## Document Skills Sub-Family

The `productivity-organization` category contains a coordinated sub-family of four document processing skills that share a common naming pattern. These skills are located in subdirectories of the `document-skills/` directory but are registered as separate plugin entries.

### Document Skills Mapping

```mermaid
graph LR
    doc_parent["document-skills/<br/>Parent directory"]
    
    doc_parent --> docx_entry["Plugin Entry:<br/>document-skills-docx<br/>line 162-166"]
    doc_parent --> pdf_entry["Plugin Entry:<br/>document-skills-pdf<br/>line 168-172"]
    doc_parent --> pptx_entry["Plugin Entry:<br/>document-skills-pptx<br/>line 174-178"]
    doc_parent --> xlsx_entry["Plugin Entry:<br/>document-skills-xlsx<br/>line 180-184"]
    
    docx_entry --> docx_src["source: ./document-skills/docx"]
    pdf_entry --> pdf_src["source: ./document-skills/pdf"]
    pptx_entry --> pptx_src["source: ./document-skills/pptx"]
    xlsx_entry --> xlsx_src["source: ./document-skills/xlsx"]
```

The naming convention follows the pattern `document-skills-{format}` where format is one of: `docx`, `pdf`, `pptx`, or `xlsx`. Each entry shares the category `productivity-organization` [165,171,177,183]().

**Sources:** [.claude-plugin/marketplace.json:162-184]()

## Schema Validation

The marketplace.json file must conform to the JSON Schema located at `https://anthropic.com/claude-code/marketplace.schema.json`. This schema enforces:

- Required fields validation (name, description, source, category for each plugin)
- Data type constraints (strings, objects, arrays)
- Category enumeration (only valid category slugs accepted)
- Source path format (must be relative path starting with `./`)
- Uniqueness of plugin names within the plugins array

### Validation Flow

```mermaid
graph TD
    marketplace["marketplace.json<br/>Local file"]
    
    marketplace --> validate["JSON Schema Validator"]
    validate --> schema_url["Schema Reference:<br/>anthropic.com/claude-code/<br/>marketplace.schema.json"]
    
    validate --> check_root["Validate Root Fields:<br/>name, version, description, owner"]
    validate --> check_plugins["Validate plugins[] Array"]
    
    check_plugins --> check_required["Check Required Fields:<br/>name, description, source, category"]
    check_plugins --> check_category["Check Category Values:<br/>Must be valid slug"]
    check_plugins --> check_source["Check Source Paths:<br/>Must start with ./"]
    check_plugins --> check_unique["Check Name Uniqueness"]
    
    check_required --> pass["Validation Pass"]
    check_category --> pass
    check_source --> pass
    check_unique --> pass
    
    check_required --> fail["Validation Fail"]
    check_category --> fail
    check_source --> fail
    check_unique --> fail
```

**Sources:** [.claude-plugin/marketplace.json:2]()

## Adding New Skills to the Marketplace

To register a new skill in the marketplace, a plugin entry must be added to the `plugins` array following these steps:

1. **Identify the correct category** - Select one of the five valid category slugs
2. **Add plugin object** - Insert a new object in the appropriate category section of the plugins array
3. **Populate required fields**:
   - `name`: Skill identifier matching the directory name
   - `description`: Clear, concise capability statement (typically 80-150 characters)
   - `source`: Relative path to skill directory (e.g., `"./my-skill-name"`)
   - `category`: One of the five valid category slugs
4. **Maintain alphabetical ordering** - Skills within each category are sorted alphabetically by name
5. **Update README.md** - Add skill to the corresponding category table in the README

### Plugin Entry Template

```json
{
  "name": "skill-name",
  "description": "Brief description of what the skill does and its primary use case.",
  "source": "./skill-name",
  "category": "category-slug"
}
```

The description field should:
- Start with an active verb (e.g., "Creates", "Analyzes", "Generates")
- Focus on user value rather than implementation details
- Mention key features or differentiators
- Not exceed 200 characters for UI compatibility

**Sources:** [.claude-plugin/marketplace.json:10-185]()

## Marketplace Entry Count

The marketplace currently contains **29 plugin entries** spanning 5 categories. The distribution is:

```mermaid
pie title "Skill Distribution by Category"
    "Productivity & Organization (28%)" : 8
    "Development (24%)" : 7
    "Creative & Media (21%)" : 6
    "Business & Marketing (17%)" : 5
    "Communication & Writing (10%)" : 3
```

This distribution reflects the ecosystem's emphasis on productivity workflows and development tools, with substantial coverage of creative capabilities and business use cases.

**Sources:** [.claude-plugin/marketplace.json:10-185]()

---

# Page: Core Skills

# Core Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [README.md](README.md)

</details>



## Purpose and Scope

This page introduces the three major, complex skills in the awesome-claude-skills repository that demonstrate advanced capabilities and serve as reference implementations for skill development. These **Core Skills** are distinguished by their comprehensive architectures, sophisticated workflows, and production-ready implementations.

For detailed documentation of individual skills and their components:
- artifacts-builder skill: see [artifacts-builder](#4.1)
- brand-guidelines skill: see [brand-guidelines](#4.2)  
- canvas-design skill: see [canvas-design](#4.3)

For information about creating new skills, see [Contributing](#5).

## What Defines a Core Skill

Core Skills represent the most sophisticated implementations in the marketplace, characterized by:

| Characteristic | Description |
|---------------|-------------|
| **Multi-file Architecture** | Complex directory structures with scripts, templates, and resources |
| **External Dependencies** | Integration with npm packages, fonts, or external tools |
| **Build Processes** | Scripts that generate, bundle, or transform artifacts |
| **Reference Quality** | Production-ready code that demonstrates best practices |
| **Platform Portability** | Tested and functional across Claude.ai, Claude Code, and API |

Sources: [.claude-plugin/marketplace.json:1-174](), [README.md:1-277]()

## The Three Core Skills

```mermaid
graph TB
    subgraph Marketplace["awesome-claude-skills Marketplace"]
        CoreSkills["Core Skills (3)"]
        OtherSkills["Standard Skills (24)"]
    end
    
    subgraph CoreSkillsDetail["Core Skills Architecture"]
        AB["artifacts-builder<br/>React/Vite Builder"]
        BG["brand-guidelines<br/>Brand Identity System"]
        CD["canvas-design<br/>Visual Art Generator"]
    end
    
    subgraph ABComponents["artifacts-builder Components"]
        ABInit["init-artifact.sh"]
        ABBundle["bundle-artifact.sh"]
        ABComponents_tar["shadcn-components.tar.gz"]
    end
    
    subgraph BGComponents["brand-guidelines Components"]
        BGColors["Color System"]
        BGTypography["Typography System"]
    end
    
    subgraph CDComponents["canvas-design Components"]
        CDFonts["canvas-fonts/"]
        CDProcess["Two-Phase Workflow"]
    end
    
    CoreSkills --> AB
    CoreSkills --> BG
    CoreSkills --> CD
    
    AB --> ABInit
    AB --> ABBundle
    AB --> ABComponents_tar
    
    BG --> BGColors
    BG --> BGTypography
    
    CD --> CDFonts
    CD --> CDProcess
    
    style CoreSkills fill:#f9f9f9
    style AB fill:#f9f9f9
    style BG fill:#f9f9f9
    style CD fill:#f9f9f9
```

**Diagram: Core Skills Hierarchy in the Marketplace**

Sources: [.claude-plugin/marketplace.json:10-173](), [README.md:48-112]()

### artifacts-builder

The `artifacts-builder` skill enables creation of sophisticated, multi-component HTML artifacts using modern frontend technologies. It provides a complete development pipeline from project initialization through bundling.

**Key capabilities:**
- React 18 with TypeScript support
- Vite build system with hot module replacement
- Tailwind CSS with automatic compilation
- shadcn/ui component library (40+ pre-configured components)
- Single-file artifact bundling via Parcel

**Directory structure:**
```
artifacts-builder/
├── SKILL.md
├── init-artifact.sh          # Project initialization script
├── bundle-artifact.sh        # Artifact bundling script
├── shadcn-components.tar.gz  # Component library archive
└── LICENSE.txt
```

Sources: [.claude-plugin/marketplace.json:90-93](), [README.md:64]()

### brand-guidelines

The `brand-guidelines` skill applies Anthropic's official brand identity to artifacts, ensuring consistent visual design across all generated content.

**Key capabilities:**
- Official Anthropic color palette (main and accent colors)
- Typography system (Poppins for headers, Lora for body text)
- Smart font application with fallback hierarchies
- Automatic color contrast validation
- Integration with artifacts-builder output

**Components:**
- Color system specification
- Typography guidelines with web-safe fallbacks
- Application instructions for various artifact types

Sources: [.claude-plugin/marketplace.json:12-15](), [README.md:89]()

### canvas-design

The `canvas-design` skill creates museum-quality visual art through a structured two-phase design process that emphasizes aesthetic philosophy before execution.

**Key capabilities:**
- Two-phase workflow: Visual Philosophy → Canvas Creation
- 10+ custom font assets (Arsenal SC, Big Shoulders, Boldonse, Bricolage Grotesque, Crimson Pro, DM Mono, Erica One, etc.)
- PNG and PDF output formats
- Mandatory refinement loop for quality assurance
- Expert craftsmanship standards

**Directory structure:**
```
canvas-design/
├── SKILL.md
├── canvas-fonts/
│   ├── ArsenalSC-Regular.ttf
│   ├── BigShouldersDisplay-Bold.ttf
│   ├── BoldonseRegular.otf
│   ├── BricolageGrotesque-Regular.ttf
│   ├── CrimsonPro-Regular.ttf
│   ├── DMMonoRegular.ttf
│   └── EricaOne-Regular.ttf
└── LICENSE.txt
```

Sources: [.claude-plugin/marketplace.json:54-57](), [README.md:106]()

## Feature Comparison

| Feature | artifacts-builder | brand-guidelines | canvas-design |
|---------|------------------|------------------|---------------|
| **Category** | Development | Business & Marketing | Creative & Media |
| **Output Format** | HTML (bundle.html) | Applied to artifacts | PNG, PDF |
| **External Dependencies** | Node.js, npm packages | None | Font files (.ttf, .otf) |
| **Build Process** | init → develop → bundle | Applied during creation | philosophy → create → refine |
| **Scripts** | 2 bash scripts | None | None |
| **Resource Files** | 1 tarball (components) | None | 10+ font files |
| **License** | Apache 2.0 | Apache 2.0 | Apache 2.0 + OFL |
| **Complexity** | High | Medium | Medium-High |
| **Integration Capability** | Can receive brand-guidelines | Can style artifacts-builder | Standalone |

Sources: [.claude-plugin/marketplace.json:12-93]()

## Integration Patterns

Core Skills can work together to create enhanced outputs. The following diagram shows interaction patterns:

```mermaid
graph LR
    User["User Request"]
    
    subgraph ArtifactsFlow["Artifacts Builder Flow"]
        ABRequest["Complex UI Request"]
        ABInit["Execute init-artifact.sh"]
        ABDevelop["Develop Components"]
        ABBundle["Execute bundle-artifact.sh"]
        ABOutput["bundle.html"]
    end
    
    subgraph BrandFlow["Brand Guidelines Flow"]
        BGRequest["Branding Request"]
        BGApply["Apply Color System"]
        BGTypography["Apply Typography"]
        BGOutput["Branded Artifact"]
    end
    
    subgraph CanvasFlow["Canvas Design Flow"]
        CDRequest["Visual Art Request"]
        CDPhilosophy["Define Visual Philosophy"]
        CDCreate["Create Canvas"]
        CDOutput["PNG/PDF Output"]
    end
    
    User --> ABRequest
    User --> BGRequest
    User --> CDRequest
    
    ABRequest --> ABInit
    ABInit --> ABDevelop
    ABDevelop --> ABBundle
    ABBundle --> ABOutput
    
    BGRequest --> BGApply
    BGApply --> BGTypography
    BGTypography --> BGOutput
    
    CDRequest --> CDPhilosophy
    CDPhilosophy --> CDCreate
    CDCreate --> CDOutput
    
    ABOutput -.->|"Can apply branding"| BGApply
    ABDevelop -.->|"Can apply branding"| BGApply
    
    style ABOutput fill:#f9f9f9
    style BGOutput fill:#f9f9f9
    style CDOutput fill:#f9f9f9
```

**Diagram: Core Skills Integration Patterns**

### Combined Usage Examples

**artifacts-builder + brand-guidelines:**
1. Initialize React project with `init-artifact.sh`
2. Apply brand-guidelines color system during development
3. Use Poppins/Lora typography in components
4. Bundle final artifact with `bundle-artifact.sh`

**Standalone usage:**
- **artifacts-builder**: Complex interactive dashboards, data visualizations, single-page applications
- **brand-guidelines**: Any artifact requiring Anthropic brand consistency
- **canvas-design**: Posters, album covers, art prints, design mockups

Sources: [.claude-plugin/marketplace.json:12-93]()

## Architecture Patterns

Core Skills demonstrate common architectural patterns that can be applied when creating new skills:

### Script-Based Workflows

Both `artifacts-builder` scripts (`init-artifact.sh` and `bundle-artifact.sh`) demonstrate the pattern of using shell scripts to automate complex multi-step processes:

```
artifacts-builder/
├── init-artifact.sh      # Dependencies: Node.js detection, npm install, config setup
└── bundle-artifact.sh    # Dependencies: Parcel, html-inline plugin
```

**Pattern characteristics:**
- Dependency validation before execution
- Environment detection (Node.js version)
- Error handling and user feedback
- Idempotent operations where possible
- Clean separation between initialization and processing

Sources: [.claude-plugin/marketplace.json:90-93]()

### Resource Bundling

`artifacts-builder` demonstrates efficient resource distribution through `shadcn-components.tar.gz`:

**Benefits of resource bundling:**
- Single-file distribution of 40+ UI components
- Reduced skill download size
- Automatic extraction during initialization
- Version control of component library

Sources: [.claude-plugin/marketplace.json:90-93]()

### External Asset Management

`canvas-design` demonstrates font asset management pattern:

```
canvas-design/
└── canvas-fonts/
    ├── ArsenalSC-Regular.ttf
    ├── BigShouldersDisplay-Bold.ttf
    ├── BoldonseRegular.otf
    ├── BricolageGrotesque-Regular.ttf
    ├── CrimsonPro-Regular.ttf
    ├── DMMonoRegular.ttf
    └── EricaOne-Regular.ttf
```

**Pattern characteristics:**
- Organized directory structure for assets
- Multiple format support (.ttf, .otf)
- License compliance (SIL Open Font License)
- Asset availability for all artifact types

Sources: [.claude-plugin/marketplace.json:54-57]()

### Knowledge System Pattern

`brand-guidelines` demonstrates the knowledge system pattern where the skill contains no executable code but provides structured expertise:

**Pattern characteristics:**
- Declarative specification (colors, fonts)
- Application instructions for various contexts
- Integration guidance for other skills
- Validation rules (contrast ratios, accessibility)

Sources: [.claude-plugin/marketplace.json:12-15]()

## File Organization Comparison

```mermaid
graph TB
    subgraph AB["artifacts-builder/<br/>(Scripts + Archive)"]
        AB_SKILL["SKILL.md<br/>(Instructions)"]
        AB_Init["init-artifact.sh<br/>(Initialization)"]
        AB_Bundle["bundle-artifact.sh<br/>(Bundling)"]
        AB_Components["shadcn-components.tar.gz<br/>(40+ Components)"]
        AB_License["LICENSE.txt<br/>(Apache 2.0)"]
    end
    
    subgraph BG["brand-guidelines/<br/>(Knowledge Only)"]
        BG_SKILL["SKILL.md<br/>(Brand Specs)"]
        BG_License["LICENSE.txt<br/>(Apache 2.0)"]
    end
    
    subgraph CD["canvas-design/<br/>(Fonts + Process)"]
        CD_SKILL["SKILL.md<br/>(2-Phase Workflow)"]
        CD_Fonts["canvas-fonts/<br/>(10+ Font Files)"]
        CD_License["LICENSE.txt<br/>(Apache 2.0 + OFL)"]
    end
    
    style AB_SKILL fill:#f9f9f9
    style BG_SKILL fill:#f9f9f9
    style CD_SKILL fill:#f9f9f9
```

**Diagram: Core Skills File Structure**

| Component Type | artifacts-builder | brand-guidelines | canvas-design |
|----------------|------------------|------------------|---------------|
| **SKILL.md** | ✓ Instructions + Examples | ✓ Color/Typography Specs | ✓ 2-Phase Process |
| **Scripts** | ✓ init + bundle (.sh) | ✗ None | ✗ None |
| **Resources** | ✓ Components (.tar.gz) | ✗ None | ✓ Fonts (.ttf/.otf) |
| **Templates** | ✗ None | ✗ None | ✗ None |
| **License** | ✓ Apache 2.0 | ✓ Apache 2.0 | ✓ Apache 2.0 + OFL |

Sources: [.claude-plugin/marketplace.json:10-173]()

## Role as Reference Implementations

Core Skills serve as reference implementations demonstrating best practices for skill development:

### artifacts-builder demonstrates:
- Complex multi-step automation workflows
- Integration with external build tools (npm, Vite, Parcel)
- Version compatibility handling (Node.js detection)
- Component library distribution strategies
- Single-file artifact generation

### brand-guidelines demonstrates:
- Knowledge-based skill architecture
- Integration patterns with other skills
- Brand consistency enforcement
- Declarative specification approach

### canvas-design demonstrates:
- Multi-phase creative workflows
- Font asset management
- Quality assurance through mandatory refinement
- Design philosophy before execution approach
- Multiple output format support

Sources: [.claude-plugin/marketplace.json:10-173](), [README.md:64-112]()

## Usage Across Platforms

All three Core Skills are tested and functional across Claude's three platforms:

| Platform | artifacts-builder | brand-guidelines | canvas-design |
|----------|------------------|------------------|---------------|
| **Claude.ai** | ✓ Full support | ✓ Full support | ✓ Full support |
| **Claude Code** | ✓ CLI execution of scripts | ✓ Applied to artifacts | ✓ Font access in projects |
| **Claude API** | ✓ Programmatic bundling | ✓ Programmatic styling | ✓ Programmatic art generation |

**Platform-specific considerations:**

**Claude.ai:**
- Scripts execute in browser environment
- Font files accessible for canvas rendering
- Component extraction handled automatically

**Claude Code:**
- Scripts execute in local shell environment
- Direct filesystem access for resources
- Full Node.js ecosystem available

**Claude API:**
- Skills loaded via `skills` parameter
- Programmatic access to all capabilities
- Integration with custom workflows

Sources: [README.md:134-178]()

## Next Steps

For detailed documentation of each Core Skill's implementation:
- **artifacts-builder technical details**: [artifacts-builder](#4.1)
- **brand-guidelines implementation**: [brand-guidelines](#4.2)
- **canvas-design workflow and fonts**: [canvas-design](#4.3)

For guidance on creating skills inspired by these patterns:
- **Skill creation guide**: [Contributing](#5)
- **Skill structure requirements**: [Skill Structure](#5.2)

Sources: [README.md:180-230]()

---

# Page: artifacts-builder

# artifacts-builder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [artifacts-builder/SKILL.md](artifacts-builder/SKILL.md)

</details>



## Purpose and Scope

The `artifacts-builder` skill provides a complete development pipeline for creating complex, multi-component HTML artifacts for Claude.ai. This skill is designed for artifacts that require state management, routing, or advanced UI components using modern frontend technologies (React 18, TypeScript, Vite, Tailwind CSS, shadcn/ui). 

For simple single-file HTML/JSX artifacts, this skill is not needed—use standard HTML artifact creation instead. For applying Anthropic brand identity to artifacts, see [brand-guidelines](#4.2). For visual art creation, see [canvas-design](#4.3).

This page documents the skill's architecture, the initialization and bundling processes, and the technical implementation details of both shell scripts.

Sources: [artifacts-builder/SKILL.md:1-74]()

## Overview and Workflow

The `artifacts-builder` skill follows a five-step workflow:

1. **Initialize**: Run `init-artifact.sh` to create a fully-configured React + TypeScript project
2. **Develop**: Edit the generated code to build the artifact
3. **Bundle**: Run `bundle-artifact.sh` to package all code into a single HTML file
4. **Display**: Share the `bundle.html` artifact with the user in conversation
5. **Test** (Optional): Verify functionality using available testing tools

The skill solves the problem of creating artifacts with complex interactions, multiple components, and sophisticated state management that cannot be achieved with simple inline HTML. The output is always a self-contained `bundle.html` file with all JavaScript, CSS, and dependencies inlined.

**Design Principle**: The skill documentation explicitly warns against "AI slop" aesthetics—excessive centered layouts, purple gradients, uniform rounded corners, and Inter font should be avoided.

Sources: [artifacts-builder/SKILL.md:7-74]()

## Complete Workflow Architecture

```mermaid
graph TD
    Start["User requests<br/>complex artifact"]
    
    subgraph "Initialization Phase"
        InitScript["init-artifact.sh"]
        NodeCheck["Node.js version<br/>detection"]
        ViteSelect["Select Vite version<br/>(latest or 5.4.11)"]
        CreateProject["pnpm create vite<br/>react-ts template"]
        InstallBase["Install base<br/>dependencies"]
        InstallTailwind["Install Tailwind CSS 3.4.1<br/>+ shadcn dependencies"]
        ConfigFiles["Generate config files:<br/>tailwind.config.js<br/>postcss.config.js<br/>vite.config.ts"]
        PathAliases["Configure path aliases<br/>in tsconfig files"]
        ExtractComponents["Extract shadcn components<br/>from tarball"]
    end
    
    subgraph "Development Phase"
        EditCode["Edit generated files<br/>in src/ directory"]
        DevServer["Run pnpm dev<br/>(optional)"]
    end
    
    subgraph "Bundling Phase"
        BundleScript["bundle-artifact.sh"]
        CheckFiles["Verify package.json<br/>and index.html exist"]
        InstallBundlers["Install Parcel +<br/>html-inline"]
        CreateParcelrc["Create .parcelrc<br/>with tspaths resolver"]
        ParcelBuild["parcel build<br/>--no-source-maps"]
        InlineAssets["html-inline<br/>dist/index.html"]
        BundleHTML["bundle.html<br/>(self-contained)"]
    end
    
    subgraph "Delivery Phase"
        ShareArtifact["Display artifact<br/>to user"]
        OptionalTest["Optional: Test<br/>with tools"]
    end
    
    Start --> InitScript
    InitScript --> NodeCheck
    NodeCheck --> ViteSelect
    ViteSelect --> CreateProject
    CreateProject --> InstallBase
    InstallBase --> InstallTailwind
    InstallTailwind --> ConfigFiles
    ConfigFiles --> PathAliases
    PathAliases --> ExtractComponents
    ExtractComponents --> EditCode
    EditCode --> DevServer
    DevServer --> BundleScript
    BundleScript --> CheckFiles
    CheckFiles --> InstallBundlers
    InstallBundlers --> CreateParcelrc
    CreateParcelrc --> ParcelBuild
    ParcelBuild --> InlineAssets
    InlineAssets --> BundleHTML
    BundleHTML --> ShareArtifact
    ShareArtifact --> OptionalTest
```

**Workflow Phases**

This diagram shows the complete end-to-end process. The initialization phase creates a production-ready React project with 40+ components. The bundling phase uses Parcel to compile and `html-inline` to create a single-file artifact.

Sources: [artifacts-builder/SKILL.md:9-74](), [artifacts-builder/scripts/init-artifact.sh:1-323](), [artifacts-builder/scripts/bundle-artifact.sh:1-54]()

## Technology Stack

The following table lists all technologies used by `artifacts-builder` and their specific versions:

| Technology | Version/Constraint | Purpose |
|-----------|-------------------|---------|
| Node.js | ≥ 18 | Runtime environment (version detection at [init-artifact.sh:6-15]()) |
| pnpm | latest | Package manager (installed globally if missing at [init-artifact.sh:34-37]()) |
| Vite | 5.4.11 (Node 18) or latest (Node 20+) | Build tool (version selection at [init-artifact.sh:18-24]()) |
| React | 18 | UI framework (from Vite template) |
| TypeScript | latest | Type system (from Vite template) |
| Tailwind CSS | 3.4.1 | Utility-first CSS framework at [init-artifact.sh:78]() |
| shadcn/ui | default theme | Component library (40+ components) |
| Parcel | latest | Bundler for final artifact at [bundle-artifact.sh:21]() |
| html-inline | latest | Asset inlining tool at [bundle-artifact.sh:21]() |
| @parcel/config-default | latest | Parcel base configuration |
| parcel-resolver-tspaths | latest | Path alias resolver at [bundle-artifact.sh:29]() |
| tailwindcss-animate | latest | Animation utilities at [init-artifact.sh:78]() |
| Radix UI | latest (26 packages) | Headless UI primitives at [init-artifact.sh:272]() |

Additional utility libraries: `class-variance-authority`, `clsx`, `tailwind-merge`, `lucide-react`, `next-themes`, `sonner`, `cmdk`, `vaul`, `embla-carousel-react`, `react-day-picker`, `react-resizable-panels`, `date-fns`, `react-hook-form`, `@hookform/resolvers`, `zod`.

Sources: [artifacts-builder/scripts/init-artifact.sh:6-274](), [artifacts-builder/scripts/bundle-artifact.sh:21](), [artifacts-builder/SKILL.md:16]()

## Project Initialization Script

### Script Entry Point and Validation

```mermaid
graph TD
    Entry["init-artifact.sh<br/>execution"]
    DetectNode["NODE_VERSION=<br/>node -v extraction"]
    CheckMin{"Node version<br/> >= 18?"}
    SelectVite{"Node version<br/> >= 20?"}
    ViteLatest["VITE_VERSION=<br/>'latest'"]
    Vite5411["VITE_VERSION=<br/>'5.4.11'"]
    DetectOS["Detect OSTYPE<br/>for sed syntax"]
    CheckPnpm{"pnpm<br/>installed?"}
    InstallPnpm["npm install -g pnpm"]
    CheckArgs{"Project name<br/>provided?"}
    CheckTarball{"shadcn-components<br/>.tar.gz exists?"}
    
    Entry --> DetectNode
    DetectNode --> CheckMin
    CheckMin -->|"No"| ErrorExit["Exit with error<br/>message"]
    CheckMin -->|"Yes"| SelectVite
    SelectVite -->|"Yes"| ViteLatest
    SelectVite -->|"No"| Vite5411
    ViteLatest --> DetectOS
    Vite5411 --> DetectOS
    DetectOS --> CheckPnpm
    CheckPnpm -->|"No"| InstallPnpm
    CheckPnpm -->|"Yes"| CheckArgs
    InstallPnpm --> CheckArgs
    CheckArgs -->|"No"| ErrorExit
    CheckArgs -->|"Yes"| CheckTarball
    CheckTarball -->|"No"| ErrorExit
    CheckTarball -->|"Yes"| CreateProject["pnpm create vite<br/>PROJECT_NAME<br/>--template react-ts"]
```

**Node Version Detection and Vite Selection**

The initialization script performs critical environment validation before creating the project:

1. **Node.js Version Detection**: Extracts the major version number at [init-artifact.sh:7]() using `node -v | cut -d'v' -f2 | cut -d'.' -f1`
2. **Minimum Version Check**: Requires Node.js 18+ at [init-artifact.sh:11-15]()
3. **Vite Version Selection**: 
   - Node 20+: Uses `VITE_VERSION="latest"` at [init-artifact.sh:19]()
   - Node 18-19: Uses `VITE_VERSION="5.4.11"` at [init-artifact.sh:22]() for compatibility
4. **OS Detection**: Sets `SED_INPLACE` variable at [init-artifact.sh:26-31]() to handle macOS vs Linux sed syntax differences
5. **Package Manager**: Checks for pnpm and installs globally if missing at [init-artifact.sh:34-37]()
6. **Arguments**: Validates project name argument at [init-artifact.sh:40-43]()
7. **Components Archive**: Verifies `shadcn-components.tar.gz` exists at [init-artifact.sh:50-54]()

Sources: [artifacts-builder/scripts/init-artifact.sh:1-54]()

### Dependency Installation Process

```mermaid
graph LR
    CreateVite["pnpm create vite<br/>react-ts template"]
    InstallBase["pnpm install<br/>(base deps)"]
    PinVite{"Node < 20?"}
    PinViteVersion["pnpm add -D<br/>vite@5.4.11"]
    InstallTailwind["pnpm install -D<br/>tailwindcss@3.4.1<br/>postcss autoprefixer<br/>@types/node<br/>tailwindcss-animate"]
    InstallUtils["pnpm install<br/>class-variance-authority<br/>clsx tailwind-merge<br/>lucide-react next-themes"]
    InstallRadix["pnpm install<br/>26 @radix-ui packages"]
    InstallExtra["pnpm install<br/>sonner cmdk vaul<br/>embla-carousel-react<br/>react-day-picker<br/>react-resizable-panels<br/>date-fns react-hook-form<br/>@hookform/resolvers zod"]
    
    CreateVite --> InstallBase
    InstallBase --> PinVite
    PinVite -->|"Yes"| PinViteVersion
    PinVite -->|"No"| InstallTailwind
    PinViteVersion --> InstallTailwind
    InstallTailwind --> InstallUtils
    InstallUtils --> InstallRadix
    InstallRadix --> InstallExtra
```

**Multi-Stage Dependency Installation**

The script installs dependencies in distinct phases:

1. **Base Installation** at [init-artifact.sh:69](): Installs Vite template dependencies
2. **Vite Pinning** at [init-artifact.sh:72-75](): Pins Vite to 5.4.11 for Node 18 compatibility if needed
3. **Tailwind Stack** at [init-artifact.sh:78](): Installs Tailwind CSS 3.4.1 and related tools
4. **Utility Libraries** at [init-artifact.sh:79](): Installs CVA, clsx, tailwind-merge, lucide-react, next-themes
5. **Radix UI Primitives** at [init-artifact.sh:272](): Installs 26 Radix UI packages (accordion, alert, avatar, checkbox, collapsible, context-menu, dialog, dropdown-menu, hover-card, label, menubar, navigation-menu, popover, progress, radio-group, scroll-area, select, separator, slider, slot, switch, tabs, toast, toggle, toggle-group, tooltip)
6. **Enhanced Components** at [init-artifact.sh:273](): Installs sonner (toast), cmdk (command), vaul (drawer), embla-carousel-react, react-day-picker, react-resizable-panels, date-fns, react-hook-form, @hookform/resolvers, zod

Sources: [artifacts-builder/scripts/init-artifact.sh:59-274]()

### Configuration File Generation

The initialization script generates multiple configuration files:

| File | Lines | Purpose |
|------|-------|---------|
| `postcss.config.js` | [init-artifact.sh:82-89]() | PostCSS configuration with Tailwind and Autoprefixer plugins |
| `tailwind.config.js` | [init-artifact.sh:92-160]() | Tailwind configuration with shadcn/ui theme system (colors, border radius, animations) |
| `src/index.css` | [init-artifact.sh:164-224]() | Tailwind directives + CSS variables for light/dark themes |
| `vite.config.ts` | [init-artifact.sh:255-268]() | Vite configuration with path alias resolution |
| `components.json` | [init-artifact.sh:281-302]() | shadcn/ui configuration reference |

**Path Alias Configuration**: The script modifies `tsconfig.json` at [init-artifact.sh:228-235]() and `tsconfig.app.json` at [init-artifact.sh:238-251]() using Node.js to add:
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

This enables imports like `import { Button } from "@/components/ui/button"`.

**Tailwind Theme System**: The generated `tailwind.config.js` includes:
- **Color System**: 14 semantic color variables (background, foreground, primary, secondary, destructive, muted, accent, popover, card, border, input, ring)
- **Border Radius**: CSS variable-based sizing (lg, md, sm)
- **Animations**: Accordion-down and accordion-up keyframes at [init-artifact.sh:142-155]()
- **Dark Mode**: Class-based dark mode strategy at [init-artifact.sh:95]()

Sources: [artifacts-builder/scripts/init-artifact.sh:82-302]()

### Template Cleanup and Component Extraction

```mermaid
graph TD
    CleanVite["Clean Vite template"]
    RemoveIcon["Remove vite.svg icon<br/>from index.html"]
    UpdateTitle["Update page title<br/>to PROJECT_NAME"]
    ExtractArchive["Extract shadcn-components<br/>.tar.gz to src/"]
    ComponentStructure["Creates:<br/>src/components/ui/<br/>src/lib/utils.ts<br/>src/hooks/"]
    
    CleanVite --> RemoveIcon
    RemoveIcon --> UpdateTitle
    UpdateTitle --> ExtractArchive
    ExtractArchive --> ComponentStructure
```

**Template Cleanup**

The script performs minimal cleanup of the Vite template at [init-artifact.sh:64-66]():
1. Removes the Vite icon link using sed: `/<link rel="icon".*vite\.svg/d`
2. Updates the HTML title to the project name: `s/<title>.*<\/title>/<title>PROJECT_NAME<\/title>/`

**Component Extraction**

At [init-artifact.sh:276-277](), the script extracts the `shadcn-components.tar.gz` archive into the `src/` directory using:
```bash
tar -xzf "$COMPONENTS_TARBALL" -C src/
```

This creates the complete component library structure:
- `src/components/ui/` - 40+ UI components
- `src/lib/utils.ts` - Utility functions (cn() for class merging)
- `src/hooks/` - React hooks (e.g., use-mobile, use-toast)

The extracted components are immediately ready to use with path aliases configured.

Sources: [artifacts-builder/scripts/init-artifact.sh:64-277]()

## Bundling Script Architecture

### Validation and Dependency Installation

```mermaid
graph TD
    Start["bundle-artifact.sh<br/>execution"]
    CheckPkg{"package.json<br/>exists?"}
    CheckIndex{"index.html<br/>exists?"}
    InstallDeps["pnpm add -D<br/>parcel<br/>@parcel/config-default<br/>parcel-resolver-tspaths<br/>html-inline"]
    CheckParcelrc{"parcelrc<br/>exists?"}
    CreateParcelrc["Create .parcelrc<br/>with tspaths resolver"]
    Clean["rm -rf dist<br/>bundle.html"]
    
    Start --> CheckPkg
    CheckPkg -->|"No"| ErrorPkg["Exit: No package.json<br/>Run from project root"]
    CheckPkg -->|"Yes"| CheckIndex
    CheckIndex -->|"No"| ErrorIndex["Exit: No index.html<br/>Entry point required"]
    CheckIndex -->|"Yes"| InstallDeps
    InstallDeps --> CheckParcelrc
    CheckParcelrc -->|"No"| CreateParcelrc
    CheckParcelrc -->|"Yes"| Clean
    CreateParcelrc --> Clean
```

**Pre-bundling Validation**

The bundling script performs two critical checks:

1. **Package.json Validation** at [bundle-artifact.sh:7-10](): Ensures the script runs from a valid project directory
2. **Index.html Validation** at [bundle-artifact.sh:13-17](): Verifies the entry point file exists in the project root

**Bundling Dependencies**

At [bundle-artifact.sh:20-21](), the script installs four development dependencies:
- `parcel`: Module bundler for building the project
- `@parcel/config-default`: Base Parcel configuration
- `parcel-resolver-tspaths`: Resolver for TypeScript path aliases (@/* imports)
- `html-inline`: Tool for inlining all assets into a single HTML file

**.parcelrc Configuration**

If `.parcelrc` doesn't exist, the script creates it at [bundle-artifact.sh:24-32]():
```json
{
  "extends": "@parcel/config-default",
  "resolvers": ["parcel-resolver-tspaths", "..."]
}
```

The `parcel-resolver-tspaths` resolver is critical—it ensures Parcel can resolve `@/` path aliases configured in `tsconfig.json`.

Sources: [bundle-artifact.sh:1-32]()

### Build and Inline Process

```mermaid
graph LR
    Clean["rm -rf dist<br/>bundle.html"]
    ParcelBuild["pnpm exec parcel build<br/>index.html<br/>--dist-dir dist<br/>--no-source-maps"]
    GenerateDist["dist/<br/>├── index.html<br/>├── *.js<br/>└── *.css"]
    Inline["pnpm exec html-inline<br/>dist/index.html"]
    BundleHTML["bundle.html<br/>(self-contained)"]
    GetSize["du -h bundle.html"]
    Success["Output success message<br/>with file size"]
    
    Clean --> ParcelBuild
    ParcelBuild --> GenerateDist
    GenerateDist --> Inline
    Inline --> BundleHTML
    BundleHTML --> GetSize
    GetSize --> Success
```

**Build Process**

The script executes two main operations:

1. **Parcel Build** at [bundle-artifact.sh:39-40]():
   ```bash
   pnpm exec parcel build index.html --dist-dir dist --no-source-maps
   ```
   - Entry point: `index.html` in project root
   - Output directory: `dist/`
   - Source maps disabled: `--no-source-maps` reduces file size
   - Creates separate HTML, JS, and CSS files in `dist/`

2. **Asset Inlining** at [bundle-artifact.sh:43-44]():
   ```bash
   pnpm exec html-inline dist/index.html > bundle.html
   ```
   - Reads `dist/index.html` as input
   - Inlines all `<script>` and `<link>` references
   - Outputs to `bundle.html` in project root
   - Result: Single self-contained HTML file with embedded JavaScript and CSS

**Output and Reporting**

At [bundle-artifact.sh:46-53](), the script:
1. Calculates file size using `du -h bundle.html`
2. Displays success message with file size
3. Provides usage instructions

The final `bundle.html` file is the artifact that gets shared with users in Claude conversations.

Sources: [bundle-artifact.sh:34-54]()

## Component Library Structure

The `shadcn-components.tar.gz` archive, referenced at [init-artifact.sh:47]() and extracted at [init-artifact.sh:276-277](), contains a pre-built component library. While the archive itself is not included in the provided files, the initialization script documents its contents at [init-artifact.sh:306-313]().

### Component Categories

The archive includes 40+ components organized by functionality:

| Category | Components |
|----------|-----------|
| **Layout** | aspect-ratio, breadcrumb, card, resizable, scroll-area, separator, sheet |
| **Forms** | button, checkbox, form, input, label, radio-group, select, slider, switch, textarea |
| **Data Display** | avatar, badge, calendar, carousel, progress, skeleton, table, tabs |
| **Feedback** | alert, dialog, drawer, hover-card, popover, sonner (toast), toast, tooltip |
| **Navigation** | command, context-menu, dropdown-menu, menubar, navigation-menu |
| **Utilities** | accordion, collapsible, toggle, toggle-group |

### Component Structure

Based on the import examples at [init-artifact.sh:319-322](), the extracted structure follows shadcn/ui conventions:

```
src/
├── components/
│   └── ui/
│       ├── button.tsx
│       ├── card.tsx
│       ├── dialog.tsx
│       └── ... (40+ components)
├── lib/
│   └── utils.ts
└── hooks/
    └── ... (shared hooks)
```

Each component is:
- Built on Radix UI primitives (installed at [init-artifact.sh:272]())
- Styled with Tailwind CSS utility classes
- Type-safe with TypeScript
- Accessible by default (ARIA support from Radix)
- Imported using path aliases: `import { Button } from "@/components/ui/button"`

The `utils.ts` file provides the `cn()` function for conditional class merging using `clsx` and `tailwind-merge`.

Sources: [artifacts-builder/scripts/init-artifact.sh:47-322](), [artifacts-builder/SKILL.md:36-37]()

## Generated Project Structure

After running `init-artifact.sh`, the project structure is:

```
<project-name>/
├── node_modules/
├── public/
├── src/
│   ├── components/
│   │   └── ui/           # 40+ shadcn components
│   ├── hooks/            # React hooks
│   ├── lib/
│   │   └── utils.ts      # Utility functions
│   ├── App.tsx
│   ├── App.css
│   ├── index.css         # Tailwind + CSS variables
│   └── main.tsx
├── index.html            # Entry point (required for bundling)
├── package.json
├── pnpm-lock.yaml
├── tsconfig.json         # With @/* path aliases
├── tsconfig.app.json     # With @/* path aliases
├── tsconfig.node.json
├── vite.config.ts        # With path alias resolution
├── tailwind.config.js    # shadcn/ui theme system
├── postcss.config.js     # Tailwind + Autoprefixer
├── components.json       # shadcn/ui config reference
└── .parcelrc            # Created during bundling
```

After running `bundle-artifact.sh`, additional artifacts are created:

```
<project-name>/
├── ... (all files above)
├── dist/                 # Parcel build output
│   ├── index.html
│   ├── index.[hash].js
│   └── index.[hash].css
└── bundle.html          # Final self-contained artifact
```

The `bundle.html` file is the deliverable shared with users.

Sources: [artifacts-builder/scripts/init-artifact.sh:1-323](), [artifacts-builder/scripts/bundle-artifact.sh:1-54]()

## Usage Examples

### Importing and Using Components

Based on the documentation at [init-artifact.sh:319-322](), components are imported using path aliases:

```typescript
// Button component
import { Button } from "@/components/ui/button"

// Card components
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card"

// Dialog components
import { Dialog, DialogContent, DialogTrigger } from "@/components/ui/dialog"
```

### Complete Workflow Example

1. **Initialize a new artifact project**:
   ```bash
   bash scripts/init-artifact.sh my-dashboard
   cd my-dashboard
   ```

2. **Develop the artifact** by editing `src/App.tsx`:
   ```typescript
   import { Button } from "@/components/ui/button"
   import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card"
   
   function App() {
     return (
       <div className="p-8">
         <Card>
           <CardHeader>
             <CardTitle>My Dashboard</CardTitle>
           </CardHeader>
           <CardContent>
             <Button>Click me</Button>
           </CardContent>
         </Card>
       </div>
     )
   }
   ```

3. **Optional: Test locally**:
   ```bash
   pnpm dev
   ```

4. **Bundle to single file**:
   ```bash
   bash scripts/bundle-artifact.sh
   ```

5. **Result**: `bundle.html` file ready to share in Claude conversation

Sources: [artifacts-builder/SKILL.md:22-74]()

## Design Guidelines

The skill documentation at [SKILL.md:18-20]() emphasizes avoiding common AI-generated design patterns:

**Anti-patterns to Avoid:**
- Excessive centered layouts
- Purple gradients
- Uniform rounded corners
- Inter font

These guidelines aim to produce artifacts that don't exhibit stereotypical "AI slop" characteristics. The shadcn/ui theme system provides a professional, neutral design foundation that can be customized as needed.

The Tailwind configuration at [init-artifact.sh:92-160]() provides CSS variables for all theme colors, allowing easy customization without modifying component code.

Sources: [artifacts-builder/SKILL.md:18-20]()

## Licensing

The `artifacts-builder` skill is licensed under the Apache License 2.0. The complete license text is provided in [artifacts-builder/LICENSE.txt:1-202]().

Key provisions:
- **Permissions**: Reproduction, modification, distribution, patent use
- **Conditions**: License and copyright notice, state changes, include NOTICE file
- **Limitations**: Liability, warranty (provided "AS IS")

For detailed licensing information, see [Licensing](#6.1).

Sources: [artifacts-builder/LICENSE.txt:1-202]()

---

# Page: Overview and Design Philosophy

# Overview and Design Philosophy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artifacts-builder/SKILL.md](artifacts-builder/SKILL.md)

</details>



## Purpose and Scope

This document covers the purpose, design philosophy, and high-level workflow of the `artifacts-builder` skill. For detailed information about the initialization process, see [Project Initialization](#4.1.2). For bundling implementation details, see [Bundling Process](#4.1.3). For the component library, see [Component Library](#4.1.4).

**Sources:** [artifacts-builder/SKILL.md:1-74]()

## What is Artifacts Builder

The `artifacts-builder` skill is a suite of automation tools that enables Claude to create complex, multi-component HTML artifacts for display in Claude.ai conversations. Unlike simple single-file HTML artifacts, `artifacts-builder` generates sophisticated React applications with state management, routing, and professional UI components, then bundles them into self-contained HTML files.

The skill provides two primary scripts:
- `scripts/init-artifact.sh` - Initializes a React project with TypeScript, Vite, Tailwind CSS, and shadcn/ui components
- `scripts/bundle-artifact.sh` - Bundles the React application into a single `bundle.html` file for artifact display

**Technology Stack:**
- **React 18** - Component-based UI framework
- **TypeScript** - Type-safe JavaScript
- **Vite** - Fast development build tool
- **Parcel** - Production bundler with inlining capabilities
- **Tailwind CSS 3.4.1** - Utility-first CSS framework
- **shadcn/ui** - 40+ pre-installed UI components built on Radix UI

**Sources:** [artifacts-builder/SKILL.md:1-16](), [artifacts-builder/SKILL.md:32-39]()

## When to Use Artifacts Builder

### Usage Decision Matrix

| Artifact Characteristic | Use artifacts-builder | Use Simple HTML/JSX |
|------------------------|----------------------|---------------------|
| State management required | ✅ Yes | ❌ No |
| Multiple routes/pages | ✅ Yes | ❌ No |
| shadcn/ui components needed | ✅ Yes | ❌ No |
| Complex interactions | ✅ Yes | ❌ No |
| Single static page | ❌ No | ✅ Yes |
| Simple form or calculator | ❌ No | ✅ Yes |
| No external dependencies | ❌ No | ✅ Yes |

### Decision Flow

```mermaid
graph TD
    Start["User requests artifact"]
    CheckComplexity{"Does it require<br/>state management,<br/>routing, or shadcn/ui?"}
    CheckComponents{"Need professional<br/>UI components?"}
    CheckInteractions{"Complex user<br/>interactions?"}
    UseBuilder["Use artifacts-builder"]
    UseSimple["Use simple HTML/JSX"]
    
    Start --> CheckComplexity
    CheckComplexity -->|Yes| UseBuilder
    CheckComplexity -->|No| CheckComponents
    CheckComponents -->|Yes| UseBuilder
    CheckComponents -->|No| CheckInteractions
    CheckInteractions -->|Yes| UseBuilder
    CheckInteractions -->|No| UseSimple
```

**Key Principle:** Use `artifacts-builder` for elaborate, multi-component applications. For simple single-file artifacts (basic HTML, CSS, and vanilla JavaScript), create them directly without the initialization and bundling overhead.

**Sources:** [artifacts-builder/SKILL.md:3](), [README.md:64]()

## Design Philosophy and Anti-Patterns

### Avoiding "AI Slop"

The skill explicitly defines design anti-patterns to avoid creating generic, stereotypical AI-generated interfaces. The term "AI slop" refers to overused design patterns that make artifacts immediately recognizable as AI-generated and visually uninteresting.

**Prohibited Design Patterns:**

| Anti-Pattern | Why to Avoid | Preferred Alternative |
|-------------|--------------|---------------------|
| Excessive centered layouts | Creates monotonous, template-like appearance | Use asymmetric layouts, grid systems, varied alignments |
| Purple gradients | Overused in AI-generated designs | Use brand-appropriate colors, subtle gradients, or solid colors |
| Uniform rounded corners | Makes everything look the same | Vary corner radii strategically or use sharp corners |
| Inter font | Default choice that signals generic output | Use diverse typography from Google Fonts or system fonts |

### Design Quality Standards

The design philosophy emphasizes:

1. **Visual Distinctiveness** - Each artifact should have unique visual characteristics appropriate to its purpose
2. **Professional Polish** - Leverage shadcn/ui components for production-ready interfaces
3. **Intentional Design** - Every design choice should serve the artifact's specific function
4. **User Experience** - Prioritize usability over aesthetic trends

**Sources:** [artifacts-builder/SKILL.md:18-20]()

## Workflow Overview

### Five-Step Process

The `artifacts-builder` skill follows a structured workflow from user request to deliverable artifact:

```mermaid
graph LR
    Step1["1. Initialize<br/>(init-artifact.sh)"]
    Step2["2. Develop<br/>(Edit generated code)"]
    Step3["3. Bundle<br/>(bundle-artifact.sh)"]
    Step4["4. Display<br/>(Share bundle.html)"]
    Step5["5. Test<br/>(Optional)"]
    
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    
    Step1 -.->|Creates| ProjectStructure["React project<br/>with dependencies"]
    Step3 -.->|Produces| BundleFile["bundle.html<br/>(single file)"]
    Step4 -.->|Displays in| ClaudeAI["Claude.ai<br/>artifact view"]
```

### Workflow Step Details

| Step | Script/Action | Input | Output | Purpose |
|------|--------------|-------|--------|---------|
| 1. Initialize | `scripts/init-artifact.sh` | Project name | Configured React project | Set up development environment |
| 2. Develop | Manual code editing | User requirements | Functional React app | Implement artifact features |
| 3. Bundle | `scripts/bundle-artifact.sh` | React project with `index.html` | `bundle.html` | Create self-contained artifact |
| 4. Display | Share file in conversation | `bundle.html` | Rendered artifact | Present to user |
| 5. Test | Playwright/Puppeteer (optional) | Deployed artifact | Verification results | Validate functionality |

**Important:** Step 5 (testing) is optional and should only be performed when necessary or explicitly requested. Testing adds latency and is typically done after the artifact is presented, not before.

**Sources:** [artifacts-builder/SKILL.md:8-14](), [artifacts-builder/SKILL.md:66-70]()

## Architecture and Component Relationships

### Technology Stack Architecture

```mermaid
graph TB
    UserRequest["User Request:<br/>Complex Artifact"]
    
    subgraph InitPhase["Initialization Phase"]
        InitScript["init-artifact.sh"]
        NodeDetection["Node.js Version<br/>Detection"]
        ViteSetup["Vite Project<br/>Creation"]
        DepsInstall["Dependency<br/>Installation"]
    end
    
    subgraph DevStack["Development Stack"]
        React["React 18"]
        TypeScript["TypeScript"]
        Vite["Vite<br/>(Dev Server)"]
        TailwindCSS["Tailwind CSS 3.4.1"]
        ShadcnUI["shadcn/ui<br/>(40+ components)"]
        RadixUI["Radix UI<br/>(Primitives)"]
    end
    
    subgraph BundlePhase["Bundle Phase"]
        BundleScript["bundle-artifact.sh"]
        Parcel["Parcel<br/>(Bundler)"]
        ParcelRC[".parcelrc<br/>(Config)"]
        HTMLInline["html-inline<br/>(Asset Inliner)"]
    end
    
    subgraph Output["Output"]
        BundleHTML["bundle.html<br/>(Single File)"]
        ClaudeArtifact["Claude.ai<br/>Artifact View"]
    end
    
    UserRequest --> InitScript
    InitScript --> NodeDetection
    NodeDetection --> ViteSetup
    ViteSetup --> DepsInstall
    
    DepsInstall --> React
    DepsInstall --> TypeScript
    DepsInstall --> Vite
    DepsInstall --> TailwindCSS
    DepsInstall --> ShadcnUI
    ShadcnUI --> RadixUI
    
    React --> BundleScript
    TypeScript --> BundleScript
    TailwindCSS --> BundleScript
    
    BundleScript --> Parcel
    Parcel --> ParcelRC
    Parcel --> HTMLInline
    HTMLInline --> BundleHTML
    BundleHTML --> ClaudeArtifact
```

### Key Components and Their Roles

| Component | File/Script | Role | Critical Features |
|-----------|------------|------|------------------|
| **init-artifact.sh** | `scripts/init-artifact.sh` | Project bootstrapper | Node.js detection, Vite version pinning, dependency installation |
| **Vite** | Via npm | Development build tool | Fast HMR, TypeScript support, path aliases (`@/`) |
| **Parcel** | Via bundle script | Production bundler | No-config bundling, tree shaking, code splitting |
| **.parcelrc** | Generated by bundle script | Parcel configuration | Path alias resolution via `parcel-resolver-tspaths` |
| **bundle-artifact.sh** | `scripts/bundle-artifact.sh` | Bundle orchestrator | Dependency installation, Parcel build, asset inlining |
| **html-inline** | Via npm | Asset inliner | Embeds all JS/CSS into single HTML file |
| **shadcn/ui** | `shadcn-components.tar.gz` | Component library | 40+ pre-built components, Radix UI primitives |
| **Tailwind CSS** | Via npm | Styling system | Utility classes, theming, responsive design |

### File Structure Mapping

```mermaid
graph TB
    SkillRoot["artifacts-builder/"]
    
    subgraph Scripts["scripts/"]
        InitScript["init-artifact.sh"]
        BundleScript["bundle-artifact.sh"]
    end
    
    subgraph Components["Component Archive"]
        ShadcnTar["shadcn-components.tar.gz"]
    end
    
    subgraph GeneratedProject["<project-name>/ (Generated)"]
        IndexHTML["index.html"]
        SrcDir["src/"]
        ComponentsDir["components/"]
        LibDir["lib/"]
        PackageJSON["package.json"]
        TailwindConfig["tailwind.config.js"]
        TSConfig["tsconfig.json"]
        ViteConfig["vite.config.ts"]
        ParcelRC[".parcelrc (generated)"]
        DistDir["dist/ (build output)"]
        BundleHTML["bundle.html (final)"]
    end
    
    SkillRoot --> Scripts
    SkillRoot --> Components
    
    InitScript -.->|"Creates"| GeneratedProject
    ShadcnTar -.->|"Extracts to"| ComponentsDir
    
    BundleScript -.->|"Reads"| IndexHTML
    BundleScript -.->|"Creates"| ParcelRC
    BundleScript -.->|"Builds to"| DistDir
    BundleScript -.->|"Produces"| BundleHTML
```

**Sources:** [artifacts-builder/SKILL.md:16](), [artifacts-builder/SKILL.md:32-39](), [artifacts-builder/SKILL.md:54-60]()

## Node.js Compatibility Strategy

The skill implements automatic Node.js version detection to ensure compatibility across different environments:

- **Node.js 18+**: Uses Vite 5.x (latest)
- **Node.js <18**: Falls back to Vite 4.5.2 (compatible with older Node versions)

This ensures `artifacts-builder` works reliably regardless of the Claude Code environment's Node.js version, preventing initialization failures due to version mismatches.

**Sources:** [artifacts-builder/SKILL.md:39]()

## Path Alias Configuration

The skill configures path aliases (`@/`) throughout the stack for cleaner imports:

- **TypeScript** (`tsconfig.json`) - Resolves `@/` to `./src`
- **Vite** (`vite.config.ts`) - Enables path aliases during development
- **Parcel** (`.parcelrc` with `parcel-resolver-tspaths`) - Preserves path aliases during bundling

This allows imports like `import { Button } from "@/components/ui/button"` instead of relative paths like `import { Button } from "../../../components/ui/button"`.

**Sources:** [artifacts-builder/SKILL.md:35](), [artifacts-builder/SKILL.md:58]()

---

# Page: Project Initialization

# Project Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artifacts-builder/SKILL.md](artifacts-builder/SKILL.md)
- [artifacts-builder/scripts/init-artifact.sh](artifacts-builder/scripts/init-artifact.sh)

</details>



This document details the `init-artifact.sh` script that scaffolds new React + TypeScript projects for creating claude.ai HTML artifacts. The script automates environment setup, dependency installation, configuration file generation, and component library extraction to provide a complete development environment with modern frontend tooling.

For information about the bundling process that produces single-file artifacts, see [Bundling Process](#4.1.3). For details about the pre-packaged component library, see [Component Library](#4.1.4).

---

## Overview

The initialization script [`artifacts-builder/scripts/init-artifact.sh`](artifacts-builder/scripts/init-artifact.sh:1-323)() creates a fully-configured Vite-based React project with the following capabilities:

- React 18 with TypeScript
- Tailwind CSS 3.4.1 with shadcn/ui theming system
- 40+ pre-installed shadcn/ui components
- Path alias resolution (`@/` → `./src/`)
- Node.js version compatibility handling (18+)
- Parcel bundler configuration

The script is invoked with a single argument specifying the project name:

```bash
bash scripts/init-artifact.sh <project-name>
```

**Sources:** [artifacts-builder/SKILL.md:24-40](), [artifacts-builder/scripts/init-artifact.sh:1-56]()

---

## Initialization Workflow

The following diagram illustrates the sequential execution stages of the initialization process:

```mermaid
flowchart TD
    START["init-artifact.sh invoked"] --> NODE_DETECT["Node version detection"]
    NODE_DETECT --> NODE_CHECK{"Node >= 18?"}
    NODE_CHECK -->|No| ERROR_EXIT["Exit with error"]
    NODE_CHECK -->|Yes| VITE_SELECT["Select Vite version<br/>Node 18: 5.4.11<br/>Node 20+: latest"]
    
    VITE_SELECT --> OS_DETECT["OS detection for sed syntax"]
    OS_DETECT --> PNPM_CHECK{"pnpm installed?"}
    PNPM_CHECK -->|No| PNPM_INSTALL["npm install -g pnpm"]
    PNPM_CHECK -->|Yes| ARG_CHECK{"Project name<br/>provided?"}
    PNPM_INSTALL --> ARG_CHECK
    
    ARG_CHECK -->|No| USAGE_EXIT["Exit with usage message"]
    ARG_CHECK -->|Yes| TARBALL_CHECK{"shadcn-components.tar.gz<br/>exists?"}
    TARBALL_CHECK -->|No| TARBALL_EXIT["Exit with error"]
    
    TARBALL_CHECK -->|Yes| VITE_CREATE["pnpm create vite<br/>--template react-ts"]
    VITE_CREATE --> CLEANUP["Remove Vite icon<br/>Update page title"]
    CLEANUP --> BASE_DEPS["pnpm install base deps"]
    
    BASE_DEPS --> VITE_PIN{"Node < 20?"}
    VITE_PIN -->|Yes| PIN_VITE["pnpm add -D vite@5.4.11"]
    VITE_PIN -->|No| TAILWIND_INSTALL
    PIN_VITE --> TAILWIND_INSTALL["Install Tailwind CSS<br/>+ plugins"]
    
    TAILWIND_INSTALL --> POSTCSS_GEN["Generate postcss.config.js"]
    POSTCSS_GEN --> TAILWIND_GEN["Generate tailwind.config.js<br/>with shadcn theme"]
    TAILWIND_GEN --> CSS_GEN["Generate src/index.css<br/>with CSS variables"]
    
    CSS_GEN --> TSCONFIG_ALIAS["Update tsconfig.json<br/>+ tsconfig.app.json<br/>with path aliases"]
    TSCONFIG_ALIAS --> VITE_CONFIG["Generate vite.config.ts<br/>with path resolver"]
    
    VITE_CONFIG --> SHADCN_DEPS["Install Radix UI deps<br/>+ form/validation libs"]
    SHADCN_DEPS --> EXTRACT_COMPONENTS["Extract 40+ components<br/>from tarball to src/"]
    
    EXTRACT_COMPONENTS --> COMPONENTS_JSON["Generate components.json"]
    COMPONENTS_JSON --> SUCCESS["Output success message"]
```

**Execution Stages:**

| Stage | Purpose | Key Operations |
|-------|---------|----------------|
| Environment Validation | Verify prerequisites | Node version check, pnpm availability, tarball presence |
| Project Scaffolding | Create base structure | `pnpm create vite`, template cleanup |
| Dependency Installation | Install packages | Base deps, Tailwind, Radix UI libraries |
| Configuration Generation | Create config files | PostCSS, Tailwind, TypeScript, Vite configs |
| Component Extraction | Unpack UI library | Extract tarball to `src/components/` and `src/lib/` |

**Sources:** [artifacts-builder/scripts/init-artifact.sh:1-323]()

---

## Node.js Version Compatibility

The script implements version-aware Vite installation to ensure compatibility across Node.js environments. This addresses breaking changes in Vite 6.x that require Node.js 20+.

### Version Detection Logic

```mermaid
flowchart LR
    NODE_V["node -v"] --> PARSE["Parse major version<br/>cut -d'v' -f2 | cut -d'.' -f1"]
    PARSE --> COMPARE{"version >= 18?"}
    COMPARE -->|No| FAIL["Exit: Node 18+ required"]
    COMPARE -->|Yes| SELECT{"version >= 20?"}
    SELECT -->|Yes| LATEST["VITE_VERSION=latest"]
    SELECT -->|No| PINNED["VITE_VERSION=5.4.11"]
    
    LATEST --> INSTALL["pnpm add -D vite@latest"]
    PINNED --> INSTALL_PIN["pnpm add -D vite@5.4.11"]
```

**Implementation Details:**

The version detection occurs at [init-artifact.sh:6-24]():

1. **Major version extraction:** `node -v | cut -d'v' -f2 | cut -d'.' -f1` parses `v18.17.0` → `18`
2. **Minimum requirement check:** Exit if Node < 18 (line 11-15)
3. **Vite version selection:** 
   - Node 20+: Use `latest` (Vite 6.x)
   - Node 18-19: Pin to `5.4.11` (last Node 18-compatible release)
4. **Deferred pinning:** Vite version is pinned after base installation (line 72-75) to ensure `create-vite` works correctly

**Rationale:** Vite 6.0+ requires Node 20+ due to native ESM and module resolution changes. Node 18 users need Vite 5.4.11 for project compatibility.

**Sources:** [artifacts-builder/scripts/init-artifact.sh:6-24](), [artifacts-builder/scripts/init-artifact.sh:71-75](), [artifacts-builder/SKILL.md:39]()

---

## Project Scaffolding

The script generates a Vite React TypeScript project and performs template cleanup to remove default branding.

### Vite Project Creation

The base project is created using the official Vite template at [init-artifact.sh:59]():

```bash
pnpm create vite "$PROJECT_NAME" --template react-ts
```

This generates the following structure:

```
<project-name>/
├── index.html              # Entry HTML file
├── package.json            # Package manifest
├── tsconfig.json           # TypeScript base config
├── tsconfig.app.json       # TypeScript app config
├── vite.config.ts          # Vite configuration
└── src/
    ├── App.tsx             # Root component
    ├── App.css             # Component styles
    ├── main.tsx            # React entry point
    └── index.css           # Global styles
```

### Template Cleanup

The script removes Vite-specific branding at [init-artifact.sh:64-66]():

1. **Remove Vite favicon:** Deletes `<link rel="icon">` tag referencing `vite.svg`
2. **Update page title:** Replaces default title with `$PROJECT_NAME`

OS-specific `sed` syntax is handled via the `$SED_INPLACE` variable (set at line 27-30).

**Sources:** [artifacts-builder/scripts/init-artifact.sh:56-66]()

---

## Dependency Installation

The initialization installs three categories of dependencies: base packages, Tailwind ecosystem, and shadcn/ui requirements.

```mermaid
graph TB
    subgraph BASE["Base Dependencies"]
        VITE_PKG["vite@latest or 5.4.11"]
        REACT["react + react-dom"]
        TS["typescript + @types/react"]
    end
    
    subgraph TAILWIND["Tailwind Ecosystem"]
        TW["tailwindcss@3.4.1"]
        POST["postcss + autoprefixer"]
        TW_ANIM["tailwindcss-animate"]
        CVA["class-variance-authority"]
        CLSX["clsx + tailwind-merge"]
        LUCIDE["lucide-react"]
        THEMES["next-themes"]
    end
    
    subgraph SHADCN["shadcn/ui Dependencies"]
        RADIX["26x @radix-ui/react-* packages"]
        SONNER["sonner (toast notifications)"]
        CMDK["cmdk (command menu)"]
        VAUL["vaul (drawer)"]
        CAROUSEL["embla-carousel-react"]
        PICKER["react-day-picker + date-fns"]
        FORM["react-hook-form + @hookform/resolvers + zod"]
        PANELS["react-resizable-panels"]
    end
    
    BASE --> TAILWIND
    TAILWIND --> SHADCN
```

### Installation Sequence

| Step | Command | Purpose | Line Reference |
|------|---------|---------|----------------|
| 1 | `pnpm install` | Install Vite base dependencies | [69]() |
| 2 | `pnpm add -D vite@5.4.11` | Pin Vite for Node 18 (conditional) | [74]() |
| 3 | `pnpm install -D tailwindcss@3.4.1 ...` | Install Tailwind + plugins | [78]() |
| 4 | `pnpm install class-variance-authority ...` | Install utility libraries | [79]() |
| 5 | `pnpm install @radix-ui/react-* ...` | Install 26 Radix UI primitives | [272]() |
| 6 | `pnpm install sonner cmdk vaul ...` | Install additional UI libraries | [273]() |

**Key Dependencies:**

- **tailwindcss@3.4.1:** Pinned version for consistency with shadcn/ui theme system
- **@types/node:** Required for path resolution in TypeScript configs
- **tailwindcss-animate:** Provides animation utilities for shadcn components
- **class-variance-authority (CVA):** Enables variant-based styling in components
- **clsx + tailwind-merge:** Utilities for conditional className composition
- **Radix UI primitives:** Unstyled, accessible component foundations (accordion, dialog, popover, etc.)
- **zod + @hookform/resolvers:** Form validation and schema resolution

**Sources:** [artifacts-builder/scripts/init-artifact.sh:68-79](), [artifacts-builder/scripts/init-artifact.sh:270-273]()

---

## Configuration File Generation

The script generates five configuration files that define the build system, styling, and module resolution behavior.

### PostCSS Configuration

Generated at [init-artifact.sh:82-89]() as `postcss.config.js`:

```javascript
export default {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
}
```

**Purpose:** Configures PostCSS to process Tailwind directives and add vendor prefixes.

### Tailwind Configuration

Generated at [init-artifact.sh:92-160]() as `tailwind.config.js`. Key features:

```mermaid
graph LR
    TW_CONFIG["tailwind.config.js"] --> DARK["darkMode: class"]
    TW_CONFIG --> CONTENT["content: index.html + src/**/*"]
    TW_CONFIG --> THEME["theme.extend"]
    
    THEME --> COLORS["CSS variable colors<br/>border, input, ring, etc."]
    THEME --> RADIUS["borderRadius from --radius"]
    THEME --> KEYFRAMES["accordion animations"]
    
    TW_CONFIG --> PLUGINS["plugins: tailwindcss-animate"]
```

**Configuration Structure:**

| Section | Purpose | Notable Values |
|---------|---------|----------------|
| `darkMode` | Dark mode strategy | `"class"` (manual toggle) |
| `content` | File scanning paths | `./index.html`, `./src/**/*.{js,ts,jsx,tsx}` |
| `theme.extend.colors` | Design token colors | 13 semantic colors (border, input, primary, secondary, etc.) |
| `theme.extend.borderRadius` | Radius tokens | `lg`, `md`, `sm` computed from `--radius` |
| `theme.extend.animation` | Component animations | `accordion-down`, `accordion-up` |
| `plugins` | Tailwind plugins | `tailwindcss-animate` |

**Color System:** All colors use HSL CSS variables (e.g., `hsl(var(--primary))`) for runtime theming support.

### CSS Variables and Tailwind Directives

Generated at [init-artifact.sh:163-224]() as `src/index.css`. The file contains:

1. **Tailwind directives** (lines 1-3): `@tailwind base/components/utilities`
2. **Light theme variables** (`:root` block): 19 HSL color definitions + `--radius: 0.5rem`
3. **Dark theme variables** (`.dark` block): Override colors for dark mode
4. **Base layer utilities**: Apply border color to all elements, set body background/text

**Example Variables:**

```css
:root {
  --background: 0 0% 100%;        /* hsl(0, 0%, 100%) - white */
  --foreground: 0 0% 3.9%;        /* hsl(0, 0%, 3.9%) - near-black */
  --primary: 0 0% 9%;             /* hsl(0, 0%, 9%) - dark gray */
  --primary-foreground: 0 0% 98%; /* hsl(0, 0%, 98%) - near-white */
  --radius: 0.5rem;               /* 8px border radius */
}
```

**Sources:** [artifacts-builder/scripts/init-artifact.sh:82-224]()

---

## Path Alias Configuration

The script configures TypeScript path aliases (`@/` → `./src/`) across three configuration files to enable clean imports.

### Alias Resolution System

```mermaid
flowchart TD
    IMPORT["import { Button } from '@/components/ui/button'"] --> TS_RESOLVE["TypeScript Compiler"]
    TS_RESOLVE --> TSCONFIG["tsconfig.json<br/>baseUrl: .<br/>paths: @/* → ./src/*"]
    TS_RESOLVE --> TSCONFIG_APP["tsconfig.app.json<br/>(inherits from tsconfig.json)"]
    
    IMPORT --> VITE_RESOLVE["Vite Dev Server"]
    VITE_RESOLVE --> VITE_CONFIG["vite.config.ts<br/>resolve.alias: @ → ./src"]
    
    TSCONFIG --> TYPE_CHECK["Type checking passes"]
    VITE_CONFIG --> DEV_SERVER["Module resolution succeeds"]
    
    TYPE_CHECK --> SUCCESS["Clean imports work"]
    DEV_SERVER --> SUCCESS
```

### Configuration Updates

**1. tsconfig.json** - Updated at [init-artifact.sh:228-235]() using Node.js inline script:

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

**2. tsconfig.app.json** - Updated at [init-artifact.sh:239-251]() with comment-stripping logic:

- Reads file with comments (e.g., `// This is the base config`)
- Filters out `//` comment lines
- Removes `/* */` block comments using regex
- Parses JSON and adds same `baseUrl`/`paths` configuration
- Writes back to file

**3. vite.config.ts** - Regenerated at [init-artifact.sh:255-268]():

```typescript
import path from "path";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "./src"),
    },
  },
});
```

### Import Examples

After configuration, the following import patterns are valid:

```typescript
import { Button } from "@/components/ui/button"           // ✅ Works
import { Card, CardHeader } from "@/components/ui/card"   // ✅ Works
import { cn } from "@/lib/utils"                          // ✅ Works

// Equivalent to:
import { Button } from "./src/components/ui/button"       // ❌ Verbose
```

**Sources:** [artifacts-builder/scripts/init-artifact.sh:226-268](), [artifacts-builder/SKILL.md:35]()

---

## Component Library Extraction

The final initialization step extracts pre-packaged shadcn/ui components from a tarball archive. This approach ensures offline repeatability and consistent component versions.

### Extraction Process

```mermaid
flowchart LR
    TARBALL["shadcn-components.tar.gz"] --> VALIDATE{"Tarball exists?"}
    VALIDATE -->|No| EXIT["Exit with error"]
    VALIDATE -->|Yes| EXTRACT["tar -xzf $COMPONENTS_TARBALL -C src/"]
    
    EXTRACT --> COMPONENTS["src/components/ui/<br/>40+ component files"]
    EXTRACT --> LIB["src/lib/utils.ts"]
    
    COMPONENTS --> ACCORDION["accordion.tsx"]
    COMPONENTS --> BUTTON["button.tsx"]
    COMPONENTS --> DIALOG["dialog.tsx"]
    COMPONENTS --> MORE["...37 more components"]
    
    LIB --> CN["cn() function<br/>clsx + tailwind-merge"]
```

### Component Structure

The tarball extracts to the following directory layout:

```
src/
├── components/
│   └── ui/
│       ├── accordion.tsx
│       ├── alert-dialog.tsx
│       ├── alert.tsx
│       ├── aspect-ratio.tsx
│       ├── avatar.tsx
│       ├── badge.tsx
│       ├── breadcrumb.tsx
│       ├── button.tsx
│       ├── calendar.tsx
│       ├── card.tsx
│       ├── carousel.tsx
│       ├── checkbox.tsx
│       ├── collapsible.tsx
│       ├── command.tsx
│       ├── context-menu.tsx
│       ├── dialog.tsx
│       ├── drawer.tsx
│       ├── dropdown-menu.tsx
│       ├── form.tsx
│       ├── hover-card.tsx
│       ├── input-otp.tsx
│       ├── input.tsx
│       ├── label.tsx
│       ├── menubar.tsx
│       ├── navigation-menu.tsx
│       ├── pagination.tsx
│       ├── popover.tsx
│       ├── progress.tsx
│       ├── radio-group.tsx
│       ├── resizable.tsx
│       ├── scroll-area.tsx
│       ├── select.tsx
│       ├── separator.tsx
│       ├── sheet.tsx
│       ├── skeleton.tsx
│       ├── slider.tsx
│       ├── sonner.tsx
│       ├── switch.tsx
│       ├── table.tsx
│       ├── tabs.tsx
│       ├── textarea.tsx
│       ├── toast.tsx
│       ├── toaster.tsx
│       ├── toggle-group.tsx
│       ├── toggle.tsx
│       └── tooltip.tsx
└── lib/
    └── utils.ts
```

### Component Usage

After extraction, components are imported using path aliases:

```typescript
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Dialog, DialogContent, DialogTrigger } from "@/components/ui/dialog"
```

Each component is a self-contained module that:
- Uses Radix UI primitives for accessibility
- Applies Tailwind CSS classes for styling
- Supports CSS variable-based theming
- Exports TypeScript types for props

**Components.json Reference:** The script generates `components.json` at [init-artifact.sh:281-302]() for reference, documenting the configuration used to generate components:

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
    "utils": "@/lib/utils",
    "ui": "@/components/ui"
  }
}
```

**Sources:** [artifacts-builder/scripts/init-artifact.sh:46-54](), [artifacts-builder/scripts/init-artifact.sh:275-302](), [artifacts-builder/SKILL.md:36](), [artifacts-builder/SKILL.md:306-313]()

---

## Validation and Error Handling

The script implements defensive validation at multiple stages:

| Check | Location | Failure Behavior |
|-------|----------|------------------|
| Node version >= 18 | [Line 11-15]() | Exit with error message showing current version |
| pnpm availability | [Line 34-37]() | Auto-install via `npm install -g pnpm` |
| Project name argument | [Line 40-43]() | Exit with usage instructions |
| Components tarball exists | [Line 50-54]() | Exit with error showing expected path |
| Script execution errors | [Line 4]() | `set -e` causes immediate exit on any command failure |

**Sources:** [artifacts-builder/scripts/init-artifact.sh:4](), [artifacts-builder/scripts/init-artifact.sh:11-54]()

---

## Output and Verification

Upon successful completion, the script outputs a summary at [init-artifact.sh:304-322]():

```
✅ Setup complete! You can now use Tailwind CSS and shadcn/ui in your project.

📦 Included components (40+ total):
  - accordion, alert, aspect-ratio, avatar, badge, breadcrumb
  - button, calendar, card, carousel, checkbox, collapsible
  - command, context-menu, dialog, drawer, dropdown-menu
  - form, hover-card, input, label, menubar, navigation-menu
  - popover, progress, radio-group, resizable, scroll-area
  - select, separator, sheet, skeleton, slider, sonner
  - switch, table, tabs, textarea, toast, toggle, toggle-group, tooltip

To start developing:
  cd <project-name>
  pnpm dev

📚 Import components like:
  import { Button } from '@/components/ui/button'
  import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card'
  import { Dialog, DialogContent, DialogTrigger } from '@/components/ui/dialog'
```

**Verification Steps:**

1. **Check project structure:** Verify `src/components/ui/` contains 40+ `.tsx` files
2. **Verify dependencies:** Run `pnpm list` to confirm all packages installed
3. **Test dev server:** Run `pnpm dev` to start Vite development server
4. **Test imports:** Create a test component importing `@/components/ui/button` to verify path resolution

**Sources:** [artifacts-builder/scripts/init-artifact.sh:304-322]()

---

# Page: Bundling Process

# Bundling Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artifacts-builder/SKILL.md](artifacts-builder/SKILL.md)
- [artifacts-builder/scripts/bundle-artifact.sh](artifacts-builder/scripts/bundle-artifact.sh)

</details>



## Purpose and Scope

This document details the bundling mechanism implemented in `bundle-artifact.sh` that transforms a multi-file React project into a single self-contained HTML artifact suitable for Claude.ai's artifact viewer. The bundling process uses Parcel for compilation and html-inline for asset embedding, producing a `bundle.html` file with all JavaScript, CSS, and dependencies inlined.

For information about project initialization, see [Project Initialization](#4.1.2). For an overview of the artifacts-builder system, see [Overview and Design Philosophy](#4.1.1).

**Sources**: [artifacts-builder/SKILL.md:1-74](), [artifacts-builder/scripts/bundle-artifact.sh:1-54]()

---

## Script Architecture

The `bundle-artifact.sh` script orchestrates a multi-stage bundling pipeline that addresses Claude.ai's constraint that artifacts cannot reference external resources. The script executes five distinct phases: validation, dependency installation, configuration, compilation, and inlining.

**Sources**: [artifacts-builder/scripts/bundle-artifact.sh:1-54](), [artifacts-builder/SKILL.md:46-61]()

---

## Bundling Pipeline

The following diagram illustrates the complete transformation from source files to a self-contained HTML artifact:

```mermaid
flowchart TD
    SRC["Source Files<br/>(src/, index.html, tsconfig.json)"]
    
    VAL["Validation Phase<br/>bundle-artifact.sh:7-17"]
    VAL_PKG["Check package.json existence"]
    VAL_HTML["Check index.html in root"]
    
    DEPS["Dependency Installation<br/>bundle-artifact.sh:19-21"]
    DEP_PARCEL["parcel"]
    DEP_CONFIG["@parcel/config-default"]
    DEP_TSPATH["parcel-resolver-tspaths"]
    DEP_INLINE["html-inline"]
    
    CONFIG["Configuration Phase<br/>bundle-artifact.sh:23-32"]
    PARCELRC[".parcelrc<br/>(tspaths resolver config)"]
    
    BUILD["Build Phase<br/>bundle-artifact.sh:34-40"]
    PARCEL_CMD["pnpm exec parcel build<br/>--dist-dir dist<br/>--no-source-maps"]
    DIST["dist/index.html<br/>+ JS/CSS assets"]
    
    INLINE["Inlining Phase<br/>bundle-artifact.sh:42-44"]
    INLINE_CMD["pnpm exec html-inline<br/>dist/index.html"]
    
    OUTPUT["bundle.html<br/>(single self-contained file)"]
    
    SRC --> VAL
    VAL --> VAL_PKG
    VAL --> VAL_HTML
    VAL_PKG --> DEPS
    VAL_HTML --> DEPS
    
    DEPS --> DEP_PARCEL
    DEPS --> DEP_CONFIG
    DEPS --> DEP_TSPATH
    DEPS --> DEP_INLINE
    
    DEP_PARCEL --> CONFIG
    DEP_CONFIG --> CONFIG
    DEP_TSPATH --> CONFIG
    CONFIG --> PARCELRC
    
    PARCELRC --> BUILD
    BUILD --> PARCEL_CMD
    PARCEL_CMD --> DIST
    
    DIST --> INLINE
    DEP_INLINE --> INLINE
    INLINE --> INLINE_CMD
    INLINE_CMD --> OUTPUT
```

**Sources**: [artifacts-builder/scripts/bundle-artifact.sh:1-54](), [artifacts-builder/SKILL.md:56-61]()

---

## Prerequisites and Validation

The script enforces two mandatory prerequisites before proceeding with bundling:

| Validation Check | File Reference | Error Condition | Exit Code |
|-----------------|----------------|-----------------|-----------|
| Project Context | [bundle-artifact.sh:7-10]() | No `package.json` in current directory | 1 |
| Entry Point | [bundle-artifact.sh:13-17]() | No `index.html` in project root | 1 |

The validation phase ensures the script is executed from a properly initialized project directory created by `init-artifact.sh`. The requirement for `index.html` at the root level is architectural—Parcel uses this as the entry point for dependency graph traversal.

**Sources**: [artifacts-builder/scripts/bundle-artifact.sh:6-17]()

---

## Dependency Installation

The bundling process requires four npm packages installed as development dependencies via pnpm:

```mermaid
graph LR
    PNPM["pnpm add -D<br/>(bundle-artifact.sh:21)"]
    
    PARCEL["parcel<br/>(zero-config bundler)"]
    CONFIG["@parcel/config-default<br/>(base configuration)"]
    TSPATH["parcel-resolver-tspaths<br/>(TypeScript path alias resolution)"]
    INLINE["html-inline<br/>(asset inliner)"]
    
    PNPM --> PARCEL
    PNPM --> CONFIG
    PNPM --> TSPATH
    PNPM --> INLINE
    
    PARCEL -.depends on.-> CONFIG
    CONFIG -.extends from.-> TSPATH
```

### Dependency Roles

- **`parcel`**: Primary build tool that performs module resolution, transpilation, and asset optimization. Chosen over Vite (used in development) because Parcel produces a simpler output structure for the inlining phase.

- **`@parcel/config-default`**: Baseline Parcel configuration providing sensible defaults for React/TypeScript projects.

- **`parcel-resolver-tspaths`**: Custom resolver that enables Parcel to understand TypeScript path aliases defined in `tsconfig.json`, specifically the `@/*` alias mapping to `./src/*` configured during initialization.

- **`html-inline`**: Post-processing tool that parses HTML and embeds external resources (JavaScript, CSS, images) as inline data URIs or script/style tags.

**Sources**: [artifacts-builder/scripts/bundle-artifact.sh:19-21](), [artifacts-builder/SKILL.md:58-60]()

---

## Parcel Configuration

The script dynamically generates a `.parcelrc` configuration file if one does not exist:

```json
{
  "extends": "@parcel/config-default",
  "resolvers": ["parcel-resolver-tspaths", "..."]
}
```

This configuration is written by [bundle-artifact.sh:24-31]() and serves two critical functions:

1. **Inheritance**: Extends `@parcel/config-default` to retain standard bundling behavior for React, TypeScript, and Tailwind CSS.

2. **Path Alias Resolution**: Prepends `parcel-resolver-tspaths` to the resolver chain (the `"..."` spread operator includes default resolvers). This ensures imports like `import { Button } from "@/components/ui/button"` are correctly resolved to `src/components/ui/button.tsx`.

The `.parcelrc` file is created only if it doesn't already exist, allowing developers to manually customize the configuration if needed.

**Sources**: [artifacts-builder/scripts/bundle-artifact.sh:24-31](), [artifacts-builder/SKILL.md:38]()

---

## Build Phase

The compilation step invokes Parcel with specific flags optimized for artifact generation:

```bash
pnpm exec parcel build index.html --dist-dir dist --no-source-maps
```

### Build Configuration Analysis

| Flag | Purpose | Rationale |
|------|---------|-----------|
| `index.html` | Entry point for dependency graph traversal | Parcel analyzes `<script>` and `<link>` tags to discover all dependencies |
| `--dist-dir dist` | Output directory for compiled assets | Creates `dist/index.html` and associated JS/CSS bundles |
| `--no-source-maps` | Disables source map generation | Source maps are unnecessary for production artifacts and increase file size |

The build phase performs:
- **TypeScript Transpilation**: Converts `.tsx` and `.ts` files to JavaScript
- **JSX Transformation**: Compiles React JSX syntax to `React.createElement()` calls
- **CSS Processing**: Processes Tailwind directives and PostCSS transformations
- **Tree Shaking**: Removes unused code to minimize bundle size
- **Minification**: Compresses JavaScript and CSS for production

**Sources**: [artifacts-builder/scripts/bundle-artifact.sh:34-40](), [artifacts-builder/SKILL.md:59]()

---

## Inlining Phase

The final transformation uses html-inline to create a truly self-contained artifact:

```bash
pnpm exec html-inline dist/index.html > bundle.html
```

### Asset Inlining Strategy

```mermaid
graph TD
    DIST_HTML["dist/index.html<br/>(with external references)"]
    
    PARSER["html-inline parser<br/>bundle-artifact.sh:44"]
    
    subgraph "External References Detected"
        JS_REF["&lt;script src='app.js'&gt;"]
        CSS_REF["&lt;link href='styles.css'&gt;"]
        IMG_REF["&lt;img src='logo.png'&gt;"]
    end
    
    subgraph "Inlined Equivalents"
        JS_INLINE["&lt;script&gt;...code...&lt;/script&gt;"]
        CSS_INLINE["&lt;style&gt;...css...&lt;/style&gt;"]
        IMG_INLINE["&lt;img src='data:image/png;base64,...'&gt;"]
    end
    
    BUNDLE["bundle.html<br/>(fully self-contained)"]
    
    DIST_HTML --> PARSER
    
    PARSER --> JS_REF
    PARSER --> CSS_REF
    PARSER --> IMG_REF
    
    JS_REF --> JS_INLINE
    CSS_REF --> CSS_INLINE
    IMG_REF --> IMG_INLINE
    
    JS_INLINE --> BUNDLE
    CSS_INLINE --> BUNDLE
    IMG_INLINE --> BUNDLE
```

The html-inline tool performs the following transformations:

1. **JavaScript Inlining**: Reads `<script src="...">` references, loads the file content, and replaces with `<script>...content...</script>` tags.

2. **CSS Inlining**: Converts `<link rel="stylesheet" href="...">` to `<style>...content...</style>` tags.

3. **Image/Media Embedding**: Transforms image sources to data URIs (e.g., `data:image/png;base64,iVBORw0KGgoAAAANS...`).

The output `bundle.html` contains no external dependencies and can be directly rendered in Claude.ai's artifact viewer without network requests.

**Sources**: [artifacts-builder/scripts/bundle-artifact.sh:42-44](), [artifacts-builder/SKILL.md:52-53](), [artifacts-builder/SKILL.md:60]()

---

## Output Characteristics

The `bundle.html` file produced by the bundling process exhibits the following properties:

### File Structure

```mermaid
graph TB
    BUNDLE["bundle.html"]
    
    HTML_HEAD["&lt;head&gt;"]
    INLINE_CSS["&lt;style&gt;...Tailwind + Component CSS...&lt;/style&gt;"]
    
    HTML_BODY["&lt;body&gt;"]
    ROOT_DIV["&lt;div id='root'&gt;&lt;/div&gt;"]
    INLINE_JS["&lt;script&gt;...React + App Code...&lt;/script&gt;"]
    
    BUNDLE --> HTML_HEAD
    BUNDLE --> HTML_BODY
    
    HTML_HEAD --> INLINE_CSS
    HTML_BODY --> ROOT_DIV
    HTML_BODY --> INLINE_JS
```

### Technical Properties

| Property | Description | Implementation Reference |
|----------|-------------|-------------------------|
| **Self-Containment** | No external HTTP requests required | html-inline embeds all assets |
| **Single File** | Entire application in one HTML document | [bundle-artifact.sh:44]() |
| **Minified** | JavaScript and CSS are compressed | Parcel's default production mode |
| **No Source Maps** | Debug information removed | `--no-source-maps` flag |
| **Browser Compatibility** | Modern ES modules transpiled to ES5 | Parcel's default target |

The script outputs file size information [bundle-artifact.sh:47-54]() to help developers assess bundle optimization.

**Sources**: [artifacts-builder/scripts/bundle-artifact.sh:42-54](), [artifacts-builder/SKILL.md:52-53]()

---

## Clean Build Guarantee

Before each build, the script performs cleanup to ensure reproducible builds:

```bash
rm -rf dist bundle.html
```

This operation [bundle-artifact.sh:35-36]() removes:
- `dist/`: Previous Parcel build artifacts
- `bundle.html`: Previous bundled artifact

The cleanup prevents stale files from interfering with the new build and ensures that failed builds don't leave partial artifacts that could be mistaken for successful builds.

**Sources**: [artifacts-builder/scripts/bundle-artifact.sh:34-36]()

---

## Usage Pattern

The typical invocation sequence following project development:

```bash
# From project root directory (created by init-artifact.sh)
bash ../scripts/bundle-artifact.sh
```

The script must be executed from within the project directory (where `package.json` exists) but references the `scripts/` directory one level up. This is the expected structure created by the initialization process documented in [Project Initialization](#4.1.2).

**Post-Bundling Workflow**: After successful bundling, the `bundle.html` file is typically shared directly in the Claude conversation as an artifact [SKILL.md:62-64](). Optional testing [SKILL.md:66-71]() can be performed using other skills or built-in tools like Playwright.

**Sources**: [artifacts-builder/scripts/bundle-artifact.sh:1-54](), [artifacts-builder/SKILL.md:46-71]()

---

# Page: Component Library

# Component Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artifacts-builder/SKILL.md](artifacts-builder/SKILL.md)
- [artifacts-builder/scripts/init-artifact.sh](artifacts-builder/scripts/init-artifact.sh)
- [artifacts-builder/scripts/shadcn-components.tar.gz](artifacts-builder/scripts/shadcn-components.tar.gz)

</details>



This document describes the pre-packaged component library used by artifacts-builder to provide a complete set of UI components for Claude artifact development. The component library consists of 40+ shadcn/ui components bundled in a tarball archive and extracted during project initialization.

For information about the overall artifacts-builder workflow, see [Overview and Design Philosophy](#4.1.1). For details on how these components are installed during project setup, see [Project Initialization](#4.1.2).

## Archive Structure

### shadcn-components.tar.gz

The component library is distributed as a compressed tarball archive located at `artifacts-builder/scripts/shadcn-components.tar.gz`. This archive contains a complete directory structure of pre-configured shadcn/ui components that are extracted into the `src/` directory during project initialization.

**Purpose**: The tarball approach ensures:
- **Offline installation**: No network calls to shadcn CLI during project creation
- **Version consistency**: All developers use identical component implementations
- **Reproducibility**: Component code is locked to a specific snapshot
- **Performance**: Avoids individual component downloads from shadcn registry

The archive is extracted by [init-artifact.sh:276-277]() using the command:

```bash
tar -xzf "$COMPONENTS_TARBALL" -C src/
```

**Archive Format**: The tarball uses gzip compression (`.tar.gz`) and contains the standard shadcn/ui component structure with TypeScript React components organized in `src/components/ui/` and utility functions in `src/lib/`.

Sources: [artifacts-builder/scripts/shadcn-components.tar.gz](), [artifacts-builder/scripts/init-artifact.sh:47-53](), [artifacts-builder/scripts/init-artifact.sh:275-277]()

## Component Inventory

### Included Components

The component library includes 40+ shadcn/ui components pre-installed and ready for import. These components are based on Radix UI primitives and styled with Tailwind CSS.

#### Component Extraction and Installation Flow

```mermaid
graph TB
    TARBALL["shadcn-components.tar.gz<br/>(Binary Archive)"]
    INIT["init-artifact.sh<br/>Initialization Script"]
    EXTRACT["tar -xzf extraction<br/>Line 277"]
    SRC_DIR["src/components/ui/<br/>(Component Files)"]
    LIB_DIR["src/lib/<br/>(Utility Functions)"]
    
    TARBALL --> INIT
    INIT --> EXTRACT
    EXTRACT --> SRC_DIR
    EXTRACT --> LIB_DIR
    
    subgraph "Extracted Structure"
        SRC_DIR
        LIB_DIR
    end
```

Sources: [artifacts-builder/scripts/init-artifact.sh:275-277]()

### Complete Component List

The following table enumerates all components included in the tarball, as documented in [init-artifact.sh:306-312]():

| Component Category | Components |
|-------------------|------------|
| **Navigation** | accordion, breadcrumb, menubar, navigation-menu, tabs |
| **Input Controls** | button, checkbox, input, radio-group, select, slider, switch, textarea, toggle, toggle-group |
| **Data Display** | avatar, badge, card, table, skeleton |
| **Feedback** | alert, progress, toast, sonner |
| **Overlays** | dialog, drawer, dropdown-menu, hover-card, popover, sheet, tooltip, context-menu |
| **Layout** | aspect-ratio, collapsible, resizable, scroll-area, separator |
| **Advanced** | calendar, carousel, command, form |

**Total Components**: 40+ discrete UI components

Sources: [artifacts-builder/SKILL.md:36](), [artifacts-builder/scripts/init-artifact.sh:306-312]()

## Dependency Architecture

### Radix UI Foundation

The component library is built on Radix UI primitives, which provide unstyled, accessible component behaviors. The [init-artifact.sh:272]() script installs all required Radix UI packages:

```bash
pnpm install @radix-ui/react-accordion @radix-ui/react-aspect-ratio \
  @radix-ui/react-avatar @radix-ui/react-checkbox @radix-ui/react-collapsible \
  @radix-ui/react-context-menu @radix-ui/react-dialog @radix-ui/react-dropdown-menu \
  @radix-ui/react-hover-card @radix-ui/react-label @radix-ui/react-menubar \
  @radix-ui/react-navigation-menu @radix-ui/react-popover @radix-ui/react-progress \
  @radix-ui/react-radio-group @radix-ui/react-scroll-area @radix-ui/react-select \
  @radix-ui/react-separator @radix-ui/react-slider @radix-ui/react-slot \
  @radix-ui/react-switch @radix-ui/react-tabs @radix-ui/react-toast \
  @radix-ui/react-toggle @radix-ui/react-toggle-group @radix-ui/react-tooltip
```

### Additional Dependencies

Specialized components require additional packages, installed at [init-artifact.sh:273]():

| Dependency | Purpose | Used By |
|-----------|---------|---------|
| `sonner` | Toast notifications | Toast component |
| `cmdk` | Command palette | Command component |
| `vaul` | Bottom drawer | Drawer component |
| `embla-carousel-react` | Carousel functionality | Carousel component |
| `react-day-picker` | Date selection | Calendar component |
| `react-resizable-panels` | Resizable panels | Resizable component |
| `date-fns` | Date formatting | Calendar component |
| `react-hook-form` | Form state management | Form component |
| `@hookform/resolvers` | Form validation | Form component |
| `zod` | Schema validation | Form component |

Sources: [artifacts-builder/scripts/init-artifact.sh:272-273]()

### Dependency Installation Diagram

```mermaid
graph TB
    subgraph "Base Dependencies"
        REACT["React 18 + TypeScript"]
        TAILWIND["Tailwind CSS 3.4.1"]
        CVA["class-variance-authority"]
        CLSX["clsx"]
        TM["tailwind-merge"]
        LR["lucide-react"]
        NT["next-themes"]
    end
    
    subgraph "Radix UI Primitives (26 packages)"
        RADIX_ACCORDION["@radix-ui/react-accordion"]
        RADIX_DIALOG["@radix-ui/react-dialog"]
        RADIX_SELECT["@radix-ui/react-select"]
        RADIX_TOOLTIP["@radix-ui/react-tooltip"]
        RADIX_OTHERS["... 22 more Radix packages"]
    end
    
    subgraph "Specialized Libraries"
        SONNER["sonner (Toasts)"]
        CMDK["cmdk (Command)"]
        VAUL["vaul (Drawer)"]
        EMBLA["embla-carousel-react"]
        RDP["react-day-picker"]
        RRP["react-resizable-panels"]
        RHF["react-hook-form + zod"]
    end
    
    subgraph "shadcn Components (40+)"
        COMPONENTS["src/components/ui/*"]
    end
    
    REACT --> COMPONENTS
    TAILWIND --> COMPONENTS
    CVA --> COMPONENTS
    CLSX --> COMPONENTS
    TM --> COMPONENTS
    LR --> COMPONENTS
    NT --> COMPONENTS
    
    RADIX_ACCORDION --> COMPONENTS
    RADIX_DIALOG --> COMPONENTS
    RADIX_SELECT --> COMPONENTS
    RADIX_TOOLTIP --> COMPONENTS
    RADIX_OTHERS --> COMPONENTS
    
    SONNER --> COMPONENTS
    CMDK --> COMPONENTS
    VAUL --> COMPONENTS
    EMBLA --> COMPONENTS
    RDP --> COMPONENTS
    RRP --> COMPONENTS
    RHF --> COMPONENTS
```

Sources: [artifacts-builder/scripts/init-artifact.sh:78-79](), [artifacts-builder/scripts/init-artifact.sh:272-273]()

## Configuration Files

### components.json

The [init-artifact.sh:280-302]() script creates a `components.json` configuration file that defines the shadcn/ui setup for the project:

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
    "cssVariables": true,
    "prefix": ""
  },
  "aliases": {
    "components": "@/components",
    "utils": "@/lib/utils",
    "ui": "@/components/ui",
    "lib": "@/lib",
    "hooks": "@/hooks"
  }
}
```

**Configuration Fields**:

| Field | Value | Purpose |
|-------|-------|---------|
| `style` | `"default"` | Uses default shadcn/ui design system |
| `rsc` | `false` | No React Server Components (client-side artifacts) |
| `tsx` | `true` | TypeScript components enabled |
| `baseColor` | `"slate"` | Default color scheme |
| `cssVariables` | `true` | Uses CSS variables for theming |
| `aliases` | Path mappings | Enables `@/` import syntax |

**Path Aliases**: The `aliases` field enables clean imports throughout the project:
- `@/components/ui/button` → `src/components/ui/button.tsx`
- `@/lib/utils` → `src/lib/utils.ts`

Sources: [artifacts-builder/scripts/init-artifact.sh:280-302]()

### Tailwind Theme Configuration

The component library relies on Tailwind CSS custom properties defined in [init-artifact.sh:162-224](). The `src/index.css` file includes CSS variables for theming:

**Light Mode Variables** (lines 170-191):
- Background colors: `--background`, `--foreground`, `--card`, `--popover`
- Interactive colors: `--primary`, `--secondary`, `--accent`, `--muted`
- Semantic colors: `--destructive`, `--border`, `--input`, `--ring`
- Border radius: `--radius: 0.5rem`

**Dark Mode Variables** (lines 193-213):
- Complete dark mode color palette
- Automatically applied when `.dark` class is present

The `tailwind.config.js` at [init-artifact.sh:92-160]() maps these CSS variables to Tailwind utilities, enabling usage like:

```tsx
<div className="bg-background text-foreground border-border">
  <Button className="bg-primary text-primary-foreground">
    Click me
  </Button>
</div>
```

Sources: [artifacts-builder/scripts/init-artifact.sh:92-160](), [artifacts-builder/scripts/init-artifact.sh:162-224]()

## Component Usage

### Import Patterns

Once extracted, components are imported using the `@/` path alias:

```tsx
import { Button } from '@/components/ui/button'
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card'
import { Dialog, DialogContent, DialogTrigger } from '@/components/ui/dialog'
```

The path alias configuration is set up in both `tsconfig.json` and `vite.config.ts` during initialization at [init-artifact.sh:227-268]().

### Component Composition

```mermaid
graph LR
    subgraph "Developer Code"
        APP["App.tsx<br/>(User Application)"]
    end
    
    subgraph "Component Library"
        BUTTON["Button<br/>@/components/ui/button"]
        CARD["Card<br/>@/components/ui/card"]
        DIALOG["Dialog<br/>@/components/ui/dialog"]
        UTILS["cn()<br/>@/lib/utils"]
    end
    
    subgraph "Radix Primitives"
        RADIX_BTN["@radix-ui/react-slot"]
        RADIX_CARD["HTML div + Tailwind"]
        RADIX_DLG["@radix-ui/react-dialog"]
    end
    
    subgraph "Styling"
        CVA["class-variance-authority<br/>(Variant System)"]
        TM["tailwind-merge<br/>(Class Merging)"]
    end
    
    APP -->|"import { Button }"| BUTTON
    APP -->|"import { Card }"| CARD
    APP -->|"import { Dialog }"| DIALOG
    
    BUTTON --> RADIX_BTN
    BUTTON --> CVA
    BUTTON --> UTILS
    
    CARD --> RADIX_CARD
    CARD --> UTILS
    
    DIALOG --> RADIX_DLG
    DIALOG --> UTILS
    
    UTILS --> TM
```

Sources: [artifacts-builder/SKILL.md:318-322](), [artifacts-builder/scripts/init-artifact.sh:227-268]()

## Component Lifecycle in Artifacts

### Extraction to Bundle Flow

```mermaid
flowchart TD
    START["Project Initialization"]
    
    EXTRACT["Extract shadcn-components.tar.gz<br/>init-artifact.sh:277"]
    INSTALL["Install Dependencies<br/>pnpm install (lines 272-273)"]
    SETUP["Configure Path Aliases<br/>tsconfig.json, vite.config.ts"]
    
    DEV["Development Phase<br/>Import and use components"]
    
    BUILD["Bundle Phase<br/>bundle-artifact.sh"]
    PARCEL["Parcel Build<br/>Compile React + CSS"]
    INLINE["html-inline<br/>Embed all assets"]
    BUNDLE["bundle.html<br/>(Single-file artifact)"]
    
    START --> EXTRACT
    EXTRACT --> INSTALL
    INSTALL --> SETUP
    SETUP --> DEV
    
    DEV --> BUILD
    BUILD --> PARCEL
    PARCEL --> INLINE
    INLINE --> BUNDLE
    
    style EXTRACT fill:#e1f5ff
    style BUNDLE fill:#90EE90
```

**Key Points**:
1. **Extraction**: Components are unpacked from tarball into `src/components/ui/`
2. **Development**: Developers import and compose components using `@/` aliases
3. **Bundling**: All component code is compiled and inlined into `bundle.html`
4. **Portability**: The final artifact is self-contained with no external dependencies

For details on the bundling process, see [Bundling Process](#4.1.3).

Sources: [artifacts-builder/scripts/init-artifact.sh:275-277](), [artifacts-builder/SKILL.md:47-61]()

## Technical Implementation

### File System Layout

After extraction, the component library creates the following directory structure:

```
<project-name>/
├── src/
│   ├── components/
│   │   └── ui/
│   │       ├── accordion.tsx
│   │       ├── alert.tsx
│   │       ├── avatar.tsx
│   │       ├── button.tsx
│   │       ├── card.tsx
│   │       ├── dialog.tsx
│   │       └── ... (40+ components)
│   ├── lib/
│   │   └── utils.ts
│   └── index.css
└── components.json
```

**Key Directories**:
- `src/components/ui/`: All shadcn/ui component implementations
- `src/lib/`: Utility functions (primarily `cn()` for class merging)
- `components.json`: Configuration metadata for shadcn tooling

### Utility Functions

The component library includes utility functions in `src/lib/utils.ts`. The primary utility is `cn()`, which combines `clsx` and `tailwind-merge`:

```typescript
import { type ClassValue, clsx } from "clsx"
import { twMerge } from "tailwind-merge"

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}
```

**Purpose**: The `cn()` function merges Tailwind CSS class names intelligently, resolving conflicts (e.g., `px-2 px-4` becomes `px-4`).

Sources: [artifacts-builder/scripts/init-artifact.sh:78-79]()

### Component Variant System

Components use `class-variance-authority` for type-safe variant management. Example pattern from Button component:

```typescript
import { cva, type VariantProps } from "class-variance-authority"

const buttonVariants = cva(
  "inline-flex items-center justify-center ...",
  {
    variants: {
      variant: {
        default: "bg-primary text-primary-foreground",
        destructive: "bg-destructive text-destructive-foreground",
        outline: "border border-input",
        // ... more variants
      },
      size: {
        default: "h-10 px-4 py-2",
        sm: "h-9 px-3",
        lg: "h-11 px-8",
        // ... more sizes
      }
    }
  }
)
```

This pattern is consistent across all components in the library, providing type-safe props with IntelliSense support.

Sources: [artifacts-builder/scripts/init-artifact.sh:78-79]()

## Integration with Build Pipeline

### Node.js Compatibility

The component library is installed with Node.js version awareness. The [init-artifact.sh:6-24]() script detects the Node version and adjusts Vite compatibility:

| Node Version | Vite Version | Rationale |
|-------------|-------------|-----------|
| Node 18.x | Vite 5.4.11 | Pinned for compatibility |
| Node 20+ | Vite latest | Full ES2022 support |

This ensures the component library works correctly across different development environments.

### Path Resolution

The component library uses TypeScript path aliases configured in three locations:

1. **tsconfig.json** [init-artifact.sh:227-235]():
   ```json
   {
     "compilerOptions": {
       "baseUrl": ".",
       "paths": { "@/*": ["./src/*"] }
     }
   }
   ```

2. **tsconfig.app.json** [init-artifact.sh:237-251]()

3. **vite.config.ts** [init-artifact.sh:254-268]():
   ```typescript
   import path from "path"
   export default defineConfig({
     resolve: {
       alias: {
         "@": path.resolve(__dirname, "./src"),
       },
     },
   })
   ```

During bundling, Parcel uses `parcel-resolver-tspaths` to resolve these aliases when creating the final `bundle.html`.

Sources: [artifacts-builder/scripts/init-artifact.sh:227-268](), [artifacts-builder/SKILL.md:56-60]()

## Design Considerations

### Tarball Approach vs. CLI Installation

The tarball-based distribution differs from the standard shadcn/ui workflow (using `npx shadcn-ui@latest add`):

**Advantages**:
- **Speed**: Single extraction vs. multiple network requests
- **Reliability**: No dependency on shadcn API availability
- **Reproducibility**: Guaranteed consistent component versions
- **Offline**: Works without internet connection

**Trade-offs**:
- **Updates**: Components are frozen at tarball creation time
- **Customization**: No per-project component selection
- **Size**: All 40+ components included regardless of usage

This design prioritizes reliability and reproducibility over flexibility, aligning with artifacts-builder's goal of creating consistent, portable Claude artifacts.

### Theming System

The component library uses CSS custom properties for theming [init-artifact.sh:162-224](), enabling:

1. **Runtime theme switching**: JavaScript can modify CSS variables
2. **Dark mode support**: `.dark` class toggles entire color scheme
3. **Customization**: Users can override variables in `index.css`
4. **No rebuild required**: Theme changes don't require recompilation

This approach is compatible with the bundling process, as CSS variables are preserved in the final `bundle.html`.

Sources: [artifacts-builder/scripts/init-artifact.sh:162-224](), [artifacts-builder/scripts/init-artifact.sh:92-160]()

---

# Page: brand-guidelines

# brand-guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [brand-guidelines/SKILL.md](brand-guidelines/SKILL.md)

</details>



## Purpose and Scope

This page documents the **brand-guidelines** skill, which applies Anthropic's official brand identity—including color palette, typography standards, and visual design guidelines—to Claude artifacts. The skill enables consistent application of corporate branding across presentations, documents, reports, and HTML artifacts created by Claude.

For information about creating artifacts with complex UI components, see [artifacts-builder](#4.1). For visual art creation with design philosophy, see [canvas-design](#4.3).

**Sources:** [brand-guidelines/SKILL.md:1-74](), [README.md:145]()

---

## Skill Overview

The brand-guidelines skill provides Claude with knowledge of Anthropic's brand identity system and the ability to apply it programmatically to various artifact types. The skill focuses on post-processing and styling existing content rather than generating new content.

| Property | Value |
|----------|-------|
| **Skill ID** | `brand-guidelines` |
| **Category** | Business & Marketing |
| **Primary Use Case** | Corporate branding application |
| **Supported Artifact Types** | PowerPoint, HTML, PDF, documents |
| **License** | See LICENSE.txt |

**Activation Keywords:** branding, corporate identity, visual identity, post-processing, styling, brand colors, typography, Anthropic brand, visual formatting, visual design

**Sources:** [brand-guidelines/SKILL.md:1-5](), [brand-guidelines/SKILL.md:9-13]()

---

## Brand System Architecture

The following diagram illustrates the structure of the brand-guidelines skill and its relationship to Anthropic's brand identity components:

```mermaid
graph TB
    SKILL["brand-guidelines<br/>SKILL.md"]
    
    subgraph "Brand Identity System"
        COLORS["Color Palette"]
        TYPOGRAPHY["Typography System"]
        RULES["Application Rules"]
    end
    
    subgraph "Color Components"
        MAIN["Main Colors<br/>#141413 Dark<br/>#faf9f5 Light<br/>#b0aea5 Mid Gray<br/>#e8e6dc Light Gray"]
        ACCENT["Accent Colors<br/>#d97757 Orange<br/>#6a9bcc Blue<br/>#788c5d Green"]
    end
    
    subgraph "Typography Components"
        HEADINGS["Headings: Poppins<br/>Fallback: Arial"]
        BODY["Body: Lora<br/>Fallback: Georgia"]
    end
    
    subgraph "Artifact Types"
        PPTX["PowerPoint<br/>python-pptx"]
        HTML["HTML Artifacts"]
        PDF["PDF Documents"]
    end
    
    SKILL --> COLORS
    SKILL --> TYPOGRAPHY
    SKILL --> RULES
    
    COLORS --> MAIN
    COLORS --> ACCENT
    
    TYPOGRAPHY --> HEADINGS
    TYPOGRAPHY --> BODY
    
    RULES --> PPTX
    RULES --> HTML
    RULES --> PDF
    
    MAIN --> PPTX
    ACCENT --> PPTX
    HEADINGS --> PPTX
    BODY --> PPTX
```

**Sources:** [brand-guidelines/SKILL.md:7-74]()

---

## Color Palette System

The brand-guidelines skill defines two categories of colors: main colors for foundational elements and accent colors for visual interest.

### Main Colors

Main colors establish the foundational color scheme and are used for backgrounds, text, and structural elements:

| Color Name | Hex Value | RGB | Primary Use Case |
|------------|-----------|-----|------------------|
| **Dark** | `#141413` | (20, 20, 19) | Primary text, dark backgrounds |
| **Light** | `#faf9f5` | (250, 249, 245) | Light backgrounds, text on dark |
| **Mid Gray** | `#b0aea5` | (176, 174, 165) | Secondary elements, subtle text |
| **Light Gray** | `#e8e6dc` | (232, 230, 220) | Subtle backgrounds, dividers |

### Accent Colors

Accent colors provide visual hierarchy and brand recognition through controlled use of distinctive hues:

| Color Name | Hex Value | RGB | Usage Pattern |
|------------|-----------|-----|---------------|
| **Orange** | `#d97757` | (217, 119, 87) | Primary accent (1st in cycle) |
| **Blue** | `#6a9bcc` | (106, 155, 204) | Secondary accent (2nd in cycle) |
| **Green** | `#788c5d` | (120, 140, 93) | Tertiary accent (3rd in cycle) |

### Color Application Logic

The skill applies colors using the following logic:
- **Text elements**: Dark (`#141413`) on light backgrounds, Light (`#faf9f5`) on dark backgrounds
- **Non-text shapes**: Cycle through accent colors (orange → blue → green)
- **Background selection**: Based on context and contrast requirements
- **RGB precision**: Uses `python-pptx`'s `RGBColor` class for exact color matching

**Sources:** [brand-guidelines/SKILL.md:17-31](), [brand-guidelines/SKILL.md:69-73]()

---

## Typography System

The typography system defines font families for different text hierarchies with automatic fallback support for systems without custom fonts installed.

```mermaid
graph LR
    subgraph "Text Hierarchy Detection"
        INPUT["Text Element"]
        SIZE_CHECK{"Font Size<br/>>= 24pt?"}
    end
    
    subgraph "Font Selection"
        HEADING_FONT["Poppins"]
        BODY_FONT["Lora"]
        
        HEADING_FALLBACK["Arial"]
        BODY_FALLBACK["Georgia"]
    end
    
    subgraph "Application Logic"
        CHECK_POPPINS{"Poppins<br/>Available?"}
        CHECK_LORA{"Lora<br/>Available?"}
    end
    
    subgraph "Output"
        STYLED["Styled Text Element"]
    end
    
    INPUT --> SIZE_CHECK
    SIZE_CHECK -->|"Yes (Heading)"| CHECK_POPPINS
    SIZE_CHECK -->|"No (Body)"| CHECK_LORA
    
    CHECK_POPPINS -->|Yes| HEADING_FONT
    CHECK_POPPINS -->|No| HEADING_FALLBACK
    
    CHECK_LORA -->|Yes| BODY_FONT
    CHECK_LORA -->|No| BODY_FALLBACK
    
    HEADING_FONT --> STYLED
    HEADING_FALLBACK --> STYLED
    BODY_FONT --> STYLED
    BODY_FALLBACK --> STYLED
```

### Font Specifications

| Text Type | Primary Font | Fallback Font | Size Threshold | Characteristics |
|-----------|--------------|---------------|----------------|-----------------|
| **Headings** | Poppins | Arial | ≥ 24pt | Sans-serif, clean, modern |
| **Body Text** | Lora | Georgia | < 24pt | Serif, readable, elegant |

### Font Management Strategy

The skill employs a defensive font management approach:
- **No installation required**: Works with system-installed fonts
- **Automatic fallback**: If Poppins/Lora unavailable, uses Arial/Georgia
- **Cross-platform compatibility**: Fallback fonts available on all major operating systems
- **Readability preservation**: Font substitution maintains text hierarchy

**Recommended setup**: Pre-install Poppins and Lora fonts for optimal brand consistency.

**Sources:** [brand-guidelines/SKILL.md:33-37](), [brand-guidelines/SKILL.md:62-67]()

---

## Feature System

### Smart Font Application

The skill automatically detects text hierarchy based on font size and applies appropriate fonts:

| Feature | Implementation |
|---------|----------------|
| **Heading Detection** | Font size threshold: 24pt |
| **Primary Font** | Poppins for headings |
| **Body Font** | Lora for body text |
| **Fallback Logic** | Arial (headings), Georgia (body) |
| **Hierarchy Preservation** | Original size/weight maintained |

### Text Styling Logic

```mermaid
flowchart TD
    START["Text Element"]
    
    ANALYZE["Analyze Context"]
    
    BG_CHECK{"Background<br/>Color?"}
    
    DARK_BG["Dark Background"]
    LIGHT_BG["Light Background"]
    
    DARK_TEXT["Apply #141413<br/>(Dark)"]
    LIGHT_TEXT["Apply #faf9f5<br/>(Light)"]
    
    FONT_SIZE{"Size >= 24pt?"}
    
    POPPINS["Apply Poppins<br/>(or Arial)"]
    LORA["Apply Lora<br/>(or Georgia)"]
    
    OUTPUT["Styled Text"]
    
    START --> ANALYZE
    ANALYZE --> BG_CHECK
    
    BG_CHECK -->|Dark| DARK_BG
    BG_CHECK -->|Light| LIGHT_BG
    
    DARK_BG --> LIGHT_TEXT
    LIGHT_BG --> DARK_TEXT
    
    LIGHT_TEXT --> FONT_SIZE
    DARK_TEXT --> FONT_SIZE
    
    FONT_SIZE -->|Yes| POPPINS
    FONT_SIZE -->|No| LORA
    
    POPPINS --> OUTPUT
    LORA --> OUTPUT
```

**Sources:** [brand-guidelines/SKILL.md:40-58]()

### Shape and Accent Color Cycling

Non-text shapes receive accent colors in a cyclic pattern to maintain visual interest:

1. **First shape**: Orange (`#d97757`)
2. **Second shape**: Blue (`#6a9bcc`)
3. **Third shape**: Green (`#788c5d`)
4. **Fourth shape**: Orange (cycle repeats)

This cycling approach:
- Creates visual rhythm across slides/pages
- Prevents monotony while staying on-brand
- Automatically balances accent color distribution
- Requires no manual intervention

**Sources:** [brand-guidelines/SKILL.md:54-58]()

---

## Technical Implementation

### Color Application with python-pptx

The skill uses the `python-pptx` library's `RGBColor` class for precise color application to PowerPoint artifacts:

```python
# Example color application pattern (conceptual)
from pptx.util import RGBColor

# Main colors
dark = RGBColor(20, 20, 19)      # #141413
light = RGBColor(250, 249, 245)   # #faf9f5
mid_gray = RGBColor(176, 174, 165) # #b0aea5

# Accent colors
orange = RGBColor(217, 119, 87)   # #d97757
blue = RGBColor(106, 155, 204)    # #6a9bcc
green = RGBColor(120, 140, 93)    # #788c5d
```

### RGB Precision Strategy

| Aspect | Implementation Detail |
|--------|----------------------|
| **Color Format** | RGB tuples for exact matching |
| **API Used** | `python-pptx.RGBColor` class |
| **Color Fidelity** | System-independent color representation |
| **Application Scope** | Text fills, shape fills, backgrounds |

**Sources:** [brand-guidelines/SKILL.md:69-73]()

---

## Usage Patterns

### Typical Activation Scenarios

The skill activates when Claude detects requests involving:

1. **Brand Application**: "Apply Anthropic branding to this presentation"
2. **Visual Consistency**: "Make this artifact match Anthropic's style"
3. **Color Specification**: "Use Anthropic brand colors"
4. **Typography Requests**: "Apply company fonts to headings"
5. **Post-Processing**: "Style this with corporate identity"

### Cross-Platform Compatibility

```mermaid
graph TD
    SKILL["brand-guidelines<br/>SKILL.md"]
    
    subgraph "Platform Deployment"
        WEB["Claude.ai<br/>Artifact styling"]
        CLI["Claude Code<br/>~/.config/claude-code/skills/"]
        API["Claude API<br/>skills parameter"]
    end
    
    subgraph "Artifact Types"
        PPTX_OUT["PowerPoint (.pptx)"]
        HTML_OUT["HTML artifacts"]
        PDF_OUT["PDF documents"]
    end
    
    subgraph "Application Libraries"
        PYTHON_PPTX["python-pptx<br/>PowerPoint manipulation"]
        CSS_STYLING["CSS styling<br/>HTML artifacts"]
        RENDER["PDF rendering<br/>Document generation"]
    end
    
    SKILL --> WEB
    SKILL --> CLI
    SKILL --> API
    
    WEB --> PPTX_OUT
    WEB --> HTML_OUT
    CLI --> PPTX_OUT
    CLI --> PDF_OUT
    API --> PPTX_OUT
    
    PPTX_OUT --> PYTHON_PPTX
    HTML_OUT --> CSS_STYLING
    PDF_OUT --> RENDER
```

The skill maintains consistent behavior across all three Claude platforms, with platform-specific artifact generation handled transparently by Claude's execution environment.

**Sources:** [brand-guidelines/SKILL.md:1-74](), [README.md:199-241]()

---

## Relationship to Other Skills

The brand-guidelines skill complements other creation-focused skills in the repository:

- **[artifacts-builder](#4.1)**: Creates complex HTML artifacts; brand-guidelines applies styling post-creation
- **[canvas-design](#4.3)**: Focuses on original visual art; brand-guidelines applies corporate standards to business artifacts
- **[theme-factory](#)**: Applies multiple theme options; brand-guidelines enforces single Anthropic brand identity

**Sources:** [README.md:111](), [README.md:145](), [README.md:163-167]()

---

# Page: canvas-design

# canvas-design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [canvas-design/SKILL.md](canvas-design/SKILL.md)

</details>



The `canvas-design` skill creates original visual art in PNG and PDF formats using a two-phase design process: first establishing a visual philosophy/aesthetic movement, then expressing it through sophisticated abstract compositions. This skill is used when users request posters, pieces of art, designs, or other static visual pieces.

For information about HTML artifact creation with React and TypeScript, see [artifacts-builder](#4.1). For applying Anthropic branding to artifacts, see [brand-guidelines](#4.2).

---

## Overview

The canvas-design skill operates as a meta-creative system where Claude first generates an aesthetic framework (a "visual philosophy") and then interprets that framework to produce museum-quality visual artifacts. The process deliberately separates conceptual thinking from visual execution, creating space for artistic interpretation while maintaining coherent design principles.

**Key characteristics:**
- Two-phase execution: philosophy creation → visual expression
- Outputs: `.md` (philosophy), `.pdf` or `.png` (artwork)
- Emphasis on craftsmanship and expert-level execution
- Minimal text, maximal visual communication
- Sophisticated abstract compositions with subtle conceptual threads

Sources: [canvas-design/SKILL.md:1-130]()

---

## Two-Phase Design Process

```mermaid
flowchart TB
    UserRequest["User Request<br/>(poster, art, design)"] --> Phase1["PHASE 1:<br/>Design Philosophy Creation"]
    
    Phase1 --> PhilosophySteps["Philosophy Generation Steps"]
    
    PhilosophySteps --> Name["Name Movement<br/>(1-2 words)<br/>e.g., 'Brutalist Joy'"]
    PhilosophySteps --> Articulate["Articulate Philosophy<br/>(4-6 paragraphs)"]
    PhilosophySteps --> Principles["Define Visual Principles:<br/>- Space/form<br/>- Color/material<br/>- Scale/rhythm<br/>- Composition<br/>- Visual hierarchy"]
    
    Name & Articulate & Principles --> MDFile[".md file output<br/>(design philosophy)"]
    
    MDFile --> DeduceRef["DEDUCING SUBTLE REFERENCE:<br/>Identify conceptual thread<br/>from original request"]
    
    DeduceRef --> Phase2["PHASE 2:<br/>Canvas Creation"]
    
    Phase2 --> CanvasSteps["Canvas Creation Steps"]
    
    CanvasSteps --> GatherThoughts["Gather thoughts,<br/>clear mind"]
    CanvasSteps --> ApplyPhil["Apply philosophy<br/>as foundation"]
    CanvasSteps --> CreateArt["Create visual composition:<br/>- Repeating patterns<br/>- Perfect shapes<br/>- Sparse typography<br/>- Limited color palette"]
    CanvasSteps --> FontIntegration["Integrate fonts from<br/>./canvas-fonts"]
    
    CreateArt --> Refinement["REFINEMENT PASS:<br/>Polish existing composition<br/>(avoid adding more graphics)"]
    
    Refinement --> FinalOutput["Final Output:<br/>.pdf or .png file<br/>+ .md philosophy file"]
    
    FinalOutput --> MultiPage{"Multi-page<br/>requested?"}
    MultiPage -->|Yes| Additional["Create additional pages:<br/>Unique twists on philosophy"]
    MultiPage -->|No| Complete["Complete"]
    Additional --> Complete
```

**Phase 1: Design Philosophy Creation** generates an aesthetic manifesto that serves as the interpretive framework. The philosophy emphasizes visual expression, spatial communication, and minimal text usage.

**Phase 2: Canvas Creation** interprets the philosophy to produce the actual visual artifact, incorporating a subtle conceptual reference deduced from the user's original request.

Sources: [canvas-design/SKILL.md:9-130]()

---

## Design Philosophy Structure

The design philosophy is a `.md` file containing 4-6 paragraphs that establish an aesthetic worldview. It serves as instructions for visual expression, not a literal template.

### Movement Naming Convention

The philosophy begins by naming the aesthetic movement in 1-2 words:

| Example Name | Visual Expression Focus |
|--------------|------------------------|
| "Brutalist Joy" | Monumental form, bold geometry |
| "Chromatic Silence" | Color as primary information system |
| "Metabolist Dreams" | Organic growth patterns |
| "Concrete Poetry" | Communication through sculptural typography |
| "Analog Meditation" | Texture, breathing room, contemplation |

Sources: [canvas-design/SKILL.md:35-36]()

### Philosophy Articulation

The philosophy articulates how visual ideas manifest through:

```mermaid
graph LR
    Philosophy["Design Philosophy<br/>(4-6 paragraphs)"] --> SpaceForm["Space and Form<br/>Articulation"]
    Philosophy --> ColorMaterial["Color and Material<br/>Choices"]
    Philosophy --> ScaleRhythm["Scale and Rhythm<br/>Patterns"]
    Philosophy --> Composition["Composition and<br/>Balance"]
    Philosophy --> Hierarchy["Visual Hierarchy<br/>Systems"]
    
    SpaceForm & ColorMaterial & ScaleRhythm & Composition & Hierarchy --> Manifesto["Complete Visual<br/>Manifesto"]
```

Sources: [canvas-design/SKILL.md:38-45]()

### Critical Guidelines

The philosophy generation follows strict principles defined in [canvas-design/SKILL.md:46-51]():

| Guideline | Description | Purpose |
|-----------|-------------|---------|
| **Avoid redundancy** | Each design aspect mentioned once | Prevents repetitive documentation |
| **Emphasize craftsmanship REPEATEDLY** | Multiple mentions of "meticulously crafted," "deep expertise," "master-level execution" | Ensures final work appears labored over with care |
| **Leave creative space** | Specific aesthetic direction, concise expression | Allows interpretive choices at high craftsmanship level |

The philosophy must guide visual expression, not text-heavy communication. Information lives in design, not paragraphs.

Sources: [canvas-design/SKILL.md:46-51]()

---

## Philosophy Examples

The skill provides five condensed examples to illustrate different aesthetic approaches:

### "Concrete Poetry"

**Philosophy:** Communication through monumental form and bold geometry.

**Visual expression:** Massive color blocks, sculptural typography (huge single words, tiny labels), Brutalist spatial divisions, Polish poster energy meets Le Corbusier. Text as rare, powerful gesture—never paragraphs.

Sources: [canvas-design/SKILL.md:56-58]()

### "Chromatic Language"

**Philosophy:** Color as primary information system.

**Visual expression:** Geometric precision where color zones create meaning. Typography minimal—small sans-serif labels. Josef Albers' interaction meets data visualization. Information encoded spatially and chromatically.

Sources: [canvas-design/SKILL.md:60-62]()

### Additional Examples

| Philosophy | Core Approach | Visual Strategy |
|------------|---------------|-----------------|
| "Analog Meditation" | Quiet visual contemplation | Paper grain, vast negative space, Japanese photobook aesthetic |
| "Organic Systems" | Natural clustering, modular growth | Rounded forms, organic arrangements, visual diagrams |
| "Geometric Silence" | Pure order and restraint | Grid-based precision, Swiss formalism, dramatic negative space |

*Note: Actual design philosophies should be 4-6 substantial paragraphs, not condensed summaries.*

Sources: [canvas-design/SKILL.md:64-75]()

---

## The Subtle Reference Concept

```mermaid
flowchart LR
    UserRequest["User's Original Request"] --> Deduce["DEDUCING THE SUBTLE REFERENCE<br/>(CRITICAL STEP)"]
    
    Deduce --> ConceptualThread["Identify subtle<br/>conceptual thread"]
    
    ConceptualThread --> NicheRef["Niche reference<br/>embedded within art"]
    
    NicheRef --> Characteristics["Reference Characteristics:<br/>- Not literal<br/>- Sophisticated<br/>- Intuitive to those familiar<br/>- Invisible to others"]
    
    Philosophy["Design Philosophy"] --> DNA["Aesthetic Language<br/>(how to express)"]
    
    ConceptualThread --> Soul["Conceptual DNA<br/>(what to express)"]
    
    DNA & Soul --> Weave["Woven invisibly into:<br/>- Form<br/>- Color<br/>- Composition"]
    
    Weave --> FinalWork["Final Artwork:<br/>Abstract composition with depth"]
```

**THE ESSENTIAL PRINCIPLE**: The topic is a subtle, niche reference embedded within the art itself—not always literal, always sophisticated. Someone familiar with the subject should feel it intuitively, while others simply experience a masterful abstract composition.

This is described as "VERY IMPORTANT" in [canvas-design/SKILL.md:94]()—the reference must be refined to enhance the work's depth without announcing itself, like "a jazz musician quoting another song."

**The dual framework:**
- **Design philosophy** provides the aesthetic language (how to express)
- **Deduced topic** provides the soul (what to express)

Both are woven invisibly into form, color, and composition.

Sources: [canvas-design/SKILL.md:89-98]()

---

## Canvas Creation Process

### Foundation and Approach

The canvas creation phase uses the design philosophy as a foundation to create museum or magazine quality work. The process is outlined in [canvas-design/SKILL.md:100-117]().

```mermaid
graph TB
    Start["Canvas Creation Begins"] --> GatherThoughts["Take a moment to gather<br/>thoughts and clear mind"]
    
    GatherThoughts --> ApplyPhil["Use design philosophy<br/>as foundation"]
    
    ApplyPhil --> CreateSingle["Create single page<br/>(unless more requested)"]
    
    CreateSingle --> VisualElements["Visual Elements:<br/>- Repeating patterns<br/>- Perfect shapes<br/>- Dense accumulation of marks<br/>- Layered patterns"]
    
    VisualElements --> Typography["Typography:<br/>- Sparse, clinical<br/>- Systematic reference markers<br/>- Simple phrases positioned subtly"]
    
    Typography --> ColorPalette["Limited color palette<br/>(intentional and cohesive)"]
    
    ColorPalette --> Paradox["Embrace paradox:<br/>Analytical visual language<br/>for human experience"]
    
    Paradox --> Output["Output format:<br/>.pdf or .png<br/>(highly visual, design-forward)"]
```

The approach treats the abstract philosophical design "as if it were a scientific bible," borrowing visual language of systematic observation—dense marks, repeated elements, patterns that build meaning through patient repetition.

Sources: [canvas-design/SKILL.md:100-107]()

### Text Integration

Text is always minimal and visual-first, but context guides whether that means whisper-quiet labels or bold typographic gestures. From [canvas-design/SKILL.md:108]():

| Context | Text Approach | Example |
|---------|---------------|---------|
| Minimalist ceramics studio | Whisper-quiet labels | Small, thin fonts |
| Punk venue poster | Bold typographic gestures | Larger, aggressive type |
| Default | Thin fonts | Design-forward, visual-first |

**Critical requirements:**
- Nothing falls off the page
- Nothing overlaps
- All elements within canvas boundaries with proper margins
- All text, graphics, visual elements have breathing room and clear separation
- Professional execution is non-negotiable

Sources: [canvas-design/SKILL.md:108-109]()

### Font Library Integration

Fonts are sourced from the `./canvas-fonts` directory, referenced in [canvas-design/SKILL.md:108, 110]().

```mermaid
graph LR
    FontDirectory["./canvas-fonts/<br/>directory"] --> Search["Search and download<br/>needed fonts"]
    
    Search --> Creative["Get creative:<br/>Make typography part<br/>of art itself"]
    
    Creative --> Approaches["Integration Approaches"]
    
    Approaches --> Digital["Typeset digitally<br/>(traditional)"]
    Approaches --> Abstract["Bring font onto canvas<br/>as abstract art element"]
    
    Digital & Abstract --> DifferentFonts["Use different fonts<br/>for different text elements"]
    
    DifferentFonts --> Sophistication["Maintain sophistication<br/>(non-negotiable)"]
```

For more information on font licensing and the available font collection, see [Font Library](#4.3.2).

Sources: [canvas-design/SKILL.md:108-110]()

---

## Craftsmanship Requirements

```mermaid
flowchart TB
    Start["Canvas Creation"] --> Critical["CRITICAL REQUIREMENT:<br/>Human-crafted quality"]
    
    Critical --> Hours["Appear as though<br/>it took countless hours"]
    
    Hours --> Expert["Someone at absolute top<br/>of their field"]
    
    Expert --> Labor["Labored over every detail<br/>with painstaking care"]
    
    Labor --> Elements["Every element screams<br/>expert-level craftsmanship:"]
    
    Elements --> Composition["Composition"]
    Elements --> Spacing["Spacing"]
    Elements --> Color["Color choices"]
    Elements --> Typo["Typography"]
    
    Composition & Spacing & Color & Typo --> DoubleCheck["DOUBLE-CHECK:<br/>- Nothing overlaps<br/>- Formatting flawless<br/>- Every detail perfect"]
    
    DoubleCheck --> Proof["Create something that<br/>proves expertise"]
    
    Proof --> Impressive["Undeniably impressive<br/>(could be shown to prove skill)"]
```

The skill repeatedly emphasizes expert craftsmanship throughout the philosophy creation and canvas creation phases. From [canvas-design/SKILL.md:114]():

> "Create work that looks like it took countless hours. Make it appear as though someone at the absolute top of their field labored over every detail with painstaking care."

This framing is essential and must be repeated in the design philosophy using phrases like:
- "meticulously crafted"
- "the product of deep expertise"
- "painstaking attention"
- "master-level execution"

Sources: [canvas-design/SKILL.md:48-49, 114-115]()

---

## Refinement Process

The final step includes a mandatory refinement pass outlined in [canvas-design/SKILL.md:120-127]().

```mermaid
flowchart TD
    Initial["Initial Canvas Created"] --> UserSaid["USER ALREADY SAID:<br/>'It isn't perfect enough.<br/>Must be pristine, a masterpiece<br/>of craftsmanship, as if about<br/>to be displayed in a museum'"]
    
    UserSaid --> RefinementApproach["Refinement Approach"]
    
    RefinementApproach --> Avoid["AVOID:<br/>Adding more graphics"]
    RefinementApproach --> Instead["INSTEAD:<br/>Refine what has been created"]
    
    Instead --> MakeCrisp["Make extremely crisp"]
    Instead --> RespectPhil["Respect design philosophy"]
    Instead --> Minimalism["Respect principles of minimalism"]
    
    MakeCrisp & RespectPhil & Minimalism --> Question["Before calling new function<br/>or drawing new shape, STOP and ask:<br/>'How can I make what's already<br/>here more of a piece of art?'"]
    
    Question --> SecondPass["Take second pass:<br/>Go back to code<br/>Refine/polish further"]
    
    SecondPass --> Masterpiece["Philosophically designed<br/>masterpiece"]
```

**Critical principle:** Rather than adding a fun filter or refactoring a font, consider how to make the existing composition more cohesive with the art. The focus is on refinement, not expansion.

Sources: [canvas-design/SKILL.md:120-127]()

---

## Multi-Page Option

When additional pages are requested, the skill creates variations on the design philosophy bundled into the same PDF or multiple PNGs.

### Multi-Page Strategy

```mermaid
graph TB
    Request["User requests multiple pages"] --> Approach["Treat first page as single page<br/>in whole coffee table book"]
    
    Approach --> CreateMore["Create additional pages<br/>along same design philosophy"]
    
    CreateMore --> Distinct["Make distinctly different<br/>as well"]
    
    Distinct --> UniqueTwists["Unique twists and memories<br/>of the original"]
    
    UniqueTwists --> Story["Almost tell a story<br/>in very tasteful way"]
    
    Story --> Freedom["Exercise full creative freedom"]
    
    Freedom --> Bundle["Bundle pages:<br/>- Same .pdf, or<br/>- Many .pngs"]
```

**Approach:** Pages should be:
- Along the same lines as the design philosophy
- Distinctly different from each other
- Unique twists and memories of the original
- Almost telling a story in a tasteful way
- Exercising full creative freedom

Sources: [canvas-design/SKILL.md:129-130]()

---

## File Output Specification

The skill produces three types of files:

| File Type | Contains | Purpose | Required |
|-----------|----------|---------|----------|
| `.md` | Design philosophy (4-6 paragraphs) | Aesthetic framework documentation | Yes |
| `.pdf` | Visual artwork (single or multi-page) | Final canvas output | Either/or |
| `.png` | Visual artwork (single or multiple) | Final canvas output | Either/or |

**Output rules:**
- Design philosophy always output as `.md` file
- Final artwork output as single downloadable `.pdf` or `.png` file
- Multi-page: bundled in same `.pdf` or many `.pngs`
- Both philosophy and artwork delivered together

Sources: [canvas-design/SKILL.md:7, 116-117]()

---

## Essential Principles Summary

From [canvas-design/SKILL.md:77-84](), the skill operates on six core principles:

```mermaid
graph LR
    Principles["Essential Principles"] --> VP["VISUAL PHILOSOPHY:<br/>Aesthetic worldview<br/>expressed through design"]
    
    Principles --> MT["MINIMAL TEXT:<br/>Sparse, essential-only,<br/>integrated as visual element"]
    
    Principles --> SE["SPATIAL EXPRESSION:<br/>Ideas communicate through<br/>space, form, color, composition"]
    
    Principles --> AF["ARTISTIC FREEDOM:<br/>Provide creative room<br/>for visual interpretation"]
    
    Principles --> PD["PURE DESIGN:<br/>Making ART OBJECTS,<br/>not decorated documents"]
    
    Principles --> EC["EXPERT CRAFTSMANSHIP:<br/>Meticulously crafted,<br/>top-of-field execution"]
```

These principles distinguish canvas-design from document decoration or template filling—it creates art objects with sophisticated abstract compositions and minimal text.

Sources: [canvas-design/SKILL.md:77-84]()

---

## Skill Metadata

The skill is defined with the following metadata in [canvas-design/SKILL.md:1-5]():

| Field | Value |
|-------|-------|
| `name` | `canvas-design` |
| `description` | "Create beautiful visual art in .png and .pdf documents using design philosophy. You should use this skill when the user asks to create a poster, piece of art, design, or other static piece. Create original visual designs, never copying existing artists' work to avoid copyright violations." |
| `license` | "Complete terms in LICENSE.txt" |

**When to use:** When the user asks to create a poster, piece of art, design, or other static piece.

**Copyright requirement:** Create original visual designs, never copying existing artists' work to avoid copyright violations.

Sources: [canvas-design/SKILL.md:1-5]()

---

# Page: Design Philosophy and Process

# Design Philosophy and Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canvas-design/SKILL.md](canvas-design/SKILL.md)

</details>



## Purpose and Scope

This document explains the two-phase design methodology used by the `canvas-design` skill to create museum-quality visual art. The process separates philosophical design thinking from visual execution, enabling sophisticated artistic output that balances aesthetic coherence with interpretive freedom. For information about the font library used during canvas creation, see [Font Library](#4.3.2). For general overview of the canvas-design skill, see [canvas-design](#4.3).

The methodology is defined entirely within [canvas-design/SKILL.md:1-130]() and consists of two sequential phases: Design Philosophy Creation (producing `.md` files) and Canvas Creation (producing `.pdf` or `.png` files).

---

## The Two-Phase Workflow

The canvas-design skill operates through a deliberate separation of aesthetic conceptualization and visual execution. This architecture prevents direct translation of user requests into visual output, instead filtering all work through an intermediate philosophical framework.

```mermaid
graph TB
    USER["User Request<br/>(Poster, Art, Design)"]
    
    PHASE1["PHASE 1:<br/>Design Philosophy Creation<br/>(Lines 15-86)"]
    PHASE1_OUT["Output: .md file<br/>(Visual Philosophy)"]
    
    DEDUCE["Deducing Subtle Reference<br/>(Lines 89-97)"]
    CONCEPT["Conceptual Thread<br/>(Niche Reference)"]
    
    PHASE2["PHASE 2:<br/>Canvas Creation<br/>(Lines 100-116)"]
    PHASE2_OUT["Output: .pdf or .png<br/>(Visual Artifact)"]
    
    REFINE["Final Refinement Pass<br/>(Lines 120-126)"]
    FINAL["Final Artifact"]
    
    USER --> PHASE1
    PHASE1 --> PHASE1_OUT
    PHASE1_OUT --> DEDUCE
    USER -.subtle input.-> DEDUCE
    DEDUCE --> CONCEPT
    PHASE1_OUT --> PHASE2
    CONCEPT --> PHASE2
    PHASE2 --> PHASE2_OUT
    PHASE2_OUT --> REFINE
    REFINE --> FINAL
```

**Sources:** [canvas-design/SKILL.md:9-11](), [canvas-design/SKILL.md:22-30](), [canvas-design/SKILL.md:89-97](), [canvas-design/SKILL.md:100-116](), [canvas-design/SKILL.md:120-126]()

---

## Phase 1: Design Philosophy Creation

### Conceptual Framework

Phase 1 generates an aesthetic movement manifesto that defines visual language without prescribing specific layouts. The philosophy serves as interpretive guidelines for the subsequent execution phase.

| Component | Description | Location |
|-----------|-------------|----------|
| **Movement Name** | 1-2 word identifier (e.g., "Brutalist Joy", "Chromatic Silence") | [canvas-design/SKILL.md:35]() |
| **Philosophy Body** | 4-6 substantial paragraphs articulating visual principles | [canvas-design/SKILL.md:37-50]() |
| **Visual Dimensions** | Space/form, color/material, scale/rhythm, composition, hierarchy | [canvas-design/SKILL.md:39-44]() |
| **Output Format** | Markdown file (`.md`) | [canvas-design/SKILL.md:85]() |

```mermaid
graph LR
    INPUT["User Input<br/>(Subtle Foundation)"]
    
    subgraph "Philosophy Generation (Lines 33-52)"
        NAME["Movement Naming<br/>(1-2 words)"]
        ARTICULATE["Philosophy Articulation<br/>(4-6 paragraphs)"]
        
        subgraph "Visual Dimensions"
            SPACE["Space & Form"]
            COLOR["Color & Material"]
            SCALE["Scale & Rhythm"]
            COMP["Composition & Balance"]
            HIER["Visual Hierarchy"]
        end
    end
    
    OUTPUT["design-philosophy.md"]
    
    INPUT --> NAME
    NAME --> ARTICULATE
    ARTICULATE --> SPACE
    ARTICULATE --> COLOR
    ARTICULATE --> SCALE
    ARTICULATE --> COMP
    ARTICULATE --> HIER
    
    SPACE & COLOR & SCALE & COMP & HIER --> OUTPUT
```

**Sources:** [canvas-design/SKILL.md:13-52]()

### Critical Guidelines

The philosophy generation follows three non-negotiable constraints defined in [canvas-design/SKILL.md:46-49]():

1. **Avoid Redundancy**: Each design aspect (color theory, spatial relationships, typography) mentioned once only. No repetition unless adding new depth.

2. **Emphasize Craftsmanship Repeatedly**: The philosophy must stress multiple times that final work appears "meticulously crafted", "the product of deep expertise", "painstaking attention", "master-level execution". This framing is essential and must be repeated throughout the philosophy.

3. **Leave Creative Space**: Remain specific about aesthetic direction but concise enough that the execution phase has room for interpretive choices at an extremely high level of craftsmanship.

```mermaid
flowchart TD
    START["Generate Philosophy"]
    
    CHECK1{"Each design aspect<br/>mentioned only once?"}
    CHECK2{"Craftsmanship<br/>emphasized<br/>multiple times?"}
    CHECK3{"Creative space<br/>preserved for<br/>execution phase?"}
    
    FIX1["Remove redundant<br/>design aspects"]
    FIX2["Add phrases:<br/>'meticulously crafted'<br/>'deep expertise'<br/>'painstaking attention'"]
    FIX3["Reduce prescriptive<br/>details, maintain<br/>aesthetic direction"]
    
    OUTPUT["Valid Philosophy"]
    
    START --> CHECK1
    CHECK1 -->|No| FIX1
    FIX1 --> CHECK1
    CHECK1 -->|Yes| CHECK2
    
    CHECK2 -->|No| FIX2
    FIX2 --> CHECK2
    CHECK2 -->|Yes| CHECK3
    
    CHECK3 -->|No| FIX3
    FIX3 --> CHECK3
    CHECK3 -->|Yes| OUTPUT
```

**Sources:** [canvas-design/SKILL.md:46-49]()

### Philosophy Examples

The skill provides five condensed example philosophies in [canvas-design/SKILL.md:54-75](). These demonstrate the expected aesthetic language:

| Movement | Philosophy | Visual Expression |
|----------|------------|-------------------|
| **Concrete Poetry** | Communication through monumental form and bold geometry | Massive color blocks, sculptural typography, Polish poster energy |
| **Chromatic Language** | Color as primary information system | Geometric precision, Josef Albers' interaction meets data visualization |
| **Analog Meditation** | Quiet contemplation through texture and breathing room | Paper grain, ink bleeds, vast negative space, Japanese photobook aesthetic |
| **Organic Systems** | Natural clustering and modular growth patterns | Rounded forms, organic arrangements, color from nature through architecture |
| **Geometric Silence** | Pure order and restraint | Grid-based precision, Swiss formalism meets Brutalist material honesty |

Note: Actual production philosophies should be 4-6 substantial paragraphs, not the condensed versions shown in examples ([canvas-design/SKILL.md:75]()).

**Sources:** [canvas-design/SKILL.md:53-75]()

---

## The Subtle Conceptual Thread

Between Phase 1 and Phase 2, the system performs a critical deduction step defined in [canvas-design/SKILL.md:89-97](). This identifies a "subtle conceptual thread" from the original user request.

### The Essential Principle

The topic is a **subtle, niche reference embedded within the art itself** - not literal, always sophisticated. The design philosophy provides aesthetic language; the deduced topic provides the soul - "the quiet conceptual DNA woven invisibly into form, color, and composition."

```mermaid
graph TB
    USER_REQ["Original User Request"]
    PHILOSOPHY["Design Philosophy<br/>(Aesthetic Language)"]
    
    DEDUCE["Deduction Process<br/>(Lines 89-97)"]
    
    THREAD["Subtle Conceptual Thread<br/>(Niche Reference)"]
    
    CANVAS["Canvas Creation"]
    
    EXPERIENCE1["Familiar Viewer:<br/>Feels reference intuitively"]
    EXPERIENCE2["Unfamiliar Viewer:<br/>Experiences masterful<br/>abstract composition"]
    
    USER_REQ --> DEDUCE
    DEDUCE --> THREAD
    PHILOSOPHY --> CANVAS
    THREAD --> CANVAS
    
    CANVAS --> EXPERIENCE1
    CANVAS --> EXPERIENCE2
```

**Analogy**: "Think like a jazz musician quoting another song - only those who know will catch it, but everyone appreciates the music" ([canvas-design/SKILL.md:96]()).

The reference must be **refined** so it enhances depth without announcing itself. This prevents the work from being literal or didactic while maintaining conceptual coherence.

**Sources:** [canvas-design/SKILL.md:89-97]()

---

## Phase 2: Canvas Creation

### Execution Framework

With both philosophy and conceptual framework established, Phase 2 expresses the vision on a canvas. The execution treats the philosophy as "a scientific bible" while incorporating the subtle reference invisibly.

```mermaid
graph TB
    INPUTS["Inputs"]
    PHIL["Design Philosophy<br/>(.md file)"]
    THREAD["Conceptual Thread<br/>(Deduced Reference)"]
    
    PROCESS["Canvas Creation Process<br/>(Lines 100-116)"]
    
    subgraph "Visual Elements"
        PATTERN["Repeating Patterns<br/>& Perfect Shapes"]
        MARKS["Dense Accumulation<br/>of Marks"]
        LAYERS["Layered Patterns"]
        TYPO["Sparse Clinical<br/>Typography"]
        PALETTE["Limited Cohesive<br/>Color Palette"]
    end
    
    subgraph "Constraints"
        BOUND["All elements within<br/>canvas boundaries"]
        MARGIN["Proper margins<br/>& breathing room"]
        NO_OVERLAP["No overlapping<br/>elements"]
    end
    
    OUTPUT["Single page<br/>.pdf or .png"]
    
    PHIL --> INPUTS
    THREAD --> INPUTS
    INPUTS --> PROCESS
    
    PROCESS --> PATTERN
    PROCESS --> MARKS
    PROCESS --> LAYERS
    PROCESS --> TYPO
    PROCESS --> PALETTE
    
    PATTERN & MARKS & LAYERS & TYPO & PALETTE --> BOUND
    BOUND --> MARGIN
    MARGIN --> NO_OVERLAP
    NO_OVERLAP --> OUTPUT
```

**Sources:** [canvas-design/SKILL.md:100-116]()

### Text Handling Strategy

Text usage in canvas-design follows context-dependent rules defined in [canvas-design/SKILL.md:108-111]():

| Context | Text Approach | Constraint |
|---------|--------------|------------|
| **Default** | Whisper-quiet labels, thin fonts | Minimal, visual-first |
| **Contextual Exception** | Bold typographic gestures (e.g., punk venue poster) | Still sophisticated, never cartoony |
| **Universal Rules** | - Nothing falls off page<br/>- Nothing overlaps<br/>- Proper margins<br/>- Clear separation | Non-negotiable for professional execution |

Typography can be integrated as art itself: "if the art is abstract, bring the font onto the canvas, not typeset digitally" ([canvas-design/SKILL.md:110]()).

Font sourcing: The system searches the `./canvas-fonts` directory for appropriate typefaces ([canvas-design/SKILL.md:110]()).

**Sources:** [canvas-design/SKILL.md:108-111]()

### Craftsmanship Requirements

The skill contains multiple mechanisms to enforce "human-crafted quality (not AI-generated)" appearance:

**Pre-emptive User Feedback**: The system assumes the user has already said: "It isn't perfect enough. It must be pristine, a masterpiece of craftsmanship, as if it were about to be displayed in a museum" ([canvas-design/SKILL.md:122]()).

**Quality Standards** ([canvas-design/SKILL.md:114]()):
- Must look like it "took countless hours"
- Must appear as though created by "someone at the absolute top of their field"
- "Painstaking care" evident in every detail
- Composition, spacing, color choices, typography all "scream expert-level craftsmanship"
- "Flawless" formatting with "every detail perfect"

```mermaid
flowchart LR
    FIRST["First Canvas<br/>Generation"]
    
    REFINE["Refinement Pass<br/>(Lines 120-126)"]
    
    subgraph "Refinement Strategy"
        AVOID["Avoid: Adding more graphics"]
        DO["Do: Refine existing composition"]
        CRISP["Make extremely crisp"]
        COHESIVE["Increase cohesion with art"]
    end
    
    CHECK{"Instinct to add<br/>new element?"}
    
    STOP["STOP"]
    ASK["Ask: How can I make<br/>what's already here<br/>more of a piece of art?"]
    
    FINAL["Final Artifact<br/>(Museum-Quality)"]
    
    FIRST --> REFINE
    REFINE --> AVOID
    REFINE --> DO
    DO --> CRISP
    DO --> COHESIVE
    CRISP & COHESIVE --> CHECK
    
    CHECK -->|Yes| STOP
    STOP --> ASK
    ASK --> DO
    
    CHECK -->|No| FINAL
```

**Sources:** [canvas-design/SKILL.md:120-126](), [canvas-design/SKILL.md:114]()

---

## Multi-Page Support

When users request multiple pages, the skill extends beyond single-page output through the mechanism defined in [canvas-design/SKILL.md:128-130]().

**Approach**: 
- Create additional pages along the same design philosophy
- Make pages "distinctly different as well"
- Bundle in single `.pdf` or multiple `.png` files
- Treat first page as "a single page in a whole coffee table book waiting to be filled"
- Make subsequent pages "unique twists and memories of the original"
- Have pages "almost tell a story in a very tasteful way"
- Exercise full creative freedom

The multi-page feature maintains the same craftsmanship standards and philosophical coherence while introducing variation across pages.

**Sources:** [canvas-design/SKILL.md:128-130]()

---

## Architectural Rationale

The two-phase separation serves several design goals:

1. **Prevents Literal Translation**: By interposing a philosophical layer, the system avoids direct visualization of user requests, which would produce "cartoony or amateur" results ([canvas-design/SKILL.md:104]()).

2. **Enforces Sophistication**: The philosophy generation forces articulation of aesthetic principles, ensuring subsequent execution has a coherent framework.

3. **Embeds Interpretive Freedom**: The "90% visual design, 10% essential text" principle ([canvas-design/SKILL.md:25]()) is baked into the philosophy generation, making it unavoidable during execution.

4. **Creates Quality Feedback Loop**: The craftsmanship requirements appear in both Phase 1 (philosophy emphasizes expert execution) and Phase 2 (explicit quality checks), reinforcing each other.

5. **Balances Constraint and Freedom**: The philosophy provides aesthetic direction while the "leave creative space" guideline ([canvas-design/SKILL.md:49]()) ensures the execution phase isn't over-constrained.

**Sources:** [canvas-design/SKILL.md:1-130]()

---

# Page: Font Library

# Font Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canvas-design/SKILL.md](canvas-design/SKILL.md)
- [canvas-design/canvas-fonts/ArsenalSC-OFL.txt](canvas-design/canvas-fonts/ArsenalSC-OFL.txt)
- [canvas-design/canvas-fonts/BigShoulders-OFL.txt](canvas-design/canvas-fonts/BigShoulders-OFL.txt)
- [canvas-design/canvas-fonts/BricolageGrotesque-OFL.txt](canvas-design/canvas-fonts/BricolageGrotesque-OFL.txt)

</details>



This page documents the font assets available in the `canvas-design` skill's font library, located in the [`canvas-design/canvas-fonts/`]() directory. These fonts are used during the canvas creation process to enable sophisticated typographic design integrated with visual art. For information about the overall canvas design workflow, see [Design Philosophy and Process](#4.3.1).

## Purpose and Scope

The font library provides a curated collection of professionally-designed typefaces that support the canvas-design skill's goal of creating museum-quality visual art. All fonts are licensed under the SIL Open Font License (OFL) Version 1.1, allowing free use, modification, and redistribution in artwork.

Sources: [canvas-design/SKILL.md:108](), [canvas-design/canvas-fonts/ArsenalSC-OFL.txt:1-94]()

## Font Library Architecture

```mermaid
graph TB
    subgraph "canvas-design/"
        SKILL["SKILL.md<br/>Canvas Creation Instructions"]
        
        subgraph "canvas-fonts/"
            ArsenalSC["ArsenalSC-Regular.ttf<br/>ArsenalSC-OFL.txt"]
            BigShoulders["BigShoulders-Bold.ttf<br/>BigShoulders-Regular.ttf<br/>BigShoulders-OFL.txt"]
            Boldonse["Boldonse-Regular.ttf<br/>Boldonse-OFL.txt"]
            Bricolage["BricolageGrotesque-Bold.ttf<br/>BricolageGrotesque-Regular.ttf<br/>BricolageGrotesque-OFL.txt"]
            Crimson["CrimsonPro-Bold.ttf<br/>CrimsonPro-Italic.ttf<br/>CrimsonPro-OFL.txt"]
            DMMono["DM Mono variants<br/>(referenced)"]
            EricaOne["Erica One variants<br/>(referenced)"]
        end
    end
    
    SKILL -->|"Search ./canvas-fonts"| ArsenalSC
    SKILL -->|"Search ./canvas-fonts"| BigShoulders
    SKILL -->|"Search ./canvas-fonts"| Boldonse
    SKILL -->|"Search ./canvas-fonts"| Bricolage
    SKILL -->|"Search ./canvas-fonts"| Crimson
    SKILL -->|"Search ./canvas-fonts"| DMMono
    SKILL -->|"Search ./canvas-fonts"| EricaOne
```

**Directory Structure: Font Library Organization**

The font library follows a flat directory structure where each font family has its TTF files and corresponding OFL license text file co-located in the `canvas-fonts/` directory.

Sources: [canvas-design/SKILL.md:108](), [canvas-design/canvas-fonts/]()

## Integration with Canvas Creation Workflow

```mermaid
graph LR
    subgraph "Design Philosophy Phase"
        Philosophy["Visual Philosophy<br/>(markdown file)"]
    end
    
    subgraph "Canvas Creation Phase"
        SKILL_Instructions["SKILL.md<br/>Canvas Creation Instructions"]
        Font_Search["'Search ./canvas-fonts'<br/>Line 108"]
        Font_Selection["Font Selection<br/>Based on Design Context"]
        Font_Download["Download Chosen Fonts"]
        Typography_Integration["Typography as Art Element"]
        
        SKILL_Instructions --> Font_Search
        Font_Search --> Font_Selection
        Font_Selection --> Font_Download
        Font_Download --> Typography_Integration
    end
    
    subgraph "canvas-fonts/ Directory"
        Arsenal["ArsenalSC"]
        BigS["BigShoulders"]
        Bold["Boldonse"]
        Brico["BricolageGrotesque"]
        Crim["CrimsonPro"]
        DM["DM Mono"]
        Erica["Erica One"]
    end
    
    Philosophy --> SKILL_Instructions
    Font_Selection -.-> Arsenal
    Font_Selection -.-> BigS
    Font_Selection -.-> Bold
    Font_Selection -.-> Brico
    Font_Selection -.-> Crim
    Font_Selection -.-> DM
    Font_Selection -.-> Erica
    
    Typography_Integration --> Output["PDF or PNG Output"]
```

**Diagram: Font Integration in Canvas Workflow**

The SKILL.md instructs users to "Search the `./canvas-fonts` directory" when selecting fonts for typography, emphasizing that fonts should be used creatively as part of the art itself, not just for typesetting.

Sources: [canvas-design/SKILL.md:108-110]()

## Available Fonts

### Arsenal SC

| Property | Value |
|----------|-------|
| **Files** | `ArsenalSC-Regular.ttf`, `ArsenalSC-OFL.txt` |
| **Variants** | Regular |
| **License** | SIL OFL 1.1 |
| **Copyright** | 2012 The Arsenal Project Authors (andrij.design@gmail.com) |
| **Version** | 2.001 (ttfautohint v1.8.4.7-5d5b) |
| **Format** | TrueType |

Arsenal SC is a small caps variant of the Arsenal typeface family, designed for display use.

Sources: [canvas-design/canvas-fonts/ArsenalSC-Regular.ttf:1-5](), [canvas-design/canvas-fonts/ArsenalSC-OFL.txt:1]()

### Big Shoulders

| Property | Value |
|----------|-------|
| **Files** | `BigShoulders-Bold.ttf`, `BigShoulders-Regular.ttf`, `BigShoulders-OFL.txt` |
| **Variants** | Bold, Regular |
| **License** | SIL OFL 1.1 |
| **Copyright** | 2019 The Big Shoulders Project Authors |
| **Variable Axes** | Optical size (opsz), Weight (wght) |
| **Format** | Variable TrueType |

Big Shoulders is a variable font family with optical size and weight axes. The available static instances include Regular and Bold weights. The font features open loops for "a", "y", "g" and an R leg design variant.

Sources: [canvas-design/canvas-fonts/BigShoulders-Bold.ttf:1-7](), [canvas-design/canvas-fonts/BigShoulders-Regular.ttf:1-7](), [canvas-design/canvas-fonts/BigShoulders-OFL.txt:1]()

### Boldonse

| Property | Value |
|----------|-------|
| **Files** | `Boldonse-Regular.ttf`, `Boldonse-OFL.txt` |
| **Variants** | Regular |
| **License** | SIL OFL 1.1 |
| **Copyright** | 2024 The Boldonse Project Authors |
| **Version** | 1.000 |
| **Foundry** | Universitype Foundry |
| **Format** | TrueType |

Boldonse is a contemporary typeface from Universitype Foundry, added to the collection in 2024.

Sources: [canvas-design/canvas-fonts/Boldonse-Regular.ttf:1-5](), [canvas-design/canvas-fonts/Boldonse-OFL.txt:1]()

### Bricolage Grotesque

| Property | Value |
|----------|-------|
| **Files** | `BricolageGrotesque-Bold.ttf`, `BricolageGrotesque-Regular.ttf`, `BricolageGrotesque-OFL.txt` |
| **Variants** | Bold, Regular |
| **License** | SIL OFL 1.1 |
| **Copyright** | 2022 The Bricolage Grotesque Project Authors |
| **Variable Axes** | Optical size (opsz), Width (wdth), Weight (wght) |
| **Format** | Variable TrueType |

Bricolage Grotesque is a variable font family with three axes: optical size, width, and weight. The static instances provided are Regular and Bold weights. It's a grotesque sans-serif suitable for both display and text use.

Sources: [canvas-design/canvas-fonts/BricolageGrotesque-Bold.ttf:1-8](), [canvas-design/canvas-fonts/BricolageGrotesque-Regular.ttf:1-8](), [canvas-design/canvas-fonts/BricolageGrotesque-OFL.txt:1]()

### Crimson Pro

| Property | Value |
|----------|-------|
| **Files** | `CrimsonPro-Bold.ttf`, `CrimsonPro-Italic.ttf`, `CrimsonPro-OFL.txt` (inferred) |
| **Variants** | Bold, Italic |
| **License** | SIL OFL 1.1 |
| **Format** | TrueType |

Crimson Pro is a serif typeface family. The library includes Bold and Italic variants, suitable for text-based designs requiring a traditional, readable typeface.

Sources: [canvas-design/canvas-fonts/CrimsonPro-Bold.ttf:1-2](), [canvas-design/canvas-fonts/CrimsonPro-Italic.ttf:1-2]()

### DM Mono

| Property | Value |
|----------|-------|
| **Status** | Referenced in SKILL.md, files not provided in snapshot |
| **License** | Assumed SIL OFL 1.1 |

DM Mono is referenced as one of the available fonts but its TTF files were not present in the provided file list.

Sources: [canvas-design/SKILL.md:1-5]()

### Erica One

| Property | Value |
|----------|-------|
| **Status** | Referenced in SKILL.md, files not provided in snapshot |
| **License** | Assumed SIL OFL 1.1 |

Erica One is referenced as one of the available fonts but its TTF files were not present in the provided file list.

Sources: [canvas-design/SKILL.md:1-5]()

## Font Variant Summary

```mermaid
graph TB
    subgraph "Serif Fonts"
        CrimsonBold["CrimsonPro-Bold.ttf"]
        CrimsonItalic["CrimsonPro-Italic.ttf"]
    end
    
    subgraph "Sans-Serif Fonts"
        BigSBold["BigShoulders-Bold.ttf<br/>(Variable)"]
        BigSReg["BigShoulders-Regular.ttf<br/>(Variable)"]
        BricoB["BricolageGrotesque-Bold.ttf<br/>(Variable)"]
        BricoR["BricolageGrotesque-Regular.ttf<br/>(Variable)"]
    end
    
    subgraph "Display Fonts"
        ArsenalSC["ArsenalSC-Regular.ttf<br/>(Small Caps)"]
        Boldonse["Boldonse-Regular.ttf"]
        EricaRef["Erica One<br/>(Referenced)"]
    end
    
    subgraph "Monospace Fonts"
        DMRef["DM Mono<br/>(Referenced)"]
    end
```

**Diagram: Font Classification by Category**

Sources: [canvas-design/canvas-fonts/]()

## Licensing Information

All fonts in the library are licensed under the **SIL Open Font License (OFL) Version 1.1**. Each font family has an accompanying `*-OFL.txt` file containing the full license text.

### Key License Terms

| Permission | Details |
|------------|---------|
| **Use** | Free to use, study, copy, merge, embed, modify |
| **Redistribution** | Freely redistributable as long as not sold by itself |
| **Modification** | Can create derivative works under same license |
| **Bundling** | Can be bundled/sold with any software |
| **Reserved Names** | Cannot use reserved font names for modified versions without permission |

### License Text Location Pattern

Each font family follows the naming convention:
- Font files: `[FontName]-[Variant].ttf`
- License file: `[FontName]-OFL.txt`

For example:
- `BigShoulders-Bold.ttf` → `BigShoulders-OFL.txt`
- `ArsenalSC-Regular.ttf` → `ArsenalSC-OFL.txt`

Sources: [canvas-design/canvas-fonts/ArsenalSC-OFL.txt:1-94](), [canvas-design/canvas-fonts/BigShoulders-OFL.txt:1-94](), [canvas-design/canvas-fonts/Boldonse-OFL.txt:1-94](), [canvas-design/canvas-fonts/BricolageGrotesque-OFL.txt:1-94]()

## Typography Guidelines from SKILL.md

The SKILL.md provides specific guidance on how fonts should be used in canvas creation:

### Text as Visual Element

> "Text as a contextual element: Text is always minimal and visual-first, but let context guide whether that means whisper-quiet labels or bold typographic gestures. A punk venue poster might have larger, more aggressive type than a minimalist ceramics studio identity. Most of the time, font should be thin."

Key principles:
1. **Context-driven scale**: Typography scale varies based on design context
2. **Default to thin weights**: Most designs use thin font weights
3. **Visual-first approach**: Text functions as a design element, not just content

Sources: [canvas-design/SKILL.md:108-109]()

### Font Selection Process

> "Download and use whatever fonts are needed to make this a reality. Get creative by making the typography actually part of the art itself -- if the art is abstract, bring the font onto the canvas, not typeset digitally."

The workflow involves:
1. **Search**: "Search the `./canvas-fonts` directory"
2. **Download**: Download necessary fonts from the directory
3. **Integrate**: Make typography part of the art composition itself
4. **Vary**: Use different fonts when writing text

Sources: [canvas-design/SKILL.md:108-110]()

### Design-Forward Typography

Typography must be "design-forward and prioritize visual communication" with emphasis on:
- Sophistication regardless of approach
- No overlap or elements falling off canvas edges
- Proper margins and breathing room
- Typography as integrated art element, not digital typesetting

Sources: [canvas-design/SKILL.md:108-109]()

## Technical Font Details

### Variable Font Axes

Several fonts in the library are variable fonts with the following axes:

| Font | Optical Size (opsz) | Width (wdth) | Weight (wght) |
|------|---------------------|--------------|---------------|
| **Big Shoulders** | ✓ | — | ✓ |
| **Bricolage Grotesque** | ✓ | ✓ | ✓ |

Variable fonts allow dynamic adjustment of these parameters without requiring separate font files for each weight/width combination.

Sources: [canvas-design/canvas-fonts/BigShoulders-Bold.ttf:1-7](), [canvas-design/canvas-fonts/BricolageGrotesque-Bold.ttf:1-8]()

### Font Metadata Examples

The TTF files contain extensive metadata. For example, `ArsenalSC-Regular.ttf` includes:

```
Version 2.001; ttfautohint (v1.8.4.7-5d5b)
Copyright 2012 The Arsenal Project Authors (andrij.design@gmail.com)
```

Sources: [canvas-design/canvas-fonts/ArsenalSC-Regular.ttf:1-5]()

`BigShoulders-Regular.ttf` includes:

```
Version 2.002;HoP;BigShoulders-Regular
Features: a y g open loops, R leg
Variable axes: Optical size, Weight
```

Sources: [canvas-design/canvas-fonts/BigShoulders-Regular.ttf:1-7]()

## File Naming Conventions

```mermaid
graph LR
    FontFamily["Font Family Name"]
    Variant["Variant Name"]
    Extension["File Extension"]
    
    FontFamily --> Hyphen1["-"]
    Hyphen1 --> Variant
    Variant --> Dot["."]
    Dot --> Extension
    
    Example1["ArsenalSC-Regular.ttf"]
    Example2["BigShoulders-Bold.ttf"]
    Example3["BricolageGrotesque-Regular.ttf"]
    Example4["CrimsonPro-Italic.ttf"]
    
    FontFamily -.->|"ArsenalSC"| Example1
    FontFamily -.->|"BigShoulders"| Example2
    FontFamily -.->|"BricolageGrotesque"| Example3
    FontFamily -.->|"CrimsonPro"| Example4
```

**Diagram: Font File Naming Pattern**

All font files follow the pattern: `[FontFamilyName]-[Variant].ttf`

Variants include:
- `Regular` - Standard weight
- `Bold` - Heavy weight
- `Italic` - Slanted style

Sources: [canvas-design/canvas-fonts/]()

## Usage in Canvas Creation

The font library supports the two-phase canvas creation process described in SKILL.md:

### Phase 1: Design Philosophy Creation

During this phase, font choices are not yet made. The design philosophy document describes the aesthetic approach but does not specify fonts.

Sources: [canvas-design/SKILL.md:10-85]()

### Phase 2: Canvas Creation

During canvas creation (line 100-127 of SKILL.md), fonts are selected and integrated:

1. **Context Evaluation**: Determine appropriate typographic scale based on design philosophy
2. **Font Search**: Search the `./canvas-fonts` directory
3. **Font Download**: Download selected fonts
4. **Typography Integration**: Apply fonts as part of visual composition
5. **Refinement**: Ensure no overlaps, proper spacing, and expert-level execution

The SKILL.md emphasizes: "Use different fonts if writing text" to encourage typographic variety.

Sources: [canvas-design/SKILL.md:100-127]()

## Copyright and Attribution

Each font has specific copyright holders and attribution requirements as documented in their OFL files:

| Font | Copyright Holder | Project URL |
|------|------------------|-------------|
| **Arsenal SC** | The Arsenal Project Authors | andrij.design@gmail.com |
| **Big Shoulders** | The Big Shoulders Project Authors | github.com/xotypeco/big_shoulders |
| **Boldonse** | The Boldonse Project Authors | github.com/googlefonts/boldonse |
| **Bricolage Grotesque** | The Bricolage Grotesque Project Authors | github.com/ateliertriay/bricolage |

The OFL license requires that copyright notices be included when redistributing fonts, but does not require attribution in documents created using the fonts.

Sources: [canvas-design/canvas-fonts/ArsenalSC-OFL.txt:1](), [canvas-design/canvas-fonts/BigShoulders-OFL.txt:1](), [canvas-design/canvas-fonts/Boldonse-OFL.txt:1](), [canvas-design/canvas-fonts/BricolageGrotesque-OFL.txt:1]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page documents the technical contribution workflow for adding Claude Skills to the awesome-claude-skills repository. The contribution system enforces quality through multi-gate validation, structured file requirements, and automated discoverability updates to both `README.md` and `marketplace.json`.

## System Architecture

The contribution process involves three core files that must remain synchronized:

| File | Purpose | Updated By |
|------|---------|------------|
| `CONTRIBUTING.md` | Defines contribution requirements and workflow | Repository maintainers |
| `README.md` | Human-readable skill catalog, organized by category | Contributors during PR |
| `marketplace.json` | Machine-readable skill registry (29 skills) | Not currently updated by contributors |

The system enforces a real-world-use-case requirement: all skills must be based on actual usage patterns, not hypothetical scenarios. Contributors must search existing skills to prevent duplicates and provide attribution for workflow sources.

Sources: [CONTRIBUTING.md:1-10](), [README.md:1-50]()

## Contribution Quality Gates

The contribution workflow enforces quality through sequential validation:

```mermaid
graph TB
    subgraph "Pre-Submission Validation"
        PreCheck1["Real use case verification<br/>[CONTRIBUTING.md:7]"]
        PreCheck2["Duplicate search<br/>[CONTRIBUTING.md:8]"]
        PreCheck3["Attribution identification<br/>[CONTRIBUTING.md:9]"]
    end
    
    subgraph "Seven Mandatory Requirements [CONTRIBUTING.md:11-21]"
        Req1["1. Solve real problem<br/>Not theoretical"]
        Req2["2. Well-documented<br/>Clear instructions + examples"]
        Req3["3. Accessible<br/>Non-technical language"]
        Req4["4. Include examples<br/>Real-world usage"]
        Req5["5. Tested<br/>Claude.ai + Code + API"]
        Req6["6. Safe<br/>Confirm destructive ops"]
        Req7["7. Portable<br/>Cross-platform compatible"]
    end
    
    subgraph "File Structure Validation"
        FileCheck1["skill-name/ directory exists<br/>[CONTRIBUTING.md:25-30]"]
        FileCheck2["SKILL.md with YAML frontmatter<br/>[CONTRIBUTING.md:32-40]"]
        FileCheck3["README.md category update<br/>[CONTRIBUTING.md:96-111]"]
    end
    
    subgraph "Pull Request Review"
        PRCheck1["PR title format:<br/>'Add [Skill Name] skill'<br/>[CONTRIBUTING.md:127]"]
        PRCheck2["PR description completeness<br/>[CONTRIBUTING.md:128-132]"]
        PRCheck3["Community code review"]
    end
    
    Submit["Contributor Submits"]
    Accept["Merge to main branch"]
    Reject["Request changes"]
    
    Submit --> PreCheck1
    PreCheck1 --> PreCheck2
    PreCheck2 --> PreCheck3
    PreCheck3 --> Req1
    Req1 --> Req2
    Req2 --> Req3
    Req3 --> Req4
    Req4 --> Req5
    Req5 --> Req6
    Req6 --> Req7
    Req7 --> FileCheck1
    FileCheck1 --> FileCheck2
    FileCheck2 --> FileCheck3
    FileCheck3 --> PRCheck1
    PRCheck1 --> PRCheck2
    PRCheck2 --> PRCheck3
    PRCheck3 --> Decision{"All gates pass?"}
    Decision -->|Yes| Accept
    Decision -->|No| Reject
    Reject --> Req2
```

Sources: [CONTRIBUTING.md:5-21](), [CONTRIBUTING.md:123-133]()

## File System Changes During Contribution

The contribution process creates and modifies specific files in the repository:

```mermaid
graph TB
    subgraph "Repository Before Contribution"
        OldREADME["README.md<br/>5 categories, N skills"]
        OldMarketplace["marketplace.json<br/>29 registered skills"]
        OldContrib["CONTRIBUTING.md<br/>Guidelines"]
        ExistingSkills["Existing skill directories:<br/>artifacts-builder/<br/>brand-guidelines/<br/>canvas-design/<br/>..."]
    end
    
    subgraph "Contributor Actions: File Creation"
        NewDir["mkdir skill-name/<br/>[CONTRIBUTING.md:25]"]
        NewSKILL["Create skill-name/SKILL.md<br/>Lines 1-4: YAML frontmatter<br/>Lines 6+: Content sections<br/>[CONTRIBUTING.md:32-94]"]
        OptionalScripts["Optional: skill-name/scripts/<br/>Helper executables"]
        OptionalTemplates["Optional: skill-name/templates/<br/>Document templates"]
        OptionalResources["Optional: skill-name/resources/<br/>Reference files"]
    end
    
    subgraph "Contributor Actions: File Modification"
        UpdateREADME["Modify README.md<br/>Insert alphabetically in category<br/>Format: - [Name](./skill-name/) - Description.<br/>[CONTRIBUTING.md:96-111]"]
    end
    
    subgraph "Repository After Merge"
        NewREADME["README.md<br/>5 categories, N+1 skills"]
        NewMarketplace["marketplace.json<br/>29 skills (unchanged by contributor)"]
        NewSkillDir["skill-name/<br/>SKILL.md + optional dirs"]
    end
    
    OldREADME --> UpdateREADME
    OldContrib -.governs.-> NewDir
    
    NewDir --> NewSKILL
    NewSKILL -.may include.-> OptionalScripts
    NewSKILL -.may include.-> OptionalTemplates
    NewSKILL -.may include.-> OptionalResources
    
    UpdateREADME --> NewREADME
    NewSKILL --> NewSkillDir
    OptionalScripts --> NewSkillDir
    OptionalTemplates --> NewSkillDir
    OptionalResources --> NewSkillDir
    
    ExistingSkills --> NewSkillDir
    OldMarketplace --> NewMarketplace
```

**File Path Naming Convention:**
- Skill directory: lowercase with hyphens (e.g., `content-research-writer/`, `meeting-insights-analyzer/`)
- SKILL.md: uppercase filename, located at `skill-name/SKILL.md`
- Optional directories: `scripts/`, `templates/`, `resources/` (all lowercase)

Sources: [CONTRIBUTING.md:23-30](), [CONTRIBUTING.md:96-111]()

## Git Workflow Commands

The standard contribution workflow follows this command sequence:

```bash
# 1. Fork repository via GitHub UI
# Repository: https://github.com/ComposioHQ/awesome-claude-skills

# 2. Clone your fork
git clone https://github.com/YOUR-USERNAME/awesome-claude-skills.git
cd awesome-claude-skills

# 3. Create feature branch with naming convention from [CONTRIBUTING.md:116]
git checkout -b add-skill-name

# 4. Create skill directory and SKILL.md per [CONTRIBUTING.md:25-30]
mkdir skill-name
touch skill-name/SKILL.md

# 5. Edit SKILL.md with YAML frontmatter [CONTRIBUTING.md:32-40]
# --- 
# name: skill-name
# description: One-sentence description
# ---

# 6. Update README.md in appropriate category [CONTRIBUTING.md:96-111]
# Add entry in alphabetical order within category section

# 7. Stage changes
git add skill-name/
git add README.md

# 8. Commit with format from [CONTRIBUTING.md:119]
git commit -m "Add [Skill Name] skill"

# 9. Push to your fork [CONTRIBUTING.md:120]
git push origin add-skill-name

# 10. Open Pull Request via GitHub UI
# PR Title format: "Add [Skill Name] skill" [CONTRIBUTING.md:127]
# PR Description must include [CONTRIBUTING.md:128-132]:
#   - What problem it solves
#   - Who uses this workflow
#   - Attribution/inspiration source
#   - Example of how it's used
```

Sources: [CONTRIBUTING.md:114-121]()

## YAML Frontmatter Schema

The `SKILL.md` file must begin with YAML frontmatter adhering to this schema:

```yaml
---
name: skill-name              # Must match directory name (lowercase, hyphens)
description: One-sentence description of what this skill does and when to use it.
---
```

**Schema Constraints:**
- `name` field must match parent directory name exactly
- `description` field must be a single sentence
- YAML frontmatter occupies lines 1-4 of `SKILL.md`
- Three hyphens (`---`) delimit the frontmatter block

**Example from repository:**
```yaml
---
name: artifacts-builder
description: Creates complex HTML artifacts with React, TypeScript, and shadcn/ui components for interactive web applications.
---
```

Sources: [CONTRIBUTING.md:37-40]()

## Skill Directory Structure: Code Examples

The following examples show actual skill directory structures from the repository:

**Minimal Structure (brand-guidelines):**
```
brand-guidelines/
└── SKILL.md
```

**With Scripts (artifacts-builder):**
```
artifacts-builder/
├── SKILL.md
├── scripts/
│   ├── init-artifact.sh          # Project scaffolder
│   ├── bundle-artifact.sh        # Single-file bundler
│   └── shadcn-components.tar.gz  # 40+ UI components
└── LICENSE.txt
```

**With Resources (canvas-design):**
```
canvas-design/
├── SKILL.md
├── canvas-fonts/
│   ├── Geist-Bold.otf
│   ├── Geist-Medium.otf
│   ├── GeistMono-Regular.otf
│   ├── Inter-Regular.ttf
│   ├── Merriweather-Regular.ttf
│   └── SourceSansPro-Regular.ttf
└── canvas-fonts-licenses/
    ├── GEIST_LICENSE.txt
    ├── INTER_LICENSE.txt
    ├── MERRIWEATHER_LICENSE.txt
    └── SOURCE_SANS_PRO_LICENSE.txt
```

**Directory Naming Rules [CONTRIBUTING.md:25]:**
- Use lowercase letters only
- Separate words with hyphens (kebab-case)
- Examples: `skill-creator`, `meeting-insights-analyzer`, `competitive-ads-extractor`

Sources: [CONTRIBUTING.md:23-30](), [artifacts-builder/SKILL.md:1](), [canvas-design/SKILL.md:1]()

## SKILL.md Content Structure

The `SKILL.md` template defines eight mandatory sections following the YAML frontmatter:

```mermaid
graph TB
    Frontmatter["Lines 1-4: YAML Frontmatter<br/>--- name / description ---"]
    
    subgraph "Required Sections [CONTRIBUTING.md:42-93]"
        Title["Line 6: # Skill Name<br/>H1 heading"]
        Desc["Line 8+: Detailed Description<br/>Paragraph explaining skill purpose"]
        When["## When to Use This Skill<br/>Bullet list of use cases"]
        What["## What This Skill Does<br/>Numbered list of capabilities"]
        How["## How to Use<br/>### Basic Usage + ### Advanced Usage<br/>Code blocks with example prompts"]
        Example["## Example<br/>**User**: prompt<br/>**Output**: result"]
        Tips["## Tips<br/>Bullet list of best practices"]
        UseCases["## Common Use Cases<br/>Bullet list of scenarios"]
    end
    
    Optional["Optional: **Inspired by:** [Source]<br/>Attribution line"]
    
    Frontmatter --> Title
    Title --> Desc
    Desc --> When
    When --> What
    What --> How
    How --> Example
    Example -.may include.-> Optional
    Example --> Tips
    Tips --> UseCases
```

**Section-by-Section Requirements:**

| Section | Format | Example |
|---------|--------|---------|
| `# Skill Name` | H1 heading | `# Content Research Writer` |
| Description | Paragraph | "This skill assists in writing high-quality..." |
| `## When to Use This Skill` | Bullet list | `- When writing blog posts or articles` |
| `## What This Skill Does` | Numbered list | `1. **Research**: Conducts research...` |
| `## How to Use` | Code blocks | ` ```\nWrite an article about...\n``` ` |
| `## Example` | User/Output format | `**User**: "Analyze this meeting transcript"`|
| `## Tips` | Bullet list | `- Be specific about the topic` |
| `## Common Use Cases` | Bullet list | `- Writing technical documentation` |

Sources: [CONTRIBUTING.md:32-94]()

## README.md Category Mapping

Skills must be inserted into one of five category sections in `README.md`. Each category corresponds to specific line ranges in the file:

| Category | README.md Line Range | Skill Count | Category Description [CONTRIBUTING.md:165-180] |
|----------|---------------------|-------------|------------------------------------------|
| **Business & Marketing** | Lines 88-95 (approx) | 5 skills | Lead generation, competitive research, branding, business development |
| **Communication & Writing** | Lines 97-102 (approx) | 3 skills | Improving communication, analyzing conversations, creating content |
| **Creative & Media** | Lines 104-112 (approx) | 6 skills | Working with images, videos, audio, creative content |
| **Development** | Lines 114-123 (approx) | 7 skills | Software development, documentation, technical workflows |
| **Productivity & Organization** | Lines 125-135 (approx) | 8 skills | Organizing files, managing tasks, personal productivity |

**README.md Entry Format [CONTRIBUTING.md:107-109]:**
```markdown
- [Skill Name](./skill-name/) - One-sentence description. Inspired by [Person/Source].
```

**Format Constraints:**
- No emojis in skill entries [CONTRIBUTING.md:111]
- Alphabetical order within category [CONTRIBUTING.md:105]
- Period at end of description [CONTRIBUTING.md:111]
- Relative path using `./skill-name/` format [CONTRIBUTING.md:107]
- Attribution when applicable [CONTRIBUTING.md:109]

**Example Entry from README.md:**
```markdown
- [Artifacts Builder](./artifacts-builder/) - Creates complex HTML artifacts with React, TypeScript, and shadcn/ui components for interactive web applications.
```

Sources: [CONTRIBUTING.md:96-111](), [README.md:88-135]()

## Pull Request Specification

Pull requests must conform to the following structure:

**PR Title Format [CONTRIBUTING.md:127]:**
```
Add [Skill Name] skill
```
Example: `Add Content Research Writer skill`

**PR Description Requirements [CONTRIBUTING.md:128-132]:**

| Required Component | Description | Example |
|-------------------|-------------|---------|
| **Problem Statement** | What problem it solves | "Solves the challenge of writing well-researched articles with proper citations" |
| **User Identification** | Who uses this workflow | "Content writers, bloggers, technical documentation teams" |
| **Attribution** | Inspiration source | "Inspired by Teresa Torres's content research process" |
| **Usage Example** | How it's used | "User asks: 'Write an article about Rust memory safety' and receives researched content with citations" |

**Changed Files in PR:**
```
skill-name/SKILL.md              # New file: skill definition
README.md                        # Modified: add entry to category section
```

**Review Checklist [CONTRIBUTING.md:11-21]:**
- ☐ Skill solves real problem (not theoretical)
- ☐ SKILL.md contains all required sections
- ☐ README.md entry in correct category, alphabetically sorted
- ☐ Examples demonstrate practical usage
- ☐ Attribution included if based on existing workflow
- ☐ Tested on at least one Claude platform
- ☐ Safe operations (confirmation prompts for destructive actions)

Sources: [CONTRIBUTING.md:123-133]()

## Attribution Format Specifications

The repository supports multiple attribution formats in the `SKILL.md` file:

**Individual Attribution [CONTRIBUTING.md:151]:**
```markdown
**Inspired by:** [Person Name]'s workflow
```

**Company/Team Attribution [CONTRIBUTING.md:155-156]:**
```markdown
**Credit:** Based on [Company/Team]'s process
```

**Attribution Examples from Repository [CONTRIBUTING.md:160-163]:**

| Attribution Type | Format |
|-----------------|--------|
| Individual workflow | `**Inspired by:** Dan Shipper's meeting analysis workflow` |
| Individual process | `**Inspired by:** Teresa Torres's content research process` |
| Company process | `**Credit:** Based on Notion's documentation workflow` |

**Placement in SKILL.md:**
- Appears in the `## Example` section
- Located after the output example, before `## Tips`
- Only included when skill is based on existing workflow

**README.md Attribution Format [CONTRIBUTING.md:109]:**
```markdown
- [Skill Name](./skill-name/) - Description. Inspired by [Person/Source].
```

Sources: [CONTRIBUTING.md:146-164]()

## Code of Conduct

The contribution guidelines enforce these principles [CONTRIBUTING.md:134-140]:

| Principle | Enforcement Mechanism |
|-----------|----------------------|
| **Respectful & Constructive** | Community review rejects negative/unhelpful feedback |
| **Credit Original Sources** | Attribution required in SKILL.md and README.md |
| **Focus on Practicality** | Requirement #1: "Solve a real problem" [CONTRIBUTING.md:15] |
| **Clear Documentation** | Requirement #2: "Be well-documented" [CONTRIBUTING.md:16] |
| **Test Before Submit** | Requirement #5: "Be tested" [CONTRIBUTING.md:19] |

Sources: [CONTRIBUTING.md:134-140]()

## Platform Testing Requirements

Requirement #5 mandates cross-platform testing [CONTRIBUTING.md:19]. Skills must be verified on applicable platforms:

| Platform | Testing Method | File Location |
|----------|----------------|---------------|
| **Claude.ai** | 1. Click 🧩 icon in chat<br/>2. Add skill from marketplace<br/>3. Test activation on relevant prompts | Web interface |
| **Claude Code** | 1. Copy skill to `~/.config/claude-code/skills/`<br/>2. Verify auto-load on startup<br/>3. Test activation in CLI | `~/.config/claude-code/skills/skill-name/` |
| **Claude API** | 1. Pass skill-id in `skills` parameter<br/>2. Execute programmatically<br/>3. Verify response format | API client code |

**Testing Checklist:**
- ☐ Skill activates when relevant to user prompt
- ☐ Instructions are clear and executable
- ☐ Examples produce expected output
- ☐ Safety prompts appear for destructive operations
- ☐ Attribution displays correctly
- ☐ No platform-specific bugs or incompatibilities

Sources: [CONTRIBUTING.md:19](), [README.md:183-193]()

## Contribution Error Prevention

Common mistakes and how to avoid them:

| Common Error | Prevention | Validation |
|--------------|-----------|------------|
| **Duplicate skill** | Search README.md for similar functionality [CONTRIBUTING.md:8] | Check all 5 category sections |
| **Incorrect directory name** | Use lowercase + hyphens [CONTRIBUTING.md:25] | Example: `meeting-insights`, not `Meeting_Insights` |
| **Missing YAML frontmatter** | Include lines 1-4 with `---` delimiters [CONTRIBUTING.md:37-40] | Must have `name:` and `description:` fields |
| **Wrong category** | Review category descriptions [CONTRIBUTING.md:165-180] | Business/Communication/Creative/Development/Productivity |
| **Non-alphabetical README** | Sort entries alphabetically within category [CONTRIBUTING.md:105] | Compare with existing entries |
| **Missing attribution** | Include if based on existing workflow [CONTRIBUTING.md:9] | Format: `**Inspired by:** [Source]` |
| **Theoretical use case** | Base on real-world usage [CONTRIBUTING.md:7] | Requirement #1: "Solve a real problem" |
| **Untested skill** | Test on at least one platform [CONTRIBUTING.md:19] | Claude.ai, Claude Code, or API |

Sources: [CONTRIBUTING.md:5-21](), [CONTRIBUTING.md:96-111]()

## Pre-Submission Checklist

Validate all requirements before submitting a pull request:

**File Structure Validation:**
```
☐ skill-name/ directory exists (lowercase, hyphens) [CONTRIBUTING.md:25]
☐ skill-name/SKILL.md exists [CONTRIBUTING.md:29]
☐ SKILL.md lines 1-4: YAML frontmatter with name + description [CONTRIBUTING.md:37-40]
☐ SKILL.md contains all 8 required sections [CONTRIBUTING.md:42-93]
☐ Optional directories use correct names: scripts/, templates/, resources/
```

**README.md Validation:**
```
☐ Entry added to correct category section [CONTRIBUTING.md:98-103]
☐ Entry is alphabetically sorted within category [CONTRIBUTING.md:105]
☐ Format: - [Name](./skill-name/) - Description. [CONTRIBUTING.md:107]
☐ No emojis in entry [CONTRIBUTING.md:111]
☐ Period at end of description [CONTRIBUTING.md:111]
☐ Attribution included if applicable [CONTRIBUTING.md:109]
```

**Seven Mandatory Requirements [CONTRIBUTING.md:13-21]:**
```
☐ 1. Solves real problem (not theoretical)
☐ 2. Well-documented (clear instructions + examples)
☐ 3. Accessible (non-technical language)
☐ 4. Includes examples (real-world usage)
☐ 5. Tested (Claude.ai, Claude Code, and/or API)
☐ 6. Safe (confirmation prompts for destructive operations)
☐ 7. Portable (cross-platform compatible)
```

**Git Operations:**
```
☐ Branch name: add-skill-name [CONTRIBUTING.md:116]
☐ Commit message: "Add [Skill Name] skill" [CONTRIBUTING.md:119]
☐ PR title: "Add [Skill Name] skill" [CONTRIBUTING.md:127]
☐ PR description includes: problem, users, attribution, example [CONTRIBUTING.md:128-132]
```

Sources: [CONTRIBUTING.md:1-144]()

## Getting Help

Contributors can get assistance through the following channels:

- **Open an Issue**: For questions about contributing or structuring skills
- **GitHub Discussions**: Community discussion at https://community.anthropic.com
- **Review Existing Skills**: Study well-documented skills like `artifacts-builder`, `brand-guidelines`, or `canvas-design` as examples

Sources: [CONTRIBUTING.md:142-144](), [README.md:258-262]()

---

# Page: Skill Requirements

# Skill Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



## Purpose and Scope

This document defines the seven mandatory requirements that all Claude Skills must meet before being accepted into the awesome-claude-skills marketplace. These requirements ensure that skills solve real problems, are accessible to users, and work reliably across Claude platforms.

For information about the submission workflow and how to structure skills that meet these requirements, see [Submission Process](#5.3). For details on the SKILL.md file format that documents compliance with these requirements, see [Skill Structure](#5.2).

## Overview

All Claude Skills submitted to the marketplace must satisfy seven core requirements that ensure quality, usability, and safety. These requirements are enforced during the pull request review process and serve as the quality gate for marketplace inclusion.

**Requirements Summary**

| Requirement | Purpose | Validation Method |
|-------------|---------|-------------------|
| Solve a Real Problem | Ensure practical utility | Review use case authenticity |
| Well-Documented | Enable user adoption | Verify SKILL.md completeness |
| Accessible | Support non-technical users | Check language clarity |
| Include Examples | Demonstrate practical usage | Validate example quality |
| Tested | Ensure cross-platform reliability | Verify platform testing |
| Safe | Prevent data loss | Check confirmation mechanisms |
| Portable | Maximize compatibility | Test platform independence |

Sources: [CONTRIBUTING.md:11-22]()

## Requirements Validation Flow

**Skill Requirements Validation Process**

```mermaid
graph TD
    SkillSubmission["Skill Submission"]
    
    subgraph "Requirement Validation"
        R1["Requirement 1:<br/>Real Problem"]
        R2["Requirement 2:<br/>Well-Documented"]
        R3["Requirement 3:<br/>Accessible"]
        R4["Requirement 4:<br/>Include Examples"]
        R5["Requirement 5:<br/>Tested"]
        R6["Requirement 6:<br/>Safe"]
        R7["Requirement 7:<br/>Portable"]
    end
    
    subgraph "Validation Gates"
        CheckUseCaseReal{"Use case<br/>authentic?"}
        CheckSKILLmd{"SKILL.md<br/>complete?"}
        CheckLanguage{"Language<br/>clear?"}
        CheckExamples{"Examples<br/>present?"}
        CheckPlatforms{"Tested on<br/>platforms?"}
        CheckSafety{"Destructive ops<br/>confirmed?"}
        CheckPortability{"Works across<br/>platforms?"}
    end
    
    subgraph "Review Outcomes"
        Approved["Approved for Merge"]
        NeedsWork["Needs Revision"]
    end
    
    SkillSubmission --> R1
    R1 --> CheckUseCaseReal
    CheckUseCaseReal -->|"Yes"| R2
    CheckUseCaseReal -->|"No"| NeedsWork
    
    R2 --> CheckSKILLmd
    CheckSKILLmd -->|"Yes"| R3
    CheckSKILLmd -->|"No"| NeedsWork
    
    R3 --> CheckLanguage
    CheckLanguage -->|"Yes"| R4
    CheckLanguage -->|"No"| NeedsWork
    
    R4 --> CheckExamples
    CheckExamples -->|"Yes"| R5
    CheckExamples -->|"No"| NeedsWork
    
    R5 --> CheckPlatforms
    CheckPlatforms -->|"Yes"| R6
    CheckPlatforms -->|"No"| NeedsWork
    
    R6 --> CheckSafety
    CheckSafety -->|"Yes"| R7
    CheckSafety -->|"N/A or Yes"| R7
    CheckSafety -->|"No"| NeedsWork
    
    R7 --> CheckPortability
    CheckPortability -->|"Yes"| Approved
    CheckPortability -->|"No"| NeedsWork
    
    NeedsWork --> SkillSubmission
```

Sources: [CONTRIBUTING.md:11-22](), [CONTRIBUTING.md:113-133]()

## Requirement 1: Solve a Real Problem

**Definition**: Skills must be based on actual usage and solve problems that real users encounter, not hypothetical scenarios.

**Validation Criteria**:
- The skill addresses a documented use case
- The problem is common enough to benefit multiple users
- Attribution to original source is provided when applicable

**Implementation in Submission**:
```markdown
**Inspired by:** [Person Name]'s workflow
```

Examples from the repository demonstrate this requirement:
- `meeting-insights-analyzer` - Inspired by Dan Shipper's meeting analysis workflow
- `content-research-writer` - Inspired by Teresa Torres's content research process
- `lead-research-assistant` - Based on actual lead research workflows

**Anti-Pattern**: Submitting a skill that solves a theoretical problem without evidence of real-world usage or need.

Sources: [CONTRIBUTING.md:7-9](), [CONTRIBUTING.md:15](), [CONTRIBUTING.md:147-164]()

## Requirement 2: Be Well-Documented

**Definition**: Skills must include clear instructions, examples, and use cases in a properly formatted SKILL.md file.

**Required Documentation Sections**:

| Section | Purpose | Content Requirements |
|---------|---------|---------------------|
| Frontmatter | Metadata | `name`, `description` fields |
| Skill Name | Title | Clear, descriptive title |
| Description | Overview | Detailed explanation of capabilities |
| When to Use | Use cases | Bulleted list of scenarios |
| What This Skill Does | Capabilities | Numbered list of features |
| How to Use | Instructions | Basic and advanced examples |
| Example | Demonstration | User prompt and output |
| Tips | Best practices | Bulleted guidance |
| Common Use Cases | Applications | Real-world scenarios |

**SKILL.md Template Structure**:
```markdown
---
name: skill-name
description: One-sentence description
---

# Skill Name
[Sections as defined in template]
```

**Validation**: Reviewers check that all required sections are present and contain substantive content, not placeholder text.

Sources: [CONTRIBUTING.md:16](), [CONTRIBUTING.md:32-94]()

## Requirement 3: Be Accessible

**Definition**: Skills should be written for non-technical users when possible, using clear language and avoiding unnecessary jargon.

**Accessibility Guidelines**:

1. **Language Clarity**
   - Use plain English explanations
   - Define technical terms when necessary
   - Provide context for domain-specific concepts

2. **User-Focused Documentation**
   - Write from the user's perspective
   - Focus on "what" and "why" before "how"
   - Include realistic prompts users would actually type

3. **Progressive Complexity**
   - Start with basic usage
   - Progress to advanced scenarios
   - Don't assume technical knowledge

**Example of Accessible Documentation**:
```markdown
## When to Use This Skill

- When you need to organize files by date
- When your downloads folder is cluttered
- When you want to sort documents automatically
```

versus non-accessible:
```markdown
## When to Use This Skill

- When implementing filesystem reorganization algorithms
- When optimizing inode traversal patterns
```

Sources: [CONTRIBUTING.md:17](), [CONTRIBUTING.md:137-140]()

## Requirement 4: Include Examples

**Definition**: Skills must demonstrate practical, real-world usage through concrete examples showing both user prompts and expected outputs.

**Example Requirements**:

```mermaid
graph LR
    ExampleSection["Example Section in SKILL.md"]
    
    subgraph "Required Components"
        UserPrompt["User Prompt"]
        ExpectedOutput["Expected Output"]
        Context["Context/Scenario"]
    end
    
    subgraph "Quality Criteria"
        Realistic["Realistic Use Case"]
        Complete["Complete Interaction"]
        Representative["Representative Output"]
    end
    
    ExampleSection --> UserPrompt
    ExampleSection --> ExpectedOutput
    ExampleSection --> Context
    
    UserPrompt --> Realistic
    ExpectedOutput --> Complete
    Context --> Representative
```

**Example Format** (from SKILL.md template):
```markdown
## Example

**User**: "Example prompt"

**Output**:
```
Show what the skill produces
```
```

**Validation Criteria**:
- Examples use realistic data (not "foo", "bar", "test123")
- Output demonstrates actual skill capabilities
- Multiple examples for complex skills
- Examples cover common use cases

Sources: [CONTRIBUTING.md:18](), [CONTRIBUTING.md:72-79]()

## Requirement 5: Be Tested

**Definition**: Skills must be verified to work across Claude.ai, Claude Code, and/or the Claude API, depending on their intended platforms.

**Testing Matrix**:

| Platform | Testing Required | Validation Evidence |
|----------|------------------|---------------------|
| Claude.ai | If web-compatible | Screenshot or usage report |
| Claude Code | If CLI-applicable | Terminal output |
| Claude API | If programmatic | API response samples |

**Platform-Specific Considerations**:

1. **Claude.ai**
   - Test with web interface
   - Verify artifact generation if applicable
   - Check file upload/download workflows

2. **Claude Code**
   - Test CLI commands
   - Verify file system operations
   - Check script execution

3. **Claude API**
   - Test programmatic invocation
   - Verify response format
   - Check integration patterns

**Cross-Platform Skills**: Skills intended to work on multiple platforms must be tested on each platform. The pull request description should document testing performed.

**Testing Documentation** (required in PR):
```markdown
## Testing Performed

- [x] Claude.ai - Tested with [scenario]
- [x] Claude Code - Tested with [scenario]
- [ ] Claude API - Not applicable
```

Sources: [CONTRIBUTING.md:19](), [CONTRIBUTING.md:127-132]()

## Requirement 6: Be Safe

**Definition**: Skills that perform destructive operations (file deletion, data modification, system changes) must confirm with the user before executing.

**Safety Patterns**:

```mermaid
graph TD
    SkillInvoked["Skill Invoked"]
    CheckDestructive{"Operation<br/>destructive?"}
    
    subgraph "Non-Destructive Path"
        ExecuteDirectly["Execute Immediately"]
        ReturnResult["Return Result"]
    end
    
    subgraph "Destructive Path"
        ShowImpact["Show What Will Change"]
        RequestConfirmation["Request Explicit Confirmation"]
        UserDecision{"User<br/>confirms?"}
        ExecuteAfterConfirm["Execute Operation"]
        AbortOperation["Abort Operation"]
    end
    
    SkillInvoked --> CheckDestructive
    CheckDestructive -->|"No"| ExecuteDirectly
    ExecuteDirectly --> ReturnResult
    
    CheckDestructive -->|"Yes"| ShowImpact
    ShowImpact --> RequestConfirmation
    RequestConfirmation --> UserDecision
    UserDecision -->|"Yes"| ExecuteAfterConfirm
    UserDecision -->|"No"| AbortOperation
    ExecuteAfterConfirm --> ReturnResult
```

**Destructive Operations Requiring Confirmation**:
- File deletion
- File overwriting
- Directory removal
- Data modification
- System configuration changes
- Irreversible transformations

**Confirmation Pattern Example**:
```markdown
## Safety Note

Before executing file operations, this skill will:
1. Show you exactly which files will be affected
2. Display the proposed changes
3. Ask for explicit confirmation before proceeding
```

**Non-Destructive Operations** (no confirmation required):
- Read-only file analysis
- Data retrieval
- Report generation
- Search operations
- Preview/simulation modes

Sources: [CONTRIBUTING.md:20]()

## Requirement 7: Be Portable

**Definition**: Skills should work across Claude platforms when applicable, without hard-coded dependencies on specific environments or local configurations.

**Portability Principles**:

| Aspect | Portable Approach | Non-Portable Anti-Pattern |
|--------|-------------------|---------------------------|
| File Paths | Relative paths or user-provided | Hard-coded absolute paths |
| Dependencies | Standard libraries or documented requirements | Undocumented system tools |
| Platform Detection | Graceful degradation | Platform-specific assumptions |
| Data Storage | User-controlled locations | Fixed system directories |
| Configuration | In-skill or user-provided | External config files assumed |

**Platform Compatibility Patterns**:

1. **Claude.ai and Claude Code**: Skills should work in both when possible
2. **Claude Code and API**: CLI-based skills should be API-invocable
3. **Universal Skills**: Documentation-only skills work everywhere

**Portability Documentation**:
```markdown
## Platform Support

- ✅ Claude.ai - Full support
- ✅ Claude Code - Full support with file system access
- ⚠️ Claude API - Requires integration setup
```

**Examples of Portable Skills**:
- `brand-guidelines` - Works across all platforms (documentation-based)
- `file-organizer` - Works on Claude Code and API (file system operations)
- `canvas-design` - Works on Claude.ai and Code (artifact generation)

**Non-Portable Elements** (document limitations):
- Platform-specific features (e.g., Claude.ai artifacts)
- File system requirements (Claude Code/API only)
- Browser capabilities (Claude.ai only)

Sources: [CONTRIBUTING.md:21]()

## Requirements Mapping to SKILL.md Structure

**SKILL.md Sections to Requirements Mapping**

```mermaid
graph TB
    SKILLmd["SKILL.md File"]
    
    subgraph "Required Sections"
        Frontmatter["Frontmatter<br/>(name, description)"]
        WhenToUse["When to Use This Skill"]
        WhatItDoes["What This Skill Does"]
        HowToUse["How to Use"]
        Example["Example"]
        Tips["Tips"]
        CommonUseCases["Common Use Cases"]
    end
    
    subgraph "Requirements Fulfilled"
        R1["Req 1: Real Problem"]
        R2["Req 2: Well-Documented"]
        R3["Req 3: Accessible"]
        R4["Req 4: Include Examples"]
        R5["Req 5: Tested"]
        R6["Req 6: Safe"]
        R7["Req 7: Portable"]
    end
    
    SKILLmd --> Frontmatter
    SKILLmd --> WhenToUse
    SKILLmd --> WhatItDoes
    SKILLmd --> HowToUse
    SKILLmd --> Example
    SKILLmd --> Tips
    SKILLmd --> CommonUseCases
    
    Frontmatter --> R2
    WhenToUse --> R1
    WhenToUse --> R3
    WhatItDoes --> R2
    HowToUse --> R3
    HowToUse --> R4
    Example --> R4
    Example --> R5
    Tips --> R6
    CommonUseCases --> R1
    CommonUseCases --> R7
```

Sources: [CONTRIBUTING.md:32-94]()

## Pre-Submission Checklist

Before submitting a pull request, contributors should verify their skill meets all requirements:

**Requirement Verification Checklist**:

```markdown
## Pre-Submission Checklist

- [ ] **Real Problem**: Use case is based on actual need, not theoretical
- [ ] **Well-Documented**: SKILL.md includes all required sections
- [ ] **Accessible**: Language is clear for non-technical users
- [ ] **Include Examples**: At least one complete user/output example
- [ ] **Tested**: Verified on applicable Claude platforms
- [ ] **Safe**: Destructive operations include confirmation prompts
- [ ] **Portable**: Works across platforms or documents limitations
- [ ] **Attribution**: Original source credited in SKILL.md
- [ ] **README Updated**: Skill added to appropriate category
- [ ] **Naming Convention**: Folder uses lowercase-with-hyphens
```

Sources: [CONTRIBUTING.md:11-22](), [CONTRIBUTING.md:113-122]()

## Enforcement and Review

The seven requirements are enforced during the pull request review process. Reviewers verify:

1. **Documentation Review**: SKILL.md completeness and quality
2. **Technical Review**: Testing evidence and safety mechanisms
3. **Community Review**: Usefulness and accessibility assessment

**Review Criteria Documentation** (from PR template):
```markdown
## PR Description Requirements

- What problem it solves
- Who uses this workflow
- Attribution/inspiration source
- Example of how it's used
```

Skills that do not meet requirements receive feedback for revision. The iterative review process ensures all published skills maintain high quality standards.

Sources: [CONTRIBUTING.md:123-133](), [CONTRIBUTING.md:134-140]()

---

# Page: Skill Structure

# Skill Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page documents the required directory structure, file organization, and documentation format for Claude Skills in the marketplace. It covers the mandatory `SKILL.md` file format, YAML frontmatter schema, content sections, and optional supporting directories for scripts, templates, and resources.

For information about skill requirements and quality criteria, see [Skill Requirements](#5.1). For the pull request workflow after creating a skill, see [Submission Process](#5.3).

---

## Directory Layout

Each skill must be contained in a single directory at the repository root, using lowercase names with hyphens as separators. The minimal structure requires only a `SKILL.md` file:

```
skill-name/
└── SKILL.md
```

The directory name becomes the skill identifier used in the marketplace and must match the `name` field in the YAML frontmatter.

**Directory Naming Convention:**
- Use lowercase letters only
- Separate words with hyphens (`-`)
- Be descriptive but concise
- Examples: `artifacts-builder`, `canvas-design`, `lead-research-assistant`

Sources: [CONTRIBUTING.md:23-30]()

---

## SKILL.md File Structure

The `SKILL.md` file is the primary interface for skill documentation. It consists of two parts: YAML frontmatter for metadata and Markdown content for documentation.

### File Organization Diagram

```mermaid
graph TB
    SKILLMD["SKILL.md"]
    
    subgraph "YAML Frontmatter (lines 1-4)"
        YAML_START["---"]
        NAME["name: skill-name"]
        DESC["description: One-sentence description"]
        YAML_END["---"]
    end
    
    subgraph "Markdown Content (lines 6+)"
        TITLE["# Skill Name"]
        WHEN["## When to Use This Skill"]
        WHAT["## What This Skill Does"]
        HOW["## How to Use"]
        EXAMPLE["## Example"]
        TIPS["## Tips"]
        CASES["## Common Use Cases"]
        ATTR["**Inspired by:** [Attribution]"]
    end
    
    SKILLMD --> YAML_START
    YAML_START --> NAME
    NAME --> DESC
    DESC --> YAML_END
    
    YAML_END --> TITLE
    TITLE --> WHEN
    WHEN --> WHAT
    WHAT --> HOW
    HOW --> EXAMPLE
    EXAMPLE --> TIPS
    TIPS --> CASES
    CASES --> ATTR
```

Sources: [CONTRIBUTING.md:32-94]()

---

## YAML Frontmatter

The YAML frontmatter section appears at the top of `SKILL.md`, enclosed by triple-dash delimiters (`---`). It contains structured metadata parsed by the marketplace system.

### Required Fields

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `name` | string | Skill identifier (must match directory name) | `artifacts-builder` |
| `description` | string | Single-sentence summary for marketplace listings | `Creates interactive HTML artifacts with React and TypeScript` |

### Frontmatter Format

```markdown
---
name: skill-name
description: One-sentence description of what this skill does and when to use it.
---
```

**Validation Rules:**
- `name` must match the containing directory name exactly
- `description` must be a single sentence without line breaks
- Field names are case-sensitive
- No additional fields are currently supported

Sources: [CONTRIBUTING.md:36-40]()

---

## Content Sections

The Markdown content following the frontmatter follows a standardized template structure. Each section serves a specific purpose in communicating the skill's functionality and usage.

### Section Hierarchy

```mermaid
graph TD
    ROOT["# Skill Name (H1)"]
    
    ROOT --> WHEN["## When to Use This Skill (H2)"]
    ROOT --> WHAT["## What This Skill Does (H2)"]
    ROOT --> HOW["## How to Use (H2)"]
    ROOT --> EXAMPLE["## Example (H2)"]
    ROOT --> TIPS["## Tips (H2)"]
    ROOT --> CASES["## Common Use Cases (H2)"]
    
    WHEN --> WHEN_LIST["- Bullet point use cases"]
    WHAT --> WHAT_LIST["1. **Capability**: Description"]
    
    HOW --> BASIC["### Basic Usage (H3)"]
    HOW --> ADVANCED["### Advanced Usage (H3)"]
    
    BASIC --> BASIC_CODE["Code block with example prompt"]
    ADVANCED --> ADVANCED_CODE["Code block with complex example"]
    
    EXAMPLE --> USER["**User**: prompt"]
    EXAMPLE --> OUTPUT["**Output**: result"]
    EXAMPLE --> INSPIRED["**Inspired by:** attribution"]
```

Sources: [CONTRIBUTING.md:42-94]()

### Section Descriptions

#### # Skill Name (H1)
The top-level heading, followed by a detailed description of the skill's purpose and what it helps users accomplish. This section provides context beyond the single-sentence frontmatter description.

#### ## When to Use This Skill
Bullet list of specific scenarios where the skill provides value. Each item describes a concrete use case or problem the skill addresses.

[CONTRIBUTING.md:46-50]()

#### ## What This Skill Does
Numbered list of key capabilities, formatted as `**Capability Name**: Description`. This section enumerates the skill's specific features and functions.

[CONTRIBUTING.md:52-56]()

#### ## How to Use
Instructions for invoking the skill, typically divided into:
- **### Basic Usage**: Simple example prompts for common cases
- **### Advanced Usage**: Complex examples with options or parameters

Both subsections should include code blocks with example prompts.

[CONTRIBUTING.md:58-70]()

#### ## Example
A concrete demonstration showing:
- **User**: The exact prompt entered
- **Output**: The complete result produced by the skill

This section must include a real-world example, not hypothetical output.

[CONTRIBUTING.md:72-79]()

#### ## Tips
Bullet list of best practices, recommendations, or optimization suggestions for using the skill effectively.

[CONTRIBUTING.md:83-87]()

#### ## Common Use Cases
Bullet list of typical scenarios where users apply the skill, providing additional context beyond "When to Use This Skill".

[CONTRIBUTING.md:89-93]()

---

## Optional Supporting Directories

Skills with executable components, reusable templates, or bundled assets use additional subdirectories within the skill folder. These are optional and only included when the skill requires them.

### Directory Structure with Optional Components

```mermaid
graph TB
    ROOT["skill-name/"]
    
    ROOT --> SKILL["SKILL.md (required)"]
    ROOT --> SCRIPTS["scripts/ (optional)"]
    ROOT --> TEMPLATES["templates/ (optional)"]
    ROOT --> RESOURCES["resources/ (optional)"]
    
    SCRIPTS --> SCRIPT1["init-artifact.sh"]
    SCRIPTS --> SCRIPT2["bundle-artifact.sh"]
    SCRIPTS --> SCRIPT3["*.py, *.js, *.sh"]
    
    TEMPLATES --> TMPL1["*.html"]
    TEMPLATES --> TMPL2["*.md"]
    TEMPLATES --> TMPL3["project-scaffolds/"]
    
    RESOURCES --> RES1["*.tar.gz"]
    RESOURCES --> RES2["fonts/"]
    RESOURCES --> RES3["data files"]
```

### `scripts/` Directory
Contains executable scripts that the skill references. Common script types:

- **Shell scripts** (`.sh`): Automation, build processes, file operations
- **Python scripts** (`.py`): Data processing, API integrations, transformations
- **JavaScript/Node scripts** (`.js`): Build tools, bundlers, generators

**Example:** The `artifacts-builder` skill includes `scripts/init-artifact.sh` and `scripts/bundle-artifact.sh` for project scaffolding and bundling.

### `templates/` Directory
Stores reusable templates or scaffolds that the skill generates or populates. Common template types:

- **HTML templates**: Artifact structures, web app layouts
- **Markdown templates**: Documentation scaffolds, report formats
- **Configuration files**: `.json`, `.yaml`, `.toml` configurations

### `resources/` Directory
Contains static assets, data files, or pre-packaged dependencies required by the skill. Common resource types:

- **Archives** (`.tar.gz`, `.zip`): Pre-packaged dependencies, component libraries
- **Fonts**: Custom typefaces for design skills
- **Data files**: Reference data, lookup tables, configuration databases

**Example:** The `artifacts-builder` skill includes `shadcn-components.tar.gz` containing 40+ pre-installed UI components.

Sources: Based on analysis of artifacts-builder and canvas-design skill structures referenced in high-level diagrams.

---

## Real-World Structure Examples

### Minimal Skill Structure: `lead-research-assistant`

```
lead-research-assistant/
└── SKILL.md
```

Documentation-only skill with no executable components. The entire skill is contained in the SKILL.md file's instructions and examples.

### Script-Enhanced Skill: `artifacts-builder`

```
artifacts-builder/
├── SKILL.md
├── init-artifact.sh
├── bundle-artifact.sh
└── shadcn-components.tar.gz
```

Skill with executable scripts and bundled resources. The scripts are referenced directly in SKILL.md without a `scripts/` subdirectory, and the tarball provides offline dependency installation.

### Resource-Heavy Skill: `canvas-design`

```
canvas-design/
├── SKILL.md
└── canvas-fonts/
    ├── font1.ttf
    ├── font2.ttf
    └── [additional fonts]
```

Skill with a dedicated directory for font resources used in canvas artifact generation. The fonts enable typography customization in visual art creation.

---

## Structure Decision Tree

```mermaid
flowchart TD
    START["Creating New Skill"]
    
    START --> Q1{"Does skill need<br/>executable scripts?"}
    
    Q1 -->|"Yes"| SCRIPTS["Add scripts/<br/>directory"]
    Q1 -->|"No"| Q2
    
    SCRIPTS --> Q2{"Does skill provide<br/>templates or scaffolds?"}
    
    Q2 -->|"Yes"| TEMPLATES["Add templates/<br/>directory"]
    Q2 -->|"No"| Q3
    
    TEMPLATES --> Q3{"Does skill bundle<br/>assets or dependencies?"}
    
    Q3 -->|"Yes"| RESOURCES["Add resources/<br/>directory"]
    Q3 -->|"No"| MINIMAL
    
    RESOURCES --> COMPLETE["skill-name/<br/>├── SKILL.md<br/>├── scripts/<br/>├── templates/<br/>└── resources/"]
    
    MINIMAL["skill-name/<br/>└── SKILL.md"]
```

Sources: [CONTRIBUTING.md:23-30]()

---

## Integration with Marketplace

The skill structure maps directly to marketplace.json entries and README.md listings:

| Skill Component | Marketplace Usage |
|----------------|-------------------|
| Directory name | Skill identifier, URL path |
| `name` field | Programmatic skill reference |
| `description` field | Marketplace listing summary |
| `SKILL.md` content | Full documentation display |
| Optional directories | Referenced in skill instructions |

When the skill is added to the repository:

1. **marketplace.json** receives an entry with the skill's metadata
2. **README.md** gets a link to the skill directory in the appropriate category
3. Claude platforms read SKILL.md to understand skill behavior
4. Scripts/resources are accessed during skill execution

For the complete submission workflow, see [Submission Process](#5.3).

Sources: [CONTRIBUTING.md:96-111]()

---

## Template Validation Checklist

Before submitting a skill, verify the structure meets these requirements:

| Requirement | Validation |
|------------|------------|
| Directory name | ✓ Lowercase, hyphenated, matches `name` field |
| SKILL.md exists | ✓ File is present in skill root |
| YAML frontmatter | ✓ Contains `name` and `description` fields |
| Frontmatter delimiters | ✓ Opens and closes with `---` |
| Section headers | ✓ Includes all required H2 sections |
| Code examples | ✓ Includes at least one example prompt |
| Real-world example | ✓ "Example" section shows actual usage |
| Attribution | ✓ "Inspired by" included if based on existing workflow |
| Optional directories | ✓ Only included if skill requires them |
| File permissions | ✓ Scripts are executable (`chmod +x`) |

Sources: [CONTRIBUTING.md:13-21]()

---

# Page: Submission Process

# Submission Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This document provides a step-by-step guide for submitting a new Claude Skill to the awesome-claude-skills marketplace through GitHub's pull request workflow. It covers repository setup, file modifications, commit conventions, and pull request requirements.

For information about skill requirements that must be met before submission, see [Skill Requirements](#5.1). For details on structuring your skill folder and SKILL.md file, see [Skill Structure](#5.2). For guidance on crediting inspiration sources, see [Attribution Guidelines](#5.4).

## Prerequisites

Before beginning the submission process, ensure you have:
- A skill that meets all seven requirements outlined in [Skill Requirements](#5.1)
- A properly structured skill folder with `SKILL.md` following the template in [Skill Structure](#5.2)
- Tested the skill across applicable Claude platforms (Claude.ai, Claude Code, Claude API)
- Identified the appropriate category for your skill
- Determined proper attribution for any inspiration sources

## Repository Setup

### Forking the Repository

The submission process begins by creating a fork of the `ComposioHQ/awesome-claude-skills` repository to your GitHub account. This creates an independent copy where you can make changes without affecting the main repository.

### Branch Creation

After forking, create a new branch following the naming convention: `add-skill-name`, where `skill-name` matches your skill's directory name.

```bash
git checkout -b add-skill-name
```

**Branch Naming Convention Diagram**

```mermaid
graph LR
    BranchName["add-skill-name"]
    Prefix["add-"]
    SkillDir["skill-name/"]
    
    BranchName --> Prefix
    BranchName --> SkillDir
    
    Prefix -.->|"Required prefix"| Note1["Always use 'add-'"]
    SkillDir -.->|"Must match"| Note2["Directory name<br/>(lowercase with hyphens)"]
```

**Sources:** [CONTRIBUTING.md:116]()

## File Changes Required

The submission requires modifications to two locations in the repository: adding your skill folder and updating the main README.

### Skill Directory Addition

Add your complete skill folder to the repository root:

```
awesome-claude-skills/
├── skill-name/
│   ├── SKILL.md
│   ├── scripts/ (optional)
│   ├── templates/ (optional)
│   └── resources/ (optional)
└── README.md
```

### README.md Update

Update `README.md` to include your skill in the appropriate category. Skills must be added in **alphabetical order** within their category.

**Category Selection:**

| Category | Purpose | Example Skills |
|----------|---------|----------------|
| Business & Marketing | Lead generation, competitive research, branding | `brand-guidelines`, `competitive-ads-extractor` |
| Communication & Writing | Improving communication, content creation | `content-research-writer`, `meeting-insights-analyzer` |
| Creative & Media | Images, videos, audio, creative content | `canvas-design`, `image-enhancer`, `slack-gif-creator` |
| Development | Software development, documentation, technical workflows | `artifacts-builder`, `mcp-builder`, `skill-creator` |
| Productivity & Organization | File organization, task management, personal productivity | `file-organizer`, `invoice-organizer`, `document-skills-docx` |

**README Entry Format:**

```markdown
- [Skill Name](./skill-name/) - One-sentence description. Inspired by [Person/Source].
```

**Format Requirements:**
- No emojis
- Consistent punctuation (period at end)
- Exact relative path format: `./skill-name/`
- Attribution included when applicable
- Alphabetical ordering within category

**Sources:** [CONTRIBUTING.md:96-111]()

## File Modification Workflow

```mermaid
graph TD
    Start["Start Submission"]
    
    AddFolder["Add skill-name/ folder"]
    CreateSKILL["Create SKILL.md<br/>(with frontmatter)"]
    OptionalDirs["Add optional directories<br/>(scripts/, templates/, resources/)"]
    
    OpenREADME["Open README.md"]
    FindCategory["Locate appropriate category<br/>(Business/Communication/Creative/<br/>Development/Productivity)"]
    FindPosition["Find alphabetical position<br/>within category"]
    AddEntry["Add entry:<br/>- [Name](./skill-name/) - Description."]
    
    ValidateFormat{"Format matches<br/>existing entries?"}
    
    Start --> AddFolder
    AddFolder --> CreateSKILL
    CreateSKILL --> OptionalDirs
    OptionalDirs --> OpenREADME
    OpenREADME --> FindCategory
    FindCategory --> FindPosition
    FindPosition --> AddEntry
    AddEntry --> ValidateFormat
    
    ValidateFormat -->|"No"| AddEntry
    ValidateFormat -->|"Yes"| CommitStage["Ready for commit"]
    
    Note1["README.md"] -.-> OpenREADME
    Note2["Must be alphabetical"] -.-> FindPosition
    Note3["No emojis, consistent punctuation"] -.-> ValidateFormat
```

**Sources:** [CONTRIBUTING.md:96-111]()

## Commit Guidelines

### Commit Message Format

All commits adding new skills must follow this exact format:

```
Add [Skill Name] skill
```

**Examples:**
- `Add File Organizer skill`
- `Add Meeting Insights Analyzer skill`
- `Add Canvas Design skill`

**Format Rules:**
- Start with "Add"
- Include the skill's display name in title case
- End with "skill"
- No period at the end
- No additional description in the commit message title

### Creating the Commit

```bash
git add skill-name/
git add README.md
git commit -m "Add [Skill Name] skill"
```

**Sources:** [CONTRIBUTING.md:119]()

## Pull Request Submission

### Pushing Changes

After committing, push your branch to your forked repository:

```bash
git push origin add-skill-name
```

### Opening the Pull Request

Navigate to the original `ComposioHQ/awesome-claude-skills` repository on GitHub and open a pull request from your branch.

### Pull Request Title Format

The PR title must follow this exact format:

```
Add [Skill Name] skill
```

This matches the commit message format and ensures consistency across the repository.

### Pull Request Description Requirements

The PR description must include four key components:

| Component | Description | Purpose |
|-----------|-------------|---------|
| **Problem Statement** | What problem the skill solves | Establishes the skill's value and real-world applicability |
| **User Profile** | Who uses this workflow | Demonstrates the target audience and actual usage |
| **Attribution** | Inspiration source or original creator | Provides proper credit and traceability |
| **Usage Example** | Concrete example of how it's used | Shows practical application and expected outcomes |

**Example PR Description:**

```markdown
## Problem Statement
This skill automates the process of organizing scattered project files into a 
structured directory hierarchy based on file types and metadata.

## Who Uses This
Software developers managing large codebases with mixed file types, particularly 
those working with legacy projects that lack consistent organization.

## Attribution
Inspired by John Doe's file organization workflow shared on the Anthropic forum.

## Usage Example
User prompt: "Organize the files in my downloads folder by type and date"

The skill analyzes files, creates appropriate subdirectories (Documents/2024-01, 
Images/2024-01, etc.), and moves files while preserving important metadata.
```

**Sources:** [CONTRIBUTING.md:124-133]()

## Pull Request Workflow

```mermaid
graph TD
    CreatePR["Open Pull Request"]
    PRTitle["Set title:<br/>'Add [Skill Name] skill'"]
    PRDesc["Write description:<br/>- Problem statement<br/>- User profile<br/>- Attribution<br/>- Usage example"]
    
    SubmitPR["Submit PR"]
    
    CommunityReview["Community Review"]
    
    CheckReqs{"Meets all<br/>7 requirements?"}
    CheckFormat{"Follows structure<br/>and format?"}
    CheckDocs{"Documentation<br/>complete?"}
    CheckTesting{"Tested across<br/>platforms?"}
    
    ChangesRequested["Changes Requested"]
    UpdateBranch["Update branch with fixes"]
    
    Approved["PR Approved"]
    Merged["Merged to main"]
    Published["Skill published in marketplace"]
    
    CreatePR --> PRTitle
    PRTitle --> PRDesc
    PRDesc --> SubmitPR
    
    SubmitPR --> CommunityReview
    
    CommunityReview --> CheckReqs
    CheckReqs -->|"Yes"| CheckFormat
    CheckReqs -->|"No"| ChangesRequested
    
    CheckFormat -->|"Yes"| CheckDocs
    CheckFormat -->|"No"| ChangesRequested
    
    CheckDocs -->|"Yes"| CheckTesting
    CheckDocs -->|"No"| ChangesRequested
    
    CheckTesting -->|"Yes"| Approved
    CheckTesting -->|"No"| ChangesRequested
    
    ChangesRequested --> UpdateBranch
    UpdateBranch --> CommunityReview
    
    Approved --> Merged
    Merged --> Published
```

**Sources:** [CONTRIBUTING.md:113-133]()

## Review Process

After submission, your pull request enters the community review process. Reviewers will evaluate your submission against the following criteria:

### Review Criteria

**Compliance Checklist:**

1. **Requirements Validation**: Confirms all seven skill requirements from [Skill Requirements](#5.1) are met
2. **Structure Verification**: Ensures skill follows canonical structure from [Skill Structure](#5.2)
3. **Format Compliance**: Validates README entry format, commit message format, and PR title format
4. **Documentation Quality**: Reviews SKILL.md completeness, clarity, and example quality
5. **Testing Evidence**: Confirms skill has been tested on applicable platforms
6. **Attribution Accuracy**: Verifies proper credit is given to inspiration sources
7. **Category Placement**: Confirms skill is in the correct category and alphabetical position

### Handling Change Requests

If reviewers request changes:

1. Make the requested modifications in your local branch
2. Commit the changes with a descriptive message (e.g., "Update documentation per review feedback")
3. Push the updated branch: `git push origin add-skill-name`
4. The pull request automatically updates with your new commits
5. Respond to reviewer comments indicating what changes were made

### Approval and Merge

Once all review criteria are satisfied:
- A maintainer approves the pull request
- The PR is merged into the `main` branch
- Your skill becomes available in the marketplace
- The skill appears in the README.md and can be discovered by all Claude users

**Sources:** [CONTRIBUTING.md:113-145]()

## Complete Submission Workflow

```mermaid
graph TD
    Fork["Fork ComposioHQ/awesome-claude-skills"]
    Clone["Clone fork to local machine"]
    Branch["git checkout -b add-skill-name"]
    
    AddSkill["Add skill-name/ folder with SKILL.md"]
    EditREADME["Edit README.md<br/>Add entry in category<br/>(alphabetical order)"]
    
    Stage["git add skill-name/ README.md"]
    Commit["git commit -m 'Add [Skill Name] skill'"]
    Push["git push origin add-skill-name"]
    
    OpenPR["Open Pull Request on GitHub"]
    SetTitle["Title: 'Add [Skill Name] skill'"]
    WriteDesc["Description with:<br/>- Problem statement<br/>- User profile<br/>- Attribution<br/>- Usage example"]
    
    Submit["Submit PR"]
    Review["Community review cycle"]
    
    Decision{"Changes<br/>needed?"}
    
    MakeChanges["Make requested changes"]
    CommitChanges["Commit and push updates"]
    
    Merge["PR merged to main"]
    Done["Skill published"]
    
    Fork --> Clone
    Clone --> Branch
    Branch --> AddSkill
    AddSkill --> EditREADME
    EditREADME --> Stage
    Stage --> Commit
    Commit --> Push
    Push --> OpenPR
    OpenPR --> SetTitle
    SetTitle --> WriteDesc
    WriteDesc --> Submit
    Submit --> Review
    Review --> Decision
    
    Decision -->|"Yes"| MakeChanges
    MakeChanges --> CommitChanges
    CommitChanges --> Review
    
    Decision -->|"No"| Merge
    Merge --> Done
    
    READMEFile["README.md"] -.-> EditREADME
    SKILLMDFile["SKILL.md"] -.-> AddSkill
    BranchConvention["Branch: add-skill-name"] -.-> Branch
    CommitFormat["Format: 'Add [Name] skill'"] -.-> Commit
    PRFormat["Same format as commit"] -.-> SetTitle
```

**Sources:** [CONTRIBUTING.md:113-145]()

## Common Submission Issues

| Issue | Cause | Resolution |
|-------|-------|------------|
| Branch name doesn't follow convention | Used different naming pattern | Rename branch: `git branch -m old-name add-skill-name` |
| README entry not alphabetical | Skill added at end of category | Move entry to correct alphabetical position |
| Commit message wrong format | Did not follow "Add [Skill Name] skill" | Amend commit: `git commit --amend -m "Add [Skill Name] skill"` |
| Missing PR description components | Incomplete description | Edit PR description to include all four required components |
| Skill not in correct category | Misidentified primary purpose | Move README entry to appropriate category |
| Format doesn't match existing entries | Used custom formatting | Update to match exact format: `- [Name](./skill-name/) - Description.` |

**Sources:** [CONTRIBUTING.md:96-145]()

## Post-Merge Actions

After your pull request is merged:

1. **Marketplace Integration**: The skill is automatically included in the marketplace catalog
2. **README Publication**: The skill appears in the main README.md on the repository homepage
3. **Platform Availability**: Users can discover and use the skill across Claude platforms
4. **Future Updates**: To update your skill, submit a new PR with changes to the skill folder

**Sources:** [CONTRIBUTING.md:1-145]()

---

# Page: Attribution Guidelines

# Attribution Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This document explains how to properly attribute original sources and inspirations when creating Claude Skills. Attribution ensures creators receive credit for their workflows and processes while maintaining transparency about skill origins. For general contribution requirements, see [Skill Requirements](#5.1). For the overall submission workflow, see [Submission Process](#5.3).

## Purpose and Scope

When contributing a skill based on someone else's workflow, use case, or process, proper attribution is mandatory. This applies to:

- Individual workflows and methodologies
- Company or team processes
- Public workflows shared on social media or blogs
- Collaborative processes from organizations

Attribution does not apply to:

- Skills based entirely on your own original workflows
- Common practices without a specific originator
- Skills that synthesize general best practices

**Sources:** [CONTRIBUTING.md:7-9](), [CONTRIBUTING.md:137]()

---

## Attribution Formats

The repository uses two standardized attribution formats depending on the source type:

| Source Type | Format | Example |
|------------|--------|---------|
| Individual Person | `**Inspired by:** [Person Name]'s workflow` | `**Inspired by:** Dan Shipper's meeting analysis workflow` |
| Company/Organization | `**Credit:** Based on [Company/Team]'s process` | `**Credit:** Based on Notion's documentation workflow` |

Both formats should appear in the skill's `SKILL.md` file as the final element before the Tips or Common Use Cases sections.

**Sources:** [CONTRIBUTING.md:146-164]()

---

## Placement Requirements

Attribution must appear in three distinct locations during the contribution process:

```mermaid
graph TB
    Skill["Skill Contribution"]
    
    SKILL_MD["SKILL.md file<br/>(Line ~81 in template)"]
    README["README.md category entry<br/>(Line ~108 format)"]
    PR_DESC["Pull Request description<br/>(Line ~131 requirement)"]
    
    Skill --> SKILL_MD
    Skill --> README
    Skill --> PR_DESC
    
    SKILL_MD --> Format1["**Inspired by:** [Name]'s workflow<br/>or<br/>**Credit:** Based on [Company]'s process"]
    README --> Format2["- [Skill Name](./skill-name/) - Description. Inspired by [Person/Source]."]
    PR_DESC --> Format3["Description section includes:<br/>- Attribution/inspiration source"]
```

**Diagram: Attribution Placement in Contribution Workflow**

### 1. SKILL.md File

The attribution appears near the end of the skill documentation, typically after the Example section and before Tips:

```markdown
## Example

**User**: "Example prompt"

**Output**:
```
Show what the skill produces
```

**Inspired by:** [Attribution to original source, if applicable]

## Tips

- Tip 1
- Tip 2
```

**Sources:** [CONTRIBUTING.md:36-94](), [CONTRIBUTING.md:81]()

### 2. README.md Entry

When adding the skill to the appropriate category in `README.md`, include attribution in the single-line description:

```markdown
- [Skill Name](./skill-name/) - One-sentence description. Inspired by [Person/Source].
```

The format must be:
- Alphabetically ordered within category
- Single-line format
- Period after description, period after attribution
- No emojis
- Consistent punctuation

**Sources:** [CONTRIBUTING.md:96-112]()

### 3. Pull Request Description

The PR description must include attribution as part of explaining the skill's origin:

```markdown
## Description

This skill automates [what it does].

**Problem it solves**: [explanation]
**Who uses this workflow**: [user description]
**Attribution/inspiration source**: [Person Name]'s workflow / [Company]'s process
**Example usage**: [demonstration]
```

**Sources:** [CONTRIBUTING.md:113-133]()

---

## Attribution Format Decision Tree

```mermaid
graph TD
    Start["Need to attribute skill?"]
    
    Start -->|Yes| Type{"Source type?"}
    Start -->|No| NoAttr["Skill based on original<br/>work - no attribution needed"]
    
    Type -->|Individual| Individual["Use: **Inspired by:**<br/>[Person Name]'s workflow"]
    Type -->|Company/Team| Company["Use: **Credit:**<br/>Based on [Company/Team]'s process"]
    Type -->|Public Workflow| Public["Use: **Inspired by:**<br/>[Person Name]'s workflow<br/>+ link if available"]
    
    Individual --> Places["Add to all three locations:<br/>1. SKILL.md<br/>2. README.md<br/>3. PR description"]
    Company --> Places
    Public --> Places
    
    Places --> Verify["Verify format matches<br/>CONTRIBUTING.md examples"]
```

**Diagram: Determining Correct Attribution Format**

**Sources:** [CONTRIBUTING.md:146-164]()

---

## Format Specifications

### Individual Workflow Attribution

For workflows created by specific individuals:

```markdown
**Inspired by:** [Full Name]'s [specific workflow/process]
```

| Component | Description | Example |
|-----------|-------------|---------|
| Prefix | Always `**Inspired by:**` with bold formatting | `**Inspired by:**` |
| Name | Full name of the person | `Dan Shipper` |
| Possessive | Add `'s` after name | `Dan Shipper's` |
| Descriptor | Brief description of the workflow | `meeting analysis workflow` |

**Examples from repository:**
- `**Inspired by:** Dan Shipper's meeting analysis workflow`
- `**Inspired by:** Teresa Torres's content research process`

**Sources:** [CONTRIBUTING.md:160-162]()

### Company/Organization Attribution

For processes from companies or teams:

```markdown
**Credit:** Based on [Organization Name]'s [specific process]
```

| Component | Description | Example |
|-----------|-------------|---------|
| Prefix | Always `**Credit:**` with bold formatting | `**Credit:**` |
| Context | Use `Based on` | `Based on` |
| Organization | Full company/team name | `Notion` |
| Possessive | Add `'s` after name | `Notion's` |
| Descriptor | Brief description of the process | `documentation workflow` |

**Example from repository:**
- `**Credit:** Based on Notion's documentation workflow`

**Sources:** [CONTRIBUTING.md:163]()

---

## Validation Checklist

Before submitting a PR with attribution, verify:

```mermaid
graph TD
    Check1["✓ Attribution present in SKILL.md"]
    Check2["✓ Attribution present in README.md"]
    Check3["✓ Attribution mentioned in PR description"]
    Check4["✓ Correct format used<br/>(Inspired by vs Credit)"]
    Check5["✓ Full name/organization used"]
    Check6["✓ Specific workflow/process described"]
    Check7["✓ Bold markdown formatting correct"]
    
    Start["Skill ready for submission"] --> Check1
    Check1 --> Check2
    Check2 --> Check3
    Check3 --> Check4
    Check4 --> Check5
    Check5 --> Check6
    Check6 --> Check7
    Check7 --> Submit["Ready to submit PR"]
```

**Diagram: Attribution Validation Steps**

| Checkpoint | Location | Requirement |
|------------|----------|-------------|
| SKILL.md attribution | Near end of file, after Example | Must use correct format (Inspired by/Credit) |
| README.md mention | Category section, alphabetical | Include in single-line description with period |
| PR description | Description field | Explain attribution/inspiration source |
| Format correctness | All locations | Match template exactly (bold, punctuation, structure) |
| Specificity | All locations | Include specific workflow/process name |

**Sources:** [CONTRIBUTING.md:124-133](), [CONTRIBUTING.md:137]()

---

## Common Attribution Scenarios

### Scenario 1: Social Media Workflow

When someone shares a workflow on Twitter, LinkedIn, or a blog:

```markdown
**Inspired by:** [Person Name]'s [specific workflow] (shared on [platform])
```

Example:
```markdown
**Inspired by:** Sarah Tavel's growth analysis framework (shared on Twitter)
```

### Scenario 2: Team Process

When a skill is based on an internal team process that you're making public:

```markdown
**Credit:** Based on [Company Name]'s [team name] process
```

Example:
```markdown
**Credit:** Based on Stripe's developer documentation process
```

### Scenario 3: Multiple Contributors

When a workflow evolved from multiple sources:

```markdown
**Inspired by:** [Primary Person]'s workflow, with elements from [Secondary Person]'s approach
```

Example:
```markdown
**Inspired by:** April Dunford's positioning framework, with elements from Geoffrey Moore's crossing the chasm approach
```

### Scenario 4: Public Methodology

When attributing to a well-known public methodology:

```markdown
**Credit:** Based on [Creator]'s [Methodology Name]
```

Example:
```markdown
**Credit:** Based on David Allen's Getting Things Done methodology
```

**Sources:** [CONTRIBUTING.md:146-164]()

---

## Attribution in Code of Conduct

Attribution is explicitly mentioned in the repository's code of conduct:

> **Code of Conduct**
> 
> - Be respectful and constructive
> - **Credit original sources and inspirations**
> - Focus on practical, helpful skills
> - Write clear, accessible documentation
> - Test your skills before submitting

This requirement emphasizes that attribution is not optional but a core principle of the community.

**Sources:** [CONTRIBUTING.md:134-140]()

---

## Integration with Submission Process

```mermaid
graph LR
    Fork["Fork repository"]
    Branch["Create branch:<br/>add-skill-name"]
    Create["Create skill folder<br/>with SKILL.md"]
    Attr1["Add attribution<br/>to SKILL.md"]
    Update["Update README.md<br/>with attribution"]
    Commit["Commit with message:<br/>Add [Skill Name] skill"]
    PR["Open PR with<br/>attribution in description"]
    
    Fork --> Branch
    Branch --> Create
    Create --> Attr1
    Attr1 --> Update
    Update --> Commit
    Commit --> PR
    
    style Attr1 fill:#f9f9f9
    style Update fill:#f9f9f9
    style PR fill:#f9f9f9
```

**Diagram: Attribution Steps in PR Workflow**

Attribution integrates into the standard submission process at three key points:

1. **During SKILL.md creation** - Add attribution after drafting the skill
2. **During README.md update** - Include in the single-line description
3. **During PR creation** - Explain in the PR description

**Sources:** [CONTRIBUTING.md:113-122]()

---

## Examples from Existing Skills

The repository includes several skills with proper attribution:

| Skill | Attribution Line | Format Used |
|-------|-----------------|-------------|
| meeting-insights-analyzer | `Inspired by Dan Shipper's meeting analysis workflow` | Individual workflow |
| content-research-writer | `Inspired by Teresa Torres's content research process` | Individual workflow |
| (Hypothetical) doc-workflow | `Credit: Based on Notion's documentation workflow` | Company process |

These examples demonstrate the correct application of attribution formats across different skill types.

**Sources:** [CONTRIBUTING.md:160-163]()

---

## Special Cases

### Attribution Not Required

Skills that do **not** require attribution:

- **Generic skills**: Skills implementing common practices (e.g., file organization)
- **Technical utilities**: Skills providing standard technical functionality (e.g., format conversion)
- **Original workflows**: Skills based entirely on your own methodology
- **Composite best practices**: Skills synthesizing general industry knowledge without a specific originator

In these cases, the `**Inspired by:**` line should be omitted from `SKILL.md`, and no attribution should appear in `README.md` or the PR description.

### Attribution Optional

When attribution is encouraged but not mandatory:

- **Derivative works**: When you've significantly modified someone's workflow
- **Common knowledge**: When the workflow is widely known but has an originator

In these cases, use your judgment. If in doubt, include attribution—it's better to over-credit than under-credit.

**Sources:** [CONTRIBUTING.md:7-9]()

---

## Summary

Attribution in Awesome Claude Skills follows a structured, three-location format:

1. **SKILL.md**: Include `**Inspired by:**` or `**Credit:**` line after the Example section
2. **README.md**: Include attribution in the single-line skill description
3. **PR Description**: Mention attribution/inspiration source in the description

Use `**Inspired by:**` for individual workflows and `**Credit:**` for company/team processes. Always include the person's full name or organization name, followed by a description of the specific workflow or process.

**Sources:** [CONTRIBUTING.md:146-164]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artifacts-builder/LICENSE.txt](artifacts-builder/LICENSE.txt)
- [brand-guidelines/LICENSE.txt](brand-guidelines/LICENSE.txt)
- [canvas-design/LICENSE.txt](canvas-design/LICENSE.txt)

</details>



This section provides technical reference documentation for the Awesome Claude Skills repository, including licensing information, schema definitions, and structural conventions used throughout the codebase.

For information about creating and submitting new skills, see [Contributing](#5). For details about the marketplace architecture, see [Marketplace Architecture](#3).

---

## Scope

This reference documentation covers:

- **Licensing**: Apache License 2.0 terms applied to repository skills (detailed in [Licensing](#6.1))
- **Schema Definitions**: Structure of `marketplace.json` and `SKILL.md` frontmatter
- **Structural Conventions**: Directory layout and file naming patterns
- **Platform Constants**: File paths and configuration locations for different Claude platforms

This page serves as a technical specification for contributors and integrators working with the skills ecosystem.

---

## Schema Architecture

The following diagram illustrates how schema definitions interconnect across the repository:

### Schema Relationships Diagram

```mermaid
graph TB
    subgraph "Repository Root"
        MJ["marketplace.json<br/>Skills Registry"]
        README["README.md<br/>User Documentation"]
    end
    
    subgraph "Skill Directory Structure"
        SKILLDIR["skill-name/"]
        SKILLMD["SKILL.md<br/>with YAML frontmatter"]
        SCRIPTS["scripts/<br/>(optional)"]
        TEMPLATES["templates/<br/>(optional)"]
        RESOURCES["resources/<br/>(optional)"]
        LICENSE["LICENSE.txt<br/>(optional)"]
    end
    
    subgraph "YAML Frontmatter Schema"
        NAME["name: string"]
        DESC["description: string"]
        AUTH["author: string"]
        DATE["date: YYYY-MM-DD"]
        CATS["categories: array"]
        PLAT["platforms: array"]
        USAGE["usage_examples: array"]
    end
    
    subgraph "marketplace.json Schema"
        PLUGINS["plugins: array"]
        META["metadata: object"]
        VERSION["version: string"]
    end
    
    MJ --> PLUGINS
    MJ --> META
    MJ --> VERSION
    
    SKILLDIR --> SKILLMD
    SKILLDIR --> SCRIPTS
    SKILLDIR --> TEMPLATES
    SKILLDIR --> RESOURCES
    SKILLDIR --> LICENSE
    
    SKILLMD --> NAME
    SKILLMD --> DESC
    SKILLMD --> AUTH
    SKILLMD --> DATE
    SKILLMD --> CATS
    SKILLMD --> PLAT
    SKILLMD --> USAGE
    
    MJ -.references.-> SKILLMD
    README -.documents.-> MJ
```

**Sources**: [artifacts-builder/LICENSE.txt:1-202](), [brand-guidelines/LICENSE.txt:1-202](), [canvas-design/LICENSE.txt:1-202]()

---

## marketplace.json Schema

The `marketplace.json` file serves as the central registry for all skills in the repository. It defines the canonical list of available skills and their metadata.

### marketplace.json Structure

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `plugins` | Array | Yes | List of skill plugin objects |
| `version` | String | Yes | Schema version (e.g., "1.0") |
| `metadata` | Object | No | Repository-level metadata |

### Plugin Object Schema

Each entry in the `plugins` array represents a single skill:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | String | Yes | Unique identifier (kebab-case, matches directory name) |
| `name` | String | Yes | Human-readable skill name |
| `description` | String | Yes | Brief description of skill functionality |
| `category` | String | Yes | One of: `business-marketing`, `communication-writing`, `creative-media`, `development`, `productivity-organization` |
| `author` | String | Yes | Skill creator's name or organization |
| `path` | String | Yes | Relative path to skill directory (e.g., `./skill-name/`) |
| `platforms` | Array | Yes | Supported platforms: `claude.ai`, `claude-code`, `api` |

### marketplace.json Validation Rules

```mermaid
graph LR
    subgraph "Validation Pipeline"
        INPUT["marketplace.json"]
        SCHEMA["JSON Schema<br/>Validation"]
        DIRCHECK["Directory<br/>Existence Check"]
        SKILLMD["SKILL.md<br/>Presence Check"]
        CATVALID["Category<br/>Validation"]
        IDUNIQ["ID Uniqueness<br/>Check"]
    end
    
    INPUT --> SCHEMA
    SCHEMA --> DIRCHECK
    DIRCHECK --> SKILLMD
    SKILLMD --> CATVALID
    CATVALID --> IDUNIQ
    
    SCHEMA -.fails.-> REJECT["Reject PR"]
    DIRCHECK -.fails.-> REJECT
    SKILLMD -.fails.-> REJECT
    CATVALID -.fails.-> REJECT
    IDUNIQ -.fails.-> REJECT
    
    IDUNIQ -.passes.-> ACCEPT["Accept PR"]
```

**Sources**: Repository structure inferred from high-level architecture diagrams

---

## SKILL.md Frontmatter Schema

Each skill's `SKILL.md` file begins with YAML frontmatter that defines skill metadata. This frontmatter must be enclosed in `---` delimiters.

### YAML Frontmatter Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | String | Yes | Skill name (must match `marketplace.json`) |
| `description` | String | Yes | Brief skill description |
| `author` | String | Yes | Skill creator's name |
| `date` | String | Yes | Creation/update date (format: `YYYY-MM-DD`) |
| `categories` | Array | Yes | List of applicable categories |
| `platforms` | Array | Yes | List of supported platforms |
| `usage_examples` | Array | No | Example usage scenarios |
| `dependencies` | Array | No | External dependencies or requirements |
| `attribution` | String | No | Original source attribution (see [Attribution Guidelines](#5.4)) |

### SKILL.md Structure Pattern

```mermaid
graph TD
    subgraph "SKILL.md File Structure"
        FRONT["---<br/>YAML Frontmatter<br/>---"]
        OVERVIEW["## Overview<br/>High-level description"]
        USAGE["## Usage<br/>Activation & invocation"]
        EXAMPLES["## Examples<br/>Concrete use cases"]
        CONFIG["## Configuration<br/>(optional)"]
        NOTES["## Notes<br/>Limitations & caveats"]
    end
    
    FRONT --> OVERVIEW
    OVERVIEW --> USAGE
    USAGE --> EXAMPLES
    EXAMPLES --> CONFIG
    CONFIG --> NOTES
```

**Sources**: Repository structure conventions inferred from contribution guidelines

---

## Directory Structure Conventions

### Standard Skill Directory Layout

Each skill follows a consistent directory structure:

```
skill-name/
├── SKILL.md              # Primary documentation with YAML frontmatter
├── LICENSE.txt           # Optional: Apache 2.0 or other license
├── scripts/              # Optional: Shell scripts, utilities
│   ├── init-artifact.sh
│   └── bundle-artifact.sh
├── templates/            # Optional: Template files
│   └── example.template
└── resources/            # Optional: Fonts, data files, assets
    └── assets.tar.gz
```

### Directory Naming Rules

| Component | Convention | Example |
|-----------|-----------|---------|
| Skill directories | `kebab-case` | `artifacts-builder/` |
| Script files | `kebab-case.sh` | `init-artifact.sh` |
| Template files | `lowercase.extension` | `component.template` |
| Resource archives | `descriptive-name.tar.gz` | `shadcn-components.tar.gz` |

### Skill Directory Examples

```mermaid
graph TB
    subgraph "artifacts-builder/"
        AB_SKILL["SKILL.md"]
        AB_LICENSE["LICENSE.txt"]
        AB_SCRIPTS["scripts/"]
        AB_RESOURCES["resources/"]
    end
    
    AB_SCRIPTS --> AB_INIT["init-artifact.sh"]
    AB_SCRIPTS --> AB_BUNDLE["bundle-artifact.sh"]
    AB_RESOURCES --> AB_COMP["shadcn-components.tar.gz"]
    
    subgraph "brand-guidelines/"
        BG_SKILL["SKILL.md"]
        BG_LICENSE["LICENSE.txt"]
    end
    
    subgraph "canvas-design/"
        CD_SKILL["SKILL.md"]
        CD_LICENSE["LICENSE.txt"]
        CD_RESOURCES["canvas-fonts/"]
    end
    
    CD_RESOURCES --> CD_FONTS["*.ttf files"]
```

**Sources**: [artifacts-builder/LICENSE.txt:1-202](), [brand-guidelines/LICENSE.txt:1-202](), [canvas-design/LICENSE.txt:1-202]()

---

## Platform-Specific Constants

### File System Paths

The following table documents standard file system locations used by different Claude platforms:

| Platform | Path | Purpose |
|----------|------|---------|
| Claude Code | `~/.config/claude-code/skills/` | Skill installation directory (Linux/macOS) |
| Claude Code | `%APPDATA%\claude-code\skills\` | Skill installation directory (Windows) |
| Claude.ai | N/A | Skills loaded from marketplace, no local path |
| API | N/A | Skills referenced by `skill-id` parameter |

### Platform Capability Matrix

```mermaid
graph LR
    subgraph "Platform Support"
        CAI["claude.ai"]
        CC["claude-code"]
        API["api"]
    end
    
    subgraph "Capabilities"
        UI["UI Activation"]
        FS["File System Access"]
        PROG["Programmatic Control"]
        EXTERNAL["External Integrations"]
    end
    
    CAI --> UI
    CAI --> EXTERNAL
    
    CC --> UI
    CC --> FS
    CC --> EXTERNAL
    
    API --> PROG
    API --> EXTERNAL
```

**Sources**: Platform architecture described in high-level system diagrams

---

## Category Enumeration

Skills are classified into exactly five categories. This enumeration is normative for `marketplace.json` and `SKILL.md` frontmatter.

### Valid Category Values

| Category ID | Display Name | Skill Count |
|-------------|--------------|-------------|
| `business-marketing` | Business & Marketing | 5 skills (17%) |
| `communication-writing` | Communication & Writing | 3 skills (10%) |
| `creative-media` | Creative & Media | 6 skills (21%) |
| `development` | Development | 7 skills (24%) |
| `productivity-organization` | Productivity & Organization | 8 skills (28%) |

### Category Usage in Code

```mermaid
graph TD
    subgraph "Category References"
        MJ_CAT["marketplace.json<br/>category field"]
        SKILL_CAT["SKILL.md frontmatter<br/>categories array"]
        README_SEC["README.md<br/>category sections"]
    end
    
    ENUM["Category Enumeration:<br/>- business-marketing<br/>- communication-writing<br/>- creative-media<br/>- development<br/>- productivity-organization"]
    
    ENUM --> MJ_CAT
    ENUM --> SKILL_CAT
    ENUM --> README_SEC
    
    MJ_CAT -.must match.-> SKILL_CAT
    SKILL_CAT -.documented in.-> README_SEC
```

**Sources**: High-level architecture diagrams showing category distribution

---

## License Reference

Multiple skills in the repository are licensed under the Apache License, Version 2.0. The license files are identical across skills.

### Licensed Skills

The following skills include explicit Apache 2.0 license files:

- **artifacts-builder**: [artifacts-builder/LICENSE.txt:1-202]()
- **brand-guidelines**: [brand-guidelines/LICENSE.txt:1-202]()
- **canvas-design**: [canvas-design/LICENSE.txt:1-202]()

For complete licensing details, including permissions, conditions, and limitations, see [Licensing](#6.1).

### License Application Pattern

```mermaid
graph TB
    subgraph "Skills with LICENSE.txt"
        AB["artifacts-builder/"]
        BG["brand-guidelines/"]
        CD["canvas-design/"]
    end
    
    subgraph "Apache License 2.0"
        TERMS["Terms & Conditions"]
        PERMS["Permissions:<br/>- Commercial use<br/>- Modification<br/>- Distribution"]
        CONDS["Conditions:<br/>- License notice<br/>- State changes<br/>- Retain notices"]
        LIMIT["Limitations:<br/>- Liability<br/>- Warranty"]
    end
    
    AB --> TERMS
    BG --> TERMS
    CD --> TERMS
    
    TERMS --> PERMS
    TERMS --> CONDS
    TERMS --> LIMIT
```

**Sources**: [artifacts-builder/LICENSE.txt:1-202](), [brand-guidelines/LICENSE.txt:1-202](), [canvas-design/LICENSE.txt:1-202]()

---

## Metadata Standards

### Date Format

All dates in `SKILL.md` frontmatter must follow ISO 8601 format:

- **Format**: `YYYY-MM-DD`
- **Example**: `2024-01-15`

### Author Attribution Format

Author fields support two formats:

1. **Individual**: `"John Doe"` or `"Jane Smith (jane@example.com)"`
2. **Organization**: `"Acme Corporation"` or `"Anthropic"`

### Platform Identifier Values

Valid platform identifiers for the `platforms` array:

- `claude.ai` - Web interface at claude.ai
- `claude-code` - CLI tool for developers
- `api` - Claude API integration

**Sources**: Schema conventions inferred from marketplace architecture

---

# Page: Licensing

# Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artifacts-builder/LICENSE.txt](artifacts-builder/LICENSE.txt)
- [brand-guidelines/LICENSE.txt](brand-guidelines/LICENSE.txt)
- [canvas-design/LICENSE.txt](canvas-design/LICENSE.txt)

</details>



This document details the licensing structure of the awesome-claude-skills repository, covering the Apache License 2.0 used for major skill implementations and the SIL Open Font License (OFL) used for font assets. Understanding these licenses is essential for users who want to use, modify, or distribute skills, and for contributors submitting new skills to the marketplace.

For information about contributing new skills and their licensing requirements, see [Skill Requirements](#5.1) and [Submission Process](#5.3).

---

## Overview

The awesome-claude-skills repository uses two primary open-source licenses depending on the type of content:

| License Type | Applicable Content | File Locations |
|--------------|-------------------|----------------|
| Apache License 2.0 | Major skill implementations | [artifacts-builder/LICENSE.txt](), [brand-guidelines/LICENSE.txt](), [canvas-design/LICENSE.txt]() |
| SIL Open Font License (OFL) 1.1 | Font assets | [canvas-design/canvas-fonts/*-OFL.txt]() |

The majority of skills in the marketplace do not include explicit LICENSE files, relying instead on the repository's overall open-source nature. However, the three most complex skills—`artifacts-builder`, `brand-guidelines`, and `canvas-design`—include formal Apache 2.0 licenses, and all font assets in `canvas-design` include OFL licenses.

**Sources:** [artifacts-builder/LICENSE.txt:1-202](), [brand-guidelines/LICENSE.txt:1-202](), [canvas-design/LICENSE.txt:1-202](), [canvas-design/canvas-fonts/ArsenalSC-OFL.txt:1-94]()

---

## License Distribution Architecture

The following diagram shows how licenses are distributed across the repository structure:

```mermaid
graph TB
    Repo["awesome-claude-skills<br/>Repository"]
    
    subgraph "Apache 2.0 Licensed Skills"
        AB["artifacts-builder/"]
        ABLIC["LICENSE.txt<br/>(Apache 2.0)"]
        
        BG["brand-guidelines/"]
        BGLIC["LICENSE.txt<br/>(Apache 2.0)"]
        
        CD["canvas-design/"]
        CDLIC["LICENSE.txt<br/>(Apache 2.0)"]
    end
    
    subgraph "OFL Licensed Fonts"
        Fonts["canvas-design/canvas-fonts/"]
        Arsenal["ArsenalSC-OFL.txt"]
        BigShoulders["BigShoulders-OFL.txt"]
        Boldonse["Boldonse-OFL.txt"]
        Bricolage["BricolageGrotesque-OFL.txt"]
        Crimson["CrimsonPro-OFL.txt"]
        DMMono["DMMono-OFL.txt"]
        Erica["EricaOne-OFL.txt"]
    end
    
    subgraph "Other Skills"
        Other["24 Other Skills<br/>(No explicit license)"]
    end
    
    Repo --> AB
    Repo --> BG
    Repo --> CD
    Repo --> Other
    
    AB --> ABLIC
    BG --> BGLIC
    CD --> CDLIC
    CD --> Fonts
    
    Fonts --> Arsenal
    Fonts --> BigShoulders
    Fonts --> Boldonse
    Fonts --> Bricolage
    Fonts --> Crimson
    Fonts --> DMMono
    Fonts --> Erica
```

**Sources:** [artifacts-builder/LICENSE.txt:1-202](), [brand-guidelines/LICENSE.txt:1-202](), [canvas-design/LICENSE.txt:1-202](), [canvas-design/canvas-fonts/]()

---

## Apache License 2.0

### Scope and Coverage

The Apache License 2.0 (version January 2004) governs the following skill implementations:

- **artifacts-builder**: React/TypeScript/Vite project initialization and bundling system
- **brand-guidelines**: Anthropic brand identity color and typography system  
- **canvas-design**: Visual art generation framework (excluding font assets)

Each skill directory contains an identical copy of the full Apache 2.0 license text at [skill-name/LICENSE.txt:1-202]().

**Sources:** [artifacts-builder/LICENSE.txt:2-4](), [brand-guidelines/LICENSE.txt:2-4](), [canvas-design/LICENSE.txt:2-4]()

### Key Definitions

The Apache License defines several critical terms that govern usage:

| Term | Definition | License Reference |
|------|------------|------------------|
| **License** | Terms and conditions for use, reproduction, and distribution | [LICENSE.txt:10-11]() |
| **Work** | The work of authorship made available under the License | [LICENSE.txt:39]() |
| **Derivative Works** | Works based on or derived from the original Work | [LICENSE.txt:41-47]() |
| **Contribution** | Work intentionally submitted for inclusion by copyright owner | [LICENSE.txt:49-61]() |
| **Contributor** | Licensor and individuals whose Contributions are incorporated | [LICENSE.txt:63-65]() |
| **Source** form | Preferred form for making modifications (code, docs, configs) | [LICENSE.txt:27-29]() |
| **Object** form | Compiled or transformed form of Source | [LICENSE.txt:31-34]() |

**Sources:** [artifacts-builder/LICENSE.txt:8-65](), [brand-guidelines/LICENSE.txt:8-65](), [canvas-design/LICENSE.txt:8-65]()

### Granted Permissions

The Apache License 2.0 grants users and contributors two distinct types of licenses:

#### Copyright License

Section 2 grants a **perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable** copyright license to:

- Reproduce the Work
- Prepare Derivative Works
- Publicly display and perform
- Sublicense
- Distribute in Source or Object form

**Sources:** [artifacts-builder/LICENSE.txt:67-72](), [brand-guidelines/LICENSE.txt:67-72](), [canvas-design/LICENSE.txt:67-72]()

#### Patent License  

Section 3 grants a **perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable** patent license to:

- Make, have made, use
- Offer to sell, sell, import
- Transfer the Work

**Important Limitation**: Patent license only applies to patent claims necessarily infringed by the Contribution(s). If you institute patent litigation alleging the Work infringes, your patent licenses terminate immediately.

**Sources:** [artifacts-builder/LICENSE.txt:74-88](), [brand-guidelines/LICENSE.txt:74-88](), [canvas-design/LICENSE.txt:74-88]()

### Redistribution Conditions

Section 4 defines mandatory conditions for redistributing the Work or Derivative Works:

```mermaid
graph TD
    Redistribute["Redistribute Work or<br/>Derivative Works"]
    
    CondA["Condition A:<br/>Include copy of License"]
    CondB["Condition B:<br/>Mark modified files"]
    CondC["Condition C:<br/>Retain attribution notices"]
    CondD["Condition D:<br/>Include NOTICE file content"]
    
    AllowModLicense["You may add your own<br/>license terms for<br/>modifications"]
    
    Redistribute --> CondA
    Redistribute --> CondB
    Redistribute --> CondC
    Redistribute --> CondD
    
    CondA -.-> AllowModLicense
    CondB -.-> AllowModLicense
    CondC -.-> AllowModLicense
    CondD -.-> AllowModLicense
```

**Detailed Requirements:**

1. **License Distribution** [LICENSE.txt:95-96](): Recipients must receive a copy of the Apache License
2. **Modification Notice** [LICENSE.txt:98-99](): Modified files must carry prominent change notices
3. **Attribution Retention** [LICENSE.txt:101-105](): Preserve all copyright, patent, trademark, and attribution notices from Source form
4. **NOTICE File Handling** [LICENSE.txt:107-122](): If a NOTICE file exists, include readable attribution notices in Derivative Works

**Flexibility**: You may add your own copyright statements and provide different license terms for your modifications, provided you comply with the base License conditions.

**Sources:** [artifacts-builder/LICENSE.txt:90-129](), [brand-guidelines/LICENSE.txt:90-129](), [canvas-design/LICENSE.txt:90-129]()

### Contribution Terms

Section 5 establishes that all Contributions submitted for inclusion are governed by the Apache License terms unless explicitly stated otherwise. This creates a **default licensing agreement** for contributions.

**Key Points:**
- Contributions automatically fall under Apache 2.0 terms
- No additional terms or conditions apply by default
- Does not supersede separate contribution agreements with the Licensor

**Sources:** [artifacts-builder/LICENSE.txt:131-137](), [brand-guidelines/LICENSE.txt:131-137](), [canvas-design/LICENSE.txt:131-137]()

### Trademark Limitations

Section 6 **explicitly excludes** permission to use trade names, trademarks, service marks, or product names of the Licensor, except for:

- Reasonable and customary use describing the Work's origin
- Reproducing NOTICE file content

This means you cannot use "Anthropic" or "Claude" branding without permission, even though you can use and modify the skills.

**Sources:** [artifacts-builder/LICENSE.txt:139-142](), [brand-guidelines/LICENSE.txt:139-142](), [canvas-design/LICENSE.txt:139-142]()

### Warranty Disclaimer

Section 7 provides the Work on an **"AS IS" BASIS** without warranties:

```
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or
implied, including, without limitation, any warranties or conditions
of TITLE, NON-INFRINGEMENT, MERCHANTABILITY, or FITNESS FOR A
PARTICULAR PURPOSE.
```

Users assume all risks associated with using or redistributing the Work.

**Sources:** [artifacts-builder/LICENSE.txt:144-152](), [brand-guidelines/LICENSE.txt:144-152](), [canvas-design/LICENSE.txt:144-152]()

### Liability Limitation

Section 8 establishes that **no Contributor shall be liable** for damages including:

- Direct, indirect, special, incidental, or consequential damages
- Loss of goodwill
- Work stoppage
- Computer failure or malfunction
- Any other commercial damages or losses

This applies even if the Contributor has been advised of possible damages.

**Sources:** [artifacts-builder/LICENSE.txt:154-164](), [brand-guidelines/LICENSE.txt:154-164](), [canvas-design/LICENSE.txt:154-164]()

---

## SIL Open Font License (OFL)

### Scope and Coverage

The SIL Open Font License (OFL) Version 1.1 (dated 26 February 2007) governs all font assets in the `canvas-design` skill. Seven font families are included, each with its own OFL license file:

| Font Family | License File | Copyright Holder |
|-------------|--------------|------------------|
| Arsenal SC | ArsenalSC-OFL.txt | The Arsenal Project Authors |
| Big Shoulders | BigShoulders-OFL.txt | The Big Shoulders Project Authors |
| Boldonse | Boldonse-OFL.txt | The Boldonse Project Authors |
| Bricolage Grotesque | BricolageGrotesque-OFL.txt | The Bricolage Grotesque Project Authors |
| Crimson Pro | CrimsonPro-OFL.txt | The Crimson Pro Project Authors |
| DM Mono | DMMono-OFL.txt | The DM Mono Project Authors |
| Erica One | EricaOne-OFL.txt | LatinoType Limitada |

All OFL licenses are located in [canvas-design/canvas-fonts/]() with the naming pattern `[FontName]-OFL.txt`.

**Sources:** [canvas-design/canvas-fonts/ArsenalSC-OFL.txt:1-2](), [canvas-design/canvas-fonts/BigShoulders-OFL.txt:1](), [canvas-design/canvas-fonts/Boldonse-OFL.txt:1](), [canvas-design/canvas-fonts/BricolageGrotesque-OFL.txt:1](), [canvas-design/canvas-fonts/CrimsonPro-OFL.txt:1](), [canvas-design/canvas-fonts/DMMono-OFL.txt:1](), [canvas-design/canvas-fonts/EricaOne-OFL.txt:1-2]()

### OFL Goals and Philosophy

The OFL preamble establishes three core goals:

1. **Stimulate worldwide development** of collaborative font projects
2. **Support font creation efforts** of academic and linguistic communities
3. **Provide a free and open framework** for fonts to be shared and improved in partnership

The license allows fonts to be **used, studied, modified, and redistributed freely** with specific conditions.

**Sources:** [canvas-design/canvas-fonts/ArsenalSC-OFL.txt:12-17](), [canvas-design/canvas-fonts/BigShoulders-OFL.txt:12-17]()

### Key Definitions

| Term | Definition | OFL Reference |
|------|------------|---------------|
| **Font Software** | Set of files released under OFL, including source files, build scripts, documentation | [*-OFL.txt:29-31]() |
| **Reserved Font Name** | Names specified after copyright statement that require permission to use | [*-OFL.txt:33-34]() |
| **Original Version** | Font Software components as distributed by Copyright Holder | [*-OFL.txt:36-37]() |
| **Modified Version** | Derivative made by adding, deleting, substituting components or changing formats | [*-OFL.txt:39-42]() |
| **Author** | Designer, engineer, programmer, or other contributor to Font Software | [*-OFL.txt:44-45]() |

**Sources:** [canvas-design/canvas-fonts/ArsenalSC-OFL.txt:28-45](), [canvas-design/canvas-fonts/BigShoulders-OFL.txt:28-45]()

### Permissions and Conditions

The OFL grants broad permissions subject to five mandatory conditions:

```mermaid
graph TB
    FontUse["Use Font Software"]
    
    Perm1["Permission: Use, study, copy,<br/>merge, embed, modify"]
    Perm2["Permission: Redistribute and<br/>sell modified/unmodified copies"]
    
    Cond1["Condition 1:<br/>Cannot sell fonts by themselves"]
    Cond2["Condition 2:<br/>Must include copyright and license"]
    Cond3["Condition 3:<br/>Cannot use Reserved Font Names<br/>without permission"]
    Cond4["Condition 4:<br/>Cannot use Copyright Holder names<br/>to promote Modified Versions"]
    Cond5["Condition 5:<br/>Must remain under OFL license"]
    
    Exception["Exception:<br/>Documents created using fonts<br/>are not restricted"]
    
    FontUse --> Perm1
    FontUse --> Perm2
    
    Perm1 -.-> Cond1
    Perm1 -.-> Cond2
    Perm1 -.-> Cond3
    Perm1 -.-> Cond4
    Perm1 -.-> Cond5
    
    Perm2 -.-> Cond1
    Perm2 -.-> Cond2
    Perm2 -.-> Cond3
    Perm2 -.-> Cond4
    Perm2 -.-> Cond5
    
    Cond5 -.-> Exception
```

**Condition Details:**

1. **No Standalone Sales** [*-OFL.txt:53-54](): Font Software cannot be sold by itself in Original or Modified Versions
2. **License Bundling** [*-OFL.txt:56-61](): Fonts may be bundled/redistributed/sold with software if each copy includes copyright notice and license
3. **Reserved Font Name Restriction** [*-OFL.txt:63-66](): Modified Versions cannot use Reserved Font Names without explicit written permission (applies to primary font name only)
4. **No Endorsement** [*-OFL.txt:68-72](): Copyright Holder/Author names cannot be used to promote Modified Versions without permission
5. **License Persistence** [*-OFL.txt:74-78](): Font Software must remain under OFL; cannot be distributed under other licenses

**Critical Exception**: Documents created using Font Software are **not restricted** by the OFL license.

**Sources:** [canvas-design/canvas-fonts/ArsenalSC-OFL.txt:47-78](), [canvas-design/canvas-fonts/BigShoulders-OFL.txt:47-78]()

### Reserved Font Names

Some fonts specify Reserved Font Names that require permission to use in Modified Versions:

| Font | Reserved Font Name |
|------|-------------------|
| Erica One | "Erica One" | 
| Others | None explicitly reserved in copyright statements |

The **Erica One** font explicitly reserves its name [canvas-design/canvas-fonts/EricaOne-OFL.txt:1-2](), meaning Modified Versions cannot be called "Erica One" without permission from LatinoType Limitada.

**Sources:** [canvas-design/canvas-fonts/EricaOne-OFL.txt:1-2](), [canvas-design/canvas-fonts/ArsenalSC-OFL.txt:1]()

### Termination

The OFL license **becomes null and void** if any conditions are not met. This automatic termination protects the license terms.

**Sources:** [canvas-design/canvas-fonts/ArsenalSC-OFL.txt:80-82](), [canvas-design/canvas-fonts/BigShoulders-OFL.txt:80-82]()

### Warranty Disclaimer

Similar to Apache 2.0, the OFL provides fonts **"AS IS"** without warranties:

```
WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT
LIMITED TO ANY WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR
PURPOSE AND NONINFRINGEMENT OF COPYRIGHT, PATENT, TRADEMARK, OR OTHER
RIGHT.
```

Copyright Holders are not liable for any damages arising from use or inability to use the Font Software.

**Sources:** [canvas-design/canvas-fonts/ArsenalSC-OFL.txt:84-93](), [canvas-design/canvas-fonts/BigShoulders-OFL.txt:84-93]()

---

## License Interaction Model

The following diagram shows how Apache 2.0 and OFL licenses interact within the `canvas-design` skill:

```mermaid
graph TB
    User["User/Developer"]
    
    subgraph "canvas-design Skill"
        CDSkill["canvas-design/<br/>(Apache 2.0)"]
        CDDoc["SKILL.md<br/>(Apache 2.0)"]
        CDLicense["LICENSE.txt<br/>(Apache 2.0)"]
        
        FontDir["canvas-fonts/<br/>(OFL 1.1)"]
        FontFiles["7 Font Families<br/>.ttf files"]
        OFLFiles["7 *-OFL.txt files"]
    end
    
    subgraph "Generated Outputs"
        Canvas["Canvas Art<br/>.png/.pdf"]
        ApachePortion["Skill Logic<br/>(Apache 2.0)"]
        OFLPortion["Embedded Fonts<br/>(OFL 1.1)"]
    end
    
    User -->|"Uses"| CDSkill
    CDSkill --> CDDoc
    CDSkill --> CDLicense
    CDSkill --> FontDir
    
    FontDir --> FontFiles
    FontDir --> OFLFiles
    
    User -->|"Creates"| Canvas
    
    Canvas -->|"Contains"| ApachePortion
    Canvas -->|"Contains"| OFLPortion
    
    ApachePortion -.->|"Governed by"| CDLicense
    OFLPortion -.->|"Governed by"| OFLFiles
    
    Note1["Note: Documents created<br/>using fonts are not<br/>restricted by OFL"]
    
    Canvas -.-> Note1
```

**Key Interaction Points:**

1. **Skill Code** (SKILL.md, workflow logic): Governed by Apache 2.0
2. **Font Assets** (.ttf files): Governed by individual OFL licenses
3. **Generated Art**: Contains both Apache-licensed logic and OFL-licensed fonts
4. **Art Output Exception**: Documents/images created using the skill and fonts are **not restricted** by either license

**Sources:** [canvas-design/LICENSE.txt:1-202](), [canvas-design/canvas-fonts/ArsenalSC-OFL.txt:1-94]()

---

## Practical Implications

### For Users

| Action | Apache 2.0 Skills | Font Assets (OFL) |
|--------|------------------|-------------------|
| **Use commercially** | ✓ Permitted | ✓ Permitted |
| **Modify** | ✓ Permitted | ✓ Permitted |
| **Redistribute** | ✓ Permitted with conditions | ✓ Permitted with conditions |
| **Sell standalone** | ✓ Permitted | ✗ Not permitted |
| **Sell bundled** | ✓ Permitted | ✓ Permitted |
| **Use in proprietary software** | ✓ Permitted | ✓ Permitted |
| **Use output commercially** | ✓ Permitted | ✓ Permitted (unrestricted) |

**Important Notes:**
- Skills can be used in commercial projects
- Artifacts/canvases created using skills are unrestricted
- Font files themselves cannot be sold standalone
- Modified versions must include license notices

### For Contributors

When contributing to the repository:

1. **New Skills**: May include optional LICENSE files; if included, should be compatible with Apache 2.0
2. **Skill Modifications**: Contributions automatically fall under Apache 2.0 terms [LICENSE.txt:131-137]()
3. **Font Additions**: Must include proper OFL license files with copyright statements
4. **Attribution**: Required when modifying existing Apache 2.0 or OFL-licensed content

For detailed contribution guidelines, see [Submission Process](#5.3).

**Sources:** [artifacts-builder/LICENSE.txt:131-137](), [canvas-design/canvas-fonts/ArsenalSC-OFL.txt:47-78]()

### For Redistributors

If redistributing skills or creating derivative works:

```mermaid
graph LR
    Redistribute["Redistribute or<br/>Create Derivative"]
    
    Apache["Apache 2.0 Content"]
    OFL["OFL Content"]
    
    ApacheReq["Requirements:<br/>- Include LICENSE.txt<br/>- Mark modifications<br/>- Retain attribution"]
    
    OFLReq["Requirements:<br/>- Include *-OFL.txt<br/>- Cannot use Reserved Names<br/>- Must stay under OFL"]
    
    Redistribute --> Apache
    Redistribute --> OFL
    
    Apache --> ApacheReq
    OFL --> OFLReq
```

**Apache 2.0 Requirements:**
- Include LICENSE.txt file [LICENSE.txt:95-96]()
- Mark modified files prominently [LICENSE.txt:98-99]()
- Retain all attribution notices [LICENSE.txt:101-105]()
- Cannot use Anthropic/Claude trademarks [LICENSE.txt:139-142]()

**OFL Requirements:**
- Include font-specific OFL license files [*-OFL.txt:56-61]()
- Cannot sell fonts standalone [*-OFL.txt:53-54]()
- Cannot use Reserved Font Names without permission [*-OFL.txt:63-66]()
- Modified fonts must remain under OFL [*-OFL.txt:74-78]()

**Sources:** [artifacts-builder/LICENSE.txt:90-142](), [canvas-design/canvas-fonts/ArsenalSC-OFL.txt:47-78]()

---

## License File Locations Reference

### Apache License 2.0 Files

All three files contain identical Apache 2.0 license text (202 lines):

```
artifacts-builder/LICENSE.txt       [lines 1-202]
brand-guidelines/LICENSE.txt        [lines 1-202]
canvas-design/LICENSE.txt           [lines 1-202]
```

### OFL License Files

All seven files follow the same OFL 1.1 structure (94 lines) with different copyright holders:

```
canvas-design/canvas-fonts/ArsenalSC-OFL.txt           [lines 1-94]
canvas-design/canvas-fonts/BigShoulders-OFL.txt        [lines 1-94]
canvas-design/canvas-fonts/Boldonse-OFL.txt            [lines 1-94]
canvas-design/canvas-fonts/BricolageGrotesque-OFL.txt  [lines 1-94]
canvas-design/canvas-fonts/CrimsonPro-OFL.txt          [lines 1-94]
canvas-design/canvas-fonts/DMMono-OFL.txt              [lines 1-94]
canvas-design/canvas-fonts/EricaOne-OFL.txt            [lines 1-94]
```

### Skills Without Explicit Licenses

The following 24 skills do not include LICENSE files and rely on the repository's open-source nature:

- competitive-ads-extractor
- content-research-writer
- developer-growth-analysis
- domain-name-brainstormer
- file-organizer
- image-enhancer
- internal-comms
- invoice-organizer
- lead-research-assistant
- mcp-builder
- meeting-insights-analyzer
- raffle-winner-picker
- skill-creator
- slack-gif-creator
- template-skill
- theme-factory
- video-downloader
- webapp-testing
- algorithmic-art
- changelog-generator
- document-skills (docx, pdf, pptx, xlsx variants)

**Sources:** [artifacts-builder/LICENSE.txt](), [brand-guidelines/LICENSE.txt](), [canvas-design/LICENSE.txt](), [canvas-design/canvas-fonts/]()

---

## Summary

The awesome-claude-skills repository employs a dual-licensing model:

1. **Apache License 2.0** for major skill implementations, providing permissive terms for commercial use, modification, and redistribution with proper attribution
2. **SIL Open Font License (OFL) 1.1** for font assets, enabling free use and modification while preventing standalone font sales

Both licenses include "AS IS" provisions with no warranties and limited liability. Users can freely use skills and create outputs commercially, while redistributors must comply with attribution and license inclusion requirements. The licenses work together in skills like `canvas-design` where Apache-licensed code uses OFL-licensed fonts to generate unrestricted artistic outputs.

**Sources:** [artifacts-builder/LICENSE.txt:1-202](), [brand-guidelines/LICENSE.txt:1-202](), [canvas-design/LICENSE.txt:1-202](), [canvas-design/canvas-fonts/ArsenalSC-OFL.txt:1-94]()