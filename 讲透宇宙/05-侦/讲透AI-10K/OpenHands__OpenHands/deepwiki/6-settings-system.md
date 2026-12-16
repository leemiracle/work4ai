<!-- source: DeepWiki mcp.deepwiki.com · repo OpenHands/OpenHands · page 6 Settings System · fetched 2026-11-19 -->

# Settings System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/components/manifest/manifest-setup-dialog.test.tsx](__tests__/components/manifest/manifest-setup-dialog.test.tsx)
- [__tests__/manifests/manifest-validation.test.ts](__tests__/manifests/manifest-validation.test.ts)
- [__tests__/utils/automation-catalog.test.ts](__tests__/utils/automation-catalog.test.ts)
- [__tests__/utils/recommended-automation-rail.test.ts](__tests__/utils/recommended-automation-rail.test.ts)
- [src/api/cloud/settings-service.api.ts](src/api/cloud/settings-service.api.ts)
- [src/components/features/automations/recommended-automations-launcher.tsx](src/components/features/automations/recommended-automations-launcher.tsx)
- [src/components/features/automations/recommended-automations-rail.tsx](src/components/features/automations/recommended-automations-rail.tsx)
- [src/components/features/automations/unlikely-integration-notice-modal.tsx](src/components/features/automations/unlikely-integration-notice-modal.tsx)
- [src/hooks/query/use-native-git-integrations.ts](src/hooks/query/use-native-git-integrations.ts)

</details>



The Settings System manages the configuration of the OpenHands environment, ranging from user-facing application preferences and LLM profiles to technical agent-server parameters and Model Context Protocol (MCP) servers. It provides a unified interface for both local and cloud backends, ensuring that sensitive credentials (secrets) are handled securely through encryption and redaction.

For details, see the child pages linked below.

---

## 6.1 Settings Architecture

The system is centered around the `SettingsService`, which orchestrates data retrieval and persistence [src/api/settings-service/settings-service.api.ts:4-16](). It handles the complexity of merging incremental updates (PATCH) and manages caching mechanisms to distinguish between UI-safe (redacted) data and conversation-ready (encrypted) data [src/api/settings-service/settings-service.api.ts:187-203]().

*   **Normalization:** The frontend treats settings as a flat structure, while the backend may store them in nested blocks like `agent_settings`, `conversation_settings`, and `misc_settings` [src/api/settings-service/settings-service.api.ts:66-76]().
*   **App Preferences:** A subset of settings designated as app preferences (e.g., `language`, `git_user_name`, `disabled_skills`) are routed specifically into configuration containers [src/api/settings-service/settings-service.api.ts:33-49]().

**Entity Mapping: Settings Data Flow**

```mermaid
graph LR
    subgraph "Frontend UI Space"
        UI["SettingsLayout src/routes/settings.tsx"]
        Hook["useSettings src/hooks/query/use-settings.ts"]
    end

    subgraph "Code Entity Space"
        SS["SettingsService src/api/settings-service/settings-service.api.ts"]
        Patch["SettingsUpdateRequest"]
    end

    subgraph "Backend Space"
        AS["Agent Server /api/settings"]
    end

    UI --> Hook
    Hook --> SS
    SS -- "PATCH" --> Patch
    Patch --> AS
```
Sources: [src/api/settings-service/settings-service.api.ts:33-97](), [src/routes/settings.tsx:33-53]()

For details, see [Settings Architecture](#6.1).

---

## 6.2 LLM Profiles and Model Management

LLM Profiles are named configurations that bundle a specific model, API key, and base URL. This allows users to quickly switch between different model providers or configurations without re-entering credentials.

*   **Profiles Service:** Manages CRUD operations for profiles, saving configurations, and handling profile switching [src/api/settings-service/settings-service.api.ts:3-16]().
*   **Onboarding Defaults:** The system enforces default model selections during initial setup to ensure a functional baseline [src/services/settings.ts:6-6]().

Sources: [src/api/settings-service/settings-service.api.ts:3-16](), [src/services/settings.ts:6-57]()

For details, see [LLM Profiles and Model Management](#6.2).

---

## 6.3 Agent Profiles and Settings

Agent Profiles define the personality and capability set of the AI, including the `agent_kind` (OpenHands vs. ACP), tool configurations, and sub-agent delegation.

*   **Agent Server Schema:** The UI for agent settings is driven by a schema returned by the server (`agent_settings_schema`), allowing for dynamic form generation for configuration options [src/mocks/settings-handlers.ts:67-92]().
*   **Agent Kind:** Supports both `openhands` (default) and `acp` (external protocol) agent types, determining which configuration blocks are active [src/types/settings.ts:113]().

Sources: [src/services/settings.ts:35-52](), [src/types/settings.ts:111-112](), [src/mocks/settings-handlers.ts:67-92]()

For details, see [Agent Profiles and Settings](#6.3).

---

## 6.4 MCP Server Management

The Model Context Protocol (MCP) allows OpenHands to connect to external tools and data sources. The settings system manages the installation and configuration of these servers through a dedicated management interface and API.

*   **Configuration:** MCP settings are stored within configuration blocks under `mcp_config` and managed via dedicated routes [src/routes/mcp.tsx:42-58]().
*   **Normalization:** The system uses utilities to parse and flatten MCP configurations, ensuring stable identities for servers across transport types [src/routes/mcp.tsx:55-58]().

Sources: [src/routes/mcp.tsx:42-95](), [src/api/settings-service/settings-service.api.ts:1-13]()

For details, see [MCP Server Management](#6.4).

---

## 6.5 Secrets Management

Secrets are sensitive strings (API keys, tokens) that require special handling. The system uses a dedicated service to ensure these values are encrypted when sent to the backend and never displayed in plaintext in the UI.

*   **Expose Secrets Mode:** Controls whether the backend returns redacted placeholders, cipher-encrypted values for round-tripping, or plaintext [src/api/settings-service/settings-service.api.ts:131-135]().
*   **Encrypted Payloads:** When starting a conversation, the system retrieves settings with encrypted secrets, allowing the frontend to securely pass credentials to the agent-server [src/api/settings-service/settings-service.api.ts:140-148]().

**Entity Mapping: Secret Resolution Lifecycle**

```mermaid
sequenceDiagram
    participant UI as SecretForm UI
    participant SS as SettingsService src/api/settings-service/settings-service.api.ts
    participant AS as Agent Server /api/settings
    participant Enc as Encryption Layer

    UI->>SS: saveSettings
    SS->>AS: PATCH /api/settings (Plaintext)
    Note over AS: Backend encrypts & stores
    
    SS->>AS: GET /api/settings
    AS->>Enc: Fetch Ciphertext
    Enc-->>SS: "Encrypted Token"
    SS->>UI: Provide Redacted Display Value
```
Sources: [src/api/settings-service/settings-service.api.ts:131-148](), [src/api/settings-service/settings-service.api.ts:100-117]()

For details, see [Secrets Management](#6.5).

---

## 6.6 Meta LLM Profiles and Routing

The Meta LLM Profile system enables advanced model routing and management per task, allowing users to configure multi-model setups where different tasks leverage distinct specialized profiles.

*   **Configuration:** Relies on profile editors and views (`title_llm_profile`) to assign fallback or task-specific models [src/services/settings.ts:34-34]().
*   **Router Execution:** Controls router execution behaviors via flags like `run_router_at_conversation_start`, determining whether incoming prompts pass through the model router before execution [src/services/settings.ts:24-24]().

Sources: [src/services/settings.ts:24-34](), [src/types/settings.ts:146-146]()

For details, see [Meta LLM Profiles and Routing](#6.6).

---

