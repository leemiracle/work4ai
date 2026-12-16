<!-- source: DeepWiki mcp.deepwiki.com · repo jjbott/RocketLeagueReplayParser · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RocketLeagueReplayParser/BitReader.cs](RocketLeagueReplayParser/BitReader.cs)
- [RocketLeagueReplayParser/BitWriter.cs](RocketLeagueReplayParser/BitWriter.cs)
- [RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs](RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs)
- [RocketLeagueReplayParser/NetworkStream/PartyLeader.cs](RocketLeagueReplayParser/NetworkStream/PartyLeader.cs)
- [RocketLeagueReplayParser/NetworkStream/ProductAttribute.cs](RocketLeagueReplayParser/NetworkStream/ProductAttribute.cs)
- [RocketLeagueReplayParser/NetworkStream/UniqueId.cs](RocketLeagueReplayParser/NetworkStream/UniqueId.cs)
- [RocketLeagueReplayParser/Replay.cs](RocketLeagueReplayParser/Replay.cs)

</details>



## Purpose and Scope
This wiki page provides formal definitions of core domain concepts, game architecture terminology, serialization constructs, and network streaming types used across the `RocketLeagueReplayParser` codebase. Each entry details its conceptual role, parsing context, and code pointer references to assist developers navigating the underlying Unreal Engine architecture and Rocket League replay format.

---

## Domain Terms and Technical Definitions

### Actor
- **Definition**: An instance of a simulation entity in the Unreal Engine network game world (e.g., cars, the ball, goals, game events, or player replication info). Actors receive network updates, spawn/despawn over time, and hold replicated properties.
- **Code Pointers**: Handled during network stream playback in `Frame.Deserialize` and represented via state structures like `ActorStateState` and `ActiveActor` (`[RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs:82]()`).

### Channel
- **Definition**: The logical communication stream over which an actor's creation, updates, and destruction are synchronized across the network between server and client.
- **Code Pointers**: Referenced in replay network frames where actor channel IDs dictate routing of properties and lifecycle events.

### ClassNetCache
- **Definition**: A cached mapping structure containing properties and configuration associated with a specific network class index (`ClassIndex`). It defines property IDs (`MaxPropertyId`) and forms inheritance hierarchies via `Parent` and `Children` links.
- **Code Pointers**: Defined and populated during top-level parsing in `Replay.cs` (`[RocketLeagueReplayParser/Replay.cs:130-152]()`).

### Changelist
- **Definition**: The Unreal Engine build changelist number extracted from replay headers, used along with engine and network versions to handle conditional network parsing branches across game updates.
- **Code Pointers**: Passed into network deserialization routines such as `ActorStateProperty.Deserialize` (`[RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs:28-36]()`).

### Licensee Version
- **Definition**: A custom version identifier specific to Psyonix's modifications of the Unreal Engine backend, stored in the replay header. It governs structural variations in platform IDs, product attributes, and binary offsets.
- **Code Pointers**: Read in `Replay.DeserializeHeader` (`[RocketLeagueReplayParser/Replay.cs:50]()`) and evaluated throughout `UniqueId.cs` and `ProductAttribute.cs`.

### Psynet
- **Definition**: Psyonix's cross-platform backend services identifier network layer, representing players across different platforms or acting as a platform type (`UniqueIdType.Psynet`) within `UniqueId`.
- **Code Pointers**: Defined in `UniqueId.UniqueIdType` (`[RocketLeagueReplayParser/NetworkStream/UniqueId.cs:12]()`) and deserialized depending on `netVersion` thresholds (`[RocketLeagueReplayParser/NetworkStream/UniqueId.cs:78-88]()`).

### TAGame
- **Definition**: The primary UnrealScript package/namespace root prefix used for Rocket League-specific gameplay classes, actors, and components (e.g., `TAGame.Ball_TA`, `TAGame.PRI_TA`).
- **Code Pointers**: Widely referenced as property name strings in the switch dispatcher inside `ActorStateProperty.Deserialize` (`[RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs:50-141]()`).

### Fixed Compressed Float
- **Definition**: A specialized bit-level compression technique used by Unreal Engine to transmit floating-point vectors and rotation values using a specified bit-width (`numBits`) and maximum value (`maxValue`), applying a bias to support signed values.
- **Code Pointers**: Implemented for reading and writing via `BitReader.ReadFixedCompressedFloat` and `BitWriter.WriteFixedCompressedFloat` (`[RocketLeagueReplayParser/BitWriter.cs:123-152]()`).

### RBState (Rigid Body State)
- **Definition**: The packed physics state structure representing an actor's rigid body kinematics, which includes position, linear velocity, rotation, and angular velocity vectors.
- **Code Pointers**: Deserialized via `RigidBodyState.Deserialize` when matching the property name `TAGame.RBActor_TA:ReplicatedRBState` (`[RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs:53-55]()`).

---

## Conceptual Architecture Mapping

The following diagram illustrates how abstract game concepts map to concrete parsing and data-holder entities in the codebase:

```mermaid
graph TD
    A["Game Concept: Actor / Entity"] --> B["Code: ActiveActor & ActorStateProperty"]
    C["Game Concept: Network Class Hierarchy"] --> D["Code: ClassNetCache & ClassIndex"]
    E["Game Concept: Physics & Kinematics"] --> F["Code: RigidBodyState (RBState)"]
    G["Game Concept: Player Identity"] --> H["Code: UniqueId (SteamId, Ps4Id, Epic, Psynet)"]
    I["Game Concept: Bit-Level Serialization"] --> J["Code: BitReader & BitWriter"]
    
    subnames1["Source Mapping"]
    B -->|"[RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs]"| K1["ActorStateProperty.Deserialize"]
    D -->|"[RocketLeagueReplayParser/Replay.cs]"| K2["ClassNetCache.Deserialize"]
    F -->|"[RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs]"| K3["RigidBodyState.Deserialize"]
    H -->|"[RocketLeagueReplayParser/NetworkStream/UniqueId.cs]"| K4["UniqueId.Deserialize"]
    J -->|"[RocketLeagueReplayParser/BitReader.cs]"| K5["ReadFixedCompressedFloat"]
```
*Sources: [`RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs:28-83](), [`RocketLeagueReplayParser/Replay.cs:123-152](), [`RocketLeagueReplayParser/NetworkStream/UniqueId.cs:18-36](), [`RocketLeagueReplayParser/BitReader.cs:227-232]()`

---

## Serialization & Version Gate Glossary

```mermaid
graph TD
    ReplayHeader["Replay Header"] --> EngineVer["EngineVersion"]
    ReplayHeader --> LicenseeVer["LicenseeVersion"]
    ReplayHeader --> NetVer["NetVersion"]
    ReplayHeader --> Changelist["Changelist"]
    
    EngineVer --> Gate["Version Compatibility Gate"]
    LicenseeVer --> Gate
    NetVer --> Gate
    Changelist --> Gate
    
    Gate -->|"Determines Bit Layout"| UniqueIdParser["UniqueId.Deserialize"]
    Gate -->|"Determines Property IDs"| ActorPropParser["ActorStateProperty.Deserialize"]
    Gate -->|"Determines Product Flags"| ProdAttrParser["ProductAttribute.Deserialize"]
```
*Sources: [`RocketLeagueReplayParser/Replay.cs:43-61](), [`RocketLeagueReplayParser/NetworkStream/UniqueId.cs:18-36](), [`RocketLeagueReplayParser/NetworkStream/ProductAttribute.cs:20-78]()`