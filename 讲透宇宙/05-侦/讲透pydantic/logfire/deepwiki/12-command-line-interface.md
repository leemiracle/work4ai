<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire · page 12 Command Line Interface · fetched 2026-11-25 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/advanced/gateway/embeddings.md](docs/reference/advanced/gateway/embeddings.md)
- [docs/reference/advanced/gateway/index.md](docs/reference/advanced/gateway/index.md)
- [docs/reference/advanced/gateway/integrations/index.md](docs/reference/advanced/gateway/integrations/index.md)
- [docs/reference/cli.md](docs/reference/cli.md)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_configure.py](tests/test_configure.py)
- [tests/test_console_exporter.py](tests/test_console_exporter.py)
- [tests/test_json_args.py](tests/test_json_args.py)
- [tests/test_logfire.py](tests/test_logfire.py)
- [tests/test_pydantic_plugin.py](tests/test_pydantic_plugin.py)

</details>



The Logfire Command Line Interface (CLI) provides command-line tools for authentication, project management, inspection, and execution tasks. The CLI serves as a development and operational interface to the Logfire platform, complementing the programmatic API for tasks that are better suited to command-line interaction.

For information about the core Logfire API used within applications, see [Configuration System](#4). For configuration options that can be set via environment variables or files, see [Configuration System](#4).

## CLI Architecture

The Logfire CLI follows a modular architecture with a simple entry point that delegates to the internal implementation:

```mermaid
graph TD
    EntryPoint["logfire.cli.main()"] --> Internal["logfire._internal.cli.main()"]
    Internal --> Auth["Authentication Commands"]
    Internal --> Projects["Project Management"]
    Internal --> Inspect["Inspection Tools"]
    Internal --> Exec["Execution Commands"]
    
    Auth --> AuthFlow["Authentication Flow"]
    Projects --> ProjMgmt["Project Operations"]
    Inspect --> DataInspect["Data Inspection"]
    Exec --> ExecFlow["Command Execution"]
    
    AuthFlow --> Config["Configuration System"]
    ProjMgmt --> Config
    DataInspect --> Config
    ExecFlow --> Config
```

The CLI entry point is defined in [logfire/cli.py:1-3]() which imports the main function from the internal CLI module. This separation allows the public API to remain stable while the internal implementation can evolve.

**Sources:** [logfire/cli.py:1-4]()

## CLI Integration with Logfire System

The CLI integrates with several core Logfire components to provide comprehensive tooling:

```mermaid
graph TB
    subgraph "CLI Layer"
        CLI["CLI Commands"]
        AuthCmd["Auth Commands"]
        ProjCmd["Project Commands"]
        InspectCmd["Inspect Commands"]
        RunCmd["Run Command"]
        GatewayCmd["Gateway Commands"]
    end
    
    subgraph "Logfire Core"
        Config["Configuration System"]
        Main["Logfire Main Class"]
        Export["Export Systems"]
        AutoTrace["Auto-Tracing System"]
    end
    
    subgraph "External Services"
        Platform["Logfire Platform"]
        OTLP["OTLP Endpoints"]
        AIGateway["Logfire AI Gateway"]
    end
    
    CLI --> AuthCmd
    CLI --> ProjCmd
    CLI --> InspectCmd
    CLI --> RunCmd
    CLI --> GatewayCmd
    
    AuthCmd --> Config
    ProjCmd --> Config
    InspectCmd --> Main
    RunCmd --> AutoTrace
    GatewayCmd --> AIGateway
    
    Config --> Platform
    Main --> Export
    Export --> OTLP
    
    AuthCmd --> Platform
    ProjCmd --> Platform
    AIGateway --> Platform
```

The CLI commands interact with the configuration system to manage authentication tokens, project settings, and other operational parameters. Inspection commands leverage the core Logfire functionality to analyze and display telemetry data. The `run` command integrates with the auto-instrumentation system, and `gateway` commands interact with the Logfire AI Gateway.

**Sources:** [logfire/_internal/cli.py:35-51](), [logfire/_internal/cli/run.py:52-59](), [logfire/_internal/cli/gateway.py:37-38]()

## Command Categories

The Logfire CLI provides several categories of commands:

| Category | Purpose | Integration Point |
|----------|---------|-------------------|
| Authentication | Manage authentication with Logfire platform | Configuration system, platform API |
| Project Management | Create, configure, and manage Logfire projects | Configuration system, platform API |
| Run Command | Execute applications with automatic instrumentation | Auto-tracing, instrumentation system |
| Gateway and AI Tooling | Interact with the Logfire AI Gateway and related AI tools | Logfire AI Gateway, provider integrations |

## Authentication Commands

The `logfire auth`, `logfire whoami`, and `logfire auth logout` commands manage user authentication with the Logfire platform. The `auth` command initiates a device authentication flow, prompting the user to log in via a web browser and storing credentials locally. The `whoami` command displays information about the currently authenticated user and project, while `auth logout` removes stored credentials.

For details, see [Authentication Commands](#12.1).

```mermaid
flowchart TD
    AuthCmd["logfire auth"] --> DeviceAuthFlow["Device Authentication Flow"]
    DeviceAuthFlow --> BrowserLogin["Browser Login"]
    BrowserLogin --> TokenStorage["Store Credentials (logfire.toml)"]
    TokenStorage --> ConfigSystem["Logfire Configuration"]

    WhoamiCmd["logfire whoami"] --> ReadCredentials["Read Stored Credentials"]
    ReadCredentials --> APIInfo["Query Logfire API /v1/info"]
    APIInfo --> DisplayInfo["Display Project URL/Name"]

    LogoutCmd["logfire auth logout"] --> ClearCredentials["Remove Stored Credentials"]
    ClearCredentials --> ConfigSystem
```

The authentication process involves interacting with the Logfire platform to obtain and validate tokens, which are then stored in a configuration file (e.g., `~/.logfire/credentials.toml`). The `whoami` command uses these stored credentials to fetch project details from the Logfire API [tests/test_cli.py:101-104]().

**Sources:** [docs/reference/cli.md:13-45](), [tests/test_cli.py:99-184](), [logfire/_internal/cli.py:48]()

## Project Management

The `logfire projects` subcommands allow users to manage their Logfire projects. This includes `logfire projects list` to view available projects, `logfire projects use <project-name>` to select a project for the current directory, `logfire projects new <project-name>` to create a new project, and `logfire projects status` to check the telemetry status of a project. These commands interact with the Logfire platform to retrieve and update project information.

For details, see [Project Management](#12.2).

```mermaid
graph TD
    ProjectsCmd["logfire projects"] --> ListCmd["list"]
    ProjectsCmd --> UseCmd["use <project-name>"]
    ProjectsCmd --> NewCmd["new <project-name>"]
    ProjectsCmd --> StatusCmd["status"]

    ListCmd --> PlatformAPI["Logfire Platform API (List Projects)"]
    UseCmd --> LocalConfig["Update Local Configuration"]
    NewCmd --> PlatformAPI
    StatusCmd --> PlatformAPI
    StatusCmd --> ReadToken["Requires Read Token"]
```

The `projects list` command fetches a list of projects from the Logfire API [docs/reference/cli.md:147-151](). `projects use` updates local configuration to associate the current directory with a specific project [docs/reference/cli.md:165-178](). `projects new` creates a new project on the platform [docs/reference/cli.md:179-182](). `projects status` queries the platform for telemetry data related to the project, requiring a read token [docs/reference/cli.md:189-214]().

**Sources:** [docs/reference/cli.md:143-214]()

## Run Command and Auto-Instrumentation

The `logfire run` command executes a Python application with automatic instrumentation enabled. It can detect recommended OpenTelemetry instrumentation packages for the project and apply them. This command simplifies the process of instrumenting applications by handling the setup of Logfire and OpenTelemetry providers, allowing users to focus on their application logic. The `logfire inspect` command helps identify missing instrumentation packages.

For details, see [Run Command and Auto-Instrumentation](#12.3).

```mermaid
graph TD
    RunCmd["logfire run <script> [args...]"] --> SetupInstrumentation["Setup Auto-Instrumentation"]
    SetupInstrumentation --> DiscoverPackages["Discover Recommended Packages"]
    DiscoverPackages --> ApplyInstrumentation["Apply OpenTelemetry Instrumentation"]
    ApplyInstrumentation --> ExecuteApp["Execute Python Application"]

    InspectCmd["logfire inspect"] --> AnalyzeProject["Analyze Project Dependencies"]
    AnalyzeProject --> RecommendPackages["Recommend Missing Instrumentation"]
    RecommendPackages --> DisplayRecommendations["Display Recommendations"]
```

The `logfire run` command uses functions like `collect_instrumentation_context` and `instrument_packages` [logfire/_internal/cli/run.py:54-58]() to set up the environment before executing the target script. The `logfire inspect` command identifies potential instrumentation gaps [docs/reference/cli.md:111-124]().

**Sources:** [docs/reference/cli.md:111-124](), [logfire/_internal/cli/run.py:52-59]()

## Gateway and AI Tooling Commands

The `logfire gateway` subcommands provide an interface to the Logfire AI Gateway. This includes `logfire gateway serve` to run a local OAuth proxy for the gateway, and `logfire gateway launch <tool>` to launch supported AI coding tools with short-lived credentials. The CLI also includes `logfire prompt` and `logfire ai_tools` commands for interacting with prompt management and AI tooling features. These commands facilitate the use of Logfire's AI observability features, including embeddings and integrations with various AI providers.

For details, see [Gateway and AI Tooling Commands](#12.4).

```mermaid
graph TD
    GatewayCmd["logfire gateway"] --> ServeCmd["serve"]
    GatewayCmd --> LaunchCmd["launch <tool>"]

    ServeCmd --> LocalProxy["Run Local OAuth Proxy"]
    LocalProxy --> AIGateway["Logfire AI Gateway"]

    LaunchCmd --> ShortLivedCreds["Generate Short-Lived Credentials"]
    LaunchCmd --> LaunchTool["Launch AI Tool (e.g., Claude)"]
    LaunchTool --> AIGateway

    PromptCmd["logfire prompt"] --> PromptManagement["Interact with Prompt Management"]
    AIToolsCmd["logfire ai_tools"] --> AIToolingFeatures["Access AI Tooling Features"]
```

The `logfire gateway` commands require optional dependencies [docs/reference/cli.md:74-92](). `logfire gateway serve` starts a local proxy [docs/reference/cli.md:103-106](), while `logfire gateway launch` integrates with specific AI tools [docs/reference/cli.md:96-99](). The AI Gateway itself routes LLM calls, provides key management, cost controls, and observability [docs/reference/advanced/gateway/index.md:6-20](). It also supports embeddings [docs/reference/advanced/gateway/embeddings.md:6-9]().

**Sources:** [docs/reference/cli.md:70-110](), [docs/reference/advanced/gateway/index.md:6-20](), [docs/reference/advanced/gateway/embeddings.md:6-9](), [logfire/_internal/cli/ai_tools.py](), [logfire/_internal/cli/gateway.py](), [logfire/_internal/cli/gateway_auth.py]()

## CLI Entry Point

The CLI main entry point provides the foundation for all command-line operations:

```mermaid
graph LR
    Entry["logfire.cli.main"] --> Internal["logfire._internal.cli.main"]
    Internal --> Parser["Command Parser"]
    Parser --> Dispatch["Command Dispatch"]
    Dispatch --> Handlers["Command Handlers"]
    
    Handlers --> AuthHandlers["Auth Handlers"]
    Handlers --> ProjectHandlers["Project Handlers"]
    Handlers --> InspectHandlers["Inspect Handlers"]
    Handlers --> ExecHandlers["Execution Handlers"]
    Handlers --> GatewayHandlers["Gateway Handlers"]
```

The entry point at [logfire/cli.py:1]() provides a clean public interface while delegating implementation to the internal CLI module, following Logfire's pattern of separating public and internal APIs.

**Sources:** [logfire/cli.py:1-4]()

---

