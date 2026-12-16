<!-- source: DeepWiki mcp.deepwiki.com · repo Acly/krita-ai-diffusion · page 5 User Interface System · fetched 2026-11-19 -->

# User Interface System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_diffusion/document.py](ai_diffusion/document.py)
- [ai_diffusion/persistence.py](ai_diffusion/persistence.py)
- [ai_diffusion/ui/animation.py](ai_diffusion/ui/animation.py)
- [ai_diffusion/ui/control.py](ai_diffusion/ui/control.py)
- [ai_diffusion/ui/custom_workflow.py](ai_diffusion/ui/custom_workflow.py)
- [ai_diffusion/ui/diffusion.py](ai_diffusion/ui/diffusion.py)
- [ai_diffusion/ui/generation.py](ai_diffusion/ui/generation.py)
- [ai_diffusion/ui/live.py](ai_diffusion/ui/live.py)
- [ai_diffusion/ui/region.py](ai_diffusion/ui/region.py)
- [ai_diffusion/ui/upscale.py](ai_diffusion/ui/upscale.py)
- [ai_diffusion/ui/widget.py](ai_diffusion/ui/widget.py)
- [tests/test_custom_workflow.py](tests/test_custom_workflow.py)
- [tests/test_model.py](tests/test_model.py)
- [tests/test_persistence.py](tests/test_persistence.py)

</details>



## Purpose and Scope

This document describes the user interface architecture of the Krita AI Diffusion plugin, covering the main docker widget, workspace-based panel switching system, property binding mechanisms, and common UI components. The UI is built using PyQt5 and integrates deeply with Krita's document system through the `DocumentModel` abstraction.

