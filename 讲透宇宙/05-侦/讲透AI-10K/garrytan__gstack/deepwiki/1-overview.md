<!-- source: DeepWiki mcp.deepwiki.com · repo garrytan/gstack · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SKILL.md](SKILL.md)
- [VERSION](VERSION)
- [agents-digest/gstack-AGENTS.md](agents-digest/gstack-AGENTS.md)
- [browse/SKILL.md](browse/SKILL.md)
- [docs/PROJECT_STRUCTURE.md](docs/PROJECT_STRUCTURE.md)
- [docs/skills.md](docs/skills.md)
- [package.json](package.json)
- [scripts/resolvers/design.ts](scripts/resolvers/design.ts)
- [setup](setup)
- [setup-browser-cookies/SKILL.md](setup-browser-cookies/SKILL.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to **gstack**: its purpose, architecture, and design philosophy. It explains how gstack transforms AI agents from generalist assistants into a coordinated team of specialists through a structured skill system, backed by a persistent headless browser infrastructure and a semantic memory layer.

gstack is designed for technical founders, CEOs, and staff engineers who want to ship code at an accelerated scale—leveraging agentic workflows to move faster than a traditional team [README.md:29-33]().

Sources: [README.md:29-33]()

---

## What is gstack

gstack is an "open source software factory" [README.md:23-23](). It provides specialized cognitive modes for different engineering activities, invoked via slash commands. The system consists of three primary layers:

1.  **Specialized Skills**: Markdown-based skills (e.g., `/office-hours`, `/plan-ceo-review`, `/review`, `/ship`) that define persona-driven prompts and workflows [README.md:23-24](). These are generated from templates in `.tmpl` files using a resolution pipeline involving `scripts/gen-skill-docs.ts` [CLAUDE.md:19-22]().
2.  **Browse Infrastructure**: A production-grade headless Chromium subsystem that enables the `/browse` and `/qa` skills to interact with web applications with sub-second latency [ARCHITECTURE.md:7-10]().
3.  **gbrain Integration**: A semantic search and memory layer that provides cross-session continuity and project-specific context. Planning skills use gbrain to load context from digests of prior decisions and project state [CONTRIBUTING.md:27-32]().

### Core Cognitive Modes

| Skill               | Specialist Persona  | Primary Function                                                              |
|---------------------|--------------------|-------------------------------------------------------------------------------|
| `/office-hours`      | **YC Partner**      | Reframes product ideas via forcing questions; pushes back on framing [README.md:37-41](). |
| `/plan-ceo-review`   | **CEO / Founder**   | Rethinks the problem; finds the product vision [README.md:37-41]().     |
| `/plan-eng-review`   | **Eng Manager**     | Locks architecture, data flow, and edge cases [README.md:37-41]().       |
| `/review`            | **Staff Engineer**  | Finds bugs that pass CI but fail in production [README.md:37-41]().      |
| `/qa`                | **QA Lead**         | Tests apps, finds bugs, and verifies via browser [README.md:37-41]().    |
| `/ship`              | **Release Engineer**| Automates PR creation, test runs, and doc syncing [README.md:37-41]().   |
| `/browse`            | **QA Engineer**     | Provides the agent "eyes" via a persistent browser [ARCHITECTURE.md:7-10]().  |
| `/investigate`       | **Debugger**        | Systematic root-cause debugging with verification [CLAUDE.md:1-28](). |

Sources: [README.md:23-41](), [CLAUDE.md:1-28](), [CONTRIBUTING.md:27-32]()

---

## Problem Statement

Standard AI agents often suffer from "blank prompt" syndrome or inconsistent depth. gstack solves several specific bottlenecks:

*   **Literalism**: Agents often take requests literally without questioning underlying value. gstack uses `/office-hours` to push back on premises [README.md:37-41]().
*   **Context Fragmentation**: Agents forget previous decisions. gstack integrates with semantic memory to load context from prior sessions [CONTRIBUTING.md:27-32]().
*   **Latency**: Standard browser tools often cold-start a new instance. gstack's persistent daemon responds in ~100-200ms [ARCHITECTURE.md:36-45]().
*   **State Loss**: Without persistence, agents lose cookies and login sessions. gstack maintains state between commands [ARCHITECTURE.md:36-54]().
*   **Fragile Selectors**: Traditional CSS/XPath selectors break easily; gstack uses an accessibility-tree-based reference system [ARCHITECTURE.md:1-30]().

Sources: [README.md:37-41](), [CONTRIBUTING.md:27-32](), [ARCHITECTURE.md:1-54]()

---

## System Architecture

### High-Level Component Diagram

This diagram bridges the **Natural Language Space** (user commands and agent invocation) to the **Code Entity Space** (implementation files and classes).

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        User["UserCommand: /browse, /review, /ship"]
        ClaudeCode["ClaudeCodeAgent"]
    end
    
    subgraph "SkillLayer"
        SkillTemplates["TemplateFiles: *.tmpl"]
        SkillGenerators["gen-skill-docs.ts: scripts/gen-skill-docs.ts"]
        GeneratedSkills["SKILL.md: Generated Skills"]
        HostConfigs["HostConfigs: hosts/*.ts"]
    end
    
    subgraph "BrowseInfrastructure"
        CLI["BrowseCLI: browse/src/cli.ts"]
        Server["BrowseServer: browse/src/server.ts"]
        BrowserMgr["BrowserManager: browse/src/browser-manager.ts"]
        SnapshotSys["SnapshotSystem: browse/src/snapshot.ts"]
        StateFile["StateFile: .gstack/browse.json"]
    end

    subgraph "MemoryLayer"
        Learnings["LearningsLog: ~/.gstack/projects/*/learnings.jsonl"]
    end
    
    User --> ClaudeCode
    ClaudeCode -->|"Loads" GeneratedSkills
    SkillTemplates -->|"ProcessedBy" SkillGenerators
    SkillGenerators -->|"Outputs" GeneratedSkills
    HostConfigs -->|"Configures" GeneratedSkills
    GeneratedSkills -->|"Executes" CLI
    CLI -->|"Reads" StateFile
    CLI -->|"HTTP POST" Server
    Server --> BrowserMgr
    BrowserMgr --> SnapshotSys
    BrowserMgr --> Chromium["PlaywrightChromium"]
    ClaudeCode --> Learnings
    Learnings --> GeneratedSkills
```

Sources: [CLAUDE.md:19-22](), [CONTRIBUTING.md:27-32](), [ARCHITECTURE.md:31-54]()

---

### Architecture Components Overview

- **Skill Markdown Files:** gstack comprises specialized skills expressed in Markdown (`SKILL.md`) that encode prompt templates and shell preambles. These skills are generated from typed `.tmpl` templates driven by host-specific resolvers (`scripts/resolvers/`) and managed by `scripts/gen-skill-docs.ts` [CLAUDE.md:19-22]().

- **Multi-Host Support:** Skills adapt to various AI hosts (Claude, Codex, Gemini, Cursor, OpenClaw, Hermes, gbrain) through host config files in the `hosts/` directory [CLAUDE.md:101-106]().

- **Browser Daemon:** The `browse` binary supports fast browser automation by acting as a persistent headless Chromium daemon. Commands go through an HTTP server (`browse/src/server.ts`) which schedules them with `BrowserManager` (`browse/src/browser-manager.ts`), which manages Playwright tabs and state [ARCHITECTURE.md:31-54]().

- **Snapshot and Ref System:** Physical page element references are managed by the snapshot system that parses accessibility trees and assigns stable tokens for command targeting [ARCHITECTURE.md:1-54]().

- **State File Management:** The `.gstack/browse.json` file coordinates client-server state sharing and persists session information like cookies, console logs, and network requests across commands [ARCHITECTURE.md:86-90]().

- **Operational Learnings:** Projects accumulate learnings from AI agent sessions in structured logs (`learnings.jsonl`), improving subsequent sessions' context [CONTRIBUTING.md:27-32]().

Sources: [CLAUDE.md:19-22](), [CONTRIBUTING.md:27-32](), [ARCHITECTURE.md:31-90]()

---

## Command Execution Flow

When a user issues a browser skill command:

```mermaid
sequenceDiagram
    participant Agent as ClaudeCodeAgent
    participant CLI as BrowseCLI: browse/src/cli.ts
    participant State as StateFile: .gstack/browse.json
    participant Server as BrowseServer: browse/src/server.ts
    participant BM as BrowserManager: browse/src/browser-manager.ts
    participant Chromium as PlaywrightChromium
    
    Agent->>CLI: ExecuteCommand: $B click @e1
    CLI->>State: Read PID, port, token
    alt No Server running
        CLI->>CLI: LaunchServerDaemon
        Server->>State: Write daemon info
    end
    CLI->>Server: HTTP_POST /command
    Server->>BM: handleCommandInternal()
    BM->>BM: resolveRef("@e1")
    BM->>Chromium: locator.click()
    Chromium-->>BM: Success
    BM-->>Server: ReturnResult
    Server-->>CLI: HTTP_200 OK
    CLI-->>Agent: OutputSuccess
```

Sources: [ARCHITECTURE.md:31-54]()

---

## Multi-Host Support Model

gstack tailors the skill experience for different AI hosts via a host config abstraction:

- Hosts supported: Claude, Codex, Factory, Kiro, OpenCode, Slate, Cursor, OpenClaw, Hermes, gbrain [setup:23-24]()
- Each host config (`hosts/*.ts`) provides prompt preambles, allowed tools, and path/tool rewriting rules [CLAUDE.md:101-106]().
- Skill Markdown files are generated accordingly with host-specific transformations to accommodate model input length limits and reasoning styles [CLAUDE.md:19-22]().

Sources: [setup:23-24](), [CLAUDE.md:19-22]()

---

## Design Philosophy

1. **Specialized Cognitive Modes**
   By giving each slash command skill a distinct persona and purpose, gstack forces AI agents into specialized reasoning modes, avoiding shallow outputs [README.md:23-24]().

2. **Operational Self-Improvement**
   Each session logs errors, missteps, and fixes as operational learnings. These accumulate into project-specific memory files automatically surfaced by `/learn`, allowing gstack to self-improve over time [CONTRIBUTING.md:27-32]().

3. **Latency and Persistence**
   The persistent browser daemon ensures sub-second command liveness and state retention across commands, critical for efficient session continuity [ARCHITECTURE.md:36-54]().

4. **Template-Driven Multi-Host Flexibility**
   Instead of monolithic prompts, gstack uses a template and host config pipeline to generate skill files tailored to specific AI agent models [CLAUDE.md:19-22]().

5. **End-to-End Test Oriented**
   The system integrates static validation, E2E interaction tests, and LLM-based quality scoring for high confidence in correctness [CLAUDE.md:6-15]().

Sources: [README.md:23-24](), [CONTRIBUTING.md:27-32](), [ARCHITECTURE.md:36-54](), [CLAUDE.md:6-22]()

---

## Summary

gstack converts a general-purpose AI into a specialized, persistent, full-stack engineering assistant team by combining markdown skill specifications, a performant browser daemon, semantic memory integration, multi-host adaptability, and rigorous testing.

Sources: [README.md:23-33](), [ARCHITECTURE.md:31-54]()

---

