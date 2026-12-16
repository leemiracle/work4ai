<!-- source: DeepWiki mcp.deepwiki.com · repo github/awesome-copilot · page 5 Prompt Files System · fetched 2026-11-19 -->

# Prompt Files System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [eng/constants.mjs](eng/constants.mjs)
- [eng/generate-website-data.mjs](eng/generate-website-data.mjs)
- [eng/update-readme.mjs](eng/update-readme.mjs)
- [eng/yaml-parser.mjs](eng/yaml-parser.mjs)
- [extensions/external.json](extensions/external.json)
- [website/scripts/a11y-audit.mjs](website/scripts/a11y-audit.mjs)
- [website/src/content/docs/learning-hub/agentic-workflows.md](website/src/content/docs/learning-hub/agentic-workflows.md)
- [website/src/content/docs/learning-hub/agents-and-subagents.md](website/src/content/docs/learning-hub/agents-and-subagents.md)
- [website/src/content/docs/learning-hub/automating-with-hooks.md](website/src/content/docs/learning-hub/automating-with-hooks.md)
- [website/src/content/docs/learning-hub/before-after-customization-examples.md](website/src/content/docs/learning-hub/before-after-customization-examples.md)
- [website/src/content/docs/learning-hub/building-custom-agents.md](website/src/content/docs/learning-hub/building-custom-agents.md)
- [website/src/content/docs/learning-hub/copilot-configuration-basics.md](website/src/content/docs/learning-hub/copilot-configuration-basics.md)
- [website/src/content/docs/learning-hub/creating-effective-skills.md](website/src/content/docs/learning-hub/creating-effective-skills.md)
- [website/src/content/docs/learning-hub/defining-custom-instructions.md](website/src/content/docs/learning-hub/defining-custom-instructions.md)
- [website/src/content/docs/learning-hub/github-copilot-terminology-glossary.md](website/src/content/docs/learning-hub/github-copilot-terminology-glossary.md)
- [website/src/content/docs/learning-hub/installing-and-using-plugins.md](website/src/content/docs/learning-hub/installing-and-using-plugins.md)
- [website/src/content/docs/learning-hub/understanding-copilot-context.md](website/src/content/docs/learning-hub/understanding-copilot-context.md)
- [website/src/content/docs/learning-hub/understanding-mcp-servers.md](website/src/content/docs/learning-hub/understanding-mcp-servers.md)
- [website/src/content/docs/learning-hub/using-copilot-coding-agent.md](website/src/content/docs/learning-hub/using-copilot-coding-agent.md)
- [website/src/content/docs/learning-hub/what-are-agents-skills-instructions.md](website/src/content/docs/learning-hub/what-are-agents-skills-instructions.md)
- [website/src/pages/extension/[id].astro](website/src/pages/extension/[id].astro)
- [website/src/pages/extensions.astro](website/src/pages/extensions.astro)
- [website/src/scripts/pages/card-render.ts](website/src/scripts/pages/card-render.ts)
- [website/src/scripts/pages/extensions-render.ts](website/src/scripts/pages/extensions-render.ts)
- [website/src/scripts/pages/extensions.ts](website/src/scripts/pages/extensions.ts)

</details>



The Prompt Files System enables the creation of reusable prompt templates with structured inputs, workflows, and output expectations. Prompt files (`*.prompt.md`) are markdown documents stored in `.github/prompts/` that users invoke explicitly via `/command-name` in VS Code Copilot Chat to execute predefined workflows with variable parameters.

