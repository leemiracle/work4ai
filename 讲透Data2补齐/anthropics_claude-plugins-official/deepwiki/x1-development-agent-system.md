<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/claude-plugins-official · extra page Development Agent System · fetched 2026-11-22 -->

# Development Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/plugin-dev/agents/agent-creator.md](plugins/plugin-dev/agents/agent-creator.md)
- [plugins/plugin-dev/agents/plugin-validator.md](plugins/plugin-dev/agents/plugin-validator.md)
- [plugins/plugin-dev/agents/skill-reviewer.md](plugins/plugin-dev/agents/skill-reviewer.md)
- [plugins/pr-review-toolkit/agents/code-simplifier.md](plugins/pr-review-toolkit/agents/code-simplifier.md)

</details>



## Purpose and Scope

The Development Agent System comprises agents in `plugins/plugin-dev/agents/` and `plugins/pr-review-toolkit/agents/` that help create agent definitions, validate plugin components, review skills, and simplify recently modified code. The primary plugin-development agents are `agent-creator`, `plugin-validator`, and `skill-reviewer`; `code-simplifier` provides adjacent code-quality review. [plugins/plugin-dev/agents/agent-creator.md:1-4](), [plugins/plugin-dev/agents/plugin-validator.md:1-4](), [plugins/plugin-dev/agents/skill-reviewer.md:1-4](), [plugins/pr-review-toolkit/agents/code-simplifier.md:1-4]()

Sources: [plugins/plugin-dev/agents/agent-creator.md:1-4](), [plugins/plugin-dev/agents/plugin-validator.md:1-4](), [plugins/plugin-dev/agents/skill-reviewer.md:1-4](), [plugins/pr-review-toolkit/agents/code-simplifier.md:1-4]()

---

## System Architecture

The agents are Markdown definitions with YAML frontmatter and instruction bodies. Their descriptions provide natural-language triggering guidance and examples; their bodies specify responsibilities, workflows, quality criteria, and output formats. The definitions describe intended agent behavior and tool use; they do not establish a separate executable orchestration service. [plugins/plugin-dev/agents/agent-creator.md:1-35](), [plugins/plugin-dev/agents/agent-creator.md:37-74](), [plugins/plugin-dev/agents/plugin-validator.md:1-39](), [plugins/plugin-dev/agents/skill-reviewer.md:1-38](), [plugins/pr-review-toolkit/agents/code-simplifier.md:1-43]()

Sources: [plugins/plugin-dev/agents/agent-creator.md:1-74](), [plugins/plugin-dev/agents/plugin-validator.md:1-39](), [plugins/plugin-dev/agents/skill-reviewer.md:1-38](), [plugins/pr-review-toolkit/agents/code-simplifier.md:1-43]()

### Development Agent Data Flow

The diagram connects user requests and development tasks to the agent-definition files that describe how each agent should respond. The arrows represent documented triggering and intended behavior, not function calls between agent files. [plugins/plugin-dev/agents/agent-creator.md:4-31](), [plugins/plugin-dev/agents/agent-creator.md:41-74](), [plugins/plugin-dev/agents/plugin-validator.md:4-32](), [plugins/plugin-dev/agents/plugin-validator.md:49-135](), [plugins/plugin-dev/agents/skill-reviewer.md:4-32](), [plugins/plugin-dev/agents/skill-reviewer.md:47-105](), [plugins/pr-review-toolkit/agents/code-simplifier.md:4-40](), [plugins/pr-review-toolkit/agents/code-simplifier.md:45-88]()

**Diagram: Development requests mapped to agent definitions**

