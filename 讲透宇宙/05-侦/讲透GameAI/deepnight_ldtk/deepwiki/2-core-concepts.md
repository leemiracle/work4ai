<!-- source: DeepWiki mcp.deepwiki.com · repo deepnight/ldtk · page 2 Core Concepts · fetched 2026-11-12 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/assets/tpl/editProject.html
- app/assets/tpl/entityInstanceEditor.html
- app/assets/tpl/levelInstanceForm.html
- app/assets/tpl/worldPanel.html
- app/extraFiles/samples/AutoLayers_1_basic.ldtk
- app/extraFiles/samples/AutoLayers_2_stamps.ldtk
- app/extraFiles/samples/AutoLayers_3_Mosaic.ldtk
- app/extraFiles/samples/AutoLayers_4_Assistant.ldtk
- app/extraFiles/samples/AutoLayers_5_Advanced.ldtk
- app/extraFiles/samples/AutoLayers_6_OptionalRules.ldtk
- app/extraFiles/samples/Entities.ldtk
- app/extraFiles/samples/SeparateLevelFiles.ldtk
- app/extraFiles/samples/Test_file_for_API_showing_all_features.ldtk
- app/extraFiles/samples/Typical_2D_platformer_example.ldtk
- app/extraFiles/samples/Typical_TopDown_example.ldtk
- app/extraFiles/samples/WorldMap_Free_layout.ldtk
- app/extraFiles/samples/WorldMap_GridVania_layout.ldtk
- src/electron.renderer/Const.hx
- src/electron.renderer/GenericLevelElementGroup.hx
- src/electron.renderer/Tool.hx
- src/electron.renderer/WorldTool.hx
- src/electron.renderer/data/Level.hx
- src/electron.renderer/data/Project.hx
- src/electron.renderer/display/LayerRender.hx
- src/electron.renderer/display/Rulers.hx
- src/electron.renderer/display/WorldRender.hx
- src/electron.renderer/page/CrashReport.hx
- src/electron.renderer/tool/ResizeTool.hx
- src/electron.renderer/tool/SelectionTool.hx
- src/electron.renderer/tool/lt/EntityTool.hx
- src/electron.renderer/tool/lt/IntGridTool.hx
- src/electron.renderer/tool/lt/TileTool.hx
- src/electron.renderer/ui/Cursor.hx
- src/electron.renderer/ui/EntityInstanceEditor.hx
- src/electron.renderer/ui/LevelInstanceForm.hx
- src/electron.renderer/ui/ProjectLoader.hx
- src/electron.renderer/ui/ProjectSaver.hx
- src/electron.renderer/ui/modal/panel/EditProject.hx
- src/electron.renderer/ui/modal/panel/LevelInstancePanel.hx
- src/electron.renderer/ui/modal/panel/WorldPanel.hx
- src/electron.renderer/ui/vp/LevelSpotPicker.hx

</details>



