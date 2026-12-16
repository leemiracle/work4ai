<!-- source: DeepWiki mcp.deepwiki.com · repo danielmiessler/LifeOS · extra page Workflows — Setup, Interview, Update & Uninstall · fetched 2026-11-19 -->

# Workflows — Setup, Interview, Update & Uninstall

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LifeOS/Intents/Interview.md](LifeOS/Intents/Interview.md)
- [LifeOS/Intents/Report.md](LifeOS/Intents/Report.md)
- [LifeOS/Intents/Setup.md](LifeOS/Intents/Setup.md)
- [LifeOS/Intents/Uninstall.md](LifeOS/Intents/Uninstall.md)
- [LifeOS/Intents/Update.md](LifeOS/Intents/Update.md)
- [LifeOS/Setup.md](LifeOS/Setup.md)
- [LifeOS/Tools/Report.ts](LifeOS/Tools/Report.ts)
- [LifeOS/Workflows/Update.md](LifeOS/Workflows/Update.md)

</details>



This page documents the four Markdown-guided workflows located in `LifeOS/Intents/`. These workflows govern the full lifecycle of a LifeOS installation, structured around a two-phase onboarding pipeline (Logistics then Meaning) alongside automated maintenance and removal procedures.

Sources: [LifeOS/Intents/Setup.md:1-3](), [LifeOS/Intents/Interview.md:1-3](), [LifeOS/Intents/Update.md:1-3](), [LifeOS/Intents/Uninstall.md:1-3]()

---

## The Two-Phase Lifecycle & Architecture

LifeOS deployment is split into two distinct phases to separate technical system integration from personal identity capture [LifeOS/Intents/Setup.md:1-3](), [LifeOS/Intents/Interview.md:1-3]().

1.  **Phase 1: Setup (`Setup.md`)** — The "logistics" half. Wires LifeOS into the host environment, installs the core runtime, deploys system overlays, and configures harness integration [LifeOS/Intents/Setup.md:1-3]().
2.  **Phase 2: Interview (`Interview.md`)** — The "meaning" half. Runs immediately after Setup to capture the user's Principal Identity and TELOS (mission, goals, beliefs), seeding the Pulse dashboard with live data [LifeOS/Intents/Interview.md:1-3]().

### Onboarding Data Flow

**Title: "Onboarding Data Flow"**
```mermaid
graph TD
    subgraph "Phase 1: Setup.md (Logistics)"
        A["Confirm Setup ran (check LIFEOS_CONFIG.toml)"] --> B["Hand off to Skill('Interview')"]
    end

    subgraph "Phase 2: Interview.md (Meaning)"
        B --> C["Skill('Interview') Phase0Setup (DA name, voice, principal identity)"]
        C --> D["Skill('Interview') ContextCheckin (TELOS current/ideal state)"]
        D --> E["bun Tools/RenderIdentity.ts --apply --strict"]
        E --> F["bun Tools/SeedPulse.ts --apply"]
    end

    F --> G["PulseDashboard (localhost:31337)"]
```
Sources: [LifeOS/Intents/Interview.md:21-28]()

---

## Setup — System Integration (Phase 1)

The `Setup.md` workflow runs first to integrate LifeOS into the user's machine [LifeOS/Intents/Setup.md:1-3](). It implements a two-tier model separating core requirements from optional enhancements [LifeOS/Intents/Setup.md:27-32]().

### Two-Tier Deployment Model
*   **LifeOS Core (Mandatory)**: Deploys the system prompt + base settings + `CLAUDE.md`/identity, the skills library and the LIFEOS runtime (Algorithm, documentation, tools, statusline, version, user-templates) deployed by `DeployCore` (step 4.5), and the `lifeos` launch command [LifeOS/Intents/Setup.md:29-30](). Declining means not installing LifeOS at all [LifeOS/Intents/Setup.md:30]().
*   **Enhancements (À la Carte)**: Hooks, statusline, tool tips, spinner verbs, agents, commands, workflows, Helm, Pulse, launchd jobs. All install by default, but the user may decline any by name [LifeOS/Intents/Setup.md:31-32](). Each is independently deployable, idempotent, and reversible [LifeOS/Intents/Setup.md:32]().

### Natural Language to Code Entity Mapping: Setup Integration

