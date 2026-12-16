<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/lightcraft · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [apps/lightcraft-cli/Cargo.toml](apps/lightcraft-cli/Cargo.toml)
- [clippy.toml](clippy.toml)
- [crates/engine/src/cmd/library.rs](crates/engine/src/cmd/library.rs)
- [crates/engine/src/cmd/mod.rs](crates/engine/src/cmd/mod.rs)
- [crates/engine/src/files.rs](crates/engine/src/files.rs)
- [crates/engine/src/guard.rs](crates/engine/src/guard.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/library.rs](crates/engine/src/library.rs)
- [crates/engine/src/media.rs](crates/engine/src/media.rs)
- [crates/engine/src/tests_import.rs](crates/engine/src/tests_import.rs)
- [crates/ui-egui/src/menus.rs](crates/ui-egui/src/menus.rs)
- [docs/parity.md](docs/parity.md)

</details>



This page defines key terms used within the LightCraft codebase, providing technical explanations, implementation details, and code pointers to aid understanding for developers.

## Session
The central state object in LightCraft's engine, encapsulating the current library, user selections, filters, undo/redo history, and various caches. All user-visible actions are processed through a `Session`. It manages the `Catalog`, `LibrarySource`, `Filter`, `Sort`, and `Selection` of photos.
The `Session` struct holds references to the `Catalog`, `LibrarySource`, `Filter`, `Sort`, `Selection`, and manages the `undo` and `redo` stacks. It also contains the `MediaCache` for image data.
The `Session::execute` method is the primary entry point for all commands, whether from the UI, CLI, or control channel.
- **Key fields**:
    - `catalog`: The underlying photo catalog. [crates/engine/src/lib.rs:109]()
    - `source`: The current `LibrarySource` (e.g., "All Photos", a specific album, or a folder). [crates/engine/src/lib.rs:110]()
    - `filter`: The active `Filter` applied to the `source`. [crates/engine/src/lib.rs:111]()
    - `sort`: The current `Sort` order for photos. [crates/engine/src/lib.rs:112]()
    - `selection`: The currently selected photos. [crates/engine/src/lib.rs:113]()
    - `undo`, `redo`: Stacks of `UndoEntry` for managing changes. [crates/engine/src/lib.rs:123-124]()
    - `media`: The `MediaCache` for decoded image data. [crates/engine/src/lib.rs:145]()
    - `library`: An optional `library::Library` struct representing the persistent library on disk. [crates/engine/src/lib.rs:154]()

```mermaid
graph TD
    A[User Action] --> B{Session::execute(CommandSpec, params)};
    B --> C{Command Dispatch};
    C --> D[Command Logic (e.g., library.import, develop.set)];
    D -- Mutates --> E[Catalog];
    D -- Mutates --> F[Session State (selection, filter, sort, undo/redo)];
    E -- Generates --> G[Op (for Journal)];
    G --> H[Session::commit];
    H --> I[Journal (persistence)];
    I -- Updates --> J[Library Files (catalog.snap, catalog.log)];
    F -- Updates --> K[UI (re-renders based on Session state)];
```
Sources: [crates/engine/src/lib.rs:1-10](), [crates/engine/src/lib.rs:105-166]()

## CommandSpec
A struct that defines a single executable action within the LightCraft engine. Every user-visible action, from applying a develop setting to creating an album, is represented by a `CommandSpec`. These are registered and dispatched by `Session::execute`.
A `CommandSpec` includes an `id`, `label`, `menu` path, optional `shortcut`, `params` description, an `enabled` predicate (a function that determines if the command can be run), and the `run` function itself.
- **Definition**: `crates/engine/src/cmd/mod.rs:40-53`
- **Registry**: All `CommandSpec` instances are collected in `command_specs()` [crates/engine/src/cmd/mod.rs:114-145]().
- **Usage**: `Session::execute` looks up the `CommandSpec` by its `id` and then calls its `run` function if `enabled` returns `Ok`.

