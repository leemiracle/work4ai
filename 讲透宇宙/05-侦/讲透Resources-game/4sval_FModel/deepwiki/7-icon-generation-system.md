<!-- source: DeepWiki mcp.deepwiki.com · repo 4sval/FModel · page 7 Icon Generation System · fetched 2026-11-16 -->

# Icon Generation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/Creator/Bases/FN/BaseCommunity.cs](FModel/Creator/Bases/FN/BaseCommunity.cs)
- [FModel/Creator/Bases/FN/BaseIcon.cs](FModel/Creator/Bases/FN/BaseIcon.cs)
- [FModel/Creator/Bases/FN/BaseIconStats.cs](FModel/Creator/Bases/FN/BaseIconStats.cs)
- [FModel/Creator/Bases/FN/BaseJuno.cs](FModel/Creator/Bases/FN/BaseJuno.cs)
- [FModel/Creator/Bases/MV/BaseFighter.cs](FModel/Creator/Bases/MV/BaseFighter.cs)
- [FModel/Creator/Bases/UCreator.cs](FModel/Creator/Bases/UCreator.cs)
- [FModel/Creator/CreatorPackage.cs](FModel/Creator/CreatorPackage.cs)
- [FModel/Creator/Typefaces.cs](FModel/Creator/Typefaces.cs)
- [FModel/Creator/Utils.cs](FModel/Creator/Utils.cs)
- [FModel/Views/Resources/Converters/StringToGameConverter.cs](FModel/Views/Resources/Converters/StringToGameConverter.cs)

</details>



## Overview

The Icon Generation System is responsible for generating visual icon representations of game items using SkiaSharp, a cross-platform 2D graphics library. The system processes Unreal Engine item definition assets (such as cosmetics, weapons, quests) and produces rendered bitmap icons that display the item's preview image, rarity colors, display name, description, and metadata.

The system uses a factory pattern to instantiate game-specific and item-type-specific creator classes that know how to extract relevant information from `UObject` assets and render them into consistent visual formats. The system primarily targets Fortnite assets (140+ item types) but also supports MultiVersus and other games.

For detailed information about the creator factory and base class architecture, see [7.1 Creator Architecture](). For Fortnite-specific implementations, see [7.2 Fortnite Icon Creators](). For MultiVersus implementations, see [7.3 MultiVersus Icon Creators](). For utility functions and font management, see [7.4 Creator Utilities & Fonts]().

## System Entry Point

The Icon Generation System is invoked from the asset extraction pipeline when an item definition asset is loaded. The entry point is in the `CreatorPackage` factory, which determines if an asset should generate an icon.

### Integration with Asset Loading Pipeline

```mermaid
flowchart TD
    User["User Action<br/>Extract Asset"] --> LoadPackage["Load UObject Package"]
    LoadPackage --> CheckType["Check Export Type"]
    
    CheckType -->|"Item Definition"| CreateCreatorPackage["new CreatorPackage()"]
    CheckType -->|"Other Asset"| OtherHandler["Handle Other Asset Types"]
    
    CreateCreatorPackage --> TryConstruct["TryConstructCreator()"]
    TryConstruct -->|"Success"| Creator["UCreator Instance"]
    TryConstruct -->|"No Creator"| Skip["Skip Icon Generation"]
    
    Creator --> ParseForInfo["creator.ParseForInfo()"]
    ParseForInfo --> Draw["creator.Draw()"]
    Draw --> Bitmaps["SKBitmap[]"]
```

**System Entry Point:** The icon generation system is triggered when the application loads an item definition asset and calls `CreatorPackage.TryConstructCreator` to check if an icon creator exists for the asset type.

Sources: [FModel/Creator/CreatorPackage.cs:11-24](), [FModel/Creator/CreatorPackage.cs:34-159]()

## Core Components

The Icon Generation System consists of several key components that work together to transform `UObject` assets into rendered icons:

| Component | Purpose | Location |
|-----------|---------|----------|
| `CreatorPackage` | Factory class that maps asset export types to creator classes | [FModel/Creator/CreatorPackage.cs:11-266]() |
| `UCreator` | Abstract base class defining the two-phase parse/draw pattern | [FModel/Creator/Bases/UCreator.cs:11-228]() |
| `BaseIcon` | Primary Fortnite cosmetic icon creator (most common items) | [FModel/Creator/Bases/FN/BaseIcon.cs:21-320]() |
| `BaseIconStats` | Fortnite weapon/trap creator with statistics display | [FModel/Creator/Bases/FN/BaseIconStats.cs:18-334]() |
| `BaseCommunity` | Community design creator with custom styling | [FModel/Creator/Bases/FN/BaseCommunity.cs:18-282]() |
| `Utils` | Helper functions for image loading, text rendering, localization | [FModel/Creator/Utils.cs:26-416]() |
| `Typefaces` | Font loading and management for multi-language support | [FModel/Creator/Typefaces.cs:11-199]() |

