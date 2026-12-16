<!-- source: DeepWiki mcp.deepwiki.com · repo THU-MAIC/OpenMAIC · page 13 Skills System · fetched 2026-11-19 -->

# Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/server/agent-runtime/course-tools.ts](lib/server/agent-runtime/course-tools.ts)
- [lib/server/agent-runtime/import-pptx.ts](lib/server/agent-runtime/import-pptx.ts)
- [lib/server/agent-runtime/material-prompt.ts](lib/server/agent-runtime/material-prompt.ts)
- [lib/server/agent-runtime/runner.ts](lib/server/agent-runtime/runner.ts)
- [skills/agent-runtime/curriculum-planner/SKILL.md](skills/agent-runtime/curriculum-planner/SKILL.md)
- [skills/agent-runtime/stage-design/SKILL.md](skills/agent-runtime/stage-design/SKILL.md)
- [tests/agent-runtime/import-pptx.test.ts](tests/agent-runtime/import-pptx.test.ts)
- [tests/agent-runtime/material-prompt.test.ts](tests/agent-runtime/material-prompt.test.ts)
- [tests/agent-runtime/prompt-prefix-cache.test.ts](tests/agent-runtime/prompt-prefix-cache.test.ts)
- [tests/agent-runtime/run-start.test.ts](tests/agent-runtime/run-start.test.ts)
- [tests/agent-runtime/runner-skills-registration.test.ts](tests/agent-runtime/runner-skills-registration.test.ts)
- [tests/agent-runtime/runner-web-search-registration.test.ts](tests/agent-runtime/runner-web-search-registration.test.ts)
- [tests/agent-runtime/stage-design-recovery-contract.test.ts](tests/agent-runtime/stage-design-recovery-contract.test.ts)

</details>



The Skills System in OpenMAIC is a modular, reusable framework that empowers agent runners with specialized pedagogical strategies and domain-specific operating procedures. By separating core execution logic from instructional methodologies, the framework allows dynamic capability enhancement through declarative skill definitions.

Skills are encapsulated using the structured `SKILL.md` format and loaded into durable agent sessions via the Pro Workbench and agent runtime APIs. This high-level overview outlines how skills are parsed, loaded, and executed, bridging natural language intents to code entities.

---

## Framework Overview

Each skill resides in a designated directory containing a `SKILL.md` file [skills/agent-runtime/stage-design/SKILL.md:1-5](). The file begins with YAML frontmatter defining its identity and invocation attributes, followed by markdown instructions that guide agent reasoning and tool usage.

| Field           | Description                                                                                   |
|-----------------|-----------------------------------------------------------------------------------------------|
| `name`          | Unique identifier used internally for tool calls and registry lookups [skills/agent-runtime/stage-design/SKILL.md:2-3]() |
| `title`         | Human-readable display name rendered in UI components [lib/i18n/workbench.ts:98-140]()           |
| `description`   | Semantic summary guiding the LLM when to discover and activate the skill [skills/agent-runtime/stage-design/SKILL.md:4-5]() |
| `user-invocable`| Boolean flag controlling manual user invocation within the workbench interface [skills/openmaic/SKILL.md:4-5]() |

At runtime, the assistant dynamically resolves user prompts against available skills, injecting relevant instructions into the system prompt. The bridging of natural language space to code entity space is illustrated below:

```mermaid
%% Intent Resolution Pipeline %%
graph TD
  User["User Input (Natural Language Space)"] -- "Semantic Match" --> SkillRegistry["Skill Registry lib/server/agent-runtime/skills.ts"]
  SkillRegistry -- "Loads" --> SkillMD["SKILL.md Files (Code Entity Space)"]

  subgraph "Code Entity Space"
    SkillMD -- "Injected into" --> SystemPrompt["Runner System Prompt lib/server/agent-runtime/runner.ts"]
    SystemPrompt -- "Guides" --> ToolCalls["Agent Tool Calls read_stage, list_scenes"]
    ToolCalls -- "Executed by" --> RuntimeAPI["Agent Runtime API /api/agent/*"]
  end

  subgraph "Natural Language Space"
    User
  end
```

Sources: [skills/agent-runtime/stage-design/SKILL.md:1-5](), [lib/server/agent-runtime/runner.ts:70-78](), [lib/i18n/workbench.ts:98-140]()

---

## Built-in Skill Library

OpenMAIC provides a curated catalog of built-in skills located in `skills/agent-runtime/`. These include foundational workflow managers like `stage-design` and `curriculum-planner`, as well as specialized pedagogical and content creation modules.

For comprehensive documentation covering trigger conditions, step-by-step build sequences, recovery contracts, and pedagogical approaches for each built-in skill, see the child page:

- For details, see [Built-in Skills Library](#13.1)

Sources: [skills/agent-runtime/stage-design/SKILL.md:7-108](), [skills/agent-runtime/curriculum-planner/SKILL.md:7-126]()

---

## Skill Loading and Management

The **Pro Workbench** manages dynamic skill loading during durable agent sessions. Skills are loaded from both the filesystem and user-uploaded stores. The backend parses frontmatter metadata and markdown payloads into `LoadedSkill` objects [lib/server/agent-runtime/runner.ts:70-78]().

Users can inspect, upload, and download skills via the workbench interface. The interaction flow between user actions and backend loaders is depicted below:

```mermaid
%% Workbench Skill Loading Architecture %%
graph TD
  UserAction["User Workbench Action (Natural Language Space)"] -- "Triggers API Request" --> APIEndpoint["/api/agent/skills Endpoint (Code Entity Space)"]
  APIEndpoint -- "Calls" --> SkillLoader["Skill Loader lib/server/agent-runtime/skills.ts"]

  subgraph "Code Entity Space"
    SkillLoader -- "Accesses" --> StorageLayer["@openmaic/storage"]
    StorageLayer -- "Parses to" --> LoadedSkillObj["LoadedSkill Objects"]
    LoadedSkillObj -- "Injected into" --> WorkbenchComponent["Workbench UI Components"]
  end

  subgraph "Natural Language Space"
    UserAction
  end
```

Sources: [lib/server/agent-runtime/runner.ts:70-78](), [lib/i18n/workbench.ts:102-132]()

---

## Skill Authoring

Custom skills extend the system's capabilities by combining custom `SKILL.md` documents with agent tools. Authors define structured instructions, configure dependency patterns (such as relying on `/stage-design` for lesson sequencing), and utilize tools like `create_skill` [lib/server/agent-runtime/runner.ts:39-44]().

For detailed instructions on frontmatter schemas, validation rules, dependency integration, and export workflows, see the child page:

- For details, see [Skill Authoring Guide](#13.2)

```yaml
---
name: custom-pedagogy
title: "Custom Pedagogy Skill"
description: "Implements specialized interactive teaching routines."
user-invocable: true
---
# Custom Pedagogy Instructions
...
```

Sources: [lib/server/agent-runtime/runner.ts:39-44](), [skills/agent-runtime/stage-design/SKILL.md:1-5]()

---

# Summary

The Skills System decouples instructional logic from core execution engines. Through structured `SKILL.md` definitions and dynamic loading in the Pro Workbench, OpenMAIC supports extensible, multi-agent pedagogical workflows.

For deep technical details, consult the child pages:
- [Built-in Skills Library](#13.1)
- [Skill Authoring Guide](#13.2)

Sources:
- [skills/agent-runtime/stage-design/SKILL.md:1-108]()
- [skills/agent-runtime/curriculum-planner/SKILL.md:1-126]()
- [lib/server/agent-runtime/runner.ts:39-78]()
- [lib/i18n/workbench.ts:98-140]()

---

