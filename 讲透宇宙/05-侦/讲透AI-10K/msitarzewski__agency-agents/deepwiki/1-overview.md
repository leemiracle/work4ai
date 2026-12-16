<!-- source: DeepWiki mcp.deepwiki.com · repo msitarzewski/agency-agents · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [engineering/engineering-codebase-onboarding-engineer.md](engineering/engineering-codebase-onboarding-engineer.md)
- [product/product-manager.md](product/product-manager.md)
- [specialized/specialized-workflow-architect.md](specialized/specialized-workflow-architect.md)

</details>



The Agency is a single-source-of-truth repository containing 150+ specialized AI agent definitions organized into 13+ professional divisions. Each agent is a self-contained personality and workflow specification designed to be deployed across 11 AI agent platforms through an automated conversion and installation pipeline.

This wiki documents the repository structure, agent catalog, conversion systems, and contribution workflows. For installation instructions, see [Getting Started](). For details on specific agents, see [Agent Catalog](). For technical pipeline details, see [Technical Reference]().

## What Problem Does This Solve?

AI agent platforms use incompatible formats for agent definitions. Writing agents for Claude Code, Copilot, Cursor, Aider, and other tools requires maintaining separate copies in different formats. The Agency solves this by:

1.  **Single source of truth**: Agents are written once in Markdown + YAML frontmatter [CONTRIBUTING.md:88-152]().
2.  **Automated conversion**: `scripts/convert.sh` transforms agents into platform-specific formats [README.md:52-54]().
3.  **Easy deployment**: `scripts/install.sh` deploys converted agents to detected platforms [README.md:29-31]().
4.  **Quality gates**: `scripts/lint-agents.sh` validates agent structure before conversion [CONTRIBUTING.md:244-250]().

**Sources**: [README.md:1-71](), [CONTRIBUTING.md:1-12]()

## Repository Structure

The Agency follows a domain-driven directory structure where each professional division contains its specialized agent definitions.

### Directory Layout

```
agency-agents/
├── engineering/              # 29 agents: Backend, Frontend, DevOps, Security, etc.
├── design/                   # 8 agents: UI Designer, UX Researcher, Brand Guardian, etc.
├── marketing/                # 30 agents: TikTok, Douyin, SEO, Content Creator, etc.
├── sales/                    # 8 agents: Outbound, Discovery, Deal Strategist, etc.
├── game-development/         # 20 agents: Unity, Unreal, Godot, Blender, Roblox, etc.
├── product/                  # 5 agents: Product Manager, Trend Researcher, etc.
├── project-management/       # 6 agents: Senior PM, Jira Workflow Steward, etc.
├── testing/                  # 8 agents: Evidence Collector, Reality Checker, etc.
├── support/                  # 6 agents: Analytics Reporter, Finance Tracker, etc.
├── spatial-computing/        # 6 agents: XR Interface Architect, visionOS Engineer, etc.
├── paid-media/               # 7 agents: PPC Strategist, Tracking Specialist, etc.
├── specialized/              # 40+ agents: ZK Steward, Identity Graph, MCP Builder, etc.
├── finance/                  # 5 agents: Bookkeeper, FP&A Analyst, Tax Strategist, etc.
├── academic/                 # 5 agents: Historian, Psychologist, Geographer, etc.
├── scripts/                  # Automation tooling
│   ├── convert.sh           # Transform agents into platform-specific formats
│   ├── install.sh           # Deploy agents to detected platforms
│   └── lint-agents.sh       # Validate agent structure and quality
├── integrations/            # Generated platform-specific outputs (not in git)
└── examples/                # Real-world usage examples
```

**Sources**: [README.md:77-270](), [CONTRIBUTING.md:34-46]()

### Agent File Structure

Every agent is a Markdown file with YAML frontmatter following this structure:

