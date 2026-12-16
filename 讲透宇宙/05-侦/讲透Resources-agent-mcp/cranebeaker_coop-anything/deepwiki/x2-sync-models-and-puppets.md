<!-- source: DeepWiki mcp.deepwiki.com · repo cranebeaker/coop-anything · extra page Sync Models and Puppets · fetched 2026-11-16 -->

# Sync Models and Puppets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [games/command-and-conquer-3/NOTES.md](games/command-and-conquer-3/NOTES.md)
- [games/command-and-conquer-3/README.md](games/command-and-conquer-3/README.md)
- [games/command-and-conquer-3/mission-survey.md](games/command-and-conquer-3/mission-survey.md)
- [games/deus-ex/README.md](games/deus-ex/README.md)
- [games/dungeon-keeper/README.md](games/dungeon-keeper/README.md)
- [games/fallout-new-vegas/README.md](games/fallout-new-vegas/README.md)
- [games/ocarina-of-time/README.md](games/ocarina-of-time/README.md)
- [playbook/how-coop-mods-work.md](playbook/how-coop-mods-work.md)
- [playbook/methods.md](playbook/methods.md)
- [templates/game.md](templates/game.md)

</details>



This page details the synchronization models, remote player representation (puppets), state merge rules, and desync detection mechanisms utilized across single-player co-op conversion projects. It covers the architectural trade-offs between lockstep simulation and host authority, state transaction handling, and automated validation oracles.

Sources: `games/fallout-new-vegas/README.md`, `games/dungeon-keeper/README.md`, `games/command-and-conquer-3/README.md`

---

## 1. Host Authority vs. Lockstep Models

Co-op implementations for single-player engines generally fall into two primary netcode topologies depending on engine architecture: **Lockstep** (common in RTS and grid/turn-based strategy titles) and **Host-Authority State Sync** (common in RPGs and open-world titles).

### Lockstep Architecture
In lockstep systems (such as *Dungeon Keeper* via KeeperFX and *Command & Conquer 3* via SAGE engine modifications), every client runs an identical deterministic simulation loop. Clients transmit local input commands rather than object states. 
- In *Command & Conquer 3*, the engine's internal setup function `prepareForMP_or_Skirmish` is intercepted to preserve campaign map sides and route command streams across multiplayer lobby slots [games/command-and-conquer-3/NOTES.md:59-70]().
- Anti-spoofing checks in the command receive pipeline must be relaxed so that guest player commands targeting the shared campaign side are not dropped by the local execution guard [games/command-and-conquer-3/README.md:61-66]().

### Host-Authority Architecture
In host-authority architectures (such as *Fallout: New Vegas* via `fnv-coop` and *Deus Ex* via `HX`), the host (server) maintains canonical world state, executes core quest logic, and replicates modifications to connected clients.
- In *Fallout: New Vegas*, quest logic runs as stage result scripts inside the master file (`.esm`). The sync core captures the side-effects of a stage execution on the host as a single atomic transaction and applies it on client instances without re-executing the underlying scripts [games/fallout-new-vegas/README.md:25-37]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace:LockstepTopology"
        A1["ClientAInput"] --> B1["CommandQueue"]
        A2["ClientBInput"] --> B1
        B1 --> C1["DeterministicSimulationEngine"]
    end
    subgraph "CodeEntitySpace:HostAuthorityTopology"
        D1["HostProcess"] -->|"ReplicatesState"| E1["SyncCoreTransaction"]
        E1 -->|"AppliesWithoutRe-running"| F1["GuestClient"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 1: Structural comparison between lockstep input distribution and host-authoritative transaction replication.*

Sources: `games/fallout-new-vegas/README.md`, `games/dungeon-keeper/README.md`, `games/command-and-conquer-3/README.md`, `games/command-and-conquer-3/NOTES.md`

---

## 2. Player Puppets (Remote Entity Representation)

Single-player engines are architected around a single local player controller structure linked directly to local inputs, cameras, and UI contexts. Introducing remote co-op players requires spawning "puppets" — secondary entities driven by network packets rather than local hardware input.

- **Puppet Instantiation:** Remote players are instantiated as dedicated pawn or actor subclasses that mirror visual state (position, rotation, equipment, and animation states) while disabling local input processing and AI controller ticks.
- **UnrealScript Replication:** In *Deus Ex*, Unreal Engine 1 packages (`.u`) utilize native client/server replication channels. The co-op conversion (`HX`) leverages built-in server-to-client replication to synchronize player classes and conversation states [games/deus-ex/README.md:27-31]().
- **Index Management:** In framework-driven ports (such as `sm64coopdx` style architectures), global stable identifiers map local player structures (e.g., `gMarioStates[0]`) to distinct network player slots across all connected instances [playbook/how-coop-mods-work.md:30-38]().

Sources: `games/deus-ex/README.md`, `playbook/how-coop-mods-work.md`

---

## 3. State Merge Rules

When state updates arrive asynchronously or across distributed host-client boundaries, deterministic conflict resolution and merge rules are required to prevent data corruption or divergence. 

In engine-agnostic sync layers (such as the `fnv-coop` sync core), state updates are governed by explicit merge operators mapped to data categories:

```mermaid
graph TD
    subgraph "CodeEntitySpace:StateMergePipeline"
        A["IncomingTransactionPacket"] --> B{"EvaluateFieldType"}
        B -->|QuestStage| C["ApplyMaxOperator"]
        B -->|BitfieldFlags| D["ApplyOROperator"]
        B -->|InventoryOrKills| E["ApplyUnionOperator"]
        C --> F["UpdateLocalGameContext"]
        D --> F
        E --> F
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 2: Merge rule evaluation pipeline for state transactions in the `fnv-coop` sync core.*

- **Quest Stages:** Evaluated using a strict `max` operator to ensure quest progression never rolls backward due to out-of-order packet delivery [games/fallout-new-vegas/README.md:34-35]().
- **Bitfield Flags:** Combined using bitwise `OR` operations so that discoveries or unlocks made by any participant persist [games/fallout-new-vegas/README.md:34-35]().
- **Kill Counts and Inventories:** Aggregated using set `union` semantics to prevent item duplication while ensuring all participant contributions are recorded [games/fallout-new-vegas/README.md:34-35]().

Sources: `games/fallout-new-vegas/README.md`

---

## 4. Desync Detection and Oracles

Maintaining synchronization in modified single-player codebases requires rigorous automated testing and runtime validation against desynchronization.

- **Turn Checksums:** In lockstep implementations like *Dungeon Keeper* (KeeperFX Archon mode), per-turn checksums are exchanged between peers. Any discrepancy in game state hashes triggers an immediate desync flag, validated by automated test bots (`-archontest` / `-archonflow`) running across multiple game processes [games/dungeon-keeper/README.md:18-39]().
- **World Snapshot Diffing:** For host-authoritative setups, automated harnesses (such as the JSON-RPC bridge plugin in `fnv-coop`) capture world snapshots split into shared and per-player state domains, verifying that guest applications match the host reference state [games/fallout-new-vegas/README.md:45-53]().
- **Chaos Fuzzing:** Sync core simulators subject transaction queues to artificial latency, packet reordering, and loss to prove merge rule convergence before deployment in real game binaries [games/fallout-new-vegas/README.md:45-46]().

Sources: `games/fallout-new-vegas/README.md`, `games/dungeon-keeper/README.md`

---

