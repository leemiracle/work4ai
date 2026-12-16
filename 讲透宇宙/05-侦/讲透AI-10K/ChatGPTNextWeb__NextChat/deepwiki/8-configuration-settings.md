<!-- source: DeepWiki mcp.deepwiki.com · repo ChatGPTNextWeb/NextChat · page 8 Configuration & Settings · fetched 2026-11-19 -->

# Configuration & Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/config/route.ts](app/api/config/route.ts)
- [app/components/model-config.tsx](app/components/model-config.tsx)
- [app/components/settings.tsx](app/components/settings.tsx)
- [app/locales/cn.ts](app/locales/cn.ts)
- [app/locales/en.ts](app/locales/en.ts)
- [app/store/chat.ts](app/store/chat.ts)
- [app/store/config.ts](app/store/config.ts)
- [app/utils/hooks.ts](app/utils/hooks.ts)

</details>



This document describes NextChat's comprehensive configuration system and settings interface. It covers the multi-layer configuration architecture, model management and filtering, and the settings UI that allows users to configure API keys, model parameters, synchronization, and other application behaviors.

For information about environment variable setup during deployment, see [Installation & Deployment](#2.1). For details on internationalization and localized strings used in settings, see [Internationalization & Localization](#7).

---

## 8.1 Configuration System Overview

NextChat implements a three-tier configuration architecture that separates server-side secrets, client-safe configuration, and user preferences.

### Configuration Architecture

The configuration system operates across multiple layers to ensure security while providing flexibility:

```mermaid
graph TB
    subgraph "Server Environment"
        EnvVars["Environment Variables<br/>OPENAI_API_KEY, CODE, etc."]
        ServerConfig["getServerSideConfig()<br/>app/config/server.ts"]
        DangerConfig["DANGER_CONFIG<br/>Safe subset for client"]
    end
    
    subgraph "API Layer"
        ConfigRoute["/api/config Endpoint<br/>app/api/config/route.ts"]
        AuthMiddleware["auth() Middleware<br/>app/api/auth.ts"]
    end
    
    subgraph "Client Stores"
        AccessStore["useAccessStore<br/>app/store/access.ts<br/>localStorage persistence"]
        AppConfig["useAppConfig<br/>app/store/config.ts<br/>localStorage persistence"]
        FetchState["fetch() method<br/>Merges server + user config"]
    end
    
    subgraph "UI Components"
        SettingsUI["Settings Component<br/>app/components/settings.tsx"]
        ModelConfig["ModelConfigList<br/>app/components/model-config.tsx"]
    end
    
    EnvVars --> ServerConfig
    ServerConfig --> DangerConfig
    ServerConfig --> AuthMiddleware
    DangerConfig --> ConfigRoute
    ConfigRoute --> FetchState
    FetchState --> AccessStore
    AccessStore --> SettingsUI
    AppConfig --> SettingsUI
    SettingsUI --> ModelConfig
    
    AuthMiddleware -.injects server API keys.-> APIRoutes["API Routes<br/>/api/[provider]/[...path]"]
```

**Sources**: [app/config/server.ts:132-278](), [app/api/config/route.ts:1-32](), [app/store/access.ts:156-303]()

### Server-Side Configuration

The `getServerSideConfig()` function processes all environment variables and returns a configuration object used by API routes.

**Key Environment Variables**:

| Variable | Purpose | Example |
|----------|---------|---------|
| `CODE` | Access password(s), comma-separated | `code1,code2,code3` |
| `OPENAI_API_KEY` | OpenAI API key(s), comma-separated | `sk-xxx,sk-yyy` |
| `CUSTOM_MODELS` | Model filtering rules | `+llama,-gpt-3.5-turbo` |
| `DEFAULT_MODEL` | Default model for new chats | `gpt-4o` |
| `HIDE_USER_API_KEY` | Disable user API key input | `1` |
| `DISABLE_GPT4` | Block GPT-4 models | `1` |
| `VISION_MODELS` | Additional vision-capable models | `my-vision-model` |

The function performs special processing:
- **API key rotation**: Randomly selects from comma-separated keys.
- **Access code hashing**: Converts `CODE` to MD5 hashes.
- **GPT-4 filtering**: Automatically adds `-gpt-4*` to `CUSTOM_MODELS` if `DISABLE_GPT4=1`.

**Sources**: [app/config/server.ts:132-278]()

### DANGER_CONFIG Exposure

The `/api/config` endpoint exposes a filtered subset of server configuration to clients via the `DANGER_CONFIG` object:

```typescript
// app/api/config/route.ts:9-18
const DANGER_CONFIG = {
  needCode: serverConfig.needCode,
  hideUserApiKey: serverConfig.hideUserApiKey,
  disableGPT4: serverConfig.disableGPT4,
  hideBalanceQuery: serverConfig.hideBalanceQuery,
  disableFastLink: serverConfig.disableFastLink,
  customModels: serverConfig.customModels,
  defaultModel: serverConfig.defaultModel,
  visionModels: serverConfig.visionModels,
};
```

This configuration **excludes** sensitive data like API keys and passwords, exposing only feature flags and model configurations.

**Sources**: [app/api/config/route.ts:9-18]()

### Client-Side Configuration Merging

The `useAccessStore` fetches server configuration and merges it with user-provided settings. The `fetch()` method runs once on application initialization [app/store/access.ts:252-283](). If a `defaultModel` is provided by the server, it updates `DEFAULT_CONFIG.modelConfig.model` to set the default model for new chat sessions [app/store/access.ts:264-269]().

For deep technical details on the configuration flow, see [Configuration System Overview](#8.1).

**Sources**: [app/store/access.ts:252-283](), [app/store/config.ts:41-84]()

---

## 8.2 Model Management

NextChat maintains a centralized model registry that can be customized through server configuration and filtered dynamically.

### DEFAULT_MODELS Structure

The `DEFAULT_MODELS` constant in `app/constant.ts` defines all built-in models across providers. Each model entry contains a `name`, `available` flag, and `provider` metadata [app/constant.ts:20-30]().

### CUSTOM_MODELS Syntax

The `CUSTOM_MODELS` environment variable uses a special syntax to modify the model list using operators like `+` (add), `-` (remove), and `=` (rename).

**Example**: 
```bash
CUSTOM_MODELS="-all,+gpt-4o,gpt-4o-mini=GPT-4o Mini"
```
This disables all models, enables only `gpt-4o`, and renames `gpt-4o-mini` for display.

### Model Filtering Pipeline

The `useAllModels` hook calculates the final list of models by combining `configStore.models`, `configStore.customModels`, and `accessStore.customModels` using the `collectModelsWithDefaultModel` utility [app/utils/hooks.ts:5-22]().

```mermaid
graph LR
    subgraph "Inputs"
        D["DEFAULT_MODELS"]
        SCM["Server CUSTOM_MODELS"]
        UCM["User customModels"]
    end
    
    subgraph "Logic"
        C["collectModelsWithDefaultModel()"]
        V["VISION_MODEL_REGEXES"]
    end
    
    subgraph "Output"
        Final["Final Model List"]
    end
    
    D --> C
    SCM --> C
    UCM --> C
    C --> V
    V --> Final
```

For more details on model syntax and filtering logic, see [Model Management](#8.2).

**Sources**: [app/utils/hooks.ts:5-22](), [app/store/chat.ts:37](), [app/constant.ts:20-30]()

---

## 8.3 Settings UI

The Settings component provides a comprehensive interface for configuring all aspects of NextChat.

### Settings Sections

The UI is organized into several functional sections within `app/components/settings.tsx`:

| Section | Key Settings | Code Entity |
|---------|-------------|-------------|
| **Access Control** | API keys, access code, provider selector | `useAccessStore` |
| **Model Config** | Temperature, Top P, Max Tokens | `ModelConfigList` |
| **TTS** | Engine, Voice, Speed | `TTSConfigList` |
| **Realtime** | Realtime enable, provider, voice | `RealtimeConfigList` |
| **Sync** | WebDAV/UpStash config | `useSyncStore` |
| **Danger Zone** | Reset settings, clear data | `useAppConfig.reset()` |

### Persistence and State

Settings are managed via Zustand stores and persisted to `localStorage` or `IndexedDB` [app/store/config.ts:164-198](). The `useAppConfig` store holds the majority of UI and model parameters [app/store/config.ts:41-107]().

```mermaid
graph TB
    subgraph "UI Entities"
        S["Settings Component<br/>app/components/settings.tsx"]
        MCL["ModelConfigList<br/>app/components/model-config.tsx"]
        TCL["TTSConfigList<br/>app/components/tts-config.tsx"]
    end
    
    subgraph "State Entities"
        UAC["useAppConfig<br/>app/store/config.ts"]
        UAS["useAccessStore<br/>app/store/access.ts"]
        USS["useSyncStore<br/>app/store/sync.ts"]
    end
    
    S --> MCL
    S --> TCL
    MCL --> UAC
    TCL --> UAC
    S --> UAS
    S --> USS
```

For details on the UI structure and specific settings fields, see [Settings UI](#8.3).

**Sources**: [app/components/settings.tsx:584-1299](), [app/components/model-config.tsx:12-51](), [app/store/config.ts:164-198]()

---

