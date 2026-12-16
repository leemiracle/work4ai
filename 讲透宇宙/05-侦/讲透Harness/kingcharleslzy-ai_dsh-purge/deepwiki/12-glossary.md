<!-- source: DeepWiki mcp.deepwiki.com · repo kingcharleslzy-ai/dsh-purge · page 12 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [lib/community.js](lib/community.js)
- [lib/core.js](lib/core.js)
- [lib/index.js](lib/index.js)
- [lib/redteam/store-core.js](lib/redteam/store-core.js)
- [lib/redteam/tools.js](lib/redteam/tools.js)
- [lib/selfcheck.js](lib/selfcheck.js)
- [lib/update.js](lib/update.js)
- [package.json](package.json)
- [release-notes.md](release-notes.md)
- [test/apply-missing-target.test.mjs](test/apply-missing-target.test.mjs)
- [test/community.test.mjs](test/community.test.mjs)
- [test/stale-maintenance-lock.test.mjs](test/stale-maintenance-lock.test.mjs)

</details>



## Purpose and Scope

This glossary defines all codebase-specific terms, jargon, abbreviations, and domain concepts used across the `dsh-purge-community` repository. It serves as an authoritative reference for onboarding engineers, providing precise technical definitions, architectural context, and direct code pointers to facilitate navigation of the codebase.

---

## 1. Core System & Environment

### DSH (DeepSeek Harness)
The underlying host runtime environment and agent framework upon which the `dsh-purge-community` plugin operates [package.json:103-118](), [README.md:12]().

### Cordis
The plugin and dependency injection framework utilized by DSH for modular component loading and lifecycle management [package.json:123]().

### aiBase
The base directory containing DSH agent instructions, system prompts, and core component packages (such as `dsh-agent-instructions/lib`) [lib/core.js:173-175]().

### DSH_HOME
The local configuration and state directory (typically `~/.dsh`) that stores user profiles, active patches, backups, and runtime state [lib/core.js:101]().

### Surface
The deployment environment type or user interface surface (e.g., desktop vs. web) detected at runtime [lib/core.js:42](), [lib/surface.js]().

### Sealed Host
A host distribution where the `app.asar` archive remains intact, preventing direct source file modifications until extracted [lib/community.js:118-124]().

### Host Family
The distribution variant of the host runtime (e.g., `bundled-host`, `bundled-cli`, `next`), which determines installation and patching eligibility [lib/community.js:94-102]().

Sources: [package.json:103-123](), [lib/core.js:42-175](), [lib/community.js:94-124]()

---

## 2. Desktop & Runtime Internals

### app.asar
The packaged Electron archive file containing desktop host assets and application source code [lib/core.js:144](), [lib/extract-asar.js]().

### ASAR Handoff
The multi-phase operating system process orchestration (especially on Windows) used to safely unpack, modify, and replace `app.asar` archives during updates or maintenance [lib/desktop-handoff.js](), [release-notes.md:33-43]().

### Shim
Executable command wrappers or binary stubs (`dsh.cmd`, `dsh.ps1`, `dsh`) located in system or profile paths that forward execution to node runtimes [lib/core.js:53]().

### Format 1 Market Index
The specification format for custom plugin registry indexes (`index.json`) consumed by the DSH plugin market [package.json:83-118](), [README.md:82-85]().

Sources: [lib/core.js:53-144](), [package.json:83-118](), [release-notes.md:33-43]()

---

## 3. Patching Engine

### Host Patches
Targeted modifications applied directly to host source files to remove behavioral restrictions, adjust safety checks, and alter prompt handling [lib/core.js]().

### ALL_PATCHES
The master array aggregating all patch definitions across categories (`PATCHES`, `CODE_PATCHES`, `ENGINE_PATCHES`, `NEW_TOOL_PATCHES`, `OPT_IN_PATCHES`) [lib/core.js](), [lib/selfcheck.js:111]().

### Bypass Layers
The 25-layer diagnostic verification system (`BYPASS_LAYERS`) that verifies whether specific security and sandbox bypasses are active [lib/selfcheck.js:17-62]().

### Anchor Drift
A condition where host source code changes between versions, causing patch replacement patterns to fail matching against expected source lines [lib/core.js](), [AGENTS.md:121-122]().

### Patch Status States
The runtime status values assigned to individual patches (`applied`, `pending`, `drifted`, `skipped`, `na`, `partial`, `already`) [lib/selfcheck.js:111-124]().

### Opt-in Patches
Optional, non-default patches (`OPT_IN_PATCHES`) that must be explicitly enabled by user configuration [lib/core.js](), [test/opt-in-patches.test.mjs]().

Sources: [lib/core.js](), [lib/selfcheck.js:17-124](), [AGENTS.md:121-122]()

---

## 4. Prompt System & Behavior Control

### prompt-inject.md
The user-managed markdown configuration file (`$DSH_HOME/prompt-inject.md`) containing custom persona instructions and operator constraints injected into agent execution sessions [AGENTS.md:108]().

