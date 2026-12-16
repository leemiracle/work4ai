<!-- source: DeepWiki mcp.deepwiki.com · repo nexu-io/open-design · extra page Artifact Rendering & Export · fetched 2026-11-19 -->

# Artifact Rendering & Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/plugins/context-craft.ts](apps/daemon/src/plugins/context-craft.ts)
- [apps/daemon/src/plugins/gc.ts](apps/daemon/src/plugins/gc.ts)
- [apps/daemon/src/plugins/resolve-snapshot.ts](apps/daemon/src/plugins/resolve-snapshot.ts)
- [apps/daemon/src/plugins/snapshots.ts](apps/daemon/src/plugins/snapshots.ts)
- [apps/daemon/src/routes/project/index.ts](apps/daemon/src/routes/project/index.ts)
- [apps/daemon/tests/assemble-example-title-patterns.test.ts](apps/daemon/tests/assemble-example-title-patterns.test.ts)
- [apps/daemon/tests/plugins-asset-route.test.ts](apps/daemon/tests/plugins-asset-route.test.ts)
- [apps/daemon/tests/plugins-context-craft.test.ts](apps/daemon/tests/plugins-context-craft.test.ts)
- [apps/daemon/tests/plugins-dod-e2e.test.ts](apps/daemon/tests/plugins-dod-e2e.test.ts)
- [apps/daemon/tests/plugins-genui-spec-enrichment.test.ts](apps/daemon/tests/plugins-genui-spec-enrichment.test.ts)
- [apps/daemon/tests/plugins-preview-route.test.ts](apps/daemon/tests/plugins-preview-route.test.ts)
- [apps/daemon/tests/plugins-snapshot-gc.test.ts](apps/daemon/tests/plugins-snapshot-gc.test.ts)
- [apps/daemon/tests/plugins-snapshots.test.ts](apps/daemon/tests/plugins-snapshots.test.ts)
- [apps/daemon/tests/project-file-range.test.ts](apps/daemon/tests/project-file-range.test.ts)
- [apps/desktop/src/main/artifact-export.ts](apps/desktop/src/main/artifact-export.ts)
- [apps/desktop/src/main/deck-capture.ts](apps/desktop/src/main/deck-capture.ts)
- [apps/desktop/src/main/pdf-export.ts](apps/desktop/src/main/pdf-export.ts)
- [apps/desktop/tests/main/artifact-document-load-bound.test.ts](apps/desktop/tests/main/artifact-document-load-bound.test.ts)
- [apps/desktop/tests/main/base-href-precedence.test.ts](apps/desktop/tests/main/base-href-precedence.test.ts)
- [apps/desktop/tests/main/export-title-replacement-patterns.test.ts](apps/desktop/tests/main/export-title-replacement-patterns.test.ts)
- [apps/desktop/tests/main/pptx-cjk-typeface.test.ts](apps/desktop/tests/main/pptx-cjk-typeface.test.ts)
- [apps/desktop/tests/main/pptx-editable-fidelity.test.ts](apps/desktop/tests/main/pptx-editable-fidelity.test.ts)
- [apps/desktop/tests/main/pptx-layered-background.test.ts](apps/desktop/tests/main/pptx-layered-background.test.ts)
- [apps/desktop/tests/main/save-print-ready-document-as-pdf.test.ts](apps/desktop/tests/main/save-print-ready-document-as-pdf.test.ts)
- [apps/desktop/tests/main/scroll-stitch-geometry.test.ts](apps/desktop/tests/main/scroll-stitch-geometry.test.ts)
- [apps/web/src/analytics/export-error-code.ts](apps/web/src/analytics/export-error-code.ts)
- [apps/web/src/components/FileViewer.tsx](apps/web/src/components/FileViewer.tsx)
- [apps/web/src/components/GenUISurfaceRenderer.tsx](apps/web/src/components/GenUISurfaceRenderer.tsx)
- [apps/web/src/components/file-viewer-render-mode.ts](apps/web/src/components/file-viewer-render-mode.ts)
- [apps/web/src/index.css](apps/web/src/index.css)
- [apps/web/src/runtime/deck-thumbnail-parser.ts](apps/web/src/runtime/deck-thumbnail-parser.ts)
- [apps/web/src/runtime/exports.ts](apps/web/src/runtime/exports.ts)
- [apps/web/src/runtime/srcdoc.ts](apps/web/src/runtime/srcdoc.ts)
- [apps/web/tests/analytics/export-error-code.test.ts](apps/web/tests/analytics/export-error-code.test.ts)
- [apps/web/tests/components/FileViewer.srcdoc-reload-races.test.tsx](apps/web/tests/components/FileViewer.srcdoc-reload-races.test.tsx)
- [apps/web/tests/components/FileViewer.test.tsx](apps/web/tests/components/FileViewer.test.tsx)
- [apps/web/tests/components/GenUISurfaceRenderer.diff-review.test.tsx](apps/web/tests/components/GenUISurfaceRenderer.diff-review.test.tsx)
- [apps/web/tests/components/GenUISurfaceRenderer.schema-form.test.tsx](apps/web/tests/components/GenUISurfaceRenderer.schema-form.test.tsx)
- [apps/web/tests/components/file-viewer-render-mode.test.ts](apps/web/tests/components/file-viewer-render-mode.test.ts)
- [apps/web/tests/runtime/deck-thumbnail-parser.test.ts](apps/web/tests/runtime/deck-thumbnail-parser.test.ts)
- [apps/web/tests/runtime/exports.test.ts](apps/web/tests/runtime/exports.test.ts)
- [apps/web/tests/runtime/srcdoc-bridge-empty-targets.test.ts](apps/web/tests/runtime/srcdoc-bridge-empty-targets.test.ts)
- [apps/web/tests/runtime/srcdoc-deck-bridge-nested-slides.test.ts](apps/web/tests/runtime/srcdoc-deck-bridge-nested-slides.test.ts)
- [apps/web/tests/runtime/srcdoc-transport.test.ts](apps/web/tests/runtime/srcdoc-transport.test.ts)
- [apps/web/tests/runtime/srcdoc.test.ts](apps/web/tests/runtime/srcdoc.test.ts)
- [packages/contracts/src/plugins/apply.ts](packages/contracts/src/plugins/apply.ts)
- [packages/contracts/src/runtime/deck-stage-fallback.ts](packages/contracts/src/runtime/deck-stage-fallback.ts)
- [packages/contracts/tests/deck-stage-fallback.test.ts](packages/contracts/tests/deck-stage-fallback.test.ts)
- [plugins/_official/scenarios/od-default/open-design.json](plugins/_official/scenarios/od-default/open-design.json)