```mermaid
flowchart TD
    UserRequest["Natural language request or development task"]

    subgraph "Agent definitions"
        AC["agent-creator<br/>plugins/plugin-dev/agents/agent-creator.md"]
        PV["plugin-validator<br/>plugins/plugin-dev/agents/plugin-validator.md"]
        SR["skill-reviewer<br/>plugins/plugin-dev/agents/skill-reviewer.md"]
        CS["code-simplifier<br/>plugins/pr-review-toolkit/agents/code-simplifier.md"]
    end

    UserRequest -->|"create or generate an agent"| AC
    UserRequest -->|"validate plugin or component"| PV
    UserRequest -->|"review a skill"| SR
    UserRequest -->|"simplify recently modified code"| CS

    AC -->|"agent definition guidance"| AgentFiles["agents/[identifier].md"]
    PV -->|"checks described in instructions"| PluginFiles["plugin manifest and component files"]
    SR -->|"review guidance"| SkillFiles["SKILL.md and supporting files"]
    CS -->|"refinement guidance"| ModifiedCode["recently modified code"]
```

Sources: [plugins/plugin-dev/agents/agent-creator.md:4-31](), [plugins/plugin-dev/agents/agent-creator.md:41-74](), [plugins/plugin-dev/agents/plugin-validator.md:4-32](), [plugins/plugin-dev/agents/plugin-validator.md:49-135](), [plugins/plugin-dev/agents/skill-reviewer.md:4-32](), [plugins/plugin-dev/agents/skill-reviewer.md:47-105](), [plugins/pr-review-toolkit/agents/code-simplifier.md:4-40](), [plugins/pr-review-toolkit/agents/code-simplifier.md:45-88]()

### Natural-Language Triggers and Code Entities

Agent descriptions connect user language to named agent definitions. `agent-creator` covers requests to create or generate an agent; `plugin-validator` covers explicit validation and proactive checks after plugin changes; `skill-reviewer` covers skill review requests and proactive review after skill creation or modification. [plugins/plugin-dev/agents/agent-creator.md:2-31](), [plugins/plugin-dev/agents/plugin-validator.md:2-32](), [plugins/plugin-dev/agents/skill-reviewer.md:2-32]()

**Diagram: User phrases mapped to agent names and definition files**

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        CreatePhrase["create an agent / generate an agent"]
        ValidatePhrase["validate my plugin / check plugin structure"]
        ReviewPhrase["review my skill / check skill quality"]
    end

    subgraph "Code Entity Space"
        AgentCreator["agent-creator"]
        PluginValidator["plugin-validator"]
        SkillReviewer["skill-reviewer"]
        AgentCreatorFile["plugins/plugin-dev/agents/agent-creator.md"]
        PluginValidatorFile["plugins/plugin-dev/agents/plugin-validator.md"]
        SkillReviewerFile["plugins/plugin-dev/agents/skill-reviewer.md"]
    end

    CreatePhrase --> AgentCreator --> AgentCreatorFile
    ValidatePhrase --> PluginValidator --> PluginValidatorFile
    ReviewPhrase --> SkillReviewer --> SkillReviewerFile
```

Sources: [plugins/plugin-dev/agents/agent-creator.md:2-31](), [plugins/plugin-dev/agents/plugin-validator.md:2-32](), [plugins/plugin-dev/agents/skill-reviewer.md:2-32]()

### Agent instructions mapped to validation entities

The `plugin-validator` instructions name plugin paths and component formats to inspect, including `.claude-plugin/plugin.json`, `commands/**/*.md`, `agents/**/*.md`, `skills/*/SKILL.md`, `hooks/hooks.json`, and MCP configuration. They also recommend using `validate-agent.sh` and `validate-hook-schema.sh` where applicable; the supplied agent file describes those utilities but does not contain their implementations. [plugins/plugin-dev/agents/plugin-validator.md:49-74](), [plugins/plugin-dev/agents/plugin-validator.md:76-96](), [plugins/plugin-dev/agents/plugin-validator.md:98-123]()

**Diagram: `plugin-validator` checks mapped to named plugin paths**

```mermaid
flowchart TD
    Request["validate my plugin"]
    Agent["plugin-validator"]
    Definition["plugins/plugin-dev/agents/plugin-validator.md"]

    Manifest[".claude-plugin/plugin.json"]
    Commands["commands/**/*.md"]
    Agents["agents/**/*.md"]
    Skills["skills/*/SKILL.md"]
    Hooks["hooks/hooks.json"]
    MCP[".mcp.json or mcpServers"]
    AgentUtility["validate-agent.sh"]
    HookUtility["validate-hook-schema.sh"]

    Request --> Agent --> Definition
    Definition --> Manifest
    Definition --> Commands
    Definition --> Agents
    Definition --> Skills
    Definition --> Hooks
    Definition --> MCP
    Agents --> AgentUtility
    Hooks --> HookUtility
