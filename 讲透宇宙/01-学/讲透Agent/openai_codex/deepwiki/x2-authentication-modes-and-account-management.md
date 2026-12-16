<!-- source: DeepWiki mcp.deepwiki.com · repo openai/codex · extra page Authentication Modes and Account Management · fetched 2026-11-13 -->

# Authentication Modes and Account Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/README.md](codex-rs/README.md)
- [codex-rs/agent-identity/Cargo.toml](codex-rs/agent-identity/Cargo.toml)
- [codex-rs/agent-identity/src/lib.rs](codex-rs/agent-identity/src/lib.rs)
- [codex-rs/app-server-protocol/schema/json/v2/AccountRateLimitsUpdatedNotification.json](codex-rs/app-server-protocol/schema/json/v2/AccountRateLimitsUpdatedNotification.json)
- [codex-rs/app-server-protocol/schema/json/v2/AccountUpdatedNotification.json](codex-rs/app-server-protocol/schema/json/v2/AccountUpdatedNotification.json)
- [codex-rs/app-server-protocol/schema/json/v2/GetAccountRateLimitsResponse.json](codex-rs/app-server-protocol/schema/json/v2/GetAccountRateLimitsResponse.json)
- [codex-rs/app-server-protocol/schema/json/v2/GetAccountResponse.json](codex-rs/app-server-protocol/schema/json/v2/GetAccountResponse.json)
- [codex-rs/app-server-protocol/schema/typescript/PlanType.ts](codex-rs/app-server-protocol/schema/typescript/PlanType.ts)
- [codex-rs/app-server/src/request_processors/account_processor.rs](codex-rs/app-server/src/request_processors/account_processor.rs)
- [codex-rs/app-server/tests/common/auth_fixtures.rs](codex-rs/app-server/tests/common/auth_fixtures.rs)
- [codex-rs/app-server/tests/suite/v2/account.rs](codex-rs/app-server/tests/suite/v2/account.rs)
- [codex-rs/app-server/tests/suite/v2/rate_limits.rs](codex-rs/app-server/tests/suite/v2/rate_limits.rs)
- [codex-rs/cli/src/git_credential.rs](codex-rs/cli/src/git_credential.rs)
- [codex-rs/cli/src/lib.rs](codex-rs/cli/src/lib.rs)
- [codex-rs/cli/src/login.rs](codex-rs/cli/src/login.rs)
- [codex-rs/cli/tests/login.rs](codex-rs/cli/tests/login.rs)
- [codex-rs/codex-backend-openapi-models/src/models/rate_limit_status_payload.rs](codex-rs/codex-backend-openapi-models/src/models/rate_limit_status_payload.rs)
- [codex-rs/core/src/runtime_auth.rs](codex-rs/core/src/runtime_auth.rs)
- [codex-rs/core/src/runtime_auth_tests.rs](codex-rs/core/src/runtime_auth_tests.rs)
- [codex-rs/core/tests/suite/deprecation_notice.rs](codex-rs/core/tests/suite/deprecation_notice.rs)
- [codex-rs/core/tests/suite/runtime_auth.rs](codex-rs/core/tests/suite/runtime_auth.rs)
- [codex-rs/login/BUILD.bazel](codex-rs/login/BUILD.bazel)
- [codex-rs/login/Cargo.toml](codex-rs/login/Cargo.toml)
- [codex-rs/login/src/assets/error.html](codex-rs/login/src/assets/error.html)
- [codex-rs/login/src/auth/agent_identity.rs](codex-rs/login/src/auth/agent_identity.rs)
- [codex-rs/login/src/auth/auth_tests.rs](codex-rs/login/src/auth/auth_tests.rs)
- [codex-rs/login/src/auth/manager.rs](codex-rs/login/src/auth/manager.rs)
- [codex-rs/login/src/auth/mod.rs](codex-rs/login/src/auth/mod.rs)
- [codex-rs/login/src/auth/revoke.rs](codex-rs/login/src/auth/revoke.rs)
- [codex-rs/login/src/auth/storage.rs](codex-rs/login/src/auth/storage.rs)
- [codex-rs/login/src/auth/storage_tests.rs](codex-rs/login/src/auth/storage_tests.rs)
- [codex-rs/login/src/device_code_auth.rs](codex-rs/login/src/device_code_auth.rs)
- [codex-rs/login/src/device_code_auth_tests.rs](codex-rs/login/src/device_code_auth_tests.rs)
- [codex-rs/login/src/lib.rs](codex-rs/login/src/lib.rs)
- [codex-rs/login/src/server.rs](codex-rs/login/src/server.rs)
- [codex-rs/login/tests/suite/auth_refresh.rs](codex-rs/login/tests/suite/auth_refresh.rs)
- [codex-rs/login/tests/suite/login_server_e2e.rs](codex-rs/login/tests/suite/login_server_e2e.rs)
- [codex-rs/login/tests/suite/logout.rs](codex-rs/login/tests/suite/logout.rs)
- [codex-rs/protocol/src/account.rs](codex-rs/protocol/src/account.rs)
- [codex-rs/protocol/src/auth.rs](codex-rs/protocol/src/auth.rs)
- [codex-rs/rmcp-client/src/http_client_adapter_tests.rs](codex-rs/rmcp-client/src/http_client_adapter_tests.rs)
- [codex-rs/tui/src/local_chatgpt_auth.rs](codex-rs/tui/src/local_chatgpt_auth.rs)

