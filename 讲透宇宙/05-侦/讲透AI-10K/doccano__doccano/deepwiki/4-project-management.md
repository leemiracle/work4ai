<!-- source: DeepWiki mcp.deepwiki.com · repo doccano/doccano · page 4 Project Management · fetched 2026-11-19 -->

# Project Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/assets/project/creation.gif](frontend/assets/project/creation.gif)
- [frontend/components/project/ProjectList.vue](frontend/components/project/ProjectList.vue)
- [frontend/domain/models/page.ts](frontend/domain/models/page.ts)
- [frontend/domain/models/project/project.ts](frontend/domain/models/project/project.ts)
- [frontend/pages/projects/_id/comments/index.vue](frontend/pages/projects/_id/comments/index.vue)
- [frontend/pages/projects/_id/dataset/_example_id/edit.vue](frontend/pages/projects/_id/dataset/_example_id/edit.vue)
- [frontend/pages/projects/_id/guideline/index.vue](frontend/pages/projects/_id/guideline/index.vue)
- [frontend/pages/projects/_id/index.vue](frontend/pages/projects/_id/index.vue)
- [frontend/pages/projects/_id/labels/_label_id/edit.vue](frontend/pages/projects/_id/labels/_label_id/edit.vue)
- [frontend/pages/projects/_id/labels/add.vue](frontend/pages/projects/_id/labels/add.vue)
- [frontend/pages/projects/_id/labels/import.vue](frontend/pages/projects/_id/labels/import.vue)
- [frontend/pages/projects/_id/labels/index.vue](frontend/pages/projects/_id/labels/index.vue)
- [frontend/pages/projects/_id/members/index.vue](frontend/pages/projects/_id/members/index.vue)
- [frontend/pages/projects/_id/metrics/index.vue](frontend/pages/projects/_id/metrics/index.vue)
- [frontend/pages/projects/index.vue](frontend/pages/projects/index.vue)
- [frontend/repositories/project/apiProjectRepository.ts](frontend/repositories/project/apiProjectRepository.ts)
- [frontend/services/application/project/projectApplicationService.ts](frontend/services/application/project/projectApplicationService.ts)

</details>



## Overview

This document explains how projects are created, configured, and managed in Doccano. Projects serve as the core organizational units that contain examples, annotations, label types, and team members. Project Management in Doccano encompasses creating projects, configuring their settings, defining labels, managing team members, and establishing annotation guidelines.

