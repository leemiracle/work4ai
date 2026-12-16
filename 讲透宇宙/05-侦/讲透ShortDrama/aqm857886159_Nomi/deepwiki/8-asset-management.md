<!-- source: DeepWiki mcp.deepwiki.com · repo aqm857886159/Nomi · page 8 Asset Management · fetched 2026-11-12 -->

# Asset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture/module-ownership-map.md
- docs/fixes/2026-09-02-archetype-video-registry-derivation.root-cause.json
- docs/fixes/2026-09-02-runway-reference-endpoint-drift.root-cause.json
- docs/fixes/2026-09-26-asset-name-keeps-extension.root-cause.json
- docs/fixes/2026-09-27-reference-image-markup-false-positive.root-cause.json
- docs/handoff/2026-08-30-provider-model-expansion-unified-certification-handoff.md
- docs/integration-certification/model-certification-ledger.json
- docs/plan/2026-06-28-asset-upload-format-single-source.md
- docs/plan/2026-09-26-asset-name-keeps-extension.md
- docs/plan/2026-09-27-reference-image-markup-false-positive.md
- docs/research/2026-09-28-reference-image-markup/prior-art.md
- docs/superpowers/plans/2026-08-31-provider-model-expansion-certification.md
- electron/assets/assetEvents.ts
- electron/assets/assetImportProgress.test.ts
- electron/assets/assetImportProgress.ts
- electron/assets/assetImportSharingViolation.test.ts
- electron/assets/assetPaths.test.ts
- electron/assets/assetPaths.ts
- electron/assets/assetPreview.ts
- electron/assets/localAssetFile.contentType.test.ts
- electron/assets/localAssetFile.multipart-order.test.ts
- electron/assets/localAssetFile.retry.test.ts
- electron/assets/localAssetFile.ts
- electron/assets/localFileImport.ts
- electron/assets/mediaTypes.test.ts
- electron/assets/mediaTypes.ts
- electron/assets/projectArtifactImport.test.ts
- electron/assets/projectAssetImportDedup.test.ts
- electron/assets/projectAssetStore.test.ts
- electron/assets/projectAssetStore.ts
- electron/assets/uploadContentStore.ts
- electron/assets/videoImportNormalize.integration.test.ts
- electron/capabilityCore/generationOutputMaterializer.test.ts
- electron/capabilityCore/mcpInstallDetection.test.ts
- electron/catalog/assetLocalization.test.ts
- electron/catalog/assetLocalization.ts
- electron/catalog/flagshipAudioVideoContracts.test.ts
- electron/catalog/types.ts
- electron/runtime.assets.test.ts
- electron/shared/assets/assetLocalizationEvent.ts
- electron/shared/contracts/mediaImportPolicy.test.ts
- electron/shared/contracts/mediaImportPolicy.ts
- electron/shared/videoCapabilities/seedance25Runway.ts
- electron/tasks/assetUrlExtract.test.ts
- electron/tasks/assetUrlExtract.ts
- electron/workspace/workspaceFileIndex.test.ts
- electron/workspace/workspaceFileIndex.ts
- scripts/check-media-import-owner.mjs
- scripts/check-model-certification-coverage.mjs
- scripts/media-import-owner-baseline.json
- src/media/videoCodecProbe.ts
- src/workbench/assets/AssetLibraryPanel.classify.test.ts
- src/workbench/assets/importAudioToLibrary.test.ts
- src/workbench/assets/importAudioToLibrary.ts
- src/workbench/assets/mediaImportMessage.ts
- src/workbench/generationCanvas/adapters/assetImportNotGenerating.test.ts
- src/workbench/generationCanvas/nodes/NodeImportingOverlay.tsx
- src/workbench/generationCanvas/store/assetImportProgressStore.test.ts
- src/workbench/generationCanvas/store/assetImportProgressStore.ts
- src/workbench/project/projectDefaultName.test.ts
- tests/ux/asset-audio-upload.walk.mjs
- tests/ux/asset-video-preview.walk.mjs
- tests/ux/project-asset-healthcheck.walk.mjs

</details>



The Asset Management system governs the lifecycle of media files (images, videos, and audio) within Nomi. It handles everything from the initial ingestion of local files to the "localization" process required for remote AI vendors to consume local assets. The system is designed around a "Director's Workbench" metaphor, where assets are pooled from various sources (Canvas generations, local project files, and external imports) and made available through a unified reference system.

### Asset Flow Overview

Assets enter the system through three primary channels:
1.  **Generation**: AI models produce results that are saved to the project's generated directory.
2.  **Import**: Users drag-and-drop files from their OS or use the upload button, which copies files into the project's `imported` directory [src/workbench/generationCanvas/adapters/assetImportAdapter.ts:185-189]().
3.  **Project Files**: Existing files within the project workspace are indexed and treated as assets [src/workbench/assets/useAssetPool.ts:34-39]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Drags File"]
        Prompt["Prompt Mentions @Asset"]
    end

    subgraph "Code Entity Space"
        AIA["assetImportAdapter"]
        AP["AssetPicker"]
        AL["AssetLibraryPanel"]
        UL["useAssetPool"]
        ALoc["assetLocalization"]
        NL["nomi-local:// protocol"]
    end

    User --> AIA
    AIA -->|Writes to Disk| NL
    NL --> UL
    UL --> AL
    UL --> AP
    Prompt --> AP
    AP -->|Reference| ALoc
    ALoc -->|Upload/Inline| Vendor["AI Vendor API"]
