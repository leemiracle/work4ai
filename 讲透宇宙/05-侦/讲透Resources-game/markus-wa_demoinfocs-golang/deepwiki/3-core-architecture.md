<!-- source: DeepWiki mcp.deepwiki.com · repo markus-wa/demoinfocs-golang · page 3 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.golangci.yml](.golangci.yml)
- [README.md](README.md)
- [pkg/demoinfocs/datatables.go](pkg/demoinfocs/datatables.go)
- [pkg/demoinfocs/debug_on.go](pkg/demoinfocs/debug_on.go)
- [pkg/demoinfocs/demoinfocs_test.go](pkg/demoinfocs/demoinfocs_test.go)
- [pkg/demoinfocs/events/events.go](pkg/demoinfocs/events/events.go)
- [pkg/demoinfocs/examples_test.go](pkg/demoinfocs/examples_test.go)
- [pkg/demoinfocs/game_events.go](pkg/demoinfocs/game_events.go)
- [pkg/demoinfocs/game_events_test.go](pkg/demoinfocs/game_events_test.go)
- [pkg/demoinfocs/game_state.go](pkg/demoinfocs/game_state.go)
- [pkg/demoinfocs/net_messages.go](pkg/demoinfocs/net_messages.go)
- [pkg/demoinfocs/parser.go](pkg/demoinfocs/parser.go)
- [pkg/demoinfocs/parsing.go](pkg/demoinfocs/parsing.go)
- [pkg/demoinfocs/s2_commands.go](pkg/demoinfocs/s2_commands.go)
- [pkg/demoinfocs/stringtables.go](pkg/demoinfocs/stringtables.go)
- [test/default.golden](test/default.golden)

</details>



This document provides a comprehensive overview of the demoinfocs-golang library's core architecture, including the parsing pipeline, data flow, and major system components. It covers how CS:GO/CS2 demo files are processed from raw binary data into structured game state and events.

For detailed documentation of each subsystem, see the child pages: Parser System (3.1), Event System (3.2), Entity and Property System (3.3), and Game State Management (3.4). For complete API reference, see page 4. For advanced topics like custom message handling and the Source 2 demo format, see page 5.

## Architectural Overview

The demoinfocs-golang library follows a layered architecture designed to parse CS:GO/CS2 demo files and CSTV broadcasts into structured game data. The system is built around the `parser` struct which orchestrates all subsystems to transform low-level binary demo data through multiple processing stages into high-level game events and state information.

### Core Components and Data Flow

```mermaid
graph TB
    subgraph "Input Sources"
        DemoFile["io.Reader<br/>(Demo File)"]
        CSTVReader["cstv.Reader<br/>(Live Broadcast)"]
    end
    
    subgraph "Parser Core"
        parser["parser struct"]
        bitReader["bit.BitReader"]
        msgQueue["msgQueue chan any"]
        msgDispatcher["dp.Dispatcher"]
        eventDispatcher["dp.Dispatcher"]
    end
    
    subgraph "Protocol Processing"
        demoCommandMsgsCreators["demoCommandMsgsCreators map"]
        stParser["sendTableParser interface"]
        stringTables["[]*CSVCMsg_CreateStringTable"]
        gameEventDescs["map[int32]*CMsgSource1LegacyGameEventListDescriptorT"]
    end
    
    subgraph "State & Event Processing"
        gameState["*gameState"]
        gameEventHandler["gameEventHandler"]
        bindEntities["bindEntities()"]
        delayedEventHandlers["[]func()"]
    end
    
    subgraph "Data Models"
        PlayersByEntityID["playersByEntityID map[int]*Player"]
        PlayersByUserID["playersByUserID map[int]*Player"]
        weapons["weapons map[int]*Equipment"]
        grenadeProjectiles["grenadeProjectiles map[int]*GrenadeProjectile"]
        entities["entities map[int]st.Entity"]
    end
    
    DemoFile --> bitReader
    CSTVReader --> bitReader
    bitReader --> parser
    
    parser --> msgQueue
    msgQueue --> msgDispatcher
    
    msgDispatcher --> stParser
    msgDispatcher --> gameEventHandler
    msgDispatcher --> stringTables
    
    stParser --> bindEntities
    stringTables --> bindEntities
    gameEventHandler --> eventDispatcher
    
    bindEntities --> gameState
    gameState --> PlayersByEntityID
    gameState --> PlayersByUserID
    gameState --> weapons
    gameState --> grenadeProjectiles
    gameState --> entities
    
    parser --> delayedEventHandlers
    delayedEventHandlers --> eventDispatcher
```

