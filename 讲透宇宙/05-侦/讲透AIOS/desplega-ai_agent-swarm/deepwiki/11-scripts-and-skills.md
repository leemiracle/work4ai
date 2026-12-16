<!-- source: DeepWiki mcp.deepwiki.com · repo desplega-ai/agent-swarm · page 11 Scripts and Skills · fetched 2026-11-16 -->

# Scripts and Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/bundle-script-types.ts](scripts/bundle-script-types.ts)
- [scripts/check-db-boundary.sh](scripts/check-db-boundary.sh)
- [scripts/check-sdk-tool-registration.ts](scripts/check-sdk-tool-registration.ts)
- [src/be/audit-user.ts](src/be/audit-user.ts)
- [src/be/migrations/101_script_connections.sql](src/be/migrations/101_script_connections.sql)
- [src/be/script-connections.ts](src/be/script-connections.ts)
- [src/be/script-credential-broker.ts](src/be/script-credential-broker.ts)
- [src/be/scripts/db.ts](src/be/scripts/db.ts)
- [src/be/skill-sync.ts](src/be/skill-sync.ts)
- [src/http/scripts.ts](src/http/scripts.ts)
- [src/http/skills.ts](src/http/skills.ts)
- [src/providers/codex-skill-resolver.ts](src/providers/codex-skill-resolver.ts)
- [src/scripts-runtime/api-client.ts](src/scripts-runtime/api-client.ts)
- [src/scripts-runtime/api-types.ts](src/scripts-runtime/api-types.ts)
- [src/scripts-runtime/ctx.ts](src/scripts-runtime/ctx.ts)
- [src/scripts-runtime/eval-harness.ts](src/scripts-runtime/eval-harness.ts)
- [src/scripts-runtime/executors/types.ts](src/scripts-runtime/executors/types.ts)
- [src/scripts-runtime/loader.ts](src/scripts-runtime/loader.ts)
- [src/tests/audit-updated-by.test.ts](src/tests/audit-updated-by.test.ts)
- [src/tests/audit-user.test.ts](src/tests/audit-user.test.ts)
- [src/tests/provider-command-format.test.ts](src/tests/provider-command-format.test.ts)
- [src/tests/runner-skills-refresh.test.ts](src/tests/runner-skills-refresh.test.ts)
- [src/tests/skill-fs-writer.test.ts](src/tests/skill-fs-writer.test.ts)
- [src/tests/skill-parser.test.ts](src/tests/skill-parser.test.ts)
- [src/tests/skill-sync.test.ts](src/tests/skill-sync.test.ts)
- [src/tests/skills-signature.test.ts](src/tests/skills-signature.test.ts)
- [src/tools/script-common.ts](src/tools/script-common.ts)
- [src/utils/skill-fs-writer.ts](src/utils/skill-fs-writer.ts)
- [src/utils/skills-refresh.ts](src/utils/skills-refresh.ts)
- [thoughts/taras/plans/2026-05-25-hot-reload-skills.md](thoughts/taras/plans/2026-05-25-hot-reload-skills.md)

</details>



The `agent-swarm` platform provides two primary mechanisms for extending agent capabilities: **Scripts** and **Skills**. While both allow agents to perform complex actions, they serve different roles in the ecosystem. Scripts are sandboxed TypeScript programs executed via a specialized runtime for one-off or workflow-integrated logic. Skills are persistent, structured "capabilities" (following patterns like Claude Code or Pi skills) that are synchronized directly into the agent's filesystem to modify its base behavior and toolset.

## 11.1 Scripts Runtime

The Scripts Runtime provides a secure, sandboxed environment for executing TypeScript code. It features a specialized `eval-harness` that uses the Bun runtime to execute scripts with strict resource limits and an allowlisted SDK.

### Key Components
- **Native Executor**: Manages the lifecycle of a script execution, including setting up temporary directories and handling I/O [src/scripts-runtime/eval-harness.ts:61-78]().
- **SDK Allowlist**: Restricts scripts to a safe subset of MCP tools and standard libraries [scripts/check-sdk-tool-registration.ts:13-34]().
- **Credential Broker**: Injects necessary secrets and API keys into the script context without exposing them to the agent's main process [src/be/script-credential-broker.ts]().
- **Type-Checking**: Ensures script validity before execution using the TypeScript compiler [src/http/scripts.ts:25-29]().

