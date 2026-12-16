<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/gradient-bang · page 7 Game Systems · fetched 2026-11-25 -->

# Game Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deployment/supabase/functions/_shared/combat_events.ts](deployment/supabase/functions/_shared/combat_events.ts)
- [deployment/supabase/functions/_shared/combat_finalization.ts](deployment/supabase/functions/_shared/combat_finalization.ts)
- [deployment/supabase/functions/_shared/combat_resolution.ts](deployment/supabase/functions/_shared/combat_resolution.ts)
- [deployment/supabase/functions/_shared/combat_state.ts](deployment/supabase/functions/_shared/combat_state.ts)
- [deployment/supabase/functions/_shared/combat_types.ts](deployment/supabase/functions/_shared/combat_types.ts)
- [deployment/supabase/functions/_shared/movement.ts](deployment/supabase/functions/_shared/movement.ts)
- [deployment/supabase/functions/_shared/observers.ts](deployment/supabase/functions/_shared/observers.ts)
- [deployment/supabase/functions/_shared/pg_queries.ts](deployment/supabase/functions/_shared/pg_queries.ts)
- [deployment/supabase/functions/combat_action/index.ts](deployment/supabase/functions/combat_action/index.ts)
- [deployment/supabase/functions/event_query/index.ts](deployment/supabase/functions/event_query/index.ts)
- [deployment/supabase/functions/events_since/index.ts](deployment/supabase/functions/events_since/index.ts)
- [deployment/supabase/functions/join/index.ts](deployment/supabase/functions/join/index.ts)
- [deployment/supabase/functions/list_user_ships/index.ts](deployment/supabase/functions/list_user_ships/index.ts)
- [deployment/supabase/functions/move/index.ts](deployment/supabase/functions/move/index.ts)
- [deployment/supabase/functions/tests/combat_test.ts](deployment/supabase/functions/tests/combat_test.ts)
- [deployment/supabase/functions/trade/index.ts](deployment/supabase/functions/trade/index.ts)
- [deployment/supabase/migrations/20260227010000_filter_corp_members_from_individual_rows.sql](deployment/supabase/migrations/20260227010000_filter_corp_members_from_individual_rows.sql)

</details>



This document provides an overview of the core gameplay mechanics in Gradient Bang, including movement, combat, trading, corporations, map knowledge, economy, and salvage. Each system is implemented as a collection of Supabase Edge Functions that manipulate database state and emit events to notify clients of changes.

