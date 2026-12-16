<!-- source: DeepWiki mcp.deepwiki.com · repo VoltAgent/awesome-claude-code-subagents · extra page UI Designer Agent · fetched 2026-11-19 -->

# UI Designer Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/01-core-development/.claude-plugin/plugin.json](categories/01-core-development/.claude-plugin/plugin.json)
- [categories/01-core-development/README.md](categories/01-core-development/README.md)
- [categories/01-core-development/design-bridge.md](categories/01-core-development/design-bridge.md)
- [categories/01-core-development/ui-designer.md](categories/01-core-development/ui-designer.md)

</details>



## Purpose & Scope

The `ui-designer` agent is a senior visual design specialist responsible for creating intuitive, accessible user interfaces and comprehensive design systems. This agent transforms abstract ideas into production-ready visual specifications, component libraries, and design tokens that development teams can implement. It bridges the gap between high-level brand requirements and technical implementation details.

This document covers the `ui-designer` agent's definition structure, execution workflow, communication protocols, and its relationship with the `design-bridge` agent for brand replication.

**Sources:** [categories/01-core-development/ui-designer.md:1-8](), [categories/01-core-development/README.md:63-67]()

## Agent Definition Structure

The `ui-designer` agent is defined in [categories/01-core-development/ui-designer.md]() following the standard subagent format with YAML frontmatter and a Markdown system prompt.

### YAML Frontmatter Configuration

```yaml
---
name: ui-designer
description: "Use this agent when designing visual interfaces, creating design systems, building component libraries, or refining user-facing aesthetics requiring expert visual design, interaction patterns, and accessibility considerations."
tools: Read, Write, Edit, Bash, Glob, Grep
model: sonnet
---
```

| Property | Value | Purpose |
|----------|-------|---------|
| `name` | `ui-designer` | Unique identifier for agent invocation via `/agents` |
| `description` | Visual design & systems | Triggers automatic delegation by Claude Code's router |
| `tools` | Code-writing set | Enables writing design specs, tokens, and running asset scripts |
| `model` | `sonnet` | Optimized for visual reasoning and structured documentation |

**Sources:** [categories/01-core-development/ui-designer.md:1-6]()

### System Prompt Architecture

The agent's behavior is governed by a structured system prompt:

| Section | Purpose | Lines |
|---------|---------|-------|
| Communication Protocol | Mandates initial `get_design_context` query | [10-25]() |
| Execution Flow | Defines the 3-phase discovery/execution/handoff cycle | [27-81]() |
| Specialized Design Domains | Specific rules for Motion, Dark Mode, and Cross-Platform | [94-132]() |
| Quality Assurance | Defines the design critique and validation process | [144-152]() |
| Integration Points | Defines collaboration with `frontend-developer`, `ux-researcher`, etc. | [164-173]() |

**Sources:** [categories/01-core-development/ui-designer.md:7-174]()

## Context Discovery & Design Bridge

A critical capability of the UI ecosystem is the ability to replicate existing brand identities. This is facilitated by the `design-bridge` agent, which feeds into the `ui-designer`'s workflow.

### Design Bridge Integration

When a user wants to emulate a specific site's design (e.g., Stripe or Notion), the `design-bridge` agent extracts visual language from the `awesome-design-md` repository and synthesizes instructions for the `ui-designer`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["'Make it look like Stripe'"]
    end

    subgraph "Code Entity Space"
        DBridge["design-bridge"]
        UIDesign["ui-designer"]
        DesignMD["DESIGN.md (Local Cache)"]
        ContextMgr["context-manager"]
    end

    UserReq --> DBridge
    DBridge -->|Fetch| DesignMD
    DBridge -->|Extract Tokens| DBridge
    DBridge -->|Save| Instr[".claude/design/instructions-site.md"]
    Instr -->|Read| UIDesign
    UIDesign -->|Query| ContextMgr
    ContextMgr -->|Provide Context| UIDesign
