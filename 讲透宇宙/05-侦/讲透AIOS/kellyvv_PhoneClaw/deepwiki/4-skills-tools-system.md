<!-- source: DeepWiki mcp.deepwiki.com · repo kellyvv/PhoneClaw · page 4 Skills & Tools System · fetched 2026-11-16 -->

# Skills & Tools System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agent/AgentEngine.swift](Agent/AgentEngine.swift)
- [Agent/Engine/Router.swift](Agent/Engine/Router.swift)
- [Agent/Engine/ToolChain.swift](Agent/Engine/ToolChain.swift)

</details>



The **Skills & Tools System** is the architectural layer that bridges the LLM's natural language intent with native iOS capabilities. It defines a modular framework where high-level "Skills" (defined in Markdown) encapsulate one or more "Tools" (implemented in Swift). This system enables PhoneClaw to perform actions like managing calendars, searching contacts, or interacting with the clipboard while maintaining a clean separation between prompt engineering and native code.

## System Architecture

The system operates through three primary layers: the **Skill Registry**, which handles discovery and metadata; the **Tool Registry**, which manages the execution of native handlers; and the **Agent Engine**, which orchestrates the transition from user intent to tool execution.

### Natural Language to Code Mapping
The following diagram illustrates how a user's natural language request is mapped through the system entities to reach native Swift code.

**Intent Resolution Flow**
```mermaid
graph TD
    User["User Input"] -- "Matches triggers/tools" --> SR["SkillRegistry"]
    SR -- "Loads definition" --> SM["SKILL.md (Metadata)"]
    
    subgraph "Natural Language Space"
    SM -- "Defines" --> Triggers["Triggers (e.g., 'remind me')"]
    SM -- "Lists" --> AllowedTools["Allowed Tools (e.g., 'reminders-add')"]
    end

    subgraph "Code Entity Space"
    AllowedTools -- "Maps to" --> RT["RegisteredTool (Swift)"]
    RT -- "Invokes" --> TH["Native Tool Handler"]
    TH -- "Interacts with" --> iOS["iOS Frameworks (EventKit, etc.)"]
    end

    AgentEngine["AgentEngine.swift"] -- "Coordinates" --> SR
    AgentEngine -- "Calls" --> TR["ToolRegistry.swift"]
    TR -- "Lookup" --> RT
```
Sources: [Agent/Engine/Router.swift:20-59](), [Agent/Engine/ToolChain.swift:26-38](), [Agent/Skills/SkillRegistry.swift:14-45]()

## Skill Definitions (SKILL.md)

Skills are the primary unit of capability in PhoneClaw. Each skill is defined by a `SKILL.md` file containing a YAML frontmatter block. This metadata informs the `AgentEngine` when to activate a skill and what tools the LLM is permitted to use within that context.

*   **Triggers:** Keywords or phrases that activate the skill via the `matchedSkillIds` logic [Agent/Engine/Router.swift:20-59]().
*   **Allowed Tools:** A whitelist of tool names that the skill is authorized to invoke.
*   **Bilingual Support:** Skills support synchronized English and Chinese versions to ensure consistent behavior across locales.

For details on the schema and synchronization mechanism, see **[SKILL.md Format & Bilingual Sync](#4.1)**.

Sources: [Agent/Skills/SkillRegistry.swift:65-95](), [Agent/Engine/Router.swift:142-147]()

## Skill Registry

The `SkillRegistry` is a singleton responsible for scanning the application bundle for `.md` files, parsing their metadata, and maintaining an in-memory catalog of available capabilities.

| Entity | Role | File Reference |
| :--- | :--- | :--- |
| `SkillDefinition` | Data model for a skill's metadata and prompt content. | [Agent/Skills/SkillRegistry.swift:65-95]() |
| `SkillRegistry` | Loads, caches, and looks up skills by ID or tool name. | [Agent/Skills/SkillRegistry.swift:14-45]() |
| `matchedSkillIds` | Logic to determine which skills apply to a user query. | [Agent/Engine/Router.swift:20-59]() |

The registry also supports **Sticky Routing**, allowing the engine to maintain skill context across multiple conversation turns even if subsequent messages lack explicit triggers [Agent/Engine/Router.swift:54-59]().

Sources: [Agent/Skills/SkillRegistry.swift:14-110](), [Agent/Engine/Router.swift:54-112]()

## Tool Registry & Execution

While Skills define *what* the agent can do, Tools define *how* it is done. The `ToolRegistry` maps tool names (e.g., `calendar-create-event`) to `RegisteredTool` objects that contain the execution logic.

**Tool Execution Architecture**
```mermaid
graph LR
    subgraph "Inference"
    LLM["LLM Output"] -- "JSON" --> Parser["ToolCallParser"]
    end

    subgraph "Registry"
    Parser -- "Tool Name" --> TR["ToolRegistry"]
    TR -- "Fetches" --> RT["RegisteredTool"]
    end

    subgraph "Execution"
    RT -- "executeCanonical()" --> Handler["Native Handler (Swift)"]
    Handler -- "Returns" --> CTR["CanonicalToolResult"]
    end
```
Sources: [Agent/Tools/ToolRegistry.swift:12-40](), [Agent/Engine/ToolChain.swift:187-195]()

*   **RegisteredTool:** Defines the tool's schema (parameters, required fields) and the `executeCanonical` closure [Agent/Tools/ToolRegistry.swift:42-70]().
*   **Native Handlers:** Swift implementations that interact with iOS APIs (e.g., `ContactsToolHandlers`, `CalendarToolHandlers`).
*   **Canonical Results:** Tools return a structured `CanonicalToolResult` which includes a developer-readable status and a model-readable summary [Agent/Engine/ToolChain.swift:12-20]().

For the list of available tools and their implementations, see **[Tool Registry & Native Handlers](#4.3)**.

## Built-in Skill Library

PhoneClaw ships with a set of core skills that provide essential phone automation:
1.  **Calendar:** Create and manage events using `EventKit`.
2.  **Reminders:** Add and query tasks.
3.  **Contacts:** Search, view, and delete contact information.
4.  **Health:** Query health metrics (steps, heart rate) via `HealthKit`.
5.  **Clipboard:** Read from and write to the system pasteboard.
6.  **Translate:** Text translation capabilities.

For detailed documentation on each skill's parameters and behavior, see **[Built-in Skill Library](#4.2)**.

Sources: [Agent/Skills/SkillRegistry.swift:14-45](), [Agent/Engine/ToolChain.swift:26-38]()

---

