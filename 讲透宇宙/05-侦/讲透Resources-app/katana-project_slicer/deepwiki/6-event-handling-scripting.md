<!-- source: DeepWiki mcp.deepwiki.com · repo katana-project/slicer · page 6 Event Handling & Scripting · fetched 2026-11-16 -->

# Event Handling & Scripting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src/lib/event/handler.ts](src/lib/event/handler.ts)
- [src/lib/event/index.ts](src/lib/event/index.ts)
- [src/lib/script.ts](src/lib/script.ts)
- [src/locale/en.json](src/locale/en.json)
- [vite.config.ts](vite.config.ts)

</details>



This page provides a high-level overview of how user interactions and internal system events are managed within `slicer`. It covers the central `EventHandler` dispatch layer, which orchestrates various application actions, and introduces the external scripting API, allowing users to extend `slicer`'s functionality. Additionally, it touches upon the internationalization (i18n) system that supports multiple languages across the application and scripts.

## 6.1. EventHandler

The `EventHandler` is the central dispatch layer for most user-initiated and internal application actions in `slicer`. It defines a comprehensive interface [src/lib/event/index.ts:12-31]() that includes methods for loading, adding, opening, removing, exporting, clearing, and closing various data types and UI elements. This handler acts as a single point of entry for triggering complex workflows, such as loading files, managing tabs, and handling mappings.

For example, when a user selects "Open" from the file menu, the `EventHandler.load()` method is invoked, which then orchestrates the reading of files, processing them into `Entry` objects, and updating the UI. Similarly, actions related to mappings (like `loadMappings()` or `exportMappings()`) and scripts (like `addScript()` or `reloadScript()`) are all routed through this central handler. The default implementation, `defaultHandler` [src/lib/event/handler.ts:130-527](), provides the concrete logic for these operations, often involving asynchronous tasks, progress tracking, and user notifications via toasts.

For details, see [EventHandler](#6.1).

Sources:
- [src/lib/event/handler.ts:130-527]()
- [src/lib/event/index.ts:12-31]()

## 6.2. Script API & Lifecycle

`slicer` provides a powerful external scripting API that allows users to extend its capabilities. Scripts are managed through `ProtoScript` objects [src/lib/script.ts:72-79](), which track their URL, name, ID, and current `ScriptState` (e.g., `UNLOADED`, `LOADED`, `FAILED`) [src/lib/script.ts:66-70](). The `scriptingScripts` store [src/lib/script.ts:14]() holds the collection of all loaded scripts.

The `ScriptContext` [src/lib/script.ts:55]() is a crucial component of the scripting API, providing scripts with access to various `slicer` functionalities through sub-contexts like `DisassemblerContext`, `EditorContext`, `I18NContext`, `MappingContext`, `NotificationContext`, and `WorkspaceContext` [src/lib/script.ts:43-62](). This allows scripts to interact with disassemblers, modify editor settings, add translations, manage mappings, display notifications, and manipulate the workspace. The system also includes `wrap` and `unwrap` functions [src/lib/script.ts:98-142]() to bridge `slicer`'s internal data structures (like `Entry` and `Tab`) with their script-friendly counterparts (`ScriptEntry`, `ScriptTab`). Public typings for the scripting API are provided in the `@run-slicer/script` package [package.json:33]().

For details, see [Script API & Lifecycle](#6.2).

### Scripting API Contexts
```mermaid
graph TD
    ScriptContext["ScriptContext"] --> DisassemblerContext["DisassemblerContext"]
    ScriptContext --> EditorContext["EditorContext"]
    ScriptContext --> I18NContext["I18NContext"]
    ScriptContext --> MappingContext["MappingContext"]
    ScriptContext --> NotificationContext["NotificationContext"]
    ScriptContext --> WorkspaceContext["WorkspaceContext"]
```
Sources:
- [src/lib/script.ts:43-62]()
- [src/lib/script.ts:66-70]()
- [src/lib/script.ts:72-79]()
- [src/lib/script.ts:98-142]()
- [src/lib/script.ts:14]()
- [package.json:33]()

## 6.3. Internationalization

`slicer` supports internationalization (i18n) to provide a localized user experience. The `i18n` store [src/lib/i18n.ts:10]() manages the current locale and provides translation functions. Translation keys follow a conventional dot-separated naming scheme (e.g., `menu.file.open` [src/locale/en.json:19](), `toast.success.title.add` [src/lib/event/handler.ts:93]()) and are stored in locale-specific JSON files, such as `en.json` [src/locale/en.json:1-142]() for English.

The `tl()` function [src/lib/i18n.ts:10]() is used throughout the codebase to retrieve translated strings. The system is designed to synchronize translations via Crowdin, and scripts can also contribute their own translations, allowing for a fully localized extension ecosystem.

For details, see [Internationalization](#6.3).

### Internationalization Flow
```mermaid
graph TD
    UserAction["User Action"] --> UIComponent["UI Component"]
    UIComponent --> TranslationKey["Translation Key (e.g., 'menu.file.open')"]
    TranslationKey --> tlFunction["tl() function"]
    tlFunction --> i18nStore["i18n store"]
    i18nStore --> LocaleJSON["Locale JSON files (e.g., src/locale/en.json)"]
    LocaleJSON --> TranslatedString["Translated String"]
    TranslatedString --> DisplayedUI["Displayed UI"]
    Script["External Script"] --> addTl["addTl() (script-provided translations)"]
    addTl --> i18nStore
    CrowdinSync["Crowdin Sync"] --> LocaleJSON
```
Sources:
- [src/lib/event/handler.ts:93]()
- [src/lib/i18n.ts:10]()
- [src/locale/en.json:1-142]()
- [src/locale/en.json:19]()

---

