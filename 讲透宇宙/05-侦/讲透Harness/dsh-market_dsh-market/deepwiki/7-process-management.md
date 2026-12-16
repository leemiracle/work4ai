<!-- source: DeepWiki mcp.deepwiki.com · repo dsh-market/dsh-market · page 7 Process Management · fetched 2026-11-13 -->

# Process Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dsh-cli.ts](src/dsh-cli.ts)
- [src/restart.ts](src/restart.ts)
- [src/updates.ts](src/updates.ts)
- [tests/pnpm-behavior.compat.spec.ts](tests/pnpm-behavior.compat.spec.ts)
- [tests/provision.spec.ts](tests/provision.spec.ts)
- [tests/restart.spec.ts](tests/restart.spec.ts)
- [tests/routes.spec.ts](tests/routes.spec.ts)
- [tests/updates.spec.ts](tests/updates.spec.ts)

</details>



The Process Management layer handles the execution of external tools, the lifecycle of the host process itself, and the cross-platform complexities of running Node.js and shell commands on Windows, macOS, and Linux. This layer ensures that plugin installations are robust against environment issues and that the DSH host can be updated or restarted without manual user intervention.

## Process Execution Architecture

All process-level operations are centralized in `src/dsh-cli.ts`. Unlike standard DSH plugins that might use a sandboxed shell service, `dsh-market` executes commands via `node:child_process` to ensure it has the necessary permissions to modify the profile's `node_modules` and `package.json` [src/dsh-cli.ts:6-8]().

### Cross-Platform Compatibility
The system handles Windows-specific execution hurdles, such as `.cmd` shims, by routing through `cmd.exe /d /s /c` when necessary [src/dsh-cli.ts:85-105](). On macOS, it automatically injects common binary paths (like Homebrew and Corepack) into the `PATH` environment variable to compensate for minimal environments inherited from the Finder/Dock [src/dsh-cli.ts:22-47]().

**Natural Language to Code Entity Space: Execution Flow**

```mermaid
graph TD
    subgraph "Process Spawning"
        A["User Action (Install/Update)"] --> B["runDshPlugin"]
        B --> C["dshArgv()"]
        C --> D["spawnShim()"]
    end

    subgraph "Platform Handling"
        D -- "Windows" --> E["winCmdShim / cmdCommandLine"]
        D -- "POSIX" --> F["Direct spawn"]
    end

    subgraph "Code Entities"
        B["src/dsh-cli.ts: runDshPlugin"]
        C["src/dsh-cli.ts: dshArgv"]
        D["src/dsh-cli.ts: spawnShim"]
        E["src/dsh-cli.ts: quoteCmdArg"]
    end
```
*Sources: [src/dsh-cli.ts:55-124]()*

---

## pnpm Execution & Compatibility
Plugin management relies heavily on `pnpm`. The market implements a sophisticated retry loop and failure classification system to handle version drifts between `pnpm` v9, v10, and v11.

*   **Failure Recovery:** The `withHoistRecovery` mechanism detects specific errors like `ERR_PNPM_PUBLIC_HOIST_PATTERN_DIFF` (caused by switching `pnpm` majors) and automatically runs a full `pnpm install` to repair the `node_modules` structure before retrying the plugin addition [tests/pnpm-behavior.compat.spec.ts:95-116]().
*   **Workspace Injection:** The system automatically detects if the profile is a `pnpm` workspace and injects the `-w` (workspace-root) flag where required by the specific `pnpm` version in use [src/pnpm-compat.ts:17-18]().

For details, see **[pnpm Execution & Compatibility](#7.1)**.

---

## One-Click Restart
To apply non-hot-pluggable changes, the market provides a secure self-restart mechanism. This allows the host to relaunch the exact invocation that booted it.

*   **Security Gate:** The `/dsh-market/restart` endpoint is protected by `trustedRestartRequest`, which enforces same-origin loopback-only access to prevent remote exploitation [src/restart.ts:24-40]().
*   **Detached Handoff:** The process uses a detached helper script that waits for the current process to exit and its port to become free before spawning the replacement [src/restart.ts:120-153]().
*   **Windows Hidden Console:** On Windows, the replacement is wrapped in `powershell -WindowStyle Hidden` to ensure that child processes do not pop up visible console windows [src/restart.ts:79-105]().

For details, see **[One-Click Restart](#7.2)**.

---

## pnpm Provisioning & DSH Desktop
For users without `pnpm` pre-installed, the market offers a one-click provisioning flow. It also supports specialized runtimes for DSH Desktop.

*   **Provisioning Logic:** `provisionPnpm` attempts to enable `pnpm` via Corepack, falling back to a global `npm` installation if necessary [src/dsh-cli.ts:147-148]().
*   **Path Discovery:** After installation, the system dynamically updates `extraPathDirs` so the newly installed `pnpm` is immediately usable without a full host restart [src/dsh-cli.ts:28-33]().
*   **Desktop Integration:** In DSH Desktop environments, the market delegates package operations to the `DesktopPnpmLike` interface, ensuring that installations respect the desktop application's process locks and UI feedback [src/dsh-cli.ts:152-166]().

For details, see **[pnpm Provisioning & DSH Desktop Runtime](#7.3)**.

**Natural Language to Code Entity Space: Restart Logic**

| Concept | Code Entity | File Reference |
| :--- | :--- | :--- |
| **Restart Authorization** | `restartAllowed` | [src/restart.ts:19-21]() |
| **Loopback Security** | `trustedRestartRequest` | [src/restart.ts:24-40]() |
| **Platform Wrapping** | `respawnInvocation` | [src/restart.ts:87-105]() |
| **Handoff Orchestrator** | `scheduleRestart` | [src/restart.ts:120-153]() |
| **CLI Argument Resolver** | `dshArgv` | [src/dsh-cli.ts:112-124]() |

---

## Subsystem Links
- **[pnpm Execution & Compatibility](#7.1)**: Deep dive into the `withHoistRecovery` loop and `pnpm` version matrix.
- **[One-Click Restart](#7.2)**: Detailed mechanics of the detached helper and Windows console management.
- **[pnpm Provisioning & DSH Desktop Runtime](#7.3)**: How the market sets up its own environment and integrates with DSH Desktop.

---