</details>



This page details the implementation of artifact rendering and export in Open Design (OD), covering `FileViewer` render-mode decisions, `buildSrcdoc` security and feature bridges, deck thumbnail parser, browser/desktop export pipelines (HTML, PDF, PPTX, ZIP), and Electron-based desktop capture.

---

## 1. Overview & Scope

The artifact subsystem governs how generated agent code transitions from raw text streams into interactive sandboxed previews, editable components, and exportable deliverables. Key responsibilities include:
- **Render Strategy Selection**: Deciding whether an HTML artifact loads via URL (`/api/projects/:id/raw/:file`) or inline (`srcdoc`).
- **Bridge Injection**: Wrapping HTML content with secure postMessage bridges for deck navigation, comments, inspect overrides, tweaks, and redirect-loop protection.
- **Thumbnail Optimization**: Parsing and rendering lightweight deck slide thumbnails without heavy iframe overhead.
- **Multi-Format Export**: Generating standalone HTML, ZIP bundles with `DESIGN-MANIFEST.json` and `DESIGN-HANDOFF.md`, PDF prints, and editable PPTX decks.

Sources: [apps/web/src/components/FileViewer.tsx:1-85](), [apps/web/src/components/file-viewer-render-mode.ts:1-25](), [apps/web/src/runtime/srcdoc.ts:1-110]()

---

## 2. FileViewer Render-Mode Decisions (URL-Load vs srcdoc)

The primary UI entry point for artifacts, `FileViewer` (`apps/web/src/components/FileViewer.tsx`), evaluates whether an HTML preview can be loaded directly from a URL or must be built inline via `srcdoc` [apps/web/src/components/FileViewer.tsx:73-84]().

### Render Strategy Comparison
1. **URL-load (`<iframe src="/api/projects/:id/raw/:file">`)**:
   - The browser fetches each `<script src>` or `<link href>` resource independently.
   - Preserves source maps, DevTools filenames, and browser HTTP caching.
   - Ideal for multi-file artifacts (e.g., React component trees with numerous `.jsx` modules).
2. **srcDoc inline (`<iframe srcdoc="...">`)**:
   - Constructs a self-contained document string via `buildSrcdoc` [apps/web/src/runtime/srcdoc.ts:1-72]().
   - Required when host-side instrumentation (such as deck navigation or comment markers) must execute before user scripts load.

