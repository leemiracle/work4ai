<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/skills · page 3 Core Concepts · fetched 2026-11-19 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains the fundamental concepts of the skills CLI: what skills are, how agents consume them, where they are installed, and how they are sourced. These concepts form the foundation for understanding the CLI's architecture and behavior.

For detailed command usage, see [CLI Commands Reference](#4). For implementation details, see [Architecture and Implementation](#5).

---

## Overview

The skills CLI implements a package manager for AI agent skills with four core abstractions:

1.  **Skills** - `SKILL.md` files containing reusable instruction sets.
2.  **Agents** - AI coding assistants that consume skills (over 70 supported).
3.  **Installation** - Placement strategies (scope + mode) determining where skills are stored.
4.  **Sources** - Origin points for skills (GitHub, GitLab, local paths, URLs, archives, and well-known endpoints).

These concepts interact through a type system defined in `src/types.ts` and orchestrated by the CLI commands.

Sources: [src/types.ts:1-133](), [README.md:1-125]()

---

## Skill Structure

### The Skill Interface

Skills are represented internally by the `Skill` interface, which captures metadata and content from the source file.

```typescript
export interface Skill {
  name: string;           // Unique identifier (lowercase, hyphens)
  description: string;    // Brief explanation of purpose
  path: string;           // Filesystem location
  rawContent?: string;    // Raw SKILL.md content for hashing
  pluginName?: string;    // Name of the plugin this skill belongs to
  metadata?: Record<string, unknown>; // Optional metadata
}
```

**Diagram: Skill Data Flow**

```mermaid
graph TB
    subgraph "Natural Language Space"
        [SKILLMD["SKILL.md File"]] -- "Parsed from" --> [YAMLFRONT["YAML Frontmatter"]]
        [SKILLMD] -- "Body content" --> [MDCONTENT["Markdown Instructions"]]
    end
    
    subgraph "Code Entity Space"
        [YAMLFRONT] --> [NameProp["name: string"]]
        [YAMLFRONT] --> [DescProp["description: string"]]
        [MDCONTENT] --> [RawProp["rawContent?: string"]]
        [SKILLMD] --> [PathProp["path: string"]]
    end

    [NameProp] --> [FinalSkill["Skill Object"]]
    [DescProp] --> [FinalSkill]
    [RawProp] --> [FinalSkill]
    [PathProp] --> [FinalSkill]
```

Sources: [src/types.ts:79-88](), [README.md:111-125]()

### SKILL.md Format

Skills are defined in markdown files with YAML frontmatter. For complete details, see [What are Skills?](#3.1).

| Component | Required | Description |
| :--- | :--- | :--- |
| `name` | Yes | Lowercase identifier with hyphens. |
| `description` | Yes | Purpose and use case explanation. |
| `metadata` | No | Optional key-value pairs for extended configuration. |
| Markdown body | Yes | Instructions for the agent. |

Sources: [src/types.ts:79-88](), [README.md:111-125]()

---

## Agent Architecture

### Agent Type System

The CLI supports numerous agents defined by the `AgentType` union type and configured through `AgentConfig` interfaces. For detailed information, see [Supported Agents](#3.2).

**Diagram: Agent Configuration and Discovery**

```mermaid
graph TB
    subgraph "Natural Language Space"
        [UserAgent["User's AI Agent"]] -- "Targeted by name" --> [AgentName["'claude-code'"]]
    end

    subgraph "Code Entity Space"
        [AgentType["AgentType Union [src/types.ts:1-77]"]] -- "Matches" --> [AgentIDs["'claude-code' | 'cursor' | ..."]]
        [AgentConfig["AgentConfig Interface [src/types.ts:90-101]"]] -- "defines" --> [ConfigProps["Properties"]]
    end

    [AgentIDs] -- "Validated against" --> [ConfigProps]
    [ConfigProps] -- "detectInstalled()" --> [DetectFunc["detectInstalled: () => Promise<boolean> [src/types.ts:96-96]"]]
    [ConfigProps] -- "skillsDir" --> [ProjectStorage["skillsDir: string [src/types.ts:93-93]"]]
    [ConfigProps] -- "globalSkillsDir" --> [GlobalStorage["globalSkillsDir: string | undefined [src/types.ts:95-95]"]]

    [AgentName] -- "Input string" --> [AgentIDs]
```

Sources: [src/types.ts:1-77](), [src/types.ts:90-101]()

### Universal vs Non-Universal Agents

| Category | Agents | Skills Directory | Installation Method |
| :--- | :--- | :--- | :--- |
| **Universal** | `universal`, `opencode`, `codex`, `goose`, etc. | `.agents/skills/` or `~/.config/agents/skills/` | Direct - agents read from canonical directory. |
| **Non-Universal** | `claude-code`, `cline`, `cursor`, etc. | Agent-specific paths (`.claude/skills/`, etc.) | Symlink/copy from canonical directory. |

Sources: [src/types.ts:77](), [README.md:5-7](), [README.md:117-125]()

---

## Installation Architecture

### Scopes and Modes

The installation system uses two dimensions: **scope** (where) and **mode** (how). For comprehensive information, see [Installation Scopes and Modes](#3.3).

**Diagram: Installation Matrix**

```mermaid
graph TD
    [InstallCmd["'skills add'"]] -- "Option: --global" --> [ScopeCheck["Scope Selection"]]
    [InstallCmd] -- "Option: --copy" --> [ModeCheck["Mode Selection"]]

    [ScopeCheck] -- "Default" --> [ProjectDir["Project Scope"]]
    [ScopeCheck] -- "Global" --> [UserDir["Global Scope"]]

    [ModeCheck] -- "Default" --> [SymlinkOp["Symlink Mode"]]
    [ModeCheck] -- "Copy" --> [CopyOp["Copy Mode"]]

    [ProjectDir] -- "Location" --> [CanonicalStorage["./.agents/skills/"]]
    [UserDir] -- "Location" --> [CanonicalStorageGlobal["~/.agents/skills/"]]

    [CanonicalStorage] -- "Applied to" --> [AgentSpecificDir["Agent-specific path"]]
```

Sources: [README.md:74-94](), [README.md:117-125]()

---

## Source Types

### ParsedSource Type System

Source inputs (URLs, paths, or shorthands) are normalized into a `ParsedSource` interface. For complete details, see [Source Types](#3.4).

```typescript
export interface ParsedSource {
  type: 'github' | 'gitlab' | 'git' | 'local' | 'well-known' | 'download';
  url: string;
  subpath?: string;
  localPath?: string;
  ref?: string;
  skillFilter?: string;
}
```

Sources: [src/types.ts:103-111]()

### Source Type Reference

| Type | Input Example | Description |
| :--- | :--- | :--- |
| `local` | `./my-skills` | Local filesystem path. |
| `github` | `owner/repo` | GitHub repository (shorthand or URL). |
| `gitlab` | `https://gitlab.com/org/repo` | GitLab repository URL. |
| `git` | `git@github.com:owner/repo.git` | Generic Git URL. |
| `well-known` | `example.com` | RFC 8615 well-known endpoint. |
| `download` | `https://example.com/skill` | Direct SKILL.md or archive download. |

Sources: [README.md:36-58](), [src/types.ts:104]()

---

## Remote Skill Representation

Skills fetched from remote host providers (like well-known endpoints or remote registries) use the `RemoteSkill` interface to preserve origin metadata.

```typescript
export interface RemoteSkill {
  name: string;
  description: string;
  content: string;
  installName: string;
  sourceUrl: string;
  providerId: string;
  sourceIdentifier: string;
  metadata?: Record<string, unknown>;
}
```

Sources: [src/types.ts:116-133]()

---

## Directory Structure

The CLI follows standardized directory conventions for storing skills, ensuring compatibility with XDG Base Directory specifications and project-level isolation. For detailed breakdowns, see [Directory Structure](#3.5).

Sources: [src/types.ts:93-95](), [README.md:117-125]()

---

## Summary

The skills CLI's core concepts define a flexible package management system:

*   **Skills** are `SKILL.md` files containing metadata and instructions.
*   **Agents** are coding assistants categorized as universal or non-universal.
*   **Installation** uses a matrix of scope (global/project) and mode (symlink/copy).
*   **Sources** support diverse formats including GitHub, GitLab, local paths, archives, and well-known endpoints.

For detailed information about each concept, see the child pages: [What are Skills?](#3.1), [Supported Agents](#3.2), [Installation Scopes and Modes](#3.3), [Source Types](#3.4), and [Directory Structure](#3.5).

Sources: [src/types.ts:1-133](), [README.md:1-125]()

---

