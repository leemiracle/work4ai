<!-- source: DeepWiki mcp.deepwiki.com · repo Acly/krita-ai-diffusion · page 4 Document and Model System · fetched 2026-11-19 -->

# Document and Model System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [ai_diffusion/layer.py](ai_diffusion/layer.py)
- [ai_diffusion/persistence.py](ai_diffusion/persistence.py)
- [ai_diffusion/ui/custom_workflow.py](ai_diffusion/ui/custom_workflow.py)
- [ai_diffusion/ui/diffusion.py](ai_diffusion/ui/diffusion.py)
- [scripts/design.py](scripts/design.py)
- [scripts/typeshed/krita.pyi](scripts/typeshed/krita.pyi)
- [tests/mock/krita.py](tests/mock/krita.py)
- [tests/test_custom_workflow.py](tests/test_custom_workflow.py)
- [tests/test_document.py](tests/test_document.py)
- [tests/test_layer.py](tests/test_layer.py)
- [tests/test_model.py](tests/test_model.py)
- [tests/test_persistence.py](tests/test_persistence.py)

</details>



## Overview

The Document and Model System manages per-document AI generation state in the plugin. The `DocumentModel` class serves as the central data structure for each open Krita document, coordinating generation parameters, job queues, results, and persistence.

**Key Components:**
- **`DocumentModel`**: Per-document state manager with observable properties [ai_diffusion/model/model.py:143-181]().
- **`KritaDocument`**: Wrapper around Krita's document API for pixel access and polling [ai_diffusion/document.py:113-140]().
- **`JobQueue`**: Manages generation job lifecycle and memory [ai_diffusion/model/jobs.py:141-160]().
- **`ModelSync`**: Persists state to document annotations [ai_diffusion/persistence.py:117-135]().
- **Image primitives**: `Image`, `Bounds`, `Extent`, `Mask` for spatial operations [ai_diffusion/image.py:38-271]().