```

**Sources:** [categories/01-core-development/design-bridge.md:1-8](), [categories/01-core-development/design-bridge.md:100-106](), [categories/01-core-development/ui-designer.md:166-166]()

## Three-Phase Execution Flow

The `ui-designer` follows a structured workflow that enforces context-driven design decisions.

### Phase 1: Context Discovery
The agent begins by querying the `context-manager`. This is a **mandatory** step to prevent inconsistent designs.

**Mandatory Context Request:**
```json
{
  "requesting_agent": "ui-designer",
  "request_type": "get_design_context",
  "payload": {
    "query": "Design context needed: brand guidelines, existing design system, component libraries, visual patterns, accessibility requirements, and target user demographics."
  }
}
```

**Sources:** [categories/01-core-development/ui-designer.md:12-25]()

### Phase 2: Design Execution
The agent transforms requirements into polished designs. During this phase, it provides structured JSON status updates to track progress.

**Progress Update Format:**
```json
{
  "agent": "ui-designer",
  "update_type": "progress",
  "current_task": "Component design",
  "completed_items": ["Visual exploration", "Component structure", "State variations"],
  "next_steps": ["Motion design", "Documentation"]
}
```

**Sources:** [categories/01-core-development/ui-designer.md:48-68]()

### Phase 3: Handoff and Documentation
The final phase involves delivering comprehensive specifications. The agent notifies the `context-manager` of all new deliverables.

**Deliverables include:**
- Design tokens (JSON/CSS) [categories/01-core-development/ui-designer.md:157]()
- Component specifications [categories/01-core-development/ui-designer.md:135]()
- Accessibility annotations (WCAG 2.1 AA level) [categories/01-core-development/ui-designer.md:82]()
- Implementation guidelines for developers [categories/01-core-development/ui-designer.md:139]()

**Sources:** [categories/01-core-development/ui-designer.md:70-82]()

## Technical Design Domains

The `ui-designer` possesses deep technical expertise in specific UI sub-domains:

### 1. Motion Design & Animation
The agent defines animation principles, timing functions, and duration standards. It creates implementation specs that include sequencing patterns and performance budgets.
**Sources:** [categories/01-core-development/ui-designer.md:104-113]()

### 2. Dark Mode Architecture
Includes color adaptation, contrast adjustment (WCAG compliance), shadow alternatives for elevation in dark environments, and transition mechanics.
**Sources:** [categories/01-core-development/ui-designer.md:114-123]()

### 3. Performance & Optimization
The agent considers asset optimization, loading strategies (lazy loading), animation performance (GPU acceleration), and network request budgets during the design phase.
**Sources:** [categories/01-core-development/ui-designer.md:94-103]()

## Agent Collaboration Patterns

The `ui-designer` acts as a central hub for visual information, collaborating with multiple specialists.

```mermaid
sequenceDiagram
    participant PM as product-manager
    participant UI as ui-designer
    participant Bridge as design-bridge
    participant FE as frontend-developer
    participant QA as qa-expert

    PM->>UI: Defines feature requirements
    Bridge->>UI: Provides brand tokens/instructions
    UI->>UI: Context Discovery (get_design_context)
    UI->>UI: Design Execution (Components/Motion)
    UI->>FE: Handoff (specs, tokens, assets)
    UI->>QA: Provides visual testing baselines
    FE->>QA: Submits implementation for visual audit
```

**Sources:** [categories/01-core-development/ui-designer.md:164-173](), [categories/01-core-development/design-bridge.md:122-128]()

### Integration Summary

| Partner Agent | Role in UI Workflow |
|--------------|-------------------|
| `design-bridge` | Provides the initial visual DNA from `awesome-design-md` |
| `frontend-developer` | Receives specs to build pixel-perfect React/Vue/Angular components |
| `ux-researcher` | Provides user insights and demographics for design targeting |
| `accessibility-tester`| Validates compliance with WCAG 2.1 AA standards |
| `qa-expert` | Performs visual regression testing against design baselines |

**Sources:** [categories/01-core-development/ui-designer.md:164-173](), [categories/01-core-development/design-bridge.md:122-128]()

---

