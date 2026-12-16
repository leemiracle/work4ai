<!-- source: DeepWiki mcp.deepwiki.com · repo buzzer-re/Rikugan · page 3 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.python-version](.python-version)
- [AGENTS.md](AGENTS.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [ci-local.sh](ci-local.sh)
- [pyproject.toml](pyproject.toml)
- [rikugan/agent/loop.py](rikugan/agent/loop.py)
- [rikugan/ui/panel_core.py](rikugan/ui/panel_core.py)

</details>



## Purpose and Scope

This page provides an architectural overview of Rikugan's internal design: the layered component structure, key abstractions, interaction patterns, and design principles that enable multi-host operation with a shared core.

For detailed information about specific subsystems, see:
- **Agent execution mechanics**: [Agent Loop](#3.1)
- **Platform abstraction strategy**: [Multi-Host Architecture](#3.2)
- **Multi-tab state management**: [Session Management](#3.3)
- **Thread safety and UI responsiveness**: [Threading Model](#3.4)

---

## Layered Architecture

Rikugan follows a **layered architecture** with strict dependency rules: lower layers have no knowledge of upper layers, enabling code reuse across hosts and clean separation of concerns.

### Layer Diagram

```mermaid
graph TB
    subgraph "Layer 1: Host Integration"
        IDAPlugin["rikugan_plugin.py<br/>IDA Plugin Entry"]
        BNPlugin["rikugan_binaryninja.py<br/>BN Plugin Entry"]
        IDAPanel["rikugan.ida.ui.panel<br/>IDAProRikuganPanel"]
        BNPanel["rikugan.binja.ui.panel<br/>BinaryNinjaRikuganPanel"]
    end
    
    subgraph "Layer 2: Shared UI"
        PanelCore["rikugan.ui.panel_core<br/>RikuganPanelCore"]
        ChatView["rikugan.ui.chat_view<br/>ChatView"]
        SessionCtrlBase["rikugan.ui.session_controller_base<br/>SessionControllerBase"]
    end
    
    subgraph "Layer 3: Agent Core"
        AgentLoop["rikugan.agent.loop<br/>AgentLoop"]
        ContextMgr["rikugan.agent.context_window<br/>ContextWindowManager"]
        SystemPrompt["rikugan.agent.system_prompt<br/>build_system_prompt()"]
        TurnEvent["rikugan.agent.turn<br/>TurnEvent / TurnEventType"]
    end
    
    subgraph "Layer 4: Tool System"
        ToolRegistry["rikugan.tools.registry<br/>ToolRegistry"]
        ToolDecorator["rikugan.tools.base<br/>@tool decorator"]
        IDATools["rikugan.tools.*<br/>IDA Tools"]
        BNTools["rikugan.binja.tools.*<br/>BN Tools"]
    end
    
    subgraph "Layer 5: LLM Providers"
        ProviderRegistry["rikugan.providers.registry<br/>ProviderRegistry"]
        LLMProvider["rikugan.providers.base<br/>LLMProvider (ABC)"]
        Anthropic["AnthropicProvider"]
        OpenAI["OpenAIProvider"]
        Gemini["GeminiProvider"]
    end
    
    subgraph "Layer 6: Extensions"
        SkillRegistry["rikugan.skills.registry<br/>SkillRegistry"]
        MCPManager["rikugan.mcp.manager<br/>MCPManager"]
        Profiles["rikugan.core.config<br/>AnalysisProfile"]
    end
    
    subgraph "Layer 7: Foundation"
        Config["rikugan.core.config<br/>RikuganConfig"]
        SessionState["rikugan.state.session<br/>SessionState"]
        Types["rikugan.core.types<br/>Message / ToolCall / ToolResult"]
        ThreadSafety["rikugan.core.thread_safety<br/>@idasync"]
    end
    
    IDAPlugin --> IDAPanel
    BNPlugin --> BNPanel
    IDAPanel --> PanelCore
    BNPanel --> PanelCore
    
    PanelCore --> ChatView
    PanelCore --> SessionCtrlBase
    SessionCtrlBase --> AgentLoop
    
    AgentLoop --> ContextMgr
    AgentLoop --> SystemPrompt
    AgentLoop --> ToolRegistry
    AgentLoop --> ProviderRegistry
    AgentLoop --> SkillRegistry
    
    ToolRegistry --> ToolDecorator
    ToolRegistry --> IDATools
    ToolRegistry --> BNTools
    ToolRegistry --> MCPManager
    
    ProviderRegistry --> LLMProvider
    LLMProvider --> Anthropic
    LLMProvider --> OpenAI
    LLMProvider --> Gemini
    
    AgentLoop --> TurnEvent
    ChatView --> TurnEvent
    
    SessionCtrlBase --> SessionState
    SessionCtrlBase --> Config
    
    ToolDecorator --> ThreadSafety
    AgentLoop --> Types
    SessionState --> Types
    
    SystemPrompt --> Profiles
```

**Sources**: [rikugan/agent/loop.py:298-350](), [rikugan/ui/panel_core.py:221-258](), [rikugan/ui/session_controller_base.py](), [AGENTS.md:1-136]()

---

## Component Responsibilities

The architecture distributes responsibilities across specialized components that interact through well-defined interfaces.

### Core Component Map

```mermaid
graph LR
    subgraph "Orchestration"
        AgentLoop["AgentLoop<br/>rikugan.agent.loop"]
        Runner["BackgroundAgentRunner<br/>rikugan.ui.session_controller_base"]
    end
    
    subgraph "State Management"
        SessionState["SessionState<br/>rikugan.state.session"]
        SessionHistory["SessionHistory<br/>rikugan.state.history"]
        SessionController["SessionControllerBase<br/>rikugan.ui.session_controller_base"]
    end
    
    subgraph "UI Layer"
        PanelCore["RikuganPanelCore<br/>rikugan.ui.panel_core"]
        ChatView["ChatView<br/>rikugan.ui.chat_view"]
        InputArea["InputArea<br/>rikugan.ui.input_area"]
        MutationPanel["MutationLogPanel<br/>rikugan.ui.mutation_log_view"]
    end
    
    subgraph "Tool Execution"
        ToolRegistry["ToolRegistry<br/>rikugan.tools.registry"]
        ToolDefinition["ToolDefinition<br/>rikugan.tools.base"]
        MutationRecord["MutationRecord<br/>rikugan.agent.mutation"]
    end
    
    subgraph "LLM Integration"
        ProviderRegistry["ProviderRegistry<br/>rikugan.providers.registry"]
        LLMProvider["LLMProvider<br/>rikugan.providers.base"]
        StreamChunk["StreamChunk<br/>rikugan.core.types"]
    end
    
    subgraph "Context Management"
        ContextWindowManager["ContextWindowManager<br/>rikugan.agent.context_window"]
        SystemPromptBuilder["build_system_prompt()<br/>rikugan.agent.system_prompt"]
    end
    
    PanelCore --> SessionController
    PanelCore --> ChatView
    PanelCore --> InputArea
    PanelCore --> MutationPanel
    
    SessionController --> Runner
    Runner --> AgentLoop
    
    SessionController --> SessionState
    SessionController --> SessionHistory
    
    AgentLoop --> ToolRegistry
    AgentLoop --> ProviderRegistry
    AgentLoop --> ContextWindowManager
    AgentLoop --> SystemPromptBuilder
    
    ToolRegistry --> ToolDefinition
    ToolRegistry --> MutationRecord
    
    ProviderRegistry --> LLMProvider
    LLMProvider --> StreamChunk
    
    AgentLoop --> SessionState
```

| Component | Primary Responsibility | Key Files |
|-----------|----------------------|-----------|
| **`AgentLoop`** | Generator-based turn orchestration: streams LLM responses, executes tools, manages exploration/plan modes | [rikugan/agent/loop.py:298-1295]() |
| **`SessionControllerBase`** | Multi-tab session lifecycle: creates tabs, switches contexts, manages `BackgroundAgentRunner` | [rikugan/ui/session_controller_base.py]() |
| **`RikuganPanelCore`** | Host-agnostic UI widget: tab management, event routing, export, mutation log | [rikugan/ui/panel_core.py:221-1099]() |
| **`ToolRegistry`** | Tool dispatch: registration, JSON schema generation, timeout enforcement, caching | [rikugan/tools/registry.py]() |
| **`ProviderRegistry`** | LLM provider factory: instantiates providers on-demand, caches instances | [rikugan/providers/registry.py]() |
| **`SessionState`** | Conversation state: message history, token tracking, provider config, database instance ID | [rikugan/state/session.py]() |
| **`ContextWindowManager`** | Token budget management: compaction threshold detection, message summarization | [rikugan/agent/context_window.py]() |

**Sources**: [rikugan/agent/loop.py:298-350](), [rikugan/ui/panel_core.py:221-258](), [rikugan/ui/session_controller_base.py](), [rikugan/tools/registry.py](), [rikugan/providers/registry.py](), [rikugan/state/session.py](), [rikugan/agent/context_window.py]()

---

## Execution Flow

The following sequence diagram traces a typical user interaction from input submission through tool execution to UI display.

### User Message to Response Pipeline

```mermaid
sequenceDiagram
    participant User
    participant InputArea["InputArea<br/>rikugan.ui.input_area"]
    participant PanelCore["RikuganPanelCore<br/>rikugan.ui.panel_core"]
    participant Controller["SessionControllerBase<br/>controller"]
    participant Runner["BackgroundAgentRunner<br/>background thread"]
    participant AgentLoop["AgentLoop<br/>rikugan.agent.loop"]
    participant ToolRegistry["ToolRegistry<br/>rikugan.tools.registry"]
    participant Provider["LLMProvider<br/>provider instance"]
    participant Queue["Event Queue<br/>queue.Queue"]
    participant ChatView["ChatView<br/>rikugan.ui.chat_view"]
    
    User->>InputArea: "Type message + Enter"
    InputArea->>PanelCore: "_on_submit(text)"
    PanelCore->>Controller: "start_agent(text)"
    
    Controller->>Runner: "create BackgroundAgentRunner"
    Controller->>Runner: "start() [spawns thread]"
    
    activate Runner
    Runner->>AgentLoop: "run() [generator]"
    
    activate AgentLoop
    AgentLoop->>AgentLoop: "_parse_user_command()"
    AgentLoop->>AgentLoop: "_resolve_skill()"
    AgentLoop->>AgentLoop: "_build_system_prompt()"
    
    AgentLoop->>Provider: "chat_stream(messages, tools, system)"
    
    loop "Streaming chunks"
        Provider-->>AgentLoop: "StreamChunk(text)"
        AgentLoop-->>Runner: "yield TurnEvent.text_delta()"
        Runner->>Queue: "put(event)"
        
        alt "Tool call in stream"
            Provider-->>AgentLoop: "StreamChunk(tool_call)"
            AgentLoop-->>Runner: "yield TurnEvent.tool_call_start()"
            Runner->>Queue: "put(event)"
            
            AgentLoop->>ToolRegistry: "execute(tool_name, args)"
            ToolRegistry->>ToolRegistry: "coerce_arguments()"
            ToolRegistry->>ToolRegistry: "handler(*args)"
            ToolRegistry-->>AgentLoop: "result: str"
            
            AgentLoop-->>Runner: "yield TurnEvent.tool_result()"
            Runner->>Queue: "put(event)"
        end
    end
    
    Provider-->>AgentLoop: "Stream complete"
    AgentLoop-->>Runner: "yield TurnEvent.turn_end()"
    deactivate AgentLoop
    
    Runner->>Queue: "put(TurnEvent.turn_end())"
    deactivate Runner
    
    Note over PanelCore,ChatView: "Main thread polls queue every 50ms"
    
    PanelCore->>Queue: "get_nowait() [timer callback]"
    Queue-->>PanelCore: "TurnEvent"
    PanelCore->>ChatView: "handle_event(event)"
    ChatView->>ChatView: "render widget"
    ChatView-->>User: "Display response"
```

**Sources**: [rikugan/ui/panel_core.py:712-753](), [rikugan/ui/session_controller_base.py](), [rikugan/agent/loop.py:644-895](), [rikugan/tools/registry.py](), [rikugan/ui/chat_view.py]()

---

## Key Design Patterns

### 1. Generator-Based Turn Cycle

The `AgentLoop.run()` method is a **generator function** that yields `TurnEvent` objects to the UI layer, enabling streaming without blocking.

**Pattern**: Producer-Consumer with Generator Protocol

```
User message → AgentLoop.run() [generator] → yields TurnEvent stream → BackgroundAgentRunner consumes → queues to UI
```

**Key characteristics**:
- **Non-blocking streaming**: Text deltas appear in real-time as the LLM generates tokens
- **Tool execution interleaved**: Tool calls are intercepted mid-stream, executed, and results fed back into the conversation without breaking the generator chain
- **Cancellable**: `_check_cancelled()` called at every yield point allows immediate termination

**Sources**: [rikugan/agent/loop.py:298-350](), [rikugan/agent/loop.py:644-895](), [rikugan/agent/turn.py]()

---

### 2. Event-Driven UI Communication

The UI layer never directly calls agent methods. Instead, a **queue-based event system** decouples the background thread from Qt's main thread.

**Pattern**: Producer-Consumer with Bounded Queue

```mermaid
graph LR
    BG["Background Thread<br/>BackgroundAgentRunner"]
    Q["Event Queue<br/>maxsize=500"]
    Poll["QTimer (50ms)<br/>_poll_events()"]
    UI["Main Thread<br/>RikuganPanelCore"]
    
    BG -->|"put(TurnEvent)"| Q
    Q -->|"get_nowait()"| Poll
    Poll -->|"handle_event()"| UI
    
    style Q fill:#f9f9f9
```

**Queue overflow behavior**: When the queue fills (500 events), consecutive `TEXT_DELTA` events are **coalesced** to prevent data loss while maintaining responsiveness.

**Sources**: [rikugan/ui/panel_core.py:801-878](), [rikugan/ui/session_controller_base.py](), [rikugan/agent/turn.py]()

---

### 3. Factory + Registry Pattern

Both tools and LLM providers use **registry-based factories** for dynamic instantiation.

**`ToolRegistry`**: Discovers `@tool`-decorated functions via module introspection, generates JSON schemas from type hints, and dispatches calls with argument coercion.

**`ProviderRegistry`**: Maps provider names to factory functions, instantiates on-demand, and caches instances for reuse.

**Example tool registration flow**:
```
@tool decorator → attaches ToolDefinition to function → ToolRegistry.register_module() → discovers via getattr → stores in _tools dict
```

**Sources**: [rikugan/tools/registry.py](), [rikugan/tools/base.py](), [rikugan/providers/registry.py]()

---

### 4. Thread-Safe API Marshalling

IDA Pro requires all API calls on the main thread. The **`@idasync` decorator** marshals function execution to the main thread via `idaapi.execute_sync()`.

**Pattern**: Thread Marshalling Decorator

```python
# Applied automatically by @tool for IDA tools
@idasync
def rename_function(address: str, name: str) -> str:
    ida_name.set_name(ea, name)  # Runs on main thread
```

Binary Ninja's API is thread-safe, so `@idasync` becomes a no-op passthrough on that host.

**Sources**: [rikugan/core/thread_safety.py](), [rikugan/tools/base.py](), [AGENTS.md:441-443]()

---

### 5. Dataclass-First State Design

All structured data uses `@dataclass` instead of dictionaries: `SessionState`, `Message`, `ToolCall`, `ToolResult`, `TurnEvent`, `MutationRecord`, `AnalysisProfile`, etc.

**Benefits**:
- Type-checked field access
- Schema versioning via field additions with defaults
- Serialization via `asdict()` for JSON export
- Immutability where needed via `frozen=True`

**Sources**: [rikugan/state/session.py](), [rikugan/core/types.py](), [rikugan/agent/turn.py](), [rikugan/agent/mutation.py]()

---

## Directory Structure and Code Organization

Rikugan's directory layout enforces layer boundaries and host separation.

### File System Layout

```
rikugan/
├── agent/                      # Layer 3: Agent Core (host-agnostic)
│   ├── loop.py                 # AgentLoop: turn orchestration
│   ├── turn.py                 # TurnEvent definitions
│   ├── context_window.py       # Token management, compaction
│   ├── system_prompt.py        # Prompt builder dispatcher
│   ├── mutation.py             # Mutation tracking for undo
│   ├── exploration_mode.py     # /modify mode state machine
│   ├── plan_mode.py            # /plan mode step parser
│   ├── subagent.py             # SubagentRunner for delegation
│   └── prompts/                # Host-specific base prompts
│       ├── base.py             # Shared prompt sections
│       ├── ida.py              # IDA-specific prompt
│       └── binja.py            # Binary Ninja-specific prompt
│
├── core/                       # Layer 7: Foundation (host-agnostic)
│   ├── config.py               # RikuganConfig, AnalysisProfile
│   ├── types.py                # Message, ToolCall, ToolResult, StreamChunk
│   ├── errors.py               # Exception hierarchy
│   ├── thread_safety.py        # @idasync decorator
│   ├── sanitize.py             # Prompt injection defenses
│   ├── logging.py              # Logging utilities
│   └── host.py                 # Host context singleton
│
├── ida/                        # Layer 1: IDA Host Package
│   ├── tools/
│   │   └── registry.py         # create_default_registry() for IDA
│   └── ui/
│       ├── panel.py            # IDA PluginForm wrapper
│       ├── actions.py          # IDA UI hooks
│       └── session_controller.py  # IDA SessionController
│
├── binja/                      # Layer 1: Binary Ninja Host Package
│   ├── tools/
│   │   ├── registry.py         # create_default_registry() for BN
│   │   ├── common.py           # get_bv(), get_function_at()
│   │   ├── il.py               # IL manipulation tools
│   │   ├── il_transform.py     # IL transformation tools
│   │   └── [other tool modules]
│   └── ui/
│       ├── panel.py            # BN QWidget panel
│       ├── actions.py          # BN action handlers
│       └── session_controller.py  # BN SessionController
│
├── tools/                      # Layer 4: IDA Tool Implementations
│   ├── base.py                 # @tool decorator
│   ├── registry.py             # ToolRegistry class
│   ├── decompiler.py           # IDA Hex-Rays tools
│   ├── microcode.py            # IDA microcode tools
│   └── [other IDA tool modules]
│
├── providers/                  # Layer 5: LLM Providers (host-agnostic)
│   ├── base.py                 # LLMProvider ABC
│   ├── registry.py             # ProviderRegistry
│   ├── anthropic_provider.py   # Claude integration
│   ├── openai_provider.py      # OpenAI integration
│   └── [other provider modules]
│
├── mcp/                        # Layer 6: MCP Client (host-agnostic)
│   ├── manager.py              # MCPManager lifecycle
│   ├── client.py               # MCP protocol client
│   └── bridge.py               # MCP → ToolRegistry bridge
│
├── skills/                     # Layer 6: Skill System (host-agnostic)
│   ├── registry.py             # SkillRegistry discovery
│   ├── loader.py               # SKILL.md parser
│   └── builtins/               # Built-in skill definitions
│
├── state/                      # Layer 7: State Management (host-agnostic)
│   ├── session.py              # SessionState dataclass
│   └── history.py              # SessionHistory auto-save
│
└── ui/                         # Layer 2: Shared UI (host-agnostic)
    ├── panel_core.py           # RikuganPanelCore main widget
    ├── session_controller_base.py  # SessionControllerBase
    ├── chat_view.py            # ChatView message display
    ├── input_area.py           # User input area
    ├── message_widgets.py      # Message bubble widgets
    ├── mutation_log_view.py    # Mutation log panel
    ├── settings_dialog.py      # Settings dialog
    └── qt_compat.py            # PySide6 compatibility layer
```

**Import rules**:
- **Host API modules** (`ida_*`, `binaryninja`) are imported via `importlib.import_module()` inside `try/except ImportError` blocks to prevent crashes when loaded in the wrong host
- **Cross-package imports** use absolute paths: `from rikugan.tools.base import tool`
- **Within a package** also uses absolute imports: `from rikugan.binja.tools.common import get_bv`

**Sources**: [AGENTS.md:7-136](), [rikugan/agent/loop.py:1-51](), [rikugan/core/](), [rikugan/ui/panel_core.py:1-44]()

---

## Multi-Host Abstraction Strategy

Rikugan achieves **~90% code reuse** across IDA Pro and Binary Ninja through layered abstraction.

### Host Abstraction Layers

```mermaid
graph TB
    subgraph "Shared Core (Host-Agnostic)"
        AgentLoop["AgentLoop<br/>rikugan.agent.loop"]
        PanelCore["RikuganPanelCore<br/>rikugan.ui.panel_core"]
        ToolRegistry["ToolRegistry<br/>rikugan.tools.registry"]
        SessionCtrlBase["SessionControllerBase<br/>rikugan.ui.session_controller_base"]
    end
    
    subgraph "IDA Host Layer"
        IDAPanel["IDAProRikuganPanel<br/>rikugan.ida.ui.panel"]
        IDACtrl["IDASessionController<br/>rikugan.ida.ui.session_controller"]
        IDATools["IDA Tools<br/>rikugan.tools.*"]
        IDAPrompt["IDA_BASE_PROMPT<br/>rikugan.agent.prompts.ida"]
        IDASync["@idasync decorator<br/>rikugan.core.thread_safety"]
    end
    
    subgraph "Binary Ninja Host Layer"
        BNPanel["BinaryNinjaRikuganPanel<br/>rikugan.binja.ui.panel"]
        BNCtrl["BinaryNinjaSessionController<br/>rikugan.binja.ui.session_controller"]
        BNTools["BN Tools<br/>rikugan.binja.tools.*"]
        BNPrompt["BINJA_BASE_PROMPT<br/>rikugan.agent.prompts.binja"]
    end
    
    IDAPanel --> PanelCore
    IDACtrl --> SessionCtrlBase
    IDATools --> ToolRegistry
    IDATools --> IDASync
    
    BNPanel --> PanelCore
    BNCtrl --> SessionCtrlBase
    BNTools --> ToolRegistry
    
    AgentLoop --> IDAPrompt
    AgentLoop --> BNPrompt
    
    style AgentLoop fill:#f9f9f9
    style PanelCore fill:#f9f9f9
    style ToolRegistry fill:#f9f9f9
    style SessionCtrlBase fill:#f9f9f9
```

**Abstraction mechanisms**:

| Layer | Abstraction Method | Example |
|-------|-------------------|---------|
| **UI** | Thin host-specific wrapper embeds shared `RikuganPanelCore` | [rikugan/ida/ui/panel.py]() vs [rikugan/binja/ui/panel.py]() |
| **Session Controller** | Host subclass overrides `_get_idb_path()`, `_get_db_instance_id()` | [rikugan/ida/ui/session_controller.py]() vs [rikugan/binja/ui/session_controller.py]() |
| **Tools** | Separate tool modules per host, shared `@tool` decorator | [rikugan/tools/]() vs [rikugan/binja/tools/]() |
| **System Prompt** | Host-specific base prompt + shared sections | [rikugan/agent/prompts/ida.py]() vs [rikugan/agent/prompts/binja.py]() |
| **Threading** | `@idasync` marshals IDA calls, becomes no-op in BN | [rikugan/core/thread_safety.py]() |

**Sources**: [rikugan/ida/ui/panel.py](), [rikugan/binja/ui/panel.py](), [rikugan/ui/panel_core.py:221-258](), [rikugan/ui/session_controller_base.py](), [AGENTS.md:7-136]()

---

## Next Steps

For detailed explanations of the components introduced here, see:

- **[Agent Loop](#3.1)**: Generator-based turn cycle, command parsing, skill resolution, streaming, tool execution, exploration/plan modes
- **[Multi-Host Architecture](#3.2)**: Runtime host detection, tool routing, `@idasync` mechanics, system prompt selection
- **[Session Management](#3.3)**: Multi-tab lifecycle, `SessionState` structure, database instance tracking, auto-save/restore, session forking
- **[Threading Model](#3.4)**: Background thread execution, event queue mechanics, cancellation, queue coalescing, Qt signal avoidance

---

