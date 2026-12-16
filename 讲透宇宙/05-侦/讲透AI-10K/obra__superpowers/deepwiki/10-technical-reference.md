<!-- source: DeepWiki mcp.deepwiki.com · repo obra/superpowers · page 10 Technical Reference · fetched 2026-11-19 -->

# Technical Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [RELEASE-NOTES.md](RELEASE-NOTES.md)

</details>



This section provides low-level technical documentation for the Superpowers plugin infrastructure. It covers file system layout, configuration file formats, integration mechanisms, and version history. This material is intended for plugin developers, contributors implementing platform integrations, and users troubleshooting installation issues.

For information about the skills content and workflows, see [Core Concepts](#3). For platform-specific integration details, see [Platform-Specific Features](#5). For testing infrastructure, see [Testing Infrastructure](#9).

---

## Purpose and Scope

The Technical Reference documents the mechanical implementation of the Superpowers plugin system. This includes:

- **Directory structure** and file organization ([Directory Structure](#10.1))
- **Configuration file formats** for plugin metadata, hooks, and commands ([Configuration Files](#10.2))
- **Hook execution system** for session initialization ([Hooks System](#10.3))
- **Porting to a new harness** guide ([Porting to a New Harness](#10.4))
- **Environment variables** used across platforms ([Environment Variables](#10.5))
- **Maintainer scripts** for versioning and packaging ([Maintainer Scripts](#10.6))
- **Release history** and release notes ([Release History](#10.7))
- **Design specifications and plans archive** ([Design Specs and Plans Archive](#10.8))

This page serves as a navigational overview. Individual subsections provide detailed specifications for each component.

Sources: [.claude-plugin/plugin.json:1-20]()

---

## Repository Architecture

The Superpowers system is designed as a multi-platform plugin that bridges a single skills library across various AI environments. It utilizes a shared `skills/` directory and platform-specific entry points, such as `.claude-plugin/plugin.json` and `hooks/hooks.json` [.claude-plugin/plugin.json:1-20]().

### Diagram: File System Layout and Technical Components

```mermaid
graph TB
    subgraph "Plugin_Repository [obra/superpowers]"
        ClaudePluginJson[".claude-plugin/plugin.json"]
        HooksJson["hooks/hooks.json"]
        RunHook["hooks/run-hook.cmd"]
        SessionStart["hooks/session-start"]
    end
    
    subgraph "Platform_Entry_Points"
        ClaudeCode["Claude Code"]
    end
    
    ClaudePluginJson -->|"Metadata_For"| ClaudeCode
    HooksJson -->|"Registered_With"| ClaudeCode
    RunHook -->|"Executes"| SessionStart
    SessionStart -->|"Injects"| MetaSkill["skills/using-superpowers/SKILL.md"]
```

Sources: [.claude-plugin/plugin.json:1-20](), [RELEASE-NOTES.md:1-52]()

---

## Configuration File Relationships

The plugin uses multiple configuration files that interact to provide cross-platform functionality. These configuration manifests coordinate session initialization and hook dispatching.

### Diagram: Configuration Loading and Integration Flow

```mermaid
sequenceDiagram
    participant Platform as "AI Platform"
    participant Manifest as ".claude-plugin/plugin.json"
    participant Hooks as "hooks/hooks.json"
    participant Polyglot as "hooks/run-hook.cmd"
    participant Script as "hooks/session-start"
    
    Platform->>Manifest: Load plugin metadata and entry points
    Manifest-->>Platform: name, version, type, description
    
    Platform->>Hooks: Read SessionStart definition
    Platform->>Polyglot: Execute via shell
    Polyglot->>Script: Dispatch to session-start
    Script-->>Platform: Inject Instruction-Priority & Meta-Skill
    
    Platform->>Platform: Ready with Superpowers v7.0.2
```

Sources: [.claude-plugin/plugin.json:1-20](), [RELEASE-NOTES.md:1-52]()

---

## Key Directories and Their Purposes

The repository layout organizes platform-specific integrations and shared skill logic.

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `.claude-plugin/` | Claude Code plugin metadata and marketplace info | `plugin.json`, `marketplace.json` |
| `.superpowers/sdd/` | SDD plan-scoped scratch files | `<plan-basename>/ledger` |
| `.pi/extensions/` | Pi harness extensions | `superpowers.ts` |
| `hooks/` | Session lifecycle hooks and cross-platform wrappers | `hooks.json`, `run-hook.cmd`, `session-start` |
| `skills/` | The core library of AI workflows and task templates | `using-superpowers/`, `brainstorming/` |
| `tests/` | Test suites for skills and infrastructure | `run-skill-tests.sh`, `test-helpers.sh` |
| `scripts/` | Maintenance and packaging utilities | `bump-version.sh`, `lint-shell.sh` |
| `docs/superpowers/specs/` | Archived design specifications and plans | `sdd-design-spec.md`, `visual-companion-plan.md` |

For a full breakdown of the repository layout, see [Directory Structure](#10.1).

Sources: [.claude-plugin/plugin.json:1-20](), [RELEASE-NOTES.md:1-52]()

---

## Plugin Metadata and Versioning

Root plugin manifests like `.claude-plugin/plugin.json` define core package parameters, author metadata, and repository links [.claude-plugin/plugin.json:1-20](). Superpowers follows semantic versioning (currently at `7.0.2`), with helper scripts managing synchronized updates across harness manifests [.claude-plugin/plugin.json:4-4]().

```json
{
  "name": "superpowers",
  "version": "7.0.2",
  "description": "Core skills library for Claude Code: TDD, debugging, collaboration patterns, and proven techniques"
}
```

For details on configuration schemas, see [Configuration Files](#10.2). For the full evolution of the project, see [Release History](#10.7).

Sources: [.claude-plugin/plugin.json:1-20]()

---

## Hooks and Session Lifecycle

The `SessionStart` hook serves as the primary entry point for context injection across supported harnesses. Recent releases have optimized hook execution to avoid unnecessary child process spawning on Git Bash and ensure compatibility with PowerShell on Windows [RELEASE-NOTES.md:18-23]().

- **Triggering:** Fires on startup, clear, or compact to inject the `using-superpowers` bootstrap [RELEASE-NOTES.md:18-23]().
- **Polyglot Wrapper:** `run-hook.cmd` acts as a cross-platform bridge, finding interpreters on Windows or executing directly on Unix [RELEASE-NOTES.md:18-23]().
- **Harness Support:** Multi-platform entry points handle initialization across Claude Code, OpenCode, Pi, and other supported harnesses [RELEASE-NOTES.md:24-42]().

For a deep dive into the hook lifecycle, see [Hooks System](#10.3).

Sources: [RELEASE-NOTES.md:18-52]()

---

## Environment Variables

The plugin relies on environment variables for path resolution, server configuration, and platform integration across harnesses. 

For a complete reference on variables such as `SUPERPOWERS_SKILLS_ROOT`, `CLAUDE_PLUGIN_ROOT`, and brainstorming configuration options, see [Environment Variables](#10.5).

Sources: [RELEASE-NOTES.md:1-52]()

---

## Release History Overview

The project has evolved through continuous architectural improvements, expanding multi-platform support across OpenCode, Pi, and other environments while refining core workflows like plan-scoped SDD workspaces, brainstorming prompts, and lean implementation plans.

For the comprehensive log of changes, see [Release History](#10.7).

Sources: [RELEASE-NOTES.md:1-52]()

---

