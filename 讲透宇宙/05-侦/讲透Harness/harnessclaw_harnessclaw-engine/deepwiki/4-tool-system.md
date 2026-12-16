<!-- source: DeepWiki mcp.deepwiki.com · repo harnessclaw/harnessclaw-engine · page 4 Tool System · fetched 2026-11-13 -->

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/tool/askuserquestion/askuserquestion.go](internal/tool/askuserquestion/askuserquestion.go)
- [internal/tool/askuserquestion/askuserquestion_test.go](internal/tool/askuserquestion/askuserquestion_test.go)
- [internal/tool/context_key.go](internal/tool/context_key.go)
- [internal/tool/registry.go](internal/tool/registry.go)
- [internal/tool/skilltool/skilltool.go](internal/tool/skilltool/skilltool.go)
- [internal/tool/tool.go](internal/tool/tool.go)
- [internal/tool/websearch/websearch.go](internal/tool/websearch/websearch.go)
- [internal/tool/websearch/websearch_test.go](internal/tool/websearch/websearch_test.go)

</details>



The Tool System is a modular framework that allows the Large Language Model (LLM) to interact with the external world. It defines how tools are described to the model, how their inputs are validated, and how they are executed either on the server or routed back to the client via the WebSocket protocol.

## Core Interface

All tools in the engine must implement the `Tool` interface. This interface ensures that the system can uniformly handle registration, schema generation, and execution. The system uses Go's type-assertion idiom to check for optional capabilities like interruptibility or result size limiting.

| Method | Purpose |
| :--- | :--- |
| `Name()` | Unique identifier for the tool (e.g., `Bash`, `WebSearch`). [internal/tool/tool.go:18]() |
| `Description()` | Human-readable instructions provided to the LLM in the system prompt. [internal/tool/tool.go:21]() |
| `InputSchema()` | Returns a JSON Schema defining the expected arguments for the tool. [internal/tool/tool.go:24]() |
| `Execute()` | The logic performed when the tool is called. [internal/tool/tool.go:27]() |
| `ValidateInput()` | Pre-execution check to ensure the LLM provided valid JSON arguments. [internal/tool/tool.go:43]() |

**Sources:** [internal/tool/tool.go:16-44]()

### Optional Capabilities
Tools can opt-in to specialized behaviors by implementing additional interfaces:
*   **`ClientRoutedTool`**: Forces execution to the UI client (e.g., `AskUserQuestion`). [internal/tool/tool.go:135-137]()
*   **`InterruptibleTool`**: Defines if a tool should cancel or block when new user input arrives. [internal/tool/tool.go:97-99]()
*   **`PermissionPreChecker`**: Allows a tool to bypass or auto-allow specific inputs (e.g., `SkillTool` auto-allowing safe properties). [internal/tool/tool.go:120-122](), [internal/tool/skilltool/skilltool.go:189-211]()

## Tool Lifecycle and Registry

The `Registry` acts as the central store for all available tools. During the initialization of a session or a sub-agent, a `ToolPool` is assembled to manage the active toolset for that specific context.

1.  **Discovery**: Tools are registered in the `Registry` [internal/tool/registry.go:12-16]().
2.  **Assembly**: A `ToolPool` is created, filtering tools based on `IsEnabled()` and any specific `denyRules` [internal/tool/registry.go:78-92]().
3.  **Ordering**: Tools are sorted alphabetically by name to ensure prompt-cache stability [internal/tool/registry.go:63-75]().
4.  **Context Injection**: Tools receive a `ToolUseContext` containing session-specific data like `Cwd`, `SessionID`, and `ArtifactStore` handles [internal/tool/context_key.go:18-26](), [internal/tool/context_key.go:105-118]().

**Tool Assembly and Execution Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        REG["tool.Registry"]
        POOL["tool.ToolPool"]
        BT["Built-in Tools (Bash, FileRead)"]
        SK["skilltool.SkillTool"]
    end

    BT -->|Register| REG
    SK -->|Register| REG
    REG -->|EnabledTools| POOL
    
    POOL -->|FilterByAgentTier| FINAL["Filtered Tool Set"]
    FINAL -->|Execute| EXEC["Tool.Execute(ctx, input)"]
    
    subgraph "Context Injection"
        TUC["types.ToolUseContext"]
        EXEC -.->|GetToolUseContext| TUC
    end
```
**Sources:** [internal/tool/registry.go:12-16](), [internal/tool/context_key.go:18-26](), [internal/tool/skilltool/skilltool.go:124-128]()

## Safety and Restrictions

The system manages risk through safety levels and agent-specific filtering.

*   **Safety Levels**: Tools are classified as `SafetySafe` (read-only), `SafetyCaution` (local mutations), or `SafetyDangerous` (shell/external access). [internal/tool/websearch/websearch.go:63]()
*   **Agent Filtering**: Sub-agents (L3 Workers) are often restricted from using high-privilege tools like `Bash` unless explicitly permitted in their `AgentDefinition`. [internal/tool/skilltool/skilltool.go:104-109]()
*   **Skill Whitelisting**: The `SkillTool` checks an `AllowedSkills` whitelist stored in the context to ensure sub-agents only use skills they are authorized for. [internal/tool/context_key.go:53-63]()

## Routing: Server vs. Client

The engine supports two primary execution paths for tools:

1.  **Server-Routed**: The tool's `Execute` method runs directly on the engine server. This is the default for filesystem and shell tools.
2.  **Client-Routed**: Execution is delegated to the connected WebSocket client. This is mandatory for tools that require human interaction.

**Tool Routing Architecture**
```mermaid
graph LR
    subgraph "Natural Language Space"
        USER["User Question"]
        DECISION["LLM decides to use Tool"]
    end

    subgraph "Code Entity Space"
        QE["QueryEngine"]
        WS["websocket.Conn"]
        CR["tool.ClientRoutedTool"]
        EX["tool.Tool.Execute()"]
        ASK["askuserquestion.Tool"]
    end

    USER --> QE
    QE --> DECISION
    DECISION -->|Check Interface| CR
    
    CR -->|IsClientRouted=true| WS
    CR -->|IsClientRouted=false| EX
    
    ASK ---|Implements| CR
    WS -->|tool.call event| CLIENT["WebSocket Client (UI)"]
```
**Sources:** [internal/tool/tool.go:135-137](), [internal/tool/askuserquestion/askuserquestion.go:149-154]()

---

## Specialized Tool Subsystems

For detailed documentation on specific categories of tools, refer to the following child pages:

*   **[Built-in File and Shell Tools](#4.1)**: Documents the core filesystem (Read/Write/Edit/Glob) and terminal (`Bash`) tools, including platform-specific execution logic.
*   **[Web and Search Tools](#4.2)**: Covers the two-stage retrieval design of `WebSearch` and `WebFetch`, along with the `AskUserQuestion` client-routed interaction pattern.
*   **[Agent and Orchestration Tools](#4.3)**: Details tools used for spawning sub-agents (`AgentTool`), managing tasks, and the `Orchestrate` planning tool.
*   **[Skill Tool](#4.4)**: Explains the bridge between the LLM and the command registry, including how skills are discovered and how their prompts are injected into the conversation.

---

