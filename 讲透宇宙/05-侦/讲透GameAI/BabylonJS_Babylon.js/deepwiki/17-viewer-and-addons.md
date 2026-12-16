<!-- source: DeepWiki mcp.deepwiki.com · repo BabylonJS/Babylon.js · page 17 Viewer and Addons · fetched 2026-11-12 -->

# Viewer and Addons

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/public/@babylonjs/viewer/readme.md
- packages/public/@babylonjs/viewer/rollup.config.dist.esm.mjs
- packages/public/@babylonjs/viewer/rollup.config.lib.mjs
- packages/public/@babylonjs/viewer/tsconfig.build.lib.lite.json
- packages/tools/devHost/package.json
- packages/tools/devHost/tsconfig.build.json
- packages/tools/tests/test/visualization/ReferenceImages/viewer-default-clay-material.png
- packages/tools/viewer-configurator/src/components/babylonViewer/viewer.tsx
- packages/tools/viewer-configurator/src/components/configurator/configurator.tsx
- packages/tools/viewer-configurator/src/viewerService.tsx
- packages/tools/viewer/package.json
- packages/tools/viewer/src/full/viewerFactory.ts
- packages/tools/viewer/src/lite/index.ts
- packages/tools/viewer/src/lite/viewer.ts
- packages/tools/viewer/src/offscreenRenderingSuspension.ts
- packages/tools/viewer/src/viewerAnnotationElement.ts
- packages/tools/viewer/src/viewerBase.ts
- packages/tools/viewer/src/viewerElementBase.ts
- packages/tools/viewer/test/apps/web/index.html
- packages/tools/viewer/test/apps/web/test.html
- packages/tools/viewer/test/viewer.lite.test.ts
- packages/tools/viewer/tsconfig.viewer.json

</details>



This section provides a high-level overview of Babylon.js tools that facilitate embedding and interacting with 3D content, along with official addon packages that extend the engine’s capabilities. The main focus areas are the `@babylonjs/viewer` web component for declarative 3D visualization, the official addon packages offering specialized rendering and utility modules, and accessibility support tools.

---

## Babylon Viewer

The Babylon Viewer offers a web component named `<babylon-viewer>` that simplifies the integration of interactive 3D models into web pages using declarative attributes and JSON configurations. It is implemented using Lit for efficient rendering and supports advanced features such as hotspots, annotations, automated model loading, and environment configuration `[packages/tools/viewer/package.json:25-30]`, `[packages/tools/viewer/src/viewerAnnotationElement.ts:13-171]()`.

### Highlights
- **Web Components:**
  - The primary element is `<babylon-viewer>`, providing a fully featured 3D viewport and scene environment `[packages/tools/viewer/test/apps/web/index.html:82-116]()`.
  - `<babylon-viewer-annotation>` supports binding HTML elements as annotations fixed to 3D hotspots, updated live to stay in sync with the 3D scene projection `[packages/tools/viewer/src/viewerAnnotationElement.ts:13-171]()`.
- **Hotspots & Annotations:**
  - Hotspots can be surface-based (attached to mesh triangles) or world-space points `[packages/tools/viewer/test/apps/web/index.html:88-115]()`.
  - Easy to define and manage via JSON attributes on the viewer or programmatically `[packages/tools/viewer/test/apps/web/index.html:88-115]()`.
  - The annotation elements track projection transformations and visibility states to keep overlays positioned correctly on screen `[packages/tools/viewer/src/viewerAnnotationElement.ts:108-125]()`.
- **Configuration & UI Helpers:**
  - A React-based configurator tool provides a GUI interface for adjusting viewer settings such as environment lighting, shadows, and hotspots, generating configuration JSON for the viewer `[packages/tools/viewer-configurator/src/components/configurator/configurator.tsx:50-74]()`.

