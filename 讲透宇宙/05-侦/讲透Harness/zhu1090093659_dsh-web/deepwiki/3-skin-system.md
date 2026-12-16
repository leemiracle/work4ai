<!-- source: DeepWiki mcp.deepwiki.com · repo zhu1090093659/dsh-web · page 3 Skin System · fetched 2026-11-13 -->

# Skin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/archive/evidence/skin-webgl-topic-overlay-fixed.png](docs/archive/evidence/skin-webgl-topic-overlay-fixed.png)
- [packages/skins/skin-center/README.i18n.yaml](packages/skins/skin-center/README.i18n.yaml)
- [packages/skins/skin-center/README.md](packages/skins/skin-center/README.md)
- [packages/skins/skin-center/README.zh.md](packages/skins/skin-center/README.zh.md)
- [packages/skins/skin-center/lib/client.js](packages/skins/skin-center/lib/client.js)
- [packages/skins/skin-center/lib/client.js.map](packages/skins/skin-center/lib/client.js.map)
- [packages/skins/skin-center/lib/index.js](packages/skins/skin-center/lib/index.js)
- [packages/skins/skin-center/src/client/SkinCenter.tsx](packages/skins/skin-center/src/client/SkinCenter.tsx)
- [packages/skins/skin-center/src/client/WallpaperPanel.tsx](packages/skins/skin-center/src/client/WallpaperPanel.tsx)
- [packages/skins/skin-center/src/client/background.ts](packages/skins/skin-center/src/client/background.ts)
- [packages/skins/skin-center/src/client/index.ts](packages/skins/skin-center/src/client/index.ts)
- [packages/skins/skin-center/src/client/locales.ts](packages/skins/skin-center/src/client/locales.ts)
- [packages/skins/skin-center/src/client/runtime/backdrop-scene.ts](packages/skins/skin-center/src/client/runtime/backdrop-scene.ts)
- [packages/skins/skin-center/src/client/skin-center.module.css](packages/skins/skin-center/src/client/skin-center.module.css)
- [packages/skins/skin-center/src/client/wallpaper.ts](packages/skins/skin-center/src/client/wallpaper.ts)
- [packages/skins/skin-center/src/index.ts](packages/skins/skin-center/src/index.ts)
- [packages/skins/skin-center/src/macos-library.ts](packages/skins/skin-center/src/macos-library.ts)
- [packages/skins/skin-center/src/pkg-extract.ts](packages/skins/skin-center/src/pkg-extract.ts)
- [packages/skins/skin-center/src/we-library.ts](packages/skins/skin-center/src/we-library.ts)
- [packages/skins/skin-center/src/we-player-source.ts](packages/skins/skin-center/src/we-player-source.ts)
- [packages/skins/skin-center/src/we-routes.ts](packages/skins/skin-center/src/we-routes.ts)
- [packages/skins/skin-center/tests/background.spec.ts](packages/skins/skin-center/tests/background.spec.ts)
- [packages/skins/skin-center/tests/macos-library.spec.ts](packages/skins/skin-center/tests/macos-library.spec.ts)
- [packages/skins/skin-center/tests/pkg-extract.spec.ts](packages/skins/skin-center/tests/pkg-extract.spec.ts)
- [packages/skins/skin-center/tests/skin-center-custom-theme.spec.tsx](packages/skins/skin-center/tests/skin-center-custom-theme.spec.tsx)
- [packages/skins/skin-center/tests/wallpaper-panel.spec.tsx](packages/skins/skin-center/tests/wallpaper-panel.spec.tsx)
- [packages/skins/skin-center/tests/wallpaper.spec.ts](packages/skins/skin-center/tests/wallpaper.spec.ts)
- [packages/skins/skin-center/tests/we-library.spec.ts](packages/skins/skin-center/tests/we-library.spec.ts)
- [packages/skins/skin-center/tests/we-player.spec.ts](packages/skins/skin-center/tests/we-player.spec.ts)
- [packages/skins/skin-center/tests/we-routes.spec.ts](packages/skins/skin-center/tests/we-routes.spec.ts)

</details>



The Skin System in DSH Web provides comprehensive visual theming capabilities through the Skin Center plugin. This page offers a high-level overview of how skins are structured, managed, and rendered, along with integration points for advanced theming like Wallpaper Engine. Detailed information on each sub-topic can be found in the linked child pages.

## Skin Center Plugin Overview

The `@linxin666/dsh-client-ui-skin-center` plugin, identified as `ui-skin-center` in Cordis, is the central component for managing and applying visual themes. It provides a user interface within the DSH Web settings, allowing users to browse, preview, and apply skins. Skins themselves are pure asset directories, decoupled from the Cordis plugin system, and adhere to a specific contract defined in `contracts/`. The Skin Center handles all interactions with these skin assets, including loading, rendering, and atomic switching. [packages/skins/skin-center/README.md:1-5]()

The Skin Center supports both official default skins and user-installed skins. It also features a "Custom theme" option, allowing users to personalize colors within an audited token allowlist. [packages/skins/skin-center/README.md:7-8]()

## Skin Format and Theming Pipeline

