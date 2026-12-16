<!-- source: DeepWiki mcp.deepwiki.com · repo coder/code-server · page 9 Glossary · fetched 2026-11-19 -->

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