<!-- source: DeepWiki mcp.deepwiki.com · repo ollama/ollama · page 7 Advanced Features · fetched 2026-11-26 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/types_typescript_test.go](api/types_typescript_test.go)
- [cmd/launch/codex_app_restore_test.go](cmd/launch/codex_app_restore_test.go)
- [cmd/launch/command_test.go](cmd/launch/command_test.go)
- [cmd/launch/integrations_test.go](cmd/launch/integrations_test.go)
- [cmd/launch/launch.go](cmd/launch/launch.go)
- [cmd/launch/launch_test.go](cmd/launch/launch_test.go)
- [cmd/launch/models.go](cmd/launch/models.go)
- [cmd/launch/registry.go](cmd/launch/registry.go)
- [cmd/launch/selector_hooks.go](cmd/launch/selector_hooks.go)
- [tools/tools.go](tools/tools.go)
- [tools/tools_test.go](tools/tools_test.go)

</details>



This page documents advanced capabilities in Ollama, including prompt templating, tool calling, multimodal processing, integrations and IDE support, custom parsers/renderers, and web search/agent execution. As a PARENT page, it provides a high-level overview of these subsystems and links to detailed child pages.

---

## 7.1 Template System

Ollama uses Go templates to format prompts and system messages before transmission to models (`template/`). Templates convert structured conversation histories, tool definitions, and system prompts into model-specific formats.

The server resolves templates by evaluating capabilities and checking model metadata [server/images.go:70-72](), [server/images_test.go:88-108](). The execution relies on a populated `template.Values` struct containing conversation messages and tools [server/routes.go:47](), [api/types.go:62-130]().

### Template Execution Flow

**Diagram: Template Rendering Pipeline**
```mermaid
flowchart TD
    API["api.GenerateRequest"]
    ModelObj["server.Model struct"]
    Tmpl["text/template.Template"]
    Val["template.Values struct"]
    
    API -- "req.Template" --> Tmpl
    ModelObj -- "m.Template" --> Tmpl
    
    Tmpl -- "Execute()" --> Rendered["Final Prompt String"]
    Val -- "Populated from API and Model" --> Tmpl
    
    subgraph Natural_Language_Space
        Prompt["User: 'Hello'"]
        System["System: 'You are an AI'"]
    end
    
    subgraph Code_Entity_Space
        Prompt -- "api.Message" --> Val
        System -- "m.System" --> Val
    end
```
Sources: [server/routes.go:47](), [server/images.go:63-82](), [api/types.go:62-130](), [server/images_test.go:60-86]()

