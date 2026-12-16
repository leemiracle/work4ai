<!-- source: DeepWiki mcp.deepwiki.com · repo SubmitGame/awesome-decomp-games · extra page Exclusion & Drop Logic · fetched 2026-11-16 -->

# Exclusion & Drop Logic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/dropped.json](data/dropped.json)
- [data/overrides.json](data/overrides.json)

</details>



## Purpose and Scope

The exclusion and drop logic subsystem of `awesome-decomp-games` is responsible for filtering out low-quality entries, forks, dead links, and repositories that fail to meet source-specific popularity thresholds. Executed during the build phase [2.3](), this subsystem ensures that only active, legitimate, and substantial decompilations, static recompilations, source ports, and browser ports make it into the final published dataset (`data/games.json`) while maintaining a comprehensive audit log (`data/dropped.json`) of all rejected candidates.

Sources: `data/dropped.json:1-224`(), `data/overrides.json:1-80`()

---

## Rejection Criteria & Source-Specific Star Thresholds

The pipeline applies strict, tiered filtering rules depending on where an entry was ingested from (e.g., automated discovery sources like Quiver, Unbaked, PortsDR, or `recomp.fyi`). Entries failing these conditions are immediately pruned from the active candidate pool and appended to the drop ledger with a specific reason string.

The primary rejection vectors include:
1. **Source-Specific Star Thresholds & Origin Filters**:
   - **Quiver-sourced entries**: Rejected if star counts fall below 100 stars (`"quiver-only, <100 stars"`). [data/dropped.json:6]()
   - **Game Remakes**: Entries from sources like `awesome-game-remakes` require a minimum of 20 stars (`"awesome-game-remakes-only, <20 stars"`). [data/dropped.json:36]()
   - **Recomp.fyi-sourced entries**: Rejected if under 10 stars or identified as a fork (`"recomp.fyi-only, <10 stars or fork"`). [data/dropped.json:102]()
   - **Unbaked-sourced entries**: Rejected if under 10 stars, a fork, or hosted off-GitHub (`"unbaked-only, <10 stars, fork or not on GitHub"`). [data/dropped.json:180]()

2. **HTTP Health Status**:
   - Links returning non-200 HTTP status codes (such as `404 Not Found`) are classified as dead links (`"dead link"`). [data/dropped.json:120]()

3. **Manual Curation & Exclusion Lists**:
   - Repositories and URLs explicitly blacklisted via `data/overrides.json` under the `exclude` key are unconditionally filtered out. [data/overrides.json:2-80]()

### Drop Reason Matrix

| Drop Reason Category | Condition / Threshold | Example Entry | Source Citation |
| :--- | :--- | :--- | :--- |
| `quiver-only, <100 stars` | Ingested via Quiver with `< 100` GitHub stars | `007: Agent Under Fire` | `data/dropped.json:6`() |
| `awesome-game-remakes-only, <20 stars` | Ingested via remakes list with `< 20` stars | `2004scape` | `data/dropped.json:36`() |
| `recomp.fyi-only, <10 stars or fork` | Ingested via recomp.fyi with `< 10` stars or fork flag | `Advance Wars: Days of Ruin` | `data/dropped.json:102`() |
| `unbaked-only, <10 stars, fork or not on GitHub` | Ingested via unbaked list under criteria | `Amnesia: The Dark Descent` | `data/dropped.json:180`() |
| `dead link` | HTTP status code != 200 (e.g., 404) | `aeon` | `data/dropped.json:120`() |

Sources: `data/dropped.json:1-224`()

---

## Manual Overrides (`data/overrides.json`)

The `data/overrides.json` file controls manual curation bypasses. The `exclude` array contains explicit URLs (both GitHub repositories and web domains) that are systematically dropped regardless of their upstream discovery or star counts.

```json
{
 "exclude": [
  "https://github.com/endless-sky/endless-sky",
  "https://github.com/Anuken/Mindustry",
  "https://github.com/ClassiCube/ClassiCube",
  "https://github.com/ZDoom/gzdoom",
  "https://github.com/mgba-emu/mgba"
 ],
 "set": {
  ...
 }
}
```

Sources: `data/overrides.json:1-80`()

---

## The Audit Log (`data/dropped.json`)

Every item filtered out during the build and collection phases is recorded in `data/dropped.json`. This file acts as an immutable audit log, preserving the title, target URL, HTTP status code at time of check, and the exact drop rationale.

```mermaid
title "Exclusion Data Flow Architecture"
graph TD
    subgraph "Natural Language & Upstream Sources"
        A["Quiver API"] --> C["collect.py / enrich.py"]
        B["recomp.fyi"] --> C
    end

    subgraph "Code Entity Space"
        C --> D["scripts/build.py"]
        E["data/overrides.json"] --> D
        D -->|"Check Stars & Status"| F{{"Evaluate Criteria"}}
        F -->|Passes All Checks| G["data/games.json"]
        F -->|Fails Threshold / Dead| H["data/dropped.json"]
    end
```

Sources: `data/dropped.json:1-224`(), `data/overrides.json:1-80`()

---

## Detailed Drop Evaluation Logic

```mermaid
title "Drop Evaluation State Machine"
graph TD
    Start["Candidate Entry"] --> CheckOverride["Check data/overrides.json exclude"]
    CheckOverride -->|Matched| DropOverride["Drop: Manual Exclude"]
    CheckOverride -->|Not Matched| CheckLink["Verify HTTP Status"]
    
    CheckLink -->|Status != 200| DropDead["Drop: dead link"]
    CheckLink -->|Status == 200| CheckSource["Evaluate Source Origin"]
    
    CheckSource -->|quiver & stars < 100| DropQuiver["Drop: quiver-only, <100 stars"]
    CheckSource -->|remakes & stars < 20| DropRemakes["Drop: awesome-game-remakes-only, <20 stars"]
    CheckSource -->|recomp.fyi & stars < 10 or fork| DropRecomp["Drop: recomp.fyi-only, <10 stars or fork"]
    CheckSource -->|unbaked & conditions met| DropUnbaked["Drop: unbaked-only, <10 stars, fork or not on GitHub"]
    
    CheckSource -->|Passes All Thresholds| Keep["Retain in games.json"]
```

Sources: `data/dropped.json:1-185`(), `data/overrides.json:1-80`()

---

