<!-- source: DeepWiki mcp.deepwiki.com · repo zed-industries/zed · page 10 Settings and Configuration · fetched 2026-11-19 -->

# Settings and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/settings/default.json](assets/settings/default.json)
- [crates/editor/src/editor_settings.rs](crates/editor/src/editor_settings.rs)
- [crates/git_ui/src/git_panel_settings.rs](crates/git_ui/src/git_panel_settings.rs)
- [crates/project/src/project_settings.rs](crates/project/src/project_settings.rs)
- [crates/settings/src/settings.rs](crates/settings/src/settings.rs)
- [crates/settings/src/settings_store.rs](crates/settings/src/settings_store.rs)
- [crates/settings/src/vscode_import.rs](crates/settings/src/vscode_import.rs)
- [crates/settings_content/src/editor.rs](crates/settings_content/src/editor.rs)
- [crates/settings_content/src/project.rs](crates/settings_content/src/project.rs)
- [crates/settings_content/src/settings_content.rs](crates/settings_content/src/settings_content.rs)
- [crates/settings_content/src/workspace.rs](crates/settings_content/src/workspace.rs)
- [crates/settings_ui/src/page_data.rs](crates/settings_ui/src/page_data.rs)
- [crates/settings_ui/src/settings_ui.rs](crates/settings_ui/src/settings_ui.rs)
- [crates/workspace/src/workspace_settings.rs](crates/workspace/src/workspace_settings.rs)
- [docs/src/configuring-zed.md](docs/src/configuring-zed.md)
- [docs/src/reference/all-settings.md](docs/src/reference/all-settings.md)
- [docs/src/visual-customization.md](docs/src/visual-customization.md)

</details>



This page provides an overview of Zed's settings system and configuration management. The settings handler manages hierarchical configuration layers, provides both graphical UI and JSON file editing interfaces, and supports location-specific, per-language, and per-project overrides [docs/src/configuring-zed.md:8-60]().

