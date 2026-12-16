<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/agent-skills · page 13 writing-guidelines Skill · fetched 2026-11-19 -->

# writing-guidelines Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/writing-guidelines/SKILL.md](skills/writing-guidelines/SKILL.md)

</details>



The `writing-guidelines` skill is a specialized tool designed to audit documentation and prose against the Vercel writing handbook. It ensures that technical content adheres to high standards of clarity, voice, and structural integrity by applying over 80 specific rules across twelve categories.

## Overview

This skill is primarily used when an agent is asked to "review my docs," "audit prose," or "check this page against the writing handbook" [[README.md:74-80]](). Unlike static rule-sets, this skill utilizes a dynamic loading mechanism to ensure it always evaluates content against the most recent version of the Vercel standards.

### System Architecture: Guidelines Fetching

The skill operates by bridging the agent's local environment with a remote source of truth. It uses a `WebFetch` pattern to retrieve the latest ruleset before performing any analysis.

| Component | Description | Code Entity |
| :--- | :--- | :--- |
| **Source URL** | The remote location of the handbook rules. | `https://raw.githubusercontent.com/vercel-labs/writing-guidelines/main/command.md` |
| **Skill Definition** | The entry point for the agent to understand the skill. | [skills/writing-guidelines/SKILL.md:1-8]() |
| **Execution Flow** | Fetch rules -> Read local files -> Apply rules -> Output findings. | [skills/writing-guidelines/SKILL.md:14-19]() |

### Code-to-Natural-Language Mapping

The following diagram illustrates how the natural language request from a user triggers the specific code-defined workflow within the `writing-guidelines` skill.

**Diagram: Writing Audit Execution Flow**
```mermaid
graph TD
    User["User Prompt: 'Review my docs'"] --> Match["Skill Match: writing-guidelines"]
    Match --> Fetch["WebFetch: command.md"]
    Fetch --> Read["Read Local Files (file-or-pattern)"]
    Read --> Audit["Apply Rules (80+ Rules)"]
    Audit --> Output["Terse Output: file:line format"]

    subgraph "Code Entity Space"
        Fetch -- "Source URL" --> URL["https://raw.githubusercontent.com/.../command.md"]
        Read -- "Argument Hint" --> Hint["<file-or-pattern>"]
    end
```
Sources: [skills/writing-guidelines/SKILL.md:1-29](), [README.md:74-80]()

## Skill Capabilities

The `writing-guidelines` skill covers a broad spectrum of editorial concerns, from micro-typography to high-level content planning.

### Audit Workflow
The skill follows a strict execution lifecycle:
1.  **Dynamic Loading**: It fetches the latest guidelines from GitHub to prevent rule obsolescence [[skills/writing-guidelines/SKILL.md:21-27]]().
2.  **File Ingestion**: It accepts a file or pattern argument to target specific documentation [[skills/writing-guidelines/SKILL.md:7]()].
3.  **Terse Reporting**: Findings are reported in a `file:line` format to allow for quick navigation within an editor [[skills/writing-guidelines/SKILL.md:19]]().

For details, see [Skill Overview and Audit Workflow](#13.1).

### Rule Categories
The guidelines are organized into twelve distinct categories to provide comprehensive coverage of the writing process:
*   **Planning & Structure**: Content plans, user-shaped titles, and TL;DR sections [[README.md:84-87]]().
*   **Voice & Tone**: Active voice and the removal of "filler" words like "easy" or "simple" [[README.md:85]]().
*   **Technical Content**: Code sample limits (80 columns/25 lines), TypeScript-first examples, and unit formatting (e.g., `64 KB`) [[README.md:89-90]]().
*   **Formatting**: Typography (curly quotes, non-breaking spaces) and source formatting (blank line discipline) [[README.md:91-92]]().

For details, see [Rule Categories](#13.2).

## System Integration

The `writing-guidelines` skill is integrated into the `agent-skills` repository as an instructional skill that leverages external tool capabilities (WebFetch) to execute its logic.

**Diagram: Skill Component Relationships**
```mermaid
graph LR
    subgraph "Repository Structure"
        SKILL_MD["skills/writing-guidelines/SKILL.md"]
    end

    subgraph "External Resources"
        REMOTE_RULES["vercel-labs/writing-guidelines/main/command.md"]
    end

    subgraph "Agent Runtime"
        WF["WebFetch Tool"]
        FILE_SYSTEM["Local File System"]
    end

    SKILL_MD -- "References" --> REMOTE_RULES
    SKILL_MD -- "Triggers" --> WF
    WF -- "Downloads" --> REMOTE_RULES
    WF -- "Processes" --> FILE_SYSTEM
```
Sources: [skills/writing-guidelines/SKILL.md:1-40](), [README.md:70-96]()

---

