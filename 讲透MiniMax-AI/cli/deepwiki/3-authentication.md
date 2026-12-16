<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/cli · page 3 Authentication · fetched 2026-12-14 -->

# Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/auth/credentials.ts](src/auth/credentials.ts)
- [src/auth/oauth.ts](src/auth/oauth.ts)
- [src/auth/refresh.ts](src/auth/refresh.ts)
- [src/auth/resolver.ts](src/auth/resolver.ts)
- [src/auth/setup.ts](src/auth/setup.ts)
- [src/commands/auth/login.ts](src/commands/auth/login.ts)
- [src/commands/auth/logout.ts](src/commands/auth/logout.ts)
- [src/commands/auth/refresh.ts](src/commands/auth/refresh.ts)
- [src/config/loader.ts](src/config/loader.ts)
- [test/config/loader.test.ts](test/config/loader.test.ts)

</details>



The MiniMax CLI authentication subsystem manages how the tool identifies itself to MiniMax AI services. It supports two primary authentication methods: **API Key** (for server-to-server or programmatic use) and **OAuth 2.0** (for interactive user sessions). The system is designed to resolve credentials from multiple sources, prioritizing developer-provided flags and environment variables over local configuration files.

## Credential Resolution Hierarchy

When a command is executed, the CLI uses a specific resolution order to determine which token to use for the request. This logic is primarily handled by `resolveCredential` [src/auth/resolver.ts:8-31]() and guarded by `ensureAuth` [src/auth/setup.ts:27-62]().

| Priority | Source | Description | Code Pointer |
| :--- | :--- | :--- | :--- |
| 1 | **Command Flag** | The `--api-key` flag passed directly to the command. | [src/auth/resolver.ts:10-12]() |
| 2 | **OAuth Storage** | A valid or refreshed token from `~/.mmx/config.json` under the `oauth` key. | [src/auth/resolver.ts:15-19]() |
| 3 | **Config File** | A persistent API key stored in the `api_key` field of `~/.mmx/config.json`. | [src/auth/resolver.ts:22-24]() |
| 4 | **Environment** | The `MINIMAX_API_KEY` environment variable (handled during setup). | [src/auth/setup.ts:31-43]() |

For details on the resolution logic and file guards, see [Credential Resolution and Storage](#3.1).

**Sources:** [src/auth/resolver.ts:1-31](), [src/auth/setup.ts:27-62]()

---

## Authentication Methods

The CLI supports two distinct workflows for obtaining and managing credentials.

### 1. API Key Method
This method involves using a static secret key generated from the MiniMax platform. It is ideal for CI/CD environments or scripts.
- **Storage**: Stored in the `api_key` field of `config.json` [src/commands/auth/login.ts:158-162]().
- **Validation**: The CLI validates the key by attempting to fetch the user's quota via `requestJson` before saving [src/commands/auth/login.ts:140-155]().

### 2. OAuth Method (Default)
The recommended method for interactive use. It uses the OAuth 2.0 protocol to obtain short-lived access tokens and long-lived refresh tokens.
- **Flows**: Supports the **Device Authorization Grant** (RFC 8628) with PKCE [src/auth/oauth.ts:28-34]().
- **Maintenance**: Access tokens are automatically refreshed before expiration using `ensureFreshToken` [src/auth/refresh.ts:99-114]().
- **Storage**: OAuth credentials live inside the user's main `config.json` under the `oauth` subobject [src/auth/credentials.ts:4-8]().

For details on the login flows and token lifecycle, see [Login, OAuth, and Token Refresh](#3.2).

**Sources:** [src/commands/auth/login.ts:134-166](), [src/auth/oauth.ts:35-114](), [src/auth/refresh.ts:99-114](), [src/auth/credentials.ts:10-13]()

---

## Code Entity Map: Authentication Subsystem

The following diagrams map logical authentication concepts to their implementation entities.

### Authentication Flow Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        "User Command"
        "Storage"
        "Validation"
    end

    subgraph "Code Entity Space"
        CMD["mmx auth login"] -- "executes" --> LOGIN["src/commands/auth/login.ts"]
        LOGIN -- "calls" --> OAUTH["deviceCodeLogin"]
        LOGIN -- "saves via" --> WRITE["writeConfigFile"]
        
        SETUP["ensureAuth"] -- "calls" --> LOAD["loadCredentials"]
        RESOLVE["resolveCredential"] -- "calls" --> FRESH["ensureFreshToken"]
        
        LOAD -- "reads oauth key" --> JSON["~/.mmx/config.json"]
        FRESH -- "updates" --> JSON
    end

    "User Command" -.-> CMD
    "Storage" -.-> JSON
    "Validation" -.-> FRESH
```
**Sources:** [src/auth/setup.ts:27-62](), [src/auth/credentials.ts:1-27](), [src/commands/auth/login.ts:44-119](), [src/auth/oauth.ts:35-114](), [src/auth/resolver.ts:8-31]()

### Credential Resolution Logic
```mermaid
graph TD
    START["resolveCredential(config)"] --> FLAG{"config.apiKey exists?"}
    FLAG -- "Yes" --> RET_FLAG["Return ResolvedCredential (source: flag)"]
    FLAG -- "No" --> OAUTH_CHECK{"loadCredentials()?"}
    
    OAUTH_CHECK -- "Yes" --> FRESH["ensureFreshToken(oauth)"]
    FRESH --> RET_OAUTH["Return ResolvedCredential (source: config.json)"]
    
    OAUTH_CHECK -- "No" --> FILE_KEY{"config.fileApiKey?"}
    
    FILE_KEY -- "Yes" --> RET_FILE["Return ResolvedCredential (source: config.json)"]
    FILE_KEY -- "No" --> ERR["Throw CLIError (ExitCode.AUTH)"]

    style ERR stroke-width:2px,stroke-dasharray: 5 5
```
**Sources:** [src/auth/resolver.ts:8-31](), [src/errors/codes.ts:1-20]()

---

## Security and Storage Locations

The CLI ensures credential security by centralizing storage and providing easy ways to clear sensitive data.

| File | Purpose | Location |
| :--- | :--- | :--- |
| `config.json` | Stores both persistent `api_key` and the `oauth` credential subobject [src/auth/credentials.ts:10-19](). | `~/.mmx/config.json` [src/auth/setup.ts:107]() |

- **Permissions**: Configuration files are written with `0o600` permissions (read/write for owner only) [src/config/loader.ts:27]().
- **Exclusivity**: OAuth and API keys are treated as mutually exclusive during login; saving one will drop the other from the configuration [src/commands/auth/login.ts:157-160]().
- **Logout**: The `auth logout` command uses `clearCredentials` to remove the `oauth` subobject and manually deletes the `api_key` field [src/commands/auth/logout.ts:37-47]().

**Sources:** [src/auth/credentials.ts:1-27](), [src/commands/auth/login.ts:157-163](), [src/config/loader.ts:23-29](), [src/commands/auth/logout.ts:7-49]()

---