### Heuristic Gating (`shouldUrlLoadHtmlPreview`)
The pure function `shouldUrlLoadHtmlPreview` in `apps/web/src/components/file-viewer-render-mode.ts` determines if URL-loading is permissible [apps/web/src/components/file-viewer-render-mode.ts:102-134](). It forces the `srcdoc` path when any disqualifying condition is present:

* **Deck Mode**: Decks require the `postMessage` slide navigation bridge (`isDeck: true`) [apps/web/src/components/file-viewer-render-mode.ts:104-104]().
* **Inspect Mode**: Live element tuning requires the selection bridge (`inspectMode: true`) [apps/web/src/components/file-viewer-render-mode.ts:109-109]().
* **Direct Edit & Comment Modes**: Interactive editing and comment pinning require host round-trip bindings (`editMode`, `commentMode`) [apps/web/src/components/file-viewer-render-mode.ts:105-108]().
* **Tweaks Palette**: Artifacts containing class-based tweaks templates (`hasTweaksTemplate`) need the initialization bridge (`tweaksBridge: true`) [apps/web/src/components/file-viewer-render-mode.ts:117-121]().
* **Security & Redirect Guards**: Artifacts requiring focus restraint (`needsFocusGuard`) or self-redirect loop mitigation (`needsRedirectGuard`) must use `srcdoc` unless the raw URL response injects matching server-side headers/guards [apps/web/src/components/file-viewer-render-mode.ts:123-128]().
* **Project Root Asset Refs**: Relative asset paths requiring normalization to project routes (`projectRootAssetRefs: true`) force `srcdoc` [apps/web/src/components/file-viewer-render-mode.ts:129-132]().

### Diagram: Render Decision Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["User Opens Artifact Preview"]
    end

    subgraph "Code Entity Space"
        FV["FileViewer apps/web/src/components/FileViewer.tsx"]
        SURL["shouldUrlLoadHtmlPreview apps/web/src/components/file-viewer-render-mode.ts"]
        BS["buildSrcdoc apps/web/src/runtime/srcdoc.ts"]
        RAW["Raw URL /api/projects/:id/raw/:file"]
    end

    NL1 --> FV
    FV --> SURL
    SURL -- "isDeck || commentMode || inspectMode || needsRedirectGuard" --> BS
    SURL -- "Plain Multi-File / React Prototype" --> RAW
```
Sources: [apps/web/src/components/FileViewer.tsx:73-84](), [apps/web/src/components/file-viewer-render-mode.ts:1-134](), [apps/web/tests/components/file-viewer-render-mode.test.ts:1-123]()

---

## 3. Sandboxed Iframe Rendering & buildSrcdoc Bridges

When `srcdoc` rendering is selected, `buildSrcdoc` (`apps/web/src/runtime/srcdoc.ts`) wraps HTML fragments in a secure execution shell and injects requested bridge scripts [apps/web/src/runtime/srcdoc.ts:1-110]().

### Security and Circuit Breakers
- **Redirect-Loop Guard**: Generated or edited artifacts occasionally include self-refreshing directives (`<meta http-equiv="refresh">`) or looping scripts that freeze the main thread (`nexu-io/open-design#710`) [apps/web/src/runtime/srcdoc.ts:111-134](). The injected guard uses `window.name` storage to count meta-refresh hops within a 4-second window (`PREVIEW_REDIRECT_GUARD_WINDOW_MS`, `PREVIEW_REDIRECT_GUARD_MAX_HOPS`) [apps/web/src/runtime/srcdoc.ts:39-43](). If exceeded, it triggers `buildRedirectLoopBlockedDoc` to park the iframe [apps/web/src/runtime/srcdoc.ts:125-133]().
- **Focus Guard**: Suppresses unsolicited focus-stealing methods (`window.focus()`) on initial load.

### Injected Feature Bridges
- **Deck Bridge**: Enables host-driven slide navigation via `postMessage` (`od:slide`) without requiring keyboard focus inside the iframe, responding with `od:slide-state` telemetry [apps/web/src/runtime/srcdoc.ts:9-17]().
- **Motion Freeze**: When `freezeMotion: true` is passed (used for thumbnail rails), CSS animations and transitions are forced to `0.001s` duration so documents immediately settle at their final keyframe state, preventing perpetual compositor rasterization [apps/web/src/runtime/srcdoc.ts:89-95]().
- **Snapshot Bridge**: Serializes computed styles into `foreignObject` SVGs for high-fidelity export and annotation screen captures [apps/web/tests/runtime/srcdoc.test.ts:143-151]().