</details>



## Purpose and Scope
This page documents the authentication architecture of Codex, covering supported authentication modes (`AuthMode` and `CodexAuth`), token persistence layers (`AuthDotJson`, `TokenData`, and `AuthCredentialsStoreMode`), interactive browser-based OAuth/PKCE login flows via `LoginServer`, headless device code authentication, and JSON-RPC account and rate-limit retrieval within `AccountRequestProcessor`.

Sources: `[codex-rs/login/src/auth/manager.rs:1-121]()`, `[codex-rs/app-server/src/request_processors/account_processor.rs:109-174]()`

---

## 1. Auth Modes and Protocol Mapping

Codex supports multiple authentication methods defined in the protocol layer as `AuthMode` and mapped into concrete execution structures via `CodexAuth` in `codex-login`.

| `AuthMode` Variant | Description |
|---|---|
| `ApiKey` | Raw OpenAI API key (`OPENAI_API_KEY`), billed per-token. |
| `Chatgpt` | OAuth tokens obtained from a ChatGPT account via browser or device login. |
| `AgentIdentity` | Machine-to-machine identity for automated or enterprise environments. |
| `PersonalAccessToken` | Long-lived personal access token. |
| `BedrockApiKey` | AWS Bedrock API keys authentication mode. |
| `BedrockAccessKeys` | AWS Access Key ID and Secret Access Key authentication. |

The `CodexAuth` enum holds active credential instances:

```rust
pub enum CodexAuth {
    ApiKey(ApiKeyAuth),
    Chatgpt(ChatgptAuth),
    ChatgptAuthTokens(ChatgptAuthTokens),
    Headers(AuthHeaders),
    AgentIdentity(AgentIdentityAuth),
    PersonalAccessToken(PersonalAccessTokenAuth),
    BedrockApiKey(BedrockApiKeyAuth),
    BedrockAccessKeys(BedrockAccessKeysAuth),
}
```

**Diagram: Auth Mode Resolution to Code Entities**

```mermaid
flowchart LR
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        UserLogin["User Authentication Request"]
        SessionTokens["Session Token State"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space (codex-login)"]
        AuthManager["AuthManager"]
        CodexAuth["CodexAuth"]
        ApiKeyAuth["ApiKeyAuth"]
        ChatgptAuth["ChatgptAuth"]
        AuthDotJson["AuthDotJson"]
    end

    UserLogin -- "invokes" --> AuthManager
    AuthManager -- "resolves" --> CodexAuth
    CodexAuth --> ApiKeyAuth
    CodexAuth --> ChatgptAuth
    ChatgptAuth -- "persisted as" --> AuthDotJson
    SessionTokens -- "bound to" --> CodexAuth
```

Sources: `[codex-rs/protocol/src/auth.rs:41-50]()`, `[codex-rs/login/src/auth/manager.rs:109-121]()`

---

## 2. Credential Storage and Token Lifecycle

Credentials are serialized into `AuthDotJson` and stored according to the configured `AuthCredentialsStoreMode`.

### Token Structures

- **`TokenData`**: Contains the OAuth access token, refresh token, account identifier, and parsed JWT claim info (`IdTokenInfo`).
- **`AuthCredentialsStoreMode`**:
  - `File`: Serializes credentials to `auth.json` inside `CODEX_HOME`.
  - `Ephemeral`: Keeps credentials in memory only.
  - `Keyring`: Persists credentials securely using OS keyring backends via `codex-keyring-store`.

