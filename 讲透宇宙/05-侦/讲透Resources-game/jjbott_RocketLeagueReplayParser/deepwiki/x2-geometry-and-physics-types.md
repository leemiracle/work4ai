<!-- source: DeepWiki mcp.deepwiki.com · repo jjbott/RocketLeagueReplayParser · extra page Geometry and Physics Types · fetched 2026-11-16 -->

# Geometry and Physics Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RocketLeagueReplayParser/NetworkStream/FixedPointVector3D.cs](RocketLeagueReplayParser/NetworkStream/FixedPointVector3D.cs)
- [RocketLeagueReplayParser/NetworkStream/ImpulseData.cs](RocketLeagueReplayParser/NetworkStream/ImpulseData.cs)
- [RocketLeagueReplayParser/NetworkStream/Quaternion.cs](RocketLeagueReplayParser/NetworkStream/Quaternion.cs)
- [RocketLeagueReplayParser/NetworkStream/RigidBodyState.cs](RocketLeagueReplayParser/NetworkStream/RigidBodyState.cs)
- [RocketLeagueReplayParser/NetworkStream/Rotator.cs](RocketLeagueReplayParser/NetworkStream/Rotator.cs)
- [RocketLeagueReplayParser/NetworkStream/Vector3D.cs](RocketLeagueReplayParser/NetworkStream/Vector3D.cs)
- [RocketLeagueReplayParser/NetworkStream/WeldedInfo.cs](RocketLeagueReplayParser/NetworkStream/WeldedInfo.cs)

</details>



## Purpose and Scope
This page details the implementation of geometry and physics data structures used within the network stream subsystem of `RocketLeagueReplayParser`. These classes decode and encode spatial data, object orientations, and rigid-body physical states replicated across network frames. Specifically, this covers `IVector3D`, `Vector3D`, `FixedPointVector3D`, `Rotator`, `Quaternion`, `RigidBodyState`, `WeldedInfo`, and `ImpulseData`.

---

## Vector Representations (`IVector3D`, `Vector3D`, `FixedPointVector3D`)

Spatial positions and velocities are represented via vector structures that support Unreal Engine's compressed integer bit-packing schemes depending on the replay's network version (`netVersion`).

- **`IVector3D` Interface**: Defines the contract for 3D coordinates (`X`, `Y`, `Z`) and bit stream serialization [`RocketLeagueReplayParser/NetworkStream/Vector3D.cs:9-16`]().
- **`Vector3D`**: Implements compressed vector serialization. Depending on whether `netVersion` is greater than or equal to 7, it reads up to 22 or 20 bits for the magnitude exponent (`NumBits`), followed by signed bit offsets (`DX`, `DY`, `DZ`) [`RocketLeagueReplayParser/NetworkStream/Vector3D.cs:29-70`](). It also supports fixed-point compressed float deserialization via `DeserializeFixed` [`RocketLeagueReplayParser/NetworkStream/Vector3D.cs:111-120`]().
- **`FixedPointVector3D`**: Wraps `Vector3D` and scales down the deserialized integer vector components by a factor of 100 for network versions $\ge 5$ [`RocketLeagueReplayParser/NetworkStream/FixedPointVector3D.cs:10-28`]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    IVec["IVector3D"]
    Vec["Vector3D"]
    FPVec["FixedPointVector3D"]
    
    IVec -->|implemented by| Vec
    IVec -->|implemented by| FPVec
    FPVec -->|wraps| Vec
    
    subsources["Sources"]
    S1["RocketLeagueReplayParser/NetworkStream/Vector3D.cs:9-137"]
    S2["RocketLeagueReplayParser/NetworkStream/FixedPointVector3D.cs:10-40"]
```
Sources: `RocketLeagueReplayParser/NetworkStream/Vector3D.cs:9-137`, `RocketLeagueReplayParser/NetworkStream/FixedPointVector3D.cs:10-40`

---

## Rotations and Orientations (`Rotator`, `Quaternion`)

Actor orientations in Rocket League replays use either traditional Euler angles (`Rotator`) or compressed quaternions (`Quaternion`), depending on engine version and data requirements.

- **`Rotator`**: Represents `Pitch`, `Yaw`, and `Roll` as angles. Each axis is conditionally serialized based on a flag bit (`br.ReadBit()`) and compressed into a single byte (`AxisToByte` / `ByteToAxis`) representing a fraction of 360 degrees [`RocketLeagueReplayParser/NetworkStream/Rotator.cs:9-48`]().
- **`Quaternion`**: Represents higher-precision 3D rotations using four components (`X`, `Y`, `Z`, `W`) compressed into 18 bits (`NUM_BITS`) per component [RocketLeagueReplayParser/NetworkStream/Quaternion.cs:10-17](). The largest component index is stored in 2 bits, and the missing component is mathematically reconstructed using $\sqrt{1.0 - X^2 - Y^2 - Z^2}$ [`RocketLeagueReplayParser/NetworkStream/Quaternion.cs:54-75`]().

```mermaid
graph TD
    Rot["Rotator (Pitch, Yaw, Roll)"] -->|Byte Conversion| ByteRep["Byte Axis Representation"]
    Quat["Quaternion (X, Y, Z, W)"] -->|2-bit Component Index| CompSelect["Largest Component Selection"]
    CompSelect -->|18-bit Compression| BitPacking["BitReader / BitWriter"]
    Quat -->|Square Root Reconstruction| MissingComp["Reconstructed Missing Component"]
