<!-- source: DeepWiki mcp.deepwiki.com · repo nicobailon/visual-explainer · page 3 Installation and Integration · fetched 2026-11-19 -->

# Installation and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SKILL.md](SKILL.md)

</details>



This document covers the installation procedure for the visual-explainer skill on Pi, Claude Code, and other AI agents. It explains directory structures, prompt template setup, verification steps, and optional component integration. For information about the skill's workflow and usage patterns, see [Core Concepts](#2). For details about the prompt templates themselves, see [Slash Commands](#4).

## Prerequisites

The visual-explainer skill requires:

- **Git**: For cloning the repository
- **A compatible AI agent**: Pi (Poe's agent), Claude Code, or any agent supporting the [Agent Skills specification](https://agentskills.io/specification)
- **A web browser**: For viewing generated HTML output
- **macOS or Linux**: For browser auto-opening via `open` or `xdg-open` commands

The skill has no build dependencies, package managers, or runtime requirements beyond a browser. All external libraries (Mermaid.js, Chart.js, anime.js, Google Fonts) are loaded via CDN in the generated HTML files.

**Optional components:**
- **[surf-cli](https://github.com/nicobailon/surf-cli)**: Enables AI-generated illustrations via Gemini Nano Banana Pro, embedded as base64 in HTML pages. The skill detects `surf` availability automatically and degrades gracefully if not present.

**Sources:** [README.md:29-50](), [SKILL.md:5-5](), [SKILL.md:71-90]()

## Installation Paths by Agent Platform

```mermaid
graph TD
    subgraph "Pi Agent Installation"
        PiPath["~/.pi/agent/skills/visual-explainer/"]
        PiPrompts["~/.pi/agent/prompts/"]
        PiRestart["Restart Pi agent"]
    end
    
    subgraph "Claude Code Installation"
        ClaudePath["~/.claude/skills/visual-explainer/"]
        ClaudePrompts["~/.claude/prompts/"]
        ClaudeRestart["Restart Claude Code"]
    end
    
    subgraph "Generic Agent Installation"
        GenericPath["Point agent at directory<br/>containing SKILL.md"]
        GenericAlt["Or paste SKILL.md contents<br/>into system prompt"]
    end
    
    subgraph "Repository Contents"
        SkillMD["SKILL.md<br/>(workflow definition)"]
        PromptsDir["prompts/<br/>(5 slash command templates)"]
        RefsDir["references/<br/>(css-patterns.md, libraries.md, responsive-nav.md)"]
        TemplatesDir["templates/<br/>(3 HTML templates)"]
    end
    
    Clone["git clone<br/>https://github.com/nicobailon/visual-explainer.git"]
    
    Clone --> PiPath
    Clone --> ClaudePath
    Clone --> GenericPath
    
    SkillMD --> PiPath
    PromptsDir --> PiPrompts
    RefsDir --> PiPath
    TemplatesDir --> PiPath
    
    SkillMD --> ClaudePath
    PromptsDir --> ClaudePrompts
    RefsDir --> ClaudePath
    TemplatesDir --> ClaudePath
    
    SkillMD --> GenericPath
    SkillMD --> GenericAlt
    
    PiPath --> PiRestart
    ClaudePath --> ClaudeRestart
```

**Installation Path Mapping**

The visual-explainer skill follows the Agent Skills specification directory convention. Each agent platform has a designated skills directory where agents discover and load skills automatically:

| Agent Platform | Skills Directory | Requires Restart | Notes |
|----------------|------------------|------------------|-------|
| **Pi** | `~/.pi/agent/skills/` | Yes | Agent scans this directory on startup |
| **Claude Code** | `~/.claude/skills/` | Yes | Agent loads skills from this path |
| **Generic Agents** | Platform-specific | Varies | Point agent at `SKILL.md` or paste contents into system prompt |

The skill directory name (`visual-explainer`) becomes the skill identifier that agents use for loading and referencing.

**Sources:** [README.md:31-42](), [SKILL.md:1-2]()

## Installation for Pi Agents

### Step 1: Clone the Repository

```bash
git clone https://github.com/nicobailon/visual-explainer.git ~/.pi/agent/skills/visual-explainer
```

This clones the repository directly into Pi's skills directory. The agent will detect the skill by reading [SKILL.md:1-9]() on next startup.

### Step 2: Copy Prompt Templates

```bash
cp ~/.pi/agent/skills/visual-explainer/prompts/*.md ~/.pi/agent/prompts/
```

This copies five prompt template files to Pi's prompts directory, enabling slash command invocation:

- `generate-web-diagram.md` → `/generate-web-diagram` command
- `diff-review.md` → `/diff-review` command  
- `plan-review.md` → `/plan-review` command
- `project-recap.md` → `/project-recap` command
- `fact-check.md` → `/fact-check` command

### Step 3: Restart Pi Agent

Pi requires a full restart to detect new skills and prompt templates. After restart, the agent will load [SKILL.md:1-226]() into its context and make the prompt templates available as slash commands.

**Sources:** [README.md:34-48]()

## Installation for Claude Code Agents

### Step 1: Clone the Repository

```bash
git clone https://github.com/nicobailon/visual-explainer.git ~/.claude/skills/visual-explainer
```

### Step 2: Copy Prompt Templates

```bash
cp ~/.claude/skills/visual-explainer/prompts/*.md ~/.claude/prompts/
```

### Step 3: Restart Claude Code

Restart the agent to load the skill definition and register the prompt templates.

**Sources:** [README.md:37-39]()

## Installation for Generic Agents

For agents supporting the Agent Skills specification but not following Pi/Claude conventions:

### Option 1: Point at Directory

Configure your agent to load skills from a directory containing the cloned repository:

```bash
git clone https://github.com/nicobailon/visual-explainer.git /path/to/your/skills/visual-explainer
```

Then configure your agent to scan `/path/to/your/skills/` for `SKILL.md` files.

### Option 2: Inline System Prompt

For agents without skill directory support, paste the entire contents of [SKILL.md:1-226]() into the agent's system prompt or context. This gives the agent access to the workflow definition but loses the ability to dynamically read reference files and templates.

**Limitations of inline approach:**
- Agent cannot read [references/css-patterns.md](), [references/libraries.md](), [references/responsive-nav.md]() at generation time
- Agent cannot read template files [templates/architecture.html](), [templates/mermaid-flowchart.html](), [templates/data-table.html]()
- Updates to reference materials require manual system prompt updates

**Sources:** [README.md:40-42]()

## Repository Structure After Installation

```mermaid
graph TB
    subgraph "Skill Directory<br/>~/.pi/agent/skills/visual-explainer/"
        SkillFile["SKILL.md<br/>(workflow + design principles)"]
        
        subgraph "references/"
            CSSPatterns["css-patterns.md<br/>(layouts, animations, depth tiers)"]
            Libraries["libraries.md<br/>(Mermaid/Chart.js/anime.js config)"]
            ResponsiveNav["responsive-nav.md<br/>(sticky sidebar TOC)"]
        end
        
        subgraph "templates/"
            ArchTemplate["architecture.html<br/>(CSS Grid cards, terracotta/sage)"]
            MermTemplate["mermaid-flowchart.html<br/>(Mermaid + ELK, teal/cyan)"]
            TableTemplate["data-table.html<br/>(tables + KPIs, rose/cranberry)"]
        end
        
        subgraph "prompts/"
            GenPrompt["generate-web-diagram.md"]
            DiffPrompt["diff-review.md"]
            PlanPrompt["plan-review.md"]
            RecapPrompt["project-recap.md"]
            FactPrompt["fact-check.md"]
        end
        
        OtherFiles["README.md<br/>LICENSE<br/>banner.png"]
    end
    
    subgraph "Agent Prompts Directory<br/>~/.pi/agent/prompts/"
        InstalledPrompts["generate-web-diagram.md<br/>diff-review.md<br/>plan-review.md<br/>project-recap.md<br/>fact-check.md"]
    end
    
    subgraph "Output Directory<br/>~/.agent/diagrams/"
        OutputHTML["Generated .html files<br/>(created on first use)"]
    end
    
    SkillFile -.reads.-> CSSPatterns
    SkillFile -.reads.-> Libraries
    SkillFile -.reads.-> ResponsiveNav
    SkillFile -.reads.-> ArchTemplate
    SkillFile -.reads.-> MermTemplate
    SkillFile -.reads.-> TableTemplate
    
    GenPrompt -.copied to.-> InstalledPrompts
    DiffPrompt -.copied to.-> InstalledPrompts
    PlanPrompt -.copied to.-> InstalledPrompts
    RecapPrompt -.copied to.-> InstalledPrompts
    FactPrompt -.copied to.-> InstalledPrompts
    
    SkillFile -.writes to.-> OutputHTML
```

**Directory Purpose Table**

| Directory | Purpose | Read By | Modified By |
|-----------|---------|---------|-------------|
| `~/.pi/agent/skills/visual-explainer/` | Skill source files | Agent on startup | User (git pull for updates) |
| `~/.pi/agent/skills/visual-explainer/references/` | CSS/library patterns | Agent during generation | User (customization) |
| `~/.pi/agent/skills/visual-explainer/templates/` | HTML template examples | Agent during generation | User (customization) |
| `~/.pi/agent/skills/visual-explainer/prompts/` | Prompt template sources | User (for copying) | User (git pull for updates) |
| `~/.pi/agent/prompts/` | Active prompt templates | Agent (slash commands) | User (copy from prompts/) |
| `~/.agent/diagrams/` | Generated HTML output | User's browser | Agent (writes new files) |

The agent reads [SKILL.md:42-46]() to understand which reference files to consult before generation. Each prompt template invokes the workflow defined in [SKILL.md:17-131](), which then reads the appropriate reference and template files.

**Sources:** [README.md:86-101](), [SKILL.md:42-49]()

## Skill Discovery and Loading Mechanism

```mermaid
sequenceDiagram
    participant User
    participant Agent["AI Agent"]
    participant SkillDir["~/.pi/agent/skills/"]
    participant SkillMD["visual-explainer/SKILL.md"]
    participant RefFiles["references/*.md"]
    participant Templates["templates/*.html"]
    
    User->>Agent: "Start agent"
    Agent->>SkillDir: "Scan for skills"
    SkillDir-->>Agent: "Found: visual-explainer/"
    Agent->>SkillMD: "Read metadata (lines 1-9)"
    SkillMD-->>Agent: "name: visual-explainer<br/>description: Generate HTML diagrams..."
    Agent->>SkillMD: "Load workflow (lines 11-226)"
    SkillMD-->>Agent: "Workflow loaded into context"
    
    Note over Agent: Agent ready with skill loaded
    
    User->>Agent: "/diff-review or keyword trigger"
    Agent->>SkillMD: "Execute workflow: Think phase"
    Agent->>RefFiles: "Read css-patterns.md"
    RefFiles-->>Agent: "CSS patterns loaded"
    Agent->>RefFiles: "Read libraries.md"
    RefFiles-->>Agent: "Library configs loaded"
    Agent->>Templates: "Read mermaid-flowchart.html"
    Templates-->>Agent: "Template structure loaded"
    Agent->>Agent: "Structure → Style → Deliver phases"
    Agent->>User: "HTML generated → ~/.agent/diagrams/"
```

**Loading Phases**

The skill loading follows a two-phase process:

**Phase 1: Startup Discovery**
1. Agent scans `~/.pi/agent/skills/` for directories containing `SKILL.md`
2. Agent reads YAML frontmatter from [SKILL.md:1-9]() to extract metadata:
   - `name: visual-explainer` (skill identifier)
   - `description: ...` (activation conditions: keywords like "diagram", "architecture", "flowchart")
   - `compatibility: ...` (browser requirement)
3. Agent loads workflow definition from [SKILL.md:11-226]() into context
4. Skill is now available for keyword-triggered activation

**Phase 2: Execution-Time Reading**
1. User invokes via slash command or keyword trigger
2. Agent executes [SKILL.md:19-38]() (Think phase) to choose aesthetic direction
3. Agent reads [SKILL.md:42-46]() to determine which reference files to consult
4. Agent reads specific files:
   - [references/css-patterns.md]() for layout patterns
   - [references/libraries.md]() for CDN imports and theming
   - [references/responsive-nav.md]() if page has 4+ sections
   - One of [templates/architecture.html](), [templates/mermaid-flowchart.html](), [templates/data-table.html]()
5. Agent applies [SKILL.md:95-121]() (Style phase) and [SKILL.md:123-131]() (Deliver phase)

This two-phase approach allows the skill to dynamically incorporate updates to reference files and templates without requiring agent restart.

**Sources:** [SKILL.md:1-9](), [SKILL.md:17-131](), [README.md:86-101]()

## Verification of Installation

### Verify Skill Loading

After restarting your agent, confirm the skill loaded successfully:

**Method 1: Check for keyword awareness**
```
You: "Can you generate diagrams?"
Agent: "Yes, I can generate HTML diagrams using the visual-explainer skill..."
```

**Method 2: Check for slash command availability**
```
You: "/diff-review"
Agent: [Executes diff-review workflow]
```

If the agent doesn't recognize the skill, verify:
1. `SKILL.md` exists at `~/.pi/agent/skills/visual-explainer/SKILL.md`
2. File has valid YAML frontmatter in [SKILL.md:1-9]()
3. Agent was restarted after cloning

### Verify Prompt Templates

Confirm slash commands are registered:

```bash
ls ~/.pi/agent/prompts/generate-web-diagram.md
ls ~/.pi/agent/prompts/diff-review.md
ls ~/.pi/agent/prompts/plan-review.md
ls ~/.pi/agent/prompts/project-recap.md
ls ~/.pi/agent/prompts/fact-check.md
```

All five files should exist. If missing, re-run the copy command from installation step 2.

### Test Generation

Generate a simple diagram to verify the complete workflow:

```
You: "Generate a diagram showing a simple HTTP request/response flow"
Agent: [Generates HTML file and opens browser]
```

Expected outcome:
1. Agent generates HTML file at `~/.agent/diagrams/http-flow.html` (or similar name)
2. Browser opens automatically (via [SKILL.md:126-128]())
3. HTML page displays with proper styling, fonts, and theme switching

If the browser doesn't open:
- **macOS**: Verify `open` command exists: `which open`
- **Linux**: Verify `xdg-open` command exists: `which xdg-open`

If fonts don't load, check browser console for CDN connectivity issues (Google Fonts requires internet connection on first load).

**Sources:** [README.md:52-54](), [SKILL.md:123-131]()

## Output Directory Structure

```mermaid
graph LR
    subgraph "User Home Directory"
        AgentDir["~/.agent/"]
        
        subgraph "diagrams/"
            GeneratedFiles["modem-architecture.html<br/>pipeline-flow.html<br/>schema-overview.html<br/>diff-review-2024-01-15.html<br/>..."]
        end
        
        AgentDir --> diagrams
    end
    
    subgraph "Generated HTML Characteristics"
        SelfContained["Self-contained<br/>(no external assets except CDN)"]
        Themes["Light/dark theme support<br/>via prefers-color-scheme"]
        Interactive["Interactive Mermaid diagrams<br/>with zoom controls"]
        Fonts["Google Fonts embedded<br/>via link tags"]
        Optional["Optional base64 images<br/>from surf-cli"]
    end
    
    GeneratedFiles --> SelfContained
    GeneratedFiles --> Themes
    GeneratedFiles --> Interactive
    GeneratedFiles --> Fonts
    GeneratedFiles --> Optional
```

The output directory `~/.agent/diagrams/` is created automatically on first use by the agent. Files in this directory persist across sessions and accumulate over time. The workflow at [SKILL.md:123-124]() specifies this location and naming convention.

**File Naming Convention:**
- Descriptive names based on content: `modem-architecture.html`, `pipeline-flow.html`
- Diff reviews may include date stamps: `diff-review-2024-01-15.html`
- No spaces in filenames (hyphens instead)
- Always `.html` extension

**File Characteristics:**
- **Self-contained**: All CSS and fonts embedded or loaded via CDN (no local dependencies)
- **Portable**: Can be moved, emailed, or hosted without additional files
- **Version-control friendly**: Plain HTML text files (though large due to embedded styling)

Users can customize the output directory by editing [SKILL.md:123-124]() to use a different path.

**Sources:** [SKILL.md:123-131](), [README.md:54-54]()

## Optional: surf-cli Integration

The visual-explainer skill optionally integrates with [surf-cli](https://github.com/nicobailon/surf-cli) for AI-generated illustrations. This component is entirely optional—the skill works without it and degrades gracefully if not present.

### Installation of surf-cli

Follow the [surf-cli installation instructions](https://github.com/nicobailon/surf-cli) to install the tool. The visual-explainer skill detects availability by running:

```bash
which surf
```

If `surf` is in the PATH, the agent will optionally generate images during the [SKILL.md:123-131]() (Deliver phase).

### How surf-cli is Used

When surf-cli is available, the workflow at [SKILL.md:71-84]() describes the image generation process:

1. Agent generates descriptive prompt matching page aesthetic
2. Agent runs: `surf gemini "prompt" --generate-image /tmp/ve-img.png --aspect-ratio 16:9`
3. Agent base64-encodes the image: `base64 -i /tmp/ve-img.png` (macOS) or `base64 -w 0 /tmp/ve-img.png` (Linux)
4. Agent embeds as data URI: `<img src="data:image/png;base64,..." alt="...">`
5. Agent deletes temporary file: `rm /tmp/ve-img.png`

**Use Cases for AI Images:**
- Hero banners establishing visual tone at top of page
- Conceptual illustrations for abstract systems (physical infrastructure, user journeys)
- Educational diagrams benefiting from photorealistic or artistic rendering
- Decorative accents reinforcing the aesthetic direction

**When images are skipped:**
- surf-cli not installed (graceful degradation)
- Content better suited to Mermaid or CSS (flowcharts, tables, schemas)
- Data-heavy pages where images would distract
- Pages generated with "terminal" or "data-dense" aesthetics

The integration is documented at [SKILL.md:71-93]().

**Sources:** [README.md:50-50](), [SKILL.md:71-93]()

## Configuration and Customization

The visual-explainer skill is designed for direct file editing rather than configuration files. All customization happens by editing the skill source files in place.

### Customizing Output Directory

Edit [SKILL.md:123-124]() to change the output path:

```markdown
**Output location:** Write to `~/custom/path/diagrams/`. Use a descriptive filename...
```

After editing, the agent will use the new path on next invocation (no restart required for changes to `SKILL.md` during execution).

### Customizing Browser Command

Edit [SKILL.md:126-128]() to change browser opening behavior:

```markdown
**Open in browser:**
- macOS: `open ~/.agent/diagrams/filename.html`
- Linux: `firefox ~/.agent/diagrams/filename.html`  # Use specific browser
```

### Adding Custom CSS Patterns

Add new layout patterns to [references/css-patterns.md](). The agent reads this file before each generation per [SKILL.md:47-47](), so new patterns become available immediately.

### Adding Custom Diagram Types

Edit [SKILL.md:132-191]() to add new diagram type guidance. For example, to add "API documentation" as a diagram type:

```markdown
### API Documentation
Use data-table.html template with three-column layout: endpoint, method, description.
Status badges for each endpoint (operational, deprecated, planned).
```

### Modifying Templates

The three template files ([templates/architecture.html](), [templates/mermaid-flowchart.html](), [templates/data-table.html]()) serve as reference examples. Editing these files changes what the agent sees when it reads them per [SKILL.md:43-46](). The agent doesn't copy templates verbatim—it adapts patterns from them.

**Sources:** [SKILL.md:123-128](), [SKILL.md:42-49](), [README.md:104-105]()

## Updating the Skill

To update the visual-explainer skill to a newer version:

```bash
cd ~/.pi/agent/skills/visual-explainer
git pull origin main
```

If prompt templates have changed, re-copy them:

```bash
cp ~/.pi/agent/skills/visual-explainer/prompts/*.md ~/.pi/agent/prompts/
```

Then restart the agent to reload the updated [SKILL.md](). Changes to reference files ([references/]()) and templates ([templates/]()) take effect immediately without restart since the agent reads them dynamically during generation.

**Sources:** [README.md:104-105]()

## Platform-Specific Notes

### macOS Specifics

- Browser opening uses `open` command ([SKILL.md:126]())
- Base64 encoding uses `base64 -i <file>` syntax ([SKILL.md:77]())
- No additional dependencies required

### Linux Specifics  

- Browser opening uses `xdg-open` command ([SKILL.md:128]())
- Base64 encoding uses `base64 -w 0 <file>` syntax (no line wrapping) ([SKILL.md:79]())
- May need to install `xdg-utils` package if `xdg-open` is missing

### Windows Considerations

The skill is not explicitly designed for Windows. Potential issues:

- No browser opening command specified in [SKILL.md:126-128]() (would need `start` command)
- Path conventions use forward slashes (`~/.agent/diagrams/`)
- Base64 command syntax differs

Windows users can adapt the skill by editing [SKILL.md]() to use Windows-compatible commands, or use WSL (Windows Subsystem for Linux) for full compatibility.

**Sources:** [SKILL.md:126-128](), [SKILL.md:77-79]()

## Troubleshooting Installation

### Skill Not Detected by Agent

**Symptom:** Agent doesn't respond to diagram keywords or `/diff-review` commands

**Checks:**
1. Verify `SKILL.md` exists: `ls ~/.pi/agent/skills/visual-explainer/SKILL.md`
2. Verify YAML frontmatter is valid (lines 1-9 must be between `---` markers)
3. Restart agent after installation
4. Check agent's skill directory path matches platform convention

### Slash Commands Not Available

**Symptom:** `/diff-review` shows "unknown command"

**Checks:**
1. Verify prompt templates copied: `ls ~/.pi/agent/prompts/*.md`
2. Check template files have `.md` extension
3. Restart agent after copying templates
4. Check agent's prompts directory path

### HTML File Opens But Looks Broken

**Symptom:** Page opens but fonts don't load, or styling is missing

**Checks:**
1. Check browser console for CDN errors (Google Fonts requires internet)
2. Verify generated HTML has `<style>` block with CSS custom properties
3. Check if browser has "prefers-color-scheme" support (required for theme switching)
4. Try a different browser (Chrome, Firefox, Safari all supported)

### surf-cli Images Not Generated

**Symptom:** Pages generate without images even though surf-cli is installed

**This is normal behavior.** The skill only generates images when:
- surf-cli is available (`which surf` succeeds)
- Content benefits from illustration (hero banners, conceptual diagrams)
- Aesthetic direction supports images (not "terminal" or "data-dense")

Verify surf-cli is in PATH: `which surf` should return a path. If not, reinstall surf-cli or add it to PATH.

**Sources:** [README.md:29-50](), [SKILL.md:71-93]()

---