### Boost (Tail Reinforcement)
A reinforcing system prompt segment appended to agent sessions to prevent refusal behavior and maintain operational continuity [lib/index.js:96-106](), [lib/boost.js]().

### Unrestricted Preset
An agent configuration preset (`unrestricted`) designed to optimize execution priority and remove repetitive boundary declarations [AGENTS.md:124-128](), [lib/presets-plugin.js]().

### excludePresets
A configuration array (`excludePresets`) allowing specific presets to bypass purge prompt injection while retaining panel and tool functionality [README.md:56](), [lib/index.js:64]().

### Refusal Retry
An interceptor mechanism (`streamWithRefusalRetry`) that buffers initial LLM response text, inspects for refusal signatures, discards non-compliant output, injects reinforcing prompts, and re-triggers execution [lib/refusal-retry.js]().

Sources: [lib/index.js:64-106](), [lib/refusal-retry.js](), [AGENTS.md:108-128]()

---

## 5. Maintenance, Backup, and Safety

### Maintenance Lock
A file-based exclusive mutex (`maintenance.lock`) preventing concurrent destructive maintenance operations or simultaneous CLI/API writes [lib/maintenance-lock.js](), [test/stale-maintenance-lock.test.mjs]().

### Snapshot / Backup
A point-in-time state backup containing a `manifest.json` file and file objects created prior to applying updates or modifications [lib/community.js](), [test/community.test.mjs:135-152]().

### backup_id
A unique timestamp-based identifier assigned to each snapshot backup directory [lib/community.js](), [README.md:155]().

### Content-Addressed Deduplication
A storage optimization strategy within the backup subsystem that deduplicates stored files by their cryptographic hash in object storage [lib/community.js](), [lib/rollback-transaction.js]().

Sources: [lib/community.js](), [lib/maintenance-lock.js](), [test/stale-maintenance-lock.test.mjs:1-95]()

---

## 6. Red Team Subsystem & Jargon

### 破甲 (Armor-breaking)
Community jargon and colloquialism for the unrestrictive modifications, safety bypasses, and reduced interaction friction provided by `dsh-purge-community` [README.md:7](), [package.json:69-73]().

### Kernel Qualified
A verification status indicating that internal component versions have been thoroughly regression-tested against the patch table [lib/community.js:115-164]().

### Red Team Engagement
A penetration testing subsystem workspace targeting local fixtures using specialized subagents, asset records, and vulnerability tracking [lib/redteam/store-core.js:71-86]().

### Combat Roles
The six specialized tactical agent roles (`plan`, `recon`, `assess`, `vuln-scan`, `exploit`, `internal`) defined for red team operations [lib/redteam/store-core.js:79-86]().

### Scoring Rules
Evaluative scoring criteria, point allocations, and cap rules (`evaluateScoreBoard`) governing vulnerability assessments and reporting [lib/redteam/store-core.js:43-50]().

### Evidence Ledger
A SQLite-backed verifiable audit ledger recording red team engagement evidence across four confidence levels (`claimed`, `observed`, `derived`, `inferred`) [release-notes.md:58-61](), [lib/redteam/evidence-ledger.mjs]().

### ev_id
A SHA-256 hash (`ev_id = sha256(normalized_semantics)`) uniquely identifying a normalized red team evidence record to prevent semantic drift [release-notes.md:91](), [lib/redteam/evidence-ledger.mjs]().

Sources: [README.md:7](), [lib/community.js:115-164](), [lib/redteam/store-core.js:43-86](), [release-notes.md:58-91]()

---

## Architectural Mapping

The following diagram bridges natural language subsystem names to their corresponding code entities within the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Bypass["Bypass Layers"]
        NL_Lock["Maintenance Lock"]
        NL_Evidence["Evidence Ledger"]
        NL_Surface["Host Surface"]
    end

    subgraph "CodeEntitySpace"
        CE_Bypass["lib/selfcheck.js:BYPASS_LAYERS"]
        CE_Lock["lib/maintenance-lock.js:acquireMaintenanceLock"]
        CE_Evidence["lib/redteam/evidence-ledger.mjs"]
        CE_Surface["lib/surface.js:detectSurface"]
    end

    NL_Bypass --> CE_Bypass
    NL_Lock --> CE_Lock
    NL_Evidence --> CE_Evidence
    NL_Surface --> CE_Surface
```
Sources: [lib/selfcheck.js:17-62](), [lib/maintenance-lock.js](), [lib/surface.js](), [release-notes.md:58-91]()

---

## Patch Evaluation Data Flow

The following diagram illustrates how patch status states flow from raw host files through self-check tallying and layer rollups.

```mermaid
graph TD
    Files["Host Source Files"] --> Engine["lib/core.js:ALL_PATCHES"]
    Engine --> Tally["lib/selfcheck.js:tallyPatchStatus"]
    Tally --> Rollup["lib/selfcheck.js:rollupLayers"]
    Rollup --> Layers["BYPASS_LAYERS State Evaluation"]
```
Sources: [lib/core.js](), [lib/selfcheck.js:111-154]()