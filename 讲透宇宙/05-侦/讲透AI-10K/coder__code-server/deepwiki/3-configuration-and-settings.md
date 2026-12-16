<!-- source: DeepWiki mcp.deepwiki.com · repo coder/code-server · page 3 Configuration and Settings · fetched 2026-11-19 -->

# Configuration and Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/node/cli.ts](src/node/cli.ts)
- [src/node/entry.ts](src/node/entry.ts)
- [src/node/http.ts](src/node/http.ts)
- [src/node/i18n/index.ts](src/node/i18n/index.ts)
- [src/node/i18n/locales/en.json](src/node/i18n/locales/en.json)
- [src/node/i18n/locales/ja.json](src/node/i18n/locales/ja.json)
- [src/node/i18n/locales/th.json](src/node/i18n/locales/th.json)
- [src/node/i18n/locales/ur.json](src/node/i18n/locales/ur.json)
- [src/node/i18n/locales/zh-cn.json](src/node/i18n/locales/zh-cn.json)
- [src/node/settings.ts](src/node/settings.ts)
- [test/unit/node/http.test.ts](test/unit/node/http.test.ts)
- [test/unit/node/settings.test.ts](test/unit/node/settings.test.ts)

</details>



This document provides an overview of code-server's configuration and settings system. Configuration determines how code-server starts and operates (bind address, authentication, certificates, etc.), while settings manage persistent application state during runtime (update preferences, workspace state, etc.).