Sources: [FModel/Creator/CreatorPackage.cs:11-266](), [FModel/Creator/Bases/UCreator.cs:11-228](), [FModel/Creator/Bases/FN/BaseIcon.cs:21-320](), [FModel/Creator/Utils.cs:26-416](), [FModel/Creator/Typefaces.cs:11-199]()

## CreatorPackage Factory

The `CreatorPackage` class implements a factory pattern that routes asset export types to specialized creator implementations. It maintains a large switch statement mapping 140+ Fortnite export types and several MultiVersus types to their appropriate creator classes.

### Export Type to Creator Mapping

**CreatorPackage Constructor Parameters:**
- `packageName`: Full package path of the asset
- `exportType`: `UObject` export type string (e.g., "AthenaCharacterItemDefinition")
- `uObject`: Lazy-loaded `UObject` instance
- `style`: `EIconStyle` enum controlling visual styling

**Key Creator Mappings:**

| Export Types | Creator Class | Purpose |
|--------------|---------------|---------|
| `AthenaCharacterItemDefinition`, `AthenaBackpackItemDefinition`, `AthenaPickaxeItemDefinition`, etc. (100+ types) | `BaseIcon` or `BaseCommunity` | Standard cosmetic items |
| `FortWeaponRangedItemDefinition`, `FortTrapItemDefinition`, `FortAccoladeItemDefinition` | `BaseIconStats` | Weapons/traps with statistics |
| `JunoAthenaCharacterItemOverrideDefinition`, `JunoAthenaDanceItemOverrideDefinition` | `BaseJuno` | Juno game mode overrides |
| `CharacterData` (MultiVersus) | `BaseFighter` | Character icons |
| `PerkGroup` (MultiVersus) | `BasePerkGroup` | Perk collection icons |

The factory checks the `_style` parameter to determine if community designs should be used, instantiating `BaseCommunity` instead of `BaseIcon` when `_style == EIconStyle.Cataba`.

Sources: [FModel/Creator/CreatorPackage.cs:18-24](), [FModel/Creator/CreatorPackage.cs:36-257]()

### Factory Method Flow

```mermaid
flowchart TD
    CreatorPackage["new CreatorPackage(name, type, uObject, style)"]
    CreatorPackage --> TryConstructCreator["TryConstructCreator(out creator)"]
    
    TryConstructCreator --> SwitchExportType["switch (_exportType)"]
    
    SwitchExportType -->|"140+ Fortnite types"| CheckStyle["Check _style"]
    CheckStyle -->|"EIconStyle.Cataba"| BaseCommunity["new BaseCommunity()"]
    CheckStyle -->|"Other"| BaseIcon["new BaseIcon()"]
    
    SwitchExportType -->|"Weapon/Trap types"| BaseIconStats["new BaseIconStats()"]
    SwitchExportType -->|"Juno override types"| BaseJuno["new BaseJuno()"]
    SwitchExportType -->|"MultiVersus types"| MVCreators["BaseFighter, BasePerkGroup, etc."]
    
    BaseCommunity --> ReturnTrue["return true"]
    BaseIcon --> ReturnTrue
    BaseIconStats --> ReturnTrue
    BaseJuno --> ReturnTrue
    MVCreators --> ReturnTrue
    
    SwitchExportType -->|"Unknown type"| ReturnFalse["creator = null<br/>return false"]
```

**Factory Pattern:** `TryConstructCreator` uses a switch statement on the `_exportType` field to instantiate the appropriate `UCreator` subclass. Returns `false` if no creator exists for the export type.

Sources: [FModel/Creator/CreatorPackage.cs:26-31](), [FModel/Creator/CreatorPackage.cs:34-258]()

## Two-Phase Pattern: ParseForInfo and Draw

All creator classes inherit from `UCreator` and implement a two-phase pattern that separates data extraction from rendering:

### Phase 1: ParseForInfo()

The `ParseForInfo()` method extracts all necessary information from the `UObject` asset and stores it in class fields. This includes:
- Display name and description (localized text)
- Preview image/texture references via `Utils.GetBitmap`
- Rarity colors and series backgrounds
- Gameplay tags (source, set, season)
- Item-specific properties (weapon stats, quest objectives, etc.)

### Phase 2: Draw()

The `Draw()` method uses SkiaSharp to render the extracted information into one or more `SKBitmap` instances. Returns an array of bitmaps (most creators return a single bitmap, but some like `BasePerkGroup` return multiple).