For information on importing and exporting datasets within a project, see [Dataset Management](#5).

Sources:
- [frontend/domain/models/project/project.ts:54-166]()
- [frontend/services/application/project/projectApplicationService.ts:29-132]()

## Project Structure

The diagram below illustrates the relationships between projects and other key entities in Doccano.

```mermaid
classDiagram
    class Project {
        id: number
        name: string
        description: string
        guideline: string
        projectType: ProjectType
        enableRandomOrder: boolean
        enableSharingMode: boolean
        exclusiveCategories: boolean
        allowOverlappingSpans: boolean
        enableGraphemeMode: boolean
        useRelation: boolean
        tags: TagItem[]
        allowMemberToCreateLabelType: boolean
    }
    
    class Member {
        user: number
        role: number
        username: string
        rolename: string
    }
    
    class LabelType {
        id: number
        text: string
        prefixKey: string|null
        suffixKey: string|null
        backgroundColor: string
        textColor: string
    }
    
    class Example {
        id: number
        text: string
    }
    
    class Annotation {
        id: number
        label: number
        example: number
        user: number
    }
    
    Project "1" --> "many" Member : has
    Project "1" --> "many" LabelType : defines
    Project "1" --> "many" Example : contains
    Example "1" --> "many" Annotation : has
    LabelType "1" <-- "many" Annotation : references
    Member "1" <-- "many" Annotation : created by
```

Sources:
- [frontend/domain/models/project/project.ts:54-166]()
- [frontend/pages/projects/_id/labels/index.vue:1-193]()
- [frontend/pages/projects/_id/members/index.vue:1-156]()

## Project Types

Doccano supports different types of annotation projects. The project type determines what kind of annotations can be created and what interfaces are available to annotators.

```mermaid
graph TD
    subgraph "ProjectType"
        DC["DocumentClassification"]
        SL["SequenceLabeling"]
        S2S["Seq2seq"]
        IDSF["IntentDetectionAndSlotFilling"]
        IC["ImageClassification"]
        IM["ImageCaptioning"]
        BB["BoundingBox"]
        SEG["Segmentation"]
        S2T["Speech2text"]
    end
    
    subgraph "LabelEntityTypes"
        Category["Category Labels"]
        Span["Span Labels"]
        Relation["Relation Labels"]
    end
    
    DC --> Category
    SL --> Span
    S2S -.-> No["No Label Types"]
    IDSF --> Category
    IDSF --> Span
    IC --> Category
    IM -.-> No
    BB --> Category
    SEG --> Category
    S2T -.-> No
    
    Span --> |"if useRelation=true"| Relation
```

Sources:
- [frontend/domain/models/project/project.ts:3-23]()
- [frontend/domain/models/project/project.ts:36-52]()

The following table provides details about each project type and its supported label types:

| Project Type | Description | Category | Span | Relation |
|--------------|-------------|----------|------|----------|
| DocumentClassification | Text classification | ✓ | ✗ | ✗ |
| SequenceLabeling | Named entity recognition | ✗ | ✓ | Optional |
| Seq2seq | Machine translation | ✗ | ✗ | ✗ |
| IntentDetectionAndSlotFilling | Intent classification and entity extraction | ✓ | ✓ | ✗ |
| ImageClassification | Image classification | ✓ | ✗ | ✗ |
| ImageCaptioning | Generating captions for images | ✗ | ✗ | ✗ |
| BoundingBox | Object detection with bounding boxes | ✓ | ✗ | ✗ |
| Segmentation | Image segmentation | ✓ | ✗ | ✗ |
| Speech2text | Speech recognition | ✗ | ✗ | ✗ |

Sources:
- [frontend/domain/models/project/project.ts:36-52]()
- [frontend/domain/models/project/project.ts:127-165]()

## Project Creation and Configuration

### Project Creation Flow

The diagram below illustrates the basic workflow for creating and configuring a project in Doccano:

```mermaid
sequenceDiagram
    actor User
    participant ProjectPage as "Projects Page"
    participant ProjectCreateForm as "Project Creation Form"
    participant ProjectService as "ProjectApplicationService"
    participant ProjectModel as "Project Model"
    participant APIProjectRepo as "APIProjectRepository"
    participant Backend as "Django Backend"
    
    User->>ProjectPage: Click "Create" button
    ProjectPage->>ProjectCreateForm: Navigate to project creation form
    User->>ProjectCreateForm: Fill project details
    ProjectCreateForm->>ProjectService: Call create() method
    ProjectService->>ProjectModel: Create Project instance
    ProjectModel-->>ProjectService: Validate project data
    ProjectService->>APIProjectRepo: Call create() method
    APIProjectRepo->>Backend: POST /projects
    Backend-->>APIProjectRepo: Return created project
    APIProjectRepo-->>ProjectService: Return Project model
    ProjectService-->>ProjectCreateForm: Return created project
    ProjectCreateForm->>User: Redirect to project settings
```

Sources:
- [frontend/pages/projects/index.vue:1-112]()
- [frontend/services/application/project/projectApplicationService.ts:45-79]()
- [frontend/repositories/project/apiProjectRepository.ts:97-102]()

### Project Settings

When creating or editing a project, the following settings can be configured:

| Setting | Description | Default |
|---------|-------------|---------|
| `name` | Project name (1-100 characters) | Required |
| `description` | Project description | Required |
| `projectType` | Type of annotation project | Required |
| `guideline` | Annotation guidelines in Markdown | Empty string |
| `enableRandomOrder` | Present examples in random order | false |
| `enableSharingMode` | Allow collaborative annotation | false |
| `exclusiveCategories` | Restrict to single category per example | false |
| `allowOverlappingSpans` | Allow spans to overlap | true |
| `enableGraphemeMode` | Enable grapheme mode for character-level annotations | false |
| `useRelation` | Enable relation annotations between spans | false |
| `allowMemberToCreateLabelType` | Allow members to create label types | false |
| `tags` | Project tags for organization | [] |

Sources:
- [frontend/domain/models/project/project.ts:54-93]()
- [frontend/services/application/project/projectApplicationService.ts:6-19]()

### Project Validation

The `Project` class includes several validation rules to ensure data integrity:

1. Project name must be between 1 and 100 characters
2. Project description is required
3. Project type must be one of the supported types

If any validation fails during project creation or update, an error is thrown with an appropriate message.

Sources:
- [frontend/domain/models/project/project.ts:25-34]()
- [frontend/domain/models/project/project.ts:76-89]()

## Label Management

Labels are defined at the project level and are used during the annotation process. Depending on the project type, different label types can be defined.

### Label Type Hierarchy

```mermaid
graph TD
    Project --> |"if canDefineCategory"| CategoryLabels["Category Labels"]
    Project --> |"if canDefineSpan"| SpanLabels["Span Labels"]
    Project --> |"if useRelation=true"| RelationLabels["Relation Labels"]
    
    CategoryLabels --> Categories["Document Categories / Image Classes"]
    SpanLabels --> Entities["Text Entities / Named Entities"]
    RelationLabels --> Relations["Entity Relations"]
```

Sources:
- [frontend/pages/projects/_id/labels/index.vue:1-193]()
- [frontend/domain/models/project/project.ts:36-52]()

### Label Type Management

Doccano provides interfaces for managing label types:

1. **Adding Labels**: Administrators can create new label types with text, color, and keyboard shortcuts
2. **Editing Labels**: Existing labels can be modified
3. **Deleting Labels**: Labels can be removed (does not affect existing annotations)
4. **Importing/Exporting Labels**: Labels can be imported from or exported to files

Sources:
- [frontend/pages/projects/_id/labels/index.vue:1-193]()
- [frontend/pages/projects/_id/labels/add.vue:1-100]()
- [frontend/pages/projects/_id/labels/_label_id/edit.vue:1-82]()
- [frontend/pages/projects/_id/labels/import.vue:1-68]()

The table below shows the attributes for label types:

| Attribute | Description |
|-----------|-------------|
| `text` | Label text (displayed to annotators) |
| `prefixKey` | Optional keyboard shortcut prefix |
| `suffixKey` | Optional keyboard shortcut suffix |
| `backgroundColor` | Background color for the label |
| `textColor` | Text color for the label |

Sources:
- [frontend/pages/projects/_id/labels/add.vue:47-53]()

### Label Access Control

The project setting `allowMemberToCreateLabelType` determines who can create and manage labels:

- If `true`: Project members can create label types
- If `false`: Only project administrators can create label types

Sources:
- [frontend/pages/projects/_id/labels/index.vue:62-74]()
- [frontend/domain/models/project/project.ts:71]()

## Team Collaboration

Projects in Doccano support collaborative annotation with team members who can be assigned different roles.

### Member Roles

```mermaid
graph TD
    subgraph "Member Roles"
        Admin["Project Admin"]
        Annotator["Annotator"]
    end
    
    Admin --> |"Can"| ManageProject["Manage Project Settings"]
    Admin --> |"Can"| ManageMembers["Add/Remove Members"]
    Admin --> |"Can"| ManageLabels["Manage Label Types"]
    Admin --> |"Can"| ExportData["Export Data"]
    Admin --> |"Can"| ViewMetrics["View Project Metrics"]
    Admin --> |"Can"| Annotate["Annotate Examples"]
    
    Annotator --> |"Can"| Annotate
    Annotator --> |"Can (if allowed)"| ManageLabels
```

Sources:
- [frontend/pages/projects/_id/members/index.vue:1-156]()

### Member Management

Project administrators can:

1. Add members to the project
2. Assign roles to members
3. Remove members from the project
4. View member activity in the project metrics

Sources:
- [frontend/pages/projects/_id/members/index.vue:1-156]()
- [frontend/pages/projects/_id/metrics/index.vue:1-88]()

## Project Guidelines

Guidelines provide instructions to annotators about how to annotate examples in the project. The guidelines can be written in Markdown format and are accessible to all project members.

```mermaid
graph TD
    Admin["Project Admin"] -->|"Creates/Edits"| Guidelines["Project Guidelines"]
    Guidelines -->|"Referenced by"| Annotators["Annotators"]
    Guidelines -->|"Stored in"| Project["Project.guideline"]
    Guidelines -->|"Edited with"| MarkdownEditor["Markdown Editor"]
```

Sources:
- [frontend/pages/projects/_id/guideline/index.vue:1-67]()

The guidelines editor uses Toast UI Editor to provide a rich Markdown editing experience with preview capabilities.

Sources:
- [frontend/pages/projects/_id/guideline/index.vue:1-67]()

## Project Listing and Search

Doccano provides a project list page where users can:

1. View all available projects
2. Search for projects by name
3. Sort projects by various criteria
4. Delete projects
5. Clone existing projects

```mermaid
sequenceDiagram
    actor User
    participant ProjectList as "Project List Component"
    participant ProjectService as "ProjectApplicationService" 
    participant APIProjectRepo as "APIProjectRepository"
    
    User->>ProjectList: Search or filter projects
    ProjectList->>ProjectService: list(query)
    ProjectService->>APIProjectRepo: list(searchQuery)
    APIProjectRepo->>Backend: GET /projects?limit=&offset=&q=&ordering=
    Backend-->>APIProjectRepo: Return project list
    APIProjectRepo-->>ProjectService: Return Page<Project>
    ProjectService-->>ProjectList: Return Page<Project>
    ProjectList->>User: Display project list
```

Sources:
- [frontend/pages/projects/index.vue:1-112]()
- [frontend/components/project/ProjectList.vue:1-144]()
- [frontend/services/application/project/projectApplicationService.ts:32-39]()
- [frontend/repositories/project/apiProjectRepository.ts:72-89]()

### Project Search and Pagination

The project list supports:

1. Text search (filtering by project name, description, etc.)
2. Pagination of results
3. Sorting by name, project type, creation date, or author

Sources:
- [frontend/components/project/ProjectList.vue:81-127]()
- [frontend/repositories/project/apiProjectRepository.ts:9-25]()
- [frontend/repositories/project/apiProjectRepository.ts:73-79]()

## Project Metrics and Statistics

Project administrators can view metrics and statistics about the annotation progress and label distribution.

```mermaid
graph TD
    subgraph "Project Metrics"
        MemberProgress["Member Progress"]
        CategoryDistribution["Category Distribution"]
        SpanDistribution["Span Distribution"]
        RelationDistribution["Relation Distribution"]
    end
    
    Project --> |"has"| MemberProgress
    Project --> |"if canDefineCategory"| CategoryDistribution
    Project --> |"if canDefineSpan"| SpanDistribution
    Project --> |"if canDefineRelation"| RelationDistribution
    
    MemberProgress --> |"shows"| AnnotatorStats["Annotator Statistics"]
    CategoryDistribution --> |"shows"| CategoryCounts["Category Label Counts"]
    SpanDistribution --> |"shows"| SpanCounts["Span Label Counts"]
    RelationDistribution --> |"shows"| RelationCounts["Relation Label Counts"]
```

Sources:
- [frontend/pages/projects/_id/metrics/index.vue:1-88]()

The metrics page provides visualization of:

1. Member annotation progress
2. Distribution of category labels
3. Distribution of span labels
4. Distribution of relation labels (if enabled)

These metrics help project administrators monitor annotation progress and identify potential issues or biases in the dataset.

Sources:
- [frontend/pages/projects/_id/metrics/index.vue:1-88]()

## Project Comments

Project administrators can view and manage comments left by annotators during the annotation process. Comments can be useful for:

1. Identifying ambiguous examples
2. Documenting annotation decisions
3. Communicating between team members about specific examples

Sources:
- [frontend/pages/projects/_id/comments/index.vue:1-110]()

---