For details, see [Template System](#7.1).

---

## 7.2 Tool Calling and Function Execution

Tool calling allows models to generate structured function invocation payloads during inference (`tools/`). The `tools.Parser` maintains state (`toolsState_LookingForTag`, `toolsState_ToolCalling`, `toolsState_Done`) to incrementally parse tool calls from streaming model output [tools/tools.go:12-18](), [tools/tools.go:54-104]().

Tool definitions adhere to JSON Schema specifications mapped in `api.Tool` [api/types.go:182-192]().

### Tool Parsing and Execution Loop

**Diagram: Tool Parsing and Execution Loop**
```mermaid
flowchart LR
    Runner["llm.LlamaServer"]
    Parser["tools.Parser"]
    Handler["server.ChatHandler"]
    API_ToolCall["api.ToolCall"]
    AgentSession["agent.Session"]
    API_Message["api.Message (Role: tool)"]

    Runner -- "Streamed Text" --> Parser
    Parser -- "Extracts" --> API_ToolCall
    API_ToolCall -- "Passed to" --> Handler
    Handler -- "Executes via" --> AgentSession
    AgentSession -- "Returns result as" --> API_Message
    API_Message -- "Sent back to" --> Runner

    subgraph Natural_Language_Space
        RawText["Model raw stream output"]
    end

    subgraph Code_Entity_Space
        RawText -- "parser.Add()" --> Parser
    end
```
Sources: [tools/tools.go:12-50](), [tools/tools.go:54-104](), [tools/tools.go:128-160](), [server/routes.go:49](), [api/types.go:194-210]()

For details, see [Tool Calling and Function Execution](#7.2).

---

## 7.3 Multimodal and Vision Support

Ollama supports vision and audio model architectures by processing image payloads passed through `api.ImageData` [api/types.go:57](). The inference pipeline inspects GGUF metadata for vision parameters like `vision.block_count` or project paths [server/images.go:169-171](). Images are encoded, tokenized, and forwarded to execution backends [server/routes.go:125-159]().

Sources: [server/images.go:108-130](), [api/types.go:57](), [server/routes.go:11-12]()

For details, see [Multimodal and Vision Support](#7.3).

---

## 7.4 Integrations and IDE Support

Ollama provides a modular launcher system (`cmd/launch`) for integrating local and cloud models into IDEs, coding agents, and terminal tools. The launcher architecture defines core abstractions such as `Runner`, `Editor`, and `ManagedSingleModel` to control external binary lifecycle and configuration files [cmd/launch/launch.go:21-43](), [cmd/launch/launch.go:144-166]().

Integrations are registered centrally in `integrationSpecs` with metadata and installation specs [cmd/launch/registry.go:19-27](), supporting applications such as Claude Code, Cline, Codex, and OpenCode [cmd/launch/registry.go:38-242]().

For details, see [Integrations and IDE Support](#7.4), including [Launcher Architecture and Policies](#7.4.1) and the [Supported Integrations Catalog](#7.4.2).

Sources: [cmd/launch/launch.go:21-43](), [cmd/launch/launch.go:144-166](), [cmd/launch/registry.go:19-27](), [cmd/launch/registry.go:38-242]()

---

## 7.5 Parsers and Renderers

Ollama uses modular registries for model-specific parsers (`model/parsers`) and renderers (`model/renderers`). Parsers isolate special control tokens or reasoning tags from raw streams, while renderers format client output [server/routes.go:45-46](), [server/routes.go:117-118]().

Sources: [server/routes.go:45-46](), [server/routes.go:117-118]()

For details, see [Parsers and Renderers](#7.5).

---

## 7.6 Web Search and Agent Capabilities

The `agent` package coordinates autonomous model execution loops, integrating built-in tools (`web_search`, `web_fetch`, browser automation), URL access policies, and context compaction [agent/session.go:22-32](). The session manager transitions between `runPhaseModel` and `runPhaseTools` to handle multi-turn function execution and approval flows [agent/session.go:154-203]().

### Agent Session Flow

**Diagram: Agent Session Flow**
```mermaid
graph TD
    Start["Start Agent Session"] --> Validate["Validate Run Options"]
    Validate --> BuildMessages["Build Initial Messages"]
    BuildMessages --> ActivateSkill["Activate Skill (if any)"]
    ActivateSkill --> RunLoop["Agent Run Loop"]

    subgraph RunLoop
        direction LR
        PhaseModel{{"runPhaseModel"}} --> ChatRound["Chat with Model"]
        ChatRound --> DetectToolCalls["Detect api.ToolCall"]
        DetectToolCalls -- "Tool Calls Found" --> PhaseTools{{"runPhaseTools"}}
        DetectToolCalls -- "No Tool Calls" --> PhaseCompact{{"runPhaseCompact"}}

        PhaseTools --> ExecuteTools["Execute Tools"]
        ExecuteTools --> ProcessToolResults["Process Tool Results"]
        ProcessToolResults --> PhaseCompact

        PhaseCompact --> MaybeCompact["Maybe Compact History"]
        MaybeCompact -- "Compacted" --> RunLoop
        MaybeCompact -- "Not Compacted / Done" --> PhaseDone{{"runPhaseDone"}}
    end

    PhaseDone --> FinishRun["Finish Run"]
    FinishRun --> End["End Agent Session"]
```
Sources: [agent/session.go:22-32](), [agent/session.go:154-203](), [server/routes.go:61-62]()

For details, see [Web Search and Agent Capabilities](#7.6).

---