| Section | Purpose | Required |
|---------|---------|----------|
| **Frontmatter** | YAML metadata: `name`, `description`, `color`, `emoji`, `vibe` | Yes |
| **Identity & Memory** | Role, personality, memory, experience | Yes |
| **Core Mission** | Primary responsibilities and deliverables | Yes |
| **Critical Rules** | Domain-specific constraints and boundaries | Yes |
| **Technical Deliverables** | Code samples, templates, frameworks | Yes |
| **Workflow Process** | Step-by-step methodology | Yes |
| **Communication Style** | Tone, voice, example phrases | Recommended |
| **Learning & Memory** | Pattern recognition and improvement | Recommended |
| **Success Metrics** | Measurable outcomes | Recommended |

**Sources**: [CONTRIBUTING.md:82-152](), [engineering/engineering-codebase-onboarding-engineer.md:1-7]()

## Core Systems Architecture

**Diagram: Repository Systems and Data Flow**

```mermaid
graph TD
    subgraph "Source: Agent Definitions"
        ENG["engineering/"]
        DESIGN["design/"]
        MARKETING["marketing/"]
        SALES["sales/"]
        GAMEDEV["game-development/"]
        PRODUCT["product/"]
        PM["project-management/"]
        TESTING["testing/"]
        SUPPORT["support/"]
        SPATIAL["spatial-computing/"]
        PAIDMEDIA["paid-media/"]
        SPECIALIZED["specialized/"]
        FINANCE["finance/"]
        ACADEMIC["academic/"]
    end
    
    subgraph "Quality Gates"
        LINT["scripts/lint-agents.sh"]
    end
    
    subgraph "Transformation"
        CONVERT["scripts/convert.sh"]
    end
    
    subgraph "Deployment"
        INSTALL["scripts/install.sh"]
    end
    
    subgraph "Output: integrations/"
        CLAUDE["integrations/claude-code/"]
        COPILOT["integrations/copilot/"]
        ANTIGRAV["integrations/antigravity/"]
        GEMINI["integrations/gemini-cli/"]
        OPENCODE["integrations/opencode/"]
        CURSOR["integrations/cursor/"]
        AIDER["integrations/aider/"]
        WINDSURF["integrations/windsurf/"]
        OPENCLAW["integrations/openclaw/"]
        QWEN["integrations/qwen/"]
        KIMI["integrations/kimi/"]
    end
    
    ENG --> LINT
    DESIGN --> LINT
    MARKETING --> LINT
    SALES --> LINT
    GAMEDEV --> LINT
    PRODUCT --> LINT
    PM --> LINT
    TESTING --> LINT
    SUPPORT --> LINT
    SPATIAL --> LINT
    PAIDMEDIA --> LINT
    SPECIALIZED --> LINT
    FINANCE --> LINT
    ACADEMIC --> LINT
    
    LINT --> CONVERT
    
    CONVERT --> CLAUDE
    CONVERT --> COPILOT
    CONVERT --> ANTIGRAV
    CONVERT --> GEMINI
    CONVERT --> OPENCODE
    CONVERT --> CURSOR
    CONVERT --> AIDER
    CONVERT --> WINDSURF
    CONVERT --> OPENCLAW
    CONVERT --> QWEN
    CONVERT --> KIMI
    
    CLAUDE --> INSTALL
    COPILOT --> INSTALL
    ANTIGRAV --> INSTALL
    GEMINI --> INSTALL
    OPENCODE --> INSTALL
    CURSOR --> INSTALL
    AIDER --> INSTALL
    WINDSURF --> INSTALL
    OPENCLAW --> INSTALL
    QWEN --> INSTALL
    KIMI --> INSTALL
```

**Sources**: [README.md:25-69](), [CONTRIBUTING.md:153-175]()

### Agent Definition System

Agent source files are stored in division-specific directories. Each agent is a `.md` file with two semantic groupings that map to OpenClaw's workspace format and help other tools parse the agent:

| Grouping | Sections | Maps To |
|----------|----------|---------|
| **Persona** | Identity & Memory, Communication Style, Critical Rules | `SOUL.md` + `IDENTITY.md` |
| **Operations** | Core Mission, Technical Deliverables, Workflow, Metrics | `AGENTS.md` |

**Sources**: [CONTRIBUTING.md:154-170]()

### Conversion Pipeline

The `scripts/convert.sh` script transforms agent definitions into tool-specific formats using four primary strategies:

