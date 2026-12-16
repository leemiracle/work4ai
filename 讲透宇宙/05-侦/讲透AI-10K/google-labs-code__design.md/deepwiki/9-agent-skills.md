<!-- source: DeepWiki mcp.deepwiki.com · repo google-labs-code/design.md · page 9 Agent Skills · fetched 2026-11-19 -->

# Agent Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/agent-dx-cli-scale/SKILL.md](.agents/skills/agent-dx-cli-scale/SKILL.md)
- [.agents/skills/ink/SKILL.md](.agents/skills/ink/SKILL.md)
- [.agents/skills/tdd/SKILL.md](.agents/skills/tdd/SKILL.md)
- [.agents/skills/typed-service-contracts/SKILL.md](.agents/skills/typed-service-contracts/SKILL.md)

</details>



The `.agents/skills` directory contains reusable skill files that define the operational standards, architectural patterns, and specialized rendering capabilities for AI agents working within the `design.md` codebase. These skills ensure that both human contributors and AI agents maintain high-quality, verifiable code through disciplined workflows and standardized interfaces.

The project uses a `skills-lock.json` file to manage external skill dependencies from GitHub sources [skills-lock.json:1-21]().

## Agent DX CLI Scale

The **Agent DX CLI Scale** is a 7-axis scoring rubric used to evaluate how well a CLI is designed for AI agents. Unlike Human DX, which optimizes for discoverability, Agent DX optimizes for predictability and defense-in-depth [.agents/skills/agent-dx-cli-scale/SKILL.md:6-12]().

The CLI in this repository is designed to score highly on this scale by providing:
*   **Machine-Readable Output**: Consistent JSON output for all commands and errors [.agents/skills/agent-dx-cli-scale/SKILL.md:18-28]().
*   **Raw Payload Input**: Support for stdin and structured JSON input [.agents/skills/agent-dx-cli-scale/SKILL.md:29-39]().
*   **Input Hardening**: Defenses against hallucination patterns like path traversals [.agents/skills/agent-dx-cli-scale/SKILL.md:62-72]().

For a full reference of the 7-axis rubric and the `design.md` evaluation, see [Agent DX CLI Scale](#9.1).

**Sources:** [.agents/skills/agent-dx-cli-scale/SKILL.md:6-72](), [skills-lock.json:4-8]()

## Development Skills

The codebase mandates two primary development skills to ensure reliability and type safety.

### TDD Red-Green-Refactor
This skill enforces a disciplined workflow for all feature development and bug fixes [.agents/skills/tdd/SKILL.md:1-7]().
1.  **Red**: Write one failing test to establish the need for logic [.agents/skills/tdd/SKILL.md:15-20]().
2.  **Green**: Write the minimal code necessary to pass the test [.agents/skills/tdd/SKILL.md:21-26]().
3.  **Refactor**: Clean up the implementation while maintaining a passing state [.agents/skills/tdd/SKILL.md:27-31]().

### Typed Service Contracts
The "Spec and Handler" pattern is used to build robust TypeScript services. It treats application logic as a **Vertical Slice Architecture** [.agents/skills/typed-service-contracts/SKILL.md:6-9]().
*   **`spec.ts`**: Defines the contract using Zod schemas for Input, Output, and Error types [.agents/skills/typed-service-contracts/SKILL.md:19-25]().
*   **`handler.ts`**: Implements the logic. Handlers are "impure" classes that manage side effects but **never throw exceptions**, instead returning a Result union [.agents/skills/typed-service-contracts/SKILL.md:27-32]().

For details on these workflows, see [Development Skills (TDD & Typed Contracts)](#9.2).

**Sources:** [.agents/skills/tdd/SKILL.md:1-31](), [.agents/skills/typed-service-contracts/SKILL.md:6-32]()

## Ink Rendering Skill

The `ink` skill provides a terminal renderer for `json-render`. It allows agents to convert JSON specifications into interactive terminal UIs [.agents/skills/ink/SKILL.md:1-8]().

### UI Component Mapping
The following diagram bridges the Natural Language UI concepts to the specific `Ink` code entities used for rendering.

**Ink UI Component Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Layout Container"]
        B["Text Output"]
        C["User Input"]
        D["Data Display"]
    end

    subgraph "Code Entity Space (Ink)"
        A --> E["Box"]
        B --> F["Text"]
        B --> G["Heading"]
        C --> H["TextInput"]
        C --> I["Select"]
        D --> J["Table"]
        D --> K["BarChart"]
    end

    E["Box"] --- L[".agents/skills/ink/SKILL.md:82"]
    F["Text"] --- M[".agents/skills/ink/SKILL.md:83"]
    H["TextInput"] --- N[".agents/skills/ink/SKILL.md:105"]
    J["Table"] --- O[".agents/skills/ink/SKILL.md:95"]
```

### Spec Structure and Binding
Ink uses a flat element map where components are linked via a `root` key [.agents/skills/ink/SKILL.md:52-77](). It supports dynamic data binding using special keys like `"$state"` and `"$bindState"` [.agents/skills/ink/SKILL.md:115-127]().

**State Binding Flow**
```mermaid
sequenceDiagram
    participant S as "StateStore"
    participant R as "Renderer"
    participant C as "Component (e.g. TextInput)"

    Note over R, C: "Render with $bindState"
    R->>C: "Pass resolved value from JSON Pointer"
    C->>C: "User edits value"
    C->>R: "emit('change', newValue)"
    R->>S: "Action: setState(path, newValue)"
```

**Service Contract Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Input["Input Data"]
        Logic["Business Logic"]
        Failure["Error Handling"]
    end

    subgraph "Code Entity Space (Service Contract)"
        Input --> InputSchema["MyTaskInputSchema"]
        Logic --> HandlerClass["MyTaskHandler"]
        Failure --> ErrorSchema["MyTaskErrorCode"]
    end

    InputSchema --- S1[".agents/skills/typed-service-contracts/SKILL.md:50"]
    HandlerClass --- S2[".agents/skills/typed-service-contracts/SKILL.md:98"]
    ErrorSchema --- S3[".agents/skills/typed-service-contracts/SKILL.md:57"]
```

**Sources:** [.agents/skills/ink/SKILL.md:52-127](), [.agents/skills/typed-service-contracts/SKILL.md:50-98](), [skills-lock.json:9-13]()

---

