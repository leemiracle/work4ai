<!-- source: DeepWiki mcp.deepwiki.com · repo jjbott/RocketLeagueReplayParser · extra page Gameplay Event Types · fetched 2026-11-16 -->

# Gameplay Event Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RocketLeagueReplayParser/NetworkStream/LogoData.cs](RocketLeagueReplayParser/NetworkStream/LogoData.cs)
- [RocketLeagueReplayParser/NetworkStream/NewReplicatedPickupData.cs](RocketLeagueReplayParser/NetworkStream/NewReplicatedPickupData.cs)
- [RocketLeagueReplayParser/NetworkStream/ObjectTarget.cs](RocketLeagueReplayParser/NetworkStream/ObjectTarget.cs)
- [RocketLeagueReplayParser/NetworkStream/PickupInfo.cs](RocketLeagueReplayParser/NetworkStream/PickupInfo.cs)
- [RocketLeagueReplayParser/NetworkStream/PrivateMatchSettings.cs](RocketLeagueReplayParser/NetworkStream/PrivateMatchSettings.cs)
- [RocketLeagueReplayParser/NetworkStream/ReplicatedBoost.cs](RocketLeagueReplayParser/NetworkStream/ReplicatedBoost.cs)
- [RocketLeagueReplayParser/NetworkStream/ReplicatedDemolish.cs](RocketLeagueReplayParser/NetworkStream/ReplicatedDemolish.cs)
- [RocketLeagueReplayParser/NetworkStream/ReplicatedDemolishCustomFx.cs](RocketLeagueReplayParser/NetworkStream/ReplicatedDemolishCustomFx.cs)
- [RocketLeagueReplayParser/NetworkStream/ReplicatedDemolishExtended.cs](RocketLeagueReplayParser/NetworkStream/ReplicatedDemolishExtended.cs)
- [RocketLeagueReplayParser/NetworkStream/ReplicatedDemolishGoalExplosion.cs](RocketLeagueReplayParser/NetworkStream/ReplicatedDemolishGoalExplosion.cs)
- [RocketLeagueReplayParser/NetworkStream/ReplicatedExplosionData.cs](RocketLeagueReplayParser/NetworkStream/ReplicatedExplosionData.cs)
- [RocketLeagueReplayParser/NetworkStream/ReplicatedExplosionDataExtended.cs](RocketLeagueReplayParser/NetworkStream/ReplicatedExplosionDataExtended.cs)
- [RocketLeagueReplayParser/NetworkStream/ReplicatedPickupData.cs](RocketLeagueReplayParser/NetworkStream/ReplicatedPickupData.cs)
- [RocketLeagueReplayParser/NetworkStream/ReplicatedStatEvent.cs](RocketLeagueReplayParser/NetworkStream/ReplicatedStatEvent.cs)
- [RocketLeagueReplayParser/NetworkStream/TeamPaint.cs](RocketLeagueReplayParser/NetworkStream/TeamPaint.cs)

</details>



## Overview

The gameplay event subsystem handles the deserialization and serialization of structured data payloads transmitted across the Rocket League network stream for distinct in-game occurrences. These include car demolitions, explosion details, boost pickups, item collections, stat events, team paint configurations, and private match settings. Each gameplay event type provides dedicated static `Deserialize` and instance `Serialize` methods operating on a `BitReader` or `BitWriter` stream, frequently incorporating version-dependent positional vectors and actor references.

---

## 1. Demolish Variants

Car demolitions in Rocket League involve complex interactions between an attacker and a victim, along with velocity vectors and custom visual effects. The parser models these through several classes sharing a common inheritance and composition structure.

`ReplicatedDemolish` manages the core attacker and victim entities alongside their respective velocities. It is deserialized using `ReplicatedDemolish.Deserialize` [RocketLeagueReplayParser/NetworkStream/ReplicatedDemolish.cs:16-23]() and serialized via `ReplicatedDemolish.Serialize` [RocketLeagueReplayParser/NetworkStream/ReplicatedDemolish.cs:33-39](). 

Variants extend or wrap this base payload:
- `ReplicatedDemolishCustomFx` appends custom FX flags and an integer identifier before invoking base demolition deserialization [RocketLeagueReplayParser/NetworkStream/ReplicatedDemolishCustomFx.cs:15-24]().
- `ReplicatedDemolishGoalExplosion` handles specialized goal explosion demolitions, tracking goal explosion owner flags, attacker/victim actor IDs, and velocities [RocketLeagueReplayParser/NetworkStream/ReplicatedDemolishGoalExplosion.cs:18-32]().
- `ReplicatedDemolishExtended` builds upon standard demolition telemetry for extended patch variations.

