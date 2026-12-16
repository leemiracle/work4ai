<!-- source: DeepWiki mcp.deepwiki.com · repo danielmiessler/LifeOS · extra page Install Tools — TypeScript Deployment Engine · fetched 2026-11-19 -->

# Install Tools — TypeScript Deployment Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LifeOS/Tools/DeployComponents.ts](LifeOS/Tools/DeployComponents.ts)
- [LifeOS/Tools/DeployCore.ts](LifeOS/Tools/DeployCore.ts)
- [LifeOS/Tools/DetectEnv.ts](LifeOS/Tools/DetectEnv.ts)
- [LifeOS/Tools/ImportPrevious.ts](LifeOS/Tools/ImportPrevious.ts)
- [LifeOS/Tools/InstallEngine.ts](LifeOS/Tools/InstallEngine.ts)
- [LifeOS/Tools/InstallHooks.ts](LifeOS/Tools/InstallHooks.ts)
- [LifeOS/Tools/InstallSettings.ts](LifeOS/Tools/InstallSettings.ts)
- [LifeOS/Tools/LinkUser.ts](LifeOS/Tools/LinkUser.ts)
- [LifeOS/Tools/Migrate.ts](LifeOS/Tools/Migrate.ts)
- [LifeOS/Tools/ScaffoldUser.ts](LifeOS/Tools/ScaffoldUser.ts)
- [LifeOS/Tools/ScanConflicts.ts](LifeOS/Tools/ScanConflicts.ts)
- [LifeOS/Tools/SeedPulse.ts](LifeOS/Tools/SeedPulse.ts)
- [LifeOS/Tools/SystemTrees.ts](LifeOS/Tools/SystemTrees.ts)
- [LifeOS/Tools/Uninstall.ts](LifeOS/Tools/Uninstall.ts)
- [LifeOS/Tools/lib/atomic-write.ts](LifeOS/Tools/lib/atomic-write.ts)
- [LifeOS/Tools/lib/claude-dir.ts](LifeOS/Tools/lib/claude-dir.ts)
- [LifeOS/Tools/lib/env-expand.ts](LifeOS/Tools/lib/env-expand.ts)
- [LifeOS/Tools/lib/exec-allow.ts](LifeOS/Tools/lib/exec-allow.ts)
- [LifeOS/Tools/lib/migrations.ts](LifeOS/Tools/lib/migrations.ts)
- [LifeOS/Tools/lib/skill-config.ts](LifeOS/Tools/lib/skill-config.ts)

</details>



The LifeOS Install Tools are a suite of TypeScript utilities located in `LifeOS/Tools/` that manage the end-to-end deployment of the system. They transition the environment from a "bare-machine" state to a fully functional LifeOS installation. The engine is designed for idempotency, safety, and transparency, utilizing a phased pipeline that supports both `dry-run` (default) and `--apply` modes.

## Phased Deployment Pipeline

The installation process is divided into discrete steps to ensure that prerequisites are met before destructive or complex operations occur.