```

Sources: [plugins/plugin-dev/agents/plugin-validator.md:49-74](), [plugins/plugin-dev/agents/plugin-validator.md:76-96](), [plugins/plugin-dev/agents/plugin-validator.md:98-123]()

---

## agent-creator: AI-Assisted Agent Generation

`agent-creator` translates a user’s requested agent behavior into an agent configuration. Its instructions cover intent extraction, persona and prompt design, triggering examples, configuration choices, writing the agent file, and summarizing the result for the user. [plugins/plugin-dev/agents/agent-creator.md:37-74](), [plugins/plugin-dev/agents/agent-creator.md:75-130]()

Sources: [plugins/plugin-dev/agents/agent-creator.md:37-74](), [plugins/plugin-dev/agents/agent-creator.md:75-130]()

### Agent File Structure Generation

The agent’s instructions specify a Markdown file under `agents/[identifier].md`, with YAML frontmatter followed by a system prompt. The configuration fields and selection guidance are summarized below. [plugins/plugin-dev/agents/agent-creator.md:102-123]()

| Component | Field | Guidance |
|---|---|---|
| Identifier | `name` | Lowercase letters, numbers, and hyphens; typically 2–4 words. The process further specifies 3–50 characters. [plugins/plugin-dev/agents/agent-creator.md:61-66](), [plugins/plugin-dev/agents/agent-creator.md:79-81]() |
| Triggers | `description` | Begin with “Use this agent when...” and provide 2–4 `<example>` blocks. [plugins/plugin-dev/agents/agent-creator.md:68-74](), [plugins/plugin-dev/agents/agent-creator.md:79-93]() |
| Model | `model` | Use `inherit` by default unless the user specifies otherwise; the guidance also suggests `sonnet` for complex agents and `haiku` for simple ones. [plugins/plugin-dev/agents/agent-creator.md:102-104]() |
| Visual identifier | `color` | Select from `blue`, `cyan`, `green`, `yellow`, `red`, or `magenta`, according to the stated purpose mapping. [plugins/plugin-dev/agents/agent-creator.md:104-109]() |
| Tool access | `tools` | Recommend the minimal set needed, or omit the field for full access. [plugins/plugin-dev/agents/agent-creator.md:110]() |
| Instructions | Markdown body | Include role and expertise, responsibilities, process, quality standards, output format, and edge-case handling. [plugins/plugin-dev/agents/agent-creator.md:94-100]() |

Sources: [plugins/plugin-dev/agents/agent-creator.md:61-74](), [plugins/plugin-dev/agents/agent-creator.md:79-123]()

### AI-Assisted Generation Workflow

The documented workflow transforms a request into a file and a user-facing summary:

1. **Extract core intent.** Identify the purpose, responsibilities, success criteria, and relevant project context, including instructions in `CLAUDE.md`. For code-review agents, assume the scope is recently written code unless the user requests broader coverage. [plugins/plugin-dev/agents/agent-creator.md:39-45]()
2. **Design the persona and system prompt.** Specify expertise, boundaries, methods, edge-case handling, output expectations, and project conventions. [plugins/plugin-dev/agents/agent-creator.md:45-59]()
3. **Set identity and triggers.** Choose a concise identifier, write triggering conditions, and create 2–4 examples showing different phrasings and explicit or proactive triggering. [plugins/plugin-dev/agents/agent-creator.md:61-93]()
4. **Choose model, color, and tools.** Follow the guidance for model selection, color purpose, and minimal tool access. [plugins/plugin-dev/agents/agent-creator.md:102-110]()
5. **Write the agent file and explain it.** The instructions call for creating `agents/[identifier].md`, then summarizing what it does, when it triggers, where it is saved, and how to test it. The agent also recommends validating the plugin with `plugin-validator`. [plugins/plugin-dev/agents/agent-creator.md:112-130]()

Sources: [plugins/plugin-dev/agents/agent-creator.md:39-59](), [plugins/plugin-dev/agents/agent-creator.md:61-93](), [plugins/plugin-dev/agents/agent-creator.md:102-130]()

---

## plugin-validator: Structural Verification

`plugin-validator` is instructed to inspect plugin structure, manifest configuration, component files, naming and organization, common issues, and security concerns. Its output format distinguishes critical issues from warnings and includes a component summary, positive findings, recommendations, and an overall assessment. [plugins/plugin-dev/agents/plugin-validator.md:39-47](), [plugins/plugin-dev/agents/plugin-validator.md:136-173]()

Sources: [plugins/plugin-dev/agents/plugin-validator.md:39-47](), [plugins/plugin-dev/agents/plugin-validator.md:136-173]()

### Validation Pipeline

The validation process starts by locating the plugin root, then checks its manifest and component directories before assessing component files, organization, and security. The definition describes checks to perform and utilities that may be used; it does not define a separate validation runner. [plugins/plugin-dev/agents/plugin-validator.md:49-74](), [plugins/plugin-dev/agents/plugin-validator.md:76-135]()

**Diagram: `plugin-validator` instruction sequence**

```mermaid
flowchart LR
    Root["Locate plugin root"]
    Manifest["Check .claude-plugin/plugin.json"]
    Structure["Inspect component directories"]
    Components["Validate commands, agents, skills, hooks, and MCP"]
    Organization["Check file organization"]
    Security["Check for security issues"]
    Report["Produce categorized validation report"]

    Root --> Manifest --> Structure --> Components --> Organization --> Security --> Report
