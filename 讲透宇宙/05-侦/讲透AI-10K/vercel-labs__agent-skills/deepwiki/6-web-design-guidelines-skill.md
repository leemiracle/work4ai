<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/agent-skills · page 6 web-design-guidelines Skill · fetched 2026-11-19 -->

# web-design-guidelines Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/react-best-practices-build/.gitignore](packages/react-best-practices-build/.gitignore)
- [skills/react-best-practices/metadata.json](skills/react-best-practices/metadata.json)
- [skills/web-design-guidelines.zip](skills/web-design-guidelines.zip)
- [skills/web-design-guidelines/SKILL.md](skills/web-design-guidelines/SKILL.md)

</details>



The `web-design-guidelines` skill is an active auditing tool designed to review UI code for compliance with modern web interface standards. Unlike static rule-based skills, it uses a dynamic architecture where the latest guidelines are fetched from a remote repository at invocation time, ensuring audits always reflect the most current best practices.

## Purpose and Scope

This skill enables an agent to perform comprehensive UI/UX reviews, accessibility audits, and design system compliance checks. It is triggered by natural language requests such as "review my UI", "check accessibility", or "audit design". 

The skill focuses on eleven core categories ranging from technical performance to visual theming and internationalization. It outputs findings in a terse, actionable format designed for rapid developer iteration.

**Sources:** [skills/web-design-guidelines/SKILL.md:2-3](), [skills/web-design-guidelines/SKILL.md:10-12]()

## Dynamic Architecture

The `web-design-guidelines` skill follows a "Fetch-on-Demand" pattern. Instead of storing rules locally in the skill directory, it retrieves them from a centralized GitHub repository.

```mermaid
graph TD
    subgraph "Natural Language Space"
        PROMPT["'Review my UI components'"]
        TRIGGER["Trigger: 'review my UI'"]
    end

    subgraph "Code Entity Space: web-design-guidelines"
        SKILL_MD["SKILL.md"]
        FETCH_STEP["WebFetch command.md"]
        SOURCE_URL["https://raw.githubusercontent.com/.../command.md"]
    end

    PROMPT --> TRIGGER
    TRIGGER --> SKILL_MD
    SKILL_MD --> FETCH_STEP
    FETCH_STEP --> SOURCE_URL
    SOURCE_URL -->|Returns Rules| SKILL_MD
```
**Dynamic Rule Fetching**: This diagram illustrates how the skill bridges a natural language request to the external `command.md` source via the instructions in `SKILL.md`.

**Sources:** [skills/web-design-guidelines/SKILL.md:21-29]()

## Audit Workflow

The execution lifecycle follows a strict sequence to ensure the agent has both the latest rules and the relevant source code before beginning the analysis:

1.  **Trigger Matching**: Matches user intent against the `description` metadata.
2.  **Rule Retrieval**: Uses `WebFetch` to pull `command.md` from the Vercel Labs GitHub repository.
3.  **File Identification**: Identifies target files based on the `argument-hint` or by prompting the user.
4.  **Analysis and Output**: Applies the fetched rules and generates a report in the `file:line` format.

For a detailed breakdown of the execution steps, see [Audit Workflow](#6.1).

**Sources:** [skills/web-design-guidelines/SKILL.md:4-7](), [skills/web-design-guidelines/SKILL.md:14-19]()

## Audit Categories

The skill evaluates code across eleven distinct dimensions to ensure a high-quality user experience:

*   **Accessibility & Focus States**: Ensuring keyboard navigability and screen reader support.
*   **Forms & Interaction**: Validating input handling and touch targets.
*   **Visuals & Motion**: Reviewing animations, images, and typography.
*   **Technical UX**: Checking performance, state management, and theming (Dark Mode).
*   **Global Reach**: Auditing locale and i18n implementation.

For a full list of categories and their specific checks, see [Audit Categories](#6.2).

**Sources:** [skills/web-design-guidelines/SKILL.md:31-39]() (Referencing categories defined in the external source URL)

## Report Format and Integration

The skill is optimized for developer workflows by providing a terse output format. Each finding is mapped to a specific file and line number, making it easy for agents or developers to jump directly to the issue.

```mermaid
graph LR
    subgraph "Code Entity Space"
        CMD_MD["command.md<br/>(External Rules)"]
        OUTPUT_DEF["Output Format Instructions"]
    end

    subgraph "Execution Output"
        REPORT["Audit Report"]
        FL_FORMAT["file:line - Issue Description"]
    end

    CMD_MD --> OUTPUT_DEF
    OUTPUT_DEF --> REPORT
    REPORT --> FL_FORMAT
```
**Format Definition**: This diagram shows how the output format is controlled by the externally fetched `command.md` rather than the local skill definition.

For details on the report structure and how to use it for automated refactoring, see [Report Format and Integration](#6.3).

**Sources:** [skills/web-design-guidelines/SKILL.md:19-19](), [skills/web-design-guidelines/SKILL.md:29-29]()

## Implementation Details

| Feature | Implementation |
| :--- | :--- |
| **Skill Name** | `web-design-guidelines` |
| **Version** | `1.0.0` |
| **Primary File** | `SKILL.md` |
| **External Dependency** | `command.md` (via GitHub) |
| **Input Argument** | `<file-or-pattern>` |

**Sources:** [skills/web-design-guidelines/SKILL.md:1-8]()

---

