# Page: Overview

# Overview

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
- [agent/types/types.go](agent/types/types.go)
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
- [go.mod](go.mod)
- [go.sum](go.sum)
- [main.go](main.go)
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



Yao is a comprehensive application framework written in Go that enables developers to build web applications with server-side rendered user interfaces (SUI), AI-powered agents, and team collaboration features. The framework provides a complete stack from database connectivity to frontend rendering, with a unique focus on integrating AI agents as first-class team members alongside human users.

This document provides an overview of Yao's architecture, major subsystems, and application lifecycle. For detailed information about specific subsystems:
- For SUI web interface building, see [SUI Framework](#4)
- For AI agent capabilities, see [AI Agent Framework](#5)
- For authentication and team management, see [User and Team Management](#6)
- For deployment and CI/CD, see [Development and Build System](#7)

## System Architecture

Yao is organized into three major subsystems with distinct responsibilities:

### Major Subsystems

```mermaid
graph TB
    subgraph "1. SUI - Web Interface System"
        SUI["SUI Core<br/>sui/core/build.go<br/>sui/core/parser.go"]
        SUIApi["SUI API<br/>sui/api/*"]
        Templates["Templates & Pages<br/>sui/storages/local/*"]
        Compiler["Asset Compiler<br/>esbuild integration"]
    end
    
    subgraph "2. AI Agent Framework"
        Assistant["Assistant System<br/>agent/assistant/agent.go"]
        Robot["Robot Agent<br/>agent/robot/*"]
        AgentCtx["Agent Context<br/>agent/context/types.go"]
        Search["Auto Search<br/>agent/assistant/search.go"]
    end
    
    subgraph "3. User & Team Management"
        UserAPI["User API<br/>openapi/user/login.go"]
        TeamAPI["Team Management<br/>openapi/user/team.go"]
        OAuth["OAuth Integration<br/>openapi/oauth/*"]
        Member["Member System<br/>openapi/user/member.go"]
    end
    
    subgraph "Core Engine"
        Main["main.go"]
        EngineLoad["engine/load.go<br/>Load()"]
        Config["config/config.go<br/>Conf"]
        CmdStart["cmd/start.go<br/>startCmd"]
    end
    
    subgraph "Infrastructure"
        DB["Database<br/>share.DBConnect()"]
        Runtime["V8 Runtime<br/>runtime.Start()"]
        Process["Process System<br/>process.*"]
    end
    
    Main --> CmdStart
    CmdStart --> EngineLoad
    EngineLoad --> Config
    EngineLoad --> DB
    EngineLoad --> Runtime
    EngineLoad --> SUI
    EngineLoad --> Assistant
    EngineLoad --> UserAPI
    
    SUI --> Templates
    SUI --> Compiler
    SUI --> SUIApi
    
    Assistant --> AgentCtx
    Assistant --> Search
    Assistant --> Robot
    
    UserAPI --> TeamAPI
    UserAPI --> OAuth
    TeamAPI --> Member
    
    Runtime --> Process
```

**Sources:** [engine/load.go:88-485](), [cmd/start.go:38-343](), [main.go:1-29](), [sui/core/build.go:1-600](), [agent/assistant/agent.go:1-534](), [openapi/user/login.go:1-380]()

## Application Entry Points and Lifecycle

### Command-Line Interface

Yao provides several CLI commands managed by Cobra:

| Command | File | Purpose |
|---------|------|---------|
| `yao start` | [cmd/start.go:38-300]() | Start HTTP server and application engine |
| `yao run <process>` | [cmd/run.go:1-150]() | Execute a process with arguments |
| `yao migrate` | [cmd/migrate.go]() | Update database schema |
| `yao version` | [cmd/version.go]() | Display version information |
| `yao sui` | [cmd/sui.go]() | SUI template engine commands |
| `yao agent` | [cmd/agent.go]() | Agent testing and management |

**Sources:** [cmd/root.go:1-193](), [cmd/start.go:38-300](), [cmd/run.go:1-150]()

### Startup Sequence

The application follows a carefully orchestrated 14-step loading sequence:

```mermaid
graph TD
    Start["yao start<br/>cmd/start.go:42"] --> Boot["Boot()<br/>Load .env config"]
    Boot --> CheckEmpty{"Empty Directory?"}
    
    CheckEmpty -->|Yes| Install["install()<br/>Setup init app<br/>cmd/start.go:302"]
    CheckEmpty -->|No| EngineLoad
    
    Install --> EngineLoad["engine.Load()<br/>engine/load.go:88"]
    
    EngineLoad --> Step1["1. DB Connection<br/>share.DBConnect()"]
    Step1 --> Step2["2. Certificates<br/>cert.Load()"]
    Step2 --> Step3["3. Connectors<br/>connector.Load()"]
    Step3 --> Step4["4. FileSystem<br/>fs.Load()"]
    Step4 --> Step5["5. V8 Runtime<br/>runtime.Start()"]
    Step5 --> Step6["6. Scripts<br/>script.Load()"]
    Step6 --> Step7["7. Models<br/>model.Load()"]
    Step7 --> Step8["8. Flows<br/>flow.Load()"]
    Step8 --> Step9["9. Plugins<br/>plugin.Load()"]
    Step9 --> Step10["10. Widgets<br/>widgets.Load()"]
    Step10 --> Step11["11. SUI System<br/>sui.Load()"]
    Step11 --> Step12["12. AIGC/Agents<br/>aigc.Load()"]
    Step12 --> Step13["13. Knowledge Base<br/>kb.Load()"]
    Step13 --> Step14["14. Agents<br/>agent.Load()"]
    
    Step14 --> ServiceStart["service.Start()<br/>Start HTTP server"]
    ServiceStart --> Watch{"Development Mode?"}
    Watch -->|Yes| FileWatch["service.Watch()<br/>Auto-reload"]
    Watch -->|No| Ready
    FileWatch --> Ready["Server Ready<br/>Port 5099"]
    
    Ready --> Serve["Handle Requests"]
```

**Sources:** [cmd/start.go:51-299](), [engine/load.go:88-485]()

### Component Loading Order

The sequential loading ensures dependencies are satisfied:

```mermaid
graph LR
    subgraph "Phase 1: Infrastructure"
        P1DB["DB<br/>engine/load.go:117"]
        P1Cert["Cert<br/>engine/load.go:125"]
        P1Conn["Connector<br/>engine/load.go:133"]
        P1FS["FileSystem<br/>engine/load.go:141"]
    end
    
    subgraph "Phase 2: Runtime"
        P2Runtime["V8 Runtime<br/>engine/load.go:157"]
        P2Query["Query Engine<br/>engine/load.go:165"]
        P2Script["Scripts<br/>engine/load.go:173"]
    end
    
    subgraph "Phase 3: Data Layer"
        P3Model["Models<br/>engine/load.go:181"]
        P3Flow["Flows<br/>engine/load.go:189"]
        P3Store["Stores<br/>engine/load.go:197"]
    end
    
    subgraph "Phase 4: Application"
        P4Widget["Widgets<br/>engine/load.go:231"]
        P4API["APIs<br/>engine/load.go:246"]
        P4SUI["SUI<br/>engine/load.go:310"]
        P4Agent["Agents<br/>engine/load.go:334"]
    end
    
    P1DB --> P1Cert
    P1Cert --> P1Conn
    P1Conn --> P1FS
    P1FS --> P2Runtime
    
    P2Runtime --> P2Query
    P2Query --> P2Script
    P2Script --> P3Model
    
    P3Model --> P3Flow
    P3Flow --> P3Store
    P3Store --> P4Widget
    
    P4Widget --> P4API
    P4API --> P4SUI
    P4SUI --> P4Agent
```

**Sources:** [engine/load.go:88-485]()

## Configuration System

### Configuration Loading

Yao uses a hierarchical configuration system:

```mermaid
graph TD
    FindRoot["findAppRoot()<br/>config/config.go:68"]
    FindRoot --> CheckEnv{"YAO_ROOT env?"}
    
    CheckEnv -->|Yes| UseEnv["Use YAO_ROOT"]
    CheckEnv -->|No| TraverseUp["Traverse up<br/>looking for app.yao"]
    
    TraverseUp --> FoundApp{"app.yao found?"}
    FoundApp -->|Yes| SetRoot["Set root directory"]
    FoundApp -->|No| UseCurrent["Use current dir"]
    
    UseEnv --> LoadEnv
    SetRoot --> LoadEnv
    UseCurrent --> LoadEnv
    
    LoadEnv["Load .env file<br/>config/config.go:44"]
    LoadEnv --> ParseEnv["Parse environment<br/>env.Parse()"]
    ParseEnv --> ApplyMode["ApplyMode()<br/>config/config.go:57"]
    
    ApplyMode --> CheckMode{"Mode?"}
    CheckMode -->|production| Prod["Production()<br/>Gin release mode"]
    CheckMode -->|development| Dev["Development()<br/>Gin debug mode"]
```

### Configuration Structure

The `Config` struct defined in [config/config.go]() contains:

| Field | Type | Purpose |
|-------|------|---------|
| `Root` | string | Application root directory |
| `Mode` | string | "production" or "development" |
| `Host` | string | HTTP server bind address |
| `Port` | int | HTTP server port (default: 5099) |
| `DB` | DBConfig | Database connection settings |
| `Runtime` | RuntimeConfig | V8 runtime configuration |
| `Session` | SessionConfig | Session store settings |

**Sources:** [config/config.go:1-215]()

## Data Storage Architecture

### Database Connectivity

```mermaid
graph LR
    subgraph "Database Abstraction"
        DBConnect["share.DBConnect()<br/>config.DB"]
        MySQL["MySQL Driver<br/>go-sql-driver/mysql"]
        Postgres["PostgreSQL Driver<br/>lib/pq"]
        SQLite["SQLite Driver<br/>mattn/go-sqlite3"]
    end
    
    subgraph "ORM Layer"
        Model["Model System<br/>model.Load()"]
        Query["Query Engine<br/>query.Load()"]
        Xun["XUN QueryDSL<br/>yaoapp/xun"]
    end
    
    subgraph "Application Access"
        Process["Process API<br/>models.*"]
        Flow["Flow Engine<br/>flows/*"]
        Widget["Widgets<br/>table/form/chart"]
    end
    
    DBConnect --> MySQL
    DBConnect --> Postgres
    DBConnect --> SQLite
    
    Model --> Xun
    Query --> Xun
    Xun --> DBConnect
    
    Process --> Model
    Flow --> Query
    Widget --> Model
```

**Sources:** [engine/load.go:117-122](), [go.mod:38]()

### Store System

Yao provides key-value storage for caching and session management:

```mermaid
graph TB
    subgraph "Store Types"
        Redis["Redis Store<br/>go-redis/redis"]
        LRU["LRU Cache<br/>In-memory"]
        Xun["XUN Store<br/>Database-backed"]
    end
    
    subgraph "Usage"
        Session["Session Storage<br/>config.Session"]
        Cache["Application Cache<br/>store.Get()"]
        SUICache["SUI Page Cache<br/>DSL.CacheStore"]
        AgentMemory["Agent Memory<br/>agent/memory/*"]
    end
    
    Redis --> Session
    Redis --> Cache
    LRU --> SUICache
    Xun --> AgentMemory
```

**Sources:** [engine/load.go:197-202](), [go.mod:78](), [go.mod:122]()

## Process System

The process system is Yao's mechanism for invoking backend logic and cross-component communication:

### Process Registration

```mermaid
graph TD
    subgraph "Process Registration Points"
        Models["Models<br/>model.Load()<br/>Register: models.*"]
        Flows["Flows<br/>flow.Load()<br/>Register: flows.*"]
        Scripts["Scripts<br/>script.Load()<br/>Register: scripts.*"]
        Plugins["Plugins<br/>plugin.Load()<br/>Register: plugins.*"]
        Widgets["Widgets<br/>widgets.Load()<br/>Register: widgets.*"]
    end
    
    subgraph "Process Registry"
        ProcessMap["process.Processes<br/>map[string]Process"]
    end
    
    subgraph "Invocation"
        HTTP["HTTP API<br/>/api/__yao/process/:name"]
        Internal["Internal Call<br/>process.New().Exec()"]
        Script["Script Call<br/>Process()"]
    end
    
    Models --> ProcessMap
    Flows --> ProcessMap
    Scripts --> ProcessMap
    Plugins --> ProcessMap
    Widgets --> ProcessMap
    
    ProcessMap --> HTTP
    ProcessMap --> Internal
    ProcessMap --> Script
```

### Built-in Process Namespaces

| Namespace | Provider | Example |
|-----------|----------|---------|
| `models.*` | Model definitions | `models.user.Find` |
| `flows.*` | Flow definitions | `flows.auth.Login` |
| `scripts.*` | TypeScript/JavaScript | `scripts.lib.Utils` |
| `plugins.*` | Go plugins | `plugins.custom.Method` |
| `widgets.*` | Widget actions | `widgets.table.user.Search` |
| `sui.*` | SUI operations | `sui.page.Build` |
| `agent.*` | AI agents | `agent.assistant.Stream` |

**Sources:** [engine/load.go:173-299](), [cmd/run.go:1-150]()

## Asset Management and Embedded Resources

Yao uses go-bindata to embed assets directly into the binary:

```mermaid
graph TB
    subgraph "Source Assets"
        CUI["CUI Frontend<br/>.tmp/data/cui/*"]
        LibSUI["LibSUI Library<br/>.tmp/data/libsui/*"]
        InitApp["Init App<br/>.tmp/data/init/*"]
        YaoData["Yao Data<br/>.tmp/data/yao/*"]
    end
    
    subgraph "Build Process"
        GoBinData["go-bindata<br/>Makefile:pack"]
        Generate["data/bindata.go<br/>155k lines"]
    end
    
    subgraph "Runtime Access"
        DataRead["data.Read(path)<br/>data/bindata.go"]
        SetupInstall["setup.Install()<br/>Extract init app"]
        SUIAssets["SUI Assets<br/>Serve static files"]
    end
    
    CUI --> GoBinData
    LibSUI --> GoBinData
    InitApp --> GoBinData
    YaoData --> GoBinData
    
    GoBinData --> Generate
    Generate --> DataRead
    DataRead --> SetupInstall
    DataRead --> SUIAssets
```

**Sources:** [data/bindata.go:1-2991](), [Makefile:pack](), [cmd/start.go:302-332]()

## Module Dependencies

Key external dependencies from [go.mod:1-173]():

### Core Framework
- `github.com/yaoapp/gou` - Core process and connector system
- `github.com/yaoapp/kun` - Logging and exception handling
- `github.com/yaoapp/xun` - Query DSL and database abstraction
- `rogchap.com/v8go` - V8 JavaScript runtime bindings

### Web Framework
- `github.com/gin-gonic/gin` - HTTP server and routing
- `github.com/gorilla/websocket` - WebSocket support
- `github.com/PuerkitoBio/goquery` - HTML parsing for SUI

### AI and ML
- `github.com/mark3labs/mcp-go` - Model Context Protocol client
- `github.com/qdrant/go-client` - Vector database client
- `github.com/neo4j/neo4j-go-driver/v5` - Graph database driver

### Data Processing
- `github.com/evanw/esbuild` - JavaScript/TypeScript compilation
- `github.com/xuri/excelize/v2` - Excel file processing
- `github.com/expr-lang/expr` - Expression evaluation

**Sources:** [go.mod:1-173]()

## Development Workflow

### Hot Reload in Development Mode

```mermaid
graph TD
    ServerStart["service.Start()<br/>cmd/start.go:229"]
    ServerStart --> CheckMode{"Development Mode?"}
    
    CheckMode -->|Yes| StartWatch["service.Watch()<br/>File watcher"]
    CheckMode -->|No| EventLoop["Event Loop"]
    
    StartWatch --> FSNotify["fsnotify.Watcher<br/>Monitor directories"]
    FSNotify --> FileChange{"File Changed?"}
    
    FileChange -->|Yes| Reload["Reload Component<br/>engine.Load()"]
    FileChange -->|No| FSNotify
    
    Reload --> NotifyClient["Notify Browser<br/>WebSocket"]
    NotifyClient --> FSNotify
    
    EventLoop --> ServeReq["Serve HTTP Requests"]
```

**Sources:** [cmd/start.go:240-247]()

## Request Handling

### HTTP Request Flow

```mermaid
graph LR
    subgraph "Entry Points"
        HTTP["HTTP Request<br/>:5099"]
    end
    
    subgraph "Routing"
        Gin["Gin Router<br/>github.com/gin-gonic/gin"]
        API["API Routes<br/>/api/*"]
        SUIRoute["SUI Routes<br/>/render/*"]
        OpenAPI["OpenAPI Routes<br/>/user/*"]
    end
    
    subgraph "Handlers"
        ProcessAPI["Process Handler<br/>process.New().Exec()"]
        SUIHandler["SUI Handler<br/>sui/api/request.go"]
        UserHandler["User Handler<br/>openapi/user/*"]
    end
    
    HTTP --> Gin
    Gin --> API
    Gin --> SUIRoute
    Gin --> OpenAPI
    
    API --> ProcessAPI
    SUIRoute --> SUIHandler
    OpenAPI --> UserHandler
```

**Sources:** [cmd/start.go:229-238]()

This overview provides the foundation for understanding Yao's architecture. Subsequent pages in this wiki provide detailed documentation for each major subsystem and operational aspect of the framework.

---

# Page: Architecture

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

# Page: Application Engine and Lifecycle

# Application Engine and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [engine/load.go](engine/load.go)
- [engine/load_test.go](engine/load_test.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [main.go](main.go)
- [pack/pack.go](pack/pack.go)
- [share/api_test.go](share/api_test.go)
- [share/const.go](share/const.go)
- [share/session.go](share/session.go)

</details>



This document covers the core application engine, its initialization sequence, component loading lifecycle, and configuration management system. The engine orchestrates the loading of all Yao subsystems in a specific order to ensure proper dependency resolution.

For information about individual subsystems loaded by the engine, see the SUI Framework ([4](#4)), AI Agent Framework ([5](#5)), and other component-specific pages. For details on startup configuration and environment variables, see [3.1](#3.1). For command-line interface usage, see [3.2](#3.2).

---

## Engine Architecture Overview

The application engine follows a three-tier initialization pattern: entry point → command execution → engine loading.

```mermaid
graph TB
    subgraph "Entry Point"
        Main["main.go<br/>main()"]
    end
    
    subgraph "Command Layer"
        CmdExecute["cmd.Execute()"]
        RootCmd["rootCmd"]
        StartCmd["startCmd"]
        RunCmd["runCmd"]
        MigrateCmd["migrateCmd"]
        Boot["Boot()"]
    end
    
    subgraph "Configuration Layer"
        ConfInit["config.Init()"]
        LoadFrom["config.LoadFrom()"]
        EnvFile[".env file"]
        AppYao["app.yao/app.json"]
        ConfStruct["config.Conf"]
    end
    
    subgraph "Engine Layer"
        EngineLoad["engine.Load()"]
        LoadOption["LoadOption"]
        LoadHooks["LoadHooks map"]
    end
    
    subgraph "Component Loading"
        DB["Database Connection"]
        Runtime["V8 Runtime"]
        Scripts["Scripts"]
        Models["Models"]
        SUI["SUI System"]
        Agents["Agents"]
    end
    
    Main --> CmdExecute
    CmdExecute --> RootCmd
    RootCmd --> StartCmd
    RootCmd --> RunCmd
    RootCmd --> MigrateCmd
    
    StartCmd --> Boot
    RunCmd --> Boot
    Boot --> LoadFrom
    LoadFrom --> EnvFile
    LoadFrom --> ConfStruct
    
    StartCmd --> EngineLoad
    RunCmd --> EngineLoad
    EngineLoad --> LoadOption
    
    EngineLoad --> DB
    EngineLoad --> Runtime
    EngineLoad --> Scripts
    EngineLoad --> Models
    EngineLoad --> SUI
    EngineLoad --> Agents
    
    ConfStruct --> EngineLoad
    
    EngineLoad --> LoadHooks
```

**Diagram: Application Entry and Engine Initialization Flow**

Sources: [main.go:1-29](), [cmd/root.go:82-185](), [cmd/start.go:38-99](), [engine/load.go:48-88]()

---

## Boot Process

The `Boot()` function initializes configuration before engine loading. It determines the application root, loads environment variables, and sets up the runtime mode.

```mermaid
graph TD
    Boot["Boot() Entry"]
    CheckAppPath{"appPath<br/>specified?"}
    UseAppPath["Use appPath"]
    UseConfRoot["Use config.Conf.Root"]
    
    LoadEnv["config.LoadFrom()<br/>.env file"]
    
    CheckBuildin{"share.BUILDIN<br/>== true?"}
    SetBinary["Set YAO_APP_SOURCE<br/>to ::binary"]
    
    CheckYazFile{"yazFile<br/>specified?"}
    SetYazFile["Set YAO_APP_SOURCE<br/>to yazFile"]
    
    CheckMode{"config.Conf.Mode<br/>value?"}
    SetProduction["config.Production()"]
    SetDevelopment["config.Development()"]
    
    CheckLicense{"licenseKey<br/>specified?"}
    SetCipher["pack.SetCipher()"]
    
    Done["Boot Complete"]
    
    Boot --> CheckAppPath
    CheckAppPath -->|Yes| UseAppPath
    CheckAppPath -->|No| UseConfRoot
    
    UseAppPath --> LoadEnv
    UseConfRoot --> LoadEnv
    
    LoadEnv --> CheckBuildin
    CheckBuildin -->|Yes| SetBinary
    CheckBuildin -->|No| CheckYazFile
    
    SetBinary --> CheckMode
    CheckYazFile -->|Yes| SetYazFile
    CheckYazFile -->|No| CheckMode
    SetYazFile --> CheckMode
    
    CheckMode -->|production| SetProduction
    CheckMode -->|development| SetDevelopment
    CheckMode -->|other| CheckLicense
    
    SetProduction --> CheckLicense
    SetDevelopment --> CheckLicense
    
    CheckLicense -->|Yes| SetCipher
    CheckLicense -->|No| Done
    SetCipher --> Done
```

**Diagram: Boot() Function Decision Flow**

The boot process handles three application source modes:
- **Disk mode**: Loads from filesystem directory (`config.Conf.Root`)
- **Binary mode**: Loads from embedded binary data (`share.BUILDIN = true`)
- **YAZ mode**: Loads from packaged `.yaz` file

Sources: [cmd/root.go:188-221](), [config/config.go:29-54](), [config/config.go:96-187]()

---

## Configuration System

Configuration is loaded from `.env` files and merged with environment variables. The system automatically detects the application root by searching for `app.yao`, `app.json`, or `app.jsonc` files.

| Configuration Field | Environment Variable | Default Value | Description |
|---------------------|---------------------|---------------|-------------|
| `Root` | `YAO_ROOT` | Current directory | Application root path |
| `AppSource` | `YAO_APP_SOURCE` | Same as Root | Source location (dir/binary/yaz) |
| `Mode` | `YAO_MODE` | `production` | Runtime mode |
| `Port` | `YAO_PORT` | `5099` | HTTP server port |
| `Host` | `YAO_HOST` | `127.0.0.1` | HTTP server host |
| `Log` | `YAO_LOG` | `logs/application.log` | Log file path |
| `Session.Store` | `YAO_SESSION_STORE` | `file` | Session storage (file/redis) |
| `DB.Driver` | `YAO_DB_DRIVER` | `sqlite3` | Database driver |
| `Runtime.Mode` | `YAO_RUNTIME_MODE` | `standard` | V8 runtime mode |

**Table: Core Configuration Fields**

The configuration loading sequence:

1. **Auto-detect root**: `findAppRoot()` traverses up from current directory to find `app.yao` ([config/config.go:67-93]())
2. **Load .env file**: `godotenv.Overload()` reads environment variables ([config/config.go:110]())
3. **Parse environment**: `env.Parse()` populates `Config` struct ([config/config.go:125-127]())
4. **Apply defaults**: Missing values filled with defaults ([config/config.go:130-186]())
5. **Set mode-specific settings**: Adjust logging and runtime based on mode ([config/config.go:203-227]())

Sources: [config/config.go:1-288](), [cmd/root.go:188-221]()

---

## Component Loading Sequence

The `engine.Load()` function loads components in a strict dependency order. Each component is loaded via `loadStep()` which wraps the loading function with timing and progress reporting.

```mermaid
graph TD
    Start["engine.Load() Entry"]
    
    Step01["1. Load Application<br/>loadApp()"]
    Step02["2. Database<br/>share.DBConnect()"]
    Step03["3. Certificates<br/>cert.Load()"]
    Step04["4. Connectors<br/>connector.Load()"]
    Step05["5. FileSystem<br/>fs.Load()"]
    Step06["6. i18n<br/>i18n.Load()"]
    Step07["7. V8 Runtime<br/>runtime.Start()"]
    Step08["8. Query Engine<br/>query.Load()"]
    Step09["9. Scripts<br/>script.Load()"]
    Step10["10. Models<br/>model.Load()"]
    Step11["11. Flows<br/>flow.Load()"]
    Step12["12. Stores<br/>store.Load()"]
    Step13["13. Uploaders<br/>attachment.Load()"]
    Step14["14. Messengers<br/>messenger.Load()"]
    Step15["15. Plugins<br/>plugin.Load()"]
    Step16["16. Widgets<br/>widgets.Load()"]
    Step17["17. APIs<br/>api.Load()"]
    Step18["18. Sockets<br/>socket.Load()"]
    Step19["19. WebSockets<br/>websocket.Load()"]
    Step20["20. Tasks<br/>task.Load()"]
    Step21["21. Schedules<br/>schedule.Load()"]
    Step22["22. AIGC<br/>aigc.Load()"]
    Step23["23. Custom Widgets<br/>widget.Load()"]
    Step24["24. Widget Instances<br/>widget.LoadInstances()"]
    Step25["25. SUI<br/>sui.Load()"]
    Step26["26. Moapi<br/>moapi.Load()"]
    Step27["27. Pipe<br/>pipe.Load()"]
    Step28["28. MCP<br/>mcp.Load()"]
    Step29["29. Knowledge Base<br/>kb.Load()"]
    Step30["30. Agents<br/>agent.Load()"]
    
    CustomHooks["Custom LoadHooks"]
    
    Step31["31. OpenAPI<br/>openapi.Load()"]
    Step32["AfterLoad Hook<br/>process.Of()"]
    
    Done["Return warnings, err"]
    
    Start --> Step01
    Step01 --> Step02
    Step02 --> Step03
    Step03 --> Step04
    Step04 --> Step05
    Step05 --> Step06
    Step06 --> Step07
    Step07 --> Step08
    Step08 --> Step09
    Step09 --> Step10
    Step10 --> Step11
    Step11 --> Step12
    Step12 --> Step13
    Step13 --> Step14
    Step14 --> Step15
    Step15 --> Step16
    Step16 --> Step17
    Step17 --> Step18
    Step18 --> Step19
    Step19 --> Step20
    Step20 --> Step21
    Step21 --> Step22
    Step22 --> Step23
    Step23 --> Step24
    Step24 --> Step25
    Step25 --> Step26
    Step26 --> Step27
    Step27 --> Step28
    Step28 --> Step29
    Step29 --> Step30
    Step30 --> CustomHooks
    CustomHooks --> Step31
    Step31 --> Step32
    Step32 --> Done
```

**Diagram: Sequential Component Loading Order**

Each `loadStep()` call measures execution time and invokes an optional progress callback:

```
loadStep(name, loadFunc, callback) -> error
```

The progress callback receives the component name and duration string, enabling development-mode progress display. All errors are collected as warnings rather than halting the entire load process.

Sources: [engine/load.go:74-392]()

---

## Load Options and Hooks

The `LoadOption` structure controls engine behavior during different lifecycle phases:

```go
type LoadOption struct {
    Action           string  // "start", "run", "migrate", "dump", "restore"
    IgnoredAfterLoad bool    // Skip AfterLoad process hook
    IsReload         bool    // Indicates this is a reload operation
}
```

**Custom Load Hooks**: Extensions can register custom loading steps via `RegisterLoadHook()`:

```go
engine.RegisterLoadHook("custom-widget", func(cfg config.Config) error {
    // Custom initialization logic
    return nil
})
```

Registered hooks execute after built-in components but before OpenAPI ([engine/load.go:48-58](), [engine/load.go:358-364]()).

**AfterLoad Hook**: Applications can define a process to run after all components load by setting `share.App.AfterLoad` in `app.yao`:

```json
{
  "name": "My App",
  "afterLoad": "scripts.bootstrap.AfterLoad",
  "afterMigrate": "scripts.bootstrap.AfterMigrate"
}
```

Sources: [engine/load.go:48-67](), [engine/load.go:376-390](), [share/const.go:1-35]()

---

## Application Loading (loadApp)

The `loadApp()` function handles three distinct application source modes:

```mermaid
graph TD
    LoadApp["loadApp() Entry"]
    
    CheckBuildin{"share.BUILDIN<br/>== true?"}
    
    subgraph "Binary Mode"
        GetExec["Get Executable Path<br/>os.Executable()"]
        TryCache["Try application.OpenFromYazCache()"]
        CacheOK{"Cache<br/>Valid?"}
        ReadBin["data.ReadApp()<br/>Read Embedded Data"]
        OpenBin["application.OpenFromYaz()"]
    end
    
    CheckYaz{"Root ends with<br/>.yaz?"}
    
    subgraph "YAZ Mode"
        OpenYaz["application.OpenFromYazFile()"]
    end
    
    subgraph "Disk Mode"
        OpenDisk["application.OpenFromDisk()"]
    end
    
    LoadIntoApp["application.Load(app)"]
    
    CheckAppFile{"Which file<br/>exists?"}
    ReadAppYao["Read app.yao"]
    ReadAppJsonc["Read app.jsonc"]
    ReadAppJson["Read app.json"]
    
    ReplaceEnv["Replace $ENV.* with<br/>os.Getenv()"]
    ParseApp["application.Parse()<br/>→ share.App"]
    
    SetPrefix{"share.App.Prefix<br/>empty?"}
    DefaultPrefix["Set to 'yao_'"]
    
    Done["Return nil"]
    
    LoadApp --> CheckBuildin
    
    CheckBuildin -->|Yes| GetExec
    GetExec --> TryCache
    TryCache --> CacheOK
    CacheOK -->|Yes| LoadIntoApp
    CacheOK -->|No| ReadBin
    ReadBin --> OpenBin
    OpenBin --> LoadIntoApp
    
    CheckBuildin -->|No| CheckYaz
    CheckYaz -->|Yes| OpenYaz
    CheckYaz -->|No| OpenDisk
    
    OpenYaz --> LoadIntoApp
    OpenDisk --> LoadIntoApp
    
    LoadIntoApp --> CheckAppFile
    CheckAppFile -->|app.yao| ReadAppYao
    CheckAppFile -->|app.jsonc| ReadAppJsonc
    CheckAppFile -->|app.json| ReadAppJson
    
    ReadAppYao --> ReplaceEnv
    ReadAppJsonc --> ReplaceEnv
    ReadAppJson --> ReplaceEnv
    
    ReplaceEnv --> ParseApp
    ParseApp --> SetPrefix
    SetPrefix -->|Yes| DefaultPrefix
    SetPrefix -->|No| Done
    DefaultPrefix --> Done
```

**Diagram: Application Source Loading Decision Tree**

The function uses a regex pattern `$ENV\.([0-9a-zA-Z_-]+)` to replace environment variable references in `app.yao` before parsing ([engine/load.go:50](), [engine/load.go:714-721]()).

Sources: [engine/load.go:636-735]()

---

## Lifecycle States and Operations

The engine supports multiple lifecycle operations beyond initial loading:

### Reload

The `Reload()` function re-initializes most components without shutting down the database or runtime. It skips database connection and runtime startup since those remain active:

```mermaid
graph LR
    Reload["engine.Reload()"]
    LoadApp["loadApp()"]
    ReloadCerts["cert.Load()"]
    ReloadFS["fs.Load()"]
    ReloadScripts["script.Load()"]
    ReloadModels["model.Load()"]
    ReloadOther["...other components..."]
    AfterLoad["AfterLoad Hook"]
    
    Reload --> LoadApp
    LoadApp --> ReloadCerts
    ReloadCerts --> ReloadFS
    ReloadFS --> ReloadScripts
    ReloadScripts --> ReloadModels
    ReloadModels --> ReloadOther
    ReloadOther --> AfterLoad
```

**Diagram: Reload Operation (Partial Re-initialization)**

Sources: [engine/load.go:434-612]()

### Unload

The `Unload()` function performs graceful shutdown:

```mermaid
graph TD
    Unload["engine.Unload()"]
    StopRuntime["runtime.Stop()<br/>Terminate V8 isolates"]
    CloseDB["share.DBClose()<br/>Close DB connections"]
    UnloadQuery["query.Unload()<br/>Close query engine"]
    UnloadConn["connector.Unload()<br/>Close connectors"]
    Done["Return error"]
    
    Unload --> StopRuntime
    StopRuntime --> CloseDB
    CloseDB --> UnloadQuery
    UnloadQuery --> UnloadConn
    UnloadConn --> Done
```

**Diagram: Unload Operation (Graceful Shutdown)**

Sources: [engine/load.go:396-431]()

### Restart

The `Restart()` function combines unload and load operations:

```go
engine.Restart(cfg, options) 
    = engine.Unload() + engine.Load(cfg, options)
```

Sources: [engine/load.go:615-633]()

---

## Service Lifecycle Integration

After engine loading completes, the `start` command initializes runtime services:

```mermaid
graph TD
    LoadComplete["Engine Load Complete"]
    
    StartTasks["itask.Start()<br/>Start Background Tasks"]
    StartSchedules["ischedule.Start()<br/>Start Cron Jobs"]
    StartHTTP["service.Start()<br/>HTTP Server"]
    
    DevMode{"Development<br/>Mode?"}
    StartWatch["service.Watch()<br/>File Watcher"]
    
    EventLoop["Event Loop"]
    
    subgraph "Event Types"
        EventReady["http.READY"]
        EventClosed["http.CLOSED"]
        EventError["http.ERROR"]
        EventInterrupt["os.Interrupt"]
    end
    
    Shutdown["Shutdown Sequence"]
    StopTasks["itask.Stop()"]
    StopSchedules["ischedule.Stop()"]
    StopService["service.Stop()"]
    StopSession["share.SessionStop()"]
    KillPlugins["plugin.KillAll()"]
    
    LoadComplete --> StartTasks
    StartTasks --> StartSchedules
    StartSchedules --> StartHTTP
    StartHTTP --> DevMode
    
    DevMode -->|Yes| StartWatch
    DevMode -->|No| EventLoop
    StartWatch --> EventLoop
    
    EventLoop --> EventReady
    EventLoop --> EventClosed
    EventLoop --> EventError
    EventLoop --> EventInterrupt
    
    EventClosed --> Shutdown
    EventError --> Shutdown
    EventInterrupt --> Shutdown
    
    Shutdown --> StopTasks
    StopTasks --> StopSchedules
    StopSchedules --> StopService
    StopService --> StopSession
    StopSession --> KillPlugins
```

**Diagram: Post-Load Service Startup and Event Loop**

The development-mode file watcher monitors for changes and triggers automatic reloads ([cmd/start.go:241-247]()).

Sources: [cmd/start.go:221-298](), [share/session.go:1-78]()

---

## Runtime Modes

The engine supports two primary runtime modes configured via `YAO_MODE`:

### Production Mode

```go
config.Production()
```

- Sets `log.SetLevel(log.InfoLevel)`
- Uses `gin.ReleaseMode`
- Disables `migrate` command unless `--force` flag provided
- Optimizes V8 runtime for performance

### Development Mode

```go
config.Development()
```

- Sets `log.SetLevel(log.TraceLevel)`
- Uses `gin.DebugMode`
- Enables file watching with auto-reload
- Shows detailed loading progress with timing
- Prints API lists, task lists, and connector information on startup

Mode switching affects logging, error handling, and available CLI commands ([config/config.go:203-227]()).

Sources: [config/config.go:203-227](), [cmd/start.go:78-106](), [cmd/migrate.go:34-37]()

---

## Error Handling and Warnings

The loading system collects non-fatal errors as warnings rather than failing immediately:

```go
type Warning struct {
    Widget string  // Component name (e.g., "Model", "Script", "SUI")
    Error  error   // The error that occurred
}
```

Each `loadStep()` that fails appends a `Warning` to the returned slice. This allows the engine to start even if some components have issues, while still reporting problems to the operator ([engine/load.go:68-72](), [engine/load.go:88-392]()).

Fatal errors that prevent startup (database connection, runtime initialization) return immediately and halt the loading process.

Sources: [engine/load.go:68-85](), [cmd/start.go:93-106](), [cmd/start.go:260-268]()

---

## Session Management

Session storage initializes before engine loading via `share.SessionStart()`:

```mermaid
graph TD
    SessionStart["share.SessionStart()"]
    
    CheckStore{"config.Conf.Session.Store"}
    
    subgraph "File Mode"
        GetFilePath["Default: data/.session.db"]
        OpenBunt["session.NewBuntDB(file)"]
        RegisterFile["session.Register('file', burndb)"]
    end
    
    subgraph "Redis Mode"
        SetDefaults["Port: 6379<br/>DB: 1"]
        ConnectRedis["session.NewRedis(host, args)"]
        RegisterRedis["session.Register('redis', rdb)"]
    end
    
    SetName["session.Name = store"]
    Done["Return error"]
    
    SessionStart --> CheckStore
    CheckStore -->|file| GetFilePath
    CheckStore -->|redis| SetDefaults
    
    GetFilePath --> OpenBunt
    OpenBunt --> RegisterFile
    RegisterFile --> SetName
    
    SetDefaults --> ConnectRedis
    ConnectRedis --> RegisterRedis
    RegisterRedis --> SetName
    
    SetName --> Done
```

**Diagram: Session Storage Initialization**

The session system must initialize before HTTP server startup. File-based sessions use BuntDB, while production deployments typically use Redis for distributed session support.

Sources: [share/session.go:1-78](), [cmd/start.go:44]()

---

## Command Integration

Different CLI commands use the engine with different load options:

| Command | Action | IgnoredAfterLoad | Purpose |
|---------|--------|------------------|---------|
| `start` | `"start"` | `false` | Full application startup |
| `run` | `"run"` | `false` | Execute single process |
| `migrate` | `"migrate"` | `false` | Update database schema |
| `dump` | `"dump"` | N/A | Export application data |
| `restore` | `"restore"` | N/A | Import application data |

Each command calls `Boot()` before `engine.Load()` to ensure configuration is initialized ([cmd/start.go:51-55](), [cmd/run.go:55-72](), [cmd/migrate.go:32-40]()).

Sources: [cmd/start.go:38-99](), [cmd/run.go:26-83](), [cmd/migrate.go:20-44]()

---

## Extension Points

The engine provides multiple extension mechanisms:

1. **Custom LoadHooks**: Register via `engine.RegisterLoadHook()` ([engine/load.go:52-58]())
2. **AfterLoad Process**: Define in `app.yao` as `"afterLoad": "process.name"` ([engine/load.go:376-390]())
3. **AfterMigrate Process**: Define in `app.yao` as `"afterMigrate": "process.name"` ([cmd/migrate.go:99-111]())
4. **Component-specific hooks**: Individual subsystems may provide their own initialization hooks

These extension points allow applications to customize initialization without modifying core engine code.

Sources: [engine/load.go:48-67](), [engine/load.go:376-390](), [cmd/migrate.go:99-111]()

---

# Page: Startup and Configuration

# Startup and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [engine/load.go](engine/load.go)
- [engine/load_test.go](engine/load_test.go)
- [pack/pack.go](pack/pack.go)
- [share/api_test.go](share/api_test.go)
- [share/const.go](share/const.go)
- [share/session.go](share/session.go)

</details>



## Purpose and Scope

This page documents the application startup sequence and configuration loading in Yao. It covers:

- Configuration file discovery and parsing (`app.yao`, `.env`)
- The `Boot()` process that establishes the runtime environment
- The `engine.Load()` sequential component initialization pipeline
- Service startup and mode-specific behaviors

For information about individual CLI commands, see [Command Line Interface](#3.2). For details on the component loading implementations themselves (models, flows, APIs, etc.), refer to the specific subsystem documentation pages.

---

## Configuration Architecture

### Configuration Files

Yao applications require two primary configuration files:

| File | Purpose | Format | Required |
|------|---------|--------|----------|
| `app.yao` / `app.json` / `app.jsonc` | Application metadata and settings | JSON/JSONC | Yes |
| `.env` | Environment-specific configuration | KEY=VALUE pairs | No |

The application root directory is determined by searching upward from the current directory for any of these app configuration files [config/config.go:66-93]().

**Environment Variable Priority**: Values in `.env` override system environment variables, which in turn override configuration defaults [config/config.go:109-110]().

### Configuration Structure

The `Config` struct in [config/config.go:1-288]() defines all configurable parameters:

```mermaid
graph LR
    subgraph "Configuration Sources"
        ENV[".env File"]
        SysEnv["System Environment Variables"]
        Defaults["Default Values"]
    end
    
    subgraph "Config Struct"
        Root["Root (YAO_ROOT)"]
        AppSource["AppSource"]
        Mode["Mode (production/development)"]
        Port["Port (5099)"]
        Host["Host (0.0.0.0)"]
        DB["DB (Database Config)"]
        SessionCfg["Session (Store Config)"]
        Log["Log (File Path)"]
        Runtime["Runtime (V8 Mode)"]
        Studio["Studio (Port & Secret)"]
        Trace["Trace (Driver & Path)"]
    end
    
    ENV --> Root
    ENV --> Mode
    ENV --> Port
    SysEnv --> Root
    Defaults --> Port
    Defaults --> Host
    
    Root --> AppSource
    Mode --> Log
    Mode --> Trace
```

**Sources**: config/config.go:66-187

### Key Configuration Parameters

**Application Root (`YAO_ROOT`)**:
- Resolved in priority order: explicit `-a/--app` flag → `YAO_ROOT` environment variable → auto-detected from `app.yao` location → current directory [cmd/root.go:190-197]()
- The root becomes the base for all relative paths [config/config.go:130-134]()

**Mode (`YAO_MODE`)**:
- `production`: optimized logging, release mode, no file watching [config/config.go:204-214]()
- `development`: verbose logging, debug mode, hot-reloading enabled [config/config.go:217-227]()

**Application Source (`YAO_APP_SOURCE`)**:
- Defaults to root directory for normal applications
- Can be `::binary` for built-in applications (embedded via go-bindata) [cmd/root.go:201-204]()
- Can be a `.yaz` file path for packaged applications [cmd/root.go:206-209]()

---

## Boot Process Flow

The `Boot()` function in [cmd/root.go:188-221]() establishes the runtime environment before component loading:

```mermaid
sequenceDiagram
    participant CLI as "Command (start/run/migrate)"
    participant Boot as "Boot()"
    participant Config as "config.LoadFrom()"
    participant Env as "Environment"
    
    CLI->>Boot: Execute
    
    Boot->>Boot: Resolve appPath from -a flag
    Boot->>Config: LoadFrom(.env)
    
    Config->>Env: Read .env file
    Config->>Env: Parse YAO_* variables
    Config->>Config: Set defaults
    Config->>Boot: Return Conf
    
    Boot->>Env: Set YAO_APP_SOURCE
    alt Built-in Mode
        Boot->>Env: Set source = "::binary"
    else Package Mode
        Boot->>Env: Set source = yazFile
    end
    
    Boot->>Boot: Apply mode (Production/Development)
    Boot->>Boot: Set license key if provided
```

**Sources**: cmd/root.go:188-221, config/config.go:95-114

### Root Directory Discovery

The `findAppRoot()` function [config/config.go:66-93]() traverses the directory tree upward:

1. Start at current working directory
2. Check for `app.yao`, `app.json`, or `app.jsonc`
3. If not found, move to parent directory
4. Repeat until found or filesystem root reached

This allows commands to be run from subdirectories within a Yao project.

### Environment Loading

The `LoadFromWithRoot()` function [config/config.go:101-114]() uses `godotenv.Overload()` to parse `.env` files. Variables use the `YAO_*` prefix convention:

- `YAO_ROOT` - Application root directory
- `YAO_MODE` - Runtime mode (production/development)
- `YAO_PORT` - HTTP server port
- `YAO_HOST` - Bind address
- `YAO_DB_*` - Database connection parameters
- `YAO_SESSION_*` - Session store configuration
- `YAO_LOG` - Log file path

**Environment Variable Substitution**: The `app.yao` file supports `$ENV.VARIABLE_NAME` syntax for runtime substitution [engine/load.go:713-721]().

---

## Engine Loading Sequence

The `engine.Load()` function [engine/load.go:88-393]() orchestrates the sequential initialization of 14 component categories:

```mermaid
graph TD
    Start["engine.Load()"] --> App["1. Load Application<br/>(app.yao parsing)"]
    
    App --> DB["2. Database Connection<br/>(share.DBConnect)"]
    DB --> Cert["3. Certificates<br/>(cert.Load)"]
    Cert --> Connector["4. Connectors<br/>(connector.Load)"]
    Connector --> FS["5. FileSystem<br/>(fs.Load)"]
    FS --> I18n["6. i18n<br/>(i18n.Load)"]
    I18n --> Runtime["7. V8 Runtime Start<br/>(runtime.Start)"]
    
    Runtime --> Query["8. Query Engine<br/>(query.Load)"]
    Query --> Script["9. Scripts<br/>(script.Load)"]
    Script --> Model["10. Models<br/>(model.Load)"]
    Model --> Flow["11. Flows<br/>(flow.Load)"]
    Flow --> Store["12. Stores<br/>(store.Load)"]
    Store --> Uploader["13. Uploaders<br/>(attachment.Load)"]
    
    Uploader --> Messenger["14. Messengers<br/>(messenger.Load)"]
    Messenger --> Plugin["15. Plugins<br/>(plugin.Load)"]
    Plugin --> Widgets["16. Widgets<br/>(widgets.Load)"]
    Widgets --> API["17. APIs<br/>(api.Load)"]
    API --> Socket["18. Sockets<br/>(socket.Load)"]
    Socket --> WebSocket["19. WebSockets<br/>(websocket.Load)"]
    
    WebSocket --> Task["20. Tasks<br/>(task.Load)"]
    Task --> Schedule["21. Schedules<br/>(schedule.Load)"]
    Schedule --> AIGC["22. AIGC<br/>(aigc.Load)"]
    AIGC --> Widget["23. Custom Widgets<br/>(widget.Load)"]
    Widget --> WidgetInst["24. Widget Instances<br/>(widget.LoadInstances)"]
    
    WidgetInst --> SUI["25. SUI<br/>(sui.Load)"]
    SUI --> Moapi["26. Moapi<br/>(moapi.Load)"]
    Moapi --> Pipe["27. Pipe<br/>(pipe.Load)"]
    Pipe --> MCP["28. MCP Clients<br/>(mcp.Load)"]
    MCP --> KB["29. Knowledge Base<br/>(kb.Load)"]
    KB --> Agent["30. Agents<br/>(agent.Load)"]
    
    Agent --> Hooks["31. Custom Load Hooks<br/>(LoadHooks map)"]
    Hooks --> OpenAPI["32. OpenAPI<br/>(openapi.Load)"]
    OpenAPI --> AfterLoad["33. AfterLoad Hook<br/>(share.App.AfterLoad)"]
    
    AfterLoad --> Done["Return Warnings"]
    
    style Runtime fill:#f9f9f9
    style SUI fill:#f9f9f9
    style Agent fill:#f9f9f9
```

**Sources**: engine/load.go:88-393

### Loading Step Implementation

Each component loading step follows this pattern using `loadStep()` [engine/load.go:75-85]():

1. **Start Timer**: Record start time
2. **Execute Loader**: Call the component-specific `Load()` function
3. **Measure Duration**: Calculate elapsed time
4. **Report Progress**: Invoke callback with component name and duration (development mode only)
5. **Collect Warnings**: Non-fatal errors are collected rather than halting startup

Example from database initialization [engine/load.go:117-122]():

```go
err = loadStep("DB", func() error {
    return share.DBConnect(cfg.DB)
}, callback)
if err != nil {
    warnings = append(warnings, Warning{Widget: "DB", Error: err})
}
```

### Critical Dependencies

The loading order respects component dependencies:

- **V8 Runtime** (step 7) must start before **Scripts** (step 9) can be loaded
- **Database** (step 2) must connect before **Models** (step 10) can initialize
- **Models** must exist before **Widgets** (step 16) can reference them
- **SUI** (step 25) loads after all backend infrastructure is ready
- **Agents** (step 30) load last as they depend on most other systems

### Progress Reporting

In development mode, `engine.Load()` accepts an optional progress callback [engine/load.go:88-95]():

```go
progressCallback := func(name string, duration string) {
    fmt.Printf("  %s %s %s\n", 
        color.GreenString("✓"), 
        name, 
        color.GreenString("(%s)", duration))
}
```

This callback is invoked after each component loads, displaying real-time progress in the terminal [cmd/start.go:86-91]().

**Sources**: engine/load.go:75-95, cmd/start.go:82-106

---

## Application Installation for Empty Directories

When `yao start` is executed in an empty directory, the system automatically installs a default application:

```mermaid
sequenceDiagram
    participant Start as "yao start"
    participant Setup as "setup.IsEmptyDir()"
    participant Install as "install()"
    participant Engine as "engine.Load()"
    participant Init as "setup.Initialize()"
    
    Start->>Setup: Check if directory empty
    alt Directory is empty
        Setup-->>Start: true
        
        Start->>Setup: setup.InYaoApp()?
        alt Inside existing Yao app
            Setup-->>Start: true
            Start->>Start: Exit with error message
        else Not in Yao app
            Setup-->>Start: false
            Start->>Install: install()
            
            Install->>Setup: setup.Install(root)
            Setup->>Setup: Extract bindata to disk
            Install->>Start: Boot()
            Install->>Engine: engine.Load()
            Install->>Init: setup.Initialize()
            
            Install-->>Start: Success
            Start->>Start: Set isnew = true
        end
    else Directory not empty
        Setup-->>Start: false
        Start->>Start: Proceed with normal startup
    end
```

**Sources**: cmd/start.go:54-69, cmd/start.go:302-332

### Installation Process

The `install()` function [cmd/start.go:302-332]():

1. **Extract Files**: Calls `setup.Install()` to copy embedded application files from `go-bindata` to the root directory
2. **Reload Boot**: Re-runs `Boot()` to load the newly written configuration
3. **Load Engine**: Initializes all components with the default application
4. **Initialize**: Runs `setup.Initialize()` to create initial database tables and seed data
5. **Collect Warnings**: Returns any non-fatal errors from the load process

The installation is only performed once. On subsequent starts, the directory will contain `app.yao` and normal startup proceeds.

---

## Service Startup and Event Loop

After `engine.Load()` completes, the `service.Start()` function [cmd/start.go:229-238]() initializes the HTTP server:

```mermaid
graph TB
    subgraph "Service Initialization"
        LoadComplete["engine.Load() Complete"]
        StartTasks["itask.Start()<br/>(Background Tasks)"]
        StartSchedules["ischedule.Start()<br/>(Cron Jobs)"]
        StartHTTP["service.Start(config)<br/>(HTTP Server)"]
    end
    
    subgraph "Development Mode Features"
        FileWatch["service.Watch()<br/>(File Watcher)"]
        AutoReload["Auto-reload on file changes"]
    end
    
    subgraph "Event Loop"
        EventLoop["for select"]
        HTTPReady["http.READY"]
        HTTPClosed["http.CLOSED"]
        HTTPError["http.ERROR"]
        Interrupt["os.Interrupt"]
    end
    
    LoadComplete --> StartTasks
    StartTasks --> StartSchedules
    StartSchedules --> StartHTTP
    
    StartHTTP --> CheckMode{Mode?}
    CheckMode -->|development| FileWatch
    CheckMode -->|production| EventLoop
    FileWatch --> AutoReload
    FileWatch --> EventLoop
    
    EventLoop --> HTTPReady
    EventLoop --> HTTPClosed
    EventLoop --> HTTPError
    EventLoop --> Interrupt
    
    HTTPReady --> PrintReady["Print 'Server is up'"]
    HTTPClosed --> Exit["Return/Exit"]
    HTTPError --> Exit
    Interrupt --> Exit
```

**Sources**: cmd/start.go:220-298

### Service Components

**Tasks** [cmd/start.go:221-222]():
- Background workers managed by `itask.Start()`
- Defined in `tasks/*.yao` files
- Execute long-running or async operations

**Schedules** [cmd/start.go:225-226]():
- Cron-like scheduled jobs via `ischedule.Start()`
- Defined in `schedules/*.yao` files
- Support standard cron expressions

**HTTP Server** [cmd/start.go:229]():
- Binds to configured host and port
- Routes requests to APIs, WebSockets, and SUI pages
- Returns event channel for lifecycle monitoring

### Event Loop States

The main event loop [cmd/start.go:270-298]() monitors the HTTP server's event channel:

| Event | Constant | Action |
|-------|----------|--------|
| Server Ready | `http.READY` | Print success message and wait for shutdown |
| Server Closed | `http.CLOSED` | Clean shutdown, signal file watcher to stop |
| Server Error | `http.ERROR` | Log error and exit |
| Interrupt Signal | `os.Interrupt` | Graceful shutdown initiated by Ctrl+C |

### File Watching (Development Mode)

When `mode == "development"` and `--disable-watching` is not set [cmd/start.go:242-247]():

```go
go service.Watch(srv, watchDone)
```

The file watcher:
- Monitors the application directory for changes to `.yao`, `.json`, `.jsonc` files
- Triggers `engine.Reload()` when changes detected
- Reloads modified components without full restart
- Improves development iteration speed

**Sources**: cmd/start.go:240-247

---

## Startup Modes and Flags

### Command Flags

The `start` command supports flags that modify startup behavior [cmd/start.go:664-666]():

| Flag | Short | Type | Effect |
|------|-------|------|--------|
| `--debug` | - | bool | Forces development mode regardless of `.env` setting |
| `--disable-watching` | - | bool | Disables file watching even in development mode |
| `-a, --app` | `-a` | string | Specifies application directory (root-level flag) |
| `-f, --file` | `-f` | string | Specifies `.yaz` package file (root-level flag) |

**Force Debug Mode** [cmd/start.go:78-80]():
```go
if startDebug {
    config.Development()
}
```

### Runtime Modes

**Production Mode** [config/config.go:204-214]():
- Sets `YAO_MODE=production`
- Log level: `InfoLevel`
- Gin framework: `ReleaseMode`
- Disables file watching
- Optimized for performance and security

**Development Mode** [config/config.go:217-227]():
- Sets `YAO_MODE=development`
- Log level: `TraceLevel` (most verbose)
- Gin framework: `DebugMode`
- Enables file watching
- Shows detailed error messages and stack traces

### Session Initialization

Before engine loading, sessions are initialized via `share.SessionStart()` [share/session.go:15-23]():

**File-based Sessions** [share/session.go:56-77]():
- Uses BuntDB (embedded database)
- Default path: `data/.session.db`
- Suitable for single-server deployments

**Redis-based Sessions** [share/session.go:33-53]():
- Connects to external Redis server
- Configuration via `YAO_SESSION_HOST`, `YAO_SESSION_PORT`, `YAO_SESSION_DB`
- Required for multi-server/load-balanced deployments

Sessions are stopped during shutdown via `defer share.SessionStop()` [cmd/start.go:44]().

**Sources**: share/session.go:15-77, cmd/start.go:44

---

## Application Metadata (app.yao)

The `app.yao` file defines application identity and behavior [engine/load.go:689-728]():

### Structure

```json
{
  "name": "My Application",
  "version": "1.0.0",
  "description": "Application description",
  "prefix": "yao_",
  "optional": {
    "adminRoot": "yao"
  },
  "afterLoad": "scripts.setup.AfterLoad",
  "afterMigrate": "scripts.setup.AfterMigrate"
}
```

### Key Fields

**`name`**: Application display name, shown in startup banner [cmd/start.go:126-130]()

**`version`**: Application version, displayed alongside engine version

**`prefix`**: Database table prefix (default: `yao_`) [engine/load.go:731-733]()

**`optional.adminRoot`**: Admin panel URL path (default: `/yao/`) [engine/load.go:99-105]()
- Sets `XGEN_BASE` environment variable
- Affects admin login URL: `http://host:port/{adminRoot}/login/admin`

**`afterLoad`**: Process name to execute after successful engine loading [engine/load.go:376-390]()
- Called with `LoadOption` containing action, reload status
- Common uses: initialize defaults, check licenses, setup integrations

**`afterMigrate`**: Process to run after database migrations [cmd/migrate.go:99-111]()
- Called with migration options (force, reset, mode)
- Useful for seeding data after schema updates

### Environment Variable Substitution

The `app.yao` content supports dynamic replacement [engine/load.go:713-721]():

```json
{
  "name": "$ENV.APP_NAME",
  "license": "$ENV.LICENSE_KEY"
}
```

At runtime, `$ENV.VARIABLE_NAME` is replaced with the actual environment variable value.

**Sources**: engine/load.go:636-736

---

## Startup Output and Diagnostics

### Development Mode Output

When starting in development mode, the terminal displays:

1. **Loading Progress** [cmd/start.go:86-91]():
   ```
   Loading application engine...
     ✓ DB (45ms)
     ✓ Runtime (120ms)
     ✓ Model (89ms)
     ...
   ```

2. **Summary** [cmd/start.go:102-106]():
   ```
   ✓ Engine loaded successfully in 2.3s
   ```

3. **Application Info** [cmd/start.go:125-139]():
   - Application name and version
   - Runtime mode (V8 standard/concurrent)
   - Data root directory
   - Listening address and port

4. **Component Listings** [cmd/start.go:163-168]():
   - Registered APIs with routes and processes
   - Background tasks with worker counts
   - Scheduled jobs with cron expressions
   - Active connectors
   - Data stores
   - MCP clients

5. **Access Points** [cmd/start.go:203-213]():
   - Website URL
   - Admin panel URL
   - API base URL
   - Listed per network interface

### Production Mode Output

Production mode suppresses verbose logging. Component information is written to the log file instead of stdout [cmd/start.go:250-257]().

### Warning Display

Non-fatal warnings from the load process are displayed after startup completes [cmd/start.go:260-268]():

```
---------------------------------
Warnings
---------------------------------
[Widget] Unable to load custom.form: file not found
```

Warnings indicate issues that don't prevent startup but may cause runtime problems.

**Sources**: cmd/start.go:82-277

---

## Load Hooks and Extension Points

### Custom Load Hooks

The `LoadHooks` map [engine/load.go:49]() allows external packages to register custom initialization:

```go
func RegisterLoadHook(name string, hook func(config.Config) error) error
```

Hooks are executed near the end of the load sequence [engine/load.go:358-364](), after all built-in components but before OpenAPI initialization.

**Use Cases**:
- Third-party integrations
- Custom widget systems
- Application-specific initialization
- Feature flags and experiments

### AfterLoad Process Hook

The `afterLoad` field in `app.yao` [engine/load.go:376-390]() specifies a Yao process to execute after successful loading:

```javascript
// scripts/setup.js
function AfterLoad(options) {
    // options.action: "start" | "run" | "migrate"
    // options.reload: boolean
    // options.ignoredAfterLoad: boolean
    
    if (options.action === "start") {
        // Initialization for server startup
        Process("models.admin.user.EnsureAdmin");
    }
}
```

The hook receives a `LoadOption` struct with context about the loading action.

**Sources**: engine/load.go:49-59, engine/load.go:376-390

---

## Configuration for Specific Commands

Different CLI commands may modify configuration before loading:

### `yao run` Command

[cmd/run.go:58-61]():
```go
config.Conf.Runtime.Mode = "standard"
cfg.Session.IsCLI = true
```

- Forces V8 standard mode (not concurrent)
- Marks session as CLI-based to disable certain web features

### `yao migrate` Command

[cmd/migrate.go:34-37]():
```go
if !force && config.Conf.Mode == "production" {
    exception.New("Migrate is not allowed on production mode.", 403).Throw()
}
```

- Requires `--force` flag to run migrations in production
- Safety mechanism to prevent accidental schema changes

### Auto-detection in `yao run`

The `run` command includes automatic app root discovery [cmd/run.go:46-53]():

```go
if appPath == "" {
    cwd, err := os.Getwd()
    if err == nil {
        if root, err := findAppRootFromPath(cwd); err == nil {
            appPath = root
        }
    }
}
```

This allows running processes from anywhere within the application directory tree.

**Sources**: cmd/run.go:46-72, cmd/migrate.go:32-50

---

## Version Information and Constants

Version constants are defined in [share/const.go:1-35]():

| Constant | Purpose | Example Value |
|----------|---------|---------------|
| `VERSION` | Yao engine version | `"1.0.0"` |
| `PRVERSION` | Git commit + build timestamp | `"a1b2c3d-20240115120000"` |
| `CUI` | CUI (web UI framework) version | `"1.0.0"` |
| `PRCUI` | CUI commit hash | `"e4f5g6h"` |
| `BUILDIN` | Whether app is embedded in binary | `false` |
| `BUILDNAME` | Executable name | `"yao"` |

These are displayed by the `yao version` command [cmd/version.go:22-54]() and in the startup banner.

**Sources**: share/const.go:1-35, cmd/version.go:22-54

---

## Troubleshooting Startup Issues

### Common Problems

**"app.yao file is missing"** [cmd/start.go:72-75]():
- Ensure you're in the application root directory
- Check that `app.yao`, `app.json`, or `app.jsonc` exists
- Use `-a` flag to specify correct directory

**"Migrate is not allowed on production mode"** [cmd/migrate.go:34-37]():
- Add `--force` flag to migrations in production
- Consider running migrations in a maintenance window

**"Session Store File Error"** [share/session.go:69]():
- Remove corrupted `.session.db` file
- Restart application to regenerate

**Database connection failures** [engine/load.go:117-122]():
- Verify database credentials in `.env`
- Ensure database server is running
- Check network connectivity and firewall rules

### Log Files

Logs are written to the path specified in `YAO_LOG` [config/config.go:238-271]():
- Default: `logs/application.log`
- Rotated based on `YAO_LOG_MAX_SIZE` (megabytes)
- Keeps `YAO_LOG_MAX_BACKUPS` old files
- Retains logs for `YAO_LOG_MAX_AGE` days

**Sources**: config/config.go:229-271, engine/load.go:117-122, cmd/start.go:72-75

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [engine/load.go](engine/load.go)
- [engine/load_test.go](engine/load_test.go)
- [pack/pack.go](pack/pack.go)
- [share/api_test.go](share/api_test.go)

</details>



The Yao Command Line Interface (CLI) provides a set of commands for managing and operating Yao applications. The CLI is built using the [Cobra](https://github.com/spf13/cobra) framework and handles application startup, database migrations, process execution, and various development and maintenance tasks.

For information about the application startup sequence and engine initialization, see [Startup and Configuration](#3.1). For details about the process execution system, see [Process System](#3.3).

## Command Structure

The CLI is organized hierarchically with a root command and multiple subcommands. The root command is defined in `rootCmd` and is accessible through the exported `RootCmd` variable for customization when using Yao as a library.

```mermaid
graph TB
    Root["yao<br/>(rootCmd)"]
    
    Root --> Start["start<br/>(startCmd)"]
    Root --> Run["run<br/>(runCmd)"]
    Root --> Migrate["migrate<br/>(migrateCmd)"]
    Root --> Version["version<br/>(versionCmd)"]
    Root --> Inspect["inspect<br/>(inspectCmd)"]
    Root --> SUI["sui<br/>(suiCmd)"]
    Root --> Agent["agent<br/>(agentCmd)"]
    
    SUI --> SUIWatch["watch<br/>(sui.WatchCmd)"]
    SUI --> SUIBuild["build<br/>(sui.BuildCmd)"]
    SUI --> SUITrans["trans<br/>(sui.TransCmd)"]
    
    Agent --> AgentTest["test<br/>(agent.TestCmd)"]
    
    style Root fill:#f9f9f9
    style Start fill:#e8f5e9
    style Run fill:#fff3e0
    style Migrate fill:#e3f2fd
```

**Sources**: [cmd/root.go:84-177]()

## Global Flags and Configuration

All commands support three global persistent flags that control application initialization:

| Flag | Short | Type | Description |
|------|-------|------|-------------|
| `--app` | `-a` | string | Specifies the application directory path |
| `--file` | `-f` | string | Specifies an application package (.yaz) file |
| `--key` | `-k` | string | Provides the application license key for encrypted packages |

These flags are processed in the `Boot()` function, which sets up the configuration before command execution.

**Sources**: [cmd/root.go:174-176]()

## Boot Process

The `Boot()` function is called by most commands to initialize the application configuration. It follows this sequence:

```mermaid
sequenceDiagram
    participant CMD as "Command"
    participant Boot as "Boot()"
    participant Config as "config.LoadFrom()"
    participant Env as "Environment Variables"
    
    CMD->>Boot: Execute command
    Boot->>Boot: Resolve appPath to absolute
    Boot->>Config: Load from .env file
    Config->>Env: Read YAO_* variables
    Config-->>Boot: Return config.Conf
    
    alt BUILDIN flag set
        Boot->>Env: Set YAO_APP_SOURCE="::binary"
    end
    
    alt yazFile specified
        Boot->>Env: Set YAO_APP_SOURCE=yazFile
    end
    
    alt Mode == "production"
        Boot->>Config: config.Production()
    else Mode == "development"
        Boot->>Config: config.Development()
    end
    
    alt licenseKey provided
        Boot->>Boot: pack.SetCipher(licenseKey)
    end
```

**Sources**: [cmd/root.go:188-221]()

### Application Root Detection

When the `--app` flag is not specified, Yao automatically detects the application root directory by searching for `app.yao`, `app.json`, or `app.jsonc` files. The search traverses upward from the current directory until it finds an application configuration file or reaches the filesystem root.

```mermaid
graph TD
    Start["Current Directory"]
    CheckFiles["Check for app.yao,<br/>app.json, app.jsonc"]
    Found["Return Directory"]
    MoveUp["Move to Parent"]
    Root{"At Filesystem<br/>Root?"}
    NotFound["Return Empty"]
    
    Start --> CheckFiles
    CheckFiles -->|"File Found"| Found
    CheckFiles -->|"Not Found"| Root
    Root -->|"No"| MoveUp
    Root -->|"Yes"| NotFound
    MoveUp --> CheckFiles
    
    style Found fill:#e8f5e9
    style NotFound fill:#ffebee
```

This detection is implemented in `findAppRoot()` for general initialization and `findAppRootFromPath()` for the `run` command.

**Sources**: [config/config.go:68-93](), [cmd/run.go:190-232]()

## Core Commands

### start

The `start` command launches the Yao application engine and HTTP server. It is the primary command for running a Yao application in production or development mode.

**Syntax**: `yao start [--debug] [--disable-watching]`

**Flags**:
- `--debug`: Forces development mode regardless of environment settings
- `--disable-watching`: Disables file watching and auto-reload in development mode

**Execution Flow**:

```mermaid
graph TB
    Start["yao start"]
    Boot["Boot()<br/>Load Configuration"]
    CheckEmpty{"setup.IsEmptyDir()?"}
    Install["install()<br/>Copy Default App"]
    CheckApp{"setup.IsYaoApp()?"}
    LoadEngine["engine.Load()<br/>Initialize Components"]
    StartServices["Start Services"]
    Watch{"Development Mode &<br/>!disable-watching?"}
    StartWatch["service.Watch()<br/>File Watcher"]
    EventLoop["Event Loop"]
    
    Start --> Boot
    Boot --> CheckEmpty
    CheckEmpty -->|"Yes"| Install
    CheckEmpty -->|"No"| CheckApp
    Install --> CheckApp
    CheckApp -->|"No"| Error["Exit: app.yao missing"]
    CheckApp -->|"Yes"| LoadEngine
    LoadEngine --> StartServices
    StartServices --> Watch
    Watch -->|"Yes"| StartWatch
    Watch -->|"No"| EventLoop
    StartWatch --> EventLoop
    
    style LoadEngine fill:#e1f5ff
    style StartServices fill:#e8f5e9
```

**Component Loading Sequence**:

The `engine.Load()` function initializes 14 component types in dependency order:

| Order | Component | Function Called | Description |
|-------|-----------|-----------------|-------------|
| 1 | Load Application | `loadApp()` | Loads app.yao configuration |
| 2 | DB | `share.DBConnect()` | Establishes database connections |
| 3 | Cert | `cert.Load()` | Loads SSL/TLS certificates |
| 4 | Connector | `connector.Load()` | Initializes external connectors |
| 5 | FileSystem | `fs.Load()` | Sets up filesystem abstractions |
| 6 | i18n | `i18n.Load()` | Loads internationalization |
| 7 | Runtime | `runtime.Start()` | Starts V8 JavaScript runtime |
| 8 | Query Engine | `query.Load()` | Initializes query builder |
| 9 | Script | `script.Load()` | Loads JavaScript/TypeScript scripts |
| 10 | Model | `model.Load()` | Loads data models |
| 11 | Flow | `flow.Load()` | Loads data flows |
| 12 | Store | `store.Load()` | Initializes key-value stores |
| 13 | Plugin | `plugin.Load()` | Loads plugins |
| 14 | Widgets | `widgets.Load()` | Loads built-in widgets |

Additional components loaded in sequence include API, Socket, WebSocket, Task, Schedule, AIGC, Widget instances, SUI, Moapi, Pipe, MCP, Knowledge Base, Agent, and OpenAPI.

**Development Mode Features**:

In development mode (`config.Conf.Mode == "development"`), the `start` command provides:
- Progress indicators during component loading ([cmd/start.go:86-91]())
- Console output of loaded APIs, Tasks, Schedules, Connectors, Stores, and MCP clients ([cmd/start.go:163-170]())
- File watching with automatic reload ([cmd/start.go:242-247]())
- Detailed access point information for localhost and network interfaces ([cmd/start.go:173-213]())

**Sources**: [cmd/start.go:38-300](), [engine/load.go:88-393]()

### run

The `run` command executes a single Yao process without starting the HTTP server. This is useful for executing batch operations, data migrations, or testing process logic.

**Syntax**: `yao run <process_name> [args...] [--silent]`

**Flags**:
- `--silent` / `-s`: Suppresses colored output and formatting, suitable for scripting

**Argument Parsing**:

The `run` command supports special argument syntax for passing complex data types:

| Syntax | Description | Example |
|--------|-------------|---------|
| `plain_text` | String argument | `yao run mypkg.process hello` |
| `::JSON` | Parsed as JSON | `yao run mypkg.process '::[1,2,3]'` |
| `\::text` | Escaped literal starting with `::` | `yao run mypkg.process '\::data'` |

**Execution Flow**:

```mermaid
sequenceDiagram
    participant CLI as "yao run"
    participant Boot as "Boot()"
    participant Engine as "engine.Load()"
    participant Process as "process.New()"
    participant Output as "Output Handler"
    
    CLI->>Boot: Initialize configuration
    Boot-->>CLI: config.Conf
    
    CLI->>Engine: Load(Action: "run")
    Engine-->>CLI: Load warnings
    
    CLI->>CLI: Parse arguments<br/>(::JSON syntax)
    
    CLI->>Process: NewWithContext(name, args)
    Process->>Process: Exec()
    Process-->>CLI: Result / Error
    
    alt Silent Mode
        CLI->>Output: JSON or plain text
    else Normal Mode
        CLI->>Output: Colored formatted output
    end
```

**Silent Mode Output**:

When `--silent` flag is used, the output format depends on the result type:
- Primitive types (int, float, bool): Direct value output
- Strings and byte arrays: Direct text output
- Complex types: JSON serialization

**Sources**: [cmd/run.go:26-233]()

### migrate

The `migrate` command updates the database schema based on model definitions. It creates or alters tables to match the model specifications.

**Syntax**: `yao migrate [--name <model>] [--force] [--reset]`

**Flags**:
- `--name` / `-n`: Migrates only the specified model (default: all models)
- `--force`: Allows migration in production mode
- `--reset`: Drops the table before migration (destructive)

**Safety Mechanism**:

By design, `migrate` refuses to run in production mode without the `--force` flag to prevent accidental data loss:

```mermaid
graph TD
    Migrate["yao migrate"]
    CheckMode{"config.Conf.Mode<br/>== 'production'?"}
    CheckForce{"--force flag<br/>provided?"}
    Exit["Exception:<br/>Not allowed in production"]
    Load["engine.Load()"]
    Process["Process Models"]
    
    Migrate --> CheckMode
    CheckMode -->|"Yes"| CheckForce
    CheckMode -->|"No"| Load
    CheckForce -->|"No"| Exit
    CheckForce -->|"Yes"| Load
    Load --> Process
    
    style Exit fill:#ffebee
```

**Migration Process**:

For each model, the migration:
1. Optionally drops the existing table if `--reset` is specified
2. Calls `mod.Migrate(false)` to create or alter the table schema
3. Executes the `AfterMigrate` hook if defined in `share.App.AfterMigrate`

**Sources**: [cmd/migrate.go:20-121]()

### version

The `version` command displays version information about the Yao installation.

**Syntax**: `yao version [--all]`

**Flags**:
- `--all`: Shows detailed version information including commit hashes and build date

**Output**:

Normal mode displays only the Yao version:
```
Yao version: 0.10.3
```

With `--all` flag, displays comprehensive build information:
- Yao version (`share.VERSION`)
- Yao commit hash (extracted from `share.PRVERSION`)
- CUI commit hash (extracted from `share.PRCUI`)
- Build timestamp
- OS/Architecture (`runtime.GOOS`/`runtime.GOARCH`)
- Go version (`runtime.Version()`)

**Sources**: [cmd/version.go:22-58]()

### inspect

The `inspect` command displays the current application configuration.

**Syntax**: `yao inspect`

**Output**: Dumps a map containing:
- `version`: Current Yao version
- `config`: Complete `config.Conf` structure including database settings, host, port, mode, and all configuration parameters

**Sources**: [cmd/inspect.go:11-23]()

## Service Lifecycle

The following diagram shows how the `start` command manages the complete service lifecycle:

```mermaid
stateDiagram-v2
    [*] --> Boot
    Boot --> InstallCheck
    InstallCheck --> Install: Empty directory
    InstallCheck --> LoadEngine: App exists
    Install --> LoadEngine
    
    LoadEngine --> StartTasks: Success
    StartTasks --> StartSchedules
    StartSchedules --> StartHTTP
    StartHTTP --> StartWatching: Dev mode
    StartHTTP --> EventLoop: Production
    StartWatching --> EventLoop
    
    EventLoop --> Ready: http.READY event
    EventLoop --> Closed: http.CLOSED event
    EventLoop --> Error: http.ERROR event
    EventLoop --> Interrupt: SIGTERM/SIGQUIT
    
    Ready --> EventLoop
    Closed --> Cleanup
    Error --> Cleanup
    Interrupt --> Cleanup
    Cleanup --> [*]
    
    note right of StartHTTP
        service.Start()
        Port: config.Conf.Port
    end note
    
    note right of EventLoop
        Monitors:
        - srv.Event() channel
        - interrupt signal channel
    end note
```

The HTTP server communicates state through the `srv.Event()` channel, which emits:
- `http.READY`: Server successfully started and listening
- `http.CLOSED`: Server gracefully shut down
- `http.ERROR`: Fatal error occurred

**Sources**: [cmd/start.go:220-298]()

## Information Display Functions

The `start` command includes several functions for displaying loaded components in development and production modes:

| Function | Purpose | Displayed Information |
|----------|---------|----------------------|
| `printApis()` | Lists HTTP APIs | Method, path, process handler for each endpoint |
| `printTasks()` | Lists background tasks | Task name, worker count |
| `printSchedules()` | Lists scheduled jobs | Cron schedule, name, process/task reference |
| `printConnectors()` | Lists connectors | Connector name |
| `printStores()` | Lists key-value stores | Store name |
| `printMCPs()` | Lists MCP clients | Separates standard MCPs from agent MCPs, shows transport type and tool count |

Each function has two modes:
- **Silent mode** (production): Logs to `log.Info()` 
- **Verbose mode** (development): Prints colored output to console

**OpenAPI Mode Detection**: When OpenAPI server is enabled, `printApis()` displays the base URL and notes that developer APIs are accessible at `{baseURL}/api/*` while widgets are at `{baseURL}/__yao/*`.

**Sources**: [cmd/start.go:355-661]()

## Configuration Loading

The configuration system loads settings from multiple sources with the following precedence (highest to lowest):

1. **Command-line flags** (`--app`, `--file`, `--key`)
2. **Environment variables** (`.env` file or system env)
3. **Auto-detection** (searches for `app.yao` in parent directories)
4. **Defaults** (defined in `config.Config` struct)

```mermaid
graph LR
    A["YAO_ROOT env"]
    B["findAppRoot()<br/>Traverse up for app.yao"]
    C["Current directory '.'"]
    D["config.LoadFrom(.env)"]
    E["env.Parse()<br/>Read YAO_* variables"]
    F["config.Conf"]
    
    A -->|"If set"| D
    A -->|"Not set"| B
    B -->|"Found"| D
    B -->|"Not found"| C
    C --> D
    D --> E
    E --> F
    
    style F fill:#e8f5e9
```

**Key Configuration Fields**:

- `Root`: Application root directory
- `AppSource`: Source of application (directory, `.yaz` file, or `::binary` for embedded)
- `Mode`: `"production"` or `"development"`
- `Host`: HTTP server bind address
- `Port`: HTTP server port (default: 5099)
- `DB`: Database connection configuration
- `Studio.Port`: Studio server port (deprecated)
- `Studio.Secret`: Studio authentication secret

**Sources**: [config/config.go:29-187](), [cmd/root.go:188-221]()

## Error Handling and Warnings

The engine loading process collects warnings for non-fatal errors that occur during component initialization. These warnings are accumulated and displayed after successful startup.

**Warning Structure**:
```go
type Warning struct {
    Widget string  // Component name
    Error  error   // Error that occurred
}
```

Warnings are displayed in yellow text and do not prevent the application from starting. Fatal errors, by contrast, cause immediate termination with a red error message.

**Sources**: [engine/load.go:68-73](), [cmd/start.go:260-268]()

---

# Page: Process System

# Process System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [engine/load.go](engine/load.go)
- [engine/load_test.go](engine/load_test.go)
- [pack/pack.go](pack/pack.go)
- [share/api_test.go](share/api_test.go)
- [sui/api/api.go](sui/api/api.go)
- [sui/api/process.go](sui/api/process.go)
- [sui/api/process_test.go](sui/api/process_test.go)
- [sui/core/block.go](sui/core/block.go)
- [sui/core/component.go](sui/core/component.go)
- [sui/core/interfaces.go](sui/core/interfaces.go)
- [sui/storages/azure/azure.go](sui/storages/azure/azure.go)
- [sui/storages/local/block.go](sui/storages/local/block.go)
- [sui/storages/local/block_test.go](sui/storages/local/block_test.go)
- [sui/storages/local/component.go](sui/storages/local/component.go)
- [sui/storages/local/component_test.go](sui/storages/local/component_test.go)
- [sui/storages/local/local.go](sui/storages/local/local.go)
- [sui/storages/local/local_test.go](sui/storages/local/local_test.go)
- [sui/storages/local/page.go](sui/storages/local/page.go)
- [sui/storages/local/page_test.go](sui/storages/local/page_test.go)
- [sui/storages/local/template.go](sui/storages/local/template.go)
- [sui/storages/local/template_test.go](sui/storages/local/template_test.go)
- [sui/storages/local/types.go](sui/storages/local/types.go)

</details>



This document explains Yao's Process System, a core mechanism for invoking backend logic, data operations, and inter-component communication. Processes are named, reusable units of functionality that can be executed from CLI commands, API endpoints, scripts, flows, and other components throughout the application.

## 1. Process System Overview

The Process System provides a unified way to register and execute named functional units called "processes." Each process is identified by a dot-separated string (e.g., `sui.page.get`, `models.user.find`) and can be invoked from multiple contexts.

### 1.1 Process Registration

Processes are registered during component initialization using `process.Register()` or `process.RegisterGroup()`. The registration occurs during the engine load sequence documented in section 3.1.

**Process Registration in SUI System**

```mermaid
flowchart TB
    InitFunc["init() function"] --> RegisterGroup["process.RegisterGroup('sui', handlers)"]
    RegisterGroup --> ProcessMap["Global Process Registry"]
    
    subgraph "SUI Process Handlers"
        PageGet["sui.page.get"]
        PageSave["sui.page.save"]
        TemplateFind["sui.template.find"]
        EditorRender["sui.editor.render"]
    end
    
    ProcessMap --> PageGet
    ProcessMap --> PageSave
    ProcessMap --> TemplateFind
    ProcessMap --> EditorRender
```

Sources: [sui/api/process.go:19-75]()

**Process Name Structure**

| Pattern | Example | Description |
|---------|---------|-------------|
| `namespace.component.action` | `sui.page.get` | Standard three-part naming |
| `namespace.category.component.action` | `sui.editor.source` | Four-part with category |
| `models.name.operation` | `models.user.find` | Data model operations |
| `scripts.name` | `scripts.lib.utils` | Custom script processes |

Sources: [sui/api/process.go:19-75]()

### 1.2 Process Execution Flow

**Execution Sequence Diagram**

```mermaid
sequenceDiagram
    participant Caller
    participant ProcessOf["process.Of()"]
    participant Registry["Process Registry"]
    participant Handler["Process Handler"]
    participant Validator["Argument Validator"]
    
    Caller->>ProcessOf: process.Of(name, args...)
    ProcessOf->>Registry: Lookup process by name
    Registry->>ProcessOf: Return handler
    ProcessOf->>Handler: Create Process object
    Handler->>Validator: ValidateArgNums()
    Validator->>Handler: Validation result
    Handler->>Handler: Execute business logic
    Handler->>Caller: Return result
```

Sources: [cmd/run.go:133-142](), [sui/api/process.go:113-121]()

**Process Object Structure**

When a process executes, it receives a `*process.Process` object containing:

- **Args**: Positional arguments passed to the process
- **Sid**: Session ID for tracking user sessions
- **ID**: Process identifier name
- **NumOfArgs()**: Get argument count
- **ValidateArgNums(n)**: Validate minimum arguments
- **ArgsString(i, default)**: Extract string argument at index
- **ArgsInt(i, default)**: Extract integer argument at index
- **ArgsMap(i, default)**: Extract map argument at index

Sources: [sui/api/process.go:1113-1120](), [sui/api/process.go:78-111]()

### 1.3 Process Handler Implementation

**Standard Handler Pattern**

```mermaid
flowchart TB
    Entry["Handler Function"] --> Validate["ValidateArgNums(n)"]
    Validate --> Extract["Extract Arguments"]
    Extract --> GetResource["Lookup Resources"]
    GetResource --> Execute["Execute Logic"]
    Execute --> HandleError["Handle Errors"]
    HandleError --> Return["Return Result"]
    
    HandleError -->|"exception.New()"| ThrowException["Throw Exception"]
```

Sources: [sui/api/process.go:124-146](), [sui/api/process.go:474-491]()

Example handler implementation from SUI:

```go
func PageGet(process *process.Process) interface{} {
    process.ValidateArgNums(2)
    
    sui := get(process)
    templateID := process.ArgsString(1)
    
    tmpl, err := sui.GetTemplate(templateID)
    if err != nil {
        exception.New(err.Error(), 500).Throw()
    }
    
    tree, err := tmpl.Pages()
    if err != nil {
        exception.New(err.Error(), 500).Throw()
    }
    return tree
}
```

Sources: [sui/api/process.go:474-491]()

## 2. CLI Process Execution

The `yao run` command allows executing any registered process from the command line, useful for scripting, maintenance tasks, and testing.

### 2.1 Command Syntax

```bash
yao run <process.name> [args...]
```

**Argument Parsing Rules**

| Syntax | Interpretation | Example |
|--------|---------------|---------|
| Plain string | String argument | `yao run models.user.find "john"` |
| `::` prefix | JSON-parsed argument | `yao run models.user.find '::{\"name\":\"john\"}' ` |
| `\::` prefix | Literal `::` string | `yao run scripts.echo '\::hello'` |

Sources: [cmd/run.go:88-123]()

### 2.2 CLI Execution Flow

**Command Execution Diagram**

```mermaid
flowchart TB
    CLI["yao run command"] --> Boot["Boot()"]
    Boot --> LoadEngine["engine.Load()"]
    LoadEngine --> ParseArgs["Parse Arguments"]
    ParseArgs --> CreateProcess["process.NewWithContext()"]
    CreateProcess --> Exec["process.Exec()"]
    Exec --> OutputResult["Format & Output Result"]
    
    subgraph "Output Modes"
        Normal["Normal: Colored output"]
        Silent["Silent: JSON/plain text"]
    end
    
    OutputResult --> Normal
    OutputResult --> Silent
```

Sources: [cmd/run.go:30-183]()

The CLI runner automatically detects the application root by searching for `app.yao` files:

```mermaid
flowchart LR
    Start["Current Directory"] --> Check{"app.yao exists?"}
    Check -->|Yes| Found["Use Directory"]
    Check -->|No| Parent["Move to Parent"]
    Parent --> Check
    Parent --> Root{"Reached FS Root?"}
    Root -->|Yes| Error["Error: No app found"]
```

Sources: [cmd/run.go:190-232]()

### 2.3 Example CLI Usage

```bash
# Execute a model query
yao run models.user.find '::{\"name\":\"admin\"}' '::{"select":["id","name"]}'

# Run a SUI page build
yao run sui.build.page web default /index '::{"ssr":true}'

# Execute custom script process
yao run scripts.task.cleanup
```

Sources: [cmd/run.go:30-183]()

## 3. Built-in Process Groups

Yao provides several built-in process groups that are registered during engine initialization.

### 3.1 SUI Process Group

The SUI system registers extensive processes for page management, template operations, and editor functionality.

**SUI Process Categories**

| Category | Process Examples | Purpose |
|----------|-----------------|---------|
| Page Management | `sui.page.get`, `sui.page.save`, `sui.page.create`, `sui.page.remove` | CRUD operations on pages |
| Template Operations | `sui.template.get`, `sui.template.find`, `sui.template.asset` | Template queries and assets |
| Editor Functions | `sui.editor.render`, `sui.editor.source` | Editor UI rendering |
| Build System | `sui.build.all`, `sui.build.page` | Static site generation |
| Preview | `sui.preview.render` | Preview page rendering |

Sources: [sui/api/process.go:19-75]()

**SUI Process Registration Pattern**

```mermaid
flowchart LR
    init["init()"] --> RegisterGroup["process.RegisterGroup('sui', map)"]
    RegisterGroup --> Handlers["Handler Functions"]
    
    subgraph "Handler Map"
        Setting["setting: Setting"]
        Render["render: Render"]
        PageGet["page.get: PageGet"]
        PageSave["page.save: PageSave"]
    end
    
    Handlers --> Setting
    Handlers --> Render
    Handlers --> PageGet
    Handlers --> PageSave
```

Sources: [sui/api/process.go:19-75]()

### 3.2 Model Processes

Model processes are automatically generated for each data model defined in the application. They follow the pattern `models.<name>.<operation>`.

**Auto-generated Model Operations**

| Operation | Process | Description |
|-----------|---------|-------------|
| Find | `models.user.find` | Query single record by ID |
| Get | `models.user.get` | Query with conditions |
| Paginate | `models.user.paginate` | Paginated query |
| Create | `models.user.create` | Insert new record |
| Update | `models.user.update` | Update existing record |
| Save | `models.user.save` | Upsert operation |
| Delete | `models.user.delete` | Delete record |

Sources: [cmd/migrate.go:52-96]()

### 3.3 Custom Script Processes

JavaScript/TypeScript scripts can define processes that are registered with the `scripts.*` namespace.

```mermaid
flowchart TB
    ScriptFile["scripts/lib/utils.ts"] --> LoadScript["engine.Load() - Script phase"]
    LoadScript --> Register["Register as 'scripts.lib.utils'"]
    Register --> Invoke["Invoke via process.Of()"]
    
    subgraph "Script Export"
        ExportFunc["export function MyProcess()"]
        RegisterAs["Registered as 'scripts.lib.utils.MyProcess'"]
    end
    
    Register --> ExportFunc
    ExportFunc --> RegisterAs
```

Sources: [engine/load.go:172-178]()

## 5. Integration with Other Systems

The Process System and Data Import feature integrate with other Yao systems:

```mermaid
flowchart TB
    subgraph "Integration Points"
        Process["Process System"]
        Import["Data Import"]
        Model["Data Models"]
        FileSystem["File System"]
        UI["UI Widgets"]
    end
    
    Process <--> Import
    Import --> Model
    Import --> FileSystem
    Import --> UI
```

Sources: [importer/importer.go:403-466](), [importer/process.go:9-25]()

## Summary

The Process System provides a flexible mechanism for registering and executing named processes in the Yao application. The Data Import system leverages this to create a powerful data import capability that handles mapping, validation, and processing of external data sources, primarily Excel files. The system supports chunked processing for efficient handling of large datasets and provides a comprehensive API for controlling the import process.

---

# Page: SUI Framework

# SUI Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/bindata.go](data/bindata.go)
- [sui/api/api.go](sui/api/api.go)
- [sui/api/process.go](sui/api/process.go)
- [sui/api/process_test.go](sui/api/process_test.go)
- [sui/api/render.go](sui/api/render.go)
- [sui/api/request.go](sui/api/request.go)
- [sui/api/request_test.go](sui/api/request_test.go)
- [sui/api/sui_test.go](sui/api/sui_test.go)
- [sui/core/block.go](sui/core/block.go)
- [sui/core/build.go](sui/core/build.go)
- [sui/core/cache.go](sui/core/cache.go)
- [sui/core/compile.go](sui/core/compile.go)
- [sui/core/component.go](sui/core/component.go)
- [sui/core/context.go](sui/core/context.go)
- [sui/core/data.go](sui/core/data.go)
- [sui/core/editor.go](sui/core/editor.go)
- [sui/core/event.go](sui/core/event.go)
- [sui/core/injections.go](sui/core/injections.go)
- [sui/core/interfaces.go](sui/core/interfaces.go)
- [sui/core/jit.go](sui/core/jit.go)
- [sui/core/page.go](sui/core/page.go)
- [sui/core/page_test.go](sui/core/page_test.go)
- [sui/core/parser.go](sui/core/parser.go)
- [sui/core/parser_test.go](sui/core/parser_test.go)
- [sui/core/preview.go](sui/core/preview.go)
- [sui/core/request.go](sui/core/request.go)
- [sui/core/script.go](sui/core/script.go)
- [sui/core/sui.go](sui/core/sui.go)
- [sui/core/sui_test.go](sui/core/sui_test.go)
- [sui/core/token.go](sui/core/token.go)
- [sui/core/token_test.go](sui/core/token_test.go)
- [sui/core/translate.go](sui/core/translate.go)
- [sui/core/types.go](sui/core/types.go)
- [sui/core/utils.go](sui/core/utils.go)
- [sui/libsui/index.ts](sui/libsui/index.ts)
- [sui/libsui/utils.ts](sui/libsui/utils.ts)
- [sui/storages/azure/azure.go](sui/storages/azure/azure.go)
- [sui/storages/local/block.go](sui/storages/local/block.go)
- [sui/storages/local/block_test.go](sui/storages/local/block_test.go)
- [sui/storages/local/build.go](sui/storages/local/build.go)
- [sui/storages/local/build_test.go](sui/storages/local/build_test.go)
- [sui/storages/local/component.go](sui/storages/local/component.go)
- [sui/storages/local/component_test.go](sui/storages/local/component_test.go)
- [sui/storages/local/local.go](sui/storages/local/local.go)
- [sui/storages/local/local_test.go](sui/storages/local/local_test.go)
- [sui/storages/local/page.go](sui/storages/local/page.go)
- [sui/storages/local/page_render_test.go](sui/storages/local/page_render_test.go)
- [sui/storages/local/page_test.go](sui/storages/local/page_test.go)
- [sui/storages/local/template.go](sui/storages/local/template.go)
- [sui/storages/local/template_test.go](sui/storages/local/template_test.go)
- [sui/storages/local/types.go](sui/storages/local/types.go)

</details>



The SUI (Server UI) Framework is the most important subsystem in Yao for building and rendering web pages with server-side compilation. It provides a comprehensive system for creating, compiling, and serving web pages with component-based architecture, three-tier caching, data binding, event handling, localization, and Just-In-Time (JIT) component loading.

## Architecture Overview

The SUI Framework implements a sophisticated server-rendered architecture with three execution modes (production SSR, editor, preview) and a multi-layer caching strategy for optimal performance.

**SUI Request Flow and Architecture**

```mermaid
graph TB
    HTTPRequest["HTTP Request<br/>/render/route"] --> NewRequestContext["NewRequestContext()<br/>sui/api/request.go"]
    ProcessAPI["Process API<br/>sui.page.*, sui.template.*"] --> ProcessHandlers["Process Handlers<br/>sui/api/process.go"]
    
    NewRequestContext --> GetCache["GetCache(file)<br/>core.Cache lookup"]
    ProcessHandlers --> GetCache
    
    GetCache -->|"Cache Hit"| Guard["Guard(cache)<br/>Security Check"]
    GetCache -->|"Cache Miss"| MakeCache["MakeCache()<br/>Compile Page"]
    
    MakeCache --> ParseDocument["Parse Document<br/>goquery.Document"]
    ParseDocument --> ExtractConfig["Extract Config<br/>script[name=config]"]
    ExtractConfig --> LoadScript["LoadScript()<br/>Backend Script"]
    LoadScript --> SetCache["SetCache(file, cache)<br/>Store Cache"]
    SetCache --> Guard
    
    Guard --> DataCacheCheck{{"DataCache<br/>Check"}}
    DataCacheCheck -->|"Hit"| RenderWithData["Render with<br/>Cached Data"]
    DataCacheCheck -->|"Miss"| ExecData["ExecString(data)<br/>Execute Backend Script"]
    
    ExecData --> SetDataCache["SetData(key, data)<br/>Cache Data"]
    SetDataCache --> HTMLCacheCheck{{"HTML Cache<br/>Check"}}
    RenderWithData --> HTMLCacheCheck
    
    HTMLCacheCheck -->|"Hit"| ReturnHTML["Return Cached HTML"]
    HTMLCacheCheck -->|"Miss"| TemplateParser["TemplateParser.Render()<br/>sui/core/parser.go"]
    
    TemplateParser --> ParseNode["parseNode()<br/>Recursive Parsing"]
    ParseNode --> DataBinding["Data.Replace()<br/>Token Replacement"]
    ParseNode --> ComponentParsing["Parse Components<br/>Static & JIT"]
    
    ComponentParsing --> SetHTMLCache["SetHTML(key, html)<br/>Cache HTML"]
    SetHTMLCache --> ReturnHTML
    
    ReturnHTML --> Client["Client Browser"]
    
    style GetCache fill:#e8f5e9
    style Guard fill:#fff3e0
    style TemplateParser fill:#e1f5ff
```

**Three-Tier Cache Architecture**

| Cache Level | Key Format | Purpose | TTL Source |
|-------------|-----------|---------|------------|
| **Page Cache** | `file` path | Stores compiled page structure, config, scripts | Persistent |
| **Data Cache** | `data:{requestHash}` | Caches backend script execution results | `PageConfig.DataCache` |
| **HTML Cache** | `page:{requestHash}:{dataHash}` | Caches final rendered HTML | `PageConfig.Cache` |

Sources: [sui/api/request.go:30-195](), [sui/core/parser.go:102-200](), [data/bindata.go:1-2991]()

## Core Data Structures

### Page Structure

The `Page` struct represents a complete SUI page with all its associated code and configuration.

```mermaid
classDiagram
    class Page {
        +Route string
        +Name string
        +CacheStore string
        +TemplateID string
        +SuiID string
        +Config *PageConfig
        +Path string
        +Root string
        +Codes SourceCodes
        +Script *Script
        +Document []byte
        +GlobalData []byte
        +namespace string
        +transCtx *TranslateContext
        +Build(ctx, option) (doc, warnings, error)
        +Compile(ctx, option) (html, config, warnings, error)
        +BuildAsComponent(sel, ctx, option) (source, error)
    }
    
    class SourceCodes {
        +HTML Source
        +CSS Source
        +JS Source
        +TS Source
        +LESS Source
        +DATA Source
        +CONF Source
    }
    
    class Source {
        +File string
        +Code string
    }
    
    class PageConfig {
        +Title string
        +Guard string
        +CacheStore string
        +Cache int
        +DataCache int
        +Root string
        +Mock *PageMock
        +API *PageAPI
        +SEO *PageSEO
    }
    
    class Script {
        +File string
        +Constants map~string~any
        +Helpers map~string~any
        +BeforeRender(request, props) (Data, error)
        +ExecString(code) (any, error)
    }
    
    Page *-- SourceCodes
    Page *-- PageConfig
    Page *-- Script
    SourceCodes *-- Source
```

**File Organization**

A typical page consists of multiple files in the storage system:

- `{route}.sui` or `{route}.html` - Main HTML template
- `{route}.css` or `{route}.less` - Styles
- `{route}.js` or `{route}.ts` - Client-side script
- `{route}.json` - Data configuration
- `{route}.backend.js` or `{route}.backend.ts` - Server-side script
- `{route}.cfg` - Page configuration

Sources: [sui/core/types.go:30-50](), [sui/core/page.go:1-149](), [sui/storages/local/page.go:15-140]()

## Build System and Compilation Pipeline

The build system transforms page source files into optimized, renderable HTML with compiled scripts, styles, and components. The process is executed through `Page.Build()` and `Page.Compile()`.

**Build Pipeline Flow**

```mermaid
flowchart TD
    PageBuild["Page.Build(ctx, option)<br/>sui/core/build.go:21"] --> BuildHTML["BuildHTML(option)<br/>Load & parse HTML"]
    
    BuildHTML --> NewDocument["NewDocumentString(source)<br/>goquery.Document"]
    NewDocument --> ParseImports["parseImports(doc)<br/>Handle <import> tags"]
    ParseImports --> ParseDynamics["parseDynamics(ctx, doc)<br/>Extract <dynamic> routes"]
    
    ParseDynamics --> BindEvent["BindEvent(ctx, doc, '__page')<br/>sui/core/event.go:12"]
    BindEvent --> BuildComponents["buildComponents(doc, ctx, option)<br/>Recursive component processing"]
    
    BuildComponents --> ComponentLoop["For each [is] element"]
    ComponentLoop --> IsJIT{"s:jit='true'?"}
    
    IsJIT -->|Yes| MarkJIT["Mark as JIT<br/>Add to ctx.jitComponents"]
    IsJIT -->|No| LoadComponent["ipage.Load()<br/>Component page load"]
    
    LoadComponent --> BuildAsComponent["BuildAsComponent(sel, ctx, option)<br/>sui/core/build.go:140"]
    BuildAsComponent --> ComponentNS["Generate namespace<br/>Namespace(name, seq, minify)"]
    ComponentNS --> ComponentBuild["component.Build(ctx, option)<br/>Recursive build"]
    
    ComponentBuild --> PassProps["parseProps(sel, first)<br/>Pass component props"]
    PassProps --> CopySlots["copySlots(sel, first)<br/>Inject named slots"]
    CopySlots --> ReplaceProps["replaceProps(first)<br/>Replace prop tokens"]
    
    MarkJIT --> BuildScripts["BuildScripts(ctx, option)<br/>Compile scripts"]
    ReplaceProps --> BuildScripts
    
    BuildScripts --> CompileTS["CompileTS(source, minify)<br/>TypeScript → JavaScript"]
    CompileTS --> BuildStyles["BuildStyles(ctx, option)<br/>Compile styles"]
    
    BuildStyles --> CompileCSS["CompileCSS(source, minify)<br/>CSS optimization"]
    CompileCSS --> TranslateDoc["TranslateDocument(doc)<br/>Add translation marks"]
    
    TranslateDoc --> AppendScripts["Append scripts to ctx"]
    AppendScripts --> AppendStyles["Append styles to ctx"]
    AppendStyles --> ReturnDoc["Return doc, warnings"]
    
    ReturnDoc --> Compile["Compile(ctx, option)<br/>sui/core/compile.go:23"]
    Compile --> InjectScripts["Inject ScriptNode to head/body"]
    InjectScripts --> InjectStyles["Inject StyleNode to head/body"]
    InjectStyles --> InjectData["Inject data/config/imports<br/>as <script name='...' type='json'>"]
    InjectData --> GenerateHTML["doc.Html()<br/>Final HTML output"]
```

**Script and Style Compilation**

| Source Type | Compilation Function | Output | Minification |
|-------------|---------------------|--------|--------------|
| TypeScript | `CompileTS(source, minify)` | ES2015 JavaScript | esbuild with `MinifyWhitespace`, `MinifyIdentifiers`, `MinifySyntax` |
| JavaScript | `CompileJS(source, minify)` | ES2015 JavaScript | esbuild |
| CSS/LESS | `CompileCSS(source, minify)` | Optimized CSS | Custom minifier |

**Component Namespace and Initialization**

Each component receives a unique namespace during build:
```
namespace = "s_" + hash(route + sequence) + "_" + componentName
componentName = ComponentName(route, minify)  // e.g., "comp_index_card"
```

The component script is wrapped:
```javascript
function comp_index_card(component) {
  this.root = component;
  this.store = new __sui_store(this.root);
  this.state = new __sui_state(this);
  this.props = new __sui_props(this.root);
  // ... user code ...
}
```

Sources: [sui/core/build.go:20-880](), [sui/core/compile.go:1-273](), [sui/core/injections.go:119-164](), [sui/storages/local/build.go:21-293]()

## Template System and Data Binding

### Template Structure

Templates in SUI organize pages, blocks, components, and assets into a cohesive system.

```mermaid
graph TB
    Template["Template<br/>Version, ID, Name"] --> Pages["Pages<br/>*.sui, *.html"]
    Template --> Blocks["Blocks<br/>__blocks/*"]
    Template --> Components["Components<br/>__components/*"]
    Template --> Assets["Assets<br/>__assets/*"]
    Template --> Locales["Locales<br/>__locales/{lang}/*.yml"]
    Template --> Document["Document<br/>__document.html"]
    Template --> GlobalData["Global Data<br/>__data.json"]
    Template --> BuildScript["Build Script<br/>__build.backend.ts"]
    Template --> GlobalScript["Global Script<br/>__global.backend.ts"]
    
    Pages --> PageFiles["index.sui<br/>index.css<br/>index.ts<br/>index.json<br/>index.backend.ts"]
    
    Blocks --> BlockFiles["hero.block<br/>footer.block"]
    
    Components --> CompFiles["card.component<br/>button.component"]
```

**Template Configuration**

| Property | Type | Description |
|----------|------|-------------|
| `ID` | string | Unique identifier for the template |
| `Name` | string | Human-readable name |
| `Version` | int | Yao Builder version compatibility |
| `Themes` | []SelectOption | Available theme options |
| `Locales` | []SelectOption | Supported locales |
| `Document` | []byte | Default HTML wrapper (with `{{ __page }}` placeholder) |
| `GlobalData` | []byte | Template-wide data accessible to all pages |
| `BuildScript` | *Script | Pre/post build hook scripts |
| `GlobalScript` | *Script | Runtime global script available to all pages |

**Default Document Structure**

The template document provides the HTML wrapper for all pages:

```html
<!DOCTYPE html>
<html locale="{{ $locale ?? 'en-us' }}" class="{{ $theme }}">
  <head>
    <meta charset="UTF-8" />
    <title>{{ $global.title ?? 'Untitled' }}</title>
    <!-- ... meta tags ... -->
  </head>
  <body>
    {{ __page }}
  </body>
</html>
```

The `{{ __page }}` token is replaced with the page content during build.

### Data Binding Engine

SUI implements a powerful expression-based data binding system using the `expr` library for evaluating expressions.

**Data Binding Syntax**

| Syntax | Purpose | Example |
|--------|---------|---------|
| `{{ expression }}` | Text interpolation | `{{ user.name }}` |
| `prop:attr="{{ expr }}"` | Component prop binding | `prop:title="{{ page.title }}"` |
| `s:if="{{ expr }}"` | Conditional rendering | `s:if="{{ user.isAdmin }}"` |
| `s:for="{{ expr }}"` | List rendering | `s:for="{{ items }}"` |
| `s:bind="{{ expr }}"` | Two-way binding | `s:bind="{{ form.email }}"` |

**Data.Replace() Token Processing**

```mermaid
flowchart TD
    Input["Input: 'Hello {{ user.name }}'"] --> FindTokens["dataTokens.FindAllStringSubmatch()<br/>Extract {{ ... }} tokens"]
    FindTokens --> Loop["For each token"]
    
    Loop --> ParseExpr["data.New(stmt)<br/>Parse expression with expr library"]
    ParseExpr --> CompileExpr["expr.Compile(stmt, options)<br/>Build AST"]
    CompileExpr --> RunExpr["expr.Run(program, data)<br/>Execute with data context"]
    
    RunExpr --> CheckType{"Is JSON type?"}
    CheckType -->|Yes| SerializeJSON["jsoniter.MarshalToString(val)"]
    CheckType -->|No| FormatString["fmt.Sprintf('%v', val)"]
    
    SerializeJSON --> ReplaceToken["strings.ReplaceAll(input, token, value)"]
    FormatString --> ReplaceToken
    
    ReplaceToken --> NextToken{"More tokens?"}
    NextToken -->|Yes| Loop
    NextToken -->|No| Output["Output: 'Hello John'"]
```

**Built-in Functions**

The data binding engine provides helper functions accessible in expressions:

| Function | Purpose | Example |
|----------|---------|---------|
| `P_("process.name", args...)` | Call Yao process | `{{ P_("models.user.Find", userId) }}` |
| `True()` | Always returns true | `{{ True() }}` |
| `False()` | Always returns false | `{{ False() }}` |
| `Empty()` | Returns empty string | `{{ Empty() }}` |

Sources: [sui/core/types.go:175-190](), [sui/core/data.go:1-385](), [sui/core/parser.go:102-880]()

## Component System

### Component Types

SUI supports three types of components with different lifecycles and use cases:

**Component Type Comparison**

| Type | Definition | Build Time | Runtime | Use Case |
|------|-----------|------------|---------|----------|
| **Static** | `<div is="/components/card">` | Compiled into page | No loading | Known at build time |
| **Import** | `<import s:as="MyCard" s:from="/components/card">` | Pre-compiled | Reusable reference | Multiple uses of same component |
| **JIT** | `<div is="{{ dynamicComponent }}" s:jit="true">` | On-demand | Loaded dynamically | Variable/conditional components |

**Static Component Flow**

```mermaid
sequenceDiagram
    participant Build as Build Process
    participant Page as Page HTML
    participant Comp as Component Page
    participant Output as Final HTML
    
    Build->>Page: Find elements with [is] attribute
    Page->>Build: <div is="/components/card">
    Build->>Comp: tmpl.Page("/components/card")
    Comp->>Comp: Load() sources
    Comp->>Build: BuildAsComponent(sel, ctx, option)
    Build->>Build: parseProps(sel, first)<br/>Copy attributes to component
    Build->>Build: copySlots(sel, first)<br/>Inject slot content
    Build->>Build: replaceProps(first)<br/>Replace {{% prop %}} tokens
    Build->>Output: Replace <div is> with component HTML
```

**Import Component Flow**

```mermaid
flowchart TD
    ImportTag["<import s:as='Card' s:from='/components/card'><br/><slot name='header'>...</slot><br/></import>"] --> ParseImports["parseImports(doc)<br/>sui/core/build.go:298"]
    
    ParseImports --> CreateMapping["mapping['Card'] = {<br/>is: '/components/card',<br/>selection: clone,<br/>slots: {'header': ...}<br/>}"]
    
    CreateMapping --> FindUsage["Find all <Card> elements in doc"]
    FindUsage --> ApplyImport["For each <Card>"]
    
    ApplyImport --> SetIs["Set is='/components/card'"]
    SetIs --> CopyAttrs["Copy import default attributes"]
    CopyAttrs --> MergeSlots["Merge slot content"]
    MergeSlots --> ProcessAsStatic["Process as static component"]
```

**JIT Component Caching**

JIT components are compiled once and cached in `core.Components` map:

```mermaid
flowchart LR
    Request["Page references<br/>{{ componentRoute }}"] --> IsJIT["Element marked<br/>s:jit='true'"]
    IsJIT --> AddToCtx["ctx.addJitComponent(route)<br/>sui/core/context.go:38"]
    
    AddToCtx --> BuildAll["Build All Pages"]
    BuildAll --> GlobRoutes["GlobRoutes(jitComponents)<br/>Find matching pages"]
    GlobRoutes --> BuildAsComp["BuildAsComponent(ctx, option)<br/>Compile to .sui.lib file"]
    
    BuildAsComp --> StoreLib["Write to public/{route}.sui.lib"]
    
    Request2["Runtime request"] --> LoadLib["Load {route}.sui.lib"]
    LoadLib --> ParseLib["Parse embedded JSON:<br/>scripts, styles, option, imports"]
    ParseLib --> JitComponent["new JitComponent(route, html,<br/>scripts, styles, imports)"]
    JitComponent --> CacheComp["Components[route] = comp"]
```

Sources: [sui/core/build.go:140-664](), [sui/core/jit.go:16-493](), [sui/core/build.go:276-385]()

## Template Parser and Runtime Rendering

### Parser Architecture

The `TemplateParser` handles runtime rendering of compiled pages with data binding and control flow.

**Parser Flow**

```mermaid
flowchart TD
    Render["TemplateParser.Render(html)<br/>sui/core/parser.go:121"] --> ParseDoc["NewDocumentString(html)<br/>Create goquery.Document"]
    
    ParseDoc --> SetLocale["Set parser.locale<br/>From option.Locale"]
    SetLocale --> RenderSelection["RenderSelection(doc.Selection)<br/>Recursive node processing"]
    
    RenderSelection --> ParseNode["parseNode(node)<br/>sui/core/parser.go:232"]
    
    ParseNode --> CheckType{"node.Type?"}
    CheckType -->|ElementNode| ParseElement["parseElementNode(sel)"]
    CheckType -->|TextNode| ParseText["parseTextNode(node)"]
    
    ParseElement --> TransElement["transElementNode(sel)<br/>Translate attributes"]
    TransElement --> CheckFor{"Has s:for?"}
    
    CheckFor -->|Yes| ForStatement["forStatementNode(sel)<br/>Loop rendering"]
    CheckFor -->|No| CheckIf{"Has s:if?"}
    
    ForStatement --> ForExec["data.Exec(forAttr)<br/>Evaluate loop expression"]
    ForExec --> ForLoop["For each item:<br/>Clone node, set itemVar, indexVar"]
    ForLoop --> ForParse["parseNode(cloned)<br/>Recursive parse"]
    ForParse --> ReplaceNode["parser.replace[sel] = itemNodes"]
    
    CheckIf -->|Yes| IfStatement["ifStatementNode(sel)"]
    CheckIf -->|No| CheckSet{"Has s:set or <set>?"}
    
    IfStatement --> IfExec["data.Exec(ifAttr)"]
    IfExec --> CheckResult{"Result?"}
    CheckResult -->|true| ShowNode["parser.show(sel)"]
    CheckResult -->|false| CheckElif["Check s:elif nodes"]
    CheckElif --> CheckElse["Check s:else node"]
    
    CheckSet -->|Yes| SetStatement["setStatementNode(sel)<br/>data[name] = value"]
    CheckSet -->|No| CheckComponent{"IsElementComponent?"}
    
    CheckComponent -->|Yes| ParseComponent["parseElementComponent(sel)"]
    CheckComponent -->|No| CheckJIT{"IsJitComponent?"}
    
    ParseComponent --> LoadComp["Load component .sui.lib"]
    LoadComp --> GetJIT["getJitComponent(sel)"]
    GetJIT --> NewCompSel["newJitComponentSel(sel, comp)"]
    NewCompSel --> RecurseComp["parseElementComponent(compSel)"]
    
    CheckJIT -->|Yes| ParseJIT["parseJitComponent(sel)"]
    CheckJIT -->|No| ParseAttrs["parseElementAttrs(sel)"]
    
    ParseAttrs --> ReplaceAttrs["data.Replace(attr.Val)<br/>Replace {{ }} in attributes"]
    
    ParseText --> TransText["transTextNode(node)<br/>Translate text"]
    TransText --> ReplaceText["data.Replace(node.Data)<br/>Replace {{ }} in text"]
    
    ReplaceNode --> AppendScripts["Append scripts/styles to head/body"]
    AppendScripts --> FinalHTML["doc.Html()<br/>Return rendered HTML"]
```

**Control Flow Directives**

| Directive | Attribute | Description | Example |
|-----------|-----------|-------------|---------|
| **Loop** | `s:for="{{ expr }}"` | Iterates over array/map | `s:for="{{ users }}" s:for-item="user" s:for-index="i"` |
| **Conditional** | `s:if="{{ expr }}"` | Shows element if true | `s:if="{{ user.isAdmin }}"` |
| **Else If** | `s:elif="{{ expr }}"` | Alternative condition | `s:elif="{{ user.isModerator }}"` |
| **Else** | `s:else` | Default case | `s:else` |
| **Set** | `s:set name="var" value="{{ expr }}"` | Define variable | `<set name="userName" value="{{ user.name }}">` |

Sources: [sui/core/parser.go:18-1149](), [sui/core/data.go:82-222]()

## Event Handling System

### Event Binding Process

SUI supports declarative event handling with automatic data binding and context management.

**Event Processing Flow**

```mermaid
flowchart TD
    Template["<button s:on-click='handleClick'<br/>data:userId='{{user.id}}'>"] --> BindEvent["BindEvent(ctx, doc, component)<br/>sui/core/event.go:12"]
    
    BindEvent --> FindEvents["Find all [s:on-*] attributes"]
    FindEvents --> ParseEvent["For each event attribute"]
    
    ParseEvent --> ExtractInfo["eventName = 'click'<br/>handler = 'handleClick'<br/>eventID = hash(component + seq)"]
    
    ExtractInfo --> CollectData["Collect data: and json: attrs<br/>dataKeys = ['userId']<br/>jsonKeys = []"]
    
    CollectData --> IsPageEvent{"component == '__page'?"}
    
    IsPageEvent -->|Yes| PageEventScript["pageEventInjectScript(eventID, eventName,<br/>dataKeys, jsonKeys, handler)<br/>sui/core/injections.go:193"]
    IsPageEvent -->|No| CompEventScript["compEventInjectScript(eventID, eventName,<br/>component, dataKeys, jsonKeys, handler)<br/>sui/core/injections.go:197"]
    
    PageEventScript --> AddToCtx["ctx.scripts.append(ScriptNode)"]
    CompEventScript --> AddToCtx
    
    AddToCtx --> SetAttrs["Set element attributes:<br/>s:event='eventID'<br/>data:userId='123'"]
```

**Event Script Generation**

For page-level events:
```javascript
if (document.querySelector("[s\\:event=evt_123]")) {
  let elms = document.querySelectorAll("[s\\:event=evt_123]");
  elms.forEach(function (element) {
    element.addEventListener("click", function (event) {
      const dataKeys = ["userId"];
      const jsonKeys = [];
      const root = document.body;
      __sui_event_handler(event, dataKeys, jsonKeys, element, root, window.handleClick);
    });
  });
}
```

For component events:
```javascript
if (document.querySelector("[s\\:event=evt_456]")) {
  let elms = document.querySelectorAll("[s\\:event=evt_456]");
  elms.forEach(function (element) {
    element.addEventListener("click", function (event) {
      const dataKeys = ["userId"];
      const jsonKeys = [];
      const root = __sui_component_root(element, "comp_card");
      handler = new comp_card(root).handleClick;
      __sui_event_handler(event, dataKeys, jsonKeys, element, root, handler);
    });
  });
}
```

**Event Handler Execution**

The `__sui_event_handler` function in libsui:
1. Extracts data attributes from element
2. Parses JSON attributes if present
3. Creates event context object
4. Calls handler with (event, data, context)
5. Updates bound data if handler modifies values

Sources: [sui/core/event.go:12-172](), [sui/core/injections.go:90-203](), [sui/libsui/index.ts:64-120]()

## Page Rendering and Request Handling

### Request Context and Caching

The rendering process implements a sophisticated three-tier caching strategy for optimal performance.

**Request Processing Pipeline**

```mermaid
flowchart TD
    HTTPReq["HTTP POST /render/route<br/>gin.Context"] --> NewReqCtx["NewRequestContext(c)<br/>sui/api/request.go:30"]
    
    NewReqCtx --> ParserPath["parserPath(c)<br/>Extract file path, params"]
    ParserPath --> Payload["payload(c)<br/>Parse request body"]
    Payload --> CreateReq["Create Request struct<br/>Method, Query, Body, Headers, URL"]
    
    CreateReq --> RenderMethod["Request.Render()<br/>sui/api/request.go:86"]
    
    RenderMethod --> CacheCheck["GetCache(r.File)<br/>Check compiled page cache"]
    
    CacheCheck -->|"Not Found"| MakeCache["r.MakeCache()<br/>sui/api/request.go:198"]
    
    MakeCache --> ReadFile["application.App.Read(r.File)<br/>Read .sui file"]
    ReadFile --> ParseHTML["core.NewDocument(content)<br/>Parse HTML"]
    ParseHTML --> ExtractScripts["Extract <script> tags:<br/>name='config', 'data', 'global', 'imports'"]
    ExtractScripts --> LoadBackend["core.LoadScript(r.File)<br/>Load .backend.ts/js"]
    LoadBackend --> CreateCache["cache = &core.Cache{<br/>HTML, Data, Global, Guard,<br/>CacheTime, DataCacheTime, Script}"]
    CreateCache --> SaveCache["core.SetCache(r.File, cache)"]
    
    SaveCache --> GuardCheck["r.Guard(cache)<br/>sui/api/request.go:304"]
    CacheCheck -->|Found| GuardCheck
    
    GuardCheck --> CheckGuard{"cache.Guard != ''?"}
    CheckGuard -->|Yes| RunGuard["Execute guard function<br/>Guards[guard](r)"]
    CheckGuard -->|No| RequestHash["r.Hash()<br/>Hash of query+params+body"]
    RunGuard -->|Authorized| RequestHash
    RunGuard -->|Denied| ReturnError["Return 403/302"]
    
    RequestHash --> DataCacheKey["dataCacheKey = 'data:' + requestHash"]
    DataCacheKey --> DataCacheCheck{"DataCacheTime > 0?"}
    
    DataCacheCheck -->|Yes| GetDataCache["cache.GetData(dataCacheKey)"]
    GetDataCache -->|Hit| ExtractTheme["Extract $locale, $theme from data"]
    GetDataCache -->|Miss| ExecDataScript["r.Request.NewData()<br/>r.Request.ExecStringMerge(data, c.Data)"]
    DataCacheCheck -->|No| ExecDataScript
    
    ExecDataScript --> ExecGlobal["r.Request.ExecString(c.Global)<br/>data['$global'] = result"]
    ExecGlobal --> SaveDataCache["cache.SetData(dataCacheKey, data)"]
    
    SaveDataCache --> HTMLCacheKey["key = 'page:' + requestHash + ':' + data.Hash()"]
    ExtractTheme --> HTMLCacheKey
    
    HTMLCacheKey --> HTMLCacheCheck{"CacheTime > 0?"}
    HTMLCacheCheck -->|Yes| GetHTMLCache["cache.GetHTML(key)"]
    GetHTMLCache -->|Hit| ReturnHTML["Return cached HTML"]
    
    GetHTMLCache -->|Miss| RenderPage["core.NewTemplateParser(data, option)<br/>parser.Render(c.HTML)"]
    HTMLCacheCheck -->|No| RenderPage
    
    RenderPage --> SaveHTMLCache["cache.SetHTML(key, html)"]
    SaveHTMLCache --> ReturnHTML
```

**Cache Structure**

```mermaid
classDiagram
    class Cache {
        +HTML string
        +Data string
        +Global string
        +Config string
        +Guard string
        +GuardRedirect string
        +CacheStore string
        +Root string
        +CacheTime time.Duration
        +DataCacheTime time.Duration
        +Script *Script
        +Imports map~string~string
        +GetData(key) (Data, bool)
        +SetData(key, data, ttl)
        +GetHTML(key) (string, bool)
        +SetHTML(key, html, ttl)
    }
    
    class Request {
        +File string
        +Sid string
        +Method string
        +Query url.Values
        +Body interface{}
        +Payload map~string~interface{}
        +Params map~string~string
        +Headers url.Values
        +URL ReqeustURL
        +Theme any
        +Locale any
        +Script *Script
        +Render() (string, int, error)
        +MakeCache() (*Cache, int, error)
        +Guard(cache) (int, error)
        +Hash() string
    }
    
    Request --> Cache : uses
```

**Guard System**

Guards control access to pages. Configuration format:
- `"guard": "cookie-jwt"` - Checks authentication, returns 403 if unauthorized
- `"guard": "cookie-jwt:/login"` - Redirects to /login if unauthorized

Built-in guards are registered in `api.Guards` map.

Sources: [sui/api/request.go:20-442](), [sui/core/types.go:11-21](), [sui/api/guards.go:1-100]()

## API and Storage Layer

### Process API

SUI exposes functionality through Yao's process system, enabling programmatic access from scripts and flows.

**Core Process Handlers**

| Process Name | Handler Function | Purpose |
|-------------|------------------|---------|
| `sui.setting` | `Setting()` | Get SUI configuration |
| `sui.template.get` | `TemplateGet()` | List all templates |
| `sui.template.find` | `TemplateFind()` | Get specific template |
| `sui.template.asset` | `TemplateAsset()` | Retrieve template asset |
| `sui.template.assetupload` | `TemplateAssetUpload()` | Upload asset to template |
| `sui.page.tree` | `PageTree()` | Get page hierarchy |
| `sui.page.get` | `PageGet()` | Get page configuration |
| `sui.page.save` | `PageSave()` | Save page changes |
| `sui.page.create` | `PageCreate()` | Create new page |
| `sui.editor.render` | `EditorRender()` | Render page in editor mode |
| `sui.preview.render` | `PreviewRender()` | Render page in preview mode |
| `sui.build.all` | `BuildAll()` | Build all pages in template |
| `sui.build.page` | `BuildPage()` | Build specific page |
| `sui.media.search` | `MediaSearch()` | Search media assets |

**Render and Run Endpoints**

The SUI API provides two critical HTTP endpoints:

```
POST /render/*route  → sui.Render() → Request.Render() → HTML response
POST /run/*route     → sui.Run() → Execute backend script API method
```

The `/run` endpoint enables calling page backend scripts with the `Api` object:
```typescript
// In page.backend.ts
const Api = {
  getData: function(id: number) {
    return Process("models.user.Find", id, {});
  }
}
```

Called via: `POST /run/mypage/getData` with payload `{"id": 123}`

### Storage Abstraction

SUI implements a storage abstraction layer supporting multiple backends.

**Storage Interface**

```mermaid
classDiagram
    class ITemplate {
        <<interface>>
        +Pages() ([]IPage, error)
        +Page(route) (IPage, error)
        +PageExist(route) bool
        +Blocks() ([]IBlock, error)
        +Components() ([]IComponent, error)
        +Asset(file, width, height) (*Asset, error)
        +Build(option) ([]string, error)
        +SyncAssets(option) error
    }
    
    class LocalTemplate {
        +ID string
        +Root string
        +local *Local
        +Pages() ([]IPage, error)
        +Build(option) ([]string, error)
    }
    
    class AzureTemplate {
        +ID string
        +Container string
        +azure *Azure
        +Pages() ([]IPage, error)
        +Build(option) ([]string, error)
    }
    
    ITemplate <|.. LocalTemplate : implements
    ITemplate <|.. AzureTemplate : implements
```

**Local Storage (Filesystem)**

The local storage driver (`storages/local`) manages templates and pages on the filesystem:

| Directory | Purpose | Example |
|-----------|---------|---------|
| `{root}/` | Template root | `data/templates/default/` |
| `{root}/__assets/` | Static assets | `css/`, `js/`, `images/` |
| `{root}/__blocks/` | Block components | `hero.block`, `footer.block` |
| `{root}/__components/` | Shared components | `button.component`, `card.component` |
| `{root}/__locales/` | Translation files | `en-us/*.yml`, `zh-cn/*.yml` |
| `{root}/*.sui` | Page files | `index.sui`, `about.sui` |

**Azure Storage (Cloud)**

The Azure storage driver (`storages/azure`) stores templates in Azure Blob Storage with similar structure.

### Asset Management

**Embedded Assets (go-bindata)**

Critical assets are embedded directly into the binary using go-bindata:

```go
// data/bindata.go (generated)
func Asset(name string) ([]byte, error)
func AssetDir(name string) ([]string, error)
func AssetInfo(name string) (os.FileInfo, error)
```

Embedded assets include:
- CUI frontend builds (`data/cui/v1.0/`)
- Default application template (`data/init/`)
- LibSUI library sources (`data/libsui/*.ts`)
- Default templates and locales (`data/yao/`)

**Public Root and Asset Deployment**

During build, assets are synced to the public directory:
```
{template_root}/__assets/*  →  public/{publicRoot}/assets/*
```

The `publicRoot` can be dynamic based on request context (e.g., multi-tenant SID).

Sources: [sui/api/process.go:19-1007](), [sui/api/api.go:1-348](), [sui/storages/local/local.go:12-138](), [sui/core/interfaces.go:1-131](), [data/bindata.go:1-2991]()

## Translation System

### Translation Architecture

SUI implements a dual-layer translation system operating at build time and runtime.

**Build-Time Translation Marking**

```mermaid
flowchart TD
    PageBuild["Page.Build()"] --> TranslateDoc["TranslateDocument(doc)<br/>sui/core/translate.go:16"]
    
    TranslateDoc --> FindText["Find all text nodes<br/>Non-empty, non-whitespace"]
    FindText --> CheckText{"Contains '::'?"}
    
    CheckText -->|Yes| ExtractKeys["Extract '::key' patterns<br/>transStmtReSingle, transStmtReDouble"]
    CheckText -->|No| NextNode["Process next node"]
    
    ExtractKeys --> AddTransNode["parent.Attr['s:trans-node'] = uniqueKey"]
    AddTransNode --> AddTransText["parent.Attr['s:trans-text'] = 'key1,key2'"]
    AddTransText --> RecordTrans["page.transCtx.translations.append({<br/>Key: uniqueKey,<br/>Message: extractedText,<br/>Type: 'text'<br/>})"]
    
    RecordTrans --> ProcessAttrs["Process element attributes"]
    ProcessAttrs --> FindAttrText["Find {{ '::key' }} in attributes"]
    FindAttrText --> AddTransAttr["elem.Attr['s:trans-attr-attrname'] = 'key'"]
    AddTransAttr --> TranslateScripts["translateScript(source)<br/>Find __m('message') calls"]
    
    TranslateScripts --> AddScriptAttr["script.Attr['s:trans-script'] = 'key1,key2'"]
    AddScriptAttr --> SaveLocale["Write locale files<br/>writeLocaleFiles(ctx, data)"]
```

**Runtime Translation Replacement**

```mermaid
flowchart TD
    Render["TemplateParser.Render()"] --> SetLocale["parser.locale = Locale<br/>Load from YAML"]
    SetLocale --> ParseNodes["parseNode() traversal"]
    
    ParseNodes --> TransText["transTextNode(node)<br/>sui/core/parser.go:387"]
    TransText --> CheckTransNode{"Has 's:trans-node'?"}
    
    CheckTransNode -->|Yes| LookupNode["locale.Keys[key]<br/>or locale.Messages[message]"]
    LookupNode --> ReplaceNode["Replace text with translated"]
    
    CheckTransNode -->|No| CheckTransText{"Has 's:trans-text'?"}
    CheckTransText -->|Yes| ParseKeys["Split 's:trans-text' by ','"]
    ParseKeys --> MatchTokens["Match '::key' in text<br/>transStmtReSingle/Double"]
    MatchTokens --> LookupKeys["For each key:<br/>locale.Keys[key] or locale.Messages[msg]"]
    LookupKeys --> ReplaceTokens["Replace '::key' with translation"]
    
    CheckTransText -->|No| TransAttrs["transElementNode(sel)<br/>sui/core/parser.go:414"]
    TransAttrs --> ProcessTransAttrs["For 's:trans-attr-*' attributes"]
    ProcessTransAttrs --> ReplaceAttrText["Replace '::key' in attribute value"]
```

**Locale File Structure**

```yaml
# __locales/en-us/index.yml
name: "English (US)"
keys:
  # Unique translation keys
  "trans_page_1_text_1": "Welcome to our site"
  "trans_page_1_text_2": "Learn more"
messages:
  # Direct message translations
  "欢迎": "Welcome"
  "了解更多": "Learn more"
script_messages:
  # JavaScript string translations
  "确认删除": "Confirm deletion"
formatter: "en-US"
direction: "ltr"
timezone: "America/New_York"
```

**Translation Syntax**

| Context | Syntax | Example | Replacement |
|---------|--------|---------|-------------|
| HTML Text | `::message` | `<p>{{'::'Welcome'}}</p>` | `<p s:trans-text="...">Welcome</p>` |
| Attributes | `::message` | `<img alt="{{'::'Logo'}}">` | `<img alt="Logo" s:trans-attr-alt="...">` |
| JavaScript | `__m("message")` | `alert(__m("Hello"))` | Client-side lookup in `__sui_locale` |

**Escape Syntax**

To prevent translation of a message, use triple colons:
```html
{{ ':::message' }}  →  ::message (not translated)
```

Sources: [sui/core/translate.go:1-328](), [sui/core/parser.go:387-522](), [sui/storages/local/build.go:294-378]()

## Client-Side Library (LibSUI)

### LibSUI Runtime

The LibSUI library (`data/libsui/*.ts`) provides the client-side runtime for SUI pages, handling component lifecycle, data binding, and event management.

**LibSUI Core Classes**

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `__sui_store` | Component data storage | `Get(key)`, `Set(key, value)`, `Del(key)`, `All()` |
| `__sui_state` | State management with watchers | `Set(key, value, target)`, `handlers` map |
| `__sui_props` | Component props access | `Get(key)`, `All()` |
| `__sui_component` | Component wrapper | `emit(name, data)`, `on(name, handler)` |
| `__Query` | jQuery-like DOM manipulation | `find(selector)`, `on(event, handler)`, `html()`, `addClass()` |
| `__Render` | Dynamic component rendering | `Exec(name, data)` for JIT components |

**Component Lifecycle**

```mermaid
sequenceDiagram
    participant DOM as Document
    participant LibSUI as LibSUI Runtime
    participant Comp as Component Instance
    participant Handler as Component Methods
    
    DOM->>LibSUI: DOMContentLoaded event
    LibSUI->>LibSUI: Find all [s:ready] elements
    LibSUI->>Comp: new window[componentName](element)
    
    Comp->>Comp: Initialize:<br/>this.root = element<br/>this.store = __sui_store<br/>this.state = __sui_state<br/>this.props = __sui_props
    
    Comp->>Comp: Check initialized != 'true'
    Comp->>Handler: Call this.once() if defined
    Comp->>Comp: Set initialized='true'
    
    Comp->>Comp: Setup state:change listener
    
    Note over Comp,Handler: User interaction
    Handler->>Comp: this.state.Set('counter', 5)
    Comp->>DOM: Dispatch state:change event
    DOM->>Comp: Trigger state:change listener
    Comp->>Handler: Call watch.counter(newValue)
```

**Event Handler System**

```javascript
// Generated by build system
element.addEventListener("click", function (event) {
  const dataKeys = ["userId"];
  const jsonKeys = [];
  const root = __sui_component_root(element, "comp_card");
  handler = new comp_card(root).handleClick;
  __sui_event_handler(event, dataKeys, jsonKeys, element, root, handler);
});
```

The `__sui_event_handler` function:
1. Extracts data from `data:*` attributes using `dataKeys`
2. Parses JSON from `json-attr-*` attributes using `jsonKeys`
3. Calls handler with `(event, extractedData, context)`
4. Updates store if handler returns modified data

**Client-Side Translation**

```javascript
// Injected in head
let __sui_locale = { "Hello": "你好", "Goodbye": "再见" };

function __m(message, fmt) {
  if (fmt && typeof fmt === "function") {
    return fmt(message, __sui_locale);
  }
  return __sui_locale[message] || message;
}

// Usage in component scripts
alert(__m("Hello"));  // → "你好"
```

**JIT Component Loading**

```javascript
// __Render class enables dynamic component loading
const render = new __Render(component, option);
const html = render.Exec("/components/card", { title: "Hello" });

// Internally:
// 1. Fetch /components/card.sui.lib
// 2. Parse embedded JSON (scripts, styles, imports)
// 3. Create JitComponent and cache in Components map
// 4. Inject scripts/styles into document
// 5. Render component with props
```

Sources: [sui/libsui/index.ts:1-502](), [sui/libsui/utils.ts:1-294](), [sui/libsui/yao.ts:1-125](), [sui/core/injections.go:11-209]()

## Execution Modes

SUI supports three execution modes for different use cases during development and production.

**Mode Comparison**

| Mode | Trigger | Use Case | Features |
|------|---------|----------|----------|
| **SSR (Production)** | `POST /render/route` | End-user requests | Full caching, optimized assets, security guards |
| **Editor Mode** | `sui.editor.render` | Visual page editor | Separated HTML/CSS/JS, no caching, generated elements marked |
| **Preview Mode** | `sui.preview.render` | Preview before publish | Full render with mock data, no caching |

**SSR (Server-Side Render) Mode**

Standard production rendering with three-tier caching:

```mermaid
flowchart LR
    Request["Client Request"] --> CheckPageCache["Page Cache<br/>(compiled)"]
    CheckPageCache -->|Hit| CheckDataCache["Data Cache<br/>(backend execution)"]
    CheckDataCache -->|Hit| CheckHTMLCache["HTML Cache<br/>(final render)"]
    CheckHTMLCache -->|Hit| Return["Return HTML"]
    CheckHTMLCache -->|Miss| Render["Render with<br/>TemplateParser"]
    CheckDataCache -->|Miss| ExecBackend["Execute<br/>Backend Script"]
    CheckPageCache -->|Miss| Compile["Compile Page<br/>MakeCache()"]
    Render --> Return
    ExecBackend --> Render
    Compile --> ExecBackend
```

**Editor Mode**

Renders page components separately for visual editing:

```go
// sui/core/editor.go
func (page *Page) EditorRender() (*ResponseEditorRender, error) {
    // Build with Editor option
    ctx := NewBuildContext(nil)
    doc, warnings, err := page.Build(ctx, &BuildOption{
        SSR: true,
        IgnoreAssetRoot: true,
        IgnoreDocument: true,
        IgnoreLibSUI: true,
        ComponentName: componentName,
        ScriptMinify: false,
        StyleMinify: false,
        ExecScripts: false,
    })
    
    // Return separate HTML, CSS, script paths
    return &ResponseEditorRender{
        HTML: bodyHTML,
        CSS: page.Codes.CSS.Code,
        Scripts: scripts,  // ["@assets/__render.js", ...]
        Styles: styles,    // ["@assets/__render.css", ...]
        Warnings: warnings,
        Config: page.Config,
    }
}
```

Editor mode features:
- HTML, CSS, and JS returned separately
- Loop-generated elements marked with `generate="true"`
- No script execution or minification
- No libsui.min.js injection
- Assets referenced via `@assets` paths for live editing

**Preview Mode**

Full page render with mock data for testing:

```go
// sui/core/editor.go
func (page *Page) PreviewRender(referer string) (string, error) {
    request := NewRequestMock(page.Config.Mock)
    request.Referer = referer
    
    // Render with Preview option
    parser := NewTemplateParser(data, &ParserOption{
        Preview: true,
        Theme: request.Theme,
        Locale: request.Locale,
        Request: request,
    })
    
    html, err := parser.Render(c.HTML)
    // Remove sui-hide elements, tidy output
    return html, err
}
```

Preview mode features:
- Uses mock data from `PageConfig.Mock`
- Full component rendering
- Removes `[sui-hide]` elements (hidden during editing)
- Tidy HTML output
- No caching

Sources: [sui/core/editor.go:1-182](), [sui/core/parser.go:102-200](), [sui/api/request.go:86-195]()

## Integration with Yao Application Engine

The SUI Framework is tightly integrated with the Yao Application Engine, providing server-rendered UI capabilities within the broader application ecosystem.

```mermaid
graph TB
    subgraph "Yao Application Engine"
        API["API Layer"]
        DB["Database Layer"]
        Process["Process Engine"]
        SUI["SUI Framework"]
    end
    
    Client["Client Browser"] --> API
    API --> SUI
    SUI --> Process
    Process --> DB
    
    SUI --> Templates["SUI Templates"]
    Templates --> Pages["Pages"]
    Pages --> Components["Components"]
    
    SUI --> Renderer["SUI Renderer"]
    Renderer --> Client
```

The SUI Framework can access other Yao systems through the Process engine, allowing for seamless integration of UI components with backend functionality.

Sources: [sui/api/process.go:19-75](), [sui/api/render.go:14-176]()

## Conclusion

The SUI Framework provides a powerful, flexible system for building dynamic web interfaces with server-side rendering and component-based architecture. Its integration with the Yao Application Engine enables seamless development of modern web applications with efficient server-client communication.

Key strengths of the SUI Framework include:

1. Component-based architecture with reusable UI elements
2. Strong data binding system for dynamic content
3. Built-in localization support for multilingual applications
4. Just-In-Time component loading for flexible interfaces
5. Comprehensive build system with optimization for production

Developers can leverage these capabilities to create responsive, maintainable web applications with server-rendered UI components.

---

# Page: Build System and Compilation Pipeline

# Build System and Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/bindata.go](data/bindata.go)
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

</details>



The SUI Build System transforms UI source files (HTML, CSS, JavaScript/TypeScript) into optimized, renderable assets through a multi-stage compilation pipeline. The system handles page compilation, component assembly, asset compilation, embedded asset management via go-bindata, and localization. This document details the build pipeline and compilation architecture.

## Architecture Overview

The build system follows a pipeline architecture with several interconnected components. At the core is the `Page.Build()` function that orchestrates compilation, while `Template.Build()` manages the overall template building process.

### Build Pipeline Architecture

```mermaid
graph TB
    SourceFiles["Source Files<br/>.html, .css, .ts/.js"] --> TemplateBuild["Template.Build()"]
    EmbeddedAssets["data/bindata.go<br/>Embedded Assets"] --> TemplateBuild
    
    subgraph "Template Build Process"
        TemplateBuild --> ExecScripts["Execute Build Scripts"]
        ExecScripts --> WriteGlobalScript["writeGlobalScript()"]
        WriteGlobalScript --> SyncAssets["SyncAssets()"]
        SyncAssets --> BuildPages["Build All Pages"]
        
        BuildPages --> PageBuild["Page.Build()"]
        PageBuild --> BuildHTML["BuildHTML()"]
        PageBuild --> ParseImports["parseImports()"]
        PageBuild --> ParseDynamics["parseDynamics()"]
        PageBuild --> BuildComponents["buildComponents()"]
        PageBuild --> BuildScripts["BuildScripts()"]
        PageBuild --> BuildStyles["BuildStyles()"]
        
        BuildHTML --> NewDocumentString["goquery.NewDocumentFromNode()"]
        
        BuildScripts --> CompileTS["CompileTS() / CompileJS()"]
        BuildStyles --> CompileCSS["CompileCSS()"]
        
        BuildPages --> BuildJIT["Build JIT Components"]
        BuildJIT --> UpdateJSSDK["UpdateJSSDK()<br/>LibSUI()"]
    end
    
    subgraph "Build Context"
        PageBuild --> BuildContext["BuildContext<br/>components map<br/>scripts []ScriptNode<br/>styles []StyleNode<br/>translations []Translation"]
    end
    
    UpdateJSSDK --> OutputFiles["Output Files"]
    OutputFiles --> SUIFiles[".sui HTML Files"]
    OutputFiles --> CFGFiles[".cfg Config Files"]
    OutputFiles --> JITFiles[".jit Component Files"]
    OutputFiles --> LocaleFiles["__locales/*.yml Files"]
    OutputFiles --> AssetsDir["public/assets/<br/>libsui.min.js"]
```

Sources: [sui/core/build.go:20-138](), [sui/storages/local/build.go:20-145](), [sui/core/types.go:60-75]()

### Core Build Components

| Component | Primary File | Key Functions | Purpose |
|-----------|-------------|---------------|---------|
| Page Builder | `sui/core/build.go` | `Page.Build()`, `Page.BuildAsComponent()` | Orchestrates page compilation |
| HTML Parser | `sui/core/build.go` | `Page.BuildHTML()`, `NewDocumentString()` | Parses HTML with goquery |
| Component Builder | `sui/core/build.go` | `buildComponents()`, `parseImports()` | Assembles nested components |
| Script Compiler | `sui/core/compile.go` | `CompileJS()`, `CompileTS()` | Compiles JS/TS with esbuild |
| Style Compiler | `sui/core/compile.go` | `CompileCSS()` | Processes and minifies CSS |
| Asset Manager | `sui/core/injections.go` | `LibSUI()` | Manages embedded SDK assets |
| Template Builder | `sui/storages/local/build.go` | `Template.Build()`, `SyncAssets()` | Builds entire template |

Sources: [sui/core/build.go:1-881](), [sui/core/compile.go:1-338](), [sui/storages/local/build.go:1-690]()

## Embedded Asset Management (go-bindata)

The build system uses **go-bindata** to embed UI assets directly into the Yao binary. This creates a single-file distributable with all necessary assets included. The `make pack` target generates `data/bindata.go` containing embedded resources.

### Embedded Asset Structure

```mermaid
graph TB
    MakePack["make pack<br/>Makefile"] --> GenerateBinData["go-bindata<br/>Generate data/bindata.go"]
    
    subgraph "Embedded Assets in data/bindata.go"
        GenerateBinData --> CUIAssets["CUI Assets<br/>cui/v1.0/index.html<br/>cui/v1.0/umi.js"]
        GenerateBinData --> InitTemplate["Init Template<br/>init/.env<br/>init/public/"]
        GenerateBinData --> LibSUI["LibSUI Source<br/>libsui/index.ts<br/>libsui/utils.ts<br/>libsui/yao.ts<br/>libsui/openapi.ts"]
        GenerateBinData --> YaoTemplates["Yao Templates<br/>yao/data/<br/>yao/models/<br/>yao/langs/"]
    end
    
    subgraph "Runtime Access"
        DataRead["data.Read(path)"] --> AssetFile["AssetFile()<br/>http.FileSystem"]
        LibSUIFunc["LibSUI()<br/>sui/core/injections.go"] --> CompileTS["Compile TypeScript<br/>transform.TypeScriptWithSourceMap()"]
        CompileTS --> MinifiedJS["libsui.min.js<br/>libsui.min.js.map"]
        MinifiedJS --> PublicAssets["public/assets/<br/>Runtime Assets"]
    end
    
    CUIAssets --> DataRead
    LibSUI --> LibSUIFunc
    InitTemplate --> DataRead
```

Sources: [data/bindata.go:1-169](), [sui/core/injections.go:13-51](), [Makefile:271-488]()

### LibSUI SDK Compilation

The `LibSUI()` function in `sui/core/injections.go` reads TypeScript source files from embedded assets, compiles them with esbuild, and generates the minified SDK:

```go
// Read source code from bindata
func LibSUI() ([]byte, []byte, error) {
    index, err := data.Read("libsui/index.ts")      // Main SDK code
    utils, err := data.Read("libsui/utils.ts")      // Utility functions
    yao, err := data.Read("libsui/yao.ts")          // Yao-specific APIs
    openapi, err := data.Read("libsui/openapi.ts")  // OpenAPI integration
    
    // Merge and compile with esbuild
    source := fmt.Sprintf("%s\n%s\n%s\n%s", index, utils, yao, openapi)
    js, sm, err := transform.TypeScriptWithSourceMap(string(source), api.TransformOptions{
        Target:            api.ES2015,
        MinifyIdentifiers: true,
        MinifySyntax:      true,
        MinifyWhitespace:  true,
        Sourcefile:        "libsui.ts",
    })
    return js, sm, nil
}
```

The `Template.UpdateJSSDK()` function writes the compiled SDK to the public directory:

Sources: [sui/core/injections.go:13-51](), [sui/storages/local/build.go:206-242](), [data/bindata.go:1-169]()

## HTML Parsing and Document Processing

The build system uses **goquery** (a jQuery-like HTML parser for Go) to parse and manipulate HTML. The `Page.BuildHTML()` function processes the raw HTML template, and `NewDocumentString()` creates a queryable document structure.

### HTML Parsing Pipeline

```mermaid
graph TB
    RawHTML["Raw HTML Template<br/>page.Codes.HTML.Code"] --> BuildHTML["Page.BuildHTML()"]
    Document["page.Document<br/>__document.html"] --> BuildHTML
    
    BuildHTML --> WrapDocument{"Wrap with<br/>document?"}
    WrapDocument -->|Yes| InjectPage["Replace {{ __page }}<br/>with page content"]
    WrapDocument -->|No| UseRaw["Use raw HTML"]
    
    InjectPage --> ReplaceAssets["Replace @assets<br/>with AssetRoot"]
    UseRaw --> ReplaceAssets
    
    ReplaceAssets --> CompileHTML["CompileHTML()<br/>(optional minify)"]
    CompileHTML --> HTMLString["HTML String"]
    
    HTMLString --> NewDocumentString["NewDocumentString()<br/>html.Parse()"]
    NewDocumentString --> GoQueryDoc["*goquery.Document"]
    
    subgraph "Document Manipulation"
        GoQueryDoc --> FindElements["doc.Find(selector)"]
        FindElements --> ParseImports["parseImports()<br/>Handle &lt;import&gt; tags"]
        FindElements --> ParseDynamics["parseDynamics()<br/>Handle &lt;dynamic&gt; tags"]
        FindElements --> BuildComponents["buildComponents()<br/>Handle is= attribute"]
    end
    
    BuildComponents --> FinalHTML["Final HTML Output"]
```

Sources: [sui/core/build.go:821-847](), [sui/core/utils.go:14-30](), [sui/core/build.go:46-54]()

### Document Structure and Attributes

The build system sets special `s:*` attributes on elements for runtime processing:

| Attribute | Purpose | Set By | Example Value |
|-----------|---------|--------|---------------|
| `s:ns` | Namespace identifier | `Page.Build()` | `page_index_1` |
| `s:cn` | Component name | `Page.Build()` | `comp_navbar` |
| `s:ready` | Init function | `Page.Build()` | `comp_navbar()` |
| `s:public` | Public root path | `Page.Build()` | `/` |
| `s:assets` | Asset root path | `Page.Build()` | `/assets` |
| `s:event` | Event binding ID | `BindEvent()` | `page_index_1-1` |
| `s:jit` | JIT component marker | `parseDynamics()` | `true` |

Sources: [sui/core/build.go:62-66](), [sui/core/event.go:14-31]()

## Build Context System

The `BuildContext` maintains state during the build process and prevents issues like infinite recursion and duplicate script/style inclusion.

### BuildContext Structure

```mermaid
classDiagram
    class BuildContext {
        +map~string,string~ components
        +map~string,bool~ jitComponents
        +int sequence
        +[]ScriptNode scripts
        +map~string,bool~ scriptUnique
        +[]StyleNode styles
        +map~string,bool~ styleUnique
        +*GlobalBuildContext global
        +[]Translation translations
        +[]string warnings
        +map~string,int~ visited
        +[]string stack
        +GetComponents() []string
        +GetJitComponents() []string
        +addJitComponent()
        +isJitComponent() bool
    }
    
    class ScriptNode {
        +string Source
        +[]html.Attribute Attrs
        +string Parent
        +string Namespace
        +string Component
        +Hash() string
        +HTML() string
    }
    
    class StyleNode {
        +string Source
        +[]html.Attribute Attrs
        +string Parent
        +string Namespace
        +string Component
        +HTML() string
    }
    
    class GlobalBuildContext {
        +map~string,bool~ jitComponents
        +ITemplate tmpl
    }
    
    BuildContext --> GlobalBuildContext
    BuildContext --> ScriptNode
    BuildContext --> StyleNode
```

Sources: [sui/core/types.go:60-106](), [sui/core/context.go:1-66]()

### Recursion Detection

The build system tracks visited pages and maintains a stack to detect and prevent infinite recursion:

```go
// In Page.Build()
ctx.stack = append(ctx.stack, page.Route)
ctx.visited[page.Route]++
defer func() {
    ctx.stack = ctx.stack[:len(ctx.stack)-1] // Pop the stack
    ctx.visited[page.Route]--
}()

if ctx.visited[page.Route] > 1 {
    return nil, ctx.warnings, fmt.Errorf("recursive build detected for page %s", page.Route)
}
```

This prevents scenarios where component A includes component B, which includes component A.

Sources: [sui/core/build.go:28-38](), [sui/core/build.go:151-162]()

## Page Build Process

The page build process transforms page source files into optimized HTML, scripts, and styles. This is the main function that orchestrates the entire build pipeline.

```mermaid
flowchart TD
    Start("Build Start") --> CreateContext["Create/Get BuildContext"]
    CreateContext --> PushToStack["Push page to stack\nIncrement visit counter"]
    PushToStack --> CheckRecursion{"Check recursion"}
    
    CheckRecursion -- "Recursive build detected" --> ReturnError["Return error"]
    
    CheckRecursion -- "No recursion" --> IncrementSequence["Increment sequence counter"]
    IncrementSequence --> SetupNamespace["Setup namespace"]
    SetupNamespace --> BuildHTML["Build HTML"]
    BuildHTML --> CreateDocument["Create Document from HTML"]
    
    CreateDocument --> ParseImports["Parse imports"]
    ParseImports --> ParseDynamics["Parse dynamic components"]
    ParseDynamics --> SetAttributes["Set body attributes\n(namespace, public root, asset root)"]
    
    SetAttributes --> BindEvents["Bind page events"]
    BindEvents --> BuildComponents["Build components"]
    
    BuildComponents --> PrependLibSUI["Prepend libsui.min.js script"]
    PrependLibSUI --> BuildScripts["Build scripts"]
    BuildScripts --> BuildStyles["Build styles"]
    
    BuildStyles --> AddTranslations["Add translation marks"]
    AddTranslations --> TranslateScripts["Translate scripts"]
    TranslateScripts --> AppendToContext["Append scripts and styles to context"]
    
    AppendToContext --> ReturnDocument["Return document and warnings"]
    ReturnError --> End("End")
    ReturnDocument --> End
```

Sources: [sui/core/build.go:20-138]()

The core of the page build process is implemented in the `Page.Build` method:

```go
func (page *Page) Build(ctx *BuildContext, option *BuildOption) (*goquery.Document, []string, error) {
    // Create context if not exists
    if ctx == nil {
        ctx = NewBuildContext(nil)
    }
    
    // Push to stack and check for recursion
    ctx.stack = append(ctx.stack, page.Route)
    ctx.visited[page.Route]++
    defer func() {
        ctx.stack = ctx.stack[:len(ctx.stack)-1] // Pop the stack
        ctx.visited[page.Route]--
    }()
    
    if ctx.visited[page.Route] > 1 {
        return nil, ctx.warnings, fmt.Errorf("recursive build detected for page %s", page.Route)
    }
    
    // Setup translation context and namespace
    ctx.sequence++
    page.transCtx = NewTranslateContext()
    namespace := Namespace(page.Route, ctx.sequence, option.ScriptMinify)
    page.namespace = namespace
    
    // Build HTML, parse components, process scripts and styles...
    
    return doc, ctx.warnings, err
}
```

Sources: [sui/core/build.go:20-50]()

## Component Assembly

Components can be built as standalone pages or embedded within other pages. The system supports three types of component inclusion: import declarations, inline components, and JIT (Just-In-Time) components.

### Component Assembly Process

```mermaid
graph TB
    BuildPage["Page.Build()"] --> ParseImports["parseImports()<br/>Process &lt;import&gt; declarations"]
    ParseImports --> ParseDynamics["parseDynamics()<br/>Process &lt;dynamic&gt; components"]
    ParseDynamics --> BuildComponents["buildComponents()<br/>Process is= attributes"]
    
    subgraph "Import System"
        ParseImports --> FindImport["doc.Find('import')"]
        FindImport --> ExtractAttrs["Extract s:as and s:from"]
        ExtractAttrs --> CloneSelection["Clone import selection"]
        CloneSelection --> MergeSlots["Merge &lt;slot&gt; elements"]
        MergeSlots --> ReplaceTag["Replace tag with component"]
    end
    
    subgraph "Component Building"
        BuildComponents --> FindIs["doc.Find('*[is]')"]
        FindIs --> CheckJIT{"Is JIT?"}
        CheckJIT -->|Yes| SetJITAttr["Set s:jit='true'<br/>Mark for runtime"]
        CheckJIT -->|No| LoadComponent["tmpl.Page(route)"]
        
        LoadComponent --> BuildAsComp["component.BuildAsComponent()"]
        BuildAsComp --> CheckSingleRoot{"Single root<br/>element?"}
        CheckSingleRoot -->|No| ReturnError["Error: multiple roots"]
        CheckSingleRoot -->|Yes| ParseProps["parseProps()<br/>Copy attributes to props"]
        
        ParseProps --> CopySlots["copySlots()<br/>Replace slot placeholders"]
        CopySlots --> CopyChildren["copyChildren()<br/>Replace children tag"]
        CopyChildren --> BuildSubComponents["buildComponents()<br/>Recursive build"]
        BuildSubComponents --> ReplaceProps["replaceProps()<br/>Substitute prop values"]
        ReplaceProps --> ReplaceSelection["sel.ReplaceWithSelection()"]
    end
    
    ReplaceSelection --> UpdateContext["Append scripts/styles<br/>to BuildContext"]
```

Sources: [sui/core/build.go:298-386](), [sui/core/build.go:601-664](), [sui/core/build.go:140-273]()

### Component as Embeddable Element

The `BuildAsComponent` method handles building a page as a reusable component:

```mermaid
flowchart TD
    Start("BuildAsComponent Start") --> CheckParent{"Parent page set?"}
    CheckParent -- "No" --> ReturnError["Return error: parent not set"]
    
    CheckParent -- "Yes" --> CreateContext["Create/Get BuildContext"]
    CreateContext --> PushToStack["Push component to stack\nIncrement visit counter"]
    PushToStack --> CheckRecursion{"Check recursion"}
    
    CheckRecursion -- "Recursive detected" --> ReturnError2["Return error: recursive build"]
    CheckRecursion -- "No recursion" --> CheckIsAttr{"Has 'is' attribute?"}
    
    CheckIsAttr -- "No" --> ReturnError3["Return error: missing 'is' attribute"]
    CheckIsAttr -- "Yes" --> SetupNamespace["Generate namespace and component name"]
    
    SetupNamespace --> CreateTransContext["Create translation context"]
    CreateTransContext --> IncrementSequence["Increment sequence counter"]
    IncrementSequence --> BuildHTML["Build HTML (with wrapper)"]
    
    BuildHTML --> CreateDocument["Create Document"]
    CreateDocument --> ParseImports["Parse imports"]
    ParseImports --> ParseDynamics["Parse dynamic components"]
    ParseDynamics --> BindEvents["Bind component events"]
    
    BindEvents --> CheckRoot{"Has single root element?"}
    CheckRoot -- "No children" --> ReturnError4["Return error: no root element"]
    CheckRoot -- "Multiple children" --> ReturnError5["Return error: multiple root elements"]
    
    CheckRoot -- "Single root" --> BuildScripts["Build scripts"]
    BuildScripts --> BuildStyles["Build styles"]
    BuildStyles --> ProcessTranslations["Process translations"]
    
    ProcessTranslations --> PassComponentProps["Pass component props to root"]
    PassComponentProps --> CopySlots["Copy slots"]
    CopySlots --> CopyChildren["Copy children"]
    CopyChildren --> BuildSubComponents["Build sub-components"]
    
    BuildSubComponents --> ReplaceProps["Replace props in template"]
    ReplaceProps --> AddTranslations["Add translation marks"]
    AddTranslations --> TranslateScripts["Translate scripts"]
    
    TranslateScripts --> AppendToContext["Append scripts and styles to context"]
    AppendToContext --> ReplaceSelection["Replace original selection with component"]
    ReplaceSelection --> RegisterComponent["Register component in context"]
    
    RegisterComponent --> ReturnSource["Return source and nil error"]
    
    ReturnError --> End("End")
    ReturnError2 --> End
    ReturnError3 --> End
    ReturnError4 --> End
    ReturnError5 --> End
    ReturnSource --> End
```

Sources: [sui/core/build.go:140-273]()

The process of building a component has specific considerations:

1. Components must have a single root element
2. Props and slots need special handling
3. Component namespaces must be managed to avoid conflicts

## Asset Compilation Pipeline

The build system compiles JavaScript, TypeScript, and CSS through specialized compilers using **esbuild** for JS/TS transformation.

### Script Compilation Process

```mermaid
graph TB
    PageCode["page.Codes.TS/JS"] --> CheckUnique{"Already<br/>compiled?"}
    CheckUnique -->|Yes| SkipCompile["Return empty"]
    CheckUnique -->|No| MarkUnique["ctx.scriptUnique[component]=true"]
    
    MarkUnique --> WrapInit["componentInitScript()<br/>Wrap with initialization"]
    
    subgraph "Initialization Wrapper"
        WrapInit --> InjectThis["Inject this.root<br/>this.store, this.state<br/>this.props, this.$root"]
        InjectThis --> InjectMethods["Inject this.find()<br/>this.query()<br/>this.render(), this.emit()"]
        InjectMethods --> InjectOnce["Inject once() hook<br/>state:change listener"]
    end
    
    InjectOnce --> ChooseCompiler{"Source<br/>type?"}
    ChooseCompiler -->|TypeScript| CompileTS["CompileTS()<br/>esbuild Transform"]
    ChooseCompiler -->|JavaScript| CompileJS["CompileJS()<br/>esbuild Transform"]
    
    subgraph "esbuild Processing"
        CompileTS --> ExtractImports["Extract import '@assets/*'<br/>with importAssetsRe"]
        CompileJS --> ExtractImports
        ExtractImports --> RemoveImports["Remove import statements<br/>with importRe"]
        RemoveImports --> Transform["transform.TypeScript()<br/>or transform.JavaScript()"]
        Transform --> MinifyOption{"Minify?"}
        MinifyOption -->|Yes| Minify["MinifyIdentifiers<br/>MinifySyntax<br/>MinifyWhitespace"]
        MinifyOption -->|No| NoMinify["Target: ES2015"]
    end
    
    Minify --> ReplaceAssetRefs["Replace @assets<br/>with AssetRoot"]
    NoMinify --> ReplaceAssetRefs
    ReplaceAssetRefs --> AddConstants["Prepend this.Constants<br/>from backend script"]
    AddConstants --> WrapFunction{"Is page<br/>component?"}
    
    WrapFunction -->|No| WrapComp["Wrap in function<br/>function comp_name(component)"]
    WrapFunction -->|Yes| NoWrap["Use inline"]
    
    WrapComp --> CreateScriptNode["Create ScriptNode<br/>with namespace, component"]
    NoWrap --> CreateScriptNode
    CreateScriptNode --> AppendContext["ctx.scripts.append()"]
```

Sources: [sui/core/build.go:725-819](), [sui/core/compile.go:182-227](), [sui/core/injections.go:119-164]()

### Component Initialization Template

The `componentInitScript()` function injects standard component APIs:

```javascript
// Template in sui/core/injections.go:119-164
this.root = component;  // or document.body for pages
const __self = this;
this.store = new __sui_store(this.root);
this.state = new __sui_state(this);
this.props = new __sui_props(this.root);
this.$root = new __Query(this.root);

this.find = function (selector) {
    return new __Query(__self.root).find(selector);
};

this.render = function(name, data, option) {
    const r = new __Render(__self, option);
    return r.Exec(name, data);
};

this.emit = function (name, data) {
    const event = new CustomEvent(name, { detail: data });
    __self.root.dispatchEvent(event);
};

// User code injected here

if (this.root.getAttribute("initialized") != 'true') {
    __self.root.setAttribute("initialized", 'true');
    __self.root.addEventListener("state:change", function (event) {
        // State management
    });
    __self.once && __self.once();  // Call once hook
}
```

Sources: [sui/core/injections.go:119-164](), [sui/core/build.go:760-805]()

### CSS Compilation Process

```mermaid
graph TB
    PageCSS["page.Codes.CSS.Code"] --> CheckUnique{"Already<br/>compiled?"}
    CheckUnique -->|Yes| SkipCSS["Return empty"]
    CheckUnique -->|No| MarkUnique["ctx.styleUnique[component]=true"]
    
    MarkUnique --> ReplaceAssets["Replace @assets<br/>with AssetRoot path"]
    ReplaceAssets --> CheckScope{"Component<br/>scoped?"}
    
    CheckScope -->|Yes| AddSelector["Prepend [s:cn=component]<br/>to all selectors"]
    CheckScope -->|No| NoScope["Global styles"]
    
    AddSelector --> CompileCSS["CompileCSS()"]
    NoScope --> CompileCSS
    
    CompileCSS --> MinifyOption{"Minify?"}
    MinifyOption -->|Yes| MinifyCSS["transform.MinifyCSS()<br/>Remove whitespace"]
    MinifyOption -->|No| RawCSS["Return raw CSS"]
    
    MinifyCSS --> CreateStyleNode["Create StyleNode<br/>with namespace, component"]
    RawCSS --> CreateStyleNode
    CreateStyleNode --> AppendContext["ctx.styles.append()"]
```

Sources: [sui/core/build.go:666-723](), [sui/core/compile.go:229-236](), [sui/core/compile.go:15-20]()

### Import Asset References

The system extracts and handles `import '@assets/...'` statements:

```go
// Defined in sui/core/compile.go:15-20
var importRe = regexp.MustCompile(`import\s*\t*\n*[^;]*;`)
var importAssetsRe = regexp.MustCompile(`import\s*\t*\n*\s*['"]@assets\/([^'"]+)['"];`)
var AssetsRe = regexp.MustCompile(`['"\`]@assets\/([^'"\`]+)['"\`]`)

// In CompileJS/CompileTS:
matches := importAssetsRe.FindAll(source, -1)
for _, match := range matches {
    assets := AssetsRe.FindStringSubmatch(string(match))
    if len(assets) > 1 {
        scripts = append(scripts, assets[1])  // Extract filename
    }
}
jsCode := importRe.ReplaceAllString(string(source), "")  // Remove imports
```

These asset filenames become `<script src="/assets/filename.js">` tags in the output.

Sources: [sui/core/compile.go:15-20](), [sui/core/compile.go:183-200]()

## Just-In-Time (JIT) Component System

The JIT Component System enables dynamic loading and rendering of components during runtime:

```mermaid
flowchart TD
    Start("Render Start") --> FindComponents["Find components with s:jit attribute"]
    FindComponents --> ProcessComponents["For each JIT component"]
    
    ProcessComponents --> LoadJITFile["Load component .jit file"]
    LoadJITFile --> ExtractScripts["Extract scripts"]
    ExtractScripts --> ExtractStyles["Extract styles"]
    ExtractStyles --> ExtractImports["Extract imports"]
    ExtractImports --> ExtractBuildOption["Extract build options"]
    
    ExtractBuildOption --> CreateComponentHTML["Create component HTML structure"]
    CreateComponentHTML --> SetNamespace["Set namespace and component name"]
    SetNamespace --> CopyProps["Copy props to component"]
    CopyProps --> ProcessSlots["Process slots"]
    ProcessSlots --> ReplaceChildren["Replace children"]
    
    ReplaceChildren --> AddScriptsToHead["Add scripts to head"]
    AddScriptsToHead --> AddStylesToHead["Add styles to head"]
    AddStylesToHead --> ReplaceOriginal["Replace original element with component"]
    
    ReplaceOriginal --> End("Render Complete")
```

Sources: [sui/core/jit.go:45-105](), [sui/core/parser.go:277-296]()

The JIT component system has several key components:

1. `JitComponent` struct that holds the component definition
2. Component caching system to improve performance
3. Parser methods to handle JIT component integration
4. Script and style extraction and integration logic

## Template Compilation Process

The full template compilation process handles multiple pages, components, and assets:

```go
func (tmpl *Template) Build(option *core.BuildOption) ([]string, error) {
    var err error
    warnings := []string{}
    
    // Execute build scripts if needed
    if option.ExecScripts {
        // Run before-build scripts
    }
    
    // Setup paths and asset root
    root, err := tmpl.local.DSL.PublicRoot(option.Data)
    // Configure asset root
    
    // Write global script
    err = tmpl.writeGlobalScript(option.Data)
    
    // Sync assets
    if err = tmpl.SyncAssets(option); err != nil {
        return warnings, err
    }
    
    // Build all pages
    ctx := core.NewGlobalBuildContext()
    pages, err := tmpl.Pages()
    
    // Load and build each page
    tmpl.loaded = map[string]core.IPage{}
    for _, page := range pages {
        err := page.Load()
        messages, err := page.Build(ctx, option)
        // Add warnings and store loaded page
    }
    
    // Build JIT components
    jitComponents, err := tmpl.GlobRoutes(ctx.GetJitComponents(), true)
    for _, route := range jitComponents {
        // Build each component
    }
    
    // Update JS SDK
    err = tmpl.UpdateJSSDK(option)
    
    // Execute after-build scripts if needed
    
    return warnings, err
}
```

Sources: [sui/storages/local/build.go:20-145]()

## Asset and File Management

The build system carefully manages assets, output files, and directory structures:

```go
func (tmpl *Template) SyncAssets(option *core.BuildOption) error {
    // Get source and target paths
    sourceRoot := filepath.Join(tmpl.local.fs.Root(), tmpl.Root, "__assets")
    if exist, _ := os.Stat(sourceRoot); exist == nil {
        return nil
    }
    
    root, err := tmpl.local.DSL.PublicRoot(option.Data)
    targetRoot := filepath.Join(application.App.Root(), "public", root, "assets")
    
    if exist, _ := os.Stat(targetRoot); exist == nil {
        os.MkdirAll(targetRoot, os.ModePerm)
    }
    os.RemoveAll(targetRoot)
    
    return copyDirectory(sourceRoot, targetRoot)
}
```

Sources: [sui/storages/local/build.go:270-292]()

Output files include:
- `.sui` files: The compiled HTML content
- `.cfg` files: Configuration information
- `.jit` files: Just-In-Time component definitions 
- `.yml` files: Locale translations

## Localization System

The SUI Build System includes comprehensive support for translations and localization:

```mermaid
flowchart TD
    Build["Build Process"] --> ExtractTranslations["Extract translatable strings"]
    ExtractTranslations --> StoreInContext["Store in translation context"]
    StoreInContext --> ProcessTranslations["Process translations with translator"]
    ProcessTranslations --> WriteLocaleFiles["Write locale files (.yml)"]
    
    subgraph "Translation Objects"
        Translation["Translation {\nkey: string\nname: string\nmessage: string\ntype: string\n}"]
        Locale["Locale {\nname: string\nkeys: map[string]string\nmessages: map[string]string\nscriptMessages: map[string]string\n}"]
    end
    
    StoreInContext --> Translation
    ProcessTranslations --> Locale
```

Sources: [sui/core/types.go:114-131](), [sui/storages/local/build.go:529-690]()

Translation process:
1. During build, translatable content is marked with special attributes
2. Translations are collected in the build context
3. For each locale, a YAML file is generated with keys and messages
4. These locale files are used during rendering to display the correct text

```go
func (page *Page) writeLocaleFiles(ctx *BuildContext, data map[string]interface{}) error {
    if ctx == nil {
        return nil
    }
    
    components := ctx.GetComponents()
    translations := ctx.GetTranslations()
    if len(translations) == 0 && len(components) == 0 {
        return nil
    }
    
    prefix := core.TranslationKeyPrefix(page.Route)
    files := page.localeFiles(data)
    
    for name, file := range files {
        locale := page.tmpl.getLocale(name, page.Route)
        locale.MergeTranslations(translations, prefix)
        
        // Merge component locales
        for _, route := range components {
            compLocale := page.tmpl.getLocale(name, route, true)
            compLocale.ParseKeys()
            locale.Merge(compLocale)
        }
        
        // Write locale file
        locale.Messages = map[string]string{}
        raw, err := yaml.Marshal(locale)
        // Write to file
    }
    
    return nil
}
```

Sources: [sui/storages/local/build.go:644-690]()

## Utilities

The build system includes various utility functions that support the build process:

### Namespace and Component Naming

```go
// Namespace converts a name to a unique namespace
func Namespace(name string, idx int, hash ...bool) string {
    name = strings.ReplaceAll(name, "/", "_")
    name = strings.ReplaceAll(name, "[", "_")
    name = strings.ReplaceAll(name, "]", "_")
    ns := fmt.Sprintf("page_%s_%d", name, idx)
    if len(hash) > 0 && hash[0] {
        h := fnv.New64a()
        h.Write([]byte(ns))
        return fmt.Sprintf("ns_%x", h.Sum64())
    }
    return ns
}

// ComponentName converts a name to a component name
func ComponentName(name string, hash ...bool) string {
    name = strings.ReplaceAll(name, "/", "_")
    name = strings.ReplaceAll(name, "[", "_")
    name = strings.ReplaceAll(name, "]", "_")
    cn := fmt.Sprintf("comp_%s", name)
    return cn
}
```

Sources: [sui/core/utils.go:54-81]()

### Compilation Functions

The system uses specialized compilers for different file types:

```go
// CompileJS compiles JavaScript
func (page *Page) CompileJS(source []byte, minify bool) ([]byte, []string, error) {
    scripts := []string{}
    // Extract asset imports
    
    jsCode := importRe.ReplaceAllString(string(source), "")
    if minify {
        minified, err := transform.MinifyJS(jsCode, api.ES2015)
        return []byte(minified), scripts, err
    }
    
    jsCode, err := transform.JavaScript(string(jsCode), api.TransformOptions{Target: api.ES2015})
    return []byte(jsCode), scripts, err
}

// CompileTS compiles TypeScript
func (page *Page) CompileTS(source []byte, minify bool) ([]byte, []string, error) {
    // Similar to CompileJS but uses TypeScript compiler
}

// CompileCSS compiles CSS
func (page *Page) CompileCSS(source []byte, minify bool) ([]byte, error) {
    if minify {
        cssCode, err := transform.MinifyCSS(string(source))
        return []byte(cssCode), err
    }
    return source, nil
}
```

Sources: [sui/core/compile.go:163-217]()

## Summary

The SUI Build System provides a comprehensive pipeline for transforming source files into optimized, renderable assets. It handles:

- HTML processing with directives and data binding
- JavaScript/TypeScript and CSS compilation
- Component management and embedding
- Just-In-Time component loading
- Asset management and optimization
- Localization and translation support

This powerful system underpins the entire SUI Framework, enabling efficient, server-rendered interfaces with a component-based architecture.

Sources: [sui/core/build.go](), [sui/core/parser.go](), [sui/core/compile.go](), [sui/storages/local/build.go](), [sui/core/jit.go](), [sui/core/context.go](), [sui/core/types.go](), [sui/core/utils.go]()

---

# Page: Template System and Data Binding

# Template System and Data Binding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/bindata.go](data/bindata.go)
- [sui/api/render.go](sui/api/render.go)
- [sui/api/request.go](sui/api/request.go)
- [sui/api/request_test.go](sui/api/request_test.go)
- [sui/api/sui_test.go](sui/api/sui_test.go)
- [sui/core/build.go](sui/core/build.go)
- [sui/core/cache.go](sui/core/cache.go)
- [sui/core/compile.go](sui/core/compile.go)
- [sui/core/context.go](sui/core/context.go)
- [sui/core/data.go](sui/core/data.go)
- [sui/core/editor.go](sui/core/editor.go)
- [sui/core/event.go](sui/core/event.go)
- [sui/core/injections.go](sui/core/injections.go)
- [sui/core/jit.go](sui/core/jit.go)
- [sui/core/page.go](sui/core/page.go)
- [sui/core/page_test.go](sui/core/page_test.go)
- [sui/core/parser.go](sui/core/parser.go)
- [sui/core/parser_test.go](sui/core/parser_test.go)
- [sui/core/preview.go](sui/core/preview.go)
- [sui/core/request.go](sui/core/request.go)
- [sui/core/script.go](sui/core/script.go)
- [sui/core/sui.go](sui/core/sui.go)
- [sui/core/sui_test.go](sui/core/sui_test.go)
- [sui/core/token.go](sui/core/token.go)
- [sui/core/token_test.go](sui/core/token_test.go)
- [sui/core/translate.go](sui/core/translate.go)
- [sui/core/types.go](sui/core/types.go)
- [sui/core/utils.go](sui/core/utils.go)
- [sui/libsui/index.ts](sui/libsui/index.ts)
- [sui/libsui/utils.ts](sui/libsui/utils.ts)
- [sui/storages/local/build.go](sui/storages/local/build.go)
- [sui/storages/local/build_test.go](sui/storages/local/build_test.go)
- [sui/storages/local/page_render_test.go](sui/storages/local/page_render_test.go)

</details>



## Purpose and Scope

This document describes the SUI framework's template system and data binding mechanism, which enable dynamic content rendering through expression evaluation, control flow statements, and reactive data binding. The system parses HTML templates with special syntax, evaluates expressions, and produces rendered HTML output.

For information about the overall page building process including component assembly and asset compilation, see [Build System and Compilation Pipeline](#4.1). For details about request handling and caching during page rendering, see [Page Rendering and Request Handling](#4.3).

---

## Template Syntax Overview

The SUI template system uses special token delimiters to embed dynamic expressions within HTML:

| Token Type | Syntax | Purpose | Example |
|------------|--------|---------|---------|
| Data Token | `{{ expression }}` | Embed data expressions in text and attributes | `{{ user.name }}` |
| Prop Token | `{% expression %}` | Reference component props (legacy: `[{ }]`) | `{% title %}` |
| Translation | `'::message'` or `"::message"` | Mark translatable strings | `'::Welcome'` |

The system evaluates expressions using the `expr-lang` library, supporting JavaScript-like syntax with access to the data context.

**Sources:** [sui/core/data.go:19-23](), [sui/core/parser.go:14-18]()

---

## Template Parser Architecture

```mermaid
graph TB
    subgraph "Parser Initialization"
        TPInit["TemplateParser<br/>NewTemplateParser()"]
        DataCtx["Data Context<br/>map[string]interface{}"]
        Options["ParserOption<br/>Editor/Debug/Locale"]
    end
    
    subgraph "Parsing Pipeline"
        Render["Render(html)<br/>Entry Point"]
        RenderSel["RenderSelection()<br/>Process Selection"]
        ParseNode["parseNode()<br/>Recursive Traversal"]
    end
    
    subgraph "Node Type Handlers"
        ElementNode["parseElementNode()<br/>Handle Elements"]
        TextNode["parseTextNode()<br/>Handle Text"]
        AttrParse["parseElementAttrs()<br/>Bind Attributes"]
    end
    
    subgraph "Statement Processors"
        ForStmt["forStatementNode()<br/>s:for Loop"]
        IfStmt["ifStatementNode()<br/>s:if Conditional"]
        SetStmt["setStatementNode()<br/>s:set Variable"]
        Component["parseElementComponent()<br/>Component Instance"]
    end
    
    subgraph "Output Generation"
        Replace["replace map<br/>Node Replacements"]
        Fmt["Fmt()<br/>Format Locale"]
        FinalHTML["Final HTML Output"]
    end
    
    TPInit --> DataCtx
    TPInit --> Options
    DataCtx --> Render
    Options --> Render
    
    Render --> RenderSel
    RenderSel --> ParseNode
    
    ParseNode --> ElementNode
    ParseNode --> TextNode
    
    ElementNode --> ForStmt
    ElementNode --> IfStmt
    ElementNode --> SetStmt
    ElementNode --> Component
    ElementNode --> AttrParse
    
    TextNode --> AttrParse
    
    ForStmt --> Replace
    IfStmt --> Replace
    
    Replace --> Fmt
    Fmt --> FinalHTML
    
    style Render fill:#e1f5ff
    style ParseNode fill:#fff4e1
    style DataCtx fill:#e8f5e9
```

The `TemplateParser` in [sui/core/parser.go:18-30]() orchestrates the entire parsing process. It maintains:

- **data**: The `Data` context containing variables accessible in expressions
- **mapping**: Variable mapping for binding tracking
- **sequence**: Counter for unique IDs during rendering
- **errors**: Collection of parsing errors
- **replace**: Map of selections to replacement nodes (for control flow)
- **option**: Parser configuration including editor mode and locale
- **context**: Shared context for component scripts and styles

**Sources:** [sui/core/parser.go:18-117](), [sui/core/types.go:40-61]()

---

## Data Type and Expression Evaluation

```mermaid
graph LR
    subgraph "Data Context Structure"
        DataMap["Data<br/>map[string]interface{}"]
        StdVars["Standard Variables<br/>$payload, $query, $param<br/>$cookie, $url, $theme<br/>$locale, $global"]
        CustomVars["Custom Variables<br/>User-defined data"]
    end
    
    subgraph "Expression Compilation"
        TokenMatch["Token Matching<br/>dataTokens.FindAll()"]
        ExprParse["expr.Compile()<br/>Parse Expression"]
        Program["vm.Program<br/>Compiled Bytecode"]
    end
    
    subgraph "Expression Execution"
        ExecFunc["Data.Exec(stmt)<br/>Execute Expression"]
        VMRun["expr.Run(program)<br/>Runtime Evaluation"]
        TypeCheck["Type Inference<br/>Visitor.Identifiers"]
    end
    
    subgraph "Value Handling"
        StringVal["StringValue<br/>Value, JSON, Error"]
        Replace["Data.Replace()<br/>Token Replacement"]
        JSONCheck["HasJSON()<br/>Check Type"]
    end
    
    DataMap --> StdVars
    DataMap --> CustomVars
    
    StdVars --> TokenMatch
    CustomVars --> TokenMatch
    
    TokenMatch --> ExprParse
    ExprParse --> Program
    Program --> ExecFunc
    
    ExecFunc --> VMRun
    VMRun --> TypeCheck
    
    TypeCheck --> StringVal
    StringVal --> Replace
    Replace --> JSONCheck
    
    style DataMap fill:#e1f5ff
    style Program fill:#fff4e1
    style StringVal fill:#e8f5e9
```

### Data Context

The `Data` type [sui/core/data.go:25]() is a `map[string]interface{}` that holds all variables accessible during template rendering. Standard variables are initialized in [sui/core/request.go:64-88]():

```
$payload  - Request payload data
$query    - URL query parameters
$param    - Route parameters
$cookie   - Cookie values
$url      - URL components (host, path, scheme, domain)
$theme    - Current theme
$locale   - Current locale
$global   - Global template data
$auth     - Authorization information (if available)
```

### Expression Evaluation

The system uses the `expr-lang` library for expression evaluation. The process:

1. **Compilation**: [sui/core/data.go:82-104]() compiles expressions into bytecode programs
2. **Token Normalization**: Strips `{{ }}` and `{% %}` delimiters and handles HTML entities (`&#39;` → `'`, `&#34;` → `"`)
3. **Environment Setup**: Configures the expression environment with the data context and custom functions
4. **Execution**: [sui/core/data.go:108-124]() runs the compiled program and tracks identifier usage

### Custom Functions

The expression environment includes custom functions [sui/core/data.go:48-54]():

| Function | Purpose | Example |
|----------|---------|---------|
| `P_()` | Execute Yao process | `P_('models.user.find', 1)` |
| `True()` | Return boolean true | `True()` |
| `False()` | Return boolean false | `False()` |
| `Empty()` | Check if value is empty | `Empty(user.name)` |

### Value Conversion

The `StringValue` struct [sui/core/data.go:39-46]() handles conversion of expression results to strings:

- **Strings/bytes**: Used directly
- **Numbers/booleans**: Formatted using `fmt.Sprintf`
- **Objects**: Serialized to JSON and marked with `JSON: true` flag

**Sources:** [sui/core/data.go:1-260](), [sui/core/request.go:64-88]()

---

## Control Flow Statements

### Loop Statement (s:for)

```mermaid
graph TB
    subgraph "For Loop Processing"
        ForAttr["s:for Attribute<br/>Expression: items"]
        ForItem["s:for-item Attribute<br/>Default: 'item'"]
        ForIndex["s:for-index Attribute<br/>Default: 'index'"]
    end
    
    subgraph "Execution Flow"
        EvalExpr["Data.Exec(forAttr)<br/>Evaluate Collection"]
        ToArray["toArray()<br/>Convert to Array"]
        CreateScope["Create Loop Scope<br/>data[itemVar] = item<br/>data[indexVar] = idx"]
    end
    
    subgraph "Node Cloning"
        CloneNode["sel.Clone()<br/>Clone Template Node"]
        ParseAttrs["parseElementAttrs()<br/>Process Attributes"]
        ParseChildren["parseNode()<br/>Recursive Parse"]
    end
    
    subgraph "Conditional Logic"
        IfCheck["Check s:if Attribute<br/>on Cloned Node"]
        EvalIf["Data.Exec(ifAttr)<br/>Evaluate Condition"]
        ShowHide["Show/Hide Node<br/>sui-hide attribute"]
    end
    
    subgraph "Output"
        Collect["Collect Item Nodes<br/>itemNodes array"]
        ReplaceOrig["Replace Original<br/>parser.replace[sel]"]
    end
    
    ForAttr --> EvalExpr
    ForItem --> CreateScope
    ForIndex --> CreateScope
    
    EvalExpr --> ToArray
    ToArray --> CreateScope
    
    CreateScope --> CloneNode
    CloneNode --> IfCheck
    
    IfCheck --> EvalIf
    EvalIf --> ShowHide
    ShowHide --> ParseAttrs
    
    ParseAttrs --> ParseChildren
    ParseChildren --> Collect
    
    Collect --> ReplaceOrig
    
    style EvalExpr fill:#e1f5ff
    style CreateScope fill:#fff4e1
    style Collect fill:#e8f5e9
```

The `s:for` statement [sui/core/parser.go:678-764]() iterates over collections:

**Syntax:**
```html
<div s:for="users" s:for-item="user" s:for-index="idx">
  {{ user.name }} ({{ idx }})
</div>
```

**Processing Steps:**

1. **Parse Attributes**: Extract `s:for`, `s:for-item` (default: "item"), `s:for-index` (default: "index")
2. **Evaluate Expression**: Execute the `s:for` expression to get the collection
3. **Convert to Array**: Use `toArray()` [sui/core/parser.go:891-909]() to normalize the collection
4. **Clone and Iterate**: For each item:
   - Clone the template node
   - Set loop variables in data context: `data[itemVar] = item` and `data[indexVar] = idx`
   - Process attributes and child nodes
   - Check any `s:if` conditions on the cloned node
   - Mark node with `s:key-for` and `s:key-for-item-*` attributes
5. **Replace Original**: Collect all item nodes and replace the original loop node

**Editor Mode**: When `parser.option.Editor` is true, the original template node is preserved alongside the generated items for editing purposes.

**Sources:** [sui/core/parser.go:678-764](), [sui/core/parser.go:891-909]()

### Conditional Statement (s:if / s:elif / s:else)

```mermaid
graph TB
    subgraph "Conditional Attributes"
        IfAttr["s:if<br/>Primary Condition"]
        ElifAttr["s:elif<br/>Alternative Conditions"]
        ElseAttr["s:else<br/>Fallback"]
    end
    
    subgraph "Sibling Collection"
        FindSiblings["elseStatementNode()<br/>Find Next Siblings"]
        ElifNodes["Collect s:elif Nodes<br/>elifNodes array"]
        ElseNode["Find s:else Node<br/>elseNode"]
    end
    
    subgraph "Evaluation Cascade"
        EvalIf["Data.Exec(ifAttr)<br/>Check s:if"]
        IfTrue["Result == true"]
        EvalElif["Iterate elifNodes<br/>Data.Exec(elifAttr)"]
        ElifTrue["Result == true"]
        ShowElse["Show elseNode"]
    end
    
    subgraph "Visibility Control"
        HideAll["Hide All Nodes<br/>parser.hide()"]
        ShowMatch["Show Matched Node<br/>parser.show()"]
        ParseAttrs["parseElementAttrs()<br/>on Shown Node"]
    end
    
    IfAttr --> FindSiblings
    ElifAttr --> FindSiblings
    ElseAttr --> FindSiblings
    
    FindSiblings --> ElifNodes
    FindSiblings --> ElseNode
    
    ElifNodes --> HideAll
    ElseNode --> HideAll
    
    HideAll --> EvalIf
    EvalIf --> IfTrue
    
    IfTrue -->|Yes| ShowMatch
    IfTrue -->|No| EvalElif
    
    EvalElif --> ElifTrue
    ElifTrue -->|Yes| ShowMatch
    ElifTrue -->|No| ShowElse
    
    ShowMatch --> ParseAttrs
    ShowElse --> ParseAttrs
    
    style EvalIf fill:#e1f5ff
    style EvalElif fill:#fff4e1
    style ShowMatch fill:#e8f5e9
```

The conditional system [sui/core/parser.go:766-824]() supports if/elif/else chains:

**Syntax:**
```html
<div s:if="user.role == 'admin'">Admin Panel</div>
<div s:elif="user.role == 'moderator'">Moderator Panel</div>
<div s:else>User Panel</div>
```

**Processing Steps:**

1. **Find Related Nodes**: Use `elseStatementNode()` [sui/core/parser.go:826-857]() to collect all sibling `s:elif` and `s:else` nodes with matching `s:key-if` attribute
2. **Hide All Initially**: Mark all conditional nodes with `sui-hide` attribute
3. **Evaluate in Order**:
   - If `s:if` evaluates to true → show that node
   - Else iterate through `s:elif` nodes until one evaluates to true
   - If none match and `s:else` exists → show else node
4. **Process Shown Node**: Parse attributes and mark as parsed

**Key System**: Conditional nodes are grouped using `s:key-if` attributes [sui/core/parser.go:829]() to track related statements across siblings.

**Sources:** [sui/core/parser.go:766-857]()

### Variable Assignment (s:set)

```mermaid
graph LR
    subgraph "Set Attributes"
        SetNode["s:set Element or<br/>set Element"]
        NameAttr["name Attribute<br/>Variable Name"]
        ValueAttr["value Attribute<br/>Expression or Literal"]
    end
    
    subgraph "Evaluation"
        CheckTokens["dataTokens.MatchString()<br/>Check for Tokens"]
        ExecExpr["Data.Exec(valueExp)<br/>Evaluate if Expression"]
        UseRaw["Use Raw String<br/>if No Tokens"]
    end
    
    subgraph "Data Context Update"
        SetVar["data[name] = value<br/>Store in Context"]
        Available["Available to Descendants<br/>in Template Tree"]
    end
    
    SetNode --> NameAttr
    SetNode --> ValueAttr
    
    NameAttr --> CheckTokens
    ValueAttr --> CheckTokens
    
    CheckTokens -->|Has Tokens| ExecExpr
    CheckTokens -->|No Tokens| UseRaw
    
    ExecExpr --> SetVar
    UseRaw --> SetVar
    
    SetVar --> Available
    
    style CheckTokens fill:#e1f5ff
    style SetVar fill:#fff4e1
```

The `s:set` statement [sui/core/parser.go:534-556]() assigns variables that are accessible to descendant nodes:

**Syntax:**
```html
<s:set name="userName" value="{{ user.name }}" />
<div>{{ userName }}</div>

<!-- Or as element -->
<set name="total" value="{{ items.length * price }}" />
```

**Processing:**

1. Extract `name` and `value` attributes
2. If `value` contains `{{ }}` tokens → evaluate as expression
3. Otherwise → use as literal string
4. Store in `data[name]` for access by subsequent nodes

**Sources:** [sui/core/parser.go:534-556]()

---

## Attribute Binding

### Data Binding in Attributes

```mermaid
graph TB
    subgraph "Attribute Processing"
        AttrScan["Scan Node Attributes<br/>node.Attr"]
        SpecialAttr["s:attr-* Attributes<br/>Boolean Conditionals"]
        SpreadOp["... Spread Operator<br/>Merge Object Properties"]
        NormalAttr["Regular Attributes<br/>Data Replacement"]
    end
    
    subgraph "Special Attribute Handling"
        AttrEval["Data.Exec(attrVal)<br/>s:attr-checked, etc"]
        BoolCheck["Check Boolean Result"]
        SetEmpty["Set Attribute with<br/>Empty Value"]
    end
    
    subgraph "Spread Operator"
        GetObj["data[key]<br/>Get Object from Data"]
        IterateProps["Iterate Properties<br/>for name, value"]
        SetEach["Set Each as Attribute<br/>Type-aware"]
    end
    
    subgraph "Normal Binding"
        TokenReplace["Data.Replace(attrVal)<br/>Replace Tokens"]
        JSONDetect["HasJSON(values)<br/>Check for Objects"]
        MarkJSON["Set json-attr-*<br/>Marker Attribute"]
        SetBind["Set s:bind:*<br/>Binding Marker"]
    end
    
    AttrScan --> SpecialAttr
    AttrScan --> SpreadOp
    AttrScan --> NormalAttr
    
    SpecialAttr --> AttrEval
    AttrEval --> BoolCheck
    BoolCheck --> SetEmpty
    
    SpreadOp --> GetObj
    GetObj --> IterateProps
    IterateProps --> SetEach
    
    NormalAttr --> TokenReplace
    TokenReplace --> JSONDetect
    JSONDetect -->|Has Objects| MarkJSON
    MarkJSON --> SetBind
    JSONDetect -->|Primitives Only| SetBind
    
    style TokenReplace fill:#e1f5ff
    style IterateProps fill:#fff4e1
    style MarkJSON fill:#e8f5e9
```

The `parseElementAttrs()` method [sui/core/parser.go:558-637]() processes three types of attribute bindings:

### 1. Boolean Attributes (s:attr-*)

Conditionally add attributes based on boolean expressions:

```html
<input s:attr-checked="user.subscribed" />
<!-- Renders: <input checked /> if user.subscribed is true -->
```

### 2. Spread Operator (...)

Merge all properties from an object as attributes:

```html
<div ...buttonProps />
<!-- If buttonProps = { class: "btn", disabled: true }
     Renders: <div class="btn" disabled="true" /> -->
```

Supported value types [sui/core/parser.go:595-615]():
- **string**: Set as-is
- **bool/int/float64**: Formatted as string
- **null**: Empty string
- **object**: JSON serialized + `json-attr-*` marker

### 3. Token Replacement

Replace `{{ }}` tokens in attribute values:

```html
<a href="/users/{{ user.id }}">Profile</a>
```

The system:
1. Uses `Data.Replace()` [sui/core/data.go:178-192]() to replace all tokens
2. Tracks which variables were used via `StringValue.Identifiers`
3. Sets `json-attr-*="true"` marker if any replaced value is an object
4. Adds `s:bind:attrname` attribute with original binding expression

**Sources:** [sui/core/parser.go:558-637](), [sui/core/data.go:178-260]()

---

## Props System

```mermaid
graph TB
    subgraph "Component Instance"
        InstTag["Component Tag<br/>&lt;MyComponent&gt;"]
        PropAttrs["Props Attributes<br/>title='...' data='...'"]
        TransAttrs["Translation Markers<br/>s:trans-attr-*"]
        Slots["Slot Elements<br/>&lt;slot name='...'&gt;"]
    end
    
    subgraph "Props Parsing"
        ParseProps["parseProps()<br/>Extract Props"]
        PropMap["page.props<br/>map[string]PageProp"]
        PropStruct["PageProp<br/>Key, Val, Exp, Trans"]
    end
    
    subgraph "Props Transfer"
        SetPropAttr["Set prop:* Attributes<br/>on Root Element"]
        SpreadProps["...spread Props<br/>Copy Parent Props"]
        CopySlots["copySlots()<br/>Replace Named Slots"]
        CopyChildren["copyChildren()<br/>Replace &lt;children&gt;"]
    end
    
    subgraph "Props Replacement"
        ReplaceProps["replaceProps()<br/>Recursion on Nodes"]
        PropData["Build Data Context<br/>$props with camelCase keys"]
        TokenMatch["PropTokens.Match<br/>{% propName %}"]
        ReplaceText["Replace in Text Nodes"]
        ReplaceAttrs["Replace in Attributes"]
    end
    
    InstTag --> PropAttrs
    PropAttrs --> ParseProps
    TransAttrs --> ParseProps
    
    ParseProps --> PropMap
    PropMap --> PropStruct
    
    PropStruct --> SetPropAttr
    SetPropAttr --> SpreadProps
    SpreadProps --> CopySlots
    
    Slots --> CopySlots
    CopySlots --> CopyChildren
    
    CopyChildren --> ReplaceProps
    ReplaceProps --> PropData
    PropData --> TokenMatch
    
    TokenMatch --> ReplaceText
    TokenMatch --> ReplaceAttrs
    
    style ParseProps fill:#e1f5ff
    style PropMap fill:#fff4e1
    style ReplaceProps fill:#e8f5e9
```

### Props Definition

The `PageProp` struct [sui/core/types.go:52-58]() represents a single component prop:

```
Key   - Attribute name
Val   - Attribute value (may contain expressions)
Exp   - Boolean flag indicating if value has {{ }} tokens
Trans - Translation key for the value (if translatable)
```

### Props Parsing

When a component instance is encountered, `parseProps()` [sui/core/build.go:437-501]() extracts props:

1. **Iterate Attributes**: Process all attributes on the component tag
2. **Skip Special Attributes**: Ignore `s:*` attributes (except control flow)
3. **Copy Events**: Pass through `s:event*`, `data:`, `json:` attributes
4. **Spread Operator**: Handle `...$props` to copy all parent props
5. **Store Props**: Create `PageProp` entries with expression detection and translation markers

**Prop Attribute Format:**
```html
<MyComponent 
  title="Hello"
  count="{{ items.length }}"
  s:trans-attr-title="key123" />
```

Becomes:
```
prop:title="Hello"
prop:count="{{ items.length }}"
s:trans-attr-prop:title="key123"
```

### Props Access

Inside the component template, props are accessed using prop tokens:

```html
<h1>{% title %}</h1>
<p>Count: {% count %}</p>
```

### Props Replacement

The `replaceProps()` method [sui/core/build.go:503-544]() replaces prop tokens:

1. **Build Props Data**: Create data context with camelCase keys: `$props.title`, `$props.count`
2. **Recursive Processing**: Traverse component DOM tree via `replacePropsNode()`
3. **Text Nodes**: Replace tokens in text content using `replacePropsText()`
4. **Element Attributes**: Replace tokens in attribute values
5. **Translation Tracking**: Collect translation keys for props that were used

**Sources:** [sui/core/build.go:437-599](), [sui/core/types.go:52-58]()

---

## Translation Integration

```mermaid
graph TB
    subgraph "Translation Markers"
        TransStmt["'::message' or \"::message\"<br/>in Templates"]
        TransNode["s:trans-node Attribute<br/>Full Node Translation"]
        TransText["s:trans-text Attribute<br/>Text Token Keys"]
        TransAttr["s:trans-attr-* Attributes<br/>Attribute Token Keys"]
    end
    
    subgraph "Translation Context"
        TransCtx["TranslateContext<br/>page.transCtx"]
        TransList["translations Array<br/>Key, Name, Message, Type"]
        Sequence["sequence Counter<br/>Unique Keys"]
    end
    
    subgraph "Translation Recording"
        TransDoc["TranslateDocument()<br/>Add Markers to DOM"]
        TransScript["translateScript()<br/>Process JS/TS Code"]
        TransFuncRe["__m() Function Regex<br/>Extract Messages"]
    end
    
    subgraph "Locale Loading"
        LocaleFile["__locales/{locale}/{route}.yml"]
        LocaleStruct["Locale Struct<br/>Keys, Messages, ScriptMessages"]
        GlobalLocale["__locales/{locale}/__global.yml<br/>Merge Global"]
    end
    
    subgraph "Runtime Translation"
        ParseLocale["parser.Locale()<br/>Get Locale Config"]
        TransNodeText["transNode()<br/>Replace by Key or Message"]
        TransTextTokens["transText()<br/>Replace ::tokens"]
        FmtFunc["Fmt()<br/>Apply Formatters"]
    end
    
    TransStmt --> TransCtx
    TransNode --> TransCtx
    TransText --> TransCtx
    TransAttr --> TransCtx
    
    TransCtx --> TransList
    TransList --> Sequence
    
    Sequence --> TransDoc
    TransDoc --> TransScript
    TransScript --> TransFuncRe
    
    TransFuncRe --> LocaleFile
    LocaleFile --> LocaleStruct
    LocaleStruct --> GlobalLocale
    
    GlobalLocale --> ParseLocale
    ParseLocale --> TransNodeText
    ParseLocale --> TransTextTokens
    ParseLocale --> FmtFunc
    
    style TransCtx fill:#e1f5ff
    style LocaleStruct fill:#fff4e1
    style TransTextTokens fill:#e8f5e9
```

### Translation Syntax

Three ways to mark translatable content:

1. **Inline Tokens**: `'::Welcome to our site'` or `"::Welcome to our site"`
2. **Node Markers**: `s:trans-node="key123"` for entire element content
3. **Attribute Markers**: `s:trans-attr-title="key456"` for attribute values

### Translation Context

The `TranslateContext` [sui/core/types.go:84-88]() tracks translations during build:

```
sequence     - Incrementing counter for unique keys
translations - Array of Translation structs
```

Each `Translation` [sui/core/types.go:114-121]() contains:

```
Key     - Unique identifier (e.g., "trans_123")
Name    - Attribute name or "text" for text nodes
Message - Original message text
Type    - 'text', 'html', 'attr', or 'script'
```

### Translation Process

**During Build** [sui/core/build.go:106-137]():

1. `TranslateDocument()` traverses the page DOM and assigns markers
2. `translateScript()` [sui/core/translate.go:34-71]() extracts `__m()` calls from scripts
3. Translations are collected in `ctx.translations`
4. Written to `__locales/{locale}/{route}.yml` files

**During Render** [sui/core/parser.go:387-522]():

1. Load `Locale` config for current locale [sui/storages/local/build.go:325-378]()
2. `transNode()` replaces by key lookup, falling back to message lookup
3. `transText()` replaces `::message` tokens with locale translations
4. `Fmt()` applies locale-specific formatting

### Locale Files

Locale structure [sui/core/types.go:123-131]():

```yaml
name: "en-US"
formatter: "en-US"
direction: "ltr"
timezone: "America/New_York"
keys:
  trans_123: "Welcome"
  trans_456: "Click here"
messages:
  "Welcome to our site": "Welcome to our site"
script_messages:
  "Save": "Save"
  "Cancel": "Cancel"
```

**Sources:** [sui/core/translate.go:1-88](), [sui/core/parser.go:387-522](), [sui/core/types.go:84-131](), [sui/storages/local/build.go:325-378]()

---

## Expression Language Details

### Supported Operators

The `expr-lang` library supports standard operators:

| Category | Operators |
|----------|-----------|
| Arithmetic | `+`, `-`, `*`, `/`, `%`, `**` (power) |
| Comparison | `==`, `!=`, `<`, `>`, `<=`, `>=` |
| Logical | `&&`, `||`, `!` |
| String | `+` (concatenation), `matches` (regex), `contains`, `startsWith`, `endsWith` |
| Ternary | `condition ? true : false` |
| Nil Coalescing | `??` |
| Member Access | `.`, `[]` |

### Variable Access

Variables from the data context are accessed directly:

```html
{{ user.name }}
{{ items[0].title }}
{{ $query.page ?? 1 }}
```

### Method Calls

Call methods on objects:

```html
{{ user.getName() }}
{{ items.length }}
{{ name.toUpper() }}
```

### Built-in Functions

Access via custom functions:

```html
{{ P_('models.user.find', userId) }}  <!-- Call Yao process -->
{{ Empty(value) ? 'N/A' : value }}    <!-- Check empty -->
```

**Sources:** [sui/core/data.go:48-175]()

---

## Data Binding Lifecycle

```mermaid
sequenceDiagram
    participant Client as Client Request
    participant Parser as TemplateParser
    participant Data as Data Context
    participant Expr as expr.Compile
    participant Node as HTML Nodes
    
    Client->>Parser: Render(html)
    Parser->>Data: Initialize with request data
    
    loop For Each Node
        Parser->>Node: parseNode(node)
        
        alt Text Node
            Node->>Data: Replace(textContent)
            Data->>Expr: Compile("{{ expression }}")
            Expr->>Data: Execute with context
            Data->>Node: Return string value
            Node->>Node: Set s:bind attribute
        
        else Element Node
            Node->>Data: Replace(attrValue)
            Data->>Expr: Compile expression
            Expr->>Data: Execute
            Data->>Node: Return value
            Node->>Node: Set s:bind:attr, json-attr-*
            
            alt Has s:for
                Node->>Data: Exec(forExpression)
                Data->>Expr: Evaluate collection
                loop For Each Item
                    Node->>Node: Clone & set data
                    Node->>Parser: parseNode(clone)
                end
            end
            
            alt Has s:if
                Node->>Data: Exec(ifExpression)
                Data->>Expr: Evaluate condition
                Node->>Node: Show/hide based on result
            end
        end
    end
    
    Parser->>Client: Return rendered HTML
```

### Binding Markers

After parsing, elements retain binding information for client-side reactivity:

**Text Binding:**
```html
<p s:bind="{{ user.name }}" s:key-text="42">John Doe</p>
```

**Attribute Binding:**
```html
<input s:bind:value="{{ email }}" value="user@example.com" />
<div s:bind:class="{{ theme }}" json-attr-class="true" class='{"dark":true}' />
```

These markers enable the client-side runtime to:
- Track which data variables affect which DOM nodes
- Re-evaluate expressions when data changes
- Update the DOM reactively

**Sources:** [sui/core/parser.go:651-670](), [sui/core/data.go:178-260]()

---

## Performance Considerations

### Expression Compilation Caching

Expressions are compiled to bytecode [sui/core/data.go:82-104](), which is faster than parsing on every evaluation. However, the current implementation does not cache compiled programs across multiple executions of the same expression.

### JSON Type Detection

The system tracks when expression results are objects via the `HasJSON()` check [sui/core/data.go:248-257]() and marks attributes with `json-attr-*` flags. This enables the client runtime to properly parse JSON values.

### Loop Optimization

In editor mode, the original loop template is preserved [sui/core/parser.go:703-706]() to enable re-editing, but this increases DOM size. Production builds omit the template node.

### Visitor Pattern

The `Visitor` pattern [sui/core/data.go:33-72]() traverses the expression AST to extract variable identifiers, enabling dependency tracking without re-parsing.

**Sources:** [sui/core/data.go:33-257](), [sui/core/parser.go:678-764]()

---

## Error Handling

### Expression Errors

When an expression fails to compile or execute:

1. Error is captured in `StringValue.Error` [sui/core/data.go:142-145]()
2. For page rendering: error logged, empty value used
3. For control flow: error added to `parser.errors` [sui/core/parser.go:688-690]()
4. Error displayed in rendered HTML with red border [sui/core/build.go:849-862]()

### Type Conversion Errors

When JSON serialization fails:
- Error stored in `StringValue.Error`
- Logged via `log.Error` [sui/core/build.go:523-525]()
- Replacement continues with remaining tokens

### Undefined Variables

The expression environment uses `expr.AllowUndefinedVariables()` [sui/core/data.go:53](), so undefined variables evaluate to `nil` rather than throwing errors.

**Sources:** [sui/core/data.go:138-175](), [sui/core/parser.go:688-690](), [sui/core/build.go:849-862]()

---

# Page: Page Rendering and Request Handling

# Page Rendering and Request Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sui/api/request.go](sui/api/request.go)
- [sui/api/request_test.go](sui/api/request_test.go)
- [sui/api/sui_test.go](sui/api/sui_test.go)
- [sui/core/cache.go](sui/core/cache.go)
- [sui/core/editor.go](sui/core/editor.go)
- [sui/core/page.go](sui/core/page.go)
- [sui/core/page_test.go](sui/core/page_test.go)
- [sui/core/parser_test.go](sui/core/parser_test.go)
- [sui/core/preview.go](sui/core/preview.go)
- [sui/core/request.go](sui/core/request.go)
- [sui/core/sui.go](sui/core/sui.go)
- [sui/core/sui_test.go](sui/core/sui_test.go)
- [sui/storages/local/build_test.go](sui/storages/local/build_test.go)
- [sui/storages/local/page_render_test.go](sui/storages/local/page_render_test.go)

</details>



This document covers the request processing pipeline, caching architecture, and rendering modes in the SUI framework. It explains how HTTP requests are transformed into rendered HTML through a multi-stage process involving request parsing, security guards, data execution, template rendering, and three-tier caching.

For information about the template parsing and data binding syntax used during rendering, see [Template System and Data Binding](#4.2). For details about the compilation pipeline that prepares pages for rendering, see [Build System and Compilation Pipeline](#4.1). For information about the SUI process API and storage layer, see [API and Storage Layer](#4.4).

## Request Processing Overview

The SUI request processing pipeline transforms incoming HTTP requests into rendered HTML pages through a coordinated sequence of parsing, caching, authorization, data execution, and template rendering stages.

### Request Processing Flow

```mermaid
graph TD
    HTTP["HTTP Request<br/>/path/to/page.sui"]
    NewContext["NewRequestContext()<br/>sui/api/request.go:30"]
    ParserPath["parserPath()<br/>Extract route params"]
    Payload["payload()<br/>Parse body/form data"]
    
    RequestStruct["Request Struct<br/>File + core.Request"]
    
    Render["Request.Render()<br/>sui/api/request.go:86"]
    
    CacheCheck{"GetCache(file)<br/>Compiled page cached?"}
    MakeCache["MakeCache()<br/>Compile page"]
    Guard["Guard(cache)<br/>Security check"]
    
    DataCacheCheck{"Data cache<br/>exists?"}
    ExecData["ExecStringMerge()<br/>Execute data script"]
    
    HTMLCacheCheck{"HTML cache<br/>exists?"}
    ParserRender["TemplateParser.Render()<br/>Parse & render"]
    
    Response["HTML Response<br/>200 OK"]
    
    HTTP --> NewContext
    NewContext --> ParserPath
    NewContext --> Payload
    ParserPath --> RequestStruct
    Payload --> RequestStruct
    
    RequestStruct --> Render
    Render --> CacheCheck
    
    CacheCheck -->|Miss| MakeCache
    CacheCheck -->|Hit| Guard
    MakeCache --> Guard
    
    Guard --> DataCacheCheck
    DataCacheCheck -->|Miss| ExecData
    DataCacheCheck -->|Hit| HTMLCacheCheck
    ExecData --> HTMLCacheCheck
    
    HTMLCacheCheck -->|Miss| ParserRender
    HTMLCacheCheck -->|Hit| Response
    ParserRender --> Response
```

**Sources**: [sui/api/request.go:30-83](), [sui/api/request.go:86-194]()

### Request Context Construction

The `NewRequestContext` function in [sui/api/request.go:30-83]() constructs a request context from the incoming Gin HTTP context. This function performs several key operations:

| Operation | Function | Purpose |
|-----------|----------|---------|
| **Path Parsing** | `parserPath()` | Extracts file path and route parameters from URL |
| **Payload Extraction** | `payload()` | Parses request body based on Content-Type |
| **URL Construction** | Lines 43-80 | Builds normalized URL structure |
| **Session ID** | Lines 55-60 | Extracts session ID from context |

The resulting `Request` structure contains:
- `File`: Physical file path (e.g., `/public/pages/index.sui`)
- `Request`: Core request data including method, query, headers, params, payload
- `context`: Original Gin context for guards and redirects

**Sources**: [sui/api/request.go:30-83](), [sui/api/request.go:358-393](), [sui/api/request.go:395-442]()

## Three-Tier Caching Architecture

The SUI framework implements a sophisticated three-tier caching system to optimize performance at different stages of the rendering pipeline.

### Cache Hierarchy

```mermaid
graph TB
    subgraph "Tier 1: Compiled Page Cache"
        InMemory["In-Memory Map<br/>Caches[file] = *Cache"]
        CacheStruct["Cache Struct<br/>HTML, Data, Config, Script"]
    end
    
    subgraph "Tier 2: Data Cache"
        DataKey["Key: data:requestHash"]
        DataStore["Store Pool<br/>cache.CacheStore"]
        DataTTL["TTL: cache.DataCacheTime"]
    end
    
    subgraph "Tier 3: HTML Cache"
        HTMLKey["Key: page:requestHash:dataHash"]
        HTMLStore["Store Pool<br/>cache.CacheStore"]
        HTMLTTL["TTL: cache.CacheTime"]
    end
    
    Request["Incoming Request"]
    
    Request --> InMemory
    InMemory -->|Cache Miss| Compile["MakeCache()<br/>Compile from source"]
    InMemory -->|Cache Hit| CacheStruct
    
    CacheStruct --> DataKey
    DataKey --> DataStore
    DataStore -->|Miss| ExecData["Execute data script"]
    DataStore -->|Hit| Skip1["Skip data execution"]
    
    Skip1 --> HTMLKey
    ExecData --> HTMLKey
    HTMLKey --> HTMLStore
    HTMLStore -->|Miss| Render["Parse template"]
    HTMLStore -->|Hit| Skip2["Return cached HTML"]
    
    Compile --> InMemory
```

**Sources**: [sui/core/cache.go:1-160](), [sui/api/request.go:88-194]()

### Cache Implementation Details

#### Tier 1: Compiled Page Cache

The compiled page cache stores parsed and prepared page structures in memory. This cache is managed through a channel-based writer to ensure thread safety:

- **Storage**: In-memory map `Caches[file]` in [sui/core/cache.go:39]()
- **Writer**: Goroutine-based writer in [sui/core/cache.go:46-58]()
- **Structure**: `Cache` struct containing HTML, data scripts, config, guards, and backend scripts
- **Operations**: `SetCache()`, `GetCache()`, `RemoveCache()` in [sui/core/cache.go:60-77]()

The cache is populated by `MakeCache()` in [sui/api/request.go:198-301](), which:
1. Reads the `.sui` file from disk
2. Parses HTML document structure
3. Extracts embedded scripts (`config`, `data`, `global`, `imports`)
4. Loads backend JavaScript/TypeScript scripts
5. Stores the compiled structure

**Sources**: [sui/core/cache.go:11-77](), [sui/api/request.go:198-301]()

#### Tier 2: Data Cache

The data cache stores the result of executing data scripts (the dynamic data that populates templates) using a configurable store backend:

- **Key Format**: `data:{requestHash}` where requestHash is computed from request parameters
- **Hash Function**: FNV-64a hash in [sui/core/request.go:107-111]()
- **Storage**: External store (Redis, in-memory, etc.) specified by `cache.CacheStore`
- **TTL**: Configured via `cache.DataCacheTime` from page config
- **Operations**: `GetData()`, `SetData()` in [sui/core/cache.go:101-139]()

The data cache check occurs in [sui/api/request.go:119-131](), where it retrieves cached data including locale and theme settings.

**Sources**: [sui/core/cache.go:101-139](), [sui/api/request.go:113-157](), [sui/core/request.go:107-111]()

#### Tier 3: HTML Cache

The HTML cache stores the final rendered HTML output:

- **Key Format**: `page:{requestHash}:{dataHash}` ensuring unique keys per request+data combination
- **Data Hash**: Computed from the data map in [sui/core/types.go]() (referenced in [sui/api/request.go:160]())
- **Storage**: Same store as data cache
- **TTL**: Configured via `cache.CacheTime` from page config
- **Operations**: `GetHTML()`, `SetHTML()`, `DelHTML()` in [sui/core/cache.go:84-159]()

The HTML cache check occurs in [sui/api/request.go:161-166](), returning immediately if found.

**Sources**: [sui/core/cache.go:84-159](), [sui/api/request.go:159-194]()

### Cache Invalidation

Cache can be disabled via query parameters or headers:
- Query: `__debug` or `__sui_disable_cache`
- Header: `Cache-Control: no-cache`

Detection occurs in [sui/core/request.go:55-61]() via the `DisableCache()` method.

**Sources**: [sui/core/request.go:54-61](), [sui/api/request.go:90-92]()

## Rendering Modes

The SUI framework supports three distinct rendering modes, each optimized for different use cases: production server-side rendering, editor mode for development, and preview mode for testing.

### Rendering Mode Comparison

| Mode | Entry Point | Use Case | Output Format | Cache Strategy |
|------|-------------|----------|---------------|----------------|
| **SSR** | `Render()` | Production serving | Full HTML document | Three-tier caching |
| **Editor** | `EditorRender()` | Development/editing | Separated HTML/CSS/JS + metadata | No caching |
| **Preview** | `PreviewRender()` | Testing/validation | HTML with iframe communication | No caching |

### Server-Side Rendering (Production)

```mermaid
graph LR
    Request["Request.Render()"]
    Cache["Check 3-tier cache"]
    Guard["Execute guard"]
    Data["Execute data scripts"]
    Parse["TemplateParser.Render()"]
    HTML["Complete HTML"]
    
    Request --> Cache
    Cache --> Guard
    Guard --> Data
    Data --> Parse
    Parse --> HTML
```

The primary production rendering mode is implemented in [sui/api/request.go:86-194](). The process:

1. **Cache Lookup**: Checks compiled page cache via `GetCache(r.File)` 
2. **Guard Execution**: Runs security guards to authorize access
3. **Data Cache Check**: Looks for cached data at key `data:{requestHash}`
4. **Data Execution**: If not cached, executes data scripts via `ExecStringMerge()`
5. **HTML Cache Check**: Looks for cached HTML at key `page:{requestHash}:{dataHash}`
6. **Template Rendering**: If not cached, parses template via `TemplateParser.Render()`
7. **Cache Storage**: Saves data and HTML to cache stores asynchronously

The rendering uses `ParserOption` in [sui/api/request.go:170-180]() to configure theme, locale, debug mode, and other settings.

**Sources**: [sui/api/request.go:86-194]()

### Editor Mode Rendering

```mermaid
graph TB
    EditorRender["Page.EditorRender()"]
    Config["GetConfig()"]
    Scripts["GlobalScripts()"]
    Styles["GlobalStyles()"]
    Build["Page.Build()<br/>SSR + IgnoreDocument"]
    Mock["NewRequestMock()"]
    Exec["Execute data scripts"]
    Parse["TemplateParser.Render()"]
    Response["ResponseEditorRender<br/>HTML/CSS/Scripts/Styles"]
    
    EditorRender --> Config
    EditorRender --> Scripts
    EditorRender --> Styles
    EditorRender --> Mock
    Mock --> Build
    Build --> Exec
    Exec --> Parse
    Config --> Response
    Scripts --> Response
    Styles --> Response
    Parse --> Response
```

Editor mode is implemented in [sui/core/editor.go:8-101]() and returns a structured response suitable for development tools. Key characteristics:

- **Separated Concerns**: Returns HTML, CSS, and script/style lists separately
- **Mock Request**: Uses `NewRequestMock()` from page config to simulate requests
- **Build Options**: Uses `BuildOption{SSR: true, IgnoreAssetRoot: true, IgnoreDocument: true, WithWrapper: true, KeepPageTag: true}`
- **Global Assets**: Extracts global scripts and styles from document via `GlobalScripts()` and `GlobalStyles()` in [sui/core/editor.go:170-214]()
- **Warning Collection**: Accumulates warnings from build and data execution
- **Save Prevention**: Injects JavaScript to block Ctrl+S/Cmd+S in [sui/core/editor.go:69-78]()

The response structure `ResponseEditorRender` contains:
- `HTML`: Rendered page HTML
- `CSS`: Page-specific CSS code
- `Scripts`: Array of global script URLs
- `Styles`: Array of global stylesheet URLs
- `Warnings`: Array of error/warning messages
- `Config`: Page configuration with rendered metadata

**Sources**: [sui/core/editor.go:8-101](), [sui/core/editor.go:169-214]()

### Preview Mode Rendering

Preview mode in [sui/core/preview.go:8-92]() renders pages for testing with special features:

- **Iframe Communication**: Adds `postMessage` script to communicate height to parent frame
- **Asset URLs**: Uses dynamic asset URLs like `/api/__yao/sui/v1/{suiID}/asset/{templateID}/@assets`
- **Warning Display**: Renders warnings directly in the page HTML
- **Mock Request**: Uses configured mock request data
- **Parser Option**: Uses `ParserOption{Preview: true}` for preview-specific behavior

The iframe height communication script in [sui/core/preview.go:38-60]() posts messages to the parent window using the referer URL as the target origin.

**Sources**: [sui/core/preview.go:8-92]()

## Security Guard System

Security guards control access to pages through a configurable authorization system that can perform checks and optionally redirect unauthorized users.

### Guard Execution Flow

```mermaid
graph TD
    Guard["Guard(cache)<br/>sui/api/request.go:304"]
    
    CheckGuard{"Guard<br/>configured?"}
    
    BuiltIn{"Built-in<br/>guard?"}
    GuardsMap["Guards[name]<br/>Registered functions"]
    ExecuteBuiltIn["Execute guard function"]
    
    ProcessGuard["processGuard(name)<br/>Custom process"]
    
    CheckRedirect{"GuardRedirect<br/>configured?"}
    ExecDataForRedirect["Execute data scripts"]
    ReplaceVars["data.Replace(redirect)"]
    Return302["Return 302 redirect"]
    
    Return403["Return 403 Forbidden"]
    Return200["Return 200 OK"]
    
    Guard --> CheckGuard
    CheckGuard -->|No guard| Return200
    CheckGuard -->|Guard set| BuiltIn
    
    BuiltIn -->|Yes| GuardsMap
    BuiltIn -->|No| ProcessGuard
    
    GuardsMap --> ExecuteBuiltIn
    
    ExecuteBuiltIn -->|Error| CheckRedirect
    ExecuteBuiltIn -->|Success| Return200
    
    ProcessGuard -->|Error| Return403
    ProcessGuard -->|Success| Return200
    
    CheckRedirect -->|Yes| ExecDataForRedirect
    CheckRedirect -->|No| Return403
    
    ExecDataForRedirect --> ReplaceVars
    ReplaceVars --> Return302
```

**Sources**: [sui/api/request.go:304-356]()

### Guard Configuration

Guards are configured in the page config via `<script name="config" type="json">` in [sui/api/request.go:219-245](). The guard configuration supports two formats:

1. **Simple Guard**: `"guard": "cookie-jwt"` - Returns 403 on failure
2. **Guard with Redirect**: `"guard": "cookie-jwt:/login"` - Redirects to URL on failure

The guard string is parsed in [sui/api/request.go:233-238](), splitting on `:` to separate guard name from redirect URL.

### Built-in Guards

Built-in guards are stored in the `Guards` map (registered elsewhere in the codebase) and are function-based authorization checks. When a built-in guard fails:

1. **Redirect Path** (if `GuardRedirect` is set):
   - Execute data scripts to populate redirect URL variables
   - Execute global data scripts
   - Replace variables in redirect URL using `data.Replace()` 
   - Return 302 with the redirect URL

2. **Error Path** (if no redirect):
   - Return 403 Forbidden with error message

The guard execution with redirect handling is implemented in [sui/api/request.go:312-345]().

### Custom Process Guards

Custom guards can be implemented as processes (invoked via `processGuard()` which is not shown in the provided files but referenced in [sui/api/request.go:349]()). These guards return errors on authorization failure, which are converted to 403 responses.

**Sources**: [sui/api/request.go:304-356](), [sui/api/request.go:219-245]()

## Data Execution Pipeline

The data execution pipeline transforms declarative data scripts into concrete values by resolving variables, executing processes, and calling backend scripts.

### Data Execution Process

```mermaid
graph TB
    ExecStringMerge["ExecStringMerge(data, raw)<br/>sui/core/request.go:114"]
    Parse["jsoniter.Unmarshal"]
    ExecMap["Exec(map)<br/>Process each key"]
    
    CheckPrefix{"Key starts<br/>with '$'?"}
    CallProcess["call(value)<br/>Execute process"]
    RemoveDollar["Move to key without $"]
    
    ExecValue["execValue(value)<br/>Resolve value"]
    
    CheckString{"Is string<br/>with '$'?"}
    
    BuiltInVar{"Built-in var?<br/>$query, $param, etc"}
    ExtractVar["Extract from request"]
    
    ProcessCall["call(process)<br/>Execute process/script"]
    
    RecurseArray["Recurse for arrays"]
    RecurseMap["Recurse for maps"]
    
    Return["Return resolved data"]
    
    ExecStringMerge --> Parse
    Parse --> ExecMap
    
    ExecMap --> CheckPrefix
    CheckPrefix -->|Yes| CallProcess
    CheckPrefix -->|No| ExecValue
    
    CallProcess --> RemoveDollar
    RemoveDollar --> ExecMap
    
    ExecValue --> CheckString
    CheckString -->|Yes| BuiltInVar
    CheckString -->|No| RecurseArray
    
    BuiltInVar -->|Yes| ExtractVar
    BuiltInVar -->|No| ProcessCall
    
    RecurseArray --> RecurseMap
    RecurseMap --> ExecMap
    
    ExecMap --> Return
```

**Sources**: [sui/core/request.go:114-170](), [sui/core/request.go:172-274]()

### Variable Resolution

The `execValue()` method in [sui/core/request.go:172-274]() resolves different types of values:

| Pattern | Source | Example | Line Reference |
|---------|--------|---------|----------------|
| `$query.{key}` | URL query parameters | `$query.page` | [176-182]() |
| `$url.{field}` | URL components | `$url.path` | [184-200]() |
| `$header.{name}` | HTTP headers | `$header.Content-Type` | [202-208]() |
| `$param.{name}` | Route parameters | `$param.id` | [210-216]() |
| `$payload.{key}` | Request body | `$payload.name` | [218-224]() |
| `${process}` | Process call | `$models.user.Get` | [226-233]() |

For array and map values, the function recurses to process nested structures in [sui/core/request.go:236-269]().

### Process Calling

The `call()` method in [sui/core/request.go:276-327]() executes processes and backend scripts:

**Backend Scripts** (prefixed with `@`):
- Detected via `strings.HasPrefix(processName, "@")` in [sui/core/request.go:304]()
- Method name extracted by removing `@` prefix
- Executed via `r.Script.Call(r, method, processArgs...)` in [sui/core/request.go:306]()
- Script pointer is set in request via `r.Request.Script = c.Script` in [sui/api/request.go:136]()

**Process Calls**:
- Created via `process.Of(processName, processArgs...)` in [sui/core/request.go:313]()
- Session ID attached if available via `process.WithSID(r.Sid)` in [sui/core/request.go:318-320]()
- Executed via `process.Exec()` in [sui/core/request.go:322]()

Arguments are parsed and resolved via `parseArgs()` in [sui/core/request.go:329-393](), which:
- Creates a dotted map of request data
- Resolves `$` prefixed argument variables
- Handles special cases for query/header arrays

**Sources**: [sui/core/request.go:276-327](), [sui/core/request.go:329-393]()

### Data Preparation

The `NewData()` method in [sui/core/request.go:64-88]() creates the initial data context for template rendering:

```
{
  "$payload": request.Payload,
  "$query": request.Query,
  "$param": request.Params,
  "$cookie": cookies,
  "$url": request.URL.Map(),
  "$theme": theme from cookies,
  "$locale": locale from cookies,
  "$timezone": system timezone,
  "$direction": "ltr",
  "$auth": request.Authorized (if present)
}
```

Theme and locale are extracted from cookies in [sui/core/request.go:66-69]() using helper functions `GetTheme()` and `GetLocale()` in [sui/core/request.go:91-104]().

**Sources**: [sui/core/request.go:64-88](), [sui/core/request.go:91-104]()

## Request Hash and Cache Keys

The caching system uses hash-based keys to uniquely identify requests and their corresponding data/HTML outputs.

### Hash Generation

The `Hash()` method in [sui/core/request.go:107-111]() generates a unique identifier for requests:

```
FNV-64a hash of the entire request structure → hexadecimal string
```

This hash is used as the basis for cache keys:
- **Data Cache Key**: `data:{requestHash}` in [sui/api/request.go:115]()
- **HTML Cache Key**: `page:{requestHash}:{dataHash}` in [sui/api/request.go:160]()

The data hash is computed from the data map content via `data.Hash()` to ensure HTML is re-rendered when data changes even if the request is identical.

**Sources**: [sui/core/request.go:107-111](), [sui/api/request.go:115](), [sui/api/request.go:160]()

## Page Compilation (MakeCache)

The `MakeCache()` method in [sui/api/request.go:198-301]() compiles source `.sui` files into cached structures ready for rendering.

### Compilation Steps

```mermaid
graph TD
    MakeCache["MakeCache()"]
    Read["application.App.Read(file)"]
    NewDoc["NewDocument(content)"]
    
    FindConfig["Find script[name=config]"]
    ParseConfig["Parse JSON config"]
    ExtractGuard["Extract guard + redirect"]
    ExtractCache["Extract cache settings"]
    
    FindData["Find script[name=data]"]
    ExtractData["Extract data text"]
    
    FindGlobal["Find script[name=global]"]
    ExtractGlobal["Extract global text"]
    
    FindImports["Find script[name=imports]"]
    ParseImports["Parse imports JSON"]
    
    DocHTML["doc.Html()"]
    LoadScript["LoadScript(file, true)"]
    
    CreateCache["Create Cache struct"]
    SetCache["SetCache(file, cache)"]
    
    MakeCache --> Read
    Read --> NewDoc
    NewDoc --> FindConfig
    
    FindConfig --> ParseConfig
    ParseConfig --> ExtractGuard
    ExtractGuard --> ExtractCache
    ExtractCache --> FindData
    
    FindData --> ExtractData
    ExtractData --> FindGlobal
    
    FindGlobal --> ExtractGlobal
    ExtractGlobal --> FindImports
    
    FindImports --> ParseImports
    ParseImports --> DocHTML
    DocHTML --> LoadScript
    
    LoadScript --> CreateCache
    CreateCache --> SetCache
```

**Sources**: [sui/api/request.go:198-301]()

### Script Extraction

The compilation process extracts several embedded scripts from the HTML document:

| Script Name | Purpose | Lines | Removed from HTML? |
|-------------|---------|-------|-------------------|
| `config` | Page configuration (guard, cache, title) | [219-245]() | Yes |
| `data` | Dynamic data script | [247-252]() | Yes |
| `global` | Global data script | [254-259]() | Yes |
| `imports` | Component imports | [261-270]() | Yes |

Each script is found via `doc.Find("script[name=...]")` and removed via `.Remove()` so the final HTML doesn't contain these internal scripts.

### Cache Structure

The resulting `Cache` structure in [sui/api/request.go:284-297]() contains:

- `Data`: Serialized data script JSON
- `Global`: Serialized global data script JSON  
- `HTML`: Cleaned HTML (scripts removed)
- `Guard`: Guard name
- `GuardRedirect`: Optional redirect URL
- `Config`: Serialized config JSON
- `CacheStore`: Store name for data/HTML caching
- `Root`: Asset root path
- `CacheTime`: HTML cache TTL
- `DataCacheTime`: Data cache TTL
- `Script`: Backend script executor
- `Imports`: Component import map

This cache is stored asynchronously via `go core.SetCache(r.File, cache)` in [sui/api/request.go:299]().

**Sources**: [sui/api/request.go:198-301](), [sui/api/request.go:284-297]()

---

# Page: API and Storage Layer

# API and Storage Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sui/api/api.go](sui/api/api.go)
- [sui/api/process.go](sui/api/process.go)
- [sui/api/process_test.go](sui/api/process_test.go)
- [sui/core/block.go](sui/core/block.go)
- [sui/core/component.go](sui/core/component.go)
- [sui/core/interfaces.go](sui/core/interfaces.go)
- [sui/storages/azure/azure.go](sui/storages/azure/azure.go)
- [sui/storages/local/block.go](sui/storages/local/block.go)
- [sui/storages/local/block_test.go](sui/storages/local/block_test.go)
- [sui/storages/local/component.go](sui/storages/local/component.go)
- [sui/storages/local/component_test.go](sui/storages/local/component_test.go)
- [sui/storages/local/local.go](sui/storages/local/local.go)
- [sui/storages/local/local_test.go](sui/storages/local/local_test.go)
- [sui/storages/local/page.go](sui/storages/local/page.go)
- [sui/storages/local/page_test.go](sui/storages/local/page_test.go)
- [sui/storages/local/template.go](sui/storages/local/template.go)
- [sui/storages/local/template_test.go](sui/storages/local/template_test.go)
- [sui/storages/local/types.go](sui/storages/local/types.go)

</details>



This document describes the SUI process API, HTTP endpoints, storage abstraction layer, and storage implementations. The API layer provides programmatic access to SUI operations such as template management, page editing, and asset handling. The storage layer abstracts data persistence across multiple backends, with the local filesystem being the primary implementation.

For information about the page build and compilation process, see [Build System and Compilation Pipeline](#4.1). For request handling and caching strategies, see [Page Rendering and Request Handling](#4.3).

---

## Process API Registry

The SUI framework exposes all operations through a comprehensive process API registered in the `sui` namespace. Processes can be invoked from JavaScript, flows, or other Go code. The system registers 40+ distinct process handlers organized into functional groups.

**Process API Architecture**

```mermaid
graph TB
    subgraph "Process Registration"
        Init["init()"]
        Register["process.RegisterGroup"]
    end
    
    subgraph "Template Operations"
        TplGet["sui.template.get"]
        TplFind["sui.template.find"]
        TplAsset["sui.template.asset"]
        TplUpload["sui.template.assetupload"]
    end
    
    subgraph "Page Operations"
        PageTree["sui.page.tree"]
        PageGet["sui.page.get"]
        PageSave["sui.page.save"]
        PageTemp["sui.page.savetemp"]
        PageCreate["sui.page.create"]
        PageDup["sui.page.duplicate"]
        PageRename["sui.page.rename"]
        PageRemove["sui.page.remove"]
        PageExist["sui.page.exist"]
    end
    
    subgraph "Editor Operations"
        EditorRender["sui.editor.render"]
        EditorSource["sui.editor.source"]
        EditorRenderTemp["sui.editor.renderaftersavetemp"]
        EditorSourceTemp["sui.editor.sourceaftersavetemp"]
    end
    
    subgraph "Build Operations"
        BuildAll["sui.build.all"]
        BuildPage["sui.build.page"]
        TransAll["sui.trans.all"]
        TransPage["sui.trans.page"]
    end
    
    subgraph "Asset Operations"
        BlockGet["sui.block.get"]
        BlockFind["sui.block.find"]
        CompGet["sui.component.get"]
        CompFind["sui.component.find"]
        MediaSearch["sui.media.search"]
    end
    
    Init --> Register
    Register --> TplGet
    Register --> TplFind
    Register --> TplAsset
    Register --> TplUpload
    Register --> PageTree
    Register --> PageGet
    Register --> PageSave
    Register --> PageTemp
    Register --> PageCreate
    Register --> PageDup
    Register --> PageRename
    Register --> PageRemove
    Register --> PageExist
    Register --> EditorRender
    Register --> EditorSource
    Register --> EditorRenderTemp
    Register --> EditorSourceTemp
    Register --> BuildAll
    Register --> BuildPage
    Register --> TransAll
    Register --> TransPage
    Register --> BlockGet
    Register --> BlockFind
    Register --> CompGet
    Register --> CompFind
    Register --> MediaSearch
```

Sources: [sui/api/process.go:19-75]()

### Process Handler Categories

The process API is organized into the following functional categories:

| Category | Processes | Purpose |
|----------|-----------|---------|
| **Settings** | `sui.setting` | Get SUI configuration |
| **Templates** | `sui.template.get`, `sui.template.find`, `sui.template.asset`, `sui.template.assetupload` | Manage template metadata and assets |
| **Pages** | `sui.page.tree`, `sui.page.get`, `sui.page.save`, `sui.page.savetemp`, `sui.page.create`, `sui.page.duplicate`, `sui.page.rename`, `sui.page.remove`, `sui.page.exist`, `sui.page.asset` | Page CRUD operations |
| **Blocks** | `sui.block.get`, `sui.block.find`, `sui.block.media`, `sui.block.export` | Manage reusable blocks |
| **Components** | `sui.component.get`, `sui.component.find` | Manage custom components |
| **Locale/Theme** | `sui.locale.get`, `sui.theme.get` | Get available locales and themes |
| **Editor** | `sui.editor.render`, `sui.editor.source`, `sui.editor.renderaftersavetemp`, `sui.editor.sourceaftersavetemp` | Editor-specific rendering |
| **Preview** | `sui.preview.render` | Preview page rendering |
| **Media** | `sui.media.search` | Search and manage media assets |
| **Build** | `sui.build.all`, `sui.build.page`, `sui.trans.all`, `sui.trans.page` | Build and translation operations |
| **Internal** | `sui.render`, `sui.run` | Internal rendering (use template.render instead) |

Sources: [sui/api/process.go:20-74]()

### Common Process Patterns

All process handlers follow a consistent pattern:

1. **Validation**: `process.ValidateArgNums(n)` ensures correct argument count
2. **SUI Retrieval**: `get(process)` retrieves the SUI instance by ID from first argument
3. **Template Retrieval**: `sui.GetTemplate(id)` retrieves template by ID
4. **Operation**: Execute the specific operation (get, save, delete, etc.)
5. **Error Handling**: Use `exception.New().Throw()` for error propagation

**Example Process Handler Flow**

```mermaid
graph LR
    Call["Process Call"] --> Validate["ValidateArgNums"]
    Validate --> GetSUI["get(process)"]
    GetSUI --> GetTemplate["sui.GetTemplate(id)"]
    GetTemplate --> Operation["Execute Operation"]
    Operation --> Return["Return Result"]
    
    Validate -.error.-> Exception["exception.Throw()"]
    GetSUI -.error.-> Exception
    GetTemplate -.error.-> Exception
    Operation -.error.-> Exception
```

Sources: [sui/api/process.go:113-133](), [sui/api/process.go:1113-1120]()

---

## HTTP API Layer

The SUI HTTP API is minimal by design, exposing only two public endpoints. The commented-out routes in the DSL indicate that developers should invoke the process API directly rather than through HTTP endpoints.

**HTTP API Definition**

```mermaid
graph TB
    subgraph "HTTP Endpoints"
        Render["POST /__yao/sui/v1/render/*route"]
        Run["POST /__yao/sui/v1/run/*route"]
    end
    
    subgraph "Process Mapping"
        RenderProc["sui.Render"]
        RunProc["sui.Run"]
    end
    
    subgraph "Input Mapping"
        RenderInput[":context, $param.route, :payload"]
        RunInput[":context, $param.route, :payload"]
    end
    
    Render --> RenderProc
    Run --> RunProc
    RenderProc --> RenderInput
    RunProc --> RunInput
    
    style Render fill:#f9f9f9
    style Run fill:#f9f9f9
```

Sources: [sui/api/api.go:5-265]()

### Endpoint Details

| Endpoint | Method | Guard | Process | Purpose |
|----------|--------|-------|---------|---------|
| `/render/*route` | POST | - (public) | `sui.Render` | Render frontend page with SSR |
| `/run/*route` | POST | - (public) | `sui.Run` | Execute backend script with API prefix |

The `guard: "-"` indicates these endpoints are publicly accessible without JWT authentication. The actual authentication and authorization logic is handled within the rendering process based on page configuration.

Sources: [sui/api/api.go:13-32]()

### API Registration

The API is registered using the `api.LoadSource` function during system initialization:

```go
func registerAPI() error {
    _, err := api.LoadSource("<sui.v1>.yao", dsl, "sui.v1")
    return err
}
```

Sources: [sui/api/api.go:267-270]()

---

## Storage Abstraction Layer

The storage layer defines a set of interfaces that abstract data persistence operations. This allows SUI to support multiple storage backends (local filesystem, cloud storage, etc.) through a consistent API.

**Storage Interface Hierarchy**

```mermaid
graph TB
    subgraph "Core Interfaces"
        SUI["SUI Interface"]
        ITemplate["ITemplate Interface"]
        IPage["IPage Interface"]
        IBlock["IBlock Interface"]
        IComponent["IComponent Interface"]
    end
    
    subgraph "SUI Methods"
        SUISettings["Setting() (*Setting, error)"]
        SUITemplates["GetTemplates() ([]ITemplate, error)"]
        SUITemplate["GetTemplate(name) (ITemplate, error)"]
        SUIUpload["UploadTemplate(src, dst) (ITemplate, error)"]
        SUIPublic["GetPublic() *Public"]
    end
    
    subgraph "ITemplate Methods"
        TplPages["Pages() ([]IPage, error)"]
        TplPageTree["PageTree(route) ([]*PageTreeNode, error)"]
        TplPage["Page(route) (IPage, error)"]
        TplBlocks["Blocks() ([]IBlock, error)"]
        TplComponents["Components() ([]IComponent, error)"]
        TplAsset["Asset(file, w, h) (*Asset, error)"]
        TplBuild["Build(option) ([]string, error)"]
    end
    
    subgraph "IPage Methods"
        PageLoad["Load() error"]
        PageSave["Save(request) error"]
        PageSaveAs["SaveAs(route, setting) (IPage, error)"]
        PageRemove["Remove() error"]
        PageRender["EditorRender() (*ResponseEditorRender, error)"]
        PageBuild["Build(ctx, option) ([]string, error)"]
    end
    
    SUI --> SUISettings
    SUI --> SUITemplates
    SUI --> SUITemplate
    SUI --> SUIUpload
    SUI --> SUIPublic
    
    ITemplate --> TplPages
    ITemplate --> TplPageTree
    ITemplate --> TplPage
    ITemplate --> TplBlocks
    ITemplate --> TplComponents
    ITemplate --> TplAsset
    ITemplate --> TplBuild
    
    IPage --> PageLoad
    IPage --> PageSave
    IPage --> PageSaveAs
    IPage --> PageRemove
    IPage --> PageRender
    IPage --> PageBuild
```

Sources: [sui/core/interfaces.go:22-105]()

### SUI Interface

The `SUI` interface represents a top-level SUI instance and provides methods for accessing templates and configuration:

```go
type SUI interface {
    Setting() (*Setting, error)
    GetTemplates() ([]ITemplate, error)
    GetTemplate(name string) (ITemplate, error)
    UploadTemplate(src string, dst string) (ITemplate, error)
    WithSid(sid string)
    GetSid() string
    PublicRootMatcher() *Matcher
    GetPublic() *Public
    PublicRootWithSid(sid string) (string, error)
    PublicRoot(data map[string]any) (string, error)
}
```

Sources: [sui/core/interfaces.go:22-33]()

### ITemplate Interface

The `ITemplate` interface defines operations on a template, including page management, asset handling, and build operations:

```go
type ITemplate interface {
    Pages() ([]IPage, error)
    PageTree(route string) ([]*PageTreeNode, error)
    Page(route string) (IPage, error)
    PageExist(route string) bool
    CreatePage(html string) IPage
    CreateEmptyPage(route string, setting *PageSetting) (IPage, error)
    RemovePage(route string) error
    GetPageFromAsset(asset string) (IPage, error)
    
    Blocks() ([]IBlock, error)
    Block(name string) (IBlock, error)
    
    Components() ([]IComponent, error)
    Component(name string) (IComponent, error)
    
    Assets() []string
    Asset(file string, width, height uint) (*Asset, error)
    AssetUpload(reader io.Reader, name string) (string, error)
    
    MediaSearch(query url.Values, page int, pageSize int) (MediaSearchResult, error)
    
    Build(option *BuildOption) ([]string, error)
    Trans(option *BuildOption) ([]string, error)
}
```

Sources: [sui/core/interfaces.go:36-74]()

### IPage Interface

The `IPage` interface defines operations on a page, including loading, saving, rendering, and building:

```go
type IPage interface {
    Load() error
    Get() *Page
    Save(request *RequestSource) error
    SaveTemp(request *RequestSource) error
    SaveAs(route string, setting *PageSetting) (IPage, error)
    Remove() error
    
    EditorRender() (*ResponseEditorRender, error)
    EditorPageSource() SourceData
    EditorScriptSource() SourceData
    EditorStyleSource() SourceData
    EditorDataSource() SourceData
    
    PreviewRender(referer string) (string, error)
    
    AssetScript() (*Asset, error)
    AssetStyle() (*Asset, error)
    
    Build(globalCtx *GlobalBuildContext, option *BuildOption) ([]string, error)
}
```

Sources: [sui/core/interfaces.go:77-105]()

---

## Local Filesystem Storage

The local filesystem storage is the primary implementation of the storage abstraction layer. It stores templates, pages, and assets directly in the filesystem using the `gou/fs` abstraction.

**Local Storage Architecture**

```mermaid
graph TB
    subgraph "Storage Root"
        Root["/data/sui/templates"]
    end
    
    subgraph "Template Structure"
        TplDir["/{template-id}/"]
        TplConfig["template.json"]
        TplDoc["__document.html"]
        TplData["__data.json"]
        TplBuild["__build.backend.ts"]
        
        Assets["__assets/"]
        Blocks["__blocks/"]
        Components["__components/"]
        Locales["__locales/"]
        
        Pages["/{page-route}/"]
    end
    
    subgraph "Page Structure"
        PageHTML["{name}.html"]
        PageCSS["{name}.css"]
        PageJS["{name}.js"]
        PageTS["{name}.ts"]
        PageData["{name}.json"]
        PageConfig["{name}.config"]
        PageTmp[".tmp/{uid}/"]
    end
    
    subgraph "Asset Structure"
        AssetUpload["upload/{date}/{uuid}.ext"]
        AssetCache[".cache/{w}x{h}/..."]
    end
    
    Root --> TplDir
    TplDir --> TplConfig
    TplDir --> TplDoc
    TplDir --> TplData
    TplDir --> TplBuild
    TplDir --> Assets
    TplDir --> Blocks
    TplDir --> Components
    TplDir --> Locales
    TplDir --> Pages
    
    Pages --> PageHTML
    Pages --> PageCSS
    Pages --> PageJS
    Pages --> PageTS
    Pages --> PageData
    Pages --> PageConfig
    Pages --> PageTmp
    
    Assets --> AssetUpload
    Assets --> AssetCache
```

Sources: [sui/storages/local/local.go:17-64](), [sui/storages/local/page.go:296-337](), [sui/storages/local/template.go:356-368]()

### Local Storage Initialization

The `Local` struct implements the `SUI` interface and manages access to the filesystem:

```go
type Local struct {
    root string              // Template root path
    fs   fs.FileSystem       // Filesystem abstraction
    *core.DSL               // SUI configuration
}

func New(dsl *sui.DSL) (*Local, error) {
    templateRoot := "/data/sui/templates"
    if dsl.Storage.Option != nil && dsl.Storage.Option["root"] != nil {
        templateRoot = dsl.Storage.Option["root"].(string)
    }
    
    dataFS, err := fs.Get("system")
    if err != nil {
        return nil, err
    }
    
    return &Local{
        root: templateRoot,
        fs:   dataFS,
        DSL:  dsl,
    }, nil
}
```

Sources: [sui/storages/local/types.go:8-13](), [sui/storages/local/local.go:17-64]()

### Template Discovery and Loading

The system discovers templates by scanning subdirectories in the template root. Each directory is treated as a template if it contains valid configuration:

**Template Loading Flow**

```mermaid
graph LR
    GetTemplates["GetTemplates()"] --> ReadDir["ReadDir(root)"]
    ReadDir --> Iterator["For each dir"]
    Iterator --> IsDir{"IsDir?"}
    IsDir -->|Yes| GetTemplate["getTemplateFrom(dir)"]
    IsDir -->|No| Skip["Skip"]
    GetTemplate --> LoadConfig["Load template.json"]
    LoadConfig --> LoadDoc["Load __document.html"]
    LoadDoc --> LoadData["Load __data.json"]
    LoadData --> LoadScript["Load __build.backend.ts"]
    LoadScript --> Return["Return Template"]
```

Sources: [sui/storages/local/local.go:66-89](), [sui/storages/local/local.go:109-167]()

Template configuration is loaded from `template.json`:

```go
type Template struct {
    Root    string                  // Filesystem path
    local   *Local                  // Parent storage
    locales []core.SelectOption     // Cached locales
    loaded  map[string]core.IPage   // Loaded pages cache
    *core.Template                  // Template metadata
}
```

The system loads additional template files:
- `__document.html` - Base HTML document template
- `__data.json` - Global data available to all pages
- `__build.backend.ts` or `__build.backend.js` - Build-time scripts

Sources: [sui/storages/local/types.go:15-22](), [sui/storages/local/local.go:126-164]()

### Page Storage Operations

Pages are stored as directories containing multiple files with a common base name. The system supports multiple file extensions for source code:

| File | Purpose |
|------|---------|
| `{name}.html` or `{name}.sui` | HTML page content |
| `{name}.css` | Page styles |
| `{name}.js` | JavaScript code |
| `{name}.ts` | TypeScript code (preferred) |
| `{name}.json` | Page data |
| `{name}.config` | Page configuration (title, mock data, etc.) |
| `.tmp/{uid}/` | Temporary files for unsaved editor changes |

**Page Load Process**

```mermaid
graph TB
    Load["Page.Load()"] --> LoadTS{"TS exists?"}
    LoadTS -->|Yes| ReadTS["Read TS file"]
    LoadTS -->|No| LoadJS{"JS exists?"}
    LoadJS -->|Yes| ReadJS["Read JS file"]
    LoadJS -->|No| SkipScript["Skip Script"]
    
    ReadTS --> LoadHTML["Read HTML file"]
    ReadJS --> LoadHTML
    SkipScript --> LoadHTML
    
    LoadHTML --> LoadCSS["Read CSS file"]
    LoadCSS --> LoadData["Read JSON data"]
    LoadData --> LoadConfig["Read config file"]
    LoadConfig --> SetCache["Set CacheStore"]
    SetCache --> SetDoc["Set Document"]
    SetDoc --> SetGlobal["Set GlobalData"]
    SetGlobal --> LoadBackend["Load Backend Script"]
    LoadBackend --> Complete["Load Complete"]
```

Sources: [sui/storages/local/page.go:408-489]()

### Page Save Operations

The system supports two save modes:

1. **Temporary Save** (`SaveTemp`): Saves changes to `.tmp/{uid}/` directory for editor preview without committing
2. **Permanent Save** (`Save`): Writes changes to the page directory and removes temporary files

**Page Save Flow**

```mermaid
graph TB
    Save["Page.Save(request)"] --> SaveOp["save(path, request)"]
    SaveOp --> CheckBoard{"NeedToSave.Board?"}
    CheckBoard -->|Yes| SaveBoard["saveBoard(path, board)"]
    CheckBoard -->|No| CheckPage{"NeedToSave.Page?"}
    
    SaveBoard --> CheckPage
    CheckPage -->|Yes| SavePage["savePage(path, page)"]
    CheckPage -->|No| CheckStyle{"NeedToSave.Style?"}
    
    SavePage --> CheckStyle
    CheckStyle -->|Yes| SaveStyle["saveStyle(path, style)"]
    CheckStyle -->|No| CheckScript{"NeedToSave.Script?"}
    
    SaveStyle --> CheckScript
    CheckScript -->|Yes| SaveScript["saveScript(path, script)"]
    CheckScript -->|No| CheckData{"NeedToSave.Data?"}
    
    SaveScript --> CheckData
    CheckData -->|Yes| SaveData["saveData(path, data)"]
    CheckData -->|No| CheckSetting{"NeedToSave.Setting/Mock?"}
    
    SaveData --> CheckSetting
    CheckSetting -->|Yes| SaveSetting["saveSetting(path, setting, mock)"]
    CheckSetting -->|No| CleanTemp["Remove .tmp/{uid}/"]
    
    SaveSetting --> CleanTemp
    CleanTemp --> Complete["Save Complete"]
```

The `RequestSource` structure specifies which components need to be saved:

```go
type RequestSource struct {
    UID        string              // Unique editor session ID
    Page       *SourceData         // HTML content
    Style      *SourceData         // CSS content
    Script     *SourceData         // JS/TS content
    Data       *SourceData         // JSON data
    Board      *BoardSourceData    // Editor board state
    Setting    *PageSetting        // Page settings
    Mock       *PageMock           // Mock data for preview
    NeedToSave ReqeustSourceNeedToSave  // Flags indicating what to save
}
```

Sources: [sui/storages/local/page.go:498-571]()

### Asset Management

The template asset system supports:

1. **Static Assets**: CSS, JavaScript, images stored in `__assets/`
2. **Uploaded Media**: User uploads stored in `__assets/upload/{date}/{uuid}.{ext}`
3. **Image Thumbnails**: Generated on-demand and cached in `__assets/.cache/{width}x{height}/`

**Asset Upload Flow**

```mermaid
graph LR
    Upload["AssetUpload(reader, name)"] --> GenUUID["Generate UUID"]
    GenUUID --> GenPath["Generate path: upload/{date}/{uuid}.ext"]
    GenPath --> Write["Write file"]
    Write --> Return["Return relative path"]
```

Sources: [sui/storages/local/template.go:356-368]()

**Asset Thumbnail Generation**

```mermaid
graph TB
    GetAsset["Asset(file, width, height)"] --> CheckDim{"width > 0 OR height > 0?"}
    CheckDim -->|No| ReadFile["Read file directly"]
    CheckDim -->|Yes| CheckExt{"Is image?"}
    CheckExt -->|No| ReadFile
    CheckExt -->|Yes| CheckCache{"Cache exists?"}
    CheckCache -->|Yes| ReadCache["Read from cache"]
    CheckCache -->|No| GenThumb["Generate thumbnail"]
    GenThumb --> WriteCache["Write to cache"]
    WriteCache --> ReadCache
    ReadCache --> Return["Return Asset"]
    ReadFile --> Return
```

Sources: [sui/storages/local/template.go:370-441]()

### Media Search

The media search functionality provides paginated search across uploaded assets:

```go
func (tmpl *Template) MediaSearch(query url.Values, page int, pageSize int) (MediaSearchResult, error)
```

Parameters:
- `query.Get("keyword")` - Search keyword (matches filename)
- `query["types"]` - Media types to include: `image`, `video`, `audio`
- `page` - Page number (1-indexed)
- `pageSize` - Results per page

The system supports filtering by extension:
- Images: `.jpg`, `.jpeg`, `.png`
- Videos: `.mp4`
- Audio: `.mp3`

Sources: [sui/storages/local/template.go:255-303]()

---

## Process API Request Handling

Process handlers interact with the storage layer through a consistent pattern. Each handler validates inputs, retrieves the appropriate storage objects, and delegates to storage operations.

**Typical Process Flow**

```mermaid
graph TB
    ProcessCall["Process Invocation"] --> ValidateArgs["ValidateArgNums(n)"]
    ValidateArgs --> GetSUIID["args[0] = SUI ID"]
    GetSUIID --> GetSUI["core.SUIs[id]"]
    GetSUI --> SetSid["sui.WithSid(process.Sid)"]
    SetSid --> GetTemplateID["args[1] = Template ID"]
    GetTemplateID --> GetTemplate["sui.GetTemplate(id)"]
    GetTemplate --> GetRoute["args[2] = Route (optional)"]
    GetRoute --> GetPage["template.Page(route)"]
    GetPage --> Operation["Execute Storage Operation"]
    Operation --> Transform["Transform Result"]
    Transform --> Return["Return Result"]
    
    ValidateArgs -.error.-> Exception["exception.Throw()"]
    GetSUI -.error.-> Exception
    GetTemplate -.error.-> Exception
    GetPage -.error.-> Exception
    Operation -.error.-> Exception
```

Sources: [sui/api/process.go:123-146](), [sui/api/process.go:474-491]()

### Example: Page Save Process

The `PageSave` process demonstrates the complete flow:

```go
func PageSave(process *process.Process) interface{} {
    process.ValidateArgNums(4)
    sui := get(process)                              // Get SUI instance
    templateID := process.ArgsString(1)              // Get template ID
    route := route(process, 2)                       // Get page route
    
    tmpl, err := sui.GetTemplate(templateID)         // Get template
    if err != nil {
        exception.New(err.Error(), 500).Throw()
    }
    
    var page core.IPage
    if tmpl.PageExist(route) {
        page, err = tmpl.Page(route)                 // Load existing page
    } else {
        page, err = tmpl.CreateEmptyPage(route, nil) // Create new page
    }
    
    source, err := getSource(process)                // Parse request source
    if err != nil {
        exception.New(err.Error(), 500).Throw()
    }
    
    err = page.Save(source)                          // Save to storage
    if err != nil {
        exception.New(err.Error(), 500).Throw()
    }
    
    return nil
}
```

Sources: [sui/api/process.go:493-533]()

### Request Source Parsing

The `getSource` helper function handles multiple input formats:

| Input Type | Handling |
|------------|----------|
| `*core.RequestSource` | Direct use |
| `*gin.Context` | Parse HTTP request body with `ShouldBind()` |
| `string` (JSON) | Unmarshal as JSON |
| `string + payload` | Use string as UID, unmarshal payload |
| `map[string]interface{}` | Marshal then unmarshal to RequestSource |

This flexibility allows processes to be called from various contexts (HTTP endpoints, JavaScript, flows, Go code).

Sources: [sui/api/process.go:1134-1188]()

---

## Storage Backend Registration

The system supports multiple storage backends through the DSL configuration. Currently, only local filesystem storage is fully implemented, with Azure storage as a placeholder for future cloud support.

**Storage Factory Pattern**

```mermaid
graph TB
    DSL["DSL Configuration"] --> CheckType{"storage.type?"}
    CheckType -->|"local"| LocalNew["local.New(dsl)"]
    CheckType -->|"azure"| AzureNew["azure.New(dsl)"]
    
    LocalNew --> LocalFS["fs.Get('system')"]
    LocalFS --> LocalInit["Initialize Local Storage"]
    LocalInit --> Register["core.SUIs[id] = instance"]
    
    AzureNew --> AzureError["Error: Not Supported"]
    
    Register --> Complete["Storage Ready"]
```

Sources: [sui/storages/local/local.go:17-64](), [sui/storages/azure/azure.go:16-43]()

### Storage Configuration

The DSL specifies storage configuration:

```json
{
  "id": "web",
  "name": "Web UI",
  "storage": {
    "type": "local",
    "option": {
      "root": "/data/sui/templates"
    }
  },
  "public": {
    "root": "/",
    "host": "/",
    "index": "/index",
    "matcher": ""
  }
}
```

Sources: [sui/storages/local/local.go:18-45]()

---

## Data Flow Summary

The complete data flow from API call to storage operation follows this pattern:

**End-to-End Data Flow**

```mermaid
graph TB
    subgraph "API Layer"
        HTTP["HTTP POST /sui/v1/render"]
        Process["Process Invocation"]
    end
    
    subgraph "Process Handler"
        Validate["Argument Validation"]
        GetSUI["Retrieve SUI Instance"]
        GetTmpl["Retrieve Template"]
        GetPg["Retrieve Page"]
    end
    
    subgraph "Storage Interface"
        ITemplate["ITemplate.Page()"]
        IPage["IPage.Load()"]
        ISave["IPage.Save()"]
    end
    
    subgraph "Local Storage"
        ReadFS["fs.ReadFile()"]
        WriteFS["fs.WriteFile()"]
        FSCache["Filesystem Cache"]
    end
    
    subgraph "Filesystem"
        Disk["/data/sui/templates/{id}/{route}/"]
    end
    
    HTTP --> Process
    Process --> Validate
    Validate --> GetSUI
    GetSUI --> GetTmpl
    GetTmpl --> GetPg
    
    GetPg --> ITemplate
    ITemplate --> IPage
    IPage --> ISave
    
    ISave --> ReadFS
    ISave --> WriteFS
    ReadFS --> FSCache
    WriteFS --> FSCache
    FSCache --> Disk
```

This architecture provides a clean separation between the API layer (request handling), business logic (process handlers), abstraction layer (interfaces), and implementation layer (local filesystem storage).

Sources: [sui/api/process.go:493-533](), [sui/storages/local/page.go:408-489](), [sui/storages/local/page.go:498-524]()

---

# Page: AI Agent Framework

# AI Agent Framework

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
- [openai/types.go](openai/types.go)
- [yao/assistants/keyword/prompts.yml](yao/assistants/keyword/prompts.yml)
- [yao/assistants/keyword/src/index.ts](yao/assistants/keyword/src/index.ts)
- [yao/assistants/needsearch/prompts.yml](yao/assistants/needsearch/prompts.yml)
- [yao/assistants/needsearch/src/index.ts](yao/assistants/needsearch/src/index.ts)

</details>



## Purpose and Scope

The AI Agent Framework provides two complementary systems for AI-powered automation in Yao applications:

1. **Assistant System**: General-purpose LLM orchestration with streaming, tool execution, automated search, and extensible hooks for custom logic
2. **Robot Agent System**: Autonomous AI team members that execute scheduled tasks, respond to events, and operate with multi-phase validation and learning

For information about the SUI web interface framework, see [SUI Framework](#4). For user authentication and team management integration, see [User and Team Management](#6).

---

## System Architecture

The AI Agent Framework consists of three major components that work together to provide comprehensive AI capabilities:

```mermaid
graph TB
    subgraph "Assistant System"
        Assistant["Assistant<br/>(agent/assistant/agent.go)"]
        Stream["Stream()<br/>Main Entry Point"]
        Hooks["Hook System<br/>Create/Next"]
        LLMCall["LLM Execution<br/>executeLLMStream()"]
        Tools["Tool Execution<br/>executeToolCalls()"]
        Search["Auto Search<br/>executeAutoSearch()"]
    end
    
    subgraph "Robot Agent System"
        Manager["Manager<br/>(manager/manager.go)"]
        Pool["Worker Pool<br/>(pool/pool.go)"]
        Executor["Executor<br/>(executor/standard/)"]
        Phases["6 Phases<br/>P0-P5"]
        Cache["Robot Cache<br/>(cache/cache.go)"]
    end
    
    subgraph "Agent Testing"
        TestFramework["Agent Test Framework<br/>(agent/test/)"]
        Assertions["yao/assert<br/>Universal Assertions"]
        Simulator["Dynamic Simulator<br/>State-driven Tests"]
    end
    
    subgraph "Shared Infrastructure"
        Context["Context<br/>(agent/context/)"]
        Memory["Memory<br/>(agent/memory/)"]
        KB["Knowledge Base<br/>Qdrant/Neo4j"]
        Job["Job System<br/>yao/job"]
    end
    
    Assistant --> Stream
    Stream --> Hooks
    Stream --> LLMCall
    Stream --> Tools
    Stream --> Search
    
    Manager --> Cache
    Manager --> Pool
    Pool --> Executor
    Executor --> Phases
    
    Assistant --> Context
    Manager --> Context
    TestFramework --> Assertions
    
    Executor --> Job
    Executor --> KB
    Search --> KB
    
    style Assistant fill:#fff4e1
    style Manager fill:#ffe1f5
    style TestFramework fill:#e8f5e9
```

**Sources:** [agent/assistant/agent.go:1-515](), [agent/robot/manager/manager.go](), [agent/context/types.go:222-268](), [agent/robot/TECHNICAL.md:1-155]()

---

## Core Types and Context

The framework uses a unified context system that supports both assistant and robot operations:

### Context Structure

```mermaid
graph TB
    Context["Context<br/>(context/types.go:222)"]
    
    subgraph "Identity"
        ID["ID: string"]
        ChatID["ChatID: string"]
        AssistantID["AssistantID: string"]
        Auth["Authorized: *AuthorizedInfo"]
    end
    
    subgraph "Execution State"
        Stack["Stack: *Stack"]
        Stacks["Stacks: map[string]*Stack"]
        Buffer["Buffer: *ChatBuffer"]
        Interrupt["Interrupt: *InterruptController"]
    end
    
    subgraph "Infrastructure"
        Memory["Memory: *Memory"]
        Cache["Cache: Store"]
        Writer["Writer: Writer"]
        Logger["Logger: *RequestLogger"]
        Trace["trace: Manager"]
    end
    
    subgraph "Configuration"
        Locale["Locale: string"]
        Accept["Accept: Accept"]
        Referer["Referer: string"]
        Metadata["Metadata: map[string]any"]
    end
    
    Context --> Identity
    Context --> ExecutionState
    Context --> Infrastructure
    Context --> Configuration
    
    Stack --> StackNode["Stack Node<br/>ID, AssistantID, ParentID<br/>Status, Duration"]
```

| Field | Type | Purpose |
|-------|------|---------|
| `ID` | string | Context ID for external interrupt identification |
| `Stack` | `*Stack` | Current active stack (agent-to-agent call tracking) |
| `Memory` | `*Memory` | Four-space memory: User, Team, Chat, Context |
| `Cache` | `Store` | Message cache store (`__yao.agent.cache`) |
| `Writer` | `Writer` | Output writer for streaming responses |
| `Buffer` | `*ChatBuffer` | Batch saving for messages and resume steps |
| `Interrupt` | `*InterruptController` | Handles user interrupts during streaming |
| `Logger` | `*RequestLogger` | Request-scoped async logger |

**Sources:** [agent/context/types.go:222-268](), [agent/context/types.go:313-343]()

---

## Assistant System

The Assistant System provides general-purpose LLM orchestration with streaming, tool execution, and automated search capabilities.

### Stream Execution Flow

```mermaid
sequenceDiagram
    participant Client
    participant Stream as "Stream()<br/>agent.go:18"
    participant Hook as "HookScript<br/>Create/Next"
    participant LLM as "executeLLMStream()<br/>llm.go"
    participant Tools as "executeToolCalls()<br/>tools.go"
    participant Search as "executeAutoSearch()<br/>search.go"
    
    Client->>Stream: Stream(ctx, messages, opts)
    
    Stream->>Stream: InitBuffer(ctx)
    Stream->>Stream: WithHistory(ctx, messages)
    
    opt Create Hook Exists
        Stream->>Hook: Create(ctx, fullMessages)
        Hook-->>Stream: HookCreateResponse
        
        alt Delegation Requested
            Stream->>Stream: handleDelegation()
            Stream-->>Client: Delegated Response
        end
    end
    
    opt Auto Search
        Stream->>Search: shouldAutoSearch()
        alt Search Needed
            Search->>Search: checkSearchIntent()
            Search->>Search: executeAutoSearch()
            Search-->>Stream: Search Results
        end
    end
    
    Stream->>LLM: executeLLMStream()
    LLM-->>Stream: CompletionResponse
    
    opt Tool Calls
        loop Max 3 Retries
            Stream->>Tools: executeToolCalls()
            Tools-->>Stream: ToolResults
            
            alt Has Retryable Errors
                Stream->>LLM: executeLLMForToolRetry()
                LLM-->>Stream: Retry Response
            end
        end
    end
    
    opt Next Hook Exists
        Stream->>Hook: Next(ctx, payload)
        Hook-->>Stream: NextHookResponse
    end
    
    Stream->>Stream: FlushBuffer(ctx)
    Stream-->>Client: Final Response
```

**Sources:** [agent/assistant/agent.go:18-515](), [agent/assistant/hooks.go](), [agent/assistant/search.go:19-79]()

### Key Components

#### Stream() Method

The main entry point for assistant execution with streaming support:

```
func (ast *Assistant) Stream(
    ctx *context.Context, 
    inputMessages []context.Message, 
    options ...*context.Options
) (*context.Response, error)
```

**Execution phases:**
1. **Initialize**: Set up context, stack tracking, buffer
2. **History**: Load chat history and merge with input
3. **Create Hook**: Pre-LLM processing, delegation, search control
4. **LLM Call**: Stream LLM response with tool calls
5. **Tool Execution**: Execute tools with retry logic (max 3 attempts)
6. **Next Hook**: Post-processing, custom responses, agent delegation
7. **Buffer Flush**: Persist messages and resume steps to database

**Sources:** [agent/assistant/agent.go:18-515]()

#### Hook System

Extensible hooks for custom logic at two critical points:

| Hook | Timing | Purpose |
|------|--------|---------|
| `Create` | Before LLM | Modify messages, delegate to another agent, control search |
| `Next` | After LLM | Process completion, return custom data, delegate to another agent |

**Create Hook Response:**
```go
type HookCreateResponse struct {
    Messages             []Message         // Modified messages for LLM
    Audio                *AudioConfig      // Audio output config
    Temperature          *float64          // Override temperature
    MaxTokens            *int              // Override max tokens
    MCPServers           []MCPServerConfig // Add/override MCP servers
    DisableGlobalPrompts *bool             // Disable global prompts
    Connector            string            // Override connector
    Delegate             *AgentDelegate    // Delegate to another agent
}
```

**Sources:** [agent/context/types.go:359-414](), [agent/assistant/hooks.go]()

#### Tool Execution with Retry

The framework provides intelligent retry logic for tool execution:

1. **Execute all tool calls** in parallel
2. **Check for retryable errors** (parameter/validation issues)
3. **Build retry messages** with error feedback
4. **Call LLM again** to fix parameters
5. **Repeat** up to 3 times

```mermaid
graph TB
    Execute["executeToolCalls()"]
    Check{"Has Errors?"}
    Retryable{"Retryable?"}
    BuildRetry["buildToolRetryMessages()"]
    LLMRetry["executeLLMForToolRetry()"]
    Success["Complete"]
    Fail["Fail"]
    
    Execute --> Check
    Check -->|No| Success
    Check -->|Yes| Retryable
    Retryable -->|No| Fail
    Retryable -->|Yes| BuildRetry
    BuildRetry --> LLMRetry
    LLMRetry --> Execute
    
    style Success fill:#e8f5e9
    style Fail fill:#ffebee
```

**Sources:** [agent/assistant/agent.go:272-404]()

#### Auto Search

Automated search with intent detection and multi-source support:

```mermaid
graph TB
    Check["shouldAutoSearch()"]
    Intent["checkSearchIntent()<br/>__yao.needsearch agent"]
    Skip["Skip Search"]
    Extract["extractSearchKeywords()<br/>__yao.keyword agent"]
    Search["Parallel Search"]
    Web["Web Search"]
    KB["KB Search"]
    DB["DB Search"]
    Inject["injectSearchContext()"]
    
    Check --> Intent
    Intent -->|No Search| Skip
    Intent -->|Need Search| Extract
    Extract --> Search
    Search --> Web
    Search --> KB
    Search --> DB
    Web --> Inject
    KB --> Inject
    DB --> Inject
```

**Search Types:**
- `web`: Web search using configured search engine
- `kb`: Knowledge base search (Qdrant vector search)
- `db`: Database search (SQL query generation)

**Sources:** [agent/assistant/search.go:19-233](), [agent/assistant/search.go:234-426]()

---

## Robot Agent System

The Robot Agent System provides autonomous AI team members that execute scheduled tasks, respond to events, and operate with multi-phase execution and validation.

### Architecture Overview

```mermaid
graph TB
    subgraph "Entry Points"
        Clock["Clock Trigger<br/>Manager.Tick()"]
        Human["Human Trigger<br/>Manager.Intervene()"]
        Event["Event Trigger<br/>Manager.HandleEvent()"]
    end
    
    subgraph "Orchestration"
        Manager["Manager<br/>(manager/manager.go)"]
        Cache["Cache<br/>Load robots from __yao.member"]
        Dedup["Deduplication<br/>Fast + Semantic"]
        Pool["Worker Pool<br/>Priority Queue"]
    end
    
    subgraph "Execution"
        Worker["Worker Goroutine"]
        Executor["Executor<br/>(executor/standard/)"]
        Job["Job Integration<br/>job.Execution"]
    end
    
    subgraph "6-Phase Pipeline"
        P0["P0: Inspiration<br/>Clock context"]
        P1["P1: Goals<br/>Markdown"]
        P2["P2: Tasks<br/>Structured"]
        P3["P3: Run<br/>Multi-turn + Validation"]
        P4["P4: Delivery<br/>Multi-channel"]
        P5["P5: Learning<br/>KB updates"]
    end
    
    Clock --> Manager
    Human --> Manager
    Event --> Manager
    
    Manager --> Cache
    Manager --> Dedup
    Manager --> Pool
    
    Pool --> Worker
    Worker --> Executor
    Executor --> Job
    
    Executor --> P0
    P0 --> P1
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> P5
    
    style Manager fill:#ffe1f5
    style Executor fill:#e1f5ff
    style P3 fill:#fff4e1
```

**Sources:** [agent/robot/TECHNICAL.md:1-155](), [agent/robot/DESIGN.md:1-900]()

### Robot Type Structure

```go
type Robot struct {
    // From __yao.member table
    MemberID       string      `json:"member_id"`
    TeamID         string      `json:"team_id"`
    DisplayName    string      `json:"display_name"`
    SystemPrompt   string      `json:"system_prompt"`
    Status         RobotStatus `json:"robot_status"`
    AutonomousMode bool        `json:"autonomous_mode"`
    RobotEmail     string      `json:"robot_email"`
    
    // Parsed config
    Config *Config `json:"-"`
    
    // Runtime state
    LastRun    time.Time
    NextRun    time.Time
    executions map[string]*Execution // Concurrent execution tracking
    execMu     sync.RWMutex
}
```

**Sources:** [agent/robot/types/robot.go:12-36]()

### Execution Type Structure

```go
type Execution struct {
    ID          string
    MemberID    string
    TeamID      string
    TriggerType TriggerType // clock | human | event
    StartTime   time.Time
    Status      ExecStatus
    Phase       Phase
    JobID       string // Mapped to job.Job
    
    // Trigger input
    Input *TriggerInput
    
    // Phase outputs
    Inspiration *InspirationReport // P0: markdown
    Goals       *Goals             // P1: markdown + delivery target
    Tasks       []Task             // P2: structured tasks
    Current     *CurrentState      // Current executing state
    Results     []TaskResult       // P3: task results
    Delivery    *DeliveryResult    // P4: delivery result
    Learning    []LearningEntry    // P5: KB entries
    
    // Runtime
    ctx    context.Context
    cancel context.CancelFunc
    robot  *Robot
}
```

**Sources:** [agent/robot/types/robot.go:118-151]()

### Trigger System

All trigger types flow through the Manager:

| Trigger Type | Handler | When | Input |
|--------------|---------|------|-------|
| `clock` | `Manager.Tick()` | Timer (times/interval/daemon) | `ClockContext` with time markers |
| `human` | `Manager.Intervene()` | Manual action | `InterveneRequest` with action and messages |
| `event` | `Manager.HandleEvent()` | Webhook/DB change | `EventRequest` with source and data |

**Clock Modes:**

```go
type ClockMode string

const (
    ClockTimes    ClockMode = "times"    // Specific times: ["09:00", "17:00"]
    ClockInterval ClockMode = "interval" // Every X: "30m", "1h"
    ClockDaemon   ClockMode = "daemon"   // Continuous restart
)
```

**ClockContext Structure:**

```go
type ClockContext struct {
    Now          time.Time
    Hour         int    // 0-23
    DayOfWeek    string // Monday, Tuesday...
    DayOfMonth   int    // 1-31
    IsWeekend    bool
    IsMonthStart bool   // 1st-3rd day
    IsMonthEnd   bool   // Last 3 days
    IsQuarterEnd bool
    Timezone     string
}
```

**Sources:** [agent/robot/types/enums.go:22-30](), [agent/robot/types/inspiration.go](), [agent/robot/DESIGN.md:189-204]()

---

## Six-Phase Execution Pipeline

The robot execution follows a structured 6-phase pipeline where each phase feeds into the next:

```mermaid
graph LR
    P0["P0: Inspiration<br/>(Clock Only)<br/>inspiratiion.go"]
    P1["P1: Goals<br/>(Always)<br/>goals.go"]
    P2["P2: Tasks<br/>(Always)<br/>tasks.go"]
    P3["P3: Run<br/>(Always)<br/>run.go"]
    P4["P4: Delivery<br/>(Always)<br/>delivery.go"]
    P5["P5: Learning<br/>(Always)<br/>learning.go"]
    
    Trigger{{"Trigger Type"}}
    
    Trigger -->|Clock| P0
    Trigger -->|Human/Event| P1
    
    P0 --> P1
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> P5
```

**Sources:** [agent/robot/DESIGN.md:250-268](), [agent/robot/executor/standard/]()

### P0: Inspiration (Clock Only)

Analyzes clock context and generates an inspiration report for goal generation.

**Purpose:** Help the robot understand "what time it is" and decide what to do (e.g., 5pm Friday → weekly report).

**Input:**
- `ClockContext`: Time markers (hour, day, weekend, month-end, etc.)
- Robot identity and past context

**Output:**
```go
type InspirationReport struct {
    Clock   *ClockContext `json:"clock"`
    Content string        `json:"content"` // Markdown report
}
```

**Markdown sections:**
- Summary
- Highlights (with priority markers)
- Opportunities
- Risks
- Pending items

**Sources:** [agent/robot/executor/standard/inspiration.go](), [agent/robot/types/inspiration.go](), [agent/robot/DESIGN.md:269-306]()

### P1: Goals

Generates prioritized goals based on inspiration report (clock) or trigger input (human/event).

**Input:**
- **Clock trigger**: `InspirationReport` with clock context
- **Human/Event trigger**: `TriggerInput` with messages or event data

**Output:**
```go
type Goals struct {
    Content  string          `json:"content"`  // Markdown with priorities
    Delivery *DeliveryTarget `json:"delivery"` // Where to send results
}

type DeliveryTarget struct {
    Type       DeliveryType // email | webhook | process
    Recipients []string
    Format     string // markdown | html | json
    Template   string
    Options    map[string]interface{}
}
```

**Example Goals Markdown:**
```markdown
## Goals
1. [High] Analyze sales data and identify trends
   - Reason: Sales up 50%, need to understand why

2. [Normal] Prepare weekly report for manager
   - Reason: Friday 5pm, weekly report due

3. [Low] Update CRM with new leads
   - Reason: 3 pending leads from yesterday
```

**Sources:** [agent/robot/executor/standard/goals.go](), [agent/robot/types/robot.go:198-212](), [agent/robot/DESIGN.md:307-346]()

### P2: Tasks

Breaks goals into structured, executable tasks with validation criteria.

**Input:**
- `Goals` markdown
- Available resources (agents, MCP tools, processes)
- Delivery target from P1

**Output:**
```go
type Task struct {
    ID              string
    Messages        []context.Message // Original input (multimodal)
    GoalRef         string            // "Goal 1", "Goal 2"
    Source          TaskSource        // auto | human | event
    ExecutorType    ExecutorType      // assistant | mcp | process
    ExecutorID      string            // Agent ID or tool name
    Args            []any
    Order           int               // Execution sequence
    
    // Validation (used in P3)
    ExpectedOutput  string   // Semantic description
    ValidationRules []string // Specific checks
}
```

**Executor Types:**

| Type | ExecutorID Format | Example |
|------|-------------------|---------|
| `assistant` | Agent ID | `experts.text-writer` |
| `mcp` | `clientID.toolName` | `filesystem.read_file` |
| `process` | Process name | `models.user.Find` |

**Sources:** [agent/robot/executor/standard/tasks.go](), [agent/robot/types/robot.go:214-237](), [agent/robot/DESIGN.md:347-367]()

### P3: Run (Core Execution)

Executes tasks with multi-turn conversation and two-layer validation.

#### Architecture

```mermaid
graph TB
    subgraph "run.go - Main Loop"
        RunExecution["RunExecution()<br/>Sequential Task Execution"]
        Config["RunConfig<br/>ContinueOnFailure<br/>ValidationThreshold<br/>MaxTurnsPerTask"]
    end
    
    subgraph "runner.go - Task Executor"
        Runner["Runner<br/>Multi-turn Conversation"]
        ExecuteWithRetry["ExecuteWithRetry()<br/>Retry Loop"]
        BuildContext["BuildTaskContext()<br/>Include Previous Results"]
        ExecuteTask["Execute Task<br/>Assistant/MCP/Process"]
    end
    
    subgraph "validator.go - Two-Layer Validation"
        Validator["Validator"]
        Layer1["Layer 1: Rule-based<br/>yao/assert"]
        Layer2["Layer 2: Semantic<br/>Validation Agent"]
        Determine["Determine State<br/>Complete/NeedReply/ReplyContent"]
    end
    
    subgraph "yao/assert - Universal Assertions"
        Asserter["Asserter<br/>8 Assertion Types"]
        RuleTypes["equals, contains, regex,<br/>json_path, type, script, agent"]
    end
    
    RunExecution --> Runner
    Runner --> ExecuteWithRetry
    ExecuteWithRetry --> BuildContext
    ExecuteWithRetry --> ExecuteTask
    ExecuteWithRetry --> Validator
    
    Validator --> Layer1
    Validator --> Layer2
    Layer1 --> Asserter
    Layer2 --> Determine
    Determine --> ExecuteWithRetry
    
    style RunExecution fill:#e1f5ff
    style Validator fill:#fff4e1
    style Asserter fill:#e8f5e9
```

**Sources:** [agent/robot/executor/standard/run.go:1-125](), [agent/robot/executor/standard/runner.go](), [agent/robot/executor/standard/validator.go]()

#### Run Configuration

```go
type RunConfig struct {
    ContinueOnFailure   bool    // Continue even if task fails (default: false)
    ValidationThreshold float64 // Min score to pass (default: 0.6)
    MaxTurnsPerTask     int     // Max conversation turns (default: 10)
}
```

**Sources:** [agent/robot/executor/standard/run.go:11-32]()

#### Multi-Turn Conversation Flow

For assistant tasks, P3 uses intelligent conversation continuation:

1. **Call** assistant and get result
2. **Validate** result (two-layer validation)
3. **Check** if expected result is obtained (`Complete`)
4. **Reply** if validation indicates need for clarification (`NeedReply`)
5. **Repeat** until complete or max turns exceeded

```mermaid
sequenceDiagram
    participant Runner
    participant Assistant
    participant Validator
    participant Agent as "Validation Agent"
    
    loop Until Complete or MaxTurns
        Runner->>Assistant: ExecuteAssistantWithMultiTurn()
        Assistant-->>Runner: Result
        
        Runner->>Validator: ValidateWithContext()
        Validator->>Validator: Layer 1 (Rule-based)
        Validator->>Agent: Layer 2 (Semantic)
        Agent-->>Validator: ValidationResult
        Validator-->>Runner: Complete, NeedReply, ReplyContent
        
        alt Complete
            Runner->>Runner: Task Success
        else NeedReply
            Runner->>Assistant: Continue with ReplyContent
        end
    end
```

**Sources:** [agent/robot/executor/standard/runner.go](), [agent/robot/DESIGN.md:408-473]()

#### Two-Layer Validation

```go
type ValidationResult struct {
    // Basic validation
    Passed      bool     // Overall validation passed
    Score       float64  // 0-1 confidence score
    Issues      []string // What failed
    Suggestions []string // How to improve
    Details     string   // Detailed report (markdown)
    
    // Multi-turn conversation control
    Complete     bool   // Expected result obtained
    NeedReply    bool   // Continue conversation
    ReplyContent string // Content for next turn
}
```

**Layer 1: Rule-based (yao/assert)**

Uses deterministic assertions for fast validation:

| Type | Description | Example |
|------|-------------|---------|
| `equals` | Exact match | `{"type": "equals", "value": "success"}` |
| `contains` | Substring check | `{"type": "contains", "value": "total"}` |
| `not_contains` | Negative check | `{"type": "not_contains", "value": "error"}` |
| `json_path` | JSON path extraction | `{"type": "json_path", "path": "data.count", "value": 10}` |
| `regex` | Pattern match | `{"type": "regex", "value": "^[A-Z].*"}` |
| `type` | Type checking | `{"type": "type", "value": "array"}` |
| `script` | Custom script | `{"type": "script", "script": "scripts.validate"}` |
| `agent` | AI validation | `{"type": "agent", "use": "validator"}` |

**Layer 2: Semantic (Validation Agent)**

Uses `robot.validation` agent to understand semantic meaning and determine if expected output is obtained.

**Sources:** [agent/robot/executor/standard/validator.go](), [assert/asserter.go:1-300](), [agent/robot/types/robot.go:252-264]()

#### Task Dependency

Previous task results are automatically passed as context to subsequent tasks:

```go
func (r *Runner) BuildTaskContext(exec *Execution, taskIndex int) string {
    if taskIndex == 0 {
        return "" // First task has no context
    }
    
    // Format previous results as context
    return r.FormatPreviousResultsAsContext(exec.Results[:taskIndex])
}
```

**Sources:** [agent/robot/executor/standard/runner.go](), [agent/robot/DESIGN.md:420]()

### P4: Delivery

Generates delivery content and pushes to Delivery Center for multi-channel distribution.

**Architecture:** Agent generates content only; Delivery Center decides channels based on robot/user preferences.

```mermaid
graph TB
    DeliveryAgent["P4 Delivery Agent<br/>delivery.go"]
    DeliveryRequest["DeliveryRequest<br/>Content + Context"]
    DeliveryCenter["Delivery Center<br/>(internal)"]
    
    Preferences["Robot Delivery Preferences<br/>Config.Delivery"]
    
    Email["Email Delivery<br/>yao/messenger"]
    Webhook["Webhook Delivery<br/>HTTP POST"]
    Process["Process Delivery<br/>Yao Process"]
    
    DeliveryAgent --> DeliveryRequest
    DeliveryRequest --> DeliveryCenter
    
    DeliveryCenter --> Preferences
    Preferences --> Email
    Preferences --> Webhook
    Preferences --> Process
```

**Content Structure:**

```go
type DeliveryContent struct {
    Summary     string               `json:"summary"`     // 1-2 sentence summary
    Body        string               `json:"body"`        // Full markdown report
    Attachments []DeliveryAttachment `json:"attachments"` // Task outputs
}

type DeliveryAttachment struct {
    Title       string `json:"title"`       // Human-readable title
    Description string `json:"description"` // What this artifact is
    TaskID      string `json:"task_id"`     // Which task produced this
    File        string `json:"file"`        // Wrapper: __<uploader>://<fileID>
}
```

**Delivery Preferences (from Config):**

```go
type DeliveryPreferences struct {
    Email   *EmailPreference   // Email targets and templates
    Webhook *WebhookPreference // Webhook URLs and auth
    Process *ProcessPreference // Yao processes to call
}
```

**Sources:** [agent/robot/executor/standard/delivery.go](), [agent/robot/types/robot.go:266-360](), [agent/robot/DESIGN.md:492-589]()

### P5: Learning

Summarizes execution and saves insights to knowledge base.

**Purpose:** Extract learnings from execution for future reference and continuous improvement.

**Input:**
- Full execution context (P0-P4 results)
- Task results and validation
- Delivery outcomes

**Output:**
```go
type LearningEntry struct {
    Type     LearningType `json:"type"`     // execution | feedback | insight
    Content  string       `json:"content"`  // Markdown summary
    Tags     []string     `json:"tags"`     // For retrieval
    Metadata map[string]interface{} `json:"metadata"`
}
```

**Learning Types:**

| Type | Description | Use Case |
|------|-------------|----------|
| `execution` | Execution summary | What was done, results |
| `feedback` | User feedback | Corrections, improvements |
| `insight` | Extracted patterns | Trends, best practices |

**Storage:** Saved to robot's private KB collection (`kb.robot.<member_id>`)

**Sources:** [agent/robot/executor/standard/learning.go](), [agent/robot/types/robot.go:362-375](), [agent/robot/DESIGN.md:590-632]()

---

## Executor Modes

The executor supports multiple execution modes for different use cases:

```mermaid
graph TB
    Factory["Executor Factory<br/>executor.go"]
    
    Standard["Standard Executor<br/>(executor/standard/)<br/>Real Agent Calls"]
    DryRun["DryRun Executor<br/>(executor/dryrun/)<br/>Simulated Execution"]
    Sandbox["Sandbox Executor<br/>(executor/sandbox/)<br/>NOT IMPLEMENTED"]
    
    Factory -->|"New()"| Standard
    Factory -->|"NewDryRun()"| DryRun
    Factory -->|"NewWithMode()"| Sandbox
    
    Standard --> RealLLM["Real LLM Calls<br/>Job Integration<br/>Full Validation"]
    DryRun --> Simulated["Simulated Phases<br/>No LLM Calls<br/>Callback-driven"]
    Sandbox --> NotImpl["Requires Container<br/>Docker/gVisor/Firecracker"]
    
    style Standard fill:#e8f5e9
    style DryRun fill:#fff4e1
    style Sandbox fill:#ffebee
```

| Mode | Use Case | Status |
|------|----------|--------|
| **Standard** | Production with real Agent calls | ✅ Implemented |
| **DryRun** | Tests, demos, scheduling tests | ✅ Implemented |
| **Sandbox** | Container-isolated execution | ⬜ Not Implemented |

**Standard Mode:**
- Real LLM API calls to configured agents
- Full Job system integration for monitoring
- Complete phase execution with validation
- Production use

**DryRun Mode:**
- No LLM API calls (cost-free)
- Callback-driven simulation
- Used for unit tests and integration tests
- Fast execution for scheduling/concurrency tests

**Sandbox Mode (Future):**
- Container-level isolation required
- For untrusted robot configurations
- Resource-limited execution
- Multi-tenant security

**Sources:** [agent/robot/executor/executor.go](), [agent/robot/executor/standard/executor.go](), [agent/robot/executor/dryrun/executor.go](), [agent/robot/DESIGN.md:82-106]()

---

## Concurrency and Quota Management

The robot system implements two-level quota management to prevent resource exhaustion:

```mermaid
graph TB
    subgraph "Global Pool Limit"
        Pool["Worker Pool<br/>Default: 10 workers<br/>Max Queue: 100"]
    end
    
    subgraph "Per-Robot Limits"
        Robot1["Robot 1<br/>Max: 3<br/>Running: 2 ✓"]
        Robot2["Robot 2<br/>Max: 2<br/>Running: 2 (full)"]
        Robot3["Robot 3<br/>Max: 3<br/>Running: 1 ✓"]
    end
    
    Pool --> Robot1
    Pool --> Robot2
    Pool --> Robot3
    
    Robot1 --> Exec1["Execution 1"]
    Robot1 --> Exec2["Execution 2"]
    Robot2 --> Exec3["Execution 3"]
    Robot2 --> Exec4["Execution 4"]
    Robot3 --> Exec5["Execution 5"]
```

**Global Pool:**
- Fixed number of worker goroutines (default: 10)
- Priority queue for pending executions
- Configurable via `pool.NewWithConfig()`

**Per-Robot Quota:**
- Each robot has max concurrent executions (default: 2)
- Atomic check-and-acquire via `TryAcquireSlot()`
- Prevents single robot monopolizing resources

**Priority Calculation:**
```
Priority = Robot.Priority × 1000 + Trigger.Priority × 100 + WaitTime
```

**Sources:** [agent/robot/pool/pool.go](), [agent/robot/types/robot.go:38-116](), [agent/robot/DESIGN.md:206-221]()

### TryAcquireSlot() - Atomic Quota Check

```go
func (r *Robot) TryAcquireSlot(exec *Execution) bool {
    r.execMu.Lock()
    defer r.execMu.Unlock()
    
    maxQuota := 2 // default
    if r.Config != nil {
        maxQuota = r.Config.Quota.GetMax()
    }
    
    if len(r.executions) >= maxQuota {
        return false // quota full
    }
    
    // Reserve slot by adding execution
    if r.executions == nil {
        r.executions = make(map[string]*Execution)
    }
    r.executions[exec.ID] = exec
    return true
}
```

**Sources:** [agent/robot/types/robot.go:49-73]()

---

## Job System Integration

Each robot execution is mapped to a `job.Job` for unified monitoring:

```mermaid
graph LR
    Execution["Execution<br/>(types/robot.go)"]
    Job["job.Execution<br/>(yao/job)"]
    
    Execution -->|"1:1 mapping"| Job
    
    Job --> JobID["job_id:<br/>robot_exec_{execID}"]
    Job --> Category["category:<br/>Autonomous Robot"]
    Job --> Progress["Progress:<br/>10% → 25% → 40% → 60% → 80% → 95%"]
    Job --> Logs["Logs:<br/>Phase-specific messages"]
```

**Job Creation:**

```go
func CreateExecution(exec *Execution, opts *CreateOptions) error {
    jobID := fmt.Sprintf("robot_exec_%s", exec.ID)
    
    job.Create(jobID, job.CreateParams{
        Category:  "Autonomous Robot", // Localized
        TeamID:    exec.TeamID,
        Metadata: map[string]interface{}{
            "member_id":    exec.MemberID,
            "trigger_type": exec.TriggerType,
            "display_name": robot.DisplayName,
        },
    })
}
```

**Progress Tracking:**

| Phase | Progress |
|-------|----------|
| Started | 10% |
| P0 Complete | 25% |
| P1 Complete | 40% |
| P2 Complete | 60% |
| P3 Complete | 80% |
| P4 Complete | 95% |
| P5 Complete | 100% |

**Log Messages:**

```go
job.LogPhaseStart(jobID, "P0: Inspiration", metadata)
job.LogPhaseEnd(jobID, "P0: Inspiration", duration)
job.LogTaskStart(jobID, taskID, taskName)
job.LogTaskEnd(jobID, taskID, result)
job.LogDelivery(jobID, deliveryType, recipients)
```

**Sources:** [agent/robot/job/execution.go](), [agent/robot/job/log.go](), [agent/robot/TODO.md:872-916]()

---

## Agent Testing Framework

The framework provides comprehensive testing capabilities for both assistants and robots.

### Test Architecture

```mermaid
graph TB
    subgraph "Test Framework (agent/test/)"
        Framework["Test Framework V2<br/>DESIGN_V2.md"]
        Standard["Standard Mode<br/>Direct Assertions"]
        Dynamic["Dynamic Mode<br/>Simulator-driven"]
        Script["Script Mode<br/>Custom Tests"]
    end
    
    subgraph "Assertion System (yao/assert)"
        Asserter["Universal Asserter<br/>8 Types"]
        Rules["equals, contains, regex<br/>json_path, type<br/>script, agent"]
    end
    
    subgraph "Test Execution"
        Runner["Test Runner"]
        State["State Machine<br/>Simulator"]
        Analysis["Stability Analysis<br/>N-run validation"]
    end
    
    Framework --> Standard
    Framework --> Dynamic
    Framework --> Script
    
    Standard --> Asserter
    Dynamic --> State
    Script --> Runner
    
    State --> Analysis
    
    style Framework fill:#e8f5e9
    style Asserter fill:#fff4e1
    style State fill:#e1f5ff
```

**Sources:** [agent/test/DESIGN_V2.md:1-800](), [assert/asserter.go:1-300]()

### Test Modes

**Standard Mode:**
- Direct function calls with assertions
- Fast, deterministic
- Used for unit tests

**Dynamic Mode:**
- Simulator drives execution through states
- Tests complex scenarios (interrupts, errors, concurrent)
- Stability analysis with N-run validation

**Script Mode:**
- Custom test scripts in TypeScript
- Full control over test flow
- Access to all test utilities

**Sources:** [agent/test/DESIGN_V2.md]()

### Universal Assertion System

The `yao/assert` package provides 8 assertion types usable across the codebase:

```go
type Assertion struct {
    Type  string                 `json:"type"`  // Assertion type
    Value interface{}            `json:"value"` // Expected value
    Path  string                 `json:"path"`  // Optional: JSON path
    Use   string                 `json:"use"`   // Optional: agent/script ID
    // ... other fields
}
```

**Example Assertions:**

```json
// Type check
{"type": "type", "path": "data.count", "value": "number"}

// Contains check
{"type": "contains", "value": "success"}

// JSON path check
{"type": "json_path", "path": "data.items[0].id", "value": 123}

// Agent-based validation
{"type": "agent", "use": "validator", "instruction": "Check if output is valid"}
```

**Sources:** [assert/types.go](), [assert/asserter.go:1-300](), [agent/robot/executor/standard/validator.go]()

---

## API Integration

The framework provides three API forms for integration:

### Go API

```go
package api

// Assistant API
func Get(id string) (*Assistant, error)
func Stream(ctx *context.Context, assistantID string, messages []context.Message) (*context.Response, error)

// Robot API
func GetRobot(ctx *types.Context, memberID string) (*types.Robot, error)
func Trigger(ctx *types.Context, memberID string, req *TriggerRequest) (*TriggerResult, error)
func GetExecutions(ctx *types.Context, memberID string, query *ExecutionQuery) (*ExecutionResult, error)
```

**Sources:** [agent/assistant/load.go](), [agent/robot/api/api.go]()

### Process API

```go
// Yao Process registration
process.Register("assistant.Stream", processStream)
process.Register("robot.Trigger", processTrigger)
process.Register("robot.Executions", processExecutions)
process.Register("robot.Status", processStatus)
```

**Usage:**
```javascript
// In Yao scripts
const result = Process("assistant.Stream", "mohe", messages);
const trigger = Process("robot.Trigger", "mem_abc123", {
    type: "human",
    action: "task.add",
    messages: [{ role: "user", content: "Analyze sales data" }]
});
```

**Sources:** [agent/robot/api/process.go](), [agent/robot/TECHNICAL.md:330-423]()

### JSAPI (V8 Runtime)

```typescript
// Global object: assistant
const result = assistant.Stream("mohe", messages);

// Constructor: Robot (for specific robot instance)
const bot = new Robot("mem_abc123");
const state = bot.Status();
bot.Trigger({
    type: "human",
    action: "task.add",
    messages: [{ role: "user", content: "Prepare report" }]
});
const execs = bot.Executions({ status: "completed" });
```

**Sources:** [agent/robot/api/jsapi.go](), [agent/robot/TECHNICAL.md:425-743]()

---

## System Integration Points

The AI Agent Framework integrates with multiple Yao subsystems:

| Subsystem | Integration Point | Purpose |
|-----------|-------------------|---------|
| **User/Team** | `__yao.member` table | Robot members with `member_type='robot'` |
| **Job System** | `job.Execution` | Monitoring and progress tracking |
| **KB** | Qdrant/Neo4j | Knowledge base for search and learning |
| **MCP** | `mcp.Client` | Tool execution via Model Context Protocol |
| **Messenger** | `yao/messenger` | Email delivery for robot outputs |
| **Attachment** | `yao/attachment` | File handling in multimodal inputs |

**Sources:** [agent/robot/DESIGN.md:110-144](), [agent/assistant/agent.go](), [openapi/user/member.go]()

---

# Page: Assistant System

# Assistant System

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
- [agent/types/types.go](agent/types/types.go)
- [openai/types.go](openai/types.go)
- [yao/assistants/keyword/prompts.yml](yao/assistants/keyword/prompts.yml)
- [yao/assistants/keyword/src/index.ts](yao/assistants/keyword/src/index.ts)
- [yao/assistants/needsearch/prompts.yml](yao/assistants/needsearch/prompts.yml)
- [yao/assistants/needsearch/src/index.ts](yao/assistants/needsearch/src/index.ts)

</details>



The Assistant System provides LLM orchestration with streaming responses, tool execution, automated search, and agent delegation. It serves as the foundation for AI-powered assistants in Yao, handling the complete request-response lifecycle from input processing to output generation.

This document covers the streaming API, LLM connector abstraction, MCP tool execution with retry logic, automated search (web/KB/DB), the hook system for customization, and agent delegation for multi-agent workflows.

## Assistant Structure

The `Assistant` struct contains all configuration, prompts, tools, and knowledge sources for an assistant.

### Core Fields

| Field | Type | Description |
|-------|------|-------------|
| `ID` | string | Unique assistant identifier |
| `Connector` | string | LLM connector ID (e.g., "openai", "deepseek") |
| `Prompts` | []Prompt | System prompts for the assistant |
| `KB` | *KnowledgeBase | Knowledge base configuration with collections |
| `DB` | *Database | Database search configuration with models |
| `MCP` | []MCPServerConfig | MCP server configurations for tool access |
| `Search` | *Config | Search configuration (web/KB/DB) |
| `Uses` | *Uses | Wrapper configurations (vision, audio, search) |
| `HookScript` | *Script | TypeScript hook script for customization |

### Assistant Structure Diagram

```mermaid
graph TD
    Assistant["Assistant"] --> ID["ID: assistant_id"]
    Assistant --> Connector["Connector: openai/deepseek/etc"]
    Assistant --> Prompts["Prompts[]"]
    Assistant --> KB["KB: KnowledgeBase"]
    Assistant --> DB["DB: Database"]
    Assistant --> MCP["MCP: MCPServerConfig[]"]
    Assistant --> Search["Search: Config"]
    Assistant --> Uses["Uses: wrapper configs"]
    Assistant --> HookScript["HookScript: TypeScript hooks"]
    
    KB --> Collections["Collections[]"]
    DB --> Models["Models[]"]
    MCP --> MCPServers["MCP Servers & Tools"]
    Search --> WebConfig["Web: Tavily/etc"]
    Search --> KBConfig["KB: threshold/graph"]
    Search --> DBConfig["DB: max_results"]
    Uses --> Vision["Vision: agent/mcp"]
    Uses --> Audio["Audio: agent/mcp"]
    Uses --> SearchWrapper["Search: builtin/agent"]
```

Sources: [agent/assistant/types.go:29-39](), [agent/assistant/load.go:392-804]()

### Loading and Initialization

Assistants are loaded from the `/assistants` directory or storage:

1. **LoadPath()** - Loads from filesystem path [agent/assistant/load.go:313-390]()
2. **LoadStore()** - Loads from database storage [agent/assistant/load.go:223-274]()
3. **initialize()** - Initializes connector and registers scripts [agent/assistant/load.go:782-804]()

Global configuration is merged with assistant-specific configuration:
- Global prompts from `agent/prompts.yml`
- Global search config from `agent/search.yml`
- Global KB settings from `agent/kb.yml`

Sources: [agent/assistant/load.go:33-132](), [agent/load.go:26-110]()

## Stream API

The `Stream()` method is the main entry point for assistant execution, handling the complete request-response lifecycle.

### Stream Method Signature

```go
func (ast *Assistant) Stream(
    ctx *context.Context, 
    inputMessages []context.Message, 
    options ...*context.Options
) (*context.Response, error)
```

### Stream Execution Flow

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Stream as "Stream()"
    participant CreateHook as "HookScript.Create()"
    participant LLM as "executeLLMStream()"
    participant Tools as "executeToolCalls()"
    participant NextHook as "HookScript.Next()"
    participant Search as "executeAutoSearch()"
    
    Client->>Stream: Stream(ctx, inputMessages, options)
    
    Note over Stream: Initialize: EnterStack, InitBuffer
    
    Stream->>Stream: WithHistory(ctx, inputMessages)
    Note over Stream: Load chat history
    
    Stream->>CreateHook: Create(ctx, fullMessages, opts)
    CreateHook-->>Stream: HookCreateResponse
    
    alt Delegate from Create
        Stream->>Stream: handleDelegation()
        Note over Stream: Call target agent
    else Continue with LLM
        Stream->>Stream: BuildRequest(ctx, fullMessages)
        
        alt Auto Search Enabled
            Stream->>Search: executeAutoSearch()
            Search-->>Stream: ReferenceContext
            Stream->>Stream: injectSearchContext()
        end
        
        Stream->>LLM: executeLLMStream()
        LLM-->>Stream: CompletionResponse
        
        alt Tool Calls Present
            loop Max 3 retries
                Stream->>Tools: executeToolCalls()
                Tools-->>Stream: ToolCallResult[]
                
                alt Has Retryable Errors
                    Stream->>LLM: executeLLMForToolRetry()
                else All Success
                    Note over Stream: Break retry loop
                end
            end
        end
        
        Stream->>NextHook: Next(ctx, payload)
        NextHook-->>Stream: NextHookResponse
        
        alt Delegate from Next
            Stream->>Stream: handleDelegation()
        else Return Data
            Stream->>Stream: buildStandardResponse()
        end
    end
    
    Note over Stream: FlushBuffer, CloseOutput
    Stream-->>Client: Response
```

Sources: [agent/assistant/agent.go:17-515]()

### Execution Phases

The `Stream()` method executes in several phases:

1. **Initialize** - Set up stack, buffer, capabilities [agent/assistant/agent.go:47-114]()
2. **History** - Load chat history and merge with input [agent/assistant/agent.go:125-139]()
3. **Create Hook** - Preprocess messages, optional early delegation [agent/assistant/agent.go:145-203]()
4. **LLM** - Build request, auto-search, execute LLM streaming [agent/assistant/agent.go:212-268]()
5. **Tool Calls** - Execute MCP tools with retry logic [agent/assistant/agent.go:273-404]()
6. **Next Hook** - Postprocess results, optional delegation [agent/assistant/agent.go:412-471]()
7. **Complete** - Send stream_end, flush buffer, close output [agent/assistant/agent.go:479-508]()

Sources: [agent/assistant/agent.go:17-515]()

## Context Management

The `Context` structure maintains state throughout the assistant execution lifecycle.

### Context Structure

| Field | Type | Description |
|-------|------|-------------|
| `ID` | string | Context ID for external interrupt identification |
| `ChatID` | string | Chat session identifier |
| `AssistantID` | string | Current assistant ID |
| `Memory` | *Memory | Agent memory (User/Team/Chat/Context spaces) |
| `Stack` | *Stack | Current call stack node |
| `Stacks` | map[string]*Stack | All stacks in this request |
| `Writer` | Writer | Output writer for streaming to client |
| `Buffer` | *ChatBuffer | Chat buffer for batch saving messages |
| `Authorized` | *AuthorizedInfo | User authorization information |
| `Locale` | string | User locale (e.g., "en", "zh-cn") |
| `Referer` | string | Request source (api/process/agent/etc) |
| `Accept` | Accept | Response format (standard/cui-web/etc) |

Sources: [agent/context/types.go:222-268]()

### Stack Tracking

The `Stack` structure tracks nested agent-to-agent calls:

| Field | Description |
|-------|-------------|
| `ID` | Unique stack node ID |
| `TraceID` | Shared trace ID for entire call tree |
| `AssistantID` | Assistant handling this call |
| `Depth` | Call depth in tree (0=root) |
| `ParentID` | Parent stack ID (empty for root) |
| `Path` | Full path from root: [root_id, parent_id, ..., this_id] |
| `Status` | Status: pending/running/completed/failed/timeout |

The stack system enables:
- Tracing recursive agent calls
- Preventing infinite recursion
- Managing output per call level
- Tracking execution metrics

Sources: [agent/context/types.go:313-343]()

### Message Structure

Messages follow OpenAI's chat completion format:

| Field | Type | Description |
|-------|------|-------------|
| `Role` | MessageRole | developer/system/user/assistant/tool |
| `Content` | interface{} | string or []ContentPart (multimodal) |
| `Name` | *string | Optional participant name |
| `ToolCallID` | *string | For tool messages: responding to this call |
| `ToolCalls` | []ToolCall | For assistant: tool calls to execute |
| `Refusal` | *string | For assistant: refusal message |

Sources: [agent/context/types.go:505-519]()

### Context Flow Diagram

```mermaid
graph TD
    RootCall["Root Call: Stack depth=0"] --> CreateStack["EnterStack()"]
    CreateStack --> InitBuffer["InitBuffer()"]
    
    RootCall --> Memory["Memory.User/Team/Chat/Context"]
    RootCall --> Writer["Writer: OpenAI/CUI adapter"]
    RootCall --> Buffer["Buffer: batch message saves"]
    
    RootCall --> |"Delegation"| ChildCall["Child Call: Stack depth=1"]
    ChildCall --> ChildStack["EnterStack()"]
    ChildStack --> |"inherits"| ParentContext["Parent Context"]
    
    ChildCall --> |"Delegation"| GrandchildCall["Grandchild: Stack depth=2"]
    
    ChildCall --> |"returns"| RootCall
    GrandchildCall --> |"returns"| ChildCall
    
    RootCall --> FlushBuffer["FlushBuffer()"]
    FlushBuffer --> Database["Save to DB"]
```

Sources: [agent/context/types.go:222-343](), [agent/context/stack.go:1-200]()

## LLM Integration

The assistant system abstracts LLM providers through the connector system.

### Connector Abstraction

The `GetConnector()` method resolves the LLM connector with priority handling:

```
Priority: opts.Connector > ast.Connector > defaultConnector
```

Returns:
1. `connector.Connector` - The gou connector instance
2. `*openai.Capabilities` - Model capabilities (from models.yml or connector settings)
3. `error` - Error if connector not found

Capabilities are resolved in this order:
1. User-defined in `agent/models.yml`
2. Connector's `Setting()["capabilities"]`
3. Default capabilities

Sources: [agent/assistant/agent.go:517-543]()

### LLM Stream Execution

The `executeLLMStream()` method handles the LLM API call:

```mermaid
graph TD
    BuildRequest["BuildRequest()"] --> ConvertContent["BuildContent()"]
    ConvertContent --> |"vision"| ImageToURL["Convert __yao.attachment:// to URLs"]
    ConvertContent --> |"non-vision"| TextOnly["Extract text from multimodal"]
    
    ConvertContent --> LLMCall["llm.Stream()"]
    LLMCall --> StreamHandler["handlers.DefaultStreamHandler()"]
    
    StreamHandler --> ChunkLoop["Process each chunk"]
    ChunkLoop --> ParseChunk["Parse chunk data"]
    ParseChunk --> SendOutput["ctx.SendStream()"]
    
    ParseChunk --> |"content"| ContentChunk["Text/Delta chunk"]
    ParseChunk --> |"tool_calls"| ToolChunk["Tool call chunk"]
    ParseChunk --> |"usage"| UsageChunk["Token usage"]
    
    SendOutput --> Adapter["Output Adapter"]
    Adapter --> |"standard"| OpenAIWriter["OpenAI format"]
    Adapter --> |"cui"| CUIWriter["CUI format"]
```

Sources: [agent/assistant/llm.go:1-150](), [agent/llm/handlers/stream.go:1-200]()

### Message Building

The `BuildRequest()` method prepares messages for the LLM:

1. **Build system messages** - Add prompts (global + assistant + hook-modified)
2. **Add conversation messages** - Include history and user input
3. **Build tools** - Collect MCP tools if configured
4. **Build options** - Set temperature, max_tokens, audio config

Content conversion happens inside `executeLLMStream()` based on model capabilities:
- Vision-capable: Keep multimodal content with image URLs
- Non-vision: Convert to text-only content

Sources: [agent/assistant/request.go:1-300]()

### Streaming to Client

Chunks are sent to the client through the output adapter:

| Accept Format | Adapter | Description |
|---------------|---------|-------------|
| `standard` | OpenAIWriter | OpenAI-compatible SSE format |
| `cui-web` | CUIWriter | CUI web format with action support |
| `cui-native` | CUIWriter | CUI native format |
| `cui-desktop` | CUIWriter | CUI desktop format |

Each adapter converts internal `message.Message` to the appropriate output format.

Sources: [agent/output/adapters/openai/writer.go:1-200](), [agent/output/adapters/cui/writer.go:1-250]()

## Hook System

The hook system provides extensibility points for customizing assistant behavior through TypeScript.

### Available Hooks

| Hook | Signature | Called When | Purpose |
|------|-----------|-------------|---------|
| `Create` | `(ctx, messages, opts)` | Before LLM call | Preprocess messages, modify options, early delegation |
| `Next` | `(ctx, payload)` | After LLM/tools | Postprocess results, custom response, delegation |

Sources: [agent/assistant/hook/hook.go:1-200]()

### Create Hook

Called at the beginning of `Stream()`, before any LLM processing.

**Input:**
- `ctx: Context` - Request context
- `messages: Message[]` - Full messages with history
- `options: Options` - Request options

**Output: HookCreateResponse**

| Field | Type | Description |
|-------|------|-------------|
| `Messages` | []Message | Modified messages to send to LLM |
| `Audio` | *AudioConfig | Override audio configuration |
| `Temperature` | *float64 | Override temperature |
| `MCPServers` | []MCPServerConfig | Add/override MCP servers |
| `PromptPreset` | string | Select prompt preset |
| `DisableGlobalPrompts` | *bool | Disable global prompts |
| `Connector` | string | Override connector |
| `Uses` | *Uses | Override wrapper configurations |
| `Search` | any | Override search behavior (bool/SearchIntent) |
| `Delegate` | *DelegateConfig | Delegate to another agent (skip LLM) |

**Early Delegation Example:**

```typescript
function Create(ctx: agent.Context, messages: agent.Message[], options: agent.Options): agent.HookCreateResponse {
  // Route to specialized agent based on query
  if (messages[0].content.includes("image")) {
    return {
      delegate: {
        agent_id: "vision_specialist",
        messages: messages
      }
    }
  }
  return null
}
```

Sources: [agent/context/types.go:359-402](), [agent/assistant/agent.go:145-203]()

### Next Hook

Called after LLM completion and tool execution, before returning to client.

**Input:**
- `ctx: Context` - Request context
- `payload: NextHookPayload` - Contains messages, completion, tools

**NextHookPayload:**

| Field | Type | Description |
|-------|------|-------------|
| `Messages` | []Message | Full conversation messages |
| `Completion` | *CompletionResponse | LLM completion response |
| `Tools` | []ToolCallResponse | Tool execution results |

**Output: NextHookResponse**

| Field | Type | Description |
|-------|------|-------------|
| `Delegate` | *DelegateConfig | Delegate to another agent |
| `Data` | interface{} | Custom response data |
| `Metadata` | map[string]interface{} | Debug metadata |

**Response Modes:**

1. **Standard Mode** - Return `null`, use standard CompletionResponse
2. **Custom Data Mode** - Return `{data: {...}}`, wrap custom data in Response
3. **Delegation Mode** - Return `{delegate: {...}}`, call another agent

**Delegation Example:**

```typescript
function Next(ctx: agent.Context, payload: agent.NextHookPayload): agent.NextHookResponse {
  // Check if result needs validation
  if (payload.completion.content.includes("NEED_VALIDATION")) {
    return {
      delegate: {
        agent_id: "validator",
        messages: [{
          role: "user",
          content: "Validate: " + payload.completion.content
        }]
      }
    }
  }
  return null
}
```

Sources: [agent/context/types.go:404-459](), [agent/assistant/next.go:1-250]()

### Hook Execution Diagram

```mermaid
sequenceDiagram
    participant Stream as "Stream()"
    participant CreateHook as "HookScript.Create()"
    participant LLM as "LLM"
    participant NextHook as "HookScript.Next()"
    
    Stream->>CreateHook: Create(ctx, messages, opts)
    
    alt Delegate Response
        CreateHook-->>Stream: {delegate: {agent_id, messages}}
        Stream->>Stream: handleDelegation()
        Note over Stream: Skip LLM, call target agent
    else Modify Options
        CreateHook-->>Stream: {connector: "gpt-4", search: true}
        Stream->>LLM: Call with modified options
    else Standard Flow
        CreateHook-->>Stream: null
        Stream->>LLM: Call with original options
    end
    
    LLM-->>Stream: Completion
    Stream->>NextHook: Next(ctx, {messages, completion, tools})
    
    alt Delegate Response
        NextHook-->>Stream: {delegate: {agent_id, messages}}
        Stream->>Stream: handleDelegation()
    else Custom Data
        NextHook-->>Stream: {data: {...}}
        Stream->>Stream: buildStandardResponse()
    else Standard
        NextHook-->>Stream: null
        Stream->>Stream: buildStandardResponse()
    end
```

Sources: [agent/assistant/agent.go:145-203](), [agent/assistant/agent.go:412-471](), [agent/assistant/next.go:1-250]()

## Tool Execution

The assistant system executes MCP (Model Context Protocol) tools with automatic retry logic.

### Tool Call Flow

```mermaid
graph TD
    LLMResponse["LLM Response with tool_calls"] --> ParseTools["Parse ToolCalls"]
    ParseTools --> ExecuteTools["executeToolCalls()"]
    
    ExecuteTools --> Loop["For each tool call"]
    Loop --> ParseName["ParseMCPToolName()"]
    ParseName --> |"server_id"| GetClient["mcp.GetClient(server_id)"]
    ParseName --> |"tool_name"| GetClient
    
    GetClient --> CallTool["mcp.CallTool()"]
    CallTool --> Result["ToolCallResult"]
    
    Result --> |"success"| Success["IsRetryableError=false"]
    Result --> |"param error"| Retryable["IsRetryableError=true"]
    Result --> |"MCP error"| NonRetryable["IsRetryableError=false"]
    
    Success --> CheckAll["Check all results"]
    Retryable --> CheckAll
    NonRetryable --> CheckAll
    
    CheckAll --> |"all success"| Done["Return results"]
    CheckAll --> |"has retryable"| Retry["Retry with LLM"]
    CheckAll --> |"non-retryable"| Error["Return error"]
    
    Retry --> BuildRetry["buildToolRetryMessages()"]
    BuildRetry --> RetryLLM["executeLLMForToolRetry()"]
    RetryLLM --> ExecuteTools
```

Sources: [agent/assistant/tool.go:1-300](), [agent/assistant/agent.go:273-404]()

### Retry Logic

Tool calls retry up to **3 times** for retryable errors:

**Retryable Errors** (LLM can fix):
- Missing required parameters
- Invalid parameter type
- Validation failures
- Tool not found

**Non-Retryable Errors** (MCP internal):
- Network errors
- Service unavailable
- Permission denied
- Timeout

**Retry Process:**

1. Execute all tool calls in parallel
2. Check for errors:
   - All success → Break, continue
   - Has retryable errors → Build retry messages
   - Only non-retryable errors → Return error
3. Build retry messages:
   - Add assistant message with tool_calls
   - Add tool messages with results/errors
   - Add system message explaining retry
4. Call LLM again with retry messages
5. Repeat up to 3 times

Sources: [agent/assistant/agent.go:273-404](), [agent/assistant/agent.go:678-724]()

### Tool Call Result

The `ToolCallResult` structure tracks execution:

| Field | Type | Description |
|-------|------|-------------|
| `ToolCallID` | string | Matches LLM's tool_calls[].id |
| `Name` | string | Formatted: "server_id__tool_name" |
| `Content` | string | JSON result or error message |
| `Error` | error | Error if call failed |
| `IsRetryableError` | bool | Whether LLM should retry |

Helper methods:
- `Server()` - Extract server ID from name
- `Tool()` - Extract tool name without prefix
- `ParsedContent()` - Parse MCP ToolContent array to actual value

Sources: [agent/assistant/types.go:50-151]()

## Automated Search

The assistant system provides automated search across web, knowledge base, and database sources.

### Search Intent Detection

The `shouldAutoSearch()` method determines if search is needed using the `__yao.needsearch` agent:

**Skip Conditions:**
- `opts.Skip.Search = true`
- `createResponse.Search = false`
- `uses.search = "disabled"`
- No search configuration
- Intent detection returns false

**Search Intent Structure:**

| Field | Type | Description |
|-------|------|-------------|
| `NeedSearch` | bool | Whether search is needed |
| `SearchTypes` | []string | Types to search: "web", "kb", "db" |
| `Confidence` | float64 | Confidence level (0-1) |
| `Reason` | string | Reason for decision |

Sources: [agent/assistant/search.go:19-233]()

### Intent Detection Flow

```mermaid
sequenceDiagram
    participant Search as "executeAutoSearch()"
    participant Intent as "checkSearchIntent()"
    participant NeedSearch as "__yao.needsearch agent"
    
    Search->>Intent: checkSearchIntent()
    Intent->>Intent: buildContextMessage()
    Note over Intent: Combine conversation context
    
    Intent->>NeedSearch: Stream(ctx, messages, opts)
    Note over NeedSearch: Skip: History=true, Search=true, Output=true
    
    NeedSearch-->>Intent: Response with SearchIntent JSON
    Intent->>Intent: parseSearchIntent()
    
    alt need_search = true
        Intent-->>Search: SearchIntent{types: ["web","kb"]}
        Search->>Search: Continue with search
    else need_search = false
        Intent-->>Search: nil
        Search->>Search: Skip search
    end
```

Sources: [agent/assistant/search.go:148-233]()

### Search Execution

The `executeAutoSearch()` method performs searches based on intent:

**Search Types:**

| Type | Source | Configuration |
|------|--------|---------------|
| Web | Tavily/Bing/etc | `search.web.provider`, `max_results` |
| KB | Qdrant | `search.kb.threshold`, `graph` |
| DB | Xun | `search.db.max_results`, auth where clauses |

**Keyword Extraction (Web only):**

For web search, keywords are optionally extracted using:
- Built-in extractor: `uses.keyword = "builtin"`
- Agent extractor: `uses.keyword = "agent_id"`
- MCP extractor: `uses.keyword = "mcp:server.tool"`

**Search Flow:**

```mermaid
graph TD
    Execute["executeAutoSearch()"] --> Intent["Get SearchIntent"]
    Intent --> BuildReq["buildSearchRequests()"]
    
    BuildReq --> |"web"| ExtractKeywords["Extract Keywords"]
    ExtractKeywords --> WebReq["Web Search Request"]
    
    BuildReq --> |"kb"| FilterKB["FilterKBCollectionsByAuth()"]
    FilterKB --> KBReq["KB Search Request"]
    
    BuildReq --> |"db"| BuildAuthWhere["BuildDBAuthWheres()"]
    BuildAuthWhere --> DBReq["DB Search Request"]
    
    WebReq --> Searcher["searcher.All()"]
    KBReq --> Searcher
    DBReq --> Searcher
    
    Searcher --> Results["Search Results"]
    Results --> BuildRef["BuildReferenceContext()"]
    BuildRef --> RefCtx["ReferenceContext"]
    
    RefCtx --> XML["XML format"]
    RefCtx --> Prompt["Citation prompt"]
    RefCtx --> References["Reference array"]
```

Sources: [agent/assistant/search.go:434-889]()

### Reference Context Injection

Search results are injected into messages as a system message:

1. Build XML context with search results
2. Add citation prompt
3. Insert as system message after existing system messages
4. LLM uses references when generating response

**Citation Format:**

Configured in `search.citation.format`:
- Default: `#ref:{id}`
- Example: "According to #ref:1, the answer is..."

Sources: [agent/assistant/search.go:892-923]()

### Search Configuration Merging

Search configuration is merged in this order:

1. System defaults (from `searchDefaults.SystemDefaults`)
2. Global config (from `agent/search.yml`)
3. Assistant config (from `assistant/package.yao`)
4. Hook override (from `createResponse.Uses`)

Sources: [agent/assistant/search.go:368-432](), [agent/load.go:298-323]()

## Agent Delegation

The assistant system supports recursive agent-to-agent calls through delegation.

### Delegation Triggers

Delegation can occur at two points:

1. **From Create Hook** - Early routing before LLM [agent/assistant/agent.go:173-202]()
2. **From Next Hook** - After LLM based on results [agent/assistant/next.go:50-120]()

### Delegation Configuration

The `DelegateConfig` structure specifies the target agent:

| Field | Type | Description |
|-------|------|-------------|
| `AgentID` | string | Required: target agent ID |
| `Messages` | []Message | Messages to send to target |
| `Options` | map[string]interface{} | Optional: call-level options |

Sources: [agent/context/types.go:435-440]()

### Delegation Flow

```mermaid
sequenceDiagram
    participant RootAgent as "Root Agent (depth=0)"
    participant CreateHook as "Create Hook"
    participant Delegate as "handleDelegation()"
    participant ChildAgent as "Child Agent (depth=1)"
    participant NextHook as "Next Hook"
    
    RootAgent->>CreateHook: Create(ctx, messages)
    
    alt Early Delegation
        CreateHook-->>RootAgent: {delegate: {agent_id: "specialist"}}
        RootAgent->>Delegate: handleDelegation()
        Delegate->>ChildAgent: Stream(ctx, messages)
        
        Note over ChildAgent: Inherits ctx.Stack.ParentID
        Note over ChildAgent: ctx.Stack.Depth = 1
        
        ChildAgent-->>Delegate: Response
        Delegate-->>RootAgent: Return delegated response
    else Continue with LLM
        CreateHook-->>RootAgent: null
        RootAgent->>RootAgent: executeLLMStream()
        RootAgent->>NextHook: Next(ctx, payload)
        
        alt Next Delegation
            NextHook-->>RootAgent: {delegate: {agent_id: "validator"}}
            RootAgent->>Delegate: handleDelegation()
            Delegate->>ChildAgent: Stream(ctx, messages)
            ChildAgent-->>Delegate: Response
            Delegate-->>RootAgent: Return delegated response
        else Standard Response
            NextHook-->>RootAgent: {data: {...}}
            RootAgent->>RootAgent: buildStandardResponse()
        end
    end
```

Sources: [agent/assistant/agent.go:173-202](), [agent/assistant/next.go:50-120]()

### Stack Management

Each delegation creates a new stack level:

- **Root call**: `depth=0`, `parent_id=""`, `path=[root_id]`
- **Child call**: `depth=1`, `parent_id=root_id`, `path=[root_id, child_id]`
- **Grandchild**: `depth=2`, `parent_id=child_id`, `path=[root_id, child_id, grandchild_id]`

The stack prevents infinite recursion and enables trace logging.

Sources: [agent/context/stack.go:1-200]()

### Output Management

Only the root agent sends `stream_start` and `stream_end` events:

```go
if ctx.Stack != nil && ctx.Stack.IsRoot() {
    ast.sendAgentStreamStart(ctx, streamHandler, streamStartTime)
    // ... streaming ...
    ast.sendAgentStreamEnd(ctx, streamHandler, streamStartTime, "completed", nil, completionResponse)
    ctx.CloseOutput()
}
```

Nested agents skip these events to avoid duplicate output markers.

Sources: [agent/assistant/agent.go:106-108](), [agent/assistant/agent.go:479-508]()

## Buffer and Storage

The assistant system uses a chat buffer for batch saving messages and resume steps.

### Chat Buffer

The `ChatBuffer` collects messages and steps during execution, then flushes to database on completion:

**Buffer Structure:**

| Field | Type | Description |
|-------|------|-------------|
| `messages` | []Message | User and assistant messages |
| `steps` | []ResumeStep | Execution steps (for resume) |
| `mu` | sync.Mutex | Thread-safe access |

**Operations:**

```go
// Initialize buffer (root stack only)
ast.InitBuffer(ctx)

// Buffer user input
ast.BufferUserInput(ctx, messages)

// Track execution steps
ast.BeginStep(ctx, stepType, input)
ast.CompleteStep(ctx, output)

// Flush on completion/error
ast.FlushBuffer(ctx, status, error)
```

Sources: [agent/assistant/buffer.go:1-300]()

### Buffer Flow

```mermaid
graph TD
    InitBuffer["InitBuffer()"] --> |"root only"| CreateBuffer["ctx.Buffer = &ChatBuffer{}"]
    
    Stream["Stream()"] --> BufferUserInput["BufferUserInput()"]
    BufferUserInput --> Buffer["ctx.Buffer.messages"]
    
    Stream --> BeginStep["BeginStep(type, input)"]
    BeginStep --> StepBuffer["ctx.Buffer.steps"]
    
    Stream --> CompleteStep["CompleteStep(output)"]
    CompleteStep --> StepBuffer
    
    Stream --> |"defer"| FlushBuffer["FlushBuffer(status, error)"]
    FlushBuffer --> SaveMessages["memory.SaveMessages()"]
    FlushBuffer --> SaveSteps["memory.SaveResumeSteps()"]
    
    SaveMessages --> Database["Database"]
    SaveSteps --> Database
```

Sources: [agent/assistant/buffer.go:1-300](), [agent/assistant/agent.go:65-91]()

### Resume Steps

Resume steps track execution for resuming interrupted conversations:

**Step Types:**

| Type | Description |
|------|-------------|
| `hook_create` | Create hook execution |
| `hook_next` | Next hook execution |
| `llm` | LLM completion |
| `tool` | Tool call execution |
| `search` | Search execution |

Each step records:
- Input messages/data
- Output content/results
- Timestamp and status
- Error if failed

This enables:
- Debugging failed executions
- Resuming interrupted conversations
- Analyzing execution traces

Sources: [agent/memory/resume.go:1-200]()

### Message Storage

Messages are saved to memory with four storage spaces:

1. **User Space** - User-specific data (profile, preferences)
2. **Team Space** - Team-specific data (shared knowledge)
3. **Chat Space** - Chat session messages and history
4. **Context Space** - Request-scoped temporary data

The buffer batch-saves messages only on successful completion, avoiding partial saves during errors.

Sources: [agent/memory/types.go:1-150]()

## Conclusion

The Assistant API and Message Flow system provides a comprehensive framework for building AI assistants with key features including:

1. A standardized API for AI assistant interaction
2. Stream-based message processing architecture
3. Context management for conversation state
4. Hook system for behavior customization
5. Error handling with automatic retry mechanisms
6. JavaScript integration for client applications

These components work together to create a flexible and powerful system for developing AI-powered conversational interfaces.

Sources: [neo/assistant/api.go](neo/assistant/api.go), [neo/message/message.go](neo/message/message.go), [neo/context/context.go](neo/context/context.go), [neo/assistant/hooks.go](neo/assistant/hooks.go)

---

# Page: Robot Agent System

# Robot Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [assert/asserter.go](assert/asserter.go)
- [assert/asserter_test.go](assert/asserter_test.go)
- [assert/helpers.go](assert/helpers.go)

</details>



## Purpose and Scope

The Robot Agent System implements autonomous AI team members that can work independently, make decisions, and execute tasks without user input. Robots are first-class team members stored in the `__yao.member` table alongside human users, with scheduling capabilities, autonomous execution, and learning from experience.

This page covers the robot agent execution system, including the 6-phase pipeline, trigger mechanisms, concurrency control, and validation. For general-purpose LLM orchestration and assistant APIs, see [Assistant System](#5.1). For testing robot agents, see [Agent Testing Framework](#5.3).

**Sources:** [agent/robot/DESIGN.md:1-15](), [agent/robot/TECHNICAL.md:1-10]()

---

## System Architecture

### Overview

The Robot Agent System follows a scheduling-based architecture where robots are loaded into an in-memory cache, triggered by various sources (clock, human, event), queued for execution, and run through a 6-phase pipeline by worker threads. Each execution creates a corresponding `job.Execution` record for monitoring.

```mermaid
graph TB
    subgraph "Triggers"
        Clock["Clock Trigger<br/>(times/interval/daemon)"]
        Human["Human Intervention<br/>(Manager.Intervene)"]
        Event["Event Trigger<br/>(Manager.HandleEvent)"]
    end
    
    subgraph "Manager (Central Orchestrator)"
        Manager["Manager<br/>manager/manager.go"]
        Cache["Cache<br/>cache/cache.go<br/>(__yao.member)"]
        Dedup["Dedup<br/>dedup/dedup.go"]
    end
    
    subgraph "Pool & Queue"
        Pool["Pool<br/>pool/pool.go"]
        Queue["Priority Queue<br/>pool/queue.go"]
        Worker1["Worker 1"]
        Worker2["Worker 2"]
        WorkerN["Worker N"]
    end
    
    subgraph "Executor (Phase Pipeline)"
        Executor["Executor<br/>executor/standard/executor.go"]
        P0["P0: Inspiration<br/>inspiration.go"]
        P1["P1: Goals<br/>goals.go"]
        P2["P2: Tasks<br/>tasks.go"]
        P3["P3: Run<br/>run.go + runner.go"]
        P4["P4: Delivery<br/>delivery.go"]
        P5["P5: Learning<br/>learning.go"]
    end
    
    subgraph "Storage"
        JobExec["job.Execution<br/>job/execution.go"]
        AgentExec["agent_execution table<br/>(persistence)"]
        KB["Knowledge Base<br/>(learning storage)"]
    end
    
    Clock --> Manager
    Human --> Manager
    Event --> Manager
    
    Manager --> Cache
    Manager --> Dedup
    Manager --> Pool
    
    Pool --> Queue
    Queue --> Worker1
    Queue --> Worker2
    Queue --> WorkerN
    
    Worker1 --> Executor
    Worker2 --> Executor
    WorkerN --> Executor
    
    Executor --> P0
    P0 --> P1
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> P5
    
    Executor --> JobExec
    P5 --> AgentExec
    P5 --> KB
```

**Sources:** [agent/robot/DESIGN.md:16-80](), [agent/robot/TECHNICAL.md:100-155]()

### Core Components

The system is organized into loosely-coupled packages with no circular dependencies:

| Package | Purpose | Key Files |
|---------|---------|-----------|
| `types/` | Pure type definitions, no logic | [agent/robot/types/enums.go](), [agent/robot/types/robot.go](), [agent/robot/types/config.go]() |
| `cache/` | In-memory robot storage | [agent/robot/cache/cache.go](), [agent/robot/cache/load.go]() |
| `manager/` | Central orchestration, trigger handling | [agent/robot/manager/manager.go]() |
| `pool/` | Worker pool & priority queue | [agent/robot/pool/pool.go](), [agent/robot/pool/queue.go]() |
| `trigger/` | Trigger validation & control utilities | [agent/robot/trigger/trigger.go](), [agent/robot/trigger/clock.go]() |
| `executor/` | Phase execution (pluggable) | [agent/robot/executor/standard/executor.go]() |
| `job/` | Job system integration | [agent/robot/job/job.go](), [agent/robot/job/execution.go]() |

**Sources:** [agent/robot/TECHNICAL.md:1-98]()

---

## Team Integration

### Storage Model

Robots are stored in the `__yao.member` table with `member_type='robot'`. This unified model allows both humans and robots to be managed through the same team APIs.

**Key fields for robot agents:**

| Field | Type | Description |
|-------|------|-------------|
| `member_id` | string | Globally unique member ID |
| `team_id` | string | Team the robot belongs to |
| `member_type` | enum | `'robot'` (vs `'user'`) |
| `autonomous_mode` | bool | Enable autonomous execution |
| `robot_status` | enum | `idle`, `working`, `paused`, `error`, `maintenance` |
| `robot_config` | JSON | Configuration (see below) |
| `system_prompt` | text | Identity & role definition |
| `robot_email` | string | Robot's email address (for delivery) |

**Sources:** [agent/robot/DESIGN.md:110-145](), [agent/robot/types/robot.go:12-36]()

### Runtime Representation

The `Robot` struct represents a runtime instance loaded from the database:

```mermaid
graph LR
    DB["__yao.member<br/>(member_type='robot')"]
    Cache["types.Robot struct<br/>cache/cache.go"]
    Exec["types.Execution<br/>(1:N relationship)"]
    
    DB -->|"Load"| Cache
    Cache -->|"TryAcquireSlot()"| Exec
    Exec -->|"RemoveExecution()"| Cache
```

The `Robot` struct manages concurrent executions:

- **`CanRun()`**: Read-only check if robot can accept new execution
- **`TryAcquireSlot(exec)`**: Atomic check-and-acquire to prevent race conditions
- **`AddExecution(exec)` / `RemoveExecution(execID)`**: Track running executions
- **`RunningCount()`**: Current number of running executions
- **`GetExecution(execID)` / `GetExecutions()`**: Query running executions

**Sources:** [agent/robot/types/robot.go:38-116](), [agent/robot/types/robot_test.go:241-354]()

---

## Trigger System

### Trigger Types

The robot execution can be triggered by three sources, all flowing through the `Manager`:

```mermaid
graph TB
    subgraph "Trigger Sources"
        ClockTick["Clock (Internal)<br/>Manager.Tick()"]
        HumanAPI["Human (API)<br/>Manager.Intervene()"]
        EventAPI["Event (API)<br/>Manager.HandleEvent()"]
    end
    
    subgraph "Manager Processing"
        CheckEnabled["Check Trigger Enabled<br/>(config.triggers)"]
        LoadRobot["Load Robot from Cache"]
        CheckQuota["Check Quota<br/>(TryAcquireSlot)"]
        Dedup["Deduplication Check"]
        Submit["Submit to Pool"]
    end
    
    ClockTick --> CheckEnabled
    HumanAPI --> CheckEnabled
    EventAPI --> CheckEnabled
    
    CheckEnabled --> LoadRobot
    LoadRobot --> CheckQuota
    CheckQuota --> Dedup
    Dedup --> Submit
```

**Sources:** [agent/robot/DESIGN.md:189-205](), [agent/robot/manager/manager.go]()

### Clock Trigger Modes

| Mode | Description | Configuration | When to Use |
|------|-------------|---------------|-------------|
| `times` | Run at specific times | `times: ["09:00", "17:00"]`, `days: ["Mon", "Fri"]` | Daily reports, scheduled tasks |
| `interval` | Run every X duration | `every: "30m"` or `every: "1h"` | Polling, periodic checks |
| `daemon` | Run continuously (restart after completion) | No additional config | Real-time monitoring |

**Clock configuration:**

```go
type Clock struct {
    Mode    ClockMode `json:"mode"`              // times | interval | daemon
    Times   []string  `json:"times,omitempty"`   // ["09:00", "14:00"]
    Days    []string  `json:"days,omitempty"`    // ["Mon", "Tue"] or ["*"]
    Every   string    `json:"every,omitempty"`   // "30m", "1h"
    TZ      string    `json:"tz,omitempty"`      // "Asia/Shanghai"
    Timeout string    `json:"timeout,omitempty"` // "30m"
}
```

**Sources:** [agent/robot/types/config.go:91-143](), [agent/robot/trigger/clock.go]()

### Human Intervention Actions

When users manually trigger robots, they specify an `InterventionAction`:

| Action Category | Actions | Description |
|----------------|---------|-------------|
| Task | `task.add`, `task.cancel`, `task.update` | Modify task queue |
| Goal | `goal.adjust`, `goal.add`, `goal.complete`, `goal.cancel` | Modify goals |
| Plan | `plan.add`, `plan.remove`, `plan.update` | Schedule for later |
| Instruct | `instruct` | Direct command |

**Sources:** [agent/robot/types/enums.go:66-97]()

---

## The 6-Phase Execution Pipeline

### Pipeline Overview

Each robot execution flows through 6 phases. Clock-triggered executions start at P0, while Human/Event triggers skip P0 (they have explicit intent):

```mermaid
graph LR
    TriggerClock["Clock Trigger"]
    TriggerHuman["Human/Event Trigger"]
    
    P0["P0: Inspiration<br/>inspiration.go<br/>(Clock only)"]
    P1["P1: Goals<br/>goals.go"]
    P2["P2: Tasks<br/>tasks.go"]
    P3["P3: Run<br/>run.go"]
    P4["P4: Delivery<br/>delivery.go"]
    P5["P5: Learning<br/>learning.go"]
    
    TriggerClock --> P0
    TriggerHuman --> P1
    
    P0 --> P1
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> P5
```

| Phase | Agent | Input | Output | Purpose |
|-------|-------|-------|--------|---------|
| P0 | Inspiration | `ClockContext` + History | `InspirationReport` (markdown) | Gather context from time, data, news |
| P1 | Goals | Report or User Input | `Goals` (markdown) | Determine objectives |
| P2 | Tasks | Goals + Available Resources | `[]Task` (structured) | Break into executable tasks |
| P3 | Run | Tasks + Expert Agents | `[]TaskResult` | Execute with validation |
| P4 | Delivery | All Results | `DeliveryResult` | Format and send output |
| P5 | Learning | Execution Summary | `[]LearningEntry` | Save insights to KB |

**Sources:** [agent/robot/DESIGN.md:249-268](), [agent/robot/executor/standard/executor.go]()

### P0: Inspiration Phase (Clock Only)

P0 gathers contextual information to help the robot make informed decisions. The **ClockContext** is the key input, providing temporal awareness:

```go
type ClockContext struct {
    Now          time.Time // Current time
    Hour         int       // 0-23
    DayOfWeek    string    // Monday, Tuesday...
    DayOfMonth   int       // 1-31
    IsWeekend    bool
    IsMonthStart bool      // 1st-3rd of month
    IsMonthEnd   bool      // Last 3 days
    IsQuarterEnd bool
}
```

The Inspiration Agent uses this to decide what's important *now*. For example:
- 5pm Friday → Generate weekly report
- 1st of month → Review previous month
- 9am Monday → Check weekend activity

**Output:** `InspirationReport` (markdown)

```go
type InspirationReport struct {
    Clock   *ClockContext `json:"clock"`
    Content string        `json:"content"` // Markdown: Summary, Highlights, Opportunities, Risks
}
```

**Sources:** [agent/robot/DESIGN.md:269-306](), [agent/robot/types/clock.go](), [agent/robot/executor/standard/inspiration.go]()

### P1: Goals Phase

P1 converts inspiration or user input into concrete goals.

**For Clock Trigger:**
- Input: `InspirationReport` (with `ClockContext`)
- The agent knows "it's 5pm Friday" and decides goals accordingly

**For Human/Event Trigger:**
- Input: `TriggerInput` (user messages or event data)
- Skip P0 entirely (user provides explicit intent)

**Output:** `Goals` (markdown with optional delivery target)

```go
type Goals struct {
    Content  string          // Markdown: prioritized goals with reasoning
    Delivery *DeliveryTarget // Where to send results (optional)
}
```

Example Goals markdown:
```markdown
## Goals

1. [High] Analyze Q4 sales data
   - Reason: Need quarterly report by EOD

2. [Normal] Update CRM with new leads
   - Reason: 3 pending leads from yesterday
```

**Sources:** [agent/robot/DESIGN.md:308-346](), [agent/robot/executor/standard/goals.go](), [agent/robot/executor/standard/goals_test.go:96-133]()

### P2: Tasks Phase

P2 breaks goals into executable tasks, assigning each to an appropriate executor (Assistant, MCP tool, or Yao Process).

**Input:**
- `Goals` (from P1)
- Available resources: `config.resources.agents`, `config.resources.mcp`
- Delivery target (for output format guidance)

**Output:** `[]Task` (structured)

```go
type Task struct {
    ID              string            // Unique task ID
    Messages        []context.Message // Task description (text, images, files)
    GoalRef         string            // Which goal this relates to
    ExecutorType    ExecutorType      // assistant | mcp | process
    ExecutorID      string            // "experts.text-writer" | "filesystem.read_file" | "models.user.Find"
    Args            []any             // Additional arguments
    Order           int               // Execution order
    
    // Validation criteria (used in P3)
    ExpectedOutput  string            // What the task should produce
    ValidationRules []string          // Specific checks (rules or JSON assertions)
}
```

**Executor Type Formats:**

| Type | ExecutorID Format | Example |
|------|-------------------|---------|
| `assistant` | Agent ID | `experts.text-writer`, `experts.data-analyst` |
| `mcp` | `clientID.toolName` | `filesystem.read_file`, `slack.post_message` |
| `process` | Process name | `models.user.Find`, `scripts.send-email` |

**Sources:** [agent/robot/DESIGN.md:348-367](), [agent/robot/executor/standard/tasks.go](), [agent/robot/types/robot.go:214-237]()

### P3: Run Phase (Execution + Validation)

P3 is the most complex phase, executing tasks sequentially with multi-turn conversation support and two-layer validation.

```mermaid
graph TB
    subgraph "P3 Architecture"
        RunGo["run.go<br/>(Entry Point)<br/>RunExecution()"]
        RunnerGo["runner.go<br/>(Task Executor)<br/>ExecuteWithRetry()"]
        ValidatorGo["validator.go<br/>(Two-Layer Validation)<br/>ValidateWithContext()"]
    end
    
    subgraph "Runner Executors"
        AssistantExec["Assistant<br/>(Multi-turn)"]
        MCPExec["MCP Tool<br/>(Single-call)"]
        ProcessExec["Yao Process<br/>(Single-call)"]
    end
    
    subgraph "Validator Layers"
        Layer1["Layer 1: yao/assert<br/>(Rule-based)"]
        Layer2["Layer 2: Validation Agent<br/>(Semantic)"]
    end
    
    RunGo --> RunnerGo
    RunnerGo --> AssistantExec
    RunnerGo --> MCPExec
    RunnerGo --> ProcessExec
    
    AssistantExec --> ValidatorGo
    MCPExec --> ValidatorGo
    ProcessExec --> ValidatorGo
    
    ValidatorGo --> Layer1
    ValidatorGo --> Layer2
```

**Run Configuration:**

```go
type RunConfig struct {
    ContinueOnFailure   bool    // Continue to next task even if current fails
    ValidationThreshold float64 // Minimum score to pass (default: 0.6)
    MaxTurnsPerTask     int     // Max conversation turns for multi-turn tasks (default: 10)
}
```

**Multi-Turn Conversation Flow (Assistant tasks only):**

1. **Call** assistant and get result
2. **Validate** result (determines: `Complete`, `NeedReply`, `ReplyContent`)
3. **Reply** with `ReplyContent` if `NeedReply` is true
4. **Repeat** until `Complete` or max turns exceeded

**Validation Result:**

```go
type ValidationResult struct {
    // Basic validation
    Passed      bool     // Overall validation passed
    Score       float64  // 0-1 confidence score
    Issues      []string // What failed
    Suggestions []string // How to improve
    Details     string   // Detailed report (markdown)
    
    // Multi-turn conversation control
    Complete     bool   // Whether expected result is obtained
    NeedReply    bool   // Whether to continue conversation
    ReplyContent string // Content for next turn (if NeedReply)
}
```

**Two-Layer Validation:**

| Layer | Method | Speed | Use Case |
|-------|--------|-------|----------|
| 1. Rule-based | `yao/assert` | Fast | Type checks, contains, regex, json_path |
| 2. Semantic | Validation Agent | Slow | ExpectedOutput, complex criteria |

**Sources:** [agent/robot/DESIGN.md:369-474](), [agent/robot/executor/standard/run.go](), [agent/robot/executor/standard/runner.go](), [agent/robot/executor/standard/validator.go]()

### P3 Validation System: yao/assert

The `yao/assert` package provides universal assertion/validation used by the validator. It supports 8 assertion types:

| Type | Description | Example |
|------|-------------|---------|
| `equals` | Exact match | `{"type": "equals", "value": "success"}` |
| `contains` | Substring check | `{"type": "contains", "value": "total"}` |
| `not_contains` | Negative check | `{"type": "not_contains", "value": "error"}` |
| `json_path` | JSON path extraction | `{"type": "json_path", "path": "data.count", "value": 10}` |
| `regex` | Pattern matching | `{"type": "regex", "value": "^[A-Z].*"}` |
| `type` | Type checking | `{"type": "type", "value": "array"}` |
| `script` | Custom script | `{"type": "script", "script": "scripts.validate"}` |
| `agent` | AI validation | `{"type": "agent", "use": "validator"}` |

**Usage in ValidationRules:**

```json
{
  "validation_rules": [
    "output must be valid JSON",
    "must contain 'sales_total'",
    "{\"type\": \"type\", \"path\": \"growth_rate\", \"value\": \"number\"}"
  ]
}
```

**Sources:** [assert/asserter.go](), [assert/types.go](), [assert/asserter_test.go]()

### P4: Delivery Phase

P4 generates delivery content and pushes to the Delivery Center. **Key design principle:** The agent only generates content; the Delivery Center decides channels based on robot configuration.

```mermaid
graph TB
    DeliveryAgent["P4 Delivery Agent<br/>delivery.go"]
    DeliveryReq["DeliveryRequest<br/>(Content + Context)"]
    DeliveryCenter["Delivery Center<br/>(Internal)"]
    
    subgraph "Delivery Channels"
        Email["Email<br/>(yao/messenger)"]
        Webhook["Webhook<br/>(HTTP POST)"]
        Process["Process<br/>(Yao Process)"]
    end
    
    Config["Robot Config<br/>(delivery.preferences)"]
    
    DeliveryAgent --> DeliveryReq
    DeliveryReq --> DeliveryCenter
    Config --> DeliveryCenter
    
    DeliveryCenter --> Email
    DeliveryCenter --> Webhook
    DeliveryCenter --> Process
```

**Agent generates content only:**

```go
type DeliveryContent struct {
    Summary     string               // Brief 1-2 sentence summary
    Body        string               // Full markdown report
    Attachments []DeliveryAttachment // Output artifacts from P3
}

type DeliveryAttachment struct {
    Title       string // Human-readable title
    Description string // What this artifact is
    TaskID      string // Which task produced this
    File        string // Wrapper: __<uploader>://<fileID>
}
```

**Delivery Center reads preferences and executes:**

```yaml
delivery:
  preferences:
    email:
      enabled: true
      targets:
        - to: ["manager@company.com"]
          cc: ["team@company.com"]
    
    webhook:
      enabled: true
      targets:
        - url: "https://slack.com/webhook/sales"
        - url: "https://feishu.cn/webhook/reports"
    
    process:
      enabled: true
      targets:
        - name: "orders.UpdateStatus"
          args: ["completed"]
```

**File Wrapper Format:** Attachments use `yao/attachment` format: `__<uploader>://<fileID>`
- Example: `__yao.attachment://ccd472d11feb96e03a3fc468f494045c`
- Parse: `attachment.Parse(value)` → `(uploader, fileID, isWrapper)`

**Sources:** [agent/robot/DESIGN.md:486-683](), [agent/robot/types/robot.go:266-361]()

### P5: Learning Phase

P5 saves execution insights to the robot's private knowledge base for future reference.

**Private KB:** Each robot has its own KB collection: `robot_{team_id}_{member_id}_kb`

**Learning entry types:**

| Type | Description | Example |
|------|-------------|---------|
| `execution` | Execution record | What was done, what worked |
| `feedback` | Error/fix feedback | What failed, how it was fixed |
| `insight` | Pattern/tip insight | "When X happens, do Y" |

**Configuration:**

```go
type Learn struct {
    On    bool     `json:"on"`                  // Enable learning
    Types []string `json:"types,omitempty"`     // execution, feedback, insight
    Keep  int      `json:"keep,omitempty"`      // Days to keep (0 = forever)
}
```

**Sources:** [agent/robot/DESIGN.md:685-712](), [agent/robot/types/config.go:196-202]()

---

## Executor Modes

The executor supports three modes for different use cases:

```mermaid
graph LR
    Factory["executor.New()<br/>executor/executor.go"]
    
    Standard["Standard Mode<br/>standard/executor.go<br/>(Real LLM calls)"]
    DryRun["DryRun Mode<br/>dryrun/executor.go<br/>(Simulated)"]
    Sandbox["Sandbox Mode<br/>sandbox/executor.go<br/>(NOT IMPLEMENTED)"]
    
    Factory --> Standard
    Factory --> DryRun
    Factory --> Sandbox
```

| Mode | Status | Use Case | Description |
|------|--------|----------|-------------|
| `standard` | ✅ Implemented | Production | Real Agent calls, Job integration, full pipeline |
| `dryrun` | ✅ Implemented | Testing/Demo | Simulated execution without LLM calls |
| `sandbox` | ⬜ Not Implemented | Multi-tenant | Container-isolated (requires Docker/gVisor) |

**Configuration:**

```go
type ExecutorConfig struct {
    Mode        ExecutorMode `json:"mode,omitempty"`         // standard | dryrun | sandbox
    MaxDuration string       `json:"max_duration,omitempty"` // "30m"
}
```

**Standard Mode Features:**
- Real LLM API calls via Assistant framework
- Job system integration (`job.Execution` tracking)
- Full phase execution with validation
- Learning and KB updates

**DryRun Mode Features:**
- No LLM API calls (cost-free)
- Simulates phase outputs
- Used for scheduling/concurrency tests
- Callbacks for test verification

**Sandbox Mode (Future):**
- Container-level isolation (Docker/gVisor/Firecracker)
- For untrusted robot configurations
- Resource limits enforcement

**Sources:** [agent/robot/DESIGN.md:83-106](), [agent/robot/executor/executor.go](), [agent/robot/types/enums.go:194-223]()

---

## Concurrency Control

### Two-Level Quota System

The system enforces concurrency limits at two levels to prevent resource exhaustion:

```mermaid
graph TB
    GlobalPool["Global Pool<br/>pool/pool.go<br/>(10 workers, 100 queue)"]
    
    RobotA["Robot A<br/>Quota.Max = 3<br/>Running = 2"]
    RobotB["Robot B<br/>Quota.Max = 2<br/>Running = 2 (FULL)"]
    RobotC["Robot C<br/>Quota.Max = 3<br/>Running = 1"]
    
    GlobalPool --> RobotA
    GlobalPool --> RobotB
    GlobalPool --> RobotC
    
    RobotA -->|"Can accept"| Accept1["✓ New execution"]
    RobotB -->|"Full"| Reject["✗ Queue or reject"]
    RobotC -->|"Can accept"| Accept2["✓ New execution"]
```

**Level 1: Global Pool**
- Default: 10 workers, 100 queue size
- Configured via `pool.NewWithConfig()`
- Prevents system-wide overload

**Level 2: Per-Robot Quota**
- Default: 2 concurrent executions per robot
- Configured via `Quota.Max` in robot config
- Prevents single robot from monopolizing resources

**Atomic Slot Acquisition:**

The `Robot.TryAcquireSlot(exec)` method atomically checks quota and reserves a slot:

```go
func (r *Robot) TryAcquireSlot(exec *Execution) bool {
    r.execMu.Lock()
    defer r.execMu.Unlock()
    
    maxQuota := r.Config.Quota.GetMax()
    
    if len(r.executions) >= maxQuota {
        return false // Quota full
    }
    
    r.executions[exec.ID] = exec
    return true
}
```

This prevents race conditions between `CanRun()` check and `AddExecution()`.

**Priority Queue:**

Tasks are sorted by: `Robot Priority × 1000 + Trigger Priority × 100`

| Trigger Type | Priority |
|--------------|----------|
| `human` | Highest (user-initiated) |
| `event` | Medium |
| `clock` | Lowest |

**Sources:** [agent/robot/DESIGN.md:207-221](), [agent/robot/types/robot.go:49-73](), [agent/robot/types/robot_test.go:241-354](), [agent/robot/pool/pool.go]()

---

## Configuration

### Complete Robot Configuration

Robot configuration is stored in the `robot_config` JSON field of `__yao.member`:

```go
type Config struct {
    Triggers  *Triggers            // Enable/disable trigger types
    Clock     *Clock               // Clock trigger configuration
    Identity  *Identity            // Role and duties
    Quota     *Quota               // Concurrency limits
    KB        *KB                  // Shared knowledge base access
    DB        *DB                  // Shared database access
    Learn     *Learn               // Learning configuration
    Resources *Resources           // Available agents and tools
    Delivery  *DeliveryPreferences // Delivery preferences
    Events    []Event              // Event trigger configuration
    Executor  *ExecutorConfig      // Executor mode settings
}
```

**Identity Configuration:**

```go
type Identity struct {
    Role   string   `json:"role"`              // e.g., "Sales Manager"
    Duties []string `json:"duties,omitempty"`  // e.g., ["Track KPIs", "Generate reports"]
    Rules  []string `json:"rules,omitempty"`   // e.g., ["Only use verified data"]
}
```

**Quota Configuration:**

```go
type Quota struct {
    Max      int `json:"max"`      // Max concurrent executions (default: 2)
    Queue    int `json:"queue"`    // Queue size (default: 10)
    Priority int `json:"priority"` // 1-10 (default: 5)
}
```

**Resources Configuration:**

```go
type Resources struct {
    Phases map[Phase]string // Phase -> Agent ID (override defaults)
    Agents []string         // Available expert agents
    MCP    []MCPConfig      // Available MCP tools
}

// Default phase agents: __yao.inspiration, __yao.goals, etc.
// Override: {"phases": {"inspiration": "custom.inspiration"}}
```

**Complete Example:**

```yaml
triggers:
  clock: { enabled: true }
  intervene: { enabled: true }
  event: { enabled: false }

clock:
  mode: times
  times: ["09:00", "17:00"]
  days: ["Mon", "Tue", "Wed", "Thu", "Fri"]
  tz: "Asia/Shanghai"

identity:
  role: "Sales Manager"
  duties:
    - "Track daily KPIs"
    - "Generate weekly reports"
  rules:
    - "Use only verified data"
    - "Alert on anomalies"

quota:
  max: 3
  queue: 10
  priority: 8

resources:
  agents:
    - "experts.text-writer"
    - "experts.data-analyst"
  mcp:
    - { id: "filesystem", tools: ["read_file", "list_directory"] }

delivery:
  preferences:
    email:
      enabled: true
      targets:
        - to: ["manager@company.com"]

learn:
  on: true
  types: ["execution", "insight"]
  keep: 90  # days

executor:
  mode: standard
  max_duration: "30m"
```

**Sources:** [agent/robot/types/config.go](), [agent/robot/types/robot.go:370-406](), [agent/robot/DESIGN.md:714-1000]()

---

# Page: Agent Testing Framework

# Agent Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/assistant/next.go](agent/assistant/next.go)
- [agent/test/DESIGN.md](agent/test/DESIGN.md)
- [agent/test/DESIGN_V2.md](agent/test/DESIGN_V2.md)
- [agent/test/README.md](agent/test/README.md)
- [agent/test/assert.go](agent/test/assert.go)
- [agent/test/assert_agent_test.go](agent/test/assert_agent_test.go)
- [agent/test/assert_test.go](agent/test/assert_test.go)
- [agent/test/context.go](agent/test/context.go)
- [agent/test/dynamic_integration_test.go](agent/test/dynamic_integration_test.go)
- [agent/test/dynamic_runner.go](agent/test/dynamic_runner.go)
- [agent/test/dynamic_runner_test.go](agent/test/dynamic_runner_test.go)
- [agent/test/dynamic_types.go](agent/test/dynamic_types.go)
- [agent/test/input.go](agent/test/input.go)
- [agent/test/input_test.go](agent/test/input_test.go)
- [agent/test/loader.go](agent/test/loader.go)
- [agent/test/output.go](agent/test/output.go)
- [agent/test/resolver.go](agent/test/resolver.go)
- [agent/test/runner.go](agent/test/runner.go)
- [agent/test/script_assert.go](agent/test/script_assert.go)
- [agent/test/script_hooks.go](agent/test/script_hooks.go)
- [agent/test/types.go](agent/test/types.go)
- [bin/yao-dev](bin/yao-dev)
- [cmd/README.md](cmd/README.md)
- [cmd/agent/agent.go](cmd/agent/agent.go)
- [cmd/agent/test.go](cmd/agent/test.go)

</details>



The Agent Testing Framework provides comprehensive testing capabilities for Yao AI agents, supporting structured test cases, simulator-driven dynamic testing, stability analysis, and script testing for agent handler functions. This framework enables systematic validation of agent behavior across single-turn interactions, multi-turn conversations, and custom TypeScript handler logic.

For information about the Assistant system (the core agent execution engine being tested), see [5.1](#5.1). For Robot Agent system testing, see [5.2](#5.2).

---

## Overview

The Agent Testing Framework consists of three primary testing modes:

1. **Standard Mode**: Single-call testing with optional message history, validating agent responses against static or agent-driven assertions
2. **Dynamic Mode**: Simulator-driven multi-turn testing with checkpoint-based validation
3. **Script Mode**: Direct testing of agent handler scripts (hooks, tools, setup functions) with a Go-like testing interface

The framework supports multiple input sources (JSONL files, direct messages, agent-generated tests, script-generated tests), parallel execution, stability analysis through multiple runs, and extensible assertion mechanisms including LLM-powered semantic validation.

**Sources:** [agent/test/DESIGN_V2.md:1-1018](), [agent/test/README.md:1-1227]()

---

## Architecture and Core Components

```mermaid
graph TB
    CLI["yao agent test<br/>(cmd/agent/test.go)"]
    
    subgraph "Test Execution Engine"
        Executor["Executor<br/>(runner.go:20-27)"]
        ScriptRunner["ScriptRunner<br/>(script_runner.go)"]
        DynamicRunner["DynamicRunner<br/>(dynamic_runner.go:13-18)"]
    end
    
    subgraph "Input Processing"
        Resolver["Resolver<br/>(resolver.go:14-18)"]
        Loader["JSONLLoader<br/>(loader.go:16-20)"]
        InputParser["ParseInputWithOptions<br/>(input.go)"]
    end
    
    subgraph "Validation Layer"
        Asserter["Asserter<br/>(assert.go:18-26)"]
        HookExecutor["HookExecutor<br/>(script_hooks.go:17-23)"]
        TestingT["TestingT<br/>(script_assert.go:16-27)"]
    end
    
    subgraph "Test Modes"
        StandardMode["runSingleTest<br/>(runner.go:406-522)"]
        DynamicMode["RunDynamic<br/>(dynamic_runner.go:30-224)"]
        ScriptMode["Run<br/>(script_runner.go)"]
    end
    
    subgraph "Output Generation"
        OutputWriter["OutputWriter<br/>(output.go:13-19)"]
        Reporter["Reporter<br/>(reporter.go)"]
        AgentReporter["AgentReporter<br/>(reporter_agent.go)"]
    end
    
    CLI --> Executor
    CLI --> ScriptRunner
    
    Executor --> Resolver
    Executor --> Loader
    Resolver --> |"ResolveFromPath"| AgentInfo["AgentInfo"]
    Loader --> |"LoadFile"| TestCases["Case[]"]
    
    Executor --> StandardMode
    Executor --> DynamicMode
    StandardMode --> InputParser
    StandardMode --> Asserter
    StandardMode --> HookExecutor
    
    DynamicMode --> DynamicRunner
    DynamicRunner --> Simulator["Simulator Agent"]
    DynamicRunner --> Asserter
    DynamicRunner --> |"checkCheckpoints"| Checkpoints["CheckpointResult"]
    
    ScriptRunner --> TestingT
    ScriptRunner --> |"ExecuteScript"| V8Runtime["V8 Runtime"]
    
    Asserter --> |"static assertions"| StaticValidation["equals, contains,<br/>regex, json_path"]
    Asserter --> |"agent assertions"| AgentValidation["assistant.Get"]
    Asserter --> |"tool assertions"| ToolValidation["tool_called,<br/>tool_result"]
    
    Executor --> OutputWriter
    Executor --> Reporter
    Reporter --> AgentReporter
    
    style Executor fill:#e1f5ff
    style DynamicRunner fill:#fff4e1
    style Asserter fill:#e8f5e9
    style TestingT fill:#ffe1f5
```

**Test Execution Flow**: The `Executor` orchestrates test execution by resolving the agent under test, loading test cases from the input source, and dispatching to the appropriate execution mode based on test case configuration. The `Loader` parses JSONL files or invokes agent/script generators to produce `Case` objects. The `Resolver` determines the agent ID and configuration by traversing up from the input file path to locate `package.yao`.

**Validation Mechanisms**: The `Asserter` evaluates test outputs against assertions, supporting static rules (string matching, regex, JSON path extraction), agent-driven semantic validation (calling validator agents), and tool-specific assertions (verifying tool calls and results). The `HookExecutor` manages Before/After lifecycle hooks written in TypeScript.

**Sources:** [agent/test/runner.go:19-358](), [agent/test/types.go:68-163](), [agent/test/assert.go:17-33](), [agent/test/dynamic_runner.go:13-27]()

---

## Test Modes

### Standard Mode

Standard mode executes single-turn tests where each test case invokes the agent once with a predefined input (which may contain multi-turn message history). The agent's response is validated against assertions.

```mermaid
graph LR
    Input["Test Case<br/>(types.go:356-420)"]
    
    subgraph "Standard Execution Flow"
        Parse["ParseInputWithOptions<br/>(input.go:604-606)"]
        Context["NewTestContextFromOptions<br/>(context.go:18-95)"]
        Invoke["ast.Stream(ctx, messages, opts)<br/>(runner.go:479)"]
        Extract["extractOutput<br/>(runner.go:745-773)"]
        Validate["Asserter.Validate<br/>(assert.go:36-52)"]
    end
    
    Result["Result<br/>(types.go:621-656)"]
    
    Input --> |"input field"| Parse
    Parse --> |"context.Message[]"| Context
    Context --> Invoke
    Invoke --> |"context.Response"| Extract
    Extract --> |"output interface{}"| Validate
    Validate --> Result
    
    Before["Before Hook<br/>(script_hooks.go:78-166)"] -.-> |"optional"| Context
    After["After Hook<br/>(script_hooks.go:168-226)"] -.-> |"always runs"| Result
```

**Input Formats**: Test cases support three input formats:
- `string`: Converted to a single user message `[{role: "user", content: "..."}]`
- `Message`: Single message object with role and content
- `Message[]`: Full conversation history for multi-turn context

**Execution Flow**: The executor calls `runSingleTest` [runner.go:406-522]() which:
1. Executes optional `Before` hook [runner.go:428-440]()
2. Parses input to `context.Message[]` with file attachment support [runner.go:453-462]()
3. Creates timeout context [runner.go:473-476]()
4. Invokes `ast.Stream()` with messages and options [runner.go:479]()
5. Extracts output prioritizing Next hook data → Completion content → Tool results [runner.go:745-773]()
6. Validates output using `Asserter.Validate()` [runner.go:505-513]()
7. Executes optional `After` hook regardless of test result [runner.go:443-449]()

**Sources:** [agent/test/runner.go:406-522](), [agent/test/types.go:356-420](), [agent/test/input.go:596-619]()

### Dynamic Mode

Dynamic mode executes simulator-driven multi-turn conversations where a simulator agent generates user inputs, and the target agent responds. Checkpoints validate specific behaviors occur during the conversation.

```mermaid
graph TB
    TestCase["Test Case<br/>simulator + checkpoints<br/>(types.go:408-420)"]
    
    subgraph "Dynamic Execution Loop"
        Init["Initialize<br/>messages = []<br/>turn = 1"]
        SimInput["buildSimulatorInput<br/>(dynamic_runner.go:226-268)"]
        SimCall["callSimulator<br/>(dynamic_runner.go:270-313)"]
        SimOutput["SimulatorOutput<br/>message + goal_achieved"]
        
        AgentCall["ast.Stream(ctx, messages, opts)<br/>(dynamic_runner.go:168)"]
        AgentResponse["context.Response"]
        
        CheckCP["checkCheckpoints<br/>(dynamic_runner.go:373-452)"]
        UpdateCP["Update CheckpointResults<br/>(dynamic_types.go:78-99)"]
        
        GoalCheck{"Goal Achieved<br/>OR<br/>All Checkpoints?"}
        TurnCheck{"Turn < MaxTurns?"}
    end
    
    Result["DynamicResult<br/>(dynamic_types.go:6-27)"]
    
    TestCase --> Init
    Init --> SimInput
    SimInput --> SimCall
    SimCall --> SimOutput
    SimOutput --> |"add user message"| AgentCall
    AgentCall --> AgentResponse
    AgentResponse --> |"add assistant messages"| CheckCP
    CheckCP --> UpdateCP
    UpdateCP --> GoalCheck
    GoalCheck --> |"No"| TurnCheck
    TurnCheck --> |"Yes"| SimInput
    TurnCheck --> |"No"| Result
    GoalCheck --> |"Yes"| Result
```

**Simulator Contract**: The simulator agent receives `SimulatorInput` [dynamic_types.go:119-144]() containing:
- `persona`: User role description
- `goal`: What the user wants to achieve
- `conversation`: Current message history
- `turn_number`: Current turn (1-based)
- `checkpoints_reached` / `checkpoints_pending`: Progress tracking

The simulator returns `SimulatorOutput` [dynamic_types.go:147-156]() with:
- `message`: Next user input
- `goal_achieved`: Whether the goal is complete
- `reasoning`: Explanation of the strategy

**Checkpoint Validation**: After each agent response, `checkCheckpoints()` [dynamic_runner.go:373-452]() validates pending checkpoints against the combined output (content + tool results). Checkpoints support:
- `after` constraints: Dependencies on other checkpoints [dynamic_types.go:455]()
- `required` flag: Optional vs mandatory checkpoints [dynamic_types.go:459]()
- Agent assertions: Semantic validation by validator agents [dynamic_runner.go:424-448]()

**Termination Conditions**:
- All required checkpoints reached → `StatusPassed`
- Simulator signals `goal_achieved` but checkpoints missing → `StatusFailed`
- `max_turns` exceeded → `StatusFailed` [dynamic_runner.go:218-223]()
- Timeout exceeded → `StatusTimeout` [dynamic_runner.go:96-102]()

**Sources:** [agent/test/dynamic_runner.go:30-224](), [agent/test/dynamic_types.go:6-156]()

### Script Mode

Script mode directly tests TypeScript handler functions (hooks, tools, setup) using a Go-like testing interface with `TestingT` assertions.

```mermaid
graph LR
    ScriptInput["scripts.agent.module<br/>(resolver.go:248-259)"]
    
    subgraph "Script Test Execution"
        Resolve["ParseScriptRef<br/>agent + module"]
        Load["LoadTestScript<br/>(script_runner.go)"]
        V8["V8 Runtime<br/>Execute *_test.ts"]
        TestFuncs["Discover Test Functions<br/>(script_runner.go)"]
        Execute["ExecuteTest<br/>with TestingT"]
        Assertions["t.assert.*<br/>(script_assert.go:70-671)"]
    end
    
    ScriptReport["ScriptReport<br/>(script_types.go)"]
    
    ScriptInput --> Resolve
    Resolve --> Load
    Load --> V8
    V8 --> TestFuncs
    TestFuncs --> |"TestXxx functions"| Execute
    Execute --> Assertions
    Assertions --> |"collect results"| ScriptReport
    
    Context["Test Context<br/>user/team from CLI"] -.-> Execute
```

**Test Function Discovery**: Script runner scans for exported functions matching `Test*` pattern in `*_test.ts` files [script_runner.go](). Each function receives `TestingT` and `Context` parameters.

**Assertion Interface**: `TestingT` [script_assert.go:16-671]() provides methods:
- `t.assert.True(value, message)`: Boolean assertion
- `t.assert.Equal(a, b, message)`: Deep equality
- `t.assert.Contains(haystack, needle, message)`: Substring/element check
- `t.assert.NotNil(value, message)`: Null check
- `t.assert.Matches(value, pattern, message)`: Regex matching
- `t.assert.Agent(output, agentID, options)`: Agent-driven validation

**Custom Context Support**: The `--ctx` flag loads a JSON file with custom authorization data [types.go:166-186](), allowing tests to simulate different user/team contexts and data constraints.

**Sources:** [agent/test/script_assert.go:16-671](), [agent/test/resolver.go:248-273]()

---

## Input Sources and Resolution

```mermaid
graph TB
    CLI["-i flag input"]
    
    subgraph "Input Source Types"
        File["JSONL File<br/>./tests/inputs.jsonl"]
        Message["Direct Message<br/>'Hello world'"]
        AgentGen["Agent Generator<br/>agents:gen.agent?count=10"]
        ScriptGen["Script Generator<br/>scripts:gen.Generate"]
        ScriptTest["Script Test<br/>scripts.agent.module"]
    end
    
    subgraph "Input Source Detection"
        Detect["DetectInputMode<br/>(resolver.go:248-273)"]
        FileCheck{"ends with<br/>.jsonl or exists?"}
        PrefixCheck{"starts with<br/>scripts. ?"}
        Default["InputModeMessage"]
    end
    
    subgraph "Loading Mechanisms"
        LoadFile["JSONLLoader.LoadFile<br/>(loader.go:31-89)"]
        LoadAgent["GenerateTestCases<br/>(generator.go)"]
        LoadScript["LoadFromScript<br/>(loader.go:163-186)"]
        ScriptMode["RunScriptTests<br/>(runner.go:56-80)"]
    end
    
    TestCases["Case[]<br/>(types.go:356-420)"]
    
    CLI --> Detect
    Detect --> FileCheck
    FileCheck --> |"Yes"| File
    FileCheck --> |"No"| PrefixCheck
    PrefixCheck --> |"Yes"| ScriptTest
    PrefixCheck --> |"No"| Default
    
    File --> LoadFile
    Message --> |"CreateTestCaseFromMessage"| TestCases
    AgentGen --> LoadAgent
    ScriptGen --> LoadScript
    ScriptTest --> ScriptMode
    
    LoadFile --> TestCases
    LoadAgent --> TestCases
    LoadScript --> TestCases
    ScriptMode --> |"ScriptReport"| Output
    
    TestCases --> |"Standard/Dynamic"| Executor["Executor.RunTests"]
```

**Agent Resolution**: The `Resolver` determines the agent under test using multiple strategies [resolver.go:20-189]():
1. Explicit `-n` flag takes highest priority
2. For file mode: traverse up from input file to find `package.yao` [resolver.go:56-118]()
3. For message mode: traverse up from current working directory [resolver.go:41-54]()
4. `YAO_ROOT` environment variable provides fallback search path [resolver.go:87-115]()

**Agent ID Derivation**: The function `deriveAgentID()` [resolver.go:168-190]() converts directory paths to agent IDs by finding the "assistants" marker and joining subsequent path segments with dots:
- `/app/assistants/workers/system/keyword` → `workers.system.keyword`

**File Attachment Loading**: Test inputs support `file://` protocol for loading attachments [input.go:42-280]():
- Images: Base64-encoded with MIME type detection [input.go:169-217]()
- Audio: Format detection from extension [input.go:219-243]()
- Documents: Binary content encoding [input.go:245-280]()

**Sources:** [agent/test/resolver.go:20-273](), [agent/test/loader.go:16-186](), [agent/test/input.go:42-280]()

---

## Assertion System

The assertion system supports static pattern matching, agent-driven semantic validation, and tool execution verification.

```mermaid
graph TB
    TestCase["Case.Assert<br/>(types.go:372-373)"]
    
    subgraph "Assertion Parsing"
        Parse["parseAssertions<br/>(assert.go:119-151)"]
        Single["Single Assertion<br/>map[string]interface{}"]
        Multiple["Multiple Assertions<br/>[]interface{}"]
    end
    
    subgraph "Static Assertions"
        Equals["assertEquals<br/>(assert.go:240-256)"]
        Contains["assertContains<br/>(assert.go:258-278)"]
        Regex["assertRegex<br/>(assert.go:464-496)"]
        JSONPath["assertJSONPath<br/>(assert.go:292-355)"]
        Type["assertType<br/>(assert.go:498-525)"]
    end
    
    subgraph "Dynamic Assertions"
        ToolCalled["assertToolCalled<br/>(assert.go:651-766)"]
        ToolResult["assertToolResult<br/>(assert.go:768-916)"]
        Agent["assertAgent<br/>(assert.go:549-649)"]
    end
    
    subgraph "Agent Validation Flow"
        GetAST["assistant.Get(agentID)"]
        BuildReq["Build validation request<br/>output + criteria"]
        CallVal["ast.Stream(ctx, messages)"]
        ParseResp["Parse validator response<br/>passed + reason"]
    end
    
    Result["AssertionResult<br/>(types.go:542-558)"]
    
    TestCase --> Parse
    Parse --> Single
    Parse --> Multiple
    
    Single --> |"type field"| Router{"Assertion Type"}
    Router --> Equals
    Router --> Contains
    Router --> Regex
    Router --> JSONPath
    Router --> Type
    Router --> ToolCalled
    Router --> ToolResult
    Router --> Agent
    
    Agent --> GetAST
    GetAST --> BuildReq
    BuildReq --> CallVal
    CallVal --> ParseResp
    ParseResp --> Result
    
    Equals --> Result
    Contains --> Result
    JSONPath --> Result
    ToolCalled --> Result
```

**Static Assertion Types** [assert.go:200-525]():

| Type | Description | Example |
|------|-------------|---------|
| `equals` | Exact JSON match | `{"type": "equals", "value": {"status": "ok"}}` |
| `contains` | Substring/element presence | `{"type": "contains", "value": "success"}` |
| `not_contains` | Absence check | `{"type": "not_contains", "value": "error"}` |
| `regex` | Pattern matching | `{"type": "regex", "value": "(?i)order-\\d+"}` |
| `json_path` | JSONPath extraction | `{"type": "json_path", "path": "$.status", "value": "ready"}` |
| `type` | Type checking | `{"type": "type", "value": "array"}` |

**Tool Assertions** [assert.go:651-916]():

- **`tool_called`**: Verifies a tool was invoked, supporting:
  - String value: Suffix matching (e.g., `"setup"` matches `"agents_expense_tools__setup"`)
  - Array value: Any of the specified tools
  - Object value: Tool name + argument matching [assert.go:697-766]()

- **`tool_result`**: Validates tool execution results with:
  - Partial matching: Only specified fields are checked
  - Regex patterns: String values can use `regex:` prefix [assert.go:857-916]()
  - Success checking: Omit `result` to only verify no error [assert.go:830-843]()

**Agent-Driven Assertions** [assert.go:549-649](): The framework calls a validator agent with:
- `output`: The agent's response
- `input`: The original test input
- `criteria`: Validation requirements from assertion value
- `metadata`: Custom validation parameters from assertion options

The validator returns `{"passed": true/false, "reason": "..."}`. This enables semantic validation like "Response should be helpful and friendly" that goes beyond pattern matching.

**Sources:** [agent/test/assert.go:17-916](), [agent/test/types.go:494-558]()

---

## Before/After Hook System

The hook system enables test setup/teardown using TypeScript functions in `*_test.ts` files located in the agent's `src/` directory.

```mermaid
graph TB
    subgraph "Hook Execution Flow"
        BeforeAll["BeforeAll<br/>--before flag<br/>(types.go:149-154)"]
        
        subgraph "Per-Test Hooks"
            Before["Before<br/>tc.before field<br/>(types.go:399-401)"]
            Test["Test Execution<br/>(runner.go:479)"]
            After["After<br/>tc.after field<br/>(types.go:403-405)"]
        end
        
        AfterAll["AfterAll<br/>--after flag<br/>(types.go:152-154)"]
    end
    
    subgraph "Hook Execution Details"
        Parse["ParseHookRef<br/>(script_hooks.go:56-89)"]
        Load["Load *_test.ts<br/>(script_hooks.go:91-166)"]
        Context["Build Context<br/>with test case metadata"]
        V8Call["V8 Function Call<br/>(script_hooks.go:233-352)"]
        ReturnData["Return BeforeResult<br/>{data: any}"]
    end
    
    BeforeAll --> |"once"| Before
    Before --> Parse
    Parse --> Load
    Load --> Context
    Context --> V8Call
    V8Call --> ReturnData
    ReturnData --> Test
    Test --> |"always runs"| After
    After --> |"receives beforeData"| V8Call
    Before --> |"N times"| After
    After --> |"once"| AfterAll
```

**Hook Reference Format** [script_hooks.go:56-89]():
- `"Before"`: Uses first `*_test.ts` file found
- `"env_test.Before"`: Uses `src/env_test.ts`
- `"src/env_test.Before"`: Explicit path

**Hook Function Signatures** [script_hooks.go:78-226]():

```typescript
// Per-test hooks
function Before(ctx: Context, testCase: TestCase): {data?: any} {
  // Setup logic
  return {data: {userId: "..."}}; // Passed to After
}

function After(ctx: Context, testCase: TestCase, 
               result: TestResult, beforeData: any) {
  // Cleanup logic (always runs)
}

// Global hooks
function BeforeAll(ctx: Context, testCases: TestCase[]): {data?: any} {
  // One-time setup
  return {data: {initialized: true}};
}

function AfterAll(ctx: Context, results: TestResult[], beforeData: any) {
  // One-time cleanup
}
```

**Execution Guarantees**:
- `After` always runs if `Before` succeeded [runner.go:443-449]()
- `AfterAll` runs via defer even if tests fail [runner.go:312-319]()
- `Before` failure skips test execution but not `After` [runner.go:428-440]()

**Context Access**: Hooks receive a `Context` object with:
- `authorized`: User/team IDs from CLI flags or `--ctx` file [context.go:18-95]()
- `metadata`: Custom data from test case or `--ctx` file [types.go:386-387]()
- `locale`: Environment locale setting [types.go:101-102]()

**Sources:** [agent/test/script_hooks.go:17-352](), [agent/test/runner.go:301-449](), [agent/test/types.go:166-248]()

---

## Test Case Format (JSONL)

Test cases are defined in JSONL (JSON Lines) format with one test per line. Each line is a complete JSON object.

### Standard Mode Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | string | Yes | Unique test identifier |
| `input` | string \| Message \| Message[] | Yes | Test input (string, single message, or conversation) |
| `assert` | Assertion \| Assertion[] | No | Validation rules |
| `expected` | any | No | Expected output (exact match) |
| `options` | CaseOptions | No | Per-test context options |
| `user` | string | No | Override user ID |
| `team` | string | No | Override team ID |
| `metadata` | map | No | Custom data for hooks |
| `timeout` | string | No | Override timeout (e.g., "30s") |
| `skip` | bool | No | Skip this test |
| `before` | string | No | Before hook reference |
| `after` | string | No | After hook reference |

### Dynamic Mode Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `simulator` | Simulator | Yes | Simulator agent configuration |
| `simulator.use` | string | Yes | Simulator agent ID (no prefix) |
| `simulator.options` | SimulatorOptions | No | Simulator metadata/connector |
| `checkpoints` | Checkpoint[] | Yes | Validation checkpoints |
| `checkpoints[].id` | string | Yes | Checkpoint identifier |
| `checkpoints[].assert` | Assertion | Yes | Checkpoint assertion |
| `checkpoints[].after` | string[] | No | Dependency checkpoint IDs |
| `checkpoints[].required` | bool | No | Is checkpoint required (default: true) |
| `max_turns` | int | No | Maximum turns (default: 20) |

### Example Test Cases

**Standard Mode with Conversation History:**
```jsonl
{"id": "expense-confirm", "input": [{"role": "user", "content": "Submit expense"}, {"role": "assistant", "content": "What type?"}, {"role": "user", "content": "Travel, $500"}, {"role": "assistant", "content": "Confirm $500?"}, {"role": "user", "content": "Yes"}], "assert": {"type": "regex", "value": "(?i)submitted"}}
```

**Dynamic Mode with Checkpoints:**
```jsonl
{"id": "coffee-order", "input": "I want to order coffee", "simulator": {"use": "tests.simulator-agent", "options": {"metadata": {"persona": "Customer", "goal": "Order latte"}}}, "checkpoints": [{"id": "greeting", "assert": {"type": "regex", "value": "(?i)help"}}, {"id": "ask_size", "after": ["greeting"], "assert": {"type": "regex", "value": "(?i)size"}}], "max_turns": 10}
```

**With File Attachment:**
```jsonl
{"id": "receipt-analyze", "input": {"role": "user", "content": [{"type": "text", "text": "Analyze receipt"}, {"type": "image", "source": "file://fixtures/receipt.jpg"}]}, "assert": {"type": "contains", "value": "amount"}}
```

**With Agent Assertion:**
```jsonl
{"id": "helpful-response", "input": "How do I reset password?", "assert": {"type": "agent", "use": "agents:tests.validator-agent", "value": "Response should provide clear step-by-step instructions"}}
```

**Sources:** [agent/test/types.go:356-492](), [agent/test/DESIGN_V2.md:100-495]()

---

## CLI Interface

The `yao agent test` command provides comprehensive testing capabilities with extensive configuration options.

```mermaid
graph LR
    subgraph "Command Line Flags"
        Required["-i input<br/>(required)"]
        Agent["-n agent"]
        Output["-o output"]
        Context["--ctx context.json"]
        Parallel["--parallel N"]
        Runs["--runs N"]
        Simulator["--simulator agent"]
    end
    
    subgraph "Options Processing"
        Detect["DetectInputMode<br/>(resolver.go:248-273)"]
        Resolve["Resolve Agent<br/>(resolver.go:21-129)"]
        LoadCtx["LoadContextConfig<br/>(types.go:341-353)"]
        Merge["MergeOptions<br/>(resolver.go:276-341)"]
    end
    
    subgraph "Application Bootstrap"
        Boot["Boot()<br/>(cmd/agent/agent.go:54-73)"]
        EngineLoad["engine.Load<br/>(cmd/agent/test.go:116)"]
        KBLoad["kb.Load<br/>(cmd/agent/test.go:123)"]
        AgentLoad["agent.Load<br/>(cmd/agent/test.go:131)"]
    end
    
    subgraph "Execution"
        CreateRunner["NewRunner(opts)<br/>(cmd/agent/test.go:179)"]
        Execute["runner.Run()<br/>(cmd/agent/test.go:180)"]
        ExitCode["os.Exit(1) if failures<br/>(cmd/agent/test.go:187-189)"]
    end
    
    Required --> Detect
    Agent --> Resolve
    Context --> LoadCtx
    Parallel --> Merge
    Runs --> Merge
    
    Detect --> Boot
    Resolve --> Boot
    LoadCtx --> Merge
    Merge --> Boot
    
    Boot --> EngineLoad
    EngineLoad --> KBLoad
    KBLoad --> AgentLoad
    AgentLoad --> CreateRunner
    CreateRunner --> Execute
    Execute --> ExitCode
```

**Core Flags** [cmd/agent/test.go:21-40]():

| Flag | Short | Description | Default |
|------|-------|-------------|---------|
| `--input` | `-i` | Input source (required) | - |
| `--name` | `-n` | Agent ID | auto-detect |
| `--output` | `-o` | Output file path | `output-{timestamp}.jsonl` |
| `--connector` | `-c` | Override connector | agent default |
| `--user` | `-u` | Test user ID | `test-user` |
| `--team` | `-t` | Test team ID | `test-team` |
| `--ctx` | - | Context JSON file | - |
| `--verbose` | `-v` | Verbose output | `false` |

**Execution Control** [cmd/agent/test.go:250-258]():

| Flag | Description | Default |
|------|-------------|---------|
| `--timeout` | Timeout per test | `5m` |
| `--parallel` | Concurrent tests | `1` |
| `--runs` | Runs per test (stability) | `1` |
| `--run` | Regex filter | - |
| `--fail-fast` | Stop on first failure | `false` |
| `--dry-run` | Generate without running | `false` |

**Dynamic Mode** [cmd/agent/test.go:258]():

| Flag | Description | Default |
|------|-------------|---------|
| `--simulator` | Default simulator agent | - |

**Hook System** [cmd/agent/test.go:255-256]():

| Flag | Description | Example |
|------|-------------|---------|
| `--before` | Global BeforeAll | `env_test.BeforeAll` |
| `--after` | Global AfterAll | `env_test.AfterAll` |

**Usage Examples:**

```bash
# Quick test with auto-detected agent
cd assistants/keyword
yao agent test -i "hello world"

# JSONL file with stability analysis
yao agent test -i tests/inputs.jsonl --runs 5

# Parallel execution with custom timeout
yao agent test -i tests/inputs.jsonl --parallel 4 --timeout 2m

# Dynamic mode with simulator
yao agent test -i tests/dynamic.jsonl --simulator tests.simulator-agent

# Script testing
yao agent test -i scripts.expense.setup -v

# Custom context for authorization testing
yao agent test -i tests/inputs.jsonl --ctx tests/context.json
```

**Sources:** [cmd/agent/test.go:21-262](), [agent/test/types.go:68-163]()

---

## Execution Flow and Parallel Processing

The executor implements sophisticated parallel execution with proper test isolation and result aggregation.

```mermaid
graph TB
    Start["RunTests()<br/>(runner.go:156-358)"]
    
    subgraph "Initialization Phase"
        ResolveAgent["Resolve Agent<br/>(runner.go:163-169)"]
        LoadCases["Load Test Cases<br/>(runner.go:178-221)"]
        FilterSkip["FilterSkipped<br/>(loader.go:132-136)"]
        FilterPattern["FilterByPattern<br/>--run flag<br/>(loader.go:150-154)"]
        GlobalBefore["Execute BeforeAll<br/>(runner.go:301-309)"]
    end
    
    subgraph "Execution Decision"
        StabilityCheck{"opts.Runs > 1?<br/>(runner.go:324-332)"}
        ParallelCheck{"opts.Parallel > 1?<br/>(runner.go:364-382)"}
    end
    
    subgraph "Single Run Execution"
        Sequential["Sequential Loop<br/>(runner.go:369-379)"]
        Parallel["Parallel Execution<br/>(runner.go:385-403)"]
        FailFast{"--fail-fast?<br/>(runner.go:374-378)"}
    end
    
    subgraph "Stability Analysis"
        StabilityLoop["runStabilityTests<br/>N runs per test<br/>(runner.go:588-629)"]
        CalcStability["CalculateStability<br/>(stability.go)"]
    end
    
    subgraph "Finalization Phase"
        GlobalAfter["Execute AfterAll<br/>defer<br/>(runner.go:312-319)"]
        CalcSummary["Calculate Summary<br/>(runner.go:631-666)"]
        WriteOutput["Write Output<br/>(runner.go:345-352)"]
    end
    
    Start --> ResolveAgent
    ResolveAgent --> LoadCases
    LoadCases --> FilterSkip
    FilterSkip --> FilterPattern
    FilterPattern --> GlobalBefore
    GlobalBefore --> StabilityCheck
    
    StabilityCheck --> |"Yes"| StabilityLoop
    StabilityLoop --> CalcStability
    CalcStability --> GlobalAfter
    
    StabilityCheck --> |"No"| ParallelCheck
    ParallelCheck --> |"Yes"| Parallel
    ParallelCheck --> |"No"| Sequential
    
    Sequential --> FailFast
    FailFast --> |"Fail"| GlobalAfter
    FailFast --> |"Continue"| Sequential
    Sequential --> |"Complete"| GlobalAfter
    
    Parallel --> GlobalAfter
    GlobalAfter --> CalcSummary
    CalcSummary --> WriteOutput
    WriteOutput --> End["Return Report"]
```

**Parallel Execution Implementation** [runner.go:385-403]():

The parallel executor uses:
- **Semaphore channel**: `sem := make(chan struct{}, opts.Parallel)` limits concurrency [runner.go:388]()
- **WaitGroup**: Ensures all goroutines complete before returning [runner.go:387]()
- **Pre-allocated results**: `results := make([]*Result, len(testCases))` maintains order [runner.go:386]()
- **Buffered output**: Each test's output is buffered and displayed atomically [output.go:235-284]()

**Fail-Fast Logic** [runner.go:374-378](): In sequential mode, the loop breaks on first failure:
```go
if r.opts.FailFast && result.Status != StatusPassed && result.Status != StatusSkipped {
    r.output.Warning("Stopping due to --fail-fast (failed at test %d/%d)", i+1, len(testCases))
    break
}
```

**Stability Analysis** [runner.go:588-629](): When `--runs > 1`, each test executes multiple times:
1. Run test N times, collecting individual results [runner.go:600-611]()
2. Calculate pass rate and consistency metrics [runner.go:613]()
3. Classify stability: `stable` (100%), `mostly_stable` (80-99%), `unstable` (50-79%), `highly_unstable` (<50%) [types.go:42-53]()
4. Compute overall pass rate across all tests [runner.go:648-665]()

**Output Generation**: The `writeOutput()` method [runner.go:669-689]() supports multiple formats:
- JSON: Default format for CI integration [reporter_json.go]()
- HTML: Browser-viewable reports [reporter_html.go]()
- Agent-driven: Custom formatting via reporter agents [reporter_agent.go]()

**Sources:** [agent/test/runner.go:156-689](), [agent/test/types.go:42-53](), [agent/test/output.go:235-284]()

---

## Output and Reporting

The framework generates structured reports with comprehensive test results and optional visual formatting.

### Console Output Format

**Standard Mode Display** [output.go:77-103]():
```
► [T001] Extract keywords from: AI and machine learning ... PASSED (2.7s)
► [T002] Analyze expense policy ... FAILED (3.1s)
  └─ assertion failed: expected contains "policy", got "..."
```

**Dynamic Mode Display** [output.go:285-367]():
```
► [coffee-order] Coffee Order Flow
  ├─ Turn 1: "Hi" → "How can I help?"
  │  └─ ✓ checkpoint: greeting
  ├─ Turn 2: "Large latte" → "Confirm large latte?"
  │  └─ ✓ checkpoint: ask_size
  └─ Turn 3: "Yes" → "Order placed!"
     └─ ✓ checkpoint: confirm
  PASSED (8.2s) - 3 turns, 3/3 checkpoints
```

**Summary Output** [output.go:124-222]():
```
───────────────────────────────────────────────────────────────
  Summary
───────────────────────────────────────────────────────────────
  Agent:     workers.system.keyword
  Connector: deepseek.v3
  Total:     42
  Passed:    40
  Failed:    2
  Pass Rate: 95.2%
  Duration:  1.8m
  
  Output: ./tests/output-20251225185335.jsonl
```

### JSON Report Structure

The report format [types.go:723-791]() contains:

```json
{
  "summary": {
    "total": 42,
    "passed": 40,
    "failed": 2,
    "skipped": 0,
    "errors": 0,
    "timeouts": 0,
    "duration_ms": 108000,
    "agent_id": "workers.system.keyword",
    "agent_path": "/app/assistants/workers/system/keyword",
    "connector": "deepseek.v3",
    "runs_per_case": 1
  },
  "environment": {
    "user_id": "test-user",
    "team_id": "test-team",
    "locale": "en-us"
  },
  "results": [
    {
      "id": "T001",
      "status": "passed",
      "input": "Extract keywords from: AI and ML",
      "output": ["AI", "ML", "keywords"],
      "duration_ms": 2700
    }
  ],
  "metadata": {
    "started_at": "2025-12-25T18:53:35Z",
    "completed_at": "2025-12-25T18:55:23Z",
    "input_file": "./tests/inputs.jsonl",
    "options": {...}
  }
}
```

**Dynamic Mode Results** include additional fields [dynamic_types.go:6-27]():
- `turns`: Array of turn-by-turn execution details
- `checkpoints`: Map of checkpoint validation results
- `total_turns`: Number of conversation turns executed

**Stability Analysis Results** [types.go:803-840]():
- `run_details`: Individual run outcomes
- `pass_rate`: Percentage of successful runs
- `stability_class`: Classification (stable/mostly_stable/unstable/highly_unstable)
- `min_duration_ms` / `max_duration_ms` / `avg_duration_ms`: Performance metrics

**Sources:** [agent/test/output.go:13-367](), [agent/test/types.go:621-840]()

---

## Integration with CI/CD

The test framework is designed for seamless CI/CD integration with proper exit codes, machine-readable output, and comprehensive error reporting.

**Exit Code Behavior** [cmd/agent/test.go:186-189]():
```go
if report.HasFailures() {
    os.Exit(1)  // Non-zero exit for CI failure detection
}
```

**CI-Friendly Features**:
1. **JSON Output**: Machine-parseable results for automated processing [reporter_json.go]()
2. **Fail-Fast Mode**: `--fail-fast` stops on first failure to save CI time [runner.go:374-378]()
3. **Parallel Execution**: `--parallel` speeds up large test suites [runner.go:385-403]()
4. **Timeout Control**: `--timeout` prevents hung tests from blocking pipelines [runner.go:473-491]()
5. **Test Filtering**: `--run` pattern runs subset of tests for selective validation [runner.go:237-247]()

**Example GitHub Actions Workflow**:
```yaml
- name: Run Agent Tests
  run: |
    yao agent test -i tests/inputs.jsonl \
      --parallel 4 \
      --timeout 2m \
      --fail-fast \
      -o results.json
  
- name: Upload Test Results
  if: always()
  uses: actions/upload-artifact@v3
  with:
    name: test-results
    path: results.json
```

**Stability Analysis for Flaky Test Detection** [runner.go:588-629]():
```bash
# Run each test 10 times to detect flakiness
yao agent test -i tests/inputs.jsonl --runs 10 -o stability.json

# CI can fail if pass rate < 95%
```

**Sources:** [cmd/agent/test.go:47-191](), [agent/test/runner.go:324-666]()

---

# Page: User and Team Management

# User and Team Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [assert/asserter.go](assert/asserter.go)
- [assert/asserter_test.go](assert/asserter_test.go)
- [assert/helpers.go](assert/helpers.go)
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

</details>



This document covers the user authentication, team collaboration, and member management systems in Yao. It explains how users authenticate (including OAuth providers), how teams are structured with role-based access control, and the unique integration of AI robot agents as first-class team members.

**Scope**: This page focuses on user/team CRUD operations, authentication flows, and member management. For AI robot agent execution and autonomous behavior, see [Robot Agent System](#5.2). For OAuth provider configuration and token mechanics, see the OAuth integration details in this document.

---

## System Overview

The User and Team Management system provides:

1. **Multi-stage authentication** with temporary scoped tokens for progressive access (entry verification → MFA → team selection → full access)
2. **Multi-tenant team structure** where users can belong to multiple teams with different roles
3. **Unified member model** supporting both human users and AI robot agents as team members
4. **OAuth integration** with automatic user registration from third-party providers
5. **Invitation system** with email-based team member onboarding

The system is built around the `__yao.member` model, which unifies human users and robot agents into a single member table with a `member_type` discriminator.

**Sources**: [openapi/user/types.go:1-450](), [openapi/user/login.go:1-600](), [agent/robot/DESIGN.md:110-145]()

---

## Architecture Overview

**Multi-Stage Authentication Flow**

```mermaid
graph TB
    Entry["Entry Verification<br/>/user/entry/verify"]
    EntryVerify["Verify Email/Mobile<br/>+ Captcha"]
    UserExists{"User<br/>Exists?"}
    
    Register["Entry Register<br/>/user/entry/register<br/>+ OTP Verification"]
    Login["Entry Login<br/>/user/entry/login<br/>+ Password"]
    
    InviteCheck{"Invite<br/>Required?"}
    InviteVerify["Invite Verification<br/>/user/entry/invite/verify<br/>Token: ScopeEntryVerification"]
    
    MFACheck{"MFA<br/>Enabled?"}
    MFAVerify["MFA Verification<br/>/user/mfa/totp/verify<br/>Token: ScopeMFAVerification"]
    
    TeamCheck{"Has<br/>Teams?"}
    TeamSelect["Team Selection<br/>/user/teams/select<br/>Token: ScopeTeamSelection"]
    
    FinalTokens["Issue Final Tokens<br/>ID Token + Access Token<br/>+ Refresh Token"]
    
    Entry --> EntryVerify
    EntryVerify --> UserExists
    UserExists -->|No| Register
    UserExists -->|Yes| Login
    
    Register --> InviteCheck
    Login --> InviteCheck
    
    InviteCheck -->|Yes| InviteVerify
    InviteCheck -->|No| MFACheck
    InviteVerify --> MFACheck
    
    MFACheck -->|Yes| MFAVerify
    MFACheck -->|No| TeamCheck
    MFAVerify --> TeamCheck
    
    TeamCheck -->|Yes| TeamSelect
    TeamCheck -->|No| FinalTokens
    TeamSelect --> FinalTokens
```

**Sources**: [openapi/user/login.go:103-402](), [openapi/user/entry.go:52-300](), [openapi/user/types.go:36-44]()

---

**Team and Member Data Model**

```mermaid
graph TB
    subgraph "Team Structure"
        Team["yao_team<br/>---<br/>id, team_id<br/>name, description<br/>owner_id<br/>status, settings"]
    end
    
    subgraph "Member Unified Model"
        Member["__yao.member<br/>---<br/>id, member_id<br/>team_id, user_id<br/>member_type: 'user' | 'robot'<br/>role_id, is_owner<br/>status"]
        
        UserFields["User Member Fields<br/>---<br/>display_name<br/>bio, avatar<br/>email"]
        
        RobotFields["Robot Member Fields<br/>---<br/>robot_email (globally unique)<br/>system_prompt<br/>autonomous_mode<br/>robot_config (JSON)<br/>robot_status"]
    end
    
    subgraph "Invitation"
        Invitation["yao_team_invitation<br/>---<br/>invitation_id<br/>team_id<br/>invitation_token<br/>invited_email<br/>expires_at"]
    end
    
    subgraph "Robot Execution"
        RobotExec["agent_execution<br/>---<br/>execution_id<br/>member_id<br/>trigger_type<br/>status, phase"]
    end
    
    Team -->|"1:N"| Member
    Team -->|"1:N"| Invitation
    Member -->|"member_type=robot"| RobotFields
    Member -->|"member_type=user"| UserFields
    Member -->|"autonomous_mode=true"| RobotExec
```

**Sources**: [agent/robot/DESIGN.md:110-145](), [openapi/user/types.go:408-434](), [agent/robot/types/robot.go:12-36]()

---

## Authentication System

### Temporary Scoped Tokens

The system uses temporary access tokens with limited scopes to guide users through multi-stage authentication:

| Scope | Purpose | Valid Endpoints | Duration |
|-------|---------|----------------|----------|
| `builtin:entry:verification` | Complete registration/login | `/user/entry/register`<br/>`/user/entry/login`<br/>`/user/entry/invite/verify` | 10 min |
| `builtin:mfa:verification` | Complete MFA challenge | `/user/mfa/totp/verify`<br/>`/user/mfa/sms/verify` | 10 min |
| `builtin:teams:selection` | Select team context | `/user/teams`<br/>`/user/teams/select` | 10 min |
| `builtin:invite:verification` | View invitation details | `/user/teams/invitations/:id` | - |

Each scope grants access only to the specific endpoints needed for that authentication stage. The token includes extra claims to preserve state (e.g., `remember_me` flag).

**Sources**: [openapi/user/types.go:36-44](), [openapi/user/user.go:12-57](), [openapi/user/login.go:176-274]()

---

### Entry Verification Flow

**Unified Entry System** (`/user/entry/verify`)

```mermaid
sequenceDiagram
    participant C as Client
    participant E as /user/entry/verify
    participant DB as __yao.user
    participant M as Messenger
    
    C->>E: POST username + captcha
    E->>E: Validate captcha
    E->>E: Determine type (email/mobile)
    E->>DB: Check user exists
    
    alt User Exists
        DB-->>E: User found
        E->>C: status: "login"<br/>access_token (ScopeEntryVerification)
    else User Not Found
        DB-->>E: User not found
        E->>M: Send OTP code
        M-->>E: otp_id
        E->>C: status: "register"<br/>otp_id<br/>access_token (ScopeEntryVerification)
    end
```

The entry system determines whether to route to login or registration based on username existence. For registration, it sends a verification code via email/SMS using the messenger system.

**Sources**: [openapi/user/entry.go:52-158](), [openapi/user/types.go:280-300]()

---

### OAuth Integration

**Third-Party Provider Flow**

```mermaid
graph LR
    A["Client<br/>/user/oauth/:provider/authorize"] --> B["getOAuthAuthorizationURL()"]
    B --> C["Generate state + cache"]
    C --> D["Return authorization_url"]
    
    D --> E["User authenticates<br/>at provider"]
    E --> F["Provider redirects<br/>/user/oauth/:provider/callback"]
    
    F --> G["authback()"]
    G --> H["Exchange code for token"]
    H --> I["Get user info"]
    I --> J{"Auto-register?"}
    
    J -->|Yes| K["CreateUser()<br/>CreateOAuthAccount()"]
    J -->|No| L["Return error"]
    
    K --> M["LoginThirdParty()"]
    L --> M
    M --> N["Continue auth flow<br/>(MFA/Team Selection)"]
```

Providers are configured in `openapi/user/entry/{locale}.yao` with preset mappings (Google, GitHub, Apple, etc.) or custom field mappings.

**Sources**: [openapi/user/oauth.go:47-217](), [openapi/user/login.go:54-129](), [openapi/user/types.go:145-183]()

---

### Token Issuance

After successful authentication, the system issues three tokens:

**Token Types and Claims**

```mermaid
graph TB
    subgraph "issueTokens()"
        Input["IssueTokensParams<br/>---<br/>UserID, TeamID<br/>Team, Member, User<br/>Subject, Scopes<br/>LoginCtx (RememberMe)"]
        
        Process["Token Generation"]
        
        IDToken["ID Token (JWT)<br/>---<br/>OIDC UserInfo<br/>team_id, team_name<br/>member_id, member_role<br/>expires_in"]
        
        AccessToken["Access Token<br/>---<br/>Subject (sub)<br/>Scopes<br/>team_id, member_id<br/>expires_in"]
        
        RefreshToken["Refresh Token<br/>---<br/>Long-lived<br/>Used to renew access"]
    end
    
    Input --> Process
    Process --> IDToken
    Process --> AccessToken
    Process --> RefreshToken
    
    IDToken --> Response["LoginResponse"]
    AccessToken --> Response
    RefreshToken --> Response
```

The ID token includes OIDC-compliant user info plus Yao-specific claims for team context. Access tokens are validated by the OAuth guard middleware on protected routes.

**Token Duration Configuration**:
- Normal login: Configured in `entry/{locale}.yao` under `token.expires_in` and `token.refresh_token_expires_in`
- Remember Me: Uses `token.remember_me_expires_in` and `token.remember_me_refresh_token_expires_in`

**Sources**: [openapi/user/login.go:404-530](), [openapi/user/types.go:77-83](), [openapi/user/types.go:268-278]()

---

## Team Structure

### Team CRUD Operations

**Team Lifecycle**

| Operation | Endpoint | Handler | Description |
|-----------|----------|---------|-------------|
| List | `GET /user/teams` | `GinTeamList` | List all teams where user is a member |
| Get | `GET /user/teams/:id` | `GinTeamGet` | Get team details |
| Create | `POST /user/teams` | `GinTeamCreate` | Create new team (user becomes owner) |
| Update | `PUT /user/teams/:id` | `GinTeamUpdate` | Update team metadata |
| Delete | `DELETE /user/teams/:id` | `GinTeamDelete` | Delete team (owner only) |
| Select | `POST /user/teams/select` | `GinTeamSelection` | Select team context and issue new tokens |

**Team Creation Flow**:
1. User calls `POST /user/teams` with team data
2. System creates team record with `owner_id = user_id`
3. System creates owner member record: `member_type='user'`, `role_id='owner'`, `is_owner=1`
4. Returns team details with `team_id`

**Sources**: [openapi/user/user.go:128-172](), [openapi/user/team.go:50-225]()

---

### Team Member Management

**Member Endpoints**

```mermaid
graph TB
    subgraph "Human Member Operations"
        ListMember["GET /teams/:id/members<br/>GinMemberList()"]
        GetMember["GET /teams/:id/members/:member_id<br/>GinMemberGet()"]
        UpdateMember["PUT /teams/:id/members/:member_id<br/>GinMemberUpdate()"]
        DeleteMember["DELETE /teams/:id/members/:member_id<br/>GinMemberDelete()"]
    end
    
    subgraph "Robot Member Operations"
        CheckEmail["GET /teams/:id/members/check-robot-email<br/>GinMemberCheckRobotEmail()"]
        CreateRobot["POST /teams/:id/members/robots<br/>GinMemberCreateRobot()"]
        UpdateRobot["PUT /teams/:id/members/robots/:member_id<br/>GinMemberUpdateRobot()"]
    end
    
    subgraph "Member Profile"
        GetProfile["GET /teams/:id/members/:member_id/profile<br/>GinMemberGetProfile()"]
        UpdateProfile["PUT /teams/:id/members/:member_id/profile<br/>GinMemberUpdateProfile()"]
    end
```

**Member List Filtering**: The `GinMemberList` handler supports advanced filtering:
- `member_type`: Filter by "user" or "robot"
- `status`: Filter by member status
- `role`: Filter by role_id
- `keywords`: Search in display_name, email, bio
- `order`: Custom sorting (default: `is_owner desc, status desc, created_at desc`)
- `page`, `pagesize`: Pagination

**Sources**: [openapi/user/user.go:156-165](), [openapi/user/member.go:24-196]()

---

### Team Invitation System

**Invitation Workflow**

```mermaid
sequenceDiagram
    participant A as Admin
    participant API as /teams/:id/invitations
    participant DB as yao_team_invitation
    participant M as Messenger
    participant U as Invited User
    
    A->>API: POST create invitation
    API->>DB: Create invitation record<br/>Generate token
    API->>M: Send invitation email
    M-->>U: Email with invitation link
    
    U->>API: GET /teams/invitations/:id (public)
    API-->>U: Show invitation details<br/>(team, role, inviter)
    
    U->>API: POST /teams/invitations/:id/accept
    Note over API: User must be logged in
    API->>DB: Mark invitation as accepted
    API->>DB: Create member record
    API-->>U: Success + team tokens
```

**Invitation Types**:
1. **User Invitation**: Invite existing user by `user_id`
2. **Email Invitation**: Invite by email (user registers/logs in first)
3. **Batch Invitation**: Create multiple invitations (via `memberInvitationCreateBatch()`)

**Invitation Status**: `pending` → `accepted` / `expired` / `cancelled`

**Sources**: [openapi/user/team.go:417-600](), [openapi/user/types.go:435-461]()

---

## Robot Members

### Robot Member Configuration

Robot members are distinguished by `member_type='robot'` and have unique fields:

**Robot-Specific Fields in `__yao.member`**

| Field | Type | Description |
|-------|------|-------------|
| `robot_email` | string | Globally unique email address (used for triggering and sending emails) |
| `system_prompt` | text | Identity and role definition for the robot |
| `autonomous_mode` | boolean | Enable autonomous execution via robot agent system |
| `robot_status` | enum | `idle` \| `working` \| `paused` \| `error` \| `maintenance` |
| `robot_config` | JSON | Full robot configuration (see below) |
| `agents` | JSON | Accessible assistant agent IDs |
| `mcp_servers` | JSON | Accessible MCP server IDs |

**Robot Config Structure** (`robot_config` JSON field):

```json
{
  "triggers": {
    "clock": { "enabled": true },
    "intervene": { "enabled": true },
    "event": { "enabled": true }
  },
  "clock": {
    "mode": "interval",
    "every": "1h",
    "timezone": "UTC"
  },
  "identity": {
    "role": "Sales Manager",
    "duties": ["Track KPIs", "Generate reports"],
    "rules": ["Always use data from last 7 days"]
  },
  "quota": {
    "max": 3
  },
  "delivery": {
    "preferences": {
      "email": {
        "enabled": true,
        "targets": [
          { "to": ["manager@company.com"] }
        ]
      }
    }
  }
}
```

**Sources**: [agent/robot/DESIGN.md:132-145](), [agent/robot/types/robot.go:12-36](), [agent/robot/types/config.go:8-25]()

---

### Robot Member CRUD

**Creating Robot Members**

```mermaid
sequenceDiagram
    participant A as Admin
    participant API as /teams/:id/members/robots
    participant Check as Email Check
    participant DB as __yao.member
    participant Cache as Robot Cache
    
    A->>API: POST create robot
    Note over API: Request includes:<br/>name, email, prompt, role, config
    
    API->>Check: Check robot_email globally unique
    Check-->>API: Email available
    
    API->>DB: Create member record<br/>member_type='robot'<br/>autonomous_mode=true
    
    DB-->>API: member_id created
    
    API->>Cache: Refresh robot cache
    Note over Cache: Robot added to cache<br/>for autonomous execution
    
    API-->>A: Robot member created
```

**Robot Email Uniqueness**: The `robot_email` field must be globally unique across all teams. This is enforced by the `GinMemberCheckRobotEmail` endpoint and database constraints. The robot email serves two purposes:
1. **Identity**: Globally unique identifier for the robot
2. **Email Sender**: Used as the "From" address when robot sends emails

**Sources**: [openapi/user/member.go:131-197](), [openapi/user/member.go:494-685]()

---

### Robot-Human Interaction

**Human Intervention API**

Robot agents can be triggered manually by team members using the intervention API:

```mermaid
graph LR
    Human["Team Member"] -->|"POST /robot/:id/trigger"| API["Robot API"]
    API --> Validate["Validate member<br/>in same team"]
    Validate --> Submit["Submit to<br/>Robot Manager"]
    Submit --> Queue["Execution Queue"]
    Queue --> Execute["6-Phase Pipeline<br/>P0-P5"]
    Execute --> Deliver["Delivery to<br/>configured channels"]
```

**Intervention Actions** (defined in `types.InterventionAction`):
- `task.add`: Add new task to execution
- `task.cancel`: Cancel pending task
- `goal.adjust`: Modify current goal
- `plan.add`: Schedule task for later
- `instruct`: Direct instruction to robot

**Sources**: [agent/robot/types/enums.go:819-842](), [agent/robot/TECHNICAL.md:269-291]()

---

## API Implementation Details

### Request Context and Authorization

**Authorization Flow**

```mermaid
graph TB
    Request["HTTP Request"] --> Guard["oauth.Guard Middleware"]
    Guard --> ValidateToken["Validate Access Token"]
    ValidateToken --> ExtractClaims["Extract user_id, team_id, scopes"]
    ExtractClaims --> CheckScope["Check endpoint scope"]
    
    CheckScope -->|"Authorized"| SetAuthInfo["authorized.SetInfo(c, authInfo)"]
    CheckScope -->|"Denied"| Return403["Return 403 Forbidden"]
    
    SetAuthInfo --> Handler["Route Handler"]
    Handler --> GetAuthInfo["authInfo := authorized.GetInfo(c)"]
    GetAuthInfo --> BusinessLogic["Business Logic<br/>with user_id, team_id context"]
```

The `authorized.Info` struct provides request context:

```go
type Info struct {
    UserID      string
    TeamID      string
    Subject     string
    Scopes      []string
    Constraints struct {
        OwnerOnly bool
        ReadOnly  bool
    }
}
```

**Sources**: [openapi/user/team.go:50-93](), [openapi/oauth/authorized]()

---

### Team Member Business Logic

**Member List Implementation** (`memberList()`)

```mermaid
graph TB
    Input["MemberListRequest<br/>---<br/>member_type, status, role<br/>keywords, page, pagesize"] --> Verify["Verify user is team member"]
    
    Verify --> BuildQuery["Build query with filters"]
    BuildQuery --> WhereTeam["WHERE team_id = ?"]
    WhereTeam --> WhereMemberType["WHERE member_type = ? (if filter)"]
    WhereMemberType --> WhereStatus["WHERE status IN (filter)"]
    WhereStatus --> WhereRole["WHERE role_id = ? (if filter)"]
    WhereRole --> WhereKeywords["WHERE (name LIKE ? OR email LIKE ?)"]
    
    WhereKeywords --> Order["ORDER BY is_owner DESC, status DESC, created_at DESC"]
    Order --> Paginate["LIMIT pagesize OFFSET (page-1)*pagesize"]
    
    Paginate --> Query["Execute model.Get()"]
    Query --> Transform["Transform to MemberResponse[]"]
    Transform --> Enrich["Enrich invitation links (if pending)"]
    Enrich --> Return["Return MemberListResponse"]
```

**Field Selection**: The member list supports selective field retrieval via `fields` parameter:
- Default: Returns all public fields
- Custom: `?fields=id,display_name,email,role_id` returns only specified fields

**Sources**: [openapi/user/team.go:199-366](), [openapi/user/member.go:24-129]()

---

## Configuration Files

### Entry Configuration

**File**: `openapi/user/entry/{locale}.yao`

```yaml
title: "Sign In"
description: "Sign in to your account"
default: true
success_url: "/"
auto_login: true  # Auto-login after registration
invite_required: false  # Require invitation code

form:
  username:
    placeholder: "Email or Mobile"
    fields: ["email", "mobile"]
  password:
    placeholder: "Password"
  captcha:
    type: "image"

token:
  expires_in: "1h"
  refresh_token_expires_in: "24h"
  remember_me_expires_in: "30d"
  remember_me_refresh_token_expires_in: "60d"

messenger:
  mail:
    channel: "default"
    template: "verification-code"
  sms:
    channel: "default"
    template: "verification-code"

invite:
  title: "Verify Invitation Code"
  description: "Please enter your invitation code to continue"
  placeholder: "Enter invitation code"

third_party:
  providers:
    - id: "google"
      label: "Google"
      client_id: "$ENV.GOOGLE_CLIENT_ID"
      client_secret: "$ENV.GOOGLE_CLIENT_SECRET"
      scopes: ["openid", "profile", "email"]
```

**Sources**: [openapi/user/config.go:36-71](), [openapi/user/types.go:95-116]()

---

### Team Configuration

**File**: `openapi/user/team/{locale}.yao`

```yaml
title: "Teams"
description: "Manage your teams"
create_url: "/teams/create"
invite_url: "/teams/:id/invite"

roles:
  - id: "owner"
    name: "Owner"
    description: "Full control"
    permissions: ["all"]
  
  - id: "admin"
    name: "Administrator"
    description: "Manage members"
    permissions: ["member.create", "member.update", "member.delete"]
  
  - id: "member"
    name: "Member"
    description: "Standard member"
    permissions: ["member.read"]

robot_roles:
  - id: "robot_admin"
    name: "Robot Administrator"
    description: "Manage robot members"
  
  - id: "robot_member"
    name: "Robot Member"
    description: "Standard robot member"

invitation:
  expires_in: "7d"
  resend_cooldown: "1h"
```

**Sources**: [openapi/user/config.go:178-256]()

---

## Database Schema

**Core Tables**

```mermaid
erDiagram
    yao_user ||--o{ yao_team : "owns (owner_id)"
    yao_user ||--o{ __yao_member : "belongs to (user_id)"
    yao_team ||--o{ __yao_member : "has members"
    yao_team ||--o{ yao_team_invitation : "has invitations"
    __yao_member ||--o| agent_execution : "robot executions"
    
    yao_user {
        int id PK
        string user_id UK "Globally unique"
        string email UK
        string mobile UK
        string password_hash
        string status "active, pending, disabled, etc."
        string role_id
        string type_id
        boolean mfa_enabled
        json scopes
        timestamp last_login_at
    }
    
    yao_team {
        int id PK
        string team_id UK "Globally unique"
        string name
        string description
        string logo
        string owner_id FK
        string status "active, disabled"
        json settings
        timestamp created_at
    }
    
    __yao_member {
        int id PK
        string member_id UK "Globally unique"
        string team_id FK
        string user_id FK
        string member_type "user or robot"
        string display_name
        string email
        string robot_email UK "Globally unique (robot only)"
        string role_id
        int is_owner "0 or 1"
        string status "active, pending, inactive"
        text system_prompt "Robot only"
        boolean autonomous_mode "Robot only"
        json robot_config "Robot only"
        json agents "Robot only"
        json mcp_servers "Robot only"
        timestamp joined_at
    }
    
    yao_team_invitation {
        int id PK
        string invitation_id UK
        string team_id FK
        string invitation_token UK
        string invited_email
        string invited_user_id FK
        string invited_by FK
        string role_id
        string status "pending, accepted, expired, cancelled"
        timestamp expires_at
        timestamp created_at
    }
    
    agent_execution {
        int id PK
        string execution_id UK
        string member_id FK "Robot member_id"
        string team_id FK
        string trigger_type "clock, human, event"
        string status "pending, running, completed, failed"
        string phase "inspiration, goals, tasks, run, delivery, learning"
        timestamp start_time
        timestamp end_time
    }
```

**Sources**: [openapi/oauth/providers/user/team.go:12-59](), [agent/robot/types/robot.go:12-152]()

---

## Process Handlers

The system registers Yao processes for programmatic access:

| Process | Parameters | Returns | Description |
|---------|-----------|---------|-------------|
| `user.profile.get` | - | User profile | Get current user profile |
| `user.profile.update` | data | Updated profile | Update user profile |
| `user.team.list` | - | Team[] | List user's teams |
| `user.team.get` | team_id | Team | Get team details |
| `user.team.create` | data | Team | Create new team |
| `user.team.update` | team_id, data | Team | Update team |
| `user.team.delete` | team_id | null | Delete team |
| `user.member.list` | team_id, query | MemberListResponse | List team members |
| `user.member.get` | team_id, member_id | Member | Get member details |
| `user.member.update` | team_id, member_id, data | Member | Update member |
| `user.member.delete` | team_id, member_id | null | Remove member |
| `user.team.invitation.create` | team_id, data | Invitation | Create invitation |
| `user.team.invitation.resend` | team_id, invitation_id | null | Resend invitation |

**Usage Example**:

```javascript
// In Yao scripts
const teams = Process("user.team.list");
const members = Process("user.member.list", "team_xyz", {
  member_type: "robot",
  status: "active"
});
```

**Sources**: [openapi/user/user.go:59-86]()

---

## Summary

The User and Team Management system provides:

1. **Progressive Authentication**: Multi-stage flow with temporary scoped tokens ensuring secure, step-by-step access
2. **Multi-Tenant Architecture**: Teams with flexible role-based member management
3. **Unified Member Model**: Both human users and AI robots as first-class team members via `member_type` discriminator
4. **OAuth Integration**: Seamless third-party authentication with auto-registration
5. **Robot Integration**: AI agents with autonomous execution, configurable triggers, and team collaboration

The system is designed for extensibility, with robot members inheriting the same access control and team structure as human members while adding autonomous execution capabilities through the Robot Agent System (see [#5.2]()).

---

# Page: Authentication and OAuth

# Authentication and OAuth

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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

</details>



## Purpose and Scope

This document covers the authentication and OAuth integration system within Yao's user management framework. It explains the unified entry system for login and registration, third-party OAuth provider integration, the multi-stage token flow with temporary scoped tokens, and session management.

For information about team management after authentication, see [Team Structure and Robot Members](#6.2). For general user and team management processes, see [User and Team Management](#6).

---

## Authentication Architecture

Yao implements a sophisticated multi-stage authentication flow that supports both traditional username/password login and OAuth providers. The system uses temporary scoped tokens to progressively grant access as users complete verification steps.

### Overall Authentication Flow

```mermaid
graph TB
    Entry["/user/entry/verify<br/>GinEntryVerify()"]
    
    subgraph "Entry Verification"
        CheckUser["checkUserExists()<br/>Determine if user exists"]
        GenToken["MakeAccessToken()<br/>scope: ScopeEntryVerification"]
        SendOTP["sendVerificationMessage()<br/>For new users"]
    end
    
    subgraph "Registration Path"
        Register["/user/entry/register<br/>GinEntryRegister()"]
        CreateUser["CreateUser()<br/>Store in database"]
        InviteCheck{"invite_required?"}
        InviteVerify["/user/entry/invite/verify<br/>GinVerifyInvite()"]
    end
    
    subgraph "Login Path"
        Login["/user/entry/login<br/>GinEntryLogin()"]
        LoginByUserID["LoginByUserID()<br/>Core login logic"]
        StatusCheck{"User Status"}
        MFACheck{"MFA Enabled?"}
        TeamCheck{"Has Teams?"}
    end
    
    subgraph "Verification Stages"
        MFAToken["Temporary Token<br/>scope: ScopeMFAVerification"]
        MFAVerify["/user/mfa/totp/verify<br/>MFA Challenge"]
        TeamToken["Temporary Token<br/>scope: ScopeTeamSelection"]
        TeamSelect["/user/teams/select<br/>GinTeamSelection()"]
    end
    
    subgraph "Final Authentication"
        IssueTokens["issueTokens()<br/>Generate ID, Access, Refresh tokens"]
        Success["LoginStatusSuccess<br/>Full authentication"]
    end
    
    Entry --> CheckUser
    CheckUser --> GenToken
    CheckUser -->|New User| SendOTP
    
    GenToken -->|User Exists| Login
    GenToken -->|New User| Register
    
    Register --> CreateUser
    CreateUser --> InviteCheck
    InviteCheck -->|Required| InviteVerify
    InviteCheck -->|Not Required| Login
    InviteVerify --> Login
    
    Login --> LoginByUserID
    LoginByUserID --> StatusCheck
    StatusCheck -->|pending_invite| InviteVerify
    StatusCheck -->|active| MFACheck
    StatusCheck -->|disabled/suspended| ErrorResponse[Error Response]
    
    MFACheck -->|Yes| MFAToken
    MFAToken --> MFAVerify
    MFAVerify --> TeamCheck
    
    MFACheck -->|No| TeamCheck
    TeamCheck -->|Yes| TeamToken
    TeamToken --> TeamSelect
    TeamSelect --> IssueTokens
    
    TeamCheck -->|No| IssueTokens
    IssueTokens --> Success
```

**Sources**: [openapi/user/entry.go:52-192](), [openapi/user/login.go:131-300](), [openapi/user/team.go:376-444]()

---

## Unified Entry System

The unified entry system combines login and registration into a single flow, determining the appropriate path based on user existence.

### Entry Configuration

Entry configurations are stored per locale in `openapi/user/entry/*.yao` files and define:

| Field | Type | Description |
|-------|------|-------------|
| `title` | string | UI title for the entry page |
| `description` | string | UI description text |
| `default` | bool | Whether this is the default configuration |
| `form` | FormConfig | Form field configurations (username, password, captcha) |
| `token` | TokenConfig | Token expiration settings |
| `messenger` | MessengerConfig | Email/SMS verification settings |
| `invite_required` | bool | Whether invitation code is required for registration |
| `third_party` | ThirdParty | OAuth provider configurations |

**Sources**: [openapi/user/types.go:95-115](), [openapi/user/config.go:431-580]()

### Entry Verification Flow

```mermaid
graph LR
    Request["POST /user/entry/verify<br/>{username, captcha}"]
    
    subgraph "GinEntryVerify Handler"
        ValidateInput["determineUsernameType()<br/>Email or Mobile?"]
        VerifyCaptcha["verifyCaptcha()<br/>Image or Turnstile"]
        CheckExists["checkUserExists()<br/>Query database"]
        
        subgraph "Token Generation"
            TempSubject["Subject: entry:email:user@example.com"]
            Claims["Extra Claims:<br/>username, username_type, user_id?"]
            Token["MakeAccessToken()<br/>10 min expiry"]
        end
        
        UserExists{"User Exists?"}
        GenOTP["generateEntryOTP()<br/>6-digit code"]
        SendMsg["sendVerificationMessage()<br/>Async"]
    end
    
    Response["EntryVerifyResponse<br/>{status, access_token, otp_id}"]
    
    Request --> ValidateInput
    ValidateInput --> VerifyCaptcha
    VerifyCaptcha --> CheckExists
    CheckExists --> TempSubject
    TempSubject --> Claims
    Claims --> Token
    Token --> UserExists
    
    UserExists -->|Yes| StatusLogin["status: login"]
    UserExists -->|No| GenOTP
    GenOTP --> SendMsg
    SendMsg --> StatusRegister["status: register"]
    
    StatusLogin --> Response
    StatusRegister --> Response
```

**Sources**: [openapi/user/entry.go:52-192](), [openapi/user/entry.go:244-261](), [openapi/user/entry.go:265-290]()

### Registration Process

After entry verification, new users complete registration:

```mermaid
sequenceDiagram
    participant Client
    participant API as POST /user/entry/register
    participant Auth as OAuth.ValidateToken()
    participant Validate as validateRegistrationData()
    participant Provider as UserProvider.CreateUser()
    participant Login as LoginByUserID()
    
    Client->>API: {name, password, otp_id, verification_code}
    API->>Auth: Verify temporary token (ScopeEntryVerification)
    Auth-->>API: Claims {username, username_type}
    
    API->>Validate: Verify OTP code
    Validate-->>API: Valid
    
    API->>Provider: Create user record
    Note over Provider: {email/mobile, password_hash, name, status}
    Provider-->>API: user_id
    
    API->>Login: Automatic login
    Login-->>API: LoginResponse
    API-->>Client: Success + tokens
```

The registration handler `GinEntryRegister` [openapi/user/entry.go:293-493]():
1. Validates the temporary token with `ScopeEntryVerification` scope
2. Extracts username and type from token claims
3. Verifies OTP code if provided
4. Creates user record with initial status
5. Automatically logs in the user with `LoginByUserID`

**Sources**: [openapi/user/entry.go:293-493](), [openapi/user/entry.go:677-733]()

---

## OAuth Integration

Yao supports multiple OAuth 2.0 providers through a flexible configuration system. Each provider is configured in `openapi/user/providers/*.yao` files.

### Provider Configuration Structure

```mermaid
graph TB
    subgraph "Provider Configuration"
        ProviderFile["providers/{provider_id}.yao"]
        
        subgraph "Core Fields"
            ClientID["client_id<br/>(from ENV)"]
            ClientSecret["client_secret<br/>(from ENV)"]
            Scopes["scopes[]<br/>Requested permissions"]
        end
        
        subgraph "Endpoints"
            AuthURL["endpoints.authorization"]
            TokenURL["endpoints.token"]
            UserInfoURL["endpoints.user_info"]
            JWKS["endpoints.jwks<br/>(optional)"]
        end
        
        subgraph "Behavior"
            ResponseMode["response_mode<br/>query or form_post"]
            UserInfoSource["user_info_source<br/>endpoint, id_token, access_token"]
            Mapping["mapping<br/>Field mapping preset"]
        end
        
        subgraph "Registration"
            AutoReg["register.auto<br/>Auto-create users"]
        end
    end
    
    ProviderFile --> ClientID
    ProviderFile --> ClientSecret
    ProviderFile --> Scopes
    ProviderFile --> AuthURL
    ProviderFile --> TokenURL
    ProviderFile --> UserInfoURL
    ProviderFile --> JWKS
    ProviderFile --> ResponseMode
    ProviderFile --> UserInfoSource
    ProviderFile --> Mapping
    ProviderFile --> AutoReg
```

**Sources**: [openapi/user/types.go:148-165](), [openapi/user/config.go:188-240]()

### OAuth Authorization Flow

```mermaid
sequenceDiagram
    participant Client
    participant GetURL as GET /user/oauth/:provider/authorize
    participant State as saveState()<br/>Session Storage
    participant Provider as OAuth Provider
    participant Callback as POST /user/oauth/:provider/callback
    participant Token as provider.AccessToken()
    participant UserInfo as provider.GetUserInfo()
    participant Login as LoginThirdParty()
    
    Client->>GetURL: Get authorization URL
    GetURL->>GetURL: Generate state (UUID)
    GetURL->>State: Save state for 20 min
    Note over State: stateKey = "signin:state:{provider}"
    GetURL-->>Client: {authorization_url, state}
    
    Client->>Provider: Redirect to authorization_url
    Provider-->>Client: Redirect to callback with code
    
    Client->>Callback: {code, state, provider}
    Callback->>State: validateState(provider, sid, state)
    State-->>Callback: Valid
    
    Callback->>Token: Exchange code for tokens
    Token-->>Callback: {access_token, id_token, refresh_token}
    
    Callback->>UserInfo: Get user profile
    Note over UserInfo: Source: endpoint, id_token, or access_token
    UserInfo-->>Callback: OIDCUserInfo
    
    Callback->>Login: LoginThirdParty(provider, userinfo)
    Login-->>Callback: LoginResponse
    Callback-->>Client: Success + tokens
```

**Sources**: [openapi/user/oauth.go:224-367](), [openapi/user/oauth.go:48-221](), [openapi/user/login.go:54-129]()

### OAuth Callback Handlers

The system supports two callback modes:

**Query Mode** (default): Standard OAuth callback with query parameters
- Handler: `authback` at `POST /user/oauth/:provider/callback`
- Parameters received via query string: `code`, `state`

**Form Post Mode** (Apple, WeChat): POST-based callback
- Prepare handler: `authbackPrepare` at `POST /user/oauth/:provider/authorize/prepare`
- Receives `code`, `state`, and optional `user` data in POST body
- Caches user info and redirects to actual callback

**Sources**: [openapi/user/oauth.go:20-45](), [openapi/user/oauth.go:48-221]()

### Provider-Specific Configurations

| Provider | response_mode | user_info_source | Mapping Preset |
|----------|---------------|------------------|----------------|
| Google | query | endpoint | `MappingGoogle` |
| GitHub | query | endpoint | `MappingGitHub` |
| Microsoft | query | endpoint | `MappingMicrosoft` |
| Apple | form_post | id_token | `MappingApple` |
| WeChat | query | access_token | `MappingWeChat` |

The `user_info_source` field [openapi/user/types.go:161]() determines how user information is extracted:
- `endpoint`: Call dedicated userinfo endpoint (most providers)
- `id_token`: Parse JWT ID token (Apple)
- `access_token`: Extract from token response (WeChat)

**Sources**: [openapi/user/types.go:326-340](), [openapi/user/oauth.go:156-174]()

---

## Multi-Stage Token Flow

The authentication system uses temporary scoped tokens to control access at each stage of the login process.

### Token Scope Definitions

```mermaid
graph TB
    subgraph "Scope Registration (init)"
        Register["acl.Register()<br/>openapi/user/user.go:15-57"]
        
        Entry["ScopeEntryVerification<br/>builtin:entry:verification"]
        MFA["ScopeMFAVerification<br/>builtin:mfa:verification"]
        Team["ScopeTeamSelection<br/>builtin:teams:selection"]
        Invite["ScopeInviteVerification<br/>builtin:invite:verification"]
    end
    
    subgraph "Allowed Endpoints"
        EntryEP["POST /user/entry/register<br/>POST /user/entry/login<br/>POST /user/entry/invite/verify"]
        MFAEP["POST /user/mfa/totp/verify<br/>POST /user/mfa/sms/verify<br/>GET /user/mfa/totp"]
        TeamEP["GET /user/teams<br/>POST /user/teams/select<br/>GET /user/profile"]
        InviteEP["GET /user/teams/invitations/:id"]
    end
    
    Register --> Entry
    Register --> MFA
    Register --> Team
    Register --> Invite
    
    Entry --> EntryEP
    MFA --> MFAEP
    Team --> TeamEP
    Invite --> InviteEP
```

Each scope is registered with the ACL system and defines which endpoints can be accessed with that temporary token.

**Sources**: [openapi/user/user.go:12-57](), [openapi/user/types.go:35-44]()

### Login State Machine

```mermaid
stateDiagram-v2
    [*] --> EntryVerification
    
    EntryVerification: Scope: entry:verification
    EntryVerification: Token: 10 minutes
    EntryVerification: Claims: username, username_type
    
    EntryVerification --> InviteVerification: status=pending_invite
    EntryVerification --> MFAVerification: MFA enabled
    EntryVerification --> TeamSelection: Has teams, no MFA
    EntryVerification --> Success: No teams, no MFA
    
    InviteVerification: Scope: entry:verification
    InviteVerification: Token: Same token
    InviteVerification: Action: Verify invite code
    
    InviteVerification --> MFAVerification: After verification
    InviteVerification --> TeamSelection: After verification
    InviteVerification --> Success: After verification
    
    MFAVerification: Scope: mfa:verification
    MFAVerification: Token: 10 minutes
    MFAVerification: Extra Claims: remember_me
    
    MFAVerification --> TeamSelection: Has teams
    MFAVerification --> Success: No teams
    
    TeamSelection: Scope: teams:selection
    TeamSelection: Token: 10 minutes
    TeamSelection: Extra Claims: remember_me
    
    TeamSelection --> Success: Team selected
    
    Success: Full Access
    Success: ID Token: User profile (OIDC)
    Success: Access Token: API access
    Success: Refresh Token: Long-lived
    
    Success --> [*]
```

At each stage, the system issues a temporary token with limited scope, and the user must complete the required action to proceed.

**Sources**: [openapi/user/login.go:159-234](), [openapi/user/login.go:243-275](), [openapi/user/team.go:376-444]()

### Token Generation and Claims

The `issueTokens` function [openapi/user/login.go:404-646]() generates all final tokens:

**ID Token (OIDC)**: Contains user profile information
```
Claims:
- sub: User subject (fingerprint)
- yao_user_id: Original user ID
- yao_team_id: Team ID (if in team context)
- yao_tenant_id: Tenant ID (if available)
- yao_type_id: User/team type ID
- yao_is_owner: Whether user is team owner
- yao_team: Team info object
- yao_member: Member profile object
- yao_type: Type details object
```

**Access Token**: Used for API authentication
```
Claims:
- sub: User subject
- scope: Granted scopes (space-separated)
- team_id: Team ID (if in team context)
- tenant_id: Tenant ID (if available)
- type_id: User/team type ID
- owner_id: Team owner ID (if in team)
```

**Refresh Token**: Long-lived token for obtaining new access tokens
```
Claims:
- Same as access token
- Longer expiration (default 30 days)
```

**Sources**: [openapi/user/login.go:404-646](), [openapi/user/login.go:493-597]()

### Token Expiration Configuration

Token expiration times are configured in entry configuration files:

| Token Type | Config Field | Default | Remember Me |
|------------|--------------|---------|-------------|
| Access Token | `token.expires_in` | 24 hours | 7 days |
| Refresh Token | `token.refresh_token_expires_in` | 30 days | 60 days |
| Remember Me Access | `token.remember_me_expires_in` | 7 days | - |
| Remember Me Refresh | `token.remember_me_refresh_token_expires_in` | 60 days | - |

The system uses Go's `time.ParseDuration` format after normalization [openapi/user/config.go:431-488]():
- Supported units: `s` (seconds), `m` (minutes), `h` (hours), `d` (days)
- Examples: `"1d"`, `"24h"`, `"30d"`, `"7d"`

**Sources**: [openapi/user/types.go:77-83](), [openapi/user/login.go:408-491]()

---

## Token Types and Scopes

### OAuth Client Configuration

The Yao OpenAPI client is configured in `openapi/user/client.yao`:

```yaml
client_id: $ENV.YAO_CLIENT_ID
client_secret: $ENV.YAO_CLIENT_SECRET
scopes:
  - openid
  - profile
  - email
expires_in: 86400           # 24 hours
refresh_token_expires_in: 2592000  # 30 days
```

If the client is not registered, it is automatically registered via Dynamic Client Registration [openapi/user/config.go:160-185]().

**Sources**: [openapi/user/types.go:139-146](), [openapi/user/config.go:73-128](), [openapi/user/config.go:160-185]()

### Scope-Based Access Control

The ACL system enforces endpoint access based on token scopes:

```mermaid
graph LR
    Request["HTTP Request<br/>Authorization: Bearer TOKEN"]
    
    subgraph "OAuth Guard Middleware"
        ExtractToken["OAuth.GetAccessToken()"]
        ValidateToken["OAuth.ValidateToken()"]
        CheckScope["acl.ValidateEndpoint()"]
    end
    
    subgraph "Scope Validation"
        HasScope{"Token has<br/>required scope?"}
        BuiltInScope["Built-in scopes:<br/>entry, mfa, teams, invite"]
        AppScope["Application scopes:<br/>openid, profile, email"]
    end
    
    Handler["Route Handler<br/>authorized.GetInfo()"]
    
    Request --> ExtractToken
    ExtractToken --> ValidateToken
    ValidateToken --> CheckScope
    CheckScope --> HasScope
    
    HasScope -->|Yes| Handler
    HasScope -->|No| Error403["403 Forbidden"]
    
    BuiltInScope -.registered.-> HasScope
    AppScope -.registered.-> HasScope
```

Built-in scopes restrict access to specific authentication flow endpoints, while application scopes grant broader API access after successful authentication.

**Sources**: [openapi/user/user.go:12-57](), [openapi/oauth/acl/acl.go]() (referenced)

---

## Session Management

### Session ID and Cookies

The system uses secure HTTP-only cookies for session management:

| Cookie Name | Purpose | Security |
|-------------|---------|----------|
| `session_id` | Session identifier | HttpOnly, Secure, SameSite=Strict |
| `access_token` | API access token | HttpOnly, Secure, SameSite=Lax |
| `refresh_token` | Token refresh | HttpOnly, Secure, SameSite=Strict |

The `SendLoginCookies` function [openapi/user/login.go:779-812]() sets all authentication cookies with appropriate security settings.

**Sources**: [openapi/user/login.go:779-812](), [openapi/response/cookie.go]() (referenced)

### Login Context Tracking

Each login attempt records contextual information via `LoginContext` [openapi/user/types.go:265-266]():

```go
type LoginContext struct {
    IP        string  // Client IP address
    UserAgent string  // User agent string
    Device    string  // Device type (mobile, tablet, desktop)
    Platform  string  // Platform (ios, android, web, windows, macos, linux)
    Locale    string  // User locale from headers
    RememberMe bool   // Remember me preference
}
```

The `makeLoginContext` function [openapi/user/utils.go:113-135]() extracts this information from HTTP headers:
- IP address from `X-Real-IP`, `X-Forwarded-For`, `CF-Connecting-IP`, etc.
- Device/platform from `User-Agent` parsing
- Locale from `X-Locale` or `Accept-Language` headers

**Sources**: [openapi/user/types.go:265-266](), [openapi/user/utils.go:113-135](), [openapi/user/utils.go:139-258]()

### Logout Process

The `GinLogout` handler [openapi/user/login.go:745-777]():
1. Extracts access token and refresh token from cookies/headers
2. Revokes both tokens via `OAuth.Revoke()`
3. Clears all authentication cookies
4. Returns success response

**Sources**: [openapi/user/login.go:745-777]()

---

## Configuration Management

### Configuration Loading Sequence

```mermaid
graph TB
    Load["user.Load(appConfig)"]
    
    subgraph "Sequential Loading"
        LoadEntry["loadEntryConfigs()<br/>openapi/user/entry/*.yao"]
        LoadTeam["loadTeamConfigs()<br/>openapi/user/team/*.yao"]
        LoadProviders["loadProviders()<br/>openapi/user/providers/*.yao"]
        LoadClient["loadClientConfig()<br/>openapi/user/client.yao"]
    end
    
    subgraph "Storage"
        EntryConfigs["entryConfigs map[locale]*EntryConfig"]
        TeamConfigs["teamConfigs map[locale]*TeamConfig"]
        Providers["providers map[id]*Provider"]
        Client["yaoClientConfig *YaoClientConfig"]
    end
    
    subgraph "Validation"
        ValidateClient["validateClientConfig()"]
        RegisterCheck["OAuth.GetClientByID()"]
        Register["registerClient()<br/>Dynamic Client Registration"]
    end
    
    Load --> LoadEntry
    LoadEntry --> LoadTeam
    LoadTeam --> LoadProviders
    LoadProviders --> LoadClient
    
    LoadEntry --> EntryConfigs
    LoadTeam --> TeamConfigs
    LoadProviders --> Providers
    LoadClient --> Client
    
    LoadClient --> ValidateClient
    ValidateClient --> RegisterCheck
    RegisterCheck -->|Not Found| Register
    RegisterCheck -->|Found| Done[Configuration Ready]
    Register --> Done
```

**Sources**: [openapi/user/config.go:37-71](), [openapi/user/config.go:73-185]()

### Environment Variable Substitution

Configuration files support environment variable substitution using multiple formats:
- `$ENV.VAR_NAME`
- `${VAR_NAME}`
- `$VAR_NAME`

The `replaceENVVar` function [openapi/user/config.go:405-429]() handles substitution at load time, with validation ensuring required secrets are set.

**Sources**: [openapi/user/config.go:98-118](), [openapi/user/config.go:405-429]()

### Locale-Based Configuration

Entry and team configurations are loaded per locale, with fallback logic:

```
GetEntryConfig(locale):
1. Try specific locale (e.g., "zh-cn")
2. Try base language (e.g., "zh")
3. Try "en" as default
4. Use first available configuration
```

This enables localized authentication experiences with translated messages and locale-specific settings.

**Sources**: [openapi/user/config.go:520-545](), [openapi/user/config.go:306-331]()

---

# Page: Team Structure and Robot Members

# Team Structure and Robot Members

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [assert/asserter.go](assert/asserter.go)
- [assert/asserter_test.go](assert/asserter_test.go)
- [assert/helpers.go](assert/helpers.go)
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

</details>



## Purpose and Scope

This page documents Yao's unified team management system, where both human users and AI robot agents are first-class team members. It covers the team entity model, member types (user/robot), role system, invitation workflow, and robot-specific configuration including system prompts, authorized senders, and AI capabilities. For robot execution and autonomous behavior, see [Robot Agent System](#5.2). For authentication and team selection during login, see [Authentication and OAuth](#6.1).

---

## Team and Member Data Model

Yao uses a unified member model where both human users and AI robots are stored in the same `__yao.member` table, differentiated by the `member_type` field.

### Database Schema Overview

```mermaid
erDiagram
    TEAM ||--o{ MEMBER : "has"
    TEAM ||--o{ INVITATION : "sends"
    USER ||--o{ MEMBER : "joins as"
    
    TEAM {
        bigint id PK
        string team_id "Globally unique"
        string name
        string description
        string logo "URL or file ID"
        string owner_id FK
        string status "active|suspended|archived"
        bool is_verified
        json settings
        timestamp created_at
        timestamp updated_at
    }
    
    MEMBER {
        bigint id PK
        string member_id "Globally unique"
        string team_id FK
        string user_id FK "NULL for robots"
        string member_type "user|robot"
        string display_name
        string bio
        string avatar
        string email
        string robot_email "Unique, robots only"
        string role_id
        bool is_owner
        string status "active|pending|suspended"
        bool autonomous_mode "Robots only"
        json robot_config "Robots only"
        string robot_status "idle|working|paused|error"
        json agents "Accessible agents"
        json mcp_servers "Accessible MCP servers"
        string manager_id "Direct manager"
        json settings
        timestamp joined_at
        timestamp last_active_at
    }
    
    INVITATION {
        bigint id PK
        string invitation_id "Globally unique"
        string team_id FK
        string inviter_id FK
        string invitee_email
        string role_id "Target role"
        string token "Verification token"
        string status "pending|accepted|expired|cancelled"
        timestamp expires_at
        timestamp created_at
    }
```

**Sources:** [openapi/user/types.go:364-379](), [openapi/user/types.go:410-434](), [agent/robot/DESIGN.md:108-145]()

---

## Member Types and Differentiation

The `member_type` field distinguishes between human users and robot agents, with type-specific fields activated accordingly.

### Member Type Comparison

| Field | Human Members | Robot Members | Purpose |
|-------|---------------|---------------|---------|
| `member_type` | `"user"` | `"robot"` | Discriminator field |
| `user_id` | Required (FK to `__yao.user`) | NULL | User account link |
| `robot_email` | NULL | Required (globally unique) | Robot's email identifier |
| `autonomous_mode` | N/A | Boolean | Enable autonomous execution |
| `robot_config` | N/A | JSON (Config struct) | AI configuration, triggers, quota |
| `robot_status` | N/A | Enum | Current execution state |
| `system_prompt` | Optional (profile) | Required | Robot identity & role |
| `agents` | User-accessible agents | Robot-accessible agents | Agent permissions |
| `mcp_servers` | User-accessible MCP | Robot-accessible MCP | MCP tool permissions |

**Sources:** [openapi/user/types.go:410-434](), [agent/robot/types/robot.go:12-36](), [agent/robot/DESIGN.md:132-145]()

### Member Type Detection Logic

```mermaid
graph TD
    Query["Query: Get Member"] --> CheckType{"member_type?"}
    
    CheckType -->|"user"| HumanFields["Load Human Fields:<br/>- user_id<br/>- email<br/>- login_count"]
    CheckType -->|"robot"| RobotFields["Load Robot Fields:<br/>- robot_email<br/>- autonomous_mode<br/>- robot_config<br/>- robot_status"]
    
    HumanFields --> ValidateUser["Validate user_id NOT NULL"]
    RobotFields --> ValidateRobot["Validate robot_email NOT NULL<br/>and globally unique"]
    
    ValidateUser --> Return["Return MemberResponse"]
    ValidateRobot --> Return
```

**Sources:** [openapi/user/member.go:199-280](), [openapi/oauth/providers/user/team.go:117-180]()

---

## Team Management

### Team Creation and Ownership

Teams are created with an initial owner who has full administrative privileges. Team creation automatically creates a member record with `is_owner=true`.

```mermaid
sequenceDiagram
    participant C as Client
    participant API as POST /user/teams
    participant Auth as OAuth Guard
    participant Logic as teamCreate()
    participant TeamModel as __yao.team
    participant MemberModel as __yao.member
    
    C->>API: CreateTeamRequest
    API->>Auth: Validate token
    Auth-->>API: authInfo (user_id)
    
    API->>Logic: teamCreate(user_id, teamData)
    
    Logic->>TeamModel: Create team record
    TeamModel-->>Logic: team_id
    
    Logic->>MemberModel: Create owner member
    Note over MemberModel: member_type='user'<br/>is_owner=true<br/>role_id='owner'
    
    MemberModel-->>Logic: member_id
    Logic-->>API: team_id
    
    API->>TeamModel: GetTeamDetail(team_id)
    TeamModel-->>API: TeamDetailResponse
    
    API-->>C: 201 Created (team details)
```

**Sources:** [openapi/user/team.go:152-225](), [openapi/user/team.go:457-532]()

### Role System

Teams support three built-in roles with hierarchical permissions:

| Role | Permissions | Can Manage |
|------|-------------|------------|
| `owner` | Full control, cannot be removed | All members, team settings, invitations |
| `admin` | Team management | Non-owner members, invitations |
| `member` | Basic access | Own profile only |

Role enforcement is implemented in business logic rather than database constraints, allowing for custom role definitions via `role_id` references.

**Sources:** [openapi/user/team.go:556-570](), [openapi/user/member.go:636-660]()

---

## Robot Member Configuration

Robot members have extensive configuration stored in the `robot_config` JSON field, which maps to the `Config` struct.

### Robot Configuration Structure

```mermaid
graph TB
    subgraph "Robot Member Record (__yao.member)"
        MemberID["member_id (globally unique)"]
        RobotEmail["robot_email (globally unique)<br/>For trigger identification"]
        SystemPrompt["system_prompt<br/>Identity & role definition"]
        AutonomousMode["autonomous_mode<br/>Enable execution"]
        RobotConfig["robot_config (JSON)<br/>Config struct"]
    end
    
    subgraph "Config Struct (robot_config)"
        Triggers["triggers<br/>clock, human, event"]
        Clock["clock<br/>times/interval/daemon"]
        Identity["identity<br/>role, duties, rules"]
        Quota["quota<br/>max concurrent executions"]
        Resources["resources<br/>agents, mcp_servers"]
        Delivery["delivery<br/>email, webhook, process"]
        Executor["executor<br/>mode (standard/dryrun)"]
    end
    
    subgraph "AI Resources"
        Agents["agents[]<br/>Accessible AI assistants"]
        MCP["mcp_servers[]<br/>Accessible MCP tools"]
        KB["kb<br/>Knowledge base config"]
        DB["db<br/>Database access"]
    end
    
    RobotConfig --> Triggers
    RobotConfig --> Clock
    RobotConfig --> Identity
    RobotConfig --> Quota
    RobotConfig --> Resources
    RobotConfig --> Delivery
    RobotConfig --> Executor
    
    Resources --> Agents
    Resources --> MCP
    Resources --> KB
    Resources --> DB
```

**Sources:** [agent/robot/types/config.go:8-21](), [agent/robot/types/robot.go:12-36]()

### Robot Email: Globally Unique Identifier

The `robot_email` field serves as the robot's globally unique identifier across the entire system, not just within a team. This enables:

1. **Email-triggered execution**: Robots can be triggered by sending emails to their robot email address
2. **Delivery sender identification**: Robots use their email as the "From" address when delivering results
3. **Cross-team uniqueness**: Prevents email conflicts across different teams

```mermaid
graph LR
    subgraph "Email Uniqueness Check"
        Request["Create Robot Request"] --> ValidateFormat["Validate email format"]
        ValidateFormat --> CheckGlobal["Query __yao.member<br/>WHERE robot_email=?<br/>AND member_type='robot'"]
        CheckGlobal --> Exists{"Exists?"}
        Exists -->|Yes| Reject["Reject: Email already in use"]
        Exists -->|No| Create["Create robot member"]
    end
    
    subgraph "Use Cases"
        EmailTrigger["Email-triggered execution:<br/>user@example.com → robot@company.com"]
        DeliveryFrom["Email delivery:<br/>From: robot@company.com"]
    end
    
    Create --> EmailTrigger
    Create --> DeliveryFrom
```

**Sources:** [openapi/user/member.go:131-197](), [agent/robot/types/robot.go:23]()

### System Prompt and Identity

The `system_prompt` field defines the robot's identity, role, and behavioral guidelines. This is passed to the AI model during execution.

**Example System Prompt:**
```
You are a Sales Manager Robot for Acme Corp.

Your role:
- Monitor daily sales metrics
- Generate weekly sales reports
- Alert on unusual sales patterns
- Track competitor activities

Your duties:
- Run analysis every Monday at 9 AM
- Send reports to sales@acme.com
- Escalate urgent issues to manager@acme.com

Your rules:
- Always include data sources in reports
- Never share confidential customer data externally
- Use professional tone in all communications
```

The `identity` section in `robot_config` extends this with structured fields:

```json
{
  "identity": {
    "role": "Sales Manager",
    "duties": [
      "Track KPIs",
      "Generate reports",
      "Monitor competitors"
    ],
    "rules": [
      "Include data sources",
      "Protect customer data",
      "Professional tone"
    ]
  }
}
```

**Sources:** [agent/robot/types/config.go:37-50](), [agent/robot/DESIGN.md:1-15]()

### Authorized Senders (Access Control)

For human-triggered and event-triggered executions, authorized senders provide access control. Only specified email addresses or event sources can trigger the robot.

**Configuration in `robot_config`:**
```json
{
  "triggers": {
    "intervene": {
      "enabled": true,
      "actions": ["task.add", "goal.adjust"],
      "authorized_senders": [
        "manager@company.com",
        "sales-team@company.com"
      ]
    },
    "event": {
      "enabled": true,
      "authorized_sources": [
        "webhook.salesforce.com",
        "webhook.hubspot.com"
      ]
    }
  }
}
```

When a human intervention or event arrives, the robot manager validates the sender:

```mermaid
graph TD
    Trigger["Trigger Received"] --> GetRobot["Get robot from cache"]
    GetRobot --> CheckTriggerType{"Trigger type?"}
    
    CheckTriggerType -->|Human| ValidateHuman["Check sender email<br/>in authorized_senders"]
    CheckTriggerType -->|Event| ValidateEvent["Check event source<br/>in authorized_sources"]
    CheckTriggerType -->|Clock| SkipValidation["Skip validation<br/>(internal trigger)"]
    
    ValidateHuman --> Authorized{"Authorized?"}
    ValidateEvent --> Authorized
    
    Authorized -->|Yes| Submit["Submit to execution pool"]
    Authorized -->|No| Reject["Reject: Unauthorized sender"]
    
    SkipValidation --> Submit
```

**Sources:** [agent/robot/types/config.go:24-36](), [agent/robot/trigger/trigger.go:1-100]()

### AI Configuration and Resource Access

The `resources` section defines which AI agents, MCP servers, knowledge bases, and databases the robot can access during execution.

```json
{
  "resources": {
    "agents": [
      "experts.text-writer",
      "experts.web-reader",
      "experts.data-analyst"
    ],
    "mcp_servers": [
      "filesystem",
      "database",
      "web-search"
    ],
    "kb": {
      "enabled": true,
      "collection": "robot_sales_manager",
      "auto_learn": true
    },
    "db": {
      "enabled": true,
      "models": ["sales", "customers", "products"]
    }
  }
}
```

During P2 (task planning), the robot receives this resource list and assigns tasks to appropriate executors:

```mermaid
graph LR
    P2["P2: Tasks Agent"] --> ReceiveGoals["Receive goals from P1"]
    ReceiveGoals --> ReceiveResources["Receive available resources"]
    
    ReceiveResources --> Plan["Plan tasks:<br/>- Analyze sales data → experts.data-analyst<br/>- Fetch competitor news → experts.web-reader<br/>- Write report → experts.text-writer"]
    
    Plan --> Validate["Validate executors exist<br/>in resources.agents"]
    Validate --> Output["Output: Task[] with<br/>executor assignments"]
```

**Sources:** [agent/robot/types/config.go:64-89](), [agent/robot/executor/standard/tasks.go:1-200]()

---

## Member Management API

### Creating Robot Members

Robot members are created via a dedicated endpoint that validates robot-specific fields.

**Endpoint:** `POST /user/teams/:id/members/robots`

**Request Structure:**
```json
{
  "name": "Sales Manager Bot",
  "email": "sales-bot@company.com",
  "role": "member",
  "prompt": "You are a Sales Manager...",
  "autonomous_mode": true,
  "robot_config": {
    "triggers": { "clock": { "enabled": true } },
    "clock": { "mode": "times", "times": ["09:00", "17:00"] },
    "identity": { "role": "Sales Manager" },
    "quota": { "max": 3 }
  }
}
```

**Creation Flow:**
```mermaid
sequenceDiagram
    participant C as Client
    participant API as POST /teams/:id/members/robots
    participant Validate as Validation Logic
    participant Check as Email Check
    participant Member as __yao.member
    participant Cache as Robot Cache
    
    C->>API: CreateRobotMemberRequest
    API->>Validate: Validate required fields
    Validate-->>API: OK
    
    API->>Check: Check robot_email globally unique
    Check->>Member: SELECT WHERE robot_email=?<br/>AND member_type='robot'
    Member-->>Check: Not found
    Check-->>API: Available
    
    API->>Member: INSERT member record
    Note over Member: member_type='robot'<br/>autonomous_mode=true<br/>robot_config (JSON)<br/>robot_status='idle'
    
    Member-->>API: member_id
    
    API->>Cache: Refresh cache<br/>(if autonomous_mode=true)
    Cache-->>API: Cached
    
    API-->>C: 201 Created (member details)
```

**Sources:** [openapi/user/member.go:353-505](), [openapi/user/member.go:131-197]()

### Updating Robot Configuration

Robot configuration can be updated via `PUT /user/teams/:id/members/robots/:member_id`. Changes to `autonomous_mode` or `robot_config` trigger cache refresh.

**Update Flow:**
```mermaid
graph TD
    Request["PUT /teams/:id/members/robots/:member_id"] --> ValidateOwner["Validate requester is<br/>team owner or admin"]
    ValidateOwner --> ParseUpdate["Parse UpdateRobotMemberRequest"]
    
    ParseUpdate --> UpdateDB["Update __yao.member"]
    UpdateDB --> CheckCache{"autonomous_mode<br/>changed?"}
    
    CheckCache -->|Yes, enabled| AddCache["Refresh cache:<br/>Load robot to cache"]
    CheckCache -->|Yes, disabled| RemoveCache["Remove from cache"]
    CheckCache -->|No| RefreshConfig["Refresh robot config<br/>in cache"]
    
    AddCache --> Return["Return updated member"]
    RemoveCache --> Return
    RefreshConfig --> Return
```

**Sources:** [openapi/user/member.go:507-663]()

---

## Team Invitation System

Teams invite new members (human or robot) via invitation tokens that expire after a configurable period.

### Invitation Workflow

```mermaid
sequenceDiagram
    participant Owner as Team Owner
    participant API as Invitation API
    participant InviteModel as __yao.team_invitation
    participant Email as Email Service
    participant Recipient as Invitee
    participant Accept as Acceptance API
    participant MemberModel as __yao.member
    
    Owner->>API: POST /teams/:id/invitations
    Note over API: { invitee_email, role_id }
    
    API->>InviteModel: Create invitation record
    Note over InviteModel: Generate token<br/>Set expires_at (7 days)
    InviteModel-->>API: invitation_id, token
    
    API->>Email: Send invitation email
    Note over Email: Include link:<br/>/user/teams/invitations/:id
    Email-->>Recipient: Invitation email
    
    Recipient->>Accept: POST /teams/invitations/:id/accept
    Accept->>InviteModel: Verify token, check expiry
    InviteModel-->>Accept: Valid
    
    Accept->>MemberModel: Create member record
    Note over MemberModel: Link to invitee user_id<br/>Set role_id from invitation
    MemberModel-->>Accept: member_id
    
    Accept->>InviteModel: Update status='accepted'
    Accept-->>Recipient: Login with team context
```

**Sources:** [openapi/user/team.go:728-869](), [openapi/user/team.go:871-1060]()

### Invitation API Endpoints

| Method | Endpoint | Purpose | Auth Required |
|--------|----------|---------|---------------|
| GET | `/user/teams/invitations/:id` | View invitation details | No (public link) |
| POST | `/user/teams/invitations/:id/accept` | Accept invitation | Yes |
| GET | `/user/teams/:id/invitations` | List team invitations | Yes (team member) |
| POST | `/user/teams/:id/invitations` | Create invitation | Yes (owner/admin) |
| PUT | `/user/teams/:id/invitations/:id/resend` | Resend invitation | Yes (owner/admin) |
| DELETE | `/user/teams/:id/invitations/:id` | Cancel invitation | Yes (owner/admin) |

**Sources:** [openapi/user/user.go:128-172](), [openapi/user/types.go:448-468]()

---

## Integration with Robot Agent System

### Robot Loading and Caching

The robot agent manager loads robot members from `__yao.member` where `member_type='robot'` and `autonomous_mode=true`.

```mermaid
graph TB
    subgraph "Robot Cache Loading"
        Start["Manager.Start()"] --> LoadCache["Cache.Load()"]
        LoadCache --> QueryDB["Query __yao.member<br/>WHERE member_type='robot'<br/>AND autonomous_mode=true"]
        QueryDB --> Paginate["Paginate: 100 per page"]
        Paginate --> ParseConfig["Parse robot_config JSON<br/>to Config struct"]
        ParseConfig --> StoreCache["Store in cache:<br/>map[member_id]*Robot"]
    end
    
    subgraph "Cache Structure"
        CacheMap["AgentCache.agents<br/>map[string]*Robot"]
        ByTeam["AgentCache.byTeam<br/>map[team_id][]member_id"]
    end
    
    StoreCache --> CacheMap
    StoreCache --> ByTeam
    
    subgraph "Periodic Refresh"
        Ticker["Ticker (1 hour)"] --> RefreshAll["Refresh all cached robots"]
        RefreshAll --> QueryDB
    end
```

**Sources:** [agent/robot/cache/load.go:1-150](), [agent/robot/cache/cache.go:1-100](), [agent/robot/TODO.md:206-217]()

### Execution Context with Team Information

When a robot executes, it carries team context from the member record:

```go
type Robot struct {
    MemberID    string      // From __yao.member.member_id
    TeamID      string      // From __yao.member.team_id
    DisplayName string      // From __yao.member.display_name
    RobotEmail  string      // From __yao.member.robot_email
    Config      *Config     // Parsed from __yao.member.robot_config
}
```

This context is used throughout execution:
- **P4 Delivery**: Uses `TeamID` to determine delivery targets
- **P5 Learning**: Stores knowledge in team-scoped KB collection
- **Job Tracking**: Metadata includes `member_id` and `team_id` for audit trails

**Sources:** [agent/robot/types/robot.go:12-36](), [agent/robot/types/robot.go:120-151]()

---

## Process API for Team and Member Management

Yao provides process handlers for programmatic access to team and member operations.

### Team Processes

| Process | Args | Returns | Description |
|---------|------|---------|-------------|
| `user.team.list` | `user_id` | `TeamResponse[]` | List user's teams |
| `user.team.get` | `team_id` | `TeamDetailResponse` | Get team details |
| `user.team.create` | `user_id, teamData` | `TeamResponse` | Create team |
| `user.team.update` | `team_id, updateData` | `TeamResponse` | Update team |
| `user.team.delete` | `team_id` | - | Delete team |

### Member Processes

| Process | Args | Returns | Description |
|---------|------|---------|-------------|
| `user.member.list` | `team_id, query` | `MemberListResult` | List team members |
| `user.member.get` | `member_id` | `MemberResponse` | Get member details |
| `user.member.update` | `member_id, updateData` | `MemberResponse` | Update member |
| `user.member.profile.get` | `member_id` | `ProfileData` | Get member profile |
| `user.member.profile.update` | `member_id, profileData` | `ProfileData` | Update profile |
| `user.member.delete` | `member_id` | - | Remove member |

**Usage Example:**
```javascript
// In Yao scripts
const teams = Process("user.team.list", user_id);
const members = Process("user.member.list", team_id, { 
  member_type: "robot",
  page: 1,
  pagesize: 20
});

// Get robot member details
const robot = Process("user.member.get", member_id);
console.log(robot.robot_config);
```

**Sources:** [openapi/user/user.go:60-86](), [openapi/user/team.go:30-280](), [openapi/user/member.go:1-800]()

---

## Key Design Patterns

### 1. Unified Member Model
Both humans and robots use the same `__yao.member` table, differentiated by `member_type`. This enables:
- Consistent permission model (role-based access control)
- Uniform team membership queries
- Simplified invitation system

### 2. Globally Unique Robot Email
Unlike human members (where email is in `__yao.user`), robot emails are stored in `__yao.member.robot_email` and must be globally unique across all teams. This supports:
- Email-triggered robot execution
- Sender identification in delivered content
- Cross-system robot identity

### 3. JSON Configuration with Type Safety
Robot configuration is stored as JSON but parsed into strongly-typed Go structs (`Config`), providing:
- Flexibility for configuration evolution
- Type safety during execution
- Validation at creation/update time

### 4. Cache-First Execution
Robots with `autonomous_mode=true` are loaded into cache at startup. Clock-triggered execution reads from cache, avoiding database queries on each tick. Cache is refreshed:
- On member create/update/delete
- Periodically (every hour)
- On manager restart

**Sources:** [agent/robot/cache/cache.go:1-100](), [agent/robot/cache/refresh.go:1-100](), [agent/robot/TODO.md:206-217]()

---

# Page: Development and Build System

# Development and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-linux.yml](.github/workflows/build-linux.yml)
- [.github/workflows/build-macos.yml](.github/workflows/build-macos.yml)
- [.github/workflows/pr-test.yml](.github/workflows/pr-test.yml)
- [.github/workflows/release-macos.yml](.github/workflows/release-macos.yml)
- [.github/workflows/unit-test.yml](.github/workflows/unit-test.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [docker/build/Dockerfile](docker/build/Dockerfile)
- [docker/build/build.sh](docker/build/build.sh)
- [docker/development/Dockerfile](docker/development/Dockerfile)
- [docker/production/Dockerfile](docker/production/Dockerfile)

</details>



## Purpose and Scope

This document covers the complete development and build infrastructure for Yao, including local development workflows, asset compilation, cross-platform binary builds, automated testing pipelines, and release processes. It explains the Makefile targets, go-bindata asset embedding, CI/CD testing matrices, platform-specific builds (Linux and macOS), and Docker image creation.

For information about the application startup and component loading sequence, see [Application Engine and Lifecycle](#3). For details on the SUI frontend build process, see [Build System and Compilation Pipeline](#4.1).

## Development Workflow

### Local Development Targets

The Makefile provides several targets for local development and testing:

| Target | Purpose | Usage |
|--------|---------|-------|
| `make debug` | Build debug binary with current timestamp | Development builds without asset packing |
| `make unit-test` | Run all unit tests with coverage | Full test suite execution |
| `make unit-test-core` | Run core tests (exclude AI/KB) | Faster iteration on core features |
| `make unit-test-ai` | Run AI agent and aigc tests | AI-specific testing |
| `make unit-test-kb` | Run knowledge base tests | KB-specific testing |
| `make unit-test-robot-e2e` | Run robot E2E tests with LLM | Real LLM integration tests |
| `make benchmark` | Run performance benchmarks | Performance measurement |
| `make memory-leak` | Run memory leak detection tests | Memory safety verification |

**Test Categories and Exclusions:**

The test system divides tests into separate categories to optimize CI/CD execution:

- **Core Tests** (`TESTFOLDER_CORE`): Excludes AI-related components (`agent`, `aigc`, `kb`) and focuses on core framework functionality
- **AI Tests** (`TESTFOLDER_AI`): Includes `agent` and `aigc` packages, excludes web search handlers (require API keys) and E2E tests
- **KB Tests** (`TESTFOLDER_KB`): Knowledge base tests requiring Qdrant, Neo4j, and FastEmbed services
- **Robot E2E Tests** (`TESTFOLDER_ROBOT_E2E`): End-to-end tests with real LLM calls, requiring API keys and longer timeouts (30 minutes)

```mermaid
graph TB
    Dev["Developer<br/>Local Machine"]
    
    subgraph "Quick Iteration"
        Debug["make debug<br/>Quick Build"]
        CoreTest["make unit-test-core<br/>Fast Tests"]
        Benchmark["make benchmark<br/>Performance"]
    end
    
    subgraph "Component Testing"
        AITest["make unit-test-ai<br/>AI/Agent Tests"]
        KBTest["make unit-test-kb<br/>Knowledge Base"]
        RobotTest["make unit-test-robot-e2e<br/>Real LLM Calls"]
    end
    
    subgraph "Quality Checks"
        Fmt["make fmt-check<br/>Code Formatting"]
        Vet["make vet<br/>Static Analysis"]
        Misspell["make misspell-check<br/>Spelling"]
        MemLeak["make memory-leak<br/>Leak Detection"]
    end
    
    Dev --> Debug
    Dev --> CoreTest
    Dev --> AITest
    Dev --> KBTest
    
    CoreTest --> Fmt
    CoreTest --> Vet
    CoreTest --> Misspell
    
    AITest --> MemLeak
    KBTest --> MemLeak
    RobotTest --> MemLeak
    
    Debug -.->|"Faster"| CoreTest
    CoreTest -.->|"Add AI"| AITest
    AITest -.->|"Add KB"| KBTest
    KBTest -.->|"E2E"| RobotTest
```

Sources: [Makefile:1-273](), [Makefile:27-173]()

### Debug Build Process

The debug target creates a development binary with minimal overhead:

```mermaid
graph LR
    Start["make debug"] --> Clean["Clean dist/"]
    Clean --> Version["Set PRVERSION<br/>${COMMIT}-${NOW}-debug"]
    Version --> Build["CGO_ENABLED=1<br/>go build"]
    Build --> Binary["dist/release/yao-debug"]
    Binary --> Restore["Restore const.go"]
```

The debug build stamps the version with the current git commit and timestamp, allowing developers to identify which version is running. It uses `CGO_ENABLED=1` to support V8 JavaScript runtime integration.

Sources: [Makefile:416-438]()

## Build Process and Asset Management

### Asset Embedding with go-bindata

Yao uses **go-bindata** to embed all static assets directly into the binary, creating a single-file distributable. This includes UI frameworks, templates, and initialization files:

```mermaid
graph TB
    subgraph "Asset Sources"
        YaoInit["yao-init<br/>GitHub Clone"]
        CUI["CUI v1.0<br/>pnpm build"]
        UIDir["ui/<br/>Static Assets"]
        SUILib["sui/libsui/<br/>SUI Libraries"]
        YaoDir["yao/<br/>System Files"]
    end
    
    subgraph "Temporary Workspace"
        TmpData[".tmp/data/"]
        InitDir[".tmp/data/init"]
        CUIDir[".tmp/data/cui/v1.0"]
        UIData[".tmp/data/ui"]
        LibSUI[".tmp/data/libsui"]
        YaoData[".tmp/data/yao"]
    end
    
    subgraph "Embedded Binary"
        GoBinData["go-bindata"]
        Bindata["data/bindata.go"]
        Binary["yao binary<br/>Single File"]
    end
    
    YaoInit --> InitDir
    CUI --> CUIDir
    UIDir --> UIData
    SUILib --> LibSUI
    YaoDir --> YaoData
    
    InitDir --> TmpData
    CUIDir --> TmpData
    UIData --> TmpData
    LibSUI --> TmpData
    YaoData --> TmpData
    
    TmpData --> GoBinData
    GoBinData --> Bindata
    Bindata --> Binary
```

**Embedding Process:**

1. **Prepare Workspace** - Create `.tmp/data/` directory structure
2. **Clone yao-init** - Default application template from GitHub
3. **Build CUI v1.0** - Frontend admin interface using pnpm
4. **Copy Assets** - Collect ui, sui/libsui, yao directories
5. **Run go-bindata** - Generate `data/bindata.go` with embedded filesystem
6. **Clean Up** - Remove temporary files

The `bindata` target generates a virtual filesystem accessible via the `data` package:

```
go-bindata -fs -pkg data -o data/bindata.go -prefix ".tmp/data/" .tmp/data/...
```

This creates `AssetDir()`, `AssetFile()`, and `Asset()` functions that the application uses to access embedded resources at runtime.

Sources: [Makefile:284-313](), [Makefile:288-311]()

### Cross-Platform Compilation

#### Linux Build (artifacts-linux)

The Linux build produces statically-linked binaries for both amd64 and arm64 architectures:

```mermaid
graph TB
    Start["make artifacts-linux"] --> Clean["Clean dist/"]
    Clean --> CUIBuild["Build CUI v1.0<br/>NODE_ENV=production<br/>pnpm install + build"]
    CUIBuild --> InitClone["Clone yao-init<br/>Remove .git"]
    InitClone --> Pack["Copy Assets to .tmp/data/<br/>cui/v1.0, init, ui, yao, libsui"]
    Pack --> Bindata["go-bindata -fs<br/>Generate data/bindata.go"]
    Bindata --> Version["Stamp PRVERSION<br/>${COMMIT}-${NOW}"]
    Version --> CompileAMD64["CGO_ENABLED=1<br/>CGO_LDFLAGS=-static<br/>GOOS=linux GOARCH=amd64"]
    Version --> CompileARM64["CGO_ENABLED=1<br/>CGO_LDFLAGS=-static<br/>GOOS=linux GOARCH=arm64<br/>CC=aarch64-linux-gnu-gcc-13"]
    CompileAMD64 --> BinaryAMD64["yao-VERSION-unstable-linux-amd64"]
    CompileARM64 --> BinaryARM64["yao-VERSION-unstable-linux-arm64"]
    BinaryAMD64 --> Release["dist/release/"]
    BinaryARM64 --> Release
```

**Key Configuration:**

- **Static Linking:** `CGO_LDFLAGS="-static"` ensures no external dependencies
- **Cross-Compilation for ARM64:** Uses `aarch64-linux-gnu-gcc-13` as the C compiler
- **Library Path:** `LD_LIBRARY_PATH=/usr/lib/gcc-cross/aarch64-linux-gnu/13` for ARM64 libraries

Sources: [Makefile:316-369]()

#### macOS Build (artifacts-macos)

The macOS build produces binaries for both Intel (amd64) and Apple Silicon (arm64):

```mermaid
graph TB
    Start["make artifacts-macos"] --> Clean["Clean dist/"]
    Clean --> CUIBuild["Build CUI v1.0<br/>NODE_ENV=production"]
    CUIBuild --> InitClone["Clone yao-init"]
    InitClone --> Pack["Copy Assets<br/>Embed with go-bindata"]
    Pack --> Version["Stamp PRVERSION<br/>and PRCUI"]
    Version --> CompileAMD64["CGO_ENABLED=1<br/>GOOS=darwin GOARCH=amd64"]
    Version --> CompileARM64["CGO_ENABLED=1<br/>GOOS=darwin GOARCH=arm64"]
    CompileAMD64 --> BinaryAMD64["yao-VERSION-dev-darwin-amd64"]
    CompileARM64 --> BinaryARM64["yao-VERSION-dev-darwin-arm64"]
    BinaryAMD64 --> Release["dist/release/"]
    BinaryARM64 --> Release
```

The macOS build does not use static linking (unlike Linux) because macOS does not support fully static binaries with CGO. The binaries depend on system libraries provided by macOS.

Sources: [Makefile:372-414]()

### CUI v1.0 Frontend Build

The CUI (Component UI) frontend build is integrated into the artifact creation process:

**Build Configuration:**
- Base URL set to `__yao_admin_root` for dynamic root path resolution
- Production mode optimization enabled
- pnpm package manager for dependency management
- Assets compiled to `dist/` directory

The CUI build command embedded in the Makefile:

```bash
export NODE_ENV=production
echo "BASE=__yao_admin_root" > ../cui-v1.0/packages/cui/.env
cd ../cui-v1.0 && pnpm install --no-frozen-lockfile && pnpm run build
```

The built CUI assets are then copied to `.tmp/data/cui/v1.0/` and embedded via go-bindata.

Sources: [Makefile:320-324](), [Makefile:377-381]()

## CI/CD Testing Pipeline

### Test Matrix Strategy

The GitHub Actions CI/CD pipeline runs a comprehensive test matrix across multiple configurations:

```mermaid
graph TB
    subgraph "Test Jobs"
        KBJob["kb-test<br/>SQLite + Services"]
        AIJob["ai-test<br/>SQLite + Services"]
        RobotJob["robot-e2e-test<br/>SQLite + LLM"]
        PerfJob["perf-test<br/>MySQL/SQLite × 2"]
        CoreJob["core-test<br/>DB × Redis × Mongo"]
    end
    
    subgraph "KB Services"
        Qdrant1["Qdrant:6334"]
        FastEmbed1["FastEmbed:6001"]
        Neo4j1["Neo4j:7687"]
        Mongo1["MongoDB:27017"]
    end
    
    subgraph "AI Services"
        Qdrant2["Qdrant:6334"]
        FastEmbed2["FastEmbed:6001"]
        Neo4j2["Neo4j:7687"]
        MCP2["MCP-Everything:3021,3022"]
        Mongo2["MongoDB:27017"]
    end
    
    subgraph "Core Matrix"
        DB["MySQL8.0<br/>SQLite3"]
        Redis["Redis 4/5/6"]
        Mongo3["MongoDB 6.0"]
        AllServices["Qdrant + FastEmbed<br/>Neo4j + MCP"]
    end
    
    KBJob --> Qdrant1
    KBJob --> FastEmbed1
    KBJob --> Neo4j1
    KBJob --> Mongo1
    
    AIJob --> Qdrant2
    AIJob --> FastEmbed2
    AIJob --> Neo4j2
    AIJob --> MCP2
    AIJob --> Mongo2
    
    CoreJob --> DB
    CoreJob --> Redis
    CoreJob --> Mongo3
    CoreJob --> AllServices
```

**Test Job Breakdown:**

| Job | Database | Redis | Services | Purpose |
|-----|----------|-------|----------|---------|
| kb-test | SQLite | 6 | Qdrant, Neo4j, FastEmbed, Mongo | KB functionality |
| ai-test | SQLite | 6 | Qdrant, Neo4j, FastEmbed, MCP, Mongo | AI agents (no E2E) |
| robot-e2e-test | SQLite | 6 | MCP, Mongo | Real LLM E2E tests |
| perf-test | MySQL/SQLite | 6 | MCP, Mongo | Benchmarks + memory leaks |
| core-test | MySQL/SQLite | 4/5/6 | All services | Full matrix (6 combinations) |

Sources: [.github/workflows/unit-test.yml:1-108](), [.github/workflows/unit-test.yml:177-297]()

### Service Dependencies

The CI pipeline provisions multiple external services using Docker containers:

```mermaid
graph TB
    subgraph "Vector/Graph Services"
        Qdrant["qdrant/qdrant:latest<br/>Ports: 6333 HTTP, 6334 gRPC"]
        FastEmbed["yaoapp/fastembed:latest-amd64<br/>Port: 6001<br/>Password: Yao@2026"]
        Neo4j["neo4j:latest<br/>Port: 7687<br/>Auth: neo4j/Yao2026Neo4j"]
    end
    
    subgraph "Data Storage"
        MongoDB["mongo:6.0<br/>Port: 27017<br/>Root: root/123456"]
        MySQL["MySQL 8.0<br/>Port: 3308<br/>User: test/123456"]
        SQLite["SQLite3<br/>File: ./app/db/yao.db"]
    end
    
    subgraph "External Tools"
        MCP["yaoapp/mcp-everything:latest<br/>Ports: 3021, 3022<br/>MCP Protocol Server"]
        Redis["Redis 4/5/6<br/>Port: 6379<br/>DB: 2"]
    end
    
    subgraph "System Tools"
        FFmpeg["FFmpeg 7.x<br/>Media Processing"]
        PDFTools["pdftoppm, mutool<br/>PDF Conversion"]
        ImageMagick["ImageMagick<br/>Image Processing"]
    end
    
    Tests["Test Execution"]
    
    Qdrant --> Tests
    FastEmbed --> Tests
    Neo4j --> Tests
    MongoDB --> Tests
    MySQL --> Tests
    SQLite --> Tests
    MCP --> Tests
    Redis --> Tests
    FFmpeg --> Tests
    PDFTools --> Tests
    ImageMagick --> Tests
```

**Service Configuration Environment Variables:**

- **Qdrant:** `QDRANT_TEST_HOST=127.0.0.1`, `QDRANT_TEST_PORT=6334`
- **Neo4j:** `NEO4J_TEST_URL=neo4j://localhost:7687`, `NEO4J_TEST_USER=neo4j`, `NEO4J_TEST_PASS=Yao2026Neo4j`
- **MongoDB:** `MONGO_TEST_HOST=127.0.0.1`, `MONGO_TEST_PORT=27017`, `MONGO_TEST_USER=root`, `MONGO_TEST_PASS=123456`
- **Redis:** `REDIS_TEST_HOST=127.0.0.1`, `REDIS_TEST_PORT=6379`, `REDIS_TEST_DB=2`
- **MySQL:** `MYSQL_TEST_HOST=127.0.0.1`, `MYSQL_TEST_PORT=3308`, `MYSQL_TEST_USER=test`, `MYSQL_TEST_PASS=123456`

Sources: [.github/workflows/unit-test.yml:179-208](), [.github/workflows/unit-test.yml:29-99]()

### Dependency Checkout Strategy

The CI workflow checks out multiple dependent repositories as sibling directories:

```mermaid
graph LR
    subgraph "GitHub Actions Workspace"
        Kun["../kun<br/>yaoapp/kun"]
        Xun["../xun<br/>yaoapp/xun"]
        Gou["../gou<br/>yaoapp/gou"]
        V8Go["../v8go<br/>yaoapp/v8go<br/>+ Unzip libv8"]
        App["../app<br/>yao-dev-app"]
        Extension["../extension<br/>yao-extensions-dev"]
        YaoCode["./yao<br/>Main Repository"]
    end
    
    YaoCode --> Kun
    YaoCode --> Xun
    YaoCode --> Gou
    YaoCode --> V8Go
    YaoCode --> App
    YaoCode --> Extension
```

**V8 Library Setup:**

The V8Go repository contains zipped native libraries that must be extracted:

```bash
files=$(find ./v8go -name "libv8*.zip")
for file in $files; do
    dir=$(dirname "$file")
    unzip -o -d $dir $file
    rm -rf $dir/__MACOSX
done
```

This unpacks the V8 JavaScript engine libraries for the target platform (Linux/macOS, amd64/arm64).

Sources: [.github/workflows/unit-test.yml:213-266](), [.github/workflows/unit-test.yml:237-245]()

### Core Test Execution

The core test job runs a 6-way matrix (2 databases × 3 Redis versions):

```mermaid
graph TB
    Start["Core Test Matrix"] --> Setup["Setup Dependencies<br/>Kun, Xun, Gou, V8Go, App"]
    Setup --> Tools["Install Tools<br/>FFmpeg 7.x, pdftoppm, mutool"]
    Tools --> Services["Start Services<br/>Redis $version, MongoDB 6.0"]
    Services --> DBSetup["Setup Database<br/>MySQL/SQLite"]
    DBSetup --> EnvConfig["Configure Environment<br/>YAO_DB_DRIVER, YAO_DB_PRIMARY"]
    EnvConfig --> Prepare["Test Prepare<br/>make vet, fmt-check, misspell-check"]
    Prepare --> Inspect["Inspect Environment<br/>yao inspect"]
    Inspect --> Test["make unit-test-core<br/>Exclude AI/KB Tests"]
    Test --> Coverage["Upload to Codecov"]
    
    subgraph "Database Setup"
        MySQL["MySQL 8.0<br/>Port 3306<br/>YAO_DB_PRIMARY=$USER:$PASS@$HOST"]
        SQLite["SQLite3<br/>File Path<br/>YAO_DB_PRIMARY=./app/db/yao.db"]
    end
    
    DBSetup --> MySQL
    DBSetup --> SQLite
```

**Test Filtering:**

The core tests exclude AI-related packages to reduce execution time:

```makefile
TESTFOLDER_CORE := $(shell $(GO) list ./... | grep -vE 'examples|openai|aigc|neo|twilio|share*|agent|kb' | awk '!/\/tests\// || /openapi\/tests/')
```

This filters out `agent`, `aigc`, and `kb` packages while including `openapi/tests`.

Sources: [.github/workflows/unit-test.yml:684-894](), [Makefile:15]()

### AI and KB Test Isolation

AI and KB tests run separately with longer timeouts and required services:

**AI Tests:**
- Timeout: 20 minutes
- Skips: `TestMemoryLeak`, `TestIsolateDisposal`, `TestE2E` (E2E runs separately)
- Services: Qdrant, FastEmbed, Neo4j, MCP-Everything, MongoDB

**KB Tests:**
- Timeout: 20 minutes
- Skips: `TestMemoryLeak`, `TestIsolateDisposal`, `TestSearchCleanup`
- Services: Qdrant, FastEmbed, Neo4j, MongoDB

**Robot E2E Tests:**
- Timeout: 30 minutes
- Run filter: `-run='TestE2E'` (only E2E tests)
- Requires: Real LLM API keys (OpenAI, DeepSeek, Claude)

Sources: [.github/workflows/unit-test.yml:306-447](), [Makefile:79-173]()

## Release and Deployment

### Linux Release Workflow

The Linux build uses a custom Docker container with cross-compilation toolchains:

```mermaid
graph TB
    Trigger["Workflow Dispatch"] --> Container["yaoapp/yao-build:1.0.0<br/>Ubuntu 24.04"]
    Container --> R2Config["Configure R2<br/>AWS CLI + Credentials"]
    R2Config --> Build["Execute build.sh<br/>Clone repos + make artifacts-linux"]
    
    subgraph "build.sh Process"
        Clone["Git Clone<br/>kun, xun, gou, v8go<br/>cui-v1.0, yao-init, yao"]
        UnzipV8["Unzip libv8<br/>Native Libraries"]
        Version["Extract VERSION<br/>from share/const.go"]
        Compile["make tools<br/>make artifacts-linux"]
        Output["Move to /data/<br/>yao-VERSION-*-linux-*"]
    end
    
    Build --> Clone
    Clone --> UnzipV8
    UnzipV8 --> Version
    Version --> Compile
    Compile --> Output
    
    Output --> Artifact["Upload Artifact<br/>GitHub Actions"]
    Output --> R2Upload["Push to R2<br/>s3://$R2_BUCKET/archives/"]
    
    R2Upload --> CDN["Cloudflare R2 CDN<br/>pub-80136338e60643edbb55c6ca8a689cf8.r2.dev"]
```

**Docker Build Container (yaoapp/yao-build:1.0.0):**

The build container includes all cross-compilation toolchains:

- Go 1.25.0
- Node.js 18.x + pnpm
- AWS CLI for R2 uploads
- Cross-compilers: `gcc-aarch64-linux-gnu`, `g++-aarch64-linux-gnu`
- ARM64 toolchain: `gcc-13-aarch64-linux-gnu`, `g++-13-aarch64-linux-gnu`

Sources: [.github/workflows/build-linux.yml:1-49](), [docker/build/Dockerfile:1-55](), [docker/build/build.sh:1-25]()

### macOS Release Workflow with Code Signing

The macOS build includes Apple's code signing and notarization process:

```mermaid
graph TB
    Trigger["Workflow Dispatch"] --> Checkout["Checkout Repos<br/>kun, xun, gou, v8go<br/>cui-v1.0, yao-init, yao"]
    Checkout --> Build["make artifacts-macos<br/>darwin-amd64, darwin-arm64"]
    
    subgraph "Code Signing Process"
        Certs["Install Certificates<br/>DeveloperIDG2CA.cer<br/>distribution.cer<br/>private_key.p12"]
        Keychain["Create Temporary Keychain<br/>app-signing.keychain-db"]
        ImportCerts["Import to Keychain<br/>security import"]
        SignAMD64["codesign darwin-amd64<br/>--sign Developer ID Application<br/>--options runtime"]
        SignARM64["codesign darwin-arm64<br/>--sign Developer ID Application"]
        Verify["Verify Signatures<br/>codesign --verify"]
    end
    
    Build --> Certs
    Certs --> Keychain
    Keychain --> ImportCerts
    ImportCerts --> SignAMD64
    ImportCerts --> SignARM64
    SignAMD64 --> Verify
    SignARM64 --> Verify
    
    subgraph "Apple Notarization"
        ZipBinaries["Zip Signed Binaries"]
        SubmitNotary["xcrun notarytool submit<br/>--apple-id, --team-id, --password"]
        NotaryWait["Apple Notary Service<br/>Verification Wait"]
        Complete["Notarization Complete"]
    end
    
    Verify --> ZipBinaries
    ZipBinaries --> SubmitNotary
    SubmitNotary --> NotaryWait
    NotaryWait --> Complete
    
    Complete --> Artifact["Upload Artifact<br/>yao-macos"]
```

**Code Signing Details:**

1. **Certificate Installation:**
   - Developer ID G2 CA certificate
   - Distribution certificate
   - Private key (P12 format, password-protected)

2. **Keychain Setup:**
   ```bash
   KEYCHAIN_PATH=$RUNNER_TEMP/app-signing.keychain-db
   security create-keychain -p "$KEYCHAIN_PASSWORD" $KEYCHAIN_PATH
   security set-keychain-settings -lut 21600 $KEYCHAIN_PATH
   security unlock-keychain -p "$KEYCHAIN_PASSWORD" $KEYCHAIN_PATH
   ```

3. **Signing Command:**
   ```bash
   codesign --deep --force --verbose --timestamp \
     --options runtime \
     --sign "Developer ID Application: $APPLE_SIGN" \
     dist/release/yao-VERSION-unstable-darwin-amd64
   ```

4. **Notarization Submission:**
   ```bash
   xcrun notarytool submit yao-VERSION-unstable-darwin-amd64.zip \
     --apple-id "$APPLE_ID" \
     --team-id "$APPLE_TEAME_ID" \
     --password "$APPLE_APP_SPEC_PASS" \
     --output-format json
   ```

The notarization process ensures the binary passes Apple's automated security checks and can run without Gatekeeper warnings on macOS.

Sources: [.github/workflows/build-macos.yml:1-175](), [.github/workflows/build-macos.yml:120-168]()

### Docker Image Distribution

Yao provides two Docker images for different use cases:

```mermaid
graph TB
    subgraph "Production Image"
        ProdBase["alpine:latest"]
        ProdDownload["curl R2 CDN<br/>yao-VERSION-linux-ARCH"]
        ProdBinary["/usr/local/bin/yao"]
        ProdUser["User: yao<br/>Workdir: /data/app"]
        ProdExpose["EXPOSE 5099"]
        ProdCmd["CMD yao start"]
    end
    
    subgraph "Development Image"
        DevBase["ubuntu:24.04"]
        DevDownload["curl R2 CDN<br/>yao-VERSION-linux-ARCH"]
        DevBinary["/usr/local/bin/yao"]
        DevTools["curl, sudo, procps,<br/>net-tools"]
        DevUser["User: yao<br/>Workdir: /data/app"]
        DevExpose["EXPOSE 5099"]
        DevCmd["CMD tail -f /dev/null"]
    end
    
    ProdBase --> ProdDownload
    ProdDownload --> ProdBinary
    ProdBinary --> ProdUser
    ProdUser --> ProdExpose
    ProdExpose --> ProdCmd
    
    DevBase --> DevDownload
    DevDownload --> DevTools
    DevTools --> DevBinary
    DevBinary --> DevUser
    DevUser --> DevExpose
    DevExpose --> DevCmd
    
    CDN["R2 CDN<br/>pub-80136338e60643edbb55c6ca8a689cf8.r2.dev<br/>/archives/yao-VERSION-linux-ARCH"]
    
    CDN --> ProdDownload
    CDN --> DevDownload
```

**Image Characteristics:**

| Aspect | Production | Development |
|--------|-----------|-------------|
| Base Image | alpine:latest | ubuntu:24.04 |
| Size | Minimal (~50MB) | Larger (~200MB) |
| Tools | curl only | curl, sudo, procps, net-tools |
| Command | `yao start` | `tail -f /dev/null` (keep alive) |
| Use Case | Production deployment | Interactive debugging |

**Build Commands:**

```bash
# Production
docker build --platform linux/amd64 \
  --build-arg VERSION=1.0.0 --build-arg ARCH=amd64 \
  -t yaoapp/yao:1.0.0-amd64 .

# Development
docker build --platform linux/amd64 \
  --build-arg VERSION=1.0.0 --build-arg ARCH=amd64 \
  -t yaoapp/yao-dev:1.0.0-amd64 .
```

The images pull the pre-built binary from R2 CDN rather than building from source, ensuring consistent artifacts across distribution channels.

Sources: [docker/production/Dockerfile:1-32](), [docker/development/Dockerfile:1-31]()

### Artifact Distribution Flow

```mermaid
graph TB
    subgraph "Build Sources"
        LinuxBuild["Linux Build Workflow<br/>Docker Container"]
        MacOSBuild["macOS Build Workflow<br/>Native Runner + Sign"]
    end
    
    subgraph "Storage"
        R2["Cloudflare R2<br/>$R2_BUCKET/archives/<br/>yao-VERSION-*"]
        GitHubArtifacts["GitHub Actions<br/>Artifacts"]
    end
    
    subgraph "Distribution Channels"
        CDN["Public CDN<br/>pub-80136338e60643edbb55c6ca8a689cf8.r2.dev"]
        DockerProd["Docker Hub<br/>yaoapp/yao:VERSION"]
        DockerDev["Docker Hub<br/>yaoapp/yao-dev:VERSION"]
        DirectDownload["Direct Download<br/>GitHub Releases"]
    end
    
    LinuxBuild --> R2
    LinuxBuild --> GitHubArtifacts
    MacOSBuild --> GitHubArtifacts
    
    R2 --> CDN
    CDN --> DockerProd
    CDN --> DockerDev
    GitHubArtifacts --> DirectDownload
```

**R2 CDN Configuration:**

The Linux build workflow uses AWS CLI configured for Cloudflare R2:

```bash
aws configure set aws_access_key_id $CF_ACCESS_KEY_ID
aws configure set aws_secret_access_key $CF_SECRET_ACCESS_KEY
aws configure set default.region us-east-1
aws configure set default.s3.signature_version s3v4
aws configure set default.s3.endpoint_url https://$R2_ACCOUNT_ID.r2.cloudflarestorage.com
```

Upload command:

```bash
aws s3 cp /data/yao-VERSION-linux-ARCH \
  s3://$R2_BUCKET/archives/ \
  --endpoint-url https://$R2_ACCOUNT_ID.r2.cloudflarestorage.com
```

This makes binaries publicly accessible via the R2 CDN URL used in Dockerfiles.

Sources: [.github/workflows/build-linux.yml:22-48](), [docker/production/Dockerfile:20-23]()

---

# Page: Build Process and Asset Management

# Build Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-linux.yml](.github/workflows/build-linux.yml)
- [.github/workflows/build-macos.yml](.github/workflows/build-macos.yml)
- [.github/workflows/pr-test.yml](.github/workflows/pr-test.yml)
- [.github/workflows/unit-test.yml](.github/workflows/unit-test.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [docker/build/Dockerfile](docker/build/Dockerfile)
- [docker/build/build.sh](docker/build/build.sh)

</details>



This document explains the build process for the Yao Application Engine, including the available build targets, build workflow, and how to build the application for different platforms. For information about the CI/CD pipeline, see [CI/CD Pipeline](#7.2), and for information about release and deployment, see [Release and Deployment](#7.3).

## Overview

Yao uses a Makefile-based build system to handle various build tasks, from code formatting and testing to creating release artifacts for different platforms. The build process bundles several components together, including:

- Core Yao engine
- Frontend UI components (XGEN/DUI)
- Templates and static assets
- Initialization data

```mermaid
flowchart TD
    subgraph "Build Artifacts"
        Binaries["Binary Executables"]
        Assets["Embedded Assets"]
    end
    
    subgraph "Source Components"
        Core["Yao Engine Code"]
        UI["UI Components (XGEN)"]
        Init["Initialization Files"]
        SUILib["SUI Library Files"]
    end
    
    subgraph "Build Tools"
        Make["Make Targets"]
        GoBuild["Go Build"]
        GoBindata["go-bindata"]
        NodeBuild["Node.js Build"]
    end
    
    Core --> GoBuild
    UI --> NodeBuild
    NodeBuild --> Assets
    Init --> Assets
    SUILib --> Assets
    
    GoBindata --> Assets
    Assets --> GoBuild
    GoBuild --> Binaries
    
    Make --> GoBindata
    Make --> GoBuild
    Make --> NodeBuild
```

Sources: [Makefile:1-390]()

## Build Dependencies

Before building Yao, ensure you have the following dependencies installed:

- Go (Golang)
- Git
- Node.js and pnpm (for UI components)
- make

The build process also relies on several Go tools that can be installed using the `tools` target:

```bash
make tools
```

This installs:
- golint (for code linting)
- misspell (for spell checking)
- go-bindata (for embedding assets)

Sources: [Makefile:81-85]()

## Core Build Targets

The Makefile provides several primary build targets:

| Target | Description |
|--------|-------------|
| `test` | Run unit tests with coverage reporting |
| `fmt` | Format Go source files using gofmt |
| `pack` | Bundle assets using go-bindata |
| `artifacts-linux` | Build Linux binaries (amd64, arm64) |
| `artifacts-macos` | Build macOS binaries (amd64, arm64) |
| `release` | Build full release version |
| `clean` | Clean build artifacts and temporary files |

Sources: [Makefile:19-42](), [Makefile:110-111](), [Makefile:140-247](), [Makefile:273-332](), [Makefile:390-395]()

## Build Process Flow

The Yao build process follows these main steps:

```mermaid
flowchart TD
    Start["Start Build"] --> Clean["Clean Previous Builds"]
    Clean --> BuildUI["Build UI Components (XGEN)"]
    BuildUI --> PrepareAssets["Prepare Assets (init, UI, SUI)"]
    PrepareAssets --> PackAssets["Pack Assets with go-bindata"]
    PackAssets --> UpdateVersion["Update Version Information"]
    UpdateVersion --> Compile["Compile for Target Platform"]
    Compile --> Sign["Sign Binary (macOS only)"]
    Sign --> Finish["Build Complete"]
```

Sources: [Makefile:140-247](), [Makefile:273-332]()

### 1. Cleaning

The build process starts by cleaning previous build artifacts:

```bash
make clean
```

This removes temporary directories and previously built binaries.

Sources: [Makefile:390-395]()

### 2. Building UI Components

For builds that include the UI, the process clones and builds the XGEN/DUI UI components:

```mermaid
flowchart LR
    subgraph "XGEN Building"
        Clone["Clone XGEN Repository"] --> Install["Install Dependencies"]
        Install --> Configure["Configure Environment"]
        Configure --> Build["Build UI"]
    end
```

This step requires Node.js and pnpm to build the UI components.

Sources: [Makefile:278-289](), [Makefile:346-356]()

### 3. Asset Bundling

The build process uses go-bindata to bundle assets into the binary, including:

- UI components
- Initialization data
- SUI library files
- Templates and static assets

```mermaid
flowchart TD
    subgraph "Asset Bundling"
        CreateTmp["Create Temp Directory"] --> CopyUI["Copy UI Files"]
        CopyUI --> CopyInit["Copy Initialization Files"]
        CopyInit --> CopySUI["Copy SUI Library"]
        CopySUI --> RunBindata["Run go-bindata"]
        RunBindata --> CleanTmp["Clean Temporary Files"]
    end
```

The bundled assets are embedded directly into the Go binary, allowing Yao to be distributed as a single executable file.

Sources: [Makefile:114-138](), [Makefile:305-314]()

### 4. Version Management

The build process updates the version information in `share/const.go`:

- `VERSION`: Main version number (e.g., "0.10.4")
- `PRVERSION`: Build identifier, which includes the commit hash and build timestamp

During development, `PRVERSION` is set to "DEV", but during the build process, it's updated to include the Git commit hash and build timestamp.

Sources: [Makefile:7-8](), [Makefile:261-262](), [Makefile:317-318](), [share/const.go:3-7]()

### 5. Compilation

The final step is compiling the Go code into binary executables for the target platforms:

```mermaid
flowchart TD
    subgraph "Compilation Process"
        SetEnv["Set Environment Variables"] --> RunGoBuild["Run Go Build"]
        RunGoBuild --> CopyBinaries["Copy to dist/release"]
        CopyBinaries --> MarkExecutable["Mark as Executable"]
    end
```

For cross-compilation, the build process sets the appropriate environment variables:

| Target | Environment Variables |
|--------|----------------------|
| Linux amd64 | `CGO_ENABLED=1 CGO_LDFLAGS="-static" GOOS=linux GOARCH=amd64` |
| Linux arm64 | `CGO_ENABLED=1 CGO_LDFLAGS="-static" GOOS=linux GOARCH=arm64 CC=aarch64-linux-gnu-gcc` |
| macOS amd64 | `CGO_ENABLED=1 GOOS=darwin GOARCH=amd64` |
| macOS arm64 | `CGO_ENABLED=1 GOOS=darwin GOARCH=arm64` |

Sources: [Makefile:180-188](), [Makefile:235-243](), [Makefile:386-389]()

## Platform-Specific Builds

The build system provides specific targets for different platforms:

### Linux Builds

```bash
make artifacts-linux
```

This builds binaries for Linux amd64 and arm64 architectures. The resulting binaries are placed in `dist/release/` with names following the pattern `yao-VERSION-unstable-linux-ARCH`.

Sources: [Makefile:140-193]()

### macOS Builds

```bash
make artifacts-macos
```

This builds binaries for macOS amd64 and arm64 architectures. The resulting binaries are placed in `dist/release/` with names following the pattern `yao-VERSION-dev-darwin-ARCH`.

On macOS, the binaries can also be signed using the `APPLE_SIGN` environment variable:

```bash
APPLE_SIGN="Developer ID" make release
```

Sources: [Makefile:194-247](), [Makefile:325-328]()

## Release Builds

For official releases, the build system provides a dedicated target:

```bash
make release
```

This build target:
1. Cleans previous builds
2. Builds XGEN UI components
3. Prepares initialization data
4. Bundles all assets
5. Compiles a release binary
6. Signs the binary (on macOS)

Sources: [Makefile:273-332]()

## CI/CD Integration

The build system is designed to integrate with CI/CD pipelines. The specific CI/CD configuration is covered in [CI/CD Pipeline](#7.2).

The build targets produce artifacts that can be used in the CI/CD pipeline:

```mermaid
flowchart LR
    subgraph "CI/CD Pipeline"
        CITest["CI Tests"] --> CIBuild["CI Build"]
        CIBuild --> CIRelease["CI Release"]
    end
    
    subgraph "Build Targets"
        TestTarget["make test"]
        BuildTarget["make artifacts-linux/macos"]
        ReleaseTarget["make release"]
    end
    
    TestTarget --> CITest
    BuildTarget --> CIBuild
    ReleaseTarget --> CIRelease
```

Sources: [Makefile:19-42](), [Makefile:140-247](), [Makefile:273-332]()

## Troubleshooting

Common build issues and their solutions:

1. **Missing go-bindata**: If you encounter errors about missing go-bindata, run `make tools` to install it.

2. **UI Build Failures**: If the UI build fails, ensure you have Node.js and pnpm installed, and that the UI repositories are accessible.

3. **Cross-Compilation Issues**: For Linux arm64 builds, ensure you have the appropriate cross-compilation tools installed:
   ```bash
   sudo apt-get install gcc-aarch64-linux-gnu g++-aarch64-linux-gnu
   ```

4. **Version Issues**: If the version in the binary doesn't match expectations, check `share/const.go` for the current version settings.

Sources: [Makefile:81-85](), [Makefile:182]()

## Summary

The Yao build system provides a comprehensive set of targets for testing, formatting, building, and releasing the application. The Makefile-based approach ensures consistent builds across different environments and platforms, making it easier to maintain and deploy the Yao Application Engine.

For more information about deploying the built artifacts, see [Release and Deployment](#7.3).

---

# Page: CI/CD and Testing Pipeline

# CI/CD and Testing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-linux.yml](.github/workflows/build-linux.yml)
- [.github/workflows/build-macos.yml](.github/workflows/build-macos.yml)
- [.github/workflows/pr-test.yml](.github/workflows/pr-test.yml)
- [.github/workflows/unit-test.yml](.github/workflows/unit-test.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [docker/build/Dockerfile](docker/build/Dockerfile)
- [docker/build/build.sh](docker/build/build.sh)

</details>



## Purpose and Scope

This document describes the continuous integration and testing infrastructure for the Yao application framework. It covers the automated test execution workflows, test suite organization, service dependency provisioning, and test matrix strategies used to validate code changes across multiple database and runtime configurations.

For information about the build and packaging process, see [Build Process and Asset Management](#7.1). For release artifact distribution and Docker image creation, see [Release and Deployment](#7.3).

---

## Test Suite Organization

The test suite is organized into five distinct categories, each targeting specific subsystems with different dependency requirements and execution characteristics. These categories are defined as Makefile targets and can be executed independently during development or as part of the CI pipeline.

### Test Categories and Targets

| Make Target | Coverage Area | Exclusions | Timeout | Purpose |
|-------------|---------------|------------|---------|---------|
| `unit-test-core` | Core framework excluding AI | `agent/`, `aigc/`, `kb/` | Default | Tests data layer, SUI, user management, processes |
| `unit-test-ai` | AI agent framework | `agent/search/handlers/web`, E2E tests | 20m | Tests assistants, delegations, tool execution |
| `unit-test-kb` | Knowledge base integration | - | 20m | Tests Qdrant, Neo4j, embedding operations |
| `unit-test-robot-e2e` | Robot agent end-to-end | Only `TestE2E*` tests | 30m | Tests complete robot workflows with real LLMs |
| `benchmark` | Performance benchmarks | - | - | Measures execution speed and memory usage |
| `memory-leak` | Resource leak detection | Only `TestMemoryLeak*`, `TestIsolateDisposal*` | 5m | Detects goroutine and memory leaks |

**Sources:** [Makefile:13-173]()

### Test Folder Definitions

The test suite uses Go package filtering to define which tests run in each category:

```makefile
# Core tests (exclude AI-related: agent, aigc, openai, and KB)
TESTFOLDER_CORE := $(shell $(GO) list ./... | grep -vE 'examples|openai|aigc|neo|twilio|share*|agent|kb' | awk '!/\/tests\// || /openapi\/tests/')

# AI tests (agent, aigc) - exclude web search handlers and robot E2E
TESTFOLDER_AI := $(shell $(GO) list ./agent/... ./aigc/... | grep -v 'agent/search/handlers/web')

# KB tests (kb)
TESTFOLDER_KB := $(shell $(GO) list ./kb/...)

# Robot E2E tests - only TestE2E* functions
TESTFOLDER_ROBOT_E2E := $(shell $(GO) list ./agent/robot/api/...)
```

**Sources:** [Makefile:13-21]()

### Coverage Collection

All test targets generate code coverage reports using Go's built-in coverage tooling. The coverage data is aggregated across all test packages and written to `coverage.out`:

```makefile
echo "mode: count" > coverage.out
for d in $(TESTFOLDER); do \
    $(GO) test -covermode=count -coverprofile=profile.out -coverpkg=$$(echo $$d | sed "s/\/test$$//g") $$d > tmp.out; \
    if [ -f profile.out ]; then \
        cat profile.out | grep -v "mode:" >> coverage.out; \
        rm profile.out; \
    fi; \
done
```

The coverage report is then uploaded to Codecov for visualization and tracking over time.

**Sources:** [Makefile:28-50]()

---

## CI Workflow Architecture

The CI system uses GitHub Actions with two primary workflows: `unit-test.yml` (runs on main branch pushes) and `pr-test.yml` (runs on pull requests). Both workflows execute the same test suite but with different triggering mechanisms and commenting behavior.

### Workflow Trigger Flow

```mermaid
graph TB
    Push["Push to main branch"] --> UnitTest["unit-test.yml<br/>Direct Execution"]
    PR["Pull Request"] --> Receive["Receive PR Workflow<br/>Artifact Collection"]
    Receive --> PRTest["pr-test.yml<br/>Secure Execution"]
    
    UnitTest --> Jobs["Test Jobs"]
    PRTest --> Comment["PR Comments"] --> Jobs
    
    Jobs --> KBTest["kb-test<br/>Knowledge Base Tests"]
    Jobs --> AITest["ai-test<br/>Agent Framework Tests"]
    Jobs --> RobotE2E["robot-e2e-test<br/>E2E with Real LLMs"]
    Jobs --> PerfTest["perf-test<br/>Benchmark & Memory"]
    Jobs --> CoreTest["core-test<br/>Core Framework Tests"]
    
    KBTest --> Report["Codecov Report"]
    AITest --> Report
    RobotE2E --> Report
    PerfTest --> BenchOutput["Benchmark Output"]
    CoreTest --> Report
```

**Pull Request Workflow Security:** The PR workflow uses a two-stage approach to securely access secrets while testing untrusted code. The `Receive PR` workflow (triggered on `pull_request`) collects the PR number and SHA into an artifact, then `pr-test.yml` (triggered on `workflow_run`) downloads the artifact and checks out the PR code in an isolated environment with access to repository secrets.

**Sources:** [.github/workflows/unit-test.yml:1-10](), [.github/workflows/pr-test.yml:1-10]()

### Job Execution Strategy

Each workflow defines multiple jobs that run in parallel, with each job targeting a specific test category and configuration:

```mermaid
graph LR
    subgraph "kb-test Job"
        KB1["SQLite + Redis 6"]
        KB1 --> KBServices["Services:<br/>Qdrant, Neo4j<br/>FastEmbed, MongoDB"]
    end
    
    subgraph "ai-test Job"
        AI1["SQLite + Redis 6"]
        AI1 --> AIServices["Services:<br/>Qdrant, Neo4j<br/>FastEmbed, MCP<br/>MongoDB"]
    end
    
    subgraph "robot-e2e-test Job"
        E2E1["SQLite + Redis 6"]
        E2E1 --> E2EServices["Services:<br/>MCP, MongoDB"]
    end
    
    subgraph "perf-test Job"
        P1["MySQL 8.0 + Redis 6"]
        P2["SQLite + Redis 6"]
        P1 --> PerfServices["Services:<br/>MCP, MongoDB"]
        P2 --> PerfServices
    end
    
    subgraph "core-test Job"
        C1["MySQL 8.0 + Redis 4"]
        C2["MySQL 8.0 + Redis 5"]
        C3["MySQL 8.0 + Redis 6"]
        C4["SQLite + Redis 4"]
        C5["SQLite + Redis 5"]
        C6["SQLite + Redis 6"]
        C1 --> CoreServices["Services:<br/>Qdrant, Neo4j<br/>FastEmbed, MCP<br/>MySQL (connector)"]
        C2 --> CoreServices
        C3 --> CoreServices
        C4 --> CoreServices
        C5 --> CoreServices
        C6 --> CoreServices
    end
```

The `core-test` job implements a comprehensive matrix strategy to validate compatibility across different database and cache configurations:

**Sources:** [.github/workflows/unit-test.yml:173-895]()

---

## Test Execution Matrix

### Core Test Matrix

The most comprehensive testing occurs in the `core-test` job, which validates the core framework against multiple database and Redis versions:

| Database | Redis Versions | MongoDB Version | Total Combinations |
|----------|----------------|-----------------|-------------------|
| MySQL 8.0 | 4, 5, 6 | 6.0 | 3 |
| SQLite3 | 4, 5, 6 | 6.0 | 3 |
| **Total** | | | **6** |

```yaml
strategy:
  matrix:
    go: ["1.25"]
    db: [MySQL8.0, SQLite3]
    redis: [4, 5, 6]
    mongo: ["6.0"]
```

Each matrix combination provisions the specified database and Redis version, then executes the entire core test suite. This ensures compatibility across the most common deployment configurations.

**Sources:** [.github/workflows/unit-test.yml:713-718]()

### Specialized Test Jobs

**KB Tests:** Run once with SQLite, requiring vector database and graph database services:
- Database: SQLite3
- Redis: Version 6
- Special Services: Qdrant (vector store), Neo4j (graph database), FastEmbed (embedding service)

**AI Tests:** Run once with SQLite, requiring all AI-related services:
- Database: SQLite3
- Redis: Version 6
- Special Services: Qdrant, Neo4j, FastEmbed, MCP servers, MongoDB

**Robot E2E Tests:** Run once with SQLite, requiring MCP integration:
- Database: SQLite3
- Redis: Version 6
- Special Services: MCP Everything (tool server), MongoDB
- Timeout: 30 minutes (allows real LLM API calls)

**Performance Tests:** Run with both MySQL and SQLite:
- Databases: MySQL 8.0, SQLite3
- Redis: Version 6
- Executes: `make benchmark` and `make memory-leak`

**Sources:** [.github/workflows/unit-test.yml:177-680]()

---

## Service Dependencies

The CI environment provisions multiple external services using GitHub Actions service containers. These services run in Docker containers alongside the test runner and are accessible via `localhost`.

### Service Configuration Map

```mermaid
graph TB
    subgraph "Vector & Graph Storage"
        Qdrant["qdrant/qdrant:latest<br/>Ports: 6333 (HTTP), 6334 (gRPC)<br/>QDRANT_TEST_HOST=127.0.0.1<br/>QDRANT_TEST_PORT=6334"]
        Neo4j["neo4j:latest<br/>Port: 7687<br/>NEO4J_TEST_URL=neo4j://localhost:7687<br/>NEO4J_AUTH=neo4j/Yao2026Neo4j"]
    end
    
    subgraph "AI Services"
        FastEmbed["yaoapp/fastembed:latest-amd64<br/>Port: 6001→8000<br/>FASTEMBED_PASSWORD=Yao@2026"]
        MCP["yaoapp/mcp-everything:latest<br/>Ports: 3021, 3022"]
    end
    
    subgraph "Data Storage"
        MongoDB["mongo:6.0<br/>Port: 27017<br/>MONGO_TEST_USER=root<br/>MONGO_TEST_PASS=123456"]
        MySQL["MySQL 8.0 via setup-db action<br/>Port: 3308 (connector)<br/>MYSQL_TEST_HOST=127.0.0.1"]
        Redis["Redis via supercharge action<br/>Port: 6379<br/>Versions: 4, 5, or 6"]
    end
    
    Tests["Test Suite"] --> Qdrant
    Tests --> Neo4j
    Tests --> FastEmbed
    Tests --> MCP
    Tests --> MongoDB
    Tests --> MySQL
    Tests --> Redis
```

**Sources:** [.github/workflows/unit-test.yml:179-209](), [.github/workflows/unit-test.yml:329-342]()

### Service Container Definitions

**Qdrant Vector Database:**
```yaml
qdrant:
  image: qdrant/qdrant:latest
  ports:
    - 6333:6333  # HTTP API
    - 6334:6334  # gRPC
```
Used by: KB tests, AI tests, Core tests
Environment: `QDRANT_TEST_HOST=127.0.0.1`, `QDRANT_TEST_PORT=6334`

**Neo4j Graph Database:**
```yaml
neo4j:
  image: neo4j:latest
  ports:
    - "7687:7687"
  env:
    NEO4J_AUTH: neo4j/Yao2026Neo4j
```
Used by: KB tests, AI tests, Core tests
Environment: `NEO4J_TEST_URL=neo4j://localhost:7687`, `NEO4J_TEST_USER=neo4j`, `NEO4J_TEST_PASS=Yao2026Neo4j`

**FastEmbed Service:**
```yaml
fastembed:
  image: yaoapp/fastembed:latest-amd64
  env:
    FASTEMBED_PASSWORD: Yao@2026
  ports:
    - 6001:8000
```
Used by: KB tests, AI tests, Core tests
Provides: Text embedding generation for vector similarity search

**MCP Everything:**
```yaml
mcp-everything:
  image: yaoapp/mcp-everything:latest
  ports:
    - "3021:3021"
    - "3022:3022"
```
Used by: AI tests, Robot E2E tests, Performance tests, Core tests
Provides: Model Context Protocol server for agent tool execution

**MongoDB:**
```yaml
mongodb:
  image: mongo:6.0
  ports:
    - 27017:27017
  env:
    MONGO_INITDB_ROOT_USERNAME: root
    MONGO_INITDB_ROOT_PASSWORD: 123456
    MONGO_INITDB_DATABASE: test
```
Used by: All test jobs
Environment: `MONGO_TEST_HOST=127.0.0.1`, `MONGO_TEST_PORT=27017`, `MONGO_TEST_USER=root`, `MONGO_TEST_PASS=123456`

**Sources:** [.github/workflows/unit-test.yml:179-342]()

### Database Setup Action

For MySQL testing, the workflow uses a custom composite action `.github/actions/setup-db` that provisions MySQL containers with specific configuration:

```yaml
- name: Setup MySQL8.0 (connector)
  uses: ./.github/actions/setup-db
  with:
    kind: "MySQL8.0"
    db: "test"
    user: "test"
    password: "123456"
    port: "3308"
```

The primary database for unit tests uses a different port (default 3306) while a separate MySQL instance on port 3308 is used for connector tests.

**Sources:** [.github/workflows/unit-test.yml:834-842]()

---

## Test Environment Configuration

### Environment Variables

The CI workflows define extensive environment variables to configure test execution, including API keys, database connections, and service endpoints. These variables are set at the workflow level and inherited by all jobs:

**Core Configuration:**
```yaml
YAO_DEV: ${{ github.WORKSPACE }}
YAO_ENV: development
YAO_ROOT: ${{ github.WORKSPACE }}/../app
YAO_HOST: 0.0.0.0
YAO_PORT: 5099
YAO_SESSION: "memory"
YAO_LOG: "./logs/application.log"
YAO_LOG_MODE: "TEXT"
YAO_JWT_SECRET: "bLp@bi!oqo-2U+hoTRUG"
YAO_DB_AESKEY: "ZLX=T&f6refeCh-ro*r@"
```

**LLM Provider Configuration:**
- OpenAI: `OPENAI_API_KEY`, `TEST_MOAPI_SECRET`, `TEST_MOAPI_MIRROR`
- DeepSeek: `DEEPSEEK_API_KEY`, `DEEPSEEK_API_PROXY`, `DEEPSEEK_MODELS_R1`, `DEEPSEEK_MODELS_V3`, `DEEPSEEK_MODELS_V3_1`
- Claude: `CLAUDE_API_KEY`, `CLAUDE_PROXY`, `CLAUDE_API_HOST`, `CLAUDE_SONNET_4`, `CLAUDE_SONNET_4_THINKING`

**Search API Configuration:**
- `TAVILY_API_KEY`, `SERPAPI_API_KEY`, `SERPER_API_KEY`

**OAuth Provider Configuration:**
- Google: `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`
- Microsoft: `MICROSOFT_CLIENT_ID`, `MICROSOFT_CLIENT_SECRET`
- Apple: `APPLE_SERVICE_ID`, `APPLE_KEY_ID`, `APPLE_TEAM_ID`, `APPLE_PRIVATE_KEY_PATH`
- GitHub: `GITHUBUSER_CLIENT_ID`, `GITHUBUSER_CLIENT_SECRET`

**Messaging Services:**
- Mailgun: `MAILGUN_DOMAIN`, `MAILGUN_API_KEY`, `MAILGUN_FROM`
- SMTP: `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD`, `SMTP_FROM`
- Gmail: `RELIABLE_SMTP_HOST`, `RELIABLE_SMTP_PORT`, `RELIABLE_SMTP_USERNAME`, `RELIABLE_SMTP_PASSWORD`
- IMAP: `RELIABLE_IMAP_HOST`, `RELIABLE_IMAP_PORT`, `RELIABLE_IMAP_USERNAME`, `RELIABLE_IMAP_PASSWORD`
- Twilio: `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_FROM_PHONE`, `TWILIO_FROM_EMAIL`

**Sources:** [.github/workflows/unit-test.yml:11-172]()

### Repository Dependencies

The CI workflow checks out multiple repositories required for testing:

```mermaid
graph TD
    Workspace["GitHub Workspace"] --> Checkout
    
    Checkout --> Kun["yaoapp/kun<br/>Database abstraction"]
    Checkout --> Xun["yaoapp/xun<br/>Query builder"]
    Checkout --> Gou["yaoapp/gou<br/>Core framework"]
    Checkout --> V8Go["yaoapp/v8go<br/>V8 JavaScript engine"]
    Checkout --> DemoApp["yaoapp/yao-dev-app<br/>Test application"]
    Checkout --> Extension["yaoapp/yao-extensions-dev<br/>Extension framework"]
    Checkout --> StartupWebapp["yaoapp/yao-startup-webapp<br/>SUI test application"]
    Checkout --> YaoCode["Current PR/Branch<br/>Yao framework code"]
    
    V8Go --> Unzip["Unzip libv8*.zip<br/>Extract V8 binaries"]
    
    Kun --> Move["Move to ../kun"]
    Xun --> Move2["Move to ../xun"]
    Gou --> Move3["Move to ../gou"]
    V8Go --> Move4["Move to ../v8go"]
    DemoApp --> Move5["Move to ../app"]
    Extension --> Move6["Move to ../extension"]
    StartupWebapp --> Move7["Move to ../yao-startup-webapp"]
```

All dependency repositories are moved to parent directories (`../`) so they can be referenced via Go module replace directives during compilation.

**Sources:** [.github/workflows/unit-test.yml:213-267](), [.github/workflows/unit-test.yml:754-783]()

### System Packages

The core test job installs additional system packages required for media processing and document conversion:

```yaml
- name: Install FFmpeg 7.x
  run: |
    wget https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-linux64-gpl.tar.xz
    tar -xf ffmpeg-master-latest-linux64-gpl.tar.xz
    sudo cp ffmpeg-master-latest-linux64-gpl/bin/ffmpeg /usr/local/bin/
    sudo cp ffmpeg-master-latest-linux64-gpl/bin/ffprobe /usr/local/bin/

- name: Install pdftoppm, mutool, imagemagick
  run: |
    sudo apt update
    sudo apt install -y poppler-utils mupdf-tools imagemagick
```

These packages support:
- **FFmpeg:** Video and audio processing tests
- **pdftoppm:** PDF to image conversion
- **mutool:** PDF manipulation and extraction
- **ImageMagick:** Image processing and format conversion

**Sources:** [.github/workflows/unit-test.yml:799-819]()

---

## Test Execution Workflow

### Step-by-Step Execution

Each test job follows a standardized execution sequence:

```mermaid
graph TD
    Start["Job Start"] --> Checkout["Checkout Dependencies<br/>kun, xun, gou, v8go, app, extension"]
    Checkout --> Move["Move Dependencies<br/>to Parent Directory"]
    Move --> CheckoutCode["Checkout PR/Branch Code"]
    CheckoutCode --> SetupGo["Setup Go 1.25"]
    SetupGo --> StartRedis["Start Redis<br/>supercharge/redis-github-action"]
    StartRedis --> StartMongo["Start MongoDB<br/>supercharge/mongodb-github-action"]
    StartMongo --> SetupDB["Setup Database<br/>setup-db action"]
    SetupDB --> Tools["Install Go Tools<br/>make tools"]
    Tools --> SetupEnv["Configure Environment<br/>YAO_DB_DRIVER, YAO_DB_PRIMARY"]
    SetupEnv --> Prepare["Test Preparation<br/>make vet, fmt-check, misspell-check"]
    Prepare --> Inspect["Inspect Environment<br/>yao inspect"]
    Inspect --> Tests["Execute Tests<br/>make unit-test-*"]
    Tests --> Coverage["Upload Coverage<br/>codecov/codecov-action"]
```

**Sources:** [.github/workflows/unit-test.yml:719-895]()

### Database Configuration

The environment setup varies by database type:

**MySQL Configuration:**
```bash
echo "YAO_DB_DRIVER=mysql" >> $GITHUB_ENV
echo "YAO_DB_PRIMARY=$DB_USER:$PASSWORD@$DB_HOST" >> $GITHUB_ENV
```

**PostgreSQL Configuration:**
```bash
echo "YAO_DB_DRIVER=postgres" >> $GITHUB_ENV
echo "YAO_DB_PRIMARY=postgres://$DB_USER:$PASSWORD@$DB_HOST" >> $GITHUB_ENV
```

**SQLite Configuration:**
```bash
echo "YAO_DB_DRIVER=sqlite3" >> $GITHUB_ENV
echo "YAO_DB_PRIMARY=$YAO_ROOT/$DB_HOST" >> $GITHUB_ENV
mkdir -p ${{ github.WORKSPACE }}/../app/db
```

The `setup-db` action exports `DB_DRIVER`, `DB_HOST`, and `DB_USER` variables that are consumed by these configuration steps.

**Sources:** [.github/workflows/unit-test.yml:856-875]()

### Test Preparation

Before executing tests, the workflow runs code quality checks:

```yaml
- name: Test Prepare
  run: |
    make vet      # Go vet static analysis
    make fmt-check # Verify code formatting
    make misspell-check # Check for spelling errors
```

These checks ensure code quality standards are maintained before running the actual test suite.

**Sources:** [.github/workflows/unit-test.yml:876-880]()

### Environment Inspection

The workflow includes an inspection step to verify environment configuration:

```yaml
- name: Inspect
  run: |
    go run . run utils.env.Get MONGO_TEST_HOST
    go run . run utils.env.Get REDIS_TEST_HOST
    go run . inspect
```

The `yao inspect` command validates that all required services are accessible and properly configured before test execution begins.

**Sources:** [.github/workflows/unit-test.yml:882-886]()

---

## Coverage Reporting

### Codecov Integration

All test jobs upload coverage data to Codecov for aggregation and visualization:

```yaml
- name: Codecov Report
  uses: codecov/codecov-action@v4
  with:
    token: ${{ secrets.CODECOV_TOKEN }}
```

The coverage report combines data from multiple test runs to provide a comprehensive view of code coverage across the entire test suite. Codecov tracks coverage trends over time and can be configured to require minimum coverage thresholds for pull requests.

**Sources:** [.github/workflows/unit-test.yml:298-301](), [.github/workflows/unit-test.yml:891-894]()

### Coverage Output Format

The Makefile test targets generate coverage in Go's standard format:

```
mode: count
path/to/file.go:10.2,12.3 2 5
path/to/file.go:12.3,15.4 3 2
...
```

Each line indicates:
- File path
- Start line and column, end line and column
- Number of statements
- Execution count

This format allows Codecov to map coverage back to specific lines and functions in the codebase.

**Sources:** [Makefile:29](), [Makefile:55]()

---

## Pull Request Comments

The `pr-test.yml` workflow includes automated commenting on pull requests to provide real-time test status updates:

```yaml
- name: "Comment on PR"
  uses: actions/github-script@v7
  with:
    github-token: ${{ secrets.GITHUB_TOKEN }}
    script: |
      const { NR } = process.env
      var issue_number = NR;
      await github.rest.issues.createComment({
        owner: context.repo.owner,
        repo: context.repo.repo,
        issue_number: issue_number,
        body: '🤖 KB Tests (kb) running with SQLite...'
      });
```

Comments are posted at the start of each test job and again upon completion with success/failure status. This provides immediate feedback to developers without requiring them to navigate to the Actions tab.

**Sources:** [.github/workflows/pr-test.yml:238-250](), [.github/workflows/pr-test.yml:344-356]()

---

## Benchmark and Memory Leak Detection

### Benchmark Execution

The `benchmark` target runs performance benchmarks for agent and trace subsystems:

```makefile
benchmark:
	@for d in $$($(GO) list ./agent/... ./trace/...); do \
		if $(GO) test -list=Benchmark $$d 2>/dev/null | grep -q "^Benchmark"; then \
			$(GO) test -bench=. -benchmem -benchtime=100x -run='^$$' $$d || true; \
		fi; \
	done
```

Benchmarks run with:
- `-benchmem`: Reports memory allocation statistics
- `-benchtime=100x`: Runs each benchmark 100 times for stability
- `-run='^$$'`: Prevents regular tests from running

**Sources:** [Makefile:176-193]()

### Memory Leak Detection

The `memory-leak` target specifically executes memory and goroutine leak tests:

```makefile
memory-leak:
	@for d in $$($(GO) list ./agent/... ./trace/...); do \
		if $(GO) test -list='TestMemoryLeak|TestIsolateDisposal|TestGoroutineLeak' $$d 2>/dev/null | grep -qE "^Test(MemoryLeak|IsolateDisposal|GoroutineLeak)"; then \
			$(GO) test -run='TestMemoryLeak|TestIsolateDisposal|TestGoroutineLeak' -v -timeout=5m $$d || exit 1; \
		fi; \
	done
```

These tests verify:
- **TestMemoryLeak:** No unbounded memory growth
- **TestIsolateDisposal:** V8 isolates are properly disposed
- **TestGoroutineLeak:** No goroutine leaks after operations

The `perf-test` job in CI executes both benchmark and memory-leak targets to ensure performance regression detection and resource leak prevention.

**Sources:** [Makefile:196-214](), [.github/workflows/unit-test.yml:676-679]()

---

# Page: Release and Deployment

# Release and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-linux.yml](.github/workflows/build-linux.yml)
- [.github/workflows/build-macos.yml](.github/workflows/build-macos.yml)
- [.github/workflows/pr-test.yml](.github/workflows/pr-test.yml)
- [.github/workflows/release-macos.yml](.github/workflows/release-macos.yml)
- [.github/workflows/unit-test.yml](.github/workflows/unit-test.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [docker/build/Dockerfile](docker/build/Dockerfile)
- [docker/build/build.sh](docker/build/build.sh)
- [docker/development/Dockerfile](docker/development/Dockerfile)
- [docker/production/Dockerfile](docker/production/Dockerfile)

</details>



## Purpose and Scope

This document describes the release and deployment pipeline for Yao binaries and Docker images. It covers the automated workflows that build multi-platform binaries (Linux amd64/arm64, macOS amd64/arm64), apply platform-specific security measures (macOS code signing and notarization), distribute artifacts via Cloudflare R2 CDN, and generate production and development Docker images. For information about the build process and asset management, see [Build Process and Asset Management](#7.1). For CI/CD testing infrastructure, see [CI/CD and Testing Pipeline](#7.2).

---

## Release Workflows Overview

The release system uses GitHub Actions workflows with distinct pipelines for Linux and macOS platforms. Each platform has specific requirements: Linux uses Docker-based cross-compilation for architecture portability, while macOS requires Apple's security infrastructure for distribution.

```mermaid
graph TB
    subgraph "Release Triggers"
        ManualTrigger[workflow_dispatch<br/>Manual Trigger]
    end
    
    subgraph "Linux Release Pipeline"
        LinuxWorkflow[build-linux.yml<br/>GitHub Actions]
        BuildContainer[yaoapp/yao-build:1.0.0<br/>Docker Container]
        BuildScript[build.sh<br/>Clone & Build]
        MakeArtifactsLinux[make artifacts-linux<br/>Cross-compile]
        LinuxBinaries[yao-VERSION-linux-amd64<br/>yao-VERSION-linux-arm64]
    end
    
    subgraph "macOS Release Pipeline"
        MacOSWorkflow[build-macos.yml<br/>GitHub Actions]
        MacOSRunner[macos-latest<br/>Native Runner]
        MakeArtifactsMacOS[make artifacts-macos<br/>Native Build]
        CodeSign[codesign<br/>Developer ID Application]
        Notarize[xcrun notarytool<br/>Apple Notary Service]
        MacOSBinaries[yao-VERSION-unstable-darwin-amd64<br/>yao-VERSION-unstable-darwin-arm64]
    end
    
    subgraph "Distribution"
        R2Upload[aws s3 cp<br/>Upload to R2]
        R2CDN[Cloudflare R2 CDN<br/>pub-80136338e60643edbb55c6ca8a689cf8.r2.dev]
        Artifacts[GitHub Actions Artifacts<br/>yao-linux, yao-macos]
    end
    
    subgraph "Docker Images"
        ProdDockerfile[production/Dockerfile<br/>Alpine-based]
        DevDockerfile[development/Dockerfile<br/>Ubuntu-based]
        ProdImage[yaoapp/yao:VERSION-ARCH]
        DevImage[yaoapp/yao-dev:VERSION-ARCH]
    end
    
    ManualTrigger --> LinuxWorkflow
    ManualTrigger --> MacOSWorkflow
    
    LinuxWorkflow --> BuildContainer
    BuildContainer --> BuildScript
    BuildScript --> MakeArtifactsLinux
    MakeArtifactsLinux --> LinuxBinaries
    LinuxBinaries --> R2Upload
    LinuxBinaries --> Artifacts
    
    MacOSWorkflow --> MacOSRunner
    MacOSRunner --> MakeArtifactsMacOS
    MakeArtifactsMacOS --> CodeSign
    CodeSign --> Notarize
    Notarize --> MacOSBinaries
    MacOSBinaries --> Artifacts
    
    R2Upload --> R2CDN
    
    R2CDN --> ProdDockerfile
    R2CDN --> DevDockerfile
    ProdDockerfile --> ProdImage
    DevDockerfile --> DevImage
```

**Sources:** [.github/workflows/build-linux.yml:1-49](), [.github/workflows/build-macos.yml:1-175](), [docker/production/Dockerfile:1-32](), [docker/development/Dockerfile:1-31]()

---

## Linux Build Workflow

### Container-Based Build Environment

The Linux build process runs in a custom Docker container that provides cross-compilation toolchains for both amd64 and arm64 architectures. This approach ensures consistent builds regardless of the host GitHub Actions runner.

| Component | Value | Purpose |
|-----------|-------|---------|
| Container Image | `yaoapp/yao-build:1.0.0` | Ubuntu 24.04 with cross-compilation toolchains |
| Go Version | 1.25.0 | Compiled language runtime |
| Node.js Version | 18.x | Frontend build toolchain |
| Package Manager | pnpm | CUI v1.0 dependency management |
| Cross-Compilers | `gcc-13-aarch64-linux-gnu`, `g++-13-aarch64-linux-gnu` | ARM64 cross-compilation |
| Build Script | `/app/build.sh` | Orchestrates repository cloning and compilation |

The build container is defined in [docker/build/Dockerfile:1-55]() and includes all necessary cross-compilation toolchains, AWS CLI for R2 uploads, and Node.js tools for frontend builds.

**Sources:** [.github/workflows/build-linux.yml:10-14](), [docker/build/Dockerfile:1-55](), [docker/build/build.sh:1-25]()

### Build Execution Flow

```mermaid
graph LR
    Start[Workflow Triggered] --> ConfigR2[Configure R2<br/>aws configure]
    ConfigR2 --> BuildStep[Run build.sh]
    BuildStep --> Clone[Clone Dependencies<br/>kun xun gou v8go cui yao-init yao]
    Clone --> ExtractV8[Extract libv8<br/>Unzip libv8*.zip]
    ExtractV8 --> MakeTools[make tools<br/>go-bindata etc]
    MakeTools --> MakeArtifacts[make artifacts-linux<br/>Cross-compile]
    MakeArtifacts --> CopyDist[Copy to /data/]
    CopyDist --> UploadArtifact[Upload GitHub Artifact]
    CopyDist --> UploadR2[aws s3 cp to R2]
```

The [docker/build/build.sh:1-25]() script automates the entire process:
1. Clones all required repositories (kun, xun, gou, v8go, cui-v1.0, yao-init, yao)
2. Extracts V8 libraries from zip archives
3. Installs Go build tools using `make tools`
4. Invokes `make artifacts-linux` to perform cross-compilation
5. Copies resulting binaries to `/data/` for artifact upload

**Sources:** [docker/build/build.sh:1-25](), [.github/workflows/build-linux.yml:31-43]()

### Cross-Compilation Configuration

The `artifacts-linux` target in the Makefile performs sophisticated multi-architecture builds:

| Architecture | Compiler Configuration | Output Binary |
|--------------|----------------------|---------------|
| amd64 | `CGO_ENABLED=1 CGO_LDFLAGS="-static" GOOS=linux GOARCH=amd64` | `yao-VERSION-unstable-linux-amd64` |
| arm64 | `CGO_ENABLED=1 CGO_LDFLAGS="-static" LD_LIBRARY_PATH=/usr/lib/gcc-cross/aarch64-linux-gnu/13 GOOS=linux GOARCH=arm64 CC=aarch64-linux-gnu-gcc-13 CXX=aarch64-linux-gnu-g++-13` | `yao-VERSION-unstable-linux-arm64` |

The cross-compilation process at [Makefile:358-359]() uses:
- **Static linking** (`CGO_LDFLAGS="-static"`) to eliminate runtime dependencies
- **Custom library paths** for ARM64 to locate cross-compiler libraries
- **Explicit compiler selection** (`CC=aarch64-linux-gnu-gcc-13`) for ARM64 builds

**Sources:** [Makefile:315-369]()

### R2 CDN Upload

After successful compilation, artifacts are uploaded to Cloudflare R2 storage using the AWS S3-compatible API:

```mermaid
graph LR
    Artifacts[Artifacts in /data/] --> Upload[aws s3 cp Loop]
    Upload --> R2Bucket[s3://R2_BUCKET/archives/]
    R2Bucket --> CDN[pub-80136338e60643edbb55c6ca8a689cf8.r2.dev]
```

Configuration environment variables:
- `CF_ACCESS_KEY_ID`: Cloudflare R2 access key
- `CF_SECRET_ACCESS_KEY`: Cloudflare R2 secret key
- `R2_BUCKET`: Target bucket name
- `R2_ACCOUNT_ID`: Cloudflare account identifier

The upload loop at [.github/workflows/build-linux.yml:44-48]() iterates through all files in `/data/` and uploads them to the `archives/` prefix in the R2 bucket.

**Sources:** [.github/workflows/build-linux.yml:16-48]()

---

## macOS Build Workflow

### Build Environment Setup

The macOS build uses a native `macos-latest` runner to ensure proper compilation for both Intel (amd64) and Apple Silicon (arm64) architectures. Unlike Linux, macOS requires native compilation for each architecture.

```mermaid
graph TB
    Setup[Setup Node.js 18] --> InstallPnpm[Install pnpm]
    InstallPnpm --> Cache[Setup Go Build Cache]
    Cache --> CheckoutDeps[Checkout Dependencies<br/>kun xun gou v8go]
    CheckoutDeps --> CheckoutCUI[Checkout cui-v1.0]
    CheckoutCUI --> CheckoutInit[Checkout yao-init]
    CheckoutInit --> UnzipV8[Unzip libv8 Libraries]
    UnzipV8 --> MoveDeps[Move to Parent Directory]
    MoveDeps --> CheckoutYao[Checkout Yao Code]
    CheckoutYao --> SetupGo[Setup Go 1.25]
    SetupGo --> MakeTools[make tools]
    MakeTools --> GetVersion[Extract VERSION from share/const.go]
```

The workflow at [.github/workflows/build-macos.yml:19-112]() performs extensive setup to prepare the build environment with all dependencies.

**Sources:** [.github/workflows/build-macos.yml:1-113]()

### Compilation and Binary Generation

The `make artifacts-macos` target builds binaries for both macOS architectures:

| Architecture | Compiler Configuration | Output Binary |
|--------------|----------------------|---------------|
| amd64 | `CGO_ENABLED=1 GOOS=darwin GOARCH=amd64` | `yao-VERSION-dev-darwin-amd64` |
| arm64 | `CGO_ENABLED=1 GOOS=darwin GOARCH=arm64` | `yao-VERSION-dev-darwin-arm64` |

The Makefile target at [Makefile:371-413]() performs the following:
1. Builds CUI v1.0 frontend using `pnpm install && pnpm run build`
2. Clones yao-init repository
3. Uses `go-bindata` to embed all assets into `data/bindata.go`
4. Updates version constants in `share/const.go` with build metadata
5. Compiles for both darwin-amd64 and darwin-arm64

The workflow renames binaries from `-dev-` to `-unstable-` at [.github/workflows/build-macos.yml:117-118]() to maintain consistent naming conventions.

**Sources:** [Makefile:371-413](), [.github/workflows/build-macos.yml:114-118]()

### Code Signing Process

macOS binaries must be signed with an Apple Developer ID certificate to run on user machines without security warnings. The signing process involves several steps:

```mermaid
graph TB
    CreateCerts[Create certs/ Directory] --> DecodeCerts[Decode Base64 Certificates<br/>DeveloperIDG2CA.cer<br/>distribution.cer<br/>private_key.p12]
    DecodeCerts --> VerifyCerts[security verify-cert<br/>Verify Certificate Chain]
    VerifyCerts --> CreateKeychain[security create-keychain<br/>app-signing.keychain-db]
    CreateKeychain --> ImportCerts[security import<br/>Import Certificates & Private Key]
    ImportCerts --> SetKeychain[security list-keychain<br/>Register Keychain]
    SetKeychain --> SignARM64[codesign --deep --force<br/>Sign darwin-arm64]
    SetKeychain --> SignAMD64[codesign --deep --force --options runtime<br/>Sign darwin-amd64]
    SignARM64 --> VerifyARM64[codesign --verify<br/>Verify Signature]
    SignAMD64 --> VerifyAMD64[codesign --verify<br/>Verify Signature]
```

The signing workflow at [.github/workflows/build-macos.yml:120-158]() performs:

1. **Certificate Installation**: Decodes base64-encoded certificates from GitHub secrets (DeveloperIDG2CA.cer, distribution.cer, private_key.p12)
2. **Keychain Creation**: Creates temporary keychain `app-signing.keychain-db` to store certificates
3. **Import Process**: Imports CA certificate, distribution certificate, and private key with password
4. **Code Signing**: Signs both binaries with `Developer ID Application: $APPLE_SIGN` identity
   - ARM64: Standard deep signing
   - AMD64: Deep signing with `--options runtime` for notarization compatibility
5. **Verification**: Uses `codesign --verify --deep --strict --verbose=2` to confirm valid signatures

**Sources:** [.github/workflows/build-macos.yml:120-158]()

### Apple Notarization Service

After signing, binaries must be submitted to Apple's Notarization Service for malware scanning. This is required for distribution outside the Mac App Store.

```mermaid
graph LR
    SignedBinaries[Signed Binaries] --> ZipARM64[zip darwin-arm64.zip]
    SignedBinaries --> ZipAMD64[zip darwin-amd64.zip]
    ZipARM64 --> SubmitARM64[xcrun notarytool submit<br/>--apple-id --team-id --password]
    ZipAMD64 --> SubmitAMD64[xcrun notarytool submit<br/>--apple-id --team-id --password]
    SubmitARM64 --> WaitARM64[Apple Scans Binary]
    SubmitAMD64 --> WaitAMD64[Apple Scans Binary]
    WaitARM64 --> CleanupARM64[Remove .zip File]
    WaitAMD64 --> CleanupAMD64[Remove .zip File]
```

The notarization process at [.github/workflows/build-macos.yml:160-167]() uses `xcrun notarytool`:

1. **Compression**: Creates zip archives of signed binaries (required by notarytool)
2. **Submission**: Submits zips to Apple with credentials:
   - `--apple-id`: Developer Apple ID email
   - `--team-id`: Apple Developer Team ID
   - `--password`: App-specific password (not main Apple ID password)
3. **Output Format**: Uses `--output-format json` for machine-readable responses
4. **Cleanup**: Removes temporary zip files after submission

The notarization service typically takes 5-15 minutes to complete scanning. The workflow does not wait for completion; it only submits the request.

**Sources:** [.github/workflows/build-macos.yml:160-167]()

### Artifact Upload

Both Linux and macOS workflows upload their artifacts to GitHub Actions for download:

```bash
# Linux artifacts
uses: actions/upload-artifact@v4
with:
  name: yao-linux
  path: /data/*

# macOS artifacts
uses: actions/upload-artifact@v4
with:
  name: yao-macos
  path: dist/release/*
```

Artifacts remain available for 90 days by default and can be downloaded via the GitHub Actions UI or API.

**Sources:** [.github/workflows/build-linux.yml:37-42](), [.github/workflows/build-macos.yml:169-174]()

---

## Artifact Distribution

### R2 CDN Architecture

Cloudflare R2 provides S3-compatible object storage with free egress bandwidth, making it ideal for distributing Yao binaries globally. The CDN serves artifacts at a public URL without requiring authentication.

| Component | Value |
|-----------|-------|
| CDN URL | `https://pub-80136338e60643edbb55c6ca8a689cf8.r2.dev` |
| Storage Prefix | `/archives/` |
| Access Method | Public HTTP GET |
| Upload Method | AWS S3 API via `aws s3 cp` |

The R2 configuration at [.github/workflows/build-linux.yml:22-29]() sets up the AWS CLI to use R2's S3-compatible endpoint:

```bash
aws configure set aws_access_key_id $CF_ACCESS_KEY_ID
aws configure set aws_secret_access_key $CF_SECRET_ACCESS_KEY
aws configure set default.region us-east-1
aws configure set default.s3.signature_version s3v4
aws configure set default.s3.endpoint_url https://$R2_ACCOUNT_ID.r2.cloudflarestorage.com
```

**Sources:** [.github/workflows/build-linux.yml:16-48]()

### Artifact Naming Convention

Binaries follow a consistent naming pattern across platforms:

| Platform | Architecture | Pattern | Example |
|----------|-------------|---------|---------|
| Linux | amd64 | `yao-VERSION-linux-amd64` | `yao-1.0.0-linux-amd64` |
| Linux | arm64 | `yao-VERSION-linux-arm64` | `yao-1.0.0-linux-arm64` |
| macOS | amd64 | `yao-VERSION-unstable-darwin-amd64` | `yao-1.0.0-unstable-darwin-amd64` |
| macOS | arm64 | `yao-VERSION-unstable-darwin-arm64` | `yao-1.0.0-unstable-darwin-arm64` |

The version is extracted from [share/const.go]() using:
```bash
VERSION=$(cat share/const.go | grep 'const VERSION' | awk '{print $4}' | sed "s/\"//g")
```

The `-unstable` suffix distinguishes automated builds from official releases.

**Sources:** [Makefile:7](), [.github/workflows/build-macos.yml:110-112]()

---

## Docker Images

### Production Image (Alpine-based)

The production Docker image provides a minimal runtime environment for deploying Yao applications. It uses Alpine Linux as the base image to minimize image size and attack surface.

```mermaid
graph LR
    Dockerfile[production/Dockerfile] --> BaseImage[FROM alpine:latest]
    BaseImage --> InstallCurl[apk add curl]
    InstallCurl --> DownloadBinary[curl R2 CDN<br/>yao-VERSION-linux-ARCH]
    DownloadBinary --> SetPerms[chmod +x<br/>Create yao user/group]
    SetPerms --> CreateVolume[VOLUME /data/app<br/>WORKDIR /data/app]
    CreateVolume --> ExposePort[EXPOSE 5099]
    ExposePort --> CMD[CMD yao start]
```

**Dockerfile Structure** ([docker/production/Dockerfile:1-32]()):

| Directive | Value | Purpose |
|-----------|-------|---------|
| `FROM` | `alpine:latest` | Minimal base image (~5MB) |
| `ARG VERSION` | Build-time version parameter | Specifies binary version to download |
| `ARG ARCH` | Build-time architecture parameter | Specifies amd64 or arm64 |
| Download URL | `https://pub-80136338e60643edbb55c6ca8a689cf8.r2.dev/archives/yao-${VERSION}-linux-${ARCH}` | Fetches binary from R2 CDN |
| User | `yao:yao` | Non-root user for security |
| Volume | `/data/app` | Persistent application data |
| Expose | `5099` | Default Yao HTTP port |
| CMD | `/usr/local/bin/yao start` | Starts Yao server |

**Build Commands**:
```bash
# Build for amd64
docker build --platform linux/amd64 \
  --build-arg VERSION=1.0.0 \
  --build-arg ARCH=amd64 \
  -t yaoapp/yao:1.0.0-amd64 .

# Build for arm64
docker build --platform linux/arm64 \
  --build-arg VERSION=1.0.0 \
  --build-arg ARCH=arm64 \
  -t yaoapp/yao:1.0.0-arm64 .
```

**Sources:** [docker/production/Dockerfile:1-32]()

### Development Image (Ubuntu-based)

The development image provides a complete Linux environment with debugging tools for development and troubleshooting. Unlike the production image, it uses Ubuntu 24.04 as the base.

```mermaid
graph LR
    Dockerfile[development/Dockerfile] --> BaseImage[FROM ubuntu:24.04]
    BaseImage --> CreateUser[groupadd/useradd yao]
    CreateUser --> InstallPackages[apt-get install<br/>curl sudo procps net-tools]
    InstallPackages --> DownloadBinary[curl R2 CDN<br/>yao-VERSION-linux-ARCH]
    DownloadBinary --> SetPerms[chmod +x<br/>mkdir /data/app]
    SetPerms --> CreateVolume[VOLUME /data/app<br/>WORKDIR /data/app]
    CreateVolume --> ExposePort[EXPOSE 5099]
    ExposePort --> CMD[CMD tail -f /dev/null]
```

**Key Differences from Production Image** ([docker/development/Dockerfile:1-31]()):

| Feature | Production | Development |
|---------|-----------|-------------|
| Base Image | Alpine (~5MB) | Ubuntu 24.04 (~77MB) |
| Package Manager | `apk` | `apt-get` |
| Additional Tools | None | curl, sudo, procps, net-tools |
| Default Command | `yao start` | `tail -f /dev/null` (keeps container running) |
| Use Case | Production deployment | Development, debugging, manual testing |

The development image keeps the container running indefinitely (`tail -f /dev/null`) so developers can `docker exec` into it for interactive work.

**Build Commands**:
```bash
# Build for amd64
docker build --platform linux/amd64 \
  --build-arg VERSION=1.0.0 \
  --build-arg ARCH=amd64 \
  -t yaoapp/yao-dev:1.0.0-amd64 .

# Build for arm64
docker build --platform linux/arm64 \
  --build-arg VERSION=1.0.0 \
  --build-arg ARCH=arm64 \
  -t yaoapp/yao-dev:1.0.0-arm64 .
```

**Sources:** [docker/development/Dockerfile:1-31]()

### Multi-Architecture Image Support

Both production and development images support multi-architecture deployments using Docker's buildx platform specification:

```bash
# Build and test multi-architecture images
docker buildx create --use
docker buildx build --platform linux/amd64,linux/arm64 \
  --build-arg VERSION=1.0.0 \
  -t yaoapp/yao:1.0.0 \
  --push .
```

This creates manifest lists that automatically select the correct architecture when pulled on different systems.

**Sources:** [docker/production/Dockerfile:8-14](), [docker/development/Dockerfile:8-14]()

---

## Version Management

### Version Extraction

The version number is defined as a constant in [share/const.go]() and extracted during build:

```bash
VERSION=$(cat share/const.go | grep 'const VERSION' | awk '{print $4}' | sed "s/\"//g")
```

This ensures all artifacts use the same version string from the source code.

**Sources:** [Makefile:7](), [.github/workflows/build-macos.yml:110-112](), [docker/build/build.sh:22]()

### Build Metadata

The Makefile injects build metadata into binaries by modifying constants at [Makefile:352-354]() and [Makefile:400-402]():

```bash
# Replace PRVERSION with git commit and timestamp
sed -ie "s/const PRVERSION = \"DEV\"/const PRVERSION = \"${COMMIT}-${NOW}\"/g" share/const.go

# Replace PRCUI with CUI repository commit
CUI_COMMIT=$(cd ../cui-v1.0 && git log | head -n 1 | awk '{print substr($2, 0, 12)}')
sed -ie "s/const PRCUI = \"DEV\"/const PRCUI = \"$CUI_COMMIT-${NOW}\"/g" share/const.go
```

This embeds:
- `PRVERSION`: Git commit hash and build timestamp for Yao
- `PRCUI`: Git commit hash and build timestamp for CUI v1.0

The metadata can be viewed with `yao version`.

**Sources:** [Makefile:8-9](), [Makefile:352-354](), [Makefile:400-402]()

---

## Release Workflow Summary

The complete release process integrates multiple workflows and tools:

```mermaid
graph TB
    Developer[Developer Triggers<br/>workflow_dispatch] --> LinuxBuild[Linux Build Workflow]
    Developer --> MacOSBuild[macOS Build Workflow]
    
    LinuxBuild --> BuildContainer[Docker Build Container<br/>yaoapp/yao-build:1.0.0]
    BuildContainer --> LinuxArtifacts[Linux Binaries<br/>amd64 + arm64]
    LinuxArtifacts --> R2Upload[Upload to R2 CDN]
    LinuxArtifacts --> GitHubArtifacts[GitHub Actions Artifacts]
    
    MacOSBuild --> NativeBuild[Native macOS Build<br/>macos-latest]
    NativeBuild --> SignBinaries[Code Sign<br/>Developer ID Application]
    SignBinaries --> Notarize[Submit to Apple<br/>Notary Service]
    Notarize --> MacOSArtifacts[macOS Binaries<br/>amd64 + arm64]
    MacOSArtifacts --> GitHubArtifacts
    
    R2Upload --> R2CDN[Cloudflare R2<br/>pub-*.r2.dev]
    
    R2CDN --> ProdDocker[Build Production Docker<br/>Alpine + Binary]
    R2CDN --> DevDocker[Build Development Docker<br/>Ubuntu + Binary]
    
    ProdDocker --> DockerHub[Docker Hub<br/>yaoapp/yao:VERSION-ARCH]
    DevDocker --> DockerHub2[Docker Hub<br/>yaoapp/yao-dev:VERSION-ARCH]
```

The entire process from trigger to Docker image availability takes approximately:
- **Linux**: 15-20 minutes (build + upload)
- **macOS**: 30-40 minutes (build + sign + notarize submission)
- **Docker Images**: 5-10 minutes (download + build)

**Sources:** [.github/workflows/build-linux.yml:1-49](), [.github/workflows/build-macos.yml:1-175](), [docker/production/Dockerfile:1-32](), [docker/development/Dockerfile:1-31]()