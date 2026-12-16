<!-- source: DeepWiki mcp.deepwiki.com · repo mayswind/ezbookkeeping · page 7 Configuration System · fetched 2026-11-12 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/initializer.go](cmd/initializer.go)
- [cmd/webserver.go](cmd/webserver.go)
- [conf/ezbookkeeping.ini](conf/ezbookkeeping.ini)
- [pkg/api/healths.go](pkg/api/healths.go)
- [pkg/api/map_image_proxies.go](pkg/api/map_image_proxies.go)
- [pkg/api/systems.go](pkg/api/systems.go)
- [pkg/api/user_custom_icons.go](pkg/api/user_custom_icons.go)
- [pkg/core/application.go](pkg/core/application.go)
- [pkg/core/user_feature_restriction.go](pkg/core/user_feature_restriction.go)
- [pkg/core/user_feature_restriction_test.go](pkg/core/user_feature_restriction_test.go)
- [pkg/errs/map_image_proxy.go](pkg/errs/map_image_proxy.go)
- [pkg/settings/setting.go](pkg/settings/setting.go)
- [pkg/settings/setting_container.go](pkg/settings/setting_container.go)

</details>



The Configuration System provides centralized management of application settings, enabling flexible deployment across different environments and extensive third-party service integrations. It loads configuration from INI files with environment variable overrides, supporting multiple databases, storage backends, authentication providers, LLM services, map providers, and exchange rate data sources.

---

## Configuration Loading Architecture

The configuration system implements a hierarchical loading mechanism where INI file settings can be overridden by environment variables, enabling container-friendly deployments. The core logic resides in `pkg/settings/setting.go`, which defines the `settings.Config` struct and the loading sequence [pkg/settings/setting.go:1-26](). The system is initialized via `initializeSystem` in the command layer (`cmd/initializer.go`) [cmd/initializer.go:21-163]().

Title: Configuration Flow and Code Mapping
```mermaid
graph TD
    ConfigFile["conf/ezbookkeeping.ini"] --> LoadFunc["settings.LoadConfiguration"]
    EnvVars["Environment Variables"] --> LoadFunc
    WorkDir["EBK_WORK_DIR"] --> LoadFunc
    LoadFunc --> InitFunc["cmd.initializeSystem"]
    InitFunc --> SetCurrentConfig["settings.SetCurrentConfig"]
    SetCurrentConfig --> ConfigContainer["settings.Container"]
    ConfigContainer --> ConfigStruct["settings.Config"]
```
Sources: [pkg/settings/setting.go:1-26](), [conf/ezbookkeeping.ini:1-164](), [cmd/initializer.go:21-163](), [pkg/settings/setting_container.go:1-21]()

Title: Initialization Subsystem Integration
```mermaid
graph LR
    InitSystem["cmd.initializeSystem"] --> LoadConfig["settings.LoadConfiguration"]
    InitSystem --> InitDataStore["datastore.InitializeDataStore"]
    InitSystem --> InitLogger["log.SetLoggerConfiguration"]
    InitSystem --> InitStorage["storage.InitializeStorageContainer"]
    InitSystem --> InitLLM["llm.InitializeLargeLanguageModelProvider"]
    InitSystem --> InitUuid["uuid.InitializeUuidGenerator"]
```
Sources: [cmd/initializer.go:21-163]()

### Configuration File Structure

The configuration uses INI file format with well-defined sections. The default configuration file path is defined as `/conf/ezbookkeeping.ini` [pkg/settings/setting.go:23-23]().