```mermaid
graph TD
    A["ReplicatedDemolish"] --> B["Attacker (ObjectTarget)"]
    A --> C["Victim (ObjectTarget)"]
    A --> D["AttackerVelocity (Vector3D)"]
    A --> E["VictimVelocity (Vector3D)"]
    
    F["ReplicatedDemolishCustomFx"] --> G["Unknown1 (bool)"]
    F --> H["Unknown2 (Int32)"]
    F --> A
    
    I["ReplicatedDemolishGoalExplosion"] --> J["GoalExplosionOwner (Int32)"]
    I --> K["AttackerActorId (Int32)"]
    I --> L["VictimActorId (UInt32)"]
    I --> D
    I --> E
```
Sources: 
- `RocketLeagueReplayParser/NetworkStream/ReplicatedDemolish.cs`
- `RocketLeagueReplayParser/NetworkStream/ReplicatedDemolishCustomFx.cs`
- `RocketLeagueReplayParser/NetworkStream/ReplicatedDemolishGoalExplosion.cs`

---

## 2. Explosion Data

Explosion events (such as goals or dynamic impacts) are represented by `ReplicatedExplosionData` and its extended variant, capturing the primary active actor and spatial coordinates.

`ReplicatedExplosionData` exposes an `ActiveActor` and a net-version-aware `Vector3D` position [RocketLeagueReplayParser/NetworkStream/ReplicatedExplosionData.cs:9-27](). `ReplicatedExplosionDataExtended` inherits from `ReplicatedExplosionData` and introduces a `SecondaryActor` property to support multi-actor explosion sequences [RocketLeagueReplayParser/NetworkStream/ReplicatedExplosionDataExtended.cs:9-26]().

```mermaid
graph TD
    ED["ReplicatedExplosionData"] --> EA["Actor (ActiveActor)"]
    ED --> EP["Position (Vector3D)"]
    
    EDE["ReplicatedExplosionDataExtended"] --> ED
    EDE --> ESA["SecondaryActor (ActiveActor)"]
```
Sources:
- `RocketLeagueReplayParser/NetworkStream/ReplicatedExplosionData.cs`
- `RocketLeagueReplayParser/NetworkStream/ReplicatedExplosionDataExtended.cs`

---

## 3. Pickups and Boost

Boost pads and in-game item pickups are tracked via specialized data structures that record actor associations and collection amounts.

- `ReplicatedPickupData`: Deserializes a boolean flag, an actor identifier (`ActorId`), and a secondary boolean flag [RocketLeagueReplayParser/NetworkStream/ReplicatedPickupData.cs:15-24]().
- `NewReplicatedPickupData`: A newer variant replacing trailing flags with a byte property (`Unknown2`) [RocketLeagueReplayParser/NetworkStream/NewReplicatedPickupData.cs:13-22]().
- `PickupInfo`: Captures granular telemetry flags and actor IDs [RocketLeagueReplayParser/NetworkStream/PickupInfo.cs:18-30]().
- `ReplicatedBoost`: Tracks boost consumption and grants through four byte properties (`GrantCount`, `BoostAmount`, `Unused1`, `Unused2`) [RocketLeagueReplayParser/NetworkStream/ReplicatedBoost.cs:16-26]().

```mermaid
graph TD
    RPD["ReplicatedPickupData"] --> RPD1["Unknown1 (bool)"]
    RPD --> RPD2["ActorId (Int32)"]
    RPD --> RPD3["Unknown2 (bool)"]
    
    NRPD["NewReplicatedPickupData"] --> NRPD1["Unknown1 (bool)"]
    NRPD --> NRPD2["ActorId (Int32)"]
    NRPD --> NRPD3["Unknown2 (byte)"]
    
    RB["ReplicatedBoost"] --> RB1["GrantCount (byte)"]
    RB --> RB2["BoostAmount (byte)"]
```
Sources:
- `RocketLeagueReplayParser/NetworkStream/ReplicatedPickupData.cs`
- `RocketLeagueReplayParser/NetworkStream/NewReplicatedPickupData.cs`
- `RocketLeagueReplayParser/NetworkStream/PickupInfo.cs`
- `RocketLeagueReplayParser/NetworkStream/ReplicatedBoost`

---

## 4. Stat Events, Team Paint, and Match Settings

Non-spatial gameplay events communicate player achievements, team customisation, and server parameters.

- `ReplicatedStatEvent`: Maps stat events (such as "Epic Save") using an `ObjectId` integer reference tied to the game's object cache [RocketLeagueReplayParser/NetworkStream/ReplicatedStatEvent.cs:17-23]().
- `TeamPaint`: Deserializes team numbers, primary color IDs, custom color IDs, team finish IDs, and custom finish IDs referencing assets in `TAGame.upk` [RocketLeagueReplayParser/NetworkStream/TeamPaint.cs:23-34]().
- `PrivateMatchSettings`: Parses mutator string lists (comma-delimited), game names, passwords, and visibility flags [RocketLeagueReplayParser/NetworkStream/PrivateMatchSettings.cs:18-29]().