The `parser` struct serves as the central coordinator, containing all major subsystems as fields. Key architectural components:

| Component | Type | Purpose |
|-----------|------|---------|
| `parser.bitReader` | `*bit.BitReader` | Low-level binary data reader |
| `parser.msgQueue` | `chan any` | Message queue for concurrent processing |
| `parser.msgDispatcher` | `*dp.Dispatcher` | Routes net messages to handlers |
| `parser.eventDispatcher` | `*dp.Dispatcher` | Routes game events to user handlers |
| `parser.stParser` | `sendTableParser` | Parses entity definitions and updates |
| `parser.gameState` | `*gameState` | Central repository of game state |
| `parser.gameEventHandler` | `gameEventHandler` | Processes game events from protobuf messages |

**Sources:** [pkg/demoinfocs/parser.go:96-137](), [pkg/demoinfocs/parser.go:525-582](), [pkg/demoinfocs/game_state.go:18-66]()

## Parsing Pipeline

The parsing pipeline processes demo data through well-defined stages, transforming binary data into structured game information. The core parsing loop is implemented in `parseFrame()` and orchestrated by `ParseToEnd()` or `ParseNextFrame()`.

### Frame Processing Sequence

```mermaid
sequenceDiagram
    participant User
    participant parser
    participant bitReader
    participant msgQueue
    participant msgDispatcher
    participant stParser
    participant gameEventHandler
    participant gameState
    participant eventDispatcher
    
    User->>parser: ParseToEnd()
    
    loop For each frame
        parser->>parser: parseFrame()
        parser->>bitReader: ReadVarInt32()
        bitReader-->>parser: EDemoCommands
        parser->>bitReader: ReadVarInt32() [tick]
        parser->>bitReader: ReadVarInt32() [size]
        parser->>bitReader: ReadBytes(size)
        bitReader-->>parser: message bytes
        
        parser->>parser: proto.Unmarshal()
        parser->>msgQueue: message
        parser->>msgQueue: frameParsedToken
        
        msgDispatcher->>msgQueue: Dequeue messages
        
        alt CDemoPacket
            msgDispatcher->>parser: handleDemoPacket()
            parser->>msgQueue: net messages
        end
        
        alt CSVCMsg_PacketEntities
            msgDispatcher->>stParser: OnPacketEntities()
            stParser->>gameState: Update entity properties
            stParser->>parser: Property callbacks
            parser->>eventDispatcher: Property-based events
        end
        
        alt CMsgSource1LegacyGameEvent
            msgDispatcher->>parser: handleGameEvent()
            parser->>gameEventHandler: dispatch()
            gameEventHandler->>eventDispatcher: Game events
        end
        
        alt frameParsedToken
            msgDispatcher->>parser: handleFrameParsed()
            parser->>parser: processFrameGameEvents()
            parser->>eventDispatcher: Delayed events
            parser->>eventDispatcher: FrameDone{}
        end
    end
    
    parser->>msgDispatcher: SyncAllQueues()
    parser-->>User: nil or error
```

**Demo Command Processing:**

The `parseFrame()` function reads demo commands from the binary stream and dispatches them based on type:

