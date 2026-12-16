<!-- source: DeepWiki mcp.deepwiki.com · repo jynew/jynew · page 6 World and Maps · fetched 2026-11-12 -->

# World and Maps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jyx2/Assets/3DScene/Model/Common/Ground/Ground/GroundLayer/Layer_BigMap_2.terrainlayer
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/GroundLayer/Layer_Bigmap_3.terrainlayer
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/GroundLayer/Layer_Bigmap_6.terrainlayer
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/Textures/Tex_Ground_09.png
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/Textures/vegetation_01_Diffuse.jpg
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/Textures/vegetation_01_Diffuse.jpg.meta
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/Textures/vegetation_01_Displacement.jpg
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/Textures/vegetation_01_Displacement.jpg.meta
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/Textures/vegetation_01_Normal.jpg
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/Textures/vegetation_01_Normal.jpg.meta
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/Textures/vegetation_07_Diffuse.jpg
- jyx2/Assets/3DScene/Model/Common/Plant/Grass/Materials/GrassGround_04.mat
- jyx2/Assets/3DScene/Model/Common/Plant/Grass/Materials/GrassGround_04.mat.meta
- jyx2/Assets/3DScene/Model/Common/Plant/Grass/Textures/GrassGround_04.png
- jyx2/Assets/3DScene/Model/Common/Plant/Grass/Textures/GrassGround_04.png.meta
- jyx2/Assets/3DScene/Model/Common/Plant/Tree/Materials/Tree_10.mat
- jyx2/Assets/3DScene/Model/Common/Plant/Tree/Materials/Tree_10.mat.meta
- jyx2/Assets/3DScene/Model/Common/Plant/Tree/Textures/Tree_10.png
- jyx2/Assets/3DScene/Model/Common/Plant/Tree/Textures/Tree_10.png.meta
- [jyx2/Assets/Easy Save 3/Types/ES3UserType_WorldMapSaveData.cs](jyx2/Assets/Easy Save 3/Types/ES3UserType_WorldMapSaveData.cs)
- jyx2/Assets/Mods/SAMPLE/Prefabs/Player.prefab
- jyx2/Assets/Prefabs/Player.prefab
- jyx2/Assets/Scripts/GameSave/WorldMapSaveData.cs
- jyx2/Assets/Terrain/Terrain_0_0-20210221-192230.asset

</details>



The World and Maps system in Jyx2 manages the game's environments, player navigation, terrain rendering, and world state persistence. This system handles both the main overworld map (referred to as "Big Map") and sub-maps for specific locations, along with the mechanisms for transitioning between them.

