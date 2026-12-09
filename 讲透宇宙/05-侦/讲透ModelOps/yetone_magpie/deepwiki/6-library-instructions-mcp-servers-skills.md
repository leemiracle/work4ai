<!-- source: DeepWiki mcp.deepwiki.com · repo yetone/magpie · page 6 Library: Instructions, MCP Servers & Skills · fetched 2026-11-28 -->

# Library: Instructions, MCP Servers & Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/subsystems/library.md](docs/subsystems/library.md)
- [docs/subsystems/sync-backup.md](docs/subsystems/sync-backup.md)
- [internal/backup/backup.go](internal/backup/backup.go)
- [internal/backup/backup_test.go](internal/backup/backup_test.go)
- [internal/cli/library_cli.go](internal/cli/library_cli.go)
- [internal/cli/webdav_cli.go](internal/cli/webdav_cli.go)
- [internal/davsync/balance_token_test.go](internal/davsync/balance_token_test.go)
- [internal/davsync/davsync.go](internal/davsync/davsync.go)
- [internal/davsync/plan.go](internal/davsync/plan.go)
- [internal/davsync/restore.go](internal/davsync/restore.go)
- [internal/davsync/signins_except_test.go](internal/davsync/signins_except_test.go)
- [internal/gui/assets/plugins/library/client.js](internal/gui/assets/plugins/library/client.js)
- [internal/gui/assets/plugins/library/i18n.js](internal/gui/assets/plugins/library/i18n.js)
- [internal/gui/assets/plugins/library/library.css](internal/gui/assets/plugins/library/library.css)
- [internal/gui/assets/syncfiles.js](internal/gui/assets/syncfiles.js)
- [internal/gui/backup.go](internal/gui/backup.go)
- [internal/gui/library.go](internal/gui/library.go)
- [internal/gui/tests/sync-signins-except.test.cjs](internal/gui/tests/sync-signins-except.test.cjs)
- [internal/library/carry.go](internal/library/carry.go)
- [internal/library/instructions.go](internal/library/instructions.go)
- [internal/library/library.go](internal/library/library.go)
- [internal/library/library_test.go](internal/library/library_test.go)
- [internal/library/mcp.go](internal/library/mcp.go)
- [internal/library/skills.go](internal/library/skills.go)
- [internal/library/sync.go](internal/library/sync.go)
- [internal/library/targets.go](internal/library/targets.go)
- [internal/provider/backup.go](internal/provider/backup.go)
- [internal/provider/backup_test.go](internal/provider/backup_test.go)
- [internal/provider/signins_except.go](internal/provider/signins_except.go)
- [internal/provider/signins_except_test.go](internal/provider/signins_except_test.go)
- [internal/tui/library.go](internal/tui/library.go)

</details>



Magpie provides a shared library plane implemented in package `internal/library` that acts as a centralized source for global instructions, Model Context Protocol (MCP) servers, reusable agent skills, execution hooks, subagents, and long-term memory [docs/subsystems/library.md:1-10](). Rather than requiring manual configuration updates for every separate AI coding assistant installed on a host, Magpie maintains these assets in a single location and synchronizes them into each agent's native configuration format [docs/subsystems/library.md:3-8](). User customizations are preserved, and modified files are automatically backed up before any write operations occur [docs/subsystems/library.md:6-7](), [internal/library/sync.go:60-74]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Sync[""LibrarySyncPipeline""]
        NL_MCP[""MCPServerRegistry""]
        NL_Skill[""SharedAgentSkills""]
        NL_RTK[""RTKTokenSaverHooks""]
    end

    subgraph "CodeEntitySpace"
        CE_Sync[""internal/library/sync.go:Library.sync()""]
        CE_MCP[""internal/library/mcp.go:Server""]
        CE_Skill[""internal/library/skills.go:Skill""]
        CE_RTK[""internal/library/rtk.go:rtkSpecs""]
    end

    NL_Sync --> CE_Sync
    NL_MCP --> CE_MCP
    NL_Skill --> CE_Skill
    NL_RTK --> CE_RTK
