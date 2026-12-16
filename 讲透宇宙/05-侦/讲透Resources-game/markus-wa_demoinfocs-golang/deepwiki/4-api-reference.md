<!-- source: DeepWiki mcp.deepwiki.com · repo markus-wa/demoinfocs-golang · page 4 API Reference · fetched 2026-11-16 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/demoinfocs/common/common_test.go](pkg/demoinfocs/common/common_test.go)
- [pkg/demoinfocs/common/player.go](pkg/demoinfocs/common/player.go)
- [pkg/demoinfocs/common/player_test.go](pkg/demoinfocs/common/player_test.go)
- [pkg/demoinfocs/datatables_test.go](pkg/demoinfocs/datatables_test.go)
- [pkg/demoinfocs/events/events_test.go](pkg/demoinfocs/events/events_test.go)
- [pkg/demoinfocs/fake/game_rules.go](pkg/demoinfocs/fake/game_rules.go)
- [pkg/demoinfocs/fake/game_state.go](pkg/demoinfocs/fake/game_state.go)
- [pkg/demoinfocs/fake/parser.go](pkg/demoinfocs/fake/parser.go)
- [pkg/demoinfocs/fake/parser_test.go](pkg/demoinfocs/fake/parser_test.go)
- [pkg/demoinfocs/fake/participants.go](pkg/demoinfocs/fake/participants.go)
- [pkg/demoinfocs/game_rules_interface.go](pkg/demoinfocs/game_rules_interface.go)
- [pkg/demoinfocs/game_state_interface.go](pkg/demoinfocs/game_state_interface.go)
- [pkg/demoinfocs/game_state_test.go](pkg/demoinfocs/game_state_test.go)
- [pkg/demoinfocs/parser_interface.go](pkg/demoinfocs/parser_interface.go)
- [pkg/demoinfocs/parser_test.go](pkg/demoinfocs/parser_test.go)
- [pkg/demoinfocs/participants_interface.go](pkg/demoinfocs/participants_interface.go)

</details>



This section documents the complete public API of `demoinfocs-golang`. It covers the interfaces and types that consumers of the library interact with directly: parsing demos, accessing game state, reading player data, and inspecting in-game objects.