Sources: `[codex-rs/login/src/token_data.rs:10-35]()`, `[codex-rs/login/src/auth/storage.rs:30-61]()`, `[codex-rs/login/src/lib.rs:21-23]()`

---

## 3. Interactive Browser Login and PKCE Server

Interactive sign-in runs a short-lived local loopback server (`LoginServer`) configured via `ServerOptions`. It generates PKCE challenges, opens the user's browser to the identity provider, intercepts the OAuth callback code, and exchanges it for tokens.

```mermaid
sequenceDiagram
    participant User as "User"
    participant LoginServer as "LoginServer"
    participant OAuthClient as "OAuthClient"
    participant AuthStorage as "AuthStorageBackend"

    User->>LoginServer: "Run codex login"
    LoginServer->>LoginServer: "generate_pkce() and generate_state()"
    LoginServer->>User: "Open browser to auth URL"
    User->>LoginServer: "GET /auth/callback?code=...&state=..."
    LoginServer->>OAuthClient: "Exchange authorization code for tokens"
    OAuthClient-->>LoginServer: "Return TokenData"
    LoginServer->>AuthStorage: "save_auth() to auth.json"
    LoginServer->>User: "Render LoginSuccessPage"
```

### Implementation Details
- Binds by default to port `1455`, falling back to `1457` if occupied.
- Manages cancellation via `ShutdownHandle` and `tokio::sync::Notify`.

Sources: `[codex-rs/login/src/server.rs:88-189]`, `[codex-rs/cli/src/login.rs:145-173]()`

---

## 4. Device Code Authentication

For headless environments without browser access, device-code authentication polls the identity provider until authorization completes.

- **`request_device_code()`**: Initiates the grant request against the authorization endpoint.
- **`complete_device_code_login()`**: Polls the token endpoint using the assigned device code until tokens are issued or timeout occurs.

Sources: `[codex-rs/login/src/device_code_auth.rs:1-50]()`, `[codex-rs/login/src/lib.rs:25-28]()`

---

## 5. App Server Account Management API

The JSON-RPC app server exposes account management capabilities through `AccountRequestProcessor`.

| JSON-RPC Method | Description | Handler Function |
|---|---|---|
| `account/login` | Triggers browser or device-code login flows. | `login_account()` `[codex-rs/app-server/src/request_processors/account_processor.rs:176-182]()` |
| `account/logout` | Revokes tokens and deletes stored credentials. | `logout_account()` `[codex-rs/app-server/src/request_processors/account_processor.rs:184-189]()` |
| `account/get` | Retrieves current account metadata and plan type. | `get_account()` `[codex-rs/app-server/src/request_processors/account_processor.rs:195-200]()` |
| `account/authStatus` | Returns active authentication mode and status. | `get_auth_status()` `[codex-rs/app-server/src/request_processors/account_processor.rs:202-210]()` |

**Diagram: App Server Request Routing to Account Handlers**

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        LoginAction["Execute Login Endpoint"]
        LogoutAction["Execute Logout Endpoint"]
        StatusQuery["Query Auth Status"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space (app-server)"]
        Processor["AccountRequestProcessor"]
        AuthMgr["AuthManager"]
        ActiveLogin["ActiveLogin"]
        Storage["AuthStorageBackend"]
    end

    LoginAction -- "calls" --> Processor
    LogoutAction -- "calls" --> Processor
    StatusQuery -- "calls" --> Processor
    Processor -- "spawns" --> ActiveLogin
    Processor -- "queries" --> AuthMgr
    AuthMgr -- "reads/writes" --> Storage
```

Sources: `[codex-rs/app-server/src/request_processors/account_processor.rs:109-194]()`, `[codex-rs/app-server/tests/suite/v2/account.rs:20-45]()`

---

## 6. CLI Entry Points and Logging

The CLI wraps `codex-login` primitives into user-facing commands while establishing durable local log outputs (`codex-login.log`).

- `codex login`: Invokes `login_with_chatgpt()` or `run_device_code_login()`.
- `codex login --with-api-key`: Reads API keys from stdin via `login_with_api_key()`.
- `codex logout`: Revokes and removes tokens using `logout_with_revoke()`.

Sources: `[codex-rs/cli/src/login.rs:127-173]()`, `[codex-rs/cli/tests/login.rs:96-144]()`

---