```mermaid
graph TD
    A[User Input (UI, CLI, MCP)] --> B{Command ID, Params};
    B --> C[Session::execute(id, params)];
    C --> D{find_command(id)};
    D -- Returns --> E[CommandSpec];
    E --> F{CommandSpec::enabled(Session)};
    F -- If Ok --> G{CommandSpec::run(Session, params)};
    F -- If Err --> H[EngineError::Disabled];
    G -- May return --> I[Result<Value, EngineError>];
    G -- May generate --> J[Op];
    J --> K[Session::commit];
```
Sources: [crates/engine/src/cmd/mod.rs:40-53](), [crates/engine/src/cmd/mod.rs:114-145](), [crates/engine/src/lib.rs:1-10]()

## Op
An atomic, reversible operation that modifies the `Catalog`. All changes to the `Catalog` are represented as `Op`s, which are then recorded in the `Journal` for persistence and undo/redo functionality.
`Op` is an enum defined in `lightcraft_catalog` crate, representing various changes like adding/removing photos, updating metadata, or modifying develop settings.
- **Usage**: When a `CommandSpec` modifies the `Catalog`, it generates one or more `Op`s. These `Op`s are then passed to `Session::commit` [crates/engine/src/cmd/library.rs:123]() to be applied to the in-memory `Catalog` and recorded in the `Journal`.
- **Undo/Redo**: Each `UndoEntry` contains an `Op` and its inverse, allowing changes to be reversed. [crates/engine/src/lib.rs:73-79]()
Sources: [crates/engine/src/lib.rs:73-79](), [crates/engine/src/cmd/library.rs:123]()

## Journal
The persistent log of all `Op`s applied to the `Catalog`. It ensures data integrity and provides the basis for undo/redo. The `Journal` is stored on disk as `catalog.log` and `catalog.snap` files within the library directory.
The `Journal` is part of the `lightcraft_catalog` crate. It records `Op`s and periodically compacts them into snapshots to optimize performance and storage.
- **Persistence**: `Session::commit` writes `Op`s to the `Journal`, which then handles writing them to disk. [crates/engine/src/lib.rs:143-144]()
- **Torn-append safety**: The journal is designed to be resilient to crashes, ensuring that at most the command in flight is lost. [crates/engine/src/library.rs:16-17]()
- **Compaction**: The `Journal` compacts its log into a snapshot (`catalog.snap`) when it grows, or on `Session::close_library`. [crates/engine/src/library.rs:20-22]()
Sources: [crates/engine/src/library.rs:1-23](), [crates/engine/src/lib.rs:143-144]()

## LibrarySource
An enum defining the current view or source of photos in the library. This determines which photos are displayed in the UI.
- **Variants**: Examples include `AllPhotos`, `Album`, `Folder`, `QuickCollection`, `SmartAlbum`, etc.
- **Usage**: The `Session::source` field [crates/engine/src/lib.rs:110]() holds the currently active `LibrarySource`. Commands like `library.source` [crates/engine/src/tests_import.rs:127]() allow changing this view.
Sources: [crates/engine/src/lib.rs:110](), [crates/engine/src/tests_import.rs:127]()

## Virtual Copy
A non-destructive duplicate of a photo that shares the same original image data but has independent develop settings. This allows for multiple versions of an edit without duplicating the raw file.
- **Implementation**: A virtual copy is represented by a new `PhotoId` in the `Catalog` but points to the same underlying `Source` file. Its `DevelopSettings` are distinct.
- **Command**: The `photo.createVirtualCopy` command creates a new virtual copy.

## Smart Preview
A smaller, DNG-based proxy of an original raw file, used when the original is offline or for faster rendering. Smart Previews contain enough information to allow most develop adjustments.
- **Storage**: Smart Previews are stored in a dedicated directory, typically `Smart Previews` within the library. [crates/engine/src/library.rs:154]()
- **Usage**: When an original file is unavailable (e.g., external drive disconnected), LightCraft can fall back to using its Smart Preview. [crates/engine/src/media.rs:107-114]()
- **Loading**: `crate::smart::load` is used to load a Smart Preview. [crates/engine/src/media.rs:133]()
Sources: [crates/engine/src/media.rs:107-114](), [crates/engine/src/media.rs:133](), [crates/engine/src/library.rs:154]()

