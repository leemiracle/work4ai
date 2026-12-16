<!-- source: DeepWiki mcp.deepwiki.com · repo garrytan/gstack · page 3 Skills · fetched 2026-11-19 -->

# Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [SKILL.md.tmpl](SKILL.md.tmpl)
- [browse/SKILL.md](browse/SKILL.md)
- [setup-browser-cookies/SKILL.md](setup-browser-cookies/SKILL.md)

</details>



This section provides an overview of the gstack skill system, which transforms generic AI agents into specialized engineering experts via explicit cognitive modes [README.md:23-25](). Skills are defined using markdown templates and instantiated through standardized execution wrappers, establishing strict mental frameworks, priorities, and operational constraints [scripts/gen-skill-docs.ts:5-10]().

For technical details on individual skills, refer to the child pages:
- [/browse Skill](#3.1)
- [/review Skill](#3.2)
- [/ship Skill](#3.3)
- [/plan-ceo-review Skill](#3.4)
- [/plan-eng-review Skill](#3.5)
- [/retro Skill](#3.6)
- [Additional Skills](#3.7)

---

## Overview of the Skill System

gstack organizes agent workflows into modular cognitive modes ranging from founder-level product strategy to staff-engineer code reviews and automated QA [README.md:23-25](). Each skill operates within a defined scope and relies on standardized initialization protocols [SKILL.md:27-34]().

The skill generation pipeline processes template files (`SKILL.md.tmpl`) via `scripts/gen-skill-docs.ts` to produce executable skill instructions (`SKILL.md`) for various AI host environments [scripts/gen-skill-docs.ts:5-10]().

### Natural Language to Code Entity Mapping: Skill Generation

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        UserPrompt["User request / command alias"]
        SkillIntent["Desired cognitive mode"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        TmplFile["SKILL.md.tmpl"]
        GenScript["scripts/gen-skill-docs.ts"]
        SkillStart["bin/gstack-skill-start"]
        OutputMarkdown["SKILL.md"]
    end

    UserPrompt --> SkillIntent
    SkillIntent -->|compiles via| GenScript
    TmplFile -->|parsed by| GenScript
    GenScript -->|emits| OutputMarkdown
    OutputMarkdown -->|initialized by| SkillStart
```
Sources: [scripts/gen-skill-docs.ts:5-10](), [SKILL.md.tmpl:1-19](), [SKILL.md:27-34]()

---

## Skill Routing and CLAUDE.md Injection

When a user invokes `gstack` without a specific target, the central router skill (`SKILL.md`) inspects the request and directs it to the appropriate specialized skill [SKILL.md:20-25](). Routing rules are injected into agent configuration files, mapping natural language patterns (e.g., "report a bug", "review code", "deploy") to corresponding skill invocations [SKILL.md.tmpl:23-75]().

The initialization protocol runs `bin/gstack-skill-start` at the beginning of every session to establish telemetry tracking, validate protocol versions, and unpack conditional instruction blocks [SKILL.md:27-54]().

### Natural Language to Code Entity Mapping: Routing and Execution Flow

```mermaid
graph LR
    subgraph Natural_Language_Space ["Natural Language Space"]
        UserRequest["User natural language input"]
        RouterMatch["Route matching rules"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        GstackRouter["SKILL.md (Router)"]
        SkillStart["bin/gstack-skill-start"]
        TargetSkill["browse/SKILL.md or review/SKILL.md"]
        TelemetryLog["bin/gstack-telemetry-log"]
    end

    UserRequest --> GstackRouter
    GstackRouter --> RouterMatch
    RouterMatch -->|invokes via tool| TargetSkill
    TargetSkill -->|runs preamble| SkillStart
    TargetSkill -->|logs outcome| TelemetryLog
```
Sources: [SKILL.md:20-34](), [SKILL.md.tmpl:23-42](), [browse/SKILL.md:27-34]()

---

## Proactive Invocation and Configuration

By default, gstack operates in a proactive mode where the agent automatically suggests or invokes specialized skills when a query matches known patterns [SKILL.md.tmpl:44-51](). This behavior is managed persistently via the configuration utility `bin/gstack-config` (`proactive: true` or `false`) [SKILL.md.tmpl:99-100](). When proactive mode is disabled, the agent falls back to direct responses unless a skill is explicitly invoked [SKILL.md.tmpl:44-46]().

Sources: [SKILL.md.tmpl:44-51](), [SKILL.md.tmpl:99-100]()

---

## The AskUserQuestion Interaction Pattern

To handle ambiguities or critical checkpoints, skills leverage the `AskUserQuestion` interaction pattern [SKILL.md:9-13](). This tool prompts the human operator inline to gather decisions, confirm scopes, or select options during execution [browse/SKILL.md:10-13](). In headless or non-interactive environments, the framework gracefully falls back to structured prose outputs or blocks execution safely based on session parameters [SKILL.md:55-62]().

Sources: [SKILL.md:9-13](), [SKILL.md:55-62](), [browse/SKILL.md:10-13]()

---

## Child Pages

For comprehensive technical documentation on specific skills, refer to the following child pages:

*   **[/browse Skill](#3.1)**: Guide to headless browser automation, visual QA, and element interaction using the `@ref` system.
*   **[/review Skill](#3.2)**: Paranoid staff engineer mode for structural audits and critical bug detection.
*   **[/ship Skill](#3.3)**: Release engineer pipeline for sync, testing, version bumping, and PR finalization.
*   **[/plan-ceo-review Skill](#3.4)**: Founder mode for product vision and 10-star thinking.
*   **[/plan-eng-review Skill](#3.5)**: Engineering manager mode for architecture, data flow, and design doc reviews.
*   **[/retro Skill](#3.6)**: Retrospective analysis of git history, shipping velocity, and metrics extraction.
*   **[Additional Skills](#3.7)**: Documentation for remaining specialized skills including QA, design, security, and safety guards.

Sources: [README.md:23-25](), [scripts/gen-skill-docs.ts:5-24](), [SKILL.md:1-114](), [SKILL.md.tmpl:1-100]()

---