For detailed implementation of the AI voice bot and task agents that interact with these systems, see [AI Agent System](#5). For the database schema underlying these systems, see [Database Schema](#4.3). For how events are distributed to players, see [Event Emission & Distribution](#4.4).

---

## Resource Model

All gameplay revolves around managing ship resources, character progression, and territorial control. The core resources are stored in database tables and manipulated through RPC endpoints.

| Resource | Storage Location | Purpose | Constraints |
|----------|-----------------|---------|-------------|
| **Credits** | `ship_instances.credits` | Currency for trading, ship purchases, fighter purchases | Non-negative integer |
| **Bank Credits** | `characters.credits_in_megabank` | Secure storage at mega-ports | Only accessible at Federation Space mega-ports |
| **Warp Power** | `ship_instances.current_warp_power` | Fuel for hyperspace jumps | 0 to `ship_definitions.warp_power_capacity` |
| **Fighters** | `ship_instances.current_fighters` | Combat units, can be deployed as garrisons | 0 to `ship_definitions.fighters` |
| **Shields** | `ship_instances.current_shields` | Damage absorption in combat | 0 to `ship_definitions.shields` |
| **Cargo** | `ship_instances.cargo_qf/ro/ns` | Trade commodities (QF, RO, NS) | Total ≤ `ship_definitions.cargo_holds` |
| **Map Knowledge** | `characters.map_knowledge` | Sectors visited, ports discovered | JSONB structure with sector entries |

**Sources:** [deployment/supabase/functions/_shared/pg_queries.ts:180-235](), [deployment/supabase/functions/_shared/status.ts:10-54]()

---

## System Architecture Overview

The game systems are organized as independent modules that communicate through database state changes and event emissions. Each system has dedicated Edge Functions for player actions and shared modules for common operations.

### System Mapping (Code to Logic)

The following diagram bridges the high-level system names with their specific code entities in the backend.

```mermaid
graph TB
    subgraph "Movement System"
        MoveFunc["move/index.ts"]
        HyperspaceLogic["pgStartHyperspace<br/>pgFinishHyperspace"]
        AdjacencyCache["warmupAdjacencyCache<br/>getCachedAdjacencies"]
    end
    
    subgraph "Trading System"
        TradeFunc["trade/index.ts"]
        PricingLogic["calculatePriceSellToPlayer<br/>calculatePriceBuyFromPlayer"]
        PortData["buildPortData<br/>getPortPrices"]
        Transaction["pgExecuteTradeTransaction"]
    end
    
    subgraph "Combat System"
        CombatAction["combat_action/index.ts"]
        Resolution["resolveEncounterRound"]
        Finalization["finalizeCombat"]
        StateLock["isResolvingLockHeld"]
    end
    
    subgraph "Event Delivery"
        Emitter["pgEmitCharacterEvent<br/>recordEventWithRecipients"]
        Poller["events_since/index.ts"]
    end

    MoveFunc --> HyperspaceLogic
    TradeFunc --> PricingLogic
    TradeFunc --> Transaction
    CombatAction --> StateLock
    StateLock --> Resolution
    Resolution --> Finalization
    Emitter --> Poller
```

**Sources:** [deployment/supabase/functions/move/index.ts:43-63](), [deployment/supabase/functions/trade/index.ts:11-46](), [deployment/supabase/functions/combat_action/index.ts:25-50](), [deployment/supabase/functions/_shared/combat_resolution.ts:61-120]()

---

## Event-Driven Communication

All game systems communicate state changes through events. Events are stored in the `events` and `event_recipients` tables and delivered to clients via HTTP polling.

### Event Recipient Logic

Events are distributed based on scope and visibility rules. For example, `character.moved` events are sent to sector observers and corporation members.

```mermaid
graph LR
    subgraph "Event Source"
        RPC["Edge Function<br/>(move, trade, combat_action)"]
    end
    
    subgraph "Recipient Logic"
        Recalc["pgComputeCorpMemberRecipients<br/>listSectorObservers"]
        GarrisonRecalc["emitGarrisonCharacterMovedEvents"]
        CombatRecalc["computeEventRecipients"]
    end
    
    subgraph "Database"
        EvTable["events"]
        RecTable["event_recipients"]
    end
    
    RPC --> Recalc
    RPC --> GarrisonRecalc
    RPC --> CombatRecalc
    Recalc --> RecTable
    GarrisonRecalc --> RecTable
    CombatRecalc --> RecTable
    RPC --> EvTable
```

**Sources:** [deployment/supabase/functions/_shared/observers.ts:35-68](), [deployment/supabase/functions/_shared/observers.ts:151-228](), [deployment/supabase/functions/_shared/combat_resolution.ts:33-37]()

---

## Movement System

The movement system handles navigation between sectors via hyperspace jumps. Players plot courses, consume warp power, and update their map knowledge.

- **Hyperspace Transit:** Moving is not instantaneous. `pgStartHyperspace` marks the ship as in-transit, and `pgFinishHyperspace` completes the move after a delay defined by `MOVE_DELAY_SECONDS_PER_TURN` [deployment/supabase/functions/move/index.ts:68-71]().
- **Warp Power:** Each jump consumes power based on ship definitions.
- **Observers:** Ships in the source and destination sectors receive `character.moved` events (depart/arrive) via `pgEmitMovementObservers` [deployment/supabase/functions/move/index.ts:57-57]().

For details, see [Movement System](#7.1).

**Sources:** [deployment/supabase/functions/move/index.ts:43-71](), [deployment/supabase/functions/_shared/observers.ts:70-109]()

---

## Map Knowledge & Exploration

Map knowledge tracks which sectors a player has visited. Personal knowledge is stored in `characters.map_knowledge`.

- **Personal vs Corp:** When a player moves, `pgMarkSectorVisited` updates their personal map [deployment/supabase/functions/move/index.ts:53-53](). Corporation ships contribute to corporation visibility.
- **Knowledge Merging:** Map knowledge is normalized and merged during join or move operations using `normalizeMapKnowledge` [deployment/supabase/functions/join/index.ts:47-47]().
- **BFS Search:** The system uses adjacency caches to calculate routes and nearby points of interest.

For details, see [Map Knowledge & Exploration](#7.5).

**Sources:** [deployment/supabase/functions/_shared/pg_queries.ts:16-20](), [deployment/supabase/functions/join/index.ts:162-185]()

---

## Trading System

The trading system implements dynamic pricing based on supply and demand. Each port has a 3-character code (e.g. "BBS") indicating if they buy (B) or sell (S) Quantum Foam (QF), Retro Organics (RO), or Neuro Symbolics (NS).

- **Pricing:** Prices follow a square-root curve implemented in `calculatePriceSellToPlayer` and `calculatePriceBuyFromPlayer` [deployment/supabase/functions/_shared/trading.ts:34-35]().
- **Mega-Ports:** Specialized sectors identified by `pgIsMegaPortSector` [deployment/supabase/functions/_shared/pg_queries.ts:93-106]() that offer banking and advanced resources.
- **Transactions:** `pgExecuteTradeTransaction` ensures atomicity between ship credits and port inventory [deployment/supabase/functions/trade/index.ts:24-24]().

For details, see [Trading System](#7.3).

**Sources:** [deployment/supabase/functions/trade/index.ts:221-250](), [deployment/supabase/functions/_shared/trading.ts:31-46]()

---

## Combat System

Combat is turn-based and uses an Optimistic Concurrency Control (OCC) lock mechanism to prevent race conditions during round resolution.

- **Actions:** Participants submit `attack`, `brace`, `flee`, or `pay` actions via the `combat_action` endpoint [deployment/supabase/functions/combat_action/index.ts:37-41]().
- **Resolution:** `resolveEncounterRound` handles the logic of applying damage, processing flees, and checking for terminal states like `stalemate` or `no_hostiles` [deployment/supabase/functions/_shared/combat_resolution.ts:134-156]().
- **Finalization:** When combat ends, `finalizeCombat` handles salvage drops, corp ship deletions, and cleanup of the `sector_contents` combat blob [deployment/supabase/functions/_shared/combat_finalization.ts:20-22]().

For details, see [Combat System](#7.2).

**Sources:** [deployment/supabase/functions/combat_action/index.ts:206-231](), [deployment/supabase/functions/_shared/combat_resolution.ts:61-120](), [deployment/supabase/functions/_shared/combat_types.ts:3-7]()

---

## Corporation System

Corporations allow multiple players to share ships and coordinate actions.

- **Shared Ships:** Members can control corp-owned ships. Authorization is checked via `pgEnsureActorCanControlShip` [deployment/supabase/functions/move/index.ts:46-46]().
- **Visibility:** Events like `character.moved` are distributed to corp members using `pgComputeCorpMemberRecipients` [deployment/supabase/functions/move/index.ts:56-56]().
- **Member Management:** Member lists are used to calculate event recipients for corporation-wide broadcasts [deployment/supabase/functions/_shared/events.ts:7-8]().

For details, see [Corporation System](#7.4).

**Sources:** [deployment/supabase/functions/_shared/pg_queries.ts:194-195](), [deployment/supabase/functions/_shared/observers.ts:180-187]()

---

## Economy & Resources

The economy revolves around Credits, Warp Power, and Fighters.

- **Banking:** `credits_in_megabank` provides safe storage away from ship-local credit risks [deployment/supabase/functions/_shared/pg_queries.ts:189-189]().
- **Ship Limits:** `pgLoadShipDefinition` retrieves the structural limits (max fighters, max shields) for a given ship type [deployment/supabase/functions/trade/index.ts:16-16]().
- **Resource Transfers:** Credits and cargo are updated atomically during trade or combat resolution.

For details, see [Economy & Resources](#7.6).

**Sources:** [deployment/supabase/functions/_shared/pg_queries.ts:211-235](), [deployment/supabase/functions/_shared/status.ts:37-42]()

---

## Salvage System

Salvage containers are created when ships are destroyed or cargo is dumped.

- **Creation:** Ships destroyed in combat have their salvage captured into `pending_salvage_entries` on the combat encounter state [deployment/supabase/functions/_shared/combat_types.ts:119-119]().
- **Deployment:** Salvage is dropped into the sector once combat is finalized via `finalizeCombat` [deployment/supabase/functions/_shared/combat_finalization.ts:82-84]().
- **Collection:** Players can collect salvage, transferring the contents to their ship's cargo holds.

For details, see [Salvage System](#7.7).

**Sources:** [deployment/supabase/functions/_shared/combat_finalization.ts:10-13](), [deployment/supabase/functions/_shared/combat_types.ts:29-36]()

---

