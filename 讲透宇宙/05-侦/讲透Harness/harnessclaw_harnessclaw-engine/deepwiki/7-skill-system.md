<!-- source: DeepWiki mcp.deepwiki.com · repo harnessclaw/harnessclaw-engine · page 7 Skill System · fetched 2026-11-13 -->

# Skill System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/protocols/websocket.md](docs/protocols/websocket.md)
- [docs/release-rules.md](docs/release-rules.md)
- [internal/channel/websocket/channel_test.go](internal/channel/websocket/channel_test.go)
- [internal/skill/loader.go](internal/skill/loader.go)

</details>



The **Skill System** provides a framework for extending the engine's capabilities using Markdown-based definitions. Unlike hard-coded tools, skills are "prompt-based commands" that encapsulate system prompts, tool restrictions, and execution contexts. They allow the engine to discover and execute complex workflows defined in simple `SKILL.md` files.

### High-Level Skill Workflow

The lifecycle of a skill involves discovery from the filesystem, parsing of metadata (frontmatter), and registration into a global command registry where they can be invoked by either the user (via `/command`) or the LLM (via the `SkillTool`).

The following diagram illustrates the transition from a physical Markdown file to an executable `PromptCommand`.

**Diagram: Skill Discovery and Transformation**
```mermaid
graph TD
    subgraph "Natural Language Space (Filesystem)"
        A["SKILL.md File"] -- "Parsed by" --> B["skill.Loader"]
        A -- "Contains" --> C["YAML Frontmatter"]
        A -- "Contains" --> D["Markdown Body"]
    end

    subgraph "Code Entity Space (Memory)"
        B -- "Creates" --> E["command.PromptCommand"]
        C -- "Maps to" --> F["skill.Frontmatter struct"]
        D -- "Becomes" --> G["Prompt Template"]
        E -- "Registered in" --> H["command.Registry"]
    end

    F -- "Populates" --> E
    G -- "Stored in" --> E
```
**Sources:** [internal/skill/loader.go:14-20](), [internal/skill/loader.go:155-176](), [internal/skill/loader.go:191-213]()

---

### Skill Definition Format

Skills are defined as Markdown files, typically named `SKILL.md`. They consist of two primary sections:

1.  **YAML Frontmatter**: Metadata defining the skill's identity, allowed tools, argument placeholders, and execution mode (e.g., `context: fork` for sub-agent execution).
2.  **Markdown Body**: The actual instructions or system prompt. This body supports variable substitution for arguments (e.g., `$1`, `${file}`, or `${CLAUDE_SKILL_DIR}`).

| Field | Description | Code Reference |
| :--- | :--- | :--- |
| `name` | The unique identifier for the skill. | [internal/skill/loader.go:167-176]() |
| `allowed-tools` | Restricts which tools the LLM can use during this skill. | [internal/skill/loader.go:205-205]() |
| `arguments` | Defines named placeholders for positional arguments. | [internal/skill/loader.go:210-210]() |
| `context` | Determines if the skill runs inline or spawns a sub-agent (`fork`). | [internal/skill/loader.go:208-208]() |

**Sources:** [internal/skill/loader.go:155-237](), [internal/skill/loader.go:214-230]()

---

### Skill Loading and Discovery

The `skill.Loader` is responsible for scanning configured directories to find skills. It supports both **flat layouts** (`skills/my-skill.md`) and **nested directory layouts** (`skills/category/my-skill/SKILL.md`). 

Key behaviors include:
*   **Symlink Resolution**: The loader evaluates symlinks using `filepath.EvalSymlinks` to ensure the "real path" is used for deduplication.
*   **Deduplication**: If the same skill is found in multiple directories, the "first-wins" principle applies based on the order of directories in the configuration.
*   **Recursive Discovery**: The `discoverSkillEntries` function recursively walks directories to find every instance of `SKILL.md`.

For more details on the loading process and directory traversal, see [Skill Loading and Discovery](#7.1).

**Sources:** [internal/skill/loader.go:42-124](), [internal/skill/loader.go:77-95](), [internal/skill/loader.go:126-152]()

---

### Command Registry and Execution

Once loaded, skills are encapsulated as `command.PromptCommand` objects and stored in the `command.Registry`. The registry acts as the central authority for resolving commands during a session.

When a skill is executed:
1.  **Argument Substitution**: User or LLM-provided arguments are injected into the Markdown body using `SubstituteArguments`.
2.  **Variable Injection**: System variables like `${CLAUDE_SESSION_ID}` and `${CLAUDE_SKILL_DIR}` are resolved during the `GetPromptForCommand` call.
3.  **Tool Transformation**: The `SkillTool` bridge allows the LLM to call these skills as if they were standard tools, enabling recursive capability expansion.

The following diagram shows how the `command.Registry` interacts with the engine components.

**Diagram: Skill Execution and Registry Flow**
```mermaid
graph LR
    subgraph "Engine Components"
        RE["command.Registry"]
        ST["tool.skilltool.SkillTool"]
        QE["engine.QueryEngine"]
    end

    subgraph "Execution Logic"
        SA["skill.SubstituteArguments"]
        PC["command.PromptCommand"]
    end

    QE -- "Invokes" --> ST
    ST -- "FindCommand" --> RE
    RE -- "Returns" --> PC
    PC -- "Uses" --> SA
    SA -- "Generates" --> Prompt["Final System Prompt"]
```
**Sources:** [internal/skill/loader.go:214-230](), [internal/skill/loader.go:97-114]()

For details on how arguments are parsed and how the registry manages command priority, see [Command Registry and Skill Execution](#7.2).

---

### Child Pages

*   **[Skill Loading and Discovery](#7.1)**: Detailed technical breakdown of `skill.Loader`, directory scanning logic, and frontmatter parsing.
*   **[Command Registry and Skill Execution](#7.2)**: Documentation on `command.Registry`, argument substitution rules (`$1` vs `${name}`), and the `SkillTool` execution bridge.

---

