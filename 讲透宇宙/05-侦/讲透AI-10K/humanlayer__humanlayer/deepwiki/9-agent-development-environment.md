<!-- source: DeepWiki mcp.deepwiki.com · repo humanlayer/humanlayer · page 9 Agent Development Environment · fetched 2026-11-19 -->

# Agent Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/settings.json](.claude/settings.json)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)

</details>



## Purpose and Scope

This page provides a high-level overview of the in-repo tooling and development environment designed to support coding agents (such as Claude Code) working directly within the HumanLayer monorepo. It bridges the natural language space used by agents with the code entity space of the monorepo by outlining configuration settings, hooks, workflow skills, browser automation tools, and design guidelines.

For detailed information, refer to the child pages:
- [Claude Configuration and Hooks](#9.1) — Configuration files, environment flags, permissions, and guardrails.
- [Skills Library](#9.2) — Catalogs of architecture, design, and workflow skills.
- [Browser Automation Skill (agent-browser)](#9.3) — CDP-based browser automation, snapshots, and session management.
- [Design and Mockup Skills](#9.4) — HTML mockups, demo video guidelines, and context-shard documentation practices.

---

## Overview of Agent Tooling Architecture

The agent development environment connects agent execution runtimes with repository settings, scripts, and validation workflows.

```mermaid
graph TB
    subgraph "Agent Environment Space"
        settings[".claude/settings.json\nMAX_THINKING_TOKENS"]
        skills[".claude/skills/\nWorkflows & Architecture"]
        browser["agent-browser CLI\nCDP Automation"]
        mockups["Design & Mockup Tools\nHTML & Context Shards"]
    end
    
    subgraph "Code Entity Space"
        spec_script["scripts/spec_metadata.sh"]
        quality_gate["bun run quality / check"]
        agent_runtime["Claude Code / RIPTIDE Daemon"]
    end
    
    settings --> spec_script
    settings --> agent_runtime
    skills --> agent_runtime
    browser --> agent_runtime
    mockups --> agent_runtime
```

**Sources:** [.claude/settings.json:1-13](), [AGENTS.md:1-35]()

---

## 9.1 Claude Configuration and Hooks

Claude Code operates within the repository under parameters defined in `.claude/settings.json`. This configuration establishes environment variables such as `MAX_THINKING_TOKENS` (set to `32000`) and `CLAUDE_BASH_MAINTAIN_PROJECT_WORKING_DIR` (`1`), along with auto-approved permission rules for scripts like `scripts/spec_metadata.sh` [.claude/settings.json:1-13](). Repository conventions for agents are further detailed in `AGENTS.md` and `CLAUDE.md` [AGENTS.md:1-102]().

For details, see [Claude Configuration and Hooks](#9.1).

**Sources:** [.claude/settings.json:1-13](), [AGENTS.md:1-102]()

---

## 9.2 Skills Library

The repository includes a dedicated collection of skills in `.claude/skills` that empower coding agents to execute specialized tasks. These cover design and architecture domains (such as codebase design and architectural improvements) as well as operational workflows (such as conflict resolution, version bumping, and local integration testing).

For details, see [Skills Library](#9.2).

**Sources:** [AGENTS.md:20-22]()

---

## 9.3 Browser Automation Skill (agent-browser)

For frontend verification and interactive debugging across web applications like `riptide-ui` and `riptide-cloud`, agents utilize the `agent-browser` skill. This tool provides Chrome DevTools Protocol (CDP)-based browser automation, snapshot references, session profiling, authentication handlers, and video recording capabilities.

For details, see [Browser Automation Skill (agent-browser)](#9.3).

**Sources:** [AGENTS.md:15-21]()

---

## 9.4 Design and Mockup Skills

Product exploration and rapid UI prototyping are supported by design and mockup skills. These include tooling for HTML mockups, demo video production guidelines (including retro-style references), and context-shard documentation structures used during feature ideation.

For details, see [Design and Mockup Skills](#9.4).

**Sources:** [AGENTS.md:20-21]()

---

**Sources:** [.claude/settings.json:1-13](), [AGENTS.md:1-102]()

---