| Step | Tool | Responsibility |
| :--- | :--- | :--- |
| 1 | `DetectEnv.ts` | Probes OS, harness (Claude Code/Hermes), and existing installation state. [LifeOS/Tools/InstallEngine.ts:79-81]() |
| 2 | `ScanConflicts.ts` | Identifies API key providers, skill name collisions, and pre-existing hooks. [LifeOS/Tools/ScanConflicts.ts:3-6]() |
| 3 | `Migrate.ts` | Brings an older install's `USER` tree to the shape the current release reads by applying migrations. [LifeOS/Tools/Migrate.ts:3-5]() |
| 4 | `InstallSettings.ts` | Merges `settings.system.json` into the harness `settings.json` with env expansion. [LifeOS/Tools/InstallSettings.ts:4-10]() |
| 4.5 | `DeployCore.ts` | Lays down the functional skills library and the `LIFEOS` runtime tree. [LifeOS/Tools/DeployCore.ts:3-6]() |
| 5 | `ScaffoldUser.ts` | Copies the `USER` template tree into the data home (e.g., `~/.config/LIFEOS/USER`). [LifeOS/Tools/ScaffoldUser.ts:10-15]() |
| 6 | `LinkUser.ts` | Establishes the system/user separation by symlinking `LIFEOS/USER` to the data home. [LifeOS/Tools/LinkUser.ts:10-15]() |
| 7 | `InstallHooks.ts` | Additively merges hook definitions into `settings.json` and deploys hook scripts. [LifeOS/Tools/InstallHooks.ts:3-7]() |
| 7.5 | `DeployComponents.ts` | Opt-in deployment of background services (Pulse, Statusline, etc.) and launchd jobs. [LifeOS/Tools/DeployComponents.ts:3-7]() |
| 8 | `ActivateImports.ts` | Uncomments `@LIFEOS` imports in `CLAUDE.md` once targets are verified to exist. [LifeOS/Tools/CLAUDE.md:1-1]() |
| Update | `OverlaySystem.ts` | Refreshes system-owned files (skills, tools, rules) that already exist. [LifeOS/Tools/SystemTrees.ts:1-1]() |
| Final | `SeedPulse.ts` | Regenerates derived artifacts (`PRINCIPAL_TELOS.md`) to populate the Pulse data plane. [LifeOS/Tools/SeedPulse.ts:10-16]() |

The `InstallAll.help.md` document outlines the full `fresh` and `upgrade` chains, which orchestrate these individual tools. For a fresh install, the chain is: `InstallSettings` → `DeployCore` → `ScaffoldUser` → `LinkUser` → `InstallHooks` → `DeployComponents` → `ActivateImports` → `RenderIdentity` → `Migrate` → core services. [LifeOS/Tools/InstallAll.help.md:25]() For an upgrade, the chain includes `Migrate --mark-from` and `OverlaySystem` earlier in the process. [LifeOS/Tools/InstallAll.help.md:27]()

Sources: [LifeOS/Tools/InstallAll.help.md:25-29](), [LifeOS/Tools/DetectEnv.ts:3-5](), [LifeOS/Tools/ScanConflicts.ts:3-6](), [LifeOS/Tools/InstallSettings.ts:4-10](), [LifeOS/Tools/DeployCore.ts:3-6](), [LifeOS/Tools/ScaffoldUser.ts:10-15](), [LifeOS/Tools/LinkUser.ts:10-15](), [LifeOS/Tools/InstallHooks.ts:3-7](), [LifeOS/Tools/DeployComponents.ts:3-7](), [LifeOS/Tools/CLAUDE.md:1-1](), [LifeOS/Tools/SystemTrees.ts:1-1](), [LifeOS/Tools/SeedPulse.ts:10-16](), [LifeOS/Tools/Migrate.ts:3-5]()

## Core Implementation: InstallEngine.ts

`InstallEngine.ts` serves as the shared logic provider for the deployment suite. It handles environment detection, filesystem operations, and safety guards across all tools.

### Environment & Harness Detection
The engine identifies the "harness" (the environment hosting LifeOS) by checking for specific binaries and configuration directories on the `PATH` and in `$HOME`. Supported harnesses include `claude-code`, `opencode`, `hermes`, `cursor`, and `openclaw`. [LifeOS/Tools/InstallEngine.ts:37-37](), [LifeOS/Tools/InstallEngine.ts:128-154]() The `detectOS` function identifies the operating system, architecture, and version. [LifeOS/Tools/InstallEngine.ts:93-110]() The `detectTool` function checks for the presence and version of external tools like `bun` and `git`. [LifeOS/Tools/InstallEngine.ts:111-117]()

### Dev-Tree Safety Guard
To prevent developers from accidentally mutating their own source repository, `refuseDevInstallWrites` checks if the current execution is within a development tree. [LifeOS/Tools/InstallEngine.ts:16-16]() If detected, mutation tools will refuse to run unless the `--allow-dev` flag is explicitly provided. [LifeOS/Tools/DeployCore.ts:12-13](), [LifeOS/Tools/DeployComponents.ts:26-27]()

### Natural Language to Code Entity Space: Environment & Conflict Probes

