# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [ci/helm-chart/Chart.yaml](ci/helm-chart/Chart.yaml)
- [ci/helm-chart/values.yaml](ci/helm-chart/values.yaml)
- [docs/FAQ.md](docs/FAQ.md)
- [docs/README.md](docs/README.md)
- [docs/collaboration.md](docs/collaboration.md)
- [docs/guide.md](docs/guide.md)
- [docs/helm.md](docs/helm.md)
- [docs/ipad.md](docs/ipad.md)
- [docs/manifest.json](docs/manifest.json)
- [docs/requirements.md](docs/requirements.md)
- [docs/triage.md](docs/triage.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/node/settings.ts](src/node/settings.ts)
- [test/unit/node/settings.test.ts](test/unit/node/settings.test.ts)

</details>



This document provides a high-level introduction to code-server, its architecture, and major system components. For detailed information about specific subsystems, refer to the Architecture section and its child pages.

## What is code-server

code-server is a Node.js application that enables running Visual Studio Code in a web browser on any machine. It wraps Microsoft's VS Code and makes it accessible via HTTP/HTTPS, allowing developers to code from any device with a browser.

**Key characteristics:**

| Aspect | Description |
|--------|-------------|
| **Base** | VS Code (integrated as Git submodule with patches) |
| **Runtime** | Node.js 24 |
| **Entry Point** | `out/node/entry.js` |
| **License** | MIT |
| **Distribution** | npm package, standalone binaries, system packages (deb/rpm), Docker images, Helm charts |

The primary value proposition is enabling consistent development environments across devices, utilizing cloud computing resources, and preserving battery life on portable devices by offloading intensive tasks to servers.

**Sources:** [package.json:1-152](), [package.json:106-107](), [docs/README.md:1-82]()

## Core Architecture

code-server follows a three-layer architecture that separates concerns between application logic, VS Code integration, and build/release processes.

### High-Level System Layers

```mermaid
graph TB
    subgraph "Layer 1: Application"
        entry["src/node/entry.ts<br/>Application Entry Point"]
        cli["src/node/cli.ts<br/>CLI Argument Parser"]
        http["src/node/http.ts<br/>HTTP Server & Routes"]
        auth["src/node/routes/login.ts<br/>Authentication"]
        proxy["src/node/proxy.ts<br/>Port Forwarding"]
    end
    
    subgraph "Layer 2: VS Code Integration"
        vscode["lib/vscode<br/>VS Code Submodule"]
        patches["patches/*.diff<br/>Quilt Patch Files"]
    end
    
    subgraph "Layer 3: Build & Release"
        buildScripts["ci/build/*.sh<br/>Build Scripts"]
        artifacts["release/ release-standalone/<br/>release-packages/"]
        cicd[".github/workflows/<br/>GitHub Actions"]
    end
    
    Browser["Web Browser"] -->|HTTP/WS| http
    entry --> cli
    entry --> http
    http --> auth
    http --> proxy
    
    patches -.->|applied to| vscode
    
    buildScripts -->|produces| artifacts
    cicd -->|orchestrates| buildScripts
```

**Layer 1** handles all runtime application logic including HTTP serving, authentication, configuration management, and proxying.

**Layer 2** integrates VS Code as a Git submodule located at `lib/vscode` with custom patches applied using `quilt` to enable server-side operation.

**Layer 3** manages the build pipeline and artifact generation for multiple distribution channels.

**Sources:** [package.json:11-36](), [package.json:37-37](), [package.json:94-94]()

## Key Runtime Components

The following diagram maps natural language concepts to actual code entities in the codebase:

### Runtime Component Architecture

```mermaid
graph TB
    subgraph "Process Initialization"
        mainEntry["out/node/entry.js<br/>Binary Entry Point"]
        cliParser["src/node/cli.ts<br/>Args Parser"]
    end
    
    subgraph "HTTP Layer - src/node/http.ts"
        expressApp["express.Application<br/>Main HTTP Server"]
        authMW["handlePasswordValidation()<br/>Password Auth Middleware"]
        rateLimiter["RateLimiter<br/>limiter package"]
        cookieParser["cookie-parser<br/>Session Handling"]
    end
    
    subgraph "Route Handlers - src/node/routes/"
        loginRoute["login.ts<br/>Login Page & Auth"]
        healthRoute["health.ts<br/>Health Endpoint"]
        proxyRoute["../proxy.ts<br/>Port Forwarding"]
    end
    
    subgraph "VS Code Server Interface"
        workbench["VS Code Workbench"]
        extensions["Extension Host"]
    end
    
    subgraph "Supporting Services"
        settingsProv["settings.ts::SettingsProvider<br/>Persistent Storage"]
        i18n["i18n.ts<br/>Internationalization"]
    end
    
    mainEntry --> cliParser
    cliParser --> expressApp
    
    expressApp --> authMW
    authMW --> rateLimiter
    authMW --> cookieParser
    
    expressApp --> loginRoute
    expressApp --> healthRoute
    expressApp --> proxyRoute
    
    mainEntry --> settingsProv
    mainEntry --> i18n
```

**Sources:** [package.json:37-37](), [package.json:69-89](), [package.json:93-95]()

### Component Descriptions

| Component | File Path | Purpose |
|-----------|-----------|---------|
| **entry.js** | `out/node/entry.js` | Main process entry point, orchestrates initialization. |
| **cli.ts** | `src/node/cli.ts` | Parses CLI arguments and loads configuration. |
| **http.ts** | `src/node/http.ts` | Creates Express application, registers middleware and routes. |
| **proxy.ts** | `src/node/proxy.ts` | Implements port forwarding via `/proxy/` and `/absproxy/` endpoints. |
| **settings.ts** | `src/node/settings.ts` | Manages persistent settings storage in JSON files. |

**Sources:** [package.json:37-37](), [package.json:94-94](), [docs/FAQ.md:23-25](), [docs/FAQ.md:63-87]()

## Configuration and Authentication

code-server implements a hierarchical configuration system with three sources in order of precedence:

```mermaid
graph LR
    CLI["CLI Flags<br/>--bind-addr, --auth, etc."] 
    ConfigFile["config.yaml<br/>~/.config/code-server/"]
    EnvVars["Environment Variables<br/>PASSWORD, CODE_SERVER_APP_NAME"]
    
    CLI -->|Priority 1| Merged["Final Configuration"]
    ConfigFile -->|Priority 2| Merged
    EnvVars -->|Priority 3| Merged
    
    Merged --> AuthType{auth type}
    AuthType -->|password| PasswordAuth["Password Authentication"]
    AuthType -->|none| NoAuth["No Authentication"]
    
    PasswordAuth --> RateLimit["RateLimiter<br/>2/min + 12/hour"]
```

### Authentication Modes

| Mode | Description | Rate Limiting |
|------|-------------|---------------|
| `password` | Password-based authentication using hashed passwords (argon2). | 2 attempts/minute + 12 attempts/hour |
| `none` | No authentication required (use with caution). | N/A |

**Sources:** [package.json:70-70](), [docs/FAQ.md:63-84](), [docs/guide.md:41-49]()

## VS Code Integration Strategy

Rather than maintaining a full fork, code-server integrates VS Code as a Git submodule with modifications managed as quilt patches. This approach enables tracking upstream VS Code releases while maintaining custom logic for:
- Custom authentication replacing VS Code's built-in auth.
- Sub-path hosting for reverse proxies.
- Built-in port forwarding proxy via `src/node/proxy.ts`.
- Custom extension marketplaces (Open-VSX by default).

**Sources:** [package.json:14-14](), [docs/FAQ.md:106-127](), [docs/collaboration.md:22-25]()

## Distribution and Deployment

### Distribution Formats

| Format | Target Audience | Installation Method |
|--------|----------------|---------------------|
| **npm package** | Developers with Node.js | `npm install -g code-server` |
| **Docker images** | Container deployments | `docker run -it -p 8080:8080 codercom/code-server` |
| **Helm chart** | Kubernetes deployments | `helm upgrade --install code-server ci/helm-chart` |

**Sources:** [package.json:16-35](), [docs/README.md:29-52](), [docs/helm.md:12-16]()

### Helm Chart Configuration

The Helm chart located at `ci/helm-chart/` provides a production-ready deployment for Kubernetes.

| Parameter | Default | Description |
|-----------|---------|-------------|
| `image.repository` | `codercom/code-server` | Container image repository. |
| `image.tag` | `4.135.0` | code-server version. |
| `service.port` | `8080` | Port for the code-server service. |
| `persistence.enabled` | `true` | Enable persistent volume for user data. |

**Sources:** [ci/helm-chart/values.yaml:7-10](), [ci/helm-chart/values.yaml:48-50](), [ci/helm-chart/values.yaml:131-132](), [ci/helm-chart/Chart.yaml:23-23]()

## Build and Testing

### Build Pipeline
The build process is orchestrated via npm scripts that call specialized shell scripts:
- `npm run build`: Builds code-server components.
- `npm run build:vscode`: Builds the integrated VS Code submodule.
- `npm run release`: Packages the application for release.

**Sources:** [package.json:11-17]()

### Testing Infrastructure
- **Unit tests**: Jest-based tests for Node.js logic.
- **E2E tests**: Playwright-based tests for browser interaction.
- **Integration tests**: Validates component interactions.

**Sources:** [package.json:18-23](), [package.json:108-151]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/emitter.ts](src/common/emitter.ts)
- [src/common/util.ts](src/common/util.ts)
- [src/node/app.ts](src/node/app.ts)
- [src/node/cli.ts](src/node/cli.ts)
- [src/node/constants.ts](src/node/constants.ts)
- [src/node/entry.ts](src/node/entry.ts)
- [src/node/http.ts](src/node/http.ts)
- [src/node/wrapper.ts](src/node/wrapper.ts)
- [test/unit/common/util.test.ts](test/unit/common/util.test.ts)
- [test/unit/node/app.test.ts](test/unit/node/app.test.ts)
- [test/unit/node/constants.test.ts](test/unit/node/constants.test.ts)
- [test/unit/node/http.test.ts](test/unit/node/http.test.ts)

</details>



## Purpose and Scope

This document describes the overall architecture of code-server, focusing on the three-layer design (application, VS Code integration, build/release) and how the major components interact at runtime. For details on specific subsystems, see:
- Application startup and initialization: [Application Entry Point and Initialization](#2.1)
- HTTP routing and middleware: [HTTP Server and Request Routing](#2.2)
- VS Code patch management: [VS Code Integration and Patching](#2.3)
- Port forwarding system: [Proxy System](#2.4)
- Security mechanisms: [Authentication and Security](#2.5)
- User interface and pages: [User Interface Pages](#2.6)

## Three-Layer Architecture

code-server is organized into three architectural layers that handle different concerns:

**High-Level Component Interaction**
```mermaid
graph TB
    subgraph "1. Application Layer"
        Entry["entry.ts<br/>Process orchestration"]
        CLI["cli.ts<br/>Configuration management"]
        HTTP["http.ts<br/>Express server"]
        App["app.ts<br/>Server Lifecycle"]
    end
    
    subgraph "2. VS Code Integration Layer"
        VSCodeModule["VSCodeModule<br/>lib/vscode/out/server-main.js"]
        Constants["constants.ts<br/>VS Code Paths"]
        Patches["patches/*.diff<br/>Quilt patches"]
    end
    
    subgraph "3. Build & Release Layer"
        BuildScripts["ci/build/*.sh<br/>Compilation scripts"]
        ReleaseArtifacts["Release outputs<br/>npm, standalone, deb, rpm"]
        CI["GitHub Actions<br/>.github/workflows"]
    end
    
    Entry --> CLI
    Entry --> App
    App --> HTTP
    App --> VSCodeModule
    Constants -.defines.-> VSCodeModule
    Patches -.modifies.-> VSCodeModule
    BuildScripts --> ReleaseArtifacts
    CI --> BuildScripts
```

**Sources:** [src/node/entry.ts:7-61](), [src/node/cli.ts:147-231](), [src/node/app.ts:76-106](), [src/node/constants.ts:21-30](), [package.json:1-36]()

| Layer | Purpose | Key Components | Output |
|-------|---------|----------------|--------|
| **Application** | Process management, HTTP serving, routing | `entry.ts`, `cli.ts`, `app.ts`, `http.ts` | Running Node.js process |
| **VS Code Integration** | Wrapping VS Code server with patches | `lib/vscode`, `constants.ts`, patch files | Modified VS Code instance |
| **Build & Release** | Packaging and distribution | Build scripts, CI workflows | Distribution artifacts |

The application layer runs at runtime and handles all user-facing functionality. The VS Code integration layer provides the core editing experience by serving the patched VS Code source. The build & release layer is only active during development and deployment.

**Sources:** [src/node/entry.ts:7-61](), [src/node/app.ts:76-106](), [src/node/constants.ts:21-30]()

## Application Layer Components

### Entry Point and Process Flow

The application starts at the `entry()` function in `src/node/entry.ts`, which determines whether to spawn a child process, handle CLI operations, or start the web server. It uses a `wrapper` to manage process lifecycles.

**Process Spawning Logic**
```mermaid
graph TD
    [entry] --> IsChild{"isChild(wrapper)"}
    IsChild -->|Yes| [runCodeServer]
    IsChild -->|No| [parseArgs]
    [parseArgs] --> [readConfigFile]
    [readConfigFile] --> [setDefaults]
    [setDefaults] --> CheckHelp{"args.help?"}
    CheckHelp -->|Yes| [ShowHelp]
    CheckHelp -->|No| CheckCLI{"shouldSpawnCliProcess"}
    CheckCLI -->|Yes| [runCodeCli]
    CheckCLI -->|No| [wrapper.start]
    [wrapper.start] -->|Spawns Child| [entry]
```

**Sources:** [src/node/entry.ts:7-61](), [src/node/wrapper.ts:222-245]()

The `wrapper` module (specifically `ParentProcess` and `ChildProcess`) handles parent-child process communication, allowing graceful restarts and signal handling. The child process runs the actual HTTP server via `runCodeServer()`.

**Sources:** [src/node/entry.ts:14-20](), [src/node/wrapper.ts:154-214](), [src/node/wrapper.ts:222-245]()

### Configuration System

Configuration follows a precedence model managed by `cli.ts`. The `UserProvidedArgs` interface defines the schema for user input.

**Configuration Precedence**
```mermaid
graph LR
    [CLI_Flags] -->|Priority 1| [Merged_Config]
    [Config_File] -->|Priority 2| [Merged_Config]
    [Env_Vars] -->|Priority 3| [Merged_Config]
    [Merged_Config] --> [setDefaults]
    [setDefaults] --> [DefaultedArgs]
```

**Sources:** [src/node/cli.ts:69-104](), [src/node/cli.ts:147-231](), [src/node/entry.ts:22-24]()

### HTTP Server Architecture

The Express application and underlying HTTP/HTTPS server are initialized in `src/node/app.ts`.

**Server Initialization Sequence**
```mermaid
sequenceDiagram
    participant E as entry.ts
    participant A as app.ts
    participant H as http.ts
    E->>A: createApp(args)
    A->>A: express()
    alt cert provided
        A->>A: httpolyglot.createServer()
    else no cert
        A->>A: http.createServer()
    end
    A->>A: listen(server, args)
    A->>H: disposer(server)
    A-->>E: App Object (router, server, dispose)
```

**Sources:** [src/node/app.ts:76-106](), [src/node/app.ts:38-71](), [src/node/http.ts:1-22]()

## VS Code Integration Layer

### Constants and Paths

code-server relies on specific directory structures to locate the VS Code submodule. These are defined in `src/node/constants.ts`.

- `rootPath`: The root of the code-server repository [src/node/constants.ts:21]().
- `vsRootPath`: The path to the VS Code submodule (`lib/vscode`) [src/node/constants.ts:22]().
- `codeVersion`: Extracted from `lib/vscode/package.json` [src/node/constants.ts:28]().

### Request Handling

Requests are routed through Express. The `http.ts` utility provides core functions for authentication and template replacement, which bridge the gap between code-server's UI and VS Code's workbench.

- `replaceTemplates`: Replaces placeholders like `{{BASE}}` and `{{CS_STATIC_BASE}}` in HTML [src/node/http.ts:61-76]().
- `authenticated`: Validates requests against the configured `AuthType` [src/node/http.ts:117-139]().

**Sources:** [src/node/http.ts:61-76](), [src/node/http.ts:117-139](), [src/node/constants.ts:21-30]()

## Proxy System Architecture

code-server includes a proxy system to allow users to access web services running on the remote machine through the code-server URL. This is managed via the `ensureProxyEnabled` middleware.

- **Path-based proxy**: Accessible via `/proxy/<port>/` or `/absproxy/<port>/`.
- **Domain-based proxy**: Uses subdomains to route to specific ports.

The proxy system checks the `disable-proxy` flag in `DefaultedArgs` before allowing traffic [src/node/http.ts:81-95]().

**Sources:** [src/node/http.ts:81-95](), [src/node/cli.ts:202-205]()

## Authentication and Security Layer

Security is enforced through a combination of cookie validation and origin checks.

- `isCookieValid`: Checks the session cookie against the hashed password [src/node/http.ts:126-133]().
- `getCookieDomain`: Determines the scope of the authentication cookie to support subdomains [src/node/http.ts:207-220]().
- `generateCertificate`: Automatically creates self-signed certificates if none are provided [src/node/cli.ts:162-163]().

**Sources:** [src/node/http.ts:117-139](), [src/node/http.ts:207-220](), [src/node/cli.ts:159-163]()

---

# Page: Application Entry Point and Initialization

# Application Entry Point and Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/emitter.ts](src/common/emitter.ts)
- [src/node/cli.ts](src/node/cli.ts)
- [src/node/entry.ts](src/node/entry.ts)
- [src/node/http.ts](src/node/http.ts)
- [src/node/main.ts](src/node/main.ts)
- [src/node/routes/vscode.ts](src/node/routes/vscode.ts)
- [src/node/wrapper.ts](src/node/wrapper.ts)
- [test/unit/node/cli.test.ts](test/unit/node/cli.test.ts)
- [test/unit/node/http.test.ts](test/unit/node/http.test.ts)

</details>



This document covers the application startup flow, from the initial entry point through CLI argument parsing, configuration loading, and the final process spawning decisions. The initialization system determines the execution mode (parent/child process, CLI vs server, existing instance vs new) and orchestrates the appropriate subsystems.

For information about the HTTP server that is started after initialization, see page 2.2. For details about configuration options and settings, see page 3.1.

## Entry Point Overview

The application entry point is defined in `entry()` in [src/node/entry.ts:7-61](). The main executable is specified in `package.json` as `out/node/entry.js`, which is the compiled output of `entry.ts`. The `entry()` function is the first code to execute when code-server starts and is responsible for orchestrating the entire initialization sequence.

**Entry Point Flow Diagram**

```mermaid
graph TB
    subgraph "Process Entry"
        [Start] --> [entry]
        [entry] --> [isChild]
    end
    
    subgraph "Child Process Path"
        [isChild] -->|"true"| [handshake]
        [handshake] --> [preventExit]
        [preventExit] --> [runCodeServer]
    end
    
    subgraph "Parent Process Path"
        [isChild] -->|"false"| [parseCLI]
        [parseCLI] --> [readConfigFile]
        [readConfigFile] --> [setDefaults]
        [setDefaults] --> [ModeDetect]
    end
    
    subgraph "Mode Detection"
        [ModeDetect] --> [helpCheck]
        [ModeDetect] --> [versionCheck]
        [ModeDetect] --> [shouldSpawnCliProcess]
        [ModeDetect] --> [shouldOpenInExistingInstance]
        
        [helpCheck] -->|"true"| [PrintHelp]
        [versionCheck] -->|"true"| [PrintVer]
        [shouldSpawnCliProcess] -->|"true"| [runCodeCli]
        [shouldOpenInExistingInstance] -->|"socketPath"| [openInExistingInstance]
        [shouldOpenInExistingInstance] -->|"undefined"| [wrapperStart]
    end

    style [entry] stroke-width:2px
    style [isChild] stroke-width:2px
    style [runCodeServer] stroke-width:2px
    style [runCodeCli] stroke-width:2px
```

Sources: [src/node/entry.ts:7-61](), [src/node/wrapper.ts:5](), [src/node/main.ts:19-26](), [src/node/main.ts:52-76]()

The entry function implements several key responsibilities:
1. Detect if running as a child process spawned by the wrapper [src/node/entry.ts:14-20]()
2. Parse CLI arguments and load configuration files [src/node/entry.ts:22-24]()
3. Determine the appropriate execution mode [src/node/entry.ts:26-58]()
4. Delegate to the correct subsystem for execution [src/node/entry.ts:60]()

## Child vs Parent Process Detection

The first decision in the initialization flow is determining whether the current process is a child process spawned by the wrapper or the parent process. This check is performed using `isChild(wrapper)` from [src/node/wrapper.ts:5]().

**Child Process Flow**

When running as a child process:
1. **`wrapper.handshake()`** - Receives configuration from parent via IPC [src/node/wrapper.ts:178-196]()
2. **`wrapper.preventExit()`** - Prevents premature exit by overriding `process.exit` [src/node/wrapper.ts:130-134]()
3. **`runCodeServer(args)`** - Starts the HTTP server directly [src/node/entry.ts:17]()
4. **`wrapper.onDispose()`** - Registers cleanup handler to dispose the server [src/node/entry.ts:18]()

This path skips CLI parsing and configuration loading since the parent process already completed these steps and passed the `args` via handshake.

**Parent Process Flow**

When running as the parent process, the full initialization sequence executes:
1. Parse command-line arguments via `parse()` [src/node/entry.ts:22]()
2. Load configuration file via `readConfigFile()` [src/node/entry.ts:23]()
3. Apply defaults via `setDefaults()` [src/node/entry.ts:24]()
4. Detect execution mode (Help, Version, CLI, or Server) [src/node/entry.ts:26-58]()
5. Either spawn child process via `wrapper.start(args)` or run directly [src/node/entry.ts:60]()

Sources: [src/node/entry.ts:14-20](), [src/node/entry.ts:22-61](), [src/node/wrapper.ts:154-214]()

## CLI Argument Parsing

The `parse()` function transforms raw command-line arguments into a typed `UserProvidedArgs` object [src/node/cli.ts:353-489](). The parser handles both long-form (`--option`) and short-form (`-o`) flags.

**CLI Argument Parsing Flow**

```mermaid
flowchart TD
    [parse] --> [LoopArgv]
    [LoopArgv] --> [IsFlag]
    
    [IsFlag] -->|"No"| [AddPositional]
    [IsFlag] -->|"Yes"| [ExtractKeyVal]
    
    [ExtractKeyVal] --> [ValidKey]
    [ValidKey] -->|"No"| [ThrowUnknown]
    [ValidKey] -->|"Yes"| [SecurityCheck]
    
    [SecurityCheck] --> [PassCheck]
    [PassCheck] -->|"Yes"| [ConfigFileContext]
    [ConfigFileContext] -->|"No"| [ThrowSecurity]
    [ConfigFileContext] -->|"Yes"| [TypeCheck]
    [PassCheck] -->|"No"| [TypeCheck]
    
    [TypeCheck] --> [BooleanType]
    [TypeCheck] --> [StringType]
    [TypeCheck] --> [NumberType]
    [TypeCheck] --> [OptStrType]
    
    [BooleanType] --> [SetTrue]
    [StringType] --> [ParseStr]
    [NumberType] --> [ParseNum]
    [OptStrType] --> [ParseOpt]
    
    [SetTrue] --> [Continue]
    [ParseStr] --> [Continue]
    [ParseNum] --> [Continue]
    [ParseOpt] --> [Continue]
    [AddPositional] --> [Continue]
    
    [Continue] --> [LoopArgv]
    [LoopArgv] --> [ReturnArgs]
```

Sources: [src/node/cli.ts:353-489]()

### Security Constraints

Three sensitive options cannot be set via command-line arguments and must be provided through configuration files or environment variables:

| Option | Enforcement | Environment Variable |
|--------|-------------|---------------------|
| `password` | [src/node/cli.ts:399-401]() | `PASSWORD` |
| `hashed-password` | [src/node/cli.ts:403-405]() | `HASHED_PASSWORD` |
| `github-auth` | [src/node/cli.ts:407-409]() | `GITHUB_TOKEN` |

This prevents credentials from appearing in process listings (e.g., `ps aux`), where they could be exposed to other users.

### Options Schema

The complete options schema is defined in [src/node/cli.ts:145-318]() using the `Options` type. Key categories include:

| Category | Example Options | Description |
|----------|----------------|-------------|
| Authentication | `auth`, `password`, `hashed-password`, `cert`, `cert-key` | Auth type and credentials [src/node/cli.ts:148-168]() |
| Network | `bind-addr`, `host`, `port`, `socket` | Network binding configuration [src/node/cli.ts:225-251]() |
| VS Code | `user-data-dir`, `extensions-dir`, `install-extension` | VS Code-specific paths and extensions [src/node/cli.ts:38-43]() |
| Proxy | `proxy-domain`, `disable-proxy`, `abs-proxy-base-path` | Port forwarding configuration [src/node/cli.ts:202-205]() |
| UI | `app-name`, `welcome-text`, `locale`, `i18n` | User interface customization [src/node/cli.ts:215-222]() |

Sources: [src/node/cli.ts:145-318](), [src/node/cli.ts:69-102]()

## Configuration Loading

The configuration system merges three sources: CLI arguments, configuration file, and environment variables. The `readConfigFile()` and `setDefaults()` functions orchestrate this.

**Configuration Merge and Defaults Flow**

```mermaid
flowchart TD
    subgraph "Sources"
        [CLIArgs]
        [ConfigYAML]
        [EnvVars]
    end
    
    subgraph "readConfigFile"
        [ReadStart] --> [ConfigExists]
        [ConfigExists] -->|"No"| [generatePassword]
        [generatePassword] --> [WriteDefault]
        [WriteDefault] --> [LoadYAML]
        [ConfigExists] -->|"Yes"| [LoadYAML]
        [LoadYAML] --> [parseConfigFile]
    end
    
    subgraph "setDefaults"
        [SetStart] --> [MergeArgs]
        [MergeArgs] --> [ApplyPathDefaults]
        [ApplyPathDefaults] --> [ApplyLogConfig]
        [ApplyLogConfig] --> [ApplyAuthDefaults]
        [ApplyAuthDefaults] --> [bindAddrFromAllSources]
        [bindAddrFromAllSources] --> [CheckCert]
        [CheckCert] --> [OutputDefaultedArgs]
    end
    
    [CLIArgs] --> [SetStart]
    [parseConfigFile] --> [SetStart]
    [EnvVars] --> [SetStart]
```

Sources: [src/node/entry.ts:22-24](), [src/node/cli.ts:709-734](), [src/node/cli.ts:531-675]()

### Configuration File Auto-Generation

The `readConfigFile()` function automatically creates a default configuration file on first run [src/node/cli.ts:709-734](). The default configuration is defined by `defaultConfigFile()` in [src/node/cli.ts:692-698]().

**Configuration Path Resolution**

The configuration file path is determined by:
1. CLI argument: `--config <path>` [src/node/cli.ts:230-232]()
2. Environment variable: `CODE_SERVER_CONFIG` [src/node/util.ts:52]()
3. Default: `paths.config/config.yaml` [src/node/cli.ts:688]()

The `paths.config` value is platform-specific, resolved by `getEnvPaths()` in [src/node/util.ts:59-87]():

| Platform | Config Path |
|----------|-------------|
| Darwin | `~/Library/Application Support/code-server` |
| Linux | `~/.config/code-server` |
| Windows | `%APPDATA%/code-server` |

Sources: [src/node/cli.ts:709-734](), [src/node/util.ts:52-87]()

### Configuration Precedence

The configuration merge follows this precedence order (highest to lowest):
1. **CLI Arguments** - Explicit flags
2. **Configuration File** - YAML file
3. **Environment Variables** - Process environment
4. **Defaults** - Hardcoded fallback values

The merge is performed by `Object.assign({}, configArgs, cliArgs)` in [src/node/cli.ts:532]().

## Execution Mode Detection

After configuration loading, the entry function evaluates several conditions to determine the execution mode [src/node/entry.ts:26-61]().

### Help and Version Modes

**Help Mode** (`args.help === true`)
- Prints usage information via `optionDescriptions()` [src/node/cli.ts:320-347]().
- Exits immediately [src/node/entry.ts:37]().

**Version Mode** (`args.version === true`)
- Prints version information via `getVersionString()` or `getVersionJsonString()` [src/node/constants.ts:34-48]().
- Exits immediately [src/node/entry.ts:46]().

### VS Code CLI Mode

The `shouldSpawnCliProcess()` function checks if the user provided VS Code-specific CLI arguments (e.g., `--install-extension`, `--list-extensions`) [src/node/main.ts:19-26](). When detected, `runCodeCli(args)` executes the VS Code CLI by dynamically importing `server-main.js` from the VS Code submodule [src/node/main.ts:52-76]().

### Existing Instance Detection

The `shouldOpenInExistingInstance()` function determines if the command should open files in an existing code-server instance rather than starting a new server [src/node/cli.ts:832-879](). It uses `EditorSessionManagerClient` to communicate with existing instances via IPC sockets [src/node/vscodeSocket.ts]().

Sources: [src/node/entry.ts:54-58](), [src/node/cli.ts:832-879]()

### New Server Mode

If no other execution mode applies, the entry function calls `wrapper.start(args)` [src/node/entry.ts:60](). The wrapper (defined in [src/node/wrapper.ts]()) is responsible for:
1. Spawning a child process using `child_process.spawn` [src/node/wrapper.ts:257-285]().
2. Monitoring the child process and respawning on crash or relaunch request [src/node/wrapper.ts:303-318]().
3. Handling graceful shutdown signals (SIGINT, SIGTERM) [src/node/wrapper.ts:112-114]().

## Authentication and Security Setup

The initialization system configures authentication based on the resolved arguments.

**Authentication Logic**
- **Auth Type**: Defaults to `AuthType.Password` if not specified [test/unit/node/cli.test.ts:32]().
- **Password Resolution**: Checks environment variables `PASSWORD` and `HASHED_PASSWORD`, then falls back to the config file [src/node/cli.ts:570-618]().
- **Credential Protection**: Sensitive environment variables are deleted after processing to prevent leaking to child processes [src/node/cli.ts:615-618]().
- **Certificate Generation**: If `cert: true` is set but no path provided, `generateCertificate()` creates a self-signed certificate [src/node/util.ts:89-132]().

### Password Method Detection

The system supports multiple password methods with automatic detection via `getPasswordMethod()` [src/node/util.ts:189-201]():

| Method | Detection Logic | Verification |
|--------|----------------|--------------|
| `Argon2` | Contains `$argon2` | `argon2.verify` |
| `Sha256` | Starts with hash but no argon prefix | Legacy SHA256 comparison |
| `PlainText` | No hash detected | Direct comparison |

Sources: [src/node/util.ts:189-201](), [src/node/util.ts:150-155](), [src/node/util.ts:172-175]()

## Path Resolution

The initialization system resolves file paths based on platform-specific conventions using `getEnvPaths()` [src/node/util.ts:59-87]().

| Variable | Default Resolution |
|----------|-------------------|
| `user-data-dir` | `paths.data` [src/node/cli.ts:519]() |
| `extensions-dir` | `user-data-dir/extensions` [src/node/cli.ts:522]() |
| `session-socket` | `user-data-dir/code-server-ipc.sock` [src/node/cli.ts:525]() |

Sources: [src/node/cli.ts:518-529](), [src/node/util.ts:59-87]()

---

# Page: HTTP Server and Request Routing

# HTTP Server and Request Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/util.ts](src/common/util.ts)
- [src/node/app.ts](src/node/app.ts)
- [src/node/cli.ts](src/node/cli.ts)
- [src/node/constants.ts](src/node/constants.ts)
- [src/node/entry.ts](src/node/entry.ts)
- [src/node/http.ts](src/node/http.ts)
- [src/node/routes/errors.ts](src/node/routes/errors.ts)
- [src/node/routes/health.ts](src/node/routes/health.ts)
- [src/node/routes/index.ts](src/node/routes/index.ts)
- [src/node/routes/update.ts](src/node/routes/update.ts)
- [src/node/wsRouter.ts](src/node/wsRouter.ts)
- [test/unit/common/util.test.ts](test/unit/common/util.test.ts)
- [test/unit/node/app.test.ts](test/unit/node/app.test.ts)
- [test/unit/node/constants.test.ts](test/unit/node/constants.test.ts)
- [test/unit/node/http.test.ts](test/unit/node/http.test.ts)
- [test/unit/node/routes/errors.test.ts](test/unit/node/routes/errors.test.ts)

</details>



This document covers the HTTP server architecture and routing system in code-server, including route registration, middleware configuration, request processing, and WebSocket handling. The system is built on Express.js and provides routing for VS Code integration, proxy functionality, authentication, and static assets.

For information about server initialization and CLI handling, see [Application Entry Point and Initialization](2.1). For authentication mechanisms, see [Authentication and Security](2.5). For VS Code-specific integration details, see [VS Code Integration and Patching](2.3).

## Server Architecture Overview

The HTTP server uses a dual-router architecture with separate handling for HTTP and WebSocket requests through the `App` class that contains both `router` (Express router) and `wsRouter` (WebSocket router).

```mermaid
graph TB
    subgraph "HTTP_Server_Entity_Space"
        App["App (src/node/app.ts)"]
        App --> ExpressRouter["app.router (Express)"]
        App --> WSRouter["app.wsRouter (Express/WebsocketRouter)"]
    end
    
    subgraph "Route_Registration_Space"
        Register["register() (src/node/routes/index.ts)"]
        VSCodeRoutes["vscode.router (src/node/routes/vscode.ts)"]
        PathProxy["pathProxy.proxy() (src/node/routes/pathProxy.ts)"]
        DomainProxy["domainProxy.router (src/node/routes/domainProxy.ts)"]
        LoginRoutes["login.router (src/node/routes/login.ts)"]
    end
    
    subgraph "Core_Services"
        Heart["Heart (src/node/heart.ts)"]
        Settings["SettingsProvider (src/node/settings.ts)"]
        Updater["UpdateProvider (src/node/update.ts)"]
        VSCodeServer["IVSCodeServerAPI (src/node/routes/vscode.ts)"]
    end
    
    Register --> ExpressRouter
    Register --> WSRouter
    VSCodeRoutes --> ExpressRouter
    PathProxy --> ExpressRouter
    DomainProxy --> ExpressRouter
    
    Register --> Heart
    Register --> Settings
    Register --> Updater
    VSCodeRoutes --> VSCodeServer
```

**Main HTTP Server Setup Flow**
```mermaid
sequenceDiagram
    participant Main as "runCodeServer() (src/node/main.ts)"
    participant App as "createApp() (src/node/app.ts)"
    participant Register as "register() (src/node/routes/index.ts)"
    participant VSCode as "vscode.router (src/node/routes/vscode.ts)"
    
    Main->>App: createApp(args)
    App-->>Main: Returns App instance
    Main->>Register: register(app, args)
    Register->>Register: Setup middleware & routes
    Register-->>Main: Returns { disposeRoutes, heart }
    Main->>VSCode: Lazy load VS Code on first request
```

Sources: [src/node/app.ts:19-28](), [src/node/app.ts:76-106](), [src/node/routes/index.ts:31-189](), [src/node/routes/vscode.ts:89-116]()

## Route Registration Process

The `register` function in `src/node/routes/index.ts` orchestrates the setup of all middleware and routes in a specific order:

```mermaid
graph TD
    Start["register(app, args)"] --> Heart["Initialize Heart heartbeat"]
    Heart --> Headers["Disable x-powered-by headers"]
    Headers --> Cookie["Setup cookieParser() middleware"]
    Cookie --> Common["Setup common middleware (req.args, req.heart, etc)"]
    
    Common --> HTTPS["HTTPS redirect (if cert provided)"]
    HTTPS --> Security["Security & robots.txt routes"]
    Security --> DomainProxy["Domain proxy routes (domainProxy.router)"]
    DomainProxy --> PathProxy["Path proxy routes (/proxy, /absproxy)"]
    PathProxy --> BodyParsers["express.json() & urlencoded()"]
    BodyParsers --> Static["Static file serving (/_static)"]
    Static --> Health["Health check routes (/healthz)"]
    Health --> Auth["Auth routes (/login, /logout)"]
    Auth --> Update["Update routes (/update)"]
    Update --> VSCode["VS Code routes (/ and /vscode)"]
    VSCode --> NotFound["404 handler (HttpError)"]
    NotFound --> ErrorHandlers["errorHandler & wsErrorHandler"]
```

The common middleware attaches shared services to all requests by extending the `Express.Request` interface:

```mermaid
graph LR
    Request["req"] --> CommonMiddleware["common middleware"]
    CommonMiddleware --> HeartBeat["heart.beat()"]
    CommonMiddleware --> AttachArgs["req.args = args"]
    CommonMiddleware --> AttachHeart["req.heart = heart"]
    CommonMiddleware --> AttachSettings["req.settings = settings"]
    CommonMiddleware --> AttachUpdater["req.updater = updater"]
    CommonMiddleware --> NextHandler["next()"]
```

Sources: [src/node/routes/index.ts:31-189](), [src/node/routes/index.ts:66-83](), [src/node/http.ts:35-46]()

## VS Code Integration Routing

The VS Code routing system dynamically loads and integrates with the VS Code server module. It is designed to be lazy-loaded to speed up the initial code-server startup.

```mermaid
graph TB
    subgraph "VS_Code_Loading_Logic"
        VSCodeRouter["router (src/node/routes/vscode.ts)"]
        EnsureLoaded["ensureVSCodeLoaded()"]
        LoadVSCode["loadVSCode()"]
        VSCodeServer["IVSCodeServerAPI"]
    end
    
    VSCodeRouter --> EnsureLoaded
    EnsureLoaded --> LoadVSCode
    LoadVSCode --> VSCodeServer
    
    subgraph "VS_Code_Module_Entry"
        ServerMain["lib/vscode/out/server-main.js"]
        LoadCode["loadCodeWithNls()"]
        CreateServer["createServer()"]
    end
    
    LoadVSCode --> ServerMain
    ServerMain --> LoadCode
    LoadCode --> CreateServer
    CreateServer --> VSCodeServer
```

The VS Code server is loaded lazily and cached:
- `vscodeServerPromise` at [src/node/routes/vscode.ts:80]() prevents multiple simultaneous loads.
- `vscodeServer` at [src/node/routes/vscode.ts:84]() holds the resolved API instance.
- `ensureVSCodeLoaded` middleware at [src/node/routes/vscode.ts:89]() ensures the server is ready before handling requests.

Sources: [src/node/routes/vscode.ts:55-116](), [src/node/routes/vscode.ts:27-32](), [src/node/routes/vscode.ts:118-172]()

## Proxy Routing System

Code-server provides two types of proxy functionality for accessing applications running on different ports:

### Path-Based Proxy
Handles requests at `/proxy/:port/` or `/absproxy/:port/`. The `passthroughPath` option determines if the prefix is stripped before forwarding.

```mermaid
graph TB
    subgraph "Path_Proxy_Handling"
        ProxyRoute["/proxy/:port{/*path}"]
        AbsProxyRoute["/absproxy/:port{/*path}"]
        PathProxyLogic["pathProxy.proxy() (src/node/routes/pathProxy.ts)"]
        GetTarget["getProxyTarget()"]
    end
    
    ProxyRoute --> PathProxyLogic
    AbsProxyRoute --> PathProxyLogic
    PathProxyLogic --> GetTarget
```

### Domain-Based Proxy
Handles requests based on the Host header using regex patterns defined in `--proxy-domain`.

```mermaid
graph TB
    subgraph "Domain_Proxy_Logic"
        DomainRouter["domainProxy.router (src/node/routes/domainProxy.ts)"]
        MaybeProxy["maybeProxy()"]
        ProxyRegex["proxyDomainToRegex()"]
        ProxyDomains["args['proxy-domain']"]
    end
    
    DomainRouter --> MaybeProxy
    MaybeProxy --> ProxyRegex
    ProxyRegex --> ProxyDomains
```

Sources: [src/node/routes/index.ts:113-133](), [src/node/routes/pathProxy.ts:8-56](), [src/node/routes/domainProxy.ts:9-54]()

## WebSocket Routing

The WebSocket routing system provides parallel handling to HTTP routes. It uses `handleUpgrade` to intercept the HTTP `upgrade` event and pass the request through an Express instance for routing.

| Feature | Description | Code Reference |
| :--- | :--- | :--- |
| **Upgrade Handling** | Intercepts `upgrade` events, pauses the socket, and passes to Express. | [src/node/wsRouter.ts:16-32]() |
| **Router Implementation** | `WebsocketRouter` class wraps an Express router for WebSocket handlers. | [src/node/wsRouter.ts:40-62]() |
| **Error Handling** | `wsErrorHandler` sends an HTTP response status through the socket. | [src/node/routes/errors.ts:77-90]() |

Sources: [src/node/wsRouter.ts:1-68](), [src/node/routes/index.ts:56-59]()

## Error Handling

The error handling system provides both HTML and JSON responses based on request content type:

```mermaid
graph TB
    subgraph "Error_Processing"
        ErrorHandler["errorHandler() (src/node/routes/errors.ts)"]
        WSErrorHandler["wsErrorHandler()"]
        StatusCode["Determine HttpCode"]
    end
    
    ErrorHandler --> StatusCode
    
    subgraph "Response_Generation"
        AcceptHeader["req.headers.accept"]
        HTMLResponse["HTML error page (error.html)"]
        JSONResponse["JSON error response"]
    end
    
    StatusCode --> AcceptHeader
    AcceptHeader -- "text/html" --> HTMLResponse
    AcceptHeader -- "application/json" --> JSONResponse
```

Sources: [src/node/routes/errors.ts:37-69](), [src/node/routes/errors.ts:77-90]()

## Static File Serving and Security

The routing system includes several built-in routes for security and static assets:

| Route | Purpose | Handler Location |
| :--- | :--- | :--- |
| `/_static/*` | Static assets with caching and Service Worker headers | [src/node/routes/index.ts:138-152]() |
| `/security.txt` | Security policy | [src/node/routes/index.ts:98-102]() |
| `/robots.txt` | Web crawler instructions | [src/node/routes/index.ts:104-108]() |
| `/healthz` | Health checks for load balancers | [src/node/routes/index.ts:154-155]() |

**HTTPS Enforcement:**
Middleware redirects HTTP to HTTPS when certificates are configured:
- `args.cert` check at [src/node/routes/index.ts:92]().
- Redirect logic using `res.redirect` at [src/node/routes/index.ts:93]().

Sources: [src/node/routes/index.ts:88-152](), [src/node/http.ts:71-76]()

---

# Page: VS Code Integration and Patching

# VS Code Integration and Patching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/build/build-vscode.sh](ci/build/build-vscode.sh)
- [patches/app-name.diff](patches/app-name.diff)
- [patches/base-path.diff](patches/base-path.diff)
- [patches/clipboard.diff](patches/clipboard.diff)
- [patches/copilot.diff](patches/copilot.diff)
- [patches/disable-builtin-ext-update.diff](patches/disable-builtin-ext-update.diff)
- [patches/display-language.diff](patches/display-language.diff)
- [patches/external-file-actions.diff](patches/external-file-actions.diff)
- [patches/getting-started.diff](patches/getting-started.diff)
- [patches/integration.diff](patches/integration.diff)
- [patches/local-storage.diff](patches/local-storage.diff)
- [patches/logout.diff](patches/logout.diff)
- [patches/marketplace.diff](patches/marketplace.diff)
- [patches/proposed-api.diff](patches/proposed-api.diff)
- [patches/proxy-uri.diff](patches/proxy-uri.diff)
- [patches/series](patches/series)
- [patches/service-worker.diff](patches/service-worker.diff)
- [patches/sourcemaps.diff](patches/sourcemaps.diff)
- [patches/store-socket.diff](patches/store-socket.diff)
- [patches/telemetry.diff](patches/telemetry.diff)
- [patches/trusted-domains.diff](patches/trusted-domains.diff)
- [patches/update-check.diff](patches/update-check.diff)
- [patches/webview.diff](patches/webview.diff)

</details>



This document details how code-server integrates with the upstream VS Code codebase. The integration relies on a **quilt-based patch management system** that modifies VS Code source code to support server-side operation, browser-based deployment, and custom feature sets like specialized telemetry and authentication.

## Integration Architecture Overview

Code-server maintains VS Code as a git submodule in `lib/vscode`. During the build process, a series of `.diff` files located in the `patches/` directory are applied sequentially. This allows code-server to track upstream VS Code releases while maintaining a distinct set of modifications.

### Patch Application and Build Flow

```mermaid
flowchart TD
    subgraph "Source Space"
        A["VS Code Submodule (lib/vscode)"]
        B["Patches Directory (patches/)"]
        C["patches/series"]
    end

    subgraph "Patch Logic (Code Entity Space)"
        D["quilt push -a"]
        E["patch-application.sh"]
    end

    subgraph "System Modifications"
        F["integration.diff"]
        G["webview.diff"]
        H["local-storage.diff"]
        I["telemetry.diff"]
        J["display-language.diff"]
    end

    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    E --> G
    E --> H
    E --> I
    E --> J
    
    F --> K["Modified VS Code Server"]
    G --> L["Same-Origin Webviews"]
    H --> M["Remote-Disk Storage"]
    I --> N["Custom Telemetry Client"]
    J --> O["Remote NLS Support"]
```

Sources: [patches/series:1-27](), [patches/integration.diff:1-13]()

## Core Integration Points

### Server Entry Point and Initialization
The `integration.diff` patch modifies the VS Code server entry point to allow code-server to programmatically control the server lifecycle. It changes `vs/server/node/server.main.ts` from an immediately executing script to a module that exports `createServer` and `spawnCli`.

**Key Modifications:**
- **Directory Management**: `createDirs` ensures that the remote data folder, user data path, and machine settings directories exist with `0o700` permissions [patches/integration.diff:55-76]().
- **Environment Sanitization**: `sanitizeProcessEnvironment` is updated to filter out `CODE_SERVER_` and `CS_` prefixed environment variables from the terminal environment [patches/integration.diff:107-109]().
- **Iframe Integration**: The `CodeServerClient` class in `vs/workbench/browser/client.ts` is introduced to dispatch an `ide-ready` event and handle `postMessage` communication when code-server is embedded in an iframe [patches/integration.diff:119-162]().

Sources: [patches/integration.diff:14-162]()

### Patch Management (Quilt)
Code-server uses a `series` file to define the order of patch application.

| Patch File | Purpose |
| :--- | :--- |
| `integration.diff` | Modifies entry points and sanitizes process environments [patches/integration.diff:1-13](). |
| `base-path.diff` | Adds support for hosting behind path-rewriting reverse proxies [patches/base-path.diff:1-5](). |
| `webview.diff` | Redirects webviews from `vscode-webview.net` to the same origin [patches/webview.diff:1-4](). |
| `local-storage.diff` | Forces VS Code to store user settings on the remote disk instead of browser IndexedDB [patches/local-storage.diff:1-6](). |
| `telemetry.diff` | Implements a custom telemetry endpoint for production builds [patches/telemetry.diff:1-7](). |
| `external-file-actions.diff` | Adds CLI flags to disable file uploads/downloads [patches/external-file-actions.diff:1-11](). |
| `display-language.diff` | Supports language pack extensions using remote files instead of CDN [patches/display-language.diff:1-6](). |

Sources: [patches/series:1-27]()

## Key Subsystem Modifications

### 1. Telemetry and System Information
The `telemetry.diff` patch replaces the default Microsoft telemetry appender with a custom `TelemetryClient`.

```mermaid
classDiagram
    class TelemetryClient {
        -endpoint: string
        -systemInfo: SystemInfo
        +constructor(endpoint, machineId, isContainer)
        +track(item)
    }
    class SystemInfo {
        +measurements: Record
        +properties: Record
    }
    TelemetryClient --|> AppInsightsCore
```

- **Implementation**: The client caches system info like CPU model and core count to avoid blocking the event loop [patches/telemetry.diff:80-94]().
- **Data Flow**: The `track` method captures `os.freemem()` and `os.totalmem()` at the time of the event and sends a POST request to the `telemetryEndpoint` [patches/telemetry.diff:96-123]().
- **Container Detection**: The server checks for `/run/.containerenv` or `docker` in `/proc/self/cgroup` to set the `isContainer` flag [patches/telemetry.diff:27-37]().

Sources: [patches/telemetry.diff:49-124]()

### 2. Remote Storage and Settings
By default, VS Code Web stores settings in the browser. `local-storage.diff` redirects this to the server's file system.

- **Environment Redirection**: `userRoamingDataHome` is modified to use the `vscode-remote` scheme pointed at the server's `userDataPath` [patches/local-storage.diff:54-61]().
- **Initialization Safety**: The `WorkspaceService` is patched to ensure the workspace is marked as `initialized` only after the `workspaceConfiguration` has finished loading [patches/local-storage.diff:69-80]().

Sources: [patches/local-storage.diff:45-94]()

### 3. Proxy and URI Resolution
Extensions often need to access local ports via the browser. The `proxy-uri.diff` patch enables this via the `VSCODE_PROXY_URI` environment variable.

- **URI Transformation**: `resolveExternalUri` intercepts localhost URIs and rewrites them using the `proxyEndpointTemplate` (e.g., `<code-server>/proxy/{{port}}/`) [patches/proxy-uri.diff:111-123]().
- **Terminal Integration**: The `VSCODE_PROXY_URI` is explicitly sanitized to ensure it is available in the integrated terminal [patches/proxy-uri.diff:91]().
- **Authority Resolution**: `RemoteAuthorityResolverService` resolves the connection token and injects the `VSCODE_PROXY_URI` into the extension host environment [patches/proxy-uri.diff:54-66]().

Sources: [patches/proxy-uri.diff:41-126]()

### 4. Webview Security and Origin
To simplify deployment, webviews are served from the same origin as the main editor.

- **Endpoint Configuration**: `webviewExternalEndpoint` is modified to use a URL relative to `window.location` if `webviewEndpoint` is provided [patches/webview.diff:34-38]().
- **Service Worker Registration**: The service worker registration in `index.html` is simplified to remove module-type requirements [patches/webview.diff:59-62]().
- **Origin Bypass**: VS Code's internal origin check is bypassed if the parent origin matches the current hostname, allowing webviews to function without a separate domain [patches/webview.diff:69-73]().

Sources: [patches/webview.diff:27-95]()

### 5. Display Language and NLS
Code-server supports language packs by downloading them to the remote server rather than relying on a CDN.

- **NLS Generation**: `getBrowserNLSConfiguration` generates a `nls.messages.js` file on the server which is then loaded by the browser to set global translation variables [patches/display-language.diff:122-151]().
- **Locale Detection**: `getLocaleFromConfig` parses the `argv.json` file to determine the user's preferred language [patches/display-language.diff:76-86]().
- **IPC Channel**: A `languagePacks` channel is registered in `serverServices.ts` using `ProxyChannel.fromService` to expose the `ILanguagePackService` to the client [patches/display-language.diff:25-26]().

Sources: [patches/display-language.diff:8-151]()

### 6. File Action Controls
The `external-file-actions.diff` patch adds granular control over file transfers.

- **CLI Flags**: Adds `--disable-file-downloads` and `--disable-file-uploads` to the server configuration [patches/external-file-actions.diff:97-98]().
- **Context Keys**: Defines `IsEnabledFileDownloads` and `IsEnabledFileUploads` context keys to conditionally show UI elements like the "Download..." menu item or "Upload..." button [patches/external-file-actions.diff:132-133]().

Sources: [patches/external-file-actions.diff:1-124]()

---

# Page: Proxy System

# Proxy System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/FAQ.md](docs/FAQ.md)
- [docs/guide.md](docs/guide.md)
- [docs/ipad.md](docs/ipad.md)
- [docs/triage.md](docs/triage.md)
- [patches/base-path.diff](patches/base-path.diff)
- [patches/proxy-uri.diff](patches/proxy-uri.diff)
- [src/node/proxy.ts](src/node/proxy.ts)
- [src/node/routes/domainProxy.ts](src/node/routes/domainProxy.ts)
- [src/node/routes/pathProxy.ts](src/node/routes/pathProxy.ts)
- [test/unit/node/proxy.test.ts](test/unit/node/proxy.test.ts)

</details>



## Purpose and Scope

The Proxy System in code-server enables users to access web applications running on the code-server host machine through the same authenticated connection used for VS Code. This system provides two mechanisms for proxying: domain-based proxying (using subdomains) and path-based proxying (using URL paths). 

This document covers the proxy routing, authentication, configuration, and integration with VS Code's Ports panel and the `VSCODE_PROXY_URI` environment variable.

## System Overview

The proxy system allows developers to access local development servers (e.g., a web application running on port 3000) through code-server's authentication layer. Rather than exposing these ports directly, code-server proxies requests to them, providing a secure gateway.

```mermaid
graph TB
    subgraph "Client Browser"
        [Browser]
    end
    
    subgraph "code-server HTTP Layer"
        [DomainRouter]:::code
        [PathRouter]:::code
        [AuthCheck]:::code
    end
    
    subgraph "Proxy Engine"
        [ProxyCore]:::code
    end
    
    subgraph "Local Services"
        [AppPort3000]
        [AppPort8080]
        [OtherPorts]
    end
    
    [Browser] -->|"8080.domain.tld"| [DomainRouter]
    [Browser] -->|"/proxy/8080/"| [PathRouter]
    [Browser] -->|"/absproxy/8080/"| [PathRouter]
    
    [DomainRouter] --> [AuthCheck]
    [PathRouter] --> [AuthCheck]
    
    [AuthCheck] --> [ProxyCore]
    
    [ProxyCore] --> [AppPort3000]
    [ProxyCore] --> [AppPort8080]
    [ProxyCore] --> [OtherPorts]

    classDef code font-family:monospace
    [DomainRouter] -- "src/node/routes/domainProxy.ts"
    [PathRouter] -- "src/node/routes/pathProxy.ts"
    [AuthCheck] -- "authenticated()"
    [ProxyCore] -- "src/node/proxy.ts"
```

**Sources:** [src/node/routes/pathProxy.ts:1-78](), [src/node/proxy.ts:1-56]()

## Architecture Components

The proxy system consists of several key components:

| Component | File | Purpose |
|-----------|------|---------|
| Domain Proxy Router | [src/node/routes/domainProxy.ts]() | Matches subdomain patterns and routes to ports. |
| Path Proxy Router | [src/node/routes/pathProxy.ts]() | Handles `/proxy/` and `/absproxy/` routes. |
| Proxy Core | [src/node/proxy.ts]() | Underlying `http-proxy` instance with cookie stripping and redirect rewriting. |
| VS Code Integration | [patches/proxy-uri.diff]() | Patches VS Code to support the built-in proxy and environment variables. |

**Sources:** [src/node/routes/domainProxy.ts:7-118](), [src/node/routes/pathProxy.ts:1-78](), [src/node/proxy.ts:6-56]()

## Domain-Based Proxy

### Overview

Domain-based proxying uses DNS subdomains to route requests to different ports. For example, if code-server is configured with `--proxy-domain=*.mydomain.com`, then accessing `8080.mydomain.com` proxies to port 8080 on localhost.

```mermaid
graph LR
    subgraph "DNS & Request"
        [ClientRequest]:::code
    end
    
    subgraph "Domain Matching Pipeline"
        [getHost]:::code
        [maybeProxy]:::code
        [proxyDomainToRegex]:::code
    end
    
    subgraph "Regex Patterns"
        [Pattern1]:::code
        [Pattern2]:::code
    end
    
    subgraph "Proxy Execution"
        [ProxyWeb]:::code
    end
    
    [ClientRequest] --> [getHost]
    [getHost] --> [maybeProxy]
    [maybeProxy] --> [proxyDomainToRegex]
    [proxyDomainToRegex] --> [Pattern1]
    [proxyDomainToRegex] --> [Pattern2]
    [Pattern1] -->|"Match group [1] = 3000"| [ProxyWeb]
    [Pattern2] -->|"Match group [1] = port"| [ProxyWeb]

    classDef code font-family:monospace
    [ClientRequest] -- "3000.mydomain.com"
    [getHost] -- "Extract host header"
    [maybeProxy] -- "Match against patterns"
    [proxyDomainToRegex] -- "Convert patterns to regex"
    [Pattern1] -- "^(\\d+)\\.mydomain\\.com$"
    [ProxyWeb] -- "target: http://0.0.0.0:3000"
```

**Sources:** [src/node/routes/domainProxy.ts:9-54]()

### Template Variables

The domain proxy supports template variables that are replaced during pattern matching:

- **`{{port}}`** - Captures the port number from the subdomain [src/node/routes/domainProxy.ts:14]().
- **`{{host}}`** - Matches any host (relies on DNS configuration) [src/node/routes/domainProxy.ts:15]().

The `proxyDomainToRegex` function converts these patterns to regular expressions where `{{port}}` becomes a capturing group `(\d+)` [src/node/routes/domainProxy.ts:9-20]().

### Request Flow

**Domain Proxy HTTP Request Flow:**

```mermaid
sequenceDiagram
    participant Client
    participant DomainRouter as domainProxy.router
    participant MaybeProxy as maybeProxy()
    participant Auth as authenticated()
    participant ProxyCore as proxy.web()
    participant LocalApp as localhost:port
    
    Client->>DomainRouter: GET http://8080.domain.tld/path
    DomainRouter->>MaybeProxy: Extract host & match patterns
    
    alt Port matched
        MaybeProxy-->>DomainRouter: Return "8080"
        DomainRouter->>Auth: Check authentication
        
        alt Not authenticated
            Auth-->>Client: 401 or redirect to login
        else Authenticated
            Auth-->>DomainRouter: Continue
            DomainRouter->>ProxyCore: proxy.web(target: localhost:8080)
            ProxyCore->>LocalApp: Forward request
            LocalApp-->>ProxyCore: Response
            ProxyCore-->>Client: Response
        end
    else No match
        MaybeProxy-->>DomainRouter: Return undefined
        DomainRouter->>DomainRouter: Call next() - continue to other routes
    end
```

**Sources:** [src/node/routes/domainProxy.ts:56-101]()

## Path-Based Proxy

The path-based proxy uses URL paths to route requests to different ports. It provides two variants:

1. **`/proxy/:port/`** - Strips the proxy prefix from the request path before forwarding.
2. **`/absproxy/:port/`** - Passes the full path through to the target application.

### Path Rewriting Behavior

**Regular Proxy (`/proxy/:port/`)**
The regular proxy strips the `/proxy/:port` prefix.
- Request: `GET /proxy/8080/api/users`
- Proxied to: `GET /api/users` on `localhost:8080`.
- Implementation: `req.base` is set to the first three path segments (e.g., `/proxy/8080`) and sliced from the URL [src/node/routes/pathProxy.ts:48-50]().

**Absolute Proxy (`/absproxy/:port/`)**
The absolute proxy preserves the full path.
- Request: `GET /absproxy/8080/api/users`
- Proxied to: `GET /absproxy/8080/api/users` on `localhost:8080`.
- This is controlled by the `passthroughPath` option [src/node/routes/pathProxy.ts:28]().

**Sources:** [src/node/routes/pathProxy.ts:8-56](), [docs/guide.md:351-370]()

### Target Construction

The `getProxyTarget` function constructs the target URL by parsing the port from the request parameters and appending the remaining path [src/node/routes/pathProxy.ts:8-22]().

```typescript
const getProxyTarget = (req: Request, opts?: { proxyBasePath?: string }): string => {
  const base = (req as any).base || ""
  const port = parseInt(req.params.port as string, 10)
  if (isNaN(port)) {
    throw new HttpError("Invalid port", HttpCode.BadRequest)
  }
  return `http://0.0.0.0:${port}${opts?.proxyBasePath || ""}/${req.originalUrl.slice(base.length)}`
}
```

**Sources:** [src/node/routes/pathProxy.ts:8-22]()

## VSCODE_PROXY_URI and External URIs

code-server patches VS Code to integrate with its proxy system, allowing extensions to resolve localhost URLs to proxied URLs.

### Proxy Endpoint Template
The `WebClientServer` in VS Code is patched to provide a `proxyEndpointTemplate`. By default, this is set to `rootBase + '/proxy/{{port}}/'`, but it can be overridden by the `VSCODE_PROXY_URI` environment variable [patches/proxy-uri.diff:78]().

### External URI Resolution
When an extension calls `asExternalUri` for a localhost address, code-server uses the `resolveExternalUri` function [patches/proxy-uri.diff:111-124]().
1. It extracts the port using `extractLocalHostUriMetaDataForPortMapping`.
2. It replaces `{{port}}` and `{{host}}` in the `proxyEndpointTemplate`.
3. It returns the new proxied URI (e.g., `https://my-code-server.com/proxy/3000/`).

### Terminal Environment
The `VSCODE_PROXY_URI` is also injected into the integrated terminal environment, allowing CLI tools to be aware of the proxy [patches/proxy-uri.diff:91]().

**Sources:** [patches/proxy-uri.diff:1-124](), [docs/guide.md:341-349]()

## Authentication and Security

### Cookie Stripping
To prevent sensitive session cookies from being leaked to local development servers, `src/node/proxy.ts` intercepts the `proxyReq` event and removes the code-server session cookie from the headers [src/node/proxy.ts:29-48]().

### Redirect Rewriting
The proxy intercepts responses (`proxyRes`). If a local application returns an absolute redirect (e.g., `Location: /login`), the proxy rewrites it to include the base path (e.g., `Location: /proxy/8080/login`) so the browser remains within the proxy [src/node/proxy.ts:52-56]().

### Origin and Preflight
- **WebSocket Origin**: Enforced via `ensureOrigin(req)` [src/node/routes/pathProxy.ts:66]().
- **CORS Preflight**: If `--skip-auth-preflight` is set, `OPTIONS` requests bypass authentication checks [src/node/routes/pathProxy.ts:34-35]().

**Sources:** [src/node/proxy.ts:29-56](), [src/node/routes/pathProxy.ts:34-66](), [src/node/routes/domainProxy.ts:64-67]()

## Implementation Details

### Key Classes and Functions

| Entity | File | Role |
|--------|------|------|
| `proxy` | [src/node/proxy.ts:6]() | The global `http-proxy` server instance. |
| `getProxyTarget` | [src/node/routes/pathProxy.ts:8]() | Generates the `http://0.0.0.0:port/...` target string. |
| `maybeProxy` | [src/node/routes/domainProxy.ts:37]() | Determines if a request host matches a configured proxy domain. |
| `resolveExternalUri` | [patches/proxy-uri.diff:111]() | VS Code-side logic for converting localhost URIs to proxy URIs. |

### Error Handling
The proxy instance includes an error handler that catches connection failures (e.g., if no service is running on the target port). It returns a `500 Server Error` with the error message [src/node/proxy.ts:10-21]().

**Sources:** [src/node/proxy.ts:6-21](), [src/node/routes/pathProxy.ts:8-22](), [src/node/routes/domainProxy.ts:37-54]()

---

# Page: Authentication and Security

# Authentication and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/browser/pages/error.css](src/browser/pages/error.css)
- [src/browser/pages/error.html](src/browser/pages/error.html)
- [src/browser/pages/global.css](src/browser/pages/global.css)
- [src/browser/pages/login.css](src/browser/pages/login.css)
- [src/browser/pages/login.html](src/browser/pages/login.html)
- [src/common/http.ts](src/common/http.ts)
- [src/node/cli.ts](src/node/cli.ts)
- [src/node/entry.ts](src/node/entry.ts)
- [src/node/http.ts](src/node/http.ts)
- [src/node/routes/login.ts](src/node/routes/login.ts)
- [src/node/routes/logout.ts](src/node/routes/logout.ts)
- [src/node/util.ts](src/node/util.ts)
- [src/node/vscodeSocket.ts](src/node/vscodeSocket.ts)
- [test/unit/node/http.test.ts](test/unit/node/http.test.ts)
- [test/unit/node/routes/login.test.ts](test/unit/node/routes/login.test.ts)
- [test/unit/node/util.test.ts](test/unit/node/util.test.ts)
- [test/unit/node/vscodeSocket.test.ts](test/unit/node/vscodeSocket.test.ts)

</details>



## Purpose and Scope

This document describes code-server's authentication and security mechanisms, including password authentication, rate limiting, origin validation, cookie management, and TLS configuration. For information about the HTTP server architecture and request routing, see [HTTP Server and Request Routing](./2.2). For configuration file management, see [Configuration System](./3.1).

## Authentication System

code-server supports two authentication modes defined by the `AuthType` enum in [src/node/cli.ts:13-16]():

| AuthType | Description | Use Case |
|----------|-------------|----------|
| `Password` | Requires password authentication | Default mode for production deployments |
| `None` | No authentication required | Development environments or trusted networks |

The authentication mode is configured via the `--auth` flag or `auth` field in the config file [src/node/cli.ts:148]().

### Password Methods

code-server supports three password validation methods, identified by the `PasswordMethod` type in [src/node/util.ts:177]():

```mermaid
graph TB
    HashedPassword["hashedPassword parameter"]
    
    HashedPassword -->|undefined| PlainText["PasswordMethod: PLAIN_TEXT<br/>Direct comparison"]
    HashedPassword -->|contains '$argon'| Argon2["PasswordMethod: ARGON2<br/>argon2.verify()"]
    HashedPassword -->|other string| SHA256["PasswordMethod: SHA256<br/>Legacy hash comparison"]
    
    PlainText --> PlainTextDesc["Password stored in plain text<br/>Hashed with argon2 for cookie"]
    Argon2 --> Argon2Desc["Password pre-hashed with argon2<br/>Direct comparison with cookie"]
    SHA256 --> SHA256Desc["Password pre-hashed with SHA256<br/>Legacy method, kept for compatibility"]
```

**Password Method Determination**

Sources: [src/node/util.ts:189-201]()

The `getPasswordMethod` function determines which validation method to use based on the format of the `hashed-password` configuration value:

- **ARGON2**: Hash contains `$argon` substring (recommended) [src/node/util.ts:195-197]().
- **SHA256**: Any other non-empty hash (legacy) [src/node/util.ts:200]().
- **PLAIN_TEXT**: No hashed password provided [src/node/util.ts:190-192]().

### Password Configuration

Passwords can be configured through multiple sources with specific restrictions:

| Configuration Method | CLI Flag | Config File | Environment Variable | Notes |
|---------------------|----------|-------------|---------------------|-------|
| Plain password | ❌ | ✅ `password` | ✅ `PASSWORD` | Cannot be set via CLI for security [src/node/cli.ts:149-152]() |
| Hashed password | ❌ | ✅ `hashed-password` | ✅ `HASHED_PASSWORD` | Takes precedence over plain password [src/node/cli.ts:153-158]() |

Sources: [src/node/cli.ts:147-158]()

The system prevents passwords from being passed via CLI flags to avoid leaking them through process listings. Environment variables like `PASSWORD` are removed during the handshake process to avoid leaking to child processes [src/node/entry.ts:12-13]().

## Authentication Flow

The following diagram shows the complete authentication flow from initial request through successful login:

```mermaid
sequenceDiagram
    participant Client
    participant LoginRoute as "src/node/routes/login.ts"
    participant RateLimiter as "RateLimiter class"
    participant Validator as "handlePasswordValidation()"
    participant CookieManager as "src/node/http.ts"
    
    Client->>LoginRoute: GET /login
    LoginRoute->>LoginRoute: authenticated(req)
    alt Already authenticated
        LoginRoute->>Client: redirect to '/'
    else Not authenticated
        LoginRoute->>Client: Return login.html
    end
    
    Client->>LoginRoute: POST /login<br/>{password}
    LoginRoute->>RateLimiter: canTry()
    
    alt Rate limit exceeded
        RateLimiter-->>LoginRoute: false
        LoginRoute->>Client: Error: LOGIN_RATE_LIMIT
    else Can attempt
        LoginRoute->>Validator: handlePasswordValidation()
        Validator->>Validator: getPasswordMethod(hashedPassword)
        
        alt PLAIN_TEXT
            Validator->>Validator: safeCompare(password, passwordFromArgs)
            Validator->>Validator: hash(password) with argon2
        else SHA256
            Validator->>Validator: isHashLegacyMatch()
        else ARGON2
            Validator->>Validator: isHashMatch() with argon2.verify()
        end
        
        Validator-->>LoginRoute: {isPasswordValid, hashedPassword}
        
        alt Valid password
            LoginRoute->>CookieManager: getCookieOptions(req)
            LoginRoute->>Client: Set-Cookie: hashedPassword<br/>Redirect to '/'
        else Invalid password
            LoginRoute->>RateLimiter: removeToken()
            LoginRoute->>Client: Error: INCORRECT_PASSWORD
        end
    end
```

Sources: [src/node/routes/login.ts:60-121](), [src/node/util.ts:223-262](), [src/node/http.ts:302-325]()

### Authentication Middleware

The `authenticated` function in [src/node/http.ts:117-139]() checks if a request is authenticated:

1. If `AuthType.None`, always returns `true` [src/node/http.ts:119-121]().
2. If `AuthType.Password`, validates the cookie using `isCookieValid` [src/node/http.ts:122-134]().
3. The cookie key is sanitized using `sanitizeString` before validation [src/node/http.ts:128]().

The `ensureAuthenticated` middleware [src/node/http.ts:100-112]() wraps this check and throws an `HttpError` with status `401 Unauthorized` if authentication fails.

## Rate Limiting

The `RateLimiter` class in [src/node/routes/login.ts:12-26]() implements a dual-bucket rate limiting strategy to prevent brute force attacks:

```mermaid
graph LR
    LoginAttempt["Login Attempt"]
    MinuteLimiter["Minute Limiter<br/>2 tokens per minute"]
    HourLimiter["Hour Limiter<br/>12 tokens per hour"]
    
    LoginAttempt --> Check{"canTry()"}
    Check --> MinuteLimiter
    Check --> HourLimiter
    
    MinuteLimiter -->|">= 1 token"| Allow["Allow Attempt"]
    HourLimiter -->|">= 1 token"| Allow
    
    MinuteLimiter -->|"< 1 token"| HourCheck{{"Check Hour Limiter"}}
    HourCheck -->|">= 1 token"| Allow
    HourCheck -->|"< 1 token"| Deny["Deny: Rate Limit Exceeded"]
    
    Allow --> Success{"Password Valid?"}
    Success -->|"Yes"| NoTokenRemoval["Do NOT remove token"]
    Success -->|"No"| RemoveToken["removeToken()<br/>Consumes from minute or hour"]
```

Sources: [src/node/routes/login.ts:12-26]()

**Rate Limiter Implementation Details:**

- `canTry()`: Returns true if either the `minuteLimiter` (2 tokens) or `hourLimiter` (12 tokens) has tokens remaining [src/node/routes/login.ts:16-21]().
- `removeToken()`: Consumes a token from the minute limiter or, if empty, the hour limiter [src/node/routes/login.ts:23-25]().
- Successful logins do NOT consume tokens [src/node/routes/login.ts:102-104]().
- Failed logins consume a token only after the validation attempt [src/node/routes/login.ts:104]().

## Cookie-Based Sessions

After successful authentication, code-server stores the hashed password in a cookie to maintain the session.

### Cookie Name

The cookie name is constructed with an optional suffix via `getCookieSessionName` [src/common/http.ts:27-29](). The suffix is configured via `--cookie-suffix` [src/node/cli.ts:179-184](), allowing multiple code-server instances on subdomains to avoid cookie collisions.

### Cookie Options

The `getCookieOptions` function in [src/node/http.ts:302-325]() determines the cookie's domain and path:

| Option | Value | Purpose |
|--------|-------|---------|
| `domain` | Computed via `getCookieDomain()` | Allows authentication across subdomains [src/node/http.ts:207-246]() |
| `path` | From `req.query.base` or `/` | Isolates cookies by code-server sub-path [src/node/http.ts:311-314]() |
| `sameSite` | `"lax"` | CSRF protection while allowing top-level navigation [src/node/http.ts:321]() |

**Cookie Domain Calculation:**

The `getCookieDomain` function [src/node/http.ts:207-246]() returns `undefined` (no explicit domain) if:
- Host is an IP address (IPv4 or IPv6) [src/node/http.ts:217-224]().
- Host ends with `.localhost` [src/node/http.ts:225-227]().
- Host has no dots (invalid domain) [src/node/http.ts:228-230]().

Otherwise, it uses the highest-level proxy domain matching the host [src/node/http.ts:238-242]().

### Cookie Validation

The `isCookieValid` function [src/node/util.ts:272-291]() validates the cookie against the configured password using the appropriate `PasswordMethod` determined by `getPasswordMethod` [src/node/util.ts:276-288]().

## Origin Validation and CSRF Protection

code-server validates the `Origin` header to prevent Cross-Site Request Forgery (CSRF) attacks.

### Origin Validation Process

```mermaid
flowchart TD
    Request["Incoming Request"]
    
    Request --> HasOrigin{"Has Origin header?"}
    HasOrigin -->|"No"| Allow1["Allow<br/>(non-browser request)"]
    HasOrigin -->|"Yes"| ParseOrigin["Parse Origin URL"]
    
    ParseOrigin --> ParseError{"Parse error?"}
    ParseError -->|"Yes"| Deny1["Deny: malformed origin"]
    ParseError -->|"No"| CheckTrusted{"Origin in<br/>trusted-origins?"}
    
    CheckTrusted -->|"Yes"| Allow2["Allow"]
    CheckTrusted -->|"* in list"| Allow3["Allow<br/>(trust all origins)"]
    CheckTrusted -->|"No"| GetHost["getHost(req)"]
    
    GetHost --> HostUndefined{"Host undefined?"}
    HostUndefined -->|"Yes"| Deny2["Deny: no host headers"]
    HostUndefined -->|"No"| Compare{"origin === host?"}
    
    Compare -->|"Yes"| Allow4["Allow"]
    Compare -->|"No"| Deny3["Deny: host does not match origin"]
```

Sources: [src/node/http.ts:357-390]()

### Host Header Extraction

The `getHost` function [src/node/http.ts:395-420]() extracts the host from headers in order of precedence:
1. **`Forwarded` header** (RFC 7239) [src/node/http.ts:397-406]().
2. **`X-Forwarded-Host` header** [src/node/http.ts:410-416]().
3. **`Host` header** [src/node/http.ts:418-419]().

### Trusted Origins

The `--trusted-origins` flag allows bypassing origin checks for specific domains [src/node/cli.ts:238-242](). This is useful when reverse proxies do not forward headers correctly.

## TLS and Certificate Generation

code-server supports HTTPS with either custom certificates or automatically generated self-signed certificates.

### Certificate Configuration

| Flag | Purpose |
|------|---------|
| `--cert` | Path to certificate file. Generates self-signed if empty [src/node/cli.ts:159-163](). |
| `--cert-key` | Path to certificate key file [src/node/cli.ts:168](). |
| `--cert-host` | Hostname for self-signed certificate generation [src/node/cli.ts:164-167](). |

### Self-Signed Certificate Generation

If `--cert` is provided without a path, code-server generates a self-signed certificate:

```mermaid
graph TD
    CertArg["--cert flag present"]
    
    CertArg --> CheckFiles["Check if cert files exist in data directory"]
    
    CheckFiles --> FilesExist{"Files accessible?"}
    FilesExist -->|"Yes"| UseCached["Use existing certificate"]
    FilesExist -->|"No"| CreateCert["Use 'pem' library to create certificate"]
    
    CreateCert --> Config["Certificate config:<br/>- selfSigned: true<br/>- commonName: hostname<br/>- SAN: DNS.1 = hostname"]
    
    Config --> Write["Write .crt and .key to data directory"]
```

Sources: [src/node/util.ts:89-132]()

The generated certificate includes `basicConstraints=CA:true` and a subject alternative name (SAN) matching the hostname [src/node/util.ts:106-117]().

## Security Features

### Idle Timeout

code-server can automatically shut down after a period of inactivity using the `--idle-timeout-seconds` flag [src/node/cli.ts:246-249]().

### File System Security

- **User Data Directory**: Stores configuration and state. Defaults to platform-specific XDG paths via `getEnvPaths` [src/node/util.ts:59-87]().
- **Process Wrapper**: The parent process manages the lifecycle and handles security-sensitive environment variable cleanup before spawning the child server [src/node/entry.ts:7-20]().

Sources: [src/node/util.ts:59-87](), [src/node/entry.ts:7-20]()

---

# Page: User Interface Pages

# User Interface Pages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/dev/gen_icons.sh](ci/dev/gen_icons.sh)
- [src/browser/media/favicon-dark-support.svg](src/browser/media/favicon-dark-support.svg)
- [src/browser/media/favicon.ico](src/browser/media/favicon.ico)
- [src/browser/media/favicon.svg](src/browser/media/favicon.svg)
- [src/browser/media/pwa-icon-192.png](src/browser/media/pwa-icon-192.png)
- [src/browser/media/pwa-icon-512.png](src/browser/media/pwa-icon-512.png)
- [src/browser/pages/error.css](src/browser/pages/error.css)
- [src/browser/pages/error.html](src/browser/pages/error.html)
- [src/browser/pages/global.css](src/browser/pages/global.css)
- [src/browser/pages/login.css](src/browser/pages/login.css)
- [src/browser/pages/login.html](src/browser/pages/login.html)
- [src/browser/serviceWorker.ts](src/browser/serviceWorker.ts)
- [src/common/http.ts](src/common/http.ts)
- [src/node/routes/logout.ts](src/node/routes/logout.ts)

</details>



## Purpose and Scope

This document covers the standalone HTML pages that code-server serves for authentication and error handling. Specifically, it documents `login.html` and `error.html`, their template placeholder systems, styling architecture, and integration with the HTTP routing layer. For information about the authentication system itself, see [Authentication and Security](2.5). For information about how routes are registered and handled, see [HTTP Server and Request Routing](2.2).

## Overview

code-server provides two standalone HTML pages that are served outside the VS Code workbench:

| Page | File Path | Purpose | When Served |
|------|-----------|---------|-------------|
| Login | `src/browser/pages/login.html` | Password authentication form | When `auth: password` and user is not authenticated |
| Error | `src/browser/pages/error.html` | Error message display | When HTTP errors occur and client accepts `text/html` |

Both pages use a template system with placeholder strings (e.g., `{{BASE}}`, `{{ERROR_TITLE}}`) that are replaced at runtime by `replaceTemplates()` from `src/node/http.ts`. They share common styling from `global.css` and have page-specific styles in `login.css` and `error.css`.

Sources: [src/browser/pages/login.html:1-62](), [src/browser/pages/error.html:1-35](), [src/browser/pages/global.css:1-101](), [src/browser/pages/login.css:1-67]()

## Page Architecture and Template Flow

The following diagram illustrates the flow from an HTTP request to the final rendered HTML page, highlighting the template substitution process.

**Diagram: Template Processing Flow**

```mermaid
graph TD
    subgraph "Browser Request"
        BrowserReq["HTTP Request<br/>(text/html accepted)"]
    end
    
    subgraph "Routing Layer"
        AuthCheck["/login route<br/>or needs auth?"]
        ErrorCheck["Error Handler<br/>HttpError"]
    end
    
    subgraph "Template Processing"
        ReadHTML["fs.readFile()<br/>login.html or error.html"]
        ReplaceTemplates["replaceTemplates(req, content)<br/>from src/node/http.ts"]
        ReplacePlaceholders["Replace page-specific<br/>{{ERROR_TITLE}}, {{PASSWORD_MSG}}, etc."]
    end
    
    subgraph "Static Assets"
        GlobalCSS["global.css"]
        PageCSS["login.css or error.css"]
        Favicons["favicon-dark-support.svg<br/>pwa-icon-*.png"]
    end
    
    subgraph "Response"
        HTMLResponse["res.send(processedHTML)"]
    end
    
    BrowserReq --> AuthCheck
    BrowserReq --> ErrorCheck
    
    AuthCheck -->|"needs login"| ReadHTML
    ErrorCheck -->|"error occurred"| ReadHTML
    
    ReadHTML --> ReplaceTemplates
    ReplaceTemplates --> ReplacePlaceholders
    
    GlobalCSS -.->|"linked via<br/>{{CS_STATIC_BASE}}"| HTMLResponse
    PageCSS -.->|"linked via<br/>{{CS_STATIC_BASE}}"| HTMLResponse
    Favicons -.->|"linked via<br/>{{CS_STATIC_BASE}}"| HTMLResponse
    
    ReplacePlaceholders --> HTMLResponse
```

Sources: [src/browser/pages/login.html:14-22](), [src/browser/pages/error.html:14-22](), [src/common/http.ts:16-25]()

## Login Page Structure

### HTML Structure
The login page at [src/browser/pages/login.html:1-62]() provides the interface for user authentication.

**Template Placeholders:**

| Placeholder | Purpose | Replacement Source |
|-------------|---------|-------------------|
| `{{I18N_LOGIN_TITLE}}` | Page title | i18n system or default "code-server login" [src/browser/pages/login.html:14]() |
| `{{CS_STATIC_BASE}}` | Base path for static assets | `/_static` with proper base path handling [src/browser/pages/login.html:15]() |
| `{{BASE}}` | Application base path | Request base path (e.g., `/my-server`) [src/browser/pages/login.html:17]() |
| `{{OPTIONS}}` | JSON-encoded settings | Serialized coder options for JavaScript [src/browser/pages/login.html:22]() |
| `{{WELCOME_TEXT}}` | Welcome message | `args["app-name"]` or "code-server" [src/browser/pages/login.html:28]() |
| `{{I18N_LOGIN_BELOW}}` | Login instruction text | i18n string [src/browser/pages/login.html:29]() |
| `{{PASSWORD_MSG}}` | Password instruction | i18n string [src/browser/pages/login.html:29]() |
| `{{I18N_PASSWORD_PLACEHOLDER}}` | Input placeholder | i18n string [src/browser/pages/login.html:42]() |
| `{{I18N_SUBMIT}}` | Submit button text | i18n string [src/browser/pages/login.html:46]() |
| `{{ERROR}}` | Error message HTML | Rendered error message if login failed [src/browser/pages/login.html:48]() |

**Form Structure:**
[src/browser/pages/login.html:32-49]() defines a POST form with:
- A hidden username field for autocomplete compatibility [src/browser/pages/login.html:33]().
- Hidden fields for `base` and `href` values [src/browser/pages/login.html:34-35]().
- A client-side script that populates the `href` field with `location.href` to ensure cookies are set with absolute paths regardless of proxy rewrites [src/browser/pages/login.html:53-60]().

Sources: [src/browser/pages/login.html:1-62]()

### Login Page Styling
The login page uses a card-based layout defined in `login.css` and `global.css`.

**Key Style Classes:**
- `.center-container`: Flexbox centering for the entire page [src/browser/pages/global.css:45-54]().
- `.card-box`: Container with shadow for the login form [src/browser/pages/global.css:56-65]().
- `.login-form`: Flexbox column layout for form elements [src/browser/pages/login.css:7-12]().
- `.field`: Flexbox row for input and submit button [src/browser/pages/login.css:14-18]().

**Responsive Design:**
- Below 600px width, the `.field` switches to `flex-direction: column` [src/browser/pages/login.css:20-24]().
- The submit button margin adjusts from `margin-left: 20px` to `margin-top: 16px` on mobile [src/browser/pages/login.css:58-63]().

Sources: [src/browser/pages/login.css:1-67](), [src/browser/pages/global.css:1-101]()

## Error Page Structure

### HTML Structure
The error page at [src/browser/pages/error.html:1-35]() displays HTTP errors to the user.

**Template Placeholders:**
- `{{ERROR_TITLE}}`: Page title, usually the HTTP status code [src/browser/pages/error.html:14]().
- `{{ERROR_HEADER}}`: Large centered status code [src/browser/pages/error.html:27]().
- `{{ERROR_BODY}}`: Detailed error message [src/browser/pages/error.html:28]().
- `{{TO}}`: Return link target path [src/browser/pages/error.html:30]().

Sources: [src/browser/pages/error.html:1-35](), [src/common/http.ts:16-25]()

### Error Page Styling
The error page styling emphasizes the status code and provides a clear path back to the application.

- `.error-display`: Flex container for error content [src/browser/pages/error.html:26]().
- `.links`: Navigation container containing the "go home" link [src/browser/pages/error.html:29-31]().

Sources: [src/browser/pages/error.html:1-35]()

## Asset Integration and PWA Support

code-server UI pages integrate various assets for branding and Progressive Web App (PWA) support.

**Diagram: UI Entity and Asset Relationship**

```mermaid
graph LR
    subgraph "Code Entities"
        Router["src/node/routes/logout.ts"]
        SWorker["src/browser/serviceWorker.ts"]
        IconGen["ci/dev/gen_icons.sh"]
    end

    subgraph "UI Pages"
        LoginHTML["login.html"]
        ErrorHTML["error.html"]
    end

    subgraph "Static Assets"
        Favicon["favicon.ico"]
        FaviconSVG["favicon-dark-support.svg"]
        PWA192["pwa-icon-192.png"]
        PWA512["pwa-icon-512.png"]
    end

    Router -->|"Clears Cookies"| LoginHTML
    SWorker -->|"Recognized PWA"| LoginHTML
    IconGen -->|"Generates"| Favicon
    IconGen -->|"Generates"| FaviconSVG
    IconGen -->|"Generates"| PWA192
    IconGen -->|"Generates"| PWA512

    LoginHTML --> FaviconSVG
    LoginHTML --> PWA192
    ErrorHTML --> FaviconSVG
```

**Icons and Media:**
- Icons are generated from a single `favicon.svg` using `convert` and `magick` commands in `gen_icons.sh` [ci/dev/gen_icons.sh:6-48]().
- `favicon-dark-support.svg` includes a media query to support dark mode icons by filling the path with white when `prefers-color-scheme: dark` is active [ci/dev/gen_icons.sh:45-47]().
- PWA icons are provided in 192x192 and 512x512 sizes, with maskable variants supported during generation [ci/dev/gen_icons.sh:25-40]().

**Service Worker:**
- A service worker is registered to enable PWA features, including a no-op `fetch` handler required for PWA recognition [src/browser/serviceWorker.ts:10-12]().

Sources: [ci/dev/gen_icons.sh:1-50](), [src/browser/serviceWorker.ts:1-12](), [src/browser/pages/login.html:15-19]()

## Security and Integration

**Content Security Policy (CSP):**
Both pages implement strict CSP via `<meta>` tags:
- `login.html` allows `unsafe-inline` for its location-capture script [src/browser/pages/login.html:10-12]().
- `error.html` restricts styles and scripts to `'self'` [src/browser/pages/error.html:9-12]().

**Authentication Integration:**
The logout process is handled by `src/node/routes/logout.ts`, which clears the session cookie using `res.clearCookie` and redirects the user back to the login page or a specified path [src/node/routes/logout.ts:7-13]().

**Dark Mode:**
Global styling uses `light-dark()` CSS functions to support system-level theme preferences [src/browser/pages/global.css:14-16]().

Sources: [src/browser/pages/login.html:10-12](), [src/browser/pages/error.html:9-12](), [src/node/routes/logout.ts:7-13](), [src/browser/pages/global.css:1-22]()

---

# Page: Configuration and Settings

# Configuration and Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/node/cli.ts](src/node/cli.ts)
- [src/node/entry.ts](src/node/entry.ts)
- [src/node/http.ts](src/node/http.ts)
- [src/node/i18n/index.ts](src/node/i18n/index.ts)
- [src/node/i18n/locales/en.json](src/node/i18n/locales/en.json)
- [src/node/i18n/locales/ja.json](src/node/i18n/locales/ja.json)
- [src/node/i18n/locales/th.json](src/node/i18n/locales/th.json)
- [src/node/i18n/locales/ur.json](src/node/i18n/locales/ur.json)
- [src/node/i18n/locales/zh-cn.json](src/node/i18n/locales/zh-cn.json)
- [src/node/settings.ts](src/node/settings.ts)
- [test/unit/node/http.test.ts](test/unit/node/http.test.ts)
- [test/unit/node/settings.test.ts](test/unit/node/settings.test.ts)

</details>



This document provides an overview of code-server's configuration and settings system. Configuration determines how code-server starts and operates (bind address, authentication, certificates, etc.), while settings manage persistent application state during runtime (update preferences, workspace state, etc.).

This page covers:
- **Configuration System ([Configuration System](#3.1))**: Three-tier precedence (CLI > config file > env vars), argument parsing, and available options.
- **Settings Persistence ([Settings Persistence](#3.2))**: The `SettingsProvider` class for JSON-based settings storage.
- **Internationalization ([Internationalization](#3.3))**: Display language configuration and custom string loading via the `i18next` library.

For the application entry point and initialization flow, see [Application Entry Point and Initialization](2.1). For authentication specifics, see [Authentication and Security](2.5).

## Configuration System Overview

code-server uses a three-tier configuration precedence system implemented in [src/node/cli.ts](). The `parse()` function handles CLI argument parsing [src/node/cli.ts:353](), `readConfigFile()` loads YAML configuration [src/node/cli.ts:709](), and `setDefaults()` merges all sources with environment variables and defaults [src/node/cli.ts:531]().

### Configuration Processing Flow

The configuration flow produces a `DefaultedArgs` object that contains the final merged configuration. The `entry.ts` file demonstrates this flow: CLI args are parsed first, the config file is read, then both are merged with defaults [src/node/entry.ts:22-24]().

Title: Configuration Precedence Logic
```mermaid
graph TB
    subgraph "Configuration Sources (Priority Order)"
        [CLI_Flags] --> ["CLI Flags<br/>(process.argv)"]
        [YAML_File] --> ["config.yaml<br/>(~/.config/code-server/)"]
        [ENV_Vars] --> ["Environment Variables<br/>(process.env)"]
        [Defaults] --> ["Defaults<br/>(setDefaults)"]
    end
    
    subgraph "Processing Functions"
        ["parse(argv)"] --> [PARSE_FN]
        ["readConfigFile(path)"] --> [READ_FN]
        ["setDefaults(cliArgs, configArgs)"] --> [MERGE_FN]
    end
    
    subgraph "Result Types"
        [USER_ARGS] --> ["UserProvidedArgs"]
        [CONFIG_ARGS] --> ["ConfigArgs"]
        [FINAL_ARGS] --> ["DefaultedArgs"]
    end
    
    [CLI_Flags] --> [PARSE_FN]
    [YAML_File] --> [READ_FN]
    
    [PARSE_FN] --> [USER_ARGS]
    [READ_FN] --> [CONFIG_ARGS]
    
    [USER_ARGS] --> [MERGE_FN]
    [CONFIG_ARGS] --> [MERGE_FN]
    [ENV_Vars] --> [MERGE_FN]
    [Defaults] --> [MERGE_FN]
    
    [MERGE_FN] --> [FINAL_ARGS]
```

| Priority | Source | Parsed By | Example |
|----------|--------|-----------|---------|
| 1 (Highest) | CLI flags | `parse(process.argv.slice(2))` | `--bind-addr 0.0.0.0:8080` |
| 2 | config.yaml | `readConfigFile(cliArgs.config)` | `bind-addr: 127.0.0.1:8080` |
| 3 | Environment | `setDefaults()` checks `process.env` | `PASSWORD=secret` |
| 4 (Lowest) | Defaults | `setDefaults()` assigns defaults | `host: "localhost", port: 8080` |

**Sources:** [src/node/cli.ts:353-675](), [src/node/entry.ts:22-24]()

## Configuration File System

The `readConfigFile()` function in [src/node/cli.ts:709-734]() creates a default `config.yaml` if it doesn't exist, then parses it using the `js-yaml` library. The file location is determined by checking the `--config` flag, the `CODE_SERVER_CONFIG` environment variable, or defaulting to `paths.config` from [src/node/util.ts:52-87]().

Title: Configuration File Resolution and Loading
```mermaid
graph TB
    subgraph "Location Resolution"
        [ARG_CFG] --> ["--config flag"]
        [ENV_CFG] --> ["$CODE_SERVER_CONFIG"]
        [DEF_CFG] --> ["paths.config<br/>(~/.config/code-server)"]
    end
    
    subgraph "File Operations"
        [EXISTS_CHK] --> ["Check if file exists"]
        [CREATE_FN] --> ["defaultConfigFile(password)<br/>cli.ts:692"]
        [WRITE_OP] --> ["fs.writeFile with flag:'wx'"]
        [READ_OP] --> ["fs.readFile"]
        [PARSE_CFG] --> ["parseConfigFile(content, path)<br/>cli.ts:740"]
    end
    
    subgraph "Parsing"
        [YAML_LOAD] --> ["load(configFile) from js-yaml"]
        [CONVERT_FN] --> ["Convert to CLI format"]
        [PARSE_ARGS] --> ["parse(configFileArgv)"]
    end
    
    [ARG_CFG] --> [EXISTS_CHK]
    [ENV_CFG] --> [EXISTS_CHK]
    [DEF_CFG] --> [EXISTS_CHK]
    
    [EXISTS_CHK] -->|"ENOENT"| [CREATE_FN]
    [EXISTS_CHK] -->|"exists"| [READ_OP]
    [CREATE_FN] --> [WRITE_OP]
    [WRITE_OP] --> [READ_OP]
    
    [READ_OP] --> [PARSE_CFG]
    [PARSE_CFG] --> [YAML_LOAD]
    [YAML_LOAD] --> [CONVERT_FN]
    [CONVERT_FN] --> [PARSE_ARGS]
```

**Available Configuration Options**

The `options` object in [src/node/cli.ts:147-318]() defines all valid configuration keys. For details, see [Configuration System](#3.1).

| Key | Type | Environment Variable | Description |
|-----|------|---------------------|-------------|
| `bind-addr` | string | `PORT`, `CODE_SERVER_HOST` | Address to bind to in host:port format |
| `auth` | `AuthType` enum | - | Authentication type: `password` or `none` |
| `password` | string | `PASSWORD` | Password for authentication (config/env only) |
| `hashed-password` | string | `HASHED_PASSWORD` | Argon2-hashed password |
| `cert` | `OptionalString` | - | Path to TLS certificate |
| `log` | `LogLevel` enum | `LOG_LEVEL` | Logging level: trace, debug, info, warn, error |

**Sources:** [src/node/cli.ts:147-318](), [src/node/cli.ts:709-734](), [src/node/util.ts:52-87]()

## Settings Persistence

The `SettingsProvider<T>` class in [src/node/settings.ts:10-42]() manages JSON-based persistent settings storage, separate from the configuration system. It is used for runtime state like update preferences and query parameters that need to persist across restarts.

Title: SettingsProvider Data Flow
```mermaid
graph TB
    subgraph "SettingsProvider Class"
        [CTOR_FN] --> ["constructor(settingsPath: string)"]
        [READ_SET] --> ["read(): Promise<T>"]
        [WRITE_SET] --> ["write(settings: Partial<T>)"]
    end
    
    subgraph "Storage Implementation"
        [PATH_REF] --> ["this.settingsPath"]
        [FS_READ] --> ["fs.readFile(path, 'utf8')"]
        [FS_WRITE] --> ["fs.writeFile(path, json, 'utf8')"]
        [JSON_PARSE] --> ["JSON.parse(content)"]
        [JSON_STR] --> ["JSON.stringify(merged, null, 2)"]
    end
    
    subgraph "Settings Types"
        [CODER_SET] --> ["CoderSettings interface"]
        [UPDATE_SET] --> ["UpdateSettings interface"]
        [QUERY_SET] --> ["query?: qs.ParsedQs"]
    end
    
    [CTOR_FN] --> [PATH_REF]
    [READ_SET] --> [FS_READ]
    [FS_READ] --> [JSON_PARSE]
    
    [WRITE_SET] --> [READ_SET]
    [READ_SET] --> [CODER_SET]
    [WRITE_SET] --> [JSON_STR]
    [JSON_STR] --> [FS_WRITE]
    
    [CODER_SET] --> [UPDATE_SET]
    [CODER_SET] --> [QUERY_SET]
```

The `SettingsProvider` is instantiated and attached to the Express request object [src/node/http.ts:41](), allowing routes to persist user state. For details, see [Settings Persistence](#3.2).

**Sources:** [src/node/settings.ts:10-42](), [src/node/http.ts:35-46]()

## Environment Variables

Environment variables are processed in [src/node/cli.ts:531-675]() within `setDefaults()`. They have lower precedence than CLI flags and config file values but higher than hardcoded defaults.

| Variable | Code Reference | Effect |
|----------|--------------|--------|
| `PASSWORD` | [src/node/cli.ts:603]() | Sets `args.password` |
| `HASHED_PASSWORD` | [src/node/cli.ts:620]() | Sets `args["hashed-password"]` |
| `LOG_LEVEL` | [src/node/cli.ts:552]() | Sets logging verbosity |
| `PORT` | [src/node/cli.ts:805]() | Overrides port in bind-addr |

**Security Note:** Sensitive variables like `PASSWORD` and `HASHED_PASSWORD` are deleted from `process.env` after processing to prevent child processes from accessing them [src/node/cli.ts:644-647]().

**Sources:** [src/node/cli.ts:531-675](), [src/node/cli.ts:805-807]()

## Debug and Logging Configuration

Logging is configured through the `log` option and `verbose` flag, processed in [src/node/cli.ts:547-584](). The logging system uses the `@coder/logger` library [src/node/cli.ts:1]() and supports multiple verbosity levels defined in the `LogLevel` enum [src/node/cli.ts:22-28]().

| Level | CLI | Use Case |
|-------|-----|----------|
| Trace | `--log trace` or `--verbose` | Maximum detail debugging |
| Debug | `--log debug` | Troubleshooting |
| Info | (default) | Normal operation |

The `setDefaults()` function synchronizes the log level across the application and the environment [src/node/cli.ts:563-584]().

**Sources:** [src/node/cli.ts:22-28](), [src/node/cli.ts:547-584]()

## Internationalization

code-server supports UI internationalization via `i18next` [src/node/i18n/index.ts:2](). The `locale` flag [src/node/cli.ts:215]() sets the display language. Users can load custom strings using the `i18n` flag [src/node/cli.ts:99](), which triggers `loadCustomStrings()` [src/node/i18n/index.ts:27](). For details, see [Internationalization](#3.3).

**Sources:** [src/node/cli.ts:99](), [src/node/cli.ts:215-222](), [src/node/i18n/index.ts:27-48]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/FAQ.md](docs/FAQ.md)
- [docs/guide.md](docs/guide.md)
- [docs/ipad.md](docs/ipad.md)
- [docs/triage.md](docs/triage.md)
- [src/node/cli.ts](src/node/cli.ts)
- [src/node/entry.ts](src/node/entry.ts)
- [src/node/http.ts](src/node/http.ts)
- [test/unit/node/http.test.ts](test/unit/node/http.test.ts)

</details>



This document covers code-server's configuration system, which uses a three-tier precedence hierarchy: CLI flags override config file values, which override environment variables. It explains available configuration options, how they are parsed, and how defaults are applied. For information about runtime settings management, see page 3.2. For deployment-specific configuration patterns, see page 5.1.

## Configuration Sources and Precedence

Code-server uses a multi-layered configuration system that combines CLI arguments, configuration files, and environment variables with a clear precedence hierarchy.

### Configuration Loading Flow

The entry point for configuration resolution is in `src/node/entry.ts`, which orchestrates parsing and merging. The `entry()` function first parses raw CLI arguments, then reads the configuration file, and finally merges them with environment variables and defaults using `setDefaults()`.

**Configuration Resolution Pipeline**

```mermaid
flowchart TD
    A["process.argv"] --> B["parse()"]
    B --> C["UserProvidedArgs"]
    
    D["config file path"] --> E["readConfigFile()"]
    E --> F["ConfigArgs"]
    
    C --> G["setDefaults()"]
    F --> G
    H["Environment Variables"] --> G
    
    G --> I["DefaultedArgs"]
    
    I --> J["bindAddrFromAllSources()"]
    I --> K["Password Resolution"]
    I --> L["Path Resolution"]
    
    J --> M["Final Configuration"]
    K --> M
    L --> M
```

Sources: [src/node/entry.ts:22-24](), [src/node/cli.ts:515-645]()

### Precedence Hierarchy

The configuration system follows a strict three-tier precedence model where CLI flags have the highest priority, followed by config file values, and finally environment variables. Built-in defaults are applied only when no other source provides a value.

**Precedence Layers**

```mermaid
graph TD
    A["CLI Arguments<br/>(Highest Priority)"] --> B["Configuration File<br/>(Middle Priority)"]
    B --> C["Environment Variables<br/>(Lower Priority)"]
    C --> D["Built-in Defaults<br/>(Lowest Priority)"]
    
    A -.->|"overrides"| B
    B -.->|"overrides"| C  
    C -.->|"overrides"| D
    
    E["Example:<br/>--port 3000"] -.-> A
    F["Example:<br/>port: 8080"] -.-> B
    G["Example:<br/>PORT=9000"] -.-> C
    H["Example:<br/>default: 8080"] -.-> D
```

Sources: [src/node/cli.ts:531-532](), [docs/FAQ.md:76-78]()

## CLI Argument Structure

The CLI argument system is built around several key interfaces and parsing logic that handles both code-server specific options and VS Code options.

### Argument Interface Hierarchy

The `UserProvidedArgs` interface contains flags unique to code-server, while `UserProvidedCodeArgs` contains flags passed through to the VS Code engine. The `DefaultedArgs` interface represents the final resolved state where mandatory fields are guaranteed to be present.

**Configuration Data Entities**

```mermaid
classDiagram
    class UserProvidedArgs {
        +config?: string
        +auth?: AuthType
        +password?: string
        +bind-addr?: string
        +cert?: OptionalString
        +_?: string[]
    }
    
    class UserProvidedCodeArgs {
        +user-data-dir?: string
        +extensions-dir?: string
        +install-extension?: string[]
        +locale?: string
    }
    
    class DefaultedArgs {
        +auth: AuthType
        +host: string
        +port: number
        +verbose: boolean
        +usingEnvPassword: boolean
    }
    
    UserProvidedArgs --|> UserProvidedCodeArgs
    DefaultedArgs --|> ConfigArgs
    ConfigArgs --|> UserProvidedArgs
```

Sources: [src/node/cli.ts:67-99](), [src/node/cli.ts:492-508]()

### Option Definition System

The options are defined using a type-safe `Options<T>` system in `src/node/cli.ts` with metadata for parsing and help generation. The `options` constant [src/node/cli.ts:147]() maps every valid flag to an `Option` object containing its type and description.

**Parsing Logic Flow**

```mermaid
graph LR
    A["options object"] --> B["Option<T>"]
    B --> C["type: OptionType"]
    B --> D["description?: string"]
    B --> E["short?: string"]
    B --> F["path?: boolean"]
    
    G["parse()"] --> H["Argument Validation"]
    H --> I["Type Conversion"]
    I --> J["Path Resolution"]
```

Sources: [src/node/cli.ts:142-306](), [src/node/cli.ts:341-473]()

## Configuration File Format

Code-server uses YAML configuration files that map directly to CLI flags. By default, it looks for `~/.config/code-server/config.yaml`.

### File Location Resolution

The `readConfigFile()` function [src/node/cli.ts:679]() determines which file to load based on CLI flags, environment variables, or standard XDG paths.

**Config Path Resolution**

```mermaid
flowchart TD
    A["readConfigFile()"] --> B{config path provided?}
    B -->|Yes| C["Use provided path"]
    B -->|No| D{CODE_SERVER_CONFIG set?}
    D -->|Yes| E["Use env var path"]
    D -->|No| F["Use default path"]
    F --> G["~/.config/code-server/config.yaml"]
    
    C --> H["Load/Create File"]
    E --> H
    G --> H
    
    H --> I["parseConfigFile()"]
    I --> J["ConfigArgs"]
```

Sources: [src/node/cli.ts:679-704](), [docs/FAQ.md:79-82]()

### Configuration File Processing

The system converts YAML configuration into an internal argument array to reuse the standard `parse()` logic. The `parseConfigFile()` function [src/node/cli.ts:710]() iterates through the YAML keys and formats them as `--key=value` strings.

**YAML to CLI Conversion**

```mermaid
sequenceDiagram
    participant CF as Config File
    participant YP as YAML Parser
    participant AC as Arg Converter
    participant P as Parser
    
    CF->>YP: Read YAML content
    YP->>AC: Parsed config object
    AC->>AC: Convert to --flag=value format
    AC->>P: Converted argv array
    P->>P: parse() with configFile flag
```

Sources: [src/node/cli.ts:710-741](), [src/node/cli.ts:724-736]()

## Environment Variables

Environment variables provide an additional configuration layer. Sensitive values like passwords are deleted from `process.env` after loading in `setDefaults()` to prevent leaking to child processes [src/node/cli.ts:614-617]().

### Environment Variable Categories

| Category | Variables | Purpose |
|----------|-----------|---------|
| **Authentication** | `PASSWORD`, `HASHED_PASSWORD` | Secure credential injection [src/node/cli.ts:587-617]() |
| **Network** | `PORT`, `CODE_SERVER_HOST` | Network configuration [src/node/cli.ts:784-795]() |
| **Logging** | `LOG_LEVEL` | Runtime logging control [src/node/cli.ts:544-550]() |
| **Paths** | `CODE_SERVER_CONFIG`, `XDG_*` | File system paths [src/node/cli.ts:680](), [src/node/util.ts:59-87]() |
| **Features** | `CS_DISABLE_FILE_DOWNLOADS`, `CS_DISABLE_PROXY` | Feature toggles [src/node/cli.ts:187](), [src/node/cli.ts:202]() |
| **Session** | `CODE_SERVER_COOKIE_SUFFIX` | Cookie collision prevention [src/node/cli.ts:181]() |

Sources: [src/node/cli.ts:587-617](), [src/node/cli.ts:768-780]()

## Configuration Categories

### Authentication Configuration

Authentication can be set to `password` or `none` [src/node/cli.ts:13-16](). If `password` is used, code-server supports plain text, SHA256 (legacy), or Argon2 hashes. The resolution logic in `setDefaults` determines if a password was provided via environment variables to set the `usingEnvPassword` flag [src/node/cli.ts:611]().

**Auth Resolution**

```mermaid
graph TD
    A["AuthType"] --> B["password"]
    A --> C["none"]
    
    D["Password Sources"] --> E["--password (config only)"]
    D --> F["PASSWORD env var"]
    D --> G["--hashed-password (config only)"]
    D --> H["HASHED_PASSWORD env var"]
    
    I["PasswordMethod"] --> J["PLAIN_TEXT"]
    I --> K["SHA256"]
    I --> L["ARGON2"]
```

Sources: [src/node/cli.ts:13-16](), [src/node/cli.ts:387-397](), [src/node/util.ts:177-201]()

### Network Configuration

Network binding is handled by `bindAddrFromAllSources()` [src/node/cli.ts:784](), which resolves the host and port from various sources including the deprecated `--host` and `--port` flags. It prioritizes the `--bind-addr` flag if provided.

**Network Binding Priority**

```mermaid
graph LR
    A["bindAddrFromAllSources()"] --> B["Default: localhost:8080"]
    
    C["--bind-addr"] --> A
    D["--host (deprecated)"] --> A
    E["--port (deprecated)"] --> A
    F["CODE_SERVER_HOST env"] --> A
    G["PORT env"] --> A
    
    H["--socket"] --> I["Unix Socket Mode"]
    J["--socket-mode"] --> I
```

Sources: [src/node/cli.ts:784-795](), [src/node/cli.ts:214-229]()

## Default Value Resolution

### Path Resolution System

Code-server calculates platform-specific paths for data and configuration using `paths` utility [src/node/util.ts:59](). The `setDefaults()` function ensures that if a `user-data-dir` is not provided, it defaults to the standard data path.

**Path Defaults Flow**

```mermaid
flowchart TD
    A["setDefaults()"] --> B{user-data-dir set?}
    B -->|No| C["paths.data"]
    B -->|Yes| D["Use provided path"]
    
    C --> E["getEnvPaths()"]
    E --> F["Platform-specific paths"]
    
    G["extensions-dir"] --> H["user-data-dir/extensions"]
    I["session-socket"] --> J["user-data-dir/code-server-ipc.sock"]
    
    D --> H
    D --> J
```

Sources: [src/node/cli.ts:518-529](), [src/node/util.ts:59-87]()

### Certificate Generation

If TLS is enabled but no certificate is provided (i.e., `cert.value` is undefined), `generateCertificate()` [src/node/util.ts:89]() creates a self-signed certificate in the data directory.

**Certificate Lifecycle**

```mermaid
sequenceDiagram
    participant SD as setDefaults()
    participant GC as generateCertificate()
    participant FS as File System
    
    SD->>SD: Check if cert.value empty
    SD->>GC: Generate for cert-host
    GC->>FS: Check existing cert files
    FS-->>GC: Files missing
    GC->>GC: Create self-signed cert
    GC->>FS: Write cert and key files
    GC-->>SD: Return file paths
```

Sources: [src/node/cli.ts:579-585](), [src/node/util.ts:89-132]()

This configuration system provides a flexible and comprehensive approach to customizing code-server behavior while maintaining clear precedence rules and type safety throughout the parsing and resolution process.

---

# Page: Settings Persistence

# Settings Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [patches/keepalive.diff](patches/keepalive.diff)
- [src/node/settings.ts](src/node/settings.ts)
- [src/node/update.ts](src/node/update.ts)
- [test/unit/node/settings.test.ts](test/unit/node/settings.test.ts)

</details>



Settings persistence in code-server manages two distinct categories of configuration data: code-server-specific settings (via `SettingsProvider`) and VS Code user settings (patched to use disk storage). This system ensures that user preferences, workspace state, and other configuration data persist across browser sessions and server restarts.

For command-line configuration and environment variables, see [Configuration System](3.1). For internationalization settings, see [Internationalization](3.3).

## Overview: Two Storage Systems

code-server implements two separate persistence mechanisms:

**Persistence Architecture**
```mermaid
graph TB
    subgraph "code-server Settings (Node.js)"
        CS["SettingsProvider&lt;CoderSettings&gt;"]
        CSF["user-data-dir/coder.json"]
        CS --> CSF
    end
    
    subgraph "VS Code Settings (Patched)"
        VSS["VS Code Settings Service"]
        VSSF["user-data-dir/User/settings.json"]
        VSS --> VSSF
    end
    
    subgraph "Browser Storage (Original VS Code Web)"
        BS["localStorage / IndexedDB"]
        BS -.->|"patched to redirect to disk"| VSSF
    end
    
    "HTTP Request Handler" --> CS
    "VS Code Workbench" --> VSS
    
    style BS stroke-dasharray: 5 5
```

| Storage Type | Purpose | Location | Managed By |
|--------------|---------|----------|------------|
| code-server Settings | Update checks, workspace state, query params | `coder.json` in user data dir | `SettingsProvider` |
| VS Code Settings | User preferences, extensions, workspace config | `settings.json` in user data dir | VS Code (patched) |
| Browser Storage | (Unused - patched out) | N/A | N/A |

Sources: [src/node/settings.ts:10-42](), [src/node/update.ts:22-36](), [patches/keepalive.diff:1-15]()

## SettingsProvider: code-server Settings

The `SettingsProvider<T>` class manages code-server-specific configuration stored in JSON files. It provides type-safe operations with graceful error handling.

### SettingsProvider Class Structure

**Code Entity: SettingsProvider**
```mermaid
classDiagram
    class SettingsProvider~T~ {
        -string settingsPath
        +constructor(settingsPath)
        +read() Promise~T~
        +write(settings: Partial~T~) Promise~void~
    }
    
    class CoderSettings {
        +update: UpdateSettings
        +query?: ParsedQs
    }
    
    class UpdateSettings {
        +update: object
        +checked: number
        +version: string
    }
    
    SettingsProvider~T~ ..> CoderSettings : instantiated with
    CoderSettings --> UpdateSettings : extends/contains
```

Sources: [src/node/settings.ts:10-42](), [src/node/settings.ts:44-56]()

### SettingsProvider Operations

| Method | Purpose | Error Handling |
|--------|---------|----------------|
| `read()` | Load settings from JSON file | Returns `{}` on `ENOENT`, logs warnings for other errors [src/node/settings.ts:17-27]() |
| `write(settings)` | Shallow merge with existing settings, then write | Logs warnings on failure, fails gracefully [src/node/settings.ts:33-41]() |

#### Read Operation Flow

```mermaid
sequenceDiagram
    participant C as "Express Request / UpdateProvider"
    participant SP as "SettingsProvider"
    participant FS as "fs.promises"
    
    C->>SP: read()
    SP->>FS: readFile(settingsPath, 'utf8')
    alt File exists and valid
        FS-->>SP: JSON string
        SP->>SP: JSON.parse(raw)
        SP-->>C: Parsed settings
    else ENOENT (file missing)
        FS-->>SP: error.code = 'ENOENT'
        SP-->>C: {} (empty object)
    else Parse error / Permission
        FS-->>SP: error
        SP->>SP: logger.warn(error.message)
        SP-->>C: {} (empty object)
    end
```

Sources: [src/node/settings.ts:17-31]()

#### Write Operation Flow

Settings are shallow-merged using the spread operator, meaning nested objects (like `update`) are replaced entirely rather than deep-merged.

```mermaid
sequenceDiagram
    participant C as "Express Request / UpdateProvider"
    participant SP as "SettingsProvider"
    participant FS as "fs.promises"
    
    C->>SP: write({update: {...}})
    SP->>SP: oldSettings = await read()
    SP->>SP: nextSettings = {...oldSettings, ...settings}
    SP->>FS: writeFile(path, JSON.stringify(nextSettings))
    alt Write successful
        FS-->>SP: success
        SP-->>C: void
    else Write failed
        FS-->>SP: error
        SP->>SP: logger.warn(error.message)
        SP-->>C: void (silent)
    end
```

Sources: [src/node/settings.ts:33-41]()

### CoderSettings Schema

The `CoderSettings` interface defines code-server-specific configuration:

| Field | Type | Purpose | Written By |
|-------|------|---------|------------|
| `update.checked` | `number` | Last update check timestamp | `UpdateProvider` [src/node/update.ts:59]() |
| `update.version` | `string` | Latest known version from GitHub | `UpdateProvider` [src/node/update.ts:59]() |
| `query` | `ParsedQs?` | Last opened workspace/folder query | VS Code Router |

Sources: [src/node/settings.ts:44-56](), [src/node/update.ts:10-13]()

## Update State Persistence

The `UpdateProvider` utilizes `SettingsProvider<UpdateSettings>` to cache update information, preventing excessive requests to the update server.

**Code Entity: UpdateProvider Logic**
```mermaid
flowchart TD
    Start["UpdateProvider.getUpdate()"] --> CheckCache{"Cache expired?"}
    CheckCache -- "No" --> Return["Return cached Update"]
    CheckCache -- "Yes" --> Request["Fetch from latestUrl"]
    Request --> Save["SettingsProvider.write({update})"]
    Save --> Return
```

Sources: [src/node/update.ts:22-36](), [src/node/update.ts:51-60]()

## VS Code Settings: Browser vs Disk Storage

Standard VS Code Web stores user settings in browser storage (IndexedDB). code-server patches this to use the remote file system, ensuring settings follow the user regardless of the browser used.

### Storage Architecture Comparison

```mermaid
graph TB
    subgraph "Standard VS Code Web"
        VSW["Workbench"]
        BS["Browser Storage"]
        VSW --> BS
    end
    
    subgraph "code-server (Patched)"
        CSW["Workbench"]
        RFS["Remote File System"]
        DISK["user-data-dir/User/settings.json"]
        CSW --> RFS
        RFS --> DISK
    end
```

Sources: [patches/keepalive.diff:4-13]() *(Note: Specific storage patches are implemented in VS Code submodule via Quilt, though keepalive logic demonstrates similar node-level patching)*.

## Error Handling and Testing

### Error Resilience

Both `SettingsProvider` and the VS Code settings layer are designed to be non-blocking. If the file system is read-only or the JSON is malformed, the system logs a warning and returns an empty object, allowing the application to start with default settings.

Sources: [src/node/settings.ts:21-26](), [src/node/settings.ts:38-40]()

### Unit Testing

The `SettingsProvider` is validated via unit tests in `test/unit/node/settings.test.ts`.

| Test Case | Method | Scenario |
|-----------|--------|----------|
| `invalid JSON` | `read()` | Logs `logger.warn` when parsing fails [test/unit/node/settings.test.ts:28-33]() |
| `invalid path` | `write()` | Logs `logger.warn` with `ENOENT` when directory missing [test/unit/node/settings.test.ts:50-60]() |

Sources: [test/unit/node/settings.test.ts:7-62]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [patches/display-language.diff](patches/display-language.diff)
- [src/node/i18n/index.ts](src/node/i18n/index.ts)
- [src/node/i18n/locales/en.json](src/node/i18n/locales/en.json)
- [src/node/i18n/locales/ja.json](src/node/i18n/locales/ja.json)
- [src/node/i18n/locales/th.json](src/node/i18n/locales/th.json)
- [src/node/i18n/locales/ur.json](src/node/i18n/locales/ur.json)
- [src/node/i18n/locales/zh-cn.json](src/node/i18n/locales/zh-cn.json)

</details>



## Purpose

This document describes code-server's internationalization (i18n) system, which provides two main capabilities:

1.  **Custom String Customization**: Allows administrators to customize UI strings for branding or translation purposes via the `--i18n` flag.
2.  **Language Pack Support**: Enables VS Code language packs to work in the browser-based environment by bridging the gap between remote extensions and the web frontend.

For general configuration management, see [Configuration System](3.1). For VS Code integration details, see [VS Code Integration and Patching](2.3).

---

## System Overview

code-server's i18n system consists of two independent but complementary subsystems:

| Subsystem | Purpose | Configuration |
| :--- | :--- | :--- |
| **Custom Strings** | Customize code-server UI text (login page, welcome messages, etc.) | `--i18n` flag with JSON file |
| **Language Packs** | Full VS Code localization via language pack extensions | `--locale` flag and `argv.json` |

Both subsystems support the `{{app}}` placeholder, which can be controlled via the `--app-name` flag (defaults to "code-server").

---

## Custom String Customization

### Configuration

Custom strings are loaded and managed using the `i18next` library. The application initializes with a set of default resources for supported languages.

**Default Supported Locales**:
*   **English (Default)**: `src/node/i18n/locales/en.json` [src/node/i18n/locales/en.json:1-13]()
*   **Japanese**: `src/node/i18n/locales/ja.json` [src/node/i18n/locales/ja.json:1-13]()
*   **Thai**: `src/node/i18n/locales/th.json` [src/node/i18n/locales/th.json:1-13]()
*   **Urdu**: `src/node/i18n/locales/ur.json` [src/node/i18n/locales/ur.json:1-13]()
*   **Chinese (Simplified)**: `src/node/i18n/locales/zh-cn.json` [src/node/i18n/locales/zh-cn.json:1-13]()

### Custom String Loading

The `loadCustomStrings` function allows external JSON files to override the default translations. When a custom file is provided via the CLI, the strings are added to the `translation` bundle for all registered locales, ensuring that custom branding (like `LOGIN_TITLE`) is applied regardless of the user's language setting.

```typescript
// From src/node/i18n/index.ts
export async function loadCustomStrings(filePath: string): Promise<void> {
  const fileContent = await fs.readFile(filePath, "utf8")
  const customStringsData = JSON.parse(fileContent)

  Object.keys(defaultResources).forEach((locale) => {
    i18next.addResourceBundle(locale, "translation", customStringsData)
  })
}
```

**Sources**: [src/node/i18n/index.ts:9-25](), [src/node/i18n/index.ts:27-48]()

---

## Language Pack System Architecture

The language pack system is implemented primarily through the `patches/display-language.diff` patch, which modifies how VS Code Web handles localization. Unlike standard VS Code Web which typically uses a CDN for language packs, code-server serves them locally from the remote server.

### Language Pack Data Flow

```mermaid
graph TB
    subgraph "Configuration Sources"
        CLILocale["--locale flag"]
        ArgvJSON["argv.json<br/>~/.config/code-server/User/"]
        Cookie["Cookie: vscode.nls.locale"]
        AcceptLang["Accept-Language header"]
    end
    
    subgraph "Locale Resolution [WebClientServer]"
        GetLocale["getLocaleFromConfig()<br/>remoteLanguagePacks.ts"]
        LocalePrecedence["Precedence:<br/>1. CLI<br/>2. argv.json<br/>3. Cookie<br/>4. Header"]
    end
    
    subgraph "Language Pack Loading [Server-Side]"
        GetNLS["getNLSConfiguration()<br/>remoteLanguagePacks.ts"]
        LangPackFiles["Language Pack Extensions<br/>(messages.json)"]
        GenNLS["getBrowserNLSConfiguration()"]
    end
    
    subgraph "Browser Delivery"
        NLSFile["nls.messages.js<br/>(Generated global variables)"]
        RemoteResource["vscode-remote-resource<br/>endpoint"]
        VSCodeLoader["VS Code Loader<br/>(Reads global vars)"]
    end
    
    CLILocale --> LocalePrecedence
    ArgvJSON --> GetLocale
    Cookie --> LocalePrecedence
    AcceptLang --> LocalePrecedence
    GetLocale --> LocalePrecedence
    
    LocalePrecedence --> GetNLS
    GetNLS --> LangPackFiles
    LangPackFiles --> GenNLS
    
    GenNLS --> NLSFile
    NLSFile --> RemoteResource
    RemoteResource --> VSCodeLoader
```

**Sources**: [patches/display-language.diff:44-71](), [patches/display-language.diff:76-86]()

---

## Language Pack Support

### Locale Detection

code-server determines the locale through a precedence chain. The function `getLocaleFromConfig` reads the `argv.json` file from the user's data directory, which is the standard location for VS Code configuration.

**Implementation Detail**: `getLocaleFromConfig` utilizes `stripComments` to handle JSON files that contain comments (common in VS Code configuration files) before parsing.

**Sources**: [patches/display-language.diff:76-86](), [patches/display-language.diff:91-113]()

### Language Pack Loading Flow

When a non-English locale is requested, code-server generates a shim file to inject translations into the browser's global scope.

```mermaid
sequenceDiagram
    participant Browser
    participant WebClientServer
    participant getNLS as getNLSConfiguration
    participant getBrowserNLS as getBrowserNLSConfiguration
    participant FS as File System
    
    Browser->>WebClientServer: HTTP Request
    WebClientServer->>WebClientServer: Determine locale
    WebClientServer->>getBrowserNLS: getBrowserNLSConfiguration(locale, userDataPath)
    
    alt Locale is English
        getBrowserNLS-->>WebClientServer: Empty string (use fallback)
    else Non-English locale
        getBrowserNLS->>getNLS: getNLSConfiguration(locale, userDataPath)
        getNLS->>FS: Read language pack messages.json
        FS-->>getNLS: Translation data
        getNLS-->>getBrowserNLS: messagesFile path
        
        alt nls.messages.js exists
            getBrowserNLS-->>WebClientServer: Return existing file path
        else Generate new file
            getBrowserNLS->>FS: Read messages.json
            FS-->>getBrowserNLS: JSON content
            getBrowserNLS->>getBrowserNLS: Generate JS shim
            getBrowserNLS->>FS: Write nls.messages.js
            getBrowserNLS-->>WebClientServer: Return file path
        end
    end
    
    WebClientServer->>Browser: HTML with WORKBENCH_NLS_URL
    Browser->>WebClientServer: Request nls.messages.js
    WebClientServer->>Browser: Serve nls.messages.js
```

**Sources**: [patches/display-language.diff:122-151](), [patches/display-language.diff:57-71]()

### Browser NLS Configuration Generation

The function `getBrowserNLSConfiguration` handles the conversion of extension-based translation files into browser-loadable scripts.

1.  It resolves the language pack via `getNLSConfiguration`.
2.  It generates a file named `nls.messages.js` in the language pack's directory if it doesn't already exist.
3.  The file content sets `globalThis._VSCODE_NLS_MESSAGES` and `globalThis._VSCODE_NLS_LANGUAGE`.

**Sources**: [patches/display-language.diff:146-151]()

---

## Remote Language Pack Service Integration

The `patches/display-language.diff` patch registers the `languagePacks` channel on the IPC server within `setupServerServices`. This allows the frontend to communicate with the `ILanguagePackService` on the server using a `ProxyChannel`.

```mermaid
graph LR
    subgraph "Browser Context"
        WebLangPack["WebLanguagePacksService"]
    end
    
    subgraph "Remote Server [serverServices.ts]"
        RemoteAgent["Remote Agent Connection"]
        LangPackChannel["'languagePacks' IPC Channel"]
        ServerLangPack["ILanguagePackService"]
    end
    
    WebLangPack -->|ProxyChannel| RemoteAgent
    RemoteAgent -->|IPC| LangPackChannel
    LangPackChannel --> ServerLangPack
```

**Sources**: [patches/display-language.diff:16-27]()

---

## Key Files and Classes

| File/Class | Purpose | Location |
| :--- | :--- | :--- |
| `i18next` | The primary library used for code-server specific translations. | [src/node/i18n/index.ts:2]() |
| `loadCustomStrings` | Loads and applies custom string overrides from a JSON file. | [src/node/i18n/index.ts:27-48]() |
| `getLocaleFromConfig` | Parses `argv.json` to find the user's preferred locale. | [patches/display-language.diff:76-86]() |
| `getBrowserNLSConfiguration` | Generates the `nls.messages.js` shim for the browser. | [patches/display-language.diff:122-151]() |
| `getNLSConfiguration` | Resolves the NLS configuration and handles caching. | [patches/display-language.diff:57-71]() |
| `stripComments` | Utility to remove comments from JSON configuration files. | [patches/display-language.diff:91-113]() |

---

## UI Customization Capabilities

Beyond simple translations, code-server patches several VS Code components to provide a customized experience:

*   **Login Page Strings**: Managed via `src/node/i18n/locales/*.json`, covering titles, password prompts, and error messages. [src/node/i18n/locales/en.json:1-13]()
*   **VS Code Settings**: The `argv.json` location is patched to use `appSettingsHome` instead of the default VS Code data folder. [patches/display-language.diff:35-41]()
*   **Extension Cleaning**: The remote extensions scanner is patched to clean up the extensions folder once extensions are ready. [patches/display-language.diff:28-30]()

**Sources**: [src/node/i18n/locales/en.json:1-13](), [patches/display-language.diff:35-41](), [patches/display-language.diff:28-30]()

---

# Page: Build and Release Process

# Build and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.gitignore](.gitignore)
- [ci/build/build-release.sh](ci/build/build-release.sh)
- [ci/build/build-vscode.sh](ci/build/build-vscode.sh)
- [ci/build/npm-postinstall.sh](ci/build/npm-postinstall.sh)
- [patches/series](patches/series)

</details>



This document describes the multi-stage build and release pipeline for code-server, covering the transformation from source code to distributable artifacts. The process compiles TypeScript, builds VS Code with patches, bundles dependencies, creates standalone releases with a bundled Node.js runtime, generates platform-specific packages, and prepares artifacts for distribution via npm, Docker, and GitHub Releases.

For information about the underlying VS Code build process and patch application, see [VS Code Build and Patching](#4.2). For details on CI/CD automation, see [CI/CD Workflows](#4.4). For distribution and publishing, see [Publishing and Distribution](#7).

## Overview

The build pipeline follows a sequential multi-stage architecture where each stage produces artifacts consumed by the next. The process is orchestrated through npm scripts defined in [package.json:11-36]() and implemented as bash scripts in the `ci/build/` directory.

### Build Pipeline Stages

```mermaid
graph TB
    subgraph Source["Source Inputs"]
        TS["TypeScript Source<br/>(src/)"]
        VSCodeSub["VS Code Submodule<br/>(lib/vscode)"]
        Patches["Quilt Patches<br/>(patches/*.diff)"]
    end
    
    subgraph BuildStage["Build Stage"]
        CompileTS["npm run build<br/>→ build-code-server.sh<br/>Output: out/"]
        BuildVSCode["npm run build:vscode<br/>→ build-vscode.sh<br/>Output: lib/vscode-reh-web-*"]
    end
    
    subgraph ReleaseStage["Release Stage"]
        BundleRelease["npm run release<br/>→ build-release.sh<br/>Output: release/"]
        CreateShrinkwrap["create_shrinkwraps()<br/>npm-shrinkwrap.json"]
    end
    
    subgraph PackageStage["Package Stage"]
        CreateArchives["npm run package<br/>→ build-packages.sh<br/>tar.gz archives"]
        CreateSysPkg["release_nfpm()<br/>deb/rpm packages"]
    end
    
    subgraph Artifacts["Distribution Artifacts"]
        NPMPkg["NPM Package<br/>(release/)"]
        StandalonePkg["Standalone Archives<br/>(release-packages/)"]
        SystemPkg["System Packages<br/>(.deb, .rpm)"]
    end
    
    TS --> CompileTS
    Patches --> BuildVSCode
    VSCodeSub --> BuildVSCode
    
    CompileTS --> BundleRelease
    BuildVSCode --> BundleRelease
    BundleRelease --> CreateShrinkwrap
    
    BundleRelease --> CreateArchives
    CreateArchives --> CreateSysPkg
    
    BundleRelease --> NPMPkg
    CreateArchives --> StandalonePkg
    CreateSysPkg --> SystemPkg
```

**Sources:** [package.json:11-36](), [ci/build/build-release.sh:1-176](), [.github/workflows/release.yaml:91-106]()

### Build Script Mapping

The build process is controlled by npm scripts that delegate to shell scripts in the `ci/build/` directory:

| npm Script | Shell Script | Purpose | Output Directory |
|------------|--------------|---------|------------------|
| `build` | `build-code-server.sh` | Compile TypeScript to JavaScript | `out/` |
| `build:vscode` | `build-vscode.sh` | Build VS Code with patches applied | `lib/vscode-reh-web-*` |
| `release` | `build-release.sh` | Bundle code-server and VS Code into NPM package | `release/` |
| `package` | `build-packages.sh` | Create platform-specific packages | `release-packages/` |

**Sources:** [package.json:11-26](), [.github/workflows/release.yaml:102-106]()

## Release Bundling Process

The core release bundling is performed by `build-release.sh`, which creates a generic NPM package structure in the `./release` directory. This package serves as the foundation for both NPM distribution and platform-specific packages.

### Release Directory Structure

```mermaid
graph TB
    subgraph ReleaseDir["release/ Directory"]
        OutDir["out/<br/>(compiled code-server)"]
        SrcBrowser["src/browser/<br/>(media, pages, HTML/CSS)"]
        LibVSCode["lib/vscode/<br/>(VS Code server)"]
        PackageJSON["package.json<br/>(merged, with commit hash)"]
        ShrinkwrapJSON["npm-shrinkwrap.json<br/>(dependency lock)"]
        PostinstallSh["postinstall.sh<br/>(npm-postinstall.sh)"]
        DocsFiles["README.md, LICENSE,<br/>ThirdPartyNotices.txt"]
    end
    
    subgraph BuildRelease["build-release.sh Functions"]
        BundleCS["bundle_code_server()"]
        BundleVS["bundle_vscode()"]
        CreateSW["create_shrinkwraps()"]
    end
    
    BundleCS --> OutDir
    BundleCS --> SrcBrowser
    BundleCS --> PackageJSON
    BundleCS --> PostinstallSh
    
    BundleVS --> LibVSCode
    
    CreateSW --> ShrinkwrapJSON
```

**Sources:** [ci/build/build-release.sh:19-54]()

### bundle_code_server Function

The `bundle_code_server()` function at [ci/build/build-release.sh:56-98]() performs these operations:

1. **Copy compiled output**: Syncs the `out/` directory containing compiled JavaScript [ci/build/build-release.sh:57-57]().
2. **Copy browser assets**: Copies media files, HTML pages, CSS, and robots.txt from `src/browser/` [ci/build/build-release.sh:60-65]().
3. **Transform package.json**: Merges the original package.json with release-specific modifications using `jq` [ci/build/build-release.sh:68-78]().
   - Removes `scripts`, `jest`, and `devDependencies` sections.
   - Adds current git commit hash to the `commit` field.
   - Adds `postinstall` script pointing to `postinstall.sh`.
4. **Copy postinstall script**: Places `ci/build/npm-postinstall.sh` as `postinstall.sh` [ci/build/build-release.sh:97-97]().
5. **Optionally copy node_modules**: If `KEEP_MODULES=1`, includes dependencies and prunes devDependencies [ci/build/build-release.sh:81-95]().

**Sources:** [ci/build/build-release.sh:56-98]()

### bundle_vscode Function

The `bundle_vscode()` function at [ci/build/build-release.sh:100-141]() bundles the VS Code server:

1. **Copy VS Code build output**: Syncs `lib/vscode-reh-web-$VSCODE_TARGET/` to `release/lib/vscode/`, excluding:
   - `.gitignore` files [ci/build/build-release.sh:110-110]().
   - `/node` directory [ci/build/build-release.sh:113-113]().
   - `node_modules` (unless `KEEP_MODULES=1`) [ci/build/build-release.sh:118-120]().

2. **Merge package.json files**: Combines VS Code remote server `package.json` with the output `package.json` [ci/build/build-release.sh:131-136]().

3. **Copy shrinkwraps**: Includes `npm-shrinkwrap.json` files for VS Code remote and extensions to ensure deterministic dependency versions [ci/build/build-release.sh:137-143]().

**Sources:** [ci/build/build-release.sh:100-143]()

### Shrinkwrap Creation

The `create_shrinkwraps()` function at [ci/build/build-release.sh:145-175]() generates `npm-shrinkwrap.json` files from `package-lock.json` files. This is necessary because `package-lock.json` files are not included when publishing to the NPM registry, but shrinkwrap files are.

```mermaid
graph LR
    subgraph Process["Shrinkwrap Generation"]
        PLRoot["package-lock.json<br/>(root)"]
        PLRemote["lib/vscode/remote/<br/>package-lock.json"]
        PLExt["lib/vscode/extensions/<br/>package-lock.json"]
    end
    
    subgraph Command["npm shrinkwrap"]
        GenRoot["npm shrinkwrap<br/>(in root)"]
        GenRemote["npm shrinkwrap<br/>(in remote/)"]
        GenExt["npm shrinkwrap<br/>(in extensions/)"]
    end
    
    subgraph Output["Shrinkwrap Files"]
        SWRoot["npm-shrinkwrap.json<br/>(root)"]
        SWRemote["npm-shrinkwrap.json<br/>(remote)"]
        SWExt["npm-shrinkwrap.json<br/>(extensions)"]
    end
    
    PLRoot --> GenRoot --> SWRoot
    PLRemote --> GenRemote --> SWRemote
    PLExt --> GenExt --> SWExt
```

The shrinkwrap ensures that the exact dependency versions used during development are also installed by end-users.

**Sources:** [ci/build/build-release.sh:145-175]()

## Postinstall Script

The `npm-postinstall.sh` script at [ci/build/npm-postinstall.sh]() runs during `npm install` and performs critical setup for the installation environment.

| Function | Purpose | Lines |
|----------|---------|-------|
| `os()` | Detect operating system (Linux, Darwin, Windows) | [ci/build/npm-postinstall.sh:6-12]() |
| `symlink()` | Create platform-appropriate symlinks (mklink on Windows, ln -s elsewhere) | [ci/build/npm-postinstall.sh:16-24]() |
| `symlink_bin_script()` | Create platform-specific bin script symlinks for `code-server` and `browser` | [ci/build/npm-postinstall.sh:29-41]() |
| `vscode_install()` | Install VS Code and extension dependencies using detected package manager | [ci/build/npm-postinstall.sh:116-132]() |

The script also validates that the Node.js version is v24 (or override with `FORCE_NODE_VERSION`) [ci/build/npm-postinstall.sh:60-77]().

**Sources:** [ci/build/npm-postinstall.sh:1-134]()

## Platform-Specific Package Creation

Platform-specific packages are created during the release workflow using a combination of npm scripts and specialized tools like `nfpm`.

### Archive and Package Creation

Standalone releases and system packages (deb/rpm) are generated during the CI process:
- **Linux Packages**: Generated using `nfpm` in the `package-linux` job [.github/workflows/release.yaml:26-133]().
- **macOS Packages**: Built in the `package-macos` job [.github/workflows/release.yaml:134-198]().
- **Standalone Archive**: A `package.tar.gz` is created for the generic NPM package [.github/workflows/release.yaml:108-109]().

**Sources:** [.github/workflows/release.yaml:106-133](), [.github/workflows/release.yaml:191-198]()

## Build Output Directories

The build process creates several output directories, which are gitignored:

```mermaid
graph TB
    subgraph Outputs["Build Outputs (.gitignore)"]
        Out["out/<br/>(compiled TypeScript)"]
        VSCodeReh["lib/vscode-reh-web-*/<br/>(built VS Code)"]
        Release["release/<br/>(NPM package bundle)"]
        ReleasePackages["release-packages/<br/>(tar.gz, deb, rpm)"]
        ReleaseGCP["release-gcp/<br/>(GCP storage structure)"]
        ReleaseImages["release-images/<br/>(Docker images)"]
    end
    
    subgraph Ignored["Also Ignored"]
        PC[".pc/<br/>(Quilt patch state)"]
        Cache[".cache, .tsbuildinfo<br/>(build caches)"]
        Coverage["coverage/<br/>(test coverage)"]
        TestResults["test/test-results/<br/>(E2E test artifacts)"]
    end
```

**Sources:** [.gitignore:1-24]()

## Environment Variables and Configuration

The build scripts respect several environment variables that control build behavior:

| Variable | Default | Purpose | Used In |
|----------|---------|---------|---------|
| `MINIFY` | `true` | Whether to minify VS Code | `build-release.sh` [ci/build/build-release.sh:11](), `build-vscode.sh` [ci/build/build-vscode.sh:7]() |
| `KEEP_MODULES` | `0` | Whether to copy node_modules to release | `build-release.sh` [ci/build/build-release.sh:17]() |
| `DEBUG` | unset | Enable verbose rsync output | `build-release.sh` [ci/build/build-release.sh:83]() |
| `VSCODE_ARCH` | auto-detected | Target architecture for VS Code build | `.github/workflows/release.yaml:51]() |
| `FORCE_NODE_VERSION` | unset | Override Node.js version check | `npm-postinstall.sh` [ci/build/npm-postinstall.sh:62]() |

**Sources:** [ci/build/build-release.sh:9-17](), [ci/build/build-vscode.sh:6-8](), [ci/build/npm-postinstall.sh:60-77](), [.github/workflows/release.yaml:43-59]()

---

# Page: Build Pipeline Overview

# Build Pipeline Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/build/build-code-server.sh](ci/build/build-code-server.sh)
- [ci/build/build-packages.sh](ci/build/build-packages.sh)
- [ci/build/clean.sh](ci/build/clean.sh)
- [ci/build/code-server.sh](ci/build/code-server.sh)
- [ci/build/nfpm.yaml](ci/build/nfpm.yaml)
- [ci/dev/watch.ts](ci/dev/watch.ts)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/node/settings.ts](src/node/settings.ts)
- [test/unit/node/settings.test.ts](test/unit/node/settings.test.ts)
- [tsconfig.json](tsconfig.json)

</details>



## Purpose and Scope

This document describes the overall build pipeline for code-server, including the sequence of build stages, npm scripts that orchestrate the build, and the types of artifacts produced. The build process transforms TypeScript source code and VS Code into distributable packages across multiple formats (npm package, standalone releases, system packages).

For details on VS Code-specific building and patch application, see [VS Code Build and Patching](#4.2). For information about packaging standalone releases and system packages, see [Release Packaging](#4.3). For CI/CD automation of these builds, see [CI/CD Workflows](#4.4).

## Build Pipeline Architecture

The code-server build pipeline consists of multiple sequential stages that transform source code into various distribution formats:

Title: Build Stage Data Flow
```mermaid
graph TD
    Source["Source Code<br/>(TypeScript in src/)"]
    VSCodeSource["VS Code Source<br/>(lib/vscode submodule)"]
    Patches["Patch Files<br/>(patches/*.diff)"]
    
    BuildCS["npm run build<br/>(build-code-server.sh)"]
    BuildVSCode["npm run build:vscode<br/>(build-vscode.sh)"]
    
    Release["npm run release<br/>(build-release.sh)"]
    ReleaseDir["./release/<br/>(NPM package structure)"]
    
    Standalone["npm run release:standalone<br/>(build-standalone-release.sh)"]
    StandaloneDir["./release-standalone/<br/>(with bundled Node.js)"]
    
    Package["npm run package<br/>(build-packages.sh)"]
    
    Archives["./release-packages/<br/>tar.gz archives"]
    SystemPkgs["./release-packages/<br/>deb/rpm packages"]
    GCP["./release-gcp/<br/>version-tagged archives"]
    
    Source --> BuildCS
    VSCodeSource --> BuildVSCode
    Patches --> BuildVSCode
    
    BuildCS --> Release
    BuildVSCode --> Release
    
    Release --> ReleaseDir
    ReleaseDir --> Standalone
    Standalone --> StandaloneDir
    
    StandaloneDir --> Package
    Package --> Archives
    Package --> SystemPkgs
    Package --> GCP
```

**Sources:** [package.json:11-36](), [ci/build/build-code-server.sh:1-17](), [ci/build/build-packages.sh:1-65]()

## NPM Scripts

The build pipeline is orchestrated through npm scripts defined in `package.json`. Each script executes a corresponding shell script in the `ci/build/` directory:

| Script | Shell Script | Purpose | Output Directory |
|--------|--------------|---------|------------------|
| `build` | `./ci/build/build-code-server.sh` | Compile TypeScript to JavaScript | `./out/` |
| `build:vscode` | `./ci/build/build-vscode.sh` | Build VS Code with patches applied | `./lib/vscode-reh-web-*/` |
| `release` | `./ci/build/build-release.sh` | Bundle code-server + VS Code into NPM package | `./release/` |
| `release:prep` | `./ci/build/release-prep.sh` | Prepare environment for release | N/A |
| `package` | `./ci/build/build-packages.sh` | Generate compressed archives and system packages | `./release-packages/` |
| `clean` | `./ci/build/clean.sh` | Remove all build artifacts | N/A |
| `watch` | `./ci/dev/watch.ts` | Development mode with hot-reloading | N/A |

**Sources:** [package.json:11-36]()

## Build Stage Dependencies

The build stages have strict dependencies and must be executed in order:

Title: Build Stage Sequence and Logic
```mermaid
graph LR
    subgraph "Stage 1: Compilation"
        CompileCS["build-code-server.sh"]
        CompileVS["build-vscode.sh"]
    end
    
    subgraph "Stage 2: Release Bundle"
        BundleRelease["build-release.sh"]
        Shrinkwrap["npm shrinkwrap"]
        BundleCS["bundle_code_server()"]
        BundleVS["bundle_vscode()"]
    end
    
    subgraph "Stage 3: Standalone"
        StandaloneScript["build-standalone-release.sh"]
        CopyNode["Copy Node.js binary"]
        InstallDeps["npm install --omit=dev"]
    end
    
    subgraph "Stage 4: Packaging"
        PackageScript["build-packages.sh"]
        CreateArchive["release_archive()"]
        CreateNFPM["release_nfpm()"]
    end
    
    CompileCS --> BundleRelease
    CompileVS --> BundleRelease
    
    BundleRelease --> Shrinkwrap
    BundleRelease --> BundleCS
    BundleRelease --> BundleVS
    
    BundleRelease --> StandaloneScript
    StandaloneScript --> CopyNode
    StandaloneScript --> InstallDeps
    
    StandaloneScript --> PackageScript
    PackageScript --> CreateArchive
    PackageScript --> CreateNFPM
```

**Sources:** [package.json:11-25](), [ci/build/build-packages.sh:19-23]()

## Stage 1: Source Compilation

The first stage compiles TypeScript source code to JavaScript and builds VS Code with applied patches.

### Code-Server Compilation

The `build` script compiles the TypeScript source in `src/` to JavaScript in `out/`:
- Runs `build-code-server.sh` which executes `tsc` [ci/build/build-code-server.sh:9]().
- Injects a Node.js shebang into `out/node/entry.js` and makes it executable [ci/build/build-code-server.sh:13-16]().
- Configuration is governed by `tsconfig.json`, targeting `es6` and outputting to `./out` [tsconfig.json:3-11]().

**Sources:** [ci/build/build-code-server.sh:1-17](), [tsconfig.json:1-30]()

## Development Mode (Watch)

For local development, `npm run watch` utilizes `ci/dev/watch.ts` to orchestrate multiple compilers in parallel.

### Watcher Implementation

The `Watcher` class manages the lifecycle of several child processes:
- `codeServer`: Runs `tsc --watch` [ci/dev/watch.ts:47]().
- `vscode`: Runs `npm run watch` in `lib/vscode` [ci/dev/watch.ts:48]().
- `vscodeWebExtensions`: Runs `npm run watch-web` in `lib/vscode` [ci/dev/watch.ts:49]().
- `webServer`: Spawns the compiled `out/node/entry.js` [ci/dev/watch.ts:33]().

When the `Watcher` detects "Finished compilation" or "Watching for file changes" in the output of the compilers, it triggers `reloadWebServer()`, which kills the existing process and spawns a new one [ci/dev/watch.ts:26-40, 90-93, 101-104]().

**Sources:** [ci/dev/watch.ts:1-143]()

## Stage 4: Release Packaging

The `build-packages.sh` script (invoked by `npm run package`) generates the final distribution artifacts from a completed release path.

### Key Operations

1.  **Release Archive**: Creates a `.tar.gz` archive of the release. On Linux, it uses `--owner=0 --group=0` for root ownership within the archive [ci/build/build-packages.sh:26-37]().
2.  **System Packages (NFPM)**: For Linux platforms, it generates `.deb` and `.rpm` packages using `nfpm` [ci/build/build-packages.sh:47-63]().
3.  **GCP Artifacts**: Copies archives into a versioned and a "latest" directory structure for cloud distribution [ci/build/build-packages.sh:39-44]().
4.  **Configuration**: The package structure is defined in `ci/build/nfpm.yaml`, which maps the binary to `/usr/bin/code-server` and installs systemd services [ci/build/nfpm.yaml:14-25]().

**Sources:** [ci/build/build-packages.sh:1-65](), [ci/build/nfpm.yaml:1-25]()

## Build Artifacts Summary

| Directory | Contents | Purpose |
|-----------|----------|---------|
| `./out/` | Compiled TypeScript (JavaScript + source maps) | Node.js server entry point [package.json:37, 94]() |
| `./lib/vscode/` | VS Code source and submodule | Source for VS Code build [ci/dev/watch.ts:17]() |
| `./release-packages/` | `.tar.gz`, `.deb`, `.rpm` files | Distribution artifacts [package.json:139-142]() |
| `./release-gcp/` | Version-tagged archives | Cloud storage distribution [ci/build/build-packages.sh:39-44]() |

**Sources:** [package.json:139-146](), [ci/build/build-packages.sh:1-65]()

## Post-Install Process

The `package.json` defines a `postinstall` script `./ci/dev/postinstall.sh` [package.json:27](). This script is responsible for setting up the environment after dependencies are installed. Additionally, `ci/dev/preinstall.js` runs before installation to perform environment checks [package.json:26]().

**Sources:** [package.json:26-27]()

---

# Page: VS Code Build and Patching

# VS Code Build and Patching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/build/build-vscode.sh](ci/build/build-vscode.sh)
- [ci/build/update-repo.sh](ci/build/update-repo.sh)
- [ci/build/update-vscode.sh](ci/build/update-vscode.sh)
- [ci/lib.sh](ci/lib.sh)
- [install.sh](install.sh)
- [patches/csp-hashes.diff](patches/csp-hashes.diff)
- [patches/display-language.diff](patches/display-language.diff)
- [patches/series](patches/series)

</details>



This document describes how code-server integrates and modifies Microsoft's VS Code through a patch-based system. It covers the VS Code submodule structure, the quilt patch management workflow, the specific patches applied, and the build process that produces the modified VS Code integrated into code-server.

## Overview

code-server does not maintain a full fork of VS Code. Instead, it includes VS Code as a Git submodule at `lib/vscode` and applies a set of patch files using the **quilt** patch management tool. This approach allows code-server to:

- Track upstream VS Code releases by updating the submodule reference. [ci/build/update-vscode.sh:31-40]()
- Maintain modifications as discrete, reviewable patches in the `patches/` directory. [patches/series:1-27]()
- Minimize merge conflicts when updating to new VS Code versions via automated patch refreshing. [ci/build/update-vscode.sh:42-53]()
- Clearly document what changes are made to VS Code for server-side operation.

The patched VS Code is then built and bundled into the code-server release artifacts. [ci/build/build-vscode.sh:4-7]()

Sources: [ci/build/update-vscode.sh:1-53](), [patches/series:1-27](), [ci/build/build-vscode.sh:1-7]()

## VS Code Submodule Structure

The VS Code submodule at `lib/vscode` points to a specific commit in the upstream `microsoft/vscode` repository. The build process detects the version from the submodule's `package.json`. [ci/lib.sh:12-14]()

### VS Code Integration Flow

```mermaid
graph TB
    subgraph "code-server Repository"
        Root["code-server root"]
        PatchDir["patches/*.diff files"]
        Submodule["lib/vscode (Git submodule)"]
    end
    
    subgraph "Upstream VS Code"
        VSCodeRepo["microsoft/vscode GitHub"]
        ReleaseBranch["release/* branch"]
    end
    
    subgraph "Build Process (ci/build/)"
        UpdateScript["update-vscode.sh"]
        BuildScript["build-vscode.sh"]
    end
    
    subgraph "Build Outputs"
        VSCodeOut["lib/vscode-reh-web-*/ (built VS Code)"]
    end
    
    VSCodeRepo --> ReleaseBranch
    ReleaseBranch --> Submodule
    Submodule --> UpdateScript
    PatchDir --> UpdateScript
    UpdateScript --> |"quilt push -a"| PatchedVSCode["Patched VS Code"]
    PatchedVSCode --> BuildScript
    BuildScript --> |"gulp core-ci"| VSCodeOut
```

Sources: [ci/lib.sh:12-14](), [ci/build/update-vscode.sh:18-29](), [ci/build/build-vscode.sh:113-114]()

## Patch Management with Quilt

code-server uses **quilt**, a patch management tool, to apply modifications to VS Code. Quilt maintains patches as a series of diff files and provides commands to apply and manage them.

### Patch Application Workflow

The `patches/series` file defines the order in which patches are applied. [patches/series:1-27]() The function `apply_patches` in `update-vscode.sh` executes `quilt push -a` to apply all patches in sequence. [ci/build/update-vscode.sh:18-29]()

```mermaid
graph LR
    subgraph "Patch Files (patches/)"
        P1["integration.diff"]
        P2["display-language.diff"]
        P3["proxy-uri.diff"]
        PN["csp-hashes.diff"]
    end
    
    subgraph "Quilt Process (update-vscode.sh)"
        Series["patches/series (order)"]
        QuiltPush["apply_patches (quilt push -a)"]
        QuiltPop["unapply_patches (quilt pop -af)"]
    end
    
    subgraph "VS Code Files"
        Original["lib/vscode (unmodified)"]
        Patched["lib/vscode (patched)"]
    end
    
    P1 --> Series
    P2 --> Series
    P3 --> Series
    PN --> Series
    
    Series --> QuiltPush
    Original --> QuiltPush
    QuiltPush --> Patched
    Patched --> QuiltPop
    QuiltPop --> Original
```

Sources: [ci/build/update-vscode.sh:5-29](), [patches/series:1-27]()

## Patch Catalog

The following table lists primary patches applied to VS Code and their technical roles:

| Patch File | Purpose | Key Code Entities / Modifications |
|:---|:---|:---|
| `display-language.diff` | Server-side language packs | Modifies `getNLSConfiguration` in `remoteLanguagePacks.ts` to use local files; registers `languagePacks` channel in `serverServices.ts`. [patches/display-language.diff:25-71]() |
| `proxy-uri.diff` | Port forwarding proxy | Implements support for `VSCODE_PROXY_URI` to allow port forwarding through the code-server proxy. [patches/series:11]() |
| `csp-hashes.diff` | Security policy | Updates Content Security Policy hashes in `index.html` and `webWorkerExtensionHostIframe.html` to allow code-server specific scripts. [patches/csp-hashes.diff:1-26]() |
| `integration.diff` | Entry point | Fundamental changes to allow VS Code to run within the code-server process. [patches/series:1]() |
| `marketplace.diff` | Extension source | Points VS Code to the Open VSX marketplace or custom extension galleries. [patches/series:4]() |

### Automated Patching: CSP Hashes
The script `update-vscode.sh` contains a specific function `update_csp` that recalculates SHA-256 hashes for inline scripts in VS Code's webview and worker templates. [ci/build/update-vscode.sh:85-107]() It uses `openssl sha256 -binary | openssl base64` to generate the hash and `sed` to update `csp-hashes.diff`. [ci/build/update-vscode.sh:68-79]()

Sources: [ci/build/update-vscode.sh:68-107](), [patches/display-language.diff:8-71]()

## Critical Build Steps

### VS Code Build Script (`build-vscode.sh`)
The build is triggered via `npm run build:vscode`. The script performs the following:

1.  **Commit Embedding**: Sets `BUILD_SOURCEVERSION` to the code-server HEAD commit so VS Code reports the correct version for caching. [ci/build/build-vscode.sh:49-50]()
2.  **Product Configuration**: Merges custom code-server settings into `product.json` using `jq`, including `dataFolderName` (set to `.code-server`) and `trustedExtensionAuthAccess`. [ci/build/build-vscode.sh:67-108]()
3.  **Compilation**: Runs `gulp core-ci` and `gulp vscode-reh-web-[target]-ci` to compile the VS Code Remote Extension Host (REH) and Web client. [ci/build/build-vscode.sh:113-114]()
4.  **Binary Patching**: Fixes paths in helper scripts (like `code-server` CLI and `browser.sh`) to ensure they point to the correct Node.js executable and root directories. [ci/build/build-vscode.sh:9-30]()

### Node.js Version Synchronization
The build system ensures the Node.js version used by code-server matches the target version expected by VS Code's remote environment. The `update_node` function reads the target version from `lib/vscode/remote/.npmrc` and updates the root `.node-version` file. [ci/build/update-vscode.sh:55-66]()

### Integrated Terminal CLI
The build process copies and fixes CLI scripts (`remote-cli/code-linux.sh`, etc.) into the built VS Code directory. [ci/build/build-vscode.sh:144-157]() This allows the `code-server` command to function within the integrated terminal for opening files and folders in the current browser instance.

Sources: [ci/build/build-vscode.sh:1-157](), [ci/build/update-vscode.sh:55-66](), [ci/lib.sh:121-124]()

---

# Page: Release Packaging

# Release Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [ci/build/build-packages.sh](ci/build/build-packages.sh)
- [ci/build/build-release.sh](ci/build/build-release.sh)
- [ci/build/clean.sh](ci/build/clean.sh)
- [ci/build/code-server.sh](ci/build/code-server.sh)
- [ci/build/nfpm.yaml](ci/build/nfpm.yaml)
- [ci/build/npm-postinstall.sh](ci/build/npm-postinstall.sh)

</details>



This document documents the build scripts and packaging systems that transform the compiled code-server and VS Code components into distributable packages. The packaging process creates multiple output formats including NPM packages, standalone archives, and platform-specific packages (deb/rpm) for various deployment scenarios.

## Overview

The build and packaging system follows a multi-stage approach that progressively transforms the built source code into various distribution formats. The process starts with compiled TypeScript output and VS Code builds, then creates a generic NPM package, and finally generates platform-specific packages and standalone releases.

## Build and Packaging Flow

The following diagram illustrates the data flow from source assets to final distribution packages.

### Build Pipeline Data Flow
```mermaid
flowchart TB
    subgraph "Input Sources"
        A["Compiled TypeScript (out/)"]
        B["VS Code Build (lib/vscode-reh-web-*)"]
        C["Source Assets (src/browser/media)"]
    end
    
    subgraph "Release Preparation [build-release.sh]"
        D["bundle_code_server()"]
        E["bundle_vscode()"]
        F["create_shrinkwraps()"]
        D --> G["Generic NPM Package (release/)"]
        E --> G
        F --> G
    end
    
    subgraph "Distribution Packages [build-packages.sh]"
        G --> H["release_archive()"]
        G --> I["release_nfpm()"]
        
        H --> J["Platform Archives (.tar.gz)"]
        I --> K["Linux Packages (.deb, .rpm)"]
    end
    
    subgraph "Post-Install [npm-postinstall.sh]"
        L["vscode_install()"]
        L --> M["VS Code Dependencies"]
        L --> N["symlink_bin_script()"]
        L --> O["Node.js Version Check"]
    end
    
    G --> L
```
Sources: [ci/build/build-release.sh:19-54](), [ci/build/build-packages.sh:9-24](), [ci/build/npm-postinstall.sh:57-91]()

## Release Preparation Script

The `build-release.sh` script serves as the primary orchestrator for creating the generic NPM package that forms the foundation for all other distribution formats.

### Core Functions and Process

The script performs several key operations to consolidate the environment:

- **Asset Bundling**: Copies compiled code from `out/` and browser assets (media, pages, CSS) from `src/browser/` into the `$RELEASE_PATH` [ci/build/build-release.sh:56-65]().
- **Package Metadata**: Uses `jq` to merge the main `package.json` with build metadata, including the `codeServerVersion` from VS Code's `product.json` and the current git commit hash [ci/build/build-release.sh:67-78](). It also injects the `postinstall` script path [ci/build/build-release.sh:73-75]().
- **VS Code Integration**: Merges the `package.json` for the VS Code remote server to include necessary dependencies for the NPM distribution and renames the package to `code-oss` to avoid scanner misidentification [ci/build/build-release.sh:129-136]().
- **Dependency Locking**: The `create_shrinkwraps` function generates `npm-shrinkwrap.json` files for the root, VS Code remote, and extensions to ensure deterministic dependency versions for end-users by capturing the currently installed `node_modules` state [ci/build/build-release.sh:145-175]().

### Release Bundling Logic
```mermaid
flowchart LR
    subgraph "build-release.sh"
        main["main()"] --> CS["bundle_code_server()"]
        main --> VS["bundle_vscode()"]
        main --> SW["create_shrinkwraps()"]
    end
    
    subgraph "Logic Entities"
        CS -->|"rsync out/"| ReleaseDir["$RELEASE_PATH"]
        CS -->|"jq merge"| PJSON["package.json"]
        VS -->|"rsync lib/vscode-reh-web-*"| VSOut["$VSCODE_OUT_PATH"]
        SW -->|"npm shrinkwrap"| Wrap["npm-shrinkwrap.json"]
    end
```
Sources: [ci/build/build-release.sh:27-32](), [ci/build/build-release.sh:57-78](), [ci/build/build-release.sh:122-136](), [ci/build/build-release.sh:145-175]()

## Platform-Specific Package Creation

The `build-packages.sh` script generates compressed archives and Linux packages (deb/rpm) using the contents of `$RELEASE_PATH`.

### Package Formats and NFPM

For Linux distributions, code-server utilizes `nfpm` to generate system packages.

- **Archives**: `release_archive()` creates `.tar.gz` files named with the version, OS, and architecture [ci/build/build-packages.sh:26-37]().
- **NFPM Integration**: `release_nfpm()` exports `NFPM_ARCH` and uses `envsubst` to populate the `nfpm.yaml` template before calling `nfpm pkg` to build `.deb` and `.rpm` files [ci/build/build-packages.sh:47-63]().

### Package Configuration (nfpm.yaml)

The `nfpm.yaml` configuration defines the system-level integration:

| Component | Source | Destination | Purpose |
|-----------|--------|-------------|---------|
| Wrapper Script | `./ci/build/code-server-nfpm.sh` | `/usr/bin/code-server` | Primary binary in PATH [ci/build/nfpm.yaml:15-16]() |
| Systemd Service | `./ci/build/code-server@.service` | `/usr/lib/systemd/system/code-server@.service` | Multi-user service template [ci/build/nfpm.yaml:18-19]() |
| User Service | `./ci/build/code-server-user.service` | `/usr/lib/systemd/user/code-server.service` | User-level systemd service [ci/build/nfpm.yaml:21-22]() |
| Application | `./release/*` | `/usr/lib/code-server` | Application root [ci/build/nfpm.yaml:24-25]() |

Sources: [ci/build/nfpm.yaml:1-25](), [ci/build/build-packages.sh:47-63]()

## NPM Post-Install Process

The `npm-postinstall.sh` script is embedded into the NPM package as a `postinstall` script [ci/build/build-release.sh:97](). It handles environment validation and dependency setup on the user's machine.

### Key Operations

1. **Node.js Version Validation**: Parses `npm_config_user_agent` to ensure the user is running Node.js v24 [ci/build/npm-postinstall.sh:60-77](). This can be bypassed using the `FORCE_NODE_VERSION` environment variable [ci/build/npm-postinstall.sh:62-66]().
2. **VS Code Dependency Installation**: The `vscode_install` function enters `lib/vscode` and `lib/vscode/extensions` to run `npm install --omit=dev` or `yarn` depending on the detected package manager [ci/build/npm-postinstall.sh:116-132]().
3. **Binary Symlinking**: Creates platform-specific symlinks for the `remote-cli` (linked as `code-server`) and `helpers` (linked as `browser`) using the `symlink_bin_script` function [ci/build/npm-postinstall.sh:123-124]().

### Post-Install Execution Logic
```mermaid
flowchart TD
    Start["main()"] --> NodeCheck["major_node_version check"]
    NodeCheck -->|"Invalid"| Exit["exit 1"]
    NodeCheck -->|"Valid"| VSInstall["vscode_install()"]
    
    subgraph "vscode_install()"
        direction TB
        VSC["cd lib/vscode"] --> Inst["install_with_yarn_or_npm()"]
        Inst --> Sym["symlink_bin_script()"]
        Sym --> Ext["cd extensions && install"]
    end
```
Sources: [ci/build/npm-postinstall.sh:57-91](), [ci/build/npm-postinstall.sh:116-132]()

## Standalone Release Support

Standalone releases bundle a specific Node.js binary to eliminate external dependencies.

- **Bundled Node**: If `KEEP_MODULES` is set to 1, the VS Code Node binary is copied to `lib/` within the release [ci/build/build-release.sh:125-127]().
- **Launcher Script**: A specialized launcher script `ci/build/code-server.sh` is provided in the `bin/` directory [ci/build/build-release.sh:40-42]().
- **Execution**: The launcher script uses a local `_realpath` implementation to locate the bundled Node binary and executes code-server using that specific runtime [ci/build/code-server.sh:7-28]().

Sources: [ci/build/build-release.sh:38-53](), [ci/build/code-server.sh:1-28]()

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/installer.yaml](.github/workflows/installer.yaml)
- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.github/workflows/scripts.yaml](.github/workflows/scripts.yaml)
- [.github/workflows/update.yaml](.github/workflows/update.yaml)

</details>



This document details the GitHub Actions workflows used for testing, building, releasing, and publishing code-server. The workflows are defined in `.github/workflows/` and orchestrate the entire release process from code changes to published packages across multiple distribution channels.

For information about the specific release package formats created by these workflows, see page 4.3. For details about npm publishing processes, see page 7.1.

## Overview

The code-server project uses GitHub Actions workflows to automate continuous integration and deployment. The primary workflows are:

| Workflow File | Trigger | Purpose |
|---------------|---------|---------|
| `build.yaml` | Push/PR to main | Build, test, and create npm package artifact |
| `release.yaml` | Manual dispatch / PR merge | Create platform-specific packages and draft GitHub release |
| `publish.yaml` | Release published or manual | Publish to npm, Docker Hub, GHCR, update AUR |
| `update.yaml` | Schedule / Manual | Check for new VS Code versions and open update PRs |
| `installer.yaml` | Push/PR to `install.sh` | Test installation script on Ubuntu, Alpine, macOS |
| `scripts.yaml` | Push/PR to shell scripts | Test and lint shell scripts |

Sources:
- [.github/workflows/build.yaml:3-10]()
- [.github/workflows/release.yaml:3-14]()
- [.github/workflows/publish.yaml:3-14]()
- [.github/workflows/update.yaml:3-10]()
- [.github/workflows/installer.yaml:3-16]()
- [.github/workflows/scripts.yaml:3-16]()

### Workflow Trigger and Orchestration

```mermaid
flowchart TD
    PREvent["pull_request on main"] --> BuildWorkflow["build.yaml"]
    PushEvent["push on main"] --> BuildWorkflow
    
    ManualTrigger["workflow_dispatch"] --> ReleaseWorkflow["release.yaml"]
    MergeUpdate["PR merged from update/*"] --> ReleaseWorkflow
    
    ReleaseEvent["release: types: [released]"] --> PublishWorkflow["publish.yaml"]
    ManualPublish["workflow_dispatch"] --> PublishWorkflow
    
    CronUpdate["schedule: cron '0 16,21 * * *'"] --> UpdateWorkflow["update.yaml"]
    
    BuildWorkflow --> ChangesJob["changes job"]
    BuildWorkflow --> PrettierJob["prettier job"]
    BuildWorkflow --> BuildJob["build job"]
    BuildWorkflow --> TestUnitJob["test-unit job"]
    
    ReleaseWorkflow --> PackageLinux["package-linux job"]
    ReleaseWorkflow --> PackageMacOS["package-macos job"]
    
    PublishWorkflow --> NPMJob["npm job"]
    PublishWorkflow --> DockerJob["docker job"]
    PublishWorkflow --> AURJob["aur job"]
```

Sources:
- [.github/workflows/build.yaml:3-16]()
- [.github/workflows/release.yaml:3-23]()
- [.github/workflows/publish.yaml:3-21]()
- [.github/workflows/update.yaml:3-10]()

## Build Workflow (build.yaml)

The `build.yaml` workflow is the foundation of continuous integration, running on every pull request and push to the main branch. It uses the `dorny/paths-filter` action to implement conditional job execution based on changed files.

### Build Workflow Job Dependencies

```mermaid
flowchart TD
    ChangesJob["changes job<br/>dorny/paths-filter@v4.0.1"] --> PrettierJob["prettier job<br/>npx prettier --check ."]
    
    ChangesJob -- "outputs.code == 'true'" --> LintTSJob["lint-ts job<br/>npm run lint:ts"]
    ChangesJob -- "outputs.ci == 'true'" --> LintActionsJob["lint-actions job<br/>actionlint"]
    ChangesJob -- "outputs.docs == 'true'" --> DoctocJob["doctoc job<br/>npm run doctoc"]
    ChangesJob -- "outputs.helm == 'true'" --> LintHelmJob["lint-helm job<br/>kubeconform"]
    
    LintTSJob --> TestUnitJob["test-unit job<br/>npm run test:unit"]
    TestUnitJob --> CodecovUpload["codecov/codecov-action@v7"]
    
    ChangesJob --> BuildJob["build job<br/>linux-x64"]
    BuildJob --> QuiltPush["quilt push -a"]
    QuiltPush --> NPMCIStep["npm ci"]
    NPMCIStep --> NPMRunBuild["npm run build"]
    
    NPMRunBuild --> VSCodeRevStep["Get latest lib/vscode rev"]
    VSCodeRevStep --> CacheVSCodeStep["actions/cache@v6.1.0<br/>vscode-linux-x64-package"]
    
    CacheVSCodeStep -- "cache-hit != 'true'" --> BuildVSCodeStep["npm run build:vscode"]
    CacheVSCodeStep -- "cache-hit == 'true'" --> NPMRunRelease["npm run release"]
    BuildVSCodeStep --> NPMRunRelease
    
    NPMRunRelease --> TarPackage["tar -czf package.tar.gz"]
    TarPackage --> UploadArtifact["actions/upload-artifact@v4<br/>name: linux-x64-package"]
```

Sources:
- [.github/workflows/build.yaml:19-55]()
- [.github/workflows/build.yaml:56-70]()
- [.github/workflows/build.yaml:100-116]()
- [.github/workflows/build.yaml:117-130]()
- [.github/workflows/build.yaml:71-87]()
- [.github/workflows/build.yaml:88-99]()
- [.github/workflows/build.yaml:131-151]()
- [.github/workflows/build.yaml:152-211]()

### Path Filter Configuration

The `changes` job uses `dorny/paths-filter@v4.0.1` with the following filter configuration:

| Filter Output | Paths Watched | Jobs Affected |
|---------------|---------------|---------------|
| `ci` | `.github/**`, `ci/**` | `lint-actions` |
| `docs` | `docs/**`, `README.md`, `CHANGELOG.md` | `doctoc` |
| `helm` | `ci/helm-chart/**` | `lint-helm` |
| `code` | `src/**`, `test/**` | `lint-ts`, `test-unit` |
| `npm` | `package-lock.json`, `test/package-lock.json` | `test-unit` |
| `vscode` | `lib/**`, `patches/**` | Triggers rebuild of VS Code |

Sources:
- [.github/workflows/build.yaml:30-51]()

### Job Details

#### build job
- **Runs on**: `ubuntu-22.04`
- **Key Steps**:
  1. Install `libkrb5-dev` and `quilt` via `awalsh128/cache-apt-pkgs-action` [.github/workflows/build.yaml:165-170]().
  2. Checkout with submodules and apply patches: `quilt push -a` [.github/workflows/build.yaml:171-174]().
  3. Setup Node with cache enabled for `package-lock.json` [.github/workflows/build.yaml:175-181]().
  4. Run `npm ci` and `npm run build` [.github/workflows/build.yaml:182-183]().
  5. Check cache for prebuilt VS Code `lib/vscode-reh-web-linux-x64` using a key based on the submodule hash and patch files [.github/workflows/build.yaml:192-197]().
  6. If cache miss: `npm ci` in `lib/vscode` and `npm run build:vscode` [.github/workflows/build.yaml:198-204]().
  7. Run `KEEP_MODULES=1 npm run release` and upload the resulting `package.tar.gz` as an artifact [.github/workflows/build.yaml:205-211]().

Sources:
- [.github/workflows/build.yaml:152-211]()

## Release Workflow (release.yaml)

The `release.yaml` workflow creates draft GitHub releases with platform-specific packages. It is triggered manually via `workflow_dispatch` or automatically when a PR starting with `update/` is merged into `main`.

### Release Workflow Matrix Strategy

```mermaid
flowchart TD
    Trigger["Trigger Event"] --> PackageLinux["package-linux job<br/>matrix: x64, arm64"]
    Trigger --> PackageMacOS["package-macos job<br/>matrix: darwin-x64, darwin-arm64"]
    
    PackageLinux --> LinuxBuild["quilt push -a<br/>npm run build<br/>npm run build:vscode"]
    LinuxBuild --> LinuxRelease["KEEP_MODULES=1 npm run release<br/>npm run package"]
    LinuxRelease --> GHReleaseLinux["softprops/action-gh-release@v3.0.2<br/>files: ./release-packages/*"]
    
    PackageMacOS --> MacOSBuild["quilt push -a<br/>npm run build<br/>npm run build:vscode"]
    MacOSBuild --> MacOSRelease["KEEP_MODULES=1 npm run release<br/>npm run package"]
    MacOSRelease --> GHReleaseMacOS["softprops/action-gh-release@v3.0.2<br/>files: ./release-packages/*"]
```

Sources:
- [.github/workflows/release.yaml:26-42]()
- [.github/workflows/release.yaml:134-146]()
- [.github/workflows/release.yaml:82-133]()
- [.github/workflows/release.yaml:176-198]()

### Job Details

#### package-linux
- **Matrix**: Includes `npm_arch`, `vscode_arch`, and `package_arch` (amd64, arm64) [.github/workflows/release.yaml:33-41]().
- **Steps**:
  1. Install `nfpm` and `quilt` [.github/workflows/release.yaml:61-70]().
  2. Normalize version string by stripping `update/` and `v` prefixes [.github/workflows/release.yaml:72-77]().
  3. Apply patches and build both code-server and VS Code [.github/workflows/release.yaml:82-104]().
  4. For `x64`, generate the platform-agnostic NPM package and draft the initial GitHub release with `CHANGELOG.md` notes [.github/workflows/release.yaml:106-122]().
  5. Run `npm run package` to generate system packages (deb/rpm) via `nfpm` [.github/workflows/release.yaml:125]().
  6. Upload platform-specific artifacts to the draft release [.github/workflows/release.yaml:126-133]().

Sources:
- [.github/workflows/release.yaml:26-133]()

#### package-macos
- **Matrix**: `darwin-x64` (on `macos-15-intel`) and `darwin-arm64` (on `macos-latest`) [.github/workflows/release.yaml:140-146]().
- **Steps**:
  1. Install `python-setuptools` (for `distutils` compatibility in `node-gyp`) and `quilt` [.github/workflows/release.yaml:154-159]().
  2. Build and release with `KEEP_MODULES=1` [.github/workflows/release.yaml:185-188]().
  3. Run `npm run test:native` to verify the build [.github/workflows/release.yaml:189]().
  4. Package and upload to the draft release [.github/workflows/release.yaml:191-198]().

Sources:
- [.github/workflows/release.yaml:134-198]()

## Publish Workflow (publish.yaml)

The `publish.yaml` workflow distributes packages to npm, Docker registries, and initiates updates for AUR and the Helm chart.

### Job Details

#### npm job
- **Steps**:
  1. Download `package.tar.gz` from the specified GitHub release [.github/workflows/publish.yaml:41-47]().
  2. Extract and run `npm publish --tag latest` [.github/workflows/publish.yaml:48-52]().

Sources:
- [.github/workflows/publish.yaml:23-53]()

#### aur job
- **Purpose**: Update the Arch User Repository (AUR) package version.
- **Steps**:
  1. Checkout the `cdrci/code-server-aur` repository [.github/workflows/publish.yaml:66-71]().
  2. Validate the package version using `heyhusen/archlinux-package-action` [.github/workflows/publish.yaml:85-90]().
  3. Push a new branch and open a PR to the AUR repo [.github/workflows/publish.yaml:92-98]().

Sources:
- [.github/workflows/publish.yaml:54-98]()

#### docker job
- **Steps**:
  1. Setup Buildx and QEMU [.github/workflows/publish.yaml:111-113]().
  2. Login to Docker Hub and GHCR [.github/workflows/publish.yaml:115-123]().
  3. Download `.deb` and `.rpm` packages from the release [.github/workflows/publish.yaml:125-136]().
  4. Run `npm run publish:docker` to build and push multi-arch images [.github/workflows/publish.yaml:138]().

Sources:
- [.github/workflows/publish.yaml:100-139]()

#### repo job
- **Steps**:
  1. Execute `./ci/build/update-repo.sh` to update the Helm chart and changelog [.github/workflows/publish.yaml:154]().
  2. Open a PR to `coder/code-server` with the Helm chart updates [.github/workflows/publish.yaml:156-167]().

Sources:
- [.github/workflows/publish.yaml:140-167]()

## Update Workflow (update.yaml)

The `update.yaml` workflow automates the tracking of upstream VS Code releases.

- **Trigger**: Runs on a schedule twice daily or manual dispatch [.github/workflows/update.yaml:3-10]().
- **Logic**:
  1. Fetches the latest tag from `microsoft/vscode` [.github/workflows/update.yaml:20-25]().
  2. Checks if a PR for this version already exists or if it's already merged [.github/workflows/update.yaml:35-49]().
  3. If new, runs `./ci/build/update-vscode.sh` to update the submodule and attempt patch application [.github/workflows/update.yaml:56-57]().
  4. Opens a draft PR with the update [.github/workflows/update.yaml:59-72]().

Sources:
- [.github/workflows/update.yaml:1-72]()

## Script and Installer Testing

### Installer Integration (installer.yaml)
Tests the `install.sh` script across different environments:
- **Ubuntu**: Verifies global installation and `--help` output [.github/workflows/installer.yaml:28-40]().
- **Alpine**: Tests standalone installation to a custom prefix as a non-root user [.github/workflows/installer.yaml:41-63]().
- **macOS**: Verifies global installation on macOS runners [.github/workflows/installer.yaml:64-76]().

### Script Unit Tests (scripts.yaml)
Ensures shell script quality:
- **test**: Runs `bats` and `checkbashisms` on `install.sh` and executes `./ci/dev/test-scripts.sh` [.github/workflows/scripts.yaml:37-54]().
- **lint**: Runs `shellcheck` via `./ci/dev/lint-scripts.sh` [.github/workflows/scripts.yaml:55-67]().

Sources:
- [.github/workflows/installer.yaml:1-76]()
- [.github/workflows/scripts.yaml:1-67]()

---

# Page: Installation and Deployment

# Installation and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/build/update-repo.sh](ci/build/update-repo.sh)
- [ci/build/update-vscode.sh](ci/build/update-vscode.sh)
- [ci/lib.sh](ci/lib.sh)
- [ci/release-image/Dockerfile](ci/release-image/Dockerfile)
- [ci/release-image/entrypoint.sh](ci/release-image/entrypoint.sh)
- [docs/android.md](docs/android.md)
- [docs/install.md](docs/install.md)
- [docs/npm.md](docs/npm.md)
- [docs/termux.md](docs/termux.md)
- [install.sh](install.sh)
- [patches/csp-hashes.diff](patches/csp-hashes.diff)

</details>



This document provides comprehensive information on installing and deploying code-server across different platforms and environments. It covers automated installation scripts, package manager installations, npm-based installation, standalone releases, container deployments, and orchestration with Kubernetes and Helm.

For information on building code-server from source, see [Build and Release Process](#4). For post-installation configuration, see [Configuration and Settings](#3).

---

## Installation Method Overview

code-server supports multiple installation methods to accommodate different platforms, architectures, and deployment scenarios. The choice of installation method depends on the target operating system, available architecture, and deployment requirements.

### Installation Method Decision Flow

```mermaid
graph TD
    Start["Install code-server"] --> Platform{Platform?}
    
    Platform -->|Linux/macOS/FreeBSD| AutoScript["Use install.sh"]
    Platform -->|Windows| WindowsPath["Use npm"]
    Platform -->|Android/Termux| MobilePath["Use tur-repo or npm"]
    Platform -->|Kubernetes| K8sPath["Use Helm Chart"]
    Platform -->|Docker| DockerPath["Use Docker Image"]
    
    AutoScript --> Method{Method?}
    Method -->|detect| Detect["Detect package manager"]
    Method -->|standalone| Standalone["Install standalone release"]
    
    Detect --> OS{OS Type?}
    OS -->|Debian/Ubuntu| DebInstall["Install .deb package"]
    OS -->|Fedora/RHEL/SUSE| RpmInstall["Install .rpm package"]
    OS -->|Arch Linux| AurInstall["Install from AUR"]
    OS -->|macOS with Homebrew| BrewInstall["brew install"]
    OS -->|macOS without Homebrew| Standalone
    OS -->|FreeBSD/Alpine| NpmInstall["Install with npm"]
    OS -->|Other| CheckArch{Architecture\nsupported?}
    
    CheckArch -->|amd64/arm64| Standalone
    CheckArch -->|Other| NpmInstall
    
    DebInstall --> Systemd["Configure systemd service"]
    RpmInstall --> Systemd
    AurInstall --> Systemd
    
    Standalone --> PathSetup["Add to PATH:\n~/.local/bin"]
    BrewInstall --> Complete["Installation complete"]
    NpmInstall --> Complete
    Systemd --> Complete
    PathSetup --> Complete
    
    WindowsPath --> NpmWin["Install build tools\nthen npm install"]
    NpmWin --> Complete
    
    MobilePath --> Complete
    K8sPath --> HelmConfig["Configure values.yaml"]
    HelmConfig --> Complete
    
    DockerPath --> DockerRun["docker run with\nvolume mounts"]
    DockerRun --> Complete
```

Sources: [install.sh:1-65](), [docs/install.md:33-98](), [docs/npm.md:21-118]()

### Installation Methods Comparison

| Method | Use Case | Architectures | System Integration | Updates |
|--------|----------|---------------|-------------------|---------|
| `install.sh` (detect) | General Linux/macOS/FreeBSD | amd64, arm64 | System package manager | Via package manager |
| `install.sh` (standalone) | Custom prefix, no package manager | amd64, arm64 | Manual PATH configuration | Manual download |
| Debian/Ubuntu (.deb) | Debian-based systems | amd64, arm64 | systemd service included | `apt upgrade` |
| Fedora/RHEL (.rpm) | RedHat-based systems | amd64, arm64 | systemd service included | `yum update` / `dnf update` |
| Arch Linux (AUR) | Arch-based systems | amd64, arm64 | systemd service included | `yay -Syu` / `pacman -Syu` |
| Homebrew | macOS | arm64 (Intel via Rosetta) | Homebrew services | `brew upgrade` |
| npm | All platforms, custom architectures | All (builds native modules) | Manual service setup | `npm update -g` |
| Docker | Containerized deployments | amd64, arm64 | Container orchestration | Pull new image tag |
| Helm | Kubernetes clusters | amd64, arm64 | Kubernetes resources | `helm upgrade` |

Sources: [docs/install.md:6-20](), [install.sh:54-73]()

---

## The install.sh Script

The `install.sh` script provides an automated, intelligent installation process that detects the system environment and chooses the optimal installation method. For details, see [Installation Methods](#5.1).

### Script Workflow

```mermaid
graph TB
    Entry["install.sh execution"] --> ParseArgs["Parse command-line arguments"]
    
    ParseArgs --> RemoteCheck{Remote\ninstallation?}
    RemoteCheck -->|Yes| RemoteInstall["Remote Installation Flow"]
    RemoteCheck -->|No| LocalInstall["Local Installation Flow"]
    
    RemoteInstall --> SSHExec["Execute via ssh/rsh:\ncurl install.sh | sh"]
    
    LocalInstall --> SetVars["Set variables:\nCACHE_DIR\nSTANDALONE_INSTALL_PREFIX\nVERSION\nOS\nARCH"]
    
    SetVars --> MethodCheck{Installation\nmethod?}
    
    MethodCheck -->|standalone| StandaloneCheck{has_standalone?}
    StandaloneCheck -->|Yes| InstallStandalone["install_standalone"]
    StandaloneCheck -->|No| Error["Error: No standalone\nreleases for ARCH"]
    
    MethodCheck -->|detect default| DetectDistro["Detect distribution:\ndistro function"]
    
    DetectDistro --> DistroSwitch{Distro?}
    
    DistroSwitch -->|macos| BrewCheck{Homebrew\ninstalled?}
    BrewCheck -->|Yes| InstallBrew["install_brew"]
    BrewCheck -->|No| FallbackStandalone["npm_fallback\ninstall_standalone"]
    
    DistroSwitch -->|debian| InstallDeb["npm_fallback\ninstall_deb"]
    DistroSwitch -->|fedora/opensuse| InstallRpm["npm_fallback\ninstall_rpm"]
    DistroSwitch -->|arch| InstallAur["npm_fallback\ninstall_aur"]
    DistroSwitch -->|alpine/freebsd| InstallNpm["install_npm"]
    DistroSwitch -->|other| FallbackStandalone
    
    InstallStandalone --> PostInstall["echo_standalone_postinstall"]
    InstallBrew --> PostBrew["echo_brew_postinstall"]
    InstallDeb --> PostSystemd["echo_systemd_postinstall deb"]
    InstallRpm --> PostSystemd
    InstallAur --> PostSystemd
    InstallNpm --> PostNpm["echo_npm_postinstall"]
    FallbackStandalone --> PostInstall
    
    PostInstall --> Coder["echo_coder_postinstall"]
    PostBrew --> Coder
    PostSystemd --> Coder
    PostNpm --> Coder
    
    SSHExec --> Coder
    Error --> Exit["exit 1"]
    Coder --> Success["exit 0"]
```

Sources: [install.sh:139-297]()

### Key Script Functions

#### Distribution Detection

The script uses `/etc/os-release` via the `distro_name` function to detect the Linux distribution and maps it to a family (debian, fedora, opensuse, arch, alpine).

Sources: [install.sh:496-519](), [install.sh:245]()

#### npm Fallback Strategy

The `npm_fallback` function implements a graceful degradation strategy for architectures without prebuilt releases. If a standalone release is not available for the detected architecture, it falls back to installing from npm, which builds native modules locally.

Sources: [install.sh:450-472]()

### Download Caching

The script caches downloaded assets in `~/.cache/code-server` (respecting `$XDG_CACHE_HOME`) to avoid redundant downloads during reinstallation or upgrades.

Sources: [install.sh:70](), [install.sh:237-239]()

---

## Package Manager Installations

### Debian, Ubuntu, and RedHat Families

Official `.deb` and `.rpm` packages are published for every release. These packages include a systemd user service template and install code-server system-wide.

**Installation Process:**
```bash
# Debian/Ubuntu
sudo dpkg -i code-server_${VERSION}_amd64.deb
sudo systemctl enable --now code-server@$USER

# Fedora/RHEL
sudo rpm -i code-server-$VERSION-amd64.rpm
sudo systemctl enable --now code-server@$USER
```

Sources: [docs/install.md:151-174](), [install.sh:122-132]()

### macOS (Homebrew)

Homebrew is the recommended method for macOS. It manages the binary and provides a service definition via `brew services`.

Sources: [docs/install.md:87-91](), [install.sh:112-120]()

---

## npm Installation

npm installation is recommended for platforms where prebuilt binaries are unavailable (e.g., Windows, Raspberry Pi, or non-glibc Linux like Alpine). For details, see [Installation Methods](#5.1).

### Installation Requirements

npm installation builds native modules from source, requiring C/C++ build tools and Python.

- **Node.js Version**: code-server currently uses Node.js `24.x`.
- **Dependencies**: `build-essential`, `pkg-config`, and `python3` are generally required on Linux systems.

Sources: [docs/npm.md:30-49](), [docs/termux.md:50-60]()

---

## Standalone Releases

Standalone releases are self-contained `.tar.gz` archives that bundle Node.js and all dependencies. They are the most portable way to run code-server without system-wide installation.

### Standalone Release Structure

```mermaid
graph TB
    Archive["code-server-VERSION-OS-ARCH.tar.gz"] --> Extract["Extract to ~/.local/lib/"]
    
    Extract --> DirStructure["code-server-VERSION/"]
    
    DirStructure --> BinDir["bin/"]
    DirStructure --> LibDir["lib/"]
    DirStructure --> OutDir["out/"]
    DirStructure --> NodeModules["node_modules/"]
    
    BinDir --> CodeServerBin["code-server\nWrapper script"]
    BinDir --> NodeBin["node\nBundled Node.js binary"]
    
    CodeServerBin --> NodeBin
    NodeBin --> MainJS["out/node/entry.js"]
    
    LibDir --> VSCodeLib["vscode/\nVS Code files"]
    
    OutDir --> CompiledJS["node/\nCompiled JS"]
    OutDir --> BrowserAssets["browser/\nFrontend assets"]
```

Sources: [docs/install.md:114-149](), [install.sh:100-110]()

---

## Docker Deployment

code-server provides official Docker images for `amd64` and `arm64` architectures. For details, see [Docker Deployment](#5.2).

### Docker Image Structure

The Docker image is based on Debian (defaulting to `debian:13`) and includes the necessary dependencies to run code-server and its terminal. It uses an `entrypoint.sh` script and `fixuid` to handle UID/GID mapping, ensuring that files created in mounted volumes have the correct ownership on the host.

Sources: [ci/release-image/Dockerfile:3-61](), [ci/release-image/entrypoint.sh:1-27]()

---

## Kubernetes and Helm Deployment

code-server can be deployed to Kubernetes using the official Helm chart. For details, see [Kubernetes and Helm Deployment](#5.3).

### Helm Chart Overview

The Helm chart manages the creation of Deployments, Services, Ingresses, and PersistentVolumeClaims. The release process includes automated updates to `Chart.yaml` and `values.yaml`.

```mermaid
graph TB
    HelmChart["Helm Chart\nci/helm-chart"] --> Deployment["Kubernetes Deployment"]
    
    Deployment --> Pod["Pod Specification"]
    Pod --> Container["code-server container"]
    Pod --> ExtraContainers["extraContainers\nSidecar containers"]
    
    Container --> Image["Image:\ncodercom/code-server"]
    Container --> Resources["Resources\nCPU/Memory limits"]
    Container --> EnvVars["Environment Variables"]
    
    Deployment --> PVC["PersistentVolumeClaim"]
    PVC --> Storage["Storage for\n/home/coder"]
    
    Deployment --> Service["Kubernetes Service"]
    Deployment --> Ingress["Ingress\nOptional"]
```

Sources: [ci/build/update-repo.sh:43-65](), [ci/release-image/Dockerfile:60-61]()

### Persistent Storage

The deployment strategy typically involves mounting a volume to `/home/coder` to ensure that extensions and user settings survive pod restarts.

Sources: [ci/release-image/Dockerfile:60](), [docs/install.md:143-146]()

---

# Page: Installation Methods

# Installation Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/build/update-repo.sh](ci/build/update-repo.sh)
- [ci/build/update-vscode.sh](ci/build/update-vscode.sh)
- [ci/lib.sh](ci/lib.sh)
- [docs/android.md](docs/android.md)
- [docs/install.md](docs/install.md)
- [docs/npm.md](docs/npm.md)
- [docs/termux.md](docs/termux.md)
- [install.sh](install.sh)
- [patches/csp-hashes.diff](patches/csp-hashes.diff)

</details>



## Purpose and Scope

This document describes the various methods available for installing code-server on different operating systems and architectures. It covers the `install.sh` script, package manager installations, npm-based installation, and standalone releases. For Docker-based deployments, see [Docker Deployment](). For Kubernetes and Helm deployments, see [Kubernetes and Helm Deployment]().

## Installation Methods Overview

code-server supports multiple installation methods tailored to different platforms and use cases:

| Method | Platforms | Use Case |
|--------|-----------|----------|
| **install.sh script** | Linux, macOS, FreeBSD | Automated installation with platform detection |
| **System packages** | Debian/Ubuntu (.deb), Fedora/RHEL/SUSE (.rpm) | Native package manager integration |
| **Homebrew** | macOS | macOS users with Homebrew installed |
| **AUR** | Arch Linux | Arch Linux users |
| **npm** | All platforms with Node.js | Cross-platform, architectures without pre-built binaries |
| **Standalone** | Linux (amd64, arm64), macOS (arm64) | Self-contained releases without dependencies |

**Installation Method Selection Flow**

```mermaid
flowchart TD
    Start["User wants to install code-server"]
    Method{"Installation Method?"}
    
    Start --> Method
    
    Method -->|"install.sh"| InstallScript["Run install.sh"]
    Method -->|"Package Manager"| PkgMgr["Use apt/yum/brew/pacman"]
    Method -->|"npm"| NPM["npm install --global code-server"]
    Method -->|"Standalone"| Standalone["Download and extract .tar.gz"]
    
    InstallScript --> Detect["Detection Logic"]
    Detect --> CheckOS{"Operating System?"}
    
    CheckOS -->|"Debian/Ubuntu"| CheckArch1{"Architecture?"}
    CheckOS -->|"Fedora/RHEL/SUSE"| CheckArch2{"Architecture?"}
    CheckOS -->|"Arch Linux"| CheckArch3{"Architecture?"}
    CheckOS -->|"macOS"| CheckBrew{"Homebrew installed?"}
    CheckOS -->|"FreeBSD/Alpine"| InstallNPM["install_npm()"]
    CheckOS -->|"Other"| TryStandalone["Try standalone, fallback to npm"]
    
    CheckArch1 -->|"amd64/arm64"| InstallDeb["install_deb()"]
    CheckArch1 -->|"Other"| FallbackNPM1["npm_fallback()"]
    
    CheckArch2 -->|"amd64/arm64"| InstallRPM["install_rpm()"]
    CheckArch2 -->|"Other"| FallbackNPM2["npm_fallback()"]
    
    CheckArch3 -->|"amd64/arm64"| InstallAUR["install_aur()"]
    CheckArch3 -->|"Other"| FallbackNPM3["npm_fallback()"]
    
    CheckBrew -->|"Yes"| InstallBrew["install_brew()"]
    CheckBrew -->|"No"| TryStandaloneM["Try standalone, fallback to npm"]
    
    PkgMgr --> Installed["code-server installed"]
    NPM --> Installed
    Standalone --> Installed
    InstallDeb --> Installed
    InstallRPM --> Installed
    InstallAUR --> Installed
    InstallBrew --> Installed
    InstallNPM --> Installed
    TryStandalone --> Installed
    TryStandaloneM --> Installed
    FallbackNPM1 --> Installed
    FallbackNPM2 --> Installed
    FallbackNPM3 --> Installed
```

Sources: [install.sh:54-71](), [docs/install.md:33-98]()

## The install.sh Script

The primary installation method is the `install.sh` script, which automatically detects the platform and selects the appropriate installation method. The script is hosted at `https://code-server.dev/install.sh` and can be run directly via `curl | sh`.

**Key Features**

- **Platform detection**: Automatically identifies OS, distribution, and architecture [install.sh:242-245]().
- **Method selection**: Uses system package managers when available, falls back to standalone or npm [install.sh:54-65]().
- **Version control**: Supports installing specific versions with `--version` or edge releases with `--edge` [install.sh:32-37]().
- **Dry-run mode**: Preview commands with `--dry-run` before execution [install.sh:29-30]().
- **Remote installation**: Install on remote hosts via SSH with `user@host` syntax [install.sh:21-22]().
- **Caching**: Downloads are cached in `~/.cache/code-server` for reuse [install.sh:70]().

**Usage Examples**

```bash
# Standard installation
curl -fsSL https://code-server.dev/install.sh | sh

# Preview installation steps
curl -fsSL https://code-server.dev/install.sh | sh -s -- --dry-run

# Install specific version
curl -fsSL https://code-server.dev/install.sh | sh -s -- --version=4.9.1

# Force standalone method
curl -fsSL https://code-server.dev/install.sh | sh -s -- --method=standalone

# Install to custom prefix (system-wide)
curl -fsSL https://code-server.dev/install.sh | sh -s -- --prefix=/usr/local
```

Sources: [install.sh:7-74](), [docs/install.md:33-76]()

### Script Architecture

```mermaid
flowchart TB
    Main["main()"]
    ParseArgs["Parse command-line arguments"]
    RemoteCheck{"Remote installation?"}
    
    Main --> ParseArgs
    ParseArgs --> RemoteCheck
    
    RemoteCheck -->|"Yes (RSH_ARGS set)"| RemoteInstall["Curl script to remote host via SSH"]
    RemoteCheck -->|"No"| SetVars["Set variables: VERSION, OS, ARCH, CACHE_DIR"]
    
    SetVars --> GetVersion["echo_latest_version() if VERSION not set"]
    GetVersion --> DetectDistro["distro_name() - Detect Linux distribution"]
    DetectDistro --> MethodCheck{"--method flag?"}
    
    MethodCheck -->|"standalone"| CheckStandalone{"has_standalone()?"}
    MethodCheck -->|"detect (default)"| DistroSwitch{"DISTRO?"}
    
    CheckStandalone -->|"Yes"| DoStandalone["install_standalone()"]
    CheckStandalone -->|"No"| ErrorNoStandalone["Error: No standalone for ARCH"]
    
    DistroSwitch -->|"macos"| BrewCheck["BREW_PATH exists?"]
    DistroSwitch -->|"debian"| NPMFallback1["npm_fallback(install_deb)"]
    DistroSwitch -->|"fedora/opensuse"| NPMFallback2["npm_fallback(install_rpm)"]
    DistroSwitch -->|"arch"| NPMFallback3["npm_fallback(install_aur)"]
    DistroSwitch -->|"alpine/freebsd"| DoNPM["install_npm()"]
    DistroSwitch -->|"other"| NPMFallback4["npm_fallback(install_standalone)"]
    
    BrewCheck -->|"Yes"| DoBrew["install_brew()"]
    BrewCheck -->|"No"| NPMFallback5["npm_fallback(install_standalone)"]
    
    DoStandalone --> PostCoder["echo_coder_postinstall()"]
    DoBrew --> PostCoder
    NPMFallback1 --> PostCoder
    NPMFallback2 --> PostCoder
    NPMFallback3 --> PostCoder
    DoNPM --> PostCoder
    NPMFallback4 --> PostCoder
    NPMFallback5 --> PostCoder
```

Sources: [install.sh:139-311]()

### Detection Functions

The script uses several functions to identify the platform:

**os() Function**
Detects the operating system using `uname | tr '[:upper:]' '[:lower:]'`. It normalizes `darwin` to `macos` and `cygwin` or `mingw` to `windows` [ci/lib.sh:16-32]().

**arch() Function**
Detects CPU architecture using `uname -m`. It normalizes `aarch64` to `arm64` and `x86_64` to `amd64` [ci/lib.sh:34-41]().

**distro_name() Function**
Detects Linux distribution by parsing `/etc/os-release`. It checks `ID_LIKE` for `debian`, `fedora`, `opensuse`, or `arch`. If not found, it falls back to the `ID` field [install.sh:496-519]().

**has_standalone() Function**
Determines if standalone releases are available for the current architecture. It returns true for `arm64` (all platforms) and `amd64` (Linux only) [install.sh:462-472]().

Sources: [install.sh:462-547](), [ci/lib.sh:16-41]()

## Installation Methods Implementation

### System Package Installation

**Debian/Ubuntu (.deb packages)**
The `install_deb()` function downloads and installs `.deb` packages from GitHub releases using `dpkg -i` [install.sh:358-367]().

**Fedora/CentOS/RHEL/SUSE (.rpm packages)**
The `install_rpm()` function downloads and installs `.rpm` packages from GitHub releases using `rpm -U` [install.sh:369-378]().

**Arch Linux (AUR)**
The `install_aur()` function clones the AUR repository, builds the package using `makepkg -si`, and installs it [install.sh:380-393]().

**macOS (Homebrew)**
The `install_brew()` function uses the system's `brew` command to install code-server [install.sh:349-356]().

### npm Installation

The `install_npm()` function installs code-server as a global npm package. This method is recommended for architectures without pre-built binaries or for Windows users [docs/install.md:99-113]().

**Requirements and Process**
1. **Node.js**: Requires Node.js v24.x [docs/npm.md:32-34]().
2. **Native Modules**: Builds native modules during install using `npm install --global code-server` [docs/npm.md:111-117]().
3. **OS Specific Dependencies**:
    - **Ubuntu/Debian**: `build-essential`, `pkg-config`, `python3` [docs/npm.md:40-46]().
    - **Fedora/CentOS**: `Development Tools`, `python2` [docs/npm.md:52-57]().
    - **Alpine**: `alpine-sdk`, `bash`, `libstdc++`, `libc6-compat`, `python3`, `krb5-dev` [docs/npm.md:63-65]().

Sources: [install.sh:426-448](), [docs/npm.md:1-117]()

### Standalone Releases

The `install_standalone()` function installs self-contained release archives into a prefix (default `~/.local`) [install.sh:395-424]().

**Directory Structure**
The standalone release bundles the Node.js binary and all required modules [docs/install.md:117-118]().
- Binary: `$PREFIX/bin/code-server`
- Library: `$PREFIX/lib/code-server-$VERSION/`

Sources: [install.sh:395-424](), [docs/install.md:114-149]()

## Build Process for Release Artifacts

Release artifacts are generated through a multi-stage script process. Patching is a critical phase of the build, using `quilt` to modify VS Code for server-side operation.

```mermaid
flowchart TB
    subgraph "Build Orchestration"
        USV["ci/build/update-vscode.sh"]
        UR["ci/build/update-repo.sh"]
    end

    subgraph "Patch Management"
        AP["apply_patches()"]
        RP["refresh_patches()"]
        CSP["update_csp()"]
    end

    USV --> AP
    USV --> RP
    USV --> CSP
    UR -->|"update_helm()"| Helm["ci/helm-chart/Chart.yaml"]
```

**Key Build Components**
- **update-vscode.sh**: Orchestrates VS Code version updates, patch application, and Node.js version alignment [ci/build/update-vscode.sh:120-162]().
- **Patch Application**: Uses `quilt push -a` to apply patches stored in the repository to the VS Code submodule [ci/build/update-vscode.sh:18-29]().
- **CSP Management**: The `update_csp()` function recalculates SHA-256 hashes for webview scripts to maintain Content Security Policy integrity after patches are applied [ci/build/update-vscode.sh:85-107]().
- **update-repo.sh**: Handles version bumping for the Helm chart and changelog updates [ci/build/update-repo.sh:74-96]().

Sources: [ci/build/update-vscode.sh:1-162](), [ci/build/update-repo.sh:1-96](), [patches/csp-hashes.diff:1-25]()

## Platform-Specific Installation

### Windows
Windows installation is primarily supported via `npm` [docs/npm.md:87-106]().
- **Command**: `npm install --global code-server`
- **Prerequisites**: Requires Visual Studio 2019 C++ compiler tool chain [docs/npm.md:88]().

### Termux (Android)
Termux supports installation via the `tur-repo` or `npm` [docs/termux.md:21-68]().
- **TUR**: `pkg install tur-repo` followed by `pkg install code-server` [docs/termux.md:24-25]().
- **NPM**: Requires manual installation of `build-essential`, `binutils`, `pkg-config`, `python3`, and `nodejs-lts` [docs/termux.md:50-58]().

### UserLAnd (Android)
Installation within an Ubuntu VM on Android using UserLAnd [docs/android.md:1-23]().
- **Process**: Install `nvm`, use Node.js 24, and install via `npm install --global code-server` [docs/android.md:6-22]().

Sources: [docs/npm.md:87-108](), [docs/termux.md:1-68](), [docs/android.md:1-31]()

## Installation Decision Matrix

| Platform | Primary Method | Fallback | Architectures |
|----------|---------------|----------|---------------|
| Debian/Ubuntu | .deb package | npm | amd64, arm64, (others→npm) |
| Fedora/RHEL/SUSE | .rpm package | npm | amd64, arm64, (others→npm) |
| Arch Linux | AUR (makepkg) | npm | amd64, arm64, (others→npm) |
| macOS | Homebrew | Standalone → npm | All (brew), arm64 (standalone) |
| Alpine Linux | npm | - | All |
| FreeBSD | npm | - | All |
| Windows | npm | - | All |
| Termux (Android) | tur-repo or npm | - | All |
| Other Linux | Standalone | npm | amd64, arm64, (others→npm) |

Sources: [install.sh:54-65](), [docs/install.md:77-113]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/release-image/Dockerfile](ci/release-image/Dockerfile)
- [ci/release-image/Dockerfile.fedora](ci/release-image/Dockerfile.fedora)
- [ci/release-image/Dockerfile.opensuse](ci/release-image/Dockerfile.opensuse)
- [ci/release-image/docker-bake.hcl](ci/release-image/docker-bake.hcl)
- [ci/release-image/entrypoint-catatonit.sh](ci/release-image/entrypoint-catatonit.sh)
- [ci/release-image/entrypoint.sh](ci/release-image/entrypoint.sh)
- [ci/steps/docker-buildx-push.sh](ci/steps/docker-buildx-push.sh)

</details>



This page documents the Docker containerization infrastructure for code-server. It covers the multi-stage Dockerfile architecture, the multi-distribution build system using Docker Bake, runtime initialization via entrypoint scripts, and automated security scanning.

## Docker Image Architecture

The code-server Docker image is designed to provide a consistent, ready-to-use development environment. While the default base is Debian, the project supports multiple Linux distributions through a templated Dockerfile approach.

### Dockerfile Structure and Layers

The primary Dockerfile [ci/release-image/Dockerfile:1-61]() utilizes a multi-stage build to separate the artifact preparation from the final runtime environment.

**Stage 1: Package Source (`packages`)**
This stage acts as a temporary buffer for the `.deb` installation packages generated by the build pipeline.
```dockerfile
FROM scratch AS packages
COPY release-packages/code-server*.deb /tmp/
```
Sources: [ci/release-image/Dockerfile:4-5]()

**Stage 2: Runtime Environment**
The runtime stage constructs the final image by installing system utilities, configuring locales, and setting up the `coder` user.

| Layer Category | Description |
| :--- | :--- |
| **Base Image** | Defaults to `debian:13` but is configurable via `ARG BASE` [ci/release-image/Dockerfile:3-7](). |
| **System Tools** | Installs `git`, `git-lfs`, `curl`, `wget`, `ssh-client`, `zsh`, and editors (`vim-tiny`, `nano`) [ci/release-image/Dockerfile:9-25](). |
| **Locales** | Configures `en_US.UTF-8` to ensure VS Code terminal and extensions handle encoding correctly [ci/release-image/Dockerfile:30-32](). |
| **User Setup** | Creates a `coder` user (UID 1000) with passwordless `sudo` privileges [ci/release-image/Dockerfile:34-38](). |
| **Permissions** | Integrates `fixuid` to handle volume mount permission mismatches [ci/release-image/Dockerfile:40-45](). |
| **App Install** | Mounts the `packages` stage and installs code-server using `dpkg` [ci/release-image/Dockerfile:48](). |

### Entity Mapping: Build to Container

The following diagram bridges the build artifacts produced in CI to the entities defined within the Docker environment.

```mermaid
graph TD
    subgraph "CI_Build_Space"
        A["ci/steps/docker-buildx-push.sh"] -- "invokes" --> B["docker buildx bake"]
        B -- "consumes" --> C["release-packages/code-server_*.deb"]
    end

    subgraph "Docker_Entity_Space"
        D["Dockerfile_Stage:packages"] -- "COPY" --> E["/tmp/packages/"]
        F["Dockerfile_Stage:final"] -- "RUN_dpkg_-i" --> G["/usr/bin/code-server"]
        H["entrypoint.sh"] -- "exec" --> G
    end

    C -. "Build Context" .-> D
    E -. "Mount/Copy" .-> F
```
Sources: [ci/steps/docker-buildx-push.sh:12](), [ci/release-image/Dockerfile:4-5](), [ci/release-image/Dockerfile:48]()

## Container Startup and Initialization

### Entrypoint Orchestration

The container uses `dumb-init` to manage process signals and [ci/release-image/entrypoint.sh]() to perform runtime configuration.

**Initialization Logic:**
1. **fixuid**: Executes `fixuid` to ensure the container user matches the host user's UID/GID if volumes are mounted [ci/release-image/entrypoint.sh:6]().
2. **DOCKER_USER**: If the `DOCKER_USER` environment variable is provided, the script renames the default `coder` user and group to match [ci/release-image/entrypoint.sh:8-19]().
3. **Init Hooks**: Executes any executable scripts found in `${ENTRYPOINTD}` (defaulting to `~/entrypoint.d`) to allow users to customize the environment (e.g., installing extensions) before the server starts [ci/release-image/entrypoint.sh:23-25]().
4. **Execution**: Starts `code-server` via `dumb-init` [ci/release-image/entrypoint.sh:27]().

```mermaid
sequenceDiagram
    participant Docker as Docker Engine
    participant Init as "dumb-init (PID 1)"
    participant EP as "entrypoint.sh"
    participant CS as "/usr/bin/code-server"

    Docker->>EP: Start Container
    Note over EP: eval "$(fixuid -q)"
    alt DOCKER_USER is set
        EP->>EP: usermod --login $DOCKER_USER coder
    end
    loop For each script in ENTRYPOINTD
        EP->>EP: Execute custom script
    end
    EP->>Init: exec dumb-init code-server
    Init->>CS: Spawn Process
```
Sources: [ci/release-image/entrypoint.sh:1-27](), [ci/release-image/Dockerfile:61]()

## Multi-Architecture and Multi-Distro Builds

code-server uses **Docker Buildx** and **Docker Bake** to manage complex builds across multiple architectures and base distributions.

### Docker Bake Configuration

The [ci/release-image/docker-bake.hcl]() file defines the matrix of supported images.

| Target Group | Supported Platforms | Base Images / Dockerfile |
| :--- | :--- | :--- |
| **Debian 13** | `linux/amd64`, `linux/arm64` | `debian:13` [ci/release-image/docker-bake.hcl:53-61]() |
| **Debian 12** | `linux/amd64`, `linux/arm64` | `debian:12` [ci/release-image/docker-bake.hcl:63-72]() |
| **Ubuntu Noble** | `linux/amd64`, `linux/arm64` | `ubuntu:noble` [ci/release-image/docker-bake.hcl:85-95]() |
| **Fedora 39** | `linux/amd64`, `linux/arm64` | `ci/release-image/Dockerfile.fedora` [ci/release-image/docker-bake.hcl:108-118]() |
| **OpenSUSE** | `linux/amd64`, `linux/arm64` | `ci/release-image/Dockerfile.opensuse` [ci/release-image/docker-bake.hcl:120-130]() |

Sources: [ci/release-image/docker-bake.hcl:17-130]()

### Tagging Strategy
The `gen_tags` and `gen_tags_for_docker_and_ghcr` functions in the Bake file automatically generate tags for both Docker Hub (`docker.io/codercom/code-server`) and GitHub Container Registry (`ghcr.io/coder/code-server`), including version-specific and "latest" tags [ci/release-image/docker-bake.hcl:34-51]().

## CI/CD Publishing Pipeline

The publishing of Docker images is managed by a dedicated script that interfaces with the Bake configuration.

1. **Prerequisites**: The script assumes the `VERSION` environment variable is set and release packages are available in `./release-packages` [ci/steps/docker-buildx-push.sh:6-11]().
2. **Execution**: Runs `docker buildx bake` with the `--push` flag using the configuration in `ci/release-image/docker-bake.hcl` [ci/steps/docker-buildx-push.sh:12]().

Sources: [ci/steps/docker-buildx-push.sh:1-15]()

## Security and Best Practices

### Custom Init Systems
While most images use `dumb-init` [ci/release-image/Dockerfile:12](), the OpenSUSE implementation utilizes `catatonit` as the init process [ci/release-image/Dockerfile.opensuse:21]() and a specialized entrypoint script [ci/release-image/entrypoint-catatonit.sh:27]().

### Best Practices Implemented
- **Signal Handling**: Ensures proper PID 1 management to handle `SIGTERM` correctly [ci/release-image/Dockerfile:61]().
- **Non-Root User**: Defaults to `USER 1000` (`coder`) to minimize the attack surface [ci/release-image/Dockerfile:58]().
- **Dynamic UID/GID**: Uses `fixuid` to allow the container to adapt to host volume permissions at runtime [ci/release-image/entrypoint.sh:6]().
- **Startup Hooks**: Provides an `ENTRYPOINTD` directory for user-defined initialization logic [ci/release-image/Dockerfile:52]().

Sources: [ci/release-image/Dockerfile:52-61](), [ci/release-image/entrypoint.sh:6](), [ci/release-image/Dockerfile.opensuse:21](), [ci/release-image/entrypoint-catatonit.sh:27]()

---

# Page: Kubernetes and Helm Deployment

# Kubernetes and Helm Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [ci/helm-chart/.helmignore](ci/helm-chart/.helmignore)
- [ci/helm-chart/Chart.yaml](ci/helm-chart/Chart.yaml)
- [ci/helm-chart/templates/NOTES.txt](ci/helm-chart/templates/NOTES.txt)
- [ci/helm-chart/templates/_helpers.tpl](ci/helm-chart/templates/_helpers.tpl)
- [ci/helm-chart/templates/deployment.yaml](ci/helm-chart/templates/deployment.yaml)
- [ci/helm-chart/templates/ingress.yaml](ci/helm-chart/templates/ingress.yaml)
- [ci/helm-chart/templates/pvc.yaml](ci/helm-chart/templates/pvc.yaml)
- [ci/helm-chart/templates/secrets.yaml](ci/helm-chart/templates/secrets.yaml)
- [ci/helm-chart/templates/service.yaml](ci/helm-chart/templates/service.yaml)
- [ci/helm-chart/templates/serviceaccount.yaml](ci/helm-chart/templates/serviceaccount.yaml)
- [ci/helm-chart/templates/tests/test-connection.yaml](ci/helm-chart/templates/tests/test-connection.yaml)
- [ci/helm-chart/values.yaml](ci/helm-chart/values.yaml)

</details>



This document describes the Helm chart for deploying code-server on Kubernetes clusters, including chart structure, configuration options, deployment patterns, and Kubernetes-specific considerations. For installation via package managers or standalone releases, see [5.1 Installation Methods](). For Docker-specific deployment, see [5.2 Docker Deployment]().

## Helm Chart Overview

The code-server Helm chart is located in `ci/helm-chart/` and provides a declarative way to deploy code-server on Kubernetes. The chart includes support for persistence, ingress, custom configurations, and sidecar containers.

### Chart Metadata

The chart metadata is defined in [ci/helm-chart/Chart.yaml:1-23](). The current application version is tracked as `4.135.0` [ci/helm-chart/Chart.yaml:23]().

| Attribute | Value | Source |
|-----------|-------|--------|
| Chart Name | `code-server` | [ci/helm-chart/Chart.yaml:2]() |
| Chart Version | `3.50.0` | [ci/helm-chart/Chart.yaml:18]() |
| App Version | `4.135.0` | [ci/helm-chart/Chart.yaml:23]() |
| Type | `application` | [ci/helm-chart/Chart.yaml:13]() |

**Sources:** [ci/helm-chart/Chart.yaml:1-23](), [ci/helm-chart/values.yaml:1-236]()

### Deployment Architecture

The following diagram bridges the high-level Kubernetes concepts to the specific entities defined in the Helm templates and `values.yaml`.

**Deployment Entity Mapping**
```mermaid
graph TB
    subgraph "Kubernetes Cluster"
        subgraph "code-server Pod"
            InitContainer["Init Container<br/>'init-chmod-data'<br/>(busybox:latest)"]
            MainContainer["Main Container<br/>Name: {{ .Chart.Name }}<br/>Image: codercom/code-server"]
            SidecarContainer["Sidecar Container<br/>'extraContainers'<br/>(e.g., docker-dind)"]
            
            InitContainer -.->|'chown' /home/coder| MainContainer
            MainContainer -.->|shares 'data' volume| SidecarContainer
        end
        
        ServiceResource["Service<br/>Name: code-server<br/>Port: {{ .Values.service.port }}"]
        PVCResource["PersistentVolumeClaim<br/>Name: 'data'<br/>Mount: /home/coder"]
        SecretResource["Secret<br/>Key: 'password'"]
        
        MainContainer --> PVCResource
        MainContainer -.->|Env: PASSWORD| SecretResource
        ServiceResource --> MainContainer
    end
    
    ExternalTraffic["External Traffic"] --> ServiceResource
```

**Sources:** [ci/helm-chart/templates/deployment.yaml:39-127](), [ci/helm-chart/templates/service.yaml:1-22](), [ci/helm-chart/templates/secrets.yaml:1-17]()

## Installation Process

### Basic Installation

To install the chart from the repository:

```console
$ git clone https://github.com/coder/code-server
$ cd code-server
$ helm upgrade --install code-server ci/helm-chart
```

This creates a release named `code-server` in the default namespace.

### Installation with Custom Values

Users can override defaults using `--set` or a custom `values.yaml` file.

```console
$ helm upgrade --install code-server ci/helm-chart \
  --set image.tag=4.135.0 \
  --set persistence.size=20Gi
```

**Sources:** [ci/helm-chart/values.yaml:9-10](), [ci/helm-chart/values.yaml:142]()

## Configuration System

### values.yaml Options

The configuration system is defined in [ci/helm-chart/values.yaml:1-236]().

| Category | Key | Default | Description |
|----------|-----|---------|-------------|
| **Image** | `image.repository` | `codercom/code-server` | Container image repository [ci/helm-chart/values.yaml:8]() |
| | `image.tag` | `4.135.0` | Image version [ci/helm-chart/values.yaml:9]() |
| **Auth** | `existingSecret` | `""` | Existing secret for password [ci/helm-chart/values.yaml:23]() |
| **Service** | `service.type` | `ClusterIP` | Kubernetes service type [ci/helm-chart/values.yaml:49]() |
| | `service.port` | `8080` | Internal port [ci/helm-chart/values.yaml:50]() |
| **Storage** | `persistence.enabled` | `true` | Enable persistent storage [ci/helm-chart/values.yaml:131]() |
| | `persistence.size` | `10Gi` | Size of the PVC [ci/helm-chart/values.yaml:142]() |
| **Security** | `securityContext.runAsUser` | `1000` | UID for the process [ci/helm-chart/values.yaml:104]() |

**Sources:** [ci/helm-chart/values.yaml:1-236]()

## Persistence and Storage

### Volume Initialization and Permissions

Because code-server runs as a non-root user (`UID 1000`), the Helm chart includes a `volumePermissions` init container to ensure the persistent volume is writable.

```mermaid
graph LR
    subgraph "Initialization Flow"
        Step1["InitContainer: 'init-chmod-data'"]
        Step2["Command: chown -R 1000:1000 /home/coder"]
        Step3["MainContainer: code-server"]
    end
    Step1 --> Step2
    Step2 --> Step3
```

The `init-chmod-data` container runs as `runAsUser: 0` (root) to modify ownership of the mount point at `/home/coder` [ci/helm-chart/templates/deployment.yaml:41-54]().

**Sources:** [ci/helm-chart/templates/deployment.yaml:38-58](), [ci/helm-chart/values.yaml:93-96]()

## Advanced Customization

### Extra Containers and Sidecars

The chart allows injecting additional containers into the pod via `extraContainers` [ci/helm-chart/values.yaml:168](). This is frequently used for Docker-in-Docker (DinD) configurations, where the `DOCKER_HOST` environment variable must be set to `tcp://localhost:2376` or similar [ci/helm-chart/values.yaml:85-87]().

**Sidecar Entity Association**
```mermaid
graph TB
    subgraph "Pod Specification"
        Deployment["deployment.yaml"]
        Values["values.yaml"]
    end

    subgraph "Container Entities"
        Main["Main: code-server"]
        Sidecar["Sidecar: extraContainers"]
    end

    Values -- "tpl .Values.extraContainers" --> Deployment
    Deployment -- "spawns" --> Main
    Deployment -- "spawns" --> Sidecar
```

**Sources:** [ci/helm-chart/templates/deployment.yaml:60-62](), [ci/helm-chart/values.yaml:168-188]()

### Init Containers for Customization

`extraInitContainers` can be used to pre-install extensions or configure the environment before the main process starts [ci/helm-chart/values.yaml:190]().

Example configuration for pre-installing extensions:
```yaml
extraInitContainers: |
  - name: customization
    image: {{ .Values.image.repository }}:{{ .Values.image.tag }}
    command:
      - sh
      - -c
      - "code-server --install-extension ms-python.python"
    volumeMounts:
      - name: data
        mountPath: /home/coder
```

**Sources:** [ci/helm-chart/values.yaml:190-208](), [ci/helm-chart/templates/deployment.yaml:55-57]()

### Resource Probes

The chart configures Kubernetes Liveness and Readiness probes to monitor the health of the code-server instance. Both probes target the `/healthz` endpoint on the `http` port [ci/helm-chart/templates/deployment.yaml:128-139]().

**Sources:** [ci/helm-chart/templates/deployment.yaml:128-139](), [ci/helm-chart/values.yaml:118-122]()

## Kubernetes-Specific Considerations

### Security Context

The chart defaults to running code-server as user `1000` with an `fsGroup` of `1000` [ci/helm-chart/values.yaml:101-104](). This aligns with the default `coder` user in the official Docker image.

### Ingress and TLS

Ingress is disabled by default [ci/helm-chart/values.yaml:53](). When enabled, it supports standard Kubernetes Ingress controllers (via `ingressClassName`) and TLS termination via secrets [ci/helm-chart/values.yaml:60-65](). The chart handles different API versions for Ingress based on the Kubernetes version [ci/helm-chart/templates/ingress.yaml:4-10]().

**Sources:** [ci/helm-chart/values.yaml:52-65](), [ci/helm-chart/templates/ingress.yaml:1-63]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/dev/postinstall.sh](ci/dev/postinstall.sh)
- [ci/dev/test-e2e.sh](ci/dev/test-e2e.sh)
- [ci/dev/test-integration.sh](ci/dev/test-integration.sh)
- [ci/dev/test-unit.sh](ci/dev/test-unit.sh)
- [test/e2e/baseFixture.ts](test/e2e/baseFixture.ts)
- [test/e2e/codeServer.test.ts](test/e2e/codeServer.test.ts)
- [test/e2e/models/CodeServer.ts](test/e2e/models/CodeServer.ts)
- [test/e2e/terminal.test.ts](test/e2e/terminal.test.ts)
- [test/package-lock.json](test/package-lock.json)
- [test/package.json](test/package.json)
- [test/playwright.config.ts](test/playwright.config.ts)
- [test/utils/constants.ts](test/utils/constants.ts)

</details>



This document covers the comprehensive testing infrastructure for code-server, including unit tests, integration tests, end-to-end tests, and security testing. The testing system ensures code quality, validates functionality across different scenarios, and provides automated validation in the CI/CD pipeline.

For information about the CI/CD pipeline orchestration, see [Build Pipeline Overview](#4.1). For security-specific testing procedures, see [Security Testing](#6.3).

## Testing Strategy Overview

The code-server testing infrastructure implements a multi-layered testing strategy that validates functionality from individual units to complete user workflows:

```mermaid
graph TB
    subgraph "Test Types"
        A["Unit Tests"] --> B["Jest Framework"]
        C["Integration Tests"] --> D["Standalone Binary Testing"]  
        E["End-to-End Tests"] --> F["Playwright Browser Automation"]
        G["Security Tests"] --> H["Automated Scanning"]
    end
    
    subgraph "Test Infrastructure"
        I["test/package.json"] --> J["Test Dependencies"]
        K["baseFixture.ts"] --> L["Test Setup & Teardown"]
        M["CodeServer Model"] --> N["Test Instance Management"]
        O["CodeServerPage Model"] --> P["Page Object Pattern"]
    end
    
    subgraph "Execution Environment"
        Q["ci/dev/test-unit.sh"] --> R["Jest Test Runner"]
        S["ci/dev/test-e2e.sh"] --> T["Playwright Test Runner"] 
        U["ci/dev/test-integration.sh"] --> V["Binary Validation"]
    end
    
    B --> R
    F --> T
    D --> V
    
    J --> R
    J --> T
    L --> R
    L --> T
    M --> T
    O --> T
```

**Test Framework Architecture**
```mermaid
graph LR
    subgraph "Test Dependencies"
        A["@playwright/test"] --> B["Browser Automation"]
        C["jest"] --> D["Unit Test Runner"]
        E["@jest-mock/express"] --> F["Express Route Mocking"]
        G["@types/jest"] --> H["TypeScript Support"]
        I["ts-jest"] --> J["TypeScript Integration"]
    end
    
    subgraph "Test Models"
        K["CodeServer class"] --> L["Process Management"]
        M["CodeServerPage class"] --> N["Page Interactions"]
    end
    
    subgraph "Test Execution"
        Q["test-unit.sh"] --> R["./test/node_modules/.bin/jest"]
        S["test-e2e.sh"] --> T["./test/node_modules/.bin/playwright"]
        U["test-integration.sh"] --> V["Binary Validation"]
    end
    
    B --> N
    D --> R
    F --> R
    L --> T
    N --> T
```

Sources: [test/package.json:4-20](), [ci/dev/test-unit.sh:1-15](), [ci/dev/test-e2e.sh:1-50](), [test/e2e/models/CodeServer.ts:37-37](), [test/e2e/baseFixture.ts:49-61]()

## Test Framework Configuration

The testing infrastructure uses a dedicated package.json configuration located in the `test/` directory to isolate test dependencies and prevent conflicts with the VS Code submodule, which uses Mocha [test/package.json:3-4]().

| Framework | Purpose | Key Dependencies |
|-----------|---------|------------------|
| Jest | Unit testing | `jest@^27.3.1`, `ts-jest@^27.0.7` |
| Playwright | E2E testing | `@playwright/test@^1.61.0`, `playwright@^1.61.0` |
| JSDOM | DOM simulation | `jsdom@^16.4.0` |

### Playwright Configuration

The Playwright configuration in [test/playwright.config.ts:12-43]() defines browser test execution:

**Test Execution Settings**
| Setting | Value | Purpose |
|---------|-------|---------|
| `testDir` | `path.join(__dirname, "e2e")` | E2E test directory [test/playwright.config.ts:13]() |
| `timeout` | `60000` | 60 second timeout per test [test/playwright.config.ts:14]() |
| `retries` | `process.env.CI ? 2 : 1` | Retry flaky tests in CI [test/playwright.config.ts:15]() |
| `globalSetup` | `require.resolve("./utils/globalE2eSetup.ts")` | E2E initialization [test/playwright.config.ts:18]() |
| `use.headless` | `true` | Run browsers headless [test/playwright.config.ts:22]() |
| `use.video` | `"retain-on-failure"` | Record failed test videos [test/playwright.config.ts:23]() |

**Browser Projects**
Only Chromium is currently enabled for E2E tests [test/playwright.config.ts:28-30](). Firefox is disabled due to context menu bugs in the file tree [test/playwright.config.ts:31-35]().

Sources: [test/package.json:1-28](), [test/playwright.config.ts:1-45]()

## Test Execution Scripts

The testing infrastructure provides shell scripts in `ci/dev/` for different test types:

| Script | Purpose |
|--------|---------|
| `test-unit.sh` | Runs Jest unit tests targeting `./test/unit/.*ts` [ci/dev/test-unit.sh:12]() |
| `test-integration.sh` | Validates the built binary functionality using Jest [ci/dev/test-integration.sh:36]() |
| `test-e2e.sh` | Orchestrates Playwright E2E tests [ci/dev/test-e2e.sh:47]() |

### End-to-End Test Runner (ci/dev/test-e2e.sh)

The E2E runner ensures the environment is prepared before starting Playwright:
1.  Builds the `test-extension` used for validating extension loading [ci/dev/test-e2e.sh:16-19]().
2.  Verifies the presence of `code-server` build artifacts in `out/` [ci/dev/test-e2e.sh:34-38]().
3.  Verifies the VS Code submodule build in `lib/vscode/out/` [ci/dev/test-e2e.sh:40-44]().
4.  Invokes `playwright test` within the `test/` directory [ci/dev/test-e2e.sh:46-47]().

Sources: [ci/dev/test-e2e.sh:1-50](), [ci/dev/test-unit.sh:1-15](), [ci/dev/test-integration.sh:1-39]()

## Test Utilities and Models

The E2E infrastructure relies on abstraction models to manage the `code-server` process and the browser page.

**Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language"
        A["Server Process"]
        B["Browser Page"]
        C["Test Fixture"]
        D["Temporary Workspace"]
    end
    
    subgraph "Code Entities"
        A --> E["CodeServer class"]
        B --> F["CodeServerPage class"]
        C --> G["baseFixture.ts"]
        D --> H["tmpdir()"]
    end
    
    subgraph "Source Files"
        E --> I["test/e2e/models/CodeServer.ts"]
        F --> I
        G --> J["test/e2e/baseFixture.ts"]
        H --> K["test/utils/helpers.ts"]
    end
```

**Key Test Components**
| Component | Purpose |
|-----------|---------|
| `CodeServer` | Spawns and manages the `code-server` child process, extracting the listening address from stdout [test/e2e/models/CodeServer.ts:37-203](). |
| `CodeServerPage` | Provides high-level abstractions for interacting with the VS Code UI (e.g., `focusTerminal`, `openFile`) [test/e2e/baseFixture.ts:51-60](). |
| `describe` | A wrapper for `test.describe` that handles automatic spawning and cleanup of `CodeServer` instances [test/e2e/baseFixture.ts:11-38](). |
| `test.extend` | Extends Playwright's base test with `codeServer` and `codeServerPage` fixtures [test/e2e/baseFixture.ts:49-61](). |

Sources: [test/e2e/models/CodeServer.ts:1-226](), [test/e2e/baseFixture.ts:1-64](), [test/utils/helpers.ts:10-10]()

## Child Pages

For detailed documentation on specific testing domains, see the following pages:

- [Unit and Integration Tests](#6.1) — Details on Jest configuration, coverage requirements, and testing individual Node.js components and built binaries.
- [End-to-End Testing](#6.2) — Deep dive into the Playwright framework, the `CodeServer` process model, and automated browser testing patterns.
- [Security Testing](#6.3) — Documentation on security scanning with CodeQL and Trivy, vulnerability management, and automated SARIF reporting.

---

# Page: Unit and Integration Tests

# Unit and Integration Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/node/heart.ts](src/node/heart.ts)
- [src/node/settings.ts](src/node/settings.ts)
- [test/integration/installExtension.test.ts](test/integration/installExtension.test.ts)
- [test/unit/helpers.test.ts](test/unit/helpers.test.ts)
- [test/unit/node/heart.test.ts](test/unit/node/heart.test.ts)
- [test/unit/node/main.test.ts](test/unit/node/main.test.ts)
- [test/unit/node/settings.test.ts](test/unit/node/settings.test.ts)
- [test/unit/node/update.test.ts](test/unit/node/update.test.ts)
- [test/utils/helpers.ts](test/utils/helpers.ts)
- [test/utils/httpserver.ts](test/utils/httpserver.ts)
- [test/utils/runCodeServerCommand.ts](test/utils/runCodeServerCommand.ts)

</details>



This document describes the Jest-based unit and integration testing infrastructure for code-server. It covers test organization, execution, coverage requirements, and testing utilities. For end-to-end browser testing with Playwright, see [End-to-End Testing](./6.2). For security-focused testing including CodeQL and Trivy, see [6.3 Security Testing](./6.3).

## Overview

code-server uses Jest as the primary testing framework for unit and integration tests. Unit tests validate individual components and modules in isolation, while integration tests verify the behavior of the standalone release binary. Both test types are written in TypeScript and compiled using `ts-jest`.

The testing infrastructure is organized to keep Jest dependencies separate from the main application dependencies to avoid type conflicts with VS Code's internal testing framework.

**Sources:** [package.json:108-112](), [package.json:20-21]()

## Test Framework Configuration

### Jest Configuration

Jest is configured in the root `package.json` with specific settings for TypeScript compilation, coverage collection, and module resolution.

| Configuration | Value | Purpose |
|--------------|-------|---------|
| `transform` | `ts-jest` | Compiles TypeScript test files using `ts-jest` [package.json:109-111]() |
| `testEnvironment` | `node` | Tests run in a Node.js environment [package.json:112]() |
| `testPathIgnorePatterns` | `/node_modules/`, `/lib/`, `/out/`, `test/e2e` | Excludes compiled files and E2E tests from Jest [package.json:113-118]() |
| `collectCoverageFrom` | `<rootDir>/src/**/*.ts` | Includes all source TypeScript files in coverage reports [package.json:120-122]() |
| `coverageThreshold.global.lines` | 60 | Requires minimum 60% line coverage [package.json:133-137]() |
| `globalSetup` | `test/utils/globalUnitSetup.ts` | Initial environment setup for all tests [package.json:150]() |

### Dependency Management

Testing dependencies are listed in the root `devDependencies`. A `postinstall.sh` script is used to handle additional setup requirements.

**Sources:** [package.json:38-67](), [package.json:27]()

## Test Organization

### Directory Structure

```mermaid
graph TB
    subgraph "Testing Infrastructure"
        Root["Repository Root"]
        TestDir["test/"]
        UnitDir["test/unit/"]
        IntegrationDir["test/integration/"]
        UtilsDir["test/utils/"]
        E2EDir["test/e2e/"]
        
        UnitNode["test/unit/node/"]
        
        Root --> TestDir
        TestDir --> UnitDir
        TestDir --> IntegrationDir
        TestDir --> UtilsDir
        TestDir --> E2EDir
        
        UnitDir --> UnitNode
        
        UnitNode -.-> HeartTest["heart.test.ts"]
        UnitNode -.-> UpdateTest["update.test.ts"]
        IntegrationDir -.-> InstallExtTest["installExtension.test.ts"]
        UtilsDir -.-> Helpers["helpers.ts"]
        UtilsDir -.-> HttpSrv["httpserver.ts"]
    end
```

**Sources:** [test/unit/node/heart.test.ts:4-5](), [test/unit/node/update.test.ts:7](), [test/integration/installExtension.test.ts:1-2](), [test/utils/helpers.ts:1-7]()

### Key Test Components

| Directory | Purpose |
|-----------|---------|
| `test/unit/` | Unit tests for isolated components like `Heart` [test/unit/node/heart.test.ts:7]() or `UpdateProvider` [test/unit/node/update.test.ts:9]() |
| `test/integration/` | Integration tests for CLI commands and extensions [test/integration/installExtension.test.ts:4]() |
| `test/utils/` | Shared test utilities, HTTP mocks, and helpers [test/utils/helpers.ts:13]() |

## Unit Tests

### Heartbeat Unit Testing
The `Heart` class is tested to ensure it correctly manages activity state and writes to a heartbeat file. The tests use `jest.useFakeTimers()` to validate the 60-second interval logic.

**Sources:** [test/unit/node/heart.test.ts:23](), [test/unit/node/heart.test.ts:101](), [src/node/heart.ts:8-10]()

### Settings Provider Testing
`SettingsProvider` is tested for its ability to read/write JSON configuration files and handle file system errors like `ENOENT`.

**Sources:** [test/unit/node/settings.test.ts:7-62](), [src/node/settings.ts:10-42]()

### Test Utilities and Helpers

The `test/utils/helpers.ts` provides essential functions for test environment management:

| Function | Purpose | Implementation |
|---------|---------|----------------|
| `mockLogger()` | Suppresses console and logger output | `jest.spyOn(logger, "debug").mockImplementation()` [test/utils/helpers.ts:13-26]() |
| `tmpdir()` | Creates a unique temp directory | `path.join(os.tmpdir(), 'code-server/tests/...')` [test/utils/helpers.ts:42-47]() |
| `useEnv()` | Safely sets and resets environment variables | Returns `[setValue, resetValue]` [test/utils/helpers.ts:55-71]() |
| `getAvailablePort()` | Finds a free TCP port for test servers | Uses `net.createServer().listen(0)` [test/utils/helpers.ts:78-91]() |
| `listenOn()` | Mocks VS Code socket paths | Creates `net.Server` for provided paths [test/utils/helpers.ts:151-187]() |

**Sources:** [test/utils/helpers.ts:13-187]()

### Mocking Infrastructure

```mermaid
classDiagram
    class HttpServer {
        -hs: http.Server
        +listen(fn: RequestListener)
        +fetch(path: string)
        +ws(path: string)
        +port() number
    }
    class Helpers {
        +mockLogger()
        +tmpdir(testName)
        +useEnv(key)
        +getAvailablePort()
    }
    HttpServer ..> Helpers : uses getAvailablePort
    UpdateProviderTest ..> HttpServer : uses for mock API
```

**Sources:** [test/utils/httpserver.ts:13-106](), [test/unit/node/update.test.ts:12-71]()

## Integration Tests

### Command Line Integration
Integration tests verify the application's behavior when invoked via the CLI. The `runCodeServerCommand` utility executes the binary (located by default in `release-standalone/bin/code-server`) with specific flags and environment variables.

**Example: Extension Installation Test**
The `--install-extension` test verifies that the extension gallery configuration is respected.

**Sources:** [test/integration/installExtension.test.ts:14-21](), [test/utils/runCodeServerCommand.ts:9-19]()

## Execution and Requirements

### Local Execution
Tests are run via npm scripts which call shell scripts in `ci/dev/`:
- **Unit Tests:** `npm run test:unit` calls `./ci/dev/test-unit.sh` [package.json:20]()
- **Integration Tests:** `npm run test:integration` calls `./ci/dev/test-integration.sh` [package.json:21]()

### Coverage Requirements
The project enforces a global coverage threshold of 60% for lines. Coverage is collected from the `src/` directory and reported in formats including `json`, `text`, and `clover`.

**Sources:** [package.json:119-137]()

## Testing Architecture Diagram

The following diagram maps natural language testing concepts to specific code entities and files.

```mermaid
graph TD
    subgraph "Natural Language Space"
        MockAPI["Mock Update Server"]
        TempFiles["Temporary Test Files"]
        EnvMgmt["Environment Variable Management"]
        CliTest["CLI Command Integration"]
        Heartbeat["Heartbeat Monitor"]
    end

    subgraph "Code Entity Space"
        HttpSrv["HttpServer class<br/>test/utils/httpserver.ts"]
        TmpDirFn["tmpdir() function<br/>test/utils/helpers.ts"]
        UseEnvFn["useEnv() function<br/>test/utils/helpers.ts"]
        RunCmd["runCodeServerCommand()<br/>test/utils/runCodeServerCommand.ts"]
        HeartClass["Heart class<br/>src/node/heart.ts"]
    end

    MockAPI --> HttpSrv
    TempFiles --> TmpDirFn
    EnvMgmt --> UseEnvFn
    CliTest --> RunCmd
    Heartbeat --> HeartClass
```

**Sources:** [test/utils/httpserver.ts:13](), [test/utils/helpers.ts:42](), [test/utils/helpers.ts:55](), [test/utils/runCodeServerCommand.ts:9](), [src/node/heart.ts:8]()

---

# Page: End-to-End Testing

# End-to-End Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/e2e/baseFixture.ts](test/e2e/baseFixture.ts)
- [test/e2e/codeServer.test.ts](test/e2e/codeServer.test.ts)
- [test/e2e/downloads.test.ts](test/e2e/downloads.test.ts)
- [test/e2e/extensions.test.ts](test/e2e/extensions.test.ts)
- [test/e2e/github.test.ts](test/e2e/github.test.ts)
- [test/e2e/login.test.ts](test/e2e/login.test.ts)
- [test/e2e/logout.test.ts](test/e2e/logout.test.ts)
- [test/e2e/models/CodeServer.ts](test/e2e/models/CodeServer.ts)
- [test/e2e/openHelpAbout.test.ts](test/e2e/openHelpAbout.test.ts)
- [test/e2e/terminal.test.ts](test/e2e/terminal.test.ts)
- [test/e2e/uploads.test.ts](test/e2e/uploads.test.ts)
- [test/playwright.config.ts](test/playwright.config.ts)
- [test/utils/constants.ts](test/utils/constants.ts)

</details>



## Purpose and Scope

This document explains the Playwright-based end-to-end (E2E) testing framework used in code-server. It covers the test infrastructure, the `CodeServer` and `CodeServerPage` classes that manage test instances, test fixtures, and common testing patterns. 

The E2E testing framework validates the full code-server application running in real browsers, testing user-facing functionality like authentication, editor interactions, terminal access, and VS Code integration features.

## E2E Testing Architecture

The E2E testing system uses Playwright to drive real browser instances and interact with code-server. Tests spawn isolated code-server processes with their own workspaces and data directories to prevent test interference.

```mermaid
graph TB
    subgraph "Test Execution"
        TestRunner["Playwright Test Runner<br/>@playwright/test"]
        Config["playwright.config.ts"]
    end
    
    subgraph "Test Infrastructure"
        BaseFixture["baseFixture.ts"]
        DescribeWrapper["describe() function"]
        TestExtension["test.extend()"]
    end
    
    subgraph "Test Helpers (Code Entity Space)"
        CodeServerClass["class CodeServer<br/>test/e2e/models/CodeServer.ts"]
        CodeServerPageClass["class CodeServerPage<br/>test/e2e/models/CodeServer.ts"]
    end
    
    subgraph "Test Suites"
        LoginTest["login.test.ts"]
        TerminalTest["terminal.test.ts"]
        CodeServerTest["codeServer.test.ts"]
        DownloadsTest["downloads.test.ts"]
    end
    
    subgraph "Code-Server Process"
        CSProcess["child_process.spawn('node')"]
        Workspace["Temporary Workspace<br/>settings.json"]
    end
    
    subgraph "Browser"
        Page["Playwright Page Object"]
        Editor["VS Code Editor UI"]
    end
    
    TestRunner --> BaseFixture
    BaseFixture --> DescribeWrapper
    BaseFixture --> TestExtension
    
    DescribeWrapper --> CodeServerClass
    TestExtension --> CodeServerPageClass
    
    LoginTest --> BaseFixture
    TerminalTest --> BaseFixture
    CodeServerTest --> BaseFixture
    DownloadsTest --> BaseFixture
    
    CodeServerClass -->|spawns| CSProcess
    CodeServerClass -->|creates| Workspace
    
    CodeServerPageClass -->|wraps| Page
    Page -->|interacts with| Editor
    Editor -->|served by| CSProcess
```

Sources: [test/e2e/baseFixture.ts:1-64](), [test/e2e/models/CodeServer.ts:37-260](), [test/playwright.config.ts:1-45]()

### Test Configuration

The Playwright configuration is managed via `@playwright/test`. The tests are located in `test/e2e` and primarily use Chromium.

| Configuration | Value | Purpose |
|--------------|-------|---------|
| **Test Directory** | `test/e2e` | Location of E2E test files [test/playwright.config.ts:13]() |
| **Timeout** | 60000ms | Each test is given 60 seconds [test/playwright.config.ts:14]() |
| **Retries** | CI: 2, Local: 1 | Handles flakiness [test/playwright.config.ts:15]() |
| **Global Setup** | `globalE2eSetup.ts` | One-time setup before all tests [test/playwright.config.ts:18]() |

Sources: [test/playwright.config.ts:1-45](), [test/e2e/login.test.ts:4-61]()

## CodeServer Class: Process Management

The `CodeServer` class manages the code-server process lifecycle. Each test suite gets its own isolated instance with a unique workspace and data directory.

```mermaid
graph TB
    subgraph "CodeServer Class Methods"
        Constructor["new CodeServer()"]
        Address["async address()"]
        Spawn["private async spawn()"]
        CreateWorkspace["private async createWorkspace()"]
        Close["async close()"]
    end
    
    subgraph "External Dependencies"
        CP["child_process.spawn"]
        FS["fs.promises"]
        IdleTimer["idleTimer()"]
    end
    
    Constructor --> Address
    Address -->|if !this.process| Spawn
    Spawn --> CreateWorkspace
    CreateWorkspace -->|mkdir/writeFile| FS
    Spawn -->|node entry.ts| CP
    CP -->|stdout| OnLine["onLine() helper"]
    OnLine -->|regex match| AddressFound["Extract httpAddress"]
    Spawn -->|timeout check| IdleTimer
```

Sources: [test/e2e/models/CodeServer.ts:37-260]()

### CodeServer Initialization

The `CodeServer` constructor [test/e2e/models/CodeServer.ts:42-50]() accepts:
- `name`: Test suite name for logging.
- `args`: Additional CLI arguments for code-server.
- `env`: Environment variables for the process.
- `_workspaceDir`: Optional workspace directory (creates temp if not provided).
- `entry`: Entry point (defaults to `CODE_SERVER_TEST_ENTRY` or `.`).

### Workspace Creation

Each test instance gets an isolated workspace directory created by `createWorkspace()` [test/e2e/models/CodeServer.ts:78-116](). This includes:
- **User/settings.json**: Configured with `"workbench.startupEditor": "none"` and `"workbench.welcomePage.experimentalOnboarding": false` [test/e2e/models/CodeServer.ts:84-88]() to skip UI noise.
- **languagepacks.json**: Seeded with a Spanish language pack for internationalization testing [test/e2e/models/CodeServer.ts:93-114]().

### Process Spawning and Address Extraction

The `spawn()` method [test/e2e/models/CodeServer.ts:122-203]() starts code-server and extracts the HTTP address from stdout:

1. **Argument Defaults**: Forces `--auth none` (unless overridden) and `--bind-addr 127.0.0.1:0` to use a random available port [test/e2e/models/CodeServer.ts:124-133]().
2. **Environment**: Sets `VSCODE_IPC_HOOK_CLI: ""` to prevent the test process from connecting to an existing code-server instance [test/e2e/models/CodeServer.ts:143]().
3. **Address Extraction**: Uses a regex to match `HTTPS? server listening on (https?:\/\/[.:\d]+)` [test/e2e/models/CodeServer.ts:183]().
4. **Localhost Swap**: Replaces `127.0.0.1` with `localhost` to ensure cookies work correctly [test/e2e/models/CodeServer.ts:187]().

## CodeServerPage Class: Page Object Model

The `CodeServerPage` class implements the Page Object Model pattern, wrapping Playwright's `Page` object with code-server-specific interaction methods.

### Key Methods and Interactions

| Method | Implementation Detail | Source |
|--------|-----------------------|--------|
| `navigate()` | Navigates to the address and calls `reloadUntilEditorIsReady()`. | [test/e2e/models/CodeServer.ts:299-311]() |
| `reloadUntilEditorIsReady()` | Retries reloading if the editor is not visible, handling browser-specific load bugs. | [test/e2e/models/CodeServer.ts:318-346]() |
| `isEditorVisible()` | Checks for the existence of the `.part.editor` CSS selector. | [test/e2e/models/CodeServer.ts:351-353]() |
| `focusTerminal()` | Executes "Terminal: Create New Terminal" via command palette and waits for focus. | [test/e2e/models/CodeServer.ts:379-398]() |
| `navigateMenus()` | Clicks through VS Code top-level menus (e.g., ["File", "Save"]). | [test/e2e/models/CodeServer.ts:438-440]() |
| `openContextMenu()` | Simulates a right-click on a specific selector. | [test/e2e/models/CodeServer.ts:427-431]() |

Sources: [test/e2e/models/CodeServer.ts:269-597]()

## Test Fixtures and Infrastructure

The test infrastructure provides fixtures that automatically manage code-server instances and page setup.

### describe() Wrapper Function

The `describe()` function [test/e2e/baseFixture.ts:11-38]() wraps `test.describe()` to create and manage code-server instances. It registers an `afterAll` hook to ensure the `CodeServer` process is closed [test/e2e/baseFixture.ts:23-25]().

### test Extension

The custom `test` object extends Playwright's base test with the `codeServerPage` fixture [test/e2e/baseFixture.ts:49-61](). This fixture:
1. Sets up a dialog handler to auto-accept (preventing "unsaved changes" blocks) [test/e2e/baseFixture.ts:55]().
2. Creates the `CodeServerPage` wrapper.
3. Automatically calls `navigate()` before the test body runs.

## Test Patterns and Examples

### Authentication Testing

Login tests [test/e2e/login.test.ts]() validate the password flow and rate limiting:
- **Successful Login**: Fills `.password` and clicks `.submit` [test/e2e/login.test.ts:12-14]().
- **Rate Limiting**: Verifies that after 14 unsuccessful attempts, the 15th attempt returns "Login rate limited!" [test/e2e/login.test.ts:46-60]().

### Terminal and CLI Testing

Terminal tests [test/e2e/terminal.test.ts]() validate the environment and CLI integration:
- **Proxy URI**: Checks if `VSCODE_PROXY_URI` is accessible within the terminal by printing it to a named pipe [test/e2e/terminal.test.ts:14-31]().
- **CLI Interaction**: Verifies that running `code-server <file>` in the integrated terminal opens a new tab in the editor [test/e2e/terminal.test.ts:34-44]().

### Feature Flags (Downloads)

Tests in `downloads.test.ts` demonstrate how to test specific CLI flags:
- **Enabled**: Uses default flags to verify "Download..." is visible in context menus [test/e2e/downloads.test.ts:6-22]().
- **Disabled**: Uses `--disable-file-downloads` and asserts the "Download..." option is hidden [test/e2e/downloads.test.ts:60-76]().

### Extension Integration

The framework supports testing extensions by pointing to an extensions directory:
- **Proxy Access**: Verifies that extensions can access the `VSCODE_PROXY_URI` via the `code-server: Get proxy URI` command [test/e2e/extensions.test.ts:8-17]().
- **GitHub Auth**: If a `GITHUB_TOKEN` is present, it tests the GitHub Pull Requests extension login flow [test/e2e/github.test.ts:4-17]().

Sources: [test/e2e/login.test.ts:1-62](), [test/e2e/terminal.test.ts:1-53](), [test/e2e/downloads.test.ts:1-108](), [test/e2e/extensions.test.ts:1-36](), [test/e2e/github.test.ts:1-38]()

---

# Page: Security Testing

# Security Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/codecov.yml](.github/codecov.yml)
- [.github/workflows/security.yaml](.github/workflows/security.yaml)
- [.github/workflows/trivy-docker.yaml](.github/workflows/trivy-docker.yaml)

</details>



This document covers the automated security testing infrastructure in code-server, including vulnerability scanning, static code analysis, dependency security auditing, and security-focused integration testing. The security testing system ensures that code-server deployments are secure by default and that security vulnerabilities are detected early in the development lifecycle.

## Security Testing Architecture

The security testing system operates through multiple automated workflows that provide comprehensive coverage of different attack vectors and vulnerability types.

### Security Testing Workflow Overview

```mermaid
graph TB
    subgraph "Trigger Events"
        A["push to main"] --> B["Security Workflow"]
        C["pull_request"] --> B
        D["schedule: 15 10 * * *"] --> E["Trivy Docker Workflow"]
        F["schedule: 17 15 * * 1"] --> B
        G["workflow_dispatch"] --> E
    end
    
    subgraph "Security Workflow Jobs"
        B --> H["audit"]
        B --> I["trivy-scan-repo"]
        B --> J["codeql-analyze"]
    end
    
    subgraph "Trivy Docker Workflow Jobs"
        E --> K["trivy-scan-image"]
    end
    
    subgraph "Security Outputs"
        H --> L["npm audit results"]
        I --> M["trivy-repo-results.sarif"]
        J --> N["CodeQL SARIF results"]
        K --> O["trivy-image-results.sarif"]
        M --> P["GitHub Security Tab"]
        N --> P
        O --> P
    end
    
    style B fill:none
    style E fill:none
    style P fill:none
```

Sources: [.github/workflows/security.yaml:1-92](), [.github/workflows/trivy-docker.yaml:1-63]()

## Vulnerability Scanning

### Trivy Repository Scanning

The `trivy-scan-repo` job performs filesystem-based vulnerability scanning of the entire repository, including source code, configuration files, and dependency manifests.

```mermaid
graph LR
    subgraph "Trivy Repository Scan"
        A["actions/checkout@3d3c42e"] --> B["aquasecurity/trivy-action"]
        B --> C["scan-type: fs"]
        C --> D["scan-ref: ."]
        D --> E["ignore-unfixed: true"]
        E --> F["format: template"]
        F --> G["template: @/contrib/sarif.tpl"]
        G --> H["severity: HIGH,CRITICAL"]
        H --> I["trivy-repo-results.sarif"]
        I --> J["github/codeql-action/upload-sarif@5595cca"]
    end
    
    style I fill:none
```

The repository scan configuration focuses on high and critical severity vulnerabilities and outputs results in SARIF format for integration with GitHub's security features.

Sources: [.github/workflows/security.yaml:41-68]()

### Trivy Docker Image Scanning

A dedicated workflow scans the published Docker image `docker.io/codercom/code-server:latest` for vulnerabilities on a nightly schedule.

```mermaid
graph TB
    subgraph "Docker Image Security Scan"
        A["Nightly Schedule: 15 10 * * *"] --> B["trivy-scan-image"]
        B --> C["image-ref: docker.io/codercom/code-server:latest"]
        C --> D["ignore-unfixed: true"]
        D --> E["format: sarif"]
        E --> F["severity: HIGH,CRITICAL"]
        F --> G["trivy-image-results.sarif"]
        G --> H["Upload to Security Tab"]
    end
    
    subgraph "Permissions"
        I["security-events: write"]
        J["contents: read"]
    end
    
    I --> B
    J --> B
    
    style A fill:none
    style H fill:none
```

The Docker scanning runs independently from the main security workflow to ensure continuous monitoring of published container images.

Sources: [.github/workflows/trivy-docker.yaml:20-63]()

## Static Code Analysis

### CodeQL Semantic Analysis

The `codeql-analyze` job performs semantic code analysis to detect security vulnerabilities, code quality issues, and potential bugs in JavaScript/TypeScript code.

```mermaid
graph LR
    subgraph "CodeQL Analysis Pipeline"
        A["actions/checkout@3d3c42e"] --> B["github/codeql-action/init@5595cca"]
        B --> C["config-file: ./.github/codeql-config.yml"]
        C --> D["languages: javascript"]
        D --> E["github/codeql-action/autobuild@5595cca"]
        E --> F["github/codeql-action/analyze@5595cca"]
        F --> G["SARIF Results"]
        G --> H["Security Events Upload"]
    end
    
    subgraph "Required Permissions"
        I["actions: read"]
        J["contents: read"]
        K["security-events: write"]
    end
    
    I --> B
    J --> A
    K --> H
    
    style G fill:none
```

CodeQL automatically builds the project and analyzes the resulting code for security patterns defined in the `.github/codeql-config.yml` configuration file.

Sources: [.github/workflows/security.yaml:69-92]()

## Dependency Security Testing

### NPM Audit

The `audit` job in the security workflow performs comprehensive dependency vulnerability scanning using NPM's built-in audit functionality.

```mermaid
graph LR
    subgraph "NPM Dependency Audit"
        A["Package.json Changes"] --> B["actions/setup-node@8207627"]
        B --> C["node-version-file: .node-version"]
        C --> D["npm audit"]
        D --> E["Vulnerability Report"]
    end
    
    subgraph "Trigger Conditions"
        F["push: package.json"] --> A
        G["pull_request: package.json"] --> A
        H["schedule: 17 15 * * 1"] --> A
    end
    
    style E fill:none
```

The audit runs automatically when `package.json` changes and weekly on Monday mornings to catch newly disclosed vulnerabilities in existing dependencies.

Sources: [.github/workflows/security.yaml:22-40]()

## Security Reporting and Monitoring

### SARIF Integration

All major security scanning tools output results in SARIF (Static Analysis Results Interchange Format) for unified reporting through GitHub's security features.

```mermaid
graph TB
    subgraph "SARIF Report Generation"
        A["Trivy Repository Scan"] --> B["trivy-repo-results.sarif"]
        C["Trivy Docker Scan"] --> D["trivy-image-results.sarif"]
        E["CodeQL Analysis"] --> F["CodeQL SARIF Output"]
    end
    
    subgraph "Security Tab Integration"
        B --> G["github/codeql-action/upload-sarif@5595cca"]
        D --> G
        F --> G
        G --> H["GitHub Security Tab"]
    end
    
    subgraph "Required Permissions"
        I["security-events: write"]
        I --> G
    end
    
    style H fill:none
```

The unified SARIF reporting provides centralized security monitoring and issue tracking through GitHub's native security features.

Sources: [.github/workflows/security.yaml:64-67](), [.github/workflows/trivy-docker.yaml:60-63]()

### Code Coverage for Security

While primarily for quality, code coverage ensures that security-sensitive code paths are exercised during testing. The project uses Codecov to monitor coverage.

| Configuration | Value |
|---------------|-------|
| `require_ci_to_pass` | yes |
| `range` | 40...70 |
| `precision` | 2 |
| `round` | down |

Sources: [.github/codecov.yml:1-10]()

---

# Page: Publishing and Distribution

# Publishing and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [ci/steps/docker-buildx-push.sh](ci/steps/docker-buildx-push.sh)

</details>



This page provides an overview of how code-server is published and distributed across multiple channels including npm, Docker registries, GitHub Releases, and package managers. The publishing process is automated through GitHub Actions workflows that coordinate artifact creation, version management, and publication to various distribution platforms.

For information about building the release artifacts, see [Build and Release Process](#4). For details on installation methods from a user perspective, see [Installation and Deployment](#5). This page focuses on the maintainer perspective of publishing releases.

## Distribution Channels

code-server is distributed through multiple channels to support various deployment scenarios:

| Channel | Platform | Automation | Update Method |
|---------|----------|------------|---------------|
| npm | npmjs.org | Automated via [.github/workflows/publish.yaml:23-53]() | Published via `npm publish` in the `release` directory |
| Docker | Docker Hub, GHCR | Automated via [.github/workflows/publish.yaml:100-139]() | Built via `npm run publish:docker` |
| GitHub Releases | github.com | Automated via [.github/workflows/release.yaml]() | Workflow creates draft releases with artifacts |
| System Packages | .deb, .rpm, .tar.gz | Automated via [.github/workflows/release.yaml]() | Generated via `nfpm` and attached to releases |
| AUR | Arch User Repository | Semi-automated via [.github/workflows/publish.yaml:54-99]() | Opens PR to `coder/code-server-aur` |

**Sources:** [.github/workflows/publish.yaml:1-139](), [.github/workflows/release.yaml:1-133]()

## Publishing Workflow

The publishing process follows a two-phase approach: release preparation (artifact generation) and publication (distribution).

### Release Lifecycle Diagram
This diagram maps the high-level stages to the specific GitHub Action jobs and scripts responsible for them.

```mermaid
graph TB
    subgraph "Phase 1: Release Preparation (.github/workflows/release.yaml)"
        Trigger[["workflow_dispatch<br/>(Manual Trigger)"]]
        
        subgraph "Platform Jobs"
            Linux["package-linux<br/>(x64, arm64)"]
            MacOS["package-macos<br/>(x64, arm64)"]
        end
        
        BuildSteps["npm run build<br/>npm run build:vscode"]
        ReleaseCmd["npm run release"]
        PackageCmd["npm run package<br/>(uses nfpm)"]
        DraftRelease["softprops/action-gh-release<br/>(Draft Release)"]
    end
    
    subgraph "Phase 2: Publication (.github/workflows/publish.yaml)"
        PublishRelease["Manually publish<br/>GitHub Release"]
        PublishWorkflow[["publish.yaml<br/>Triggered on 'released'"]]
        
        subgraph "Distribution Jobs"
            NPMJob["npm job<br/>(npm publish)"]
            DockerJob["docker job<br/>(publish:docker)"]
            AURJob["aur job<br/>(PR to code-server-aur)"]
        end
        
        NPMRegistry["npmjs.org"]
        DockerHub["Docker Hub + GHCR"]
        AURRepo["code-server-aur"]
    end
    
    Trigger --> Linux & MacOS
    Linux & MacOS --> BuildSteps
    BuildSteps --> ReleaseCmd
    ReleaseCmd --> PackageCmd
    PackageCmd --> DraftRelease
    
    DraftRelease -.->|"Maintainer Review"| PublishRelease
    PublishRelease --> PublishWorkflow
    
    PublishWorkflow --> NPMJob & DockerJob & AURJob
    
    NPMJob --> NPMRegistry
    DockerJob --> DockerHub
    AURJob --> AURRepo
```

**Sources:** [.github/workflows/release.yaml:1-133](), [.github/workflows/publish.yaml:1-139]()

## Release Artifact Generation

The release workflow generates platform-specific artifacts by bundling the code-server source with a built version of VS Code.

### Artifact Assembly Logic
This diagram bridges the conceptual "Bundle" with the specific npm scripts and environment variables used in the CI environment.

```mermaid
graph LR
    subgraph "Input Components"
        SRC["Source Code<br/>(src/)"]
        VSC["VS Code Submodule<br/>(lib/vscode/)"]
    end
    
    subgraph "Build Commands"
        Build["npm run build"]
        BuildVSC["npm run build:vscode"]
        Release["npm run release<br/>(KEEP_MODULES=1)"]
    end
    
    subgraph "Packaging (nfpm)"
        NFPM["npm run package"]
    end
    
    subgraph "Final Artifacts"
        Tarball["package.tar.gz"]
        Deb["*.deb"]
        Rpm["*.rpm"]
    end
    
    SRC --> Build
    VSC --> BuildVSC
    Build & BuildVSC --> Release
    Release --> Tarball
    Release --> NFPM
    NFPM --> Deb & Rpm
```

1. **Building Source**: The workflow executes `npm run build` and `npm run build:vscode` to compile the TypeScript source and prepare the VS Code integration [.github/workflows/release.yaml:102-103]().
2. **Bundling**: The `npm run release` command aggregates these components into a distributable format. For platform-specific builds, `KEEP_MODULES=1` is set to preserve native modules [.github/workflows/release.yaml:124]().
3. **System Packaging**: The `package` script utilizes `nfpm` to generate Debian and RPM packages [.github/workflows/release.yaml:125]().
4. **Versioning**: The version is derived from the Git tag, stripping the `v` prefix and ensuring it aligns with the expected format [.github/workflows/release.yaml:72-77]().

**Sources:** [.github/workflows/release.yaml:66-78](), [.github/workflows/release.yaml:102-125]()

## Distribution-Specific Details

### NPM Publishing
The `npm` job in `publish.yaml` is responsible for distributing the platform-agnostic package. It downloads the `package.tar.gz` from the associated GitHub release, extracts it, and executes `npm publish --tag latest` [.github/workflows/publish.yaml:41-52]().

For details, see [NPM Publishing](#7.1).

### Docker Image Publishing
Docker images are built to support multi-architecture environments. The workflow uses `docker/setup-buildx-action` to enable cross-platform builds [.github/workflows/publish.yaml:113](). It pulls the previously generated `.deb` and `.rpm` packages to include them in the image layer [.github/workflows/publish.yaml:125-136](). The final push is handled by `npm run publish:docker`, which internally calls `docker buildx bake` [ci/steps/docker-buildx-push.sh:12]().

For details, see [Docker Image Publishing](#7.2).

### Release Management
Releases are initiated as drafts. The `release.yaml` workflow handles the heavy lifting of building across Linux (x64, arm64) and macOS (x64, arm64) [.github/workflows/release.yaml:26-198](). Once all artifacts are uploaded to the draft, a maintainer manually publishes the release on GitHub, which triggers the `publish.yaml` workflow [.github/workflows/publish.yaml:12-13]().

For details, see [Release Management](#7.3).

### AUR (Arch User Repository)
The AUR publication job automates the update of the Arch Linux package. It clones the `coder/code-server-aur` repository, updates the package version and checksums, and submits a Pull Request back to the AUR repository [.github/workflows/publish.yaml:54-98]().

**Sources:** [.github/workflows/publish.yaml:54-98](), [ci/steps/docker-buildx-push.sh:1-15]()

---

# Page: NPM Publishing

# NPM Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.gitignore](.gitignore)
- [ci/build/build-release.sh](ci/build/build-release.sh)
- [ci/build/npm-postinstall.sh](ci/build/npm-postinstall.sh)

</details>



This document describes the process of publishing code-server to the npm registry, including version management, environment-based tagging strategy, and the automation workflows that handle publication.

## Purpose and Scope

The npm publishing system handles the publication of code-server to the npm registry under the package name `code-server`. The system supports different publishing environments with specific tagging strategies to ensure stability for production users while allowing testing for development builds.

- **Production**: Published as `code-server@latest` for stable releases.
- **Staging/Manual**: Triggered via `workflow_dispatch` for specific version tags.

Sources: [.github/workflows/publish.yaml:26-29](), [.github/workflows/publish.yaml:6-13]()

## Publishing Architecture

The npm publishing process is decoupled from the primary build stage. First, a platform-agnostic package is bundled during the release workflow; later, the publish workflow retrieves this artifact and pushes it to the registry.

Title: NPM Publishing Data Flow
```mermaid
graph TB
    subgraph "Build & Release Stage (.github/workflows/release.yaml)"
        Workflow_Release["release.yaml workflow"]
        Script_BuildRelease["ci/build/build-release.sh"]
        Cmd_NpmRelease["npm run release"]
        Artifact_Tar["package.tar.gz"]
    end
    
    subgraph "Publish Stage (.github/workflows/publish.yaml)"
        Workflow_Publish["publish.yaml workflow"]
        Action_Downloader["robinraju/release-downloader"]
        Cmd_NpmPublish["npm publish --tag latest"]
        NPM_Registry["NPM Registry"]
    end
    
    Workflow_Release --> Cmd_NpmRelease
    Cmd_NpmRelease --> Script_BuildRelease
    Script_BuildRelease --> Artifact_Tar
    Artifact_Tar -- "Uploaded to GitHub Release" --> Action_Downloader
    Workflow_Publish --> Action_Downloader
    Action_Downloader --> Cmd_NpmPublish
    Cmd_NpmPublish --> NPM_Registry
```

Sources: [.github/workflows/release.yaml:106-108](), [ci/build/build-release.sh:19-54](), [.github/workflows/publish.yaml:41-52]()

## Environment-Based Tagging Strategy

The publishing system uses different tags depending on the release type. While production releases are triggered by GitHub release events, manual overrides are possible via `workflow_dispatch`.

| Environment | Package Name | NPM Tag | Trigger |
|------------|--------------|---------|---------|
| **Production** | `code-server` | `latest` | GitHub Release (released) |
| **Manual** | `code-server` | `latest` | `workflow_dispatch` |

Sources: [.github/workflows/publish.yaml:12-14](), [.github/workflows/publish.yaml:52](), [.github/workflows/publish.yaml:6-10]()

## Version Management

Version management is strictly tied to the VS Code versioning scheme and the Git tags associated with the release.

### Version Transformation
When a release is triggered, the Git tag (e.g., `v4.9.1`) is processed to remove the leading "v" before being injected into the environment and the package metadata.
- In `release.yaml`, the version is derived from the tag and prefixed with `4` to ensure correct major versioning: `version=4${version:1}` [.github/workflows/release.yaml:72-77]().
- In `publish.yaml`, the leading `v` is stripped: `VERSION=${TAG#v}` [.github/workflows/publish.yaml:32-34]().

### Release Bundling Logic
The `ci/build/build-release.sh` script is responsible for preparing the directory (`./release`) that eventually becomes the npm package:
1. **Shrinkwrap Creation**: The `create_shrinkwraps` function generates `npm-shrinkwrap.json` for code-server, VS Code, and extensions to ensure deterministic dependency versions for end-users [ci/build/build-release.sh:145-175]().
2. **Metadata Injection**: The `bundle_code_server` function uses `jq` to merge `package.json` with the current commit hash and a `postinstall` script [ci/build/build-release.sh:68-78]().
3. **VS Code Integration**: The `bundle_vscode` function merges VS Code's remote server `package.json` and overrides the name to `code-oss` to prevent vulnerability scanners from misidentifying the package [ci/build/build-release.sh:129-136]().

Sources: [ci/build/build-release.sh:68-143](), [.github/workflows/release.yaml:72-78]()

## The Post-Install Process

A critical component of the npm package is the `postinstall.sh` script (copied from `ci/build/npm-postinstall.sh`). Because code-server depends on native modules, these must be compiled or linked correctly on the user's machine after `npm install`.

Title: NPM Post-Install Logic (ci/build/npm-postinstall.sh)
```mermaid
graph TD
    Step_Start["npm install code-server"]
    Step_PostInstall["postinstall.sh (main)"]
    Step_CheckNode["major_node_version check (v24)"]
    Step_VSCodeInstall["vscode_install()"]
    Step_Deps["install_with_yarn_or_npm()"]
    Step_Symlink["symlink_bin_script()"]
    
    Step_Start --> Step_PostInstall
    Step_PostInstall --> Step_CheckNode
    Step_CheckNode --> Step_VSCodeInstall
    Step_VSCodeInstall --> Step_Deps
    Step_Deps -- "Install Code & Extensions" --> Step_Symlink
```

- **Node.js Requirement**: The script enforces Node.js v24. It checks `npm_config_user_agent` to extract the major version and exits if it does not match, unless `FORCE_NODE_VERSION` is set [ci/build/npm-postinstall.sh:60-77]().
- **Native Modules**: The `vscode_install` function triggers dependency installation within `lib/vscode` and `lib/vscode/extensions`, which compiles native modules for the target architecture [ci/build/npm-postinstall.sh:116-132]().
- **Symlinking**: The `symlink_bin_script` function creates platform-specific symlinks for the VS Code CLI (`code-server`) and browser helpers [ci/build/npm-postinstall.sh:29-41](), [ci/build/npm-postinstall.sh:123-124]().

Sources: [ci/build/npm-postinstall.sh:57-91](), [ci/build/npm-postinstall.sh:116-132]()

## Publish Workflow Implementation

The publication is orchestrated by `.github/workflows/publish.yaml`.

### Execution Steps
1. **Trigger**: Triggered by a manual `workflow_dispatch` or a GitHub `release` event [.github/workflows/publish.yaml:3-14]().
2. **Download**: It uses `robinraju/release-downloader` to fetch the `package.tar.gz` artifact created during the `Draft release` workflow (specifically from the `package-linux` job for x64) [.github/workflows/publish.yaml:41-46](), [.github/workflows/release.yaml:108]().
3. **Authentication**: It writes the `NPM_TOKEN` to `~/.npmrc` to authorize the session [.github/workflows/publish.yaml:50]().
4. **Publish**: It enters the extracted `release` directory and executes `npm publish --tag latest --access public` [.github/workflows/publish.yaml:51-52]().

Sources: [.github/workflows/publish.yaml:23-53](), [.github/workflows/release.yaml:106-118]()

## Manual Publishing and Recovery

If the automated CI fails, maintainers can manually publish by triggering the `Publish code-server` workflow via the GitHub Actions UI [.github/workflows/publish.yaml:6-11](). The workflow requires a version string (e.g., `4.9.1`) as input [.github/workflows/publish.yaml:8-10]().

Sources: [.github/workflows/publish.yaml:1-11]()

---

# Page: Docker Image Publishing

# Docker Image Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [ci/release-image/Dockerfile.fedora](ci/release-image/Dockerfile.fedora)
- [ci/release-image/Dockerfile.opensuse](ci/release-image/Dockerfile.opensuse)
- [ci/release-image/docker-bake.hcl](ci/release-image/docker-bake.hcl)
- [ci/release-image/entrypoint-catatonit.sh](ci/release-image/entrypoint-catatonit.sh)
- [ci/steps/docker-buildx-push.sh](ci/steps/docker-buildx-push.sh)

</details>



## Purpose and Scope

This page documents the automated process for building and publishing code-server Docker images to container registries. It covers the GitHub Actions workflow that orchestrates multi-architecture builds, registry authentication, artifact preparation, and the final push to Docker Hub and GitHub Container Registry (GHCR).

For information about the Docker image structure and Dockerfile itself, see [Docker Deployment](#5.2). For the overall release process that triggers Docker publishing, see [Release Management](#7.3).

## Publishing Workflow Overview

Docker image publishing is triggered automatically when a GitHub release is published or can be manually triggered via workflow dispatch. The process builds multi-architecture images (`amd64`, `arm64`) and publishes them to both Docker Hub and GHCR.

**Docker Publishing Flow**
```mermaid
graph TD
    Release["GitHub Release Published"] --> Trigger["publish.yaml workflow triggered"]
    Manual["Manual workflow_dispatch"] --> Trigger
    
    Trigger --> Setup["Setup Build Environment"]
    Setup --> QEMU["Set up QEMU<br/>(Multi-arch emulation)"]
    QEMU --> Buildx["Set up Docker Buildx<br/>(Multi-platform builder)"]
    
    Buildx --> AuthHub["Login to Docker Hub<br/>(DOCKER_USERNAME/PASSWORD)"]
    Buildx --> AuthGHCR["Login to GHCR<br/>(github.token)"]
    
    AuthHub --> Version["Extract VERSION<br/>(Strip 'v' prefix)"]
    AuthGHCR --> Version
    
    Version --> DownloadDeb["Download .deb artifacts<br/>(release-downloader)"]
    Version --> DownloadRpm["Download .rpm artifacts<br/>(release-downloader)"]
    
    DownloadDeb --> Artifacts["release-packages/"]
    DownloadRpm --> Artifacts
    
    Artifacts --> Push["publish:docker<br/>(runs docker-buildx-push.sh)"]
    
    Push --> Bake["docker buildx bake"]
    Bake --> HubPublish["Docker Hub<br/>codercom/code-server"]
    Bake --> GHCRPublish["GHCR<br/>ghcr.io/coder/code-server"]
```

Sources: [.github/workflows/publish.yaml:100-138](), [ci/steps/docker-buildx-push.sh:1-13]()

## Workflow Trigger Mechanism

The Docker publishing workflow is defined in the `docker` job within `publish.yaml` and can be triggered in two ways:

| Trigger Type | Event | Condition |
|--------------|-------|-----------|
| Automatic | `release.types: [released]` | Triggered when a GitHub release is published [ .github/workflows/publish.yaml:12-13 ]() |
| Manual | `workflow_dispatch` | Manually triggered with a required `version` input parameter [ .github/workflows/publish.yaml:6-10 ]() |

When triggered, the workflow extracts the version from either the release tag name (`github.ref_name`) or the manual input, strips the "v" prefix, and uses it throughout the build process.

**Version Extraction Logic:**
[ .github/workflows/publish.yaml:107-109 ]()
```bash
echo "VERSION=${TAG#v}" >> $GITHUB_ENV
```

Sources: [.github/workflows/publish.yaml:3-13](), [.github/workflows/publish.yaml:100-109]()

## Multi-Architecture Build Support

### QEMU and Buildx Setup

The workflow uses QEMU to enable building images for architectures different from the host (typically amd64). This allows building `arm64` images on standard `amd64` runners. Docker Buildx is configured as the multi-platform builder, supporting the `docker-bake.hcl` configuration.

**Build Infrastructure Components**
```mermaid
graph LR
    Runner["GitHub Runner<br/>(ubuntu-latest/amd64)"] --> QEMUAction["docker/setup-qemu-action"]
    QEMUAction --> BuildxAction["docker/setup-buildx-action"]
    BuildxAction --> Bake["docker buildx bake"]
    Bake --> BakeFile["ci/release-image/docker-bake.hcl"]
```

Sources: [.github/workflows/publish.yaml:112-113](), [ci/release-image/docker-bake.hcl:1-130]()

## Registry Authentication

The workflow authenticates to two container registries:

1.  **Docker Hub**: Uses `DOCKER_USERNAME` and `DOCKER_PASSWORD` secrets. Target: `docker.io` [ .github/workflows/publish.yaml:115-118 ]().
2.  **GitHub Container Registry (GHCR)**: Uses `github.actor` and the automatic `GITHUB_TOKEN`. Target: `ghcr.io` [ .github/workflows/publish.yaml:119-123 ]().

Sources: [.github/workflows/publish.yaml:115-123]()

## Artifact Dependencies

Before building Docker images, the workflow downloads pre-built `.deb` and `.rpm` packages from the GitHub release. These artifacts are required by the Docker build process to install code-server inside the container using the package manager (`apt` or `rpm`) command within the respective `Dockerfile`.

**Artifact Download Specification:**
| Artifact Type | File Pattern | Output Directory |
|---------------|--------------|------------------|
| Debian packages | `*.deb` | `release-packages/` [ .github/workflows/publish.yaml:129-130 ]() |
| RPM packages | `*.rpm` | `release-packages/` [ .github/workflows/publish.yaml:135-136 ]() |

Sources: [.github/workflows/publish.yaml:125-136](), [ci/release-image/Dockerfile.fedora:5-5](), [ci/release-image/Dockerfile.opensuse:5-5]()

## Build and Push Process

### docker-buildx-push.sh Script

The build operation is executed by `docker-buildx-push.sh`, which is invoked via the `publish:docker` npm script. This script assumes the `VERSION` environment variable and `release-packages` directory are present.

**Script Logic:**
[ ci/steps/docker-buildx-push.sh:12-12 ]()
```bash
docker buildx bake -f ci/release-image/docker-bake.hcl --push
```

Sources: [ci/steps/docker-buildx-push.sh:1-13](), [.github/workflows/publish.yaml:138-138]()

### Docker Bake Configuration

The `ci/release-image/docker-bake.hcl` file orchestrates the build for multiple distributions. It defines targets for various base images and architectures.

**Bake Targets and Platforms:**
- **Platforms**: `linux/amd64`, `linux/arm64` [ci/release-image/docker-bake.hcl:60-60]()
- **Default Registry**: `docker.io/codercom/code-server` [ci/release-image/docker-bake.hcl:10-10]()
- **GHCR Registry**: `ghcr.io/coder/code-server` [ci/release-image/docker-bake.hcl:14-14]()

**Primary Build Targets:**
| Target Name | Dockerfile | Base Image |
|-------------|------------|------------|
| `code-server-debian-13` | `ci/release-image/Dockerfile` | `debian:13` (default) |
| `code-server-debian-12` | `ci/release-image/Dockerfile` | `debian:12` |
| `code-server-ubuntu-noble`| `ci/release-image/Dockerfile` | `ubuntu:noble` |
| `code-server-fedora-39` | `ci/release-image/Dockerfile.fedora` | `fedora:39` |
| `code-server-opensuse-tumbleweed` | `ci/release-image/Dockerfile.opensuse` | `opensuse/tumbleweed` |

Sources: [ci/release-image/docker-bake.hcl:17-27](), [ci/release-image/docker-bake.hcl:53-130]()

## Image Tagging Strategy

The tagging strategy is handled by the `gen_tags` and `gen_tags_for_docker_and_ghcr` functions in the bake file.

**Tagging Logic:**
- If a specific version is provided (e.g., `4.9.1`), images are tagged with both the version and the base OS name (e.g., `4.9.1-debian`).
- The `latest` tag is applied to the primary `code-server-debian-13` target [ci/release-image/docker-bake.hcl:56-56]().
- Distribution-specific aliases are used, such as `bookworm` for Debian 12 [ci/release-image/docker-bake.hcl:66-66]() or `noble` and `ubuntu` for Ubuntu Noble [ci/release-image/docker-bake.hcl:88-89]().

Sources: [ci/release-image/docker-bake.hcl:35-51](), [ci/release-image/docker-bake.hcl:53-130]()

---

# Page: Release Management

# Release Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [ci/build/update-repo.sh](ci/build/update-repo.sh)
- [ci/build/update-vscode.sh](ci/build/update-vscode.sh)
- [ci/helm-chart/Chart.yaml](ci/helm-chart/Chart.yaml)
- [ci/helm-chart/values.yaml](ci/helm-chart/values.yaml)
- [ci/lib.sh](ci/lib.sh)
- [install.sh](install.sh)
- [patches/csp-hashes.diff](patches/csp-hashes.diff)

</details>



This document describes the release management process for code-server, including how releases are triggered, built, packaged, and published to various distribution channels. It covers the GitHub Actions workflows that orchestrate the release process, version management practices, and the different artifact types produced.

## Purpose and Scope

Release management encompasses the end-to-end process of creating versioned releases of code-server, from triggering the manual release workflow through publishing artifacts to multiple distribution channels. This includes:

- Triggering and orchestrating the release workflow via `workflow_dispatch` [[.github/workflows/release.yaml:4-9]()].
- Cross-platform package generation for Linux (x64, arm64) and macOS (Intel, Apple Silicon) [[.github/workflows/release.yaml:33-41](), [.github/workflows/release.yaml:141-146]()].
- Draft release creation on GitHub with attached artifacts such as standalone archives and system packages [[.github/workflows/release.yaml:113-132]()].
- Publishing to npm, Docker Hub, GHCR, and AUR [[.github/workflows/publish.yaml:23-138]()].
- Updating downstream dependencies like the Helm chart and Arch Linux repository [[ci/build/update-repo.sh:43-65](), [.github/workflows/publish.yaml:54-98]()].

## Release Workflow Overview

The release process is orchestrated by two primary GitHub Actions workflows: the **Draft release** workflow (`release.yaml`) and the **Publish code-server** workflow (`publish.yaml`).

### Release Process Flow

The following diagram maps the natural language release stages to the specific code entities and GitHub Actions jobs that implement them.

**Diagram: Release Pipeline Architecture**

```mermaid
graph TB
    subgraph "Trigger Space"
        ManualTrigger["workflow_dispatch<br/>(inputs.version)"]
        PRMerge["pull_request_target<br/>(merged update/ branch)"]
    end

    subgraph "Draft Release Workflow [.github/workflows/release.yaml]"
        JobLinux["package-linux job"]
        JobMac["package-macos job"]
        
        subgraph "Build Tasks"
            BuildVSC["npm run build:vscode"]
            ReleaseCmd["npm run release"]
            PackageCmd["npm run package"]
        end
        
        ActionRelease["softprops/action-gh-release"]
    end

    subgraph "Publish Workflow [.github/workflows/publish.yaml]"
        JobNPM["npm job"]
        JobAUR["aur job"]
        JobDocker["docker job"]
        JobRepo["repo job"]
    end

    ManualTrigger --> JobLinux
    ManualTrigger --> JobMac
    PRMerge --> JobLinux
    
    JobLinux --> BuildVSC
    JobMac --> BuildVSC
    
    BuildVSC --> ReleaseCmd
    ReleaseCmd --> PackageCmd
    
    PackageCmd --> ActionRelease
    
    ActionRelease -- "Manual Release Action" --> JobNPM
    ActionRelease -- "Manual Release Action" --> JobAUR
    ActionRelease -- "Manual Release Action" --> JobDocker
    JobDocker --> JobRepo
```
Sources: [[.github/workflows/release.yaml:3-31](), [.github/workflows/release.yaml:91-132](), [.github/workflows/publish.yaml:12-14](), [.github/workflows/publish.yaml:145]()]

## Version Management

code-server aligns its versioning with upstream VS Code releases. Versions typically follow the format `v4.X.Y`. Note that the internal `VERSION` variable often forces the major version to `4` regardless of the tag prefix during the build step [[.github/workflows/release.yaml:76]()].

### Version Injection Logic

The release workflow handles versioning by stripping the leading 'v' from tags and setting a `VERSION` environment variable used throughout the build scripts.

| Step | Implementation | Source |
| :--- | :--- | :--- |
| **Input Capture** | `inputs.version || github.event.pull_request.head.ref || github.ref_name` | [[.github/workflows/release.yaml:47]()] |
| **Normalization** | `version=${TAG#v}; version=4${version:1}; echo "VERSION=$version" >> $GITHUB_ENV` | [[.github/workflows/release.yaml:74-77]()] |
| **Application** | Passed to `npm run release` and `npm run package` | [[.github/workflows/release.yaml:124-125]()] |

### Changelog Maintenance
The `CHANGELOG.md` follows the "Keep a Changelog" format [[CHANGELOG.md:5]()]. During a VS Code update, the `update-vscode.sh` script automatically adds a new entry under the `## Unreleased` header [[ci/build/update-vscode.sh:109-118]()]. When a release is finalized, `update-repo.sh` moves these notes under a versioned header with the current date [[ci/build/update-repo.sh:67-72]()].

## Release Artifact Generation

The release workflow generates multiple artifact types across different architectures. 

### Cross-Platform Matrix
Linux builds are performed on `ubuntu-22.04` using a matrix to target architectures. Note: armhf (armv7l) support was dropped starting with Code v1.123.0 [[CHANGELOG.md:157-158]()].

| npm_arch | vscode_arch | package_arch (NFPM) |
| :--- | :--- | :--- |
| x64 | x64 | amd64 |
| arm64 | arm64 | arm64 |

Sources: [[.github/workflows/release.yaml:33-41]()]

### Build and Packaging Implementation

The build sequence within the release jobs ensures that native modules are compiled correctly for the target platform.

**Diagram: Build and Packaging Sequence**

```mermaid
sequenceDiagram
    participant GHA as GitHub Actions
    participant VSC as lib/vscode
    participant Root as Root Directory
    participant NFPM as nfpm tool

    GHA->>Root: quilt push -a (Apply Patches)
    GHA->>VSC: npm ci
    GHA->>VSC: node build/npm/preinstall.ts
    GHA->>Root: npm ci
    GHA->>Root: npm run build
    GHA->>Root: npm run build:vscode
    GHA->>Root: npm run release (Platform Agnostic)
    GHA->>Root: KEEP_MODULES=1 npm run release (Platform Specific)
    GHA->>Root: npm run package
    Root->>NFPM: Generate .deb & .rpm
```
Sources: [[.github/workflows/release.yaml:82-106](), [.github/workflows/release.yaml:124-125]()]

### Dependency Handling
- **Quilt**: Patches are applied to the VS Code submodule using `quilt push -a` before the build starts [[.github/workflows/release.yaml:82](), [.github/workflows/release.yaml:176]()].
- **Native Modules**: `npm_config_build_from_source` is set to `true` to ensure native modules use the correct version of glibc (targeting 2.28) [[.github/workflows/release.yaml:53-55](), [CHANGELOG.md:231-233]()].
- **macOS Python Fix**: macOS runners install `python-setuptools` to provide `distutils`, which was removed in Python 3.12 but is required by the current `node-gyp` version [[.github/workflows/release.yaml:155-159]()].

## Publishing and Distribution

Once the draft release is manually published in the GitHub UI, the `publish.yaml` workflow triggers [[.github/workflows/publish.yaml:12-13]()].

### Distribution Channels

1.  **NPM**: The workflow downloads the `package.tar.gz` artifact from the GitHub release and runs `npm publish --tag latest` [[.github/workflows/publish.yaml:41-52]()].
2.  **AUR (Arch User Repository)**: A specialized job checks out the `cdrci/code-server-aur` repository, updates the `pkgver` and checksums, and opens a PR [[.github/workflows/publish.yaml:54-98]()].
3.  **Docker**: Multi-architecture images are built using `docker/setup-buildx-action`. The process downloads `.deb` and `.rpm` artifacts from the release to include in the images [[.github/workflows/publish.yaml:113-138]()].
4.  **Helm Chart**: The `repo` job runs `update-repo.sh`, which uses `yq` to bump the `version` and `appVersion` in `Chart.yaml` and the `image.tag` in `values.yaml` [[ci/build/update-repo.sh:43-65](), [.github/workflows/publish.yaml:140-167]()].

## Release Checklist

The automated `run-steps` function in `ci/lib.sh` generates a markdown checklist in `.cache/checklist` to track release progress [[ci/lib.sh:81-107]()]. Maintainers verify the following:

1.  **Changelog**: Verify `CHANGELOG.md` includes the correct VS Code version [[ci/build/update-vscode.sh:159]()].
2.  **Draft**: Run the "Draft release" workflow and wait for artifacts to attach [[.github/workflows/release.yaml:1-132]()].
3.  **Publish**: Publish the draft release to trigger the `publish.yaml` workflow [[.github/workflows/publish.yaml:12-13]()].
4.  **Downstream PRs**: 
    - Verify and merge the PR in `coder/code-server-aur` [[ci/build/update-repo.sh:93]()].
    - Review the PR created by the `repo` job to update the Helm chart [[.github/workflows/publish.yaml:156-167]()].

Sources: [[ci/lib.sh:81-107](), [ci/build/update-repo.sh:43-96](), [.github/workflows/publish.yaml:140-167]()]

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.prettierignore](.prettierignore)
- [.prettierrc.yaml](.prettierrc.yaml)
- [.tours/contributing.tour](.tours/contributing.tour)
- [.tours/start-development.tour](.tours/start-development.tour)
- [ci/dev/doctoc.sh](ci/dev/doctoc.sh)
- [docs/CODE_OF_CONDUCT.md](docs/CODE_OF_CONDUCT.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/MAINTAINING.md](docs/MAINTAINING.md)

</details>



This guide covers the essential information for developers who want to contribute to code-server. Unlike typical Node.js projects, code-server development involves working with the VS Code codebase through a patch-based integration system, a multi-stage build pipeline, and comprehensive testing infrastructure.

This page provides an overview of the development environment and key systems. For step-by-step setup instructions, see [Development Setup](#8.1). For daily development workflows, see [Development Workflow](#8.2). For contribution requirements and guidelines, see [Contributing Guidelines](#8.3).

## Development Environment Architecture

code-server development requires understanding three major systems that interact during the development cycle:

### Development System Components

```mermaid
graph TB
    subgraph "Local Development Environment"
        DevMachine["Developer Machine"]
        
        subgraph "Core Tools"
            Node["node v24.x"]
            Git["git + git-lfs"]
            Quilt["quilt"]
            NPM["npm"]
        end
        
        subgraph "code-server Repository"
            SrcNode["src/node/ TypeScript source"]
            SrcBrowser["src/browser/ Frontend code"]
            Tests["test/ Test suites"]
            CI["ci/ Build scripts"]
        end
        
        subgraph "VS Code Integration"
            VSCodeSubmodule["lib/vscode Git submodule"]
            Patches["patches/*.diff Quilt patches"]
            Series["patches/series Patch order"]
        end
        
        subgraph "Build Outputs"
            Out["out/ Compiled code-server"]
            VSCodeOut["lib/vscode/out-vscode Compiled VS Code"]
            Release["release/ Bundled package"]
        end
        
        subgraph "Testing Tools"
            Jest["Jest Unit tests"]
            Playwright["Playwright E2E tests"]
            Bats["Bats Script tests"]
        end
    end
    
    DevMachine --> Node
    DevMachine --> Git
    DevMachine --> Quilt
    
    NPM --> SrcNode
    NPM --> SrcBrowser
    
    Quilt --> Patches
    Patches --> VSCodeSubmodule
    Series --> Quilt
    
    SrcNode --> Out
    VSCodeSubmodule --> VSCodeOut
    Out --> Release
    VSCodeOut --> Release
    
    Tests --> Jest
    Tests --> Playwright
    Tests --> Bats
```

Sources: [docs/CONTRIBUTING.md:28-54](), [.tours/contributing.tour:6-149]()

## Key Development Systems

### VS Code Patch Management

code-server integrates VS Code as a submodule located at `lib/vscode` and applies modifications using `quilt`-managed patches stored in `patches/`. This approach allows tracking upstream VS Code releases while maintaining code-server-specific features.

The patch system enables:
- **Authentication customization**: Replacing VS Code's built-in authentication with code-server's system [docs/CONTRIBUTING.md:171-174]().
- **Reverse proxy support**: Adding flags for hosting under sub-paths.
- **Port forwarding**: Built-in proxy functionality via `/proxy/` and `/absproxy/` routes [src/node/routes/pathProxy.ts:78]().
- **Marketplace configuration**: Supporting alternative extension marketplaces.
- **Settings persistence**: Using disk-based storage via `SettingsProvider` [src/node/settings.ts:26-29]().

Patches are applied sequentially according to `patches/series`. When updating the VS Code version, developers must pop all patches, update the submodule, and re-apply them, resolving conflicts manually if needed [docs/CONTRIBUTING.md:94-107]().

Sources: [docs/CONTRIBUTING.md:48-49](), [docs/CONTRIBUTING.md:94-107](), [docs/CONTRIBUTING.md:108-121](), [src/node/settings.ts:26-29](), [src/node/routes/pathProxy.ts:78]()

### Build Pipeline

The build process consists of multiple stages orchestrated through npm scripts defined in `package.json`. A full production release requires building both the code-server wrapper and the patched VS Code submodule.

| Stage | Command | Purpose |
|-------|---------|---------|
| VS Code Build | `npm run build:vscode` | Compile VS Code with patches applied [docs/CONTRIBUTING.md:134-134]() |
| code-server Build | `npm run build` | Compile code-server TypeScript source [docs/CONTRIBUTING.md:133-133]() |
| Release Bundle | `npm run release` | Create a bundled package in `./release` [docs/CONTRIBUTING.md:135-135]() |
| Package Creation | `npm run package` | Create `.deb`, `.rpm`, and `.tar.gz` artifacts [docs/CONTRIBUTING.md:161-161]() |

Sources: [docs/CONTRIBUTING.md:122-165]()

### Testing Infrastructure

code-server employs a multi-layered testing strategy [docs/MAINTAINING.md:79-94]():

**Unit Tests**:
- Framework: Jest.
- Target: Individual functions and modules in `src/node/`.
- Execution: `npm run test:unit` [docs/MAINTAINING.md:86-87]().

**Script Tests**:
- Framework: `bats`.
- Target: Shell scripts used for installation and building.
- Execution: `test/scripts` [docs/MAINTAINING.md:88-89]().

**End-to-End Tests**:
- Framework: Playwright.
- Target: Browser-based functionality and workbench interaction.
- Execution: `test/e2e` [docs/MAINTAINING.md:90-91]().

Sources: [docs/CONTRIBUTING.md:16-20](), [docs/CONTRIBUTING.md:52-53](), [docs/MAINTAINING.md:79-94]()

## Repository Structure

The code-server repository is organized into several key areas:

### Directory Layout and Code Entities

```mermaid
graph TD
    Root["/ (Root)"]
    Root --> Src["src/ (Source)"]
    Root --> Lib["lib/ (Dependencies)"]
    Root --> Patches["patches/ (Modifications)"]
    Root --> Ci["ci/ (Scripts)"]
    Root --> Test["test/ (Suites)"]

    Src --> Node["node/ (Backend)"]
    Node --> Entry["entry.ts (Entry Point)"]
    Node --> App["app.ts (Server Setup)"]
    Node --> Routes["routes/ (Express Handlers)"]
    Routes --> Login["login.ts (Auth)"]
    Routes --> VscodeRoute["vscode.ts (VS Code Service)"]

    Lib --> VscodeSub["vscode/ (Submodule)"]
    
    Patches --> Series["series (Patch Order)"]
    
    Test --> Unit["unit/ (Jest)"]
    Test --> E2e["e2e/ (Playwright)"]
```

### Key Files and Their Roles

| File | Purpose |
|------|---------|
| [src/node/entry.ts:66]() | Main entry point; parses CLI and starts the HTTP server. |
| [src/node/cli.ts:28-35]() | Describes all code-server CLI options and parsing logic. |
| [src/node/app.ts:11-15]() | Core HTTP and Web Socket server creation. |
| [src/node/routes/vscode.ts:116-119]() | Serves VS Code HTML and handles workbench websockets. |
| [src/node/vscode.ts:121-124]() | Handles the actual spawning of the VS Code child process. |
| [src/node/settings.ts:26-29]() | Manages reading and writing the code-server settings file. |

Sources: [.tours/contributing.tour:11-125]()

## Development Process Overview

The typical development cycle follows these stages:

### Development Workflow Stages

```mermaid
graph LR
    Setup["1. Setup<br/>Clone & Submodules"] --> Patches["2. Patch<br/>quilt push -a"]
    Patches --> Deps["3. Dependencies<br/>npm install"]
    Deps --> Watch["4. Iteration<br/>npm run watch"]
    Watch --> Test["5. Validation<br/>npm run test"]
    Test --> PR["6. Submit<br/>Signed Commits"]
```

### Common Development Scenarios

**Modifying code-server Source**:
1. Edit files in `src/node/` (Node.js) or `src/browser/` (Frontend) [.tours/contributing.tour:6-8]().
2. Use `npm run watch` to launch a live-reloading instance on `localhost:8080` [docs/CONTRIBUTING.md:73-75]().
3. Note: Building and loading in development mode takes a significant amount of time [docs/CONTRIBUTING.md:84-86]().

**Modifying VS Code Patches**:
1. Use `quilt push` and `quilt pop` to navigate the patch stack [docs/CONTRIBUTING.md:113-113]().
2. Use `quilt add` before modifying a file in `lib/vscode` [docs/CONTRIBUTING.md:115-115]().
3. Use `quilt refresh` to save changes into the `.diff` file [docs/CONTRIBUTING.md:120-120]().
4. Every patch should ideally have an associated E2E test [docs/CONTRIBUTING.md:122-123]().

Sources: [docs/CONTRIBUTING.md:67-79](), [docs/CONTRIBUTING.md:108-123](), [.tours/contributing.tour:6-8]()

## Platform-Specific Considerations

Development requirements vary by operating system due to native module compilation:

### Linux (Ubuntu/Debian)
Requires `build-essential`, `libx11-dev`, `libxkbfile-dev`, and `libsecret-1-dev` for VS Code compatibility [docs/CONTRIBUTING.md:55-62]().

### macOS
Requires Xcode command line tools and specific environment setups for native modules.

### Windows
Requires C++ compiler toolchain and specific handling for path lengths and native modules.

### Termux (Android)
Android is not natively seen as a Linux environment. Developers often use a JS override to pretend the platform is `linux` to allow extension installation.

Sources: [docs/CONTRIBUTING.md:55-62]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.node-version](.node-version)
- [.tours/contributing.tour](.tours/contributing.tour)
- [.tours/start-development.tour](.tours/start-development.tour)
- [ci/build/build-code-server.sh](ci/build/build-code-server.sh)
- [ci/dev/watch.ts](ci/dev/watch.ts)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [tsconfig.json](tsconfig.json)

</details>



This document covers the prerequisites, initial setup steps, and development workflow for contributing to code-server. This includes setting up the development environment, understanding the codebase structure, and running the development server.

For information about the overall build and release process, see [Build and Release Process](#4). For testing procedures, see [Testing Infrastructure](#6).

## Prerequisites

### Required Tools

The following tools must be installed before setting up the development environment:

| Tool | Version | Purpose |
|------|---------|---------|
| Node.js | v24.18.1 | Runtime for building and running code-server [.node-version:1]() |
| git | v2.x+ | Version control [.tours/contributing.tour:148]() |
| npm | latest | Package management and script execution [.tours/start-development.tour:8]() |
| quilt | latest | Patch management for VS Code modifications [flake.nix:25]() |

### Additional Build Tools

For complete development and release builds, the following tools are utilized in the environment (defined in `flake.nix` for Nix users):

| Tool | Purpose |
|------|---------|
| python3 | Required for native module builds [flake.nix:19]() |
| pkg-config | Dependency discovery [flake.nix:20]() |
| rsync | File synchronization for builds [flake.nix:22]() |
| jq | JSON processing [flake.nix:23]() |
| bats | Script testing [flake.nix:26]() |
| openssl | Certificate generation [flake.nix:27]() |

### Platform-Specific Dependencies

**Linux:**
Required libraries for VS Code's native modules include `libsecret`, `libkrb5`, `libX11`, and `libxkbfile` [flake.nix:29-30]().

**macOS:**
Native compilation requires `AppKit`, `Cocoa`, `CoreServices`, `Security`, and `xcbuild` [flake.nix:31-33]().

Sources: [.node-version:1](), [flake.nix:15-34](), [.tours/start-development.tour:8]()

## Development Environment Setup

### Initial Repository Setup

```mermaid
flowchart TD
    Clone["git clone https://github.com/coder/code-server.git"]
    Submodule["git submodule update --init"]
    Patches["quilt push -a"]
    Install["npm install"]
    Watch["npm run watch"]
    
    Clone --> Submodule
    Submodule --> Patches
    Patches --> Install
    Install --> Watch
    
    Submodule -.-> VSCode["lib/vscode submodule<br/>VS Code source code"]
    Patches -.-> PatchFiles["patches/ directory<br/>VS Code modifications"]
    Install -.-> NodeModules["node_modules/<br/>Dependencies"]
    Watch -.-> WatcherClass["Watcher class<br/>ci/dev/watch.ts"]
```
**Development Environment Setup Flow**

### Step-by-Step Setup

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/coder/code-server.git
    cd code-server
    ```

2.  **Initialize VS Code submodule:**
    ```bash
    git submodule update --init
    ```
    This clones the VS Code source code into `lib/vscode` [ci/dev/watch.ts:17]().

3.  **Apply patches:**
    ```bash
    quilt push -a
    ```
    This applies modifications to the VS Code source. code-server makes use of VS Code's frontend web/remote support, implementing the remote server portions that are otherwise closed source [.tours/contributing.tour:148]().

4.  **Install dependencies:**
    ```bash
    npm install
    ```
    Ensure you are using the Node version specified in `.node-version` [.node-version:1]().

5.  **Start development server:**
    ```bash
    npm run watch
    ```
    This executes the `Watcher` class in `ci/dev/watch.ts`. The watcher orchestrates multiple compilers and spawns the web server [ci/dev/watch.ts:46-53]().

Sources: [ci/dev/watch.ts:13-53](), [.tours/contributing.tour:146-149](), [.tours/start-development.tour:8]()

## Development Codebase Structure

```mermaid
graph TB
    subgraph "Repository Root"
        src["src/<br/>TypeScript source"]
        lib["lib/<br/>VS Code integration"]
        ci["ci/<br/>Dev & Build scripts"]
        out["out/<br/>Compiled JS"]
    end
    
    subgraph "Main Source [src/]"
        src --> node["src/node/<br/>Server-side code"]
        src --> browser["src/browser/<br/>Client-side code"]
        node --> entry["entry.ts<br/>CLI Entry Point"]
        node --> app["app.ts<br/>HTTP/WS Server"]
    end

    subgraph "Watcher Orchestration [ci/dev/watch.ts]"
        Watcher["Watcher Class"]
        Watcher -->|spawns| CSComp["tsc --watch (code-server)"]
        Watcher -->|spawns| VSComp["npm run watch (VS Code)"]
        Watcher -->|spawns| WebSrv["node out/node/entry.js"]
    end
    
    entry -.-> app
    node -.-> out
```
**Code-server Directory Structure and Execution Flow**

### Key Source Directories

-   **`src/node/`**: Server-side code. `entry.ts` handles CLI parsing and starts the HTTP server [.tours/contributing.tour:11-13](). `app.ts` creates the core HTTP and WebSocket servers [.tours/contributing.tour:31-33]().
-   **`src/browser/`**: Client-side code. `src/browser/pages/` contains HTML templates using a search-and-replace system [.tours/contributing.tour:131-133]().
-   **`lib/vscode/`**: The VS Code source code submodule [.tours/contributing.tour:146-148]().
-   **`ci/dev/watch.ts`**: The development orchestrator that manages background compilers for VS Code and code-server [ci/dev/watch.ts:46-53]().

Sources: [.tours/contributing.tour:6-148](), [ci/dev/watch.ts:5-53]()

## Development Workflow

### Watcher Orchestration
The `Watcher` class in `ci/dev/watch.ts` manages the development lifecycle by spawning several child processes:

| Process | Command | Purpose |
|---------|---------|---------|
| `codeServer` | `tsc --watch` | Compiles code-server source into `out/` [ci/dev/watch.ts:47]() |
| `vscode` | `npm run watch` | Compiles VS Code source in `lib/vscode` [ci/dev/watch.ts:48]() |
| `vscodeWebExtensions` | `npm run watch-web` | Compiles VS Code web extensions [ci/dev/watch.ts:49]() |
| `webServer` | `node out/node/entry.js` | The actual running code-server instance [ci/dev/watch.ts:33]() |

### The Reload Cycle
The `Watcher` monitors the output of the compilers. When a compilation finishes (e.g., when `strippedLine` includes "Finished compilation with" from VS Code), it triggers `reloadWebServer()` [ci/dev/watch.ts:90-92]().

1.  `Watcher` detects a successful compile in `parseVSCodeLine` or `parseCodeServerLine` [ci/dev/watch.ts:85-105]().
2.  `reloadWebServer()` kills the existing `webServer` process if it exists [ci/dev/watch.ts:27-29]().
3.  A new `webServer` is spawned using `out/node/entry.js`, passing through original CLI arguments [ci/dev/watch.ts:32-33]().

```mermaid
sequenceDiagram
    participant Watcher as Watcher (ci/dev/watch.ts)
    participant Compiler as Compilers (tsc/npm)
    participant Server as Web Server (entry.js)

    Watcher->>Compiler: spawn watch processes
    Compiler-->>Watcher: "Finished compilation"
    Watcher->>Server: kill()
    Watcher->>Server: spawn(node out/node/entry.js)
    Server-->>Watcher: "[code-server] HTTP server listening"
```

Sources: [ci/dev/watch.ts:24-40](), [ci/dev/watch.ts:83-115]()

## Build Commands

| Command | Script / File | Purpose |
|---------|---------------|---------|
| `npm run watch` | `ci/dev/watch.ts` | Start dev mode with live reload [ci/dev/watch.ts:133-143]() |
| `tsc` | `tsconfig.json` | Manual TypeScript compilation of `src/` [tsconfig.json:28]() |
| `build-code-server.sh` | `ci/build/build-code-server.sh` | Compiles TS and ensures `entry.js` has a shebang [ci/build/build-code-server.sh:9-16]() |

### Entry Point Initialization
When the server starts (via `src/node/entry.ts`), it performs the following:
1.  Parses CLI arguments using the parser defined in `src/node/cli.ts` [.tours/contributing.tour:11-24]().
2.  Initializes settings via `src/node/settings.ts` [.tours/contributing.tour:26-29]().
3.  Spawns the VS Code child process, which communicates via IPC and WebSockets [.tours/contributing.tour:121-124]().

Sources: [ci/build/build-code-server.sh:1-19](), [.tours/contributing.tour:11-33](), [tsconfig.json:1-30]()

---

# Page: Development Workflow

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.prettierignore](.prettierignore)
- [.prettierrc.yaml](.prettierrc.yaml)
- [ci/build/build-code-server.sh](ci/build/build-code-server.sh)
- [ci/build/update-repo.sh](ci/build/update-repo.sh)
- [ci/build/update-vscode.sh](ci/build/update-vscode.sh)
- [ci/dev/doctoc.sh](ci/dev/doctoc.sh)
- [ci/dev/watch.ts](ci/dev/watch.ts)
- [ci/lib.sh](ci/lib.sh)
- [docs/CODE_OF_CONDUCT.md](docs/CODE_OF_CONDUCT.md)
- [install.sh](install.sh)
- [patches/csp-hashes.diff](patches/csp-hashes.diff)
- [tsconfig.json](tsconfig.json)

</details>



This page documents the day-to-day development workflow for contributors working on code-server. It covers the development iteration cycle using watch mode, managing VS Code patches with quilt, code formatting, and linting tools.

## Development Iteration Cycle

The primary development workflow uses `npm run watch` to enable rapid iteration. This script launches a watcher process that orchestrates multiple compilers and a development web server.

### Watch Mode Implementation

The watch mode is implemented in `ci/dev/watch.ts`. It manages several child processes simultaneously to handle different parts of the stack.

**Watcher Orchestration Diagram**
```mermaid
graph TD
    subgraph "Watcher Process (ci/dev/watch.ts)"
        Watcher["Watcher Class"]
        
        subgraph "Compilers (DevelopmentCompilers)"
            CSComp["codeServer: tsc --watch"]
            VSCComp["vscode: npm run watch"]
            VSCWeb["vscodeWebExtensions: npm run watch-web"]
            PluginComp["plugins: npm run build --watch"]
        end
        
        subgraph "Process Management"
            Reload["reloadWebServer()"]
            ParseCS["parseCodeServerLine()"]
            ParseVSC["parseVSCodeLine()"]
        end
        
        WebServer["webServer (node out/node/entry.js)"]
    end

    CSComp -- "stdout" --> ParseCS
    VSCComp -- "stdout" --> ParseVSC
    
    ParseCS -- "Finished compiling!" --> Reload
    ParseVSC -- "Finished compilation" --> Reload
    
    Reload -- "kill & spawn" --> WebServer
```

**Implementation Details:**
- **Compilers:** The `Watcher` class initializes compilers for code-server (using `tsc`), VS Code (using internal npm scripts), and optional plugins [ci/dev/watch.ts:46-53]().
- **Line Parsing:** It monitors the stdout of these processes. When `tsc` outputs "Watching for file changes" or VS Code outputs "Finished compilation", the watcher triggers a server reload via `reloadWebServer` [ci/dev/watch.ts:90-93](), [ci/dev/watch.ts:101-104]().
- **Web Server:** The development server is spawned using the compiled entry point `out/node/entry.js` and inherits CLI arguments passed to the watch script [ci/dev/watch.ts:31-33]().

**Sources:** [ci/dev/watch.ts:13-40](), [ci/dev/watch.ts:46-53](), [ci/dev/watch.ts:85-105]()

### TypeScript Configuration

The build and watch processes rely on `tsconfig.json` settings.

| Setting | Value | Purpose |
|---------|-------|---------|
| `outDir` | `./out` | Destination for compiled JavaScript [tsconfig.json:11]() |
| `incremental` | `true` | Enables faster subsequent builds via `.cache/tsbuildinfo` [tsconfig.json:17-18]() |
| `target` | `es6` | Target ECMAScript version [tsconfig.json:3]() |
| `module` | `commonjs` | Module system used by the Node.js backend [tsconfig.json:5]() |

**Sources:** [tsconfig.json:1-30]()

## Patch Management with Quilt

Code-server modifies the VS Code source code (located in `lib/vscode`) using `quilt`. This allows maintaining a clean separation between upstream VS Code and code-server's specific changes.

### Patch Integration Flow

**Quilt Operations Diagram**
```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Quilt as Quilt (CLI)
    participant Patches as patches/ (Series & Diffs)
    participant VSCode as lib/vscode/ (Submodule)
    participant PC as .pc/ (Quilt State)

    Note over Dev, VSCode: Initialization
    Dev->>Quilt: quilt push -a
    Quilt->>Patches: Read series file
    Quilt->>VSCode: Apply diffs
    Quilt->>PC: Update patch stack state

    Note over Dev, VSCode: Development Iteration
    Dev->>VSCode: Modify files
    Dev->>Quilt: quilt refresh
    Quilt->>VSCode: Diff changes
    Quilt->>Patches: Update .diff files
    
    Note over Dev, VSCode: Cleanup
    Dev->>Quilt: quilt pop -a
    Quilt->>VSCode: Revert to vanilla source
```

**Key Concepts:**
- **The Series File:** Located at `patches/series`, this file defines the order in which patches are applied.
- **The .pc Directory:** A hidden directory used by quilt to track which patches are applied and the state of original files. This is explicitly ignored by version control [tsconfig.json:29](), [.prettierignore:7]().
- **Refresh Cycle:** After modifying files in `lib/vscode`, developers must run `quilt refresh` to update the patch files in the `patches/` directory.

### VS Code Update and Patch Refreshing
The `ci/build/update-vscode.sh` script automates the maintenance of patches when the upstream VS Code version changes. It includes functions for:
- `unapply_patches`: Uses `quilt pop -af` to revert the VS Code submodule to a clean state [ci/build/update-vscode.sh:5-16]().
- `apply_patches`: Uses `quilt push -a` to apply all patches in the series [ci/build/update-vscode.sh:18-29]().
- `refresh_patches`: Iteratively pushes and refreshes patches to resolve conflicts during updates [ci/build/update-vscode.sh:42-53]().
- `update_csp`: Regenerates Content Security Policy hashes for webviews and worker extension hosts, storing them in `patches/csp-hashes.diff` [ci/build/update-vscode.sh:85-107](), [patches/csp-hashes.diff:1-26]().

**Sources:** [ci/build/update-vscode.sh:5-107](), [patches/csp-hashes.diff:1-26]()

## Code Quality and Formatting

The project enforces strict code quality standards through automated tools.

### Formatting with Prettier
Prettier is used to ensure consistent code style. The configuration is defined in `.prettierrc.yaml`.

- **Configuration:** Uses a `printWidth` of 120, no semicolons (`semi: false`), and double quotes [ .prettierrc.yaml:1-7]().
- **Ignored Paths:** Several directories are excluded from formatting, including `lib` (VS Code source), `release`, and `.pc` (quilt state) [.prettierignore:1-8]().

### Documentation Management
The `ci/dev/doctoc.sh` script is used to maintain Tables of Contents in Markdown files like `docs/CONTRIBUTING.md` and `docs/CODE_OF_CONDUCT.md` [ci/dev/doctoc.sh:7-15]().

### Build Preparation
The `ci/build/build-code-server.sh` script handles the final steps of the build, including:
1. Running `tsc` to compile the source [ci/build/build-code-server.sh:9]().
2. Adding the Node.js shebang to `out/node/entry.js` and making it executable [ci/build/build-code-server.sh:13-16]().

**Sources:** [.prettierrc.yaml:1-6](), [.prettierignore:1-8](), [ci/dev/doctoc.sh:7-15](), [ci/build/build-code-server.sh:9-16]()

## Development Workflow Summary

The standard iteration cycle for a developer follows this sequence:

1.  **Preparation:** Ensure patches are applied to the VS Code submodule using `quilt push -a`.
2.  **Execution:** Run `npm run watch` to start the compilers and dev server.
3.  **Modification:**
    -   If changing code-server: Edit files in `src/`. `tsc --watch` will recompile to `out/` [ci/dev/watch.ts:47]().
    -   If changing VS Code: Edit files in `lib/vscode/`. The VS Code watch task will recompile [ci/dev/watch.ts:48]().
4.  **Verification:** The watcher detects the "Finished compilation" output and restarts the web server via `reloadWebServer()` [ci/dev/watch.ts:92]().
5.  **Finalization:** Run `quilt refresh` if `lib/vscode` was modified, and ensure formatting complies with `.prettierrc.yaml`.

**Sources:** [ci/dev/watch.ts:26-40](), [ci/dev/watch.ts:85-105](), [.prettierrc.yaml:1-6]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/doc.md](.github/ISSUE_TEMPLATE/doc.md)
- [.github/ISSUE_TEMPLATE/feature-request.md](.github/ISSUE_TEMPLATE/feature-request.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/MAINTAINING.md](docs/MAINTAINING.md)

</details>



This page documents the contribution process for code-server, including pull request requirements, code review procedures, testing expectations, and community guidelines.

For information about setting up your development environment, see [Development Setup](#8.1). For day-to-day development workflows including patch management and building, see [Development Workflow](#8.2).

## Pull Request Requirements

All contributions to code-server must go through the pull request process. The following requirements must be met before a PR can be merged.

### Commit Signing

All commits must be signed and verified using GPG. This ensures the authenticity of contributions and maintains the integrity of the codebase.

**Requirements:**
- `node` v24.x [docs/CONTRIBUTING.md:34-34]()
- `git` v2.x or greater [docs/CONTRIBUTING.md:35-35]()
- `gnupg` for verified commits [docs/CONTRIBUTING.md:43-47]()

Sources: [docs/CONTRIBUTING.md:34-48]()

### PR Description

Each pull request should include a clear summary and motivation. When making a change that affects people deploying the marketplace, the changelog must be updated as part of the PR [docs/CONTRIBUTING.md:81-82](). Before merging, maintainers verify that the unreleased changelog section contains all the changes going into the version [docs/CONTRIBUTING.md:108-109]().

### Commit Strategy

The project generally prefers that PRs be squashed into `main`, but rebasing or merging is permitted if preserving individual commit history is important [docs/CONTRIBUTING.md:90-92]().

Sources: [docs/CONTRIBUTING.md:90-92](), [docs/CONTRIBUTING.md:108-109]()

### PR Merge Flow

The following diagram maps the logical flow of a contribution to the requirements defined in the documentation.

**Contribution Logic to Code Entity Mapping**
```mermaid
graph TD
    [Start] --> [Sign]
    [Sign] -- "No" --> [SignCommits]
    [SignCommits] --> [Sign]
    [Sign] -- "Yes" --> [Tests]
    [Tests] -- "No" --> [FixTests]
    [FixTests] --> [Tests]
    [Tests] -- "Yes" --> [Changelog]
    [Changelog] -- "Yes" --> [Updated]
    [Changelog] -- "No" --> [Review]
    [Updated] -- "No" --> [UpdateLog]
    [UpdateLog] --> [Updated]
    [Updated] -- "Yes" --> [Review]
    [Review] -- "Changes requested" --> [MakeChanges]
    [MakeChanges] --> [Sign]
    [Review] -- "Approved" --> [Approve]
    [Approve] --> [Merge]

    subgraph "Requirements"
        [Sign]
        [Tests]
    end

    subgraph "Entities"
        [SignCommits]
        [UpdateLog]
    end

    [SignCommits] -- "Uses" --> [gnupg]
    [Tests] -- "Uses" --> [npm_run_test]
    [UpdateLog] -- "Modifies" --> [CHANGELOG_md]
```
Sources: [docs/CONTRIBUTING.md:43-47](), [docs/CONTRIBUTING.md:81-82](), [docs/CONTRIBUTING.md:90-92]()

## Code Review Process

Code reviews ensure code quality and consistency. Reviewers specifically look for adherence to the project's architecture and patch management standards.

### Patch Review Considerations

When reviewing changes to VS Code patches (managed via `quilt`), reviewers verify:
- The patch is created with `quilt new` or uses an existing one [docs/CONTRIBUTING.md:113-113]().
- The file is added via `quilt add` before modification [docs/CONTRIBUTING.md:115-116]().
- The patch includes a comment explaining the reason and reproduction steps [docs/CONTRIBUTING.md:121-123]().
- The patch does not leave code-server in a broken in-between state [docs/CONTRIBUTING.md:117-119]().
- Every patch should have an associated e2e test [docs/CONTRIBUTING.md:123-123]().

Sources: [docs/CONTRIBUTING.md:111-124]()

## Testing Requirements

All code changes must include appropriate tests. Maintainers suggest starting with uncovered lines in the coverage chart [docs/MAINTAINING.md:86-87]().

| Test Type | Framework / Tool | Command | Purpose |
|-----------|------------------|---------|---------|
| **Unit Tests** | Jest | `npm run test:unit` | Testing individual JS/TS modules [docs/CONTRIBUTING.md:17-17]() |
| **Integration Tests** | Jest | `npm run test:integration` | Testing component interactions [docs/CONTRIBUTING.md:19-19]() |
| **E2E Tests** | Playwright | `npm run test:e2e` | Browser-based workflow testing [docs/CONTRIBUTING.md:20-20]() |
| **Script Tests** | `bats` | `npm run test:scripts` | Testing shell scripts [docs/CONTRIBUTING.md:18-18](), [docs/CONTRIBUTING.md:52-53]() |

Sources: [docs/CONTRIBUTING.md:16-20](), [docs/CONTRIBUTING.md:52-53](), [docs/MAINTAINING.md:86-90]()

## Issue Contribution and Triage

### Bug Reports
Bug reports are filed via a structured template requiring OS information, browser details, and reproduction steps [.github/ISSUE_TEMPLATE/bug-report.yml:1-61](). 

**Verification Steps:**
Contributors must verify if the bug reproduces in:
1. Native VS Code [.github/ISSUE_TEMPLATE/bug-report.yml:79-88]()
2. VS Code Web [.github/ISSUE_TEMPLATE/bug-report.yml:91-100]()
3. GitHub Codespaces [.github/ISSUE_TEMPLATE/bug-report.yml:103-112]()

### Feature Requests
Suggestions for improvements should include the "Why" and any known workarounds [.github/ISSUE_TEMPLATE/feature-request.md:1-13]().

### Triage Workflow
Questions and support requests are redirected to [GitHub Discussions](https://github.com/coder/code-server/discussions/new?category_id=22503114) [.github/ISSUE_TEMPLATE/config.yml:3-4]().

**Triage Entity Mapping**
```mermaid
graph TD
    subgraph "Input Space"
        [Issue]
        [Discussion]
    end

    subgraph "Code Entity Space"
        [BugTmpl]
        [FeatTmpl]
        [DocTmpl]
    end

    [Issue] -->|".github/ISSUE_TEMPLATE/bug-report.yml"| [BugTmpl]
    [Issue] -->|".github/ISSUE_TEMPLATE/feature-request.md"| [FeatTmpl]
    [Issue] -->|".github/ISSUE_TEMPLATE/doc.md"| [DocTmpl]
    [Discussion] -->|"config.yml:contact_links"| [Support]
```
Sources: [.github/ISSUE_TEMPLATE/bug-report.yml:1-5](), [.github/ISSUE_TEMPLATE/feature-request.md:1-5](), [.github/ISSUE_TEMPLATE/config.yml:1-8]()

## Community Guidelines

### Getting Help
The primary support channel is [GitHub Discussions](https://github.com/coder/code-server/discussions/new?category_id=22503114) [.github/ISSUE_TEMPLATE/config.yml:3-4](). For real-time interaction, the community uses Slack, though it is not actively monitored by maintainers [.github/ISSUE_TEMPLATE/config.yml:6-8]().

### Best Practices
1. **Search First**: Always search existing issues before filing a new one [.github/ISSUE_TEMPLATE/bug-report.yml:7-11]().
2. **Logs**: When reporting issues, run code-server with `--verbose` and provide server/browser logs [.github/ISSUE_TEMPLATE/bug-report.yml:64-68]().
3. **Secure Context**: Ensure you are testing in a secure context (HTTPS or localhost) as service workers require it [.github/ISSUE_TEMPLATE/bug-report.yml:113-120]().

Sources: [.github/ISSUE_TEMPLATE/bug-report.yml:7-120](), [.github/ISSUE_TEMPLATE/config.yml:1-8]()

## Maintenance and Release Flow

Maintainers follow a specific workflow for releasing code-server, which is automated via GitHub Actions.

**Release Workflow**
```mermaid
graph LR
    [Changelog] --> [Action_Draft_release]
    [Action_Draft_release] --> [CI_Build]
    [CI_Build] --> [NPM_Package]
    [CI_Build] --> [Platform_Packages]
    [NPM_Package] --> [Draft_Release]
    [Platform_Packages] --> [Draft_Release]
    [Draft_Release] --> [Publish]
    [Publish] --> [Docker_latest]
    [Publish] --> [AUR_Merge]
```
Sources: [docs/MAINTAINING.md:27-40]()

### Code Ownership
The project uses a `CODEOWNERS` file to manage review responsibilities:
- General codebase: `@coder/code-server` [.github/CODEOWNERS:1-1]()
- Helm chart: `@Matthew-Beckett`, `@alexgorbatchev` [.github/CODEOWNERS:3-3]()
- Installation docs: `@GNUxeava` [.github/CODEOWNERS:5-5]()
- Chinese localization: `@zhaozhiming` [.github/CODEOWNERS:7-7]()

Sources: [.github/CODEOWNERS:1-7]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [ci/build/build-release.sh](ci/build/build-release.sh)
- [ci/build/build-vscode.sh](ci/build/build-vscode.sh)
- [ci/build/npm-postinstall.sh](ci/build/npm-postinstall.sh)
- [ci/build/update-repo.sh](ci/build/update-repo.sh)
- [ci/build/update-vscode.sh](ci/build/update-vscode.sh)
- [ci/helm-chart/Chart.yaml](ci/helm-chart/Chart.yaml)
- [ci/helm-chart/values.yaml](ci/helm-chart/values.yaml)
- [ci/lib.sh](ci/lib.sh)
- [docs/FAQ.md](docs/FAQ.md)
- [docs/guide.md](docs/guide.md)
- [docs/ipad.md](docs/ipad.md)
- [docs/triage.md](docs/triage.md)
- [install.sh](install.sh)
- [patches/csp-hashes.diff](patches/csp-hashes.diff)
- [patches/display-language.diff](patches/display-language.diff)
- [patches/series](patches/series)
- [src/node/cli.ts](src/node/cli.ts)
- [src/node/entry.ts](src/node/entry.ts)
- [src/node/http.ts](src/node/http.ts)
- [src/node/routes/login.ts](src/node/routes/login.ts)
- [src/node/util.ts](src/node/util.ts)
- [test/unit/node/http.test.ts](test/unit/node/http.test.ts)
- [test/unit/node/util.test.ts](test/unit/node/util.test.ts)

</details>



This page provides definitions for codebase-specific terms, abbreviations, and domain concepts used throughout the `code-server` project. It serves as a technical reference for onboarding engineers to understand the mapping between natural language concepts and their implementation in the code.

## Core Concepts

### Authentication (Auth)
The mechanism used to restrict access to the `code-server` instance.
*   **None**: No authentication is required; the server is open to anyone who can reach the network address [src/node/cli.ts:15]().
*   **Password**: Requires a plain-text password or an Argon2 hashed password [src/node/cli.ts:14,72-73]().
*   **Implementation**: Handled via `authenticated` and `ensureAuthenticated` middleware in the HTTP layer [src/node/http.ts:100-139](). It supports legacy SHA256 hashing and modern Argon2 hashing [src/node/util.ts:189-201]().

### Heartbeat
A mechanism to track activity and manage idle timeouts.
*   **Implementation**: Managed by the `Heart` class [src/node/http.ts:11](), which tracks user interaction to determine if the server should stay active or shut down based on `--idle-timeout-seconds` [src/node/cli.ts:100]().

### Proxy System
`code-server` provides built-in capabilities to proxy web traffic to internal ports running on the server.
*   **Path-based Proxy**: Accessing a port via a sub-path, e.g., `/proxy/<port>/` [src/node/http.ts:81-95]().
*   **Domain-based Proxy**: Accessing a port via a subdomain, e.g., `<port>.domain.com` [src/node/cli.ts:90]().
*   **Implementation**: Logic within `src/node/http.ts` determines if proxying is enabled via `proxyEnabled` [src/node/http.ts:93-95]().

### Quilt
The tool used to manage patches against the upstream VS Code source code.
*   **Usage**: Patches located in the `patches/` directory (tracked in `patches/series`) are applied to the VS Code submodule during the build process [patches/display-language.diff:1-10]().

**Sources:** [src/node/cli.ts:13-101](), [src/node/http.ts:11-139](), [src/node/util.ts:189-201](), [patches/display-language.diff:1-10]()

---

## Technical Mapping: Request Lifecycle

The following diagram bridges the gap between a user request and the internal code entities that handle it.

**Request Flow to Code Entity Mapping**

```mermaid
graph TD
    User["User Browser Request"] -- "HTTP GET /login" --> Router["src/node/routes/index.ts"]
    Router -- "Route Registration" --> LoginRoute["src/node/routes/login.ts"]
    
    subgraph "Middleware Stack (src/node/http.ts)"
        Auth["ensureAuthenticated()"]
        Config["createClientConfiguration()"]
    end

    LoginRoute -- "Uses" --> Auth
    LoginRoute -- "Template Injection" --> Replace["replaceTemplates()"]
    Replace -- "Reads" --> CLI["src/node/cli.ts: UserProvidedArgs"]
    
    subgraph "Auth Logic (src/node/util.ts)"
        Valid["isCookieValid()"]
        Verify["handlePasswordValidation()"]
    end
    
    Auth -- "Calls" --> Valid
    Valid -- "Calls" --> Verify
```

**Sources:** [src/node/http.ts:48-76,100-139](), [src/node/cli.ts:69-102](), [src/node/util.ts:223-230]()

---

## Build and Release Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Standalone Release** | A version of code-server packaged with its own Node.js binary and all dependencies, installed via `install.sh`. | [ci/build/build-release.sh:1-17](), [install.sh:38-43]() |
| **Code CLI** | The bridge that allows code-server to act like the upstream `code` command-line interface. | [src/node/main.ts: runCodeCli](), [src/node/entry.ts:49-52]() |
| **Wrapper** | A process manager that handles spawning the main server and restarting it if necessary. | [src/node/wrapper.ts](), [src/node/entry.ts:14-20]() |
| **Shrinkwrap** | Deterministic dependency locks created during build to ensure production matches development. | [ci/build/build-release.sh:145-175]() |

**Sources:** [ci/build/build-release.sh:1-175](), [install.sh:38-43](), [src/node/entry.ts:14-52]()

---

## Configuration Hierarchy

`code-server` resolves configuration through a specific precedence order: CLI flags override the YAML config file, which in turn overrides environment variables.

**Configuration Precedence and Entity Mapping**

```mermaid
graph TD
    subgraph "Input Sources"
        CLI_Flags["CLI Flags (e.g. --port)"]
        Env_Vars["Environment Variables (e.g. $PORT)"]
        Config_File["YAML Config (config.yaml)"]
    end

    subgraph "Processing Logic (src/node/cli.ts)"
        Parse["parse()"]
        ReadConfig["readConfigFile()"]
        Defaults["setDefaults()"]
    end

    CLI_Flags --> Parse
    Config_File --> ReadConfig
    Parse --> Defaults
    ReadConfig --> Defaults
    Env_Vars --> Defaults

    Defaults --> FinalArgs["DefaultedArgs Object"]
    FinalArgs --> Entry["src/node/entry.ts: entry()"]
```

**Sources:** [src/node/cli.ts:147-232](), [src/node/entry.ts:22-24](), [docs/FAQ.md:63-82]()

---

## Submodule and Dependency Jargon

*   **lib/vscode**: The git submodule containing the upstream Microsoft VS Code source code [ci/build/build-release.sh:24]().
*   **out/**: The directory where TypeScript is compiled into JavaScript before execution [ci/build/build-release.sh:57]().
*   **Release Path**: The temporary directory `./release` where artifacts are staged for packaging [ci/build/build-release.sh:4-7]().
*   **Socket Activation**: A feature allowing systemd to pass a file descriptor to code-server via `--socket-fd` [CHANGELOG.md:39-40]().

**Sources:** [ci/build/build-release.sh:4-57](), [CHANGELOG.md:39-40]()

---

## Infrastructure Terms

### Helm Chart
A collection of files that describe a related set of Kubernetes resources for deploying code-server.
*   **Implementation**: Located in `ci/helm-chart/`.
*   **Values**: Configurable parameters like `replicaCount`, `image.tag`, and `persistence.size` [ci/helm-chart/values.yaml:5-142]().

### XDG Directories
Standardized paths for configuration and data storage (e.g., `~/.config/code-server`).
*   **Implementation**: Managed via `getEnvPaths` which respects `xdg-basedir` [src/node/util.ts:59-87]().

### Semantic Versioning
The versioning scheme (Major.Minor.Patch) followed by the project for releases.
*   **Implementation**: Defined in `CHANGELOG.md` and `ci/helm-chart/Chart.yaml` [CHANGELOG.md:6](), [ci/helm-chart/Chart.yaml:18]().

**Sources:** [ci/helm-chart/values.yaml:5-142](), [src/node/util.ts:59-87](), [CHANGELOG.md:6](), [ci/helm-chart/Chart.yaml:18]()