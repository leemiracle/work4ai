<!-- source: DeepWiki mcp.deepwiki.com · repo chuspeeism/dashi-ppt-skill · page 3 Theme System · fetched 2026-11-19 -->

# Theme System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/dashi-ppt/README.md](skills/dashi-ppt/README.md)
- [skills/dashi-ppt/project/layout-manifest.json](skills/dashi-ppt/project/layout-manifest.json)
- [skills/dashi-ppt/project/src/components/themes/generated-metadata.js](skills/dashi-ppt/project/src/components/themes/generated-metadata.js)

</details>



The Theme System in `dashi-ppt` provides a structured library of 12 distinct visual styles, ranging from technical "code" aesthetics to high-end "magazine" layouts [skills/dashi-ppt/README.md:36-51](). Each theme is more than just a stylesheet; it is a collection of React-based slide templates (layouts) with defined prop contracts, metadata for agent selection, and a specialized build pipeline that bundles them for the browser runtime.

### Visual Themes Overview

The system includes 12 theme packs (`theme01` through `theme12`), totaling over 900 unique slide layouts [skills/dashi-ppt/project/src/components/themes/generated-metadata.js:1-122](). Each theme targets specific scenarios and audiences:

| Theme ID | Name | Target Scenario | Page Count |
| :--- | :--- | :--- | :--- |
| `theme01` | 轻拟态风 | Product intros, corporate reports | 84 |
| `theme03` | 深浅代码风 | Technical solutions, architecture | 77 |
| `theme05` | 色谱图表风 | Data reports, market analysis | 94 |
| `theme09` | 深蓝杂志风 | Brand stories, interviews | 111 |

For a full list of themes and their specific metadata, see **[Theme Catalogue & Metadata (#3.1)]()**.

### Natural Language to Code Entity Mapping

The Theme System bridges the gap between an agent's high-level intent (e.g., "Make it look professional for investors") and specific React components via the `layout-manifest.json`.

**Intent Translation Flow:**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent Intent (Scenario/Audience)"] --> B["Theme Selection"]
        C["Slide Content (Role/Keywords)"] --> D["Layout Selection"]
    end

    subgraph "Code Entity Space"
        B -- "matches" --> E["GENERATED_THEME_PACKS"]
        D -- "queries" --> F["layout-manifest.json"]
        F -- "resolves to" --> G["Layout Key (e.g., theme01_page001)"]
        G -- "renders" --> H["React Component (THEME01-001)"]
    end
```
Sources: [skills/dashi-ppt/project/src/components/themes/generated-metadata.js:1-122](), [skills/dashi-ppt/project/layout-manifest.json:91-100]()

### The Layout Registry

The `layout-manifest.json` serves as the central registry for the entire system [skills/dashi-ppt/project/layout-manifest.json:1](). It maps semantic "slots" (e.g., `cover-editorial`, `chart-bar`) to specific theme pages and defines `countArrayBindings` [skills/dashi-ppt/project/layout-manifest.json:3-90](). These bindings ensure that if an agent provides 3 items in a list, the UI controls (like `metaCount`) are automatically updated to match the data length [skills/dashi-ppt/project/layout-manifest.json:178-198]().

For details on the selection logic and reproducibility, see **[Layout Manifest & Layout Query (#3.2)]()**.

### Runtime and Build Pipeline

Themes are authored as standard React components but are consumed as pre-bundled assets. This separation allows the core skill to remain lightweight while the preview server serves heavy visual assets.

**Build and Delivery Pipeline:**
```mermaid
graph LR
    subgraph "Build Time (esbuild)"
        A["Theme Source (JSX/CSS)"] --> B["themeNN.module.mjs (ESM)"]
        A --> C["imported-theme-runtime.themeNN.js (IIFE)"]
    end

    subgraph "Runtime (Browser)"
        D["client-runtime.jsx"] -- "dynamic import" --> B
        E["HTML Template"] -- "script tag" --> C
        B --> F["React Hydration"]
    end
```
Sources: [skills/dashi-ppt/project/src/components/themes/generated-metadata.js:124-248](), [skills/dashi-ppt/project/layout-manifest.json:92-98]()

The build system uses `esbuild` to generate both ESM modules for the React hydration layer and IIFE bundles for direct browser inclusion. This ensures that visual styles are consistent between the static HTML export and the interactive preview.

For technical details on the bundling process, see **[Theme Runtime Build System (#3.3)]()**.

### Child Pages
*   **[Theme Catalogue & Metadata](#3.1)**: Detailed breakdown of all 12 themes, metadata generation, and target use cases.
*   **[Layout Manifest & Layout Query](#3.2)**: Deep dive into the registry, `layout:query` mechanics, and the `randomSeed` system.
*   **[Theme Runtime Build System](#3.3)**: Technical architecture of the bundling pipeline and how themes are loaded at runtime.

Sources: [skills/dashi-ppt/README.md:34-51](), [skills/dashi-ppt/project/src/components/themes/generated-metadata.js:1-122](), [skills/dashi-ppt/project/layout-manifest.json:1-202]()

---