| Demo Command | Enum Value | Creator Function | Processing |
|--------------|------------|------------------|------------|
| `DEM_Stop` | `0` | N/A | Signals end of demo |
| `DEM_FileHeader` | `1` | `CDemoFileHeader` | Demo metadata |
| `DEM_FileInfo` | `2` | `CDemoFileInfo` | Playback info |
| `DEM_SendTables` | `7` | `CDemoSendTables` | Entity class definitions |
| `DEM_ClassInfo` | `8` | `CDemoClassInfo` | Server class info |
| `DEM_StringTables` | `9` | `CDemoStringTables` | String table data |
| `DEM_Packet` | `26` | `CDemoPacket` | Contains net messages |
| `DEM_SignonPacket` | `27` | `CDemoPacket` | Initial state packet |
| `DEM_FullPacket` | `13` | `CDemoFullPacket` | Full snapshot |

Each command is read with compression detection and queued to `msgQueue` for asynchronous processing.

**Message Queue Architecture:**

The parser uses a buffered channel `msgQueue` for asynchronous message processing:

```go
type parser struct {
    msgQueue chan any  // Queue of net-messages
    msgDispatcher *dp.Dispatcher  // Routes to handlers
    // ...
}
```

Buffer sizing strategy:
- **Auto-size**: When `MsgQueueBufferSize = -1`, queue size = demo tick count
- **Manual**: Explicit buffer size (0 = sequential processing)
- **Range**: Typically 50,000 to 500,000 for optimal performance

**Sources:** [pkg/demoinfocs/parsing.go:239-357](), [pkg/demoinfocs/parsing.go:111-152](), [pkg/demoinfocs/parsing.go:95-105](), [pkg/demoinfocs/parsing.go:218-237](), [pkg/demoinfocs/parser.go:96-137](), [pkg/demoinfocs/parser.go:584-587]()

### Message Processing Architecture

The system processes different message types through a registration-based dispatch system. During initialization in `NewParserWithConfig()`, handlers are registered via `msgDispatcher.RegisterHandler()`.

| Message Type | Handler Function | Registered At | Purpose |
|--------------|------------------|---------------|---------|
| `*msg.CMsgSource1LegacyGameEventList` | `handleGameEventList()` | [parser.go:558]() | Maps event IDs to descriptors |
| `*msg.CMsgSource1LegacyGameEvent` | `handleGameEvent()` | [parser.go:559]() | Game events (kills, rounds, etc.) |
| `*msg.CSVCMsg_ServerInfo` | `handleServerInfo()` | [parser.go:560]() | Tick rate and server metadata |
| `*msg.CSVCMsg_CreateStringTable` | `handleCreateStringTable()` | [parser.go:561]() | String table creation |
| `*msg.CSVCMsg_UpdateStringTable` | `handleUpdateStringTable()` | [parser.go:562]() | Player info and baseline updates |
| `*msg.CSVCMsg_SetConVar` | `handleSetConVar()` | [parser.go:563]() | Console variable changes |
| `*msg.CSVCMsg_ServerRankUpdate` | `handleServerRankUpdate()` | [parser.go:564]() | Player rank updates |
| `*msg.CUserMessageSayText` | `handleMessageSayText()` | [parser.go:565]() | Chat messages |
| `*msg.CUserMessageSayText2` | `handleMessageSayText2()` | [parser.go:566]() | Player chat messages |
| `*msg.CDemoSendTables` | `handleSendTables()` | [parser.go:567]() | Entity class definitions |
| `*msg.CDemoFileInfo` | `handleFileInfo()` | [parser.go:568]() | Demo metadata |
| `*msg.CDemoFileHeader` | `handleDemoFileHeader()` | [parser.go:569]() | Demo file header |
| `*msg.CDemoClassInfo` | `handleClassInfo()` | [parser.go:570]() | Entity class info |
| `*msg.CDemoStringTables` | `handleStringTables()` | [parser.go:571]() | String table data |
| `frameParsedToken` | `handleFrameParsed()` | [parser.go:572]() | Frame completion processing |
| `ingameTickNumber` | `gameState.handleIngameTickNumber()` | [parser.go:573]() | Tick number updates |