```mermaid
graph TD
    RSE["ReplicatedStatEvent"] --> RSE1["Unknown1 (bool)"]
    RSE --> RSE2["ObjectId (Int32)"]
    
    TP["TeamPaint"] --> TP1["TeamNumber (byte)"]
    TP --> TP2["TeamColorId (byte)"]
    TP --> TP3["TeamFinishId (UInt32)"]
    
    PMS["PrivateMatchSettings"] --> PMS1["Mutators (IEnumerable<string>)"]
    PMS --> PMS2["GameName (string)"]
    PMS --> PMS3["Password (string)"]
```
Sources:
- `RocketLeagueReplayParser/NetworkStream/ReplicatedStatEvent.cs`
- `RocketLeagueReplayParser/NetworkStream/TeamPaint.cs`
- `RocketLeagueReplayParser/NetworkStream/PrivateMatchSettings.cs`

---

## 5. System-to-Code Mappings

The following diagrams bridge natural language domain concepts to their exact implementations in the codebase.

### Demolish and Explosion Domain Mapping

```mermaid
graph TD
    NL_DEMOLISH["Car Demolition Event"] --> C_DEMOLISH["ReplicatedDemolish"]
    NL_DEMOLISH_FX["Custom FX Demolition"] --> C_DEMOLISH_FX["ReplicatedDemolishCustomFx"]
    NL_GOAL_DEMO["Goal Explosion Demolition"] --> C_GOAL_DEMO["ReplicatedDemolishGoalExplosion"]
    NL_EXPLOSION["Explosion Data"] --> C_EXPLOSION["ReplicatedExplosionData"]
    NL_EXT_EXPLOSION["Extended Explosion Data"] --> C_EXT_EXPLOSION["ReplicatedExplosionDataExtended"]

    C_DEMOLISH -->|Method| M_DEMO_DESER["ReplicatedDemolish.Deserialize"]
    C_DEMOLISH_FX -->|Method| M_FX_DESER["ReplicatedDemolishCustomFx.Deserialize"]
    C_GOAL_DEMO -->|Method| M_GOAL_DESER["ReplicatedDemolishGoalExplosion.Deserialize"]
    C_EXPLOSION -->|Method| M_EXP_DESER["ReplicatedExplosionData.Deserialize"]
    C_EXT_EXPLOSION -->|Method| M_EXT_DESER["ReplicatedExplosionDataExtended.Deserialize"]
```
Sources:
- `RocketLeagueReplayParser/NetworkStream/ReplicatedDemolish.cs`
- `RocketLeagueReplayParser/NetworkStream/ReplicatedDemolishCustomFx.cs`
- `RocketLeagueReplayParser/NetworkStream/ReplicatedDemolishGoalExplosion.cs`
- `RocketLeagueReplayParser/NetworkStream/ReplicatedExplosionData.cs`
- `RocketLeagueReplayParser/NetworkStream/ReplicatedExplosionDataExtended.cs`

### Pickups, Boost, and Match Settings Domain Mapping

```mermaid
graph TD
    NL_PICKUP["Pickup Event Data"] --> C_PICKUP["ReplicatedPickupData"]
    NL_NEW_PICKUP["Modern Pickup Data"] --> C_NEW_PICKUP["NewReplicatedPickupData"]
    NL_BOOST["Boost Grant Data"] --> C_BOOST["ReplicatedBoost"]
    NL_STAT["Stat Event Data"] --> C_STAT["ReplicatedStatEvent"]
    NL_PAINT["Team Customization"] --> C_PAINT["TeamPaint"]
    NL_MUTATORS["Private Match Rules"] --> C_MUTATORS["PrivateMatchSettings"]

    C_PICKUP -->|Method| M_P_DESER["ReplicatedPickupData.Deserialize"]
    C_NEW_PICKUP -->|Method| M_NP_DESER["NewReplicatedPickupData.Deserialize"]
    C_BOOST -->|Method| M_B_DESER["ReplicatedBoost.Deserialize"]
    C_STAT -->|Method| M_S_DESER["ReplicatedStatEvent.Deserialize"]
    C_PAINT -->|Method| M_TP_DESER["TeamPaint.Deserialize"]
    C_MUTATORS -->|Method| M_M_DESER["PrivateMatchSettings.Deserialize"]
```
Sources:
- `RocketLeagueReplayParser/NetworkStream/ReplicatedPickupData.cs`
- `RocketLeagueReplayParser/NetworkStream/NewReplicatedPickupData.cs`
- `RocketLeagueReplayParser/NetworkStream/ReplicatedBoost.cs`
- `RocketLeagueReplayParser/NetworkStream/ReplicatedStatEvent.cs`
- `RocketLeagueReplayParser/NetworkStream/TeamPaint.cs`
- `RocketLeagueReplayParser/NetworkStream/PrivateMatchSettings.cs`

---