### Two-Phase Execution Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Package as "CreatorPackage"
    participant Creator as "UCreator Subclass"
    participant SkiaSharp as "SkiaSharp"
    
    App->>Package: new CreatorPackage(name, type, uObject, style)
    App->>Package: TryConstructCreator(out creator)
    Package->>Creator: new BaseIcon(uObject, style)
    Package-->>App: return true
    
    App->>Creator: ParseForInfo()
    Note over Creator: Extract all data:<br/>- DisplayName, Description<br/>- Preview image<br/>- Rarity/Series<br/>- Gameplay tags
    Creator->>Creator: Store in fields
    
    App->>Creator: Draw()
    Note over Creator: Render using stored data
    Creator->>SkiaSharp: new SKBitmap(width, height)
    Creator->>SkiaSharp: DrawBackground(canvas)
    Creator->>SkiaSharp: DrawPreview(canvas)
    Creator->>SkiaSharp: DrawDisplayName(canvas)
    Creator->>SkiaSharp: DrawDescription(canvas)
    Creator-->>App: return SKBitmap[]
```

**Two-Phase Separation:** Separating parsing from drawing allows creators to be reused with different visual styles, enables data inspection without rendering, and improves performance by deferring expensive rendering operations.

Sources: [FModel/Creator/Bases/UCreator.cs:25-26](), [FModel/Creator/Bases/FN/BaseIcon.cs:87-97](), [FModel/Creator/Bases/FN/BaseIcon.cs:125-133]()

## Font and Text Management

The `Typefaces` class manages font loading and selection based on game and language:

### Font Selection Logic

```mermaid
flowchart TD
    Language["User Language Setting"] --> GameCheck["Game Project Check"]
    
    GameCheck --> Fortnite["FORTNITEGAME"]
    GameCheck --> MultiVersus["MultiVersus (GUID)"]
    GameCheck --> Default["Default Fallback"]
    
    Fortnite --> LanguageSwitch["Language Switch"]
    LanguageSwitch --> Korean["Korean: AsiaERINM"]
    LanguageSwitch --> Japanese["Japanese: NotoSansJP-Bold"]
    LanguageSwitch --> Chinese["Chinese: NotoSansSC-Black"]
    LanguageSwitch --> Arabic["Arabic: NotoSansArabic-Black"]
    LanguageSwitch --> English["English: BurbankBigCondensed"]
    
    MultiVersus --> MVFonts["Norms/XiangHeHei Fonts"]
    Default --> BurbankFallback["Burbank Big Condensed Bold"]
```

Sources: [FModel/Creator/Typefaces.cs:63-191](), [FModel/Creator/Typefaces.cs:70-84](), [FModel/Views/Resources/Converters/StringToGameConverter.cs:21-21]()

### Text Rendering Features

The system provides advanced text rendering capabilities:

- **Multi-line Text**: Automatic line wrapping and CJK text splitting.
- **Font Scaling**: Dynamic font size adjustment via `Utils.GetMaxFontSize` based on available space.
- **Shaped Text**: HarfBuzz integration via `CustomSKShaper` for complex script rendering.
- **Localization**: Language-specific font selection and text processing using `UserSettings.Default.AssetLanguage`.

Sources: [FModel/Creator/Utils.cs:167-183](), [FModel/Creator/Utils.cs:304-365](), [FModel/Creator/Bases/FN/BaseCommunity.cs:171-180]()

## Image Processing Utilities

The `Utils` class provides comprehensive image processing functionality:

### Bitmap Processing Pipeline

```mermaid
flowchart LR
    UE4Asset["UE4 Asset<br/>Texture2D, Material, etc."] --> GetBitmap["GetBitmap() Methods"]
    
    GetBitmap --> TextureDecoding["Texture Decoding<br/>Platform-specific formats"]
    GetBitmap --> MaterialProcessing["Material Processing<br/>Extract texture parameters"]
    
    TextureDecoding --> SKBitmap["SKBitmap Creation"]
    MaterialProcessing --> SKBitmap
    
    SKBitmap --> Resize["Resize Operations<br/>Maintain aspect ratio"]
    Resize --> Effects["Visual Effects<br/>Filters, blending"]
    Effects --> Output["Final SKBitmap"]
```

Sources: [FModel/Creator/Utils.cs:63-134](), [FModel/Creator/Utils.cs:136-154]()

### Key Utility Functions

| Function | Purpose | Input Types |
|----------|---------|-------------|
| `GetBitmap()` | Extract bitmaps from UE4 assets | `UTexture2D`, `UMaterialInstanceConstant`, `FSoftObjectPath` |
| `ResizeWithRatio()` | Scale images maintaining aspect ratio | `SKBitmap`, dimensions |
| `TryGetDisplayAsset()` | Finds the high-quality catalog image for an item | `UObject` |
| `RemoveHtmlTags()` | Cleans text for rendering | `string` |

Sources: [FModel/Creator/Utils.cs:63-89](), [FModel/Creator/Utils.cs:136-154](), [FModel/Creator/Utils.cs:44-61](), [FModel/Creator/Utils.cs:32-42]()

# Asset Creation System

The Asset Creation System represents FModel's comprehensive solution for generating visual representations of game assets through SkiaSharp-based 2D rendering, providing a factory-driven approach to create game-specific icons and preview images.

---

