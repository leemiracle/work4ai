<!-- source: DeepWiki mcp.deepwiki.com · repo coder/code-server · page 2 Architecture · fetched 2026-11-19 -->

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

