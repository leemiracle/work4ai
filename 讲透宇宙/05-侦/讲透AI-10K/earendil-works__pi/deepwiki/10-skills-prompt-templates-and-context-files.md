<!-- source: DeepWiki mcp.deepwiki.com · repo earendil-works/pi · page 10 Skills, Prompt Templates, and Context Files · fetched 2026-11-19 -->

# Skills, Prompt Templates, and Context Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/coding-agent/docs/skills.md](packages/coding-agent/docs/skills.md)
- [packages/coding-agent/examples/extensions/dynamic-tools.ts](packages/coding-agent/examples/extensions/dynamic-tools.ts)
- [packages/coding-agent/src/core/skills.ts](packages/coding-agent/src/core/skills.ts)
- [packages/coding-agent/src/core/system-prompt.ts](packages/coding-agent/src/core/system-prompt.ts)
- [packages/coding-agent/test/agent-session-dynamic-tools.test.ts](packages/coding-agent/test/agent-session-dynamic-tools.test.ts)
- [packages/coding-agent/test/fixtures/skills/root-skill-preferred/SKILL.md](packages/coding-agent/test/fixtures/skills/root-skill-preferred/SKILL.md)
- [packages/coding-agent/test/fixtures/skills/root-skill-preferred/nested-child/SKILL.md](packages/coding-agent/test/fixtures/skills/root-skill-preferred/nested-child/SKILL.md)
- [packages/coding-agent/test/sdk-session-manager.test.ts](packages/coding-agent/test/sdk-session-manager.test.ts)
- [packages/coding-agent/test/skills.test.ts](packages/coding-agent/test/skills.test.ts)
- [packages/coding-agent/test/system-prompt.test.ts](packages/coding-agent/test/system-prompt.test.ts)

</details>



## Purpose and scope

Skills, prompt templates, and context files are resources that can shape what the agent is told and when it receives that information. This page introduces how those resource types fit together; detailed discovery rules and repository-specific conventions belong in the child pages below. The system-prompt builder accepts tools, guidelines, appended instructions, context files, and skills as inputs, then organizes prompt content into sections. [packages/coding-agent/src/core/system-prompt.ts:9-37]() [packages/coding-agent/src/core/system-prompt.ts:127-166]()

- For details on prompt composition, Skills, context discovery, and overrides, see [System Prompt, Skills, and Context Discovery](#10.1).
- For details on the repository’s project-local `.pi/` conventions and dogfooding setup, see [Project-Local .pi Directory and Dogfooding Setup](#10.2).

Sources: [packages/coding-agent/src/core/system-prompt.ts:9-37]() [packages/coding-agent/src/core/system-prompt.ts:127-166]() [packages/coding-agent/docs/skills.md:3-7]()

## Resource types at a glance

A **Skill** packages focused instructions with optional supporting files. Pi advertises a skill by its name and description, while its full instructions are loaded when relevant. [packages/coding-agent/docs/skills.md:3-5]() [packages/coding-agent/docs/skills.md:41-53]()

**Prompt templates** and **context files** serve different roles in the broader resource model: templates provide reusable prompt material, while context files supply project-specific instructions. The system-prompt API represents context files and skills as distinct inputs; the child pages explain their discovery and use in more detail. [packages/coding-agent/src/core/system-prompt.ts:27-37]() For details, see [System Prompt, Skills, and Context Discovery](#10.1) and [Project-Local .pi Directory and Dogfooding Setup](#10.2).

Sources: [packages/coding-agent/docs/skills.md:3-5]() [packages/coding-agent/docs/skills.md:41-53]() [packages/coding-agent/src/core/system-prompt.ts:27-37]()

### From skill files to prompt content

Title: "Skill Resources and Prompt Representation"

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Description["Skill name and description"]
        Instructions["On-demand skill instructions"]
        Prompt["System prompt"]
    end

    subgraph "Code Entity Space"
        SkillFile["SKILL.md"]
        Loader["loadSkillsFromDir"]
        SkillType["Skill"]
        Builder["buildSystemPromptSections"]
        Formatter["formatSkillsForPrompt"]
    end

    SkillFile --> Loader
    Loader --> SkillType
    SkillType --> Formatter
    Formatter --> Description
    Description --> Prompt
    SkillFile -. "loaded when needed" .-> Instructions
```

Sources: [packages/coding-agent/docs/skills.md:11-22]() [packages/coding-agent/docs/skills.md:41-45]() [packages/coding-agent/src/core/skills.ts:67-85]() [packages/coding-agent/src/core/skills.ts:160-170]() [packages/coding-agent/src/core/system-prompt.ts:5-7]() [packages/coding-agent/src/core/system-prompt.ts:127-142]()

## How resources relate to system prompt composition

`buildSystemPromptSections` accepts prompt configuration, context files, and skills, alongside tool descriptions and guidelines. It creates ordered prompt sections; project context is rendered as project instructions, and the current working directory is also part of the prompt inputs. [packages/coding-agent/src/core/system-prompt.ts:9-37]() [packages/coding-agent/src/core/system-prompt.ts:79-85]() [packages/coding-agent/src/core/system-prompt.ts:127-166]()

This page does not detail file discovery, override precedence, or project-local resource layouts. Those topics are covered in [System Prompt, Skills, and Context Discovery](#10.1) and [Project-Local .pi Directory and Dogfooding Setup](#10.2).

Sources: [packages/coding-agent/src/core/system-prompt.ts:9-37]() [packages/coding-agent/src/core/system-prompt.ts:79-85]() [packages/coding-agent/src/core/system-prompt.ts:127-166]()

### From context inputs to prompt sections

Title: "System Prompt Inputs and Code Entities"

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        ProjectInstructions["Project-specific instructions"]
        ToolGuidance["Tool descriptions and guidelines"]
        PromptText["Custom or appended prompt text"]
        FinalPrompt["Structured system prompt"]
    end

    subgraph "Code Entity Space"
        ContextFiles["BuildSystemPromptOptions.contextFiles"]
        Snippets["toolSnippets and toolGuidelines"]
        Overrides["customPrompt and appendSystemPrompt"]
        BuildSections["buildSystemPromptSections"]
        RenderContext["renderProjectContext"]
    end

    ProjectInstructions --> ContextFiles
    ToolGuidance --> Snippets
    PromptText --> Overrides
    ContextFiles --> RenderContext
    RenderContext --> BuildSections
    Snippets --> BuildSections
    Overrides --> BuildSections
    BuildSections --> FinalPrompt
```

Sources: [packages/coding-agent/src/core/system-prompt.ts:9-37]() [packages/coding-agent/src/core/system-prompt.ts:79-85]() [packages/coding-agent/src/core/system-prompt.ts:127-166]()

## Child pages

- [System Prompt, Skills, and Context Discovery](#10.1) — Composition, skill loading, context discovery, and prompt overrides.
- [Project-Local .pi Directory and Dogfooding Setup](#10.2) — Project-local resources and how maintainers use pi in this repository.

Sources: [packages/coding-agent/src/core/system-prompt.ts:9-37]() [packages/coding-agent/docs/skills.md:41-63]()

---

