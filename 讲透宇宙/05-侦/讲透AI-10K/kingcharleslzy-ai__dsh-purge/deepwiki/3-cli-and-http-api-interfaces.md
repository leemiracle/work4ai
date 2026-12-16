<!-- source: DeepWiki mcp.deepwiki.com · repo kingcharleslzy-ai/dsh-purge · page 3 CLI and HTTP API Interfaces · fetched 2026-11-19 -->

# CLI and HTTP API Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [lib/core.js](lib/core.js)
- [lib/index.js](lib/index.js)
- [lib/update.js](lib/update.js)

</details>



This page provides a high-level overview of all user-facing interfaces exposed by the `dsh-purge-community` plugin. These interfaces span administrative command-line utilities, embedded HTTP REST endpoints, in-chat slash commands, and integration binaries that facilitate plugin control, diagnostics, and host patching. 

```mermaid
graph TD
    UserSpace["User & Agent Space"] -->|CLI Commands| CLIEntry["bin/community.js"]
    UserSpace -->|REST Endpoints| WebServer["lib/index.js Server Routes"]
    UserSpace -->|Slash Commands| ChatRouter["Command Registration (lib/command-registration.js)"]
    
    CLIEntry --> CoreEngine["Core Engine (lib/core.js)"]
    WebServer --> CoreEngine
    ChatRouter --> CoreEngine
    
    subgraph "Code Entity Space"
        CLIEntry
        WebServer
        ChatRouter
        CoreEngine
    end
```
*Sources: [lib/core.js:10-46](), [lib/index.js:1-53](), [AGENTS.md:52-66]()*

---

## 3.1 purge-community CLI Reference

The `purge-community` command-line interface serves as the primary administrative tool for managing host patches, executing diagnostics, handling backups, and performing safe rollbacks. Entry arguments are parsed via script handlers rooted in `bin/community.js` [AGENTS.md:50-66](). The CLI communicates directly with the active profile environment, utilizing configuration parameters such as `DSH_HOME` and runtime environment variables to target specific DeepSeek Harness installations [AGENTS.md:50-66]().

Supported commands include system validation (`selfcheck`, `status`, `host-status`), anchor analysis and re-anchoring (`diagnose`, `reanchor`), operational hooks (`probe`, `audit`, `boost`, `preset`, `retry`), and maintenance tasks (`usage`, `prune`, `backup`, `rollback`, `patches`) [AGENTS.md:52-66](). 

For complete argument specifications, exit codes, and environment requirements, see [purge-community CLI Reference](#3.1).

```mermaid
graph TD
    CLIInvocation["purge-community Command"] --> ArgParser["bin/community.js Argument Parser"]
    ArgParser --> SelfCheckCmd["selfcheck [selfcheck.js]"]
    ArgParser --> DiagnoseCmd["diagnose / reanchor [anchors.js]"]
    ArgParser --> MaintenanceCmd["backup / rollback [community.js]"]
    ArgParser --> ProbeCmd["probe [probe.js]"]
```
*Sources: [lib/index.js:34-43](), [AGENTS.md:52-66]()*, [lib/core.js:10-12]()

---

## 3.2 HTTP REST API and Slash Commands

The plugin embeds a web server component integrated through `lib/index.js` that exposes a set of HTTP REST endpoints [AGENTS.md:151-156](). These endpoints service the companion sidebar UI panel and authorized automation scripts, managing states such as patch status retrieval (`/dsh-purge/status`), application execution (`/dsh-purge/apply`), reversion (`/dsh-purge/revert`), uninstallation (`/dsh-purge/uninstall`), configuration overrides (`/dsh-purge/override`), and restart orchestration (`/dsh-purge/restart`) [AGENTS.md:151-156](). Additionally, dedicated routes handle rule sets (`/dsh-purge/rules`), skill repositories (`/dsh-purge/skills`), and community preferences (`/dsh-purge/community`) [AGENTS.md:151-156]().

Parallel to HTTP routes, in-chat interactive commands (such as `/purge`, `/rules`, `/skills`, and `/rewind`) are registered to allow agents and users to execute control flows directly within conversational contexts [lib/index.js:2-34](). 

For detailed request/response schemas, authentication parameters, and server registration mechanics, see [HTTP REST API and Slash Commands](#3.2).

```mermaid
graph TD
    HTTPRequest["HTTP Request /dsh-purge/*"] --> WebServerRoute["lib/index.js Router"]
    WebServerRoute --> StatusHandler["/dsh-purge/status"]
    WebServerRoute --> ApplyHandler["/dsh-purge/apply"]
    WebServerRoute --> CommunityHandler["/dsh-purge/community"]
    
    ChatCommand["Chat Slash Command /purge"] --> CommandReg["lib/command-registration.js"]
    CommandReg --> CoreRoutine["Core Execution (lib/core.js)"]
```
*Sources: [lib/index.js:2-37](), [AGENTS.md:151-156]()*

---

