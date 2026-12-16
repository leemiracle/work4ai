<!-- source: DeepWiki mcp.deepwiki.com · repo google-labs-code/stitch-skills · page 3 Core Pipeline Skills · fetched 2026-11-19 -->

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

