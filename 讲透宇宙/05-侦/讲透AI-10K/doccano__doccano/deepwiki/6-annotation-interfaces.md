<!-- source: DeepWiki mcp.deepwiki.com · repo doccano/doccano · page 6 Annotation Interfaces · fetched 2026-11-19 -->

# Annotation Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/assets/project/creation.gif](frontend/assets/project/creation.gif)
- [frontend/components/project/ProjectList.vue](frontend/components/project/ProjectList.vue)
- [frontend/composables/useExampleItem.ts](frontend/composables/useExampleItem.ts)
- [frontend/composables/useTeacherList.ts](frontend/composables/useTeacherList.ts)
- [frontend/composables/useTextLabel.ts](frontend/composables/useTextLabel.ts)
- [frontend/domain/models/page.ts](frontend/domain/models/page.ts)
- [frontend/domain/models/project/project.ts](frontend/domain/models/project/project.ts)
- [frontend/pages/projects/_id/image-captioning/index.vue](frontend/pages/projects/_id/image-captioning/index.vue)
- [frontend/pages/projects/_id/image-classification/index.vue](frontend/pages/projects/_id/image-classification/index.vue)
- [frontend/pages/projects/_id/intent-detection-and-slot-filling/index.vue](frontend/pages/projects/_id/intent-detection-and-slot-filling/index.vue)
- [frontend/pages/projects/_id/object-detection/index.vue](frontend/pages/projects/_id/object-detection/index.vue)
- [frontend/pages/projects/_id/segmentation/index.vue](frontend/pages/projects/_id/segmentation/index.vue)
- [frontend/pages/projects/_id/sequence-labeling/index.vue](frontend/pages/projects/_id/sequence-labeling/index.vue)
- [frontend/pages/projects/_id/sequence-to-sequence/index.vue](frontend/pages/projects/_id/sequence-to-sequence/index.vue)
- [frontend/pages/projects/_id/speech-to-text/index.vue](frontend/pages/projects/_id/speech-to-text/index.vue)
- [frontend/pages/projects/_id/text-classification/index.vue](frontend/pages/projects/_id/text-classification/index.vue)
- [frontend/pages/projects/index.vue](frontend/pages/projects/index.vue)
- [frontend/repositories/project/apiProjectRepository.ts](frontend/repositories/project/apiProjectRepository.ts)
- [frontend/services/application/project/projectApplicationService.ts](frontend/services/application/project/projectApplicationService.ts)

</details>



## Purpose and Overview

This document provides a comprehensive description of the annotation interfaces available in Doccano. These interfaces are specialized tools designed for different types of annotation tasks. Each interface is optimized for a specific annotation format while maintaining a consistent layout and user experience across the application.

