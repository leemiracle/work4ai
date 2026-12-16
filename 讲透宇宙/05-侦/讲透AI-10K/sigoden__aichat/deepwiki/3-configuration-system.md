<!-- source: DeepWiki mcp.deepwiki.com · repo sigoden/aichat · page 3 Configuration System · fetched 2026-11-19 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.example.yaml](config.example.yaml)
- [src/config/mod.rs](src/config/mod.rs)

</details>



The Configuration System is the central state manager for aichat, implemented as the `Config` struct and exposed globally as `GlobalConfig` (type alias for `Arc<RwLock<Config>>`). This system coordinates all major subsystems: Role, Session, RAG, Agent, and Macro components. The configuration enforces mutual exclusivity constraints between active components using `StateFlags` bitflags and provides a hierarchical override system through the `RoleLike` trait.

Configuration is built from multiple sources with defined precedence: `config.yaml` (base), `.env` file (secrets), environment variables (overrides), and runtime CLI arguments (highest precedence). The system supports three working modes (CMD, REPL, Server), each with different initialization and lifecycle requirements.

**Related Pages:**
- Configuration file structure and parameters: [Configuration File Reference](#3.1)
- State transition mechanics and `RoleLike` trait: [State Management and Context Switching](#3.2)
- Individual component subsystems: [Role System](#3.3), [Session Management](#3.4), [Agent System](#8), [RAG System](#9)

## Core Config Structure

The `Config` struct contains both persisted configuration (loaded from files) and runtime state (active components and flags).

**Config Struct Organization**

```mermaid
graph TB
    subgraph ConfigStruct["Config Struct (lines 99-175)"]
        Config["Config"]
        
        subgraph PersistedSettings["Persisted Settings (Serialized to config.yaml)"]
            ModelParams["model_id: String<br/>temperature: Option&lt;f64&gt;<br/>top_p: Option&lt;f64&gt;"]
            BehaviorFlags["dry_run: bool<br/>stream: bool<br/>save: bool<br/>function_calling: bool<br/>keybindings: String"]
            RAGConfig["rag_embedding_model: Option&lt;String&gt;<br/>rag_reranker_model: Option&lt;String&gt;<br/>rag_top_k: usize<br/>rag_chunk_size: Option&lt;usize&gt;<br/>rag_chunk_overlap: Option&lt;usize&gt;<br/>rag_template: Option&lt;String&gt;"]
            SessionConfig["save_session: Option&lt;bool&gt;<br/>compress_threshold: usize<br/>summarize_prompt: Option&lt;String&gt;<br/>summary_prompt: Option&lt;String&gt;"]
            UISettings["highlight: bool<br/>theme: Option&lt;String&gt;<br/>wrap: Option&lt;String&gt;<br/>wrap_code: bool<br/>left_prompt: Option&lt;String&gt;<br/>right_prompt: Option&lt;String&gt;"]
            FunctionConfig["mapping_tools: IndexMap&lt;String, String&gt;<br/>use_tools: Option&lt;String&gt;"]
            PreludeConfig["repl_prelude: Option&lt;String&gt;<br/>cmd_prelude: Option&lt;String&gt;<br/>agent_prelude: Option&lt;String&gt;"]
            ClientsConfig["clients: Vec&lt;ClientConfig&gt;"]
            DocLoaders["document_loaders: HashMap&lt;String, String&gt;"]
        end
        
        subgraph RuntimeState["Runtime State (#[serde(skip)])"]
            ActiveComponents["role: Option&lt;Role&gt;<br/>session: Option&lt;Session&gt;<br/>rag: Option&lt;Arc&lt;Rag&gt;&gt;<br/>agent: Option&lt;Agent&gt;"]
            WorkingFlags["working_mode: WorkingMode<br/>macro_flag: bool<br/>info_flag: bool"]
            RuntimeData["model: Model<br/>functions: Functions<br/>last_message: Option&lt;LastMessage&gt;<br/>agent_variables: Option&lt;AgentVariables&gt;"]
        end
        
        Config --> ModelParams
        Config --> BehaviorFlags
        Config --> RAGConfig
        Config --> SessionConfig
        Config --> UISettings
        Config --> FunctionConfig
        Config --> PreludeConfig
        Config --> ClientsConfig
        Config --> DocLoaders
        Config --> ActiveComponents
        Config --> WorkingFlags
        Config --> RuntimeData
    end
```

**Sources:** [src/config/mod.rs:99-175]()

The `Config` struct separates persisted settings (serializable to YAML) from runtime state marked `#[serde(skip)]`. Persisted settings include model parameters, behavior flags, RAG configuration, session settings, UI preferences, function calling configuration, prelude strings, client configurations, and document loaders. Runtime state includes the four active optional components (`role`, `session`, `rag`, `agent`), working mode flags, and resolved runtime data like the active `Model` and loaded `Functions`.

## Global Configuration Architecture

AIChat uses a shared configuration model accessible throughout the application via the `GlobalConfig` type.

**GlobalConfig Threading Model**

```mermaid
graph TB
    subgraph EntryPoints["Application Entry Points"]
        Main["main()<br/>(src/main.rs)"]
        REPLCommands["REPL Commands<br/>(.role, .session, .rag, .agent)"]
        ServerEndpoints["HTTP Endpoints<br/>(/v1/chat/completions)"]
    end
    
    subgraph SharedConfig["Shared Configuration (line 243)"]
        GlobalConfig["GlobalConfig = Arc&lt;RwLock&lt;Config&gt;&gt;"]
    end
    
    subgraph AccessPatterns["RwLock Access Patterns"]
        ReadAccess["config.read()<br/>Immutable borrow<br/>Multiple concurrent readers"]
        WriteAccess["config.write()<br/>Mutable borrow<br/>Exclusive single writer"]
    end
    
    subgraph ConcurrentOps["Concurrent Background Tasks"]
        CompressTask["maybe_compress_session()<br/>tokio::spawn (lines 1224-1256)<br/>Reads/writes session state"]
        AutonameTask["maybe_autoname_session()<br/>tokio::spawn (lines 1294-1319)<br/>Reads/writes session autoname"]
        StreamRender["Stream Rendering<br/>Concurrent reads for prompt rendering"]
    end
    
    Main --> GlobalConfig
    REPLCommands --> GlobalConfig
    ServerEndpoints --> GlobalConfig
    
    GlobalConfig --> ReadAccess
    GlobalConfig --> WriteAccess
    
    ReadAccess --> CompressTask
    WriteAccess --> CompressTask
    ReadAccess --> AutonameTask
    WriteAccess --> AutonameTask
    ReadAccess --> StreamRender
```

**Sources:** [src/config/mod.rs:243](), [src/config/mod.rs:1224-1256](), [src/config/mod.rs:1294-1319]()

The `GlobalConfig` type alias (line 243) wraps `Config` in `Arc<RwLock<>>`, enabling safe concurrent access. The `RwLock` allows multiple concurrent readers (via `.read()`) or one exclusive writer (via `.write()`). This is critical for background tasks like `maybe_compress_session()` and `maybe_autoname_session()` which spawn tokio tasks that asynchronously modify session state while the main thread continues rendering output or processing commands.

## Configuration Initialization and Loading

Configuration is built from multiple sources in a well-defined precedence order.

**Configuration Loading Pipeline**

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Init as "Config::init()<br/>(lines 246-287)"
    participant LoadFile as "load_from_file()<br/>(lines 2201-2223)"
    participant LoadDynamic as "load_dynamic()<br/>(lines 2225-2246)"
    participant LoadEnvs as "load_envs()<br/>(lines 2248-2381)"
    participant SetupModel as "setup_model()<br/>(lines 2388-2400)"
    participant LoadFunctions as "load_functions()<br/>(lines 2383-2386)"
    
    Main->>Init: working_mode, info_flag
    
    alt config.yaml exists
        Init->>LoadFile: Config::config_file() path
        LoadFile-->>Init: Config (deserialized from YAML)
    else no config.yaml
        alt AICHAT_PROVIDER env var set
            Init->>LoadDynamic: provider string
            LoadDynamic-->>Init: Config (generated from env)
        else interactive terminal
            Init->>Main: create_config_file()
            Note over Main: Interactive setup wizard
            Main->>LoadFile: New config.yaml created
            LoadFile-->>Init: Config
        end
    end
    
    Init->>LoadEnvs: Overlay environment variables
    Note over LoadEnvs: AICHAT_MODEL, AICHAT_TEMPERATURE,<br/>AICHAT_STREAM, etc.
    
    Init->>SetupModel: Resolve model_id to Model
    SetupModel->>SetupModel: Model::retrieve_model()
    
    Init->>LoadFunctions: Initialize function registry
    LoadFunctions->>LoadFunctions: Functions::init()
    
    Init->>Init: setup_document_loaders()
    Init->>Init: setup_user_agent()
    
    Init-->>Main: Initialized Config
```

**Sources:** [src/config/mod.rs:246-287](), [src/config/mod.rs:2201-2223](), [src/config/mod.rs:2225-2246](), [src/config/mod.rs:2248-2381](), [src/config/mod.rs:2383-2400]()

**Initialization Precedence (lowest to highest):**

1. **Base Configuration (lines 2201-2223)**: Load from `config.yaml` at `Config::config_file()` path using `load_from_file()`, which deserializes YAML into `Config` struct
2. **Dynamic Configuration (lines 2225-2246)**: If no config file exists and `AICHAT_PROVIDER` or `AICHAT_PLATFORM` env var is set, generate minimal config via `load_dynamic()` with synthetic client configuration
3. **Interactive Setup (lines 2624-2681)**: If no config and no env var, prompt user with `create_config_file()` wizard to select provider and create config
4. **Environment Variables (lines 2248-2381)**: Overlay values from `AICHAT_*` prefixed environment variables via `load_envs()`
5. **Model Resolution (lines 2388-2400)**: Resolve `model_id` string to concrete `Model` struct from registry via `setup_model()`
6. **Subsystem Setup (lines 2383-2386, 2402-2409, 2411-2419)**: Initialize `Functions`, set default document loaders, configure user agent

## State Flags and Mutual Exclusivity

The configuration system enforces constraints on which components can be active simultaneously using `StateFlags`.

**StateFlags Definition and Usage**

```mermaid
graph TB
    subgraph StateFlagsDef["StateFlags Bitflags (lines 2583-2592)"]
        Flags["bitflags::bitflags!<br/>StateFlags: u32"]
        ROLE["ROLE = 1 << 0<br/>Role or Session.role active"]
        SESSION_EMPTY["SESSION_EMPTY = 1 << 1<br/>Session exists but is_empty()"]
        SESSION["SESSION = 1 << 2<br/>Session with messages"]
        RAG["RAG = 1 << 3<br/>config.rag is Some"]
        AGENT["AGENT = 1 << 4<br/>config.agent is Some"]
        
        Flags --> ROLE
        Flags --> SESSION_EMPTY
        Flags --> SESSION
        Flags --> RAG
        Flags --> AGENT
    end
    
    subgraph MutualExclusivity["Mutual Exclusivity Rules"]
        Rule1["Agent + Role<br/>DISALLOWED<br/>(see use_role_obj line 881)"]
        Rule2["Agent + Independent RAG<br/>DISALLOWED<br/>(see use_rag line 1345)"]
        Rule3["Session + Role<br/>ALLOWED<br/>(session can wrap role)"]
        Rule4["Multiple Sessions<br/>DISALLOWED<br/>(see use_session line 1074)"]
    end
    
    subgraph StateChecking["State Checking Methods"]
        StateMethod["Config::state()<br/>(lines 433-454)<br/>Returns current StateFlags"]
        AssertState["AssertState enum<br/>(lines 2594-2622)<br/>Validates REPL commands"]
    end
    
    StateMethod --> Flags
    AssertState --> Flags
    
    Flags -.enforces.-> Rule1
    Flags -.enforces.-> Rule2
    Flags -.allows.-> Rule3
    Flags -.enforces.-> Rule4
```

**Sources:** [src/config/mod.rs:2583-2592](), [src/config/mod.rs:433-454](), [src/config/mod.rs:2594-2622]()

The `state()` method (lines 433-454) computes current `StateFlags` from active components:

- **ROLE (1 << 0)**: Set if `config.role.is_some()` OR `config.session.role_name().is_some()`
- **SESSION_EMPTY (1 << 1)**: Set if session exists and `session.is_empty()` returns true
- **SESSION (1 << 2)**: Set if session exists and has messages
- **RAG (1 << 3)**: Set if `config.rag.is_some()`
- **AGENT (1 << 4)**: Set if `config.agent.is_some()`

The `AssertState` enum (lines 2594-2622) provides pattern matching for REPL command validation. For example, `.role` command requires `AssertState::False(AGENT)` to ensure no agent is active. When an agent is active, it takes exclusive control and prevents direct role manipulation (enforced at line 881 in `use_role_obj()`).

## Path Management System

Configuration paths are centralized and support environment variable overrides.

**Path Resolution Hierarchy**

| Path Type | Method (Lines) | Environment Variable | Default Location |
|-----------|----------------|---------------------|------------------|
| Config directory | `config_dir()` (289-298) | `AICHAT_CONFIG_DIR` or `XDG_CONFIG_HOME` | `~/.config/aichat/` |
| Config file | `config_file()` (304-309) | `AICHAT_CONFIG_FILE` | `~/.config/aichat/config.yaml` |
| Roles directory | `roles_dir()` (311-316) | `AICHAT_ROLES_DIR` | `~/.config/aichat/roles/` |
| Role file | `role_file(name)` (318-320) | N/A | `~/.config/aichat/roles/{name}.md` |
| Macros directory | `macros_dir()` (322-327) | `AICHAT_MACROS_DIR` | `~/.config/aichat/macros/` |
| Macro file | `macro_file(name)` (329-331) | N/A | `~/.config/aichat/macros/{name}.yaml` |
| Environment file | `env_file()` (333-337) | `AICHAT_ENV_FILE` | `~/.config/aichat/.env` |
| Messages file | `messages_file()` (340-348) | `AICHAT_MESSAGES_FILE` (or agent-specific) | `~/.config/aichat/messages.md` |
| Sessions directory | `sessions_dir()` (350-358) | `AICHAT_SESSIONS_DIR` (or agent-specific) | `~/.config/aichat/sessions/` |
| Session file | `session_file(name)` (382-387) | N/A | `~/.config/aichat/sessions/{name}.yaml` |
| RAGs directory | `rags_dir()` (360-365) | `AICHAT_RAGS_DIR` | `~/.config/aichat/rags/` |
| RAG file | `rag_file(name)` (389-394) | N/A (or agent-specific) | `~/.config/aichat/rags/{name}.yaml` |
| Functions directory | `functions_dir()` (367-371) | `AICHAT_FUNCTIONS_DIR` | `~/.config/aichat/functions/` |
| Functions file | `functions_file()` (373-376) | N/A | `~/.config/aichat/functions/functions.json` |
| Functions bin dir | `functions_bin_dir()` (378-380) | N/A | `~/.config/aichat/functions/bin/` |
| Agents data directory | `agents_data_dir()` (396-398) | N/A | `~/.config/aichat/agents/` |
| Agent data directory | `agent_data_dir(name)` (400-405) | `{NAME}_DATA_DIR` | `~/.config/aichat/agents/{name}/` |
| Agent config file | `agent_config_file(name)` (407-412) | `{NAME}_CONFIG_FILE` | `~/.config/aichat/agents/{name}/config.yaml` |
| Agent RAG file | `agent_rag_file(agent, rag)` (414-416) | N/A | `~/.config/aichat/agents/{agent}/{rag}.yaml` |
| Agent functions dir | `agent_functions_dir(name)` (422-427) | `{NAME}_FUNCTIONS_DIR` | `~/.config/aichat/functions/agents/{name}/` |
| Models override file | `models_override_file()` (429-431) | N/A | `~/.config/aichat/models-override.yaml` |

**Sources:** [src/config/mod.rs:289-431]()

**Agent Path Isolation:** When `config.agent` is Some, methods like `messages_file()` (lines 340-348) and `sessions_dir()` (lines 350-358) automatically redirect to agent-specific paths via `agent_data_dir()`. For example, `sessions_dir()` returns `agents/{agent_name}/sessions/` instead of the global `sessions/` directory. This isolation allows agents to maintain independent conversation histories and configuration without polluting the global namespace.

**Environment Variable Naming:** Path environment variables use the `AICHAT_` prefix (e.g., `AICHAT_CONFIG_DIR`), while agent-specific variables use the normalized agent name as prefix (e.g., `MY_AGENT_DATA_DIR` for an agent named "my-agent").

## Active Component Management

The configuration manages four optional active components with specific lifecycle methods.

**Component Lifecycle State Machine**

```mermaid
stateDiagram-v2
    [*] --> Bare: "Initial State"
    
    Bare --> RoleActive: "use_role(name)<br/>(lines 874-890)"
    Bare --> SessionEmpty: "use_session(name)<br/>(lines 1073-1127)"
    Bare --> RAGActive: "use_rag(name)<br/>(lines 1340-1372)"
    Bare --> AgentActive: "use_agent(name)<br/>(lines 1488-1516)"
    
    RoleActive --> Bare: "exit_role()<br/>(lines 907-915)"
    RoleActive --> SessionWithRole: "use_session()<br/>(assigns role to session)"
    
    SessionEmpty --> Bare: "exit_session()<br/>(lines 1148-1155)"
    SessionEmpty --> SessionWithRole: "use_role()<br/>(lines 884-886)"
    SessionEmpty --> SessionWithMessages: "add_message()<br/>(first message)"
    
    SessionWithRole --> SessionEmpty: "exit_role()<br/>(lines 909-911)"
    SessionWithRole --> SessionWithMessages: "add_message()"
    
    SessionWithMessages --> Bare: "exit_session()<br/>(saves if save_session=true)"
    
    RAGActive --> Bare: "exit_rag()<br/>(lines 1440-1443)"
    
    AgentActive --> AgentWithSession: "use_session(name)<br/>(lines 1511-1512)"
    AgentActive --> Bare: "exit_agent()<br/>(lines 1557-1564)"
    
    AgentWithSession --> AgentActive: "exit_agent_session()<br/>(lines 1566-1575)"
    AgentWithSession --> Bare: "exit_agent()<br/>(exits agent + session)"
    
    note right of RoleActive
        config.role = Some(Role)
        StateFlags::ROLE
    end note
    
    note right of SessionEmpty
        config.session = Some(Session)
        session.is_empty() = true
        StateFlags::SESSION_EMPTY | ROLE (if role set)
    end note
    
    note right of AgentActive
        config.agent = Some(Agent)
        config.rag = agent.rag()
        StateFlags::AGENT | RAG (if agent has RAG)
    end note
```

**Sources:** [src/config/mod.rs:874-890](), [src/config/mod.rs:1073-1127](), [src/config/mod.rs:1340-1372](), [src/config/mod.rs:1488-1516](), [src/config/mod.rs:907-915](), [src/config/mod.rs:1148-1155](), [src/config/mod.rs:1440-1443](), [src/config/mod.rs:1557-1575]()

**Component Management API by Type:**

### Role Management
- **`use_role(name: &str)`** (lines 874-877): Load role from file/builtin and activate via `use_role_obj()`
- **`use_role_obj(role: Role)`** (lines 879-890): Activate role directly; checks `agent.is_some()` and bails if true (line 881); if session exists, assigns role to session via `session.set_role()`, else sets `config.role`
- **`exit_role()`** (lines 907-915): Clear active role; if session exists and not empty, calls `session.guard_empty()` then `session.clear_role()`, else sets `config.role = None`
- **`retrieve_role(name: &str)`** (lines 917-947): Load role from `roles/{name}.md` or builtin registry, merge with current model config
- **`edit_role()`** (lines 964-982): Open active role's file in editor; requires non-empty session or standalone role
- **Constraint:** `use_role_obj()` bails if `config.agent.is_some()` (line 881)

### Session Management
- **`use_session(name: Option<&str>)`** (lines 1073-1127): Create new or load existing session; checks for existing session at line 1074 and bails; loads from `sessions/{name}.yaml` if exists; offers to incorporate last message if starting new session
- **`exit_session()`** (lines 1148-1155): Save and close session via `session.exit()`, calls `discontinuous_last_message()`
- **`save_session(name: Option<&str>)`** (lines 1157-1173): Persist session to file, uses autoname if available
- **`empty_session()`** (lines 1194-1205): Clear all messages via `session.clear_messages()`, syncs agent state if agent active
- **`edit_session()`** (lines 1175-1192): Save, open in editor, reload from file
- **Constraint:** Cannot activate multiple sessions (checked at line 1074)

### RAG Management
- **`use_rag(config, name, abort_signal)`** (lines 1340-1372): Initialize new or load existing RAG; checks agent at line 1345 and bails; creates temp RAG if name is None; loads from `rags/{name}.yaml` if exists
- **`exit_rag()`** (lines 1440-1443): Sets `config.rag = None`
- **`edit_rag_docs(config, abort_signal)`** (lines 1374-1408): Edit RAG document list in temp file, refresh documents on save
- **`rebuild_rag(config, abort_signal)`** (lines 1410-1420): Force rebuild of RAG indices
- **Constraint:** `use_rag()` bails if `config.agent.is_some()` (line 1345); agent owns its RAG

### Agent Management
- **`use_agent(config, name, session, abort_signal)`** (lines 1488-1516): Initialize agent via `Agent::init()`, set `config.rag` from `agent.rag()`, optionally create/load session, initialize agent variables
- **`exit_agent()`** (lines 1557-1564): Exit session via `exit_session()`, clear `config.agent` and `config.rag`, call `discontinuous_last_message()`
- **`exit_agent_session()`** (lines 1566-1575): Exit only the session, call `agent.exit_session()`, reinitialize shared variables if in REPL mode
- **Behavior:** Agent automatically takes ownership of RAG lifecycle; sets `config.rag = agent.rag()` at line 1508

## RoleLike Trait and Configuration Hierarchy

The `RoleLike` trait enables polymorphic configuration where Sessions, Agents, and Roles can all override model parameters.

**RoleLike Trait and Configuration Override Chain**

```mermaid
graph TB
    subgraph RoleLikeTrait["RoleLike Trait (src/config/role.rs)"]
        Trait["trait RoleLike<br/>model() -> &Model<br/>temperature() -> Option&lt;f64&gt;<br/>top_p() -> Option&lt;f64&gt;<br/>use_tools() -> Option&lt;String&gt;<br/>set_model(model: Model)<br/>set_temperature(value)<br/>set_top_p(value)<br/>set_use_tools(value)"]
    end
    
    subgraph Implementors["Implementors"]
        Role["Role<br/>(src/config/role.rs)<br/>Direct parameter storage"]
        Session["Session<br/>(src/config/session.rs)<br/>Wraps optional Role<br/>+ model override"]
        Agent["Agent<br/>(src/config/agent.rs)<br/>From AgentConfig<br/>+ model override"]
    end
    
    subgraph ConfigMethods["Config Methods (src/config/mod.rs)"]
        CurrentModel["current_model()<br/>(lines 502-512)<br/>Precedence chain traversal"]
        ExtractRole["extract_role()<br/>(lines 526-543)<br/>Coalesce to standalone Role"]
        RoleLikeMut["role_like_mut()<br/>(lines 514-524)<br/>Polymorphic mutable access"]
    end
    
    Trait -.implements.-> Role
    Trait -.implements.-> Session
    Trait -.implements.-> Agent
    
    CurrentModel -->|"1. Check session"| Session
    CurrentModel -->|"2. Check agent"| Agent
    CurrentModel -->|"3. Check role"| Role
    CurrentModel -->|"4. Fallback"| ConfigBase["Config base<br/>(config.model)"]
    
    ExtractRole --> CurrentModel
    RoleLikeMut --> CurrentModel
```

**Sources:** [src/config/mod.rs:502-512](), [src/config/mod.rs:514-524](), [src/config/mod.rs:526-543](), [src/config/role.rs]()

**Configuration Override Precedence (highest to lowest):**

1. **Session Level** (line 503-504): If `config.session.is_some()`, return `session.model()`
2. **Agent Level** (line 505-506): If `config.agent.is_some()` (and no session), return `agent.model()`
3. **Role Level** (line 507-508): If `config.role.is_some()` (and no session/agent), return `role.model()`
4. **Config Base** (line 509-511): Fallback to `&config.model`

**Key Methods:**

- **`current_model() -> &Model`** (lines 502-512): Traverses precedence chain to return active model reference
- **`role_like_mut() -> Option<&mut dyn RoleLike>`** (lines 514-524): Returns mutable reference to active RoleLike implementor (Session > Agent > Role), enabling polymorphic parameter updates
- **`extract_role() -> Role`** (lines 526-543): Coalesces current configuration into standalone `Role` object by copying active model and parameters; used for macro execution and prelude application where a concrete `Role` is needed

The `RoleLike` trait abstraction enables uniform handling of model parameters across Session, Agent, and Role components, with setters delegating to the appropriate active component via `role_like_mut()`.

## Configuration Update Operations

Runtime configuration updates follow a pattern of delegating to the active component when present.

**Runtime Configuration Update Methods**

| Setting | Method (Lines) | Delegation Pattern |
|---------|----------------|--------------------|
| Temperature | `set_temperature(value)` (766-771) | Calls `role_like_mut().set_temperature()` if available, else sets `config.temperature` |
| Top-P | `set_top_p(value)` (773-778) | Calls `role_like_mut().set_top_p()` if available, else sets `config.top_p` |
| Use Tools | `set_use_tools(value)` (780-785) | Calls `role_like_mut().set_use_tools()` if available, else sets `config.use_tools` |
| Max Output Tokens | `set_max_output_tokens(value)` (844-855) | Modifies model in active component via `role_like_mut()` or `config.model` directly |
| Model | `set_model(model_id)` (857-866) | Retrieves model, calls `role_like_mut().set_model()` if available, else sets `config.model` |
| Save Session | `set_save_session(value)` (787-793) | Calls `session.set_save_session()` if session active, else sets `config.save_session` |
| Compress Threshold | `set_compress_threshold(value)` (795-801) | Calls `session.set_compress_threshold()` if session active, else sets `config.compress_threshold` |
| RAG Reranker Model | `set_rag_reranker_model(config, value)` (803-816) | Validates model, updates via `update_rag()` if RAG active, else sets `config.rag_reranker_model` |
| RAG Top-K | `set_rag_top_k(config, value)` (818-828) | Updates via `update_rag()` if RAG active, else sets `config.rag_top_k` |

**Sources:** [src/config/mod.rs:766-866](), [src/config/mod.rs:803-828]()

**Delegation Patterns:**

1. **RoleLike Parameters** (temperature, top_p, use_tools, model): Check `role_like_mut()` for active Session/Agent/Role, delegate setter call, otherwise update `config.*` field
2. **Session Parameters** (save_session, compress_threshold): Check `config.session.as_mut()`, delegate setter call, otherwise update `config.*` field
3. **RAG Parameters** (reranker_model, top_k): Check `config.rag.is_some()`, use helper function `update_rag()` (lines 2723-2734 in original, not shown in excerpt) to clone-mutate-replace Arc, otherwise update `config.rag_*` fields

This delegation ensures changes affect the active component rather than global defaults. For example, setting temperature while a session is active updates that session's temperature, not the base config temperature.

## Environment Variable Loading

Environment variables provide deployment-specific overrides using the `AICHAT_` prefix.

**Environment Variable System**

```mermaid
graph LR
    subgraph EnvVars["Environment Variables (AICHAT_* prefix)"]
        AICHAT_MODEL["AICHAT_MODEL<br/>(line 2249)"]
        AICHAT_TEMPERATURE["AICHAT_TEMPERATURE<br/>(line 2252)"]
        AICHAT_STREAM["AICHAT_STREAM<br/>(line 2262)"]
        AICHAT_FUNCTION_CALLING["AICHAT_FUNCTION_CALLING<br/>(line 2283)"]
        AICHAT_RAG_EMBEDDING_MODEL["AICHAT_RAG_EMBEDDING_MODEL<br/>(line 2318)"]
        AICHAT_HIGHLIGHT["AICHAT_HIGHLIGHT<br/>(line 2343)"]
        AICHAT_REPL_PRELUDE["AICHAT_REPL_PRELUDE<br/>(line 2295)"]
        AICHAT_SAVE_SESSION["AICHAT_SAVE_SESSION<br/>(line 2305)"]
    end
    
    subgraph ConfigFields["Config Fields"]
        model_id["model_id: String"]
        temperature["temperature: Option&lt;f64&gt;"]
        stream["stream: bool"]
        function_calling["function_calling: bool"]
        rag_embedding_model["rag_embedding_model: Option&lt;String&gt;"]
        highlight["highlight: bool"]
        repl_prelude["repl_prelude: Option&lt;String&gt;"]
        save_session["save_session: Option&lt;bool&gt;"]
    end
    
    AICHAT_MODEL --> model_id
    AICHAT_TEMPERATURE --> temperature
    AICHAT_STREAM --> stream
    AICHAT_FUNCTION_CALLING --> function_calling
    AICHAT_RAG_EMBEDDING_MODEL --> rag_embedding_model
    AICHAT_HIGHLIGHT --> highlight
    AICHAT_REPL_PRELUDE --> repl_prelude
    AICHAT_SAVE_SESSION --> save_session
```

**Sources:** [src/config/mod.rs:2248-2381](), [src/config/mod.rs:2422-2439]()

The `load_envs()` method (lines 2248-2381) reads environment variables with the `AICHAT_` prefix via `get_env_name()` helper (defined in `src/utils.rs`). The method overlays these values onto the config loaded from `config.yaml`.

**Environment Variable Types:**

- **String Values** (lines 2249, 2268, 2273, etc.): Direct assignment via `env::var()`, e.g., `AICHAT_MODEL` → `config.model_id`
- **Numeric Values** (lines 2252-2257, 2308-2310, 2324-2326): Parsed via `read_env_value::<T>()`, e.g., `AICHAT_TEMPERATURE` → `config.temperature`
- **Boolean Values** (lines 2259-2267, 2279-2281, 2343-2345): Parsed via `read_env_bool()`, supporting "true"/"false", "1"/"0", e.g., `AICHAT_STREAM` → `config.stream`
- **Optional Boolean Values** (lines 2305-2307): Parsed as `Option<Option<bool>>` via `read_env_bool()` where "null" string sets to None, e.g., `AICHAT_SAVE_SESSION` → `config.save_session`
- **JSON Structures** (lines 2286-2290, 2337-2341): Parsed via `serde_json::from_str()`, e.g., `AICHAT_MAPPING_TOOLS` → `config.mapping_tools`

**Special Handling:**

- **Theme Detection** (lines 2349-2361): If `AICHAT_HIGHLIGHT=true` and `AICHAT_THEME` not set, uses `color_scheme()` to auto-detect terminal theme (dark/light)
- **NO_COLOR Standard** (line 2346-2348): Respects `NO_COLOR` env var to disable highlighting globally
- **.env File** (lines 2422-2439): `load_env_file()` reads `~/.config/aichat/.env` before config init, useful for API keys; supports `KEY=VALUE` format with `#` comments

**Variable Naming Convention:** All aichat environment variables use `AICHAT_` prefix, except standard vars like `EDITOR`, `NO_COLOR`, `COLORTERM`, and `XDG_CONFIG_HOME`.

## Info and Export System

The configuration provides introspection through `info()` and component-specific export methods.

**Info and Export System**

```mermaid
graph TB
    ConfigInfo["Config::info()<br/>(lines 545-568)"]
    
    AgentInfo["agent.export()<br/>Agent definition + config<br/>+ session if active<br/>(lines 546-558)"]
    SessionInfo["session.export()<br/>Session metadata<br/>+ message history<br/>(lines 559-560)"]
    RoleInfo["role.export()<br/>Role configuration<br/>(lines 561-562)"]
    RAGInfo["rag.export()<br/>RAG configuration<br/>+ documents<br/>(lines 563-564)"]
    SysInfo["sysinfo()<br/>System-wide settings<br/>+ paths<br/>(lines 565-567, 570-627)"]
    
    ConfigInfo -->|"if agent.is_some()"| AgentInfo
    ConfigInfo -->|"else if session.is_some()"| SessionInfo
    ConfigInfo -->|"else if role.is_some()"| RoleInfo
    ConfigInfo -->|"else if rag.is_some()"| RAGInfo
    ConfigInfo -->|"else"| SysInfo
    
    AgentInfo -->|"if agent has session"| SessionInfo
```

**Sources:** [src/config/mod.rs:545-568](), [src/config/mod.rs:570-627]()

**Context-Aware Info Hierarchy:**

The `info()` method (lines 545-568) returns context-aware output based on active components, following priority order:

1. **Agent Active** (lines 546-558): Call `agent.export()` to show agent definition, instructions, variables, functions, and RAG config. If agent has active session, format and indent `session.export()` output underneath agent info
2. **Session Active** (lines 559-560): Call `session.export()` to show session name, role, model, token usage, and message count
3. **Role Active** (lines 561-562): Call `role.export()` to show role name, prompt, model, and parameters
4. **RAG Active** (lines 563-564): Call `rag.export()` to show RAG name, embedding model, reranker, documents, and index stats
5. **Default** (lines 565-567): Call `sysinfo()` to show global configuration

**System Info Format:**

The `sysinfo()` method (lines 570-627) returns formatted key-value pairs including:
- Model parameters: model, temperature, top_p, use_tools, max_output_tokens
- Session settings: save_session, compress_threshold
- RAG settings: rag_reranker_model, rag_top_k
- Behavior flags: dry_run, function_calling, stream, save
- UI settings: keybindings, wrap, wrap_code, highlight, theme
- File paths: config_file, env_file, roles_dir, sessions_dir, rags_dir, macros_dir, functions_dir, messages_file, log_path

This info system provides introspection for debugging and is used by the `.info` REPL command.

## Message Persistence

Non-session messages are appended to a global messages file for history tracking.

**Message Saving Flow**

```mermaid
sequenceDiagram
    participant Chat as "Chat Completion"
    participant AfterHook as "after_chat_completion()"
    participant SaveMsg as "save_message()"
    participant File as "messages.md"
    
    Chat->>AfterHook: input, output, tool_results
    
    alt tool_results not empty
        AfterHook-->>Chat: Skip save (mid-tool-call)
    else final response
        AfterHook->>SaveMsg: input, output
        
        alt has active session
            SaveMsg->>Session: session.add_message()
            Note over Session: Persisted in session.yaml
        else no session and config.save=true
            SaveMsg->>File: Append to messages.md
            Note over File: Format: # CHAT: {summary} [{timestamp}]
        end
    end
```

**Sources:** [src/config/mod.rs:2049-2128]()

The `save_message()` method (lines 2076-2128) implements the persistence logic:
1. If input has an associated session, delegate to `session.add_message()` 
2. Else if `config.save` is true, append to `messages_file()` in markdown format
3. Include scope information (role name, RAG name) in the header
4. Include tool call information if present in `<tool_calls>` XML tags

The format preserves the full conversation context with timestamps, making it useful for post-hoc analysis and debugging.

---

**Sources:** [src/config/mod.rs:1-2745]()

---

