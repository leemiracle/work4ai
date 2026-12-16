<!-- source: DeepWiki mcp.deepwiki.com · repo openinterpreter/openinterpreter · extra page Onboarding, Auth Flow, and Model Selection · fetched 2026-11-13 -->

# Onboarding, Auth Flow, and Model Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/app-server-protocol/schema/json/v2/ModelListResponse.json](codex-rs/app-server-protocol/schema/json/v2/ModelListResponse.json)
- [codex-rs/app-server-protocol/schema/typescript/v2/Model.ts](codex-rs/app-server-protocol/schema/typescript/v2/Model.ts)
- [codex-rs/app-server/src/models.rs](codex-rs/app-server/src/models.rs)
- [codex-rs/app-server/tests/suite/v2/model_list.rs](codex-rs/app-server/tests/suite/v2/model_list.rs)
- [codex-rs/cli/src/login.rs](codex-rs/cli/src/login.rs)
- [codex-rs/login/BUILD.bazel](codex-rs/login/BUILD.bazel)
- [codex-rs/login/Cargo.toml](codex-rs/login/Cargo.toml)
- [codex-rs/login/src/assets/error.html](codex-rs/login/src/assets/error.html)
- [codex-rs/login/src/auth/auth_tests.rs](codex-rs/login/src/auth/auth_tests.rs)
- [codex-rs/login/src/auth/external_bearer.rs](codex-rs/login/src/auth/external_bearer.rs)
- [codex-rs/login/src/auth/manager.rs](codex-rs/login/src/auth/manager.rs)
- [codex-rs/login/src/auth/mod.rs](codex-rs/login/src/auth/mod.rs)
- [codex-rs/login/src/auth/revoke.rs](codex-rs/login/src/auth/revoke.rs)
- [codex-rs/login/src/device_code_auth.rs](codex-rs/login/src/device_code_auth.rs)
- [codex-rs/login/src/device_code_auth_tests.rs](codex-rs/login/src/device_code_auth_tests.rs)
- [codex-rs/login/src/lib.rs](codex-rs/login/src/lib.rs)
- [codex-rs/login/src/server.rs](codex-rs/login/src/server.rs)
- [codex-rs/login/tests/suite/auth_refresh.rs](codex-rs/login/tests/suite/auth_refresh.rs)
- [codex-rs/login/tests/suite/device_code_login.rs](codex-rs/login/tests/suite/device_code_login.rs)
- [codex-rs/login/tests/suite/login_server_e2e.rs](codex-rs/login/tests/suite/login_server_e2e.rs)
- [codex-rs/login/tests/suite/logout.rs](codex-rs/login/tests/suite/logout.rs)
- [codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__model_selection_popup.snap](codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__model_selection_popup.snap)
- [codex-rs/tui/src/config_update.rs](codex-rs/tui/src/config_update.rs)
- [codex-rs/tui/src/onboarding/auth.rs](codex-rs/tui/src/onboarding/auth.rs)
- [codex-rs/tui/src/onboarding/auth/headless_chatgpt_login.rs](codex-rs/tui/src/onboarding/auth/headless_chatgpt_login.rs)
- [codex-rs/tui/src/onboarding/mod.rs](codex-rs/tui/src/onboarding/mod.rs)
- [codex-rs/tui/src/onboarding/onboarding_screen.rs](codex-rs/tui/src/onboarding/onboarding_screen.rs)
- [codex-rs/tui/src/onboarding/trust_directory.rs](codex-rs/tui/src/onboarding/trust_directory.rs)
- [codex-rs/tui/src/onboarding/welcome.rs](codex-rs/tui/src/onboarding/welcome.rs)
- [codex-rs/tui/src/oss_selection.rs](codex-rs/tui/src/oss_selection.rs)

</details>



The onboarding and authentication subsystem manages the initial user experience when launching the Open Interpreter TUI. It handles directory trust verification, multi-modal authentication (OAuth, API keys, and device codes), and the selection of model providers and specific LLM harnesses.

## Onboarding Orchestration