This document explains the fundamental data structures and organizational principles in LDtk. Understanding these core concepts is essential for effectively using the level editor and correctly interpreting the exported data in your game. For information about the editor interface, see [User Interface](#3), and for details about implementing specific features, refer to their respective documentation pages.

## Project Structure

Title: LDtk Project Structure

```mermaid
graph TD
    Project["Project"] --> Defs["Definitions"]
    Project --> Worlds["Worlds[]"]
    
    Defs --> LayerDefs["LayerDef[]"]
    Defs --> EntityDefs["EntityDef[]"]
    Defs --> TilesetDefs["TilesetDef[]"]
    Defs --> EnumDefs["EnumDef[]"]
    
    Worlds --> Levels["Level[]"]
    Levels --> LayerInsts["LayerInstance[]"]
    
    LayerInsts --> EntityInsts["EntityInstance[]"]
    LayerInsts --> GridTiles["GridTile[]"]
    LayerInsts --> IntGridValues["IntGrid values"]
    
    EntityInsts --> FieldInsts["FieldInstance[]"]
```

Sources: [src/electron.renderer/data/Project.hx:3-163](), [src/electron.renderer/data/Project.hx:629-700]()

In LDtk, the **Project** is the root container for all your level design data. It corresponds to a `.ldtk` file (or a main file plus external level files if using the external levels option). A Project contains:

- **Definitions**: Templates that define the properties of various elements (entities, layers, tilesets, enums)
- **Worlds**: Collections of levels with specific organizational layouts
- **Project settings**: Global settings like grid size, background colors, and identifier style

The project structure follows a definition/instance pattern, where definitions (templates) in the project are instantiated in actual levels. This separation allows for consistent reuse of elements across multiple levels.

## Worlds

Title: World Layouts and Organization

```mermaid
graph TD
    subgraph "WorldLayoutTypes"
        Free["Free\nLevels positioned anywhere"]
        GridVania["GridVania\nGrid-based organization"]
        LinearH["LinearHorizontal\nHorizontal sequence"]
        LinearV["LinearVertical\nVertical sequence"]
    end
    
    World["World"] --> Layout["worldLayout property"]
    Layout --> Free
    Layout --> GridVania
    Layout --> LinearH
    Layout --> LinearV
    
    World --> Levels["levels[]"]
    World --> worldGridWidth
    World --> worldGridHeight
```

Sources: [src/electron.renderer/WorldTool.hx:1-172](), [src/electron.renderer/ui/modal/panel/WorldPanel.hx:1-47]()

Worlds are collections of levels. An LDtk project can contain multiple worlds if the `MultiWorlds` flag is enabled. Each world has a layout that determines how levels are positioned:

1. **Free**: Levels can be placed anywhere in 2D space
2. **GridVania**: Levels are organized on a grid, ideal for metroidvania-style games
3. **Linear**: Levels are arranged in a horizontal or vertical sequence

Worlds can also have multiple depth layers through the `worldDepth` property, allowing levels to be positioned in "front" or "behind" other levels, creating a 3D-like organization. This is particularly useful for complex world maps with overlapping areas.

## Levels

Title: Level Structure and Properties

```mermaid
classDiagram
    class Level {
        +uid: Int
        +iid: String
        +identifier: String
        +worldX: Int
        +worldY: Int
        +worldDepth: Int
        +pxWid: Int
        +pxHei: Int
        +layerInstances: LayerInstance[]
        +fieldInstances: Map~Int, FieldInstance~
        +bgRelPath: String
        +getBgColor(): UInt
        +getNeighbours(): Level[]
    }
    
    Level --> "1..*" LayerInstance: "contains"
    Level --> "0..*" FieldInstance: "has properties"
```

Sources: [src/electron.renderer/data/Level.hx:3-50](), [src/electron.renderer/data/Level.hx:84-143]()

Levels represent individual screens or areas in your game. Each level has:

- **Position**: Where the level is placed in the world (`worldX`, `worldY`, `worldDepth`)
- **Dimensions**: The width and height in pixels (`pxWid`, `pxHei`)
- **Background**: Can be a color or an image (`bgColor`, `bgRelPath`)
- **Custom fields**: User-defined properties specific to this level
- **Layer instances**: The actual content of the level, organized in layers

Levels can have relationships with other levels in the world. The `getNeighbours()` method identifies adjacent or overlapping levels automatically, which is useful for determining level transitions in your game.

## Layers

Title: Layer Types in LDtk

```mermaid
graph TD
    subgraph "LayerTypes"
        IntGrid["IntGrid\nGrid with integer values"]
        Tiles["Tiles\nManual tile placement"]
        Entities["Entities\nGame objects"]
        Auto["AutoLayer\nRule-based tiles"]
    end
    
    LayerDef["LayerDef"] --> Type["type property"]
    Type --> IntGrid
    Type --> Tiles
    Type --> Entities
    Type --> Auto
    
    Level --> LayerInst["LayerInstance"]
    LayerInst -.-> LayerDef: "references"
```

Sources: [src/electron.renderer/display/LayerRender.hx:1-81](), [src/electron.renderer/display/WorldRender.hx:783-961]()

Layers are stacked components within levels, each serving a specific purpose:

1. **IntGrid**: A grid where each cell can have an integer value (often used for collision or other game logic)
2. **Tiles**: Contains manually placed tile graphics from a tileset
3. **Entities**: Contains entity instances (game objects)
4. **AutoLayer**: Automatically generates tiles based on rules applied to an IntGrid

Each layer has properties like:
- **Grid size**: The size of cells in the layer (can differ between layers)
- **Offset**: Pixel offset for the entire layer (useful for parallax effects)
- **Opacity**: Visual transparency in the editor
- **Rendering order**: Determined by the layer stack (bottom to top)

Layers with smaller grid sizes allow for more detailed placement, while layers with larger grid sizes are useful for broad structural elements.

## Entities

Title: Entity System Structure

```mermaid
classDiagram
    class EntityDef {
        +uid: Int
        +identifier: String
        +width: Int
        +height: Int
        +color: Int
        +fieldDefs: FieldDef[]
        +pivotX: Float
        +pivotY: Float
    }
    
    class EntityInstance {
        +iid: String
        +defUid: Int
        +x: Int
        +y: Int
        +width: Int
        +height: Int
        +fieldInstances: FieldInstance[]
    }
    
    class FieldDef {
        +uid: Int
        +identifier: String
        +type: FieldType
        +defaultValue: Dynamic
    }
    
    class FieldInstance {
        +defUid: Int
        +values: Dynamic[]
    }
    
    EntityDef --> "0..*" FieldDef: "defines fields"
    EntityInstance ..> "1" EntityDef: "based on"
    EntityInstance --> "0..*" FieldInstance: "has values"
    FieldInstance ..> "1" FieldDef: "references"
```

Sources: [src/electron.renderer/tool/lt/EntityTool.hx:1-24](), [src/electron.renderer/ui/EntityInstanceEditor.hx:1-5](), [app/extraFiles/samples/Entities.ldtk:16-54]()

Entities represent game objects like players, enemies, items, or interactive elements:

1. **EntityDef**: A template that defines an entity type
   - Contains field definitions (`fieldDefs`)
   - Sets default size, color, and pivot point

2. **EntityInstance**: An actual placement of an entity in a level
   - References its definition (`defUid`)
   - Has position (`x`, `y`) and potentially custom size
   - Contains field values (`fieldInstances`)

3. **Fields**: Custom properties with various types
   - Can be integers, floats, strings, enums, colors, points, etc.
   - Support for arrays of values
   - Can reference other entities (creating relationships)

Entities are placed on Entity layers and can be selected, moved, and edited in the level editor. The pivot point determines the origin for positioning and rotation.

## Auto-Layers and Rules

Title: Auto-Layer Rule System

```mermaid
graph TD
    IntGridLayer["IntGrid Layer\nLogical values"] --> RuleGroups["Rule Groups\nSets of related rules"]
    RuleGroups --> Rules["Rules\nPattern matching"]
    Rules --> Pattern["Pattern\nGrid matching condition"]
    Rules --> TileOutput["Tile Output\nVisual result"]
    
    TilesetDef["Tileset Definition"] --> TileOutput
    
    Rules --> AutoLayerTiles["Auto-generated tiles"]
```

Sources: [app/extraFiles/samples/AutoLayers_1_basic.ldtk:1-13](), [app/extraFiles/samples/AutoLayers_2_stamps.ldtk:1-19]()

Auto-layers are a powerful feature that automatically generates tile visuals based on IntGrid values:

1. You define an **IntGrid** with values representing logical elements (walls, water, etc.)
2. You create **rules** that match specific patterns in the IntGrid
3. When a pattern matches, the rule places tiles from the associated tileset

This system separates logical structure from visual representation, enabling:
- Quick iteration on level designs
- Consistent visual styles across levels
- Complex visual details from simple logical layouts
- Reusable rule sets across multiple projects

Auto-layer rules can use pattern matching, randomization, and even perlin noise to create varied, organic-looking results from simple grid inputs.

## Fields System

Title: Field System and Types

```mermaid
graph TD
    subgraph "FieldLocation"
        LevelFields["Level Custom Fields"]
        EntityFields["Entity Custom Fields"]
    end
    
    subgraph "FieldTypes"
        Integer["Int"]
        Float["Float"]
        Boolean["Bool"]
        String["String"]
        Text["Multilines"]
        Color["Color"]
        Enum["Enum"]
        Point["Point"]
        Points["Points/Path"]
        EntityRef["Entity Reference"]
        Tile["Tile"]
    end
    
    FieldDef["FieldDef\nField definition"] --> FieldLocation["Field location"]
    FieldLocation --> LevelFields
    FieldLocation --> EntityFields
    
    FieldDef --> FieldType["Field type"]
    FieldType --> Integer
    FieldType --> Float
    FieldType --> Boolean
    FieldType --> String
    FieldType --> Text
    FieldType --> Color
    FieldType --> Enum
    FieldType --> Point
    FieldType --> Points
    FieldType --> EntityRef
    FieldType --> Tile
```

Sources: [src/electron.renderer/data/Level.hx:742-793](), [app/extraFiles/samples/Test_file_for_API_showing_all_features.ldtk:1-32]()

The field system provides customizable properties for both levels and entities:

1. **Level fields**: Custom properties attached to entire levels
2. **Entity fields**: Custom properties for entity instances
3. **Field types**: Various data types including:
   - Basic types (Int, Float, Bool, String)
   - Complex types (Color, Point, Path)
   - Reference types (Enum, Entity reference)
   - Visual types (Tile)

Fields can be:
- Required or optional
- Single values or arrays
- Displayed in various ways in the editor
- Exported to your game to control behaviors and properties

This flexible system allows you to attach any needed data to your levels and entities, making LDtk adaptable to almost any game's requirements.

## Project Settings and Export Options

Title: Project Settings and Export Options

```mermaid
graph TD
    Project["Project"] --> Settings["Project Settings"]
    Project --> ExportOptions["Export Options"]
    
    Settings --> GridSize["defaultGridSize"]
    Settings --> BgColor["bgColor"]
    Settings --> EntitySize["defaultEntityWidth/Height"]
    Settings --> Identifiers["identifierStyle"]
    
    ExportOptions --> JsonExport["JSON Export"]
    ExportOptions --> ImageExport["imageExportMode"]
    ExportOptions --> TiledExport["exportTiled"]
    ExportOptions --> Simplified["simplifiedExport"]
    
    JsonExport --> EmbeddedLevels["Embedded Levels"]
    JsonExport --> ExternalLevels["externalLevels"]
```

Sources: [src/electron.renderer/ui/modal/panel/EditProject.hx:1-53](), [src/electron.renderer/ui/ProjectSaver.hx:1-52](), [app/assets/tpl/editProject.html:1-245]()

LDtk offers various project-wide settings and export options:

1. **Visual settings**:
   - Default grid size (`defaultGridSize`)
   - Background colors (`bgColor`, `defaultLevelBgColor`)
   - Default entity dimensions

2. **Identifier style**:
   - Controls naming conventions (Capitalize, Uppercase, Lowercase, Free)
   - Affects all identifiers in the project

3. **Export options**:
   - JSON format (minified or pretty-printed)
   - External level files (`externalLevels`)
   - PNG image export (`imageExportMode`)
   - Tiled TMX export (`exportTiled`)
   - Simplified format (`simplifiedExport`)

4. **Backup settings**:
   - Automatic backups on save
   - Backup limitations and locations

These settings can be configured through the Project Settings panel and significantly impact how your project data is structured and exported.

## Data ID System and References

Title: Identifier Types and References

```mermaid
graph TD
    subgraph "IdentifierTypes"
        Uid["uid: Int\nInternal numeric ID"]
        Iid["iid: String\nUnique instance UUID"]
        Identifier["identifier: String\nHuman-readable name"]
    end
    
    Definition["Definitions\n(Defs)"] --> Uid
    Definition --> Identifier
    
    Instance["Instances\n(Actual elements)"] --> Iid
    Instance --> Identifier
    Instance --> DefRef["defUid\nReference to definition"]
    
    EntityRef["Entity Reference Field"] --> TargetIid["Target entity iid"]
```

Sources: [src/electron.renderer/data/Project.hx:480-536](), [src/electron.renderer/data/Level.hx:383-386]()

LDtk uses a comprehensive ID system to maintain references between elements:

1. **uid**: Numeric identifier for definitions (internal)
   - Used in references between definitions and instances

2. **iid**: String-based UUID for instances
   - Globally unique across the entire project
   - Used for entity references and level references
   - Stable across project modifications

3. **identifier**: Human-readable name
   - Used in code generation and game implementation
   - Must be unique within its scope
   - Follows the project's `identifierStyle` setting

This system allows for:
- Stable references even when reorganizing levels
- Human-readable names in exported data
- References between entities (like a button referencing a door)
- References between levels (for level-to-level relationships)

The project maintains internal caches (`entityIidsCache` and `reverseIidRefsCache`) to efficiently track and resolve these references.

## Conclusion

These core concepts form the foundation of LDtk's architecture. Understanding this hierarchy and the relationships between elements is essential for effectively designing levels and integrating LDtk with your game engine.

The separation between definitions and instances, the layered approach to level design, and the flexible field system all contribute to making LDtk a powerful tool for 2D level design across a wide range of game types and styles.

For more information on specific features, refer to the detailed documentation pages for [Layers](#2.3), [Entities](#2.4), [Fields](#2.5), [Tilesets](#2.6), and [Auto-Layers](#2.7).

---

