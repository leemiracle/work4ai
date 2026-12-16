<!-- source: DeepWiki mcp.deepwiki.com · repo diet103/claude-code-infrastructure-showcase · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to the Claude Code Infrastructure showcase repository. It explains what the repository contains, how components are organized, and the core architectural patterns that enable auto-activating skills and scalable Claude Code workflows.

This page covers the conceptual architecture and repository organization. For implementation details of specific components, see:
- Auto-activation mechanisms: [Auto-Activation Pipeline](#2.1)
- Hook system details: [Hooks System](#3)
- Skill structure: [Skills System](#4)
- Integration workflow: [Integration Guide](#7)

---

## What This Repository Is

The Claude Code Infrastructure showcase is a **reference library** of production-tested patterns and components, not a working application. It contains configurations, scripts, and documentation files extracted from 6 months of managing a real TypeScript microservices project.

**Key characteristics:**

| Attribute | Description |
|-----------|-------------|
| **Type** | Reference library, not executable application |
| **Origin** | Real production codebase with 6 microservices, 50,000+ lines of TypeScript |
| **Time to Build** | 6 months of iteration and refinement |
| **Time to Integrate** | 15-30 minutes for basic setup |
| **Primary Innovation** | Automatic skill activation via hook-based event system |
| **License** | MIT (free for commercial and personal use) |

**What to expect:**
- Configuration files with example patterns (adapt to your project structure)
- Shell scripts and TypeScript utilities (may require path customization)
- Markdown documentation files (skills, agents, commands)
- Example domain: generic blog system (Post, Comment, User entities)

**What NOT to expect:**
- A runnable application
- Database schemas or migrations
- Frontend UI code
- Backend API implementations

Sources: [README.md:1-23]()

---

## Repository Structure

The repository follows a strict organizational pattern where all Claude Code components live under `.claude/` and development artifacts live under `dev/`.

### Directory Layout Diagram

```mermaid
graph TD
    root["."]
    
    claude[".claude/"]
    skills[".claude/skills/"]
    hooks[".claude/hooks/"]
    agents[".claude/agents/"]
    commands[".claude/commands/"]
    
    skill1["backend-dev-guidelines/"]
    skill2["frontend-dev-guidelines/"]
    skill3["skill-developer/"]
    skill4["route-tester/"]
    skill5["error-tracking/"]
    skillrules["skill-rules.json"]
    
    hook1["skill-activation-prompt.sh"]
    hook1ts["skill-activation-prompt.ts"]
    hook2["post-tool-use-tracker.sh"]
    hook3["tsc-check.sh"]
    hook4["trigger-build-resolver.sh"]
    hooksettings["settings.json"]
    
    agent1["auto-error-resolver.md"]
    agent2["code-architecture-reviewer.md"]
    agent3["auth-route-tester.md"]
    
    cmd1["dev-docs.md"]
    cmd2["dev-docs-update.md"]
    
    dev["dev/"]
    devactive["dev/active/"]
    devexample["public-infrastructure-repo/"]
    
    root --> claude
    root --> dev
    root --> readme["README.md"]
    root --> integration["CLAUDE_INTEGRATION_GUIDE.md"]
    
    claude --> skills
    claude --> hooks
    claude --> agents
    claude --> commands
    
    skills --> skill1
    skills --> skill2
    skills --> skill3
    skills --> skill4
    skills --> skill5
    skills --> skillrules
    
    hooks --> hook1
    hooks --> hook1ts
    hooks --> hook2
    hooks --> hook3
    hooks --> hook4
    hooks --> hooksettings
    
    agents --> agent1
    agents --> agent2
    agents --> agent3
    
    commands --> cmd1
    commands --> cmd2
    
    dev --> devactive
    devactive --> devexample
```

### Component Counts

| Directory | Count | Description |
|-----------|-------|-------------|
| `.claude/skills/` | 5 skills | Modular knowledge sets with progressive disclosure |
| `.claude/hooks/` | 6 hooks | Event-driven automation scripts (2 essential, 4 optional) |
| `.claude/agents/` | 10 agents | Standalone specialized personas |
| `.claude/commands/` | 3 commands | User-invoked slash commands |
| `dev/active/` | Variable | Task-specific documentation (dev docs pattern) |

Sources: [README.md:110-138](), [README.md:144-199]()

---

## Component Type Architecture

The repository contains four distinct component types, each serving a different purpose in the Claude Code workflow.

### Component Types and Characteristics

```mermaid
graph TB
    subgraph Skills["Skills (5 total)"]
        skills_purpose["Progressive disclosure knowledge"]
        skills_structure["Main SKILL.md < 500 lines<br/>Resource files < 500 lines each"]
        skills_activation["Auto-activated via hooks"]
        skills_examples["backend-dev-guidelines<br/>frontend-dev-guidelines<br/>skill-developer<br/>route-tester<br/>error-tracking"]
    end
    
    subgraph Hooks["Hooks (6 total)"]
        hooks_purpose["Event-driven automation"]
        hooks_events["UserPromptSubmit<br/>PostToolUse<br/>Stop"]
        hooks_split["2 Essential<br/>4 Optional"]
        hooks_examples["skill-activation-prompt.sh/.ts<br/>post-tool-use-tracker.sh<br/>tsc-check.sh<br/>trigger-build-resolver.sh"]
    end
    
    subgraph Agents["Agents (10 total)"]
        agents_purpose["Standalone specialized tasks"]
        agents_independence["No hook system required"]
        agents_usage["Copy and invoke directly"]
        agents_examples["auto-error-resolver<br/>code-architecture-reviewer<br/>auth-route-tester"]
    end
    
    subgraph Commands["Commands (3 total)"]
        commands_purpose["User-invoked documentation"]
        commands_syntax["Slash command format"]
        commands_pattern["Dev docs pattern"]
        commands_examples["/dev-docs<br/>/dev-docs-update<br/>/route-research-for-testing"]
    end
    
    hooks_examples -.->|"suggests"| skills_examples
    hooks_examples -.->|"may invoke"| agents_examples
    skills_structure -.->|"loaded by"| hooks_examples
```

### Component Characteristics Table

| Component Type | Essential? | Requires Customization? | Activation Method | Dependencies |
|---------------|-----------|------------------------|-------------------|-------------|
| **Skills** | One skill recommended | Moderate (path patterns) | Auto via hooks or manual | Hook system |
| **Essential Hooks** | YES (2 files) | None | Claude Code events | TypeScript runtime |
| **Optional Hooks** | NO | Heavy (monorepo-specific) | Claude Code events | Project structure knowledge |
| **Agents** | NO | None | User invocation | None |
| **Commands** | NO | None | User `/command` | None |

Sources: [README.md:144-199](), [README.md:158-171]()

---

## Core Innovations

The repository introduces three breakthrough patterns that address common Claude Code pain points.

### 1. Auto-Activation System

**Problem Solved:** Skills don't activate automatically; users must remember to invoke them manually.

**Solution:** Hook-based event system that analyzes prompts and file changes, then suggests relevant skills automatically.

**Key Files:**
- `.claude/hooks/skill-activation-prompt.sh` - Shell wrapper
- `.claude/hooks/skill-activation-prompt.ts` - TypeScript analysis logic
- `.claude/hooks/post-tool-use-tracker.sh` - File change tracker
- `.claude/skills/skill-rules.json` - Pattern matching configuration

**Mechanism:**
1. `UserPromptSubmit` event → `skill-activation-prompt.ts` analyzes prompt + file context
2. `PostToolUse` event → `post-tool-use-tracker.sh` caches file paths
3. Pattern matching against `skill-rules.json` triggers skill suggestions
4. Skills load into context automatically

Sources: [README.md:70-81](), [README.md:204-213]()

### 2. Progressive Disclosure (500-Line Rule)

**Problem Solved:** Large skills exceed context limits, causing truncation and degraded performance.

**Solution:** Modular skill structure with main overview file and separate resource files.

**Pattern:**
```
skill-name/
  SKILL.md                  # <500 lines, overview + navigation
  resources/
    topic-1.md              # <500 lines, deep dive
    topic-2.md              # <500 lines, deep dive
    topic-3.md              # <500 lines, deep dive
```

**Example:** `backend-dev-guidelines/SKILL.md` is 304 lines with 12 resource files covering architecture, async patterns, database usage, middleware, configuration, monitoring, etc.

**Benefits:**
- Main file fits comfortably in context
- Resource files loaded only when needed
- Incremental knowledge delivery
- Scales to large codebases

Sources: [README.md:93-107](), [README.md:214-224]()

### 3. Dev Docs Pattern

**Problem Solved:** Context resets lose project knowledge and recent decisions.

**Solution:** Three-file structure persisted in filesystem that survives conversation resets.

**File Structure:**
- `[task-name]-plan.md` - Strategic plan (why and what)
- `[task-name]-context.md` - Key decisions and file locations (how and where)
- `[task-name]-tasks.md` - Checklist format (concrete steps)

**Commands:**
- `/dev-docs` - Generate initial structure
- `/dev-docs-update` - Update before context reset

**Location:** `dev/active/[task-name]/`

**Example:** The repository itself uses this pattern in `dev/active/public-infrastructure-repo/` for documenting the showcase project.

Sources: [README.md:226-235](), [README.md:135-138]()

---

## Integration Time Investment

The repository emphasizes phased adoption to minimize integration overhead.

### Time Breakdown

| Phase | Duration | Components | Essential? |
|-------|----------|-----------|-----------|
| **Phase 1: Essential Hooks** | 15 min | 2 hook files + settings.json | YES |
| **Phase 2: First Skill** | 10 min | 1 skill directory + skill-rules.json | YES |
| **Phase 3: Validation** | 5 min | Test file activation + prompt activation | YES |
| **Phase 4: Optional** | Variable | Additional skills, agents, commands | NO |

**Total for basic functionality:** 30 minutes

**Recommended first integrations:**
- If backend developer → `backend-dev-guidelines` skill
- If frontend developer → `frontend-dev-guidelines` skill
- If creating skills → `skill-developer` skill

Sources: [README.md:20-22](), [README.md:264-289]()

---

## Configuration Files

Two JSON files control the auto-activation system behavior.

### skill-rules.json

**Location:** `.claude/skills/skill-rules.json`

**Purpose:** Defines patterns that trigger skill activation based on file paths, keywords, and context.

**Structure:**
```
{
  "skills": [
    {
      "name": "skill-name",
      "pathPatterns": ["glob/pattern/**/*.ts"],
      "keywords": ["keyword1", "keyword2"],
      "description": "When to use this skill"
    }
  ]
}
```

### settings.json

**Location:** `.claude/hooks/settings.json` (example only)

**Purpose:** Maps Claude Code events to hook scripts.

**Event Types:**
- `UserPromptSubmit` → Essential for skill activation
- `PostToolUse` → Essential for file tracking
- `Stop` → Optional for validation hooks

**Warning:** The included `settings.json` contains monorepo-specific examples. Extract only the essential hook mappings and customize Stop hooks for your project structure.

Sources: [README.md:119-120](), [README.md:238-250]()

---

## Important Limitations

Understanding what will NOT work as-is prevents integration frustration.

### settings.json Limitations

**Issue:** The included `settings.json` references specific monorepo structure.

**Examples of non-portable configuration:**
- Service names: `blog-api`, `comment-service`, etc. (example domain)
- Directory structures: assumes monorepo workspace layout
- MCP servers: may not exist in your environment

**Solution:** Extract only `UserPromptSubmit` and `PostToolUse` mappings. Customize or skip Stop hooks unless you have a monorepo.

### Blog Domain Examples

**Issue:** Skills use generic blog entities (Post, Comment, User) as teaching examples.

**Reality:** These are illustration patterns, not requirements.

**Solution:** 
- Understand the architectural pattern (e.g., Repository pattern)
- Adapt to your domain (e.g., Product, Order, Customer)
- Replace framework-specific code if needed (Express → NestJS, React → Vue)

### Hook Directory Structures

**Issue:** Hooks like `tsc-check.sh` and `trigger-build-resolver.sh` expect specific directory layouts.

**Examples:**
- `tsc-check.sh` looks for service directories by name
- `trigger-build-resolver.sh` checks 10 hardcoded service paths

**Solution:** See [Integration Guide](#7) for path customization strategies.

Sources: [README.md:238-261]()

---

## Cross-Component Workflows

Components work together to create automated development workflows.

### Error Detection and Resolution Flow

```mermaid
sequenceDiagram
    participant Developer
    participant Claude
    participant PostToolUse["post-tool-use-tracker.sh"]
    participant Cache[".claude/tsc-cache/"]
    participant TscCheck["tsc-check.sh"]
    participant BuildResolver["trigger-build-resolver.sh"]
    participant AutoError["auto-error-resolver agent"]
    
    Developer->>Claude: "Edit TypeScript file"
    Claude->>PostToolUse: "PostToolUse event"
    PostToolUse->>PostToolUse: "Detect repository<br/>Get tsc command"
    PostToolUse->>Cache: "Write file path<br/>Write tsc command"
    
    Developer->>Claude: "Click Stop button"
    Claude->>TscCheck: "Stop event"
    TscCheck->>Cache: "Read tsc command"
    TscCheck->>TscCheck: "Run npx tsc --noEmit"
    
    alt TypeScript errors found
        TscCheck->>Cache: "Write error output"
        TscCheck->>Claude: "Block Stop event<br/>Show errors"
        Claude->>BuildResolver: "Continue Stop event"
        BuildResolver->>BuildResolver: "Check git status<br/>Detect changed services"
        BuildResolver->>AutoError: "Invoke agent"
        AutoError->>Cache: "Read errors"
        AutoError->>Claude: "Fix errors with MultiEdit"
    else No errors
        TscCheck->>Claude: "Allow Stop event"
    end
```

Sources: [README.md:158-171](), [README.md:175-189]()

### Skill Activation Flow

```mermaid
sequenceDiagram
    participant Developer
    participant Claude
    participant SkillPrompt["skill-activation-prompt.ts"]
    participant SkillRules["skill-rules.json"]
    participant Skill["backend-dev-guidelines/"]
    
    Developer->>Claude: "How should I structure my API endpoint?"
    Claude->>SkillPrompt: "UserPromptSubmit event"
    SkillPrompt->>SkillPrompt: "Parse prompt text<br/>Check file context"
    SkillPrompt->>SkillRules: "Match keyword patterns"
    SkillRules-->>SkillPrompt: "Match: 'API endpoint' keyword"
    SkillPrompt->>Claude: "Suggest backend-dev-guidelines"
    Claude->>Developer: "I can help with backend-dev-guidelines"
    Developer->>Claude: "Accept suggestion"
    Claude->>Skill: "Load SKILL.md"
    Skill-->>Claude: "304 lines + navigation to resources"
    Claude->>Developer: "Provide guidance with context"
```

Sources: [README.md:70-81](), [README.md:204-213]()

---

## Next Steps

To begin integration:

1. **Read the Integration Guide** - [Integration Guide](#7) provides step-by-step phased setup
2. **Understand Auto-Activation** - [Auto-Activation Pipeline](#2.1) explains the core mechanism
3. **Choose First Skill** - [Skills System](#4) catalogs available skills by domain
4. **Set Up Essential Hooks** - [Essential Hooks](#3.1) documents the two required hooks

For specific component types:
- Hooks implementation details: [Hooks System](#3)
- Skill structure and resources: [Skills System](#4)
- Standalone agent usage: [Agents System](#5)
- Slash command documentation: [Commands System](#6)

Sources: [README.md:352-361](), [README.md:292-306]()

---