For workspace-specific UI implementations (generation, upscale, live, animation), see [Generation Workspaces](#5.2). For custom workflow UI, see [Custom Workflow UI](#5.3). For settings dialogs, see [Settings and Configuration UI](#5.4). For style and region management UI, see [Style Management UI](#5.5) and [Regions and Control UI](#5.6). For the Model layer that the UI observes and controls, see [Document and Model System](#4).

**Sources**: [ai_diffusion/ui/diffusion.py:1-354](), [ai_diffusion/model/model.py:1-550]()

## UI Architecture Overview

The plugin's UI is organized around a single main docker widget (`ImageDiffusionWidget`) that displays different workspace panels based on the current `Workspace` enum value [ai_diffusion/model/model.py:62-68](). Each document has its own `DocumentModel` instance, and the UI observes model properties through Qt's signal/slot mechanism and a custom property binding system implemented via the `bind()` function and `Binding` class [ai_diffusion/model/properties.py:1-120]().

### UI Component Hierarchy with Code Entities

```mermaid
graph TB
    subgraph "Krita Integration"
        DockWidget["krita.DockWidget"]
        KritaDocument["KritaDocument"]
    end
    
    subgraph "ImageDiffusionWidget (QStackedWidget)"
        IDW["ImageDiffusionWidget<br/>ai_diffusion/ui/diffusion.py"]
        Welcome["WelcomeWidget"]
        Gen["GenerationWidget"]
        Upscale["UpscaleWidget"]
        Live["LiveWidget"]
        Anim["AnimationWidget"]
        Custom["CustomWorkflowWidget"]
    end
    
    subgraph "Shared UI Components"
        StyleSelect["StyleSelectWidget"]
        Queue["QueueButton"]
        Generate["GenerateButton"]
        History["HistoryWidget"]
        Strength["StrengthWidget"]
        Prompt["TextPromptWidget"]
    end
    
    subgraph "Model Layer (per-document)"
        DModel["DocumentModel<br/>ai_diffusion/model/model.py"]
        JobQueue["JobQueue"]
        RootRegion["RootRegion"]
    end
    
    subgraph "Property Binding"
        BindFunc["bind(model, prop, widget, wprop)<br/>ai_diffusion/model/properties.py"]
        Binding["Binding"]
    end
    
    DockWidget --> IDW
    KritaDocument --> DModel
    
    IDW --> Welcome
    IDW --> Gen
    IDW --> Upscale
    IDW --> Live
    IDW --> Anim
    IDW --> Custom
    
    Gen --> StyleSelect
    Gen --> Queue
    Gen --> Generate
    Gen --> History
    Gen --> Strength
    Gen --> Prompt
    
    DModel --> JobQueue
    DModel --> RootRegion
    
    DModel -.->|"workspace_changed"| IDW
    DModel -.->|"property signals"| BindFunc
    BindFunc --> Gen
    
    Gen -.->|"user actions"| DModel
```

**Sources**: [ai_diffusion/ui/diffusion.py:268-354](), [ai_diffusion/model/model.py:125-250](), [ai_diffusion/model/properties.py:1-120]()

## ImageDiffusionWidget: Main Docker

The `ImageDiffusionWidget` is the root UI component, inheriting from Krita's `DockWidget` [ai_diffusion/ui/diffusion.py:268](). It uses a `QStackedWidget` to switch between different workspace panels and a welcome screen that displays connection status.

### Widget Structure and Instantiation

The `ImageDiffusionWidget.__init__()` instantiates all workspace widgets once at creation [ai_diffusion/ui/diffusion.py:268-315](). The `update_model()` method switches between them based on the active model's `workspace` property and connection state. Widget references are stored as instance variables (`_generation`, `_upscaling`, etc.).

**Sources**: [ai_diffusion/ui/diffusion.py:288-315](), [ai_diffusion/model/model.py:125-140]()

### Workspace Switching Logic

The `ImageDiffusionWidget.update_model()` method implements workspace switching:

| Condition | Displayed Widget | Implementation |
|-----------|------------------|----------------|
| No active document | `_welcome` | `root.active_model.document` is empty [ai_diffusion/ui/diffusion.py:328]() |
| Connection not ready | `_welcome` | `root.connection.state != connected` [ai_diffusion/ui/diffusion.py:330]() |
| `Workspace.generation` | `_generation` | Default workspace [ai_diffusion/model/model.py:63]() |
| `Workspace.upscaling` | `_upscaling` | Upscale workspace [ai_diffusion/model/model.py:64]() |
| `Workspace.live` | `_live` | Live preview workspace [ai_diffusion/model/model.py:65]() |
| `Workspace.animation` | `_animation` | Animation workspace [ai_diffusion/model/model.py:66]() |
| `Workspace.custom` | `_custom` | Custom workflow workspace [ai_diffusion/model/model.py:67]() |

**Sources**: [ai_diffusion/ui/diffusion.py:327-354](), [ai_diffusion/model/model.py:62-68]()

## Property Binding System

The UI uses a custom reactive binding system to synchronize model state with widget values. The `bind()` utility creates two-way connections between `DocumentModel` properties and Qt widget properties [ai_diffusion/model/properties.py:65-90]().

### Binding Mechanism with Code Entities

```mermaid
graph TB
    subgraph "Model (ai_diffusion/model/model.py)"
        Prop["Property(default, persist)"]
        Signal["property_changed = pyqtSignal()"]
    end
    
    subgraph "Binding Utility (ai_diffusion/model/properties.py)"
        Bind["bind(model, 'prop', widget, 'wprop')"]
        BindingObj["Binding class"]
        Disconnect["Binding.disconnect_all(connections)"]
    end
    
    subgraph "Widget (ai_diffusion/ui/widget.py)"
        QtWidget["QSlider / QSpinBox"]
        QtSignal["valueChanged signal"]
    end
    
    Prop --> Signal
    Bind --> BindingObj
    Signal -.->|"Update UI"| QtWidget
    QtSignal -.->|"Update Model"| Prop
    BindingObj --> Disconnect
```

### Common Binding Patterns

| Binding Function | Mode | Example Usage |
|------------------|------|---------------|
| `bind(model, prop, widget, wprop)` | Two-way | `bind(model, "strength", slider, "value")` [ai_diffusion/ui/generation.py:656]() |
| `bind_combo(model, prop, combo)` | Two-way | `bind_combo(model, "queue_mode", combo)` [ai_diffusion/ui/widget.py:199]() |
| `bind_toggle(model, prop, checkbox)` | Two-way | `bind_toggle(model, "fixed_seed", checkbox)` [ai_diffusion/ui/widget.py:197]() |

**Sources**: [ai_diffusion/model/properties.py:65-120](), [ai_diffusion/ui/widget.py:194-205]()

## Common UI Components

### QueueButton and QueuePopup
The `QueueButton` displays the current job queue status [ai_diffusion/ui/widget.py:250](). The `QueuePopup` provides controls for batch count, fixed seeds, resolution multiplier, and queue mode [ai_diffusion/ui/widget.py:87-247]().

### StyleSelectWidget
Provides a searchable dropdown for style presets with architecture compatibility icons (e.g., SD1.5, SDXL, Flux) [ai_diffusion/ui/widget.py:316-394]().

### TextPromptWidget
A specialized `QPlainTextEdit` for prompt entry [ai_diffusion/ui/widget.py:432](). It supports:
- **Autocomplete**: Integration with Danbooru/e621 tag databases [ai_diffusion/ui/autocomplete.py:1-50]().
- **Attention Editing**: Ctrl+Up/Down to adjust weight brackets `(word:1.1)` [ai_diffusion/text.py:72]().
- **LoRA Extraction**: Highlights and manages LoRA strings [ai_diffusion/text.py:75]().

### StrengthWidget
A synchronized slider and spinbox for controlling diffusion strength (denoising) [ai_diffusion/ui/widget.py:653](). It includes logic to snap values to specific sampler step percentages [ai_diffusion/ui/widget.py:628-651]().

**Sources**: [ai_diffusion/ui/widget.py:87-912](), [ai_diffusion/text.py:1-100]()

## Persistence and Model Synchronization

UI state is synchronized to the Krita document via `ModelSync` [ai_diffusion/persistence.py:117]().
- **Annotations**: State is serialized to JSON and stored in the `ui.json` annotation slot [ai_diffusion/persistence.py:128]().
- **Recently Used**: The `RecentlyUsedSync` class tracks global defaults for new documents (e.g., last used style, batch count) [ai_diffusion/persistence.py:34-98]().
- **History**: Generated results are stored in WebP format within annotation slots, with metadata preserved in the history list [ai_diffusion/persistence.py:101-115]().

**Sources**: [ai_diffusion/persistence.py:1-170]()

## Child Pages
- [Main Widget and Workspace Management](#5.1) — Details on `ImageDiffusionWidget` and workspace routing.
- [Generation Workspaces](#5.2) — UI for Generate, Inpaint, Live, and Animation.
- [Custom Workflow UI](#5.3) — Dynamic UI generation from ComfyUI graphs.
- [Settings and Configuration UI](#5.4) — Plugin and connection settings.
- [Style Management UI](#5.5) — Style presets and LoRA management.
- [Regions and Control UI](#5.6) — Regional prompting and ControlNet layers.
- [Text Processing and Autocomplete](#5.7) — Prompt input and tag completion.

---