**Title: "Setup System Integration Mapping"**
```mermaid
graph LR
    subgraph "Natural Language & Templates"
        T1["CLAUDE.template.md"]
        T2["settings.system.json"]
        T3["install/skills/"]
        T4["LIFEOS_SYSTEM_PROMPT.md"]
    end

    subgraph "Code Entity Space (TypeScript Tools)"
        E1["Tools/DetectEnv.ts"]
        E2["Tools/DeployCore.ts"]
        E3["Tools/InstallSettings.ts"]
        E4["Tools/InstallHooks.ts"]
        E5["Tools/DeployComponents.ts"]
        E6["Tools/ScaffoldUser.ts"]
        E7["Tools/LinkUser.ts"]
        E8["Tools/ActivateImports.ts"]
        E9["Tools/SeedPulse.ts"]
        E10["Tools/OverlaySystem.ts"]
        E11["Tools/Migrate.ts"]
        E12["Tools/ImportPrevious.ts"]
    end

    subgraph "Target Environment"
        R1["CLAUDE.md"]
        R2["settings.json"]
        R3["configRoot/skills/"]
        R4["LIFEOS/USER/"]
        R5["LIFEOS/MEMORY/"]
        R6["LIFEOS_STATE.json"]
    end

    E1 -- "detects environment" --> E2
    E2 -- "deploys core files" --> R1
    E2 -- "deploys core files" --> R3
    E3 -- "installs base settings" --> R2
    E4 -- "installs hooks" --> R2
    E5 -- "deploys enhancements" --> R2
    E6 -- "scaffolds user tree" --> R4
    E7 -- "links user data" --> R4
    E7 -- "links user data" --> R5
    E8 -- "activates imports" --> R1
    E9 -- "seeds Pulse" --> R6
    E10 -- "overlays system files" --> R1
    E11 -- "migrates user data" --> R4
    E12 -- "imports previous install" --> R4
    E12 -- "imports previous install" --> R5
```
Sources: [LifeOS/Intents/Setup.md:27-32]()

Sources: [LifeOS/Intents/Setup.md:1-68]()

---

## Interview — TELOS Onboarding (Phase 2)

The `Interview.md` workflow executes immediately after setup as a peer conversation to capture principal identity and TELOS state, culminating in state generation for Pulse [LifeOS/Intents/Interview.md:3-24]().

### Key Implementation Steps
*   **Confirm Setup Ran**: Checks for the presence of `LIFEOS/USER/CONFIG/LIFEOS_CONFIG.toml` and ensures all writes are `existsSync`-guarded [LifeOS/Intents/Interview.md:21]().
*   **Hand off to Interview Skill**: Invokes `Skill("Interview")`. This skill's `Phase0Setup` captures DA name, voice, and principal identity, while `ContextCheckin` captures TELOS state [LifeOS/Intents/Interview.md:22]().
*   **Render Identity**: Executes `bun Tools/RenderIdentity.ts --apply --strict` to replace scaffold placeholders with real names. An exit code of 0 indicates success [LifeOS/Intents/Interview.md:23]().
*   **Seed Pulse**: Runs `bun Tools/SeedPulse.ts` (dry-run first, then `--apply`) to write `LIFEOS_STATE.json` and regenerate `PRINCIPAL_TELOS.md` [LifeOS/Intents/Interview.md:24]().

### Natural Language to Code Entity Mapping: Interview Seeding

**Title: "Interview Seeding Mapping"**
```mermaid
graph LR
    subgraph "Natural Language Space (Markdown)"
        I["Intents/Interview.md"]
        S["Skill('Interview')"]
        P0S["Phase0Setup"]
        CCI["ContextCheckin"]
    end

    subgraph "Code Entity Space (TypeScript Tools)"
        RI["Tools/RenderIdentity.ts"]
        SP["Tools/SeedPulse.ts"]
    end

    subgraph "System State (Files)"
        LC["LIFEOS/USER/CONFIG/LIFEOS_CONFIG.toml"]
        LS["LIFEOS_STATE.json"]
        PT["PRINCIPAL_TELOS.md"]
    end

    I -- "orchestrates" --> S
    S -- "captures DA name, voice, principal identity" --> P0S
    S -- "captures TELOS current/ideal state" --> CCI
    P0S -- "writes to" --> LC
    CCI -- "writes to" --> LC
    I -- "invokes after skill" --> RI
    RI -- "reads from" --> LC
    RI -- "updates placeholders in" --> LC
    I -- "invokes after RenderIdentity" --> SP
    SP -- "reads from" --> LC
    SP -- "writes to" --> LS
    SP -- "writes to" --> PT
```
Sources: [LifeOS/Intents/Interview.md:21-28]()

---

## Update — Idempotent Maintenance

The `Update.md` workflow brings an existing installation up to date without destroying user modifications [LifeOS/Intents/Update.md:1-3]().