| Section | Purpose | Key Settings |
|---------|---------|--------------|
| `[global]` | Application mode | `mode` (production/development) [conf/ezbookkeeping.ini:3-3]() |
| `[server]` | Web server settings | `protocol`, `http_addr`, `http_port`, `domain`, `root_url` [conf/ezbookkeeping.ini:7-19]() |
| `[mcp]` | MCP server settings | `enable_mcp`, `mcp_allowed_remote_ips` [conf/ezbookkeeping.ini:42-45]() |
| `[database]` | Database connection | `type`, `host`, `name`, `user`, `passwd`, `db_path` [conf/ezbookkeeping.ini:49-61]() |
| `[mail]` | SMTP configuration | `enable_smtp`, `smtp_host`, `from_address` [conf/ezbookkeeping.ini:80-89]() |
| `[log]` | Logging settings | `mode`, `level`, `log_path` [conf/ezbookkeeping.ini:94-100]() |
| `[storage]` | Object storage | `type`, `local_filesystem_path`, MinIO/WebDAV configs [conf/ezbookkeeping.ini:119-159]() |
| `[ai]` | AI features | `transaction_from_ai_text_recognition`, `transaction_from_ai_image_recognition`, `insights_explorer_coding_assistant` [conf/ezbookkeeping.ini:187-194]() |
| `[llm_text_recognition]` | LLM services for text recognition | Provider, API keys, model IDs [conf/ezbookkeeping.ini:199-199]() |

Sources: [conf/ezbookkeeping.ini:1-199](), [pkg/settings/setting.go:23-23]()

### Environment Variable Overrides

Configuration items can be overridden using environment variables with specific prefixes:
- **`EBK_*`**: Direct value overrides [pkg/settings/setting.go:21-21]().
- **`EBKCFP_*`**: File path overrides for sensitive values pointing to files containing secrets [pkg/settings/setting.go:22-22]().
- **`EBK_WORK_DIR`**: Sets the working directory base path [pkg/settings/setting.go:20-20]().

Sources: [pkg/settings/setting.go:19-26]()

---

## Core Application Settings

Core application settings govern the runtime mode, web protocol configuration, binding addresses, ports, database connections, and logging behavior. These parameters dictate how the application boots, connects to its underlying relational store, and manages operational log rotation.

For detailed specifications, see [Core Application Settings](#7.1).

Sources: [pkg/settings/setting.go:1-72](), [conf/ezbookkeeping.ini:1-116]()

---

## Security Configuration

Security settings manage sensitive parameters such as cryptographic secret keys, JWT token expiration rules, API token validation controls, and TLS/HTTPS configuration. These settings are vital for protecting user data and ensuring secure communication across client and server boundaries.

For details, see [Security Configuration](#7.2).

Sources: [pkg/settings/setting.go:1-72](), [conf/ezbookkeeping.ini:1-40]()

---

## External Service Integration

External service integration covers configuration options for OAuth2 authentication providers, SMTP mail servers, Large Language Model (LLM) providers, and object storage backends (local filesystem, MinIO, S3, and WebDAV). These integrations extend the application's capabilities by connecting to various third-party services for file attachments, AI parsing, and notification delivery.

For details, see [External Service Integration](#7.3).

Sources: [pkg/settings/setting.go:65-83](), [conf/ezbookkeeping.ini:78-185]()

---

## Exchange Rate and Map Service Configuration

This domain controls exchange rate data sources from national central banks as well as map provider integrations and server-side map proxying mechanisms to handle tile requests safely. These configurations are essential for multi-currency financial calculations and location-based transaction tagging.

For details, see [Exchange Rate and Map Service Configuration](#7.4).

Sources: [pkg/settings/setting.go:123-169]()

---

## Frontend Settings Exposure

Selected server settings are selectively exposed to the browser client via a dynamic JavaScript file `server_settings.js` with appropriate security constraints, alongside browser cache and service worker configurations. This mechanism allows the frontend to adapt to backend configurations without exposing sensitive operational secrets.

For details, see [Frontend Settings Exposure](#7.5).

Sources: [cmd/webserver.go:134-148]()

---

## MCP and AI Integration

The Model Context Protocol (MCP) server integration enables AI assistants to interact with ezBookkeeping data structures through authenticated tools and prompt templates. This integration facilitates advanced AI-driven features within the application, such as automated transaction recognition, coding assistants for custom chart scripts, and shell integrations.

For details, see [MCP and AI Integration](#7.6).

Sources: [conf/ezbookkeeping.ini:40-46](), [cmd/webserver.go:69-74]()

---

