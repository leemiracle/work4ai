<!-- source: DeepWiki mcp.deepwiki.com · repo dagger/dagger · extra page MCP and Object Tools · fetched 2026-11-13 -->

# MCP and Object Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changes/unreleased/Fixed-20261005-153000.yaml](.changes/unreleased/Fixed-20261005-153000.yaml)
- [.dagger/modules/tui-qa/main.dang](.dagger/modules/tui-qa/main.dang)
- [.dagger/modules/tui-qa/skills/tui-qa/SKILL.md](.dagger/modules/tui-qa/skills/tui-qa/SKILL.md)
- [core/agent_tool_context.go](core/agent_tool_context.go)
- [core/agents.go](core/agents.go)
- [core/agents_reload.go](core/agents_reload.go)
- [core/agents_reload_test.go](core/agents_reload_test.go)
- [core/integration/agents_test.go](core/integration/agents_test.go)
- [core/integration/llm_object_tools_test.go](core/integration/llm_object_tools_test.go)
- [core/integration/llm_skills_test.go](core/integration/llm_skills_test.go)
- [core/integration/llm_test.go](core/integration/llm_test.go)
- [core/integration/mcp_test.go](core/integration/mcp_test.go)
- [core/integration/testdata/agents/wsaware/dagger.json](core/integration/testdata/agents/wsaware/dagger.json)
- [core/integration/testdata/agents/wsaware/main.dang](core/integration/testdata/agents/wsaware/main.dang)
- [core/integration/testdata/workspaces/mcp-greeting/.dagger/modules/test/main.go](core/integration/testdata/workspaces/mcp-greeting/.dagger/modules/test/main.go)
- [core/integration/testdata/workspaces/workspace-addressable-args/.dagger/modules/runner/main.dang](core/integration/testdata/workspaces/workspace-addressable-args/.dagger/modules/runner/main.dang)
- [core/integration/testdata/workspaces/workspace-tool-return/.dagger/modules/swapper/main.dang](core/integration/testdata/workspaces/workspace-tool-return/.dagger/modules/swapper/main.dang)
- [core/llm.go](core/llm.go)
- [core/llm_composition_test.go](core/llm_composition_test.go)
- [core/llm_continuation_test.go](core/llm_continuation_test.go)
- [core/llm_object_tools.go](core/llm_object_tools.go)
- [core/llm_object_tools_test.go](core/llm_object_tools_test.go)
- [core/llm_skills.go](core/llm_skills.go)
- [core/llm_skills_test.go](core/llm_skills_test.go)
- [core/mcp.go](core/mcp.go)
- [core/mcp_batch_test.go](core/mcp_batch_test.go)
- [core/mcp_media_test.go](core/mcp_media_test.go)
- [core/mcp_test.go](core/mcp_test.go)
- [core/mcpserver.go](core/mcpserver.go)
- [core/mcpserver_media_test.go](core/mcpserver_media_test.go)
- [core/object_reload_test.go](core/object_reload_test.go)
- [core/schema/agents.go](core/schema/agents.go)
- [core/schema/git_agent_address_test.go](core/schema/git_agent_address_test.go)
- [core/schema/llm.go](core/schema/llm.go)
- [core/schema/llm_composition_test.go](core/schema/llm_composition_test.go)
- [core/trace_logs.go](core/trace_logs.go)
- [dagql/dagui/grep.go](dagql/dagui/grep.go)
- [dagql/dagui/grep_test.go](dagql/dagui/grep_test.go)
- [dagql/idtui/frontend_console.go](dagql/idtui/frontend_console.go)
- [dagql/idtui/frontend_console_render.go](dagql/idtui/frontend_console_render.go)
- [dagql/idtui/frontend_console_test.go](dagql/idtui/frontend_console_test.go)
- [dagql/idtui/frontend_console_trace.go](dagql/idtui/frontend_console_trace.go)
- [internal/cmd/dagger/mcp.go](internal/cmd/dagger/mcp.go)

</details>



## Purpose and Scope

This page details Dagger's native support for Large Language Models (LLMs) through the Model Context Protocol (MCP) and dynamic object-tool bindings. It covers the core `MCP` struct implementation, object-tool binding mechanisms via `LLM.withTools`, implicit argument resolution (`Workspace`, `LLM`, `Agent`), address lifting, conversational continuations, batch scheduling for pure and impure tool calls, skill integration, and the standalone `dagger mcp` server implementation [core/mcp.go:1-150](), [core/llm_object_tools.go:1-80](), [internal/cmd/dagger/mcp.go]().

---

## 1. MCP Architecture and Tool Environment

The `MCP` struct in Dagger manages the state and execution context when exposing a Dagger workflow or module environment to an LLM via tool calling [core/mcp.go:87-150](). It coordinates bound objects, active conversations (`LLM`), tool result logs, and connection sessions with external MCP servers [core/mcp.go:95-147]().

An `LLMTool` defines an individual callable capability exposed to the model, containing its name, provider/server namespace, description, JSON schema for arguments, purity flag (`ReadOnly`), continuation flag (`ReturnsLLM`), and execution function (`Call`) [core/mcp.go:44-75](). Tools are organized within an `LLMToolSet`, which is an ordered set keyed by tool name [core/mcp.go:79-85]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["LLMModelRequest"] --> B["LLMToolCall"]
    end
    subgraph "Code Entity Space"
        B --> C["core.MCP.Call"]
        C --> D["core.LLMTool.Call"]
        D --> E["dagql.Server.Resolve"]
    end
    
    title "Tool Execution Data Flow from LLM to Dagger Engine"

    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
