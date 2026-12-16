<!-- source: DeepWiki mcp.deepwiki.com · repo jjbott/RocketLeagueReplayParser · extra page Player Identity, Loadouts and Camera · fetched 2026-11-16 -->

# Player Identity, Loadouts and Camera

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RocketLeagueReplayParser.Tests/ActorStatePropertyTests.cs](RocketLeagueReplayParser.Tests/ActorStatePropertyTests.cs)
- [RocketLeagueReplayParser/NetworkStream/CameraSettings.cs](RocketLeagueReplayParser/NetworkStream/CameraSettings.cs)
- [RocketLeagueReplayParser/NetworkStream/ClientLoadout.cs](RocketLeagueReplayParser/NetworkStream/ClientLoadout.cs)
- [RocketLeagueReplayParser/NetworkStream/ClientLoadoutOnline.cs](RocketLeagueReplayParser/NetworkStream/ClientLoadoutOnline.cs)
- [RocketLeagueReplayParser/NetworkStream/ClientLoadouts.cs](RocketLeagueReplayParser/NetworkStream/ClientLoadouts.cs)
- [RocketLeagueReplayParser/NetworkStream/ClientLoadoutsOnline.cs](RocketLeagueReplayParser/NetworkStream/ClientLoadoutsOnline.cs)
- [RocketLeagueReplayParser/NetworkStream/ClubColors.cs](RocketLeagueReplayParser/NetworkStream/ClubColors.cs)
- [RocketLeagueReplayParser/NetworkStream/PartyLeader.cs](RocketLeagueReplayParser/NetworkStream/PartyLeader.cs)
- [RocketLeagueReplayParser/NetworkStream/RepStatTitle.cs](RocketLeagueReplayParser/NetworkStream/RepStatTitle.cs)
- [RocketLeagueReplayParser/NetworkStream/Reservation.cs](RocketLeagueReplayParser/NetworkStream/Reservation.cs)
- [RocketLeagueReplayParser/NetworkStream/Title.cs](RocketLeagueReplayParser/NetworkStream/Title.cs)
- [RocketLeagueReplayParser/NetworkStream/UniqueId.cs](RocketLeagueReplayParser/NetworkStream/UniqueId.cs)

</details>



## Purpose and Scope
This page documents the technical implementation of player identity tracking, platform variants, party leadership, lobby reservations, camera configuration profiles, client cosmetic loadouts (both offline and online product attributes), and descriptive player elements (titles and club colors) within the `RocketLeagueReplayParser.NetworkStream` namespace. These components represent replicated actor property payloads transmitted across the network stream and unpacked during replay frame analysis.

Sources:
- `RocketLeagueReplayParser/NetworkStream/UniqueId.cs` [RocketLeagueReplayParser/NetworkStream/UniqueId.cs:1-203]()
- `RocketLeagueReplayParser/NetworkStream/CameraSettings.cs` [RocketLeagueReplayParser/NetworkStream/CameraSettings.cs:1-89]()
- `RocketLeagueReplayParser/NetworkStream/ClientLoadout.cs` [RocketLeagueReplayParser/NetworkStream/ClientLoadout.cs:1-127]()

---

## Player Identity and Platform Variants

Player identity across cross-play platforms is handled by the base class `UniqueId` and platform-specific subclasses such as `SteamId` and `Ps4Id`. The parser evaluates the platform type byte and parses the underlying byte array according to platform specifications and network protocol version flags (`licenseeVersion`, `netVersion`).

### UniqueId and Subclasses
`UniqueId` defines a `UniqueIdType` enumeration supporting Steam, PS4, PS3, Xbox, Switch, Psynet, and Epic platforms [RocketLeagueReplayParser/NetworkStream/UniqueId.cs:10-12]:

| Platform Enum | Byte Value | ID Length / Format |
| :--- | :--- | :--- |
| `Steam` | `1` | 8 bytes (`Int64` representation) [RocketLeagueReplayParser/NetworkStream/UniqueId.cs:12,40-43]() |
| `PS4` | `2` | 32 or 40 bytes depending on `netVersion >= 1` [RocketLeagueReplayParser/NetworkStream/UniqueId.cs:12,44-54]() |
| `Xbox` | `4` | 8 bytes [RocketLeagueReplayParser/NetworkStream/UniqueId.cs:12,70-73]() |
| `Switch` | `6` | 32 bytes [RocketLeagueReplayParser/NetworkStream/UniqueId.cs:12,74-77]() |
| `Psynet` | `7` | 8 bytes (`netVersion >= 10`) or 32 bytes (`netVersion < 10`) [RocketLeagueReplayParser/NetworkStream/UniqueId.cs:12,78-88]() |
| `Epic` | `11` | 4-byte length prefix followed by variable length payload [RocketLeagueReplayParser/NetworkStream/UniqueId.cs:12,89-99]() |

The `PartyLeader` class inherits from `UniqueId` and customizes serialization when the party leader type is present or unassigned (`UniqueIdType.Unknown`) [RocketLeagueReplayParser/NetworkStream/PartyLeader.cs:10-36]().

