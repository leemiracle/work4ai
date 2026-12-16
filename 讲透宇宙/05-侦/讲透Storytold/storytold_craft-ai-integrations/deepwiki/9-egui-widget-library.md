<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/craft-ai-integrations · page 9 egui Widget Library · fetched 2026-11-16 -->

# egui Widget Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-comfy-env/Cargo.toml](crates/ai-comfy-env/Cargo.toml)
- [crates/ai-comfy-env/src/portable.rs](crates/ai-comfy-env/src/portable.rs)
- [crates/ai-comfy-env/tests/portable.rs](crates/ai-comfy-env/tests/portable.rs)
- [crates/ai-egui/Cargo.toml](crates/ai-egui/Cargo.toml)
- [crates/ai-egui/examples/picker_demo.rs](crates/ai-egui/examples/picker_demo.rs)
- [crates/ai-egui/src/lib.rs](crates/ai-egui/src/lib.rs)
- [crates/ai-egui/src/popup.rs](crates/ai-egui/src/popup.rs)
- [crates/ai-egui/tests/popup_view.rs](crates/ai-egui/tests/popup_view.rs)

</details>



The `craft-ai-egui` crate provides a unified suite of shared `egui` widgets for Craft AI applications, ensuring that user experiences remain consistent across the application suite [crates/ai-egui/src/lib.rs:1-16](). These widgets handle rendering and report user intent, while the host application executes actions through `AiClient` [crates/ai-egui/src/lib.rs:14-14](). All user-facing strings are centralized in plain text functions (`text` and `history_text` modules) to support alternative UI implementations [crates/ai-egui/src/lib.rs:15-16](). Visual styling inherits entirely from the active `egui` theme without hard-coded color values [crates/ai-egui/src/lib.rs:16-16]().

### Diagram: Widget Interaction & Action Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User clicks Setup, Choose Model, or Cancel"]
    end
    subgraph "Code Entity Space"
        Widgets["missing_model_popup / model_picker / job_progress"]
        ActionEnums["PopupAction / PickerAction / ProgressAction"]
        ClientLayer["AiClient / ToolDesk"]
    end
    UserAction --> Widgets
    Widgets --> ActionEnums
    ActionEnums --> ClientLayer
```
Sources: `[crates/ai-egui/src/lib.rs:38-54](), [crates/ai-egui/src/popup.rs:21-34]()`

## Core Widget Architecture

The library exposes status indicators, consent dialogs, execution progress bars, connection configuration panels, and history logs [crates/ai-egui/src/lib.rs:6-13](). These components interact with core domain models provided by `craft-ai-core` and client orchestration layers in `craft-ai-client` [crates/ai-egui/Cargo.toml:11-13]().

### Diagram: Crate Dependency and Widget Hierarchy

```mermaid
graph TD
    HostApp["Host egui Application"] --> AiEgui["craft-ai-egui"]
    AiEgui --> AiClient["craft-ai-client"]
    AiEgui --> AiFeatures["craft-ai-features"]
    AiClient --> AiCore["craft-ai-core"]
    AiFeatures --> AiCore
```
Sources: `[crates/ai-egui/Cargo.toml:11-26]()`

Sources: `[crates/ai-egui/src/lib.rs:1-16](), [crates/ai-egui/Cargo.toml:11-26]()`

## Child Pages and Specialized Topics

This page serves as a high-level overview. For deep technical specifications and usage patterns, refer to the following child pages:

- **Model Picker and Missing-Model Popup** (#9.1) — Covers `picker.rs` and `popup.rs` widgets, `GroupState`, `SetupLink`, `PickerAction`/`PopupAction`, and the `picker_demo` runnable example [crates/ai-egui/src/lib.rs:32-33,45-52]().
- **Connection Panel, Forms and Status Widgets** (#9.2) — Covers `ConnectionPanel`/`PanelEvent`, `connection_form`, `ai_status`, `job_progress`, `consent_prompt`, `history_view`, and shared text helper modules [crates/ai-egui/src/lib.rs:27-31,34-36,38-44,53-54]().

Sources: `[crates/ai-egui/src/lib.rs:27-54]()`

---