Unlike Custom Agents ([Custom Agents](#2)) which define AI personas, or Custom Instructions ([Custom Instructions](#4)) which apply automatically to file patterns, prompts are explicitly invoked workflow templates that accept user inputs and execute multi-step processes.

**Sources**: [instructions/prompt.instructions.md:1-89](), [instructions/prompt.instructions.md:36-39]()

## Prompt Architecture and Guidelines

### File Structure and Storage

Prompt files are markdown documents with YAML frontmatter stored in the `.github/prompts/` directory. They use kebab-case naming with the `.prompt.md` extension.

```mermaid
graph TB
    PromptFile["generate-api-docs.prompt.md"]
    Frontmatter["---<br/>description: 'Generate API docs'<br/>name: 'api-docs'<br/>agent: 'agent'<br/>tools: ['codebase', 'edit']<br/>---"]
    Body["# Generate API Documentation<br/><br/>## Mission<br/>## Scope & Preconditions<br/>## Inputs<br/>## Workflow<br/>## Output Expectations<br/>## Quality Assurance"]
    
    PromptFile --> Frontmatter
    PromptFile --> Body
    
    Storage[".github/prompts/"]
    VSCode["VS Code Discovery"]
    QuickPick["Quick Pick UI<br/>(Ctrl/Cmd+Shift+P)"]
    ChatInvoke["Chat: /api-docs"]
    
    Storage --> VSCode
    VSCode --> QuickPick
    QuickPick --> ChatInvoke
    
    Frontmatter -.configures.-> Agent["agent mode"]
    Frontmatter -.enables.-> Tools["codebase, edit tools"]
```

**Diagram: Prompt file structure and discovery in `.github/prompts/`**

**Sources**: [instructions/prompt.instructions.md:36-39](), [instructions/prompt.instructions.md:16-31]()

### When to Use Prompt Files vs Other Systems

| Use Case | System | Rationale |
|----------|--------|-----------|
| Repeatable workflow with variable inputs | **Prompt File** | Supports `${input:}` parameters |
| AI persona with specialized expertise | Custom Agent | Broader scope, persistent persona |
| Coding standards applied automatically | Custom Instructions | Pattern-based automatic application via `applyTo` |
| Self-contained task bundle with assets | Agent Skill | Includes bundled scripts, templates, references |
| Multi-step process with quality checks | **Prompt File** | Structured workflow with validation steps |
| Repository-specific automation | **Prompt File** | Repository-scoped, explicit invocation |

**Sources**: [instructions/prompt.instructions.md:1-89](), [website/src/content/docs/learning-hub/copilot-configuration-basics.md:36-47]()

### Execution Context

The `agent` and `tools` frontmatter fields control execution context:

| Field | Default Behavior | Override Behavior |
|-------|------------------|-------------------|
| `agent` | Inherits current agent | Switches to specified agent (`ask`, `edit`, `agent`, or custom) |
| `model` | Uses user's selected model | Forces specific model (e.g., `gpt-4o`) |
| `tools` | Inherits from chat mode | Enables specific tool set (e.g., `['codebase', 'terminal']`) |

**Agent auto-upgrade rule**: If `tools` are specified and the current agent is `ask` or `edit`, the agent automatically becomes `agent`.

**Sources**: [instructions/prompt.instructions.md:16-35](), [website/src/content/docs/learning-hub/building-custom-agents.md:88-99]()

## Prompt File Format and Quality Standards

### Frontmatter Schema

Every `*.prompt.md` file must include YAML frontmatter delimited by `---` markers.

| Field | Required | Type | Description |
|-------|----------|------|-------------|
| `description` | Recommended | String | Single sentence describing actionable outcome |
| `name` | Optional | String | Chat command name (defaults to filename without `.prompt.md`) |
| `agent` | Recommended | String | `ask`, `edit`, `agent`, or custom agent name |
| `model` | Optional | String | Specific model (e.g., `gpt-4o`, `claude-3-5-sonnet`) |
| `tools` | Optional | Array | Available tools: `codebase`, `edit`, `terminal`, `github`, etc. |
| `argument-hint` | Optional | String | Hint text displayed in chat input |

**Sources**: [instructions/prompt.instructions.md:16-31](), [website/src/content/docs/learning-hub/building-custom-agents.md:59-86]()

### File Naming Convention

The filename (minus `.prompt.md` extension) becomes the default Chat command unless overridden by the `name` frontmatter field.

| Rule | Example | Invocation |
|------|---------|------------|
| Extension: `.prompt.md` | `generate-readme.prompt.md` | `/generate-readme` |
| Case: kebab-case | `conventional-commit.prompt.md` | `/conventional-commit` |
| Action-oriented | `git-flow-branch-creator.prompt.md` | `/git-flow-branch-creator` |
| Storage: `.github/prompts/` | `.github/prompts/java-refactoring.prompt.md` | `/java-refactoring` |

**Sources**: [instructions/prompt.instructions.md:36-39](), [eng/generate-website-data.mjs:68-76]()

### Body Structure

The markdown body must follow a six-section structure to ensure consistency and clarity for the LLM:

```mermaid
graph LR
    H1["# Heading<br/>(for Quick Pick search)"]
    Mission["## Mission<br/>(purpose)"]
    Scope["## Scope & Preconditions<br/>(boundaries)"]
    Inputs["## Inputs<br/>(variables)"]
    Workflow["## Workflow<br/>(steps)"]
    Output["## Output Expectations<br/>(format)"]
    QA["## Quality Assurance<br/>(validation)"]
    
    H1 --> Mission
    Mission --> Scope
    Scope --> Inputs
    Inputs --> Workflow
    Workflow --> Output
    Output --> QA
```

**Diagram: Required section flow in prompt body**

**Sources**: [instructions/prompt.instructions.md:40-45](), [eng/update-readme.mjs:143-180]()

### Input Variable Syntax

Prompts support parameterization via variable syntax, allowing users to provide context at invocation time:

| Syntax | Type | Example | Usage |
|--------|------|---------|-------|
| `${input:varName:default}` | User input | `${input:targetFile:src/main.ts}` | Prompt user for value with default |
| `${selection}` | Editor selection | Text currently selected in editor | Use selected code as context |
| `${file}` | Active file | Currently open file path | Operate on active file |
| `${workspaceFolder}` | Workspace root | Repository root directory | Build relative paths |

**Sources**: [instructions/prompt.instructions.md:46-50]()

### Build System Integration

Prompt files are discovered directly by the IDE from the `.github/prompts/` directory. While the build system contains logic to parse them (e.g., `parseFrontmatter` in `eng/yaml-parser.mjs`), they are primarily handled as local workspace configurations.

```mermaid
graph TD
    subgraph "IDE Runtime Space"
        IDE["VS Code / Copilot CLI"]
        Discovery["Prompt Scanner"]
        Invoke["/command invocation"]
    end

    subgraph "Code Entity Space"
        Dir[".github/prompts/"]
        File["*.prompt.md"]
        Parser["eng/yaml-parser.mjs:parseFrontmatter"]
    end

    Dir --> File
    Discovery -- "scans" --> Dir
    File -- "parsed by" --> Parser
    IDE -- "provides UI for" --> Invoke
    Invoke -- "executes" --> File
```

**Diagram: Prompt System Bridge (IDE to Code Entities)**

**Sources**: [eng/yaml-parser.mjs:17-57](), [eng/update-readme.mjs:143-192](), [website/src/content/docs/learning-hub/copilot-configuration-basics.md:152-172]()

## Detailed Guides

For more information on specific aspects of the prompt system, see the following child pages:

- **[Prompt Architecture and Guidelines](#5.1)**: Explains the purpose of prompt files, when to use them vs agents/skills, and the overall architecture of the prompt system.
- **[Prompt File Format and Quality Standards](#5.2)**: Details prompt file frontmatter (description, agent, tools, model), body structure (Mission, Scope, Inputs, Workflow, Output, QA), and input variable syntax.
- **[Task-Specific Prompts](#5.3)**: Showcases example prompts like `conventional-commit`, `git-flow-branch-creator`, `java-refactoring`, and `memory-merger` with their use cases.

**Sources**: [CONTRIBUTING.md:62-90](), [AGENTS.md:57-84]()

---

