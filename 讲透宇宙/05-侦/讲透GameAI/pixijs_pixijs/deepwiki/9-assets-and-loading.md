<!-- source: DeepWiki mcp.deepwiki.com · repo pixijs/pixijs · page 9 Assets and Loading · fetched 2026-11-12 -->

# Assets and Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/assets/Assets.ts
- src/assets/__tests__/Assets.test.ts
- src/assets/__tests__/bundle.test.ts
- src/assets/loader/Loader.ts
- src/assets/loader/parsers/textures/utils/createTexture.ts
- src/assets/resolver/Resolver.ts
- src/assets/resolver/__tests__/Resolver.test.ts
- src/assets/types.ts
- src/compressed-textures/ktx2/worker/ktx.worker.ts
- src/compressed-textures/ktx2/worker/loadKTX2onWorker.ts
- src/scene/text-bitmap/init.ts

</details>



The Assets system in PixiJS is a unified, promise-based pipeline for discovering, resolving, loading, and caching resources. It replaces the legacy `Loader` from earlier versions with a more robust architecture that handles complex asset dependencies (like spritesheets and fonts), automatic format detection (AVIF, WebP), and URL aliasing.

## System Architecture

The asset management lifecycle is divided into four primary stages:
1.  **Discovery (Manifest)**: Defining what assets exist and their metadata.
2.  **Resolution (Resolver)**: Mapping abstract aliases (e.g., `"hero-run"`) to concrete URLs based on device capabilities (e.g., `"hero@2x.webp"`).
3.  **Loading (Loader)**: Fetching raw data and parsing it into usable PixiJS objects (Textures, Fonts, etc.).
4.  **Storage (Cache)**: Keeping loaded assets in memory for instant retrieval.

### Natural Language to Code Entity Mapping

The following diagram maps high-level asset concepts to their corresponding classes and interfaces in the codebase.

| Concept | Code Entity | Role |
| :--- | :--- | :--- |
| **Main API** | `Assets` [src/assets/Assets.ts:81]() | The static entry point for all asset operations. |
| **URL Resolver** | `Resolver` [src/assets/resolver/Resolver.ts:78]() | Handles alias mapping and format/resolution selection. |
| **Pipeline** | `Loader` [src/assets/loader/Loader.ts:111]() | Manages the asynchronous fetching and parsing queue. |
| **Storage** | `Cache` [src/assets/cache/Cache.ts:205]() | Singleton for storing and retrieving loaded objects. |
| **Definition** | `UnresolvedAsset` [src/assets/types.ts:241]() | The structure used to define an asset before resolution. |

### Asset Lifecycle Flow

This diagram illustrates how a request for an asset moves through the system components.

```mermaid
graph TD
    User["User Code: Assets.load('alias')"] --> Assets["Assets (Static Class)"]
    Assets --> Resolver["Resolver.resolve('alias')"]
    Resolver --> Selection["Format/Resolution Selection"]
    Selection --> Resolved["ResolvedAsset Object"]
    Resolved --> Loader["Loader.load(ResolvedAsset)"]
    Loader --> Parsers["LoaderParsers (e.g., loadTextures)"]
    Parsers --> Result["PixiJS Object (Texture/Font)"]
    Result --> Cache["Cache.set(alias, Result)"]
    Cache --> UserReturn["Promise Resolves"]
```

**Sources:**
- [src/assets/Assets.ts:33-156]()
- [src/assets/resolver/Resolver.ts:44-77]()
- [src/assets/loader/Loader.ts:101-110]()
- [src/assets/cache/Cache.ts:156-205]()

## Assets API and Loader

The `Assets` class is the high-level controller that orchestrates the `Loader`, `Resolver`, and `Cache`. It provides a simplified interface for initializing the system with a manifest and loading bundles of assets.

*   **Initialization**: `Assets.init()` configures the `basePath`, `manifest`, and `texturePreference` (e.g., preferring WebP over PNG) [src/assets/Assets.ts:81-179]().
*   **Resolution**: The `Resolver` uses rules to decide which specific file to load. It supports retina prefixes (e.g., `@2x`) and format variations defined via glob-like patterns in the `UnresolvedAsset` [src/assets/resolver/Resolver.ts:85-162]().
*   **The Loader Pipeline**: The `Loader` maintains a `promiseCache` to ensure that the same URL is never loaded twice simultaneously [src/assets/loader/Loader.ts:171-190](). It uses a system of `LoaderParser` objects to handle different file types.

For details, see [Assets API and Loader](#9.1).

**Sources:**
- [src/assets/Assets.ts:1-200]()
- [src/assets/resolver/Resolver.ts:1-120]()
- [src/assets/loader/Loader.ts:111-171]()

## Asset Parsers and Spritesheets

The power of the loading system lies in its extensibility through `LoaderParser` implementations. These parsers detect if they can handle a specific asset and then transform the raw response into a PixiJS resource.

### Core Parsers
*   **Textures**: Handled by `loadTextures` and `loadVideoTextures`, creating `TextureSource` and `Texture` objects [src/assets/Assets.ts:19-20]().
*   **Fonts**: `loadWebFont` manages the loading of `.ttf`, `.woff`, and `.woff2` files using the browser's FontFace API [src/assets/loader/parsers/loadWebFont.ts:144-160]().
*   **Spritesheets**: The `spritesheetAsset` extension parses JSON atlas data, loads the associated image, and generates multiple `Texture` objects from a single source [src/spritesheet/spritesheetAsset.ts:84-149]().

### Animated Assets
PixiJS supports complex animated assets through specialized classes:
*   **Spritesheets**: The `Spritesheet` class provides access to `textures` and `animations` defined in the JSON [src/spritesheet/Spritesheet.ts:215-230]().
*   **AnimatedSprite**: A display object that plays sequences of textures, often sourced from a `Spritesheet` [src/scene/sprite-animated/AnimatedSprite.ts:60-201]().
*   **GIFs**: Supported via the `GifSprite` and `GifSource` classes, allowing direct playback of animated GIF files [src/gif/GifSprite.ts:223-240]().

For details, see [Asset Parsers and Spritesheets](#9.2).

**Sources:**
- [src/assets/loader/parsers/loadWebFont.ts:13-62]()
- [src/spritesheet/Spritesheet.ts:14-93]()
- [src/spritesheet/spritesheetAsset.ts:118-149]()
- [src/scene/sprite-animated/AnimatedSprite.ts:9-59]()
- [src/gif/GifSprite.ts:49-184]()

## Cache System

The `Cache` is a singleton that stores loaded assets by their aliases. It is "parser-aware," meaning that when a complex asset like a `Spritesheet` is cached, the cache can automatically index the individual textures within that sheet so they can be retrieved by their own names [src/assets/cache/Cache.ts:156-163]().

*   **Key Mapping**: `Cache` maintains a mapping between user-provided aliases and the actual cached keys [src/assets/cache/Cache.ts:12-15]().
*   **Retrieval**: `Assets.get(alias)` is the standard way to pull an asset from the cache [src/assets/cache/Cache.ts:37-49]().

**Sources:**
- [src/assets/cache/Cache.ts:7-153]()
- [src/assets/cache/Cache.ts:205]()

---

