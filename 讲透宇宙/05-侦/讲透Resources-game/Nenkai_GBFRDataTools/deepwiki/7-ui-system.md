<!-- source: DeepWiki mcp.deepwiki.com · repo Nenkai/GBFRDataTools · page 7 UI System · fetched 2026-11-16 -->

# UI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GBFRDataTools.Database/Headers/chara_level_sync.headers](GBFRDataTools.Database/Headers/chara_level_sync.headers)
- [GBFRDataTools.Database/Headers/gem_sell.headers](GBFRDataTools.Database/Headers/gem_sell.headers)
- [GBFRDataTools.Database/Headers/gem_ticket.headers](GBFRDataTools.Database/Headers/gem_ticket.headers)
- [GBFRDataTools.Database/Headers/option_menu.headers](GBFRDataTools.Database/Headers/option_menu.headers)
- [GBFRDataTools.Database/Headers/quest_rank.headers](GBFRDataTools.Database/Headers/quest_rank.headers)
- [GBFRDataTools.Database/Headers/story_note_picturebook_enemy.headers](GBFRDataTools.Database/Headers/story_note_picturebook_enemy.headers)
- [GBFRDataTools.Files/UI/KnownProperties.cs](GBFRDataTools.Files/UI/KnownProperties.cs)

</details>



**Purpose:** This document describes Granblue Fantasy: Relink's UI component architecture, including the 369+ component types, UI asset file formats (`.prfb`, `.matb`, `.texb`, `.viewb`, `.listb`, `.langb`, `.animb`, `.imageb`), property definitions, and the hash resolution system for sprite names.