```
Sources: [core/mcp.go:44-75](), [core/mcp.go:87-150]()

---

## 2. Object-Tool Binding via `withTools`

Dagger maps object methods directly to LLM tools via `LLM.withTools` [core/llm_object_tools.go:20-27](). When an object is bound, every eligible method on that object becomes a tool named after the method [core/llm_object_tools.go:21-22]().

Each binding is represented by the `boundTool` struct, which tracks the loaded receiver object (`object`), its recipe identifier (`id`), its GraphQL object type (`objType`), its defining schema (`definingSchema`), and any excluded methods (`Except`) [core/llm_object_tools.go:57-79](). Bindings can be held lazily via an unevaluated `call.ID` through `WithLazyTools`, avoiding side effects or re-execution until a tool is actually invoked [core/llm_object_tools.go:141-150]().

If a tool returns the bound object's own type, it replaces the existing binding, allowing the object to act as the agent's state [core/llm_object_tools.go:22-24]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["AgentStateUpdateRequest"] --> B["ToolMethodInvocation"]
    end
    subgraph "Code Entity Space"
        B --> C["core.boundTool"]
        C --> D["core.MCP.WithTools"]
        D --> E["dagql.ObjectType.FieldSpec"]
    end
    
    title "Object-Tool Binding and State Replacement Flow"

    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
```
Sources: [core/llm_object_tools.go:20-150]()

---

## 3. Implicit Arguments and Address Lifting

When building tool schemas from GraphQL object methods, Dagger automatically detects and hides specific contextual arguments from the model schema [core/llm_object_tools.go:28-48](). These implicit arguments are injected at dispatch time:

- **`Workspace`**: Injected from the bound `Workspace` instance, allowing module functions to interact with the workspace filesystem without the LLM needing to supply workspace identifiers [core/llm_object_tools.go:33-36]().
- **`LLM`**: Injected from the active conversation context. A method returning `LLM` acts as a continuation [core/llm_object_tools.go:37-41]().
- **`Agent`**: Injected from the calling agent when dispatched within a running agent loop [core/llm_object_tools.go:42-49]().

Additionally, Dagger performs **address lifting**, where object arguments (such as `Artifact` or `Artifacts`) are resolved and lifted directly from DAG addresses or identifiers passed by the tool invocation layer [core/integration/testdata/workspaces/workspace-addressable-args/.dagger/modules/runner/main.dang](), [core/integration/llm_object_tools_test.go:148-156]().

Sources: [core/llm_object_tools.go:28-49](), [core/integration/llm_object_tools_test.go:148-156]()

---

## 4. Continuations and State Updates

A continuation is a tool execution that returns an updated `LLM` conversation object (`ReturnsLLM = true`) [core/mcp.go:67-70](). 

During step execution, if a tool returns a continuation, Dagger appends the turn's tool results to the returned conversation rather than the original calling LLM [core/mcp.go:116-120](). The `stateChanged` flag tracks whether any tool call has mutated the bound workspace or bindings since the conversation (`selfLLM`) was established [core/mcp.go:121-128](). The `adoptLLM` function validates that state has not diverged improperly before resuming the loop from the continuation [core/mcp.go:121-128]().

Sources: [core/mcp.go:67-128](), [core/schema/llm.go:64-109]()

---

## 5. Batch Scheduling and Concurrency

Dagger categorizes tools into pure and impure operations based on their side-effect and cache properties:

- **`ReadOnly` (Pure)**: Tools that change neither agent state nor the outside world. Derived from object return types and cache policies (`cachePolicyNever` or `DoNotCache` marks) or MCP `ReadOnlyHint` annotations [core/mcp.go:59-66](). `CallBatch` may execute pure tools concurrently [core/mcp.go:63-65]().
- **Impure (Sequential)**: Tools involving state mutations or side effects. These execute sequentially in the precise position they were invoked [core/mcp.go:59-66]().

Sources: [core/mcp.go:59-66](), [core/llm_object_tools.go:96-106]()

---

## 6. Skills

Skills provide modular expertise, prompts, and instructions surfaced to models via `LLM.withSkills` and embedded directories [core/mcp.go:105-108](), [.dagger/modules/tui-qa/main.dang:80-86]().

Models discover and read skills using operations such as `ListSkills` and `ReadSkill`, which interact with `ownedSkillDirectory` structures without polluting the base system prompt until requested [.dagger/modules/tui-qa/main.dang:80-86](), [core/llm_skills.go:1-50]().

Sources: [core/mcp.go:105-108](), [.dagger/modules/tui-qa/main.dang:80-86](), [core/llm_skills.go:1-50]()

---

## 7. The `dagger mcp` Server

Dagger includes a native MCP server (`dagger mcp`) that exposes a running Dagger session as an MCP-compatible service over standard input/output or network sockets [internal/cmd/dagger/mcp.go](), [core/mcpserver.go:1-60]().

The server wraps the `MCP` execution engine, translating MCP protocol requests (`tools/list`, `tools/call`) into DAGQL and object-tool resolutions [core/mcp.go:80-95](), [internal/cmd/dagger/mcp.go](). Configured external MCP servers (`MCPServerConfig`) can also be dialed and synchronized within the same session [core/mcp.go:144-162]().

Sources: [internal/cmd/dagger/mcp.go](), [core/mcpserver.go:1-60](), [core/mcp.go:144-162]()

---