### Diagram: srcdoc Bridge Injection

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL2["Secure Sandboxed Execution"]
    end

    subgraph "Code Entity Space"
        BSD["buildSrcdoc apps/web/src/runtime/srcdoc.ts"]
        RG["nextRedirectGuardState apps/web/src/runtime/srcdoc.ts"]
        DB["injectDeckStageFallback packages/contracts/src/runtime/deck-stage-fallback.ts"]
        SB["buildPreviewObservabilityBridge packages/contracts/src/runtime/preview-observability.ts"]
    end

    NL2 --> BSD
    BSD --> RG
    BSD --> DB
    BSD --> SB
```
Sources: [apps/web/src/runtime/srcdoc.ts:1-160](), [apps/web/tests/runtime/srcdoc.test.ts:32-166]()

---

## 4. Deck Thumbnail Parser

To populate presentation thumbnail rails efficiently without mounting expensive full-sized iframes for every slide, Open Design utilizes a static parser located in `apps/web/src/runtime/deck-thumbnail-parser.ts`.

### Extraction and Normalization
- **Static Extraction**: `parseDeckThumbnails` reads slide elements, inline styles, and stylesheets from the deck source [apps/web/src/runtime/deck-thumbnail-parser.ts:8-12]().
- **Style Scoping**: Rewrites `:root` selectors to `:host` and `body` rules to thumbnail container classes so styles render correctly inside shadow DOM components [apps/web/src/runtime/deck-thumbnail-parser.ts:48-50]().
- **Asset Absolutizing**: Relative `url()` and `src` attributes are absolutized against the project's base URL [apps/web/tests/runtime/deck-thumbnail-parser.test.ts:79-83]().
- **Font Lifting**: Extracts `@font-face` blocks and hoists them into the host document, as shadow boundaries otherwise isolate custom typefaces [apps/web/src/runtime/deck-thumbnail-parser.ts:51-53]().

Sources: [apps/web/src/runtime/deck-thumbnail-parser.ts:1-62](), [apps/web/tests/runtime/deck-thumbnail-parser.test.ts:32-120]()

---

## 5. Export Pipeline & Desktop Capture

The export architecture operates across both client-side browser logic (`apps/web/src/runtime/exports.ts`) and Electron desktop main process handlers (`apps/desktop/src/main/deck-capture.ts`).

### Client-Side Export Formats
| Format | Handler Function | Description |
| :--- | :--- | :--- |
| **HTML** | `exportAsHtml` / `exportProjectAsHtml` | Packages the artifact into a standalone `.html` download via Blob URLs or daemon export endpoints [apps/web/src/runtime/exports.ts:85-125](). |
| **PDF** | `exportAsPdf` / `exportProjectAsPdf` | Triggers browser print dialogs or delegates to the desktop host print engine [apps/web/src/runtime/exports.ts:20-28](). |
| **ZIP** | `exportProjectAsZip` | Bundles project files together with `DESIGN-MANIFEST.json` and `DESIGN-HANDOFF.md` [apps/web/src/runtime/exports.ts:40-42]() |
| **Markdown** | `exportAsMd` | Exports raw artifact source verbatim with a `.md` extension for LLM context ingestion [apps/web/src/runtime/exports.ts:7-11](). |

### Design Manifest Generation
The helper `buildDesignManifestContent` constructs a machine-readable JSON structure (`open-design.design-manifest.v1`) inventorying entry points, screen files, and stylesheets while excluding internal frame wrappers (`isFrameWrapperHtmlFile`) [apps/web/src/runtime/exports.ts:132-180]().

### Deck Image Capture & PPTX Export
For slide decks, `planDeckImageCapture` decides between viewport capture and off-screen rendering [apps/web/tests/runtime/exports.test.ts:31-71](). In the desktop application (`apps/desktop/src/main/deck-capture.ts`), editable PowerPoint (`.pptx`) exports are produced by injecting the vendored `dom-to-pptx` UMD bundle (`loadDomToPptxBundle`) into a hidden rendering window, fetching Google Font stylesheets with user-agent emulation (`fetchGoogleFontStylesheets`), and emitting slide assets via IPC [apps/desktop/src/main/deck-capture.ts:25-130]().

Sources: [apps/web/src/runtime/exports.ts:1-180](), [apps/desktop/src/main/deck-capture.ts:1-156](), [apps/web/tests/runtime/exports.test.ts:1-71]()

---