For detailed information on specific subsystems, refer to the child pages:
- [Settings Store and Layering](#10.1) — Details on `SettingsStore`, hierarchical merging, `SettingsContent`, location-specific settings, JSON schema generation, and the settings format migrator.
- [Settings UI](#10.2) — Explanation of `SettingsWindow`, `PageData` structures, `FieldRenderer` systems, setup pages, and search functionality.
- [Settings File Editing](#10.3) — JSON editing with comment and formatting preservation, update routines, and VS Code/Cursor import utilities.
- [Theme System](#10.4) — `ThemeSettings`, selection mechanics, `GlobalTheme`, theme overrides, bundled themes, syntax highlighting, and icon themes.
- [Keymap Configuration](#10.5) — Keymap file structures, context-sensitive bindings, platform defaults, imported keymaps, and the keybindings UI settings page.

---

## Architecture Overview

The configuration system bridges user-facing interfaces and persistent storage into strongly-typed settings objects utilized throughout the application logic. Configuration flows from embedded defaults, user configuration files, and project-specific overrides into the global `SettingsStore`.

### Title: "Settings Data Flow and Code Entities"
```mermaid
graph TB
    subgraph "UserInterfaceSpace"
        SettingsWindow["SettingsWindow (crates/settings_ui/src/settings_ui.rs)"]
        SettingsEditor["JSON Settings Editor (editor::Editor)"]
    end
    
    subgraph "CoreStoreSpace"
        SettingsStore["SettingsStore (crates/settings/src/settings_store.rs)"]
        SettingsContent["SettingsContent (crates/settings_content/src/settings_content.rs)"]
    end
    
    subgraph "FileStorageSpace"
        DefaultJSON["default.json (assets/settings/default.json)"]
        UserJSON["settings.json (~/.config/zed/)"]
        ProjectJSON[".zed/settings.json (project root)"]
    end
    
    subgraph "TypedSettingsSpace"
        EditorSettings["EditorSettings (crates/editor/src/editor_settings.rs)"]
        WorkspaceSettings["WorkspaceSettings (crates/workspace/src/workspace_settings.rs)"]
    end
    
    SettingsWindow --> SettingsStore
    SettingsEditor --> UserJSON
    SettingsEditor --> ProjectJSON
    
    DefaultJSON --> SettingsStore
    UserJSON --> SettingsStore
    ProjectJSON --> SettingsStore
    
    SettingsStore --> SettingsContent
    SettingsContent --> EditorSettings
    SettingsContent --> WorkspaceSettings
```
Sources: [crates/settings_ui/src/settings_ui.rs:11-17](), [crates/settings/src/settings_store.rs:154-168](), [crates/settings_content/src/settings_content.rs:172-174](), [crates/editor/src/editor_settings.rs:18-19](), [crates/workspace/src/workspace_settings.rs:1-20]()

---

## Settings File Hierarchy

Settings are loaded in hierarchical layers, where later layers override preceding ones. Object-level settings merge fields rather than performing wholesale replacement [docs/src/configuring-zed.md:62-71]().

### File Location Reference

| Layer | Path / Location | Purpose |
|-------|-----------------|---------|
| **Default** | `assets/settings/default.json` | Embedded base defaults [assets/settings/default.json:1-25]() |
| **User** | `~/.config/zed/settings.json` (macOS/Linux)<br/>`%APPDATA%\Zed\settings.json` (Windows) | Global user preferences [docs/src/configuring-zed.md:31-35]() |
| **Project** | `<project-root>/.zed/settings.json` | Workspace-specific overrides [docs/src/configuring-zed.md:43-48]() |

Sources: [assets/settings/default.json:1-25](), [docs/src/configuring-zed.md:27-48]()

---

## Settings Store and Content Merging

The `SettingsStore` maintains the active state, merging `SettingsContent` definitions across layers using the `MergeFromTrait` implementation [crates/settings_content/src/settings_content.rs:24]().

### Title: "Settings Resolution and Merging Pipeline"
```mermaid
graph TB
    subgraph "CodeEntityMerging"
        DefaultContent["SettingsContent (Default)"]
        UserContent["SettingsContent (User)"]
        ProjectContent["SettingsContent (Project)"]
        
        MergeEngine["MergeFromTrait::merge_from (crates/settings_content/src/settings_content.rs)"]
        FinalContent["Resolved SettingsContent"]
        
        DefaultContent --> MergeEngine
        UserContent --> MergeEngine
        ProjectContent --> MergeEngine
        MergeEngine --> FinalContent
    end
    
    subgraph "TypedTargetGeneration"
        FinalContent --> EditorSettingsConv["EditorSettings::from_settings"]
        FinalContent --> WorkspaceSettingsConv["WorkspaceSettings::from_settings"]
        
        EditorSettingsConv --> EditorSettingsInst["EditorSettings (crates/editor/src/editor_settings.rs)"]
        WorkspaceSettingsConv --> WorkspaceSettingsInst["WorkspaceSettings (crates/workspace/src/workspace_settings.rs)"]
    end
```
Sources: [crates/settings_content/src/settings_content.rs:24](), [crates/editor/src/editor_settings.rs:18-75](), [crates/workspace/src/workspace_settings.rs:13-25]()

---

## Typed Settings and UI Integration

Application components consume configuration through strongly-typed structs that implement the `Settings` trait, registered via procedural macros. For details on how these are rendered and edited in the UI, see [Settings UI](#10.2).

- **`EditorSettings`**: Governs editor behavior, scrollbars, minimap, search defaults, and cursor animations [crates/editor/src/editor_settings.rs:18-73]().
- **`WorkspaceSettings`**: Manages window geometry, pane split directions, autosave policies, and accessibility modes [crates/workspace/src/workspace_settings.rs:13-49]().

Sources: [crates/editor/src/editor_settings.rs:18-73](), [crates/workspace/src/workspace_settings.rs:13-49]()

---

## VSCode and Cursor Settings Import

Zed includes compatibility tooling to parse and translate external configuration files from VS Code and Cursor [crates/settings/src/vscode_import.rs:15-19](). The `VsCodeSettings` parser maps properties such as font families, keymap preferences, and git settings into Zed's native `SettingsContent` format [crates/settings/src/vscode_import.rs:30-34](). For details on file editing and format preservation, see [Settings File Editing](#10.3).

Sources: [crates/settings/src/vscode_import.rs:15-34](), [crates/settings/src/vscode_import.rs:182-202]()

---

## Child Pages

- [Settings Store and Layering](#10.1) — Details on `SettingsStore`, hierarchical merging, `SettingsContent`, location-specific settings, JSON schema generation, and the settings format migrator.
- [Settings UI](#10.2) — Explanation of `SettingsWindow`, `PageData` structures, `FieldRenderer` systems, setup pages, and search functionality.
- [Settings File Editing](#10.3) — JSON editing with comment and formatting preservation, update routines, and VS Code/Cursor import utilities.
- [Theme System](#10.4) — `ThemeSettings`, selection mechanics, `GlobalTheme`, theme overrides, bundled themes, syntax highlighting, and icon themes.
- [Keymap Configuration](#10.5) — Keymap file structures, context-sensitive bindings, platform defaults, imported keymaps, and the keybindings UI settings page.

---