For details, see [Scripts Runtime](#11.1).

### Script Execution Flow
The following diagram illustrates how a script moves from the HTTP API into the sandboxed runtime.

**Script Dispatch and Execution**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User/Agent Intent"]
    end

    subgraph "Code Entity Space"
        RunRoute["/api/scripts/run [src/http/scripts.ts]"]
        Loader["runScript [src/scripts-runtime/loader.ts]"]
        Executor["ScriptExecutor [src/scripts-runtime/executors/types.ts]"]
        Harness["eval-harness.ts [src/scripts-runtime/eval-harness.ts]"]
        DB["scripts table [src/be/scripts/db.ts]"]
    end

    User --> RunRoute
    RunRoute --> DB
    RunRoute --> Loader
    Loader --> Executor
    Executor --> Harness
```
Sources: [src/http/scripts.ts:101-117](), [src/scripts-runtime/loader.ts:57-105](), [src/scripts-runtime/eval-harness.ts:80-134]().

---

## 11.2 Skills System

The Skills System allows for the dynamic installation and hot-reloading of agent capabilities. Skills are defined as `SKILL.md` files (and optional supporting code) that are synchronized to the local filesystems of worker agents, making them immediately available to underlying harnesses like Claude Code, Pi, or Codex.

### Key Features
- **Filesystem Sync**: Automatically writes installed skills to standard harness paths (e.g., `~/.claude/skills/`) [src/be/skill-sync.ts:4-10]().
- **Hot-Reloading**: Uses a signature-based polling mechanism to detect skill changes and refresh them mid-session without requiring a container restart [src/utils/skills-refresh.ts:1-21]().
- **Multi-Harness Support**: Formats and installs skills for multiple providers simultaneously, including Claude, Pi, and Codex [src/be/skill-sync.ts:132-147]().
- **Skill-FS Writer**: A robust utility for managing the physical layout of skills on disk, including cleanup of stale files [src/utils/skill-fs-writer.ts]().

For details, see [Skills System](#11.2).

### Skill Synchronization Architecture
This diagram shows how skills are persisted in the database and projected onto the worker's filesystem.

**Skill Projection Pipeline**
```mermaid
graph LR
    subgraph "Natural Language Space"
        SkillDef["Capability Description (SKILL.md)"]
    end

    subgraph "Code Entity Space"
        SkillDB["skills table [src/be/db.ts]"]
        SyncService["syncSkillsToFilesystem [src/be/skill-sync.ts]"]
        FSWriter["writeSkillsToFilesystem [src/utils/skill-fs-writer.ts]"]
        WorkerRefresh["refreshSkillsIfChanged [src/utils/skills-refresh.ts]"]
        ClaudeDir["~/.claude/skills/"]
    end

    SkillDef --> SkillDB
    SkillDB --> SyncService
    SyncService --> FSWriter
    WorkerRefresh -- "Polls Signature" --> SyncService
    FSWriter --> ClaudeDir
```
Sources: [src/be/skill-sync.ts:33-58](), [src/utils/skills-refresh.ts:39-107](), [src/utils/skill-fs-writer.ts]().

---

## 11.3 Seed Scripts and Templates

To accelerate deployment, the system includes a library of **Seed Scripts** and **Templates**. These are pre-defined scripts and skill configurations that provide common utility functions and agent behaviors out-of-the-box.

### Categories
- **Official Templates**: Standardized scripts for common operations like auditing logs or evaluating memory performance.
- **Compound Insights**: Complex scripts that aggregate data across multiple agents or tasks to provide high-level summaries.
- **Schedule Health**: Scripts designed to run as recurring tasks to monitor the status of the swarm.
- **Template Registry**: A central catalog within the database that manages versioning and updates for these seed materials.

For details, see [Seed Scripts and Templates](#11.3).

| Feature | Scripts | Skills |
| :--- | :--- | :--- |
| **Primary Use** | Task-specific logic / Workflows | Persistent agent capabilities |
| **Runtime** | Sandboxed TypeScript (Bun) | Harness-native (Claude/Pi/etc.) |
| **Storage** | `scripts` table [src/be/scripts/db.ts]() | `skills` table [src/be/db.ts]() |
| **Hot-Reload** | Immediate (on run) | Per-task refresh [src/utils/skills-refresh.ts]() |

Sources: [src/be/scripts/db.ts:144-171](), [src/be/db.ts:19](), [src/utils/skills-refresh.ts:1-9]().

---

