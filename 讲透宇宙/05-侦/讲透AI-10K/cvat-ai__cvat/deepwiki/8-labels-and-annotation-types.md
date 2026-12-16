<!-- source: DeepWiki mcp.deepwiki.com · repo cvat-ai/cvat · page 8 Labels and Annotation Types · fetched 2026-11-19 -->

# Labels and Annotation Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.d/20260813_145620_mzhiltsov_update_schema.md](changelog.d/20260813_145620_mzhiltsov_update_schema.md)
- [changelog.d/20260814_082117_sekachev.bs_fixed_10228.md](changelog.d/20260814_082117_sekachev.bs_fixed_10228.md)
- [changelog.d/20260814_132543_parman_fix_11034.md](changelog.d/20260814_132543_parman_fix_11034.md)
- [cvat-core/src/labels.ts](cvat-core/src/labels.ts)
- [cvat-ui/src/components/labels-editor/common.ts](cvat-ui/src/components/labels-editor/common.ts)
- [cvat-ui/src/components/labels-editor/constructor-viewer-item.tsx](cvat-ui/src/components/labels-editor/constructor-viewer-item.tsx)
- [cvat-ui/src/components/labels-editor/label-form.tsx](cvat-ui/src/components/labels-editor/label-form.tsx)
- [cvat-ui/src/components/labels-editor/labels-editor.tsx](cvat-ui/src/components/labels-editor/labels-editor.tsx)
- [cvat-ui/src/components/labels-editor/pick-from-model.tsx](cvat-ui/src/components/labels-editor/pick-from-model.tsx)
- [cvat-ui/src/components/labels-editor/raw-viewer.tsx](cvat-ui/src/components/labels-editor/raw-viewer.tsx)
- [cvat-ui/src/components/labels-editor/skeleton-configurator.tsx](cvat-ui/src/components/labels-editor/skeleton-configurator.tsx)
- [cvat-ui/src/components/labels-editor/skeleton-element-context-menu.tsx](cvat-ui/src/components/labels-editor/skeleton-element-context-menu.tsx)
- [cvat-ui/src/components/labels-editor/styles.scss](cvat-ui/src/components/labels-editor/styles.scss)
- [cvat-ui/src/components/model-runner-modal/detector-runner.tsx](cvat-ui/src/components/model-runner-modal/detector-runner.tsx)
- [cvat-ui/src/components/model-runner-modal/labels-mapper.tsx](cvat-ui/src/components/model-runner-modal/labels-mapper.tsx)
- [cvat-ui/src/components/model-runner-modal/object-mapper.tsx](cvat-ui/src/components/model-runner-modal/object-mapper.tsx)
- [cvat-ui/src/components/model-runner-modal/styles.scss](cvat-ui/src/components/model-runner-modal/styles.scss)
- [cvat-ui/src/utils/compute-text-color.ts](cvat-ui/src/utils/compute-text-color.ts)
- [cvat/apps/lambda_manager/serializers.py](cvat/apps/lambda_manager/serializers.py)
- [tests/cypress/e2e/actions_projects_models/case_116_creating_project_by_inserting_labels_from_task.js](tests/cypress/e2e/actions_projects_models/case_116_creating_project_by_inserting_labels_from_task.js)
- [tests/cypress/e2e/actions_tasks/case_117_paste_labels_from_another_task.js](tests/cypress/e2e/actions_tasks/case_117_paste_labels_from_another_task.js)
- [tests/cypress/e2e/actions_tasks/case_66_rename_label_raw_editor.js](tests/cypress/e2e/actions_tasks/case_66_rename_label_raw_editor.js)
- [tests/cypress/e2e/issues_prs/issue_2411_deleting_attributes.js](tests/cypress/e2e/issues_prs/issue_2411_deleting_attributes.js)
- [tests/cypress/e2e/issues_prs2/issue_1498_message_ui_raw_labels_wrong.js](tests/cypress/e2e/issues_prs2/issue_1498_message_ui_raw_labels_wrong.js)

</details>



This page documents the CVAT label system, the hierarchy of annotation types, and the integration between labels and annotation objects. Labels define the schema (metadata) for annotations, while annotation objects represent the actual geometric or semantic data on a frame.

## Label System and Attributes

Labels in CVAT are structured entities that define what can be annotated within a project or task. Each label contains a name, a color, and a set of attributes. Attributes are metadata fields attached to a label, supporting several input types: `SELECT`, `RADIO`, `CHECKBOX`, `TEXT`, and `NUMBER` [cvat-ui/src/components/labels-editor/label-form.tsx:29-35]().

### Label Structure
The system distinguishes between basic labels and complex structures like skeletons. A label's behavior is often dictated by its `LabelType` [cvat-ui/src/components/labels-editor/common.ts:7-8](). Validation for these structures is handled by `validateParsedLabel` which ensures unique names and correct attribute formats [cvat-ui/src/components/labels-editor/common.ts:105-145]().

| Entity | Description | Code Reference |
| :--- | :--- | :--- |
| `SerializedLabel` | The interface for label data transferred between client and server. | [cvat-ui/src/components/labels-editor/common.ts:16]() |
| `AttributeType` | Enum defining UI elements for attribute input (Select, Radio, etc.). | [cvat-ui/src/components/labels-editor/label-form.tsx:29-35]() |
| `SkeletonConfiguration` | Specific structure for labels containing sublabels and an SVG template. | [cvat-ui/src/components/labels-editor/common.ts:10-14]() |
| `LabelOptColor` | Type alias for SerializedLabel used during editor operations. | [cvat-ui/src/components/labels-editor/common.ts:16]() |

