<!-- source: DeepWiki mcp.deepwiki.com · repo lgsvl/simulator · page 3 Map System · fetched 2026-11-19 -->

# Map System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Assets/Scripts/Editor/ApolloMapImporter.cs](Assets/Scripts/Editor/ApolloMapImporter.cs)
- [Assets/Scripts/Editor/ApolloMapTool.cs](Assets/Scripts/Editor/ApolloMapTool.cs)
- [Assets/Scripts/Editor/Lanelet2MapExporter.cs](Assets/Scripts/Editor/Lanelet2MapExporter.cs)
- [Assets/Scripts/Editor/Lanelet2MapImporter.cs](Assets/Scripts/Editor/Lanelet2MapImporter.cs)
- [Assets/Scripts/Editor/Map/MapAnnotations.cs](Assets/Scripts/Editor/Map/MapAnnotations.cs)
- [Assets/Scripts/Editor/Map/MapExport.cs](Assets/Scripts/Editor/Map/MapExport.cs)
- [Assets/Scripts/Editor/Map/MapImport.cs](Assets/Scripts/Editor/Map/MapImport.cs)
- [Assets/Scripts/Editor/OpenDriveMapExporter.cs](Assets/Scripts/Editor/OpenDriveMapExporter.cs)
- [Assets/Scripts/Editor/OpenDriveMapImporter.cs](Assets/Scripts/Editor/OpenDriveMapImporter.cs)
- [Assets/Scripts/Map/MapClearArea.cs](Assets/Scripts/Map/MapClearArea.cs)
- [Assets/Scripts/Map/MapCrossWalk.cs](Assets/Scripts/Map/MapCrossWalk.cs)
- [Assets/Scripts/Map/MapData.cs](Assets/Scripts/Map/MapData.cs)
- [Assets/Scripts/Map/MapDataPoints.cs](Assets/Scripts/Map/MapDataPoints.cs)
- [Assets/Scripts/Map/MapJunction.cs](Assets/Scripts/Map/MapJunction.cs)
- [Assets/Scripts/Map/MapLane.cs](Assets/Scripts/Map/MapLane.cs)
- [Assets/Scripts/Map/MapLaneSection.cs](Assets/Scripts/Map/MapLaneSection.cs)
- [Assets/Scripts/Map/MapLine.cs](Assets/Scripts/Map/MapLine.cs)
- [Assets/Scripts/Map/MapManagerData.cs](Assets/Scripts/Map/MapManagerData.cs)
- [Assets/Scripts/Map/MapOrigin.Conversion.cs](Assets/Scripts/Map/MapOrigin.Conversion.cs)
- [Assets/Scripts/Map/MapParkingSpace.cs](Assets/Scripts/Map/MapParkingSpace.cs)
- [Assets/Scripts/Map/MapPole.cs](Assets/Scripts/Map/MapPole.cs)
- [Assets/Scripts/Map/MapSign.cs](Assets/Scripts/Map/MapSign.cs)
- [Assets/Scripts/Map/MapSignal.cs](Assets/Scripts/Map/MapSignal.cs)
- [Assets/Scripts/Map/MapSpeedBump.cs](Assets/Scripts/Map/MapSpeedBump.cs)
- [Assets/Scripts/Map/MapTargetWaypoint.cs](Assets/Scripts/Map/MapTargetWaypoint.cs)
- [Assets/Scripts/Map/MapWaypoint.cs](Assets/Scripts/Map/MapWaypoint.cs)
- [Assets/Tests/Map.meta](Assets/Tests/Map.meta)
- [Assets/Tests/Map/TestMapImportExport.cs](Assets/Tests/Map/TestMapImportExport.cs)

</details>



The Map System in SVL Simulator provides a comprehensive framework for representing, creating, editing, importing, and exporting high-definition (HD) maps that define the simulation environment. This system manages all aspects of the virtual environment structure including roads, intersections, traffic signals, signs, lane markings, and other map elements critical for autonomous vehicle simulation.