```
Sources: `RocketLeagueReplayParser/NetworkStream/Rotator.cs:9-78`, `RocketLeagueReplayParser/NetworkStream/Quaternion.cs:10-133`

---

## Composite Physics Structures (`RigidBodyState`, `WeldedInfo`, `ImpulseData`)

Composite physics types aggregate positions, rotations, velocities, and auxiliary impulse metrics for actors experiencing physics simulation (such as the ball or cars).

- **`RigidBodyState`**: Encapsulates physical properties of an actor. Contains a `Sleeping` boolean flag, a `Position` (`FixedPointVector3D` if `netVersion >= 5`, otherwise `Vector3D`) [RocketLeagueReplayParser/NetworkStream/RigidBodyState.cs:25-32](), a `Rotation` (`Quaternion` if `netVersion >= 7`, otherwise fixed `Vector3D`) [RocketLeagueReplayParser/NetworkStream/RigidBodyState.cs:34-41](), and optional `LinearVelocity` and `AngularVelocity` vectors if the actor is active (`!Sleeping`) [RocketLeagueReplayParser/NetworkStream/RigidBodyState.cs:43-47]().
- **`WeldedInfo`**: Tracks attachment or welding data between parent and child actors, holding an `Active` flag, `ActorId`, positional `Offset` (`Vector3D`), `Mass`, and `Rotation` (`Rotator`) [RocketLeagueReplayParser/NetworkStream/WeldedInfo.cs:9-27]().
- **`ImpulseData`**: Records instantaneous physical impulse events via a `CompressedRotation` integer and an `ImpulseSpeed` float [RocketLeagueReplayParser/NetworkStream/ImpulseData.cs:7-18]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    RBS["RigidBodyState"]
    WI["WeldedInfo"]
    ID["ImpulseData"]
    
    RBS -->|contains| Pos["IVector3D Position"]
    RBS -->|contains| Rot["object Rotation (Quaternion or Vector3D)"]
    RBS -->|contains| Vel["Vector3D Linear/Angular Velocity"]
    
    WI -->|contains| Off["Vector3D Offset"]
    WI -->|contains| WRot["Rotator Rotation"]
    
    subsources["Sources"]
    S1["RocketLeagueReplayParser/NetworkStream/RigidBodyState.cs:9-81"]
    S2["RocketLeagueReplayParser/NetworkStream/WeldedInfo.cs:9-38"]
    S3["RocketLeagueReplayParser/NetworkStream/ImpulseData.cs:7-31"]
```
Sources: `RocketLeagueReplayParser/NetworkStream/RigidBodyState.cs:9-81`, `RocketLeagueReplayParser/NetworkStream/WeldedInfo.cs:9-38`, `RocketLeagueReplayParser/NetworkStream/ImpulseData.cs:7-31`

---

## Natural Language to Code Entity Mapping

The following diagram bridges domain-level physics concepts to their concrete C# class implementations within the codebase.

```mermaid
graph LR
    subdomain["Natural Language Concepts"]
    code["Code Entity Space"]
    
    subdomain -->| "3D Position Vector" | V["Vector3D / FixedPointVector3D"]
    subdomain -->| "Euler Orientation" | R["Rotator"]
    subdomain -->| "Compressed Quaternion" | Q["Quaternion"]
    subdomain -->| "Actor Physics State" | RBS["RigidBodyState"]
    subdomain -->| "Attached Actor Joint" | WI["WeldedInfo"]
    subdomain -->| "Impact Force Data" | ID["ImpulseData"]
    
    V --> VFile["RocketLeagueReplayParser/NetworkStream/Vector3D.cs"]
    R --> RFile["RocketLeagueReplayParser/NetworkStream/Rotator.cs"]
    Q --> QFile["RocketLeagueReplayParser/NetworkStream/Quaternion.cs"]
    RBS --> RBSFile["RocketLeagueReplayParser/NetworkStream/RigidBodyState.cs"]
    WI --> WIFile["RocketLeagueReplayParser/NetworkStream/WeldedInfo.cs"]
    ID --> IDFile["RocketLeagueReplayParser/NetworkStream/ImpulseData.cs"]
```
Sources: `RocketLeagueReplayParser/NetworkStream/Vector3D.cs:9-137`, `RocketLeagueReplayParser/NetworkStream/FixedPointVector3D.cs:10-40`, `RocketLeagueReplayParser/NetworkStream/Rotator.cs:9-78`, `RocketLeagueReplayParser/NetworkStream/Quaternion.cs:10-133`, `RocketLeagueReplayParser/NetworkStream/RigidBodyState.cs:9-81`, `RocketLeagueReplayParser/NetworkStream/WeldedInfo.cs:9-38`, `RocketLeagueReplayParser/NetworkStream/ImpulseData.cs:7-31`

---