For detailed state management, see [Model State and Document Integration](#4.1). For job lifecycle, see [Job Queue and State Management](#4.2). For image operations, see [Image Processing and Layer Operations](#4.3). For storage details, see [Persistence and Synchronization](#4.4).

**Sources:** [ai_diffusion/model/model.py:143-200](), [ai_diffusion/document.py:30-111](), [ai_diffusion/model/jobs.py:141-160]()

---

## Model as Central Per-Document Hub

The `DocumentModel` class (defined at [ai_diffusion/model/model.py:143-181]()) is the central hub for each Krita document. The `Root` singleton creates one `DocumentModel` instance per open document.

### Model Creation and Lifecycle

**Diagram: Model Instance Management by Root**
```mermaid
graph TB
    Root["Root<br/>(singleton)"]
    KritaDocument["KritaDocument<br/>(document wrapper)"]
    DocumentModel["DocumentModel<br/>(per-document state)"]
    Connection["Connection<br/>(shared server connection)"]
    WorkflowCollection["WorkflowCollection<br/>(shared custom workflows)"]
    
    Root -->|"create_model(doc)"| DocumentModel
    Root -->|"provides"| Connection
    Root -->|"provides"| WorkflowCollection
    KritaDocument -->|"wrapped by"| DocumentModel
    DocumentModel -->|"_doc: Document"| KritaDocument
    DocumentModel -->|"_connection: Connection"| Connection
    DocumentModel -->|"workflows: WorkflowCollection"| WorkflowCollection
    
    ModelSync["ModelSync<br/>(persistence handler)"]
    DocumentModel -->|"instantiates"| ModelSync
    ModelSync -->|"document.annotate()"| KritaDocument
    
    User["Document closed"]
    User -->|"triggers"| Root
    Root -->|"prune_models()"| DocumentModel
    DocumentModel -->|"stops tracking"| KritaDocument
```

**Sources:** [ai_diffusion/model/root.py:16-50](), [ai_diffusion/persistence.py:120-136]()

### Model State Components

The `DocumentModel.__init__()` method ([ai_diffusion/model/model.py:183-210]()) initializes several sub-components:

**Diagram: Model State Initialization**
```mermaid
graph LR
    ModelInit["DocumentModel.__init__()"]
    
    jobs["jobs: JobQueue"]
    regions["regions: RootRegion"]
    edit_regions["edit_regions: RootRegion"]
    inpaint["inpaint: CustomInpaint"]
    upscale["upscale: UpscaleWorkspace"]
    live["live: LiveWorkspace"]
    animation["animation: AnimationWorkspace"]
    custom["custom: CustomWorkspace"]
    
    ModelInit -->|"self.jobs = JobQueue()"| jobs
    ModelInit -->|"self.regions = RootRegion(self)"| regions
    ModelInit -->|"self.edit_regions = RootRegion(self)"| edit_regions
    ModelInit -->|"self.inpaint = CustomInpaint()"| inpaint
    ModelInit -->|"self.upscale = UpscaleWorkspace(self)"| upscale
    ModelInit -->|"self.live = LiveWorkspace(self)"| live
    ModelInit -->|"self.animation = AnimationWorkspace(self)"| animation
    ModelInit -->|"self.custom = CustomWorkspace(...)"| custom
```

**Sources:** [ai_diffusion/model/model.py:189-197]()

---

## ObservableProperties Pattern

The `DocumentModel` class inherits from `ObservableProperties` ([ai_diffusion/model/properties.py:230]()) to provide reactive property management with automatic change notification.

### Property Declaration Syntax

Properties are declared using the `Property` descriptor at class level [ai_diffusion/model/properties.py:207]():

```python
class DocumentModel(QObject, ObservableProperties):
    workspace = Property(Workspace.generation, setter="set_workspace", persist=True)
    style = Property(Styles.list().default, setter="set_style", persist=True)
    strength = Property(1.0, persist=True)
    progress = Property(0.0)  # No persist flag, not saved
```

**Sources:** [ai_diffusion/model/model.py:149-165]()

### Signal Generation

Each `Property` automatically generates a PyQt signal. For example, setting `workspace` emits `workspace_changed` [ai_diffusion/model/properties.py:235-240]().

**Diagram: Property Signal Flow**
```mermaid
sequenceDiagram
    participant Code
    participant Model as "DocumentModel"
    participant Property as "Property Descriptor"
    participant Signal as "workspace_changed"
    participant UI as "UI Widget"
    
    Code->>Model: model.workspace = Workspace.live
    Model->>Property: __set__(model, value)
    Property->>Property: Check if value changed
    Property->>Model: _workspace = value
    Property->>Signal: emit(value)
    Signal->>UI: Update display
    Signal->>Model: modified.emit(self, "workspace")
```

**Sources:** [ai_diffusion/model/properties.py:230-265]()

---

## KritaDocument Integration

The `DocumentModel` stores a reference to a `Document` instance, which is typically a `KritaDocument` wrapper around Krita's native document API [ai_diffusion/document.py:113]().

**Diagram: Document Abstraction Hierarchy**
```mermaid
classDiagram
    class Document {
        <<abstract>>
        +extent: Extent
        +filename: str
        +layers: LayerManager
        +selection_bounds: Bounds|None
        +is_valid: bool
        +is_active: bool
        +annotate()
        +find_annotation()
    }
    
    class KritaDocument {
        -_doc: krita.Document
        -_id: str
        -_layers: LayerManager
        -_poller: QTimer
        -_selection_bounds: Bounds|None
        +active() KritaDocument
        -_poll()
    }
    
    class DocumentModel {
        -_doc: Document
        +document: Document
        +layers: LayerManager
    }
    
    Document <|-- KritaDocument : inherits
    DocumentModel --> Document : "_doc: Document"
    KritaDocument --> LayerManager : "_layers"
    
    note for KritaDocument "Polls selection_bounds and current_time\nevery 20ms via QTimer"
```

**Sources:** [ai_diffusion/document.py:30-111](), [ai_diffusion/document.py:113-140](), [ai_diffusion/model/model.py:185]()

### KritaDocument Singleton Pattern

`KritaDocument` uses a `WeakValueDictionary` cache to ensure one instance per document [ai_diffusion/document.py:118-131]().

**Sources:** [ai_diffusion/document.py:118-166]()

---

## Image Processing Primitives

The system provides fundamental classes for image manipulation and spatial calculations in `ai_diffusion/image.py`.

### Core Classes Hierarchy

```mermaid
classDiagram
    class Extent {
        +int width
        +int height
        +scale_to_pixel_count(count)
    }
    
    class Bounds {
        +int x
        +int y
        +int width
        +int height
        +pad(padding, min_size, multiple)
        +clamp(extent)
    }
    
    class Image {
        -_qimage: QImage
        +width: int
        +height: int
        +load(filepath)
        +create(extent, fill)
        +draw_image(image, offset)
    }
    
    class Mask {
        +bounds: Bounds
        +data: QByteArray
        +to_image(extent)
    }
    
    Bounds --> Extent : contains
    Mask --> Bounds : contains
    Mask --> Image : converts to
```

**Sources:** [ai_diffusion/image.py:38-271](), [ai_diffusion/image.py:343-620]()

---

## Persistence System Architecture

The persistence system saves and loads model state to Krita document annotations using `ModelSync` [ai_diffusion/persistence.py:117-135]().

### ModelSync Serialization Flow

1. **Property Serialization**: Uses `serialize()` to convert model properties to JSON [ai_diffusion/persistence.py:146-162]().
2. **Annotation Slot**: Saves the JSON state to the `ui.json` annotation slot [ai_diffusion/persistence.py:164]().
3. **Async Image Save**: Result images are stored as WebP data in numbered annotation slots [ai_diffusion/persistence.py:103]().

**Diagram: Persistence Flow**
```mermaid
sequenceDiagram
    participant Model as "DocumentModel"
    participant ModelSync
    participant Document as "KritaDocument"
    participant JobQueue
    
    Model->>ModelSync: property changed
    ModelSync->>ModelSync: _save()
    ModelSync->>Document: annotate("ui.json", state)
    
    JobQueue->>ModelSync: job_finished signal
    ModelSync->>ModelSync: _save_result_images() async
    ModelSync->>Document: annotate("result{slot}.webp", data)
```

**Sources:** [ai_diffusion/persistence.py:144-165](), [ai_diffusion/persistence.py:117-135]()

### RecentlyUsedSync: Cross-Document Defaults

The `RecentlyUsedSync` class tracks the most recent parameter values across all documents and applies them as defaults to new documents that don't have saved state [ai_diffusion/persistence.py:34-49]().

**Sources:** [ai_diffusion/persistence.py:34-98]()

---