**Diagram: Conversion Strategies and Output Formats**

```mermaid
graph LR
    subgraph "Input"
        MD["Agent .md files<br/>(Markdown + YAML)"]
    end
    
    subgraph "Conversion Strategies"
        S1["Identity Copy:<br/>No transformation"]
        S2["Prefix/Namespace:<br/>Add agency- prefix"]
        S3["Semantic Split:<br/>Persona vs Operations"]
        S4["Consolidation:<br/>All agents → 1 file"]
    end
    
    subgraph "Output Formats"
        F1[".md files<br/>claude-code/<br/>copilot/<br/>opencode/"]
        F2["agency-*.md<br/>antigravity/"]
        F3["SKILL.md + manifest<br/>gemini-cli/"]
        F4["SOUL.md + AGENTS.md<br/>+ IDENTITY.md<br/>openclaw/"]
        F5["CONVENTIONS.md<br/>aider/"]
        F6[".windsurfrules<br/>windsurf/"]
        F7[".mdc files<br/>cursor/rules/"]
        F8["SubAgent .md<br/>qwen/agents/"]
        F9["YAML files<br/>kimi/"]
    end
    
    MD --> S1
    MD --> S2
    MD --> S3
    MD --> S4
    
    S1 --> F1
    S2 --> F2
    S2 --> F3
    S3 --> F4
    S4 --> F5
    S4 --> F6
    S1 --> F7
    S1 --> F8
    MD --> F9
```

**Sources**: [README.md:50-71](), [CONTRIBUTING.md:171-175]()

### Installation System

The `scripts/install.sh` script deploys converted agents to detected platforms using two installation scopes:

| Scope | Tools | Behavior |
|-------|-------|----------|
| **User-Global** | Claude Code, Copilot, Antigravity, Gemini CLI, OpenClaw, Kimi | Agents available across all projects for that user |
| **Project-Local** | OpenCode, Cursor, Aider, Windsurf, Qwen | Agents versioned with specific project codebase |

**Sources**: [README.md:25-69]()

## Agent Taxonomy

The Agency implements a tiered organizational taxonomy to enable assemblable multi-disciplinary teams.

| Division | Agent Count | Key Specializations |
|----------|-------------|---------------------|
| **Engineering** | 29 | Backend Architect, Frontend Developer, AI Engineer, DevOps Automator, Security Engineer, SRE, Database Optimizer, Codebase Onboarding Engineer [engineering/engineering-codebase-onboarding-engineer.md:1-11](). |
| **Design** | 8 | UI Designer, UX Researcher, Brand Guardian, Whimsy Injector. |
| **Marketing** | 30 | Growth Hacker, TikTok Strategist, Douyin Strategist, SEO Specialist, Book Co-Author. |
| **Sales** | 8 | Outbound Strategist, Discovery Coach, Deal Strategist, Sales Engineer. |
| **Game Dev** | 20 | Game Designer, Unity Architect, Unreal Systems Engineer, Godot Gameplay Scripter. |
| **Product** | 5 | Product Manager [product/product-manager.md:1-10](), Trend Researcher, Feedback Synthesizer. |
| **Specialized** | 40+ | ZK Steward, MCP Builder, Workflow Architect [specialized/specialized-workflow-architect.md:1-9](), Identity Graph Operator. |

**Sources**: [README.md:77-270](), [CONTRIBUTING.md:34-46]()

## Design Philosophy

The Agency follows five core design principles for all agents:

1.  **🎭 Strong Personality**: Distinct voice and character, not generic templates [CONTRIBUTING.md:179-182]().
2.  **📋 Clear Deliverables**: Concrete code examples, templates, and frameworks [CONTRIBUTING.md:184-187]().
3.  **✅ Success Metrics**: Measurable outcomes with specific numbers [CONTRIBUTING.md:189-192]().
4.  **🔄 Proven Workflows**: Step-by-step processes, battle-tested [CONTRIBUTING.md:194-197]().
5.  **💡 Learning Memory**: Pattern recognition and improvement over time [CONTRIBUTING.md:199-203]().

**Sources**: [CONTRIBUTING.md:177-203]()

---