Additionally, the `stParser` interface handles entity-specific messages:
- `stParser.OnServerInfo()` - Registered at [parser.go:77]()
- `stParser.OnPacketEntities()` - Registered at [parser.go:78]()

**Sources:** [pkg/demoinfocs/parser.go:558-574](), [pkg/demoinfocs/parser.go:77-78](), [pkg/demoinfocs/game_events.go:18-24]()

## Entity Management System

The entity management system tracks all game objects and their properties through the SendTables protocol. This system bridges low-level entity data with high-level game objects.

### Entity Binding Architecture

The `bindEntities()` function establishes connections between low-level entity data and high-level game objects. It registers callbacks on `ServerClass` entities via the `OnEntityCreated()` method.

`bindEntities()` is called from `handleClassInfo()` in [pkg/demoinfocs/s2_commands.go:25-36]() after the `CDemoClassInfo` message has been processed by `stParser.OnDemoClassInfo()`. Immediately after `bindEntities()` returns, `events.DataTablesParsed` is dispatched, signaling that entity bindings are ready for use.

```
CDemoClassInfo received
    → stParser.OnDemoClassInfo()   (registers entity classes)
    → parser.bindEntities()        (registers OnEntityCreated callbacks)
    → eventDispatcher.Dispatch(events.DataTablesParsed{})
```

```mermaid
graph TB
    subgraph "bindEntities() Setup"
        bindEntities["bindEntities()"]
        bindTeamStates["bindTeamStates()"]
        bindBombSites["bindBombSites()"]
        bindPlayers["bindPlayers()"]
        bindWeapons["bindWeapons()"]
        bindBomb["bindBomb()"]
        bindGameRules["bindGameRules()"]
        bindHostages["bindHostages()"]
    end
    
    subgraph "ServerClass Registration"
        FindByName["stParser.ServerClasses().FindByName()"]
        OnEntityCreated["serverClass.OnEntityCreated(callback)"]
        PropertyOnUpdate["entity.Property().OnUpdate(callback)"]
        BindProperty["entity.BindProperty()"]
    end
    
    subgraph "Entity Classes to Game Objects"
        CCSPlayerController["'CCSPlayerController'<br/>→ bindNewPlayerController()"]
        CCSPlayerPawn["'CCSPlayerPawn'<br/>→ bindNewPlayerPawn()"]
        CC4["'CC4'<br/>→ bomb tracking"]
        CPlantedC4["'CPlantedC4'<br/>→ bomb events"]
        CCSTeam["'CCSTeam'<br/>→ tState/ctState"]
        WeaponClasses["Weapon classes<br/>→ bindWeaponS2()"]
        CInferno["'CInferno'<br/>→ bindNewInferno()"]
        CCSGameRulesProxy["'CCSGameRulesProxy'<br/>→ gameRules"]
    end
    
    subgraph "Game State Population"
        playersByEntityID["gameState.playersByEntityID"]
        weapons["gameState.weapons"]
        grenadeProjectiles["gameState.grenadeProjectiles"]
        infernos["gameState.infernos"]
        tState["gameState.tState"]
        ctState["gameState.ctState"]
        bomb["gameState.bomb"]
    end
    
    bindEntities --> bindTeamStates
    bindEntities --> bindPlayers
    bindEntities --> bindWeapons
    bindEntities --> bindBomb
    bindEntities --> bindGameRules
    
    bindTeamStates --> FindByName
    bindPlayers --> FindByName
    bindWeapons --> FindByName
    
    FindByName --> OnEntityCreated
    OnEntityCreated --> PropertyOnUpdate
    OnEntityCreated --> BindProperty
    
    OnEntityCreated --> CCSPlayerController
    OnEntityCreated --> CCSPlayerPawn
    OnEntityCreated --> CC4
    OnEntityCreated --> CPlantedC4
    OnEntityCreated --> CCSTeam
    OnEntityCreated --> WeaponClasses
    OnEntityCreated --> CInferno
    OnEntityCreated --> CCSGameRulesProxy
    
    CCSPlayerController --> playersByEntityID
    CCSPlayerPawn --> playersByEntityID
    WeaponClasses --> weapons
    CInferno --> infernos
    CCSTeam --> tState
    CCSTeam --> ctState
    CC4 --> bomb
    CPlantedC4 --> bomb
```