### Lobby Reservation (`Reservation`)
The `Reservation` struct manages match slot reservations for joining players. It deserializes a 3-bit unknown value, a `UniqueId`, an optional `PlayerName` string (omitted if `UniqueIdType.Unknown`), and a reservation status byte which shifts bit width based on `engineVersion` and `licenseeVersion` thresholds [RocketLeagueReplayParser/NetworkStream/Reservation.cs:9-47]().

```mermaid
graph TD
    BitReader["BitReader"] -->|ReadByte| UniqueId_Deserialize["UniqueId.Deserialize"]
    UniqueId_Deserialize -->|Branch on Type| PlatformMatch{{"Platform Type"}}
    PlatformMatch -->|Steam| SteamRead["ReadBytes(8) -> SteamId"]
    PlatformMatch -->|PS4| Ps4Read["ReadBytes(32/40) -> Ps4Id"]
    PlatformMatch -->|Epic| EpicRead["ReadLength + ReadBytes(33)"]
    PlatformMatch -->|Other| StandardRead["Read Platform Specific Bytes"]
    
    UniqueId_Deserialize --> ReadPlayerNumber["ReadPlayerNumber (byte)"]
    ReadPlayerNumber --> PartyLeaderCheck["PartyLeader.Deserialize"]
    PartyLeaderCheck --> ReservationParse["Reservation.Deserialize"]
```
*Figure 1: Natural Language to Code Space mapping for Player Identity and Reservation parsing.*

Sources:
- `RocketLeagueReplayParser/NetworkStream/UniqueId.cs` [RocketLeagueReplayParser/NetworkStream/UniqueId.cs:1-203]()
- `RocketLeagueReplayParser/NetworkStream/PartyLeader.cs` [RocketLeagueReplayParser/NetworkStream/PartyLeader.cs:1-37]()
- `RocketLeagueReplayParser/NetworkStream/Reservation.cs` [RocketLeagueReplayParser/NetworkStream/Reservation.cs:1-76]()

---

## Camera Configuration (`CameraSettings`)

Replicated camera properties (`TAGame.PRI_TA:CameraSettings`) capture player-specific camera adjustments. The `CameraSettings` class decodes standard floating-point properties and engine-version-gated fields [RocketLeagueReplayParser/NetworkStream/CameraSettings.cs:9-30]().

### Properties and Version Gates
* **Base Floats**: `FieldOfView`, `Height`, `Pitch`, `Distance`, `Stiffness`, `SwivelSpeed` (always read) [RocketLeagueReplayParser/NetworkStream/CameraSettings.cs:35-40]().
* **Transition Speed**: Read if `engineVersion >= 868 && licenseeVersion >= 20` [RocketLeagueReplayParser/NetworkStream/CameraSettings.cs:42-45]().
* **Extended Settings**: `AccelerationRate`, `DecelerationRate`, `FreeLookSpeed`, `UnconstrainRotation` (bool), and `FreeLookSmoothing` (bool) are read when `HasExtendedSettings` evaluates true (`engineVersion >= 868 && licenseeVersion >= 34`) [RocketLeagueReplayParser/NetworkStream/CameraSettings.cs:26-29,47-54]().

Unit tests validate these properties against plausible range boundaries (e.g., FOV between 60 and 110, Stiffness between 0 and 1) [RocketLeagueReplayParser.Tests/ActorStatePropertyTests.cs:17-45]().

Sources:
- `RocketLeagueReplayParser/NetworkStream/CameraSettings.cs` [RocketLeagueReplayParser/NetworkStream/CameraSettings.cs:1-89]()
- `RocketLeagueReplayParser.Tests/ActorStatePropertyTests.cs` [RocketLeagueReplayParser.Tests/ActorStatePropertyTests.cs:1-72]()

---

## Customization and Loadouts

Loadout information describes the cosmetic items equipped on a vehicle. The parser maintains distinctions between offline client loadouts (`ClientLoadout` / `ClientLoadouts`) and server-transmitted online loadouts containing product attribute lists (`ClientLoadoutOnline` / `ClientLoadoutsOnline`) [RocketLeagueReplayParser/NetworkStream/ClientLoadout.cs:9](), [RocketLeagueReplayParser/NetworkStream/ClientLoadouts.cs:9](), [RocketLeagueReplayParser/NetworkStream/ClientLoadoutOnline.cs:9](), [RocketLeagueReplayParser/NetworkStream/ClientLoadoutsOnline.cs:9]().

