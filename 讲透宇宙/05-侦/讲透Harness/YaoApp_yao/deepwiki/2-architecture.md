<!-- source: DeepWiki mcp.deepwiki.com · repo YaoApp/yao · page 2 Architecture · fetched 2026-11-13 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/assistant/agent.go](agent/assistant/agent.go)
- [agent/assistant/load.go](agent/assistant/load.go)
- [agent/assistant/search.go](agent/assistant/search.go)
- [agent/assistant/types.go](agent/assistant/types.go)
- [agent/context/chat.go](agent/context/chat.go)
- [agent/context/message.go](agent/context/message.go)
- [agent/context/types.go](agent/context/types.go)
- [agent/i18n/builtin.go](agent/i18n/builtin.go)
- [agent/load.go](agent/load.go)
- [agent/load_test.go](agent/load_test.go)
- [agent/robot/DESIGN.md](agent/robot/DESIGN.md)
- [agent/robot/TECHNICAL.md](agent/robot/TECHNICAL.md)
- [agent/robot/TODO.md](agent/robot/TODO.md)
- [agent/robot/executor/standard/agent.go](agent/robot/executor/standard/agent.go)
- [agent/robot/executor/standard/run.go](agent/robot/executor/standard/run.go)
- [agent/robot/executor/standard/runner.go](agent/robot/executor/standard/runner.go)
- [agent/robot/executor/standard/tasks_test.go](agent/robot/executor/standard/tasks_test.go)
- [agent/robot/executor/standard/validator.go](agent/robot/executor/standard/validator.go)
- [agent/robot/types/config.go](agent/robot/types/config.go)
- [agent/robot/types/enums.go](agent/robot/types/enums.go)
- [agent/robot/types/enums_test.go](agent/robot/types/enums_test.go)
- [agent/robot/types/errors.go](agent/robot/types/errors.go)
- [agent/robot/types/robot.go](agent/robot/types/robot.go)
- [agent/robot/types/robot_test.go](agent/robot/types/robot_test.go)
- [agent/types/types.go](agent/types/types.go)
- [assert/asserter.go](assert/asserter.go)
- [assert/asserter_test.go](assert/asserter_test.go)
- [assert/helpers.go](assert/helpers.go)
- [cmd/dump.go](cmd/dump.go)
- [cmd/inspect.go](cmd/inspect.go)
- [cmd/migrate.go](cmd/migrate.go)
- [cmd/pack.go](cmd/pack.go)
- [cmd/restore.go](cmd/restore.go)
- [cmd/root.go](cmd/root.go)
- [cmd/run.go](cmd/run.go)
- [cmd/start.go](cmd/start.go)
- [cmd/version.go](cmd/version.go)
- [config/config.go](config/config.go)
- [data/bindata.go](data/bindata.go)
- [engine/load.go](engine/load.go)
- [engine/load_test.go](engine/load_test.go)
- [openapi/oauth/providers/user/team.go](openapi/oauth/providers/user/team.go)
- [openapi/team/team.go](openapi/team/team.go)
- [openapi/tests/user/member_test.go](openapi/tests/user/member_test.go)
- [openapi/tests/user/team_config_robot_test.go](openapi/tests/user/team_config_robot_test.go)
- [openapi/tests/user/team_config_test.go](openapi/tests/user/team_config_test.go)
- [openapi/user/README.md](openapi/user/README.md)
- [openapi/user/config.go](openapi/user/config.go)
- [openapi/user/entry.go](openapi/user/entry.go)
- [openapi/user/login.go](openapi/user/login.go)
- [openapi/user/member.go](openapi/user/member.go)
- [openapi/user/oauth.go](openapi/user/oauth.go)
- [openapi/user/team.go](openapi/user/team.go)
- [openapi/user/types.go](openapi/user/types.go)
- [openapi/user/user.go](openapi/user/user.go)
- [openapi/user/utils.go](openapi/user/utils.go)
- [pack/pack.go](pack/pack.go)
- [share/api_test.go](share/api_test.go)
- [sui/api/render.go](sui/api/render.go)
- [sui/core/build.go](sui/core/build.go)
- [sui/core/compile.go](sui/core/compile.go)
- [sui/core/context.go](sui/core/context.go)
- [sui/core/data.go](sui/core/data.go)
- [sui/core/event.go](sui/core/event.go)
- [sui/core/injections.go](sui/core/injections.go)
- [sui/core/jit.go](sui/core/jit.go)
- [sui/core/parser.go](sui/core/parser.go)
- [sui/core/script.go](sui/core/script.go)
- [sui/core/token.go](sui/core/token.go)
- [sui/core/token_test.go](sui/core/token_test.go)
- [sui/core/translate.go](sui/core/translate.go)
- [sui/core/types.go](sui/core/types.go)
- [sui/core/utils.go](sui/core/utils.go)
- [sui/libsui/index.ts](sui/libsui/index.ts)
- [sui/libsui/utils.ts](sui/libsui/utils.ts)
- [sui/storages/local/build.go](sui/storages/local/build.go)
- [yao/assistants/keyword/prompts.yml](yao/assistants/keyword/prompts.yml)
- [yao/assistants/keyword/src/index.ts](yao/assistants/keyword/src/index.ts)
- [yao/assistants/needsearch/prompts.yml](yao/assistants/needsearch/prompts.yml)
- [yao/assistants/needsearch/src/index.ts](yao/assistants/needsearch/src/index.ts)

