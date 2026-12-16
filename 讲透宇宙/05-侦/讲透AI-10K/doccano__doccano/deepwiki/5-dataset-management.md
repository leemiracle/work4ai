<!-- source: DeepWiki mcp.deepwiki.com · repo doccano/doccano · page 5 Dataset Management · fetched 2026-11-19 -->

# Dataset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/data_import/celery_tasks.py](backend/data_import/celery_tasks.py)
- [backend/data_import/datasets.py](backend/data_import/datasets.py)
- [backend/data_import/pipeline/catalog.py](backend/data_import/pipeline/catalog.py)
- [backend/data_import/pipeline/examples.py](backend/data_import/pipeline/examples.py)
- [backend/data_import/pipeline/exceptions.py](backend/data_import/pipeline/exceptions.py)
- [backend/data_import/tests/data/images/1500x500.jpeg](backend/data_import/tests/data/images/1500x500.jpeg)
- [backend/data_import/tests/data/images/example.ico](backend/data_import/tests/data/images/example.ico)
- [backend/data_import/tests/test_catalog.py](backend/data_import/tests/test_catalog.py)
- [backend/data_import/tests/test_examples.py](backend/data_import/tests/test_examples.py)
- [backend/data_import/tests/test_tasks.py](backend/data_import/tests/test_tasks.py)
- [backend/data_import/urls.py](backend/data_import/urls.py)
- [backend/data_import/views.py](backend/data_import/views.py)
- [backend/examples/serializers.py](backend/examples/serializers.py)
- [frontend/components/example/ActionMenu.vue](frontend/components/example/ActionMenu.vue)
- [frontend/components/example/AudioList.vue](frontend/components/example/AudioList.vue)
- [frontend/components/example/DocumentList.vue](frontend/components/example/DocumentList.vue)
- [frontend/components/example/FormAssignment.vue](frontend/components/example/FormAssignment.vue)
- [frontend/components/example/FormResetAssignment.vue](frontend/components/example/FormResetAssignment.vue)
- [frontend/components/example/ImageList.vue](frontend/components/example/ImageList.vue)
- [frontend/domain/models/example/example.ts](frontend/domain/models/example/example.ts)
- [frontend/domain/models/example/exampleRepository.ts](frontend/domain/models/example/exampleRepository.ts)
- [frontend/pages/projects/_id/dataset/index.vue](frontend/pages/projects/_id/dataset/index.vue)
- [frontend/plugins/repositories.ts](frontend/plugins/repositories.ts)
- [frontend/repositories/example/apiAssignmentRepository.ts](frontend/repositories/example/apiAssignmentRepository.ts)
- [frontend/repositories/example/apiDocumentRepository.ts](frontend/repositories/example/apiDocumentRepository.ts)
- [frontend/services/application/example/exampleApplicationService.ts](frontend/services/application/example/exampleApplicationService.ts)
- [frontend/services/application/example/exampleData.ts](frontend/services/application/example/exampleData.ts)

</details>



This document explains the dataset management system in Doccano, which is responsible for importing, viewing, searching, managing, and assigning examples for annotation projects. Dataset management is the critical link between project creation and the annotation process, enabling users to work with data that requires labeling.