### `ClientLoadout` Version Evolution
The loadout deserializer reads a version byte (`Version`) which controls the presence of product ID fields [RocketLeagueReplayParser/NetworkStream/ClientLoadout.cs:11,37-41]():
* **Base IDs**: `BodyProductId`, `SkinProductId`, `WheelProductId`, `BoostProductId`, `AntennaProductId`, `HatProductId`, `Unknown2` [RocketLeagueReplayParser/NetworkStream/ClientLoadout.cs:15-22,42-48]().
* **Version > 10**: Reads `Unknown3` [RocketLeagueReplayParser/NetworkStream/ClientLoadout.cs:50-53]().
* **Version >= 16**: Reads `EngineAudioProductId`, `TrailProductId`, `GoalExplosionProductId` [RocketLeagueReplayParser/NetworkStream/ClientLoadout.cs:55-60]().
* **Version >= 17**: Reads `BannerProductId` [RocketLeagueReplayParser/NetworkStream/ClientLoadout.cs:62-65]().
* **Version >= 19**: Reads `Unknown4` [RocketLeagueReplayParser/NetworkStream/ClientLoadout.cs:67-70]().
* **Version >= 22**: Reads `Unknown5`, `Unknown6`, `Unknown7` [RocketLeagueReplayParser/NetworkStream/ClientLoadout.cs:72-77]().

`ClientLoadouts` wraps two instances of `ClientLoadout` corresponding to team assignments (Loadout1 and Loadout2) [RocketLeagueReplayParser/NetworkStream/ClientLoadouts.cs:9-20](). Similarly, `ClientLoadoutsOnline` wraps two `ClientLoadoutOnline` objects accompanied by two terminating bits (`Unknown1` and `Unknown2`) [RocketLeagueReplayParser/NetworkStream/ClientLoadoutsOnline.cs:9-30]().

```mermaid
graph TD
    ActorStateProp["ActorState Property Payload"] -->|Match PropertyName| LoadoutBranch{{"Property Type"}}
    LoadoutBranch -->|ClientLoadouts| ClientLoadouts_Deser["ClientLoadouts.Deserialize"]
    ClientLoadouts_Deser --> Loadout1["ClientLoadout.Deserialize (Team 1)"]
    ClientLoadouts_Deser --> Loadout2["ClientLoadout.Deserialize (Team 2)"]
    
    Loadout1 --> CheckVersion{{"Version Byte"}}
    CheckVersion -->|V >= 16| ReadAudioTrailExplosion["Read EngineAudio, Trail, GoalExplosion IDs"]
    CheckVersion -->|V >= 17| ReadBanner["Read BannerProductId"]
    CheckVersion -->|V >= 22| ReadExtended["Read Unknown5, 6, 7"]

    LoadoutBranch -->|ClientLoadoutsOnline| CloDeser["ClientLoadoutsOnline.Deserialize"]
    CloDeser --> Clo1["ClientLoadoutOnline (List of Lists)"]
    Clo1 --> ProdAttr["ProductAttribute.Deserialize"]
```
*Figure 2: Natural Language to Code Space mapping for Loadouts and Product Attribute decoding.*

Sources:
- `RocketLeagueReplayParser/NetworkStream/ClientLoadout.cs` [RocketLeagueReplayParser/NetworkStream/ClientLoadout.cs:1-127]()
- `RocketLeagueReplayParser/NetworkStream/ClientLoadouts.cs` [RocketLeagueReplayParser/NetworkStream/ClientLoadouts.cs:1-28]()
- `RocketLeagueReplayParser/NetworkStream/ClientLoadoutOnline.cs` [RocketLeagueReplayParser/NetworkStream/ClientLoadoutOnline.cs:1-47]()
- `RocketLeagueReplayParser/NetworkStream/ClientLoadoutsOnline.cs` [RocketLeagueReplayParser/NetworkStream/ClientLoadoutsOnline.cs:1-41]()

---

## Cosmetics, Titles, and Club Information

Additional replicated structures define display titles, statistic titles, and club color pairings.

### `Title` and `RepStatTitle`
* **`Title`**: Parses an alignment of indicator bits and 32-bit integer fields representing player titles earned or equipped in competitive modes [RocketLeagueReplayParser/NetworkStream/Title.cs:9-34]().
* **`RepStatTitle`**: Combines a boolean flag, a `Name` string, an `ObjectTarget` reference, and a 32-bit metric value (`Value`) [RocketLeagueReplayParser/NetworkStream/RepStatTitle.cs:7-23]().

### `ClubColors`
The `ClubColors` class parses club-associated primary and secondary paint settings when club matches are active:
```csharp
cc.Unknown1 = br.ReadBit();
cc.Unknown2 = br.ReadByte();
cc.Unknown3 = br.ReadBit();
cc.Unknown4 = br.ReadByte();
```
[RocketLeagueReplayParser/NetworkStream/ClubColors.cs:16-24]()

Sources:
- `RocketLeagueReplayParser/NetworkStream/Title.cs` [RocketLeagueReplayParser/NetworkStream/Title.cs:1-48]()
- `RocketLeagueReplayParser/NetworkStream/RepStatTitle.cs` [RocketLeagueReplayParser/NetworkStream/RepStatTitle.cs:1-33]()
- `RocketLeagueReplayParser/NetworkStream/ClubColors.cs` [RocketLeagueReplayParser/NetworkStream/ClubColors.cs:1-34]()

---