The onboarding flow is managed by the `OnboardingScreen` struct, which coordinates a sequence of steps defined in the `Step` enum [codex-rs/tui/src/onboarding/onboarding_screen.rs:54-58]().

### Workflow Steps
1.  **Welcome**: Displays branding and initial greeting using `WelcomeWidget` [codex-rs/tui/src/onboarding/welcome.rs:22-30]().
2.  **Trust Directory**: Prompts the user to trust the current working directory or Git root to allow execution of local hooks and policies [codex-rs/tui/src/onboarding/trust_directory.rs:26-35]().
3.  **Auth/Provider Selection**: Handles the complex logic of signing into services or selecting local/remote model providers [codex-rs/tui/src/onboarding/auth.rs:81-91]().

### Code Entity Mapping: Onboarding Sequence

| Logical Step | Code Entity (Struct/Enum) | File Path |
| :--- | :--- | :--- |
| **Orchestrator** | `OnboardingScreen` | [codex-rs/tui/src/onboarding/onboarding_screen.rs:76-81]() |
| **Welcome View** | `WelcomeWidget` | [codex-rs/tui/src/onboarding/welcome.rs:22-30]() |
| **Trust Check** | `TrustDirectoryWidget` | [codex-rs/tui/src/onboarding/trust_directory.rs:26-35]() |
| **Auth View** | `AuthModeWidget` | [codex-rs/tui/src/onboarding/auth.rs:204-222]() |

Sources: [codex-rs/tui/src/onboarding/onboarding_screen.rs:54-81](), [codex-rs/tui/src/onboarding/trust_directory.rs:26-35](), [codex-rs/tui/src/onboarding/auth.rs:81-91](), [codex-rs/tui/src/onboarding/welcome.rs:22-30]()

## Authentication Flows

Open Interpreter supports multiple `AuthMode` types, primarily managed by the `AuthManager` in the `codex-login` crate [codex-rs/login/src/auth/manager.rs:50-55]().

### 1. Browser-based OAuth (ChatGPT)
The TUI initiates a local callback server via `run_login_server` [codex-rs/login/src/server.rs:150-161]().
-   **Local Server**: A `tiny_http` server binds to port 1455 (default) to catch the OAuth redirect [codex-rs/login/src/server.rs:55-152]().
-   **PKCE**: Proof Key for Code Exchange is used to secure the flow [codex-rs/login/src/server.rs:152-154]().
-   **Token Persistence**: Successfully acquired tokens are stored in `auth.json` via `AuthStorageBackend` [codex-rs/login/src/auth/manager.rs:50-55]().

### 2. API Key Login
Users can provide keys (e.g., `OPENAI_API_KEY`) which are validated and persisted. The `login_with_api_key` function handles writing these to the local config while clearing any existing session tokens [codex-rs/login/src/auth/auth_tests.rs:86-99]().

### 3. Device Code Flow
For headless environments, `run_device_code_login` generates a user code and polls the authorization endpoint until the user approves the request in a browser on another device [codex-rs/login/src/lib.rs:17](). The `request_device_code` function initiates this process, and `complete_device_code_login` handles the polling and token exchange [codex-rs/login/src/device_code_auth.rs:164-177]().

### Auth Entity Relationship Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserLogin["User Login Intent"]
        Provider["Model Provider (OpenAI, etc)"]
    end

    subgraph "Code Entity Space"
        AuthManager["AuthManager (codex-rs/login/src/auth/manager.rs)"]
        CodexAuth["enum CodexAuth (codex-rs/login/src/auth/manager.rs)"]
        LoginServer["LoginServer (codex-rs/login/src/server.rs)"]
        AuthDotJson["AuthDotJson (codex-rs/login/src/auth/storage.rs)"]
        DeviceCodeAuth["DeviceCodeAuth (codex-rs/login/src/device_code_auth.rs)"]
        
        UserLogin --> AuthManager
        AuthManager --> LoginServer
        LoginServer -->|Callback| AuthDotJson
        AuthManager --> CodexAuth
        CodexAuth -->|Variant| ApiKeyAuth["ApiKeyAuth (codex-rs/login/src/auth/manager.rs)"]
        CodexAuth -->|Variant| ChatgptAuth["ChatgptAuth (codex-rs/login/src/auth/manager.rs)"]
        AuthManager --> DeviceCodeAuth
    end
