<!-- source: DeepWiki mcp.deepwiki.com · repo Panniantong/Agent-Reach · page 5 AI Agent Skill Integration · fetched 2026-11-19 -->

# AI Agent Skill Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent_reach/runtime/manage.py](agent_reach/runtime/manage.py)
- [agent_reach/skill/SKILL.md](agent_reach/skill/SKILL.md)
- [agent_reach/skill/SKILL_en.md](agent_reach/skill/SKILL_en.md)
- [tests/test_manage.py](tests/test_manage.py)

</details>



This page provides an overview of how AI assistants (such as Claude Code, Cursor, OpenClaw, and Codex) consume Agent Reach through its bundled skill package. It covers the placement and linking via `agent-reach skill`, the unified JSON contract agents rely on, and the strict read-only safety red lines enforced by the system.

For deep technical dives, refer to the child pages:
- For command routing, error recovery, and platform rules, see [SKILL.md Contract](#5.1).
- For capability tables, login onboarding, and maintenance routines, see [Skill Reference Documents](#5.2).

---

## Overview

Agent Reach is designed to be driven directly by AI agents through a bundled skill instruction set. This skill allows agents to discover capabilities, route queries to the correct channels, handle errors deterministically, and manage sessions without requiring hardcoded tool integrations.

### Agent Interaction Flow

```mermaid
sequenceDiagram
    participant "User" as User
    participant "AI Agent" as Agent
    participant "SKILL.md" as SkillDefinition
    participant "CLI" as AgentReachCLI

    User->>Agent: "Search Twitter for opinions on this product"
    Agent->>SkillDefinition: "Consult registered skill metadata"
    SkillDefinition-->>Agent: "Trigger matched; use agent-reach twitter search"
    Agent->>CLI: agent-reach twitter search "product opinions" --limit 10
    CLI-->>Agent: JSON envelope {ok: true, items: [...]}
    Agent-->>User: Summarized response with citations
```

Sources: [agent_reach/skill/SKILL.md:1-21](), [agent_reach/skill/SKILL_en.md:1-22]()

---

## Skill Placement and Linking

The skill files (`SKILL.md` and `SKILL_en.md`) are bundled with the package and can be linked or installed into various AI assistant environments using the `agent-reach skill` management commands.

### Skill Linking Mechanics
When invoked, the skill manager detects target AI assistant skill directories and links or copies the markdown instruction set so that assistants automatically inherit the Agent Reach tool capability.

```mermaid
graph TD
    subgraph "Source Files"
        s1["agent_reach/skill/SKILL.md"]
        s2["agent_reach/skill/SKILL_en.md"]
    end

    subgraph "CLI Command"
        cmd["agent-reach skill link"]
    end

    subgraph "Target Assistant Dirs"
        dir1["~/.openclaw/skills/agent-reach/"]
        dir2["Cursor / Claude Code skill dirs"]
    end

    s1 --> cmd
    s2 --> cmd
    cmd --> dir1
    cmd --> dir2
```

Sources: [agent_reach/skill/SKILL.md:87-89](), [agent_reach/skill/SKILL_en.md:87-89]()

---

## Natural Language to Code Entity Mapping

AI assistants map user intents expressed in natural language to precise CLI commands and underlying Python code entities.

### Natural Language to Code Entity Space

```mermaid
graph LR
    subgraph "Natural Language Space"
        t1["'Read this URL/post'"]
        t2["'Search Xiaohongshu'"]
        t3["'Check job listings'"]
    end

    subgraph "Command Space"
        c1["agent-reach read <url>"]
        c2["agent-reach xiaohongshu search"]
        c3["agent-reach boss jobs"]
    end

    subgraph "Code Entity Space"
        e1["agent_reach/channels/web.py:WebChannel"]
        e2["agent_reach/channels/xiaohongshu.py:XiaohongshuChannel"]
        e3["agent_reach/channels/boss.py:BossChannel"]
    end

    t1 --> c1 --> e1
    t2 --> c2 --> e2
    t3 --> c3 --> e3
```

Sources: [agent_reach/skill/SKILL.md:30-35](), [agent_reach/skill/SKILL_en.md:31-35]()

---

## Read-Only Red Lines and Safety Contract

The skill contract enforces strict boundaries on AI agent behavior to ensure system stability and user security:

- **Strictly Read-Only:** Agents are strictly prohibited from performing write operations such as posting, commenting, liking, or sending direct messages [agent_reach/skill/SKILL.md:9-10]().
- **No Credential Access:** Agents must never request, handle, or output raw passwords or sensitive session tokens [agent_reach/skill/SKILL.md:9]().
- **Public-Web-First:** Agents must exhaust built-in tools for public content before invoking Agent Reach channels [agent_reach/skill/SKILL.md:10]().

Sources: [agent_reach/skill/SKILL.md:1-14](), [agent_reach/skill/SKILL_en.md:1-15]()

---

## Child Page References

- For detailed command routing, public-web preferences, and per-error recovery branches, see [SKILL.md Contract](#5.1).
- For capability tables, login onboarding flows, and maintenance instructions, see [Skill Reference Documents](#5.2).

---

