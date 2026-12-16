<!-- source: DeepWiki mcp.deepwiki.com · repo chrismaltby/gb-studio · page 5 Asset Systems · fetched 2026-11-12 -->

# Asset Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/lib/helpers/pngSize.ts
- src/lib/project/assets.ts
- src/lib/project/loadAvatarData.ts
- src/lib/project/loadBackgroundData.ts
- src/lib/project/loadEmoteData.ts
- src/lib/project/loadFontData.ts
- src/lib/project/loadMusicData.ts
- src/lib/project/loadSoundData.ts
- src/lib/project/loadSpriteData.ts
- src/lib/project/loadTilesetData.ts
- test/lib/helpers/pngSize.test.ts

</details>



The asset systems in GB Studio provide the foundation for managing and editing various game resources such as graphics, music, sound effects, fonts, and color palettes. These systems handle importing, editing, storing, and compiling assets for use in Game Boy games.

## Overview

GB Studio's asset systems are designed to work within the technical constraints of the Game Boy hardware while providing modern editing tools. The asset framework encompasses:

- **Visual assets**: Backgrounds, tilesets, sprites, UI elements
- **Audio assets**: Music tracks, sound effects
- **Typography**: Fonts and character mappings
- **Color management**: Palettes for both DMG (original Game Boy) and CGB (Game Boy Color) modes

The following diagram shows the relationship between the various asset types in GB Studio:

```mermaid
graph TD
    subgraph "AssetTypes"
        Backgrounds["Backgrounds"]
        Sprites["Sprites"]
        Music["Music"]
        Sound["Sound Effects"]
        Fonts["Fonts"]
        Palettes["Palettes"]
        Emotes["Emotes"]
        Avatars["Avatars"]
        Tilesets["Tilesets"]
    end

    subgraph "AssetManagement"
        AssetStorage["Asset Storage\n(Files + Project Data)"]
        AssetEditors["Asset Editors\n(SpriteEditor, MusicEditor, etc.)"]
        AssetCompilers["Asset Compilers"]
    end

    subgraph "GameIntegration"
        GameData["Game Data"]
        GBVM["GBVM Runtime"]
    end

    Backgrounds --> AssetStorage
    Sprites --> AssetStorage
    Music --> AssetStorage
    Sound --> AssetStorage
    Fonts --> AssetStorage
    Palettes --> AssetStorage
    Emotes --> AssetStorage
    Avatars --> AssetStorage
    Tilesets --> AssetStorage

    AssetStorage --> AssetEditors
    AssetEditors --> AssetStorage
    AssetStorage --> AssetCompilers
    AssetCompilers --> GameData
    GameData --> GBVM
```

Sources: 
- [src/lib/project/loadFontData.ts:14-92]()
- [src/lib/project/loadSpriteData.ts:16-77]()
- [src/lib/project/loadBackgroundData.ts:16-60]()
- [src/lib/project/loadSoundData.ts:28-53]()

## Asset Data Structures

All assets in GB Studio follow a common structure pattern with specialized fields for each asset type. Assets are defined as TypeScript interfaces and have counterpart resource types for serialization. Asset loaders inspect filesystem paths, parse file headers (such as PNG dimensions via `pngSize`), and load companion `.gbsres` metadata using `getAssetResource` [src/lib/project/assets.ts:112-124]().

The core asset types and their key properties are:

### Visual Assets

| Asset Type | Description | Key Properties | Loader File |
|------------|-------------|----------------|-------------|
| Background | Game scenes and environment | `width`, `height`, `tileColors`, `filename` | [src/lib/project/loadBackgroundData.ts:16-60]() |
| Tileset | Reusable graphical tiles | `width`, `height`, `filename` | [src/lib/project/loadTilesetData.ts:16-54]() |
| Sprite | Animated characters/objects | `states`, `animations`, `frames`, `tiles` | [src/lib/project/loadSpriteData.ts:16-77]() |
| Emote | Small emotion indicators | `width`, `height`, `filename` | [src/lib/project/loadEmoteData.ts:12-39]() |
| Avatar | Character portraits | `width`, `height`, `filename` | [src/lib/project/loadAvatarData.ts:15-40]() |

### Audio Assets

| Asset Type | Description | Key Properties | Loader File |
|------------|-------------|----------------|-------------|
| Music | Background music tracks | `filename`, `settings`, `type` | [src/lib/project/loadMusicData.ts:11-32]() |
| Sound | Sound effects | `filename`, `type`, `numEffects` | [src/lib/project/loadSoundData.ts:28-53]() |

### Typography and Color

| Asset Type | Description | Key Properties | Loader File |
|------------|-------------|----------------|-------------|
| Font | Character sets | `width`, `height`, `filename`, `mapping`, `table` | [src/lib/project/loadFontData.ts:14-92]() |
| Palette | Color sets | `colors` (4-color array) | [src/lib/project/assets.ts:112-124]() |

Sources:
- [src/lib/project/loadFontData.ts:14-92]()
- [src/lib/project/loadSpriteData.ts:16-77]()
- [src/lib/project/loadBackgroundData.ts:16-60]()
- [src/lib/project/loadSoundData.ts:28-53]()
- [src/lib/project/loadAvatarData.ts:15-40]()
- [src/lib/project/loadTilesetData.ts:16-54]()
- [src/lib/project/loadMusicData.ts:11-32]()
- [src/lib/project/loadEmoteData.ts:12-39]()
- [src/lib/project/assets.ts:112-124]()

## Asset Loading & Sub-Topics

As a parent page, this section outlines the major subsystems governing assets. For deep technical details, implementations, and workflow guides, consult the respective child pages:

- **[Music Editor](#5.1)** — Learn about the tracker and piano roll music editor, tracker state/document slices, instruments, and UGE/MOD file handling as well as audio emulation.
- **[Sound Effects](#5.2)** — Explore sound effect asset loading and compilation across formats like FXHammer (`.sav`), VGM/VGZ, and WAV files.
- **[Backgrounds & Tilesets](#5.3)** — Review background and tileset image parsing, tile data helpers, validation rules, and dimension checks via `pngSize` [src/lib/helpers/pngSize.ts:43-70]().
- **[Palettes & Color](#5.4)** — Understand color management, DMG/CGB/SGB color modes, custom palette pickers, and Redux reducers for color data.
- **[Asset Loading Pipeline](#5.5)** — Examine directory globbing, file watchers, asset type inference (`potentialAssetFolders` in [src/lib/project/assets.ts:12-110]()), and asynchronous loaders for all asset classes.

Sources:
- [src/lib/project/assets.ts:12-124]()
- [src/lib/helpers/pngSize.ts:43-70]()
- [src/lib/project/loadFontData.ts:94-114]()
- [src/lib/project/loadSpriteData.ts:79-97]()

---