Title: "Mapping Environment and Conflict Analysis Intent to InstallEngine Functions"

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Is Bun installed?'"]
        B["'Where is Claude Code?'"]
        C["'Are there name collisions?'"]
        D["'Is this a development tree?'"]
    end

    subgraph "Code Entity Space"
        Dt["detectTool('bun', 'bun --version')"]
        Dh["detectHarness(home)"]
        Sc["scanSkillCollisions(skillsDir)"]
        Rd["refuseDevInstallWrites(configRoot, files, allowDev)"]
        
        A --> Dt
        B --> Dh
        C --> Sc
        D --> Rd
        
        Dt -- "ToolInfo" --> Ed["EnvDetection"]
        Dh -- "HarnessInfo" --> Ed
        Sc -- "SkillCollision[]" --> Cr["ConflictReport"]
        Rd -- "boolean" --> Ed
        Ed --> Cr
    end
```

Sources: [LifeOS/Tools/InstallEngine.ts:111-117](), [LifeOS/Tools/InstallEngine.ts:128-154](), [LifeOS/Tools/ScanConflicts.ts:50-62](), [LifeOS/Tools/InstallEngine.ts:16-16](), [LifeOS/Tools/DeployCore.ts:12-13](), [LifeOS/Tools/DeployComponents.ts:26-27]()

## Filesystem Operations and Safety

### Atomic Writes
LifeOS uses a vendored `atomic-write.ts` utility for all critical configuration updates (like `settings.json`). This ensures that a process crash or disk failure mid-write does not leave the user with a corrupted or empty file by writing to a temporary file first and then using an atomic rename. [LifeOS/Tools/lib/atomic-write.ts:1-40]()

### Idempotency vs. Overlays
The engine uses two distinct contracts for file deployment:
1.  **Additive (`copyMissing`):** Used by `DeployCore.ts` and `ScaffoldUser.ts`. It writes only when the destination is absent, ensuring it never clobbers user customizations. [LifeOS/Tools/DeployCore.ts:10-12](), [LifeOS/Tools/InstallEngine.ts:28-29]()
2.  **Overlay (`OverlaySystem.ts`):** Used during updates to refresh system-owned files (e.g., `LIFEOS/ALGORITHM`). It overwrites existing files if they differ in bytes, but skips user-owned directories like `USER/` and `MEMORY/`. [LifeOS/Tools/SystemTrees.ts:1-1]()

### The Symlink Contract
`LinkUser.ts` establishes the system/user separation contract. It ensures that the `<configRoot>/LIFEOS/USER` directory is a symlink to a location outside the harness tree (defaulting to `~/.config/LIFEOS/USER`). [LifeOS/Tools/LinkUser.ts:10-15]() It includes a safety check to prevent "self-linking" where the target would resolve back into the source tree. [LifeOS/Tools/LinkUser.ts:70-75]()

### Natural Language to Code Entity Space: Deployment Operations

Title: "Mapping Configuration, Symlink, and System Overlay Intents to Deployment Functions"

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["'Expand home path in settings'"]
        NL2["'Link user directory securely'"]
        NL3["'Refresh system files without losing user work'"]
        NL4["'Import data from previous install'"]
    end

    subgraph "Code Entity Space"
        CE1["expandEnvValue(value, home, configRoot)"]
        CE2["setupUserSeparation(configRoot, configDir)"]
        CE3["overlayTree(src, dst, what, apply)"]
        CE4["importPrevious(opts)"]

        NL1 --> CE1
        NL2 --> CE2
        NL3 --> CE3
        NL4 --> CE4

        CE1 --> RES1["InstallSettings.ts"]
        CE2 --> RES2["LinkUser.ts"]
        CE3 --> RES3["OverlaySystem.ts"]
        CE4 --> RES4["ImportPrevious.ts"]
    end
```

Sources: [LifeOS/Tools/lib/atomic-write.ts:1-40](), [LifeOS/Tools/DeployCore.ts:10-12](), [LifeOS/Tools/SystemTrees.ts:1-1](), [LifeOS/Tools/LinkUser.ts:10-15](), [LifeOS/Tools/LinkUser.ts:70-75](), [LifeOS/Tools/InstallSettings.ts:46-54](), [LifeOS/Tools/ImportPrevious.ts:3-8]()