```

Sources: [plugins/plugin-dev/agents/plugin-validator.md:49-74](), [plugins/plugin-dev/agents/plugin-validator.md:76-135](), [plugins/plugin-dev/agents/plugin-validator.md:136-173]()

### Key Validation Logic

- **Manifest:** Check JSON syntax, required `name`, kebab-case naming, optional fields such as `version`, `description`, `author`, and `mcpServers`, and unknown fields. The instructions say unknown fields should produce a warning rather than an automatic failure. [plugins/plugin-dev/agents/plugin-validator.md:56-65]()
- **Commands:** Find `commands/**/*.md`; check for YAML frontmatter, `description`, `argument-hint` format when present, `allowed-tools` as an array when present, Markdown content, and naming conflicts. [plugins/plugin-dev/agents/plugin-validator.md:76-84]()
- **Agents:** Find `agents/**/*.md`; use `validate-agent.sh` from the agent-development skill or perform manual checks for frontmatter, naming, examples, supported model and color values, and a substantial system prompt. [plugins/plugin-dev/agents/plugin-validator.md:86-96]()
- **Skills:** Find `skills/*/SKILL.md`; check for the file, `name` and `description` frontmatter, concise description, supporting directories, and valid file references. [plugins/plugin-dev/agents/plugin-validator.md:98-105]()
- **Hooks:** Inspect `hooks/hooks.json`; use `validate-hook-schema.sh` from the hook-development skill or manually check JSON syntax, event names, `matcher` and `hooks` entries, hook type, and script references using `${CLAUDE_PLUGIN_ROOT}`. [plugins/plugin-dev/agents/plugin-validator.md:107-115]()
- **MCP configuration:** Check `.mcp.json` or manifest `mcpServers`; the instructions specify `command` for stdio and `url` for sse/http/ws configurations, plus portability checks for `${CLAUDE_PLUGIN_ROOT}`. [plugins/plugin-dev/agents/plugin-validator.md:116-123]()
- **Organization and security:** Check README coverage, unnecessary files, `.gitignore` where needed, license presence, hardcoded credentials, insecure MCP URLs, hook risks, and secrets in examples. [plugins/plugin-dev/agents/plugin-validator.md:124-135]()

Sources: [plugins/plugin-dev/agents/plugin-validator.md:56-65](), [plugins/plugin-dev/agents/plugin-validator.md:76-84](), [plugins/plugin-dev/agents/plugin-validator.md:86-105](), [plugins/plugin-dev/agents/plugin-validator.md:107-123](), [plugins/plugin-dev/agents/plugin-validator.md:124-135]()

### Validation Report

The prescribed report identifies the plugin and its location, summarizes pass/fail status, groups critical issues and warnings, counts components, and concludes with positive findings, recommendations, and an overall assessment. The instructions also specify how to handle minimal plugins, empty directories, unknown manifest fields, multiple errors, missing plugins, and corrupted files. [plugins/plugin-dev/agents/plugin-validator.md:143-181]()

Sources: [plugins/plugin-dev/agents/plugin-validator.md:143-181]()

---

## Specialized Review Agents

The same development-agent area includes agents for code simplification and skill quality review. These have distinct scopes: `code-simplifier` focuses on recently modified code, while `skill-reviewer` evaluates skill descriptions, content, and progressive disclosure. [plugins/pr-review-toolkit/agents/code-simplifier.md:43-88](), [plugins/plugin-dev/agents/skill-reviewer.md:38-105]()

Sources: [plugins/pr-review-toolkit/agents/code-simplifier.md:43-88](), [plugins/plugin-dev/agents/skill-reviewer.md:38-105]()

### code-simplifier

`code-simplifier` aims to improve clarity, consistency, and maintainability while preserving behavior. Its description recommends invoking it after coding work, bug fixes, or performance changes; its instructions limit the default scope to code recently modified or touched in the current session. [plugins/pr-review-toolkit/agents/code-simplifier.md:4-40](), [plugins/pr-review-toolkit/agents/code-simplifier.md:45-48](), [plugins/pr-review-toolkit/agents/code-simplifier.md:77-88]()

Its project-style guidance includes using ES modules, preferring the `function` keyword, adding explicit return types to top-level functions, following React component patterns, maintaining naming conventions, and avoiding nested ternaries. It also cautions against over-simplification and prioritizing fewer lines over readability. [plugins/pr-review-toolkit/agents/code-simplifier.md:49-75]()

Sources: [plugins/pr-review-toolkit/agents/code-simplifier.md:4-40](), [plugins/pr-review-toolkit/agents/code-simplifier.md:45-88]()

### skill-reviewer

`skill-reviewer` is intended for explicit skill-review requests and can be triggered proactively after skill creation or modification. It reviews structure, description quality and triggering effectiveness, progressive disclosure, adherence to `skill-creator` practices, and specific improvement recommendations. [plugins/plugin-dev/agents/skill-reviewer.md:4-45]()

Its process checks the skill’s `SKILL.md` frontmatter and body, supporting directories, description, content quality, progressive disclosure, referenced files, and issues categorized by severity. [plugins/plugin-dev/agents/skill-reviewer.md:47-97]()

- **Description:** Look for specific trigger phrases, third-person phrasing, concrete scenarios, appropriate length, and example triggers. The guidance gives a preferred description range of 50–500 characters. [plugins/plugin-dev/agents/skill-reviewer.md:60-66]()
- **Content:** Assess a target body length of 1,000–3,000 words, imperative or infinitive writing, clear organization, and concrete guidance. [plugins/plugin-dev/agents/skill-reviewer.md:67-72]()
- **Progressive disclosure:** Keep essential information in `SKILL.md`; place detailed material in `references/`, working examples in `examples/`, and utilities in `scripts/`, with clear pointers from the skill file. [plugins/plugin-dev/agents/skill-reviewer.md:73-83]()
- **Output:** Produce a review with summary, description analysis, content quality, progressive-disclosure assessment, severity-grouped issues, positive aspects, overall rating, and prioritized recommendations. [plugins/plugin-dev/agents/skill-reviewer.md:107-175]()

Sources: [plugins/plugin-dev/agents/skill-reviewer.md:4-45](), [plugins/plugin-dev/agents/skill-reviewer.md:47-97](), [plugins/plugin-dev/agents/skill-reviewer.md:99-105](), [plugins/plugin-dev/agents/skill-reviewer.md:107-181]()

---

## Agent Configuration Standards

`agent-creator` defines reusable guidance for agent identifiers, descriptions, examples, system prompts, model selection, colors, and tool access. These are creation recommendations; the individual agent files show concrete configurations that may differ according to their roles. [plugins/plugin-dev/agents/agent-creator.md:61-74](), [plugins/plugin-dev/agents/agent-creator.md:79-110](), [plugins/plugin-dev/agents/agent-creator.md:132-140]()

Sources: [plugins/plugin-dev/agents/agent-creator.md:61-74](), [plugins/plugin-dev/agents/agent-creator.md:79-110](), [plugins/plugin-dev/agents/agent-creator.md:132-140]()

### UI Color Mapping

The agent-creation instructions associate colors with broad purposes. The included agent definitions use `magenta` for `agent-creator`, `yellow` for `plugin-validator`, and `cyan` for `skill-reviewer`; `code-simplifier` does not specify a color in its supplied frontmatter. [plugins/plugin-dev/agents/agent-creator.md:32-35](), [plugins/plugin-dev/agents/plugin-validator.md:34-36](), [plugins/plugin-dev/agents/skill-reviewer.md:33-35](), [plugins/pr-review-toolkit/agents/code-simplifier.md:1-41]()

| Color | Suggested purpose |
|---|---|
| `blue` / `cyan` | Analysis or review. [plugins/plugin-dev/agents/agent-creator.md:104-106]() |
| `green` | Generation or creation. [plugins/plugin-dev/agents/agent-creator.md:106-107]() |
| `yellow` | Validation or caution. [plugins/plugin-dev/agents/agent-creator.md:107-108]() |
| `red` | Security or critical work. [plugins/plugin-dev/agents/agent-creator.md:108-109]() |
| `magenta` | Transformation or creative work. [plugins/plugin-dev/agents/agent-creator.md:109]() |

Sources: [plugins/plugin-dev/agents/agent-creator.md:104-109](), [plugins/plugin-dev/agents/plugin-validator.md:34-36](), [plugins/plugin-dev/agents/skill-reviewer.md:33-35]()

### Trigger Scenarios (When to Invoke)

The descriptions provide examples of explicit and proactive triggering, and `agent-creator` instructs generated agents to include examples that explain why a scenario should trigger the agent. [plugins/plugin-dev/agents/agent-creator.md:68-74](), [plugins/plugin-dev/agents/agent-creator.md:79-93]()

- **Explicit creation requests:** Requests such as “create an agent” or descriptions of desired agent functionality match `agent-creator`’s stated triggers. [plugins/plugin-dev/agents/agent-creator.md:4-31]()
- **Plugin validation requests or changes:** `plugin-validator` describes explicit validation requests and proactive checks after plugin creation or component changes. [plugins/plugin-dev/agents/plugin-validator.md:4-32]()
- **Skill review requests or changes:** `skill-reviewer` describes explicit review requests and proactive review after skill creation or modification. [plugins/plugin-dev/agents/skill-reviewer.md:4-32]()
- **Recently modified code:** `code-simplifier` describes automatic refinement after coding tasks and limits its default scope to recently modified code. [plugins/pr-review-toolkit/agents/code-simplifier.md:4-40](), [plugins/pr-review-toolkit/agents/code-simplifier.md:77-88]()

Sources: [plugins/plugin-dev/agents/agent-creator.md:4-31](), [plugins/plugin-dev/agents/agent-creator.md:68-93](), [plugins/plugin-dev/agents/plugin-validator.md:4-32](), [plugins/plugin-dev/agents/skill-reviewer.md:4-32](), [plugins/pr-review-toolkit/agents/code-simplifier.md:4-40](), [plugins/pr-review-toolkit/agents/code-simplifier.md:77-88]()

---

