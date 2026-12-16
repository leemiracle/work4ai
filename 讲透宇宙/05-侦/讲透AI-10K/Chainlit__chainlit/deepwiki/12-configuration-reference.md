<!-- source: DeepWiki mcp.deepwiki.com · repo Chainlit/chainlit · page 12 Configuration Reference · fetched 2026-11-19 -->

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/types.py](backend/chainlit/types.py)
- [frontend/src/components/ButtonLink.tsx](frontend/src/components/ButtonLink.tsx)
- [frontend/src/components/header/index.tsx](frontend/src/components/header/index.tsx)
- [frontend/src/pages/Page.tsx](frontend/src/pages/Page.tsx)
- [libs/react-client/src/types/config.ts](libs/react-client/src/types/config.ts)

</details>



This document provides a comprehensive reference for all configuration options in Chainlit, including the structure and semantics of the `config.toml` file, the `ChainlitConfig` object, configuration overrides, and relevant environment variables. It is intended for developers and operators who need to understand, customize, or troubleshoot the configuration system of Chainlit.

- For details on the configuration system's architecture and dynamic loading, see [Backend Architecture](#2.1) and [Configuration System](#3.2).
- For UI-specific customization, see [UI Configuration](#12.3).
- For environment variable details, see [Environment Variables](#12.4).
- For project-level settings, see [Project Settings](#12.1).
- For feature toggles, see [Feature Flags](#12.2).

---

## Purpose and Scope

This page covers:
- The structure and fields of `config.toml` [backend/chainlit/config.py:68-221]()
- The `ChainlitConfig` object and its subcomponents [backend/chainlit/config.py:436-444]()
- How configuration is loaded, reloaded, and overridden [backend/chainlit/config.py:611-660]()
- The mapping between configuration options and their effects in the system [backend/chainlit/server.py:797-860]()
- Supported environment variables and their precedence [backend/chainlit/__init__.py:7-8]()

It does **not** cover:
- The implementation of the configuration loader itself (see [Configuration System](#3.2))
- The runtime behavior of the backend or frontend (see [Frontend Architecture](#2.2))

---

## Configuration System Overview

Chainlit uses a layered configuration system, with the following main components:

- `config.toml`: The primary static configuration file, located in `.chainlit/config.toml` in the project root [backend/chainlit/config.py:65]().
- `ChainlitConfig`: The in-memory representation of the configuration, loaded at startup and hot-reloaded on file changes [backend/chainlit/config.py:436]().
- Environment variables: Used for secrets, runtime overrides, and integration credentials [backend/chainlit/__init__.py:7-8]().
- Dynamic overrides: Applied per chat profile or at runtime [backend/chainlit/config.py:489-505]().

### Diagram: Configuration Flow in Chainlit

```mermaid
flowchart TD
    subgraph "File System"
        A[".chainlit/config.toml"]
        B[".chainlit/translations/*.json"]
    end
    subgraph "Python Backend"
        C["chainlit.config.load_config()"]
        D["ChainlitConfig"]
        E["reload_config()"]
        F["config: ChainlitConfig"]
        G["CodeSettings"]
    end
    subgraph "Environment"
        H["Environment Variables"]
    end
    subgraph "Frontend"
        I["/project/settings API"]
        J["UI Customization"]
    end

    A --> C
    B --> C
    H --> C
    C --> D
    D --> F
    E --> D
    F --> G
    F --> I
    I --> J
```

**Sources:**  
- [backend/chainlit/config.py:55-660]()
- [backend/chainlit/server.py:797-860]()

---

## 1. `config.toml` Structure

The `config.toml` file is the main configuration file for a Chainlit project. It is located at `.chainlit/config.toml` in the project root. If it does not exist, it is generated with default values via `DEFAULT_CONFIG_STR` [backend/chainlit/config.py:69-221]().

### Main Sections

| Section         | Purpose                                                      |
|-----------------|-------------------------------------------------------------|
| `[project]`     | Project-level settings (env vars, session, cache, etc.)     |
| `[features]`    | Feature flags and sub-features (audio, MCP, uploads, etc.)  |
| `[UI]`          | UI customization (theme, layout, branding, etc.)            |
| `[meta]`        | Metadata (auto-generated, do not edit)                      |

**Sources:**  
- [backend/chainlit/config.py:68-221]()

---

## 2. `ChainlitConfig` Object and Subcomponents

The `ChainlitConfig` object is the in-memory representation of the configuration. It is composed of several sub-models, each corresponding to a section in `config.toml` [backend/chainlit/config.py:436-444]().

### Diagram: Mapping of `config.toml` Sections to Python Classes

```mermaid
classDiagram
    class ChainlitConfig {
        +str root
        +RunSettings run
        +FeaturesSettings features
        +UISettings ui
        +ProjectSettings project
        +CodeSettings code
    }
    class RunSettings
    class FeaturesSettings
    class UISettings
    class ProjectSettings
    class CodeSettings

    ChainlitConfig --> RunSettings : "run"
    ChainlitConfig --> FeaturesSettings : "features"
    ChainlitConfig --> UISettings : "ui"
    ChainlitConfig --> ProjectSettings : "project"
    ChainlitConfig --> CodeSettings : "code"
```

**Sources:**  
- [backend/chainlit/config.py:436-444]()

### Key Subcomponents

| Class Name           | Section in config.toml | Description                                      |
|----------------------|-----------------------|--------------------------------------------------|
| `ProjectSettings`    | `[project]`           | Project-level settings [backend/chainlit/config.py:407]() |
| `FeaturesSettings`   | `[features]`          | Feature flags and sub-features [backend/chainlit/config.py:254]() |
| `UISettings`         | `[UI]`                | UI customization [backend/chainlit/config.py:321]() |
| `CodeSettings`       | (not in TOML)         | Registered Python callbacks and hooks [backend/chainlit/config.py:229]() |

---

## 3. Configuration Loading and Reloading

- **Initial Load:** On startup, `load_config()` loads `config.toml` and translation files, merges with environment variables, and instantiates `ChainlitConfig` [backend/chainlit/config.py:634-660]().
- **Hot Reload:** When `config.toml` or relevant files change, `reload_config()` is called by the `lifespan` watcher in `server.py` to update the in-memory config without restarting the server [backend/chainlit/server.py:116-143]().
- **Overrides:** Dynamic overrides can be applied per chat profile using the `with_overrides()` method [backend/chainlit/config.py:489-505]().

---

## 4. Configuration Reference Tables

### 4.1 `[project]` Section

The `[project]` section in `config.toml` defines project-wide settings. For detailed information, see [Project Settings](#12.1).

| Key                  | Type      | Default      | Description                                                                 |
|----------------------|-----------|--------------|-----------------------------------------------------------------------------|
| `user_env`           | list      | `[]`         | List of env vars to request from user (e.g., API keys)                      |
| `session_timeout`    | int       | `3600`       | Session save duration (seconds) on disconnect                               |
| `user_session_timeout`| int      | `1296000`    | User session expiry (seconds)                                               |
| `cache`              | bool      | `false`      | Enable third-party caching (e.g., LangChain)                                |
| `persist_user_env`   | bool      | `false`      | Persist user env vars in DB                                                 |
| `mask_user_env`      | bool      | `false`      | Mask user env vars in UI                                                    |

**Sources:**  
- [backend/chainlit/config.py:68-91, 407-426]()

### 4.2 `[features]` Section

The `[features]` section controls various functionalities within Chainlit. For more details, refer to [Feature Flags](#12.2).

| Key                        | Type      | Default      | Description                                         |
|----------------------------|-----------|--------------|-----------------------------------------------------|
| `unsafe_allow_html`        | bool      | `false`      | Allow HTML in messages (security risk)              |
| `latex`                    | bool      | `false`      | Enable math rendering                               |
| `user_message_autoscroll`  | bool      | `true`       | Autoscroll new user messages                        |
| `edit_message`             | bool      | `true`       | Allow users to edit their own messages              |
| `allow_thread_sharing`     | bool      | `false`      | Enable thread sharing (requires callback)           |
| `user_message_markdown`    | bool      | `true`       | Enable markdown rendering for user messages [libs/react-client/src/types/config.ts:81]() |
| `favorites`                | bool      | `false`      | Enable favorite threads feature [libs/react-client/src/types/config.ts:83]() |

**Sources:**  
- [backend/chainlit/config.py:300-311]()
- [libs/react-client/src/types/config.ts:69-94]()

#### 4.2.1 `[features.spontaneous_file_upload]`

This sub-section configures spontaneous file uploads.

| Key            | Type                      | Default    | Description                                         |
|----------------|---------------------------|------------|-----------------------------------------------------|
| `enabled`      | bool                      | `true`     | Enable spontaneous file uploads                     |
| `accept`       | list or dict              | `["*/*"]`  | Accepted MIME types or file extensions              |
| `max_files`    | int                       | `20`       | Maximum number of files per upload                  |
| `max_size_mb`  | int                       | `500`      | Maximum file size in MB                             |

**Sources:**  
- [backend/chainlit/config.py:126-140, 262-267]()
- [libs/react-client/src/types/config.ts:70-74]()

#### 4.2.2 `[features.audio]`

This sub-section configures audio features.

| Key            | Type      | Default    | Description                                         |
|----------------|-----------|------------|-----------------------------------------------------|
| `enabled`      | bool      | `false`    | Enable audio features                               |
| `sample_rate`  | int       | `24000`    | Audio sample rate in Hz                             |

**Sources:**  
- [backend/chainlit/config.py:141-146, 269-272]()
- [libs/react-client/src/types/config.ts:23-26]()

#### 4.2.3 `[features.mcp]`

Controls Model Context Protocol (MCP) integration [backend/chainlit/config.py:147-163]().

| Key            | Type      | Default    | Description                                         |
|----------------|-----------|------------|-----------------------------------------------------|
| `enabled`      | bool      | `false`    | Enable MCP features                                 |
| `stdio.allowed_executables` | list | `["npx", "uvx"]` | Allowed executables for stdio servers |
| `servers`      | list      | `[]`       | List of named MCP servers [libs/react-client/src/types/config.ts:87-89]() |
| `user_servers.enabled` | bool | `false` | Allow users to provide MCP server connections [libs/react-client/src/types/config.ts:91-93]() |

**Sources:**  
- [backend/chainlit/config.py:274-297]()
- [libs/react-client/src/types/config.ts:86-93]()

### 4.3 `[ui]` Section

The `[ui]` section allows extensive customization of the Chainlit user interface. For a complete guide, see [UI Configuration](#12.3).

| Key                        | Type      | Default      | Description                                         |
|----------------------------|-----------|--------------|-----------------------------------------------------|
| `name`                     | string    | `"Chainlit"` | Application name displayed in the UI [libs/react-client/src/types/config.ts:40]() |
| `description`              | string    | `null`       | Application description [libs/react-client/src/types/config.ts:41]() |
| `default_theme`            | `"light"` or `"dark"` | `"dark"` | Default UI theme [libs/react-client/src/types/config.ts:42]() |
| `layout`                   | `"default"` or `"wide"` | `"default"` | UI layout style [libs/react-client/src/types/config.ts:43]() |
| `default_sidebar_state`    | `"open"`, `"closed"`, `"hidden"` | `"open"` | Initial state of the left sidebar [libs/react-client/src/types/config.ts:44]() |
| `chat_settings_location`   | `"message_composer"` or `"sidebar"` | `"message_composer"` | Location of chat settings [libs/react-client/src/types/config.ts:45]() |
| `default_chat_settings_open` | bool    | `false`      | Whether chat settings are open by default [libs/react-client/src/types/config.ts:46]() |
| `confirm_new_chat`         | bool      | `false`      | Prompt user to confirm new chat [libs/react-client/src/types/config.ts:47]() |
| `cot`                      | `"hidden"`, `"tool_call"`, `"full"` | `"hidden"` | Control display of Chain of Thought [libs/react-client/src/types/config.ts:48]() |
| `github`                   | string    | `null`       | Link to GitHub repository [libs/react-client/src/types/config.ts:49]() |
| `custom_css`               | string    | `null`       | Path to custom CSS file [libs/react-client/src/types/config.ts:50]() |
| `custom_js`                | string    | `null`       | Path to custom JS file [libs/react-client/src/types/config.ts:51]() |
| `custom_font`              | string    | `null`       | Custom font family [libs/react-client/src/types/config.ts:52]() |
| `alert_style`              | `"classic"` or `"modern"` | `"classic"` | Style of alerts [libs/react-client/src/types/config.ts:53]() |
| `login_page_image`         | string    | `null`       | URL for login page background image [libs/react-client/src/types/config.ts:54]() |
| `login_page_image_filter`  | string    | `null`       | CSS filter for login page image (light theme) [libs/react-client/src/types/config.ts:55]() |
| `login_page_image_dark_filter` | string | `null`      | CSS filter for login page image (dark theme) [libs/react-client/src/types/config.ts:56]() |
| `custom_meta_image_url`    | string    | `null`       | URL for custom meta image (social sharing) [libs/react-client/src/types/config.ts:57]() |
| `logo_file_url`            | string    | `null`       | URL for custom logo [libs/react-client/src/types/config.ts:58]() |
| `default_avatar_file_url`  | string    | `null`       | URL for default avatar [libs/react-client/src/types/config.ts:59]() |
| `avatar_size`              | number    | `null`       | Size of avatars in pixels [libs/react-client/src/types/config.ts:60]() |
| `header_links`             | list      | `[]`         | Custom links in the header [libs/react-client/src/types/config.ts:61-67]() |

**Sources:**  
- [backend/chainlit/config.py:92-125, 321-399]()
- [libs/react-client/src/types/config.ts:39-67]()
- [frontend/src/pages/Page.tsx:57-58]()
- [frontend/src/components/header/index.tsx:49-51]()
- [frontend/src/components/ButtonLink.tsx:13-19]()

---

## 5. Environment Variables

Chainlit supports a range of environment variables for runtime configuration. These are loaded using `load_dotenv` in `backend/chainlit/__init__.py:8`(). For a comprehensive list and usage, see [Environment Variables](#12.4).

| Variable Name                | Purpose                                              |
|------------------------------|-----------------------------------------------------|
| `CHAINLIT_APP_ROOT`          | Sets the project root directory [backend/chainlit/config.py:57]() |
| `CHAINLIT_ENV_FILE`          | Specifies which `.env` file to load [backend/chainlit/__init__.py:7]() |
| `CHAINLIT_ROOT_PATH`         | Sets the root path for submounting [backend/chainlit/server.py:98]() |
| `DISCORD_BOT_TOKEN`          | Discord bot token [backend/chainlit/server.py:153]() |
| `SLACK_BOT_TOKEN`            | Slack bot token [backend/chainlit/server.py:161]() |
| `DATABASE_URL`               | Database connection string (e.g., for SQLAlchemyDataLayer) |
| `CHAINLIT_AUTH_SECRET`       | Secret key for JWT authentication |
| `CHAINLIT_OAUTH_CLIENT_ID_<PROVIDER>` | OAuth client ID for a specific provider |
| `CHAINLIT_OAUTH_CLIENT_SECRET_<PROVIDER>` | OAuth client secret for a specific provider |
| `CHAINLIT_COOKIE_LIFETIME`   | Lifetime of authentication cookies in seconds |

**Sources:**  
- [backend/chainlit/config.py:57]()
- [backend/chainlit/server.py:98, 153, 161]()
- [backend/chainlit/__init__.py:7-8]()

---

## 6. Configuration Overrides

Dynamic configuration overrides are supported via `ChainlitConfigOverrides` [backend/chainlit/config.py:428](). These are primarily used in `ChatProfile` definitions to allow per-profile settings [libs/react-client/src/types/config.ts:14-21]().

### Diagram: Configuration Entity Space

```mermaid
flowchart LR
    subgraph "Code Entities"
        C["ChainlitConfig"]
        P["ProjectSettings"]
        F["FeaturesSettings"]
        U["UISettings"]
        O["ChainlitConfigOverrides"]
        CP["ChatProfile"]
    end
    subgraph "Natural Language"
        NC["Global Config"]
        NP["Project Settings"]
        NF["Feature Flags"]
        NU["UI Branding"]
        NO["Profile Overrides"]
        NCP["Chat Profile Definition"]
    end
    C --- NC
    P --- NP
    F --- NF
    U --- NU
    O --- NO
    CP --- NCP
    CP -- overrides --> O
```

**Sources:**  
- [backend/chainlit/config.py:229-444, 489-505]()
- [libs/react-client/src/types/config.ts:14-21]()

---

## 7. Internationalization and Translations

Chainlit supports internationalization (i18n) through locale JSON files. The `translation` field in `IChainlitConfig` [libs/react-client/src/types/config.ts:105]() holds the loaded translations. For detailed information on how to add new languages and manage translations, see [Internationalization and Translations](#12.5).

**Sources:**
- [libs/react-client/src/types/config.ts:105]()

---

## Summary

The Chainlit configuration system is designed for flexibility, security, and dynamic customization. Understanding the mapping between `config.toml`, the `ChainlitConfig` object, and the runtime environment is essential for advanced usage.

For further details on specific configuration areas, see:
- [Project Settings](#12.1)
- [Feature Flags](#12.2)
- [UI Configuration](#12.3)
- [Environment Variables](#12.4)
- [Internationalization and Translations](#12.5)

**Sources (all sections):**  
- [backend/chainlit/config.py:55-660]()
- [backend/chainlit/server.py:91-196, 797-860]()
- [backend/chainlit/__init__.py:7-8]()
- [libs/react-client/src/types/config.ts:37-106]()
- [backend/chainlit/types.py:1-288]()
- [frontend/src/pages/Page.tsx:1-77]()
- [frontend/src/components/header/index.tsx:1-132]()
- [frontend/src/components/ButtonLink.tsx:1-62]()

---