**Key Binding Functions:**

| Function | Purpose | Key Server Classes |
|----------|---------|-------------------|
| `bindTeamStates()` | Links team entities to `TeamState` | `"CCSTeam"` |
| `bindPlayers()` | Creates `Player` objects from controller/pawn entities | `"CCSPlayerController"`, `"CCSPlayerPawn"` |
| `bindWeapons()` | Tracks weapon entities | Classes with `m_iItemDefinitionIndex` |
| `bindBomb()` | Monitors bomb state and events | `"CC4"`, `"CPlantedC4"` |
| `bindGameRules()` | Tracks match rules and phase | `"CCSGameRulesProxy"` |
| `bindNewInferno()` | Tracks fire grenades | `"CInferno"` |
| `bindGrenadeProjectiles()` | Tracks grenade projectiles | Classes with `m_hThrower` property |

**Sources:** [pkg/demoinfocs/datatables.go:19-27](), [pkg/demoinfocs/datatables.go:237-294](), [pkg/demoinfocs/datatables.go:320-438](), [pkg/demoinfocs/datatables.go:625-657](), [pkg/demoinfocs/datatables.go:998-1023](), [pkg/demoinfocs/datatables.go:1043-1249]()

### Property Update System

Entity properties are continuously updated through property callbacks that maintain game state synchronization:

```mermaid
graph LR
    PropertyUpdate["Property Update"] --> PropertyCallback["OnUpdate Callback"]
    PropertyCallback --> StateUpdate["Update Game State"]
    PropertyCallback --> EventGeneration["Generate Events"]
    StateUpdate --> GameState["gameState"]
    EventGeneration --> EventDispatcher["eventDispatcher"]
```

Key property bindings from `datatables.go`:

| Property | Bound In | Effect |
|----------|----------|--------|
| `m_hOwnerEntity` (on CC4) | `bindBomb()` | Dispatches `BombPickup` / `BombDropped` |
| `m_bStartedArming` | `bindBomb()` | Dispatches `BombPlantBegin` / `BombPlantAborted` |
| `m_bBombTicking` | `bindBomb()` | Dispatches `BombExplode` |
| `m_hBombDefuser` | `bindBomb()` | Dispatches `BombDefuseStart` / `BombDefuseAborted` |
| `m_bBombDefused` | `bindBomb()` | Dispatches `BombDefused` |
| `m_iScore` | `bindTeamStates()` | Dispatches `ScoreUpdated` |
| `m_bFreezePeriod` | `bindGameRules()` | Dispatches `RoundFreezetimeChanged` |
| `m_gamePhase` | `bindGameRules()` | Dispatches `GamePhaseChanged` |
| `m_flFlashDuration` | `bindNewPlayerPawn()` | Tracks flash state; populates `flyingFlashbangs` |
| `m_pWeaponServices.m_hActiveWeapon` | `bindNewPlayerPawn()` | Resets `pl.IsReloading` |
| `m_bIsDefusing` | `bindNewPlayerPawn()` | Updates `pl.IsDefusing` |
| `m_nButtonDownMaskPrev` | `bindNewPlayerPawn()` | Dispatches `PlayerButtonsStateUpdate` |
| `m_hController` (on pawn) | `bindNewPlayerPawn()` | Links pawn entity to controller/player |

Position updates for bomb tracking use `entity.OnPositionUpdate()` rather than a named property binding.

**Sources:** [pkg/demoinfocs/datatables.go:466-518](), [pkg/demoinfocs/datatables.go:269-293](), [pkg/demoinfocs/datatables.go:58-91]()