For information about the player character implementation, see [Player Character](#6.1).

## World Structure Overview

The Jyx2 world consists of two main components:

1. **Big Map** - The main overworld that players traverse between locations
2. **Sub-Maps** - Specific locations such as towns, dungeons, and interiors

This dual-map system allows for detailed environments in local areas while maintaining a larger explorable world.

### World Map Structure Diagram

```mermaid
graph TD
    BigMap["Main World (Big Map)"] --> TerrainSystem["TerrainData Asset"]
    TerrainSystem --> TerrainLayers["Terrain Layers"]
    TerrainLayers --> Layer1["Layer_BigMap_2.terrainlayer"]
    TerrainLayers --> Layer2["Layer_Bigmap_3.terrainlayer"]
    TerrainLayers --> Layer3["Layer_Bigmap_6.terrainlayer"]
    
    TerrainLayers --> TextureMaps["Texture Maps"]
    TextureMaps --> DiffuseMaps["Diffuse Maps"]
    TextureMaps --> NormalMaps["Normal Maps"]
    TextureMaps --> DisplacementMaps["Displacement Maps"]
    
    BigMap --> SubMaps["Sub Maps"]
    SubMaps --> SubMapData["SubMapSaveData Class"]
    SubMapData --> MapId["MapId (int)"]
    SubMapData --> CurrentPos["CurrentPos (Vector3)"]
    SubMapData --> CurrentOri["CurrentOri (Quaternion)"]
```

Sources:
- `Assets/Terrain/Terrain_0_0-20210221-192230.asset`
- `Assets/3DScene/Model/Common/Ground/Ground/GroundLayer/Layer_BigMap_2.terrainlayer`
- `Assets/3DScene/Model/Common/Ground/Ground/GroundLayer/Layer_Bigmap_3.terrainlayer`
- `Assets/3DScene/Model/Common/Ground/Ground/GroundLayer/Layer_Bigmap_6.terrainlayer`
- `Assets/Scripts/GameSave/WorldMapSaveData.cs`

## Terrain System

The Big Map uses Unity's terrain system with a complex TerrainData asset that defines the shape and appearance of the landscape. This includes:

### Terrain Layers

The world map uses multiple terrain layers to represent different surface types:

| Layer | File | Purpose |
|-------|------|---------|
| Layer_BigMap_2 | `Layer_BigMap_2.terrainlayer` | Primary terrain surfaces with normal and mask maps |
| Layer_Bigmap_3 | `Layer_Bigmap_3.terrainlayer` | Secondary terrain type with custom tiling and normal maps |
| Layer_Bigmap_6 | `Layer_Bigmap_6.terrainlayer` | Special terrain features with smaller tiling (5x5) |

Each terrain layer includes:
- Diffuse texture for base coloring
- Normal map for surface detail
- Optional mask map for metallic/smoothness/displacement properties
- Custom tiling and offset settings

### Vegetation System

The terrain also supports vegetation elements:
- Grass textures (e.g., `GrassGround_04.png`)
- Tree prefabs with custom materials (e.g., `Tree_10.mat`)

These vegetation elements are placed procedurally or manually across the terrain to create a realistic environment.

Sources:
- `Assets/3DScene/Model/Common/Plant/Grass/Textures/GrassGround_04.png`
- `Assets/3DScene/Model/Common/Plant/Tree/Materials/Tree_10.mat`
- `Assets/3DScene/Model/Common/Ground/Ground/Textures/vegetation_01_Displacement.jpg`

## Navigation System

The player traverses the world using Unity's NavMesh system, which provides pathfinding functionality around obstacles.

### Player Navigation Components

```mermaid
graph TD
    PlayerPrefab["Player Prefab"] --> Components["Core Components"]
    Components --> NavMeshAgent["NavMeshAgent"]
    Components --> CapsuleCollider["CapsuleCollider"]
    Components --> Rigidbody["Rigidbody"]
    
    PlayerPrefab --> Scripts["MonoBehaviour Scripts"]
    Scripts --> PlayerController["PlayerController Script"]
    Scripts --> NavPointerController["NavPointerController Script"]
    Scripts --> MovementController["MovementController Script"]
    
    NavMeshAgent --> NavParams["NavMesh Parameters"]
    NavParams --> Speed["Speed: 7.5"]
    NavParams --> Accel["Acceleration: 500"]
    NavParams --> AngSpeed["Angular Speed: 500"]
    NavParams --> StopDist["Stopping Distance: 0.5"]
    
    MovementController --> MovementState["Movement States"]
    MovementState --> IsRunning["IsRunning Boolean"]
    MovementState --> IsOnBoat["IsOnBoat Boolean"]
    
    MovementController --> Animations["Animation References"]
    Animations --> IdleAnim["_Idle Animation"]
    Animations --> MoveAnim["_Move Animation"]
```

Sources:
- `Assets/Prefabs/Player.prefab`
- `Assets/Mods/SAMPLE/Prefabs/Player.prefab`

### NavMeshAgent Configuration

The NavMeshAgent component is configured with specific parameters to control player movement:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Speed | 7.5 | Base movement speed |
| Acceleration | 500 | Rate of acceleration to maximum speed |
| Angular Speed | 500 | Rotation speed |
| Stopping Distance | 0.5 | Distance from target at which player stops |
| Auto Traversal | True | Automatically traverse OffMeshLinks |
| Auto Braking | False | Whether to decelerate when approaching destination |
| Auto Repath | True | Automatically recalculate path if blocked |
| Height | 2 | Height of the navigation agent |
| Base Offset | 0 | Vertical offset from ground |
| Walkable Mask | 7 | Bitmask defining walkable areas |
| Obstacle Avoidance | 4 | High-quality obstacle avoidance |

### Land and Water Navigation

The game supports both land-based movement and water navigation via boats. When the player boards a boat:

1. The `IsOnBoat` flag in `PlayerController` is set to true
2. The `OnBoat` value in `WorldMapSaveData` is set to 1
3. Player movement parameters may be adjusted for water navigation
4. The boat's position and rotation are tracked separately 

This dual navigation system allows players to explore both land and water areas seamlessly.

Sources:
- `Assets/Prefabs/Player.prefab:94-106`
- `Assets/Scripts/GameSave/WorldMapSaveData.cs:12-17`

## World Data Persistence

The game persists world state information to allow saving and loading game progress. This is managed through two primary data classes.

### WorldMapSaveData

The `WorldMapSaveData` class stores data related to the player's position and state in the Big Map:

```mermaid
graph TD
    WorldSave["World Save System"] --> WorldMapData["WorldMapSaveData Class"]
    WorldMapData --> PlayerPosition["WorldPosition (Vector3)"]
    WorldMapData --> PlayerRotation["WorldRotation (Quaternion)"]
    WorldMapData --> BoatPosition["BoatWorldPos (Vector3)"]
    WorldMapData --> BoatRotation["BoatRotate (Quaternion)"]
    WorldMapData --> OnBoatFlag["OnBoat (int)"]
    WorldMapData --> AreaMaskValue["areaMask (int)"]
    
    WorldSave --> Serialization["ES3 Serialization"]
    Serialization --> WorldDataType["ES3UserType_WorldMapSaveData"]
    WorldDataType --> WriteObj["WriteObject Method"]
    WorldDataType --> ReadObj["ReadObject Method"]
```

Sources:
- `Assets/Scripts/GameSave/WorldMapSaveData.cs:9-18`
- `Assets/Easy Save 3/Types/ES3UserType_WorldMapSaveData.cs:15-24`

The `WorldMapSaveData` class contains the following properties:

| Property | Type | Description |
|----------|------|-------------|
| WorldPosition | Vector3 | Player's position on the world map |
| WorldRotation | Quaternion | Player's rotation on the world map |
| BoatWorldPos | Vector3 | Boat's position in the world |
| BoatRotate | Quaternion | Boat's rotation |
| OnBoat | int | Flag indicating if player is on boat (1=true, 0=false) |
| areaMask | int | Bitmask for area traversal permissions |

### SubMapSaveData

The `SubMapSaveData` class stores information about the player's position within specific sub-maps:

```mermaid
graph TD
    SubMapSystem["Sub-Map System"] --> SubMapData["SubMapSaveData Class"]
    SubMapData --> MapID["MapId (int)"]
    SubMapData --> PlayerPosition["CurrentPos (Vector3)"]
    SubMapData --> PlayerOrientation["CurrentOri (Quaternion)"]
    
    SubMapSystem --> Transitions["Map Transitions"]
    Transitions --> EnterSubMap["Enter Sub-Map"]
    Transitions --> ExitToWorldMap["Exit to World Map"]
    
    SubMapSystem --> Persistence["Sub-Map Persistence"]
    Persistence --> SaveState["Save Sub-Map State"]
    Persistence --> LoadState["Load Sub-Map State"]
```

Sources:
- `Assets/Scripts/GameSave/WorldMapSaveData.cs:22-35`

The `SubMapSaveData` class contains:

| Property | Type | Description |
|----------|------|-------------|
| MapId | int | Unique identifier for the sub-map |
| CurrentPos | Vector3 | Player's position within the sub-map |
| CurrentOri | Quaternion | Player's orientation within the sub-map |

### Serialization System

World data is serialized and deserialized using the Easy Save 3 system through a custom type handler: `ES3UserType_WorldMapSaveData`. This handler implements:

- `WriteObject` method to serialize the `WorldMapSaveData` properties
- `ReadObject` method to deserialize and reconstruct the `WorldMapSaveData` instance

Sources:
- `Assets/Easy Save 3/Types/ES3UserType_WorldMapSaveData.cs:15-65`

## Map Transition System

The game handles transitions between the Big Map and sub-maps through a system that:

1. Saves the player's current position and orientation in the source map
2. Loads the destination map
3. Places the player at the appropriate position in the destination map

When transitioning from the Big Map to a sub-map:
- The player's Big Map position is saved in `WorldMapSaveData`
- The sub-map is loaded based on its unique ID
- The player is positioned at the designated entry point

When returning to the Big Map:
- The sub-map position is saved in `SubMapSaveData`
- The Big Map is loaded
- The player is positioned at their previous Big Map location

This transition system creates a seamless experience while maintaining distinct environments for different game areas.

## Area Navigation Restrictions

The world map implements area navigation restrictions using the `areaMask` property in `WorldMapSaveData`. This integer value functions as a bitmask that determines which areas of the map the player can access.

As the player progresses through the game, the `areaMask` value may be updated to unlock new areas or restrict access to others, providing a controlled progression through the game world.

Sources:
- `Assets/Scripts/GameSave/WorldMapSaveData.cs:17`

---