</details>



## Purpose and Scope

This page provides a high-level overview of Yao's system architecture, focusing on how the three major subsystems interact: the **SUI Framework** (web interface), the **AI Agent Framework** (autonomous agents), and **User/Team Management** (with integrated robot members). It describes the application lifecycle, component loading sequence, and cross-system interactions.

For detailed information on specific subsystems, refer to these related pages:
- [Application Engine and Lifecycle](#3)
- [SUI Framework](#4)
- [AI Agent Framework](#5)
- [User and Team Management](#6)
- [Development and Build System](#7)

## High-Level Architecture

Yao is a comprehensive application framework with three major subsystems orchestrated by a central Engine. The **SUI System** provides server-side UI rendering with component-based templates. The **AI Agent Framework** includes both general-purpose Assistants and autonomous Robot Agents. The **User/Team Management** system uniquely integrates human users and AI robots as first-class team members.

### Overall System Architecture

```mermaid
graph TB
    subgraph "Core_Application"
        Main["main.go<br/>Application Entry"]
        Engine["Engine<br/>engine.Load()"]
        Config["config.Config<br/>app.yao, .env"]
    end
    
    subgraph "SUI_Web_Interface"
        SUICore["sui/core<br/>Page Building"]
        SUIApi["sui/api<br/>Process Handlers"]
        SUIStorage["sui/storages<br/>Local/Azure"]
        Templates["Templates<br/>Blocks & Components"]
    end
    
    subgraph "AI_Agent_Framework"
        Assistant["agent/assistant<br/>LLM Orchestration"]
        Robot["agent/robot<br/>Autonomous Agents"]
        AgentTest["agent/test<br/>Testing Framework"]
    end
    
    subgraph "User_Team_Management"
        UserAPI["openapi/user<br/>Auth & Profile"]
        TeamAPI["openapi/user<br/>Team Management"]
        OAuth["openapi/oauth<br/>Providers"]
    end
    
    subgraph "Data_Storage"
        DB[("Database<br/>share.DB")]
        Redis[("Redis<br/>session")]
        KB[("Knowledge Base<br/>kb.Collection")]
        Store[("store.Pools<br/>Data Persistence")]
    end
    
    subgraph "External_Integrations"
        LLM["connector.Connectors<br/>OpenAI/DeepSeek"]
        MCP["mcp.Clients<br/>Tool Integration"]
        Search["Search Services<br/>Web/KB/DB"]
    end
    
    Main --> Engine
    Engine --> Config
    Engine --> SUICore
    Engine --> Assistant
    Engine --> UserAPI
    
    SUICore --> SUIApi
    SUICore --> SUIStorage
    SUIStorage --> Templates
    SUIApi --> DB
    
    Assistant --> Robot
    Assistant --> LLM
    Assistant --> MCP
    Assistant --> Search
    Assistant --> KB
    AgentTest --> Assistant
    
    UserAPI --> TeamAPI
    TeamAPI --> OAuth
    UserAPI --> DB
    TeamAPI --> Redis
    
    Robot --> TeamAPI
    Robot --> KB
    
    SUICore -.renders.-> UserAPI
```

**Key Subsystems:**

| Subsystem | Location | Purpose |
|-----------|----------|---------|
| **SUI Framework** | `sui/` | Server-side UI rendering with templates, components, and data binding |
| **AI Agents** | `agent/` | Assistant (LLM orchestration) + Robot (autonomous execution) |
| **User/Team** | `openapi/user/` | Authentication, teams with human and robot members |
| **Engine** | `engine/` | Component loading, initialization, lifecycle management |

Sources:
- [engine/load.go:88-373]()
- [cmd/start.go:51-231]()
- [sui/core/build.go:21-138]()
- [agent/assistant/agent.go:18-534]()
- [agent/robot/types/robot.go:12-240]()
- [openapi/user/login.go:103-380]()

## Major Subsystems

### SUI Framework (Web Interface)

The SUI system implements server-side page rendering with a sophisticated component model and three-tier caching. Pages are compiled from HTML templates with data binding syntax, assembled with reusable components, and delivered with compiled TypeScript/CSS assets.

```mermaid
graph TB
    subgraph "Request_Processing"
        HTTP["HTTP /render/route"]
        RequestCtx["sui/api.Request<br/>Context & Auth"]
        Cache["Cache Lookup<br/>compiled pages"]
    end
    
    subgraph "Page_Building"
        MakeCache["core.Page.Build()<br/>Parse & Compile"]
        Parser["TemplateParser<br/>Data Binding"]
        Builder["BuildComponents()<br/>Assembly"]
        Compiler["CompileTS/CSS<br/>Asset Pipeline"]
    end
    
    subgraph "Component_System"
        Templates["Template.Pages<br/>UI Frameworks"]
        Blocks["Blocks<br/>Reusable Sections"]
        Components["Components<br/>Custom Elements"]
        JIT["JIT Components<br/>Dynamic Loading"]
    end
    
    subgraph "Storage"
        Local["storages/local<br/>Filesystem"]
        Azure["storages/azure<br/>Cloud Storage"]
        Bindata["data/bindata.go<br/>Embedded Assets"]
    end
    
    HTTP --> RequestCtx
    RequestCtx --> Cache
    Cache -->|Miss| MakeCache
    Cache -->|Hit| Response["HTML Response"]
    
    MakeCache --> Parser
    Parser --> Builder
    Builder --> Templates
    Builder --> Blocks
    Builder --> Components
    Builder --> JIT
    Builder --> Compiler
    Compiler --> Response
    
    Templates --> Local
    Templates --> Azure
    Blocks --> Local
    Components --> Local
    Bindata --> Templates
```

**Key Files:**

| Component | File | Responsibility |
|-----------|------|----------------|
| Page Builder | `sui/core/build.go` | HTML parsing, component assembly, asset compilation |
| Parser | `sui/core/parser.go` | Data binding, template rendering, translations |
| Request Handler | `sui/api/request.go` | Cache management, auth guards, request routing |
| Storage | `sui/storages/local/` | Template and page persistence |

Sources:
- [sui/core/build.go:21-881]()
- [sui/core/parser.go:102-870]()
- [sui/api/request.go:30-296]()
- [sui/storages/local/local.go:12-138]()
- [data/bindata.go:1-2991]()

### AI Agent Framework

The framework has two primary systems: **Assistants** for general LLM orchestration and **Robot Agents** for autonomous execution. Assistants provide streaming, tool execution, and automated search. Robots execute a 6-phase pipeline (Inspiration → Goals → Tasks → Run → Delivery → Learning) with multi-turn validation.

```mermaid
graph TB
    subgraph "Assistant_LLM_Orchestration"
        Stream["assistant.Assistant.Stream()<br/>Main Entry"]
        Context["agent/context.Context<br/>Memory & Stack"]
        LLMCall["llm.Connector<br/>OpenAI/DeepSeek"]
        ToolExec["Tool Execution<br/>with Retry"]
        Search["AutoSearch<br/>Web/KB/DB"]
    end
    
    subgraph "Robot_Autonomous_Execution"
        Manager["robot/manager.Manager<br/>Orchestration"]
        Trigger["Triggers<br/>Clock/Human/Event"]
        Pool["robot/pool.Pool<br/>Worker Queue"]
        Executor["robot/executor<br/>6-Phase Pipeline"]
    end
    
    subgraph "Execution_Phases"
        P0["P0: Inspiration<br/>Clock Context"]
        P1["P1: Goals<br/>Objective Setting"]
        P2["P2: Tasks<br/>Planning"]
        P3["P3: Run<br/>Execution"]
        P4["P4: Delivery<br/>Multi-Channel"]
        P5["P5: Learning<br/>KB Update"]
    end
    
    subgraph "Testing_Validation"
        AgentTest["agent/test<br/>Test Framework"]
        Assert["yao/assert<br/>Assertions"]
        Validator["Two-Layer Validator<br/>Rules + Semantic"]
    end
    
    subgraph "Storage"
        KB[("kb.Collection<br/>Knowledge Base")]
        ExecStore[("__yao.agent_execution<br/>Execution Log")]
        MemberDB[("__yao.member<br/>Robot Config")]
    end
    
    Stream --> Context
    Context --> LLMCall
    LLMCall --> ToolExec
    LLMCall --> Search
    Search --> KB
    
    Manager --> Trigger
    Trigger --> Pool
    Pool --> Executor
    Executor --> P0
    P0 --> P1
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> P5
    P3 --> Validator
    Validator --> Assert
    P5 --> KB
    Executor --> ExecStore
    Manager --> MemberDB
    
    Stream --> AgentTest
    Executor --> AgentTest
```

**Key Components:**

| System | Location | Purpose |
|--------|----------|---------|
| Assistant | `agent/assistant/agent.go` | Streaming LLM orchestration, tool calls, search |
| Robot Manager | `agent/robot/manager/` | Trigger handling, scheduling, pool management |
| Executor | `agent/robot/executor/` | 6-phase pipeline execution |
| Agent Test | `agent/test/` | Standard, dynamic, and script-based testing |

Sources:
- [agent/assistant/agent.go:18-534]()
- [agent/robot/TODO.md:1-900]()
- [agent/robot/types/robot.go:12-240]()
- [agent/robot/DESIGN.md:1-800]()
- [agent/robot/TECHNICAL.md:1-800]()

### User and Team Management with Robot Integration

The system implements multi-stage authentication with temporary scoped tokens and a **unified team model** where both human users and AI robots are first-class members. Robot members have unique email addresses, system prompts, authorized sender lists, and full AI configuration.

```mermaid
graph TB
    subgraph "Authentication_Flow"
        Entry["openapi/user.Entry()<br/>Unified Entry Point"]
        Verify["Email/Mobile Verify<br/>Captcha + OTP"]
        Login["Login Flow<br/>Local + OAuth"]
        MFA["MFA Verification<br/>TOTP/SMS"]
        TeamSelect["Team Selection<br/>Multi-tenant"]
    end
    
    subgraph "Token_System"
        TempTokens["oauth/token<br/>Temporary Tokens"]
        EntryScope["ScopeEntryVerification"]
        MFAScope["ScopeMFAVerification"]
        TeamScope["ScopeTeamSelection"]
        FinalTokens["Final Tokens<br/>ID/Access/Refresh"]
    end
    
    subgraph "Team_Structure"
        Teams[("__yao.team<br/>Teams")]
        Members[("__yao.member<br/>Members")]
        Invites[("__yao.invitation<br/>Invitations")]
        Roles["Role System<br/>Owner/Admin/Member"]
    end
    
    subgraph "Member_Types"
        UserMember["member_type: 'user'<br/>Human Members"]
        RobotMember["member_type: 'robot'<br/>Robot Members"]
    end
    
    subgraph "Robot_Configuration"
        RobotEmail["robot_email<br/>Unique Identifier"]
        SystemPrompt["system_prompt<br/>Identity & Role"]
        AuthSenders["authorized_senders<br/>Email Whitelist"]
        AIConfig["robot_config<br/>LLM/Agents/MCP"]
        AutonomousMode["autonomous_mode<br/>Enable/Disable"]
    end
    
    Entry --> Verify
    Verify --> Login
    Login --> MFA
    MFA --> TeamSelect
    
    Verify --> EntryScope
    MFA --> MFAScope
    TeamSelect --> TeamScope
    TeamScope --> FinalTokens
    
    TeamSelect --> Teams
    Teams --> Members
    Teams --> Invites
    Members --> Roles
    
    Members --> UserMember
    Members --> RobotMember
    
    RobotMember --> RobotEmail
    RobotMember --> SystemPrompt
    RobotMember --> AuthSenders
    RobotMember --> AIConfig
    RobotMember --> AutonomousMode
```

**Integration Points:**

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Unified Entry | `openapi/user/entry.go` | Single endpoint for login/register with verification |
| Temporary Tokens | `openapi/oauth/token.go` | Scoped access during multi-step auth |
| Team API | `openapi/user/team.go` | Team CRUD, invitations, member management |
| Member Model | `__yao.member` | Unified model for users and robots |
| Robot Cache | `agent/robot/cache/` | Load robots from `__yao.member` where `autonomous_mode=true` |

Sources:
- [openapi/user/login.go:103-380]()
- [openapi/user/team.go:30-600]()
- [openapi/user/types.go:1-400]()
- [agent/robot/types/robot.go:9-240]()
- [agent/robot/DESIGN.md:108-240]()

## Application Lifecycle

### Startup Flow

The application follows a carefully orchestrated startup sequence with 14 distinct component loading phases. The Engine loads components in dependency order, ensuring database connections before models, V8 runtime before scripts, etc.

```mermaid
graph TD
    Start["yao start"] --> Boot["cmd.Boot()<br/>Load .env & Config"]
    Boot --> CheckEmpty{"setup.IsEmptyDir()?"}
    
    CheckEmpty -->|Yes| Install["setup.Install()<br/>Copy Default App"]
    CheckEmpty -->|No| LoadEngine
    
    Install --> LoadEngine["engine.Load(config)<br/>Component Initialization"]
    
    LoadEngine --> S1["1. share.DBConnect()<br/>Database"]
    LoadEngine --> S2["2. cert.Load()<br/>Certificates"]
    LoadEngine --> S3["3. connector.Load()<br/>Connectors"]
    LoadEngine --> S4["4. runtime.Start()<br/>V8 Runtime"]
    LoadEngine --> S5["5. script.Load()<br/>Scripts"]
    LoadEngine --> S6["6. model.Load()<br/>Models"]
    LoadEngine --> S7["7. flow.Load()<br/>Flows"]
    LoadEngine --> S8["8. plugin.Load()<br/>Plugins"]
    LoadEngine --> S9["9. api.Load()<br/>APIs"]
    LoadEngine --> S10["10. widget.Load()<br/>Widgets"]
    LoadEngine --> S11["11. sui.Load()<br/>SUI System"]
    LoadEngine --> S12["12. mcp.Load()<br/>MCP Clients"]
    LoadEngine --> S13["13. kb.Load()<br/>Knowledge Base"]
    LoadEngine --> S14["14. agent.Load()<br/>Agents"]
    
    S14 --> ServiceStart["service.Start()<br/>HTTP Server"]
    
    ServiceStart --> Watch{"Development Mode?"}
    Watch -->|Yes| FileWatch["service.Watch()<br/>Auto-reload"]
    Watch -->|No| EventLoop["Event Loop"]
    
    FileWatch --> EventLoop
    EventLoop --> Ready["Server Ready<br/>Port 5099"]
```

**Loading Sequence:**

| Order | Component | Function | Purpose |
|-------|-----------|----------|---------|
| 1 | Database | `share.DBConnect()` | Establish DB connections |
| 2 | Certificates | `cert.Load()` | Load SSL/TLS certs |
| 3 | Connectors | `connector.Load()` | External service connectors |
| 4 | Runtime | `runtime.Start()` | V8 JavaScript engine |
| 5 | Scripts | `script.Load()` | TypeScript/JavaScript files |
| 6 | Models | `model.Load()` | Database models |
| 7 | Flows | `flow.Load()` | Data flow definitions |
| 8 | Plugins | `plugin.Load()` | External plugins |
| 9 | APIs | `api.Load()` | HTTP API endpoints |
| 10 | Widgets | `widget.Load()` | UI widget definitions |
| 11 | SUI | `sui.Load()` | SUI framework |
| 12 | MCP | `mcp.Load()` | MCP tool servers |
| 13 | KB | `kb.Load()` | Knowledge base |
| 14 | Agents | `agent.Load()` | Assistant & Robot agents |

Sources:
- [cmd/start.go:42-98]()
- [engine/load.go:88-373]()
- [cmd/start.go:228-233]()

### Engine Core

The Engine is the core of Yao, responsible for initializing and managing all other components. It orchestrates the loading, unloading, and reloading of application components.

```mermaid
graph TB
    subgraph "Engine Functions"
        Load["engine.Load()"]
        Unload["engine.Unload()"] 
        Reload["engine.Reload()"]
        RegisterLoadHook["RegisterLoadHook()"]
    end
    
    subgraph "Component Loading"
        LoadApp["loadApp()"]
        LoadModels["model.Load()"]
        LoadScripts["script.Load()"]
        LoadAPIs["api.Load()"]
        LoadWidgets["widgets.Load()"]
        LoadSUI["sui.Load()"]
        LoadNeo["neo.Load()"]
        LoadPlugins["plugin.Load()"]
        LoadTasks["task.Load()"]
        LoadSchedules["schedule.Load()"]
        LoadConnectors["connector.Load()"]
        LoadFS["fs.Load()"]
        LoadStores["store.Load()"]
    end
    
    Load --> LoadApp
    Load --> LoadModels
    Load --> LoadScripts
    Load --> LoadAPIs
    Load --> LoadWidgets
    Load --> LoadSUI
    Load --> LoadNeo
    Load --> LoadPlugins
    Load --> LoadTasks
    Load --> LoadSchedules  
    Load --> LoadConnectors
    Load --> LoadFS
    Load --> LoadStores
    
    Reload --> LoadApp
    Reload --> LoadModels
    Reload --> LoadAPIs
    
    Load --> AfterLoad["Execute AfterLoad Process"]
    Reload --> AfterLoad
```

Sources:
- [engine/load.go:64-265]() - Engine.Load implementation
- [engine/load.go:267-303]() - Engine.Unload implementation
- [engine/load.go:306-453]() - Engine.Reload implementation
- [engine/load.go:48-54]() - RegisterLoadHook function
- [engine/load.go:455-553]() - loadApp function

### Service Layer

The Service Layer manages the HTTP service lifecycle and handles incoming HTTP requests. It sets up the Gin router, configures middlewares, and manages API routes.

```mermaid
graph TB
    subgraph "Service Functions"
        Start["service.Start()"]
        Stop["service.Stop()"]
        Restart["service.Restart()"]
        Watch["service.Watch()"]
    end
    
    subgraph "Service Setup"
        Prepare["prepare()"]
        SetupRouter["Setup Gin Router"]
        SetMiddlewares["Set Middlewares"]
        SetGuards["Set API Guards"]
        SetRoutes["Set API Routes"]
        SetupNeoAPI["Neo.API()"]
    end
    
    subgraph "Server Events"
        Ready["Server Ready"]
        Closed["Server Closed"]
        Error["Server Error"]
    end
    
    Start --> Prepare
    Prepare --> SessionStart["share.SessionStart()"]
    Prepare --> SetupStatic["SetupStatic()"]
    
    Start --> SetupRouter
    SetupRouter --> SetMiddlewares
    SetupRouter --> SetGuards
    SetupRouter --> SetRoutes
    
    Start --> SetupNeoAPI
    Start --> ServerStart["srv.Start()"]
    
    ServerStart --> Ready
    
    Stop --> ServerStop["srv.Stop()"]
    ServerStop --> Closed
    
    Watch --> FileChange["File Changed"]
    FileChange --> Reload["engine.Reload()"]
    FileChange --> ApiChange["API Changed?"]
    ApiChange -->|Yes| Restart
```

Sources:
- [service/service.go:15-48]() - service.Start implementation
- [service/service.go:50-58]() - service.Restart implementation
- [service/service.go:60-68]() - service.Stop implementation
- [service/service.go:70-84]() - prepare function
- [service/watch.go:15-50]() - service.Watch implementation
- [cmd/start.go:207-263]() - Event handling in start command

### Request Flow

This diagram illustrates how requests flow through the Yao application engine:

```mermaid
sequenceDiagram
    participant Client
    participant HTTP as HTTP Server
    participant Router as Gin Router
    participant API as API Layer
    participant Process as Process Engine
    participant Script as Script Engine
    participant Model as Data Model
    participant DB as Database
    
    Client->>HTTP: HTTP Request
    HTTP->>Router: Route Request
    
    alt API Request
        Router->>API: Forward to API
        API->>Process: Execute Process
        Process->>Script: Run Script (if JS)
        Script->>Model: Query/Update Data
        Model->>DB: Database Operations
        DB-->>Model: Result
        Model-->>Script: Result
        Script-->>Process: Result
        Process-->>API: Response
        API-->>Router: Response
    else SUI Request
        Router->>SUI: Render Template
        SUI->>Process: Get Data
        Process->>Model: Query Data
        Model->>DB: Database Operations
        DB-->>Model: Result
        Model-->>Process: Result
        Process-->>SUI: Data
        SUI-->>Router: Rendered HTML
    else Static Request
        Router->>Static: Serve Static File
        Static-->>Router: File Content
    end
    
    Router-->>HTTP: Response
    HTTP-->>Client: HTTP Response
```

Sources:
- [service/service.go:15-48]() - HTTP service setup
- [cmd/start.go:206-215]() - Server event handling

## Cross-System Interactions

### SUI-Agent Integration

SUI pages can invoke Agent processes for AI-powered features. The Agent system can also render SUI pages for robot delivery.

```mermaid
sequenceDiagram
    participant Browser
    participant SUI as "sui/api.Request"
    participant Page as "core.Page"
    participant Process as "process.Exec"
    participant Assistant as "agent/assistant"
    participant Robot as "agent/robot"
    
    Browser->>SUI: GET /render/chat
    SUI->>Page: Build(BuildContext)
    Page->>Process: process.Exec("assistant.stream")
    Process->>Assistant: Stream(ctx, messages)
    Assistant-->>Process: Response
    Process-->>Page: Data
    Page-->>SUI: HTML
    SUI-->>Browser: Rendered Page
    
    Note over Robot: Autonomous Execution
    Robot->>Robot: Phase P4: Delivery
    Robot->>Process: process.Exec("sui.page.render")
    Process->>SUI: Render(route, data)
    SUI->>Page: Build(BuildContext)
    Page-->>SUI: HTML
    SUI-->>Process: HTML
    Process-->>Robot: HTML for email
```

Sources:
- [sui/core/build.go:21-138]()
- [agent/assistant/agent.go:18-92]()
- [agent/robot/executor/standard/delivery.go]()

### User-Robot Team Model

The unified team model allows both human users and AI robots to be managed through the same API. Robots are members with `member_type='robot'` and have extended configuration.

```mermaid
graph TB
    subgraph "Team_API"
        CreateTeam["POST /user/teams<br/>Create Team"]
        AddMember["POST /user/teams/:id/members<br/>Add Member"]
        ListMembers["GET /user/teams/:id/members<br/>List Members"]
    end
    
    subgraph "Member_Storage"
        MemberTable[("__yao.member<br/>Unified Table")]
        UserRow["user_id, member_type='user'<br/>name, email"]
        RobotRow["user_id, member_type='robot'<br/>robot_email, robot_config<br/>autonomous_mode, robot_status"]
    end
    
    subgraph "Robot_Runtime"
        Cache["robot/cache.Cache<br/>Load from DB"]
        Manager["robot/manager.Manager<br/>Schedule & Execute"]
        Executor["robot/executor<br/>6-Phase Pipeline"]
    end
    
    CreateTeam --> MemberTable
    AddMember --> MemberTable
    ListMembers --> MemberTable
    
    MemberTable --> UserRow
    MemberTable --> RobotRow
    
    RobotRow --> Cache
    Cache --> Manager
    Manager --> Executor
```

**Unified Member Fields:**

| Field | User | Robot | Purpose |
|-------|------|-------|---------|
| `member_type` | `'user'` | `'robot'` | Discriminator |
| `email` | User email | N/A | Human login |
| `robot_email` | N/A | Robot email | Robot identity |
| `robot_config` | N/A | JSON config | AI configuration |
| `autonomous_mode` | N/A | `true`/`false` | Enable execution |
| `robot_status` | N/A | Status enum | `idle`/`working`/`paused` |

Sources:
- [openapi/user/team.go:30-600]()
- [openapi/user/member.go:96-280]()
- [agent/robot/cache/load.go]()
- [agent/robot/types/robot.go:12-95]()

### Request Flow: SUI Page with Agent

This sequence shows how a typical user request flows through SUI rendering with Agent integration.

```mermaid
sequenceDiagram
    participant Client
    participant HTTP as "service HTTP Server"
    participant Guard as "openapi/oauth<br/>Auth Guard"
    participant SUI as "sui/api.Request"
    participant Parser as "sui/core.TemplateParser"
    participant Process as "process.Exec"
    participant Assistant as "agent/assistant.Stream"
    participant LLM as "connector.openai"
    
    Client->>HTTP: GET /render/chat?message=Hello
    HTTP->>Guard: Verify Token
    Guard->>Guard: acl.CheckAccess()
    Guard-->>HTTP: Authorized
    
    HTTP->>SUI: Request.Render(route, data)
    SUI->>SUI: Cache Lookup
    SUI->>Parser: Render(html, data)
    
    Note over Parser: Data binding with assistant.stream
    Parser->>Process: process.Exec("assistant.stream", [messages])
    Process->>Assistant: Stream(ctx, messages, options)
    
    Assistant->>Assistant: WithHistory(ctx, messages)
    Assistant->>LLM: connector.Send(messages)
    LLM-->>Assistant: Stream chunks
    Assistant-->>Process: Response
    Process-->>Parser: AI Response
    
    Parser->>Parser: Replace data tokens
    Parser-->>SUI: Rendered HTML
    SUI-->>HTTP: HTML Response
    HTTP-->>Client: HTML Page
```

Sources:
- [sui/api/request.go:30-296]()
- [sui/core/parser.go:120-200]()
- [agent/assistant/agent.go:18-534]()
- [openapi/oauth/middleware.go]()

## Configuration System

Yao's configuration system manages application settings through environment variables and `.env` files. The configuration drives all aspects of the application behavior.

```mermaid
graph TB
    subgraph "Configuration Sources"
        ENV[".env File"] --> LoadFrom["LoadFrom()"]
        EnvVars["Environment Variables"] --> Load["Load()"]
    end
    
    subgraph "Config Structure"
        LoadFrom --> Config["Config struct"]
        Load --> Config
        
        Config --> Root["App Root Path"]
        Config --> AppSource["App Source Path"]
        Config --> DB["Database Config"]
        Config --> Host["Host and Port"]
        Config --> Mode["Mode (dev/prod)"]
        Config --> LogConfig["Log Configuration"]
        Config --> Runtime["Runtime Configuration"]
    end
    
    subgraph "Mode Settings"
        Mode --> Development["Development()"]
        Mode --> Production["Production()"]
        
        Development --> DevSettings["Set Development Settings"]
        Production --> ProdSettings["Set Production Settings"]
    end
    
    subgraph "Config Usage"
        Config --> Engine["engine.Load(config)"]
        Config --> Service["service.Start(config)"]
        Config --> DBConnect["share.DBConnect(config.DB)"]
    end
```

Sources:
- [config/config.go:55-70]() - LoadFrom function
- [config/config.go:73-106]() - Load function
- [config/config.go:108-119]() - Production function
- [config/config.go:121-132]() - Development function
- [config/config.go:134-187]() - Log configuration
- [cmd/root.go:172-205]() - Boot function using configuration

## Database Connections

The database connection system in Yao manages primary and secondary database connections, providing a robust foundation for data operations.

```mermaid
graph TB
    subgraph "Database Configuration"
        DBConfig["config.Database"] --> Primary["Primary DSNs"]
        DBConfig --> Secondary["Secondary DSNs"]
        DBConfig --> Driver["Database Driver"]
    end
    
    subgraph "Connection Management"
        Primary --> DBConnect["share.DBConnect()"]
        Secondary --> DBConnect
        Driver --> DBConnect
        
        DBConnect --> Manager["capsule.New()"]
        Manager --> AddPrimary["Add Primary Connections"]
        Manager --> AddSecondary["Add Secondary Connections"]
        
        AddPrimary --> Pool["Connection Pool"]
        AddSecondary --> Pool
        
        Manager --> SetGlobal["SetAsGlobal()"]
        SetGlobal --> Ping["Ping Connections"]
    end
    
    subgraph "Connection Usage"
        Pool --> Models["Model Operations"]
        Pool --> Queries["Custom Queries"]
        Pool --> Transactions["Database Transactions"]
    end
    
    subgraph "Cleanup"
        DBClose["share.DBClose()"] --> CloseConnections["Close All Connections"]
    end
```

Sources:
- [share/db.go:14-48]() - Database connection setup
- [share/db.go:50-71]() - Database connection cleanup
- [engine/load.go:85-89]() - Database connection in engine initialization

## Hot Reload with Watch System

Yao provides a hot reload mechanism through the Watch system, which monitors file changes and automatically reloads or restarts components as needed.

```mermaid
graph TB
    subgraph "Watch System"
        Watch["service.Watch()"] --> AppWatch["application.App.Watch()"]
        AppWatch --> EventHandler["File Change Event Handler"]
    end
    
    subgraph "Change Detection"
        EventHandler --> FileChange["File Changed"]
        FileChange --> IgnoreChmod["Ignore CHMOD events"]
        IgnoreChmod --> CheckPath["Check File Path"]
        
        CheckPath --> ModelChange["Model Change?"]
        CheckPath --> APIChange["API Change?"]
        CheckPath --> OtherChange["Other Component Change?"]
    end
    
    subgraph "Actions"
        ModelChange -->|Yes| PrintMessage["Print Migration Message"]
        APIChange -->|Yes| RestartService["service.Restart()"]
        OtherChange --> ReloadEngine["engine.Reload()"]
        
        RestartService --> ResetRouter["Reset Gin Router"]
        ResetRouter --> RestartHTTP["srv.Restart()"]
        
        ReloadEngine --> PrintReloaded["Print Reload Completed"]
    end
```

Sources:
- [service/watch.go:15-50]() - Watch system implementation
- [service/service.go:50-58]() - Service restart functionality
- [engine/load.go:306-453]() - Engine reload functionality

## Component Relationships

This diagram illustrates the relationships between the key components in Yao:

```mermaid
graph TB
    subgraph "Command Entry Points"
        StartCmd["yao start"]
        RunCmd["yao run"]
        MigrateCmd["yao migrate"]
    end
    
    subgraph "Engine Core"
        Load["engine.Load()"]
        Unload["engine.Unload()"]
        Reload["engine.Reload()"]
    end
    
    subgraph "Component Registration"
        ApiReg["api.Load()"]
        ModelReg["model.Load()"]
        ScriptReg["script.Load()"]
        NeoReg["neo.Load()"]
        SUIDef["sui.Load()"]
        WidgetDef["widget.Load()"]
    end
    
    subgraph "Runtime Services"
        Service["service.Start()"]
        HTTP["HTTP Server"]
        TaskService["task.Start()"]
        ScheduleService["schedule.Start()"]
    end
    
    subgraph "Process System"
        Process["process.Exec()"]
        APIProcess["API Handlers"]
        SUIProcess["SUI Handlers"]
    end
    
    StartCmd --> Load
    RunCmd --> Load
    MigrateCmd --> Load
    
    Load --> ApiReg
    Load --> ModelReg
    Load --> ScriptReg
    Load --> NeoReg
    Load --> SUIDef
    Load --> WidgetDef
    
    StartCmd --> Service
    StartCmd --> TaskService
    StartCmd --> ScheduleService
    
    Service --> HTTP
    
    ApiReg --> HTTP
    
    RunCmd --> Process
    HTTP --> APIProcess
    HTTP --> SUIProcess
    
    APIProcess --> Process
    SUIProcess --> Process
```

Sources:
- [cmd/start.go:39-264]() - Start command implementation
- [engine/load.go:64-265]() - Engine load implementation
- [service/service.go:15-48]() - Service implementation

## Conclusion

Yao's architecture is built around modular components that are loaded and initialized in a specific sequence to ensure proper dependency management. The CLI layer provides command-line interaction, the Engine core manages component initialization, and the Service layer handles HTTP requests. This modular structure allows for flexibility and extensibility while maintaining a cohesive application framework.

The flow-based programming model, powered by the Process system, enables defining application logic through JSON DSL or JavaScript processors. The Watch system provides developer-friendly hot reloading during development.

For more specific details about individual components, refer to their dedicated wiki pages.

---