## Event System Architecture

The event system provides a type-safe, decoupled mechanism for distributing game events using the `godispatch` library. Events originate from three sources: protobuf game event messages, entity property changes, and entity lifecycle events.

### Event Generation and Dispatching

```mermaid
graph TD
    subgraph "Event Sources"
        CMsgSource1LegacyGameEvent["CMsgSource1LegacyGameEvent<br/>protobuf messages"]
        PropertyOnUpdate["entity.Property().OnUpdate()"]
        OnEntityCreated["serverClass.OnEntityCreated()"]
        OnDestroy["entity.OnDestroy()"]
    end
    
    subgraph "gameEventHandler Processing"
        handleGameEvent["handleGameEvent()"]
        gameEventNameToHandler["gameEventNameToHandler<br/>map[string]gameEventHandlerFunc"]
        playerDeath["playerDeath() → events.Kill"]
        weaponFire["weaponFire() → events.WeaponFire"]
        roundEnd["roundEnd() → events.RoundEnd"]
        bombPlanted["bombPlanted() → events.BombPlanted"]
    end
    
    subgraph "Property-Based Events"
        BombCarrierChange["m_hOwnerEntity<br/>→ BombPickup/BombDropped"]
        FlashDuration["m_flFlashDuration<br/>→ PlayerFlashed"]
        TeamScore["m_iScore<br/>→ ScoreUpdated"]
        IsPlanting["m_bStartedArming<br/>→ BombPlantBegin"]
    end
    
    subgraph "Delayed Event Processing"
        delayedEventHandlers["delayedEventHandlers []func()"]
        handleFrameParsed["handleFrameParsed()"]
        processFrameGameEvents["processFrameGameEvents()"]
    end
    
    subgraph "Event Dispatcher"
        eventDispatcher["parser.eventDispatcher.Dispatch()"]
        RegisteredHandlers["User-registered handlers"]
    end
    
    CMsgSource1LegacyGameEvent --> handleGameEvent
    handleGameEvent --> gameEventNameToHandler
    gameEventNameToHandler --> playerDeath
    gameEventNameToHandler --> weaponFire
    gameEventNameToHandler --> roundEnd
    gameEventNameToHandler --> bombPlanted
    
    PropertyOnUpdate --> BombCarrierChange
    PropertyOnUpdate --> FlashDuration
    PropertyOnUpdate --> TeamScore
    PropertyOnUpdate --> IsPlanting
    
    playerDeath --> eventDispatcher
    weaponFire --> eventDispatcher
    roundEnd --> eventDispatcher
    bombPlanted --> eventDispatcher
    BombCarrierChange --> eventDispatcher
    FlashDuration --> delayedEventHandlers
    TeamScore --> eventDispatcher
    IsPlanting --> eventDispatcher
    
    delayedEventHandlers --> handleFrameParsed
    handleFrameParsed --> processFrameGameEvents
    processFrameGameEvents --> eventDispatcher
    
    eventDispatcher --> RegisteredHandlers
```

**Event Handler Registration:**

The `gameEventHandler` maintains a map of 70+ event type names to handler functions, created in `newGameEventHandler()`:

| Event Name | Handler | Resulting Event Type |
|------------|---------|---------------------|
| `"player_death"` | `playerDeath()` | `events.Kill` |
| `"weapon_fire"` | `weaponFire()` | `events.WeaponFire` |
| `"round_end"` | `roundEnd()` | `events.RoundEnd` |
| `"bomb_planted"` | `bombPlanted()` | `events.BombPlanted` |
| `"player_hurt"` | `playerHurt()` | `events.PlayerHurt` |
| `"player_blind"` | `playerBlind()` | `events.PlayerFlashed` |
| `"flashbang_detonate"` | `flashBangDetonate()` | `events.FlashExplode` |
| `"smokegrenade_detonate"` | `smokeGrenadeDetonate()` | `events.SmokeStart` |

**Delayed Event Mechanism:**