end
```
**Sources**: [src/workbench/generationCanvas/adapters/assetImportAdapter.ts:1-31](), [src/workbench/assets/useAssetPool.ts:1-20](), [electron/catalog/assetLocalization.ts:1-6]()

---

## 8.1 Asset Import & Localization

Nomi uses a custom internal protocol, `nomi-local://`, to refer to files stored within a project's directory [electron/catalog/assetLocalization.ts:8-10](). This allows the UI to reference assets consistently regardless of the absolute path on the user's machine.

**Key Components:**
*   **assetImportAdapter**: Handles the logic for importing images and videos, including dimension probing and creating canvas nodes [src/workbench/generationCanvas/adapters/assetImportAdapter.ts:177-205]().
*   **Asset Localization**: Before sending a request to an AI vendor (like Kie or Apimart), Nomi "localizes" assets. Depending on the vendor's `AssetIngestion` strategy, this involves converting the file to a Base64 string or uploading it to a temporary public URL [electron/catalog/types.ts:39-120](). The `assetLocalization` module [electron/catalog/assetLocalization.ts:1-6]() is responsible for this process, ensuring that local assets are transformed into a format accessible by remote vendors. It also handles content type sniffing from magic bytes to ensure correct media classification, especially for files with ambiguous extensions [electron/catalog/assetLocalization.ts:145-167]().
*   **Sidecar .meta Files**: When assets are generated or imported, Nomi often saves a `.meta` file alongside the binary to store the `originalUrl`, allowing the system to bypass re-uploading if the asset originated from a public URL [electron/assets/localAssetFile.ts:97-101](). This `originalUrl` is trusted for a limited time (`ORIGINAL_URL_TRUST_MS`) to account for temporary public links expiring [electron/catalog/assetLocalization.ts:65-71]().
*   **Asset Directory Layout**: Assets are stored in a content-addressed manner within the project directory, typically under `assets/imported/sha256/<hash>/` [electron/assets/uploadContentStore.ts:41-42](). This ensures stable identity and deduplication.

For details, see [Asset Import & Localization](#8.1).

**Sources**: [electron/catalog/assetLocalization.ts:1-40](), [electron/assets/localAssetFile.ts:55-91](), [src/workbench/generationCanvas/adapters/assetImportAdapter.ts:177-205](), [electron/catalog/types.ts:39-120](), [electron/catalog/assetLocalization.ts:145-167](), [electron/assets/localAssetFile.ts:97-101](), [electron/catalog/assetLocalization.ts:65-71](), [electron/assets/uploadContentStore.ts:41-42]()

---

## 8.2 Asset Library, Picker & References

The reference system allows users to link assets to AI model parameters (e.g., "Reference Image") or mention them inline within text prompts using the `@` symbol.

**Key Components:**
*   **useAssetPool**: A unified selector that merges assets from the `generationCanvasStore` (generated nodes) and `useWorkspaceFiles` (local project files) into a single deduplicated list [src/workbench/assets/useAssetPool.ts:1-20]().
*   **AssetPicker**: A UI component for searching and selecting assets from the pool. It supports filtering by kind (image, video, audio) and displays "Recent" project assets [src/workbench/assets/AssetPicker.tsx:9-25]().
*   **AssetLibraryPanel**: Provides a comprehensive view of all assets in the project, categorized by type (image, video, audio) and source (imported, generated, reference) [src/workbench/assets/AssetLibraryPanel.tsx:103-115](). It also handles the `accept` attribute for file input elements to guide users to supported media types [tests/ux/asset-audio-upload.walk.mjs:88-92]().
*   **Reference Slots**: Models define slots for assets (e.g., `first_frame`). The system projects these references into the final API payload during task execution [electron/catalog/types.ts:187-200]().

```mermaid
graph LR
    subgraph "Data Sources"
        CN["Canvas Nodes (generationCanvasStore)"]
        WF["Workspace Files (workspaceFileIndex)"]
    end

    subgraph "Logic"
        UP["useAssetPool"]
        FA["filterAssets"]
    end

    subgraph "UI Components"
        AP["AssetPicker"]
        ALP["AssetLibraryPanel"]
        AT["AssetTile / AssetThumb"]
    end

    CN --> UP
    WF --> UP
    UP --> FA
    FA --> AP
    FA --> ALP
    AP --> AT
    ALP --> AT
```
**Sources**: [src/workbench/assets/useAssetPool.ts:22-43](), [src/workbench/assets/AssetPicker.tsx:46-60](), [src/workbench/assets/AssetLibraryPanel.tsx:103-115](), [tests/ux/asset-audio-upload.walk.mjs:88-92]()

For details, see [Asset Library, Picker & References](#8.2).

---

## 8.3 Prompt Library

The Prompt Library manages reusable text snippets and complex prompt templates. It provides a way for users to save successful prompts and for the system to seed "Starter Prompts" for various archetypes.

**Key Components:**
*   **promptLibraryStore**: Manages the state of the user's saved prompts and the built-in library.
*   **promptLibrarySeed.json**: A static file containing the initial set of prompts provided with Nomi.
*   **PromptLibraryPanel**: The UI interface for browsing, searching, and applying prompts to the current editor or node.
*   **Snapshot Script**: A utility for maintainers to snapshot the current state of the library into the seed file for distribution.

For details, see [Prompt Library](#8.3).

**Sources**: [Wiki Table of Contents: 8.3]()

---

