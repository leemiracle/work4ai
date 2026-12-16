<!-- source: DeepWiki mcp.deepwiki.com · repo jjbott/RocketLeagueReplayParser · page 3 Network Stream Subsystem · fetched 2026-11-16 -->

# Network Stream Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RocketLeagueReplayParser/NetworkStream/ActorState.cs](RocketLeagueReplayParser/NetworkStream/ActorState.cs)
- [RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs](RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs)
- [RocketLeagueReplayParser/NetworkStream/Frame.cs](RocketLeagueReplayParser/NetworkStream/Frame.cs)

</details>



The Network Stream Subsystem is responsible for decoding the compressed, bit-packed network payload found in Part 2 of a Rocket League replay file. This subsystem parses the raw byte stream into sequential game `Frame` structures, tracks individual actor lifecycles via `ActorState`, and resolves replicated property updates through `ActorStateProperty`.

For deeper technical details, explore the following child pages:
- [Bit-Level I/O: BitReader and BitWriter](#3.1) — Bit array manipulation, `ReadUInt32Max`, fixed compressed floats, string reading, and byte/bit extension helpers.
- [Frames and Actor Lifecycle](#3.2) — `Frame.Deserialize` loop, `ActorStateState` (New/Existing/Deleted), actor channels, and initial position/rotation tracking.
- [Actor State Properties](#3.3) — Property ID to name resolution and the dispatch switch for deserializing and serializing replicated properties.
- [Version Compatibility Handling](#3.4) — How `engineVersion`, `licenseeVersion`, `netVersion`, and `changelist` gate parsing branches across game patches.

---

## High-Level Architecture

The network stream architecture transitions data from raw compressed bytes into high-level game entities. The orchestrator reads individual bits through `BitReader`, bundles them into `Frame` objects, manages actor lifecycles using `ActorState`, and populates properties using `ActorStateProperty`.

```mermaid
graph TD
    CompressedStream[""Compressed Byte Stream""] --> BitReader[""BitReader (RocketLeagueReplayParser.NetworkStream.BitReader)""]
    BitReader --> FrameDeserialize[""Frame.Deserialize (RocketLeagueReplayParser.NetworkStream.Frame)""]
    FrameDeserialize --> ActorState[""ActorState (RocketLeagueReplayParser.NetworkStream.ActorState)""]
    ActorState --> ActorStateProperty[""ActorStateProperty (RocketLeagueReplayParser.NetworkStream.ActorStateProperty)""]
    
    subclass ActorStateClass ActorState
    subclass FrameDeserializeClass FrameDeserialize
```
*Sources: [RocketLeagueReplayParser/NetworkStream/Frame.cs:29-100](), [RocketLeagueReplayParser/NetworkStream/ActorState.cs:17-34](), [RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs:28-45]()*

---

## 3.1. Bit-Level I/O: BitReader and BitWriter

The foundation of the network stream parser relies on bit-level stream operations. Because Unreal Engine network packets pack data densely without byte-alignment boundaries, standard stream readers are insufficient. 

`BitReader` and `BitWriter` provide precise bit array manipulations, supporting operations such as reading arbitrary bit lengths, extracting variable-length integers via `ReadUInt32Max`, handling fixed-precision compressed floats, and decoding length-prefixed strings.

For detailed implementation specifics, see [Bit-Level I/O: BitReader and BitWriter](#3.1).

*Sources: [RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs:35-43]()*

---

## 3.2. Frames and Actor Lifecycle

Replays are recorded as a series of chronological snapshots called frames. Each `Frame` contains a timestamp, a delta time from the previous frame, and a collection of actor state modifications. 

The `Frame.Deserialize` method processes these frames by iterating through active actor updates until an end-of-frame marker is encountered [RocketLeagueReplayParser/NetworkStream/Frame.cs:58-85](). Actors move through three distinct lifecycle states represented by `ActorStateState`: `New`, `Existing`, and `Deleted` [RocketLeagueReplayParser/NetworkStream/ActorState.cs:10-15]().

For detailed implementation specifics, see [Frames and Actor Lifecycle](#3.2).

```mermaid
graph TD
    FrameLoop[""Frame.Deserialize""] --> ReadHeader[""Read Time and Delta""]
    ReadHeader --> ReadActors[""While Bit == true""]
    ReadActors --> ParseState[""ActorState.Deserialize""]
    ParseState --> CheckState{""ActorStateState""}
    CheckState -->|New| AddActive[""Add to existingActorStates dictionary""]
    CheckState -->|Existing| UpdateActive[""Update existingActorStates entry""]
    CheckState -->|Deleted| RemoveActive[""Remove from existingActorStates dictionary""]
```
*Sources: [RocketLeagueReplayParser/NetworkStream/Frame.cs:29-100](), [RocketLeagueReplayParser/NetworkStream/ActorState.cs:10-15]()*

---

## 3.3. Actor State Properties

When an actor is updated within a frame, it typically carries a set of replicated properties. `ActorStateProperty` maps numerical property IDs back to their human-readable property names using class network cache maps (`IClassNetCache`) [RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs:41-45]().

Properties are routed through a comprehensive dispatch switch that handles diverse data domains, including geometry and physics types (`RigidBodyState`), player identities, loadouts, camera settings, and gameplay events (such as demolitions and scoring).

For detailed implementation specifics, see [Actor State Properties](#3.3).

*Sources: [RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs:28-141]()*

---

## 3.4. Version Compatibility Handling

Rocket League has evolved across hundreds of game patches, resulting in engine updates, modified network serialization layouts, and changing property mappings. The network stream subsystem inspects metadata parameters—specifically `engineVersion`, `licenseeVersion`, `netVersion`, and `changelist`—to conditionally branch parsing logic where data structures have changed.

For detailed implementation specifics, see [Version Compatibility Handling](#3.4).

*Sources: [RocketLeagueReplayParser/NetworkStream/ActorStateProperty.cs:28-35](), [RocketLeagueReplayParser/NetworkStream/Frame.cs:29-30]()*

---