Some events must be delayed until the end of the tick to ensure all property updates are complete. These are queued in `delayedEventHandlers` and processed by `processFrameGameEvents()`. Two delay strategies exist in `newGameEventHandler()` [pkg/demoinfocs/game_events.go:108-136]():

- `delay(f)` — always delays the handler to end-of-tick
- `delayIfNoPlayers(f)` — delays only at the start of the demo before players are connected; otherwise processes immediately

Examples of delayed handlers: `bombBeginDefuse`, `bombPlanted`, `playerBlind`, `infernoStartBurn`, `decoyStarted`.

**CS2 Source 1 Event Mimic:**

CS2 (Source 2) demos may not include certain Source 1 game events (such as `round_start`, `round_end`, `bomb_*`). When `DisableMimicSource1Events` is `false` (the default), the parser generates these events by watching entity property changes in `datatables.go`. The `disableMimicSource1GameEvents` flag in the `parser` struct controls this behavior; when `true`, the parser relies exclusively on raw game event messages. This flag is checked throughout `datatables.go` and `game_events.go` before dispatching events.

**Sources:** [pkg/demoinfocs/game_events.go:67-249](), [pkg/demoinfocs/game_events.go:108-136](), [pkg/demoinfocs/parser.go:558-559](), [pkg/demoinfocs/parsing.go:363-368](), [pkg/demoinfocs/datatables.go:39-55](), [pkg/demoinfocs/datatables.go:269-293](), [pkg/demoinfocs/parser.go:121]()

## State Management

The `gameState` struct serves as the central repository for all current game information, maintaining synchronized state across all game objects. It is embedded in the `parser` and updated through entity bindings and event handlers.

### GameState Structure and Access

```mermaid
graph TB
    subgraph "gameState struct Fields"
        ingameTick["ingameTick int"]
        tState["tState common.TeamState"]
        ctState["ctState common.TeamState"]
        playersByUserID["playersByUserID<br/>map[int]*common.Player"]
        playersByEntityID["playersByEntityID<br/>map[int]*common.Player"]
        playersBySteamID32["playersBySteamID32<br/>map[uint32]*common.Player"]
        grenadeProjectiles["grenadeProjectiles<br/>map[int]*common.GrenadeProjectile"]
        infernos["infernos<br/>map[int]*common.Inferno"]
        weapons["weapons<br/>map[int]*common.Equipment"]
        entities["entities<br/>map[int]st.Entity"]
        bomb["bomb common.Bomb"]
        rules["rules gameRules"]
    end
    
    subgraph "GameState Interface Methods"
        IngameTick["IngameTick() int"]
        Team["Team(team) *TeamState"]
        Participants["Participants() Participants"]
        GrenadeProjectiles["GrenadeProjectiles() map"]
        Infernos["Infernos() map"]
        Weapons["Weapons() map"]
        Entities["Entities() map"]
        Bomb["Bomb() *Bomb"]
        Rules["Rules() GameRules"]
        TotalRoundsPlayed["TotalRoundsPlayed() int"]
        GamePhase["GamePhase() GamePhase"]
    end
    
    subgraph "Participants Interface"
        ByUserID["ByUserID() map[int]*Player"]
        ByEntityID["ByEntityID() map[int]*Player"]
        All["All() []*Player"]
        Playing["Playing() []*Player"]
        TeamMembers["TeamMembers(team) []*Player"]
        FindByHandle["FindByHandle64() *Player"]
    end
    
    ingameTick --> IngameTick
    tState --> Team
    ctState --> Team
    playersByUserID --> Participants
    playersByEntityID --> Participants
    grenadeProjectiles --> GrenadeProjectiles
    infernos --> Infernos
    weapons --> Weapons
    entities --> Entities
    bomb --> Bomb
    rules --> Rules
    
    Participants --> ByUserID
    Participants --> ByEntityID
    Participants --> All
    Participants --> Playing
    Participants --> TeamMembers
    Participants --> FindByHandle
```