For details on managing labels via the UI, see [Label Editor](#8.1).

## Annotation Type Hierarchy

CVAT implements a robust class hierarchy for annotation objects in `cvat-core`. Objects are generally categorized as **Shapes** (fixed to a single frame), **Tracks** (interpolated across multiple frames), or **Tags** (frame-level classification).

### Code Entity Space Mapping
The following diagram illustrates how natural language annotation concepts map to the internal class hierarchy.

Title: Annotation Object Class Hierarchy
```mermaid
classDiagram
    class "Drawn" ["Drawn (cvat-core/src/annotations-objects)"] {
        <<abstract>>
        +clientID: number
        +label: Label
        +attributes: Map
    }
    class "Shape" ["Shape (cvat-core/src/annotations-objects/shape.ts)"] {
        +points: number[]
        +occluded: boolean
        +outside: boolean
        +toJSON()
    }
    class "Track" ["Track (cvat-core/src/annotations-objects/track.ts)"] {
        +shapes: Record~number, TrackedShape~
        +getPosition(frame)
    }
    class "Tag" ["Tag (cvat-core/src/annotations-objects/tag.ts)"] {
        +toJSON()
    }
    class "SkeletonShape" ["SkeletonShape (cvat-core/src/annotations-objects/skeleton-shape.ts)"] {
        +elements: Shape[]
    }
    class "SkeletonTrack" ["SkeletonTrack (cvat-core/src/annotations-objects/skeleton-track.ts)"] {
        +elements: Track[]
    }

    "Drawn" <|-- "Shape"
    "Drawn" <|-- "Track"
    "Drawn" <|-- "ImageObject"
    "ImageObject" <|-- "Tag"
    "Shape" <|-- "SkeletonShape"
    "Track" <|-- "SkeletonTrack"
```
Sources: [cvat-core/src/labels.ts:15-25](), [cvat-ui/src/components/labels-editor/common.ts:147-150]().

For a full list of geometric types (Rectangle, Polygon, Mask, etc.), see [Annotation Object Types](#8.2).

## Skeleton Configurator

The Skeleton Configurator is a specialized tool within the Label Editor used to define hierarchical "keypoint" structures. It allows users to:
1.  **Define Keypoints**: Create sublabels that represent individual joints or points [cvat-ui/src/components/labels-editor/skeleton-configurator.tsx:85]().
2.  **Define Edges**: Draw connections between keypoints to form a skeletal structure [cvat-ui/src/components/labels-editor/skeleton-configurator.tsx:194-199]().
3.  **SVG Template**: The configurator generates an SVG template that stores the spatial relationship between sublabels. The `toSVGCoord` utility handles coordinate transformations during this process [cvat-ui/src/components/labels-editor/common.ts:195-205]().

When a Skeleton is annotated, the system instantiates a `SkeletonShape` or `SkeletonTrack` which manages a collection of child objects for each keypoint.

Sources: [cvat-ui/src/components/labels-editor/skeleton-configurator.tsx:64-111](), [cvat-ui/src/components/labels-editor/common.ts:147-178]().

## Model-Runner Integration

The Model-Runner enables auto-annotation by mapping labels from an AI model (e.g., a Nuclio function) to the labels defined in a CVAT task.

### Label Mapping Logic
Because model labels often differ from task labels, the `DetectorRunner` component provides a `LabelsMapperComponent` [cvat-ui/src/components/model-runner-modal/detector-runner.tsx:24](). This allows users to:
*   Map model class names to task label names using `FullMapping` [cvat-ui/src/components/model-runner-modal/detector-runner.tsx:24]().
*   Map model attributes to task attributes.
*   Configure thresholds, Region of Interest (ROI), and cleanup options [cvat-ui/src/components/model-runner-modal/detector-runner.tsx:47-54]().

The backend uses `FunctionCallRequestSerializer` to process these mappings when triggering Nuclio functions [cvat/apps/lambda_manager/serializers.py:28-51]().

Title: Model to Task Label Mapping Flow
```mermaid
graph TD
    subgraph "Model Space (MLModel)"
        M_Label["MLModel.labels"]
    end

    subgraph "Mapping Logic (detector-runner.tsx)"
        MapFunc["convertMappingToServer(mapping: FullMapping)"]
        UI_Map["LabelsMapperComponent"]
        Body["AnnotateTaskRequestBody"]
    end

    subgraph "Task Space (engine.Label)"
        T_Label["task.labels"]
    end

    subgraph "Backend API (lambda_manager)"
        Serial["FunctionCallRequestSerializer"]
    end

    M_Label --> UI_Map
    T_Label --> UI_Map
    UI_Map --> MapFunc
    MapFunc --> Body
    Body --> Serial
    Serial -->|JSON| Nuclio["Nuclio / Serverless"]
```
Sources: [cvat-ui/src/components/model-runner-modal/detector-runner.tsx:56-73](), [cvat/apps/lambda_manager/serializers.py:9-21](), [cvat-ui/src/components/model-runner-modal/object-mapper.tsx:31-48]().

## Related Pages
*   **[Label Editor](#8.1)**: Deep dive into the UI for creating and editing labels, attributes, and skeleton templates.
*   **[Annotation Object Types](#8.2)**: Detailed technical specifications for every geometric annotation type and their interpolation logic.

Sources: [cvat-ui/src/components/labels-editor/labels-editor.tsx:43-55](), [cvat-ui/src/components/labels-editor/raw-viewer.tsx:137-152]().

---

