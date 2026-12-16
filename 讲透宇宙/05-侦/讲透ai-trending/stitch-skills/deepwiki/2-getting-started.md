<!-- source: DeepWiki mcp.deepwiki.com · repo google-labs-code/stitch-skills · page 2 Getting Started · fetched 2026-12-01 -->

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