## Slot
In the UI rendering context, a `Slot` refers to a position or container for displaying an image. This is particularly relevant for managing textures and rendering surfaces efficiently.
- **UI Renderer**: The UI renderer uses slots to manage where rendered images are displayed, especially in views like the grid or filmstrip.
- **Texture Management**: `Renderer slots` are part of the UI's texture management, allowing for efficient updates and reuse of GPU resources.

## StageCache
A cache within the image processing pipeline that stores intermediate results of develop stages. This helps optimize rendering by avoiding redundant computations when only a portion of the pipeline changes.
- **Location**: `lightcraft_pipeline::StageCache` [crates/engine/src/media.rs:23]()
- **Purpose**: Improves performance by caching results of expensive operations, especially when interactively adjusting sliders.
Sources: [crates/engine/src/media.rs:23]()

## Loupe
The detailed, single-photo view in the LightCraft UI, where users perform most of their develop adjustments. It displays the image at a higher resolution than the grid or filmstrip.
- **UI Command**: `view.detail` [crates/ui-egui/src/menus.rs:21]()
- **Rendering**: The `MediaCache` stores `Preview` level sources (up to 2560px) for the loupe. [crates/engine/src/media.rs:3-4]()
Sources: [crates/ui-egui/src/menus.rs:21](), [crates/engine/src/media.rs:3-4]()

## Filmstrip
A horizontal strip of thumbnails, typically at the bottom of the UI, showing a subset of photos from the current `LibrarySource`. It allows quick navigation between photos while in the Loupe view.
- **UI Command**: `view.filmstrip` [crates/ui-egui/src/menus.rs:29]()
- **Rendering**: Uses `Thumb` level sources (up to 512px) from the `MediaCache`. [crates/engine/src/media.rs:2-3]()
Sources: [crates/ui-egui/src/menus.rs:29](), [crates/engine/src/media.rs:2-3]()

## CanvasMap
A mapping between screen coordinates and image coordinates, essential for interactive tools like brushes, gradients, and spot removal. It translates UI interactions into image-relative operations.
- **Usage**: Used by masking and local adjustment tools to ensure that user input on the screen is correctly applied to the underlying image data, regardless of zoom level or image orientation.

## Soft Proofing
A feature that simulates how an image will appear when printed or displayed on a different device, based on a specified output profile. This helps users make adjustments to ensure their images look as intended in the final output.
- **UI Command**: `view.softProof` [crates/ui-egui/src/menus.rs:45]()
Sources: [crates/ui-egui/src/menus.rs:45]()

## XMP sidecar
An external `.xmp` file stored alongside an image file (e.g., `image.raw` and `image.xmp`). It contains metadata and develop settings for the image, allowing non-destructive editing and interoperability with other applications.
- **Persistence**: `XmpPrefs` in the `Session` [crates/engine/src/lib.rs:156]() controls how XMP sidecars are handled (e.g., whether to read/write them automatically). These preferences are persisted in `prefs.json`. [crates/engine/src/library.rs:129]()
- **Metadata**: `lightcraft_meta::extract` can read XMP data from files. [crates/engine/src/files.rs:101]()
Sources: [crates/engine/src/lib.rs:156](), [crates/engine/src/library.rs:129](), [crates/engine/src/files.rs:101]()

## Case-only respelling
A file system operation where a file or directory is renamed only by changing its casing (e.g., `image.jpg` to `Image.jpg`). This is a common operation on case-insensitive file systems (like macOS or Windows) but can be problematic on case-sensitive ones (like Linux).
- **`MoveFs`**: The `MoveFs` utility handles file system operations, including case-only respelling, ensuring cross-platform compatibility.

## MoveFs
A utility for performing file system operations (move, rename, copy, delete) in a robust and cross-platform manner, handling edge cases like case-only respelling and ensuring atomicity where possible.
- **Purpose**: Provides a reliable abstraction over native file system operations, especially important for managing original image files during import or renaming.

## Tier/P0-OOS
A classification system used in the `docs/parity.md` document to prioritize features based on their importance and scope relative to Adobe Lightroom.
- **Tiers**:
    - **P0**: Core features, essential for basic functionality.
    - **P1**: Important parity features, crucial for a complete Lightroom alternative.
    - **P2**: Later, AI, or niche features.
    - **OOS**: Out of scope.