## Deployment Execution Logic

### Phased Deployment Flow

Title: "Phased Deployment Execution Flow"

```mermaid
graph LR
    subgraph "Phase 1: Discovery & Migration"
        DET["DetectEnv.ts"] --> SCAN["ScanConflicts.ts"]
        SCAN --> MIG["Migrate.ts"]
    end

    subgraph "Phase 2: Core Deployment"
        MIG --> SET["InstallSettings.ts"]
        SET --> CORE["DeployCore.ts"]
        CORE --> SCAF["ScaffoldUser.ts"]
        SCAF --> LINK["LinkUser.ts"]
    end

    subgraph "Phase 3: Integration"
        LINK --> HOOK["InstallHooks.ts"]
        HOOK --> COMP["DeployComponents.ts"]
        COMP --> ACT["ActivateImports.ts"]
        ACT --> SEED["SeedPulse.ts"]
    end
```

Sources: [LifeOS/Tools/DetectEnv.ts:3-5](), [LifeOS/Tools/DeployCore.ts:3-6](), [LifeOS/Tools/LinkUser.ts:10-15](), [LifeOS/Tools/SeedPulse.ts:10-16](), [LifeOS/Tools/Migrate.ts:3-5]()

### Component Deployment Detail
`DeployComponents.ts` handles the installation of background services and opt-in enhancements. It distinguishes between two types of components:
1.  **Non-launchd:** `statusline`, `tooltips`, `spinnerverbs`, `agents`, `commands`, `workflows`, `helm`, `automode`. These involve merging settings and copying files. [LifeOS/Tools/DeployComponents.ts:56-56]()
2.  **Launchd Services:** `pulse`, `worksweep`, `derivedsync`, and others defined in `Services.ts`. Deployment for these is delegated to `Services.ts` via `deployViaServices`. [LifeOS/Tools/DeployComponents.ts:10-11](), [LifeOS/Tools/DeployComponents.ts:121-127]() The list of launchd components is dynamically loaded from `Services.ts` to ensure it's always current. [LifeOS/Tools/DeployComponents.ts:115-130]()

### Settings Expansion
`InstallSettings.ts` performs a critical transformation during deployment: it expands leading environment variables (e.g., `$HOME`, `~`) into absolute paths within the `env` block of `settings.json`. [LifeOS/Tools/InstallSettings.ts:46-54]() This is necessary because some harnesses do not perform shell expansion on `settings.json` values, which would otherwise result in literal `$HOME/` directories being created on disk. [LifeOS/Tools/InstallSettings.ts:4-10]()

### ImportPrevious.ts
The `ImportPrevious.ts` tool facilitates migrating user data from older LifeOS installations or backups into a fresh install. [LifeOS/Tools/ImportPrevious.ts:3-5]() It intelligently recognizes various source shapes (`config-root`, `pai-config-root`, `data-home`, `user-tree`) and only fills missing files, never overwriting existing content. [LifeOS/Tools/ImportPrevious.ts:15-22]() It also handles `.env` files, copying them only if the new install lacks one, and reports key names that are missing in the new environment. [LifeOS/Tools/ImportPrevious.ts:24-28]() The tool skips harness state, caches, dependencies, and other non-user-specific files. [LifeOS/Tools/ImportPrevious.ts:30-32]()

Sources: [LifeOS/Tools/DeployComponents.ts:10-11](), [LifeOS/Tools/DeployComponents.ts:56-56](), [LifeOS/Tools/DeployComponents.ts:115-130](), [LifeOS/Tools/InstallSettings.ts:4-10](), [LifeOS/Tools/InstallSettings.ts:46-54](), [LifeOS/Tools/ImportPrevious.ts:3-5](), [LifeOS/Tools/ImportPrevious.ts:15-22](), [LifeOS/Tools/ImportPrevious.ts:24-28](), [LifeOS/Tools/ImportPrevious.ts:30-32]()

---