**Scope:** This page covers the technical structure of UI components and asset formats. For information about converting UI files to/from YAML, see [UI Binary Formats](#6.1). For multi-language localization details, see [Multi-Language Support](#7.3). For the complete enumeration of all 369 component types, see [UI Component Types](#7.1).

---

## Overview

The UI System in GBFR manages all user interface elements through a component-based architecture. Each UI element is defined by:
1. **Asset files** (`.prfb`, `.matb`, `.texb`, etc.) containing layout, material, and texture data
2. **Components** attached to game objects that define behavior and appearance
3. **Properties** that configure each component with specific values

The system uses hash-based identification for sprite names and supports bidirectional YAML conversion for modding workflows.

**Sources:** [GBFRDataTools.Files/UI/KnownProperties.cs:1-819]()

---

## System Architecture

### Component and Asset Relationship

```mermaid
graph TB
    subgraph "Asset Files"
        PRFB["prfb Files<br/>ui::asset::Prefab<br/>Object hierarchy + components"]
        MATB["matb Files<br/>ui::asset::Material<br/>Shader properties"]
        TEXB["texb Files<br/>ui::asset::Texture<br/>Sprite definitions"]
        VIEWB["viewb Files<br/>UI View layouts"]
        LISTB["listb Files<br/>ui::asset::List<br/>Data lists"]
        LANGB["langb Files<br/>Language resources"]
        ANIMB["animb Files<br/>UI Animations"]
        IMAGEB["imageb Files<br/>Image data"]
    end
    
    subgraph "Property System"
        KnownProperties["KnownProperties<br/>Component registry"]
        ComponentList["ComponentList<br/>Dictionary<string, List<UIPropertyTypeDef>>"]
        UIPropertyTypeDef["UIPropertyTypeDef<br/>Property definitions"]
        UIFieldType["UIFieldType<br/>Type enumeration"]
    end
    
    subgraph "Hash Resolution"
        SpriteNames["sprite_names.txt<br/>Sprite name database"]
        XXHash32["XXHash32Custom<br/>Hash function"]
        HashToSpriteName["HashToSpriteName<br/>Dictionary<uint, string>"]
    end
    
    subgraph "Component Categories"
        BaseComponents["Base Components<br/>50+ types"]
        IconSetters["Icon Setters<br/>18 types"]
        Setters["Setters<br/>22 types"]
        Infos["Infos<br/>44 types"]
        Items["Items<br/>83 types"]
        Menus["Menus<br/>54 types"]
        Controllers["Controllers<br/>152 types"]
    end
    
    PRFB --> UIPropertyTypeDef
    MATB --> UIPropertyTypeDef
    TEXB --> UIPropertyTypeDef
    LISTB --> UIPropertyTypeDef
    
    KnownProperties --> ComponentList
    ComponentList --> UIPropertyTypeDef
    UIPropertyTypeDef --> UIFieldType
    
    SpriteNames --> XXHash32
    XXHash32 --> HashToSpriteName
    TEXB --> HashToSpriteName
    
    ComponentList --> BaseComponents
    ComponentList --> IconSetters
    ComponentList --> Setters
    ComponentList --> Infos
    ComponentList --> Items
    ComponentList --> Menus
    ComponentList --> Controllers
```

**Sources:** [GBFRDataTools.Files/UI/KnownProperties.cs:68-508]()

---

## Component Categories

The UI system organizes 369+ component types into seven functional categories. Each component type has a defined set of properties stored in the `ComponentList` dictionary.

### Category Breakdown

| Category | Count | Purpose | Example Types |
|----------|-------|---------|---------------|
| **Base Components** | ~50 | Core UI elements and layout | `Button`, `Image`, `Text`, `Canvas`, `Animator` |
| **Icon Setters** | 18 | Display item/character icons | `ItemIconSetter`, `WeaponIconSetter`, `GemIconSetter` |
| **Setters** | 22 | Configure visual properties | `ImageSetter`, `MaterialSetter`, `NumSetter` |
| **Infos** | 44 | Display game data | `QuestInfo`, `CharaInfo`, `WeaponInfo`, `GemInfo` |
| **Items** | 83 | List item components | `ItemList`, `ItemButton`, `ItemCursor` |
| **Menus** | 54 | Menu containers | `MenuList`, `MenuDialog`, `MenuObject` |
| **Controllers** | 152 | Screen controllers | `ControllerEquipInfo01`, `ControllerQuestDetail` |

**Sources:** [GBFRDataTools.Files/UI/KnownProperties.cs:91-508]()

### Component Property Structure

Each component in the `ComponentList` is defined as:

```
ComponentList[componentName] = List<UIPropertyTypeDef>
```

Example components:
- [GBFRDataTools.Files/UI/KnownProperties.cs:93-139]() - Base components like `AnimationHandle`, `Button`, `Canvas`
- [GBFRDataTools.Files/UI/KnownProperties.cs:140-159]() - Icon setters category
- [GBFRDataTools.Files/UI/KnownProperties.cs:161-183]() - Setters category
- [GBFRDataTools.Files/UI/KnownProperties.cs:185-225]() - Infos category
- [GBFRDataTools.Files/UI/KnownProperties.cs:227-299]() - Items category
- [GBFRDataTools.Files/UI/KnownProperties.cs:301-353]() - Menus category
- [GBFRDataTools.Files/UI/KnownProperties.cs:355-507]() - Controllers category

---

## Property System

### UIPropertyTypeDef Structure

Properties are defined using the `UIPropertyTypeDef` class, which specifies:
- **Property name** (string or hash)
- **Field type** (from `UIFieldType` enum)
- **Child properties** (for nested objects/arrays)

### UIFieldType Enumeration

The system supports these field types:

| Type | Description | Usage |
|------|-------------|-------|
| `Bool` | Boolean value | Component active states |
| `S32` | Signed 32-bit integer | IDs, counts |
| `U32` | Unsigned 32-bit integer | Hash values |
| `F32` | 32-bit float | Numeric values |
| `String` | Text string | Names, paths |
| `CVec2` | 2D vector | Positions, sizes |
| `CVec3` | 3D vector | 3D positions, scales |
| `CVec4` | 4D vector | Colors, rotations |
| `Object` | Nested object | Complex structures |
| `ObjectArray` | Array of objects | Lists of components |
| `S32Vector` | Integer array | Child indices |
| `StringVector` | String array | Resource lists |

**Sources:** [GBFRDataTools.Files/UI/KnownProperties.cs:510-819]()

---

## UI Asset File Formats

### Prefab Files (`.prfb`)

The prefab format (`ui::asset::Prefab`) defines the core object hierarchy and component attachments.

**Key Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `Objects` | ObjectArray | Hierarchy of UI game objects |
| `Id` | S32 | Unique object identifier |
| `Name` | String | Object name |
| `Children` | S32Vector | Child object IDs |
| `Components` | ObjectArray | Attached components |
| `Active` | Bool | Object active state |
| `Position` | CVec3 | Local position |
| `Rotation` | CVec4 | Quaternion rotation |
| `Scale` | CVec3 | Local scale |
| `Pivot` | CVec2 | Pivot point |
| `AnchorMin` | CVec2 | Anchor minimum |
| `AnchorMax` | CVec2 | Anchor maximum |
| `OffsetMin` | CVec2 | Offset minimum |
| `OffsetMax` | CVec2 | Offset maximum |
| `SizeDelta` | CVec2 | Size delta |

**Component Structure:**
```
Components = [
    {
        ComponentName: "Button",
        Component: { ...component properties... }
    },
    ...
]
```

**Sources:** [GBFRDataTools.Files/UI/KnownProperties.cs:512-547]()

### Material Files (`.matb`)

The material format (`ui::asset::Material`) defines shader properties for UI elements.

**Key Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `ShaderPath` | String | Shader resource path |
| `Blend` | F32 | Blend factor |
| `ScaleRatioA/B/C` | F32 | Scale ratios |
| `GradiantScale` | F32 | Gradient scaling |
| `FaceColor` | CVec4 | Primary color |
| `FaceDilate` | F32 | Face dilation |
| `OutlineColor` | CVec3 | Outline color |
| `OutlineWidth` | F32 | Outline width |
| `OutlineSoftness` | F32 | Outline softness |
| `UnderlayEnable` | Bool | Enable underlay effect |
| `UnderlayColor` | CVec4 | Underlay color |
| `UnderlayOffsetX/Y` | F32 | Underlay offset |
| `UnderlayDilate` | F32 | Underlay dilation |
| `UnderlaySoftness` | F32 | Underlay softness |
| `GlowEnable` | Bool | Enable glow effect |
| `GlowColor` | CVec4 | Glow color |
| `GlowInner` | F32 | Glow inner radius |
| `GlowOffset` | F32 | Glow offset |
| `GlowOuter` | F32 | Glow outer radius |
| `GlowPower` | F32 | Glow intensity |

**Sources:** [GBFRDataTools.Files/UI/KnownProperties.cs:549-575]()

### Texture Files (`.texb`)

The texture format (`ui::asset::Texture`) defines sprite atlases and individual sprite definitions.

**Key Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `Wrap` | Bool | Texture wrap mode |
| `Filter` | Bool | Texture filter mode |
| `Size` | CVec2 | Texture dimensions |
| `Sprites` | ObjectArray | Sprite definitions |

**Sprite Definition:**

| Property | Type | Description |
|----------|------|-------------|
| `Name` | String | Sprite name (hashed) |
| `Rect` | CVec4 | Sprite rectangle (x, y, width, height) |
| `Border` | CVec4 | 9-slice border |
| `Padding` | CVec4 | Padding values |
| `Uv` | CVec4 | UV coordinates |
| `MinSize` | CVec2 | Minimum size |

**Sources:** [GBFRDataTools.Files/UI/KnownProperties.cs:576-589]()

### List Files (`.listb`)

The list format (`ui::asset::List`) stores resource references and data lists.

**Key Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `TextureData.Common` | StringVector | Common texture paths |
| `TextureData.Eng` | StringVector | English-specific textures |
| `TextureData.Fre` | StringVector | French-specific textures |
| `TextureData.Ger` | StringVector | German-specific textures |
| `TextureData.Ita` | StringVector | Italian-specific textures |
| `TextureData.Spa` | StringVector | Spanish-specific textures |
| `TextureData.PtBr` | StringVector | Portuguese (BR) textures |
| `TextureData.Jpn` | StringVector | Japanese-specific textures |
| `TextureData.Chs` | StringVector | Chinese (Simplified) textures |
| `TextureData.Cht` | StringVector | Chinese (Traditional) textures |
| `TextureData.Kor` | StringVector | Korean-specific textures |

Similar structure exists for `MaterialData`, `PrefabData`, `MovieData`, `SoundData`, and `FontData`.

**Sources:** [GBFRDataTools.Files/UI/KnownProperties.cs:591-819]()

---

## Hash Resolution System

### Sprite Name Resolution

The UI system uses XXHash32 to hash sprite names for efficient lookup. The `KnownProperties` class maintains a mapping from hash to original sprite name.

```mermaid
graph LR
    SpriteNamesTxt["sprite_names.txt<br/>Plain text sprite names"]
    XXHash32["XXHash32Custom.Hash()<br/>Hash function"]
    HashToSpriteName["HashToSpriteName<br/>Dictionary<uint, string>"]
    TexbFiles["texb Files<br/>Reference sprites by hash"]
    
    SpriteNamesTxt --> XXHash32
    XXHash32 --> HashToSpriteName
    HashToSpriteName --> TexbFiles
```

### Implementation

The hash resolution is initialized in the static constructor:

1. Load `sprite_names.txt` from the assembly directory [GBFRDataTools.Files/UI/KnownProperties.cs:72-89]()
2. For each non-comment line, compute XXHash32
3. Store in `HashToSpriteName` dictionary

**Example sprite names:**
- `"btn_confirm"`
- `"icon_weapon_01"`
- `"gauge_hp_bg"`
- `"cursor_arrow"`

When a `.texb` file references a sprite by hash (e.g., `0x12345678`), the system looks up the original name in `HashToSpriteName[0x12345678]` for human-readable YAML output.

**Sources:** [GBFRDataTools.Files/UI/KnownProperties.cs:70-89]()

---

## Component Property Examples

### Base Component: Button

Typical properties for a `Button` component include:
- Interactable state
- Transition type
- Target graphic reference
- Navigation settings
- Colors for different states (normal, highlighted, pressed, disabled)

### Icon Setter: ItemIconSetter

Properties for displaying item icons:
- Item ID reference
- Icon size
- Rarity display
- Badge visibility
- Color override

### Controller: ControllerEquipInfo01

Properties for the equipment info screen controller:
- Current character reference
- Equipment slot data
- Detail panel visibility
- Animation states
- Input handling flags

**Sources:** [GBFRDataTools.Files/UI/KnownProperties.cs:93-508]()

---

## Version Support

Some UI components and properties have version-specific definitions. The system handles multiple game versions (1.0.0, 1.1.0, etc.) with conditional property inclusion.

**Example from database headers:**
- [GBFRDataTools.Database/Headers/chara_level_sync.headers:9-12]() - Version 1.1.0 added HP/ATK limit columns
- [GBFRDataTools.Database/Headers/gem_sell.headers:32-34]() - Version 1.1.0 added unknown column
- [GBFRDataTools.Database/Headers/option_menu.headers:28-32]() - Version 1.1.0 added three menu items

The UI system similarly handles version differences in component properties and asset format structures.

**Sources:** 
- [GBFRDataTools.Database/Headers/chara_level_sync.headers:9-12]()
- [GBFRDataTools.Database/Headers/gem_sell.headers:32-34]()
- [GBFRDataTools.Database/Headers/gem_ticket.headers:32-34]()
- [GBFRDataTools.Database/Headers/story_note_picturebook_enemy.headers:4-6]()
- [GBFRDataTools.Database/Headers/option_menu.headers:28-32]()

---

## Integration with Other Systems

### Archive System Integration

UI asset files are stored in the game's data archives and extracted using the Archive System (see [Archive System](#3)). The files use hashed names resolved through [File Path Hashing](#4.1).

### Database System Integration

UI components reference game data through IDs that map to database tables. For example:
- `ItemIconSetter` references item IDs from the item database
- `QuestInfo` components reference quest IDs from quest tables
- `CharaInfo` components reference character IDs from character tables

See [Database System](#5) for details on table structures.

### Hash Resolution Integration

Sprite names and various UI identifiers use the hash resolution system. See [Hash Resolution System](#4) for the overall infrastructure and [ID Database](#4.2) for ID-specific resolution.

**Sources:** [GBFRDataTools.Files/UI/KnownProperties.cs:1-819]()

---