- **Usage**: Developers use this classification to pick work from the "Top gaps" list. [docs/parity.md:9-10]()
Sources: [docs/parity.md:9-10]()

## Control Channel
A JSON-lines based communication interface that allows external agents (like AI or automated testing scripts) to interact with LightCraft. It enables programmatic control of the UI and engine.
- **Usage**: Used for headless testing, automation, and driving the application programmatically. [README.md:17]()
- **UI Commands**: The control channel can dispatch `UI_COMMANDS` [crates/ui-egui/src/menus.rs:1-2]() and engine commands.
Sources: [README.md:17](), [crates/ui-egui/src/menus.rs:1-2]()

## MCP
**M**ulti-**C**raft **P**rotocol. A server-side component that allows LightCraft to be driven by external agents, enabling advanced automation and integration with other Crafting Apps. It's a higher-level abstraction built on top of the control channel.
- **Purpose**: Facilitates automated testing, scripting, and integration within the broader ArtCraft ecosystem. [README.md:17]()
- **CLI**: The `lightcraft-cli` can act as an MCP tool surface.
Sources: [README.md:17]()

## OPFS
**O**rigin **P**rivate **F**ile**S**ystem. A browser API that provides a persistent, private file system for web applications. In LightCraft's WASM build, OPFS is used to store the library files (catalog, presets, etc.) persistently in the browser.
- **Web Frontend**: The web (WASM) frontend uses OPFS (or IndexedDB) for storage. [crates/engine/src/library.rs:14-15]()
Sources: [crates/engine/src/library.rs:14-15]()

## WorkGate
A mechanism to manage concurrent work, particularly in the context of rendering or background tasks. It ensures that resources are not over-utilized and that tasks are processed efficiently.

## RenderCacheVersion
A constant integer that is incremented whenever the image processing pipeline's output changes in a way that invalidates previously cached renders (e.g., thumbnails, previews).
- **Purpose**: Ensures that cached images are regenerated when the rendering logic or quality changes, preventing stale or incorrect displays.
- **Definition**: `pub const RENDER_CACHE_VERSION: u64 = 7;` [crates/engine/src/media.rs:29]()
Sources: [crates/engine/src/media.rs:29]()

## Scene-referred
An image processing approach where adjustments are applied to image data that represents the light captured by the camera, before any tone mapping or display-specific transformations. This preserves highlight and shadow detail and maintains color integrity throughout the pipeline.
- **Pipeline**: LightCraft's image processing pipeline is scene-referred, wide-gamut, and uses 32-bit float precision. [README.md:69-70]()
Sources: [README.md:69-70]()

## Auto Sync
A feature that automatically applies develop settings changes made to the active photo to all other selected photos. Only the specific settings that were changed are synchronized.
- **Session Field**: `pub auto_sync: bool` in `Session` [crates/engine/src/lib.rs:107]() controls this behavior.
Sources: [crates/engine/src/lib.rs:107]()

## Quick Collection
A temporary collection of photos that can be quickly populated and cleared. It's useful for short-term organization or for gathering photos for a specific task without creating a permanent album.
- **Implementation**: Managed as a special `LibrarySource` variant.

## Assisted Culling
A workflow feature that helps users quickly review and select (cull) photos, often by automatically advancing to the next photo after an action (like flagging or rating).
- **`advance_if`**: The `advance_if` helper function [crates/engine/src/cmd/library.rs:132]() is used by commands to optionally advance the selection after an action.
Sources: [crates/engine/src/cmd/library.rs:132]()

## Headless
Refers to running LightCraft without a graphical user interface. This mode is typically used for automation, batch processing, or server-side operations.
- **Control Channel**: The control channel enables headless operation by providing a programmatic interface.
- **CLI**: `lightcraft-cli` can perform headless batch operations.
Sources: [README.md:17]()

## Parity ledger
The `docs/parity.md` document, which serves as a living checklist of every Lightroom feature LightCraft aims to match. It tracks the status (done, partial, missing, out of scope) and provides evidence (command IDs, control IDs, source files) for each feature.
- **Purpose**: Guides development, tracks progress, and ensures comprehensive feature coverage.
- **Tools**: `cargo xtask parity` checks the validity of entries in the ledger. [docs/parity.md:16]()
Sources: [docs/parity.md:1-16]()