For an explanation of *how* these components work internally, see [Core Architecture](#3). For setup and a first working example, see [Getting Started](#2).

---

## Package Layout

The public API is spread across two primary packages and one mock package:

| Package | Import Path | Role |
|---|---|---|
| `demoinfocs` | `github.com/markus-wa/demoinfocs-golang/v5/pkg/demoinfocs` | `Parser`, `GameState`, `Participants`, `GameRules` interfaces |
| `common` | `.../pkg/demoinfocs/common` | `Player`, `TeamState`, `Equipment`, `Bomb`, `Inferno`, `GrenadeProjectile`, `Hostage` types |
| `events` | `.../pkg/demoinfocs/events` | All structured event types |
| `fake` | `.../pkg/demoinfocs/fake` | Testify-based mocks of `Parser`, `GameState`, `Participants`, `GameRules` |

Sources: [pkg/demoinfocs/parser_interface.go:1-10](), [pkg/demoinfocs/game_state_interface.go:1-10](), [pkg/demoinfocs/fake/parser.go:1-16]()

---

## Interface Dependency Map

The following diagram shows how the primary public interfaces relate to each other and maps them to their defining files.

**Primary API Interfaces**

```mermaid
graph TD
    ParserInterface["Parser\n(parser_interface.go)"]
    GameStateInterface["GameState\n(game_state_interface.go)"]
    ParticipantsInterface["Participants\n(participants_interface.go)"]
    GameRulesInterface["GameRules\n(game_rules_interface.go)"]
    TeamState["common.TeamState\n(common/team.go)"]
    Player["common.Player\n(common/player.go)"]
    Equipment["common.Equipment\n(common/equipment.go)"]
    Bomb["common.Bomb\n(common/bomb.go)"]
    Inferno["common.Inferno\n(common/inferno.go)"]
    GrenadeProjectile["common.GrenadeProjectile\n(common/common.go)"]
    Hostage["common.Hostage\n(common/hostage.go)"]

    ParserInterface -->|"GameState()"| GameStateInterface
    GameStateInterface -->|"Participants()"| ParticipantsInterface
    GameStateInterface -->|"Rules()"| GameRulesInterface
    GameStateInterface -->|"TeamTerrorists()\nTeamCounterTerrorists()"| TeamState
    GameStateInterface -->|"GrenadeProjectiles()"| GrenadeProjectile
    GameStateInterface -->|"Infernos()"| Inferno
    GameStateInterface -->|"Weapons()"| Equipment
    GameStateInterface -->|"Bomb()"| Bomb
    GameStateInterface -->|"Hostages()"| Hostage
    ParticipantsInterface -->|"All()\nPlaying()\nConnected()"| Player
    TeamState -->|"Members()"| Player
    Player -->|"ActiveWeapon()\nWeapons()"| Equipment
```

Sources: [pkg/demoinfocs/parser_interface.go:34-122](), [pkg/demoinfocs/game_state_interface.go:12-67](), [pkg/demoinfocs/participants_interface.go:14-58](), [pkg/demoinfocs/game_rules_interface.go:12-28]()

---

## Mock Implementations

The `fake` package provides testify-based mocks for all major interfaces, which implement the same interfaces as the real types:

**Mock Types and Their Implemented Interfaces**

```mermaid
graph LR
    subgraph "pkg/demoinfocs/fake"
        FakeParser["fake.Parser\n(fake/parser.go)"]
        FakeGameState["fake.GameState\n(fake/game_state.go)"]
        FakeParticipants["fake.Participants\n(fake/participants.go)"]
        FakeGameRules["fake.GameRules\n(fake/game_rules.go)"]
    end

    subgraph "pkg/demoinfocs (interfaces)"
        IParser["demoinfocs.Parser"]
        IGameState["demoinfocs.GameState"]
        IParticipants["demoinfocs.Participants"]
        IGameRules["demoinfocs.GameRules"]
    end

    FakeParser -->|"implements"| IParser
    FakeGameState -->|"implements"| IGameState
    FakeParticipants -->|"implements"| IParticipants
    FakeGameRules -->|"implements"| IGameRules
```

Sources: [pkg/demoinfocs/fake/parser.go:16-16](), [pkg/demoinfocs/fake/game_state.go:11-11](), [pkg/demoinfocs/fake/participants.go:10-10](), [pkg/demoinfocs/fake/game_rules.go:12-12]()

---

## Sub-sections

### [4.1 — Parser Interface](#4.1)

Covers the `Parser` interface defined in [pkg/demoinfocs/parser_interface.go](), including:

- Constructor functions: `NewParser`, `NewParserWithConfig`, `ParseFile`
- Parsing methods: `ParseToEnd()`, `ParseNextFrame()`, `ParseHeader()`
- Event registration: `RegisterEventHandler()`, `UnregisterEventHandler()`
- Net message registration: `RegisterNetMessageHandler()`, `UnregisterNetMessageHandler()`
- Status accessors: `CurrentFrame()`, `CurrentTime()`, `TickRate()`, `TickTime()`, `Progress()`
- Cancellation and cleanup: `Cancel()`, `Close()`

---

### [4.2 — Game State API](#4.2)

Covers the `GameState`, `Participants`, and `GameRules` interfaces, all defined in [pkg/demoinfocs/]():

| Interface | Defined In |
|---|---|
| `GameState` | `game_state_interface.go` |
| `Participants` | `participants_interface.go` |
| `GameRules` | `game_rules_interface.go` |

Key methods include team accessors (`TeamTerrorists()`, `TeamCounterTerrorists()`), tick info (`IngameTick()`), round state (`IsWarmupPeriod()`, `IsFreezetimePeriod()`, `IsMatchStarted()`), entity lookup (`EntityByHandle()`), and ConVar access (`ConVars()`).

---

### [4.3 — Players and Teams](#4.3)

Covers the `Player` struct and `TeamState` type defined in [pkg/demoinfocs/common/player.go]() and the adjacent team file:

- Identity: `SteamID64`, `Name`, `UserID`, `SteamID32()`, `ClanTag()`
- Status: `IsAlive()`, `IsBlinded()`, `IsAirborne()`, `IsDucking()`, `Health()`, `Armor()`
- Position and view: `Position()`, `ViewDirectionX()`, `ViewDirectionY()`
- Equipment: `ActiveWeapon()`, `Weapons()`, `Inventory`
- Scoreboard: `Kills()`, `Deaths()`, `Assists()`, `MVPs()`, `Score()`, `Rank()`
- Economy: `Money()`, `MoneySpentThisRound()`, `MoneySpentTotal()`
- Flags: `PlayerFlags` type with `OnGround()`, `Ducking()`, `DuckingKeyPressed()`

---

### [4.4 — Equipment and Weapons](#4.4)

Covers the `Equipment` struct, `EquipmentType`, and `EquipmentClass` constants from the `common` package:

- Type constants: `EqAK47`, `EqGlock`, `EqKnife`, `EqFlash`, etc.
- Class groupings: firearms, grenades, equipment
- `Equipment` methods: ammo counts, zoom level, silenced state, owner lookup
- Utility functions: `MapEquipment()`, `EquipmentIndexMapping`

---

### [4.5 — Game Objects](#4.5)

Covers non-player game entities tracked in `GameState`, all defined in [pkg/demoinfocs/common/]():

| Type | Accessor on GameState | Description |
|---|---|---|
| `common.Bomb` | `Bomb()` | Bomb carrier, position, defuse state |
| `common.Inferno` | `Infernos()` | Active fire areas from molotovs/incendiaries |
| `common.GrenadeProjectile` | `GrenadeProjectiles()` | In-flight grenade entities |
| `common.Hostage` | `Hostages()` | Hostage entities (hostage mode maps) |

Includes fields, lifecycle notes, and `TrajectoryEntry` for grenade path data.

---

## Error Values

Key sentinel errors defined in the `demoinfocs` package:

| Symbol | Meaning |
|---|---|
| `ErrCancelled` | Returned by `ParseToEnd()` when `Cancel()` is called |
| `ErrUnexpectedEndOfDemo` | Incomplete or truncated demo file |
| `ErrFailedToRetrieveGameRule` | `GameRules` method could not read the requested value |

Errors specific to player data (`ErrDataNotAvailable`, `ErrNotSupportedByDemo`) are defined in [pkg/demoinfocs/common/player.go:522-524]().

Sources: [pkg/demoinfocs/parser_interface.go:103-122](), [pkg/demoinfocs/common/player.go:521-524]()

---

