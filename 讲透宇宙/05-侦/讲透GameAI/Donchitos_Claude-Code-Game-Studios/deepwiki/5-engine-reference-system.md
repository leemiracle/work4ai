<!-- source: DeepWiki mcp.deepwiki.com · repo Donchitos/Claude-Code-Game-Studios · page 5 Engine Reference System · fetched 2026-11-12 -->

# Engine Reference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/agents/godot-csharp-specialist.md
- .claude/docs/workflow-catalog.yaml
- .claude/skills/brainstorm/SKILL.md
- .claude/skills/create-architecture/SKILL.md
- .claude/skills/prototype/SKILL.md
- .claude/skills/setup-engine/SKILL.md

</details>



The **Engine Reference System** is a critical component of the Claude Code Game Studios architecture designed to bridge the gap between an LLM's static training data and the rapidly evolving APIs of modern game engines. By maintaining a version-pinned documentation repository in `docs/engine-reference/`, the system ensures that specialist agents provide accurate, up-to-date code rather than hallucinating deprecated or non-existent functions [.claude/skills/setup-engine/SKILL.md:3]().

## Purpose and Architecture

Game engines like Godot, Unity, and Unreal Engine 5 release frequent updates that introduce breaking changes and new best practices. Since the underlying LLM has a fixed knowledge cutoff, any engine version released after this date presents a "High Risk" for code generation errors [.claude/skills/create-architecture/SKILL.md:107-113]().

The reference system solves this by:
1.  **Pinning the Engine Version**: Defining the exact version and technical stack in `CLAUDE.md` [.claude/skills/setup-engine/SKILL.md:3]().
2.  **Detecting Knowledge Gaps**: Comparing the chosen version against the LLM's known training cutoff and flagging high-risk domains [.claude/skills/create-architecture/SKILL.md:97-118]().
3.  **Context Injection**: Populating `docs/engine-reference/` with subsystem-specific markdown files that agents read before suggesting implementation details [.claude/skills/create-architecture/SKILL.md:41-52]().

### Engine Selection and Setup Logic

The `/setup-engine` command initializes this system. It uses a decision matrix to recommend engines based on project needs like 2D vs 3D, target platforms, and team experience [.claude/skills/setup-engine/SKILL.md:42-55]().

**Engine Setup Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Input /start or /setup-engine"]
        Recommendation["Engine Recommendation Matrix"]
    end

    subgraph "Code Entity Space"
        Skill[".claude/skills/setup-engine/SKILL.md"]
        ClaudeMD["CLAUDE.md Technology Stack"]
        TechPrefs[".claude/docs/technical-preferences.md"]
        RefDocs["docs/engine-reference/"]
    end

    User --> Skill
    Skill --> Recommendation
    Recommendation -->|Writes| ClaudeMD
    Skill -->|Generates| TechPrefs
    Skill -->|Populates| RefDocs
```
Sources: [.claude/skills/setup-engine/SKILL.md:9-103](), [.claude/docs/workflow-catalog.yaml:30-37]()

## Reference Structure

Each supported engine follows a standardized documentation structure within its respective subdirectory in `docs/engine-reference/`. This consistency allows agents like the `technical-director` to perform an `adr-audit` or `create-architecture` with version-aware validation [.claude/skills/create-architecture/SKILL.md:4-31]().

| File | Purpose |
| :--- | :--- |
| `VERSION.md` | Tracks the pinned version, LLM cutoff, and risk level [.claude/skills/create-architecture/SKILL.md:43-44](). |
| `breaking-changes.md` | Lists API changes between the LLM cutoff and the current version [.claude/skills/create-architecture/SKILL.md:45-46](). |
| `deprecated-apis.md` | Identifies functions and classes that should no longer be used [.claude/skills/create-architecture/SKILL.md:47-48](). |
| `current-best-practices.md` | Documents the modern way to handle engine-specific tasks (e.g., Godot 4 Signals) [.claude/skills/create-architecture/SKILL.md:49-50](). |
| `modules/` | Subsystem modules covering: Animation, Audio, Input, Navigation, Networking, Physics, Rendering, UI [.claude/skills/create-architecture/SKILL.md:51-52](). |

## Agent Integration

When a user selects an engine, the system activates a specific roster of Tier 3 Specialists. These agents, such as the `godot-csharp-specialist`, are hardcoded to enforce engine-specific requirements (like the mandatory `partial class` for Godot 4 C# nodes) and use the reference library to validate their work [.claude/agents/godot-csharp-specialist.md:71-78]().

**Agent to Reference Mapping**
```mermaid
graph LR
    subgraph "Engine Specialists (Tier 3)"
        GCS["godot-csharp-specialist"]
        GS["godot-specialist"]
        US["unity-specialist"]
        UES["unreal-specialist"]
    end

    subgraph "Reference Data (Code Entities)"
        GRef["docs/engine-reference/godot/"]
        URef["docs/engine-reference/unity/"]
        UERef["docs/engine-reference/unreal/"]
    end

    GCS -.->|Reads| GRef
    GS -.->|Reads| GRef
    US -.->|Reads| URef
    UES -.->|Reads| UERef
```
Sources: [.claude/agents/godot-csharp-specialist.md:1-8](), [.claude/skills/create-architecture/SKILL.md:39-56]()

## Supported Engines

The system currently provides specialized support for three major engines. Detailed documentation for each, including their specific agent rosters and subsystem modules, can be found in the child pages below:

### [Godot 4 Reference](#5.1)
Focuses on GDScript 2.0, GDExtension, and the node-based architecture. Includes specialists for Shaders and GDScript. For details, see [Godot 4 Reference](#5.1).

### [Unity Reference](#5.2)
Covers C# scripting, the Universal Render Pipeline (URP), and Addressables. Includes specialists for DOTS and UI Toolkit. For details, see [Unity Reference](#5.2).

### [Unreal Engine 5 Reference](#5.3)
Covers C++, Blueprints, and the Gameplay Ability System (GAS). Includes specialists for Replication and UMG. For details, see [Unreal Engine 5 Reference](#5.3).

## Maintenance

The reference docs are not static. If an agent suggests an outdated API, users should run `/setup-engine refresh` to trigger a `WebSearch` that updates the local reference files with the latest documentation from the web [.claude/skills/setup-engine/SKILL.md:18](). Additionally, the `/create-architecture` skill can perform an `adr-audit` to check existing technical decisions against the engine reference library for compatibility gaps [.claude/skills/create-architecture/SKILL.md:31-32]().

Sources:
- [.claude/skills/setup-engine/SKILL.md:1-103]()
- [.claude/skills/create-architecture/SKILL.md:35-123]()
- [.claude/agents/godot-csharp-specialist.md:60-156]()
- [.claude/docs/workflow-catalog.yaml:30-37]()

---

