<!-- source: DeepWiki mcp.deepwiki.com · repo daytonaio/daytona · page 11 CLI Reference · fetched 2026-11-19 -->

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/cli/apiclient/api_client.go](apps/cli/apiclient/api_client.go)
- [apps/cli/cmd/common/build.go](apps/cli/cmd/common/build.go)
- [apps/cli/cmd/common/logs.go](apps/cli/cmd/common/logs.go)
- [apps/cli/cmd/common/organization.go](apps/cli/cmd/common/organization.go)
- [apps/cli/cmd/common/sandbox.go](apps/cli/cmd/common/sandbox.go)
- [apps/cli/cmd/common/ssh.go](apps/cli/cmd/common/ssh.go)
- [apps/cli/cmd/common/ssh_unix.go](apps/cli/cmd/common/ssh_unix.go)
- [apps/cli/cmd/common/ssh_windows.go](apps/cli/cmd/common/ssh_windows.go)
- [apps/cli/cmd/common/state.go](apps/cli/cmd/common/state.go)
- [apps/cli/cmd/organization/create.go](apps/cli/cmd/organization/create.go)
- [apps/cli/cmd/organization/delete.go](apps/cli/cmd/organization/delete.go)
- [apps/cli/cmd/organization/use.go](apps/cli/cmd/organization/use.go)
- [apps/cli/cmd/sandbox/archive.go](apps/cli/cmd/sandbox/archive.go)
- [apps/cli/cmd/sandbox/create.go](apps/cli/cmd/sandbox/create.go)
- [apps/cli/cmd/sandbox/delete.go](apps/cli/cmd/sandbox/delete.go)
- [apps/cli/cmd/sandbox/exec.go](apps/cli/cmd/sandbox/exec.go)
- [apps/cli/cmd/sandbox/sandbox.go](apps/cli/cmd/sandbox/sandbox.go)
- [apps/cli/cmd/sandbox/ssh.go](apps/cli/cmd/sandbox/ssh.go)
- [apps/cli/cmd/sandbox/stop.go](apps/cli/cmd/sandbox/stop.go)
- [apps/cli/cmd/snapshot/create.go](apps/cli/cmd/snapshot/create.go)
- [apps/cli/cmd/snapshot/push.go](apps/cli/cmd/snapshot/push.go)
- [apps/cli/cmd/volume/create.go](apps/cli/cmd/volume/create.go)
- [apps/cli/config/config.go](apps/cli/config/config.go)
- [apps/cli/mcp/README.md](apps/cli/mcp/README.md)
- [apps/cli/mcp/tools/common.go](apps/cli/mcp/tools/common.go)
- [apps/cli/pkg/minio/minio.go](apps/cli/pkg/minio/minio.go)
- [apps/cli/toolbox/toolbox.go](apps/cli/toolbox/toolbox.go)

</details>



The Daytona Command-Line Interface (CLI) is a Go-based client application that provides terminal access to the Daytona platform. The CLI enables developers to manage sandboxes, snapshots, organizations, and other platform resources through interactive commands and terminal user interfaces (TUIs).