```
**Sources:** [docs/subsystems/library.md:1-10](), [internal/library/sync.go:60-74](), [internal/library/mcp.go:28-49](), [internal/library/skills.go:30-43]()

---

## 6.1. Library State & Sync Pipeline

The library subsystem manages persistent state via `library.json`, utilizing atomic change locks to prevent race conditions during concurrent modifications [docs/subsystems/library.md:15-16](), [internal/library/library.go:23-63](). Target agents are resolved dynamically via `Targets()`, which inspects the local host environment and container distros for supported agent installations [docs/subsystems/library.md:17](), [internal/library/targets.go:94-106](). The core synchronization engine executes pipeline steps such as `syncInstructions`, `syncMCP`, and `syncSkills`, recording applied changes in an internal ledger and backing up modified files before writing [docs/subsystems/library.md:17-18](), [internal/library/sync.go:60-85]().

For deep technical details on state persistence, file locking, target resolution, and backup rotation, see [Library State & Sync Pipeline](#6.1).

**Sources:** [docs/subsystems/library.md:15-20](), [internal/library/library.go:23-63](), [internal/library/targets.go:94-106](), [internal/library/sync.go:60-85]()

---

## 6.2. MCP Servers & Skills

Magpie standardizes Model Context Protocol (MCP) server configurations across multiple agent wire formats, supporting `stdio`, `http`, and `sse` transports [docs/subsystems/library.md:19](), [internal/library/mcp.go:28-49](). Skills are encapsulated in directory structures containing a `SKILL.md` file with YAML front-matter metadata [docs/subsystems/library.md:15](), [internal/library/skills.go:30-55](). The library handles installation, updates from remote repositories, safe removal, markers (`.magpie-library`), marketplace integrations, and integrity checks [docs/subsystems/library.md:15-19](), [internal/library/skills.go:128-146]().

For details on server schema mappings, transport validations, skill linking versus copying, market discovery, and integrity routines, see [MCP Servers & Skills](#6.2).

**Sources:** [docs/subsystems/library.md:15-19](), [internal/library/mcp.go:28-49](), [internal/library/skills.go:30-55](), [internal/library/skills.go:128-146]()

---

## 6.3. RTK Hooks & CLI

To optimize token consumption, Magpie integrates with the RTK token-saver CLI by installing shell execution interceptor hooks into supported agents [docs/subsystems/library.md:8-9](), [internal/library/library.go:29-31](). The subsystem manages per-agent hook installation states, coordinates version upgrades through underlying package managers or custom scripts, and provides command-line control vectors via `library_cli.go` [docs/subsystems/library.md:1-10]().

For details regarding RTK hook registration, agent-specific uninstallation routines, version checks, and CLI commands, see [RTK Hooks & CLI](#6.3).

**Sources:** [docs/subsystems/library.md:1-10](), [internal/library/library.go:29-31]()

---

## 6.4. Memory & Distillation

Magpie provides a long-term memory store and distillation subsystem under `internal/memory`, `memdistill`, `memembed`, and `gateway/memory_mcp`. This plane allows agents to persist contextual knowledge across sessions, generate periodic digests, perform automated dream distillation, and query memories via an exposed Memory MCP tool [docs/subsystems/library.md:10-13]().

For details on memory persistence, vector embedding pipelines, distillation loops, and MCP tool endpoints exposed to agents, see [Memory & Distillation](#6.4).

**Sources:** [docs/subsystems/library.md:10-13]()

---

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_UserAction[""UserTriggersLibrarySync""]
        NL_Backups[""AutomaticFileBackups""]
        NL_AgentTargets[""ResolvedAgentTargets""]
    end

    subgraph "CodeEntitySpace"
        CE_Change[""library.change()""]
        CE_Backups[""internal/library/sync.go:newBackups()""]
        CE_Targets[""internal/library/targets.go:Targets()""]
        CE_SyncEngine[""internal/library/sync.go:Library.sync()""]
    end

    NL_UserAction --> CE_Change
    CE_Change --> CE_Targets
    CE_Targets --> CE_SyncEngine
    CE_SyncEngine --> CE_Backups
```
**Sources:** [internal/library/sync.go:60-74](), [internal/library/targets.go:94-106]()

---

