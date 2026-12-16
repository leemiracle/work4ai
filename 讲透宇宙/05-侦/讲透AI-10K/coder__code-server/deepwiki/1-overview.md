<!-- source: DeepWiki mcp.deepwiki.com · repo coder/code-server · page 1 Overview · fetched 2026-11-19 -->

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