For information about creating projects and configuring project settings, see [Project Management](#4). For details on importing and exporting datasets, see [Dataset Management](#5).

## Supported Annotation Types

Doccano supports a variety of annotation types, each with its own dedicated interface:

| Annotation Type | Description | Project Type Constant |
|----------------|-------------|------------------------|
| Text Classification | Assign categories/labels to text documents | DocumentClassification |
| Sequence Labeling | Identify spans of text and assign labels (NER) | SequenceLabeling |
| Sequence to Sequence | Create transformed versions of source text | Seq2seq |
| Intent Detection & Slot Filling | Combine classification and sequence labeling | IntentDetectionAndSlotFilling |
| Image Classification | Assign categories/labels to images | ImageClassification |
| Image Captioning | Generate textual descriptions for images | ImageCaptioning |
| Object Detection | Identify objects with bounding boxes in images | BoundingBox |
| Segmentation | Create segmentation masks for regions in images | Segmentation |
| Speech to Text | Transcribe audio files | Speech2text |

Sources: [frontend/domain/models/project/project.ts:1-23]()

## Common Interface Layout

All annotation interfaces in Doccano share a consistent layout structure, making it easy for users to switch between different annotation types.

```mermaid
flowchart TD
    subgraph "LayoutText Component"
        A["Header Slot"] --> B["Toolbar"]
        C["Content Slot"] --> D["Task-specific\nAnnotation Interface"]
        E["Sidebar Slot"] --> F["Annotation Progress"]
        E --> G["Example Metadata"]
        E --> H["Task-specific\nSidebar Content"]
    end
```

### Header Section
The header contains the toolbar with navigation and action buttons:
- Document navigation
- Auto-labeling toggle
- Guidelines access
- Annotation confirmation
- Task-specific actions

### Content Section
The main content area displays the annotation interface specific to the current task type:
- Text content for text-based tasks
- Image viewer for image-based tasks
- Audio player for audio-based tasks
- Task-specific annotation controls

### Sidebar Section
The sidebar displays supplementary information and controls:
- Annotation progress
- Example metadata
- Label types
- Task-specific controls

Sources: [frontend/pages/projects/_id/text-classification/index.vue:1-42](), [frontend/pages/projects/_id/sequence-labeling/index.vue:1-85](), [frontend/pages/projects/_id/sequence-to-sequence/index.vue:1-33]()

## Annotation Data Flow

The following diagram illustrates the typical data flow during the annotation process across all interfaces:

```mermaid
sequenceDiagram
    participant User
    participant Interface as "Annotation Interface"
    participant Service as "Service Layer"
    participant API as "Backend API"
    participant DB as "Database"
    
    User->>Interface: Open annotation page
    Interface->>Service: getExample(projectId, query)
    Service->>API: GET /examples/{id}?page={page}
    API->>DB: Fetch example
    DB->>API: Example data
    API->>Service: Example data
    Service->>Interface: Update state.example
    
    Interface->>Service: getLabelList(projectId)
    Service->>API: GET /projects/{id}/label-types
    API->>DB: Fetch label types
    DB->>API: Label type data
    API->>Service: Label type data
    Service->>Interface: Update state.labels
    
    Interface->>Service: list(exampleId)
    Service->>API: GET /examples/{id}/annotations
    API->>DB: Fetch annotations
    DB->>API: Annotation data
    API->>Service: Annotation data
    Service->>Interface: Update annotations state
    
    User->>Interface: Create annotation
    Interface->>Service: add/create(exampleId, data)
    Service->>API: POST /examples/{id}/annotations
    API->>DB: Store annotation
    DB->>API: Confirmation
    API->>Service: Success response
    Service->>Interface: Update state
    
    User->>Interface: Confirm annotation
    Interface->>Service: confirm(projectId)
    Service->>API: PUT /examples/{id}/states
    API->>DB: Update example state
    DB->>API: Confirmation
    API->>Service: Success response
    Service->>Interface: Update progress
```

Sources: [frontend/composables/useExampleItem.ts:1-51](), [frontend/composables/useTeacherList.ts:1-55](), [frontend/composables/useTextLabel.ts:1-77]()

## Text Classification Interface

The text classification interface allows users to assign categorical labels to text documents.

### Features
- Toggle between two label selection UI modes:
  - Label group (chip-based selection)
  - Label dropdown (select-based selection)
- Keyboard shortcuts for quick labeling
- Single-label or multi-label annotation based on project configuration
- Text highlighting for better readability

```mermaid
flowchart TD
    A["Text Classification Interface"]
    A --> B["Document Text Display"]
    A --> C["Label Selection"]
    C --> D["Label Group View"]
    C --> E["Label Dropdown View"]
    A --> F["Keyboard Shortcuts"]
    A --> G["Annotation Actions"]
    G --> H["Add Label"]
    G --> I["Remove Label"]
    G --> J["Clear All Labels"]
    G --> K["Confirm Annotation"]
```

Sources: [frontend/pages/projects/_id/text-classification/index.vue:1-135]()

## Sequence Labeling Interface

The sequence labeling interface is designed for named entity recognition (NER) and relationship annotation tasks.

### Features
- Text span selection and labeling
- Entity relation annotation (when enabled)
- Support for overlapping spans (when enabled)
- Grapheme mode for character-level annotation
- Keyboard shortcuts for quick labeling
- Visual distinction between different entity types

```mermaid
flowchart TD
    A["Sequence Labeling Interface"]
    A --> B["Text Display"]
    A --> C["Entity Editor"]
    C --> D["Add Entity"]
    C --> E["Update Entity"]
    C --> F["Delete Entity"]
    C --> G["Add Relation"]
    C --> H["Update Relation"]
    C --> I["Delete Relation"]
    A --> J["Label Type Selection"]
    J --> K["Span Labels"]
    J --> L["Relation Labels"]
    A --> M["Mode Selection"]
    M --> N["Span Mode"]
    M --> O["Relation Mode"]
```

Sources: [frontend/pages/projects/_id/sequence-labeling/index.vue:1-320]()

## Sequence to Sequence Interface

The sequence to sequence interface enables users to create transformed versions of source text, such as translations, summaries, or paraphrases.

### Features
- Source text display
- Multiple target text creation
- Edit and delete functionality for target texts
- Support for auto-labeling to generate initial target texts

```mermaid
flowchart TD
    A["Sequence to Sequence Interface"]
    A --> B["Source Text Display"]
    A --> C["Target Text Management"]
    C --> D["Add Target Text"]
    C --> E["Edit Target Text"]
    C --> F["Delete Target Text"]
    A --> G["Auto-generation"]
```

Sources: [frontend/pages/projects/_id/sequence-to-sequence/index.vue:1-121]()

## Intent Detection and Slot Filling Interface

This specialized interface combines text classification and sequence labeling for tasks like intent detection and slot filling in conversational AI.

### Features
- Text classification for intent labeling
- Sequence labeling for slot annotation
- Combined view of both annotation types
- Keyboard shortcuts for quick intent labeling

```mermaid
flowchart TD
    A["Intent Detection & Slot Filling Interface"]
    A --> B["Text Display"]
    A --> C["Intent Labeling"]
    C --> D["Label Group"]
    A --> E["Slot Annotation"]
    E --> F["Entity Editor"]
    F --> G["Add Span"]
    F --> H["Update Span"]
    F --> I["Delete Span"]
```

Sources: [frontend/pages/projects/_id/intent-detection-and-slot-filling/index.vue:1-237]()

## Image Classification Interface

The image classification interface allows users to assign categorical labels to images.

### Features
- Image display with contain mode
- Label selection through chip group or dropdown
- Single-label or multi-label annotation based on project configuration
- Keyboard shortcuts for quick labeling

```mermaid
flowchart TD
    A["Image Classification Interface"]
    A --> B["Image Display"]
    A --> C["Label Selection"]
    C --> D["Label Group View"]
    C --> E["Label Dropdown View"]
    A --> F["Annotation Actions"]
    F --> G["Add Label"]
    F --> H["Remove Label"]
    F --> I["Clear All Labels"]
    F --> J["Confirm Annotation"]
```

Sources: [frontend/pages/projects/_id/image-classification/index.vue:1-225]()

## Image Captioning Interface

The image captioning interface enables users to create textual descriptions for images.

### Features
- Image display with contain mode
- Multiple caption creation
- Edit and delete functionality for captions
- Support for auto-labeling to generate initial captions

```mermaid
flowchart TD
    A["Image Captioning Interface"]
    A --> B["Image Display"]
    A --> C["Caption Management"]
    C --> D["Add Caption"]
    C --> E["Edit Caption"]
    C --> F["Delete Caption"]
    A --> G["Auto-generation"]
```

Sources: [frontend/pages/projects/_id/image-captioning/index.vue:1-133]()

## Object Detection Interface

The object detection interface allows users to identify and label objects in images using bounding boxes.

### Features
- Image display with zoom functionality
- Bounding box creation and manipulation
- Label selection for objects
- Region list in sidebar
- Visibility toggling for regions
- Selection and highlight of regions

```mermaid
flowchart TD
    A["Object Detection Interface"]
    A --> B["Image Display"]
    B --> C["Zoom Controls"]
    A --> D["Bounding Box Tool"]
    D --> E["Create Box"]
    D --> F["Resize Box"]
    D --> G["Delete Box"]
    A --> H["Label Selection"]
    A --> I["Region Management"]
    I --> J["Region List"]
    I --> K["Toggle Visibility"]
    I --> L["Highlight Region"]
```

Sources: [frontend/pages/projects/_id/object-detection/index.vue:1-329]()

## Segmentation Interface

The segmentation interface enables users to create polygon masks for regions in images.

### Features
- Image display with zoom functionality
- Polygon creation and manipulation
- Label selection for regions
- Region list in sidebar
- Visibility toggling for regions
- Selection and highlight of regions

```mermaid
flowchart TD
    A["Segmentation Interface"]
    A --> B["Image Display"]
    B --> C["Zoom Controls"]
    A --> D["Polygon Tool"]
    D --> E["Create Polygon"]
    D --> F["Edit Polygon"]
    D --> G["Delete Polygon"]
    A --> H["Label Selection"]
    A --> I["Region Management"]
    I --> J["Region List"]
    I --> K["Toggle Visibility"]
    I --> L["Highlight Region"]
```

Sources: [frontend/pages/projects/_id/segmentation/index.vue:1-332]()

## Speech to Text Interface

The speech to text interface allows users to transcribe audio files.

### Features
- Audio player with playback controls
- Multiple transcription creation
- Edit and delete functionality for transcriptions
- Support for auto-labeling to generate initial transcriptions

```mermaid
flowchart TD
    A["Speech to Text Interface"]
    A --> B["Audio Player"]
    A --> C["Transcription Management"]
    C --> D["Add Transcription"]
    C --> E["Edit Transcription"]
    C --> F["Delete Transcription"]
    A --> G["Auto-generation"]
```

Sources: [frontend/pages/projects/_id/speech-to-text/index.vue:1-122]()

## Interface Components and Functionality

### Common Toolbar Functionality

All annotation interfaces include a toolbar with these common actions:

| Action | Description |
|--------|-------------|
| Example Navigation | Move between examples in the dataset |
| Auto-labeling Toggle | Enable/disable automatic annotation |
| Guideline Display | View project guidelines |
| Review Toggle | Mark example as reviewed/confirmed |
| Clear Labels | Remove all annotations from current example |

### Auto-labeling Integration

All interfaces support auto-labeling functionality that can:
- Automatically generate annotations when enabled
- Be triggered manually or automatically for new examples
- Integrate with external APIs configured in the auto-labeling settings

### Keyboard Shortcuts

Many interfaces implement keyboard shortcuts for efficient annotation:
- Number keys for category selection in classification interfaces
- Custom key mappings defined in label configurations
- Shortcut display in label chips for visual reference

Sources: [frontend/pages/projects/_id/sequence-labeling/index.vue:59-80](), [frontend/pages/projects/_id/text-classification/index.vue:20-31]()

## Relationship to Other System Components

The annotation interfaces interact with several other components of the Doccano system:

```mermaid
flowchart LR
    A["Annotation Interfaces"]
    A <--> B["Project Settings"]
    A <--> C["Example Management"]
    A <--> D["Label Type Definitions"]
    A <--> E["Auto-labeling APIs"]
    A <--> F["User Authentication"]
    A <--> G["Export System"]
    
    subgraph "Project Configuration"
        B
        D
    end
    
    subgraph "Data Management"
        C
        G
    end
    
    subgraph "Integration"
        E
        F
    end
```

The interfaces are implemented as Vue.js pages and components that interact with the backend API through service layer abstractions. The project type determines which interface is used for a project.

Sources: [frontend/domain/models/project/project.ts:36-52](), [frontend/services/application/project/projectApplicationService.ts:45-79]()

## Technical Implementation Details

The annotation interfaces are implemented using Vue.js with the following architecture:

```mermaid
flowchart TD
    A["Vue Page Component\n(e.g., sequence-labeling/index.vue)"]
    A --> B["Layout Component\n(LayoutText)"]
    A --> C["Toolbar Components"]
    C --> C1["ToolbarLaptop"]
    C --> C2["ToolbarMobile"]
    A --> D["Task-specific Components"]
    D --> D1["EntityEditor"]
    D --> D2["LabelGroup"]
    D --> D3["Seq2seqBox"]
    D --> D4["VBoundingBox"]
    A --> E["Sidebar Components"]
    E --> E1["AnnotationProgress"]
    E --> E2["ListMetadata"]
    
    A --> F["Composables"]
    F --> F1["useExampleItem"]
    F --> F2["useLabelList"]
    F --> F3["useTeacherList"]
    F --> F4["useTextLabel"]
    
    F --> G["Services"]
    G --> G1["API Service"]
```

Each interface uses shared components for common functionality while implementing task-specific components for the annotation task itself. State management is handled through Vue.js composables that encapsulate the logic for interacting with the backend API.

Sources: [frontend/pages/projects/_id/sequence-labeling/index.vue:88-107](), [frontend/composables/useExampleItem.ts:5-51]()

---