A DSH skin is a directory containing `skin.json` (for metadata), `skin.css` (for L1 token remaps and L2 semantic selectors), optional `patches.css` (for L3 free selectors), optional `hooks.mjs` (for trusted escape hatches), and `assets/` and `preview/` directories. [packages/skins/skin-center/README.md:11]()

The theming pipeline involves several layers of CSS application and semantic attribute mapping:
- **L1 (Design Tokens):** Remaps official `--dsw-*` design tokens.
- **L2 (Semantic Attributes):** Styles elements based on semantic attributes like `data-dsh-surface`, `data-dsh-part`, and `data-dsh-plugin`. A compatibility adapter (`src/client/runtime/semantic-adapter.ts`) applies these attributes to the official shell DOM.
- **L3 (Patches):** Allows for arbitrary CSS selectors at the skin author's risk. [packages/skins/skin-center/README.md:12]()

All CSS undergoes a safety transformation (`src/core/css-safety/transform.ts`) to ensure selectors are scoped under `html[data-dsh-skin]` and to prevent malicious imports or remote URLs. [packages/skins/skin-center/README.md:11]()

### Skin Theming Pipeline
```mermaid
graph TD
    A["Skin Authoring"] --> B["skin.json, skin.css, patches.css, hooks.mjs, assets/"]
    B --> C["CSS Safety Transform (src/core/css-safety/transform.ts)"]
    C --> D["L1: Design Token Remaps (--dsw-*)"]
    C --> E["L2: Semantic Attribute Styling (data-dsh-surface, data-dsh-part)"]
    E --> F["Semantic Adapter (src/client/runtime/semantic-adapter.ts)"]
    F --> G["Official Shell DOM"]
    C --> H["L3: Free Selectors (patches.css)"]
    G --> I["Rendered UI"]
    H --> I
    D --> I
```
Sources: [packages/skins/skin-center/README.md:11-12]()

## Skin Runtime & Atomic Switching

The Skin Center utilizes an atomic switch engine (`src/client/runtime/skin-controller.ts`) for applying and previewing skins. This engine ensures that switching skins is a seamless process without requiring a page reload or modification of `cordis.patch.yml`. When a skin is activated (either for try-on or permanent application), the system fetches its stylesheet, installs it along with any background media and optional hooks, and then sets the `html[data-dsh-skin="<id>"]` attribute. The previous skin's activation is then disposed of. [packages/skins/skin-center/README.md:9]()

For details, see [Skin Runtime & Atomic Switching](#3.1).

## Skin Center Host APIs & Repository

The host-side of the Skin Center provides APIs for managing the skin catalog and handling persistence. This includes routes for retrieving the inventory of available skins, managing the active skin state, and handling legacy migrations. The system also includes a mechanism for resolving skins from the `$DSH_HOME/skins/<id>/` directory and merging them with built-in skins. [packages/skins/skin-center/README.md:7]()

For details, see [Skin Center Host APIs & Repository](#3.2).

## Skin Authoring, CSS Safety & Built-in Skins

Skin authors define their themes using a specific file structure and CSS conventions. The `dsh-skin` CLI tool assists in this process. A critical aspect of skin authoring is CSS safety, enforced by a transformation pipeline that scopes all selectors and restricts dangerous constructs. The system also defines a "semantic attribute contract" to ensure consistent theming across different UI components. DSH Web includes several built-in skins, such as Mint, Miku, and Blue Fantasy, which serve as examples and provide default theming options. [packages/skins/skin-center/README.md:11-12]()

For details, see [Skin Authoring, CSS Safety & Built-in Skins](#3.3).

## Wallpaper Engine Integration

The Skin Center integrates with Wallpaper Engine, allowing users to use their local Wallpaper Engine library as the DSH Web GUI backdrop. The host component (`src/we-library.ts` and `src/we-routes.ts`) discovers Wallpaper Engine installations, scans projects, and serves media, previews, and web-wallpaper files through dedicated API routes (`/api/skin-center/we/*`). This integration supports various wallpaper types, including video, web, and scene wallpapers, with options for live rendering or static frames. [packages/skins/skin-center/README.md:15]()

### Wallpaper Engine Integration Overview
```mermaid
graph TD
    A["User's Wallpaper Engine Library"] --> B["Host Component (src/we-library.ts)"]
    B --> C["Scan Projects & Workshop Content"]
    C --> D["Host API Routes (src/we-routes.ts)"]
    D -- "/api/skin-center/we/inventory" --> E["Client-side WallpaperPanel (src/client/WallpaperPanel.tsx)"]
    D -- "/api/skin-center/we/media/<token>" --> E
    D -- "/api/skin-center/we/preview/<token>" --> E
    D -- "/api/skin-center/we/web/<token>/<path>" --> E
    D -- "/api/skin-center/we/scene-frame/<token>" --> E
    E --> F["WallpaperController (src/client/wallpaper.ts)"]
    F --> G["Rendered Wallpaper Backdrop"]
    H["PKG/TEX Extraction (src/pkg-extract.ts)"] --> D
```
Sources: [packages/skins/skin-center/README.md:15](), [packages/skins/skin-center/src/we-routes.ts:1-36](), [packages/skins/skin-center/src/client/wallpaper.ts:1-24](), [packages/skins/skin-center/src/pkg-extract.ts:1-38]()

For details, see [Wallpaper Engine Integration](#3.4).

---