For information about working with specific import/export formats, see [Map Import and Export Tools](#3.2).

## Map System Architecture

The Map System consists of several key components working together to create a comprehensive representation of the simulation environment:

```mermaid
graph TD
    subgraph "Map System Core"
        MapHolder["MapHolder"]
        MapOrigin["MapOrigin"]
        MapManagerData["MapManagerData"]
    end

    subgraph "Map Elements"
        Lanes["Traffic Lanes"]
        Lines["Line Boundaries"]
        Intersections["Intersections"]
        Signals["Traffic Signals"]
        Signs["Traffic Signs"]
        Pedestrian["Pedestrian Lanes"]
        Others["Other Elements"]
    end

    subgraph "Tools"
        ImportTools["Import Tools"]
        ExportTools["Export Tools"]
        AnnotationTools["Annotation Tools"]
    end

    MapHolder --> Lanes
    MapHolder --> Lines
    MapHolder --> Intersections
    MapHolder --> Signals
    MapHolder --> Signs
    MapHolder --> Pedestrian
    MapHolder --> Others
    
    MapOrigin --> MapHolder
    MapManagerData --> MapHolder
    
    ImportTools --> MapHolder
    AnnotationTools --> MapHolder
    MapHolder --> ExportTools
    
    Lanes --> Lines
    Intersections --> Signals
    Intersections --> Signs
```

Sources: 
- [Assets/Scripts/Map/MapManagerData.cs:16-103]()
- [Assets/Scripts/Editor/Map/MapAnnotations.cs:21-100]()
- [Assets/Scripts/Editor/Map/MapImport.cs:14-101]()

### Key Components

1. **MapHolder**: Acts as the container for all map elements in a scene, organizing them within designated transforms for traffic lanes and intersections.

2. **MapOrigin**: Manages the coordinate system, providing conversion between real-world geographic coordinates (latitude/longitude) and Unity world coordinates.

3. **MapManagerData**: Provides access to the various map elements and handles the relationships between them.

4. **Map Elements**: The building blocks that compose the map (lanes, lines, signals, etc.).

5. **Import/Export Tools**: Utilities for converting between external map formats and the internal map representation.

6. **Annotation Tools**: Editor interfaces for creating and modifying map elements in the Unity Editor.

Sources:
- [Assets/Scripts/Map/MapOrigin.Conversion.cs:24-352]()
- [Assets/Scripts/Editor/Map/MapImport.cs:14-120]()
- [Assets/Scripts/Editor/Map/MapExport.cs:14-50]()

## Map Data Structure

### Map Elements Hierarchy

The Map System uses a class hierarchy to represent different types of map elements:

```mermaid
classDiagram
    MapData <|-- MapDataPoints
    MapData <|-- MapIntersection
    MapData <|-- MapSignal
    MapData <|-- MapSign
    MapData <|-- MapPole
    MapDataPoints <|-- MapLane
    MapDataPoints <|-- MapLine
    MapDataPoints <|-- MapCrossWalk
    MapDataPoints <|-- MapClearArea
    MapDataPoints <|-- MapJunction
    MapDataPoints <|-- MapSpeedBump
    MapDataPoints <|-- MapParkingSpace
    MapLane <|-- MapTrafficLane
    MapLane <|-- MapPedestrianLane
    
    class MapData {
      +Draw()
      +LockSelected()
    }
    
    class MapDataPoints {
      +List~Vector3~ mapLocalPositions
      +List~Vector3~ mapWorldPositions
      +RefreshWorldPositions()
    }
    
    class MapLane {
      +string id
      +bool Spawnable
    }
    
    class MapTrafficLane {
      +MapLine leftLineBoundry
      +MapLine rightLineBoundry
      +MapLine stopLine
      +LaneTurnType laneTurnType
      +float speedLimit
    }
    
    class MapIntersection {
      +List~MapSignal~ facingGroup
      +List~MapSignal~ oppFacingGroup
      +SetIntersectionData()
    }
    
    class MapSignal {
      +string id
      +MapLine stopLine
      +List~SignalData~ signalData
      +SignalType signalType
    }
    
    class MapLine {
      +LineType lineType
      +bool isStopSign
      +MapSign stopSign
    }
```

Sources:
- [Assets/Scripts/Map/MapData.cs:13-200]()
- [Assets/Scripts/Map/MapDataPoints.cs:13-36]()
- [Assets/Scripts/Map/MapLane.cs:13-76]()
- [Assets/Scripts/Map/MapLine.cs:13-74]()
- [Assets/Scripts/Map/MapSignal.cs:19-344]()
- [Assets/Scripts/Map/MapSign.cs:13-116]()

### Key Map Element Types

#### MapData

The base class for all map elements, providing common functionality such as drawing gizmos in the editor.

#### MapDataPoints

Extends `MapData` to include position information, providing both local and world coordinates for map elements.

#### MapLane

Base class for lanes in the map (both traffic and pedestrian).

#### MapTrafficLane

Represents vehicle lanes with properties for lane boundaries, stoplines, turn type, and speed limit.

#### MapLine

Represents line markings in the map, including lane boundaries and stop lines.

#### MapSignal

Represents traffic signals with properties for signal type, state, and associated stop lines.

#### MapSign

Represents road signs like stop and yield signs.

#### MapIntersection

Contains traffic signals, signs, and other elements that make up a road intersection.

Sources:
- [Assets/Scripts/Map/MapSignal.cs:19-344]()
- [Assets/Scripts/Map/MapLine.cs:13-74]()
- [Assets/Scripts/Map/MapSign.cs:13-116]()

### Coordinate System

The Map System uses a geographic coordinate system for map elements, converting between real-world GPS coordinates and Unity world coordinates:

```mermaid
flowchart LR
    subgraph "Coordinate Conversions"
        GPS["GPS Coordinates
        (Latitude, Longitude)"]
        UTM["UTM Coordinates
        (Northing, Easting)"]
        Unity["Unity World Coordinates
        (Vector3)"]
    end
    
    GPS <-->|"MapOrigin.LatLongToNorthingEasting()
    MapOrigin.NorthingEastingToLatLong()"| UTM
    UTM <-->|"MapOrigin.NorthingEastingToPosition()
    MapOrigin.PositionToNorthingEasting()"| Unity
```

Sources:
- [Assets/Scripts/Map/MapOrigin.Conversion.cs:24-352]()

## Map Element Relationships

The key relationships in the Map System connect the different elements to form a cohesive representation of the environment:

```mermaid
graph TD
    subgraph "Lane Network"
        TL1["MapTrafficLane"]
        TL2["MapTrafficLane"]
        TL3["MapTrafficLane"]
        LL1["Left Line (MapLine)"]
        RL1["Right Line (MapLine)"]
        SL1["Stop Line (MapLine)"]
    end
    
    subgraph "Intersection"
        MI["MapIntersection"]
        TS1["Traffic Signal (MapSignal)"]
        TS2["Traffic Signal (MapSignal)"]
        SS["Stop Sign (MapSign)"]
        SL2["Stop Line (MapLine)"]
    end
    
    TL1 -->|"nextConnectedLanes"| TL2
    TL2 -->|"previousConnectedLanes"| TL1
    TL1 -->|"leftLineBoundry"| LL1
    TL1 -->|"rightLineBoundry"| RL1
    TL1 -->|"stopLine"| SL1
    
    MI -->|"contains"| TS1
    MI -->|"contains"| TS2
    MI -->|"contains"| SS
    TS1 -->|"stopLine"| SL2
    SS -->|"stopLine"| SL2
    
    TL1 -.->|"intersectionLane"| MI
    TL3 -.->|"intersectionLane"| MI
```

Sources:
- [Assets/Scripts/Map/MapManagerData.cs:104-193]()
- [Assets/Scripts/Map/MapLaneSection.cs:13-140]()

### Traffic Lanes and Boundaries

Traffic lanes represent the paths vehicles can follow in the environment. Each lane has:
- Left and right boundary lines determining its borders
- Connections to predecessor and successor lanes
- Relationships with adjacent lanes (left and right)
- Optional stop lines where vehicles should stop

Traffic lanes also contain information about:
- Lane turn type (left turn, right turn, no turn, etc.)
- Speed limit
- Whether the lane is within an intersection
- Whether vehicles can spawn in this lane

Sources:
- [Assets/Scripts/Map/MapLaneSection.cs:13-195]()
- [Assets/Scripts/Map/MapManagerData.cs:104-134]()

### Intersections and Traffic Controls

Intersections group related elements such as:
- Traffic lanes passing through the intersection
- Traffic signals controlling the flow of traffic
- Stop signs and yield signs
- Stop lines indicating where vehicles should stop

Traffic signals and signs are connected to stop lines, which are then associated with the lanes they control.

Sources:
- [Assets/Scripts/Map/MapSignal.cs:19-150]()
- [Assets/Scripts/Map/MapSign.cs:13-110]()
- [Assets/Scripts/Map/MapManagerData.cs:193-257]()

## Map File Format Support

The Map System supports importing from and exporting to several industry-standard HD map formats:

| Format | Import | Export | File Extension | Description |
|--------|--------|--------|---------------|-------------|
| Apollo HD Map | ✓ | ✓ | .bin | Used by the Apollo autonomous driving platform |
| OpenDRIVE | ✓ | ✓ | .xodr | Industry standard for road network representation |
| Lanelet2 | ✓ | ✓ | .osm | Map format focused on traffic rules and regulations |
| Autoware Vector Map | ✗ | ✓ | n/a | Used by the Autoware autonomous driving stack |

The import/export flow is illustrated below:

```mermaid
flowchart TD
    subgraph "External Map Formats"
        OpenDRIVE["OpenDRIVE (.xodr)"]
        Apollo["Apollo HD Map (.bin)"]
        Lanelet2["Lanelet2 (.osm)"]
        Autoware["Autoware Vector Map"]
    end
    
    subgraph "Import Classes"
        OpenDriveImporter["OpenDriveMapImporter"]
        ApolloImporter["ApolloMapImporter"]
        Lanelet2Importer["Lanelet2MapImporter"]
    end
    
    subgraph "SVL Map Structure"
        MapHolder["MapHolder"]
        TrafficLanes["TrafficLanes"]
        Intersections["Intersections"]
        MapLineObjects["Map Line Objects"]
    end
    
    subgraph "Export Classes"
        OpenDriveExporter["OpenDriveMapExporter"]
        ApolloExporter["ApolloMapTool"]
        Lanelet2Exporter["Lanelet2MapExporter"]
        AutowareExporter["AutowareMapTool"]
    end
    
    OpenDRIVE --> OpenDriveImporter
    Apollo --> ApolloImporter
    Lanelet2 --> Lanelet2Importer
    
    OpenDriveImporter --> MapHolder
    ApolloImporter --> MapHolder
    Lanelet2Importer --> MapHolder
    
    MapHolder --> TrafficLanes
    MapHolder --> Intersections
    TrafficLanes --> MapLineObjects
    Intersections --> MapLineObjects
    
    MapHolder --> OpenDriveExporter
    MapHolder --> ApolloExporter
    MapHolder --> Lanelet2Exporter
    MapHolder --> AutowareExporter
    
    OpenDriveExporter --> OpenDRIVE
    ApolloExporter --> Apollo
    Lanelet2Exporter --> Lanelet2
    AutowareExporter --> Autoware
```

Sources:
- [Assets/Scripts/Editor/OpenDriveMapImporter.cs:27-101]()
- [Assets/Scripts/Editor/OpenDriveMapExporter.cs:80-120]()
- [Assets/Scripts/Editor/Lanelet2MapImporter.cs:21-66]()
- [Assets/Scripts/Editor/Lanelet2MapExporter.cs:40-80]()
- [Assets/Scripts/Editor/ApolloMapImporter.cs:24-100]()
- [Assets/Scripts/Editor/ApolloMapTool.cs:435-500]()
- [Assets/Tests/Map/TestMapImportExport.cs:20-93]()

### Import Process

When importing a map from an external format, the general flow is:

1. Parse the external format file into an intermediate representation
2. Create map elements (lanes, lines, signals, etc.) based on the parsed data
3. Establish relationships between map elements
4. Organize elements within the MapHolder structure

Each importer has specific logic to handle the unique characteristics of its source format.

Sources:
- [Assets/Scripts/Editor/Map/MapImport.cs:50-120]()
- [Assets/Scripts/Editor/OpenDriveMapImporter.cs:134-191]()
- [Assets/Scripts/Editor/ApolloMapImporter.cs:78-113]()
- [Assets/Scripts/Editor/Lanelet2MapImporter.cs:196-269]()

### Export Process

When exporting a map to an external format, the general flow is:

1. Collect all map elements from the scene
2. Convert the internal representation to the target format
3. Write the converted data to a file

Each exporter implements specific logic to generate the appropriate output format.

Sources:
- [Assets/Scripts/Editor/Map/MapExport.cs:40-70]()
- [Assets/Scripts/Editor/OpenDriveMapExporter.cs:106-186]()
- [Assets/Scripts/Editor/Lanelet2MapExporter.cs:55-80]()
- [Assets/Scripts/Editor/ApolloMapTool.cs:519-570]()

## Map Creation and Editing

Maps can be created and edited using the Map Annotation tools provided in the Unity Editor:

```mermaid
flowchart TD
    Start["Open Map Annotation Window
    (Simulator > Annotate HD Map)"]
    
    subgraph "Create Elements"
        CreateLane["Create Lane"]
        CreateStopLine["Create StopLine"]
        CreateBoundary["Create Boundary Line"]
        CreateSignal["Create Signal"]
        CreateSign["Create Sign"]
        CreateIntersection["Create Intersection"]
    end
    
    subgraph "Element Properties"
        LaneProps["Lane Properties:
        - Turn Type
        - Speed Limit
        - Boundary Types"]
        
        LineProps["Line Properties:
        - Line Type
        - Direction"]
        
        SignalProps["Signal Properties:
        - Signal Type
        - Orientation
        - Linked StopLine"]
    end
    
    Start --> CreateLane
    Start --> CreateStopLine
    Start --> CreateBoundary
    Start --> CreateSignal
    Start --> CreateSign
    Start --> CreateIntersection
    
    CreateLane --> LaneProps
    CreateStopLine --> LineProps
    CreateBoundary --> LineProps
    CreateSignal --> SignalProps
```

Sources:
- [Assets/Scripts/Editor/Map/MapAnnotations.cs:94-164]()
- [Assets/Scripts/Map/MapWaypoint.cs:13-61]()
- [Assets/Scripts/Map/MapTargetWaypoint.cs:13-61]()

### Creating Map Elements

The map annotation tool allows you to create various map elements:

1. **Lanes**: Define paths for vehicles to follow
2. **Boundary Lines**: Define lane boundaries with different types (solid, dashed, etc.)
3. **Stop Lines**: Define where vehicles should stop
4. **Signals**: Add traffic lights with different configurations
5. **Signs**: Add road signs such as stop and yield signs
6. **Intersections**: Group related lanes, signals, and signs

The creation process typically involves:
1. Selecting the type of element to create
2. Placing waypoints to define the element's geometry
3. Configuring properties specific to the element type
4. Finalizing the element

Sources:
- [Assets/Scripts/Editor/Map/MapAnnotations.cs:200-400]()

### Organizing Map Elements

Map elements are organized in a hierarchy under the MapHolder:

- **MapHolder**: The root object containing all map elements
  - **TrafficLanes**: Container for all traffic lanes
    - **SingleLaneRoads**: Container for individual roads
    - **LaneSections**: Groups of related lanes
  - **Intersections**: Container for all intersections
    - **MapIntersection_X**: Individual intersection objects
      - **Traffic Signals**
      - **Signs**
      - **Stop Lines**

Sources:
- [Assets/Scripts/Editor/OpenDriveMapImporter.cs:162-192]()
- [Assets/Scripts/Editor/ApolloMapImporter.cs:135-148]()

## Best Practices

When working with the Map System, consider these best practices:

1. **Map Origin**: Ensure the MapOrigin component is properly configured with the correct geographic coordinates for accurate conversion between GPS and Unity coordinates.

2. **Lane Connectivity**: Make sure lanes are properly connected to their predecessors and successors to ensure continuous navigation.

3. **Intersection Configuration**: Properly configure intersections with traffic signals, stop signs, and stop lines to enable realistic traffic behavior.

4. **Lane Boundary Types**: Use the appropriate line types for lane boundaries (solid, dashed, etc.) to properly indicate lane-changing rules.

5. **Lane Turn Types**: Set the correct turn types for lanes at intersections to enable proper navigation.

6. **Testing After Import/Export**: Always validate your map after importing or exporting to ensure all elements are properly represented.

Sources:
- [Assets/Scripts/Editor/OpenDriveMapImporter.cs:92-96]()
- [Assets/Scripts/Editor/Lanelet2MapImporter.cs:46-49]()
- [Assets/Scripts/Editor/ApolloMapImporter.cs:62-64]()

---

