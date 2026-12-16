<!-- source: DeepWiki mcp.deepwiki.com · repo chenhg5/cc-connect · page 7 CLI Reference · fetched 2026-11-19 -->

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [cmd/cc-connect/main.go](cmd/cc-connect/main.go)
- [config.example.toml](config.example.toml)
- [config/config.go](config/config.go)
- [config/config_test.go](config/config_test.go)
- [docs/usage.md](docs/usage.md)
- [docs/usage.zh-CN.md](docs/usage.zh-CN.md)

</details>



This page provides a complete reference for the `cc-connect` command-line interface and chat-based slash commands. It covers how the binary dispatches subcommands, the role of the npm wrapper, and high-level interaction between the CLI and the core engine.

## Entry Points

`cc-connect` is primarily distributed via npm, which wraps a native Go binary for cross-platform compatibility.

### Native Binary
The Go binary can be invoked directly. The entry point is `main.go`, which handles versioning, configuration loading, and subcommand routing [cmd/cc-connect/main.go:43-95](). It includes logic for resolving environment variables like `CC_LOG_MAX_SIZE` [cmd/cc-connect/main.go:87-94]() and `CC_MAX_ATTACHMENT_SIZE_MB` [cmd/cc-connect/main.go:182-187]() to override configuration file settings.

---

## Binary Subcommands

The `cc-connect` binary uses a routing switch in `main()` to dispatch to specific handlers based on the first argument.

### Command Dispatch Architecture
The following diagram illustrates how CLI invocations bridge from the terminal into the running "Code Entity Space" of the `cc-connect` daemon.

**CLI to Code Entity Mapping:**

```mermaid
flowchart TD
    subgraph "Natural Language Space (CLI)"
        CLI["cc-connect [subcommand]"]
    end

    subgraph "Code Entity Space (main.go)"
        CLI --> Dispatch{"switch os.Args[1]"}
        Dispatch --> [/"daemon"/] --> runDaemon["runDaemon()"]
        Dispatch --> [/"send"/] --> runSend["runSend()"]
        Dispatch --> [/"provider"/] --> runProvider["runProviderCommand()"]
        Dispatch --> [/"cron"/] --> runCron["runCron()"]
        Dispatch --> [/"sessions"/] --> runSessions["runSessions()"]
        Dispatch --> [/"feishu"/] --> runFeishu["runFeishu()"]
        Dispatch --> [/"web"/] --> runWeb["runWeb()"]
        Dispatch --> [/"doctor"/] --> runDoctor["runDoctor()"]
    end

    subgraph "Core Subsystems"
        runDaemon --> Engine["core.Engine"]
        runSend --> API["core.ManagementServer"]
        runCron --> Cron["core.CronScheduler"]
        runWeb --> WebUI["Management Web Dashboard"]
    end
```
Sources: [cmd/cc-connect/main.go:47-94](), [cmd/cc-connect/main.go:193-210]()

### Summary of Subcommands
For full syntax and flag details, see **[Binary Commands](#7.1)**.

| Command | Handler | Description |
|:---|:---|:---|
| `daemon` | `runDaemon()` | Manages system service installation (systemd/launchd) [cmd/cc-connect/main.go:79-81]() |
| `send` | `runSend()` | Sends manual messages/files to an active session via API [cmd/cc-connect/main.go:64-66]() |
| `provider` | `runProviderCommand()` | Manages LLM API providers (add, list, remove, switch) [cmd/cc-connect/main.go:61-63]() |
| `cron` | `runCron()` | Manages scheduled tasks and automated prompts [cmd/cc-connect/main.go:67-69]() |
| `sessions` | `runSessions()` | Launches a Terminal UI (TUI) to browse session history [cmd/cc-connect/main.go:73-75]() |
| `web` | `runWeb()` | Starts the management web dashboard and API server [cmd/cc-connect/main.go:91-93]() |
| `doctor` | `runDoctor()` | Audits system setup, including `run_as_user` isolation [cmd/cc-connect/main.go:88-90]() |
| `update` | `runUpdate()` | Checks for and installs binary updates [cmd/cc-connect/main.go:55-57]() |
| `feishu` | `runFeishu()` | Unified entry for Feishu bot setup and binding [INSTALL.md:185-191]() |

---

## Chat Slash Commands

When interacting with `cc-connect` through a messaging platform (e.g., Telegram, Feishu), users use slash commands to control the agent and session state. These are intercepted by the `core.Engine` before being passed to the underlying AI agent.

### Command Resolution Logic
The `core.Engine` maintains a registry of commands. When a message starts with `/`, the engine attempts to match it against built-in commands or global aliases [config/config.go:94-96]().

**Slash Command Flow:**

```mermaid
flowchart LR
    User["User in Chat"] -- "/model switch sonnet" --> Platform["core.Platform"]
    Platform --> Engine["core.Engine"]
    
    subgraph "Command Dispatch"
        Engine --> Registry{"Command Registry"}
        Registry -- "Match Found" --> CmdHandler["Command Handler"]
        Registry -- "No Match" --> Agent["core.Agent (Claude/Gemini)"]
    end

    CmdHandler -- "Update State" --> Session["core.Session"]
```
Sources: [cmd/cc-connect/main.go:193-206](), [docs/usage.md:32-51]()

### Essential Chat Commands
| Command | Purpose |
|:---|:---|
| `/new [name]` | Creates a fresh session to avoid context drift [docs/usage.md:36]() |
| `/model` | Lists available models or switches the active model by alias [docs/usage.md:43]() |
| `/mode` | Switches permission modes (e.g., `yolo`, `plan`, `default`) [docs/usage.md:75-85]() |
| `/dir` | Changes the agent's working directory at runtime (requires `admin_from`) [docs/usage.zh-CN.md:258-273]() |
| `/stop` | Terminates the current agent execution turn [docs/usage.md:48]() |

For a complete list of available chat commands, see **[Chat Slash Commands](#7.2)**.

---

## Daemon and Service Management

`cc-connect` can operate as a background service. It includes built-in logic for log rotation and service manager integration.

- **Service Installation**: The `daemon` subcommand handles generating and installing service files for `systemd` (Linux) or `launchd` (macOS) [cmd/cc-connect/main.go:79-81]().
- **Logging**: When running in daemon mode, logs are redirected to a rotating file. The maximum size is determined by `resolveLogMaxSize` which checks CLI flags, then `CC_LOG_MAX_SIZE`, then a default [cmd/cc-connect/main.go:78-96]().
- **Configuration Resolution**: The binary searches for `config.toml` via a `-config` flag or defaults to `./config.toml` or `~/.cc-connect/config.toml` [INSTALL.md:110-113]().
- **Instance Locking**: To prevent duplicate processes, `cc-connect` acquires an instance lock on the config file path [cmd/cc-connect/main.go:145-151]().

For detailed instructions on background operation and service logs, see **[Daemon Mode](#7.3)**.

Sources: [cmd/cc-connect/main.go:78-96](), [cmd/cc-connect/main.go:145-151](), [config/config.go:86-137](), [INSTALL.md:110-113]()

---