For installation procedures and configuration setup, see [CLI Installation and Configuration](#11.1). For frequently used command patterns and workflows, see [Common CLI Commands](#11.2). For programmatic access to the platform, see [SDK Reference](#8).

## CLI Architecture

The Daytona CLI is built on the Cobra command framework and structured as a standalone Go application in the monorepo. It communicates with the Daytona API through the auto-generated Go API client library.

**CLI Component Architecture**

```mermaid
graph TB
    subgraph "CLI Application (apps/cli)"
        MainCmd["main.go<br/>Entry Point"]
        CobraRoot["cobra.Command<br/>Root Command"]
        
        subgraph "Command Groups"
            SandboxCmds["Sandbox Commands<br/>create/start/stop/delete"]
            SnapshotCmds["Snapshot Commands<br/>list/create/push"]
            OrgCmds["Organization Commands<br/>create/list/use"]
            AuthCmds["Auth Commands<br/>login/logout"]
        end
        
        subgraph "Interactive Components"
            BubbleTea["bubbletea<br/>TUI Framework"]
            Huh["huh<br/>Form Library"]
            Lipgloss["lipgloss<br/>Styling"]
        end
        
        subgraph "Client Libraries"
            APIClient["apiclient.APIClient<br/>Generated API Client"]
            OIDCClient["go-oidc/v3<br/>Authentication"]
            DockerClient["docker/docker<br/>Local Docker"]
            S3Client["minio-go/v7<br/>S3 Operations"]
        end
    end
    
    subgraph "Configuration"
        ConfigFile["~/.daytona/config.json<br/>CLI Config"]
        EnvVars["Environment Variables<br/>DAYTONA_*"]
    end
    
    subgraph "Daytona Platform"
        API["Daytona API<br/>Port 3000"]
        OIDCProvider["OIDC Provider<br/>Authentication"]
    end
    
    MainCmd --> CobraRoot
    CobraRoot --> SandboxCmds
    CobraRoot --> SnapshotCmds
    CobraRoot --> OrgCmds
    CobraRoot --> AuthCmds
    
    SandboxCmds --> BubbleTea
    SandboxCmds --> Huh
    AuthCmds --> OIDCClient
    
    BubbleTea --> Lipgloss
    Huh --> Lipgloss
    
    SandboxCmds --> APIClient
    SnapshotCmds --> APIClient
    OrgCmds --> APIClient
    AuthCmds --> APIClient
    
    APIClient --> API
    OIDCClient --> OIDCProvider
    
    SandboxCmds -.Read.-> ConfigFile
    CobraRoot -.Read.-> EnvVars
    AuthCmds -.Write.-> ConfigFile
    
    SandboxCmds --> DockerClient
    SnapshotCmds --> S3Client
```
Sources: [apps/cli/apiclient/api_client.go:36-36](), [apps/cli/cmd/sandbox/create.go:24-28](), [apps/cli/cmd/snapshot/push.go:28-33](), [apps/cli/config/config.go:21-24](), [apps/cli/pkg/minio/minio.go:24-24]()

### Core Dependencies

The CLI leverages several specialized libraries to provide a rich command-line experience:

| Dependency | Purpose |
|------------|---------|
| `github.com/spf13/cobra` | Command framework for building CLI applications |
| `github.com/charmbracelet/bubbletea` | Terminal UI framework for interactive experiences |
| `github.com/charmbracelet/huh` | Terminal forms and input components |
| `github.com/charmbracelet/lipgloss` | Style definitions for terminal output |
| `github.com/daytonaio/daytona/libs/api-client-go` | Auto-generated API client for Daytona API |
| `github.com/docker/docker` | Docker client for local operations (used in `snapshot push`) |
| `github.com/minio/minio-go/v7` | S3-compatible storage operations for build contexts |

Sources: [apps/cli/cmd/sandbox/create.go:12-20](), [apps/cli/cmd/snapshot/push.go:21-25](), [apps/cli/pkg/minio/minio.go:18-20]()

## Authentication Flow

The CLI supports multiple authentication methods through OpenID Connect (OIDC) or API Keys. Credentials and server profiles are managed via `config.Profile` [apps/cli/config/config.go:26-32]().

### Token Storage

Authentication tokens are stored in the CLI configuration file located at `~/.daytona/config.json`. The configuration includes:

- **Access Token**: Short-lived JWT for API authentication.
- **Refresh Token**: Long-lived token for obtaining new access tokens.
- **ExpiresAt**: Timestamp when the access token expires.
- **API Base URL**: Daytona API endpoint [apps/cli/config/config.go:34-44]().

The CLI automatically handles token refreshes when using the API client [apps/cli/apiclient/api_client.go:118-125]().

## Command Execution Flow

Commands in the Daytona CLI follow a consistent execution pattern from user input to API interaction.

**Command Execution Architecture**

```mermaid
graph TB
    subgraph "User Input"
        Terminal["Terminal<br/>$ daytona sandbox create"]
    end
    
    subgraph "CLI Layer (apps/cli)"
        CobraCmd["cobra.Command.Execute()"]
        CmdFlags["Command Flags<br/>pflag.FlagSet"]
        Validation["Input Validation"]
        
        subgraph "Interactive UI"
            TUIPrompt["huh.Form<br/>Interactive prompts"]
            TUIDisplay["bubbletea.Model<br/>Status display"]
        end
        
        ConfigLoader["Config Loader<br/>config.GetConfig()"]
    end
    
    subgraph "API Client Layer (libs/api-client-go)"
        APIClientInit["apiclient.GetApiClient()"]
        AuthInterceptor["Auth Interceptor<br/>Bearer token injection"]
        RequestBuilder["HTTP Request Builder"]
    end
    
    subgraph "Daytona API"
        APIEndpoint["API Endpoint<br/>POST /api/v1/sandboxes"]
    end
    
    Terminal --> CobraCmd
    CobraCmd --> CmdFlags
    CmdFlags --> Validation
    
    Validation --> TUIPrompt
    TUIPrompt --> TUIDisplay
    
    TUIPrompt --> ConfigLoader
    ConfigLoader --> APIClientInit
    
    APIClientInit --> AuthInterceptor
    AuthInterceptor --> RequestBuilder
    RequestBuilder --> APIEndpoint
    
    APIEndpoint --> TUIDisplay
    TUIDisplay --> Terminal
```
Sources: [apps/cli/apiclient/api_client.go:101-170](), [apps/cli/cmd/sandbox/create.go:24-35](), [apps/cli/config/config.go:46-76]()

### Command Structure

The CLI organizes commands into hierarchical groups:

- **sandbox**: Management of isolated environments. The `sandbox` command itself is marked as `Hidden: true` [apps/cli/cmd/sandbox/sandbox.go:17-17]() as top-level commands like `daytona start` are preferred over `daytona sandbox start`.
- **snapshot**: Management of sandbox templates [apps/cli/cmd/snapshot/create.go:22-26]().
- **organization**: Multi-tenancy and resource grouping [apps/cli/cmd/organization/use.go:11-16]().
- **volume**: Persistent storage management [apps/cli/cmd/volume/create.go:11-16]().

Sources: [apps/cli/cmd/sandbox/sandbox.go:11-18](), [apps/cli/cmd/snapshot/create.go:22-26](), [apps/cli/cmd/organization/use.go:11-16](), [apps/cli/cmd/volume/create.go:11-16]()

## Configuration System

The CLI uses a layered configuration approach combining file-based configuration, environment variables, and command-line flags.

### Environment Variables

The CLI recognizes the following primary environment variables:

| Variable | Purpose |
|----------|---------|
| `DAYTONA_API_URL` | Override API endpoint [apps/cli/config/config.go:18]() |
| `DAYTONA_API_KEY` | API key authentication [apps/cli/config/config.go:19]() |
| `DAYTONA_CONFIG_DIR` | Override config directory [apps/cli/config/config.go:186]() |

Sources: [apps/cli/config/config.go:18-19](), [apps/cli/config/config.go:186]()

## API Client Integration

The CLI uses the `GetApiClient` function to initialize the connection to the Daytona server [apps/cli/apiclient/api_client.go:101-105](). It injects default headers such as `X-Daytona-Source: cli` [apps/cli/apiclient/api_client.go:148-148]() and performs version mismatch checks between the CLI and the API server [apps/cli/apiclient/api_client.go:41-68]().

Sources: [apps/cli/apiclient/api_client.go:101-105](), [apps/cli/apiclient/api_client.go:148-148](), [apps/cli/apiclient/api_client.go:41-68]()

## Build and Storage Integration

When creating sandboxes or snapshots from a `Dockerfile`, the CLI handles build context propagation:

1.  **Context Parsing**: It parses the `Dockerfile` for `COPY` and `ADD` commands to determine necessary local files [apps/cli/cmd/common/build.go:113-166]().
2.  **Exclusion**: It respects `.dockerignore` patterns to minimize upload size [apps/cli/pkg/minio/minio.go:158-171]().
3.  **S3 Upload**: Build contexts are tarred and uploaded to the platform's object storage (MinIO/S3) using `ObjectStorageAPI.GetPushAccess` [apps/cli/cmd/common/build.go:64-74]().

**Build Context Propagation Flow**

```mermaid
graph LR
    subgraph "Local CLI"
        DF["Dockerfile"]
        Files["Local Files"]
        Tar["context.tar"]
    end

    subgraph "Object Storage (MinIO)"
        Bucket["daytona-bucket"]
    end

    subgraph "Daytona API"
        BuildService["Build Service"]
    end

    DF -- "parseDockerfileForSources" --> Files
    Files -- "ProcessDirectory" --> Tar
    Tar -- "UploadFile" --> Bucket
    Bucket -- "GetPushAccess" --> BuildService
```
Sources: [apps/cli/cmd/common/build.go:113-166](), [apps/cli/pkg/minio/minio.go:190-204](), [apps/cli/cmd/common/build.go:64-74]()

## Connectivity and SSH

The CLI provides seamless access to running sandboxes:

-   **SSH Access**: Commands like `daytona ssh` use `CreateSshAccess` to retrieve temporary credentials and then execute the local SSH client [apps/cli/cmd/sandbox/ssh.go:41-58](). The `common.ParseSSHCommand` function [apps/cli/cmd/common/ssh.go:15-24]() is used to parse the SSH command string returned by the API.
-   **Web Terminal**: The CLI retrieves a `previewUrl` for port `SANDBOX_TERMINAL_PORT` (22222) to provide browser-based terminal access [apps/cli/cmd/sandbox/create.go:178-184]().

Sources: [apps/cli/cmd/sandbox/ssh.go:41-58](), [apps/cli/cmd/common/ssh.go:15-24](), [apps/cli/cmd/sandbox/create.go:178-184]()

---

