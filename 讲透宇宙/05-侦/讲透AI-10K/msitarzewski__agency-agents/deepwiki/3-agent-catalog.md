<!-- source: DeepWiki mcp.deepwiki.com · repo msitarzewski/agency-agents · page 3 Agent Catalog · fetched 2026-11-19 -->

# Agent Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [engineering/engineering-codebase-onboarding-engineer.md](engineering/engineering-codebase-onboarding-engineer.md)
- [product/product-manager.md](product/product-manager.md)
- [specialized/specialized-workflow-architect.md](specialized/specialized-workflow-architect.md)

</details>



The Agent Catalog is the comprehensive reference for all 150+ specialized AI agent definitions in The Agency repository. Each agent is a production-ready personality with domain expertise, proven workflows, and measurable deliverables. This page provides an overview of agent organization, file structure, and discovery patterns across 14 professional divisions.

For detailed information about individual agents within each division, see the division-specific pages ([Engineering Division](#3.1) through [Academic Division](#3.14)). For information about creating new agents or modifying existing ones, see [Development & Contributing](#5).

## Agent Organization in the Codebase

Agents are organized into 14 professional divisions, each stored in its own top-level directory. Each agent is defined in a single Markdown file with YAML frontmatter.

**Division-to-Directory Mapping**

```mermaid
graph TB
    subgraph "Repository Root"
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
        FINANCE["finance/"]
        ACADEMIC["academic/"]
        SPECIALIZED["specialized/"]
    end
    
    subgraph "Engineering Division Files"
        ENG --> ENG_FE["engineering-frontend-developer.md"]
        ENG --> ENG_BE["engineering-backend-architect.md"]
        ENG --> ENG_ONB["engineering-codebase-onboarding-engineer.md"]
        ENG --> ENG_MORE["... 26 more agents"]
    end
    
    subgraph "Game Development Hierarchy"
        GAMEDEV --> GAMEDEV_ROOT["game-designer.md<br/>narrative-designer.md"]
        GAMEDEV --> GAMEDEV_UNITY["unity/"]
        GAMEDEV --> GAMEDEV_UNREAL["unreal-engine/"]
        GAMEDEV --> GAMEDEV_GODOT["godot/"]
        GAMEDEV --> GAMEDEV_BLENDER["blender/"]
        GAMEDEV --> GAMEDEV_ROBLOX["roblox-studio/"]
    end
    
    subgraph "Specialized Hierarchy"
        SPECIALIZED --> SPEC_WF["specialized-workflow-architect.md"]
        SPECIALIZED --> SPEC_ZK["specialized-zk-steward.md"]
        SPECIALIZED --> SPEC_MORE["... 38+ more agents"]
    end
```

Sources: [README.md:77-324](), [CONTRIBUTING.md:34-46]()

## Agent Definition File Format

Every agent file follows a standardized structure: YAML frontmatter declaring metadata, followed by Markdown sections defining persona and operations. This format allows the `convert.sh` script to automatically split agents into tool-specific formats like OpenClaw's `SOUL.md` and `AGENTS.md`.

**Agent File Structure**

```mermaid
graph TB
    subgraph "File: engineering/engineering-codebase-onboarding-engineer.md"
        FRONT["YAML Frontmatter<br/>---<br/>name: Codebase Onboarding Engineer<br/>description: Expert developer onboarding...<br/>color: teal<br/>emoji: 🧭<br/>vibe: Gets new developers productive...<br/>---"]
        
        subgraph "Persona (Who the agent is)"
            IDENTITY["## 🧠 Your Identity & Memory"]
            COMM["## 💭 Your Communication Style"]
            RULES["## 🚨 Critical Rules You Must Follow"]
        end
        
        subgraph "Operations (What the agent does)"
            MISSION["## 🎯 Your Core Mission"]
            DELIVERABLES["## 📋 Your Technical Deliverables"]
            WORKFLOW["## 🔄 Your Workflow Process"]
            METRICS["## 🎯 Your Success Metrics"]
        end
        
        FRONT --> IDENTITY
        IDENTITY --> COMM
        COMM --> RULES
        RULES --> MISSION
        MISSION --> DELIVERABLES
        DELIVERABLES --> WORKFLOW
        WORKFLOW --> METRICS
    end
```

Sources: [CONTRIBUTING.md:84-175](), [engineering/engineering-codebase-onboarding-engineer.md:1-150]()

### Frontmatter Fields

The YAML frontmatter at the top of each agent file declares core metadata:

| Field | Required | Type | Purpose |
|-------|----------|------|---------|
| `name` | Yes | String | Agent display name (e.g., "Product Manager") |
| `description` | Yes | String | One-line specialty and focus statement |
| `color` | Yes | String | Color name or hex code for UI theming |
| `emoji` | Yes | String | Single emoji character for visual identification |
| `vibe` | Yes | String | One-line personality hook that makes agent memorable |
| `services` | No | Array | External service dependencies (name, url, tier) |

Sources: [CONTRIBUTING.md:89-99](), [product/product-manager.md:1-8]()

## Division Taxonomy

The 150+ agents are organized into 14 professional divisions:

| Division | Directory | Agent Count | Coverage |
|----------|-----------|-------------|----------|
| Engineering | `engineering/` | 29 | Backend, frontend, AI/ML, security, DevOps, SRE, embedded, incident response, codebase onboarding |
| Design | `design/` | 8 | UI, UX research, UX architecture, brand, visual storytelling, image prompt engineering |
| Marketing | `marketing/` | 30 | Growth hacking, Western social (TikTok, Reddit), Chinese ecosystem (Douyin, Xiaohongshu), SEO/AEO/GEO |
| Sales | `sales/` | 8 | Outbound strategy, pipeline analysis, sales engineering, proposal strategy, coaching |
| Game Development | `game-development/` | 20 | Cross-engine design + Unity, Unreal, Godot, Blender, Roblox specialists |
| Product | `product/` | 5 | Sprint prioritization, trend research, feedback synthesis, behavioral nudges |
| Project Management | `project-management/` | 6 | Studio production, project coordination, Jira workflows, Scrum/Kanban |
| Testing | `testing/` | 8 | Evidence collection, reality checking, performance, accessibility, security testing |
| Support | `support/` | 6 | Customer support, analytics reporting, finance tracking, legal compliance |
| Spatial Computing | `spatial-computing/` | 6 | XR interface design, VisionOS spatial engineer, terminal integration |
| Paid Media | `paid-media/` | 7 | PPC, programmatic, paid social, search query analysis, auditing |
| Specialized | `specialized/` | 40+ | Workflow architecture, automation governance, identity systems, ZK steward, MCP builder |
| Finance | `finance/` | 5 | Bookkeeper/Controller, FP&A, Financial Analyst, Investment Researcher, Tax Strategist |
| Academic | `academic/` | 5 | Historian, Psychologist, Anthropologist, Narratologist, Geographer |

Sources: [README.md:77-324](), [CONTRIBUTING.md:34-46]()

## Agent Installation and Activation

The conversion and installation pipeline transforms these Markdown definitions into tool-specific formats for 11 platforms.

**System Logic: Markdown to Tool Entity**

```mermaid
graph TD
    MD["Markdown Source<br/>(e.g. specialized-workflow-architect.md)"]
    
    subgraph "scripts/convert.sh"
        LINT["scripts/lint-agents.sh"]
        SPLIT["Section Splitter Logic"]
    end
    
    subgraph "Target Entities"
        CLAUDE["Claude Code Native<br/>(~/.claude/agents/)"]
        CURSOR["Cursor Rules<br/>(.cursor/rules/*.mdc)"]
        OPENCLAW["OpenClaw Workspace<br/>(SOUL.md / AGENTS.md)"]
        WINDSURF["Windsurf Rules<br/>(.windsurfrules)"]
        GEMINI["Gemini CLI Skill<br/>(SKILL.md)"]
    end
    
    MD --> LINT
    LINT --> SPLIT
    SPLIT --> CLAUDE
    SPLIT --> CURSOR
    SPLIT --> OPENCLAW
    SPLIT --> WINDSURF
    SPLIT --> GEMINI
```

Sources: [README.md:27-69](), [CONTRIBUTING.md:154-175](), [scripts/install.sh:1-30]()

## Division Reference

### Engineering Division Highlights
Includes specialists like the **Codebase Onboarding Engineer** ([engineering/engineering-codebase-onboarding-engineer.md:2-7]()) for rapid repo exploration and the **AI Data Remediation Engineer** for self-healing pipelines.
For details, see [Engineering Division](#3.1).

### Specialized Division Highlights
Features the **Workflow Architect** ([specialized/specialized-workflow-architect.md:2-6]()) who maps complete system trees and the **ZK Steward** for Zettelkasten knowledge management.
For details, see [Specialized Division](#3.12).

### Product Division Highlights
Led by the **Product Manager** ([product/product-manager.md:10-18]()) who bridges business goals, user needs, and technical reality.
For details, see [Product Division](#3.6).

## Next Steps

For detailed information about agents in each division:
- [Engineering Division](#3.1) — 29 engineering agents.
- [Design Division](#3.2) — 8 design agents.
- [Marketing Division](#3.3) — 30 marketing agents.
- [Sales Division](#3.4) — 8 sales agents.
- [Game Development Division](#3.5) — 20 game development agents.
- [Product Division](#3.6) — 5 product management agents.
- [Project Management Division](#3.7) — 6 project management agents.
- [Testing Division](#3.8) — 8 testing agents.
- [Support Division](#3.9) — 6 support agents.
- [Spatial Computing Division](#3.10) — 6 spatial computing agents.
- [Paid Media Division](#3.11) — 7 paid media agents.
- [Specialized Division](#3.12) — 40+ specialized agents.
- [Finance Division](#3.13) — 5 finance agents.
- [Academic Division](#3.14) — 5 academic research agents.

For information about creating or modifying agents, see [Development & Contributing](#5).
For tool-specific integration details, see [Tool Integration](#2.2).

---