For information about importing and exporting data specifically, see the Data Import [5.1](#5.1) and Data Export [5.2](#5.2) pages.

## Overview of Dataset Management

The dataset management system provides several key capabilities:

- Viewing and filtering examples in a dataset
- Selecting examples for operations like deletion
- Assigning examples to specific annotators
- Tracking annotation progress of examples
- Managing example metadata

### Dataset Management Workflow

```mermaid
graph TB
    Upload["Upload Files"] --> Import["Import Process"]
    Import --> Dataset["Dataset Storage"]
    Dataset --> View["View Examples"]
    View --> Assign["Assign to Annotators"]
    View --> Delete["Delete Examples"]
    View --> Navigate["Navigate to Annotation"]
    Assign --> Annotate["Annotation Process"]
    Annotate --> Dataset
```

Sources:
- [frontend/pages/projects/_id/dataset/index.vue:1-243]()
- [backend/data_import/celery_tasks.py:1-74]()

## Dataset Interface

The dataset interface adapts to display examples appropriately based on the project type. Doccano uses different list components to render text, image, or audio examples.

### Component Architecture

```mermaid
graph TD
    DatasetPage["Dataset Page (index.vue)"] --> ActionMenu["ActionMenu.vue"]
    DatasetPage --> ProjectType{"Project Type?"}
    DatasetPage --> DialogComponents["Dialogs (Delete, Assignment, etc.)"]
    
    ProjectType -- "Text Project" --> DocumentList["DocumentList.vue"]
    ProjectType -- "Image Project" --> ImageList["ImageList.vue"] 
    ProjectType -- "Audio Project" --> AudioList["AudioList.vue"]
    
    ActionMenu --> ImportAction["Import Action"]
    ActionMenu --> ExportAction["Export Action"]
    ActionMenu --> AssignAction["Assign Action"]
    ActionMenu --> ResetAction["Reset Assignment Action"]
    
    DocumentList --> SearchFilter["Search & Filter"]
    ImageList --> SearchFilter
    AudioList --> SearchFilter
    
    DocumentList --> Pagination["Pagination"]
    ImageList --> Pagination
    AudioList --> Pagination
```

Sources:
- [frontend/pages/projects/_id/dataset/index.vue:45-84]()
- [frontend/components/example/ActionMenu.vue:1-51]()
- [frontend/components/example/DocumentList.vue:1-224]()
- [frontend/components/example/ImageList.vue:1-232]()
- [frontend/components/example/AudioList.vue:1-228]()

The dataset page renders different list components based on the project type with this conditional logic:

```
<image-list v-if="project.isImageProject" ... />
<audio-list v-else-if="project.isAudioProject" ... />
<document-list v-else ... />
```

## Example Display and Status

Each example in the dataset has metadata and a status indicating progress:

| Status | Description |
|--------|-------------|
| Finished | Example has been confirmed as completely annotated |
| In progress | Example has not been confirmed as complete |

The list interface shows:
- Status indicators
- Example content (text, image, or audio)
- Metadata
- Assignee information (for project admins)
- Action buttons (annotate, edit)

Sources:
- [frontend/components/example/DocumentList.vue:32-35]()
- [frontend/components/example/ImageList.vue:32-35]()
- [frontend/components/example/AudioList.vue:32-35]()

## Example Management Operations

### Bulk Operations

Project administrators can perform bulk operations on selected examples:

1. **Deletion**: Delete selected examples or all examples
2. **Assignment**: Assign selected examples to specific annotators
3. **Reset Assignment**: Clear all assignments

```mermaid
graph LR
    Select["Select Examples"] --> Actions["Choose Action"]
    Actions -- "Delete" --> Delete["Delete Selected"]
    Actions -- "Delete All" --> DeleteAll["Delete All Examples"]
    Actions -- "Assign" --> AssignDialog["Open Assignment Dialog"]
    Actions -- "Reset" --> ResetDialog["Open Reset Dialog"]
    
    AssignDialog --> ApplyAssignment["Apply Assignments"]
    ResetDialog --> ClearAssignments["Clear All Assignments"]
```

Sources:
- [frontend/pages/projects/_id/dataset/index.vue:10-43]()
- [frontend/pages/projects/_id/dataset/index.vue:183-232]()

### Individual Example Operations

For individual examples, users can:

1. **Navigate to annotation**: Open the annotation interface for a specific example
2. **Edit**: Edit example text (for text projects)
3. **Assign**: Assign the example to specific annotators
4. **Unassign**: Remove assignments from the example

Sources:
- [frontend/components/example/DocumentList.vue:69-76]()
- [frontend/components/example/ImageList.vue:75-79]()
- [frontend/components/example/AudioList.vue:71-75]()

## Example Assignment System

The assignment system allows project administrators to distribute annotation work among team members, which is particularly useful for large datasets.

### Assignment Strategies

Three assignment strategies are supported:

| Strategy | Description |
|----------|-------------|
| Weighted Sequential | Assigns examples in order based on specified user workload percentages |
| Weighted Random | Assigns examples randomly based on specified user workload percentages |
| Sampling without Replacement | Assigns examples randomly without replacement to users |

```mermaid
graph TD
    Assignment["FormAssignment.vue"] --> Strategy["Select Strategy"]
    Strategy --> Allocation["Set Workload Percentages"]
    Allocation --> Submit["Submit Assignment"]
    Submit --> Repository["apiAssignmentRepository.bulkAssign()"]
    Repository --> Backend["Backend Processing"]
    Backend --> Database["Update Database"]
    
    Assignment -.-> Manual["Manual Assignment"]
    Manual --> IndividualAssign["Assign Single Example"]
    IndividualAssign --> UpdateUI["Update UI"]
```

Sources:
- [frontend/components/example/FormAssignment.vue:1-139]()
- [frontend/repositories/example/apiAssignmentRepository.ts:1-29]()
- [frontend/pages/projects/_id/dataset/index.vue:213-232]()

The assignment dialog allows setting workload percentages for each team member. The total weight must equal 100% for weighted strategies.

## Searching and Filtering

The dataset interface includes powerful search capabilities to filter examples.

### Search Syntax

The search functionality supports a query syntax for targeted filtering:

```
label:positive        # Find examples with "positive" label
assignee:john         # Find examples assigned to user "john"
example text          # Find examples containing "example text"
```

Search parameters are parsed in the frontend and converted to query parameters for the API:

```mermaid
graph LR
    SearchInput["Search Input"] --> ParseQuery["Parse Query"]
    ParseQuery --> ExtractParams["Extract Special Parameters"]
    ExtractParams --> BuildQuery["Build URL Parameters"]
    BuildQuery --> ApiRequest["API Request"]
    ApiRequest --> FilteredResults["Filtered Results"]
```

Sources:
- [frontend/repositories/example/apiDocumentRepository.ts:37-72]()
- [frontend/components/example/DocumentList.vue:165-190]()
- [frontend/components/example/ImageList.vue:165-194]()
- [frontend/components/example/AudioList.vue:165-190]()

## Backend Integration

### API Communication Flow

The dataset management system communicates with the backend through several layers:

```mermaid
graph TD
    Components["Vue Components"] --> Service["ExampleApplicationService"]
    Service --> Repository["APIExampleRepository"]
    Repository --> ApiService["ApiService"]
    ApiService --> BackendAPI["Django REST Framework API"]
    
    BackendAPI --> ExampleListEndpoint["/projects/{id}/examples"]
    BackendAPI --> ExampleDetailEndpoint["/projects/{id}/examples/{id}"]
    BackendAPI --> AssignmentEndpoint["/projects/{id}/assignments"]
    
    ExampleListEndpoint --> ListExamples["GET: List Examples"]
    ExampleListEndpoint --> CreateExample["POST: Create Example"]
    ExampleListEndpoint --> DeleteExamples["DELETE: Delete Examples"]
    
    ExampleDetailEndpoint --> GetExample["GET: Get Example"]
    ExampleDetailEndpoint --> UpdateExample["PATCH: Update Example"]
    
    AssignmentEndpoint --> AssignExample["POST: Assign Example"]
    AssignmentEndpoint --> BulkAssign["POST: Bulk Assign"]
    AssignmentEndpoint --> ResetAssignments["DELETE: Reset Assignments"]
```

Sources:
- [frontend/services/application/example/exampleApplicationService.ts:1-75]()
- [frontend/repositories/example/apiDocumentRepository.ts:1-128]()
- [frontend/repositories/example/apiAssignmentRepository.ts:1-29]()
- [frontend/plugins/repositories.ts:1-129]()

### Example Data Model

Examples are represented by the `ExampleItem` class in the frontend, which contains:

- `id`: Unique identifier
- `text`: Example content (for text projects)
- `meta`: Metadata as JSON object
- `isConfirmed`: Whether annotation is complete
- `fileUrl`: URL for image/audio files
- `assignments`: Array of assignment information

Sources:
- [frontend/domain/models/example/example.ts:1-37]()
- [frontend/services/application/example/exampleData.ts:1-44]()
- [backend/examples/serializers.py:27-70]()

## Pagination and Performance

To handle large datasets efficiently, the dataset interface implements pagination:

1. The list views fetch a limited number of examples per page (default: 10)
2. Page navigation controls allow moving through the dataset
3. Page size can be adjusted (10, 50, or 100 items per page)

When navigation parameters change, the component debounces API calls to prevent excessive requests:

```javascript
watch: {
  '$route.query': _.debounce(function () {
    this.$fetch()
  }, 1000)
}
```

Sources:
- [frontend/components/example/DocumentList.vue:12-17]()
- [frontend/pages/projects/_id/dataset/index.vue:170-175]()

## Summary

The Dataset Management system provides a comprehensive interface for managing examples within annotation projects. Its key features include:

- Adaptive display for different project types (text, image, audio)
- Example selection and bulk operations
- Powerful search and filtering
- Flexible assignment strategies
- Integration with annotation workflows

This system forms the bridge between data import and the annotation process, enabling project administrators to efficiently manage their datasets and distribute work among team members.

---