### Diagram: Natural Language Space to Code Entity Space for Babylon Viewer

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    NL_Viewer[""Babylon Viewer Web Component""]
    NL_Annotation[""Viewer Annotation Overlay""]
    NL_Config[""Viewer Configurator Tool""]
  end

  subgraph "CodeEntitySpace"
    CE_ViewerElement[""ViewerElement (viewerBase.ts / viewer.ts)""]
    CE_AnnotationElement[""HTML3DAnnotationElement (viewerAnnotationElement.ts)""]
    CE_Configurator[""Configurator (configurator.tsx)""]
    CE_Scene[""Scene / SceneContext""]
  end

  NL_Viewer --> CE_ViewerElement
  NL_Annotation --> CE_AnnotationElement
  NL_Config --> CE_Configurator
  CE_ViewerElement --> CE_Scene
  CE_AnnotationElement -- "queryHotSpot()" --> CE_ViewerElement
```

Sources: `[packages/tools/viewer/package.json:25-30]()`, `[packages/tools/viewer/src/viewerAnnotationElement.ts:13-171]()`, `[packages/tools/viewer/test/apps/web/index.html:82-116]()`, `[packages/tools/viewer-configurator/src/components/configurator/configurator.tsx:50-74]()`

For detailed documentation and usage, see [Babylon Viewer](#17.1).

---

## Official Addons

Babylon.js offers a set of official addons under packages such as `@babylonjs/addons` and `@dev/addons` that extend rendering features and utilities beyond the core engine `[packages/tools/devHost/package.json:17]()`:

### Notable Addons
- **Atmosphere Rendering:** A physically based atmospheric scattering system simulating real-world sky and aerial effects using GPU-generated Look-Up Tables (LUTs) and PBR material plugins.
- **HtmlMesh:** Enables embedding and interactive 3D transformation of HTML elements as part of the 3D scene.
- **MSDF Text Rendering:** Provides crisp and scalable text rendering in 3D using Multi-Channel Signed Distance Field techniques.
- **Navigation and Crowd Simulation:** Adds pathfinding capabilities and manages agent-based crowd simulation for scene interactions.

### Diagram: Natural Language Space to Code Entity Space for Official Addons

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    NL_Atmosphere[""Atmosphere Rendering Addon""]
    NL_HtmlMesh[""HtmlMesh Embedding Addon""]
    NL_MsdfText[""MSDF Text Rendering Addon""]
    NL_NavCrowd[""Navigation and Crowd Addon""]
  end

  subgraph "CodeEntitySpace"
    CE_Atmosphere[""Atmosphere (atmosphere.ts)""]
    CE_HtmlMesh[""HtmlMesh (htmlMesh.ts)""]
    CE_Msdf[""MSDFText (msdfText.ts)""]
    CE_Navigation[""NavigationPlugin (navigation.ts)""]
  end

  NL_Atmosphere --> CE_Atmosphere
  NL_HtmlMesh --> CE_HtmlMesh
  NL_MsdfText --> CE_Msdf
  NL_NavCrowd --> CE_Navigation
```

Sources: `[packages/tools/devHost/package.json:17]()`

For in-depth details about each addon, see [Official Addons](#17.2).

---

## Accessibility and LottiePlayer

Babylon.js includes advanced tools aimed at accessibility and animation integration:

- **Accessibility Package (`@babylonjs/accessibility`):** Implements an HTML twin system that mirrors the 3D scene graph in DOM elements, enabling screen reader access and enhanced user interaction for 3D content `[packages/tools/devHost/package.json:25]()`.
- **LottiePlayer (Experimental):** Allows embedding and playback of Lottie vector animations inside Babylon.js scenes.

These tools complement the viewer and addons by improving usability and UI animation capabilities.

For more information, see [Accessibility and LottiePlayer](#17.3).

---

**Sources:**
- `[packages/tools/viewer/package.json:25-30]()`
- `[packages/tools/viewer/src/viewerAnnotationElement.ts:13-171]()`
- `[packages/tools/viewer/test/apps/web/index.html:82-116]()`
- `[packages/tools/viewer-configurator/src/components/configurator/configurator.tsx:50-74]()`
- `[packages/tools/devHost/package.json:17]()`
- `[packages/tools/devHost/package.json:25]()`

---