**Key State Components:**

| Field | Type | Purpose |
|-------|------|---------|
| `ingameTick` | `int` | Current server tick number |
| `tState` / `ctState` | `common.TeamState` | Terrorist and CT team state |
| `playersByEntityID` | `map[int]*common.Player` | Players indexed by entity ID |
| `playersByUserID` | `map[int]*common.Player` | Players indexed by user ID |
| `playersBySteamID32` | `map[uint32]*common.Player` | Players indexed by SteamID32 |
| `grenadeProjectiles` | `map[int]*common.GrenadeProjectile` | Active grenade projectiles |
| `infernos` | `map[int]*common.Inferno` | Active fire grenades |
| `weapons` | `map[int]*common.Equipment` | All weapon entities |
| `entities` | `map[int]st.Entity` | All entities in the game |
| `bomb` | `common.Bomb` | Bomb state |
| `currentDefuser` | `*common.Player` | Player currently defusing |
| `currentPlanter` | `*common.Player` | Player currently planting |
| `rules` | `gameRules` | Game rules and ConVars |

**Initialization and Updates:**

The `gameState` is created in `newGameState()` and populated through four mechanisms:

| Mechanism | Entry Point | What It Updates |
|-----------|-------------|-----------------|
| Entity Binding | `bindEntities()` (via `handleClassInfo`) | Players, weapons, bomb, teams, grenades |
| String Tables | `handleCreateStringTable()` / `handleUpdateStringTable()` | Player name/SteamID via `rawPlayers` map |
| Game Events | `gameEventHandler` methods | Round state, planting/defusing flags |
| Property Callbacks | `entity.Property().OnUpdate()` | Bomb carrier, freeze time, game phase, flash state |

The `entities` map in `gameState` is maintained directly by `onEntity()` in [pkg/demoinfocs/net_messages.go:13-21](), which adds or removes entities as they are created or destroyed by `CSVCMsg_PacketEntities` updates.

**Sources:** [pkg/demoinfocs/game_state.go:18-66](), [pkg/demoinfocs/game_state.go:92-209](), [pkg/demoinfocs/game_state.go:225-253](), [pkg/demoinfocs/game_state.go:311-447]()

## Parser Configuration and Extension

The parser supports extensive configuration and extension through dependency injection and callback registration.

### Extension Points

```mermaid
graph LR
    subgraph "Parser Creation"
        ParserConfig["ParserConfig"]
        NewParser["NewParserWithConfig()"]
    end
    
    subgraph "Extension Mechanisms"
        EventHandlers["RegisterEventHandler()"]
        NetMsgHandlers["RegisterNetMessageHandler()"]
        AdditionalCreators["AdditionalNetMessageCreators"]
    end
    
    subgraph "Configuration Options"
        MsgQueueSize["MsgQueueBufferSize"]
        DisableMimic["DisableMimicSource1Events"]
        IgnorePanics["IgnorePacketEntitiesPanic"]
        Timeout["CSTVTimeout"]
    end
    
    ParserConfig --> NewParser
    NewParser --> EventHandlers
    NewParser --> NetMsgHandlers
    ParserConfig --> AdditionalCreators
    ParserConfig --> MsgQueueSize
    ParserConfig --> DisableMimic
    ParserConfig --> IgnorePanics
    ParserConfig --> Timeout
```

**Sources:** [pkg/demoinfocs/parser.go:471-521](), [pkg/demoinfocs/parser.go:525-582](), [pkg/demoinfocs/parser.go:260-268](), [pkg/demoinfocs/parser.go:282-291]()

The architecture provides multiple extension points for custom processing:
- **Event Handlers**: Custom functions for processing game events
- **Net Message Handlers**: Custom protobuf message processors  
- **Additional Message Creators**: Support for parsing unknown message types
- **Configuration Options**: Performance and behavior tuning

This layered architecture ensures separation of concerns while providing flexibility for different use cases, from simple event processing to complex game analysis applications.

---