### Pipeline Execution
1.  **DetectEnv**: Runs `bun Tools/DetectEnv.ts`. If `isDevTree` is true, the update process stops, as the source repository updates via git [LifeOS/Intents/Update.md:28]().
2.  **Release Check**: Compares the installed version (from `<configRoot>/LIFEOS/VERSION`) with the latest version from GitHub's releases API (`https://api.github.com/repos/<LIFEOS_REPO>/releases/latest`). If already current, it reports and exits [LifeOS/Intents/Update.md:29-33]().
3.  **Fetch Newer Payload**: If behind, it runs the shipped bootstrap (`install.sh`) to fetch the newer payload. This replaces the LifeOS skill directory and backs up the prior one [LifeOS/Intents/Update.md:34]().
4.  **Run Update Chain**: Executes `bun Tools/InstallAll.ts --yes --json --config-root <configRoot>` from the newly placed skill directory. This command runs several legs:
    *   **Re-overlay system**: Refreshes system-owned files (`Tools/SystemTrees.ts`, `CLAUDE.md`, system prompt, `settings.system.json`), backing up differing files [LifeOS/Intents/Update.md:38.a]().
    *   **Re-merge hooks**: Runs `bun Tools/InstallHooks.ts --apply` for Claude Code installs with existing LifeOS hook registrations [LifeOS/Intents/Update.md:38.b]().
    *   **Scaffold new USER templates**: `bun Tools/ScaffoldUser.ts --apply` adds new template files without overwriting user files [LifeOS/Intents/Update.md:38.c]().
    *   **Schedule statusline refresher**: `bun Tools/DeployComponents.ts --refresh-statusline --apply` [LifeOS/Intents/Update.md:38.d]().
    *   **Re-activate imports**: `bun Tools/ActivateImports.ts --apply` for newly shipped identity import lines [LifeOS/Intents/Update.md:38.e]().
    *   **Migrate USER data**: `bun Tools/Migrate.ts --config-root <configRoot> --apply` runs ledger migrations newer than the install's version [LifeOS/Intents/Update.md:38.f]().

### Update Decision Tree

**Title: "Update Path Decision Tree"**
```mermaid
graph TD
    S["bun Tools/DetectEnv.ts"] --> V{"Release Check (Installed vs. Latest GitHub)"}
    V -- "Already Current" --> X["Report 'already current' & Exit"]
    V -- "Behind" --> F["Fetch Newer Payload (bash install.sh)"]
    F --> I["bun Tools/InstallAll.ts --yes --json"]
    I -- "Leg a: Re-overlay system" --> O["Tools/OverlaySystem.ts"]
    I -- "Leg b: Re-merge hooks" --> H["Tools/InstallHooks.ts"]
    I -- "Leg c: Scaffold new USER templates" --> SC["Tools/ScaffoldUser.ts"]
    I -- "Leg d: Schedule statusline refresher" --> D["Tools/DeployComponents.ts"]
    I -- "Leg e: Re-activate imports" --> A["Tools/ActivateImports.ts"]
    I -- "Leg f: Migrate USER data" --> M["Tools/Migrate.ts"]
    M --> Doc["bun <configRoot>/LIFEOS/TOOLS/Doctor.ts"]
```
Sources: [LifeOS/Intents/Update.md:28-48]()

---

## Report — Feedback Upstream

The `Report.md` workflow facilitates sending feedback upstream, categorizing it into bugs (issues), bug fixes (issues with diffs, then pull requests), or ideas/questions (discussions) [LifeOS/Intents/Report.md:3-4](). The `Tools/Report.ts` script handles environment collection, probe capture, attestation, redaction, and external calls [LifeOS/Intents/Report.md:4-5]().

### Report Channels and Requirements
*   **Bug (Issue)**: Requires a version, `file:line`, a repro on a clean tree, and a **negative control** (proof the check goes red on the unpatched install) [LifeOS/Intents/Report.md:5-6]().
*   **Bug with Tested Fix (Issue + PR)**: An issue carrying a diff, followed by a pull request. Requires red-before and green-after probes, and the diff must only touch system paths [LifeOS/Intents/Report.md:12]().
*   **Idea, Question, or "Should I upgrade?" (Discussion)**: Filed under categories like `ideas`, `q-a`, `show-and-tell`, or `general` [LifeOS/Intents/Report.md:9]().

### Tool Contract Commands
The `Tools/Report.ts` script provides several commands to manage the reporting process [LifeOS/Intents/Report.md:23-38]():

| Step              | Command

---

