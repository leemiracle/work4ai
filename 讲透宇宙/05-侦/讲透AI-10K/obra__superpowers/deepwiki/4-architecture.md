<!-- source: DeepWiki mcp.deepwiki.com · repo obra/superpowers · page 4 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [RELEASE-NOTES.md](RELEASE-NOTES.md)

</details>



The architecture of Superpowers is designed around a single core requirement: deliver identical, structured AI coding workflows across multiple distinct AI harnesses and coding environments without modifying the underlying skill definitions. This page provides a high-level overview of the internal design and major subsystems supporting version `7.0.2` [[.claude-plugin/plugin.json:4-4]()].

For details on specific subsystems, refer to the child pages:
- Dual Repository Design: See [Dual Repository Design](#4.1)
- Skills Repository Management: See [Skills Repository Management](#4.2)
- Multi-Platform Integration: See [Multi-Platform Integration](#4.3)
- Session Lifecycle and Bootstrap: See [Session Lifecycle and Bootstrap](#4.4)
- Skills Discovery and Resolution: See [Skills Discovery and Resolution](#4.5)
- Tool Mapping Layer: See [Tool Mapping Layer](#4.6)

---

## 4.1 Dual Repository Design

Superpowers manages its distribution and source code through a separation between the plugin shim layer and the core skills repository structure, ensuring versioning alignment and clean integration across distribution channels [[.claude-plugin/plugin.json:1-20]()]. The versioning strategy coordinates releases across platforms while preserving a single source of truth for all workflows.

For details, see [Dual Repository Design](#4.1).

Sources: [.claude-plugin/plugin.json:1-20]()

---

## 4.2 Skills Repository Management

The skills library is organized around the `skills/` directory layout, managing bundled skills alongside personal and project-specific override directories. Lifecycle management handles updates, skill versioning, and structure validation to prevent instructions from exceeding context compaction thresholds [[RELEASE-NOTES.md:20-28]()].

For details, see [Skills Repository Management](#4.2).

Sources: [RELEASE-NOTES.md:20-28]()

---

## 4.3 Multi-Platform Integration

A single skills library operates across diverse AI harnesses (such as Claude Code, Codex, OpenCode, and Gemini CLI) by utilizing a harness adaptation layer. Tool-mapping references translate harness-neutral instruction actions into concrete native platform tool calls.

For details, see [Multi-Platform Integration](#4.3).

Sources: [.claude-plugin/plugin.json:1-20]()

---

## 4.4 Session Lifecycle and Bootstrap

At the start of every session, initialization hooks inject the `using-superpowers` meta-skill bootstrap into the model's context [[RELEASE-NOTES.md:20-38]()]. This mechanism handles context injection, compaction recovery, and runtime environment detection across supported platforms like OpenCode, Pi, and Hermes Agent.

For details, see [Session Lifecycle and Bootstrap](#4.4).

Sources: [RELEASE-NOTES.md:20-38]()

---

## 4.5 Skills Discovery and Resolution

Superpowers relies on consistent discovery algorithms, frontmatter parsing, and path resolution to locate and load relevant markdown skill files on demand. This enables agents to navigate the library efficiently without cluttering the initial context window.

For details, see [Skills Discovery and Resolution](#4.5).

Sources: [.claude-plugin/plugin.json:1-20]()

---

## 4.6 Tool Mapping Layer

Because different harnesses expose different capabilities, the tool mapping layer under `skills/using-superpowers/references/` maps harness-neutral actions to concrete tool implementations on Claude Code, Codex, Gemini, Pi, Antigravity, and OpenCode.

For details, see [Tool Mapping Layer](#4.6).

Sources: [.claude-plugin/plugin.json:1-20]()

---

## System Architecture Diagrams

### Diagram: Natural Language to Code Entity: Session Start and Bootstrap Injection

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        SessionInitialization[""Session Startup Hook""]
        MetaSkill[""Using Superpowers Bootstrap""]
    end

    subgraph "CodeEntitySpace"
        HookScript[""hooks/session-start""]
        PolyglotWrapper[""hooks/run-hook.cmd""]
        BootstrapSkill[""skills/using-superpowers/SKILL.md""]
        PluginConfig[".claude-plugin/plugin.json"]
    end

    SessionInitialization --> HookScript
    HookScript --> PolyglotWrapper
    PolyglotWrapper --> BootstrapSkill
    PluginConfig --> HookScript
```

Sources: [.claude-plugin/plugin.json:1-20](), [RELEASE-NOTES.md:20-23]()

### Diagram: Natural Language to Code Entity: Skill Discovery and Tool Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        HarnessNeutralAction[""Harness-Neutral Action Execution""]
        ToolTranslation[""Platform Tool Mapping""]
    end

    subgraph "CodeEntitySpace"
        ToolRefClaude[""skills/using-superpowers/SKILL.md""]
        SharedSkillsDir[""skills/skills/*/SKILL.md""]
        PluginJson[".claude-plugin/plugin.json"]
    end

    HarnessNeutralAction --> SharedSkillsDir
    ToolTranslation --> ToolRefClaude
    PluginJson --> SharedSkillsDir
```

Sources: [.claude-plugin/plugin.json:1-20](), [RELEASE-NOTES.md:1-50]()

---