```

Sources: [codex-rs/login/src/auth/manager.rs:50-75](), [codex-rs/login/src/server.rs:150-161](), [codex-rs/login/src/auth/auth_tests.rs:86-99](), [codex-rs/login/src/lib.rs:17](), [codex-rs/login/src/device_code_auth.rs:164-177]()

## Model and Provider Selection

Once authenticated, the TUI presents a provider selection interface. This logic is encapsulated in `SignInState` [codex-rs/tui/src/onboarding/auth.rs:81-91]().

### Provider Picker
The `AuthModeWidget` manages the `SignInState`, which includes `PickMode` for selecting a provider [codex-rs/tui/src/onboarding/auth.rs:83](). The UI uses `ModelProviderInfo` to display status and required credentials. The available providers are listed in the `codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__model_selection_popup.snap` snapshot, showing options like OpenAI, Anthropic, OpenRouter, Groq, GitHub Models, OpenCode Zen, OpenCode Go, and GitHub Copilot [codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__model_selection_popup.snap:9-17]().

### Model Resolution
The TUI communicates with the `app-server` using the `ModelList` JSON-RPC method to retrieve available models for a selected provider [codex-rs/app-server/tests/suite/v2/model_list.rs:109-115]().

-   **Harness Selection**: Certain providers support different "harnesses" (e.g., `claude-code`, `kimi-cli`) which dictate how the agent interacts with the model. This is reflected in the `Model` struct's `supported_reasoning_efforts` and `service_tiers` fields [codex-rs/app-server/tests/suite/v2/model_list.rs:49-74]().
-   **Manual Entry**: If a model is not in the cached list, the `ApiKeyEntry` state allows users to type a custom model string [codex-rs/tui/src/onboarding/auth.rs:90]().

### Selection Data Flow

```mermaid
graph LR
    subgraph "TUI Components"
        AMW["AuthModeWidget (codex-rs/tui/src/onboarding/auth.rs)"]
        SignInState["SignInState (codex-rs/tui/src/onboarding/auth.rs)"]
    end

    subgraph "App Server (codex-rs/app-server)"
        ModelsManager["ModelsManager (codex-rs/app-server/src/models.rs)"]
        ModelPreset["ModelPreset (codex-rs/app-server/tests/suite/v2/model_list.rs)"]
    end

    AMW -->|Manages| SignInState
    SignInState -->|Request ModelList (JSON-RPC)| ModelsManager
    ModelsManager -->|Filter by Auth & Provider| ModelPreset
    ModelPreset -->|Return Model[]| SignInState
    SignInState -->|Update Config| Config["config.toml"]
```

Sources: [codex-rs/tui/src/onboarding/auth.rs:81-91](), [codex-rs/app-server/tests/suite/v2/model_list.rs:49-74](), [codex-rs/app-server/tests/suite/v2/model_list.rs:109-115](), [codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__model_selection_popup.snap:9-17]()

## Directory Trust Mechanism

The `TrustDirectoryWidget` implements a security gate to prevent accidental execution of malicious local code.
-   **Target Resolution**: It uses `resolve_root_git_project_for_trust` to find the highest level directory relevant to the current session [codex-rs/tui/src/onboarding/onboarding_screen.rs:149-152]().
-   **Persistence**: Trust levels are saved using `write_trusted_project`, which modifies the global configuration to whitelist specific paths [codex-rs/tui/src/config_update.rs:10-11]().

Sources: [codex-rs/tui/src/onboarding/trust_directory.rs:26-41](), [codex-rs/tui/src/onboarding/onboarding_screen.rs:149-152](), [codex-rs/tui/src/config_update.rs:10-11]()

---