This page covers:
- **Configuration System ([Configuration System](#3.1))**: Three-tier precedence (CLI > config file > env vars), argument parsing, and available options.
- **Settings Persistence ([Settings Persistence](#3.2))**: The `SettingsProvider` class for JSON-based settings storage.
- **Internationalization ([Internationalization](#3.3))**: Display language configuration and custom string loading via the `i18next` library.

For the application entry point and initialization flow, see [Application Entry Point and Initialization](2.1). For authentication specifics, see [Authentication and Security](2.5).

## Configuration System Overview

code-server uses a three-tier configuration precedence system implemented in [src/node/cli.ts](). The `parse()` function handles CLI argument parsing [src/node/cli.ts:353](), `readConfigFile()` loads YAML configuration [src/node/cli.ts:709](), and `setDefaults()` merges all sources with environment variables and defaults [src/node/cli.ts:531]().

### Configuration Processing Flow

The configuration flow produces a `DefaultedArgs` object that contains the final merged configuration. The `entry.ts` file demonstrates this flow: CLI args are parsed first, the config file is read, then both are merged with defaults [src/node/entry.ts:22-24]().

Title: Configuration Precedence Logic
```mermaid
graph TB
    subgraph "Configuration Sources (Priority Order)"
        [CLI_Flags] --> ["CLI Flags<br/>(process.argv)"]
        [YAML_File] --> ["config.yaml<br/>(~/.config/code-server/)"]
        [ENV_Vars] --> ["Environment Variables<br/>(process.env)"]
        [Defaults] --> ["Defaults<br/>(setDefaults)"]
    end
    
    subgraph "Processing Functions"
        ["parse(argv)"] --> [PARSE_FN]
        ["readConfigFile(path)"] --> [READ_FN]
        ["setDefaults(cliArgs, configArgs)"] --> [MERGE_FN]
    end
    
    subgraph "Result Types"
        [USER_ARGS] --> ["UserProvidedArgs"]
        [CONFIG_ARGS] --> ["ConfigArgs"]
        [FINAL_ARGS] --> ["DefaultedArgs"]
    end
    
    [CLI_Flags] --> [PARSE_FN]
    [YAML_File] --> [READ_FN]
    
    [PARSE_FN] --> [USER_ARGS]
    [READ_FN] --> [CONFIG_ARGS]
    
    [USER_ARGS] --> [MERGE_FN]
    [CONFIG_ARGS] --> [MERGE_FN]
    [ENV_Vars] --> [MERGE_FN]
    [Defaults] --> [MERGE_FN]
    
    [MERGE_FN] --> [FINAL_ARGS]
```

| Priority | Source | Parsed By | Example |
|----------|--------|-----------|---------|
| 1 (Highest) | CLI flags | `parse(process.argv.slice(2))` | `--bind-addr 0.0.0.0:8080` |
| 2 | config.yaml | `readConfigFile(cliArgs.config)` | `bind-addr: 127.0.0.1:8080` |
| 3 | Environment | `setDefaults()` checks `process.env` | `PASSWORD=secret` |
| 4 (Lowest) | Defaults | `setDefaults()` assigns defaults | `host: "localhost", port: 8080` |

**Sources:** [src/node/cli.ts:353-675](), [src/node/entry.ts:22-24]()

## Configuration File System

The `readConfigFile()` function in [src/node/cli.ts:709-734]() creates a default `config.yaml` if it doesn't exist, then parses it using the `js-yaml` library. The file location is determined by checking the `--config` flag, the `CODE_SERVER_CONFIG` environment variable, or defaulting to `paths.config` from [src/node/util.ts:52-87]().

Title: Configuration File Resolution and Loading
```mermaid
graph TB
    subgraph "Location Resolution"
        [ARG_CFG] --> ["--config flag"]
        [ENV_CFG] --> ["$CODE_SERVER_CONFIG"]
        [DEF_CFG] --> ["paths.config<br/>(~/.config/code-server)"]
    end
    
    subgraph "File Operations"
        [EXISTS_CHK] --> ["Check if file exists"]
        [CREATE_FN] --> ["defaultConfigFile(password)<br/>cli.ts:692"]
        [WRITE_OP] --> ["fs.writeFile with flag:'wx'"]
        [READ_OP] --> ["fs.readFile"]
        [PARSE_CFG] --> ["parseConfigFile(content, path)<br/>cli.ts:740"]
    end
    
    subgraph "Parsing"
        [YAML_LOAD] --> ["load(configFile) from js-yaml"]
        [CONVERT_FN] --> ["Convert to CLI format"]
        [PARSE_ARGS] --> ["parse(configFileArgv)"]
    end
    
    [ARG_CFG] --> [EXISTS_CHK]
    [ENV_CFG] --> [EXISTS_CHK]
    [DEF_CFG] --> [EXISTS_CHK]
    
    [EXISTS_CHK] -->|"ENOENT"| [CREATE_FN]
    [EXISTS_CHK] -->|"exists"| [READ_OP]
    [CREATE_FN] --> [WRITE_OP]
    [WRITE_OP] --> [READ_OP]
    
    [READ_OP] --> [PARSE_CFG]
    [PARSE_CFG] --> [YAML_LOAD]
    [YAML_LOAD] --> [CONVERT_FN]
    [CONVERT_FN] --> [PARSE_ARGS]
```

**Available Configuration Options**

The `options` object in [src/node/cli.ts:147-318]() defines all valid configuration keys. For details, see [Configuration System](#3.1).

| Key | Type | Environment Variable | Description |
|-----|------|---------------------|-------------|
| `bind-addr` | string | `PORT`, `CODE_SERVER_HOST` | Address to bind to in host:port format |
| `auth` | `AuthType` enum | - | Authentication type: `password` or `none` |
| `password` | string | `PASSWORD` | Password for authentication (config/env only) |
| `hashed-password` | string | `HASHED_PASSWORD` | Argon2-hashed password |
| `cert` | `OptionalString` | - | Path to TLS certificate |
| `log` | `LogLevel` enum | `LOG_LEVEL` | Logging level: trace, debug, info, warn, error |

**Sources:** [src/node/cli.ts:147-318](), [src/node/cli.ts:709-734](), [src/node/util.ts:52-87]()

## Settings Persistence

The `SettingsProvider<T>` class in [src/node/settings.ts:10-42]() manages JSON-based persistent settings storage, separate from the configuration system. It is used for runtime state like update preferences and query parameters that need to persist across restarts.

Title: SettingsProvider Data Flow
```mermaid
graph TB
    subgraph "SettingsProvider Class"
        [CTOR_FN] --> ["constructor(settingsPath: string)"]
        [READ_SET] --> ["read(): Promise<T>"]
        [WRITE_SET] --> ["write(settings: Partial<T>)"]
    end
    
    subgraph "Storage Implementation"
        [PATH_REF] --> ["this.settingsPath"]
        [FS_READ] --> ["fs.readFile(path, 'utf8')"]
        [FS_WRITE] --> ["fs.writeFile(path, json, 'utf8')"]
        [JSON_PARSE] --> ["JSON.parse(content)"]
        [JSON_STR] --> ["JSON.stringify(merged, null, 2)"]
    end
    
    subgraph "Settings Types"
        [CODER_SET] --> ["CoderSettings interface"]
        [UPDATE_SET] --> ["UpdateSettings interface"]
        [QUERY_SET] --> ["query?: qs.ParsedQs"]
    end
    
    [CTOR_FN] --> [PATH_REF]
    [READ_SET] --> [FS_READ]
    [FS_READ] --> [JSON_PARSE]
    
    [WRITE_SET] --> [READ_SET]
    [READ_SET] --> [CODER_SET]
    [WRITE_SET] --> [JSON_STR]
    [JSON_STR] --> [FS_WRITE]
    
    [CODER_SET] --> [UPDATE_SET]
    [CODER_SET] --> [QUERY_SET]
```

The `SettingsProvider` is instantiated and attached to the Express request object [src/node/http.ts:41](), allowing routes to persist user state. For details, see [Settings Persistence](#3.2).

**Sources:** [src/node/settings.ts:10-42](), [src/node/http.ts:35-46]()

## Environment Variables

Environment variables are processed in [src/node/cli.ts:531-675]() within `setDefaults()`. They have lower precedence than CLI flags and config file values but higher than hardcoded defaults.

| Variable | Code Reference | Effect |
|----------|--------------|--------|
| `PASSWORD` | [src/node/cli.ts:603]() | Sets `args.password` |
| `HASHED_PASSWORD` | [src/node/cli.ts:620]() | Sets `args["hashed-password"]` |
| `LOG_LEVEL` | [src/node/cli.ts:552]() | Sets logging verbosity |
| `PORT` | [src/node/cli.ts:805]() | Overrides port in bind-addr |

**Security Note:** Sensitive variables like `PASSWORD` and `HASHED_PASSWORD` are deleted from `process.env` after processing to prevent child processes from accessing them [src/node/cli.ts:644-647]().

**Sources:** [src/node/cli.ts:531-675](), [src/node/cli.ts:805-807]()

## Debug and Logging Configuration

Logging is configured through the `log` option and `verbose` flag, processed in [src/node/cli.ts:547-584](). The logging system uses the `@coder/logger` library [src/node/cli.ts:1]() and supports multiple verbosity levels defined in the `LogLevel` enum [src/node/cli.ts:22-28]().

| Level | CLI | Use Case |
|-------|-----|----------|
| Trace | `--log trace` or `--verbose` | Maximum detail debugging |
| Debug | `--log debug` | Troubleshooting |
| Info | (default) | Normal operation |

The `setDefaults()` function synchronizes the log level across the application and the environment [src/node/cli.ts:563-584]().

**Sources:** [src/node/cli.ts:22-28](), [src/node/cli.ts:547-584]()

## Internationalization

code-server supports UI internationalization via `i18next` [src/node/i18n/index.ts:2](). The `locale` flag [src/node/cli.ts:215]() sets the display language. Users can load custom strings using the `i18n` flag [src/node/cli.ts:99](), which triggers `loadCustomStrings()` [src/node/i18n/index.ts:27](). For details, see [Internationalization](#3.3).

**Sources:** [src/node/cli.ts:99](), [src/node/cli.ts:215-222](), [src/node/i18n/index.ts:27-48]()

---

