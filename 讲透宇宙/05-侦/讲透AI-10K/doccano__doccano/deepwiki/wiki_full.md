# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [docker/.env.example](docker/.env.example)
- [docs/advanced/auto_labelling_config.md](docs/advanced/auto_labelling_config.md)
- [docs/images/auto-labeling/custom_rest_request_body.png](docs/images/auto-labeling/custom_rest_request_body.png)
- [docs/images/auto-labeling/custom_rest_request_parameters.png](docs/images/auto-labeling/custom_rest_request_parameters.png)
- [docs/images/auto-labeling/custom_rest_request_template.png](docs/images/auto-labeling/custom_rest_request_template.png)
- [docs/images/auto-labeling/custom_rest_request_test_parameters.png](docs/images/auto-labeling/custom_rest_request_test_parameters.png)
- [docs/install_and_upgrade_doccano.md](docs/install_and_upgrade_doccano.md)

</details>



Doccano is an open-source text annotation tool designed for humans to create labeled data for machine learning tasks. This document provides a high-level overview of Doccano's architecture, key components, and workflows. For detailed installation instructions, see [Installation & Deployment](#2).

## What is Doccano?

Doccano is a collaborative annotation platform that supports various natural language processing (NLP) annotation tasks. It enables users to create labeled datasets for tasks such as text classification, sequence labeling (named entity recognition), and sequence-to-sequence (text summarization). The system features a web-based interface for annotating documents, managing projects, and exporting labeled datasets.

Sources: [README.md:1-10]()

## Key Features

Doccano offers a comprehensive set of features for text annotation projects:

| Feature | Description |
|---------|-------------|
| Collaborative annotation | Multiple users can work on the same project with role-based access control |
| Multi-language support | Supports annotation in various languages |
| Mobile support | Responsive design works on mobile devices |
| Dark theme | UI supports light and dark themes |
| RESTful API | Programmatic access to Doccano functionality |
| Multiple annotation types | Supports text classification, sequence labeling, seq2seq, and more |
| Import/Export | Support for various file formats for data import and export |
| Auto-labeling | Integration with external services to automatically pre-label data |

Sources: [README.md:22-29](), [docs/advanced/auto_labelling_config.md:1-14]()

## High-Level Architecture

Doccano follows a classic three-tier architecture:

```mermaid
graph TB
    subgraph "User Interface Layer"
        Frontend["Frontend (Vue.js)"]
    end
    
    subgraph "Application Layer"
        Backend["Backend API (Django)"]
        TaskQueue["Task Queue (Celery)"]
    end
    
    subgraph "Data Layer"
        DB["Database (SQLite/PostgreSQL)"]
    end
    
    Users["Users"] --> Frontend
    Frontend <--> Backend
    Backend <--> DB
    Backend <--> TaskQueue
    TaskQueue --> ImportExport["Data Import/Export"]
    TaskQueue --> AutoLabeling["Auto Labeling"]
```

**Architecture Components:**

1. **User Interface Layer**: Vue.js-based frontend application that provides the user interface for annotation, project management, and other features.

2. **Application Layer**:
   - **Backend API**: Django REST Framework-based API that handles authentication, project management, data storage, and business logic.
   - **Task Queue**: Celery-based asynchronous task processing for time-consuming operations like data import/export.

3. **Data Layer**: Database for storing projects, examples, annotations, and user information. Supports SQLite (default) and PostgreSQL.

Sources: [README.md:32-38](), [docs/install_and_upgrade_doccano.md:71-102]()

## Core Business Components

```mermaid
graph TD
    subgraph "Project Management"
        ProjectCreation["Project Creation"]
        ProjectSettings["Project Settings"]
        MemberManagement["Member Management"]
        LabelDefinition["Label Type Definition"]
    end
    
    subgraph "Dataset Management"
        DataImport["Data Import"]
        DataExport["Data Export"]
        ExampleAssignment["Example Assignment"]
        ExampleFiltering["Example Filtering"]
    end
    
    subgraph "Annotation System"
        TextClassification["Text Classification"]
        SequenceLabeling["Sequence Labeling"]
        Seq2Seq["Seq2Seq"]
        ImageClassification["Image Classification"]
        ObjectDetection["Object Detection"]
        Segmentation["Segmentation"]
        SpeechToText["Speech to Text"]
    end
    
    subgraph "Auto Labeling"
        ExternalAPI["External API Integration"]
        LabelMapping["Label Mapping"]
        AutomatedAnnotation["Automated Annotation"]
    end
    
    ProjectCreation --> DataImport
    ProjectCreation --> LabelDefinition
    LabelDefinition --> TextClassification
    LabelDefinition --> SequenceLabeling
    LabelDefinition --> Seq2Seq
    LabelDefinition --> ImageClassification
    LabelDefinition --> ObjectDetection
    LabelDefinition --> Segmentation
    LabelDefinition --> SpeechToText
    ExampleAssignment --> TextClassification
    ExampleAssignment --> SequenceLabeling
    ExampleAssignment --> Seq2Seq
    ExampleAssignment --> ImageClassification
    ExampleAssignment --> ObjectDetection
    ExampleAssignment --> Segmentation
    ExampleAssignment --> SpeechToText
    ExternalAPI --> AutomatedAnnotation
    LabelMapping --> AutomatedAnnotation
    AutomatedAnnotation --> TextClassification
    AutomatedAnnotation --> SequenceLabeling
    AutomatedAnnotation --> Seq2Seq
    AutomatedAnnotation --> ImageClassification
    AutomatedAnnotation --> ObjectDetection
    AutomatedAnnotation --> Segmentation
```

The diagram above illustrates the core business components of Doccano. Each project in Doccano goes through several stages:

1. **Project Management**: Users create a project, define label types, and manage team members.

2. **Dataset Management**: Data is imported into the project and can be assigned to annotators. The system also supports filtering examples based on various criteria.

3. **Annotation System**: Depending on the project type, different annotation interfaces are available, such as text classification, sequence labeling, or sequence-to-sequence.

4. **Auto Labeling**: Integration with external APIs can accelerate the annotation process by automatically pre-labeling data, which annotators can then review and correct.

Sources: [docs/advanced/auto_labelling_config.md:1-162]()

## Backend API Structure

```mermaid
graph LR
    subgraph "API Endpoints"
        API["Django REST Framework API"]
        API --> Auth["Authentication"]
        API --> Projects["Project Management"]
        API --> Examples["Example Management"]
        API --> Labels["Label Management"]
        API --> Members["Member Management"]
        API --> Metrics["Metrics & Analytics"]
        API --> Import["Data Import"]
        API --> Export["Data Export"]
        API --> AutoLabeling["Auto Labeling"]
    end
    
    subgraph "Django Models"
        Projects --> ProjectModel["Project"]
        Examples --> ExampleModel["Example"]
        Labels --> LabelTypeModel["Label Types"]
        Labels --> LabelModel["Labels"]
        Members --> MemberModel["Member"]
        Import --> UploadModel["Upload"]
        Export --> TaskModel["Task"]
        AutoLabeling --> ConfigModel["Auto Labeling Config"]
    end
    
    subgraph "Asynchronous Tasks"
        CeleryTasks["Celery Tasks"]
        CeleryTasks --> ImportTask["Import Dataset"]
        CeleryTasks --> ExportTask["Export Dataset"]
        CeleryTasks --> LabelTask["Auto Labeling"]
    end
    
    Import --> ImportTask
    Export --> ExportTask
    AutoLabeling --> LabelTask
```

The backend of Doccano is built on Django REST Framework and provides a comprehensive set of APIs:

1. **API Endpoints**: RESTful endpoints for all major functions like authentication, project management, and data handling.

2. **Django Models**: Database models that represent the core entities in the system.

3. **Asynchronous Tasks**: Celery tasks that handle resource-intensive operations like importing large datasets or exporting annotations.

Sources: [docs/install_and_upgrade_doccano.md:103-127](), [docs/install_and_upgrade_doccano.md:246-248]()

## Frontend Application Structure

```mermaid
graph TD
    subgraph "Frontend Application"
        App["Vue.js App"]
        App --> Router["Vue Router"]
        App --> Store["Vuex Store"]
        App --> Services["Services"]
        App --> Components["Components"]
        
        Router --> Pages["Pages"]
        
        Store --> AuthStore["Auth Store"]
        Store --> ProjectStore["Project Store"]
        
        Services --> ApiService["API Service"]
        Services --> AuthService["Auth Service"]
        Services --> ProjectService["Project Service"]
        Services --> ExampleService["Example Service"]
        Services --> LabelService["Label Service"]
        
        Pages --> ProjectPages["Project Pages"]
        Pages --> DatasetPages["Dataset Pages"]
        Pages --> AnnotationPages["Annotation Pages"]
        Pages --> AdminPages["Admin Pages"]
        
        Components --> LayoutComponents["Layout"]
        Components --> FormComponents["Forms"]
        Components --> LabelComponents["Label Editors"]
        Components --> DataComponents["Data Display"]
    end
    
    ApiService --> Backend["Backend API"]
```

The frontend of Doccano is built with Vue.js and uses:

1. **Vue Router**: Handles navigation between different pages of the application.

2. **Vuex Store**: Manages application state, including authentication and project data.

3. **Services**: Handle communication with the backend API.

4. **Components**: Reusable UI components for the application interface.

For more detailed information on the frontend, see [Frontend Architecture](#3.1).

Sources: [docs/install_and_upgrade_doccano.md:266-292]()

## Typical Annotation Workflow

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant Backend
    participant Database
    participant TaskQueue
    
    User->>Frontend: Login
    Frontend->>Backend: Authentication Request
    Backend->>Frontend: Authentication Token
    
    User->>Frontend: Create Project
    Frontend->>Backend: Create Project Request
    Backend->>Database: Store Project
    
    User->>Frontend: Import Dataset
    Frontend->>Backend: Upload Files
    Backend->>TaskQueue: Process Files (Celery)
    TaskQueue->>Database: Store Examples
    
    User->>Frontend: Define Label Types
    Frontend->>Backend: Create Label Types
    Backend->>Database: Store Label Types
    
    User->>Frontend: Annotate Example
    Frontend->>Backend: Create Label
    Backend->>Database: Store Label
    
    User->>Frontend: Export Dataset
    Frontend->>Backend: Export Request
    Backend->>TaskQueue: Generate Export (Celery)
    TaskQueue->>Frontend: Downloadable File
    Frontend->>User: Download File
```

The sequence diagram above illustrates the typical workflow in Doccano:

1. **Authentication**: User logs in to the system.
2. **Project Creation**: User creates a new annotation project.
3. **Data Import**: User uploads data to be annotated.
4. **Label Definition**: User defines the label types for the project.
5. **Annotation**: User annotates examples through the web interface.
6. **Export**: User exports the annotated dataset for use in machine learning projects.

Sources: [README.md:10-16]()

## Deployment Options

Doccano offers multiple deployment options to suit different environments:

| Method | Description | Best For |
|--------|-------------|----------|
| pip | Install from Python Package Index | Local development, simple setups |
| Docker | Containerized deployment | Production, consistent environments |
| Docker Compose | Multi-container setup | Production with PostgreSQL and RabbitMQ |
| Cloud | One-click deployment to AWS or Heroku | Cloud-based deployments |

For detailed installation instructions, see [Installation & Deployment](#2).

Sources: [README.md:32-146](), [docs/install_and_upgrade_doccano.md:1-366]()

## System Integrations

```mermaid
graph LR
    subgraph "Doccano Core"
        Frontend["Frontend Application"]
        Backend["Backend API"]
    end
    
    Frontend <--> Backend
    
    subgraph "Authentication"
        Backend <--> OAuth["OAuth Providers"]
        OAuth --> GitHub["GitHub"]
        OAuth --> Google["Google"]
        OAuth --> OIDC["OpenID Connect"]
    end
    
    subgraph "Storage"
        Backend <--> Storage["Storage Solutions"]
        Storage --> LocalFS["Local File System"]
        Storage --> S3["Amazon S3"]
        Storage --> GCS["Google Cloud Storage"]
    end
    
    subgraph "Auto Labeling"
        Backend <--> External["External APIs"]
        External --> AWS["AWS Comprehend"]
        External --> Custom["Custom REST APIs"]
    end
    
    subgraph "Deployment"
        Docker["Docker"]
        Pip["PyPI Package"]
        Docker --> Backend
        Docker --> Frontend
        Pip --> Backend
    end
```

Doccano can integrate with various external systems:

1. **Authentication**: Support for OAuth providers including GitHub and Google.
2. **Storage**: Can use local file system or cloud storage solutions.
3. **Auto Labeling**: Integration with external APIs for automatic annotation.
4. **Deployment**: Can be deployed via Docker, PyPI package, or cloud platforms.

For more information on auto labeling with external services, see [Auto-Labeling](#7).

Sources: [docs/advanced/auto_labelling_config.md:15-161]()

## Conclusion

Doccano is a flexible, full-featured text annotation tool designed to help create high-quality labeled datasets for machine learning tasks. Its modular architecture allows for easy extension and customization, while its user-friendly interface makes annotation accessible to non-technical users.

For users new to Doccano, the recommended next steps are:
- Review the [Installation & Deployment](#2) guide to set up an instance
- Explore [Project Management](#4) to understand how to create and configure projects
- Check [Annotation Interfaces](#6) to learn about the different annotation types supported

Sources: [README.md:1-192]()

---

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [backend/examples/serializers.py](backend/examples/serializers.py)
- [docker/.env.example](docker/.env.example)
- [docs/advanced/auto_labelling_config.md](docs/advanced/auto_labelling_config.md)
- [docs/images/auto-labeling/custom_rest_request_body.png](docs/images/auto-labeling/custom_rest_request_body.png)
- [docs/images/auto-labeling/custom_rest_request_parameters.png](docs/images/auto-labeling/custom_rest_request_parameters.png)
- [docs/images/auto-labeling/custom_rest_request_template.png](docs/images/auto-labeling/custom_rest_request_template.png)
- [docs/images/auto-labeling/custom_rest_request_test_parameters.png](docs/images/auto-labeling/custom_rest_request_test_parameters.png)
- [docs/install_and_upgrade_doccano.md](docs/install_and_upgrade_doccano.md)
- [frontend/components/example/ActionMenu.vue](frontend/components/example/ActionMenu.vue)
- [frontend/components/example/AudioList.vue](frontend/components/example/AudioList.vue)
- [frontend/components/example/DocumentList.vue](frontend/components/example/DocumentList.vue)
- [frontend/components/example/FormAssignment.vue](frontend/components/example/FormAssignment.vue)
- [frontend/components/example/FormResetAssignment.vue](frontend/components/example/FormResetAssignment.vue)
- [frontend/components/example/ImageList.vue](frontend/components/example/ImageList.vue)
- [frontend/composables/useExampleItem.ts](frontend/composables/useExampleItem.ts)
- [frontend/composables/useTeacherList.ts](frontend/composables/useTeacherList.ts)
- [frontend/composables/useTextLabel.ts](frontend/composables/useTextLabel.ts)
- [frontend/domain/models/example/example.ts](frontend/domain/models/example/example.ts)
- [frontend/domain/models/example/exampleRepository.ts](frontend/domain/models/example/exampleRepository.ts)
- [frontend/pages/projects/_id/dataset/index.vue](frontend/pages/projects/_id/dataset/index.vue)
- [frontend/pages/projects/_id/image-captioning/index.vue](frontend/pages/projects/_id/image-captioning/index.vue)
- [frontend/pages/projects/_id/image-classification/index.vue](frontend/pages/projects/_id/image-classification/index.vue)
- [frontend/pages/projects/_id/intent-detection-and-slot-filling/index.vue](frontend/pages/projects/_id/intent-detection-and-slot-filling/index.vue)
- [frontend/pages/projects/_id/object-detection/index.vue](frontend/pages/projects/_id/object-detection/index.vue)
- [frontend/pages/projects/_id/segmentation/index.vue](frontend/pages/projects/_id/segmentation/index.vue)
- [frontend/pages/projects/_id/sequence-labeling/index.vue](frontend/pages/projects/_id/sequence-labeling/index.vue)
- [frontend/pages/projects/_id/sequence-to-sequence/index.vue](frontend/pages/projects/_id/sequence-to-sequence/index.vue)
- [frontend/pages/projects/_id/speech-to-text/index.vue](frontend/pages/projects/_id/speech-to-text/index.vue)
- [frontend/pages/projects/_id/text-classification/index.vue](frontend/pages/projects/_id/text-classification/index.vue)
- [frontend/plugins/repositories.ts](frontend/plugins/repositories.ts)
- [frontend/repositories/example/apiAssignmentRepository.ts](frontend/repositories/example/apiAssignmentRepository.ts)
- [frontend/repositories/example/apiDocumentRepository.ts](frontend/repositories/example/apiDocumentRepository.ts)
- [frontend/services/application/example/exampleApplicationService.ts](frontend/services/application/example/exampleApplicationService.ts)
- [frontend/services/application/example/exampleData.ts](frontend/services/application/example/exampleData.ts)

</details>



This page outlines the core features and capabilities of Doccano, an open-source text annotation tool for humans. It provides an overview of what you can do with the system and its key technical components.

For information about the specific annotation types supported by Doccano, see [Supported Annotation Types](#1.2).

## Annotation Interfaces

Doccano offers specialized interfaces for various annotation tasks:

### Text Annotation
- **Text Classification**: Assign categories to documents or text snippets
- **Sequence Labeling**: Highlight spans of text and assign labels (Named Entity Recognition)
- **Sequence to Sequence**: Create transformed versions of input text (summarization, translation)
- **Intent Detection and Slot Filling**: Combine classification with sequence labeling

### Image Annotation
- **Image Classification**: Assign categories to images
- **Object Detection**: Draw bounding boxes around objects
- **Segmentation**: Create polygons to segment image regions
- **Image Captioning**: Generate descriptive text for images

### Audio Annotation
- **Speech to Text**: Transcribe audio recordings to text

Diagram: Annotation Types in Doccano

```mermaid
graph TD
    A["Doccano Annotation Types"]
    A --> B["Text Annotation"]
    A --> C["Image Annotation"]
    A --> D["Audio Annotation"]
    
    B --> B1["Text Classification"]
    B --> B2["Sequence Labeling"]
    B --> B3["Sequence to Sequence"]
    B --> B4["Intent Detection & Slot Filling"]
    
    C --> C1["Image Classification"]
    C --> C2["Object Detection"]
    C --> C3["Segmentation"]
    C --> C4["Image Captioning"]
    
    D --> D1["Speech to Text"]
```

Sources: frontend/pages/projects/_id/text-classification/index.vue, frontend/pages/projects/_id/sequence-labeling/index.vue, frontend/pages/projects/_id/sequence-to-sequence/index.vue, frontend/pages/projects/_id/image-classification/index.vue, frontend/pages/projects/_id/object-detection/index.vue, frontend/pages/projects/_id/segmentation/index.vue, frontend/pages/projects/_id/image-captioning/index.vue, frontend/pages/projects/_id/speech-to-text/index.vue, frontend/pages/projects/_id/intent-detection-and-slot-filling/index.vue

## Collaborative Annotation

Doccano enables multiple users to collaborate on annotation projects:

### Role-based Access Control
- **Project Administrators**: Can manage project settings, label definitions, and team members
- **Annotators**: Can annotate assigned examples

### Example Assignment
- Assign examples to specific annotators
- Multiple assignment strategies:
  - **Weighted sequential**: Distribute examples sequentially based on workload percentages
  - **Weighted random**: Distribute examples randomly based on workload percentages
  - **Sampling without replacement**: Distribute examples randomly without duplicates

### Annotation Review
- Mark examples as confirmed after annotation
- Track annotation progress through the progress sidebar

Diagram: Collaborative Annotation Workflow

```mermaid
sequenceDiagram
    participant Admin as "Project Admin"
    participant System as "Doccano"
    participant Annotator1 as "Annotator 1"
    participant Annotator2 as "Annotator 2"
    
    Admin->>System: Create Project
    Admin->>System: Import Dataset
    Admin->>System: Define Labels
    Admin->>System: Add Members to Project
    Admin->>System: Assign Examples (FormAssignment)
    
    System->>Annotator1: Assigned Examples
    System->>Annotator2: Assigned Examples
    
    Annotator1->>System: Annotate Examples
    Annotator2->>System: Annotate Examples
    
    Annotator1->>System: Mark Examples as Confirmed
    Annotator2->>System: Mark Examples as Confirmed
    
    Admin->>System: Review Annotations
    Admin->>System: Export Annotated Dataset
```

Sources: frontend/components/example/FormAssignment.vue, frontend/components/example/FormResetAssignment.vue, frontend/repositories/example/apiAssignmentRepository.ts, frontend/pages/projects/_id/dataset/index.vue

## Dataset Management

Doccano includes comprehensive tools for managing datasets:

### Data Import/Export
- Import data from various file formats
- Export annotated data for machine learning use
- Asynchronous processing via Celery task queue

### Example Management
- View, edit, and delete examples
- Filter examples by annotation status
- Search using text queries and label filters
- Display example metadata

Diagram: Dataset Management Components

```mermaid
graph TD
    A["Dataset Management"]
    
    A --> B["Data Import/Export"]
    A --> C["Example Management"]
    A --> D["Collaboration Tools"]
    
    B --> B1["Import Button (ActionMenu)"]
    B --> B2["Export Button (ActionMenu)"]
    B --> B3["Celery Task Queue"]
    
    C --> C1["Example Lists (DocumentList/ImageList/AudioList)"]
    C --> C2["Search & Filtering"]
    C --> C3["Bulk Operations"]
    
    D --> D1["Example Assignment"]
    D --> D2["Reset Assignments"]
```

Sources: frontend/pages/projects/_id/dataset/index.vue, frontend/components/example/DocumentList.vue, frontend/components/example/ImageList.vue, frontend/components/example/AudioList.vue, frontend/components/example/ActionMenu.vue, frontend/repositories/example/apiDocumentRepository.ts

## Auto Labeling

Doccano features auto-labeling capabilities to accelerate the annotation process:

### Integration with External Services
- Pre-configured templates for popular services (e.g., Amazon Comprehend)
- Custom REST API configuration for proprietary models

### Label Mapping
- Map external API response labels to project-specific labels
- Configure response parsing using templates

### Annotation Workflow Integration
- Toggle auto-labeling during annotation
- Review and correct auto-generated labels

Diagram: Auto Labeling Architecture

```mermaid
graph TD
    A["Auto Labeling Configuration"]
    A --> B["Service Selection"]
    A --> C["API Configuration"]
    A --> D["Response Mapping"]
    A --> E["Label Mapping"]
    
    F["Annotation Interface"]
    F --> G["enableAutoLabeling Toggle"]
    
    G -- "enabled" --> H["autoLabel() Method"]
    H --> I["External API Request"]
    I --> J["Response Processing"]
    J --> K["Label Application"]
    K --> L["Display in Interface"]
```

Sources: docs/advanced/auto_labelling_config.md, frontend/pages/projects/_id/text-classification/index.vue, frontend/pages/projects/_id/sequence-labeling/index.vue, frontend/composables/useTeacherList.ts

## Additional User Experience Features

Doccano includes features to enhance usability:

- **Multi-language support**: Interface available in multiple languages
- **Mobile support**: Responsive design for annotation on mobile devices
- **Dark theme**: Reduced eye strain in low-light environments
- **Emoji support**: Full emoji rendering in annotations and interface
- **Keyboard shortcuts**: Fast label application using keyboard keys
- **Comprehensive guidance**: Project-specific annotation guidelines

Sources: README.md, frontend/pages/projects/_id/text-classification/index.vue, frontend/pages/projects/_id/sequence-labeling/index.vue

## API Integration

Doccano provides a RESTful API for integration with other tools:

- **Comprehensive endpoints**: Full access to all functionality
- **Authentication**: Secure access to API resources
- **Integration potential**: Connect with ML pipelines and other systems

Diagram: Key System Components and Feature Relationships

```mermaid
graph TD
    subgraph "User Interface Layer"
        UI["Vue.js Frontend"]
        UI --> AnnInterfaces["Annotation Interfaces"]
        UI --> ProjUI["Project Management"]
        UI --> DatasetUI["Dataset Management"]
        UI --> AutoLabelUI["Auto Labeling UI"]
    end
    
    subgraph "Application Layer"
        API["Django REST API"]
        TaskQueue["Celery Task Queue"]
        
        API --> AnnAPI["Annotation APIs"]
        API --> ProjAPI["Project APIs"]
        API --> UserAPI["User/Auth APIs"]
        API --> DatasetAPI["Dataset APIs"]
        API --> AutoLabelAPI["Auto Labeling APIs"]
        
        TaskQueue --> Import["Import Tasks"]
        TaskQueue --> Export["Export Tasks"]
        TaskQueue --> AutoLabel["Auto Labeling Tasks"]
    end
    
    subgraph "Data Layer"
        DB["Database (SQLite/PostgreSQL)"]
        DB --> Project["Project Models"]
        DB --> Example["Example Models"]
        DB --> Label["Label Models"]
        DB --> User["User Models"]
        DB --> Assignment["Assignment Models"]
    end
    
    AnnInterfaces --> AnnAPI
    ProjUI --> ProjAPI
    DatasetUI --> DatasetAPI
    AutoLabelUI --> AutoLabelAPI
    
    AnnAPI --> Label
    DatasetAPI --> Example
    DatasetAPI --> Import
    DatasetAPI --> Export
    
    AutoLabelAPI --> AutoLabel
    AutoLabel --> Label
```

Sources: frontend/plugins/repositories.ts, frontend/repositories/example/apiDocumentRepository.ts, frontend/domain/models/example/example.ts, frontend/domain/models/example/exampleRepository.ts

## Feature Implementation Map

This diagram maps key frontend components to their corresponding backend implementation:

```mermaid
graph LR
    subgraph "Frontend Components"
        TextClass["text-classification/index.vue"]
        SeqLabel["sequence-labeling/index.vue"]
        Seq2Seq["sequence-to-sequence/index.vue"]
        ImgClass["image-classification/index.vue"]
        ObjDet["object-detection/index.vue"]
        Dataset["dataset/index.vue"]
        Assignment["FormAssignment.vue"]
    end
    
    subgraph "Application Services"
        ExampleService["exampleApplicationService.ts"]
        CategoryService["category Repository"]
        SpanService["span Repository"]
        TextLabelService["textLabel Repository"]
        BBoxService["boundingBox Repository"]
        AssignmentService["apiAssignmentRepository.ts"]
    end
    
    subgraph "API Endpoints"
        ExampleAPI["/projects/{id}/examples"]
        CategoryAPI["/projects/{id}/categories"]
        SpanAPI["/projects/{id}/spans"]
        TextLabelAPI["/projects/{id}/textlabels"]
        BBoxAPI["/projects/{id}/bboxes"]
        AssignmentAPI["/projects/{id}/assignments"]
    end
    
    TextClass --> CategoryService
    SeqLabel --> SpanService
    Seq2Seq --> TextLabelService
    ImgClass --> CategoryService
    ObjDet --> BBoxService
    
    Dataset --> ExampleService
    Assignment --> AssignmentService
    
    CategoryService --> CategoryAPI
    SpanService --> SpanAPI
    TextLabelService --> TextLabelAPI
    BBoxService --> BBoxAPI
    ExampleService --> ExampleAPI
    AssignmentService --> AssignmentAPI
```

Sources: All files above, frontend/services/application/example/exampleApplicationService.ts, frontend/repositories/example/apiAssignmentRepository.ts, frontend/composables/useExampleItem.ts, frontend/composables/useTeacherList.ts, frontend/composables/useTextLabel.ts

## System Requirements and Deployment

Doccano is flexible in terms of deployment options:

| Deployment Method | Description | Requirements |
|-------------------|-------------|--------------|
| pip installation | Run locally using Python | Python 3.8+ |
| Docker | Containerized deployment | Docker runtime |
| Docker Compose | Multi-container setup | Docker and Docker Compose |
| Cloud Deployment | One-click deployment to AWS or Heroku | Cloud provider account |

For detailed deployment instructions, see [Installation & Deployment](#2).

Sources: README.md, docs/install_and_upgrade_doccano.md, docker/.env.example

---

# Page: Supported Annotation Types

# Supported Annotation Types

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



## Introduction

Doccano provides a versatile platform for various annotation tasks across different data modalities. This page documents all supported annotation types, how they are implemented in the codebase, and their key features. Each annotation type is designed for specific natural language processing (NLP), computer vision, or speech processing tasks.

Sources: [frontend/domain/models/project/project.ts:3-23]()

## Annotation Types Overview

Doccano organizes annotation types based on the data modality they support. The following diagram illustrates this organization:

```mermaid
graph TD
    A["Annotation Types"] --> B["Text Annotation"]
    A --> C["Image Annotation"]
    A --> D["Audio Annotation"]
    
    B --> B1["Document Classification"]
    B --> B2["Sequence Labeling"]
    B --> B3["Sequence to Sequence"]
    B --> B4["Intent Detection & Slot Filling"]
    
    C --> C1["Image Classification"]
    C --> C2["Image Captioning"]
    C --> C3["Object Detection (Bounding Box)"]
    C --> C4["Segmentation"]
    
    D --> D1["Speech to Text"]
    
    classDef default stroke-width:2px;
```

The annotation types are defined as constants in the project codebase:

| Data Type | Annotation Type | Constant | Purpose |
|-----------|----------------|----------|---------|
| Text | Document Classification | `DocumentClassification` | Categorizing entire text documents |
| Text | Sequence Labeling | `SequenceLabeling` | Labeling spans of text (NER, POS tagging) |
| Text | Sequence to Sequence | `Seq2seq` | Text generation or transformation |
| Text | Intent & Slot Filling | `IntentDetectionAndSlotFilling` | Combined classification and sequence labeling |
| Image | Image Classification | `ImageClassification` | Categorizing entire images |
| Image | Image Captioning | `ImageCaptioning` | Creating captions for images |
| Image | Object Detection | `BoundingBox` | Drawing bounding boxes around objects |
| Image | Segmentation | `Segmentation` | Creating polygon annotations around regions |
| Audio | Speech to Text | `Speech2text` | Transcribing audio to text |

Sources: 
- [frontend/domain/models/project/project.ts:3-11]()
- [frontend/domain/models/project/project.ts:13-23]()

## Text Annotation Types

### Document Classification

Document classification allows annotators to assign one or more category labels to an entire text document. This is commonly used for sentiment analysis, topic classification, and spam detection.

```mermaid
sequenceDiagram
    participant "User" as User
    participant "LabelGroup/LabelSelect" as Component
    participant "CategoryService" as Service
    
    User->>Component: View document
    User->>Component: Select category label(s)
    Component->>Service: annotateLabel(projectId, exampleId, labelId)
    Service->>Component: Return updated annotation
    Component->>User: Display labeled document
    
    note over Component: Single or multi-label based on<br>project.exclusiveCategories
```

**Key Features:**
- Support for both single-label (`exclusiveCategories: true`) and multi-label (`exclusiveCategories: false`) classification
- Two UI modes: label group (buttons) and label select (dropdown)
- Keyboard shortcuts for efficient annotation
- Auto-labeling support

Sources:
- [frontend/pages/projects/_id/text-classification/index.vue:1-135]()
- [frontend/composables/useTeacherList.ts:1-56]()

### Sequence Labeling

Sequence labeling enables annotators to highlight spans of text and assign labels to them. It's used for named entity recognition (NER), part-of-speech tagging, and similar tasks.

```mermaid
sequenceDiagram
    participant "User" as User
    participant "EntityEditor" as Component
    participant "SequenceLabelingService" as Service
    
    User->>Component: View document
    User->>Component: Select text span
    User->>Component: Choose span label
    Component->>Service: addSpan(startOffset, endOffset, labelId)
    Service->>Component: Return labeled span
    Component->>User: Highlight labeled span
    
    opt Add Relations
        User->>Component: Select source span
        User->>Component: Select target span
        User->>Component: Choose relation type
        Component->>Service: addRelation(fromId, toId, typeId)
        Service->>Component: Return created relation
        Component->>User: Display relation arrow
    end
```

**Key Features:**
- Option to allow overlapping spans (`allowOverlappingSpans`)
- Support for relations between spans (`useRelation`)
- Character-level labeling with grapheme mode (`enableGraphemeMode`)
- RTL text support

Sources:
- [frontend/pages/projects/_id/sequence-labeling/index.vue:1-321]()

### Sequence to Sequence

Sequence to sequence (Seq2Seq) annotation involves creating target text based on a source text. This is used for machine translation, summarization, and paraphrasing tasks.

```mermaid
sequenceDiagram
    participant "User" as User
    participant "Seq2seqBox" as Component
    participant "TextLabelService" as Service
    
    User->>Component: View source text
    User->>Component: Enter target text
    Component->>Service: add(exampleId, text)
    Service->>Component: Return saved text
    Component->>User: Display target text
    
    User->>Component: Edit target text
    Component->>Service: update(exampleId, labelId, text)
    Service->>Component: Return updated text
    Component->>User: Display updated text
```

**Key Features:**
- Support for multiple target sequences per source text
- Edit capabilities for existing sequences
- Auto-labeling support

Sources:
- [frontend/pages/projects/_id/sequence-to-sequence/index.vue:1-122]()
- [frontend/composables/useTextLabel.ts:1-78]()

### Intent Detection and Slot Filling

This combined annotation type integrates document classification (for intent detection) and sequence labeling (for slot filling) in a unified interface. It's commonly used in conversational AI and chatbot development.

```mermaid
sequenceDiagram
    participant "User" as User
    participant "LabelGroup/EntityEditor" as Component
    participant "CategoryService/SequenceLabelingService" as Service
    
    User->>Component: View document
    
    par Intent Detection
        User->>Component: Select intent label
        Component->>Service: addCategory(labelId)
        Service->>Component: Return category
        Component->>User: Display intent label
    and Slot Filling
        User->>Component: Highlight text span
        User->>Component: Select slot label
        Component->>Service: addSpan(startOffset, endOffset, labelId)
        Service->>Component: Return span
        Component->>User: Highlight slot
    end
```

**Key Features:**
- Unified interface for both intent and slot annotation
- Integrated workflow between the two annotation types
- Consistent label management across both tasks

Sources:
- [frontend/pages/projects/_id/intent-detection-and-slot-filling/index.vue:1-238]()

## Image Annotation Types

### Image Classification

Similar to document classification, but for images. Annotators assign category labels to entire images for tasks like object recognition and scene classification.

```mermaid
sequenceDiagram
    participant "User" as User
    participant "LabelGroup/LabelSelect" as Component
    participant "CategoryService" as Service
    
    User->>Component: View image
    User->>Component: Select category label(s)
    Component->>Service: add(labelId)
    Service->>Component: Return annotation
    Component->>User: Display labeled image
```

**Key Features:**
- Single-label or multi-label classification
- Two UI modes: label group (buttons) and label select (dropdown)
- Keyboard shortcuts for efficient annotation

Sources:
- [frontend/pages/projects/_id/image-classification/index.vue:1-226]()

### Image Captioning

Similar to sequence to sequence, but for images. Annotators create text captions for images, useful for image captioning and visual description tasks.

```mermaid
sequenceDiagram
    participant "User" as User
    participant "Seq2seqBox" as Component
    participant "TextLabelService" as Service
    
    User->>Component: View image
    User->>Component: Enter caption text
    Component->>Service: add(example.id, text)
    Service->>Component: Return saved caption
    Component->>User: Display caption
    
    User->>Component: Edit caption
    Component->>Service: update(example.id, labelId, text)
    Service->>Component: Return updated caption
    Component->>User: Display updated caption
```

**Key Features:**
- Support for multiple captions per image
- Edit capabilities for existing captions
- Auto-labeling support

Sources:
- [frontend/pages/projects/_id/image-captioning/index.vue:1-134]()

### Object Detection (Bounding Box)

Object detection allows annotators to draw bounding boxes around objects in images and assign labels to them. This is used for object localization and detection tasks.

```mermaid
sequenceDiagram
    participant "User" as User
    participant "VBoundingBox" as Component
    participant "BboxService" as Service
    
    User->>Component: View image
    User->>Component: Select object label
    User->>Component: Draw bounding box
    Component->>Service: add(region)
    Service->>Component: Return bounding box
    Component->>User: Display labeled box
    
    User->>Component: Adjust box
    Component->>Service: update(region)
    Service->>Component: Return updated box
    Component->>User: Display updated box
```

**Key Features:**
- Rectangle drawing interface
- Adjustable bounding boxes
- Region list with visibility controls
- Zoom and pan capabilities

Sources:
- [frontend/pages/projects/_id/object-detection/index.vue:1-330]()

### Segmentation

Segmentation enables annotators to create polygon annotations around regions in images. This is used for semantic and instance segmentation tasks.

```mermaid
sequenceDiagram
    participant "User" as User
    participant "VSegmentation" as Component
    participant "SegmentationService" as Service
    
    User->>Component: View image
    User->>Component: Select region label
    User->>Component: Draw polygon
    Component->>Service: add(region)
    Service->>Component: Return polygon
    Component->>User: Display labeled region
    
    User->>Component: Edit polygon vertices
    Component->>Service: update(region)
    Service->>Component: Return updated region
    Component->>User: Display updated region
```

**Key Features:**
- Polygon drawing interface
- Vertex editing capabilities
- Region list with visibility controls
- Zoom and pan capabilities

Sources:
- [frontend/pages/projects/_id/segmentation/index.vue:1-333]()

## Audio Annotation Types

### Speech to Text

Speech to Text allows annotators to transcribe audio recordings. This is used for automatic speech recognition (ASR) and audio transcription tasks.

```mermaid
sequenceDiagram
    participant "User" as User
    participant "AudioViewer/Seq2seqBox" as Component
    participant "TextLabelService" as Service
    
    User->>Component: Play audio recording
    User->>Component: Enter transcription
    Component->>Service: add(example.id, text)
    Service->>Component: Return saved transcription
    Component->>User: Display transcription
    
    User->>Component: Edit transcription
    Component->>Service: update(example.id, labelId, text)
    Service->>Component: Return updated transcription
    Component->>User: Display updated transcription
```

**Key Features:**
- Audio playback controls
- Support for multiple transcriptions
- Edit capabilities for existing transcriptions
- Auto-labeling support

Sources:
- [frontend/pages/projects/_id/speech-to-text/index.vue:1-123]()

## Code Implementation

Doccano's annotation types are implemented in a modular way throughout the codebase. The following diagram shows how project types map to frontend components:

```mermaid
graph LR
    A["Project Types<br>domain/models/project/project.ts"] --> B["Frontend Pages<br>pages/projects/_id/*.vue"]
    B --> C["UI Components<br>components/tasks/*"]
    B --> D["Services & Repositories"]
    
    A -->|"DocumentClassification"| B1["text-classification/index.vue"]
    A -->|"SequenceLabeling"| B2["sequence-labeling/index.vue"]
    A -->|"Seq2seq"| B3["sequence-to-sequence/index.vue"]
    A -->|"IntentDetectionAndSlotFilling"| B4["intent-detection-and-slot-filling/index.vue"]
    A -->|"ImageClassification"| B5["image-classification/index.vue"]
    A -->|"ImageCaptioning"| B6["image-captioning/index.vue"]
    A -->|"BoundingBox"| B7["object-detection/index.vue"]
    A -->|"Segmentation"| B8["segmentation/index.vue"]
    A -->|"Speech2text"| B9["speech-to-text/index.vue"]
    
    B1 --> C1["LabelGroup, LabelSelect"]
    B2 --> C2["EntityEditor"]
    B3 --> C3["Seq2seqBox"]
    B4 --> C4["LabelGroup, EntityEditor"]
    B5 --> C5["LabelGroup, LabelSelect"]
    B6 --> C6["Seq2seqBox"]
    B7 --> C7["VBoundingBox"]
    B8 --> C8["VSegmentation"]
    B9 --> C9["AudioViewer, Seq2seqBox"]
```

When creating a project, the selected annotation type determines:
1. Which frontend components are used for annotation
2. What label types can be defined (category, span, relation)
3. Available project settings (e.g., allowing overlapping spans)

Sources:
- [frontend/domain/models/project/project.ts:36-52]()
- [frontend/services/application/project/projectApplicationService.ts:1-133]()

## Cross-Type Features

All annotation types in Doccano share some common features:

### Auto-Labeling

Auto-labeling accelerates the annotation process by pre-annotating examples using external APIs or models:
- Available across all annotation types via the auto-labeling toggle
- Implemented with project-specific methods like `autoLabel(projectId, exampleId)`
- Results can be reviewed and corrected by human annotators

### Project Configuration

The `Project` class defines several properties that affect annotation behavior:

```mermaid
classDiagram
    class Project {
        +id: number
        +name: string
        +description: string
        +projectType: ProjectType
        +enableRandomOrder: boolean
        +enableSharingMode: boolean
        +exclusiveCategories: boolean
        +allowOverlappingSpans: boolean
        +enableGraphemeMode: boolean
        +useRelation: boolean
        +canDefineLabel(): boolean
        +canDefineCategory(): boolean
        +canDefineSpan(): boolean
    }
```

Key configuration options:
- `exclusiveCategories`: For classification tasks, enables single-label (true) or multi-label (false) annotation
- `allowOverlappingSpans`: For sequence labeling, allows spans to overlap when true
- `enableGraphemeMode`: For sequence labeling, enables character-level (rather than word-level) annotation
- `useRelation`: For sequence labeling, enables annotation of relationships between spans
- `enableSharingMode`: Enables collaborative annotation among multiple users

Sources:
- [frontend/domain/models/project/project.ts:54-166]()
- [frontend/repositories/project/apiProjectRepository.ts:1-121]()

## Selecting an Annotation Type

When creating a new Doccano project, users must select one of the supported annotation types. This selection is critical as it determines the annotation interface and available features throughout the project lifecycle.

The selected annotation type cannot be changed after project creation, so users should carefully consider the nature of their annotation task when making this selection. If a different annotation type is needed, a new project must be created.

Sources:
- [frontend/pages/projects/index.vue:1-112]()
- [frontend/components/project/ProjectList.vue:1-144]()

---

# Page: Installation & Deployment

# Installation & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [docker/.env.example](docker/.env.example)
- [docs/advanced/auto_labelling_config.md](docs/advanced/auto_labelling_config.md)
- [docs/images/auto-labeling/custom_rest_request_body.png](docs/images/auto-labeling/custom_rest_request_body.png)
- [docs/images/auto-labeling/custom_rest_request_parameters.png](docs/images/auto-labeling/custom_rest_request_parameters.png)
- [docs/images/auto-labeling/custom_rest_request_template.png](docs/images/auto-labeling/custom_rest_request_template.png)
- [docs/images/auto-labeling/custom_rest_request_test_parameters.png](docs/images/auto-labeling/custom_rest_request_test_parameters.png)
- [docs/install_and_upgrade_doccano.md](docs/install_and_upgrade_doccano.md)

</details>



This page provides comprehensive instructions for installing and deploying Doccano in various environments. It covers different installation methods, from basic pip installation to containerized deployments with Docker and cloud-based deployments. For information about setting up a development environment, see [Development Guide](#9).

## System Requirements

Doccano can be installed on Linux, Windows, or macOS machines running Python 3.8+. The application consists of a web server component and a task queue for handling background operations.

### Web Browser Support

Doccano is tested with the latest version of Google Chrome and is expected to work in the latest versions of:
- Google Chrome
- Apple Safari

Using other web browsers or older versions may result in unexpected behavior.

### Port Requirements

Doccano uses port 8000 by default. To use a different port, specify it when running the Doccano webserver.

Sources: [README.md:68-76](), [docs/install_and_upgrade_doccano.md:26-41]()

## Installation Methods Overview

Doccano offers several installation methods to accommodate different needs:

**Installation Methods Comparison**

| Method | Use Case | Complexity | Requirements |
|--------|----------|------------|--------------|
| pip | Simplest for Python users | Low | Python 3.8+ |
| Docker | Production environments | Medium | Docker |
| Docker Compose | Multi-container setup | Medium-High | Docker, Docker Compose |
| Cloud Deployment | Hosted solution | Low | AWS or Heroku account |
| Source | Development | High | Python, Node.js |

### Installation Methods Diagram

```mermaid
graph TD
    subgraph "Installation Methods"
        Pip["pip Install"]
        Docker["Docker Container"]
        DockerCompose["Docker Compose"]
        Cloud["Cloud Deployment"]
        Source["Source Install"]
    end

    subgraph "Components"
        WebServer["doccano webserver"]
        TaskQueue["doccano task"]
        Database["Database (SQLite/PostgreSQL)"]
        RabbitMQ["RabbitMQ (optional)"]
    end

    Pip --> WebServer
    Pip --> TaskQueue
    Docker --> WebServer
    Docker --> TaskQueue
    DockerCompose --> WebServer
    DockerCompose --> TaskQueue
    DockerCompose --> RabbitMQ
    Cloud --> WebServer
    Cloud --> TaskQueue
    Source --> WebServer
    Source --> TaskQueue
    
    WebServer --> Database
    TaskQueue --> Database
    TaskQueue --> RabbitMQ
```

Sources: [README.md:32-37](), [docs/install_and_upgrade_doccano.md:42-421]()

## Installation with pip

This is the simplest installation method using Python's package manager.

### Basic Installation

```bash
pip install doccano
```

After installation, run the following commands:

```bash
# Initialize database
doccano init

# Create a super user
doccano createuser --username admin --password pass

# Start the web server (in one terminal)
doccano webserver --port 8000

# In another terminal, run the command:
doccano task
```

Access Doccano at http://127.0.0.1:8000/

### pip Installation Workflow

```mermaid
sequenceDiagram
    participant User
    participant pip as "pip install"
    participant Init as "doccano init"
    participant User_Create as "doccano createuser"
    participant Web as "doccano webserver"
    participant Task as "doccano task"
    participant Browser

    User->>pip: Install package
    pip-->>User: Installation complete
    User->>Init: Initialize database
    Init-->>User: Database created
    User->>User_Create: Create admin user
    User_Create-->>User: User created
    User->>Web: Start web server
    User->>Task: Start task queue
    User->>Browser: Access localhost:8000
    Browser-->>User: Doccano UI displayed
```

Sources: [README.md:41-76](), [docs/install_and_upgrade_doccano.md:43-69]()

## Docker Deployment

Using Docker is recommended for production environments or if you want to avoid installing Python directly.

### Using Pre-built Docker Image

```bash
# Pull the Docker image
docker pull doccano/doccano

# Create a Docker container
docker container create --name doccano \
  -e "ADMIN_USERNAME=admin" \
  -e "ADMIN_EMAIL=admin@example.com" \
  -e "ADMIN_PASSWORD=password" \
  -v doccano-db:/data \
  -p 8000:8000 doccano/doccano

# Start the container
docker container start doccano
```

Access Doccano at http://127.0.0.1:8000/

To stop the container, run `docker container stop doccano -t 5`. All data created in the container will persist across restarts.

If you want to use the latest features, specify the `nightly` tag:

```bash
docker pull doccano/doccano:nightly
```

### Building a Local Docker Image

If you want to build a local Docker image:

```bash
docker build -t doccano:latest . -f docker/Dockerfile
```

### Docker Deployment Architecture

```mermaid
graph TD
    subgraph "Docker Container"
        WebServer["Web Server (Django)"]
        TaskQueue["Task Queue (Celery)"]
        Database["SQLite Database"]
        Volume["Persistent Volume: /data"]
    end
    
    User["User Browser"]
    
    User <--> WebServer
    WebServer --> TaskQueue
    WebServer --> Database
    TaskQueue --> Database
    Database --- Volume
```

Sources: [README.md:79-107](), [docs/install_and_upgrade_doccano.md:138-167]()

## Docker Compose Deployment

Docker Compose allows you to run multi-container Docker applications, making it easier to set up Doccano with PostgreSQL and RabbitMQ.

### Setup and Configuration

1. Clone the repository:
```bash
git clone https://github.com/doccano/doccano.git
cd doccano
```

2. Create an `.env` file with variables in the following format (or copy from the template):
```bash
cp docker/.env.example .env
# Edit the .env file as needed
```

Required environment variables include:

```
# platform settings
ADMIN_USERNAME=admin
ADMIN_PASSWORD=password
ADMIN_EMAIL=admin@example.com

# rabbit mq settings
RABBITMQ_DEFAULT_USER=doccano
RABBITMQ_DEFAULT_PASS=doccano

# database settings
POSTGRES_USER=doccano
POSTGRES_PASSWORD=doccano
POSTGRES_DB=doccano
```

3. Run with Docker Compose:
```bash
docker-compose -f docker/docker-compose.prod.yml --env-file .env up
```

Access Doccano at http://127.0.0.1/

### Docker Compose Architecture

```mermaid
graph TD
    subgraph "Docker Compose Environment"
        Doccano["Doccano Container"]
        Postgres["PostgreSQL Container"]
        RabbitMQ["RabbitMQ Container"]
        
        subgraph "Doccano Container"
            WebServer["Django Web Server"]
            TaskQueue["Celery Worker"]
        end
    end
    
    User["User Browser"]
    
    User <--> WebServer
    WebServer --> Postgres
    WebServer --> TaskQueue
    TaskQueue --> RabbitMQ
    TaskQueue --> Postgres
```

Sources: [README.md:109-145](), [docs/install_and_upgrade_doccano.md:191-210]()

## Cloud Deployment

Doccano provides one-click deployment options for cloud platforms.

### AWS CloudFormation

Click the AWS CloudFormation Launch Stack button in the README to deploy Doccano to AWS. Follow the CloudFormation wizard to complete the setup.

**Note**: EC2 KeyPair cannot be created automatically, so make sure you have an existing EC2 KeyPair in your region or create one yourself.

### Heroku Deployment

Click the Deploy to Heroku button in the README to deploy Doccano to Heroku. Follow the Heroku deployment wizard to complete the setup.

### Cloud Deployment Options

```mermaid
graph TD
    CloudDeployment["Cloud Deployment"]
    
    CloudDeployment --> AWS["AWS CloudFormation"]
    CloudDeployment --> Heroku["Heroku Platform"]
    
    AWS --> AWSComponents["EC2 Instance\nEBS Volume\nSecurity Group"]
    Heroku --> HerokuComponents["Heroku Dyno\nPostgreSQL Add-on"]
    
    User["User Browser"]
    
    User <--> AWSComponents
    User <--> HerokuComponents
```

Sources: [README.md:148-157](), [docs/install_and_upgrade_doccano.md:316-323]()

## Advanced Configuration

### Using PostgreSQL as a Database

By default, SQLite 3 is used as the database. To use PostgreSQL:

1. Install additional dependencies:
```bash
pip install 'doccano[postgresql]'
```

2. Set up PostgreSQL (example using Docker):
```bash
docker run -d \
  --name doccano-postgres \
  -e POSTGRES_USER=doccano_admin \
  -e POSTGRES_PASSWORD=doccano_pass \
  -e POSTGRES_DB=doccano \
  -v doccano-db:/var/lib/postgresql/data \
  -p 5432:5432 \
  postgres:13.8-alpine
```

3. Set the DATABASE_URL environment variable:
```bash
export DATABASE_URL="postgres://doccano_admin:doccano_pass@localhost:5432/doccano?sslmode=disable"
```

### Using RabbitMQ as a Message Broker

Doccano uses Celery and a message broker to handle long tasks. To use RabbitMQ:

1. Set up RabbitMQ (example using Docker):
```bash
docker run -d \
  --hostname doccano \
  --name doccano-rabbit \
  -e RABBITMQ_DEFAULT_USER=doccano_rabit \
  -e RABBITMQ_DEFAULT_PASS=doccano_pass \
  -p 5672:5672 \
  rabbitmq:3.10.7-alpine
```

2. Set the CELERY_BROKER_URL environment variable:
```bash
export CELERY_BROKER_URL='amqp://doccano_rabit:doccano_pass@localhost:5672//'
```

### Using Flower to Monitor Celery Tasks

Flower allows you to monitor and manage Celery tasks:

```bash
doccano flower --basic_auth=user1:password1,user2:password2
```

Access Flower at http://localhost:5555/

With Docker, set the `FLOWER_BASIC_AUTH` environment variable and expose port 5555:

```bash
docker container create --name doccano \
  -e "ADMIN_USERNAME=admin" \
  -e "ADMIN_EMAIL=admin@example.com" \
  -e "ADMIN_PASSWORD=password" \
  -e "FLOWER_BASIC_AUTH=username:password" \
  -v doccano-db:/data \
  -p 8000:8000 -p 5555:5555 doccano/doccano
```

### Advanced Configuration Components

```mermaid
graph TD
    subgraph "Doccano Components"
        WebServer["doccano webserver"]
        TaskQueue["doccano task"]
        Flower["doccano flower (monitoring)"]
    end
    
    subgraph "External Services"
        PostgreSQL["PostgreSQL Database"]
        RabbitMQ["RabbitMQ Message Broker"]
    end
    
    EnvVars["Environment Variables:
    - DATABASE_URL
    - CELERY_BROKER_URL
    - FLOWER_BASIC_AUTH"]
    
    WebServer --> EnvVars
    TaskQueue --> EnvVars
    Flower --> EnvVars
    
    EnvVars --> PostgreSQL
    EnvVars --> RabbitMQ
```

Sources: [README.md:47-57](), [docs/install_and_upgrade_doccano.md:71-136]()

## Installation from Source

For development purposes, you can install Doccano from source code.

### Clone the Repository

```bash
git clone https://github.com/doccano/doccano.git
cd doccano
```

### Backend Setup

The backend is built in Python 3.8+ and uses Poetry for dependency management:

```bash
cd backend
poetry install
poetry shell

# Set up the database and run the development server
python manage.py migrate
python manage.py create_roles
python manage.py create_admin --noinput --username "admin" --email "admin@example.com" --password "password"
python manage.py runserver
```

In another terminal, run Celery:

```bash
cd doccano/backend
celery --app=config worker --loglevel=INFO --concurrency=1
```

### Frontend Setup

The frontend uses Node.js and Yarn:

```bash
cd frontend
yarn install
yarn dev
```

Access the development server at http://localhost:3000/

### Source Installation Architecture

```mermaid
graph TD
    subgraph "Development Environment"
        Backend["Backend (Django)"]
        Frontend["Frontend (Vue.js)"]
        Celery["Celery Worker"]
        Database["SQLite/PostgreSQL Database"]
        
        Backend --> Database
        Backend <--> Frontend
        Backend <--> Celery
        Celery --> Database
    end
    
    Browser["Browser"]
    Browser <--> Backend
    Browser <--> Frontend
```

Sources: [docs/install_and_upgrade_doccano.md:212-291]()

## Upgrading Doccano

### After v1.6.0

To upgrade to the latest version:

```bash
pip install -U doccano
```

If you need to update the database schema:

```bash
doccano migrate
```

### Before v1.6.0

For versions before v1.6.0, you need to backup your data first:

```bash
mkdir -p ~/doccano
# Replace with your path
cp venv/lib/python3.8/site-packages/backend/db.sqlite3 ~/doccano/
cp -r venv/lib/python3.8/site-packages/backend/media ~/doccano/
```

Then upgrade the package and run migration:

```bash
pip install -U doccano
doccano migrate
```

Sources: [docs/install_and_upgrade_doccano.md:325-366]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/mkdocs-deployment.yml](.github/workflows/mkdocs-deployment.yml)
- [.github/workflows/publish-image.yml](.github/workflows/publish-image.yml)
- [.github/workflows/pypi-publish.yml](.github/workflows/pypi-publish.yml)
- [.github/workflows/test-installation.yml](.github/workflows/test-installation.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [backend/config/settings/aws.py](backend/config/settings/aws.py)
- [backend/config/settings/gcp.py](backend/config/settings/gcp.py)
- [docker/.env.example](docker/.env.example)
- [docs/advanced/auto_labelling_config.md](docs/advanced/auto_labelling_config.md)
- [docs/images/auto-labeling/custom_rest_request_body.png](docs/images/auto-labeling/custom_rest_request_body.png)
- [docs/images/auto-labeling/custom_rest_request_parameters.png](docs/images/auto-labeling/custom_rest_request_parameters.png)
- [docs/images/auto-labeling/custom_rest_request_template.png](docs/images/auto-labeling/custom_rest_request_template.png)
- [docs/images/auto-labeling/custom_rest_request_test_parameters.png](docs/images/auto-labeling/custom_rest_request_test_parameters.png)
- [docs/install_and_upgrade_doccano.md](docs/install_and_upgrade_doccano.md)
- [docs/requirements.txt](docs/requirements.txt)

</details>



This page provides detailed instructions for deploying Doccano using Docker. Docker containers allow for consistent, portable, and isolated deployment of Doccano across different environments. For alternative installation methods, see [PyPI Installation](#2.2) or [Cloud Deployment](#2.3).

## Overview of Docker Deployment Options

Doccano offers two main Docker deployment options:

1. **Single Container Deployment** - Simple setup using one container with SQLite database
2. **Docker Compose Deployment** - Production-grade setup with separate containers for frontend, backend, database, and message broker

Sources: [README.md:79-107](), [docs/install_and_upgrade_doccano.md:138-161]()

## Single Container Deployment

### Container Architecture

The following diagram illustrates the architecture of the single container deployment:

```mermaid
graph TD
    subgraph "Single Container Deployment"
        A["doccano/doccano container"] --> B["SQLite Database"]
        A --> C["Celery Worker"]
    end
    
    D["User Browser"] --> |"Port 8000"| A
```

Sources: [README.md:79-89](), [docs/install_and_upgrade_doccano.md:138-152]()

### Setup Instructions

1. Pull the official image:

```bash
docker pull doccano/doccano
```

2. Create a container:

```bash
docker container create --name doccano \
  -e "ADMIN_USERNAME=admin" \
  -e "ADMIN_EMAIL=admin@example.com" \
  -e "ADMIN_PASSWORD=password" \
  -v doccano-db:/data \
  -p 8000:8000 doccano/doccano
```

3. Start the container:

```bash
docker container start doccano
```

4. Access Doccano at http://127.0.0.1:8000/

Sources: [README.md:83-89](), [docs/install_and_upgrade_doccano.md:144-152]()

### Container Management

To stop the container:

```bash
docker container stop doccano -t 5
```

All data created in the container will persist across restarts through the mounted volume.

Sources: [README.md:99-101](), [docs/install_and_upgrade_doccano.md:158-160]()

### Using Nightly Builds

For the latest (potentially unstable) features:

```bash
docker pull doccano/doccano:nightly
```

Sources: [README.md:103-107](), [docs/install_and_upgrade_doccano.md:162-166]()

### Enabling Flower for Task Monitoring

To monitor Celery tasks using Flower, add the `FLOWER_BASIC_AUTH` environment variable and expose port 5555:

```bash
docker container create --name doccano \
  -e "ADMIN_USERNAME=admin" \
  -e "ADMIN_EMAIL=admin@example.com" \
  -e "ADMIN_PASSWORD=password" \
  -e "FLOWER_BASIC_AUTH=username:password" \
  -v doccano-db:/data \
  -p 8000:8000 -p 5555:5555 doccano/doccano
```

Access Flower at http://127.0.0.1:5555/

Sources: [docs/install_and_upgrade_doccano.md:177-189]()

## Docker Compose Deployment

### Compose Architecture

The following diagram shows the multi-container architecture used with Docker Compose:

```mermaid
graph TD
    A["User Browser"] --> |"Port 80"| B["NGINX Container (Frontend)"]
    B --> |"Port 8000"| C["Django Container (Backend API)"]
    C <--> |"Port 5432"| D["PostgreSQL Container (Database)"]
    C <--> |"Port 5672"| E["RabbitMQ Container (Message Broker)"]
    C <--> F["Celery Worker Container (Task Queue)"]
    
    subgraph "Data Flow"
        G["1. User makes request"] --> H["2. NGINX serves static files or proxies to Django"]
        H --> I["3. Django processes request, interacts with database"]
        I --> J["4. Long-running tasks sent to Celery via RabbitMQ"]
        J --> K["5. Results stored in PostgreSQL"]
    end
```

Sources: [README.md:109-146](), [docs/install_and_upgrade_doccano.md:191-211]()

### Setup Instructions

1. Clone the repository:

```bash
git clone https://github.com/doccano/doccano.git
cd doccano
```

For Windows users, ensure proper line ending configuration:

```bash
git clone https://github.com/doccano/doccano.git --config core.autocrlf=input
```

2. Create an `.env` file with configuration variables:

```bash
cp docker/.env.example .env
# Edit the .env file as needed
```

3. Start the services:

```bash
docker-compose -f docker/docker-compose.prod.yml --env-file .env up
```

4. Access Doccano at http://127.0.0.1/

Sources: [README.md:111-146](), [docs/install_and_upgrade_doccano.md:193-211]()

### Environment Configuration

The `.env` file supports the following variables:

| Category | Variable | Description | Default |
|----------|----------|-------------|---------|
| Platform | `ADMIN_USERNAME` | Admin account username | admin |
| Platform | `ADMIN_PASSWORD` | Admin account password | password |
| Platform | `ADMIN_EMAIL` | Admin account email | admin@example.com |
| RabbitMQ | `RABBITMQ_DEFAULT_USER` | RabbitMQ username | doccano |
| RabbitMQ | `RABBITMQ_DEFAULT_PASS` | RabbitMQ password | doccano |
| Database | `POSTGRES_USER` | PostgreSQL username | doccano |
| Database | `POSTGRES_PASSWORD` | PostgreSQL password | doccano |
| Database | `POSTGRES_DB` | PostgreSQL database name | doccano |
| Flower | `FLOWER_BASIC_AUTH` | Flower authentication credentials | (empty) |

Sources: [README.md:124-140](), [docker/.env.example:1-16]()

## Building Custom Docker Images

If you need to customize Doccano's Docker images, you can build them locally.

### Building a Local Image

```bash
docker build -t doccano:latest . -f docker/Dockerfile
```

Sources: [docs/install_and_upgrade_doccano.md:168-174]()

### Official Docker Image Structure

The official Doccano Docker images are built using GitHub Actions. Three distinct images are created:

1. **Main image** (`doccano/doccano`) - Combined frontend and backend
2. **Backend image** (`doccano/doccano:backend`) - Django application only
3. **Frontend image** (`doccano/doccano:frontend`) - NGINX serving Vue.js static files

```mermaid
graph TD
    subgraph "Docker Image Build Process"
        A["Source Code"] --> |"docker/Dockerfile"| B["Main Image (doccano/doccano)"]
        A --> |"docker/Dockerfile.prod"| C["Backend Image (doccano/doccano:backend)"]
        A --> |"docker/Dockerfile.nginx"| D["Frontend Image (doccano/doccano:frontend)"]
    end
    
    subgraph "Image Contents"
        B --> B1["Django Backend"]
        B --> B2["Vue.js Frontend"]
        B --> B3["SQLite Database"]
        
        C --> C1["Django Backend"]
        
        D --> D1["NGINX"]
        D --> D2["Vue.js Frontend"]
    end
```

Sources: [.github/workflows/publish-image.yml:1-68]()

### Image Filesystem and Exclusions

The `.dockerignore` file excludes the following from Docker images:

- Development and CI/CD files (`.idea`, `.git`, `.github`, `.vscode`, etc.)
- Build artifacts and cache files (`dist`, `__pycache__`, etc.)
- Database files (`*.sqlite3*`)
- Media and uploaded files
- Frontend build files and dependencies

Sources: [.dockerignore:1-25]()

## Storage Configuration

Doccano Docker images support different storage backends for file uploads and media files.

### AWS S3 Storage

To use AWS S3 for storage, set the following environment variables:

```bash
docker container create --name doccano \
  -e "ADMIN_USERNAME=admin" \
  -e "ADMIN_EMAIL=admin@example.com" \
  -e "ADMIN_PASSWORD=password" \
  -e "DJANGO_SETTINGS_MODULE=config.settings.aws" \
  -e "AWS_ACCESS_KEY_ID=your-access-key" \
  -e "AWS_SECRET_ACCESS_KEY=your-secret-key" \
  -e "AWS_STORAGE_BUCKET_NAME=your-bucket-name" \
  -e "REGION_NAME=your-region" \
  -v doccano-db:/data \
  -p 8000:8000 doccano/doccano
```

Sources: [backend/config/settings/aws.py:1-15]()

### Google Cloud Storage

To use Google Cloud Storage, set the following environment variables:

```bash
docker container create --name doccano \
  -e "ADMIN_USERNAME=admin" \
  -e "ADMIN_EMAIL=admin@example.com" \
  -e "ADMIN_PASSWORD=password" \
  -e "DJANGO_SETTINGS_MODULE=config.settings.gcp" \
  -e "GS_PROJECT_ID=your-project-id" \
  -e "BUCKET_NAME=your-bucket-name" \
  -e "GOOGLE_APPLICATION_CREDENTIALS=/path/to/credentials.json" \
  -v doccano-db:/data \
  -v /path/to/credentials.json:/path/to/credentials.json \
  -p 8000:8000 doccano/doccano
```

Sources: [backend/config/settings/gcp.py:1-17]()

## Troubleshooting

### Common Issues

1. **Container exits immediately after starting**:
   - Check the logs with `docker logs doccano`
   - Ensure all required environment variables are set

2. **Cannot access web interface**:
   - Verify that ports are correctly mapped and not in use by other services
   - Check if your firewall is blocking the required ports

3. **Data loss between container restarts**:
   - Make sure you're using the volume mount correctly: `-v doccano-db:/data`
   - For Docker Compose, check that your volumes are properly defined in the compose file

4. **Windows line ending issues with Docker Compose**:
   - Clone the repository with the correct line ending configuration:
     `git clone https://github.com/doccano/doccano.git --config core.autocrlf=input`

Sources: [README.md:117-122]()

---

# Page: PyPI Installation

# PyPI Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [backend/api/middleware.py](backend/api/middleware.py)
- [backend/cli.py](backend/cli.py)
- [backend/examples/tests/test_example.py](backend/examples/tests/test_example.py)
- [backend/examples/views/example.py](backend/examples/views/example.py)
- [backend/labels/tests/test_category.py](backend/labels/tests/test_category.py)
- [backend/labels/tests/test_span.py](backend/labels/tests/test_span.py)
- [backend/labels/tests/test_text_label.py](backend/labels/tests/test_text_label.py)
- [backend/poetry.lock](backend/poetry.lock)
- [backend/pyproject.toml](backend/pyproject.toml)
- [docker/.env.example](docker/.env.example)
- [docs/advanced/auto_labelling_config.md](docs/advanced/auto_labelling_config.md)
- [docs/images/auto-labeling/custom_rest_request_body.png](docs/images/auto-labeling/custom_rest_request_body.png)
- [docs/images/auto-labeling/custom_rest_request_parameters.png](docs/images/auto-labeling/custom_rest_request_parameters.png)
- [docs/images/auto-labeling/custom_rest_request_template.png](docs/images/auto-labeling/custom_rest_request_template.png)
- [docs/images/auto-labeling/custom_rest_request_test_parameters.png](docs/images/auto-labeling/custom_rest_request_test_parameters.png)
- [docs/install_and_upgrade_doccano.md](docs/install_and_upgrade_doccano.md)

</details>



This document provides a comprehensive guide for installing doccano using pip (Python Package Index). It covers the basic installation process, configuration options, and post-installation setup. For information about installing with Docker, see [Docker Deployment](#2.1).

## Overview

PyPI installation is one of the simplest ways to get doccano up and running. It allows you to install doccano as a Python package, which can be easily upgraded and managed. The installation process involves installing the package, initializing the database, creating an admin user, and starting the web server and task queue.

```mermaid
graph TD
    A["Install doccano package"] --> B["Initialize database"]
    B --> C["Create admin user"]
    C --> D["Start web server"]
    D --> E["Start task queue"]
    E --> F["Access web interface"]
```

Sources: [README.md:39-77](), [docs/install_and_upgrade_doccano.md:43-69]()

## System Requirements

Before installing doccano, ensure your system meets the following requirements:

- Python 3.8 or later
- Supported operating systems: Linux, Windows, or macOS
- Supported browsers: Google Chrome (latest) or Apple Safari (latest)
- Default port: 8000 (can be configured)

Sources: [docs/install_and_upgrade_doccano.md:26-41](), [backend/pyproject.toml:39-39]()

## Basic Installation

### Installing the Package

To install doccano, run the following command:

```bash
pip install doccano
```

This installs doccano and its dependencies, including Django, DRF, Celery, and other required packages.

Sources: [README.md:43-45](), [docs/install_and_upgrade_doccano.md:46-48]()

### Post-Installation Setup

After installation, you need to perform the following steps to set up doccano:

1. Initialize the database:
```bash
doccano init
```

2. Create an admin user:
```bash
doccano createuser --username admin --password password
```

3. Start the web server:
```bash
doccano webserver --port 8000
```

4. In another terminal, start the task queue:
```bash
doccano task
```

5. Access doccano at http://localhost:8000/

The CLI commands run by these operations are implemented in the `backend/cli.py` file.

```mermaid
flowchart TD
    subgraph "Doccano CLI Commands"
        init["doccano init\n(Initialize database)"]
        createuser["doccano createuser\n(Create admin user)"]
        webserver["doccano webserver\n(Start web server)"]
        task["doccano task\n(Start task queue)"]
        migrate["doccano migrate\n(Update schema)"]
        flower["doccano flower\n(Monitor tasks)"]
    end

    init --> createuser
    createuser --> webserver
    webserver --> task
    task --> flower
    init -.-> migrate
```

Sources: [README.md:59-77](), [backend/cli.py:72-122](), [docs/install_and_upgrade_doccano.md:51-69]()

## Advanced Configuration

### Using PostgreSQL as a Database

By default, doccano uses SQLite 3 as its database. To use PostgreSQL:

1. Install the PostgreSQL dependencies:
```bash
pip install 'doccano[postgresql]'
```

2. Set the `DATABASE_URL` environment variable:
```bash
export DATABASE_URL="postgres://${POSTGRES_USER}:${POSTGRES_PASSWORD}@${POSTGRES_HOST}:${POSTGRES_PORT}/${POSTGRES_DB}?sslmode=disable"
```

For example:
```bash
export DATABASE_URL="postgres://doccano_admin:doccano_pass@localhost:5432/doccano?sslmode=disable"
```

Sources: [README.md:47-57](), [docs/install_and_upgrade_doccano.md:71-101](), [backend/pyproject.toml:32-34]()

### Using RabbitMQ as a Message Broker

Doccano uses Celery and a message broker to handle long tasks like importing/exporting datasets. To use RabbitMQ:

1. Set up RabbitMQ (e.g., using Docker)
2. Set the `CELERY_BROKER_URL` environment variable:
```bash
export CELERY_BROKER_URL='amqp://${RABBITMQ_DEFAULT_USER}:${RABBITMQ_DEFAULT_PASS}@localhost:5672//'
```

For example:
```bash
export CELERY_BROKER_URL='amqp://doccano_rabit:doccano_pass@localhost:5672//'
```

Sources: [docs/install_and_upgrade_doccano.md:103-126]()

### Using Flower to Monitor Celery Tasks

Flower is a web-based tool for monitoring Celery tasks. To use it:

```bash
doccano flower --basic_auth=user1:password1,user2:password2
```

Then access the Flower dashboard at http://localhost:5555/

Sources: [docs/install_and_upgrade_doccano.md:128-136](), [backend/cli.py:113-122]()

## System Architecture

After installation, doccano operates with the following components:

```mermaid
graph TB
    Browser["Web Browser"] --> WebServer["doccano webserver\n(Django + DRF)"]
    WebServer <--> Database[(Database\nSQLite/PostgreSQL)]
    WebServer <--> TaskQueue["doccano task\n(Celery Worker)"]
    TaskQueue <--> MessageBroker[(Message Broker\nSQLite/RabbitMQ)]
    TaskQueue --> ImportExport["Data Import/Export"]
    TaskQueue --> AutoLabeling["Auto Labeling"]
    FlowerMonitor["Flower\n(Optional)"] --> TaskQueue
    
    subgraph "Main Components"
        WebServer
        TaskQueue
        Database
        MessageBroker
    end
    
    subgraph "Optional Components"
        ImportExport
        AutoLabeling
        FlowerMonitor
    end
```

The doccano installation creates several key components:

1. **Web Server**: Handles HTTP requests, serves the frontend, and provides API endpoints.
2. **Task Queue**: Processes background tasks such as data import/export.
3. **Database**: Stores project data, annotations, users, etc.
4. **Message Broker**: Facilitates communication between the web server and the task queue.

Sources: [backend/cli.py:26-111](), [backend/pyproject.toml:38-71]()

## Data Directory

When doccano is installed via pip, it creates a directory in the user's home folder to store data:

```
~/doccano/
├── db.sqlite3      # Default SQLite database
└── media/          # Uploaded files storage
```

The location is determined by the `DOCCANO_HOME` environment variable, which defaults to `~/doccano`:

```bash
DOCCANO_HOME = os.path.expanduser(os.environ.get("DOCCANO_HOME", "~/doccano"))
```

Sources: [backend/cli.py:15-16](), [backend/cli.py:19-21]()

## Command-Line Interface

The doccano CLI provides several commands for managing the application:

| Command | Description | Options |
|---------|-------------|---------|
| `init` | Initialize the database | None |
| `migrate` | Update database schema | None |
| `createuser` | Create a user | `--username`, `--password`, `--email` |
| `webserver` | Start the web server | `--port`, `--workers`, `--env_file` |
| `task` | Start the task queue | `--concurrency`, `--env_file` |
| `flower` | Start the Flower monitor | `--env_file`, `--basic_auth` |

The CLI implementation is located in the `backend/cli.py` file and utilizes Django management commands, Gunicorn (on Unix-like systems) or Waitress (on Windows) for the web server, and Celery for the task queue.

Sources: [backend/cli.py:129-177]()

## Upgrading Doccano

To upgrade doccano to the latest version:

```bash
pip install -U doccano
```

If you need to update the database schema:

```bash
doccano migrate
```

**Caution**: If you use SQLite3 as a database, upgrading the package could lead to data loss. Make sure to back up your database before upgrading.

Sources: [docs/install_and_upgrade_doccano.md:325-342]()

## Troubleshooting

### Database Connection Issues

If you encounter database connection issues, check:

1. The `DATABASE_URL` environment variable is set correctly
2. The database server is running
3. The credentials are correct
4. Network connectivity between the application and the database

### Task Queue Issues

If tasks aren't processing:

1. Ensure the task queue is running (`doccano task`)
2. Check if the message broker is configured correctly
3. Look for errors in the task queue logs

Sources: [docs/install_and_upgrade_doccano.md:96-101](), [docs/install_and_upgrade_doccano.md:126]()

---

# Page: Cloud Deployment

# Cloud Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/mkdocs-deployment.yml](.github/workflows/mkdocs-deployment.yml)
- [.github/workflows/publish-image.yml](.github/workflows/publish-image.yml)
- [.github/workflows/pypi-publish.yml](.github/workflows/pypi-publish.yml)
- [.github/workflows/test-installation.yml](.github/workflows/test-installation.yml)
- [README.md](README.md)
- [backend/config/settings/aws.py](backend/config/settings/aws.py)
- [backend/config/settings/gcp.py](backend/config/settings/gcp.py)
- [docker/.env.example](docker/.env.example)
- [docs/advanced/auto_labelling_config.md](docs/advanced/auto_labelling_config.md)
- [docs/images/auto-labeling/custom_rest_request_body.png](docs/images/auto-labeling/custom_rest_request_body.png)
- [docs/images/auto-labeling/custom_rest_request_parameters.png](docs/images/auto-labeling/custom_rest_request_parameters.png)
- [docs/images/auto-labeling/custom_rest_request_template.png](docs/images/auto-labeling/custom_rest_request_template.png)
- [docs/images/auto-labeling/custom_rest_request_test_parameters.png](docs/images/auto-labeling/custom_rest_request_test_parameters.png)
- [docs/install_and_upgrade_doccano.md](docs/install_and_upgrade_doccano.md)
- [docs/requirements.txt](docs/requirements.txt)

</details>



This wiki page provides instructions and information for deploying Doccano to cloud platforms. It covers the available cloud deployment options, configuration settings, and considerations when running Doccano in the cloud. For information about local deployments using Docker or pip, see [Docker Deployment](#2.1) or [PyPI Installation](#2.2).

## Overview of Cloud Deployment Options

Doccano supports several cloud deployment options to help you quickly set up an annotation environment without managing infrastructure. The primary cloud deployment options are:

1. AWS CloudFormation deployment
2. Heroku deployment
3. Custom cloud deployments using Docker images

```mermaid
flowchart TB
    subgraph "Cloud Deployment Options"
        AWS["AWS CloudFormation"]
        Heroku["Heroku App"]
        Docker["Docker-based Custom\nCloud Deployment"]
    end

    User["User"] --> AWS
    User --> Heroku
    User --> Docker

    AWS --> AWS_Resources["CloudFormation Stack\n- EC2 Instance\n- Security Groups\n- S3 Storage"]
    Heroku --> Heroku_Resources["Heroku App\n- Web Dyno\n- Postgres Database"]
    Docker --> Cloud_Provider["Any Cloud Provider\n- Compute Resources\n- Storage Resources"]

    AWS_Resources --> Doccano_App["Doccano Application"]
    Heroku_Resources --> Doccano_App
    Cloud_Provider --> Doccano_App
```

Sources: [README.md:145-154](), [docs/install_and_upgrade_doccano.md:317-324]()

## One-Click Deployment Options

Doccano provides one-click deployment options for AWS and Heroku, making it easy to get started without manually configuring infrastructure.

### AWS CloudFormation Deployment

AWS deployment uses CloudFormation to automate the provisioning of AWS resources required to run Doccano.

```mermaid
flowchart TB
    subgraph "AWS CloudFormation Deployment"
        CFTemplate["CloudFormation Template\n(template.aws.yaml)"]
        CFStack["CloudFormation Stack"]
        EC2["EC2 Instance"]
        S3["S3 Bucket"]
        SG["Security Groups"]
    end

    User["User"] --> DeployButton["AWS CloudFormation\nLaunch Stack Button"]
    DeployButton --> CFTemplate
    CFTemplate --> CFStack
    CFStack --> EC2
    CFStack --> S3
    CFStack --> SG
    
    EC2 --> Docker["Docker Container\nRunning Doccano"]
    S3 --> Storage["File Storage for\nImports/Exports"]
    
    subgraph "Doccano Configuration"
        EnvVars["Environment Variables\n- AWS_ACCESS_KEY_ID\n- AWS_SECRET_ACCESS_KEY\n- REGION_NAME\n- BUCKET_NAME"]
        AWS_Settings["AWS Settings\n(config/settings/aws.py)"]
    end
    
    Docker --> EnvVars
    EnvVars --> AWS_Settings
```

To deploy Doccano on AWS:

1. Click the "Launch Stack" button in the README or documentation
2. Provide required parameters in the CloudFormation console
3. Wait for the stack to be created
4. Access Doccano using the URL provided in the Outputs tab

**Important notes:**
- EC2 KeyPair cannot be created automatically, so you must have an existing EC2 KeyPair in the region
- For HTTPS access, additional configuration is required after deployment

When deployed on AWS, Doccano can use S3 for storage, configured through environment variables:

| Environment Variable | Description | Default |
|-----------------|-------------|---------|
| AWS_ACCESS_KEY_ID | AWS access key ID | Required |
| AWS_SECRET_ACCESS_KEY | AWS secret access key | Required |
| REGION_NAME | AWS region name | us-west-1 |
| BUCKET_NAME | S3 bucket name | doccano |
| AWS_S3_ENDPOINT_URL | Custom S3 endpoint URL | None |

Sources: [README.md:151-156](), [docs/install_and_upgrade_doccano.md:320-323](), [backend/config/settings/aws.py:1-15]()

### Heroku Deployment

Heroku provides a simple way to deploy Doccano with minimal configuration:

```mermaid
flowchart TB
    subgraph "Heroku Deployment"
        HerokuButton["Heroku Deploy Button"]
        HerokuApp["Heroku App"]
        HerokuDB["Postgres Database"]
        HerokuDyno["Web Dyno"]
    end

    User["User"] --> HerokuButton
    HerokuButton --> HerokuApp
    HerokuApp --> HerokuDB
    HerokuApp --> HerokuDyno
    
    HerokuDyno --> DoccanoApp["Doccano Application"]
    
    subgraph "Doccano Environment"
        EnvVars["Environment Variables\n- DATABASE_URL (Auto-configured)\n- ADMIN_USERNAME\n- ADMIN_PASSWORD\n- ADMIN_EMAIL"]
    end
    
    DoccanoApp --> EnvVars
```

To deploy Doccano on Heroku:

1. Click the "Deploy to Heroku" button in the README or documentation
2. Create or log in to your Heroku account
3. Provide the required parameters in the Heroku deployment form
4. Click "Deploy App"
5. Once deployment completes, click "View App" to access Doccano

Heroku automatically configures the necessary database and environment for Doccano to run. You'll need to provide:
- Admin username
- Admin email
- Admin password

Sources: [README.md:153-154](), [docs/install_and_upgrade_doccano.md:323-324]()

## Docker-based Cloud Deployment

For more customized cloud deployments, you can use Doccano's Docker images, which are published to Docker Hub through GitHub Actions workflows.

```mermaid
flowchart TB
    subgraph "Docker Image Publishing Process"
        GitHubTag["GitHub Tag\n(v*.*.*)"]
        WorkflowFile["publish-image.yml"]
        BuildAction["Docker Build Action"]
        DockerHub["Docker Hub\ndoccano/doccano"]
    end

    GitHubTag --> WorkflowFile
    WorkflowFile --> BuildAction
    BuildAction --> DockerHub
    
    subgraph "Available Images"
        AllInOne["doccano/doccano:latest\n(All-in-one image)"]
        Backend["doccano/doccano:backend\n(Backend-only image)"]
        Frontend["doccano/doccano:frontend\n(Frontend-only image)"]
    end
    
    DockerHub --> AllInOne
    DockerHub --> Backend
    DockerHub --> Frontend
    
    subgraph "Cloud Provider"
        Compute["Compute Service"]
        Storage["Storage Service"]
        Database["Database Service"]
    end
    
    AllInOne --> Compute
    Backend --> Compute
    Frontend --> Compute
    Compute --> Storage
    Compute --> Database
```

Doccano provides the following Docker images through Docker Hub:

1. **All-in-one image** (`doccano/doccano:latest`): Contains both frontend and backend
2. **Backend-only image** (`doccano/doccano:backend`): Contains only the Django backend
3. **Frontend-only image** (`doccano/doccano:frontend`): Contains only the Vue.js frontend (Nginx)

To use these images for cloud deployment:

1. Set up the required services on your cloud provider (compute, storage, database)
2. Configure environment variables according to your cloud services
3. Deploy the Doccano Docker image to your cloud provider's compute service
4. Configure networking to make the application accessible

Sources: [.github/workflows/publish-image.yml:1-69](), [README.md:80-107]()

## Environment Configuration for Cloud Deployments

When deploying Doccano to the cloud, various environment variables need to be configured to connect to cloud services like databases and storage.

```mermaid
flowchart LR
    subgraph "Environment Configuration"
        EnvVars["Environment Variables"]
        Settings["Doccano Settings"]
    end
    
    subgraph "Database Configuration"
        DATABASE_URL["DATABASE_URL"]
        POSTGRES_USER["POSTGRES_USER"]
        POSTGRES_PASSWORD["POSTGRES_PASSWORD"]
        POSTGRES_DB["POSTGRES_DB"]
    end
    
    subgraph "Message Broker Configuration"
        RABBITMQ_DEFAULT_USER["RABBITMQ_DEFAULT_USER"]
        RABBITMQ_DEFAULT_PASS["RABBITMQ_DEFAULT_PASS"]
        CELERY_BROKER_URL["CELERY_BROKER_URL"]
    end
    
    subgraph "Admin Configuration"
        ADMIN_USERNAME["ADMIN_USERNAME"]
        ADMIN_EMAIL["ADMIN_EMAIL"]
        ADMIN_PASSWORD["ADMIN_PASSWORD"]
    end
    
    subgraph "Storage Configuration"
        AWS["AWS Storage Settings"]
        GCP["GCP Storage Settings"]
    end
    
    DATABASE_URL --> EnvVars
    POSTGRES_USER --> EnvVars
    POSTGRES_PASSWORD --> EnvVars
    POSTGRES_DB --> EnvVars
    
    RABBITMQ_DEFAULT_USER --> EnvVars
    RABBITMQ_DEFAULT_PASS --> EnvVars
    CELERY_BROKER_URL --> EnvVars
    
    ADMIN_USERNAME --> EnvVars
    ADMIN_EMAIL --> EnvVars
    ADMIN_PASSWORD --> EnvVars
    
    AWS --> EnvVars
    GCP --> EnvVars
    
    EnvVars --> Settings
```

### Common Environment Variables

These environment variables are commonly used across different cloud deployment methods:

| Variable | Description | Example |
|----------|-------------|---------|
| ADMIN_USERNAME | Username for the admin account | admin |
| ADMIN_PASSWORD | Password for the admin account | password |
| ADMIN_EMAIL | Email for the admin account | admin@example.com |
| DATABASE_URL | Database connection string | postgres://user:pass@host:port/db |

### Platform-specific Environment Variables

#### AWS Environment Variables

When using AWS for storage:

| Variable | Description | Default |
|----------|-------------|---------|
| AWS_ACCESS_KEY_ID | AWS access key ID | (Required) |
| AWS_SECRET_ACCESS_KEY | AWS secret access key | (Required) |
| REGION_NAME | AWS region name | us-west-1 |
| BUCKET_NAME | S3 bucket name | doccano |
| AWS_S3_ENDPOINT_URL | Custom S3 endpoint URL | None |

#### GCP Environment Variables

When using GCP for storage:

| Variable | Description | Default |
|----------|-------------|---------|
| GS_PROJECT_ID | Google Cloud project ID | (Required) |
| BUCKET_NAME | GCS bucket name | doccano |
| GOOGLE_APPLICATION_CREDENTIALS | Path to service account credentials file | None |

### Database Configuration

For PostgreSQL database:

| Variable | Description | Example |
|----------|-------------|---------|
| POSTGRES_USER | PostgreSQL username | doccano |
| POSTGRES_PASSWORD | PostgreSQL password | doccano |
| POSTGRES_DB | PostgreSQL database name | doccano |
| DATABASE_URL | Database URL | postgres://doccano:doccano@localhost:5432/doccano |

### Message Broker Configuration

For RabbitMQ message broker:

| Variable | Description | Example |
|----------|-------------|---------|
| RABBITMQ_DEFAULT_USER | RabbitMQ username | doccano |
| RABBITMQ_DEFAULT_PASS | RabbitMQ password | doccano |
| CELERY_BROKER_URL | Broker URL | amqp://doccano:doccano@localhost:5672// |

Sources: [docker/.env.example:1-16](), [backend/config/settings/aws.py:1-15](), [backend/config/settings/gcp.py:1-16](), [docs/install_and_upgrade_doccano.md:96-99](), [docs/install_and_upgrade_doccano.md:122-124]()

## Continuous Deployment

Doccano has workflows in place to automatically build and publish Docker images and Python packages when new versions are released. These artifacts can be used in cloud deployment scenarios.

```mermaid
flowchart TB
    subgraph "GitHub Repository"
        Tag["Git Tag (v*.*.*)"]
        ReleaseWorkflow["Release Creation"]
        PublishWorkflows["Publication Workflows"]
    end
    
    Tag --> ReleaseWorkflow
    ReleaseWorkflow --> PublishWorkflows
    
    subgraph "Artifact Publication"
        PyPIWorkflow["PyPI Publish Workflow\n(pypi-publish.yml)"]
        DockerWorkflow["Docker Publish Workflow\n(publish-image.yml)"]
    end
    
    PublishWorkflows --> PyPIWorkflow
    PublishWorkflows --> DockerWorkflow
    
    subgraph "Artifacts"
        PyPI["PyPI Package\n(pip installable)"]
        DockerHub["Docker Hub Images\n(doccano/doccano)"]
    end
    
    PyPIWorkflow --> PyPI
    DockerWorkflow --> DockerHub
    
    subgraph "Deployment Methods"
        PipInstall["pip install doccano"]
        DockerPull["docker pull doccano/doccano"]
        AWSButton["AWS CloudFormation"]
        HerokuButton["Heroku Deploy"]
    end
    
    PyPI --> PipInstall
    DockerHub --> DockerPull
    DockerHub --> AWSButton
    PyPI --> HerokuButton
```

The continuous deployment workflow includes:

1. Creating a release (tag) in GitHub
2. Automatically triggering the publication workflows
3. Building and publishing the Python package to PyPI
4. Building and publishing Docker images to Docker Hub
5. Making these artifacts available for cloud deployments

Sources: [.github/workflows/pypi-publish.yml:1-53](), [.github/workflows/publish-image.yml:1-69]()

## Considerations and Best Practices

When deploying Doccano to cloud environments, consider the following:

1. **Data Storage**:
   - For production deployments, use PostgreSQL instead of SQLite
   - Configure cloud storage (S3 or GCS) for handling file uploads and exports

2. **Security**:
   - Use strong passwords for admin and database accounts
   - Configure proper access controls for your cloud resources
   - Consider using HTTPS for production deployments

3. **Scalability**:
   - For large datasets or multiple users, allocate sufficient resources to your cloud instances
   - Configure RabbitMQ instead of the default message broker for better performance

4. **Monitoring**:
   - Use Flower to monitor Celery tasks (set `FLOWER_BASIC_AUTH` for authentication)
   - Set up logging and monitoring appropriate for your cloud provider

5. **Updates**:
   - Follow the upgrade guide when updating Doccano in cloud environments
   - Consider using a separate database backup before upgrading

Sources: [docs/install_and_upgrade_doccano.md:325-367](), [README.md:156-157]()

## Troubleshooting

Common issues when deploying to cloud environments:

1. **Database Connection Issues**:
   - Verify that your `DATABASE_URL` or database credentials are correct
   - Check if the database is accessible from your cloud instance

2. **Storage Configuration Problems**:
   - Verify that your cloud storage credentials are correct
   - Check if the bucket has the appropriate permissions

3. **Deployment Failures**:
   - AWS: Check the CloudFormation events for error messages
   - Heroku: Review the build logs in the Heroku dashboard

4. **Resource Limitations**:
   - Ensure your cloud instances have sufficient resources (CPU, memory)
   - Consider upgrading your instance type or plan if needed

5. **Network Issues**:
   - Verify that your cloud instance can access external services if needed
   - Check if your instance is properly configured to allow incoming connections

Sources: [docs/install_and_upgrade_doccano.md:325-367](), [README.md:156-157]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [backend/api/middleware.py](backend/api/middleware.py)

</details>



This page documents the environment variables and configuration options available for customizing your Doccano deployment. Environment configuration is critical for adapting Doccano to different deployment environments, enabling authentication methods, configuring storage options, and setting up databases.

For installation instructions, see [Installation & Deployment](#2) and its sub-pages. For cloud-specific deployment options, see [Cloud Deployment](#2.3).

## Overview of Configuration Methods

Doccano offers several ways to configure the application environment:

```mermaid
flowchart TD
    A["Environment Variables"] --> D["Doccano Configuration"]
    B["Settings Files"] --> D
    C["Command Line Arguments"] --> D
    D --> E["Backend Configuration"]
    D --> F["Frontend Configuration"]
    E --> G["Database Settings"]
    E --> H["Authentication Settings"]
    E --> I["Storage Settings"]
    E --> J["Task Queue Settings"]
```

Sources: `.env`, `.dockerignore`, `.gitignore`

## Core Environment Variables

Doccano uses environment variables as the primary method for configuration across different deployment environments. These variables can be set in a `.env` file or directly in your deployment environment.

### General Configuration

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `DOCCANO_PORT` | Port on which Doccano will run | `8000` | No |
| `DOCCANO_WORKERS` | Number of Gunicorn workers | `2` | No |
| `DOCCANO_DEBUG` | Enable debug mode | `False` | No |
| `DOCCANO_HOST` | Host address to bind | `"127.0.0.1"` | No |
| `DOCCANO_ALLOW_SIGNUP` | Enable user registration | `True` | No |
| `DOCCANO_ADMIN_EMAIL` | Admin user email | - | Only for initial setup |
| `DOCCANO_ADMIN_USERNAME` | Admin username | - | Only for initial setup |
| `DOCCANO_ADMIN_PASSWORD` | Admin password | - | Only for initial setup |

Sources: `.gitignore` (identifies `.env` files), common Django practices

### Database Configuration

Doccano supports both SQLite (default for development) and PostgreSQL (recommended for production) databases.

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `DOCCANO_DATABASE_URL` | Database URL | `"sqlite:///app.db"` | No |
| `DOCCANO_DATABASE_ENGINE` | Database engine | `"django.db.backends.sqlite3"` | No |
| `DOCCANO_DATABASE_NAME` | Database name | `"app.db"` | No |
| `DOCCANO_DATABASE_USER` | Database username | - | For PostgreSQL |
| `DOCCANO_DATABASE_PASSWORD` | Database password | - | For PostgreSQL |
| `DOCCANO_DATABASE_HOST` | Database host | - | For PostgreSQL |
| `DOCCANO_DATABASE_PORT` | Database port | `5432` | For PostgreSQL |

Sources: `.gitignore` (references to `*.sqlite3` files)

```mermaid
flowchart LR
    A["DOCCANO_DATABASE_ENGINE"] --> B{"SQLite or PostgreSQL?"}
    B -->|"SQLite"| C["Local SQLite Database"]
    B -->|"PostgreSQL"| D["External PostgreSQL Database"]
    D --> E(["DOCCANO_DATABASE_HOST"])
    D --> F(["DOCCANO_DATABASE_PORT"])
    D --> G(["DOCCANO_DATABASE_USER"])
    D --> H(["DOCCANO_DATABASE_PASSWORD"])
    D --> I(["DOCCANO_DATABASE_NAME"])
```

Sources: `.gitignore` (references to database files)

## Authentication Configuration

Doccano supports multiple authentication methods, including built-in Django authentication, social authentication (OAuth), and header-based authentication.

### Header-Based Authentication

Header-based authentication allows integration with external authentication systems like reverse proxies or API gateways.

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `HEADER_AUTH_USER_NAME` | HTTP header for username | `"Remote-User"` | For header auth |
| `HEADER_AUTH_USER_GROUPS` | HTTP header for user groups | `"Remote-User-Groups"` | For header auth |
| `HEADER_AUTH_ADMIN_GROUP_NAME` | Group name that grants admin access | `"admin"` | For header auth |
| `HEADER_AUTH_GROUPS_SEPERATOR` | Character to separate groups | `","` | For header auth |

Sources: [backend/api/middleware.py:44-77]()

```mermaid
flowchart TD
    A["HTTP Request"] -->|"Contains Headers"| B["HeaderAuthMiddleware"]
    B -->|"Extract User from\nHEADER_AUTH_USER_NAME"| C{"User exists?"}
    C -->|"No"| D["Continue to other\nauthentication methods"]
    C -->|"Yes"| E["Authenticate User"]
    E --> F["Extract Groups from\nHEADER_AUTH_USER_GROUPS"]
    F --> G{"User in\nHEADER_AUTH_ADMIN_GROUP_NAME?"}
    G -->|"Yes"| H["Set as Superuser"]
    G -->|"No"| I["Regular User"]
```

Sources: [backend/api/middleware.py:44-77]()

### Social Authentication (OAuth)

Doccano supports authentication via OAuth providers like GitHub, Google, and other OpenID Connect providers.

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `OAUTH_GITHUB_KEY` | GitHub OAuth client ID | - | For GitHub auth |
| `OAUTH_GITHUB_SECRET` | GitHub OAuth client secret | - | For GitHub auth |
| `OAUTH_GOOGLE_KEY` | Google OAuth client ID | - | For Google auth |
| `OAUTH_GOOGLE_SECRET` | Google OAuth client secret | - | For Google auth |
| `OAUTH_OIDC_KEY` | OpenID Connect client ID | - | For OIDC auth |
| `OAUTH_OIDC_SECRET` | OpenID Connect client secret | - | For OIDC auth |
| `OAUTH_OIDC_ENDPOINT` | OpenID Connect endpoint URL | - | For OIDC auth |

Sources: Common OAuth implementation patterns

## Storage Configuration

Doccano needs to store various files, including uploaded datasets, exported annotations, and media files.

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `DOCCANO_MEDIA_STORAGE` | Storage backend (`"local"`, `"s3"`, `"gcs"`) | `"local"` | No |
| `DOCCANO_MEDIA_URL` | URL path for media files | `"/media/"` | No |
| `DOCCANO_MEDIA_ROOT` | Directory for media storage | `"media"` | For local storage |
| `AWS_ACCESS_KEY_ID` | AWS access key | - | For S3 storage |
| `AWS_SECRET_ACCESS_KEY` | AWS secret key | - | For S3 storage |
| `AWS_STORAGE_BUCKET_NAME` | S3 bucket name | - | For S3 storage |
| `AWS_S3_REGION_NAME` | S3 region | - | For S3 storage |
| `GS_BUCKET_NAME` | Google Cloud Storage bucket name | - | For GCS storage |
| `GOOGLE_APPLICATION_CREDENTIALS` | Path to GCP credentials file | - | For GCS storage |

Sources: `.dockerignore` (reference to `backend/media`), `.gitignore` (reference to `backend/media`)

```mermaid
flowchart TD
    A["DOCCANO_MEDIA_STORAGE"] --> B{"Storage Type"}
    B -->|"local"| C["Local File System Storage"]
    B -->|"s3"| D["Amazon S3 Storage"]
    B -->|"gcs"| E["Google Cloud Storage"]
    C --> F["DOCCANO_MEDIA_ROOT"]
    D --> G["AWS_STORAGE_BUCKET_NAME"]
    D --> H["AWS_ACCESS_KEY_ID"]
    D --> I["AWS_SECRET_ACCESS_KEY"]
    E --> J["GS_BUCKET_NAME"]
    E --> K["GOOGLE_APPLICATION_CREDENTIALS"]
```

Sources: `.dockerignore` (reference to `backend/media`), `.gitignore` (reference to `backend/media`)

## Task Queue Configuration

Doccano uses Celery for asynchronous task processing, such as data import/export and auto-labeling.

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `CELERY_BROKER_URL` | URL of the message broker | `"redis://localhost:6379/0"` | No |
| `CELERY_RESULT_BACKEND` | URL of the result backend | `"redis://localhost:6379/0"` | No |
| `DOCCANO_USE_CELERY` | Enable Celery task queue | `True` | No |

Sources: `.gitignore` (reference to `celerybeat-schedule`)

## Security Configuration

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `DOCCANO_SECRET_KEY` | Django secret key | Auto-generated | Recommended for production |
| `DOCCANO_ALLOW_CORS` | Enable CORS | `False` | No |
| `DOCCANO_CSRF_TRUSTED_ORIGINS` | Trusted origins for CSRF | - | For production |

Sources: Common Django security patterns

## Email Configuration

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `DOCCANO_EMAIL_HOST` | SMTP server host | - | For email functionality |
| `DOCCANO_EMAIL_PORT` | SMTP server port | `587` | For email functionality |
| `DOCCANO_EMAIL_HOST_USER` | SMTP username | - | For email functionality |
| `DOCCANO_EMAIL_HOST_PASSWORD` | SMTP password | - | For email functionality |
| `DOCCANO_EMAIL_USE_TLS` | Use TLS for SMTP | `True` | For email functionality |
| `DOCCANO_EMAIL_FROM` | From address for emails | - | For email functionality |

Sources: Common Django email configuration patterns

## Configuration Files

Doccano uses several configuration files that can be customized:

| File | Description | Location |
|------|-------------|----------|
| `.env` | Environment variables | Project root |
| `settings.py` | Django settings | Backend directory |
| `nuxt.config.js` | Frontend configuration | Frontend directory |
| `docker-compose.yml` | Docker deployment configuration | Project root |

Sources: `.gitignore` (reference to `.env`), common project structure

## Environment-Specific Configuration Examples

### Development Environment

```
DOCCANO_DEBUG=True
DOCCANO_DATABASE_ENGINE=django.db.backends.sqlite3
DOCCANO_DATABASE_NAME=app.db
DOCCANO_MEDIA_STORAGE=local
DOCCANO_MEDIA_ROOT=media
DOCCANO_USE_CELERY=False
```

### Production Environment

```
DOCCANO_DEBUG=False
DOCCANO_HOST=0.0.0.0
DOCCANO_PORT=8000
DOCCANO_WORKERS=4
DOCCANO_DATABASE_ENGINE=django.db.backends.postgresql
DOCCANO_DATABASE_NAME=doccano
DOCCANO_DATABASE_USER=doccano
DOCCANO_DATABASE_PASSWORD=your-secure-password
DOCCANO_DATABASE_HOST=postgres
DOCCANO_DATABASE_PORT=5432
DOCCANO_SECRET_KEY=your-secure-secret-key
DOCCANO_CSRF_TRUSTED_ORIGINS=https://yourdomain.com
CELERY_BROKER_URL=redis://redis:6379/0
CELERY_RESULT_BACKEND=redis://redis:6379/0
```

Sources: Common deployment practices

## Troubleshooting Configuration Issues

Here are some common configuration issues and their solutions:

1. **Database connection errors**: Verify that `DOCCANO_DATABASE_*` variables are correctly set and that the database server is accessible.

2. **File storage issues**: Check that the appropriate storage backend is configured and that permissions are set correctly.

3. **Authentication problems**: Ensure that authentication variables are properly configured for your chosen authentication method.

4. **Task queue failures**: Verify that the Celery broker (usually Redis) is running and accessible via the configured URL.

5. **Environment variables not being read**: Make sure your `.env` file is in the correct location or that variables are properly exported in your environment.

Sources: Common configuration troubleshooting steps

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [backend/cli.py](backend/cli.py)
- [backend/examples/tests/test_example.py](backend/examples/tests/test_example.py)
- [backend/examples/views/example.py](backend/examples/views/example.py)
- [backend/labels/tests/test_category.py](backend/labels/tests/test_category.py)
- [backend/labels/tests/test_span.py](backend/labels/tests/test_span.py)
- [backend/labels/tests/test_text_label.py](backend/labels/tests/test_text_label.py)
- [backend/poetry.lock](backend/poetry.lock)
- [backend/pyproject.toml](backend/pyproject.toml)
- [frontend/.eslintrc.js](frontend/.eslintrc.js)
- [frontend/assets/6737785.png](frontend/assets/6737785.png)
- [frontend/assets/images/demo/cat.jpeg](frontend/assets/images/demo/cat.jpeg)
- [frontend/components/tasks/image/RegionList.vue](frontend/components/tasks/image/RegionList.vue)
- [frontend/components/tasks/sequenceLabeling/EntityEditor.vue](frontend/components/tasks/sequenceLabeling/EntityEditor.vue)
- [frontend/components/tasks/sequenceLabeling/LabelingMenu.vue](frontend/components/tasks/sequenceLabeling/LabelingMenu.vue)
- [frontend/i18n/index.js](frontend/i18n/index.js)
- [frontend/jest.config.js](frontend/jest.config.js)
- [frontend/nuxt.config.js](frontend/nuxt.config.js)
- [frontend/package.json](frontend/package.json)
- [frontend/pages/demo/image-classification/index.vue](frontend/pages/demo/image-classification/index.vue)
- [frontend/pages/demo/object-detection/index.vue](frontend/pages/demo/object-detection/index.vue)
- [frontend/pages/demo/segmentation/index.vue](frontend/pages/demo/segmentation/index.vue)
- [frontend/plugins/vue-konva.js](frontend/plugins/vue-konva.js)
- [frontend/tsconfig.json](frontend/tsconfig.json)
- [frontend/vue-shim.d.ts](frontend/vue-shim.d.ts)
- [frontend/yarn.lock](frontend/yarn.lock)

</details>



This document describes the overall architecture of Doccano, a web-based text annotation tool for machine learning practitioners. It covers the high-level system components, their interactions, and the key architectural patterns used in the application. For installation instructions, see [Installation & Deployment](#2), and for development details, see [Development Guide](#9).

## 1. Overview

Doccano is built on a modern web application architecture that separates the frontend and backend components. The system follows a three-tier architecture:

1. **User Interface Layer**: A Vue.js/Nuxt.js frontend application
2. **Application Layer**: A Django REST API backend with Celery for asynchronous task processing
3. **Data Layer**: Database storage (SQLite by default, with PostgreSQL support)

```mermaid
graph TB
    User["User Browser"] <--> Frontend["Frontend Application"]
    Frontend <--> Backend["Backend API"]
    Backend <--> DB[(Database)]
    Backend <--> TaskQueue["Task Queue"]
    
    subgraph "User Interface Layer"
        Frontend
    end
    
    subgraph "Application Layer"
        Backend
        TaskQueue
    end
    
    subgraph "Data Layer"
        DB
    end
    
    TaskQueue --> ImportExport["Data Import/Export"]
    TaskQueue --> AutoLabeling["Auto Labeling"]
```

Sources:
- [frontend/nuxt.config.js:1-179]()
- [frontend/package.json:1-109]()
- [backend/pyproject.toml:1-160]()
- [backend/cli.py:1-184]()

## 2. Core Components

The application consists of several key components that work together to provide text annotation functionality:

```mermaid
graph TD
    subgraph "Frontend Components"
        FE_App["Vue Application"]
        FE_Router["Vue Router"]
        FE_Store["Vuex Store"]
        FE_Pages["Pages"]
        FE_Components["UI Components"]
        FE_Services["API Services"]
    end
    
    subgraph "Backend Components"
        BE_API["Django REST API"]
        BE_Models["Django Models"]
        BE_Auth["Authentication"]
        BE_Celery["Celery Tasks"]
    end
    
    subgraph "Core Features"
        Projects["Project Management"]
        Datasets["Dataset Management"]
        Annotations["Annotation System"]
        Export["Data Export"]
        Import["Data Import"]
        AutoLabel["Auto Labeling"]
    end
    
    FE_App --> FE_Router
    FE_App --> FE_Store
    FE_Router --> FE_Pages
    FE_Pages --> FE_Components
    FE_Components --> FE_Services
    FE_Services --> BE_API
    
    BE_API --> BE_Models
    BE_API --> BE_Auth
    BE_API --> BE_Celery
    
    BE_API --> Projects
    BE_API --> Datasets
    BE_API --> Annotations
    BE_API --> Export
    BE_API --> Import
    BE_API --> AutoLabel
```

Sources:
- [frontend/nuxt.config.js:43-51]()
- [backend/cli.py:12-22]()
- [backend/pyproject.toml:38-71]()

## 3. Frontend Architecture

The frontend is built with Vue.js/Nuxt.js, providing a responsive and interactive user interface for annotation tasks.

### 3.1 Key Technologies

- **Vue.js**: Progressive JavaScript framework
- **Nuxt.js**: Vue framework providing structure and conventions
- **Vuex**: State management
- **Vue Router**: Navigation management
- **Vuetify**: Material Design component library

### 3.2 Frontend Structure

```mermaid
graph LR
    App["Nuxt App"] --> Router["Vue Router"]
    App --> Store["Vuex Store"]
    App --> Plugins["Plugins"]
    App --> Services["API Services"]
    App --> Components["UI Components"]
    
    Router --> Pages["Page Components"]
    
    Store --> Auth["Auth Store"]
    Store --> Project["Project Store"]
    Store --> Example["Example Store"]
    Store --> Label["Label Store"]
    
    Services --> API["API Service"]
    Services --> Project["Project Service"]
    Services --> Example["Example Service"]
    Services --> Label["Label Service"]
    
    Components --> TaskComponents["Task Components"]
    TaskComponents --> TextClassification["Text Classification"]
    TaskComponents --> SequenceLabeling["Sequence Labeling"]
    TaskComponents --> Seq2Seq["Seq2Seq"]
    TaskComponents --> ImageClassification["Image Classification"]
    TaskComponents --> ObjectDetection["Object Detection"]
    TaskComponents --> Segmentation["Segmentation"]
    TaskComponents --> Audio["Audio Annotation"]
```

Sources:
- [frontend/nuxt.config.js:43-51]()
- [frontend/pages/demo/image-classification/index.vue:1-96]()
- [frontend/pages/demo/object-detection/index.vue:1-224]()
- [frontend/pages/demo/segmentation/index.vue:1-216]()
- [frontend/components/tasks/sequenceLabeling/EntityEditor.vue:1-280]()
- [frontend/components/tasks/sequenceLabeling/LabelingMenu.vue:1-113]()

### 3.3 Component Structure

The frontend uses specialized components for different annotation types:

| Annotation Type | Key Components | Purpose |
|----------------|----------------|---------|
| Text Classification | LabelGroup | Manage label selection for text |
| Sequence Labeling | EntityEditor, LabelingMenu | Create and manage text spans |
| Image Classification | LabelGroup | Manage label selection for images |
| Object Detection | VBoundingBox, RegionList | Create and manage bounding boxes |
| Segmentation | VSegmentation, RegionList | Create and manage polygons |
| Audio Annotation | WaveSurfer components | Annotate audio segments |

Sources:
- [frontend/components/tasks/sequenceLabeling/EntityEditor.vue:1-280]()
- [frontend/components/tasks/sequenceLabeling/LabelingMenu.vue:1-113]()
- [frontend/components/tasks/image/RegionList.vue:1-70]()

## 4. Backend Architecture

The backend is built with Django and Django REST Framework, providing a robust API for frontend communication and data management.

### 4.1 Key Technologies

- **Django**: Python web framework
- **Django REST Framework**: API framework
- **Celery**: Asynchronous task queue
- **Django ORM**: Database access

### 4.2 API Structure

```mermaid
graph TD
    API["Django REST Framework API"]
    API --> Auth["Authentication API"]
    API --> Projects["Project API"]
    API --> Examples["Example API"]
    API --> Labels["Label API"]
    API --> Users["User API"]
    API --> Import["Import API"]
    API --> Export["Export API"]
    API --> AutoLabel["Auto-Labeling API"]
    
    subgraph "Django Models"
        Project["Project Model"]
        Example["Example Model"]
        Label["Label Model"]
        LabelType["LabelType Model"]
        User["User Model"]
        Role["Role Model"]
    end
    
    Projects --> Project
    Examples --> Example
    Labels --> Label
    Labels --> LabelType
    Users --> User
    Users --> Role
    
    subgraph "Async Tasks"
        ImportTask["Import Task"]
        ExportTask["Export Task"]
        AutoLabelTask["Auto-Label Task"]
    end
    
    Import --> ImportTask
    Export --> ExportTask
    AutoLabel --> AutoLabelTask
```

Sources:
- [backend/examples/views/example.py:1-55]()
- [backend/pyproject.toml:38-71]()
- [backend/cli.py:97-122]()

### 4.3 Django Models

The core data models in Doccano:

| Model | Purpose |
|-------|---------|
| Project | Container for annotation projects |
| Example | Individual data instances to be annotated |
| LabelType | Definition of label types (Category, Span, Relation) |
| Label | Annotations added by users |
| User | User information and authentication |
| Role | User roles and permissions |

Sources:
- [backend/examples/views/example.py:7-11]()
- [backend/labels/tests/test_span.py:1-207]()
- [backend/labels/tests/test_category.py:1-206]()
- [backend/labels/tests/test_text_label.py:1-64]()

### 4.4 Asynchronous Processing

Doccano uses Celery for handling computationally intensive and time-consuming tasks:

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant Backend
    participant CeleryWorker
    participant Database
    
    User->>Frontend: Request data import
    Frontend->>Backend: POST /api/projects/{id}/import
    Backend->>CeleryWorker: Enqueue import task
    Backend->>Frontend: Task started (202)
    CeleryWorker->>Database: Process and store data
    CeleryWorker->>Database: Update task status
    User->>Frontend: Request task status
    Frontend->>Backend: GET /api/projects/{id}/tasks/{task_id}
    Backend->>Database: Query task status
    Backend->>Frontend: Task status
    Frontend->>User: Display task status
```

Sources:
- [backend/cli.py:97-122]()
- [backend/pyproject.toml:56-61]()

## 5. Authentication System

Doccano supports multiple authentication methods:

```mermaid
graph LR
    User["User"] --> LoginPage["Login Page"]
    LoginPage --> BasicAuth["Username/Password"]
    LoginPage --> OAuth["OAuth Providers"]
    
    OAuth --> GitHub["GitHub"]
    OAuth --> Google["Google"]
    OAuth --> OIDC["OpenID Connect"]
    
    BasicAuth --> AuthBackend["Django Auth Backend"]
    OAuth --> AuthBackend
    
    AuthBackend --> JWT["JWT Token"]
    JWT --> APIAccess["API Access"]
```

Sources:
- [backend/pyproject.toml:57]()
- [backend/pyproject.toml:70]()

## 6. Data Flow in Annotation Process

The typical workflow in Doccano:

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant Backend
    participant Database
    
    User->>Frontend: Login
    Frontend->>Backend: Authentication request
    Backend->>Frontend: Auth token
    
    User->>Frontend: Create project
    Frontend->>Backend: Create project request
    Backend->>Database: Store project
    
    User->>Frontend: Import dataset
    Frontend->>Backend: Upload files
    Backend->>Backend: Process files (Celery)
    Backend->>Database: Store examples
    
    User->>Frontend: Define label types
    Frontend->>Backend: Create label types
    Backend->>Database: Store label types
    
    User->>Frontend: Annotate example
    Frontend->>Backend: Create label
    Backend->>Database: Store label
    
    User->>Frontend: Export dataset
    Frontend->>Backend: Export request
    Backend->>Backend: Generate export (Celery)
    Backend->>Frontend: Downloadable file
    Frontend->>User: Download file
```

Sources:
- [backend/examples/views/example.py:14-54]()
- [backend/examples/tests/test_example.py:1-148]()

## 7. Project Management

Projects are the core organization unit in Doccano, containing examples, label types, and annotations.

### 7.1 Project Types

Doccano supports various project types, each corresponding to a different annotation task:

| Project Type | Description | Annotation Interface |
|-------------|-------------|----------------------|
| Document Classification | Assign labels to entire documents | LabelGroup component |
| Sequence Labeling | Create spans in text with labels | EntityEditor component |
| Sequence to Sequence | Create text output for text input | Text input component |
| Image Classification | Assign labels to images | LabelGroup component |
| Object Detection | Create bounding boxes in images | VBoundingBox component |
| Segmentation | Create polygon areas in images | VSegmentation component |
| Speech to Text | Transcribe audio | WaveSurfer component |

Sources:
- [backend/labels/tests/test_span.py:19-21]()
- [backend/examples/tests/test_example.py:13-14]()
- [frontend/pages/demo/image-classification/index.vue:1-96]()
- [frontend/pages/demo/object-detection/index.vue:1-224]()
- [frontend/pages/demo/segmentation/index.vue:1-216]()

### 7.2 Collaboration Models

Doccano supports two collaboration models:

1. **Non-collaborative mode**: Users work independently, and their annotations don't affect each other
2. **Collaborative mode**: Users work together on the same dataset, and annotations are shared

Sources:
- [backend/labels/tests/test_span.py:14-15]()
- [backend/labels/tests/test_category.py:13-14]()
- [backend/labels/tests/test_text_label.py:13]()

## 8. Deployment Architecture

Doccano can be deployed in several ways:

```mermaid
graph TD
    subgraph "Deployment Options"
        Docker["Docker Deployment"]
        PyPI["PyPI Package"]
        Cloud["Cloud Deployment"]
    end
    
    Docker --> DockerCompose["Docker Compose"]
    Docker --> Kubernetes["Kubernetes"]
    
    PyPI --> Development["Development Setup"]
    PyPI --> Production["Production Setup"]
    
    Cloud --> Heroku["Heroku"]
    Cloud --> AWS["AWS"]
    Cloud --> GCP["Google Cloud"]
    
    subgraph "Components"
        Frontend["Vue.js Frontend"]
        Backend["Django Backend"]
        Celery["Celery Workers"]
        Database["Database"]
        Storage["File Storage"]
    end
    
    DockerCompose --> Frontend
    DockerCompose --> Backend
    DockerCompose --> Celery
    DockerCompose --> Database
    
    Production --> Frontend
    Production --> Backend
    Production --> Celery
    Production --> Database
    
    Storage --> Local["Local Storage"]
    Storage --> S3["S3 Compatible"]
    Storage --> GCS["Google Cloud Storage"]
```

Sources:
- [backend/cli.py:27-96]()
- [.dockerignore:1-25]()
- [backend/pyproject.toml:35-36]()

## 9. Command Line Interface

Doccano provides a comprehensive CLI for management operations:

| Command | Description |
|---------|-------------|
| `doccano init` | Initialize the database |
| `doccano migrate` | Apply database migrations |
| `doccano createuser` | Create an admin user |
| `doccano webserver` | Run the web server |
| `doccano task` | Run the task queue worker |
| `doccano flower` | Run Celery monitoring tool |

Sources:
- [backend/cli.py:133-164]()
- [backend/cli.py:72-122]()

## 10. I18n Support

Doccano supports multiple languages through internationalization:

```mermaid
graph LR
    I18n["i18n System"] --> EN["English"]
    I18n --> ZH["Chinese"]
    I18n --> FR["French"]
    I18n --> DE["German"]
```

Sources:
- [frontend/i18n/index.js:1-39]()
- [frontend/nuxt.config.js:57]()

## 11. System Requirements

Doccano has the following system requirements:

- **Backend**: Python 3.8+ with dependencies managed by Poetry
- **Frontend**: Node.js with dependencies managed by Yarn
- **Database**: SQLite (default) or PostgreSQL
- **Task Queue**: Redis (for Celery)

Sources:
- [backend/pyproject.toml:38-71]()
- [frontend/package.json:19-61]()
- [backend/pyproject.toml:16-19]()

## 12. Testing Architecture

Doccano uses comprehensive testing for both frontend and backend:

| Component | Testing Framework | Test Types |
|-----------|------------------|------------|
| Frontend | Jest | Unit tests, component tests |
| Backend | Django Test | Model tests, view tests, API tests |

Sources:
- [frontend/jest.config.js:1-16]()
- [backend/labels/tests/test_span.py:1-207]()
- [backend/examples/tests/test_example.py:1-148]()

## 13. Data Storage

Doccano uses a relational database to store project data, annotations, and user information. The storage strategy is:

| Data Type | Storage Location | Formats |
|-----------|-----------------|---------|
| Project metadata | Database | Database records |
| Examples (texts/images) | Database / File storage | Raw text, URLs, file paths |
| Annotations | Database | JSON structures |
| Exported data | Temporary storage | JSON, CSV, JSONL |

Sources:
- [backend/pyproject.toml:20-29]()
- [.gitignore:84-88]()

## 14. Security Considerations

Doccano implements several security features:

1. **Authentication**: Multiple authentication methods with JWT
2. **Authorization**: Role-based access control
3. **CSRF Protection**: Django's built-in CSRF protection
4. **Input Validation**: Form and API input validation

Sources:
- [backend/examples/views/example.py:16]()
- [backend/examples/views/example.py:53]()

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/.eslintrc.js](frontend/.eslintrc.js)
- [frontend/assets/6737785.png](frontend/assets/6737785.png)
- [frontend/assets/images/demo/cat.jpeg](frontend/assets/images/demo/cat.jpeg)
- [frontend/components/layout/TheSideBar.vue](frontend/components/layout/TheSideBar.vue)
- [frontend/components/tasks/image/RegionList.vue](frontend/components/tasks/image/RegionList.vue)
- [frontend/components/tasks/sequenceLabeling/EntityEditor.vue](frontend/components/tasks/sequenceLabeling/EntityEditor.vue)
- [frontend/components/tasks/sequenceLabeling/LabelingMenu.vue](frontend/components/tasks/sequenceLabeling/LabelingMenu.vue)
- [frontend/i18n/index.js](frontend/i18n/index.js)
- [frontend/jest.config.js](frontend/jest.config.js)
- [frontend/layouts/project.vue](frontend/layouts/project.vue)
- [frontend/layouts/workspace.vue](frontend/layouts/workspace.vue)
- [frontend/middleware/check-admin.js](frontend/middleware/check-admin.js)
- [frontend/nuxt.config.js](frontend/nuxt.config.js)
- [frontend/package.json](frontend/package.json)
- [frontend/pages/demo/image-classification/index.vue](frontend/pages/demo/image-classification/index.vue)
- [frontend/pages/demo/object-detection/index.vue](frontend/pages/demo/object-detection/index.vue)
- [frontend/pages/demo/segmentation/index.vue](frontend/pages/demo/segmentation/index.vue)
- [frontend/pages/projects/_id/dataset/export.vue](frontend/pages/projects/_id/dataset/export.vue)
- [frontend/pages/projects/_id/dataset/import.vue](frontend/pages/projects/_id/dataset/import.vue)
- [frontend/plugins/services.ts](frontend/plugins/services.ts)
- [frontend/plugins/vue-konva.js](frontend/plugins/vue-konva.js)
- [frontend/repositories/member/apiMemberRepository.ts](frontend/repositories/member/apiMemberRepository.ts)
- [frontend/repositories/upload/apiParseRepository.ts](frontend/repositories/upload/apiParseRepository.ts)
- [frontend/services/api.service.js](frontend/services/api.service.js)
- [frontend/store/auth.js](frontend/store/auth.js)
- [frontend/store/projects.js](frontend/store/projects.js)
- [frontend/tsconfig.json](frontend/tsconfig.json)
- [frontend/vue-shim.d.ts](frontend/vue-shim.d.ts)
- [frontend/yarn.lock](frontend/yarn.lock)

</details>



## Purpose and Scope

This document describes the frontend architecture of the Doccano annotation tool. It covers the technology stack, design patterns, code organization, and key components of the frontend application. For information about the backend structure, see [Backend Architecture](#3.2).

## Technology Stack

Doccano's frontend is built on the following technologies:

- **Vue.js (2.x)**: JavaScript framework for building user interfaces
- **Nuxt.js**: Framework built on top of Vue.js for application structure and routing
- **Vuetify**: Material Design component framework for Vue.js
- **TypeScript**: Typed superset of JavaScript used for type safety
- **Vuex**: State management pattern and library
- **Axios**: Promise-based HTTP client

Sources: [frontend/package.json:19-60](), [frontend/nuxt.config.js:1-179]()

## Architecture Overview

Doccano's frontend follows a layered architecture inspired by Clean Architecture principles. The codebase is organized to separate concerns and maintain clear dependencies between layers.

```mermaid
flowchart TB
    subgraph "Presentation Layer"
        UI["UI Components"]
        Pages["Pages"]
        Layouts["Layouts"]
    end
    
    subgraph "Application Layer"
        AppServices["Application Services"]
    end
    
    subgraph "Infrastructure Layer"
        Repositories["Repositories"]
        ApiService["API Service"]
    end
    
    UI --> Pages
    Pages --> Layouts
    UI --> AppServices
    Pages --> AppServices
    AppServices --> Repositories
    Repositories --> ApiService
    ApiService --> Backend["Backend API"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [frontend/plugins/services.ts:1-50](), [frontend/services/api.service.js:1-43]()

## Service Registry Pattern

Doccano uses a service registry pattern to make services available throughout the application via Vue plugins. This approach enables dependency injection and facilitates testing.

```mermaid
flowchart TD
    subgraph "Plugin Registration"
        Plugins["Nuxt Plugins"]
        Services["plugins/services.ts"]
        Repositories["plugins/repositories.ts"]
    end
    
    subgraph "Service Implementation"
        AppServices["Application Services"]
        Repos["Repository Implementations"]
        ApiService["API Service"]
    end
    
    subgraph "Vue Components"
        Components["Vue Components"]
    end
    
    Plugins --> Services
    Plugins --> Repositories
    Services --> AppServices
    Repositories --> Repos
    Repos --> ApiService
    Components --> Services
    AppServices --> Repos
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

The service registration is handled in `plugins/services.ts`, where application services are instantiated with their repository dependencies:

Sources: [frontend/plugins/services.ts:1-50](), [frontend/nuxt.config.js:43-51]()

## Core Components

### Presentation Layer

The presentation layer consists of:

1. **Layouts**: Define the overall page structure
2. **Pages**: Define the content for specific routes
3. **Components**: Reusable UI elements

```mermaid
flowchart TD
    subgraph "Layouts"
        ProjectLayout["project.vue"]
        WorkspaceLayout["workspace.vue"]
    end
    
    subgraph "Pages"
        ProjectPage["projects/_id/*.vue"]
        DatasetPage["projects/_id/dataset/*.vue"]
    end
    
    subgraph "Components"
        TheSideBar["TheSideBar.vue"]
        TheHeader["TheHeader.vue"]
        EntityEditor["EntityEditor.vue"]
        LabelingMenu["LabelingMenu.vue"]
    end
    
    ProjectPage --> ProjectLayout
    DatasetPage --> ProjectLayout
    ProjectLayout --> TheSideBar
    ProjectLayout --> TheHeader
    DatasetPage --> EntityEditor
    EntityEditor --> LabelingMenu
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [frontend/layouts/project.vue:1-53](), [frontend/layouts/workspace.vue:1-54](), [frontend/components/layout/TheSideBar.vue:1-143]()

### Application Layer

The application layer contains services that implement business logic:

- **Project management**: Handle project CRUD operations
- **Label management**: Handle label type operations
- **Example management**: Handle document and annotation operations
- **Task-specific services**: Services for different annotation tasks (sequence labeling, bounding box, etc.)

Sources: [frontend/plugins/services.ts:3-22](), [frontend/services/application/project/projectApplicationService.js]()

### Infrastructure Layer

The infrastructure layer handles communication with external systems:

1. **Repositories**: Implement data access logic for different entities
2. **API Service**: Base service for making HTTP requests

The main API service provides methods for common HTTP operations:

Sources: [frontend/services/api.service.js:1-43](), [frontend/repositories/member/apiMemberRepository.ts:1-53](), [frontend/repositories/upload/apiParseRepository.ts:1-29]()

## State Management

Doccano uses Vuex for state management with the following stores:

### Authentication Store

Manages authentication state, user information, and login/logout functionality.

```mermaid
flowchart LR
    subgraph "Auth Store"
        AuthState["State:\n- username\n- id\n- isAuthenticated\n- isStaff"]
        AuthMutations["Mutations:\n- setUsername\n- setUserId\n- setAuthenticated\n- setIsStaff"]
        AuthActions["Actions:\n- authenticateUser\n- initAuth\n- logout"]
        AuthGetters["Getters:\n- isAuthenticated\n- getUsername\n- getUserId\n- isStaff"]
    end
    
    AuthActions --> AuthMutations
    AuthMutations --> AuthState
    AuthState --> AuthGetters
    AuthActions --> Repositories["Auth Repository"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [frontend/store/auth.js:1-72]()

### Project Store

Manages current project state.

```mermaid
flowchart LR
    subgraph "Project Store"
        ProjectState["State:\n- current"]
        ProjectMutations["Mutations:\n- setCurrent"]
        ProjectActions["Actions:\n- setCurrentProject"]
        ProjectGetters["Getters:\n- currentProject\n- project"]
    end
    
    ProjectActions --> ProjectMutations
    ProjectMutations --> ProjectState
    ProjectState --> ProjectGetters
    ProjectActions --> Services["Project Service"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [frontend/store/projects.js:1-31]()

## Routing and Navigation

Doccano uses Nuxt's routing system with the following patterns:

1. **Dynamic Routes**: Uses parameters for project ID and other dynamic values (e.g., `/projects/:id/dataset`)
2. **Middleware**: Provides route protection and data preparation
   - `check-auth`: Verifies authentication status
   - `auth`: Redirects unauthenticated users
   - `setCurrentProject`: Loads project data before rendering
   - `isProjectAdmin`: Checks admin permissions

```mermaid
flowchart TD
    Route["Route Request"] --> CheckAuth["check-auth Middleware"]
    CheckAuth --> Auth["auth Middleware"]
    Auth --> SetProject["setCurrentProject Middleware"]
    SetProject --> IsAdmin["isProjectAdmin Middleware"]
    IsAdmin --> Page["Render Page"]
    
    CheckAuth -..-> Login["Redirect to Login"]
    Auth -..-> Login
    SetProject -..-> Projects["Redirect to Projects"]
    IsAdmin -..-> ProjectHome["Redirect to Project Home"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [frontend/middleware/check-admin.js:1-19](), [frontend/pages/projects/_id/dataset/export.vue:46-48]()

## Component Communication Patterns

Components in Doccano communicate through various patterns:

1. **Props and Events**: Parent-child component communication
2. **Vuex Store**: Shared state across components
3. **Service Injection**: Access to application services via `this.$services`
4. **Repository Injection**: Direct access to repositories via `this.$repositories`

```mermaid
flowchart TD
    subgraph "Component Hierarchy"
        ParentComponent["Parent Component"] 
        ChildComponent["Child Component"]
    end
    
    subgraph "Global State"
        VuexStore["Vuex Store"]
    end
    
    subgraph "Services"
        AppServices["Application Services"]
        Repositories["Repositories"]
    end
    
    ParentComponent -- "Props" --> ChildComponent
    ChildComponent -- "Events" --> ParentComponent
    ParentComponent <--> VuexStore
    ChildComponent <--> VuexStore
    ParentComponent <--> AppServices
    ChildComponent <--> AppServices
    AppServices <--> Repositories
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [frontend/components/tasks/sequenceLabeling/EntityEditor.vue:1-279](), [frontend/components/tasks/sequenceLabeling/LabelingMenu.vue:1-113]()

## Internationalization (i18n)

Doccano supports multiple languages through Nuxt's i18n module:

| Language | Code | File |
|----------|------|------|
| English  | en   | en   |
| Chinese  | zh   | zh   |
| French   | fr   | fr   |
| German   | de   | de   |

Sources: [frontend/i18n/index.js:1-40](), [frontend/nuxt.config.js:57]()

## Key Patterns and Principles

### Dependency Injection

Services and repositories are injected into Vue components, making them accessible via `this.$services` and `this.$repositories`. This pattern facilitates testing and loose coupling.

Sources: [frontend/plugins/services.ts:31-48]()

### Repository Pattern

Data access is abstracted behind repository interfaces, with API implementations handling the actual HTTP requests. This pattern isolates the data access logic from the business logic.

### Service Layer Pattern

Business logic is encapsulated in application services, which operate on domain models and coordinate with repositories. This separates business rules from data access concerns.

### Component Composition

UI elements are composed of reusable components, with clear hierarchies and responsibilities:

- Layouts define page structure
- Pages define route-specific content
- Components define reusable UI elements

Sources: [frontend/layouts/project.vue:1-53](), [frontend/components/layout/TheSideBar.vue:1-143]()

## Data Flow Example: Annotation Process

To illustrate how these components work together, here's the data flow for the annotation process:

```mermaid
sequenceDiagram
    participant User
    participant UI as "UI Component (EntityEditor)"
    participant Service as "Application Service"
    participant Repository as "Repository"
    participant API as "API Service"
    participant Backend as "Backend API"
    
    User->>UI: Select text span
    UI->>UI: Show label menu
    User->>UI: Select label
    UI->>Service: Add entity (this.$services.sequenceLabeling)
    Service->>Repository: Create span
    Repository->>API: POST request
    API->>Backend: HTTP request
    Backend->>API: Response
    API->>Repository: Return data
    Repository->>Service: Return model
    Service->>UI: Update UI
    UI->>User: Show annotation
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [frontend/components/tasks/sequenceLabeling/EntityEditor.vue:141-277]()

## Plugin System

Doccano extends Vue's functionality through plugins:

1. **Service Plugin**: Registers application services
2. **Repository Plugin**: Registers repositories
3. **Vue-specific Plugins**: Vue-Konva, Vue-Shortkey, etc.

Sources: [frontend/plugins/services.ts:1-50](), [frontend/plugins/vue-konva.js:1-5](), [frontend/nuxt.config.js:43-51]()

## Development and Build Process

Doccano uses Nuxt's development and build workflows:

- **Development**: `yarn dev` - Starts a development server with hot reloading
- **Build**: `yarn build` - Builds the application for production
- **Start**: `yarn start` - Starts the production server
- **Generate**: `yarn generate` - Generates a static version of the application

Sources: [frontend/package.json:7-17]()

## Summary

Doccano's frontend architecture follows clean architecture principles with clear separation of concerns. The use of Vue.js, Nuxt, and Vuetify provides a solid foundation for building a responsive and maintainable annotation tool. The application is organized into layers with well-defined responsibilities, making it easier to understand, test, and extend.

The combination of service-oriented design, repository pattern, and state management creates a robust architecture that handles the complex requirements of annotation tasks while maintaining code quality and developer experience.

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/migrations/0031_auto_20220127_0032.py](backend/api/migrations/0031_auto_20220127_0032.py)
- [backend/api/urls.py](backend/api/urls.py)
- [backend/auto_labeling/pipeline/labels.py](backend/auto_labeling/pipeline/labels.py)
- [backend/cli.py](backend/cli.py)
- [backend/examples/tests/test_example.py](backend/examples/tests/test_example.py)
- [backend/examples/views/example.py](backend/examples/views/example.py)
- [backend/labels/__init__.py](backend/labels/__init__.py)
- [backend/labels/admin.py](backend/labels/admin.py)
- [backend/labels/apps.py](backend/labels/apps.py)
- [backend/labels/managers.py](backend/labels/managers.py)
- [backend/labels/migrations/0002_rename_annotationrelations_relation.py](backend/labels/migrations/0002_rename_annotationrelations_relation.py)
- [backend/labels/migrations/0006_rename_relation_relationold.py](backend/labels/migrations/0006_rename_relation_relationold.py)
- [backend/labels/migrations/0010_rename_relationnew_relation.py](backend/labels/migrations/0010_rename_relationnew_relation.py)
- [backend/labels/migrations/0015_create_boundingbox_table.py](backend/labels/migrations/0015_create_boundingbox_table.py)
- [backend/labels/migrations/0016_segmentation.py](backend/labels/migrations/0016_segmentation.py)
- [backend/labels/migrations/__init__.py](backend/labels/migrations/__init__.py)
- [backend/labels/models.py](backend/labels/models.py)
- [backend/labels/permissions.py](backend/labels/permissions.py)
- [backend/labels/serializers.py](backend/labels/serializers.py)
- [backend/labels/tests/test_bbox.py](backend/labels/tests/test_bbox.py)
- [backend/labels/tests/test_category.py](backend/labels/tests/test_category.py)
- [backend/labels/tests/test_span.py](backend/labels/tests/test_span.py)
- [backend/labels/tests/test_text_label.py](backend/labels/tests/test_text_label.py)
- [backend/labels/urls.py](backend/labels/urls.py)
- [backend/labels/views.py](backend/labels/views.py)
- [backend/metrics/urls.py](backend/metrics/urls.py)
- [backend/metrics/views.py](backend/metrics/views.py)
- [backend/poetry.lock](backend/poetry.lock)
- [backend/pyproject.toml](backend/pyproject.toml)

</details>



This document provides a detailed overview of Doccano's backend architecture, which is built using Django and Django REST Framework. The backend handles data storage, API endpoints, business logic, and asynchronous task processing for the annotation platform. For information about the frontend architecture, see [Frontend Architecture](#3.1).

## Core Components and Architecture Overview

Doccano's backend follows a layered architecture pattern with clear separation of concerns between components.

```mermaid
graph TB
    Client["Client Browser"] --> API["Django REST Framework API"]
    API --> Models["Django Models"]
    Models --> Database[("Database (SQLite/PostgreSQL)")]
    API --> AsyncTasks["Celery Tasks"]
    AsyncTasks --> Queue[("Task Queue")]
    AsyncTasks --> ImportExport["Data Import/Export"]
    AsyncTasks --> AutoLabeling["Auto Labeling"]
```

The main components are:

| Component | Description | Key Files |
|-----------|-------------|-----------|
| Django REST Framework API | Handles HTTP requests/responses and provides RESTful API endpoints | `backend/labels/views.py`, `backend/examples/views/*.py` |
| Django Models | Defines data structure for projects, examples, and annotations | `backend/labels/models.py`, `backend/examples/models.py` |
| Database | Stores application data (SQLite by default, configurable to PostgreSQL) | `backend/db.sqlite3` |
| Celery Tasks | Processes asynchronous operations (data import/export, auto-labeling) | `backend/config/celery.py` |

Sources: `backend/pyproject.toml`, `backend/cli.py`

## Data Model Architecture

The core of Doccano is its data models, implemented as Django models representing projects, examples (data to be annotated), and various label types.

```mermaid
graph TD
    Project["Project"] --> Example["Example"]
    Example --> Label["Label (Abstract Base)"]
    Label --> Category["Category (Classification)"]
    Label --> Span["Span (Sequence Labeling)"]
    Label --> TextLabel["TextLabel (Seq2Seq)"]
    Label --> Relation["Relation (Relations)"]
    Label --> BoundingBox["BoundingBox (Object Detection)"]
    Label --> Segmentation["Segmentation (Image Segmentation)"]
    Span --> Relation
```

### Label Models

All label types inherit from an abstract `Label` base class which provides common fields and functionality:

```python
class Label(models.Model):
    objects = LabelManager()
    uuid = models.UUIDField(default=uuid.uuid4, unique=True)
    prob = models.FloatField(default=0.0)
    manual = models.BooleanField(default=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
```

The specific label types each have their own fields and relationships:

| Label Type | Purpose | Key Fields | Model Definition |
|------------|---------|------------|------------------|
| Category | Document classification | example, label | `labels/models.py:34-40` |
| Span | Sequence labeling (NER) | example, label, start_offset, end_offset | `labels/models.py:43-93` |
| TextLabel | Seq2seq labeling | example, text | `labels/models.py:96-105` |
| Relation | Relation extraction | from_id, to_id, type, example | `labels/models.py:108-131` |
| BoundingBox | Object detection | x, y, width, height, label, example | `labels/models.py:133-148` |
| Segmentation | Image segmentation | points, label, example | `labels/models.py:151-155` |

Sources: `backend/labels/models.py`

### Model Managers

Each label type has a corresponding manager class that handles database queries and business logic:

```python
class LabelManager(Manager):
    def calc_label_distribution(self, examples, members, labels):
        # Calculate label distribution statistics
        
    def get_labels(self, label, project):
        # Get labels for a project
        
    def can_annotate(self, label, project) -> bool:
        # Check if a label can be annotated
        
    def filter_annotatable_labels(self, labels, project):
        # Filter labels that can be annotated
```

Specific managers include `CategoryManager`, `SpanManager`, `TextLabelManager`, `RelationManager`, `BoundingBoxManager`, and `SegmentationManager`.

Sources: `backend/labels/managers.py`

## API Structure

The API layer is built using Django REST Framework (DRF) and follows RESTful principles with a consistent structure for all endpoints.

```mermaid
graph TD
    Client["Client"] --> URLRouting["URL Routing (urls.py)"]
    URLRouting --> APIViews["API Views (views.py)"]
    APIViews --> Serializers["Serializers (serializers.py)"]
    APIViews --> Models["Models (models.py)"]
    APIViews --> Permissions["Permission Classes"]
    Serializers <--> Models
```

### Base API Views

The backend uses abstract base classes to handle common functionality for different label types:

```python
class BaseListAPI(generics.ListCreateAPIView):
    # Base class for list/create endpoints
    def get_queryset(self):
        # Filters labels by example and user
    
    def create(self, request, *args, **kwargs):
        # Creates a new label
    
    def perform_create(self, serializer):
        # Sets example and user
    
    def delete(self, request, *args, **kwargs):
        # Deletes all labels for an example
```

```python
class BaseDetailAPI(generics.RetrieveUpdateDestroyAPIView):
    # Base class for detail endpoints
    def get_permissions(self):
        # Sets permissions based on project configuration
```

Sources: `backend/labels/views.py:32-78`

### Label API Endpoints

Specific API views inherit from the base classes. Here are the key API endpoints for label management:

| Endpoint | View | Purpose | URL Pattern |
|----------|------|---------|-------------|
| Category List | `CategoryListAPI` | List/create categories | `/examples/{id}/categories/` |
| Category Detail | `CategoryDetailAPI` | Get/update/delete category | `/examples/{id}/categories/{id}/` |
| Span List | `SpanListAPI` | List/create spans | `/examples/{id}/spans/` |
| Span Detail | `SpanDetailAPI` | Get/update/delete span | `/examples/{id}/spans/{id}/` |
| Text Label List | `TextLabelListAPI` | List/create text labels | `/examples/{id}/texts/` |
| Text Label Detail | `TextLabelDetailAPI` | Get/update/delete text label | `/examples/{id}/texts/{id}/` |
| Relation List | `RelationList` | List/create relations | `/examples/{id}/relations/` |
| Relation Detail | `RelationDetail` | Get/update/delete relation | `/examples/{id}/relations/{id}/` |
| BoundingBox List | `BoundingBoxListAPI` | List/create bboxes | `/examples/{id}/bboxes/` |
| BoundingBox Detail | `BoundingBoxDetailAPI` | Get/update/delete bbox | `/examples/{id}/bboxes/{id}/` |
| Segmentation List | `SegmentationListAPI` | List/create segments | `/examples/{id}/segments/` |
| Segmentation Detail | `SegmentationDetailAPI` | Get/update/delete segment | `/examples/{id}/segments/{id}/` |

Sources: `backend/labels/urls.py`, `backend/labels/views.py`

### Example API Endpoints

The example management endpoints:

```python
class ExampleList(generics.ListCreateAPIView):
    # Lists and creates examples
    def get_queryset(self):
        # Filters examples by project and user assignments
    
    def perform_create(self, serializer):
        # Sets the project
    
    def delete(self, request, *args, **kwargs):
        # Deletes selected examples
```

```python
class ExampleDetail(generics.RetrieveUpdateDestroyAPIView):
    # Retrieves, updates, and deletes a single example
```

Sources: `backend/examples/views/example.py:14-54`

### Serializers

Serializers handle converting between Python objects and JSON:

```python
class CategorySerializer(serializers.ModelSerializer):
    label = serializers.PrimaryKeyRelatedField(queryset=CategoryType.objects.all())
    example = serializers.PrimaryKeyRelatedField(queryset=Example.objects.all())

    class Meta:
        model = Category
        fields = (
            "id", "prob", "user", "example", "created_at", 
            "updated_at", "label"
        )
        read_only_fields = ("user",)
```

Each label type has its own serializer class implementing the appropriate fields.

Sources: `backend/labels/serializers.py`

## Authentication and Authorization

Doccano implements a comprehensive permission system to control access to resources based on user roles and project membership.

```mermaid
graph TD
    Request["API Request"] --> IsAuthenticated["IsAuthenticated"]
    IsAuthenticated --> ProjectPermissions["Project Permissions"]
    ProjectPermissions --> IsProjectAdmin["IsProjectAdmin"]
    ProjectPermissions --> IsProjectStaffAndReadOnly["IsProjectStaffAndReadOnly"]
    ProjectPermissions --> IsProjectMember["IsProjectMember"]
    IsProjectMember --> CanEditLabel["CanEditLabel"]
```

### Permission Classes

| Permission | Purpose | File Location |
|------------|---------|---------------|
| `IsAuthenticated` | Ensures the user is authenticated | Django REST Framework built-in |
| `IsProjectAdmin` | Limits access to project administrators | `projects/permissions.py` |
| `IsProjectStaffAndReadOnly` | Allows read-only access to project staff | `projects/permissions.py` |
| `IsProjectMember` | Ensures the user is a member of the project | `projects/permissions.py` |
| `CanEditLabel` | Ensures the user has permission to edit a label | `labels/permissions.py` |

For example, the `ExampleList` view uses the permission:
```python
permission_classes = [IsAuthenticated & (IsProjectAdmin | IsProjectStaffAndReadOnly)]
```

Sources: `backend/labels/permissions.py`, `backend/examples/views/example.py:16`

## Asynchronous Task Processing

Doccano uses Celery for handling asynchronous tasks like data import/export and auto-labeling.

```mermaid
graph LR
    WebServer["Django Web Server"] --> CeleryApp["Celery App (config.celery)"]
    CeleryApp --> CeleryWorker["Celery Worker"]
    CeleryWorker --> ImportTask["Import Dataset Task"]
    CeleryWorker --> ExportTask["Export Dataset Task"]
    CeleryWorker --> AutoLabelTask["Auto Labeling Task"]
    CeleryApp --> Flower["Flower Monitoring"]
```

The Celery tasks are run through the command-line interface:

```python
def command_run_task_queue(args):
    print("Starting task queue.")
    argv = [
        "--app=config",
        "--workdir={}".format(base),
        "worker",
        "--loglevel=info",
        "--concurrency={}".format(args.concurrency),
    ]
    if is_windows():
        argv.append("--pool=solo")
    app.worker_main(argv=argv)
```

Sources: `backend/cli.py:99-110`, `backend/config/celery.py`

## Auto Labeling System

The auto-labeling pipeline allows integration with external APIs for automatic annotation:

```mermaid
graph TD
    AutoLabelTask["Auto Label Task"] --> LabelCollection["LabelCollection"]
    LabelCollection --> Categories["Categories"]
    LabelCollection --> Spans["Spans"]
    LabelCollection --> Texts["Texts"]
    Categories --> Transform["transform() method"]
    Spans --> Transform
    Texts --> Transform
    Transform --> Save["save() method"]
    Save --> CategoryModel["Category Model"]
    Save --> SpanModel["Span Model"]
    Save --> TextLabelModel["TextLabel Model"]
```

The auto-labeling pipeline is implemented in the `auto_labeling/pipeline/labels.py` file and provides:

```python
class LabelCollection(abc.ABC):
    label_type: Type[LabelType]
    model: Type[Label]

    def transform(self, project: Project, example: Example, user: User) -> List[Label]:
        # Transform auto-labeled data into model instances
        
    def save(self, project: Project, example: Example, user: User):
        # Save transformed labels to database
```

Sources: `backend/auto_labeling/pipeline/labels.py`

## Command-Line Interface

Doccano provides a CLI for various operations, implemented in `backend/cli.py`. Key commands include:

| Command | Purpose | Implementation |
|---------|---------|----------------|
| `init` | Initialize database | `command_db_init()` |
| `migrate` | Update database schema | `command_migrate()` |
| `createuser` | Create admin user | `command_user_create()` |
| `webserver` | Run web server | `command_run_webserver()` |
| `task` | Run Celery task queue | `command_run_task_queue()` |
| `flower` | Run Flower monitoring | `command_run_flower()` |

```python
def main():
    # Parse command line arguments
    # Set up environment
    # Dispatch to appropriate handler
```

Sources: `backend/cli.py:24-184`

## Metrics and Analytics

Doccano provides metrics and analytics endpoints for tracking annotation progress and distribution:

```python
class ProgressAPI(APIView):
    # Returns annotation progress statistics
    
class MemberProgressAPI(APIView):
    # Returns progress by member
    
class LabelDistribution(abc.ABC, APIView):
    # Returns label distribution statistics
```

Specific metrics views include `CategoryTypeDistribution`, `SpanTypeDistribution`, and `RelationTypeDistribution`.

Sources: `backend/metrics/views.py`, `backend/metrics/urls.py`

## Summary

The Doccano backend is a well-structured Django application following standard patterns for web APIs. It provides:

1. A clear model structure for different annotation types
2. RESTful API endpoints for CRUD operations
3. A comprehensive permissions system
4. Asynchronous task processing for resource-intensive operations
5. Metrics and analytics for tracking progress

This architecture enables the flexibility to handle diverse annotation tasks while maintaining a consistent interface for the frontend.

Sources: All files referenced in this document

---

# Page: Authentication System

# Authentication System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/components/layout/TheSideBar.vue](frontend/components/layout/TheSideBar.vue)
- [frontend/layouts/project.vue](frontend/layouts/project.vue)
- [frontend/layouts/workspace.vue](frontend/layouts/workspace.vue)
- [frontend/middleware/check-admin.js](frontend/middleware/check-admin.js)
- [frontend/repositories/member/apiMemberRepository.ts](frontend/repositories/member/apiMemberRepository.ts)
- [frontend/services/api.service.js](frontend/services/api.service.js)
- [frontend/store/auth.js](frontend/store/auth.js)
- [frontend/store/projects.js](frontend/store/projects.js)

</details>



This document describes the authentication and authorization system in Doccano. The authentication system handles user identification, session management, and permissions across the application. For information about project-specific permission management, see [Team Collaboration](#4.3).

## 1. Authentication Overview

Doccano's authentication system provides user identification, session management, and supports multiple authentication methods. The system integrates with the Django authentication framework on the backend and uses Vuex for state management on the frontend.

```mermaid
flowchart TD
    User["User"] --> |"1. Login Request"| LoginInterface["Login Interface"]
    LoginInterface --> |"2. Authentication"| AuthBackend["Authentication Backend"]
    AuthBackend --> |"3. Validate Credentials"| Database[("Database")]
    AuthBackend --> |"4. Social Auth"| OAuthProviders["OAuth Providers"]
    OAuthProviders --> |"5. Verify"| ExternalProviders["External Providers\n(GitHub, Google, etc.)"]
    AuthBackend --> |"6. Success/Failure"| LoginInterface
    LoginInterface --> |"7. Store Auth State"| VuexStore["Vuex Auth Store"]
    VuexStore --> |"8. Protect Routes"| ProtectedRoutes["Protected Routes"]
```

Sources:
- [frontend/store/auth.js:41-70]()
- [frontend/services/api.service.js:1-4]()

## 2. Authentication Methods

Doccano supports two main authentication methods:

1. **Username/Password Authentication**: Traditional login with username and password credentials
2. **Social Authentication**: Login via OAuth providers like GitHub and Google

### 2.1 Username/Password Authentication

The standard authentication flow involves:
1. User submits credentials
2. Backend validates credentials
3. On success, user session is established

Sources:
- [frontend/store/auth.js:42-48]()

### 2.2 Social Authentication

Doccano supports OAuth-based authentication with external providers:

```mermaid
sequenceDiagram
    participant User
    participant Doccano
    participant OAuthProvider as "OAuth Provider"
    
    User->>Doccano: Clicks "Login with Provider"
    Doccano->>OAuthProvider: Redirect to provider login
    OAuthProvider->>User: Authentication prompt
    User->>OAuthProvider: Provides credentials
    OAuthProvider->>Doccano: Callback with auth code
    Doccano->>OAuthProvider: Exchange code for token
    OAuthProvider->>Doccano: Access token
    Doccano->>Doccano: Create/update user account
    Doccano->>User: Authenticated session
```

The frontend fetches available social login options through the `fetchSocialLink` action:

Sources:
- [frontend/store/auth.js:50-52]()

## 3. Authentication State Management

Doccano uses Vuex to manage authentication state on the frontend. The auth store maintains information about the authenticated user.

### 3.1 Auth Store Structure

| State Property | Description |
|----------------|-------------|
| `username` | Currently logged-in username |
| `id` | User ID of authenticated user |
| `isAuthenticated` | Boolean flag indicating if user is authenticated |
| `isStaff` | Boolean flag indicating if user has admin privileges |

Sources:
- [frontend/store/auth.js:1-6]()

### 3.2 Authentication Actions

The auth store provides these key actions:

1. **authenticateUser**: Handles login with username/password
2. **fetchSocialLink**: Retrieves available social login providers
3. **initAuth**: Initializes auth state on application startup
4. **logout**: Handles user logout and clearing auth state

Sources:
- [frontend/store/auth.js:41-71]()

## 4. Authorization Model

Doccano implements a multi-level authorization model with system-wide and project-specific permissions.

```mermaid
flowchart TD
    User["User Account"] --> SystemRole["System Role"]
    SystemRole --> |"is_staff=true"| Admin["Admin User"]
    SystemRole --> |"is_staff=false"| RegularUser["Regular User"]
    
    User --> ProjectMembership["Project Membership"]
    ProjectMembership --> ProjectAdmin["Project Admin"]
    ProjectMembership --> ProjectAnnotator["Project Annotator"]
    
    Admin --> |"Can access"| AdminFeatures["Admin Features\n- User Management\n- System Settings"]
    ProjectAdmin --> |"Can access"| ProjectAdminFeatures["Project Admin Features\n- Project Settings\n- Member Management\n- Label Management"]
    ProjectAnnotator --> |"Can access"| AnnotationFeatures["Annotation Features\n- Annotation Interface\n- Dataset View"]
```

Sources:
- [frontend/store/auth.js:21-23]()
- [frontend/components/layout/TheSideBar.vue:84-124]()
- [frontend/repositories/member/apiMemberRepository.ts:47-51]()

### 4.1 System Roles

Doccano has two system-level roles:

1. **Admin Users** (`isStaff = true`): Have access to all system features and projects
2. **Regular Users** (`isStaff = false`): Have access only to projects they are members of

Sources:
- [frontend/store/auth.js:36-38]()

### 4.2 Project Roles

Within projects, users can have different roles:

1. **Project Admin**: Full control over project settings, members, and labels
2. **Annotator**: Can view and annotate documents in the project

The user's project role is determined by the `fetchMyRole` method:

Sources:
- [frontend/layouts/project.vue:47-50]()
- [frontend/repositories/member/apiMemberRepository.ts:47-51]()

## 5. Route Protection

Doccano protects routes based on authentication status and user permissions.

### 5.1 Authentication Middleware

The application uses middleware to validate authentication before allowing access to protected routes:

```mermaid
flowchart LR
    Request["Route Request"] --> CheckAuth["check-auth Middleware"]
    CheckAuth --> |"Not Authenticated"| LoginRedirect["Redirect to Login"]
    CheckAuth --> |"Authenticated"| Auth["auth Middleware"]
    Auth --> |"Permission Check"| PermissionMiddleware["Permission Middleware"]
    PermissionMiddleware --> |"Has Permission"| ProtectedRoute["Protected Route"]
    PermissionMiddleware --> |"No Permission"| AccessDenied["Access Denied"]
```

Sources:
- [frontend/layouts/workspace.vue:29]()
- [frontend/middleware/check-admin.js:1-18]()

### 5.2 Admin Route Protection

The `check-admin` middleware specifically protects routes that require project admin privileges:

```javascript
// Simplified representation of check-admin middleware
if (member.isProjectAdmin || path === projectRoot || path.startsWith(projectRoot + '/dataset')) {
  return // Access granted
}
return redirect(projectRoot) // Access denied
```

Sources:
- [frontend/middleware/check-admin.js:13-17]()

## 6. UI Access Control

The UI conditionally renders elements based on the user's permissions:

```mermaid
flowchart TD
    TheSideBar["TheSideBar Component"] --> CheckRoles["Check User Roles"]
    CheckRoles --> |"isProjectAdmin=true"| AdminUI["Show Admin UI Elements"]
    CheckRoles --> |"isProjectAdmin=false"| RestrictedUI["Show Limited UI Elements"]
    
    AdminUI --> ProjectSettings["Project Settings"]
    AdminUI --> MemberManagement["Member Management"]
    AdminUI --> Statistics["Statistics"]
    
    RestrictedUI --> Annotation["Annotation Interface"]
    RestrictedUI --> Dataset["Dataset View"]
```

The sidebar menu items are filtered based on the user's role:

Sources:
- [frontend/components/layout/TheSideBar.vue:66-127]()
- [frontend/layouts/project.vue:47-50]()

## 7. API Authentication

All API requests to the backend include CSRF protection to prevent cross-site request forgery attacks:

```javascript
// API Service Configuration
axios.defaults.xsrfCookieName = 'csrftoken'
axios.defaults.xsrfHeaderName = 'X-CSRFToken'
```

Sources:
- [frontend/services/api.service.js:1-4]()

## 8. Logout Process

The logout process involves:
1. Calling the logout API endpoint
2. Clearing authentication state in the Vuex store
3. Redirecting to the login page

Sources:
- [frontend/store/auth.js:65-70]()

## Conclusion

Doccano's authentication system provides a secure and flexible way to manage user identity and permissions. It supports both traditional and social authentication methods while implementing role-based access control at both system and project levels.

---

# Page: Project Management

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

# Page: Project Types and Settings

# Project Types and Settings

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



This page provides a comprehensive overview of the project types available in Doccano and the configuration settings that can be applied to each type. For information about creating and managing labels within projects, see [Label Management](#4.2).

## Introduction

Doccano supports various annotation tasks through different project types. Each project type is designed for a specific annotation scenario and has its own set of applicable settings. Understanding the available project types and their settings is crucial for setting up your annotation project correctly.

Sources: [frontend/domain/models/project/project.ts:3-23]()

## Project Types Overview

Doccano supports 9 different project types that can be categorized into text, image, and audio annotation tasks.

### Project Types Hierarchy

```mermaid
graph TD
    subgraph "Project Types"
        subgraph "Text Annotation"
            T1["DocumentClassification"] --> T4["IntentDetectionAndSlotFilling"]
            T2["SequenceLabeling"] --> T4
            T3["Seq2seq"]
        end
        
        subgraph "Image Annotation"
            I1["ImageClassification"]
            I2["ImageCaptioning"]
            I3["BoundingBox"]
            I4["Segmentation"]
        end
        
        subgraph "Audio Annotation"
            A1["Speech2text"]
        end
    end
```

Sources: [frontend/domain/models/project/project.ts:3-23](), [frontend/domain/models/project/project.ts:157-165]()

### Text Annotation Projects

| Project Type | Description | Use Case |
|--------------|-------------|----------|
| DocumentClassification | Assign categories/labels to entire documents | Sentiment analysis, topic classification |
| SequenceLabeling | Label specific portions of text | Named entity recognition, part-of-speech tagging |
| Seq2seq | Generate output text for input text | Translation, summarization, paraphrasing |
| IntentDetectionAndSlotFilling | Combined task - classify intent and label entities | Chatbot training, query understanding |

Sources: [frontend/domain/models/project/project.ts:3-6](), [frontend/pages/projects/_id/text-classification/index.vue](), [frontend/pages/projects/_id/sequence-labeling/index.vue](), [frontend/pages/projects/_id/sequence-to-sequence/index.vue](), [frontend/pages/projects/_id/intent-detection-and-slot-filling/index.vue]()

### Image Annotation Projects

| Project Type | Description | Use Case |
|--------------|-------------|----------|
| ImageClassification | Assign categories/labels to entire images | Object recognition, scene classification |
| ImageCaptioning | Generate text descriptions for images | Image description, accessibility features |
| BoundingBox | Draw rectangular boxes around objects | Object detection, facial recognition |
| Segmentation | Create pixel-level masks for objects | Instance segmentation, semantic segmentation |

Sources: [frontend/domain/models/project/project.ts:8-10](), [frontend/pages/projects/_id/image-classification/index.vue](), [frontend/pages/projects/_id/image-captioning/index.vue](), [frontend/pages/projects/_id/object-detection/index.vue](), [frontend/pages/projects/_id/segmentation/index.vue]()

### Audio Annotation Projects

| Project Type | Description | Use Case |
|--------------|-------------|----------|
| Speech2text | Transcribe audio to text | Voice recognition, transcription services |

Sources: [frontend/domain/models/project/project.ts:11](), [frontend/pages/projects/_id/speech-to-text/index.vue]()

## Project Settings

Doccano projects have several configurable settings that control their behavior. Some settings are applicable to all project types, while others are specific to certain types.

### Common Settings

These settings are available for all project types:

| Setting | Description | Default |
|---------|-------------|---------|
| name | Project name (1-100 characters) | Required |
| description | Project description | Required |
| guideline | Annotation guidelines for annotators | Empty |
| enableRandomOrder | Show examples in random order | False |
| enableSharingMode | Allow collaborative annotation | False |
| tags | Project tags for organization | [] |
| allowMemberToCreateLabelType | Allow project members to create new label types | False |

Sources: [frontend/domain/models/project/project.ts:54-93](), [frontend/services/application/project/projectApplicationService.ts:6-19]()

### Label Configuration Settings

These settings control how labeling works in different project types:

| Setting | Description | Applicable Project Types |
|---------|-------------|--------------------------|
| exclusiveCategories | Categories are mutually exclusive (single-label classification) | DocumentClassification, IntentDetectionAndSlotFilling, ImageClassification, BoundingBox, Segmentation |
| allowOverlappingSpans | Allow spans to overlap in sequence labeling | SequenceLabeling, IntentDetectionAndSlotFilling |
| enableGraphemeMode | Use character-based labeling (instead of word-based) | SequenceLabeling, IntentDetectionAndSlotFilling |
| useRelation | Allow defining relations between entities | SequenceLabeling |

Sources: [frontend/domain/models/project/project.ts:36-48](), [frontend/domain/models/project/project.ts:127-141]()

## Project Type and Settings Relationship

The following diagram shows which settings are applicable to which project types:

```mermaid
graph TD
    subgraph "Project Settings"
        S1["name/description/guideline"]
        S2["enableRandomOrder"]
        S3["enableSharingMode"]
        S4["tags"]
        S5["allowMemberToCreateLabelType"]
        S6["exclusiveCategories"]
        S7["allowOverlappingSpans"]
        S8["enableGraphemeMode"]
        S9["useRelation"]
    end
    
    subgraph "Project Types"
        PT1["DocumentClassification"]
        PT2["SequenceLabeling"]
        PT3["Seq2seq"]
        PT4["IntentDetectionAndSlotFilling"]
        PT5["ImageClassification"]
        PT6["ImageCaptioning"]
        PT7["BoundingBox"]
        PT8["Segmentation"]
        PT9["Speech2text"]
    end
    
    S1 --> PT1
    S1 --> PT2
    S1 --> PT3
    S1 --> PT4
    S1 --> PT5
    S1 --> PT6
    S1 --> PT7
    S1 --> PT8
    S1 --> PT9
    
    S2 --> PT1
    S2 --> PT2
    S2 --> PT3
    S2 --> PT4
    S2 --> PT5
    S2 --> PT6
    S2 --> PT7
    S2 --> PT8
    S2 --> PT9
    
    S3 --> PT1
    S3 --> PT2
    S3 --> PT3
    S3 --> PT4
    S3 --> PT5
    S3 --> PT6
    S3 --> PT7
    S3 --> PT8
    S3 --> PT9
    
    S4 --> PT1
    S4 --> PT2
    S4 --> PT3
    S4 --> PT4
    S4 --> PT5
    S4 --> PT6
    S4 --> PT7
    S4 --> PT8
    S4 --> PT9
    
    S5 --> PT1
    S5 --> PT2
    S5 --> PT3
    S5 --> PT4
    S5 --> PT5
    S5 --> PT6
    S5 --> PT7
    S5 --> PT8
    S5 --> PT9
    
    S6 --> PT1
    S6 --> PT4
    S6 --> PT5
    S6 --> PT7
    S6 --> PT8
    
    S7 --> PT2
    S7 --> PT4
    
    S8 --> PT2
    S8 --> PT4
    
    S9 --> PT2
```

Sources: [frontend/domain/models/project/project.ts:36-48](), [frontend/domain/models/project/project.ts:127-141]()

## Label Types by Project Type

Different project types support different types of labels:

```mermaid
graph LR
    subgraph "Label Type Definitions"
        L1["CategoryType"]
        L2["SpanType"]
        L3["RelationType"]
    end
    
    subgraph "Project Types"
        PT1["DocumentClassification"]
        PT2["SequenceLabeling"]
        PT3["Seq2seq"]
        PT4["IntentDetectionAndSlotFilling"]
        PT5["ImageClassification"]
        PT6["ImageCaptioning"]
        PT7["BoundingBox"]
        PT8["Segmentation"]
        PT9["Speech2text"]
    end
    
    L1 --> PT1
    L1 --> PT4
    L1 --> PT5
    L1 --> PT7
    L1 --> PT8
    
    L2 --> PT2
    L2 --> PT4
    
    L3 --> PT2
```

Sources: [frontend/domain/models/project/project.ts:36-52]()

## Project Creation and Configuration

The following sequence diagram illustrates the process of creating and configuring a project in Doccano:

```mermaid
sequenceDiagram
    participant User
    participant ProjectApplicationService
    participant Project
    participant APIProjectRepository
    participant Backend
    
    User->>ProjectApplicationService: create(projectFields)
    ProjectApplicationService->>Project: create(id, name, description, ...)
    Project-->>Project: validate fields
    Project-->>ProjectApplicationService: project object
    ProjectApplicationService->>APIProjectRepository: create(project)
    APIProjectRepository->>Backend: POST /projects
    Backend-->>APIProjectRepository: project data
    APIProjectRepository-->>ProjectApplicationService: project model
    ProjectApplicationService-->>User: project created
```

Sources: [frontend/services/application/project/projectApplicationService.ts:45-79](), [frontend/repositories/project/apiProjectRepository.ts:97-102]()

## Project Type-Specific Interfaces

Each project type has its own annotation interface component that is loaded based on the project type:

```mermaid
graph TD
    subgraph "Project Types"
        PT1["DocumentClassification"]
        PT2["SequenceLabeling"]
        PT3["Seq2seq"]
        PT4["IntentDetectionAndSlotFilling"]
        PT5["ImageClassification"]
        PT6["ImageCaptioning"]
        PT7["BoundingBox"]
        PT8["Segmentation"]
        PT9["Speech2text"]
    end
    
    subgraph "Annotation Components"
        AC1["LabelGroup/LabelSelect"]
        AC2["EntityEditor"]
        AC3["Seq2seqBox"]
        AC4["EntityEditor + LabelGroup"]
        AC5["LabelGroup/LabelSelect"]
        AC6["Seq2seqBox"]
        AC7["VBoundingBox"]
        AC8["VSegmentation"]
        AC9["AudioViewer + Seq2seqBox"]
    end
    
    PT1 --> AC1
    PT2 --> AC2
    PT3 --> AC3
    PT4 --> AC4
    PT5 --> AC5
    PT6 --> AC6
    PT7 --> AC7
    PT8 --> AC8
    PT9 --> AC9
```

Sources: [frontend/pages/projects/_id/text-classification/index.vue:24-31](), [frontend/pages/projects/_id/sequence-labeling/index.vue:19-37](), [frontend/pages/projects/_id/sequence-to-sequence/index.vue:20-26](), [frontend/pages/projects/_id/intent-detection-and-slot-filling/index.vue:19-40](), [frontend/pages/projects/_id/image-classification/index.vue:28-43](), [frontend/pages/projects/_id/image-captioning/index.vue:22-27](), [frontend/pages/projects/_id/object-detection/index.vue:42-54](), [frontend/pages/projects/_id/segmentation/index.vue:42-54](), [frontend/pages/projects/_id/speech-to-text/index.vue:20-27]()

## Project Code Structure 

The project model is defined in `Project` class with validation rules and type-specific methods:

```mermaid
classDiagram
    class Project {
        +id: number
        +name: string
        +description: string
        +guideline: string
        +projectType: ProjectType
        +enableRandomOrder: boolean
        +enableSharingMode: boolean
        +exclusiveCategories: boolean
        +allowOverlappingSpans: boolean
        +enableGraphemeMode: boolean
        +useRelation: boolean
        +tags: TagItem[]
        +allowMemberToCreateLabelType: boolean
        +users: number[]
        +create()
        +canDefineLabel(): boolean
        +canDefineCategory(): boolean
        +canDefineSpan(): boolean
        +canDefineRelation(): boolean
        +isImageProject(): boolean
        +isAudioProject(): boolean
        +isTextProject: boolean
    }
    
    class ProjectType {
        <<enum>>
        DocumentClassification
        SequenceLabeling
        Seq2seq
        IntentDetectionAndSlotFilling
        ImageClassification
        ImageCaptioning
        BoundingBox
        Segmentation
        Speech2text
    }
    
    Project --> ProjectType
```

Sources: [frontend/domain/models/project/project.ts:54-166]()

## Best Practices for Project Configuration

When configuring a new project in Doccano, consider the following best practices:

1. **Choose the appropriate project type**: Select the project type that best matches your annotation task requirements.

2. **Configure exclusiveCategories appropriately**:
   - For classification tasks, set `exclusiveCategories = true` if each item should have only one label
   - Set to `false` if multiple labels can be assigned to the same item (multi-label classification)

3. **Span settings for text annotation**:
   - For sequence labeling tasks, set `allowOverlappingSpans = true` if entities can overlap
   - Set `enableGraphemeMode = true` for character-level annotation (useful for languages without clear word boundaries)

4. **Relations for complex text annotation**:
   - Enable `useRelation = true` for tasks requiring relationships between entities
   - Only available for SequenceLabeling projects

5. **Collaborative settings**:
   - Enable `enableSharingMode` for collaborative annotation projects
   - Control whether members can create label types with `allowMemberToCreateLabelType`

Sources: [frontend/domain/models/project/project.ts:36-52](), [frontend/domain/models/project/project.ts:127-141](), [frontend/services/application/project/projectApplicationService.ts:45-79]()

## Related Pages

For more information about other aspects of project management, see:
- [Label Management](#4.2) - How to create and manage labels within projects
- [Team Collaboration](#4.3) - How to set up collaborative annotation projects

---

# Page: Label Management

# Label Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/auto_labeling/pipeline/labels.py](backend/auto_labeling/pipeline/labels.py)
- [backend/labels/__init__.py](backend/labels/__init__.py)
- [backend/labels/admin.py](backend/labels/admin.py)
- [backend/labels/apps.py](backend/labels/apps.py)
- [backend/labels/managers.py](backend/labels/managers.py)
- [backend/labels/migrations/0002_rename_annotationrelations_relation.py](backend/labels/migrations/0002_rename_annotationrelations_relation.py)
- [backend/labels/migrations/0006_rename_relation_relationold.py](backend/labels/migrations/0006_rename_relation_relationold.py)
- [backend/labels/migrations/0010_rename_relationnew_relation.py](backend/labels/migrations/0010_rename_relationnew_relation.py)
- [backend/labels/migrations/0015_create_boundingbox_table.py](backend/labels/migrations/0015_create_boundingbox_table.py)
- [backend/labels/migrations/0016_segmentation.py](backend/labels/migrations/0016_segmentation.py)
- [backend/labels/migrations/__init__.py](backend/labels/migrations/__init__.py)
- [backend/labels/models.py](backend/labels/models.py)
- [backend/labels/permissions.py](backend/labels/permissions.py)
- [backend/labels/serializers.py](backend/labels/serializers.py)
- [backend/labels/tests/test_bbox.py](backend/labels/tests/test_bbox.py)
- [backend/labels/urls.py](backend/labels/urls.py)
- [backend/labels/views.py](backend/labels/views.py)
- [backend/metrics/urls.py](backend/metrics/urls.py)
- [backend/metrics/views.py](backend/metrics/views.py)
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

</details>



This page documents the label management system in Doccano, which enables users to create, edit, import, export, and delete labels within annotation projects. Labels are the classification categories, span types, or relation types that annotators apply to examples during the annotation process.

For information about using these labels to annotate data, see [Annotation Interfaces](#6).

## Overview

Labels in Doccano represent the annotation schema for a project. Depending on the project type, different kinds of labels can be defined:

- **Category labels**: Used in text/image classification tasks
- **Span labels**: Used in sequence labeling tasks (like Named Entity Recognition)
- **Relation labels**: Used to define relationships between spans

The label management interface allows project administrators and authorized members to define the set of possible labels before starting the annotation process.

```mermaid
flowchart TD
    subgraph "Label Management"
        LabelCreation["Label Creation"]
        LabelEditing["Label Editing"]
        LabelImport["Label Import"]
        LabelExport["Label Export"]
        LabelDeletion["Label Deletion"]
    end
    
    Project --> LabelCreation
    LabelCreation --> Annotation
    LabelEditing --> Annotation
    LabelImport --> LabelCreation
    LabelExport --> ExportedLabels["Exported Label File"]
    
    subgraph "Project Lifecycle"
        Project["Project Creation"]
        DataImport["Data Import"]
        Annotation["Annotation Process"]
        Export["Export Annotated Data"]
    end
    
    Project --> DataImport
    DataImport --> Annotation
    Annotation --> Export
```

Sources: [frontend/pages/projects/_id/labels/index.vue](), [frontend/pages/projects/_id/index.vue:40-44]()

## Label Data Model

Labels in Doccano are implemented through several Django models in the backend. The label type models define the schema, while the label models represent actual annotations.

```mermaid
classDiagram
    class Label {
        <<abstract>>
        uuid: UUID
        prob: float
        manual: boolean
        user: User
        created_at: datetime
        updated_at: datetime
    }
    
    class Category {
        example: Example
        label: CategoryType
    }
    
    class Span {
        example: Example
        label: SpanType
        start_offset: int
        end_offset: int
    }
    
    class Relation {
        from_id: Span
        to_id: Span
        type: RelationType
        example: Example
    }
    
    class TextLabel {
        example: Example
        text: string
    }
    
    class BoundingBox {
        x: float
        y: float
        width: float
        height: float
        label: CategoryType
        example: Example
    }
    
    class Segmentation {
        points: JSON
        label: CategoryType
        example: Example
    }
    
    Label <|-- Category
    Label <|-- Span
    Label <|-- Relation
    Label <|-- TextLabel
    Label <|-- BoundingBox
    Label <|-- Segmentation
```

Sources: [backend/labels/models.py:20-155]()

Each label type has specific constraints and validation rules:

- Categories may be exclusive (single-class) or non-exclusive (multi-class)
- Spans may or may not allow overlapping, depending on project settings
- Relations connect two spans and require a relation type
- BoundingBoxes require non-negative x, y, width, and height values

Sources: [backend/labels/models.py:33-93](), [backend/labels/managers.py:48-93]()

## Label Management Interface

The label management interface is accessible from the project dashboard. It displays all currently defined labels and provides options to add, edit, import, export, and delete labels.

```mermaid
sequenceDiagram
    participant User
    participant LabelList as "Label List (index.vue)"
    participant Backend as "Backend API"
    participant FormCreate as "Label Creation Form"
    participant FormImport as "Label Import Form"
    
    User->>LabelList: Navigate to project labels
    LabelList->>Backend: Fetch labels (service.list)
    Backend-->>LabelList: Return labels
    
    alt Create new label
        User->>LabelList: Click "Add"
        LabelList->>FormCreate: Navigate to add form
        User->>FormCreate: Fill label details
        FormCreate->>Backend: Create label (service.create)
        Backend-->>FormCreate: Confirm creation
        FormCreate->>LabelList: Return to list
    else Edit label
        User->>LabelList: Select label & click "Edit"
        LabelList->>FormCreate: Navigate to edit form with label data
        User->>FormCreate: Modify label details
        FormCreate->>Backend: Update label (service.update)
        Backend-->>FormCreate: Confirm update
        FormCreate->>LabelList: Return to list
    else Import labels
        User->>LabelList: Click "Import"
        LabelList->>FormImport: Navigate to import form
        User->>FormImport: Upload label file
        FormImport->>Backend: Import labels (service.upload)
        Backend-->>FormImport: Confirm import
        FormImport->>LabelList: Return to list
    else Export labels
        User->>LabelList: Click "Export"
        LabelList->>Backend: Request export (service.export)
        Backend-->>User: Download label file
    else Delete labels
        User->>LabelList: Select labels & click "Delete"
        LabelList->>Backend: Delete labels (service.bulkDelete)
        Backend-->>LabelList: Confirm deletion
    end
```

Sources: [frontend/pages/projects/_id/labels/index.vue:1-192]()

The label management interface adapts based on the project type:
- For text classification projects, it shows category labels
- For sequence labeling projects, it shows span labels
- For projects with relation annotation, it shows both span and relation labels
- For intent detection and slot filling, it shows both category and span labels

Sources: [frontend/pages/projects/_id/labels/index.vue:3-12](), [frontend/pages/projects/_id/labels/index.vue:108-132]()

## Creating and Editing Labels

When creating or editing a label, users can specify:

1. Label text (the name that appears in the annotation interface)
2. Background color (for visual distinction in the UI)
3. Text color (for readability against the background)
4. Shortcut keys (optional keyboard shortcuts for faster annotation)

```mermaid
flowchart LR
    AddLabel["Add Label Button"] --> AddForm["Label Creation Form"]
    AddForm --> |"Save"| LabelCreated["Label Created"]
    AddForm --> |"Save and add another"| AddForm
    
    EditLabel["Edit Label Action"] --> EditForm["Label Edit Form"]
    EditForm --> |"Save"| LabelUpdated["Label Updated"]
```

Sources: [frontend/pages/projects/_id/labels/add.vue:1-99](), [frontend/pages/projects/_id/labels/_label_id/edit.vue:1-82]()

## Importing and Exporting Labels

Labels can be imported from and exported to files, which helps in:
- Reusing label sets across multiple projects
- Backing up label configurations
- Sharing label schemas with team members or other organizations

The import feature allows uploading a file containing label definitions, while the export feature downloads the current labels into a file.

Sources: [frontend/pages/projects/_id/labels/import.vue:1-68](), [frontend/pages/projects/_id/labels/index.vue:15-19]()

## Label Constraints and Validation

Labels are subject to validation rules to ensure data integrity:

| Label Type | Constraints |
|------------|-------------|
| Category | In single-class projects, only one category per example is allowed |
| Span | Spans must have valid start and end offsets; overlapping may be restricted |
| Relation | Relations must connect two valid spans within the same example |
| BoundingBox | All coordinates and dimensions must be non-negative |
| Segmentation | Points must form a valid polygon |

The backend enforces these constraints through model validation and database constraints:

```python
# Example constraints for Span model
class Meta:
    constraints = [
        models.CheckConstraint(check=models.Q(start_offset__gte=0), name="startOffset >= 0"),
        models.CheckConstraint(check=models.Q(end_offset__gte=0), name="endOffset >= 0"),
        models.CheckConstraint(check=models.Q(start_offset__lt=models.F("end_offset")), name="start < end"),
    ]
```

Sources: [backend/labels/models.py:88-93](), [backend/labels/models.py:142-148]()

## Permissions and Access Control

Access to label management features is controlled through project roles:

1. **Project Administrators**: Have full access to create, edit, and delete labels
2. **Project Members**: May have limited capabilities based on project settings

The project setting `allowMemberToCreateLabelType` determines whether regular project members can create labels:

```javascript
canOnlyAdd(): boolean {
  if (this.member.isProjectAdmin) {
    return false;
  }
  return this.project.allowMemberToCreateLabelType;
}
```

Sources: [frontend/pages/projects/_id/labels/index.vue:93-98]()

The middleware `isProjectAdmin` is used to restrict access to certain label management operations, such as editing or deleting labels:

```javascript
middleware: ['check-auth', 'auth', 'setCurrentProject', 'isProjectAdmin']
```

Sources: [frontend/pages/projects/_id/labels/_label_id/edit.vue:22](), [frontend/pages/projects/_id/labels/import.vue:16]()

## API Endpoints for Label Management

The backend provides REST API endpoints for managing labels:

| Endpoint | HTTP Method | Purpose |
|----------|-------------|---------|
| `/projects/{project_id}/labels` | GET | List all labels |
| `/projects/{project_id}/labels` | POST | Create a new label |
| `/projects/{project_id}/labels/{label_id}` | GET | Get a specific label |
| `/projects/{project_id}/labels/{label_id}` | PUT | Update a label |
| `/projects/{project_id}/labels/{label_id}` | DELETE | Delete a label |
| `/projects/{project_id}/labels/upload` | POST | Import labels |
| `/projects/{project_id}/labels/download` | GET | Export labels |

These endpoints are implemented in the backend through Django REST Framework views that handle the various label types differently.

Sources: [backend/labels/views.py:32-143](), [backend/labels/urls.py:18-51]()

## Integration with Other Systems

Label management is integrated with other Doccano systems:

1. **Annotation Interface**: Labels defined here appear in the annotation interface as options for annotators
2. **Data Export**: Labels are included when exporting annotated data
3. **Metrics & Analytics**: Label usage statistics are shown in the project metrics
4. **Auto-Labeling**: Labels can be mapped to outputs from external auto-labeling services

```mermaid
flowchart TD
    LabelManagement["Label Management"] --> AnnotationInterface["Annotation Interface"]
    LabelManagement --> DataExport["Data Export"]
    LabelManagement --> Metrics["Metrics & Analytics"]
    LabelManagement --> AutoLabeling["Auto-Labeling"]
    
    AnnotationInterface --> |"Uses labels for annotation"| Examples["Example Database"]
    Examples --> |"Contains labels"| DataExport
    Examples --> |"Counts labels"| Metrics
    AutoLabeling --> |"Maps to defined labels"| AnnotationInterface
```

Sources: [backend/metrics/views.py:40-66](), [backend/auto_labeling/pipeline/labels.py:13-61]()

## Best Practices

For effective label management in Doccano:

1. Plan your annotation schema before creating labels
2. Use distinctive colors for different labels to make annotation easier
3. Consider adding keyboard shortcuts for frequently used labels
4. For complex projects, prepare labels in a file and use the import feature
5. Export your label schema regularly as a backup
6. Use clear, consistent label names that are easy to understand for annotators

With a well-designed set of labels, the annotation process becomes more efficient and the resulting dataset more valuable for machine learning applications.

---

# Page: Team Collaboration

# Team Collaboration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/components/layout/TheSideBar.vue](frontend/components/layout/TheSideBar.vue)
- [frontend/layouts/project.vue](frontend/layouts/project.vue)
- [frontend/layouts/workspace.vue](frontend/layouts/workspace.vue)
- [frontend/middleware/check-admin.js](frontend/middleware/check-admin.js)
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
- [frontend/repositories/member/apiMemberRepository.ts](frontend/repositories/member/apiMemberRepository.ts)
- [frontend/store/projects.js](frontend/store/projects.js)

</details>



This document describes how multiple users can collaborate on annotation projects in Doccano. It explains the role-based access control system, member management, and collaboration features that enable teams to work together effectively on annotation tasks.

For information about creating projects, see [Project Types and Settings](#4.1), and for label management details, see [Label Management](#4.2).

## Role-Based Access Control

Doccano implements a role-based access control system with two primary roles that determine what actions users can perform within a project.

```mermaid
flowchart TD
    U["User"] --> R["Role Check"]
    R -->|"isProjectAdmin == true"| A["Admin Features"]
    R -->|"isProjectAdmin == false"| M["Member Features"]
    
    A --> MA["Members Management"]
    A --> LA["Full Label Management"]
    A --> G["Guidelines Editor"]
    A --> C["Comments Management"]
    A --> S["Project Settings"]
    A --> MT["Metrics & Analytics"]
    A --> DA["Dataset Management"]
    A --> AN["Annotation Interface"]
    
    M --> AN
    M --> DR["Dataset Read Access"]
    M -->|"allowMemberToCreateLabelType == true"| LC["Label Creation Only"]
    
    subgraph "Middleware Layer"
        R
    end
    
    subgraph "frontend/components/layout/TheSideBar.vue"
        A
        M
    end
```

Sources:
- [frontend/layouts/project.vue:37-49]()
- [frontend/middleware/check-admin.js:1-18]()
- [frontend/components/layout/TheSideBar.vue:45-127]()

### User Roles

1. **Project Administrator**
   - Full access to all project features
   - Can manage team members, labels, guidelines, and settings
   - Can review annotations and track progress

2. **Regular Member (Annotator)**
   - Can access the annotation interface
   - Read-only access to most administrative features
   - May have limited label creation rights based on project settings

The role information is stored in the `MemberItem` class, which contains:
- `id`: Unique identifier for the member record
- `user`: Reference to the user account
- `role`: Role identifier
- `username`: Username of the member
- `rolename`: String identifier ("admin" or "annotator")

Sources:
- [frontend/repositories/member/apiMemberRepository.ts:1-16]()

## Managing Team Members

Only project administrators can access the members management page. This restriction is enforced by the `isProjectAdmin` middleware.

```mermaid
sequenceDiagram
    actor Admin as "Project Administrator"
    participant MP as "Members Page"
    participant MR as "MemberRepository"
    participant API as "ApiService"
    participant Backend as "Django Backend"
    
    Admin->>MP: Navigate to members page
    MP->>MR: list(projectId)
    MR->>API: GET /projects/{id}/members
    API->>Backend: Request
    Backend->>API: Response (members list)
    API->>MR: Response data
    MR->>MP: MemberItem[]
    MP->>Admin: Display members
    
    alt Add Member
        Admin->>MP: Click "Add" button
        Admin->>MP: Enter username and role
        MP->>MR: create(projectId, memberItem)
        MR->>API: POST /projects/{id}/members
        API->>Backend: Request
        Backend->>API: Response
        API->>MR: Response data
        MR->>MP: Updated list
    else Edit Member
        Admin->>MP: Click on member row
        MP->>MP: Open edit dialog
        Admin->>MP: Update role
        MP->>MR: update(projectId, memberItem)
        MR->>API: PATCH /projects/{id}/members/{memberId}
        API->>Backend: Request
        Backend->>API: Response
        API->>MR: Response data
        MR->>MP: Updated list
    else Delete Members
        Admin->>MP: Select members
        Admin->>MP: Click "Delete" button
        MP->>MR: bulkDelete(projectId, selectedMembers)
        MR->>API: DELETE /projects/{id}/members
        API->>Backend: Request
        Backend->>API: Response
        API->>MR: Response data
        MR->>MP: Updated list
    end
```

Sources:
- [frontend/pages/projects/_id/members/index.vue:1-155]()
- [frontend/repositories/member/apiMemberRepository.ts:18-52]()

### Member Management Interface

The members management page provides these functions:
- View all project members with their roles
- Add new members by specifying a username and role
- Edit existing members to change their roles
- Delete members to remove them from the project

When adding or editing a member, you need to specify:
- Username: The username of an existing user
- Role: Either "admin" or "annotator"

Error handling is implemented to display messages if a specified user doesn't exist or is already a project member.

Sources:
- [frontend/pages/projects/_id/members/index.vue:15-23]()
- [frontend/pages/projects/_id/members/index.vue:97-116]()

## Collaboration Features

### Label Management Permissions

Labels provide a consistent annotation scheme across team members. Access to label management is controlled by role and project settings.

```mermaid
flowchart TD
    U["User"] --> CR["Check Role"]
    CR -->|"isProjectAdmin == true"| FA["Full Access"]
    CR -->|"isProjectAdmin == false"| CP["Check Permission"]
    
    CP -->|"allowMemberToCreateLabelType == true"| LA["Limited Access"]
    CP -->|"allowMemberToCreateLabelType == false"| NA["No Access"]
    
    FA --> CL["Create Labels"]
    FA --> EL["Edit Labels"]
    FA --> DL["Delete Labels"]
    
    LA --> CL
    
    subgraph "frontend/pages/projects/_id/labels/index.vue"
        canOnlyAdd["computed: canOnlyAdd()"]
        CR
        CP
    end
```

The `canOnlyAdd` computed property in the labels page determines if a user can only add labels or has full label management permissions:

```javascript
canOnlyAdd(): boolean {
  if (this.member.isProjectAdmin) {
    return false;
  }
  return this.project.allowMemberToCreateLabelType;
}
```

Sources:
- [frontend/pages/projects/_id/labels/index.vue:93-98]()
- [frontend/components/layout/TheSideBar.vue:81-86]()

### Guidelines

Project administrators can create and edit annotation guidelines using a Markdown editor. The guidelines provide instructions and examples for consistent annotation across the team.

All team members can view the guidelines for reference, but only administrators can edit them. The guideline content is stored in the project's `guideline` property and edited through the guideline page.

Sources:
- [frontend/pages/projects/_id/guideline/index.vue:1-67]()
- [frontend/components/layout/TheSideBar.vue:109-113]()

### Comments

Team members can add comments on examples to discuss specific annotations or ask questions. Project administrators can view and manage all comments from the Comments page.

The comments management interface allows:
- Viewing comments from all team members
- Filtering comments by various criteria
- Navigating to the relevant annotation page
- Deleting comments when they're no longer needed

Sources:
- [frontend/pages/projects/_id/comments/index.vue:1-109]()
- [frontend/components/layout/TheSideBar.vue:103-107]()

### Metrics and Analytics

Project administrators can track annotation progress and distribution through the Metrics page. The available metrics include:

1. **Member Progress**: Shows completion rate for each team member
2. **Category Distribution**: Shows the distribution of category labels (if applicable)
3. **Span Distribution**: Shows the distribution of span labels (if applicable)
4. **Relation Distribution**: Shows the distribution of relation labels (if applicable)

These metrics help administrators monitor team productivity and annotation balance.

Sources:
- [frontend/pages/projects/_id/metrics/index.vue:1-87]()
- [frontend/components/layout/TheSideBar.vue:115-119]()

## Team Collaboration Workflow

The typical workflow for team collaboration in Doccano follows these steps:

```mermaid
flowchart TD
    PC["Project Creation"] --> PA["Project Administrator"]
    PA --> CS["Configure Settings"]
    PA --> CL["Create Labels"]
    PA --> WG["Write Guidelines"]
    PA --> ID["Import Dataset"]
    PA --> AM["Add Team Members"]
    
    AM --> RM["Regular Members"]
    RM --> VG["View Guidelines"]
    RM --> SA["Start Annotation"]
    
    SA --> AE["Annotate Examples"]
    AE --> AC["Add Comments if needed"]
    
    PA --> MP["Monitor Progress"]
    PA --> RA["Review Annotations"]
    PA --> RC["Respond to Comments"]
    
    MP --> VM["View Metrics Page"]
    RA --> ED["Export Dataset"]
```

Sources:
- [frontend/pages/projects/_id/index.vue:40-56]()
- [frontend/components/layout/TheSideBar.vue:2-8]()

## Technical Implementation

### Navigation and Access Control

The project layout contains a sidebar that adapts to the user's role. The sidebar visibility is controlled by the `isVisible` property of each menu item:

```javascript
{
  icon: mdiAccount,
  text: this.$t('members.members'),
  link: 'members',
  isVisible: this.isProjectAdmin
}
```

Access control is further enforced through middleware. For example, the `isProjectAdmin` middleware checks if the current user is a project administrator before allowing access to protected pages:

```javascript
const member = await app.$repositories.member.fetchMyRole(route.params.id)
if (member.isProjectAdmin || path === projectRoot || path.startsWith(projectRoot + '/dataset')) {
  return
}
return redirect(projectRoot)
```

Sources:
- [frontend/components/layout/TheSideBar.vue:67-125]()
- [frontend/middleware/check-admin.js:3-18]()
- [frontend/layouts/project.vue:25-50]()

### API Endpoints for Team Collaboration

The member management functionality is implemented through these API endpoints:

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/projects/{id}/members` | GET | List all project members |
| `/projects/{id}/members` | POST | Add a new member to the project |
| `/projects/{id}/members/{memberId}` | PATCH | Update a member's role |
| `/projects/{id}/members` | DELETE | Remove members from the project |
| `/projects/{id}/my-role` | GET | Get the current user's role in the project |

Sources:
- [frontend/repositories/member/apiMemberRepository.ts:21-51]()

## Best Practices for Team Collaboration

1. **Create detailed guidelines**: Provide clear instructions and examples for consistent annotation.

2. **Define clear roles**: Decide which team members should have administrator privileges.

3. **Start with a pilot**: Have a small team annotate a subset of examples first to refine guidelines.

4. **Regular reviews**: Periodically review annotations to maintain quality and consistency.

5. **Use comments**: Encourage team members to use comments for discussing ambiguous cases.

6. **Monitor metrics**: Use the statistics page to track progress and identify bottlenecks.

7. **Distribute workload**: Assign examples evenly among annotators for efficient progress.

By effectively utilizing Doccano's collaboration features, teams can efficiently complete annotation projects while maintaining high-quality results.

---

# Page: Dataset Management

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

# Page: Data Import

# Data Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/data_import/celery_tasks.py](backend/data_import/celery_tasks.py)
- [backend/data_import/datasets.py](backend/data_import/datasets.py)
- [backend/data_import/pipeline/catalog.py](backend/data_import/pipeline/catalog.py)
- [backend/data_import/pipeline/data.py](backend/data_import/pipeline/data.py)
- [backend/data_import/pipeline/examples.py](backend/data_import/pipeline/examples.py)
- [backend/data_import/pipeline/exceptions.py](backend/data_import/pipeline/exceptions.py)
- [backend/data_import/pipeline/factories.py](backend/data_import/pipeline/factories.py)
- [backend/data_import/pipeline/label.py](backend/data_import/pipeline/label.py)
- [backend/data_import/pipeline/label_types.py](backend/data_import/pipeline/label_types.py)
- [backend/data_import/pipeline/labels.py](backend/data_import/pipeline/labels.py)
- [backend/data_import/pipeline/readers.py](backend/data_import/pipeline/readers.py)
- [backend/data_import/tests/data/images/1500x500.jpeg](backend/data_import/tests/data/images/1500x500.jpeg)
- [backend/data_import/tests/data/images/example.ico](backend/data_import/tests/data/images/example.ico)
- [backend/data_import/tests/test_catalog.py](backend/data_import/tests/test_catalog.py)
- [backend/data_import/tests/test_data.py](backend/data_import/tests/test_data.py)
- [backend/data_import/tests/test_examples.py](backend/data_import/tests/test_examples.py)
- [backend/data_import/tests/test_label.py](backend/data_import/tests/test_label.py)
- [backend/data_import/tests/test_label_types.py](backend/data_import/tests/test_label_types.py)
- [backend/data_import/tests/test_labels.py](backend/data_import/tests/test_labels.py)
- [backend/data_import/tests/test_reader.py](backend/data_import/tests/test_reader.py)
- [backend/data_import/tests/test_tasks.py](backend/data_import/tests/test_tasks.py)
- [backend/data_import/urls.py](backend/data_import/urls.py)
- [backend/data_import/views.py](backend/data_import/views.py)
- [frontend/pages/projects/_id/dataset/export.vue](frontend/pages/projects/_id/dataset/export.vue)
- [frontend/pages/projects/_id/dataset/import.vue](frontend/pages/projects/_id/dataset/import.vue)
- [frontend/plugins/services.ts](frontend/plugins/services.ts)
- [frontend/repositories/upload/apiParseRepository.ts](frontend/repositories/upload/apiParseRepository.ts)

</details>



This document describes the data import functionality in Doccano, which allows users to upload datasets in various formats into their annotation projects. The import system handles file validation, parsing, and storage of examples and labels in the database.

For information about exporting annotated data after annotation, see [Data Export](#5.2).

## Architecture Overview

The Data Import system is designed as a pipeline that processes files from upload through validation, parsing, and finally database storage. This process is handled asynchronously to support large file uploads without blocking the user interface.

### Import Pipeline Architecture

```mermaid
graph LR
    Frontend["import.vue Interface"] --> DatasetImportAPI["DatasetImportAPI"]
    DatasetImportAPI --> import_dataset["import_dataset Task"]
    import_dataset --> check_uploaded_files["check_uploaded_files()"]
    check_uploaded_files --> create_file_format["create_file_format()"]
    create_file_format --> create_parser["create_parser()"]
    create_parser --> Reader["Reader"]
    Reader --> load_dataset["load_dataset()"]
    load_dataset --> select_dataset["select_dataset()"]
    select_dataset --> DatasetImpl["Dataset Implementation"]
    DatasetImpl --> save["dataset.save()"]
    save --> Examples["Examples.save()"]
    save --> Labels["Labels.save()"]
    Examples --> Database["Database Models"]
    Labels --> Database
```

Sources:
- [backend/data_import/views.py:24-39]()
- [backend/data_import/celery_tasks.py:49-68]()
- [backend/data_import/datasets.py:225-229]()

### Component Interaction Flow

```mermaid
sequenceDiagram
    participant UI as "import.vue"
    participant API as "apiParseRepository"
    participant Backend as "DatasetImportAPI"
    participant Task as "import_dataset"
    participant Parser as "create_parser()"
    participant Dataset as "Dataset Classes"
    participant DB as "Database"
    
    UI->>API: analyze(projectId, format, task, uploadIds, option)
    API->>Backend: POST /projects/{id}/upload
    Backend->>Task: import_dataset.delay()
    Backend-->>UI: Return task_id
    UI->>UI: Poll task status
    Task->>Task: create_file_format(file_format)
    Task->>Task: check_uploaded_files(upload_ids, fmt)
    Task->>Parser: create_parser(file_format)
    Task->>Dataset: load_dataset(task, fmt, filenames)
    Dataset->>Dataset: select_dataset(project, task, format)
    Dataset->>DB: Examples.save()
    Dataset->>DB: Labels.save_types() + Labels.save()
    Task-->>UI: Return errors (if any)
    UI->>UI: Display results/errors
```

Sources:
- [frontend/pages/projects/_id/dataset/import.vue:240-246]()
- [frontend/repositories/upload/apiParseRepository.ts:6-22]()
- [backend/data_import/celery_tasks.py:49-68]()

## Data Model

The data import system is built on a hierarchy of classes that handle different project types and data formats.

### Dataset Class Hierarchy

```mermaid
classDiagram
    class Dataset {
        <<abstract>>
        +reader: Reader
        +project: Project
        +save(user, batch_size)
        +errors: List[FileParseException]
    }
    
    Dataset <|-- PlainDataset
    Dataset <|-- DatasetWithSingleLabelType
    Dataset <|-- BinaryDataset
    Dataset <|-- RelationExtractionDataset
    Dataset <|-- CategoryAndSpanDataset
    
    DatasetWithSingleLabelType <|-- TextClassificationDataset
    DatasetWithSingleLabelType <|-- SequenceLabelingDataset
    DatasetWithSingleLabelType <|-- Seq2seqDataset
    
    class PlainDataset {
        +example_maker: ExampleMaker
    }
    
    class DatasetWithSingleLabelType {
        +types: LabelTypes
        +example_maker: ExampleMaker
        +label_maker: LabelMaker
    }
    
    class TextClassificationDataset {
        +data_class: TextData
        +label_class: CategoryLabel
        +label_type: CategoryType
        +labels_class: Categories
    }
    
    class SequenceLabelingDataset {
        +data_class: TextData
        +label_class: SpanLabel
        +label_type: SpanType
        +labels_class: Spans
    }
```

Sources:
- [backend/data_import/datasets.py:26-203]()

### Label Class Hierarchy

```mermaid
classDiagram
    class Label {
        <<abstract>>
        +id: int
        +uuid: UUID4
        +example_uuid: UUID4
        +__lt__(other)
        +parse(example_uuid, obj)
        +create_type(project)
        +create(user, example, types)
    }
    
    Label <|-- CategoryLabel
    Label <|-- SpanLabel
    Label <|-- TextLabel
    Label <|-- RelationLabel
    
    class CategoryLabel {
        +label: str
        +create(): CategoryModel
    }
    
    class SpanLabel {
        +label: str
        +start_offset: int
        +end_offset: int
        +create(): SpanModel
    }
    
    class TextLabel {
        +text: str
        +create(): TextLabelModel
    }
    
    class RelationLabel {
        +from_id: int
        +to_id: int
        +type: str
        +create(): RelationModel
    }
```

Sources:
- [backend/data_import/pipeline/label.py:18-143]()
- [backend/data_import/pipeline/labels.py:16-89]()

## Import Process

### 1. File Format Selection

Users select a file format from the available options in the UI. The available formats are filtered based on the project type.

```javascript
// In import.vue
async created() {
    this.catalog = await this.$repositories.catalog.list(this.$route.params.id)
}
```

Sources:
- [frontend/pages/projects/_id/dataset/import.vue:214-216]()
- [backend/data_import/views.py:13-21]()

### 2. Configuration Options

Based on the selected format, users configure options such as column mappings and delimiters:

```javascript
// In import.vue
watch: {
    selected() {
        const item = this.catalog.find((item) => item.displayName === this.selected)
        for (const [key, value] of Object.entries(item.properties)) {
            this.option[key] = value.default
        }
        // ...
    }
}
```

Sources:
- [frontend/pages/projects/_id/dataset/import.vue:199-211]()
- [backend/data_import/pipeline/catalog.py:209-227]()

### 3. File Upload

Files are uploaded through the FilePond component and processed by the server:

```html
<!-- In import.vue -->
<file-pond
    ref="pond"
    chunk-uploads="true"
    label-idle="Drop files here..."
    :allow-multiple="true"
    :accepted-file-types="acceptedFileTypes"
    :server="server"
    :files="myFiles"
    @processfile="handleFilePondProcessFile"
    @removefile="handleFilePondRemoveFile"
/>
```

Sources:
- [frontend/pages/projects/_id/dataset/import.vue:56-67]()

### 4. Import Request

When the user clicks the Import button, the system sends a request to the backend:

```javascript
// In import.vue
async importDataset() {
    this.isImporting = true
    const item = this.catalog.find((item) => item.displayName === this.selected)
    this.taskId = await this.$repositories.parse.analyze(
        this.$route.params.id,
        item.name,
        item.taskId,
        this.uploadedFiles.map((item) => item.serverId),
        this.option
    )
}
```

Sources:
- [frontend/pages/projects/_id/dataset/import.vue:237-246]()
- [frontend/repositories/upload/apiParseRepository.ts:6-22]()

### 5. Backend Processing

The import request is processed by the `DatasetImportAPI` which creates an asynchronous Celery task:

```python
# In views.py
def post(self, request, *args, **kwargs):
    upload_ids = request.data.pop("uploadIds")
    file_format = request.data.pop("format")
    task = request.data.pop("task")
    celery_task = import_dataset.delay(
        user_id=request.user.id,
        project_id=self.kwargs["project_id"],
        file_format=file_format,
        upload_ids=upload_ids,
        task=task,
        **request.data,
    )
    return Response({"task_id": celery_task.task_id})
```

Sources:
- [backend/data_import/views.py:24-39]()

### 6. File Processing

The `import_dataset` Celery task handles the actual file processing:

```python
# In celery_tasks.py
@shared_task(autoretry_for=(Exception,), retry_backoff=True, retry_jitter=True)
def import_dataset(user_id, project_id, file_format: str, upload_ids: List[str], task: str, **kwargs):
    project = get_object_or_404(Project, pk=project_id)
    user = get_object_or_404(get_user_model(), pk=user_id)
    try:
        fmt = create_file_format(file_format)
        upload_ids, errors = check_uploaded_files(upload_ids, fmt)
        temporary_uploads = TemporaryUpload.objects.filter(upload_id__in=upload_ids)
        filenames = [
            FileName(full_path=tu.get_file_path(), generated_name=tu.file.name, upload_name=tu.upload_name)
            for tu in temporary_uploads
        ]

        dataset = load_dataset(task, fmt, filenames, project, **kwargs)
        dataset.save(user, batch_size=settings.IMPORT_BATCH_SIZE)
        upload_to_store(temporary_uploads)
        errors.extend(dataset.errors)
        return {"error": [e.dict() for e in errors]}
    except FileImportException as e:
        return {"error": [e.dict()]}
```

Sources:
- [backend/data_import/celery_tasks.py:49-68]()

### 7. Dataset Loading and Saving

The `load_dataset` function creates the appropriate dataset handler:

```python
# In datasets.py
def load_dataset(task: str, file_format: Format, data_files: List[FileName], project: Project, **kwargs) -> Dataset:
    parser = create_parser(file_format, **kwargs)
    reader = Reader(data_files, parser)
    dataset_class = select_dataset(project, task, file_format)
    return dataset_class(reader, project, **kwargs)
```

The dataset's `save` method stores examples and labels in the database:

```python
# Example from DatasetWithSingleLabelType
def save(self, user: User, batch_size: int = 1000):
    for records in self.reader.batch(batch_size):
        # create examples
        examples = Examples(self.example_maker.make(records))
        examples.save()

        # create label types
        labels = self.labels_class(self.label_maker.make(records), self.types)
        labels.clean(self.project)
        labels.save_types(self.project)

        # create Labels
        labels.save(user, examples)
```

Sources:
- [backend/data_import/datasets.py:225-229]()
- [backend/data_import/datasets.py:84-90]()

## Supported File Formats

Doccano supports various file formats for different project types:

| Format | Class | Description | Project Types |
|--------|-------|-------------|--------------|
| CSV | `CSV` | Comma-separated values | Text Classification, Seq2Seq |
| JSONL | `JSONL` | JSON Lines | All text projects |
| JSON | `JSON` | JSON | Text Classification, Seq2Seq |
| Excel | `Excel` | Excel spreadsheet | Text Classification, Seq2Seq |
| FastText | `FastText` | FastText format | Text Classification |
| CoNLL | `CoNLL` | CoNLL format | Sequence Labeling |
| TextFile | `TextFile` | Plain text file | All text projects |
| TextLine | `TextLine` | Text with line breaks | All text projects |
| ImageFile | `ImageFile` | Image files | Image Classification, Bounding Box, Segmentation |
| AudioFile | `AudioFile` | Audio files | Speech to Text |

Each format is implemented as a subclass of the `Format` base class:

```python
# In catalog.py
class Format:
    name = ""
    accept_types = ""

    @classmethod
    def dict(cls):
        return {"name": cls.name, "accept_types": cls.accept_types}

    def validate_mime(self, mime: str):
        return True

    @staticmethod
    def is_plain_text():
        return False
```

Sources:
- [backend/data_import/pipeline/catalog.py:129-207]()
- [backend/data_import/pipeline/catalog.py:280-460]()
- [backend/data_import/pipeline/factories.py:27-40]()

## Format Parsers

Each file format has a specific parser that reads and interprets the file content:

```python
# In factories.py
def create_parser(file_format: Format, **kwargs):
    mapping = {
        TextFile.name: TextFileParser,
        TextLine.name: LineParser,
        CSV.name: CSVParser,
        JSONL.name: JSONLParser,
        JSON.name: JSONParser,
        FastText.name: FastTextParser,
        Excel.name: ExcelParser,
        CoNLL.name: CoNLLParser,
        ImageFile.name: PlainParser,
        AudioFile.name: PlainParser,
    }
    return mapping[file_format.name](**kwargs)
```

Sources:
- [backend/data_import/pipeline/factories.py:27-40]()

## Format Selection Logic

The system selects the appropriate dataset implementation based on the project type and file format:

```python
# In datasets.py
def select_dataset(project: Project, task: str, file_format: Format) -> Type[Dataset]:
    mapping = {
        ProjectType.DOCUMENT_CLASSIFICATION: TextClassificationDataset,
        ProjectType.SEQUENCE_LABELING: SequenceLabelingDataset,
        RELATION_EXTRACTION: RelationExtractionDataset,
        ProjectType.SEQ2SEQ: Seq2seqDataset,
        ProjectType.INTENT_DETECTION_AND_SLOT_FILLING: CategoryAndSpanDataset,
        ProjectType.IMAGE_CLASSIFICATION: BinaryDataset,
        ProjectType.IMAGE_CAPTIONING: BinaryDataset,
        ProjectType.BOUNDING_BOX: BinaryDataset,
        ProjectType.SEGMENTATION: BinaryDataset,
        ProjectType.SPEECH2TEXT: BinaryDataset,
    }
    if task not in mapping:
        task = project.project_type
    if project.is_text_project and file_format.is_plain_text():
        return PlainDataset
    return mapping[task]
```

Sources:
- [backend/data_import/datasets.py:205-222]()

## Error Handling

The import system handles various types of errors:

```mermaid
graph LR
    FileImportException["FileImportException"] --> FileParseException["FileParseException"]
    FileImportException --> MaximumFileSizeException["MaximumFileSizeException"]
    FileImportException --> FileTypeException["FileTypeException"]
    FileImportException --> FileFormatException["FileFormatException"]
```

Errors are collected during processing and returned to the frontend:

```python
# In import_dataset
errors.extend(dataset.errors)
return {"error": [e.dict() for e in errors]}
```

The frontend displays errors in a data table:

```html
<!-- In import.vue -->
<v-data-table
    v-if="errors.length > 0"
    :headers="headers"
    :items="errors"
    class="elevation-1"
></v-data-table>
```

Sources:
- [backend/data_import/pipeline/exceptions.py:4-53]()
- [backend/data_import/celery_tasks.py:65-68]()
- [frontend/pages/projects/_id/dataset/import.vue:79-84]()

## Examples of Specific Format Handling

### 1. Text Classification (CSV)

For text classification using CSV files, the system:
1. Creates a `CSVParser` to read the CSV file
2. Creates a `TextClassificationDataset` instance
3. Uses `CategoryLabel` to represent labels
4. Stores the parsed data as `Example` and `Category` models

Sources:
- [backend/data_import/tests/test_tasks.py:100-112]()
- [backend/data_import/datasets.py:108-113]()

### 2. Sequence Labeling (JSONL)

For sequence labeling using JSONL files, the system:
1. Creates a `JSONLParser` to read the JSONL file
2. Creates a `SequenceLabelingDataset` instance
3. Uses `SpanLabel` to represent entity annotations
4. Stores the parsed data as `Example` and `Span` models

Sources:
- [backend/data_import/tests/test_tasks.py:192-197]()
- [backend/data_import/datasets.py:115-120]()

### 3. Relation Extraction

For relation extraction tasks, the system:
1. Creates a `JSONLParser` to read the JSONL file
2. Creates a `RelationExtractionDataset` instance
3. Uses both `SpanLabel` and `RelationLabel` classes
4. Stores the parsed data as `Example`, `Span`, and `Relation` models

Sources:
- [backend/data_import/tests/test_tasks.py:242-252]()
- [backend/data_import/datasets.py:129-164]()

## Conclusion

The Data Import system in Doccano is a sophisticated pipeline that handles various file formats and project types. It provides a flexible and extensible architecture for importing data into annotation projects, with robust error handling and asynchronous processing to handle large datasets.

For information about exporting annotated data after the annotation process, see [Data Export](#5.2).

---

# Page: Data Export

# Data Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/data_export/celery_tasks.py](backend/data_export/celery_tasks.py)
- [backend/data_export/models.py](backend/data_export/models.py)
- [backend/data_export/pipeline/catalog.py](backend/data_export/pipeline/catalog.py)
- [backend/data_export/pipeline/comments.py](backend/data_export/pipeline/comments.py)
- [backend/data_export/pipeline/dataset.py](backend/data_export/pipeline/dataset.py)
- [backend/data_export/pipeline/factories.py](backend/data_export/pipeline/factories.py)
- [backend/data_export/pipeline/formatters.py](backend/data_export/pipeline/formatters.py)
- [backend/data_export/pipeline/labels.py](backend/data_export/pipeline/labels.py)
- [backend/data_export/pipeline/services.py](backend/data_export/pipeline/services.py)
- [backend/data_export/pipeline/writers.py](backend/data_export/pipeline/writers.py)
- [backend/data_export/tests/test_dataset.py](backend/data_export/tests/test_dataset.py)
- [backend/data_export/tests/test_formatters.py](backend/data_export/tests/test_formatters.py)
- [backend/data_export/tests/test_models.py](backend/data_export/tests/test_models.py)
- [backend/data_export/tests/test_task.py](backend/data_export/tests/test_task.py)
- [backend/data_export/tests/test_writer.py](backend/data_export/tests/test_writer.py)
- [backend/data_export/views.py](backend/data_export/views.py)
- [backend/projects/management/commands/create_member.py](backend/projects/management/commands/create_member.py)
- [frontend/pages/projects/_id/dataset/export.vue](frontend/pages/projects/_id/dataset/export.vue)
- [frontend/pages/projects/_id/dataset/import.vue](frontend/pages/projects/_id/dataset/import.vue)
- [frontend/plugins/services.ts](frontend/plugins/services.ts)
- [frontend/repositories/upload/apiParseRepository.ts](frontend/repositories/upload/apiParseRepository.ts)

</details>



The Data Export system in Doccano enables users to export annotated data from their projects in various formats. This document provides a technical overview of the export functionality, including supported formats, the export process, and the underlying implementation.

For information about importing data into Doccano, see [Data Import](#5.1).

## Supported Export Formats

Doccano supports exporting annotated data in several formats, with availability depending on the project type:

| Project Type | CSV | JSON | JSONL | FastText |
|--------------|-----|------|-------|----------|
| Text Classification | ✓ | ✓ | ✓ | ✓ |
| Sequence Labeling | | | ✓ | |
| Seq2Seq | ✓ | ✓ | ✓ | |
| Intent Detection & Slot Filling | | | ✓ | |
| Image Classification | | | ✓ | |
| Bounding Box | | | ✓ | |
| Segmentation | | | ✓ | |
| Image Captioning | | | ✓ | |
| Speech to Text | | | ✓ | |

Sources: [backend/data_export/pipeline/factories.py:34-146](), [backend/data_export/pipeline/catalog.py:10-97]()

## Export Process

### User Interface and Workflow

Users can export data through the dedicated export page for each project. The export workflow consists of:

1. Selecting an export format from the available options
2. Optionally checking "Export only approved documents" to include only confirmed annotations
3. Clicking the export button to initiate the process
4. Waiting for the export task to complete (indicated by a loading spinner)
5. Automatically downloading the resulting file when processing is complete

The frontend component responsible for handling exports is implemented in [frontend/pages/projects/_id/dataset/export.vue](), which provides the interface shown below.

### Export API and Processing Flow

The export process is handled asynchronously using Celery tasks to manage potentially large datasets efficiently:

```mermaid
sequenceDiagram
    participant User
    participant Frontend as "ExportPage"
    participant API as "DatasetExportAPI"
    participant Task as "export_dataset"
    participant Pipeline as "ExportApplicationService"
    participant Storage as "FileSystem"
    
    User->>Frontend: "Select format and options"
    Frontend->>API: "POST request with format and options"
    API->>Task: "Create async task"
    API-->>Frontend: "Return task_id"
    Frontend->>User: "Show loading indicator"
    
    Task->>Task: "Determine project type and format"
    Task->>Pipeline: "Create formatters, writer, and dataset"
    Pipeline->>Pipeline: "Process and format data"
    Pipeline->>Storage: "Write to file"
    Task->>Storage: "Zip file"
    
    Frontend->>API: "Poll task status"
    API->>Task: "Check status"
    Task-->>API: "Return status"
    API-->>Frontend: "Return status"
    
    Note over Frontend, User: "When task completes"
    
    Frontend->>API: "GET request to download file"
    API->>Storage: "Get file"
    API-->>Frontend: "Return file"
    Frontend->>User: "Download starts"
```

Sources: [frontend/pages/projects/_id/dataset/export.vue:96-117](), [backend/data_export/views.py:26-45](), [backend/data_export/celery_tasks.py:58-71]()

## Export Pipeline Architecture

The export system uses a pipeline architecture composed of several components that work together to transform database records into the requested export format:

```mermaid
graph TB
    DB["Database"]
    Examples["ExportedExample"]
    LabelsCollection["Labels Collection"]
    CommentsCollection["Comments Collection"]
    Dataset["Dataset"]
    Formatters["Formatters"]
    Writers["Writers"]
    File["Exported File"]
    Zip["Zip Archive"]
    
    DB -->|"Query"| Examples
    DB -->|"Query"| LabelsCollection
    DB -->|"Query"| CommentsCollection
    
    Examples -->|"Combine"| Dataset
    LabelsCollection -->|"Combine"| Dataset
    CommentsCollection -->|"Combine"| Dataset
    
    Dataset -->|"Format"| Formatters
    Formatters -->|"Write"| Writers
    Writers -->|"Save"| File
    File -->|"Archive"| Zip
    
    Zip -->|"Download"| User
```

Sources: [backend/data_export/pipeline/dataset.py:1-31](), [backend/data_export/pipeline/services.py:1-19]()

### Class Structure

The following diagram shows the key classes in the export pipeline and their relationships:

```mermaid
classDiagram
    class ExportAppService["ExportApplicationService"] {
        -Dataset dataset
        -List formatters
        -Writer writer
        +export(file) file
    }
    
    class Dataset {
        -QuerySet examples
        -List labels
        -List comments
        -bool is_text_project
        +to_dataframe() DataFrame
    }
    
    class Labels {
        <<abstract>>
        -defaultdict label_groups
        +find_by(example_id) Dict
    }
    
    class Categories {
        +column = "categories"
    }
    
    class Spans {
        +column = "entities"
    }
    
    class Relations {
        +column = "relations"
    }
    
    class Texts {
        +column = "labels"
    }
    
    class Formatter {
        <<abstract>>
        -str target_column
        -Dict mapper
        +format(dataset) DataFrame
        +apply(dataset) DataFrame
    }
    
    class Writer {
        <<abstract>>
        +extension str
        +write(file, dataset) None
    }
    
    class CsvWriter {
        +extension = "csv"
    }
    
    class JsonWriter {
        +extension = "json"
    }
    
    class JsonlWriter {
        +extension = "jsonl"
    }
    
    class FastTextWriter {
        +extension = "txt"
    }
    
    ExportAppService *-- Dataset
    ExportAppService *-- "many" Formatter
    ExportAppService *-- Writer
    Dataset o-- "many" Labels
    Writer <|-- CsvWriter
    Writer <|-- JsonWriter
    Writer <|-- JsonlWriter
    Writer <|-- FastTextWriter
    Labels <|-- Categories
    Labels <|-- Spans
    Labels <|-- Relations
    Labels <|-- Texts
```

Sources: [backend/data_export/pipeline/services.py:8-19](), [backend/data_export/pipeline/dataset.py:11-30](), [backend/data_export/pipeline/labels.py:22-72](), [backend/data_export/pipeline/formatters.py:11-86](), [backend/data_export/pipeline/writers.py:6-44]()

## Core Components

### 1. Backend API Endpoints

The Data Export functionality is exposed through two main API endpoints:

1. `GET /projects/{id}/format` - Returns available export formats for a project
2. `POST /projects/{id}/download` - Initiates an export task
3. `GET /projects/{id}/download?taskId={taskId}` - Downloads the completed export file

These endpoints are implemented in the `DatasetCatalog` and `DatasetExportAPI` view classes in [backend/data_export/views.py:15-45]().

### 2. Export Task

The Celery task `export_dataset` coordinates the export process:

```python
@shared_task(autoretry_for=(Exception,), retry_backoff=True, retry_jitter=True)
def export_dataset(project_id, file_format: str, confirmed_only=False):
    project = get_object_or_404(Project, pk=project_id)
    dirpath = os.path.join(settings.MEDIA_ROOT, str(uuid.uuid4()))
    os.makedirs(dirpath, exist_ok=True)
    formatters = create_formatter(project, file_format)
    writer = create_writer(file_format)
    if project.collaborative_annotation:
        create_collaborative_dataset(project, dirpath, confirmed_only, formatters, writer)
    else:
        create_individual_dataset(project, dirpath, confirmed_only, formatters, writer)
    zip_file = shutil.make_archive(dirpath, "zip", dirpath)
    shutil.rmtree(dirpath)
    return zip_file
```

The task handles:
- Creating formatters and writers based on project type and format
- Processing data in collaborative or individual mode based on project settings
- Zipping the results for download

Sources: [backend/data_export/celery_tasks.py:58-71]()

### 3. Export Dataset Processing

Two helper functions handle dataset creation based on project configuration:

#### Collaborative Dataset Export
For projects with collaborative annotation, all annotations are exported together:

```python
def create_collaborative_dataset(project: Project, dirpath: str, confirmed_only: bool, formatters, writer):
    is_text_project = project.is_text_project
    if confirmed_only:
        examples = ExportedExample.objects.confirmed(project)
    else:
        examples = ExportedExample.objects.filter(project=project)
    labels = create_labels(project, examples)
    comments = create_comment(examples)
    dataset = Dataset(examples, labels, comments, is_text_project)

    service = ExportApplicationService(dataset, formatters, writer)

    filepath = os.path.join(dirpath, f"all.{writer.extension}")
    service.export(filepath)
```

#### Individual Dataset Export
For non-collaborative projects, annotations are exported separately for each annotator:

```python
def create_individual_dataset(project: Project, dirpath: str, confirmed_only: bool, formatters, writer):
    is_text_project = project.is_text_project
    members = Member.objects.filter(project=project)
    for member in members:
        if confirmed_only:
            examples = ExportedExample.objects.confirmed(project, user=member.user)
        else:
            examples = ExportedExample.objects.filter(project=project)
        labels = create_labels(project, examples, member.user)
        comments = create_comment(examples, member.user)
        dataset = Dataset(examples, labels, comments, is_text_project)

        service = ExportApplicationService(dataset, formatters, writer)

        filepath = os.path.join(dirpath, f"{member.username}.{writer.extension}")
        service.export(filepath)
```

Sources: [backend/data_export/celery_tasks.py:24-56]()

### 4. Data Models

The export system uses proxy models to represent the data being exported:

#### ExportedExample
```python
class ExportedExample(Example):
    objects = ExportedExampleManager()

    def to_dict(self, is_text_project=True) -> Dict[str, Any]:
        return {"id": self.id, DATA: self.text if is_text_project else self.upload_name, **self.meta}

    class Meta:
        proxy = True
```

#### Label Types
Various proxy models represent different types of annotations:

- `ExportedCategory` - For text classification labels
- `ExportedSpan` - For sequence labeling spans 
- `ExportedRelation` - For relations between spans
- `ExportedText` - For text annotations (e.g., in Seq2Seq)
- `ExportedBoundingBox` - For bounding box annotations
- `ExportedSegmentation` - For segmentation annotations

Each label type implements methods to convert to various formats (dict, string, tuple) for export.

Sources: [backend/data_export/models.py:21-118]()

### 5. Formatter Creation

Project-specific formatters are created using a factory function based on project type and export format:

```python
def create_formatter(project: Project, file_format: str) -> List[Formatter]:
    # Large mapping of project types to formatters
    # ...
    mapping: Dict[str, Dict[str, List[Formatter]]] = {
        ProjectType.DOCUMENT_CLASSIFICATION: {
            CSV.name: [
                JoinedCategoryFormatter(Categories.column),
                JoinedCategoryFormatter(Comments.column),
                RenameFormatter(**mapper_text_classification),
            ],
            # Other formats...
        },
        # Other project types...
    }
    return mapping[project.project_type][file_format]
```

This function handles the complexity of formatting different types of annotations for different export formats.

Sources: [backend/data_export/pipeline/factories.py:34-146]()

### 6. Writer Creation

Writers are created based on the selected export format:

```python
def create_writer(file_format: str) -> writers.Writer:
    mapping = {
        CSV.name: writers.CsvWriter(),
        JSON.name: writers.JsonWriter(),
        JSONL.name: writers.JsonlWriter(),
        FastText.name: writers.FastTextWriter(),
    }
    if file_format not in mapping:
        ValueError(f"Invalid format: {file_format}")
    return mapping[file_format]
```

Each writer has specialized logic for writing data in its respective format:

- `CsvWriter` - Uses `pandas.to_csv()`
- `JsonWriter` - Uses `pandas.to_json()` with `orient="records"`
- `JsonlWriter` - Uses `pandas.to_json()` with `orient="records", lines=True`
- `FastTextWriter` - Custom format for FastText

Sources: [backend/data_export/pipeline/factories.py:22-31](), [backend/data_export/pipeline/writers.py:6-44]()

## Export Configurations

### Export Options

The export interface allows users to:

1. Select an export format appropriate for their project type
2. Choose whether to export only confirmed/approved annotations

For non-collaborative projects, the system creates separate export files for each annotator, with each file containing only the annotations made by that user.

For collaborative projects, all annotations are combined into a single export file.

Sources: [frontend/pages/projects/_id/dataset/export.vue:19-28](), [backend/data_export/celery_tasks.py:24-56]()

## Export Format Examples

Each export format structures the data differently. Here are examples of how the JSONL format varies by project type:

### Text Classification
```json
{"id": 1, "text": "This is a positive review.", "label": ["positive"]}
```

### Sequence Labeling
```json
{"id": 2, "text": "Apple is based in California.", "label": [[0, 5, "ORGANIZATION"], [14, 24, "LOCATION"]]}
```

### Bounding Box
```json
{"id": 3, "filename": "image.jpg", "bbox": [{"uuid": "abc123", "x": 10, "y": 20, "width": 30, "height": 40, "label": "car"}]}
```

The precise structure of the exported data is determined by the formatters used for each project type and format.

Sources: [backend/data_export/pipeline/formatters.py:26-86](), [backend/data_export/tests/test_task.py:50-725]()

## Technical Implementation 

The export pipeline is implemented as a series of transformations:

1. **Query**: Retrieve examples, labels, and comments from the database
2. **Combine**: Create a dataset combining these elements
3. **Format**: Apply formatters to transform the data structure
4. **Write**: Use a writer to save the data in the appropriate format
5. **Archive**: Zip the result files for download

This pipeline architecture makes it flexible to support different export formats and project types with minimal code duplication.

Sources: [backend/data_export/pipeline/services.py:8-19](), [backend/data_export/pipeline/dataset.py:11-30]()

---

# Page: Example Assignment

# Example Assignment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/examples/serializers.py](backend/examples/serializers.py)
- [frontend/components/example/ActionMenu.vue](frontend/components/example/ActionMenu.vue)
- [frontend/components/example/AudioList.vue](frontend/components/example/AudioList.vue)
- [frontend/components/example/DocumentList.vue](frontend/components/example/DocumentList.vue)
- [frontend/components/example/FormAssignment.vue](frontend/components/example/FormAssignment.vue)
- [frontend/components/example/FormResetAssignment.vue](frontend/components/example/FormResetAssignment.vue)
- [frontend/components/example/ImageList.vue](frontend/components/example/ImageList.vue)
- [frontend/components/layout/TheSideBar.vue](frontend/components/layout/TheSideBar.vue)
- [frontend/domain/models/example/example.ts](frontend/domain/models/example/example.ts)
- [frontend/domain/models/example/exampleRepository.ts](frontend/domain/models/example/exampleRepository.ts)
- [frontend/layouts/project.vue](frontend/layouts/project.vue)
- [frontend/layouts/workspace.vue](frontend/layouts/workspace.vue)
- [frontend/middleware/check-admin.js](frontend/middleware/check-admin.js)
- [frontend/pages/projects/_id/dataset/index.vue](frontend/pages/projects/_id/dataset/index.vue)
- [frontend/plugins/repositories.ts](frontend/plugins/repositories.ts)
- [frontend/repositories/example/apiAssignmentRepository.ts](frontend/repositories/example/apiAssignmentRepository.ts)
- [frontend/repositories/example/apiDocumentRepository.ts](frontend/repositories/example/apiDocumentRepository.ts)
- [frontend/repositories/member/apiMemberRepository.ts](frontend/repositories/member/apiMemberRepository.ts)
- [frontend/services/application/example/exampleApplicationService.ts](frontend/services/application/example/exampleApplicationService.ts)
- [frontend/services/application/example/exampleData.ts](frontend/services/application/example/exampleData.ts)
- [frontend/store/projects.js](frontend/store/projects.js)

</details>



Example Assignment is a feature in Doccano that allows project administrators to distribute annotation tasks among project members. This functionality enables efficient workflow management by allocating specific examples to different annotators based on configurable strategies. This page describes how the example assignment system works, its components, and how to use it effectively.

For information about managing project members, see [Team Collaboration](#4.3).

## Overview

The Example Assignment system allows project administrators to:

1. Assign examples to specific team members using different assignment strategies
2. Manually assign or unassign individual examples 
3. Reset all assignments in a project
4. Track which examples are assigned to which annotators

Sources: [frontend/pages/projects/_id/dataset/index.vue:1-86](), [frontend/components/example/FormAssignment.vue:1-62]()

## Assignment Strategies

Doccano offers three different assignment strategies to distribute work among team members:

| Strategy | Description |
|----------|-------------|
| Weighted Sequential | Assigns examples to members sequentially based on their workload weight. The total weight must equal 100. |
| Weighted Random | Assigns examples to members randomly, with the probability of assignment proportional to the member's weight. The total weight must equal 100. |
| Sampling Without Replacement | Assigns examples to members randomly without replacement. Each example is assigned exactly once. |

Sources: [frontend/components/example/FormAssignment.vue:89-116]()

## Assignment Workflow

### Diagram: Example Assignment Process

```mermaid
sequenceDiagram
    participant Admin as "Project Admin"
    participant UI as "Dataset Page"
    participant Repository as "APIAssignmentRepository"
    participant API as "Backend API"
    participant DB as "Database"
    
    Admin->>UI: Click "Assign to member"
    UI->>Admin: Display FormAssignment dialog
    Admin->>UI: Select strategy & set member weights
    Admin->>UI: Click "Assign" button
    
    UI->>Repository: bulkAssign(projectId, workloadAllocation)
    Repository->>API: POST /projects/{projectId}/assignments/bulk_assign
    API->>DB: Execute assignment algorithm
    API->>DB: Create Assignment records
    DB->>API: Return success
    API->>Repository: Return response
    Repository->>UI: Update UI with assignments
    UI->>Admin: Show updated assignments
```

Sources: [frontend/components/example/FormAssignment.vue:119-136](), [frontend/repositories/example/apiAssignmentRepository.ts:19-22]()

## Bulk Assignment

To assign multiple examples at once:

1. Navigate to the project's dataset page
2. Click on the "Assign to member" option in the actions menu
3. Select an assignment strategy
4. Allocate weights to each member using the sliders
5. Click the "Assign" button to execute the assignment

The assignment algorithm will distribute examples according to the selected strategy and weights.

Sources: [frontend/pages/projects/_id/dataset/index.vue:6-7](), [frontend/pages/projects/_id/dataset/index.vue:38-40](), [frontend/components/example/FormAssignment.vue:1-138]()

## Individual Example Assignment

You can also assign or unassign individual examples directly from the dataset view:

1. In the dataset list, find the example you want to assign
2. In the "Assignee" column, use the dropdown to select or remove members
3. Changes are processed automatically without requiring a save action

### Diagram: Individual Assignment Component Interaction

```mermaid
graph TD
    DatasetPage["pages/projects/_id/dataset/index.vue"]
    ListComponent["DocumentList/ImageList/AudioList"]
    AssigneeColumn["Assignee Column (v-combobox)"]
    Repository["apiAssignmentRepository.ts"]
    API["Backend Assignment API"]
    
    DatasetPage --> ListComponent
    ListComponent --> AssigneeColumn
    AssigneeColumn -->|"assign(exampleId, userId)"| DatasetPage
    AssigneeColumn -->|"unassign(assignmentId)"| DatasetPage
    DatasetPage -->|"assign()"| Repository
    DatasetPage -->|"unassign()"| Repository
    Repository -->|"POST/DELETE request"| API
```

Sources: [frontend/components/example/DocumentList.vue:44-68](), [frontend/components/example/DocumentList.vue:202-224](), [frontend/pages/projects/_id/dataset/index.vue:213-221]()

## Resetting Assignments

To remove all assignments in a project:

1. Navigate to the dataset page
2. Click on the "Reset Assignment" option in the actions menu
3. Confirm the action in the dialog to remove all assignments

Sources: [frontend/pages/projects/_id/dataset/index.vue:8](), [frontend/pages/projects/_id/dataset/index.vue:41-43](), [frontend/components/example/FormResetAssignment.vue:1-19]()

## Technical Implementation

### Data Model

The example assignment system relies on the following data structures:

#### Diagram: Assignment Data Model

```mermaid
classDiagram
    Example "1" -- "*" Assignment
    Member "1" -- "*" Assignment

    class Example {
        id: number
        text: string
        meta: object
        filename: string
        isConfirmed: boolean
        assignments: Assignment[]
    }

    class Member {
        id: number
        user: number
        role: number
        username: string
        isProjectAdmin: boolean
    }

    class Assignment {
        id: string
        assignee: string
        assignee_id: number
        example: number
        created_at: datetime
        updated_at: datetime
    }
```

Sources: [backend/examples/serializers.py:20-26](), [frontend/domain/models/example/example.ts:1-5](), [frontend/services/application/example/exampleData.ts:14]()

### API Endpoints

The assignment system provides the following API endpoints:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/projects/{projectId}/assignments` | POST | Assign a single example to a user |
| `/projects/{projectId}/assignments/{assignmentId}` | DELETE | Remove a specific assignment |
| `/projects/{projectId}/assignments/bulk_assign` | POST | Bulk assign examples using a strategy |
| `/projects/{projectId}/assignments/reset` | DELETE | Remove all assignments in a project |

Sources: [frontend/repositories/example/apiAssignmentRepository.ts:1-28]()

### Component Structure

#### Diagram: Assignment-related Components

```mermaid
graph TD
    DatasetPage["pages/projects/_id/dataset/index.vue"]
    ActionMenu["components/example/ActionMenu.vue"] 
    FormAssignment["components/example/FormAssignment.vue"]
    FormResetAssignment["components/example/FormResetAssignment.vue"]
    
    DocumentList["components/example/DocumentList.vue"]
    ImageList["components/example/ImageList.vue"]
    AudioList["components/example/AudioList.vue"]
    
    ApiAssignment["repositories/example/apiAssignmentRepository.ts"]
    ApiMember["repositories/member/apiMemberRepository.ts"]
    
    DatasetPage -->|"imports"| ActionMenu
    DatasetPage -->|"imports"| FormAssignment
    DatasetPage -->|"imports"| FormResetAssignment
    DatasetPage -->|"conditionally renders"| DocumentList
    DatasetPage -->|"conditionally renders"| ImageList
    DatasetPage -->|"conditionally renders"| AudioList
    
    DatasetPage -->|"uses"| ApiAssignment
    FormAssignment -->|"uses"| ApiAssignment
    FormAssignment -->|"uses"| ApiMember
```

Sources: [frontend/pages/projects/_id/dataset/index.vue:87-116](), [frontend/plugins/repositories.ts:44]()

## User Interface Elements

### Assignment Dialog

The assignment dialog provides options for:
- Selecting one of the three assignment strategies
- Allocating workload weights to each project member using sliders
- Executing the assignment process

The dialog enforces validation to ensure that for weighted strategies, the total weight equals 100%.

Sources: [frontend/components/example/FormAssignment.vue:1-138]()

### Dataset List View

The dataset view displays the assignment status for each example:
- Text examples are shown in `DocumentList.vue`
- Image examples are shown in `ImageList.vue`
- Audio examples are shown in `AudioList.vue`

Each list component includes an assignee column (for project administrators) that shows currently assigned members and allows for direct assignment changes.

Sources: [frontend/components/example/DocumentList.vue:1-224](), [frontend/components/example/ImageList.vue:1-232](), [frontend/components/example/AudioList.vue:1-228]()

### Filtering by Assignee

Examples can be filtered by assignee using the search box with the syntax `assignee:username`. This allows users to quickly view all examples assigned to a specific team member.

Sources: [frontend/components/example/DocumentList.vue:23-30](), [frontend/repositories/example/apiDocumentRepository.ts:37-45]()

## Access Control

Only project administrators can access the assignment functionality. Regular members cannot see the assignment UI elements or perform assignment operations.

Sources: [frontend/pages/projects/_id/dataset/index.vue:3-44](), [frontend/middleware/check-admin.js:1-18]()

## Best Practices

1. **Balanced Workload**: When using weighted strategies, distribute work according to team members' availability and expertise
2. **Regular Monitoring**: Check assignment progress regularly to identify bottlenecks
3. **Clear Guidelines**: Provide clear annotation guidelines before assigning examples
4. **Incremental Assignment**: For large datasets, consider assigning examples in batches rather than all at once
5. **Filter by Assignee**: Use the search functionality to check which examples are assigned to specific members

---

# Page: Annotation Interfaces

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

# Page: Text Classification

# Text Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/auto_labeling/pipeline/labels.py](backend/auto_labeling/pipeline/labels.py)
- [backend/labels/__init__.py](backend/labels/__init__.py)
- [backend/labels/admin.py](backend/labels/admin.py)
- [backend/labels/apps.py](backend/labels/apps.py)
- [backend/labels/managers.py](backend/labels/managers.py)
- [backend/labels/migrations/0002_rename_annotationrelations_relation.py](backend/labels/migrations/0002_rename_annotationrelations_relation.py)
- [backend/labels/migrations/0006_rename_relation_relationold.py](backend/labels/migrations/0006_rename_relation_relationold.py)
- [backend/labels/migrations/0010_rename_relationnew_relation.py](backend/labels/migrations/0010_rename_relationnew_relation.py)
- [backend/labels/migrations/0015_create_boundingbox_table.py](backend/labels/migrations/0015_create_boundingbox_table.py)
- [backend/labels/migrations/0016_segmentation.py](backend/labels/migrations/0016_segmentation.py)
- [backend/labels/migrations/__init__.py](backend/labels/migrations/__init__.py)
- [backend/labels/models.py](backend/labels/models.py)
- [backend/labels/permissions.py](backend/labels/permissions.py)
- [backend/labels/serializers.py](backend/labels/serializers.py)
- [backend/labels/tests/test_bbox.py](backend/labels/tests/test_bbox.py)
- [backend/labels/urls.py](backend/labels/urls.py)
- [backend/labels/views.py](backend/labels/views.py)
- [backend/metrics/urls.py](backend/metrics/urls.py)
- [backend/metrics/views.py](backend/metrics/views.py)
- [frontend/composables/useExampleItem.ts](frontend/composables/useExampleItem.ts)
- [frontend/composables/useTeacherList.ts](frontend/composables/useTeacherList.ts)
- [frontend/composables/useTextLabel.ts](frontend/composables/useTextLabel.ts)
- [frontend/pages/projects/_id/image-captioning/index.vue](frontend/pages/projects/_id/image-captioning/index.vue)
- [frontend/pages/projects/_id/image-classification/index.vue](frontend/pages/projects/_id/image-classification/index.vue)
- [frontend/pages/projects/_id/intent-detection-and-slot-filling/index.vue](frontend/pages/projects/_id/intent-detection-and-slot-filling/index.vue)
- [frontend/pages/projects/_id/object-detection/index.vue](frontend/pages/projects/_id/object-detection/index.vue)
- [frontend/pages/projects/_id/segmentation/index.vue](frontend/pages/projects/_id/segmentation/index.vue)
- [frontend/pages/projects/_id/sequence-labeling/index.vue](frontend/pages/projects/_id/sequence-labeling/index.vue)
- [frontend/pages/projects/_id/sequence-to-sequence/index.vue](frontend/pages/projects/_id/sequence-to-sequence/index.vue)
- [frontend/pages/projects/_id/speech-to-text/index.vue](frontend/pages/projects/_id/speech-to-text/index.vue)
- [frontend/pages/projects/_id/text-classification/index.vue](frontend/pages/projects/_id/text-classification/index.vue)

</details>



This document provides a detailed overview of Doccano's text classification system, which enables users to assign category labels to text examples. For information about sequence labeling (named entity recognition), see [Sequence Labeling](#6.2). For sequence-to-sequence annotation, see [Sequence to Sequence](#6.3).

## 1. Overview

Text classification is one of the core annotation interfaces in Doccano, allowing users to categorize text examples by assigning one or more labels. This functionality is essential for creating training data for document classification, sentiment analysis, topic modeling, and other similar tasks.

```mermaid
graph LR
    User["User"] --> Interface["Text Classification Interface"]
    Interface --> Backend["Backend API"]
    Backend --> Database["Database"]
    
    subgraph "Frontend"
        Interface
    end
    
    subgraph "Backend"
        Backend
        Database
    end
    
    Interface -- "Display Text" --> User
    Interface -- "Assign Labels" --> Backend
    Backend -- "Store Categories" --> Database
    Database -- "Retrieve Examples" --> Backend
    Backend -- "Send Examples" --> Interface
```

Sources: 
- [frontend/pages/projects/_id/text-classification/index.vue]()
- [backend/labels/models.py]()
- [backend/labels/views.py]()

## 2. Interface and Functionality

The text classification interface consists of several key components that allow users to efficiently annotate text examples.

### 2.1 Interface Layout

```mermaid
graph TB
    subgraph "Text Classification Interface"
        Header["Header Toolbar"]
        Content["Content Area"]
        Sidebar["Sidebar"]
        
        Header --> Controls["Project Controls"]
        Header --> AutoLabel["Auto-Labeling Toggle"]
        Header --> Guidelines["Project Guidelines"]
        Header --> LabelSwitch["Label Display Switch"]
        
        Content --> Labels["Label Selection Area"]
        Content --> Text["Text Content Display"]
        
        Sidebar --> Progress["Annotation Progress"]
        Sidebar --> Metadata["Example Metadata"]
    end
```

Sources:
- [frontend/pages/projects/_id/text-classification/index.vue:1-42]()

### 2.2 Label Assignment

Users can assign labels to text examples in two different ways, which can be toggled using the label switch button in the toolbar:

1. **Label Group** - Shows labels as a group of buttons
2. **Label Select** - Shows labels in a dropdown selector

For projects configured with single-class classification, selecting a new label will replace the current label. For multi-class classification, users can select multiple labels for the same example.

Labels can be assigned by:
- Clicking on the label in the interface
- Using keyboard shortcuts (number keys corresponding to labels)

```mermaid
sequenceDiagram
    participant User
    participant Interface as "Text Classification Interface"
    participant API as "Backend API"
    participant DB as "Database"
    
    User->>Interface: View text example
    Interface->>API: Request example and existing annotations
    API->>DB: Query example and categories
    DB->>API: Return data
    API->>Interface: Display example with current labels
    
    User->>Interface: Click on label or use shortcut key
    Interface->>API: Send category creation request
    API->>DB: Store new category
    DB->>API: Confirm storage
    API->>Interface: Update display with new label
    
    Note over Interface: For single-class projects, previous label is removed
```

Sources:
- [frontend/pages/projects/_id/text-classification/index.vue:19-34]()
- [frontend/composables/useTeacherList.ts:18-26]()
- [backend/labels/views.py:80-93]()

## 3. System Architecture

### 3.1 Data Model

The text classification system relies on the following database models:

```mermaid
erDiagram
    Example ||--o{ Category : "has"
    CategoryType ||--o{ Category : "defines"
    User ||--o{ Category : "creates"
    
    Example {
        int id
        string text
        Project project
        bool is_confirmed
    }
    
    Category {
        int id
        UUID uuid
        float prob
        bool manual
        datetime created_at
        datetime updated_at
    }
    
    CategoryType {
        int id
        string text
        string background_color
        Project project
    }
    
    User {
        int id
        string username
    }
```

The `Category` model is a subclass of the abstract `Label` model and represents a text classification annotation. It links an example with a category type (label definition) and the user who created it.

Sources:
- [backend/labels/models.py:20-41]()

### 3.2 API Endpoints

The text classification system uses the following API endpoints:

| Endpoint | HTTP Method | Description |
|----------|-------------|-------------|
| `/projects/{project_id}/examples/{example_id}/categories` | GET | List all categories for an example |
| `/projects/{project_id}/examples/{example_id}/categories` | POST | Create a new category |
| `/projects/{project_id}/examples/{example_id}/categories` | DELETE | Delete all categories for an example |
| `/projects/{project_id}/examples/{example_id}/categories/{annotation_id}` | GET | Get a specific category |
| `/projects/{project_id}/examples/{example_id}/categories/{annotation_id}` | PUT | Update a category |
| `/projects/{project_id}/examples/{example_id}/categories/{annotation_id}` | DELETE | Delete a category |

Sources:
- [backend/labels/urls.py:25-30]()
- [backend/labels/views.py:80-93]()

### 3.3 Frontend Components

```mermaid
graph TD
    Root["Text Classification Page Component"]
    Layout["LayoutText Component"]
    Toolbar["ToolbarLaptop/ToolbarMobile"]
    LabelComponent["LabelGroup/LabelSelect Component"]
    Progress["AnnotationProgress Component"]
    Metadata["ListMetadata Component"]
    
    Root --> Layout
    Layout --> Toolbar
    Layout --> LabelComponent
    Layout --> Progress
    Layout --> Metadata
    
    subgraph "Composables (Hooks)"
        ExampleItem["useExampleItem"]
        TeacherList["useTeacherList"]
        LabelList["useLabelList"]
        ProjectItem["useProjectItem"]
    end
    
    Root --> ExampleItem
    Root --> TeacherList
    Root --> LabelList
    Root --> ProjectItem
```

Sources:
- [frontend/pages/projects/_id/text-classification/index.vue:44-134]()

## 4. Project Configuration

### 4.1 Single-Class vs. Multi-Class Classification

Doccano supports two types of text classification:

1. **Single-Class Classification** (Exclusive Categories): Each example can have only one label assigned to it. When a user selects a new label, any previously assigned label is removed.

2. **Multi-Class Classification**: Each example can have multiple labels assigned to it.

This setting is defined by the `singleClassClassification` property in the project configuration.

```mermaid
graph TD
    Project["Project Configuration"]
    Project -- "singleClassClassification: true" --> SingleClass["Single-Class Mode"]
    Project -- "singleClassClassification: false" --> MultiClass["Multi-Class Mode"]
    
    SingleClass --> OneLabel["One label per example"]
    MultiClass --> ManyLabels["Multiple labels per example"]
```

Sources:
- [frontend/pages/projects/_id/text-classification/index.vue:28]()
- [backend/labels/views.py:85-88]()

## 5. User Workflow

### 5.1 Basic Annotation Flow

```mermaid
graph LR
    Login["Login to Doccano"] --> SelectProject["Select Project"]
    SelectProject --> AnnotationPage["Open Text Classification Page"]
    AnnotationPage --> ViewExample["View Example Text"]
    ViewExample --> AssignLabels["Assign Label(s)"]
    AssignLabels --> MarkReviewed["Mark as Reviewed"]
    MarkReviewed --> NextExample["Navigate to Next Example"]
    NextExample --> ViewExample
```

Sources:
- [frontend/pages/projects/_id/text-classification/index.vue]()

### 5.2 Annotation Actions

Users can perform the following actions when annotating:

| Action | Description | Implementation |
|--------|-------------|----------------|
| Assign Label | Assign a category to the current example | Click on label button or press corresponding number key |
| Remove Label | Remove a previously assigned category | Click on assigned label or press corresponding number key again |
| Clear All Labels | Remove all categories from the current example | Click "Clear" button in toolbar |
| Mark as Reviewed | Mark the current example as reviewed | Click "Confirm" button in toolbar |
| Navigate | Move to previous/next examples | Use pagination controls |
| View Guidelines | View project annotation guidelines | Click "Guideline" button in toolbar |
| Toggle Auto-Labeling | Enable/disable automatic labeling | Toggle "Auto Labeling" switch in toolbar |

Sources:
- [frontend/pages/projects/_id/text-classification/index.vue:4-14]()
- [frontend/pages/projects/_id/text-classification/index.vue:19-32]()

## 6. Advanced Features

### 6.1 Keyboard Shortcuts

Keyboard shortcuts are available for efficient annotation:

- Number keys (1, 2, 3, etc.) correspond to labels in order
- Pressing a number key toggles the corresponding label (adds if not present, removes if present)

The shortcut mappings are dynamically generated based on the available labels for the project.

Sources:
- [frontend/pages/projects/_id/text-classification/index.vue:20-21]()
- [frontend/composables/useLabelList.ts]()

### 6.2 Auto-Labeling

Auto-labeling allows Doccano to automatically apply labels to examples using external services or pre-trained models. This feature can be enabled from the annotation interface.

When auto-labeling is enabled:
1. Example is sent to the auto-labeling service configured for the project
2. Service analyzes the text and returns predicted labels
3. Predicted labels are applied to the example
4. User can review and modify the auto-generated labels

Sources:
- [frontend/pages/projects/_id/text-classification/index.vue:5-6]()
- [frontend/pages/projects/_id/text-classification/index.vue:98-102]()
- [frontend/composables/useTeacherList.ts:29-34]()

### 6.3 Annotation Progress Tracking

The system tracks annotation progress for individual users and displays it in the sidebar. This helps users monitor their progress and project administrators track overall project completion.

The progress information includes:
- Total number of examples in the project
- Number of examples completed by the current user
- Number of examples remaining

Sources:
- [frontend/pages/projects/_id/text-classification/index.vue:38]()
- [frontend/composables/useExampleItem.ts:35-37]()
- [backend/metrics/views.py:16-28]()

## 7. Implementation Details

### 7.1 Category Model

The `Category` model is defined in [backend/labels/models.py:34-40]() and extends the abstract `Label` model. It has the following key characteristics:

- Each category links an example with a category type (label)
- Categories are associated with the user who created them
- For single-class projects, the system ensures only one category exists per example per user
- For collaborative projects, annotations from all users are visible to everyone

The database enforces uniqueness constraints to prevent duplicate categories.

### 7.2 Frontend State Management

The text classification interface uses Vue.js composition API with several composable functions:

- `useExampleItem`: Manages the current example, navigation, and confirmation
- `useTeacherList`: Manages the annotation labels (categories)
- `useLabelList`: Manages the available label types
- `useProjectItem`: Manages project configuration

This modular approach separates concerns and makes the code more maintainable.

Sources:
- [frontend/pages/projects/_id/text-classification/index.vue:76-133]()
- [frontend/composables/useTeacherList.ts]()
- [frontend/composables/useExampleItem.ts]()

## 8. Comparison with Other Annotation Types

Text classification is one of several annotation types supported by Doccano. Here's how it compares to other types:

| Annotation Type | Purpose | Data Structure | Related Page |
|-----------------|---------|----------------|--------------|
| Text Classification | Categorize entire text examples | Category linked to Example | This page |
| Sequence Labeling | Tag spans of text with labels | Span with start/end offsets | [Sequence Labeling](#6.2) |
| Sequence to Sequence | Generate text based on input text | Text label with free-form text | [Sequence to Sequence](#6.3) |
| Image Classification | Categorize images | Category linked to Example | [Image Annotation](#6.4) |

Sources:
- [backend/labels/models.py:34-40]() (Category)
- [backend/labels/models.py:43-93]() (Span)
- [backend/labels/models.py:96-105]() (TextLabel)

---

# Page: Sequence Labeling

# Sequence Labeling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/auto_labeling/pipeline/labels.py](backend/auto_labeling/pipeline/labels.py)
- [backend/labels/__init__.py](backend/labels/__init__.py)
- [backend/labels/admin.py](backend/labels/admin.py)
- [backend/labels/apps.py](backend/labels/apps.py)
- [backend/labels/managers.py](backend/labels/managers.py)
- [backend/labels/migrations/0002_rename_annotationrelations_relation.py](backend/labels/migrations/0002_rename_annotationrelations_relation.py)
- [backend/labels/migrations/0006_rename_relation_relationold.py](backend/labels/migrations/0006_rename_relation_relationold.py)
- [backend/labels/migrations/0010_rename_relationnew_relation.py](backend/labels/migrations/0010_rename_relationnew_relation.py)
- [backend/labels/migrations/0015_create_boundingbox_table.py](backend/labels/migrations/0015_create_boundingbox_table.py)
- [backend/labels/migrations/0016_segmentation.py](backend/labels/migrations/0016_segmentation.py)
- [backend/labels/migrations/__init__.py](backend/labels/migrations/__init__.py)
- [backend/labels/models.py](backend/labels/models.py)
- [backend/labels/permissions.py](backend/labels/permissions.py)
- [backend/labels/serializers.py](backend/labels/serializers.py)
- [backend/labels/tests/test_bbox.py](backend/labels/tests/test_bbox.py)
- [backend/labels/urls.py](backend/labels/urls.py)
- [backend/labels/views.py](backend/labels/views.py)
- [backend/metrics/urls.py](backend/metrics/urls.py)
- [backend/metrics/views.py](backend/metrics/views.py)
- [frontend/composables/useExampleItem.ts](frontend/composables/useExampleItem.ts)
- [frontend/composables/useTeacherList.ts](frontend/composables/useTeacherList.ts)
- [frontend/composables/useTextLabel.ts](frontend/composables/useTextLabel.ts)
- [frontend/pages/projects/_id/image-captioning/index.vue](frontend/pages/projects/_id/image-captioning/index.vue)
- [frontend/pages/projects/_id/image-classification/index.vue](frontend/pages/projects/_id/image-classification/index.vue)
- [frontend/pages/projects/_id/intent-detection-and-slot-filling/index.vue](frontend/pages/projects/_id/intent-detection-and-slot-filling/index.vue)
- [frontend/pages/projects/_id/object-detection/index.vue](frontend/pages/projects/_id/object-detection/index.vue)
- [frontend/pages/projects/_id/segmentation/index.vue](frontend/pages/projects/_id/segmentation/index.vue)
- [frontend/pages/projects/_id/sequence-labeling/index.vue](frontend/pages/projects/_id/sequence-labeling/index.vue)
- [frontend/pages/projects/_id/sequence-to-sequence/index.vue](frontend/pages/projects/_id/sequence-to-sequence/index.vue)
- [frontend/pages/projects/_id/speech-to-text/index.vue](frontend/pages/projects/_id/speech-to-text/index.vue)
- [frontend/pages/projects/_id/text-classification/index.vue](frontend/pages/projects/_id/text-classification/index.vue)

</details>



## Introduction

Sequence Labeling is one of the core annotation interfaces in Doccano that enables users to mark spans of text with predefined labels. This functionality is essential for a variety of natural language processing (NLP) tasks including Named Entity Recognition (NER), part-of-speech tagging, chunking, and other tasks that require identifying and categorizing specific segments within text.

This page provides technical documentation on how the Sequence Labeling system is implemented in Doccano, covering both frontend and backend components as well as data flow between them. For information about other annotation interfaces like Text Classification, see [Text Classification](#6.1) or [Sequence to Sequence](#6.3).

Sources: [frontend/pages/projects/_id/sequence-labeling/index.vue:1-310]()

## System Architecture Overview

The sequence labeling system consists of several interconnected components that enable the annotation workflow. The following diagram illustrates the high-level architecture:

```mermaid
graph TB
    subgraph "User Interface Layer"
        UI["Sequence Labeling Interface"]
        EE["EntityEditor Component"]
        LS["Label Selection"]
    end
    
    subgraph "Frontend Logic"
        FL["Frontend Controller<br/>(Vue.js)"]
        RM["Relation Mode"]
        KB["Keyboard Shortcuts"]
    end
    
    subgraph "API Layer"
        API["REST API"]
        SL["SpanListAPI"]
        SD["SpanDetailAPI"]
        RL["RelationList"]
        RD["RelationDetail"]
    end
    
    subgraph "Data Layer"
        DM["Data Models"]
        SM["Span Model"]
        RM2["Relation Model"]
        LT["Label Types"]
    end

    UI --> EE
    UI --> LS
    EE --> FL
    LS --> FL
    FL --> RM
    FL --> KB
    FL --> API
    API --> SL
    API --> SD
    API --> RL
    API --> RD
    SL --> SM
    SD --> SM
    RL --> RM2
    RD --> RM2
    LT --> SM
    LT --> RM2
```

Sources: [frontend/pages/projects/_id/sequence-labeling/index.vue:1-310](), [backend/labels/views.py:1-144](), [backend/labels/models.py:1-156]()

## Core Data Models

The Sequence Labeling system is built around two primary data models: Span and Relation.

### Span Model

The Span model represents a segment of text with a start and end offset and an assigned label:

```mermaid
classDiagram
    class Label {
        +uuid: UUID
        +prob: float
        +manual: boolean
        +user: ForeignKey
        +created_at: datetime
        +updated_at: datetime
    }
    
    class Span {
        +example: ForeignKey
        +label: ForeignKey
        +start_offset: integer
        +end_offset: integer
        +validate_unique()
        +is_overlapping(Span): boolean
    }
    
    Label <|-- Span
```

The Span model includes validation logic to prevent overlapping annotations if the project configuration doesn't allow it.

Sources: [backend/labels/models.py:43-94]()

### Relation Model

The Relation model represents relationships between two spans:

```mermaid
classDiagram
    class Label {
        +uuid: UUID
        +prob: float
        +manual: boolean
        +user: ForeignKey
        +created_at: datetime
        +updated_at: datetime
    }
    
    class Relation {
        +from_id: ForeignKey(Span)
        +to_id: ForeignKey(Span)
        +type: ForeignKey(RelationType)
        +example: ForeignKey
    }
    
    Label <|-- Relation
```

Relations enable annotators to mark connections between entities, which is useful for tasks like dependency parsing or relationship extraction.

Sources: [backend/labels/models.py:108-131]()

## Frontend Implementation

The Sequence Labeling interface is implemented as a Vue.js component with several key features.

### User Interface Components

The main interface consists of:

1. A toolbar with options for navigating documents, confirming annotations, and clearing labels
2. The main annotation area with the EntityEditor component
3. A sidebar with label selection and annotation progress

```mermaid
graph TD
    subgraph "Sequence Labeling Page"
        HL["Header/Toolbar"]
        CA["Content Area"]
        SB["Sidebar"]
        
        subgraph "Toolbar Components"
            TL["ToolbarLaptop"]
            TM["ToolbarMobile"]
            AC["Auto Labeling Toggle"]
            CR["Confirm Review Button"]
            CL["Clear Labels Button"]
        end
        
        subgraph "Content Area Components"
            EE["EntityEditor"]
            TB["Text Body"]
        end
        
        subgraph "Sidebar Components"
            AP["AnnotationProgress"]
            LT["Label Types"]
            RM["Relation Mode Toggle"]
            MD["Metadata"]
        end
    end
    
    HL --> TL
    HL --> TM
    TL --> AC
    TL --> CR
    TL --> CL
    CA --> EE
    EE --> TB
    SB --> AP
    SB --> LT
    SB --> RM
    SB --> MD
```

Sources: [frontend/pages/projects/_id/sequence-labeling/index.vue:1-86]()

### Core Frontend Logic

The Sequence Labeling page implements the following key methods:

| Method | Purpose |
|--------|---------|
| `addSpan` | Creates a new span annotation |
| `updateSpan` | Updates an existing span annotation |
| `deleteSpan` | Removes a span annotation |
| `addRelation` | Creates a relationship between two spans |
| `updateRelation` | Updates an existing relation |
| `deleteRelation` | Removes a relation |
| `autoLabel` | Triggers automatic labeling of text |
| `clear` | Removes all annotations from the current document |
| `confirm` | Marks the current document as reviewed |

Sources: [frontend/pages/projects/_id/sequence-labeling/index.vue:211-308]()

### Label Selection and Keyboard Shortcuts

The interface provides a chip group for selecting labels, with optional keyboard shortcuts for faster annotation:

```javascript
shortKeys() {
  return Object.fromEntries(this.spanTypes.map((item) => [item.id, [item.suffixKey]]))
}
```

This enables annotators to quickly assign labels by pressing the corresponding key.

Sources: [frontend/pages/projects/_id/sequence-labeling/index.vue:153-155]()

## Backend Implementation

The backend provides the API endpoints and logic for managing span and relation annotations.

### API Endpoints

The following table shows the primary API endpoints for sequence labeling:

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/projects/:project_id/examples/:example_id/spans` | GET | List all spans for an example |
| `/projects/:project_id/examples/:example_id/spans` | POST | Create a new span |
| `/projects/:project_id/examples/:example_id/spans/:annotation_id` | GET | Retrieve a specific span |
| `/projects/:project_id/examples/:example_id/spans/:annotation_id` | PUT | Update a span |
| `/projects/:project_id/examples/:example_id/spans/:annotation_id` | DELETE | Delete a span |
| `/projects/:project_id/examples/:example_id/relations` | GET | List all relations |
| `/projects/:project_id/examples/:example_id/relations` | POST | Create a new relation |
| `/projects/:project_id/examples/:example_id/relations/:annotation_id` | GET | Retrieve a specific relation |
| `/projects/:project_id/examples/:example_id/relations/:annotation_id` | PUT | Update a relation |
| `/projects/:project_id/examples/:example_id/relations/:annotation_id` | DELETE | Delete a relation |

Sources: [backend/labels/urls.py:1-51](), [backend/labels/views.py:96-105](), [backend/labels/views.py:116-124]()

### Validation Logic

The Span model includes validation to ensure that annotations adhere to project rules:

```python
def validate_unique(self, exclude=None):
    allow_overlapping = getattr(self.example.project, "allow_overlapping", False)
    is_collaborative = self.example.project.collaborative_annotation
    if allow_overlapping:
        super().validate_unique(exclude=exclude)
        return

    overlapping_span = (
        Span.objects.exclude(id=self.id)
        .filter(example=self.example)
        .filter(
            models.Q(start_offset__gte=self.start_offset, start_offset__lt=self.end_offset)
            | models.Q(end_offset__gt=self.start_offset, end_offset__lte=self.end_offset)
            | models.Q(start_offset__lte=self.start_offset, end_offset__gte=self.end_offset)
        )
    )
    if is_collaborative:
        if overlapping_span.exists():
            raise ValidationError("This overlapping is not allowed in this project.")
    else:
        if overlapping_span.filter(user=self.user).exists():
            raise ValidationError("This overlapping is not allowed in this project.")
```

This logic prevents overlapping spans if the project doesn't allow them, with different rules for collaborative and individual annotation modes.

Sources: [backend/labels/models.py:54-76]()

## Annotation Workflow

The typical annotation workflow in the Sequence Labeling interface is illustrated in the following sequence diagram:

```mermaid
sequenceDiagram
    participant User
    participant UI as "Sequence Labeling UI"
    participant API as "Backend API"
    participant DB as "Database"
    
    User->>UI: Select text span
    User->>UI: Choose label
    UI->>API: POST /spans (create span)
    API->>DB: Save span
    DB-->>API: Confirmation
    API-->>UI: Span created
    UI-->>User: Visual feedback (highlighted span)
    
    alt Create Relation (if enabled)
        User->>UI: Select source span
        User->>UI: Select target span
        User->>UI: Choose relation type
        UI->>API: POST /relations (create relation)
        API->>DB: Save relation
        DB-->>API: Confirmation
        API-->>UI: Relation created
        UI-->>User: Visual feedback (arrow between spans)
    end
    
    User->>UI: Click "Confirm" button
    UI->>API: POST /examples/:id/states (confirm document)
    API->>DB: Update document state
    DB-->>API: Confirmation
    API-->>UI: Document confirmed
    UI-->>User: Navigate to next document
```

Sources: [frontend/pages/projects/_id/sequence-labeling/index.vue:211-294]()

## Auto-Labeling Integration

The Sequence Labeling interface includes integration with Doccano's auto-labeling system, which can automatically generate span annotations based on external NLP services or ML models.

Auto-labeling is triggered through the UI toggle and is implemented in the `autoLabel` method:

```javascript
async autoLabel(docId) {
  try {
    await this.$services.sequenceLabeling.autoLabel(this.projectId, docId)
  } catch (e) {
    console.log(e.response.data.detail)
  }
}
```

When enabled, auto-labeling is applied when a document is first loaded, helping to speed up the annotation process.

Sources: [frontend/pages/projects/_id/sequence-labeling/index.vue:287-293](), [backend/auto_labeling/pipeline/labels.py:43-45]()

## Relation Between Components

The following diagram illustrates how the key components of the Sequence Labeling system interact:

```mermaid
graph TD
    subgraph "Frontend"
        SLP["SequenceLabelingPage"]
        EEC["EntityEditor Component"]
        LSC["LabelSelection Component"]
        
        SLP --> EEC
        SLP --> LSC
    end
    
    subgraph "API Services"
        SLS["sequenceLabeling Service"]
        STS["spanType Service"]
        RTS["relationType Service"]
        EXS["example Service"]
        
        SLP --> SLS
        SLP --> STS
        SLP --> RTS
        SLP --> EXS
    end
    
    subgraph "Backend Views"
        SLV["SpanListAPI"]
        SDV["SpanDetailAPI"]
        RLV["RelationList"]
        RDV["RelationDetail"]
        
        SLS --> SLV
        SLS --> SDV
        SLS --> RLV
        SLS --> RDV
    end
    
    subgraph "Models"
        SM["Span Model"]
        RM["Relation Model"]
        STM["SpanType Model"]
        RTM["RelationType Model"]
        
        SLV --> SM
        SDV --> SM
        RLV --> RM
        RDV --> RM
        STS --> STM
        RTS --> RTM
    end
```

Sources: [frontend/pages/projects/_id/sequence-labeling/index.vue:1-310](), [backend/labels/views.py:96-124](), [backend/labels/models.py:43-131]()

## Configuration Options

The Sequence Labeling interface supports several configuration options at the project level:

| Option | Description | Default |
|--------|-------------|---------|
| `allowOverlappingSpans` | Whether overlapping spans are allowed | `false` |
| `useRelation` | Whether relations between spans are enabled | `false` |
| `enableGraphemeMode` | Whether to use grapheme-level tokenization | `false` |
| `collaborative_annotation` | Whether multiple users can annotate the same document | Depends on project |

These options can be configured when creating or editing a project.

Sources: [frontend/pages/projects/_id/sequence-labeling/index.vue:27-30](), [backend/labels/models.py:55]()

## Metrics and Progress Tracking

The system keeps track of annotation progress, which is displayed in the sidebar:

```javascript
async updateProgress() {
  this.progress = await this.$repositories.metrics.fetchMyProgress(this.projectId)
}
```

This allows users to monitor their progress and project administrators to track overall project completion.

Sources: [frontend/pages/projects/_id/sequence-labeling/index.vue:295-297](), [backend/metrics/views.py:16-28]()

## Conclusion

The Sequence Labeling system in Doccano provides a comprehensive solution for annotating spans of text with predefined labels and establishing relationships between them. Its flexible architecture supports various NLP tasks while offering configuration options to adapt to specific project requirements.

The system integrates with other Doccano components like auto-labeling and metrics tracking to create an efficient annotation workflow.

---

# Page: Sequence to Sequence

# Sequence to Sequence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/auto_labeling/pipeline/labels.py](backend/auto_labeling/pipeline/labels.py)
- [backend/labels/__init__.py](backend/labels/__init__.py)
- [backend/labels/admin.py](backend/labels/admin.py)
- [backend/labels/apps.py](backend/labels/apps.py)
- [backend/labels/managers.py](backend/labels/managers.py)
- [backend/labels/migrations/0002_rename_annotationrelations_relation.py](backend/labels/migrations/0002_rename_annotationrelations_relation.py)
- [backend/labels/migrations/0006_rename_relation_relationold.py](backend/labels/migrations/0006_rename_relation_relationold.py)
- [backend/labels/migrations/0010_rename_relationnew_relation.py](backend/labels/migrations/0010_rename_relationnew_relation.py)
- [backend/labels/migrations/0015_create_boundingbox_table.py](backend/labels/migrations/0015_create_boundingbox_table.py)
- [backend/labels/migrations/0016_segmentation.py](backend/labels/migrations/0016_segmentation.py)
- [backend/labels/migrations/__init__.py](backend/labels/migrations/__init__.py)
- [backend/labels/models.py](backend/labels/models.py)
- [backend/labels/permissions.py](backend/labels/permissions.py)
- [backend/labels/serializers.py](backend/labels/serializers.py)
- [backend/labels/tests/test_bbox.py](backend/labels/tests/test_bbox.py)
- [backend/labels/urls.py](backend/labels/urls.py)
- [backend/labels/views.py](backend/labels/views.py)
- [backend/metrics/urls.py](backend/metrics/urls.py)
- [backend/metrics/views.py](backend/metrics/views.py)
- [frontend/composables/useExampleItem.ts](frontend/composables/useExampleItem.ts)
- [frontend/composables/useTeacherList.ts](frontend/composables/useTeacherList.ts)
- [frontend/composables/useTextLabel.ts](frontend/composables/useTextLabel.ts)
- [frontend/pages/projects/_id/image-captioning/index.vue](frontend/pages/projects/_id/image-captioning/index.vue)
- [frontend/pages/projects/_id/image-classification/index.vue](frontend/pages/projects/_id/image-classification/index.vue)
- [frontend/pages/projects/_id/intent-detection-and-slot-filling/index.vue](frontend/pages/projects/_id/intent-detection-and-slot-filling/index.vue)
- [frontend/pages/projects/_id/object-detection/index.vue](frontend/pages/projects/_id/object-detection/index.vue)
- [frontend/pages/projects/_id/segmentation/index.vue](frontend/pages/projects/_id/segmentation/index.vue)
- [frontend/pages/projects/_id/sequence-labeling/index.vue](frontend/pages/projects/_id/sequence-labeling/index.vue)
- [frontend/pages/projects/_id/sequence-to-sequence/index.vue](frontend/pages/projects/_id/sequence-to-sequence/index.vue)
- [frontend/pages/projects/_id/speech-to-text/index.vue](frontend/pages/projects/_id/speech-to-text/index.vue)
- [frontend/pages/projects/_id/text-classification/index.vue](frontend/pages/projects/_id/text-classification/index.vue)

</details>



Sequence to Sequence (Seq2Seq) is an annotation interface in Doccano that enables users to create target text outputs for given source inputs. This task type is commonly used for machine translation, text summarization, paraphrasing, and question answering systems. Unlike [Text Classification](#6.1) or [Sequence Labeling](#6.2), which focus on categorizing text or labeling spans within text, Seq2Seq allows annotators to generate entirely new text content as annotations.

## Overview

The Seq2Seq annotation interface allows users to:
- View source text examples
- Create multiple text annotations per example
- Edit existing annotations
- Delete annotations
- Support auto-labeling functionality
- Track annotation progress

```mermaid
flowchart TD
    subgraph "Sequence to Sequence Annotation Process"
        A["View Source Text"] --> B["Create Text Annotation"]
        B --> C["Save Annotation to Database"]
        C --> D["Edit or Delete Annotation"]
        A --> E["Enable Auto-Labeling"]
        E --> F["Review Auto-Generated Annotations"]
        F --> D
        D --> G["Mark Example as Confirmed"]
    end
```

Sources: [frontend/pages/projects/_id/sequence-to-sequence/index.vue:1-115]()

## Implementation Architecture

The Seq2Seq feature consists of frontend and backend components working together to provide annotation capabilities.

```mermaid
graph TB
    subgraph "Frontend Components"
        seqPage["Sequence-to-Sequence Page"]
        seqBox["Seq2seqBox Component"]
        toolbar["Toolbar Component"]
        progress["Progress Component"]
    end
    
    subgraph "Composition API"
        textLabel["useTextLabel"]
        exampleItem["useExampleItem"]
        projectItem["useProjectItem"]
    end
    
    subgraph "Backend API"
        textLabelAPI["TextLabelListAPI/DetailAPI"]
        textLabelModel["TextLabel Model"]
        exampleModel["Example Model"]
    end
    
    seqPage --> seqBox
    seqPage --> toolbar
    seqPage --> progress
    
    seqPage --> textLabel
    seqPage --> exampleItem
    seqPage --> projectItem
    
    textLabel --> textLabelAPI
    textLabelAPI --> textLabelModel
    textLabelModel --> exampleModel
```

Sources: 
- [frontend/pages/projects/_id/sequence-to-sequence/index.vue:35-116]()
- [backend/labels/models.py:96-106]()
- [backend/labels/views.py:106-113]()

## Data Model

The Seq2Seq annotation data is stored using the `TextLabel` model in the backend. This model is responsible for storing the text annotations created by users.

### TextLabel Model

The `TextLabel` model extends from the base `Label` class and is defined in the backend:

```mermaid
classDiagram
    class Label {
        +uuid: UUID
        +prob: Float
        +manual: Boolean
        +user: ForeignKey
        +created_at: DateTime
        +updated_at: DateTime
    }
    
    class TextLabel {
        +example: ForeignKey
        +text: TextField
        +is_same_text(TextLabel): Boolean
    }
    
    Label <|-- TextLabel
```

Key characteristics:
- Each `TextLabel` is associated with an example and a user
- Contains the annotated text in the `text` field
- Has a unique constraint on the combination of example, user, and text
- Includes a method to check if two text labels have the same content

Sources: 
- [backend/labels/models.py:96-106]()
- [backend/labels/serializers.py:46-61]()

## Frontend Components

The Sequence to Sequence interface is implemented as a Vue.js page with several components.

### Main Page Component

The main page component (`index.vue`) for sequence-to-sequence annotation handles:
- Fetching example data and existing annotations
- Managing the annotation lifecycle (add, update, delete)
- Handling auto-labeling functionality
- Tracking annotation progress

It uses several key components:
- `LayoutText`: Provides the overall layout structure
- `Seq2seqBox`: Main component for creating and editing text annotations
- `ToolbarLaptop`/`ToolbarMobile`: Provides annotation tools and controls
- `AnnotationProgress`: Displays annotation progress statistics

Sources: 
- [frontend/pages/projects/_id/sequence-to-sequence/index.vue:1-122]()

### Composition API Usage

The page uses Vue.js Composition API with several custom composables:

- `useExampleItem`: Manages the current example being annotated
- `useProjectItem`: Handles project-level information and settings
- `useTextLabel`: Provides functionality for working with text annotations

#### useTextLabel Composable

This composable provides the core functionality for managing text annotations:

```mermaid
flowchart LR
    subgraph "useTextLabel Functions"
        A["list()"] --> F["State: labels[]"]
        B["add()"] --> F
        C["update()"] --> F
        D["remove()"] --> F
        E["clear()"] --> F
        G["autoLabel()"] --> F
    end
```

Sources: 
- [frontend/composables/useTextLabel.ts:1-78]()
- [frontend/pages/projects/_id/sequence-to-sequence/index.vue:62-78]()

## API Endpoints

The backend provides REST API endpoints for working with text annotations:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/projects/{project_id}/examples/{example_id}/texts` | GET | List all text annotations for an example |
| `/projects/{project_id}/examples/{example_id}/texts` | POST | Create a new text annotation |
| `/projects/{project_id}/examples/{example_id}/texts` | DELETE | Delete all text annotations for an example |
| `/projects/{project_id}/examples/{example_id}/texts/{annotation_id}` | GET | Get a specific text annotation |
| `/projects/{project_id}/examples/{example_id}/texts/{annotation_id}` | PUT | Update a specific text annotation |
| `/projects/{project_id}/examples/{example_id}/texts/{annotation_id}` | DELETE | Delete a specific text annotation |

These endpoints are implemented by the `TextLabelListAPI` and `TextLabelDetailAPI` classes in the backend.

Sources:
- [backend/labels/urls.py:33-38]()
- [backend/labels/views.py:106-113]()

## User Interface Flow

The sequence-to-sequence annotation interface allows users to view source text and create corresponding target text annotations.

```mermaid
sequenceDiagram
    participant User
    participant UI as "Sequence-to-Sequence UI"
    participant API as "Backend API"
    participant DB as "Database"
    
    User->>UI: Navigate to Seq2Seq project
    UI->>API: Fetch example (getExample)
    API->>DB: Query example data
    DB->>API: Return example
    API->>UI: Display example text
    
    UI->>API: List existing annotations
    API->>DB: Query annotations
    DB->>API: Return annotations
    API->>UI: Display existing annotations
    
    User->>UI: Create new annotation
    UI->>API: POST text annotation
    API->>DB: Store annotation
    DB->>API: Confirm storage
    API->>UI: Update UI with new annotation
    
    User->>UI: Edit existing annotation
    UI->>API: PUT updated annotation
    API->>DB: Update annotation
    DB->>API: Confirm update
    API->>UI: Show updated annotation
    
    User->>UI: Mark example as confirmed
    UI->>API: Confirm example
    API->>DB: Update example status
    DB->>API: Confirm update
    API->>UI: Update progress metrics
```

Sources:
- [frontend/pages/projects/_id/sequence-to-sequence/index.vue:1-122]()
- [frontend/composables/useTextLabel.ts:1-78]()
- [frontend/composables/useExampleItem.ts:1-51]()

## Auto-Labeling Integration

The Sequence to Sequence interface supports auto-labeling, which can automatically generate text annotations using external services or models.

When auto-labeling is enabled:
1. The system sends the example text to the configured auto-labeling service
2. The service returns suggested annotations
3. These annotations are displayed in the interface for review
4. Users can edit, delete, or confirm the automatically generated annotations

The auto-labeling functionality is implemented through:
- Frontend toggle in the toolbar component
- API call to trigger auto-labeling for the current example
- Backend processing using the auto-labeling pipeline

Sources:
- [frontend/pages/projects/_id/sequence-to-sequence/index.vue:4-14]()
- [frontend/pages/projects/_id/sequence-to-sequence/index.vue:93-97]()
- [backend/auto_labeling/pipeline/labels.py:48-58]()

## Related Projects

Sequence to Sequence annotations can be found in similar formats in other project types:
- Image Captioning: Uses the same TextLabel system but for images instead of text
- Speech to Text: Uses TextLabel for transcribing audio to text

Sources:
- [frontend/pages/projects/_id/image-captioning/index.vue:1-134]()
- [frontend/pages/projects/_id/speech-to-text/index.vue:1-123]()

## Permissions and Collaboration

The Sequence to Sequence annotation interface supports both individual and collaborative annotation modes:

- In collaborative mode, all users can see and edit annotations from other users
- In individual mode, users can only see and edit their own annotations

The backend enforces these permission rules through the `CanEditLabel` permission class and the `TextLabelManager`.

Sources:
- [backend/labels/permissions.py:1-15]()
- [backend/labels/managers.py:70-76]()

---

# Page: Image Annotation

# Image Annotation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/auto_labeling/pipeline/labels.py](backend/auto_labeling/pipeline/labels.py)
- [backend/labels/__init__.py](backend/labels/__init__.py)
- [backend/labels/admin.py](backend/labels/admin.py)
- [backend/labels/apps.py](backend/labels/apps.py)
- [backend/labels/managers.py](backend/labels/managers.py)
- [backend/labels/migrations/0002_rename_annotationrelations_relation.py](backend/labels/migrations/0002_rename_annotationrelations_relation.py)
- [backend/labels/migrations/0006_rename_relation_relationold.py](backend/labels/migrations/0006_rename_relation_relationold.py)
- [backend/labels/migrations/0010_rename_relationnew_relation.py](backend/labels/migrations/0010_rename_relationnew_relation.py)
- [backend/labels/migrations/0015_create_boundingbox_table.py](backend/labels/migrations/0015_create_boundingbox_table.py)
- [backend/labels/migrations/0016_segmentation.py](backend/labels/migrations/0016_segmentation.py)
- [backend/labels/migrations/__init__.py](backend/labels/migrations/__init__.py)
- [backend/labels/models.py](backend/labels/models.py)
- [backend/labels/permissions.py](backend/labels/permissions.py)
- [backend/labels/serializers.py](backend/labels/serializers.py)
- [backend/labels/tests/test_bbox.py](backend/labels/tests/test_bbox.py)
- [backend/labels/urls.py](backend/labels/urls.py)
- [backend/labels/views.py](backend/labels/views.py)
- [backend/metrics/urls.py](backend/metrics/urls.py)
- [backend/metrics/views.py](backend/metrics/views.py)
- [frontend/composables/useExampleItem.ts](frontend/composables/useExampleItem.ts)
- [frontend/composables/useTeacherList.ts](frontend/composables/useTeacherList.ts)
- [frontend/composables/useTextLabel.ts](frontend/composables/useTextLabel.ts)
- [frontend/pages/projects/_id/image-captioning/index.vue](frontend/pages/projects/_id/image-captioning/index.vue)
- [frontend/pages/projects/_id/image-classification/index.vue](frontend/pages/projects/_id/image-classification/index.vue)
- [frontend/pages/projects/_id/intent-detection-and-slot-filling/index.vue](frontend/pages/projects/_id/intent-detection-and-slot-filling/index.vue)
- [frontend/pages/projects/_id/object-detection/index.vue](frontend/pages/projects/_id/object-detection/index.vue)
- [frontend/pages/projects/_id/segmentation/index.vue](frontend/pages/projects/_id/segmentation/index.vue)
- [frontend/pages/projects/_id/sequence-labeling/index.vue](frontend/pages/projects/_id/sequence-labeling/index.vue)
- [frontend/pages/projects/_id/sequence-to-sequence/index.vue](frontend/pages/projects/_id/sequence-to-sequence/index.vue)
- [frontend/pages/projects/_id/speech-to-text/index.vue](frontend/pages/projects/_id/speech-to-text/index.vue)
- [frontend/pages/projects/_id/text-classification/index.vue](frontend/pages/projects/_id/text-classification/index.vue)

</details>



## Purpose and Scope

This document provides technical documentation on Doccano's image annotation system, covering how images can be annotated for machine learning and computer vision tasks. The system supports multiple annotation types including image classification, object detection, segmentation, and image captioning. For audio annotation or text annotation, please see [Audio Annotation](#6.5) and other annotation types covered in [Text Classification](#6.1), [Sequence Labeling](#6.2), and [Sequence to Sequence](#6.3).

## Image Annotation Overview

Doccano's image annotation system provides interfaces for annotating different types of image data. Each annotation type is implemented as a separate interface with specialized components for the specific task, while sharing common infrastructure for project management, label type definition, and user collaboration.

### Supported Annotation Types

| Annotation Type | Description | Use Cases |
|-----------------|-------------|-----------|
| Image Classification | Assigns category labels to entire images | Content categorization, scene identification |
| Object Detection | Creates bounding boxes around objects with category labels | Object localization, counting, detection |
| Segmentation | Creates polygon masks to precisely outline object shapes | Instance segmentation, precise object boundaries |
| Image Captioning | Adds textual descriptions to images | Image description, alternative text generation |

## System Architecture

The image annotation system follows the same architecture as other annotation types in Doccano, with specialized components for handling image data.

```mermaid
flowchart TD
    subgraph "Frontend Components"
        ImageUI["Image Annotation UIs"]
        ImageUI --> ImgClass["Image Classification\n(LabelGroup/LabelSelect)"]
        ImageUI --> ObjDet["Object Detection\n(VBoundingBox)"]
        ImageUI --> Segment["Segmentation\n(VSegmentation)"]
        ImageUI --> ImgCapt["Image Captioning\n(Seq2seqBox)"]
    end
    
    subgraph "Frontend Services"
        Services["Image Services"]
        Services --> CategorySvc["CategoryService"]
        Services --> BBoxSvc["BBoxService"]
        Services --> SegmentSvc["SegmentationService"]
        Services --> TextLabelSvc["TextLabelService"]
    end
    
    subgraph "Backend Components"
        API["Backend API"]
        API --> CategoryAPI["CategoryListAPI/DetailAPI"]
        API --> BBoxAPI["BoundingBoxListAPI/DetailAPI"]
        API --> SegmentAPI["SegmentationListAPI/DetailAPI"]
        API --> TextAPI["TextLabelListAPI/DetailAPI"]
    end
    
    subgraph "Data Models"
        Models["Label Models"]
        Models --> Category["Category"]
        Models --> BBox["BoundingBox"]
        Models --> Segment["Segmentation"]
        Models --> TextLabel["TextLabel"]
    end
    
    ImgClass --> CategorySvc
    ObjDet --> BBoxSvc
    Segment --> SegmentSvc
    ImgCapt --> TextLabelSvc
    
    CategorySvc --> CategoryAPI
    BBoxSvc --> BBoxAPI
    SegmentSvc --> SegmentAPI
    TextLabelSvc --> TextAPI
    
    CategoryAPI --> Category
    BBoxAPI --> BBox
    SegmentAPI --> Segment
    TextAPI --> TextLabel
```

Sources:
- [frontend/pages/projects/_id/image-classification/index.vue]()
- [frontend/pages/projects/_id/object-detection/index.vue]()
- [frontend/pages/projects/_id/segmentation/index.vue]()
- [frontend/pages/projects/_id/image-captioning/index.vue]()
- [backend/labels/views.py]()
- [backend/labels/models.py]()

## Image Annotation Data Models

All image annotation types in Doccano extend the abstract `Label` model, which provides common fields and functionality.

```mermaid
classDiagram
    class Label {
        <<abstract>>
        +uuid: UUID
        +prob: float
        +manual: boolean
        +user: User
        +created_at: datetime
        +updated_at: datetime
    }
    
    class Category {
        +example: Example
        +label: CategoryType
    }
    
    class BoundingBox {
        +x: float
        +y: float
        +width: float
        +height: float
        +label: CategoryType
        +example: Example
    }
    
    class Segmentation {
        +points: JSON
        +label: CategoryType
        +example: Example
    }
    
    class TextLabel {
        +example: Example
        +text: text
        +is_same_text(other)
    }
    
    Label <|-- Category
    Label <|-- BoundingBox
    Label <|-- Segmentation
    Label <|-- TextLabel
```

Sources:
- [backend/labels/models.py:20-156]()

### Key Model Definitions

1. **Category** - Represents a classification label assigned to an entire image. Used in image classification.
2. **BoundingBox** - Represents a rectangular region in an image with coordinates, dimensions, and a label. Used in object detection.
3. **Segmentation** - Represents a polygon mask with a list of points and a label. Used in image segmentation.
4. **TextLabel** - Represents a textual description attached to an image. Used in image captioning.

Each model includes validation constraints:
- BoundingBox requires coordinates and dimensions to be non-negative
- Segmentation stores points as a JSON array
- TextLabel enforces unique texts per user per example

## Image Classification

Image classification allows users to assign category labels to entire images. This is the simplest form of image annotation.

### User Interface

The image classification interface displays the image and provides label selection through either a chip group (for quick selection) or a dropdown (for many labels).

```mermaid
flowchart TD
    User["User"] -->|"Views image"| UI["Image Classification UI"]
    UI -->|"Shows"| Image["Image Display"]
    UI -->|"Shows"| Labels["Label Selection\n(LabelGroup/LabelSelect)"]
    Labels -->|"Provides"| SingleLabel["Single Label Mode\n(Exclusive)"]
    Labels -->|"Provides"| MultiLabel["Multi-Label Mode\n(Non-exclusive)"]
    User -->|"Selects"| Labels
    Labels -->|"Creates"| Annotation["Category Annotation"]
    UI -->|"Shows"| Progress["Annotation Progress"]
    UI -->|"Shows"| Metadata["Image Metadata"]
```

Sources:
- [frontend/pages/projects/_id/image-classification/index.vue:22-46]()

### Implementation Details

The image classification interface:
1. Loads the image from the URL provided by the backend
2. Displays existing category annotations
3. Allows adding or removing category labels
4. Supports keyboard shortcuts for quick labeling
5. Provides options for confirming annotations and auto-labeling

Key frontend functions:
- `add(labelId)` - Adds a new category label
- `remove(id)` - Removes an existing category label
- `clear()` - Removes all category labels
- `confirm()` - Marks the example as confirmed
- `autoLabel(imageId)` - Requests automatic labeling from the backend

Sources:
- [frontend/pages/projects/_id/image-classification/index.vue:160-216]()

## Object Detection

Object detection allows users to draw bounding boxes around objects in images and assign category labels to those boxes.

### User Interface

The object detection interface provides tools for drawing and manipulating bounding boxes directly on the image.

```mermaid
flowchart TD
    User["User"] -->|"Views image"| UI["Object Detection UI"]
    UI -->|"Shows"| Image["Image Display with\nVBoundingBox Component"]
    UI -->|"Shows"| Labels["Label Selection"]
    UI -->|"Shows"| RegionList["Region List"]
    
    User -->|"Draws box"| Image
    User -->|"Selects"| Labels
    User -->|"Manages"| RegionList
    
    Image -->|"Creates"| BBox["Bounding Box\n(x, y, width, height)"]
    Labels -->|"Assigns"| BBox
    RegionList -->|"Lists"| BBox
    
    UI -->|"Provides"| Zoom["Zoom Controls"]
    Zoom -->|"Adjusts"| Image
```

Sources:
- [frontend/pages/projects/_id/object-detection/index.vue:41-54]()

### Implementation Details

The object detection interface uses the `VBoundingBox` component to handle drawing and editing bounding boxes. Key features include:

1. Drawing new bounding boxes by clicking and dragging
2. Selecting and adjusting existing boxes
3. Assigning labels to boxes
4. Toggling visibility of annotations
5. Zooming to handle detailed annotations

Key frontend functions:
- `add(region)` - Adds a new bounding box
- `update(region)` - Updates an existing bounding box
- `remove(id)` - Removes a bounding box
- `clear()` - Removes all bounding boxes

These operations interact with the backend through the `bbox` service.

Sources:
- [frontend/pages/projects/_id/object-detection/index.vue:231-270]()

## Segmentation

Segmentation allows users to create polygon masks to precisely outline objects in images and assign category labels to those regions.

### User Interface

The segmentation interface provides tools for creating and editing polygon masks directly on the image.

```mermaid
flowchart TD
    User["User"] -->|"Views image"| UI["Segmentation UI"]
    UI -->|"Shows"| Image["Image Display with\nVSegmentation Component"]
    UI -->|"Shows"| Labels["Label Selection"]
    UI -->|"Shows"| RegionList["Region List"]
    
    User -->|"Creates polygon"| Image
    User -->|"Selects"| Labels
    User -->|"Manages"| RegionList
    
    Image -->|"Creates"| Polygon["Polygon\n(points array)"]
    Labels -->|"Assigns"| Polygon
    RegionList -->|"Lists"| Polygon
    
    UI -->|"Provides"| Zoom["Zoom Controls"]
    Zoom -->|"Adjusts"| Image
```

Sources:
- [frontend/pages/projects/_id/segmentation/index.vue:41-54]()

### Implementation Details

The segmentation interface uses the `VSegmentation` component for creating and editing polygons. Key features include:

1. Creating polygons by clicking points on the image
2. Editing existing polygons by moving vertices
3. Assigning labels to polygons
4. Toggling visibility of annotations
5. Zooming to handle detailed annotations

Key frontend functions:
- `add(region)` - Adds a new polygon
- `update(region)` - Updates an existing polygon
- `remove(id)` - Removes a polygon
- `clear()` - Removes all polygons

These operations interact with the backend through the `segmentation` service.

Sources:
- [frontend/pages/projects/_id/segmentation/index.vue:232-271]()

## Image Captioning

Image captioning allows users to add textual descriptions to images, similar to sequence-to-sequence annotation for text.

### User Interface

The image captioning interface displays the image and provides text input fields for adding captions.

```mermaid
flowchart TD
    User["User"] -->|"Views image"| UI["Image Captioning UI"]
    UI -->|"Shows"| Image["Image Display"]
    UI -->|"Shows"| TextInput["Seq2seqBox Component"]
    
    User -->|"Types caption"| TextInput
    TextInput -->|"Creates"| TextLabel["Text Label"]
    
    UI -->|"Shows"| Progress["Annotation Progress"]
    UI -->|"Shows"| Metadata["Image Metadata"]
```

Sources:
- [frontend/pages/projects/_id/image-captioning/index.vue:20-28]()

### Implementation Details

The image captioning interface uses the `Seq2seqBox` component which is shared with other sequence-to-sequence tasks. Key features include:

1. Displaying the image
2. Providing text input for captions
3. Showing existing captions
4. Adding, editing, or removing captions

Key frontend functions:
- `add(exampleId, text)` - Adds a new caption
- `update(exampleId, labelId, text)` - Updates an existing caption
- `remove(exampleId, labelId)` - Removes a caption
- `clear(exampleId)` - Removes all captions

These operations interact with the backend through the `textLabel` repository.

Sources:
- [frontend/pages/projects/_id/image-captioning/index.vue:20-28]()
- [frontend/composables/useTextLabel.ts:10-67]()

## Backend API Implementation

### API Endpoints

The backend provides REST API endpoints for managing annotations:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/examples/<example_id>/categories` | GET | List category annotations |
| `/examples/<example_id>/categories` | POST | Create a category annotation |
| `/examples/<example_id>/categories` | DELETE | Delete all category annotations |
| `/examples/<example_id>/categories/<annotation_id>` | GET | Get a specific category annotation |
| `/examples/<example_id>/categories/<annotation_id>` | PUT | Update a category annotation |
| `/examples/<example_id>/categories/<annotation_id>` | DELETE | Delete a category annotation |
| `/examples/<example_id>/bboxes` | GET | List bounding box annotations |
| `/examples/<example_id>/bboxes` | POST | Create a bounding box annotation |
| `/examples/<example_id>/bboxes` | DELETE | Delete all bounding box annotations |
| `/examples/<example_id>/bboxes/<annotation_id>` | GET | Get a specific bounding box annotation |
| `/examples/<example_id>/bboxes/<annotation_id>` | PUT | Update a bounding box annotation |
| `/examples/<example_id>/bboxes/<annotation_id>` | DELETE | Delete a bounding box annotation |
| `/examples/<example_id>/segments` | GET | List segmentation annotations |
| `/examples/<example_id>/segments` | POST | Create a segmentation annotation |
| `/examples/<example_id>/segments` | DELETE | Delete all segmentation annotations |
| `/examples/<example_id>/segments/<annotation_id>` | GET | Get a specific segmentation annotation |
| `/examples/<example_id>/segments/<annotation_id>` | PUT | Update a segmentation annotation |
| `/examples/<example_id>/segments/<annotation_id>` | DELETE | Delete a segmentation annotation |
| `/examples/<example_id>/texts` | GET | List text annotations |
| `/examples/<example_id>/texts` | POST | Create a text annotation |
| `/examples/<example_id>/texts` | DELETE | Delete all text annotations |
| `/examples/<example_id>/texts/<annotation_id>` | GET | Get a specific text annotation |
| `/examples/<example_id>/texts/<annotation_id>` | PUT | Update a text annotation |
| `/examples/<example_id>/texts/<annotation_id>` | DELETE | Delete a text annotation |

Sources:
- [backend/labels/urls.py:18-51]()
- [backend/labels/views.py:32-143]()

### API Implementation

All annotation API endpoints inherit from two base classes:

1. `BaseListAPI` - Provides list/create/clear operations for annotations
2. `BaseDetailAPI` - Provides retrieve/update/delete operations for individual annotations

Each annotation type has its own API class that extends these base classes:

- `CategoryListAPI`/`CategoryDetailAPI` - For image classification
- `BoundingBoxListAPI`/`BoundingBoxDetailAPI` - For object detection
- `SegmentationListAPI`/`SegmentationDetailAPI` - For segmentation
- `TextLabelListAPI`/`TextLabelDetailAPI` - For image captioning

The API classes handle permissions, serialization, and query filtering based on project settings (collaborative annotation vs. individual annotation).

Sources:
- [backend/labels/views.py:32-62]() - Base API classes
- [backend/labels/views.py:81-143]() - Specific annotation API classes

## Auto-Labeling Integration

All image annotation types support auto-labeling through Doccano's auto-labeling pipeline.

The auto-labeling process:
1. The frontend calls the auto-labeling endpoint for the specific annotation type
2. The backend processes the request using the auto-labeling pipeline
3. The pipeline creates annotations using the appropriate label model
4. The frontend refreshes to display the auto-generated annotations

The auto-labeling system supports various external services through a pluggable architecture. For more details, see [Auto-Labeling](#7).

Sources:
- [frontend/pages/projects/_id/image-classification/index.vue:190-196]()
- [backend/auto_labeling/pipeline/labels.py:13-62]()

## Collaboration Features

The image annotation system supports collaborative annotation where multiple users can work on the same images. The behavior depends on the project settings:

- In collaborative mode, annotations from all users are visible to everyone
- In non-collaborative mode, users only see their own annotations

This is handled by the `get_queryset` method in the API views:

```python
def get_queryset(self):
    queryset = self.label_class.objects.filter(example=self.kwargs["example_id"])
    if not self.project.collaborative_annotation:
        queryset = queryset.filter(user=self.request.user)
    return queryset
```

Permissions are also adjusted based on the collaborative setting:

```python
def get_permissions(self):
    if self.project.collaborative_annotation:
        self.permission_classes = [IsAuthenticated & IsProjectMember]
    else:
        self.permission_classes = [IsAuthenticated & IsProjectMember & partial(CanEditLabel, self.queryset)]
    return super().get_permissions()
```

Sources:
- [backend/labels/views.py:42-46]()
- [backend/labels/views.py:73-78]()

## Annotation Progress Tracking

The system tracks annotation progress for each user and for the project as a whole. This information is displayed in the annotation interfaces.

The progress metrics include:
- Total number of examples
- Number of completed examples
- Number of remaining examples

These metrics are calculated by the `ProgressAPI` and `MemberProgressAPI` views in the metrics app.

Sources:
- [backend/metrics/views.py:16-38]()
- [frontend/composables/useExampleItem.ts:35-37]()

---

# Page: Audio Annotation

# Audio Annotation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/examples/serializers.py](backend/examples/serializers.py)
- [frontend/components/example/ActionMenu.vue](frontend/components/example/ActionMenu.vue)
- [frontend/components/example/AudioList.vue](frontend/components/example/AudioList.vue)
- [frontend/components/example/DocumentList.vue](frontend/components/example/DocumentList.vue)
- [frontend/components/example/FormAssignment.vue](frontend/components/example/FormAssignment.vue)
- [frontend/components/example/FormResetAssignment.vue](frontend/components/example/FormResetAssignment.vue)
- [frontend/components/example/ImageList.vue](frontend/components/example/ImageList.vue)
- [frontend/composables/useExampleItem.ts](frontend/composables/useExampleItem.ts)
- [frontend/composables/useTeacherList.ts](frontend/composables/useTeacherList.ts)
- [frontend/composables/useTextLabel.ts](frontend/composables/useTextLabel.ts)
- [frontend/domain/models/example/example.ts](frontend/domain/models/example/example.ts)
- [frontend/domain/models/example/exampleRepository.ts](frontend/domain/models/example/exampleRepository.ts)
- [frontend/pages/projects/_id/dataset/index.vue](frontend/pages/projects/_id/dataset/index.vue)
- [frontend/pages/projects/_id/image-captioning/index.vue](frontend/pages/projects/_id/image-captioning/index.vue)
- [frontend/pages/projects/_id/image-classification/index.vue](frontend/pages/projects/_id/image-classification/index.vue)
- [frontend/pages/projects/_id/intent-detection-and-slot-filling/index.vue](frontend/pages/projects/_id/intent-detection-and-slot-filling/index.vue)
- [frontend/pages/projects/_id/object-detection/index.vue](frontend/pages/projects/_id/object-detection/index.vue)
- [frontend/pages/projects/_id/segmentation/index.vue](frontend/pages/projects/_id/segmentation/index.vue)
- [frontend/pages/projects/_id/sequence-labeling/index.vue](frontend/pages/projects/_id/sequence-labeling/index.vue)
- [frontend/pages/projects/_id/sequence-to-sequence/index.vue](frontend/pages/projects/_id/sequence-to-sequence/index.vue)
- [frontend/pages/projects/_id/speech-to-text/index.vue](frontend/pages/projects/_id/speech-to-text/index.vue)
- [frontend/pages/projects/_id/text-classification/index.vue](frontend/pages/projects/_id/text-classification/index.vue)
- [frontend/plugins/repositories.ts](frontend/plugins/repositories.ts)
- [frontend/repositories/example/apiAssignmentRepository.ts](frontend/repositories/example/apiAssignmentRepository.ts)
- [frontend/repositories/example/apiDocumentRepository.ts](frontend/repositories/example/apiDocumentRepository.ts)
- [frontend/services/application/example/exampleApplicationService.ts](frontend/services/application/example/exampleApplicationService.ts)
- [frontend/services/application/example/exampleData.ts](frontend/services/application/example/exampleData.ts)

</details>



## Purpose and Scope

This document explains the audio annotation functionality in Doccano, which enables users to transcribe audio files for speech-to-text (STT) tasks. The audio annotation system allows users to listen to audio samples and create text transcriptions that can be used for training speech recognition models. This page focuses specifically on the audio annotation interface and workflow; for information about other annotation types, see [Text Classification](#6.1), [Sequence Labeling](#6.2), or [Image Annotation](#6.4).

## System Overview

The audio annotation functionality in Doccano consists of a dataset management view where audio files are listed and an annotation interface where users can listen to and transcribe audio files.

### Architecture Diagram

```mermaid
graph TB
    User["User"] --> Frontend["Frontend Application"]
    Frontend --> Backend["Backend API"]
    Backend --> DB["Database"]
    
    subgraph "Audio Annotation Components"
        Dataset["DatasetPage<br>(dataset/index.vue)"]
        AudioList["AudioList<br>(example/AudioList.vue)"]
        STTPage["SpeechToTextPage<br>(speech-to-text/index.vue)"]
        AudioViewer["AudioViewer"]
        Seq2seqBox["Seq2seqBox"]
        
        Dataset --> AudioList
        AudioList -- "click:labeling" --> STTPage
        STTPage --> AudioViewer
        STTPage --> Seq2seqBox
    end
    
    Frontend --> Dataset
    STTPage -- "API Calls" --> Backend
```

Sources: [frontend/pages/projects/_id/dataset/index.vue:58-70](), [frontend/pages/projects/_id/speech-to-text/index.vue](), [frontend/components/example/AudioList.vue]()

## Data Model

Audio files in Doccano are represented by the `Example` entity with associated transcriptions stored as text labels.

```mermaid
classDiagram
    class "Example" {
        +id: number
        +text: string
        +meta: object
        +filename: string
        +isConfirmed: boolean
        +url: string
        +assignments: Assignment[]
    }
    
    class "TextLabel" {
        +id: number
        +text: string
    }
    
    class "Assignment" {
        +id: string
        +assignee: string
        +assignee_id: number
    }
    
    "Example" "1" --> "*" "TextLabel": has
    "Example" "1" --> "*" "Assignment": has
```

Sources: [frontend/domain/models/example/example.ts](), [backend/examples/serializers.py]()

## Audio Annotation Workflow

The typical workflow for audio annotation follows these steps:

1. User views the list of audio files in the dataset view
2. User selects an audio file to annotate
3. User is taken to the annotation interface
4. User listens to the audio file
5. User enters a transcription
6. User confirms the annotation when completed

### Data Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant AudioList as "AudioList"
    participant STTPage as "SpeechToTextPage"
    participant ExampleItem as "useExampleItem"
    participant TextLabel as "useTextLabel"
    participant Backend as "Backend API"
    
    User->>AudioList: Select audio file
    AudioList->>STTPage: Navigate to annotation page
    STTPage->>ExampleItem: getExample(projectId, query)
    ExampleItem->>Backend: fetchOne(projectId, page, q, isChecked)
    Backend->>ExampleItem: Return audio example
    ExampleItem->>STTPage: Set example data
    STTPage->>TextLabel: list(exampleId)
    TextLabel->>Backend: Fetch existing transcriptions
    Backend->>TextLabel: Return transcriptions
    TextLabel->>STTPage: Display existing transcriptions
    
    User->>STTPage: Listen to audio
    User->>STTPage: Enter transcription
    STTPage->>TextLabel: add(exampleId, text)
    TextLabel->>Backend: create(projectId, exampleId, textLabel)
    Backend->>TextLabel: Return success
    TextLabel->>STTPage: Update UI
    
    User->>STTPage: Click "Confirm"
    STTPage->>ExampleItem: confirm(projectId)
    ExampleItem->>Backend: POST /examples/:id/states
    Backend->>ExampleItem: Return success
    ExampleItem->>STTPage: Update UI
```

Sources: [frontend/pages/projects/_id/speech-to-text/index.vue](), [frontend/composables/useExampleItem.ts](), [frontend/composables/useTextLabel.ts]()

## Key Components

### 1. Dataset View with AudioList

The dataset view displays a list of audio files available for annotation. When a project is identified as an audio project, the page renders the `AudioList` component instead of the document list.

The `AudioList` component provides:
- A table of audio files with playback controls
- File metadata display
- Annotation status indicators (in progress/finished)
- Assignment management for project administrators
- Filtering and searching capabilities

Sources: [frontend/pages/projects/_id/dataset/index.vue:58-70](), [frontend/components/example/AudioList.vue]()

### 2. Speech-to-Text Annotation Interface

The annotation interface combines an audio player with a transcription editor. This interface is implemented in the Speech-to-Text page, which contains:

- `AudioViewer`: A component that renders an HTML5 audio player control
- `Seq2seqBox`: A component for entering and managing transcriptions
- Toolbar with options for auto-labeling and confirming annotations
- Sidebar with annotation progress statistics and example metadata

Key methods in the Speech-to-Text interface:

| Method | Purpose |
|--------|---------|
| `getExample` | Fetches the current audio example |
| `list` | Lists existing transcriptions |
| `add` | Adds a new transcription |
| `update` | Updates an existing transcription |
| `remove` | Removes a transcription |
| `clear` | Removes all transcriptions |
| `confirm` | Marks the example as confirmed |
| `autoLabel` | Triggers auto-labeling for the current example |

Sources: [frontend/pages/projects/_id/speech-to-text/index.vue]()

## Implementation Details

### Component Structure

The audio annotation functionality is implemented across several Vue.js components and composables:

```mermaid
graph TB
    subgraph "Vue Pages"
        Dataset["Dataset Page<br>projects/_id/dataset/index.vue"]
        SpeechToText["Speech-to-Text Page<br>projects/_id/speech-to-text/index.vue"]
    end
    
    subgraph "Vue Components"
        AudioList["AudioList<br>components/example/AudioList.vue"]
        AudioViewer["AudioViewer<br>components/tasks/audio/AudioViewer.vue"]
        Seq2seqBox["Seq2seqBox<br>components/tasks/seq2seq/Seq2seqBox.vue"]
        ToolbarLaptop["ToolbarLaptop<br>components/tasks/toolbar/ToolbarLaptop.vue"]
        Progress["AnnotationProgress<br>components/tasks/sidebar/AnnotationProgress.vue"]
    end
    
    subgraph "Composables"
        ExampleItem["useExampleItem<br>composables/useExampleItem.ts"]
        TextLabel["useTextLabel<br>composables/useTextLabel.ts"]
        ProjectItem["useProjectItem<br>composables/useProjectItem.ts"]
    end
    
    subgraph "Repositories"
        ExampleRepo["APIExampleRepository<br>repositories/example/apiDocumentRepository.ts"]
        TextLabelRepo["APITextLabelRepository<br>repositories/tasks/apiTextLabelRepository.ts"]
    end
    
    Dataset --> AudioList
    SpeechToText --> AudioViewer
    SpeechToText --> Seq2seqBox
    SpeechToText --> ToolbarLaptop
    SpeechToText --> Progress
    
    SpeechToText --> ExampleItem
    SpeechToText --> TextLabel
    SpeechToText --> ProjectItem
    
    ExampleItem --> ExampleRepo
    TextLabel --> TextLabelRepo
```

Sources: [frontend/pages/projects/_id/speech-to-text/index.vue](), [frontend/plugins/repositories.ts]()

### Key Code Structures

The speech-to-text page uses Vue.js Composition API with several hooks and composables:

```javascript
// Main setup function in speech-to-text/index.vue
setup() {
  const { app, params, query } = useContext()
  const projectId = params.value.id
  
  // Get project details
  const { state: projectState, getProjectById } = useProjectItem()
  
  // Handle text labels (transcriptions)
  const { state: labelState, autoLabel, list, clear, remove, add, update } = 
    useTextLabel(app.$repositories.textLabel, projectId)
  
  // Handle example management
  const { state: exampleState, confirm, getExample, updateProgress } = useExampleItem()
  
  // Initialize data
  getProjectById(projectId)
  updateProgress(projectId)
  
  // Fetch data when page loads
  const { fetch } = useFetch(async () => {
    await getExample(projectId, query.value)
    if (enableAutoLabeling.value) {
      try {
        await autoLabel(projectId, exampleState.example.id)
      } catch (e) {
        enableAutoLabeling.value = false
      }
    } else {
      await list(exampleState.example.id)
    }
  })
  
  // Rest of the setup function...
}
```

Sources: [frontend/pages/projects/_id/speech-to-text/index.vue:65-98]()

## Integration with Other Subsystems

### Project Management

Audio annotation is enabled when a project is configured as a "Speech to Text" project type. The project settings determine the available annotation interface and workflows.

### User Assignment

Project administrators can assign audio files to specific annotators. The assignment functionality is available in the dataset view:

1. Bulk assignment: Administrators can assign examples to users with different weighting strategies
2. Manual assignment: Examples can be individually assigned to users
3. Reset assignment: All assignments can be cleared

Sources: [frontend/components/example/FormAssignment.vue](), [frontend/components/example/FormResetAssignment.vue](), [frontend/repositories/example/apiAssignmentRepository.ts]()

### Auto-Labeling

Audio annotation supports auto-labeling, which can pre-populate transcriptions using external services. This feature is accessed through the toolbar in the annotation interface and is enabled by setting the `enableAutoLabeling` flag.

Sources: [frontend/pages/projects/_id/speech-to-text/index.vue:6-7](), [frontend/pages/projects/_id/speech-to-text/index.vue:88-94]()

## Conclusion

The audio annotation system in Doccano provides a complete workflow for transcribing audio files. It integrates with the broader Doccano platform, leveraging common components like the assignment system, project management, and auto-labeling while providing specialized interfaces for working with audio content.

Sources: [frontend/pages/projects/_id/speech-to-text/index.vue](), [frontend/components/example/AudioList.vue]()

---

# Page: Auto-Labeling

# Auto-Labeling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [backend/auto_labeling/exceptions.py](backend/auto_labeling/exceptions.py)
- [backend/auto_labeling/pipeline/__init__.py](backend/auto_labeling/pipeline/__init__.py)
- [backend/auto_labeling/pipeline/execution.py](backend/auto_labeling/pipeline/execution.py)
- [backend/auto_labeling/tests/test_views.py](backend/auto_labeling/tests/test_views.py)
- [backend/auto_labeling/urls.py](backend/auto_labeling/urls.py)
- [backend/auto_labeling/views.py](backend/auto_labeling/views.py)
- [docker/.env.example](docker/.env.example)
- [docs/advanced/auto_labelling_config.md](docs/advanced/auto_labelling_config.md)
- [docs/images/auto-labeling/custom_rest_request_body.png](docs/images/auto-labeling/custom_rest_request_body.png)
- [docs/images/auto-labeling/custom_rest_request_parameters.png](docs/images/auto-labeling/custom_rest_request_parameters.png)
- [docs/images/auto-labeling/custom_rest_request_template.png](docs/images/auto-labeling/custom_rest_request_template.png)
- [docs/images/auto-labeling/custom_rest_request_test_parameters.png](docs/images/auto-labeling/custom_rest_request_test_parameters.png)
- [docs/install_and_upgrade_doccano.md](docs/install_and_upgrade_doccano.md)

</details>



Auto-Labeling is a feature in doccano that automates the annotation process by integrating with external APIs. This feature allows users to automatically generate labels for documents, which can then be reviewed and corrected by human annotators, significantly reducing the time required for manual annotation.

## Overview

The Auto-Labeling system enables users to connect doccano to external NLP services or custom APIs to automatically apply labels to text. It features a flexible configuration system that supports different annotation tasks including text classification, sequence labeling, and sequence-to-sequence tasks.

```mermaid
graph TD
    subgraph "User Interface"
        UI["Annotation Interface"]
        Settings["Project Settings"]
    end
    
    subgraph "Auto-Labeling Components"
        Config["AutoLabelingConfig"]
        Templates["Templates"]
        RequestModel["RequestModel"]
        MappingTemplate["MappingTemplate"]
        PostProcessor["PostProcessor"]
    end
    
    subgraph "External Services"
        API["External APIs"]
    end
    
    subgraph "Database"
        DB["Stored Labels"]
    end
    
    UI -- "Trigger auto-labeling" --> Process["AutomatedLabeling"]
    Settings -- "Configure" --> Config
    Process -- "Uses" --> Config
    Config -- "Contains" --> Templates
    Config -- "Contains" --> RequestModel
    Config -- "Contains" --> MappingTemplate
    Config -- "Contains" --> PostProcessor
    Process -- "Executes" --> Pipeline["execute_pipeline()"]
    Pipeline -- "Sends requests" --> API
    API -- "Returns responses" --> Pipeline
    Pipeline -- "Generates" --> Labels["Labels"]
    Labels -- "Saved to" --> DB
```

Sources: [backend/auto_labeling/views.py](backend/auto_labeling/views.py), [backend/auto_labeling/pipeline/execution.py](backend/auto_labeling/pipeline/execution.py)

## Components

The Auto-Labeling system consists of the following key components:

### 1. Configuration System
The configuration system allows users to set up and manage auto-labeling configurations, which specify the external API to use, mapping templates, and label mapping settings.

### 2. Request Models
Request models handle communication with external APIs. They format the data and send requests to the APIs.

### 3. Mapping Templates
Mapping templates extract labels from API responses using Jinja2 templating.

### 4. Label Mapping
Label mapping converts external API labels to doccano's internal label format.

### 5. Execution Pipeline
The execution pipeline ties all these components together to process documents and generate labels automatically.

```mermaid
graph TD
    subgraph "Auto-Labeling Pipeline"
        execute["execute_pipeline()"]
        execute --> RequestModel["RequestModelFactory.create()"]
        execute --> Template["MappingTemplate"]
        execute --> Processor["PostProcessor"]
        execute --> pipeline["pipeline()"]
        
        RequestModel -- "1. Create request" --> pipeline
        Template -- "2. Extract labels" --> pipeline
        Processor -- "3. Transform labels" --> pipeline
        
        pipeline --> Labels["Label Collection"]
        Labels --> Category["ClassificationLabels"]
        Labels --> Span["SequenceLabels"]
        Labels --> Text["Seq2seqLabels"]
    end
    
    pipeline -- "4. Send request" --> ExternalAPI["External API"]
    ExternalAPI -- "5. Return response" --> pipeline
    
    Labels -- "6. Save to database" --> DB[(Database)]
```

Sources: [backend/auto_labeling/pipeline/execution.py:22-29](backend/auto_labeling/pipeline/execution.py)

## Supported Task Types

The Auto-Labeling system supports three types of annotation tasks:

1. **Category** (Text Classification): Assigns category labels to entire documents
2. **Span** (Sequence Labeling): Identifies and labels specific spans of text (e.g., named entities)
3. **Text** (Sequence to Sequence): Generates text outputs for given inputs (e.g., translation, summarization)

Each task type corresponds to a specific label collection class that handles the appropriate label format:

| Task Type | Label Collection | Output Format |
|-----------|-----------------|---------------|
| Category | ClassificationLabels | `[{ "label": "Category" }, ...]` |
| Span | SequenceLabels | `[{ "label": "Entity", "start_offset": 0, "end_offset": 5 }, ...]` |
| Text | Seq2seqLabels | `[{ "text": "Generated text" }, ...]` |

Sources: [backend/auto_labeling/pipeline/execution.py:18-19](backend/auto_labeling/pipeline/execution.py)

## API Endpoints

The Auto-Labeling system provides several API endpoints for managing configurations and executing auto-labeling:

```mermaid
graph LR
    subgraph "Auto-Labeling API Endpoints"
        Templates["Template Endpoints"]
        Configs["Configuration Endpoints"]
        Testing["Testing Endpoints"]
        Execution["Execution Endpoint"]
    end
    
    Templates --> ListTemplates["/auto-labeling/templates"]
    Templates --> DetailTemplate["/auto-labeling/templates/{option_name}"]
    
    Configs --> ListConfigs["/auto-labeling/configs"]
    Configs --> DetailConfig["/auto-labeling/configs/{config_id}"]
    
    Testing --> RequestTest["/auto-labeling/request-testing"]
    Testing --> ExtractorTest["/auto-labeling/label-extractor-testing"]
    Testing --> MapperTest["/auto-labeling/label-mapper-testing"]
    
    Execution --> ExecuteLabeling["/auto-labeling?example={id}"]
```

Sources: [backend/auto_labeling/urls.py:14-37](backend/auto_labeling/urls.py), [backend/auto_labeling/views.py](backend/auto_labeling/views.py)

## Auto-Labeling Process Flow

The following sequence diagram illustrates the auto-labeling process flow:

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant Backend as AutomatedLabeling
    participant Pipeline as execute_pipeline
    participant ExternalAPI
    participant Database
    
    User->>Frontend: Click "Auto Label" button
    Frontend->>Backend: Send request with example ID
    Backend->>Backend: Retrieve configs for project
    
    loop For each config
        Backend->>Pipeline: Execute pipeline with example data
        Pipeline->>ExternalAPI: Send request
        ExternalAPI->>Pipeline: Return response
        Pipeline->>Pipeline: Extract labels using template
        Pipeline->>Pipeline: Map labels to internal format
        Pipeline->>Backend: Return label collection
        Backend->>Database: Save labels to database
    end
    
    Backend->>Frontend: Return success response
    Frontend->>User: Display auto-generated labels
```

Sources: [backend/auto_labeling/views.py:150-162](backend/auto_labeling/views.py)

## Setting Up Auto-Labeling

To set up Auto-Labeling for a project, follow these steps:

1. Go to the project settings and open the "Auto Labeling" tab
2. Click the "Create" button to create a new configuration
3. Select a template (e.g., Amazon Comprehend, Custom REST API)
4. Set the required parameters for the selected template
5. Test the configuration with sample text
6. Define the mapping template to extract labels from the API response
7. Define label mappings to convert API labels to your project's labels
8. Save the configuration

### Pre-defined Services

Doccano provides templates for several pre-defined services:

- Amazon Comprehend Sentiment Analysis
- Google Cloud Natural Language API
- Custom REST API
- And other NLP services

Users can also set up custom REST APIs to integrate with their own machine learning models.

## Examples

### Amazon Comprehend Sentiment Analysis

Here's how to set up Auto-Labeling with Amazon Comprehend Sentiment Analysis:

1. Select "Amazon Comprehend Sentiment Analysis" template
2. Set parameters:
   - `aws_access_key`
   - `aws_secret_access_key`
   - `region_name` (e.g., "us-west-2")
   - `language_code` (e.g., "en")
3. Test the parameters with sample text
4. Specify response mapping:
   ```json
   [
     {
       "label": "{{ input.Sentiment }}"
     }
   ]
   ```
5. Specify label mapping (e.g., "POSITIVE" → "positive")
6. Save the configuration and enable auto-labeling

### Custom REST API

For custom ML models, you can set up Auto-Labeling with a custom REST API:

1. Select "Custom REST Request" template
2. Set parameters:
   - `url`: Your API endpoint
   - `method`: POST
3. Add body parameters:
   - Key: "text", Value: "{{ text }}"
4. Test the parameters with sample text
5. Specify response mapping based on your API's response format
6. Specify label mapping if needed
7. Save the configuration and enable auto-labeling

## Implementation Details

### Configuration Model

The `AutoLabelingConfig` model stores all the information needed for auto-labeling:

- `model_name`: The name of the external API or model
- `model_attrs`: The parameters for the API request
- `template`: The template for extracting labels from the API response
- `label_mapping`: The mapping from external labels to internal labels
- `task_type`: The type of annotation task (Category, Span, or Text)

Sources: [backend/auto_labeling/views.py:50-66](backend/auto_labeling/views.py)

### Execution Pipeline

The `execute_pipeline` function in the backend handles the auto-labeling process:

1. Creates a request model using `RequestModelFactory.create`
2. Creates a mapping template using `MappingTemplate`
3. Creates a post-processor using `PostProcessor`
4. Executes the pipeline to generate labels
5. Formats the labels according to the task type

Sources: [backend/auto_labeling/pipeline/execution.py:22-29](backend/auto_labeling/pipeline/execution.py)

### Error Handling

The Auto-Labeling system includes several exception classes to handle common errors:

- `URLConnectionError`: Failed to connect to the external API
- `AWSTokenError`: Invalid AWS security token
- `SampleDataException`: The API response doesn't contain any labels
- `TemplateMappingError`: The response can't be mapped using the template
- `ResponseJSONDecodeError`: The API response can't be decoded as JSON

Sources: [backend/auto_labeling/exceptions.py](backend/auto_labeling/exceptions.py), [backend/auto_labeling/views.py:69-102](backend/auto_labeling/views.py)

## Permission Requirements

Auto-Labeling functionality is restricted based on user roles:

- Configuring Auto-Labeling requires project admin permissions
- Executing Auto-Labeling requires project member permissions

Sources: [backend/auto_labeling/views.py:32-33, 53, 65-66, 151](backend/auto_labeling/views.py)

## Related Documentation

For step-by-step instructions with screenshots on setting up Auto-Labeling, refer to the advanced documentation on Auto-Labeling configuration.

Sources: [docs/advanced/auto_labelling_config.md](docs/advanced/auto_labelling_config.md)

---

# Page: Configuring Auto-Labeling

# Configuring Auto-Labeling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [backend/auto_labeling/exceptions.py](backend/auto_labeling/exceptions.py)
- [backend/auto_labeling/pipeline/__init__.py](backend/auto_labeling/pipeline/__init__.py)
- [backend/auto_labeling/pipeline/execution.py](backend/auto_labeling/pipeline/execution.py)
- [backend/auto_labeling/tests/test_views.py](backend/auto_labeling/tests/test_views.py)
- [backend/auto_labeling/urls.py](backend/auto_labeling/urls.py)
- [backend/auto_labeling/views.py](backend/auto_labeling/views.py)
- [docker/.env.example](docker/.env.example)
- [docs/advanced/auto_labelling_config.md](docs/advanced/auto_labelling_config.md)
- [docs/images/auto-labeling/custom_rest_request_body.png](docs/images/auto-labeling/custom_rest_request_body.png)
- [docs/images/auto-labeling/custom_rest_request_parameters.png](docs/images/auto-labeling/custom_rest_request_parameters.png)
- [docs/images/auto-labeling/custom_rest_request_template.png](docs/images/auto-labeling/custom_rest_request_template.png)
- [docs/images/auto-labeling/custom_rest_request_test_parameters.png](docs/images/auto-labeling/custom_rest_request_test_parameters.png)
- [docs/install_and_upgrade_doccano.md](docs/install_and_upgrade_doccano.md)

</details>



Auto-labeling is a feature in Doccano that helps accelerate the annotation process by integrating with external APIs to automatically annotate data. This document explains how to configure and use the auto-labeling functionality in Doccano.

For information about supported auto-labeling services, see [Supported Services](#7.2).

## Overview

Auto-labeling in Doccano enables users to leverage external services or custom APIs to automatically pre-label data, which can then be reviewed and corrected by human annotators. The auto-labeling feature supports all annotation types in Doccano including text classification, sequence labeling, and sequence-to-sequence tasks.

The auto-labeling system consists of several components:

1. **Request Model**: Handles communication with external APIs
2. **Mapping Template**: Extracts label information from API responses
3. **Label Mapper**: Maps extracted labels to Doccano's internal labels
4. **Pipeline Execution**: Orchestrates the auto-labeling process

### Auto-Labeling Process Flow

```mermaid
flowchart TB
    A["Input Data"] --> B["Request Model"]
    B --> C["External API"]
    C --> D["API Response"]
    D --> E["Mapping Template"]
    E --> F["Extracted Labels"]
    F --> G["Label Mapper"]
    G --> H["Final Labels"]
    H --> I["Save to Database"]
```

Sources: [backend/auto_labeling/pipeline/execution.py](), [backend/auto_labeling/views.py]()

## Configuration Process

Configuring auto-labeling in Doccano involves the following steps:

```mermaid
flowchart LR
    A["Select Template"] --> B["Set Request Parameters"]
    B --> C["Test Parameters"]
    C --> D["Specify Response Mapping"]
    D --> E["Test Mapping"]
    E --> F["Specify Label Mapping"]
    F --> G["Test Label Mapping"]
    G --> H["Enable Auto-Labeling"]
```

Sources: [docs/advanced/auto_labelling_config.md]()

### 1. Select a Template

Auto-labeling templates in Doccano define how to interact with external APIs. They can be:
- Pre-defined templates for services like Amazon Comprehend or Google Cloud NLP
- Custom REST API templates for your own services

To select a template:
1. Navigate to the project settings page
2. Open the "Auto Labeling" tab
3. Click the "Create" button
4. Select a template from the dropdown menu

Sources: [backend/auto_labeling/views.py:32-39](), [docs/advanced/auto_labelling_config.md:17-21]()

### 2. Set Request Parameters

After selecting a template, you need to configure the parameters required to send a request to the external API. These parameters vary depending on the selected template.

For example, Amazon Comprehend Sentiment Analysis requires:
- AWS access key
- AWS secret access key
- Region name
- Language code

For custom REST APIs, you typically need:
- URL
- HTTP method
- Request headers and body

Sources: [backend/auto_labeling/views.py:69-115](), [docs/advanced/auto_labelling_config.md:23-38]()

### 3. Specify Response Mapping

The response mapping template defines how to extract label information from the API response. Doccano uses Jinja2 templating language for this mapping.

The mapping template format depends on the task type:

```
Text Classification:
[{ "label": "Category" }, ...]

Sequence Labeling:
[{ "label": "Entity", "start_offset": 0, "end_offset": 5 }, ...]

Sequence to Sequence:
[{ "text": "Translation" }, ...]
```

You can access the entire API response through the `input` variable in the template.

Sources: [backend/auto_labeling/views.py:118-133](), [docs/advanced/auto_labelling_config.md:40-67]()

### 4. Specify Label Mapping

The label mapping allows you to map labels from the external API to the labels defined in your Doccano project. For example, if your API returns "POSITIVE" but you've defined the label as "positive" in Doccano, you need to map "POSITIVE" to "positive".

To add a label mapping:
1. Click the "Add" button
2. Fill in the "From" field with the API's label
3. Fill in the "To" field with the corresponding Doccano label

Sources: [backend/auto_labeling/views.py:136-147](), [docs/advanced/auto_labelling_config.md:69-79]()

### 5. Enable Auto-Labeling

Once you've configured the auto-labeling settings, you can enable it for your project:
1. Navigate to the annotation page
2. Click the "Auto Labeling" button
3. Toggle the "Slide" button to enable the feature

When enabled, each new document you view will be automatically labeled using the configured auto-labeling service.

Sources: [docs/advanced/auto_labelling_config.md:81-87]()

## System Architecture

The auto-labeling system is integrated with Doccano's backend and provides several API endpoints for configuring and testing auto-labeling functionality.

```mermaid
flowchart TB
    subgraph "Frontend"
        A["Auto-Labeling UI"]
    end
    
    subgraph "Backend API"
        B["TemplateListAPI"]
        C["TemplateDetailAPI"]
        D["ConfigList"]
        E["ConfigDetail"]
        F["RestAPIRequestTesting"]
        G["LabelExtractorTesting"]
        H["LabelMapperTesting"]
        I["AutomatedLabeling"]
    end
    
    subgraph "Pipeline"
        J["execute_pipeline()"]
        K["RequestModelFactory"]
        L["MappingTemplate"]
        M["PostProcessor"]
    end
    
    subgraph "Database"
        N["AutoLabelingConfig"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    
    I --> J
    J --> K
    J --> L
    J --> M
    
    D --> N
    E --> N
    I --> N
```

Sources: [backend/auto_labeling/urls.py](), [backend/auto_labeling/views.py](), [backend/auto_labeling/pipeline/execution.py]()

### API Endpoints

Doccano provides the following API endpoints for auto-labeling:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/auto-labeling/templates` | GET | List available templates |
| `/auto-labeling/templates/<option_name>` | GET | Get details for a specific template |
| `/auto-labeling/configs` | GET, POST | List or create auto-labeling configurations |
| `/auto-labeling/configs/<config_id>` | GET, PUT, DELETE | Manage a specific configuration |
| `/auto-labeling/request-testing` | POST | Test API request parameters |
| `/auto-labeling/label-extractor-testing` | POST | Test label extraction from a response |
| `/auto-labeling/label-mapper-testing` | POST | Test label mapping |
| `/auto-labeling` | POST | Apply auto-labeling to an example |

Sources: [backend/auto_labeling/urls.py:14-37]()

### Auto-Labeling Configuration Model

The `AutoLabelingConfig` model stores auto-labeling configurations for a project and contains the following key fields:

```mermaid
classDiagram
    class AutoLabelingConfig {
        +project: ForeignKey
        +model_name: CharField
        +model_attrs: JSONField
        +template: TextField
        +label_mapping: JSONField
        +task_type: CharField
    }
```

- `project`: The project this configuration belongs to
- `model_name`: The name of the auto-labeling model/service
- `model_attrs`: Parameters required by the model/service
- `template`: Template for mapping API responses to labels
- `label_mapping`: Mapping from API labels to Doccano labels
- `task_type`: Type of task (Category, Span, or Text)

Sources: [backend/auto_labeling/views.py:51-66]()

### Pipeline Execution

When auto-labeling is triggered, the `execute_pipeline` function orchestrates the process:

```mermaid
flowchart TB
    A["execute_pipeline()"] --> B["get_label_collection()"]
    A --> C["RequestModelFactory.create()"]
    A --> D["MappingTemplate()"]
    A --> E["PostProcessor()"]
    A --> F["pipeline()"]
    F --> G["create_labels()"]
```

The function:
1. Gets the appropriate label collection based on the task type
2. Creates a request model with the configured attributes
3. Creates a mapping template with the configured template
4. Creates a post-processor with the configured label mapping
5. Executes the pipeline
6. Creates labels in the format expected by Doccano

Sources: [backend/auto_labeling/pipeline/execution.py:18-29](), [backend/auto_labeling/views.py:149-162]()

## Using Pre-defined Services

### Example: Amazon Comprehend Sentiment Analysis

To configure auto-labeling with Amazon Comprehend Sentiment Analysis:

1. **Select Template**: Choose "Amazon Comprehend Sentiment Analysis" from the dropdown.

2. **Set Parameters**:
   - aws_access_key: Your AWS access key
   - aws_secret_access_key: Your AWS secret access key
   - region_name: AWS region (e.g., "us-west-2")
   - language_code: Language code (e.g., "en")

3. **Test Parameters**: Enter a sample text (e.g., "I like you") and test the parameters.

4. **Specify Response Mapping**: The template should look like:
   ```json
   [
     {
       "label": "{{ input.Sentiment }}"
     }
   ]
   ```

5. **Specify Label Mapping**: Map API labels to Doccano labels, for example:
   - From: "POSITIVE" To: "positive"
   - From: "NEGATIVE" To: "negative"
   - From: "NEUTRAL" To: "neutral"

6. **Enable Auto-Labeling**: Navigate to the annotation page and enable auto-labeling.

Sources: [docs/advanced/auto_labelling_config.md:17-87]()

## Using Custom REST API

### Example: Custom Sentiment Analysis API

To configure auto-labeling with a custom REST API:

1. **Select Template**: Choose "Custom REST Request" from the dropdown.

2. **Set Parameters**:
   - url: URL of your API (e.g., "http://127.0.0.1:5000/")
   - method: HTTP method (e.g., "POST")
   - Body: Add a key "text" with value "{{ text }}" (this is a placeholder that will be replaced with the actual text)

3. **Test Parameters**: Enter a sample text and test the parameters.

4. **Specify Response Mapping**: Assuming your API returns a response like `{"label": "NEG"}`, the template should look like:
   ```json
   [
     {
       "label": "{{ input.label }}"
     }
   ]
   ```

5. **Specify Label Mapping**: Map API labels to Doccano labels, for example:
   - From: "POS" To: "positive"
   - From: "NEG" To: "negative"

6. **Enable Auto-Labeling**: Navigate to the annotation page and enable auto-labeling.

Sources: [docs/advanced/auto_labelling_config.md:89-161]()

## Troubleshooting

### Common Issues

1. **Connection Error**: If you encounter a connection error, check if the API URL is correct and accessible from your Doccano server.
   - Error: "Failed to establish a connection. Please check the URL or network."
   - Solution: Verify the URL and network connectivity.

2. **Authentication Error**: If using AWS services, you might encounter authentication errors.
   - Error: "The security token included in the request is invalid."
   - Solution: Verify your AWS credentials.

3. **Mapping Error**: If the API response cannot be mapped correctly.
   - Error: "The response cannot be mapped. You might need to change the template."
   - Solution: Check your response mapping template.

4. **Response Decode Error**: If the API response is not valid JSON.
   - Error: "The response cannot be decoded. Please try to return the response in dictionary or list format."
   - Solution: Ensure your API returns valid JSON.

5. **Sample Data Exception**: If the response doesn't produce any labels.
   - Error: "The response is empty. Maybe the sample data is not appropriate."
   - Solution: Try a different sample text or check your API response.

Sources: [backend/auto_labeling/exceptions.py:1-30]()

### Tips for Successful Auto-Labeling

1. Always test your configuration with sample data before enabling auto-labeling.
2. Ensure your label mapping is complete and matches the labels defined in your project.
3. For custom APIs, make sure your API is reliably accessible from the Doccano server.
4. Remember that auto-labeling is meant to assist human annotators, not replace them. Review auto-generated labels for accuracy.

Sources: [docs/advanced/auto_labelling_config.md](), [backend/auto_labeling/views.py:149-162]()

---

# Page: Supported Services

# Supported Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [backend/auto_labeling/exceptions.py](backend/auto_labeling/exceptions.py)
- [backend/auto_labeling/pipeline/__init__.py](backend/auto_labeling/pipeline/__init__.py)
- [backend/auto_labeling/pipeline/execution.py](backend/auto_labeling/pipeline/execution.py)
- [backend/auto_labeling/tests/test_views.py](backend/auto_labeling/tests/test_views.py)
- [backend/auto_labeling/urls.py](backend/auto_labeling/urls.py)
- [backend/auto_labeling/views.py](backend/auto_labeling/views.py)
- [docker/.env.example](docker/.env.example)
- [docs/advanced/auto_labelling_config.md](docs/advanced/auto_labelling_config.md)
- [docs/images/auto-labeling/custom_rest_request_body.png](docs/images/auto-labeling/custom_rest_request_body.png)
- [docs/images/auto-labeling/custom_rest_request_parameters.png](docs/images/auto-labeling/custom_rest_request_parameters.png)
- [docs/images/auto-labeling/custom_rest_request_template.png](docs/images/auto-labeling/custom_rest_request_template.png)
- [docs/images/auto-labeling/custom_rest_request_test_parameters.png](docs/images/auto-labeling/custom_rest_request_test_parameters.png)
- [docs/install_and_upgrade_doccano.md](docs/install_and_upgrade_doccano.md)

</details>



This page documents the auto-labeling services that Doccano can integrate with to automate the annotation process. It provides a comprehensive list of pre-configured external services as well as details on how to set up custom service integrations. For information about configuring auto-labeling, please see [Configuring Auto-Labeling](#7.1).

## Auto-Labeling Service Overview

Auto-labeling is a feature that allows you to connect with external APIs to automatically generate annotations. This can significantly speed up the annotation process by providing initial labels that human annotators can then review and correct.

```mermaid
flowchart TB
    subgraph "Auto-Labeling System"
        direction TB
        API["External API Integration"]
        Template["Response Mapping<br>(Jinja2 Template)"]
        Mapper["Label Mapping"]
        Pipeline["Auto-Labeling Pipeline"]
        
        API --> |"Request/Response"| Template
        Template --> |"Extracted Labels"| Mapper
        Mapper --> |"Project Labels"| Pipeline
    end
    
    User["User"] --> |"Configure"| API
    User --> |"Configure"| Template
    User --> |"Configure"| Mapper
    
    Dataset["Example Document"] --> Pipeline
    Pipeline --> |"Auto Generated Labels"| Annotations["Document Annotations"]
    
    Annotations --> |"Review/Edit"| User
```

Sources:
- [backend/auto_labeling/views.py:1-162]()
- [backend/auto_labeling/pipeline/execution.py:1-30]()
- [docs/advanced/auto_labelling_config.md:1-162]()

## Auto-Labeling Architecture

The auto-labeling system is composed of several components that work together to create a pipeline for processing documents and generating labels.

```mermaid
classDiagram
    class RequestModelFactory {
        +create(model_name, attributes)
        +find(model_name)
    }
    
    class MappingTemplate {
        +label_collection
        +template
        +render(response)
    }
    
    class PostProcessor {
        +label_mapping
        +transform(labels)
    }
    
    class LabelCollection {
        +ClassificationLabels
        +SequenceLabels
        +Seq2seqLabels
    }
    
    class AutoLabelingConfig {
        +model_name
        +model_attrs
        +template
        +label_mapping
        +task_type
    }
    
    class Pipeline {
        +execute_pipeline(data, config)
    }
    
    AutoLabelingConfig --> RequestModelFactory: uses
    AutoLabelingConfig --> MappingTemplate: uses
    AutoLabelingConfig --> PostProcessor: uses
    MappingTemplate --> LabelCollection: uses
    Pipeline --> RequestModelFactory: uses
    Pipeline --> MappingTemplate: uses
    Pipeline --> PostProcessor: uses
```

Sources:
- [backend/auto_labeling/pipeline/execution.py:1-30]()
- [backend/auto_labeling/views.py:22-29]()

## Supported Service Types

Doccano supports two types of auto-labeling services:

1. **Pre-defined Templates**: Ready-to-use integrations with popular services that require minimal configuration.
2. **Custom REST Request**: A flexible option that allows you to integrate with any REST API service.

### Task Type Compatibility

Different auto-labeling services may be compatible with specific annotation task types:

| Task Type | Description | Compatible Label Types |
|-----------|-------------|------------------------|
| Document Classification | Assigning categories to entire documents | Category |
| Sequence Labeling | Identifying and labeling spans of text (NER) | Span |
| Sequence to Sequence | Generating text from input text | Text |

Sources:
- [backend/auto_labeling/pipeline/execution.py:18-19]()
- [backend/auto_labeling/tests/test_views.py:74-250]()

## Pre-defined Services

Doccano includes templates for the following pre-configured services:

### 1. Amazon Comprehend Sentiment Analysis

A natural language processing service that uses machine learning to find insights and relationships in text.

**Task Type Compatibility**: Document Classification

**Required Parameters**:
- `aws_access_key`: AWS access key
- `aws_secret_access_key`: AWS secret access key 
- `region_name`: AWS region (e.g., `us-east-1`)
- `language_code`: Language code (e.g., `en`)

**Response Format**:
```json
{
  "Sentiment": "NEUTRAL",
  "SentimentScore": {
    "Positive": 0.004438233096152544,
    "Negative": 0.0005306027014739811,
    "Neutral": 0.9950305223464966,
    "Mixed": 0.00000058083844578505
  }
}
```

**Default Template**:
```json
[
  {
    "label": "{{ input.Sentiment }}"
  }
]
```

### 2. Google Cloud Platform (GCP) Entity Analysis

Identifies entities within text and classifies them into predefined categories.

**Task Type Compatibility**: Sequence Labeling

**Required Parameters**:
- `key`: GCP API key
- `type`: Text type (e.g., `PLAIN_TEXT`)
- `language`: Language code (e.g., `en`)

Sources:
- [backend/auto_labeling/tests/test_views.py:51-53]()
- [docs/advanced/auto_labelling_config.md:26-32]()
- [backend/auto_labeling/tests/test_views.py:83-93]()

## Custom REST Request

Custom REST Request allows you to integrate with any API service that isn't already pre-configured in Doccano.

### Configuration Parameters

| Parameter | Description |
|-----------|-------------|
| `url` | The endpoint URL of the API |
| `method` | HTTP method (GET, POST, etc.) |
| `headers` | HTTP headers to include in the request |
| `body` | Request body (for POST requests) |
| `text` | The placeholder for the document text (`{{ text }}`) |

### Setting Up Custom REST Request

1. Choose "Custom REST Request" from the template dropdown
2. Configure the connection parameters (URL, method, headers)
3. Set up the request body with the text placeholder
4. Configure the response mapping template to extract labels
5. Set up label mapping to match external labels with project labels

```mermaid
sequenceDiagram
    participant User as "User"
    participant Doccano as "Doccano"
    participant API as "External API"
    
    User->>Doccano: Configure Custom REST Request
    User->>Doccano: Set URL, method, headers
    User->>Doccano: Configure request body
    User->>Doccano: Create response mapping template
    User->>Doccano: Configure label mapping
    User->>Doccano: Enable auto-labeling
    
    Doccano->>API: Send request with document text
    API->>Doccano: Return API response
    Doccano->>Doccano: Extract labels using template
    Doccano->>Doccano: Map to project labels
    Doccano->>Doccano: Create annotations
    
    User->>Doccano: Review and edit auto-generated labels
```

Sources:
- [docs/advanced/auto_labelling_config.md:91-162]()
- [backend/auto_labeling/tests/test_views.py:48-76]()

## Error Handling

The auto-labeling system includes error handling for various failure scenarios:

| Error Type | Description |
|------------|-------------|
| `URLConnectionError` | Failed to establish a connection to the API |
| `AWSTokenError` | Invalid AWS security token |
| `ResponseJSONDecodeError` | Response cannot be decoded as JSON |
| `TemplateMappingError` | Template cannot map the API response |
| `SampleDataException` | Sample data does not return any labels |

Sources:
- [backend/auto_labeling/exceptions.py:1-31]()
- [backend/auto_labeling/views.py:91-101]()

## API Endpoints

The auto-labeling feature exposes several API endpoints to manage templates, configurations, and testing:

| Endpoint | Description | Method |
|----------|-------------|--------|
| `/auto-labeling/templates` | List available templates | GET |
| `/auto-labeling/templates/<option_name>` | Get template details | GET |
| `/auto-labeling/configs` | List and create configurations | GET, POST |
| `/auto-labeling/configs/<config_id>` | Update, view, or delete a configuration | GET, PUT, DELETE |
| `/auto-labeling/request-testing` | Test API request | POST |
| `/auto-labeling/label-extractor-testing` | Test label extraction | POST |
| `/auto-labeling/label-mapper-testing` | Test label mapping | POST |
| `/auto-labeling` | Apply auto-labeling to an example | POST |

Sources:
- [backend/auto_labeling/urls.py:1-37]()
- [backend/auto_labeling/views.py:32-162]()

## Auto-Labeling Pipeline Execution

When auto-labeling is enabled, the following process occurs for each document:

1. The appropriate `RequestModel` is created based on the configuration
2. A `MappingTemplate` is created with the appropriate label collection
3. A `PostProcessor` is created with the label mapping
4. The pipeline executes by:
   - Sending the document text to the external API
   - Mapping the response to labels using the template
   - Transforming the labels using the post-processor
   - Creating annotations in the project

```mermaid
flowchart LR
    Data["Document Data"] --> Pipeline["execute_pipeline()"]
    Config["AutoLabelingConfig"] --> Pipeline
    
    subgraph "Pipeline Components"
        RequestModel["RequestModel"]
        Template["MappingTemplate"]
        PostProcessor["PostProcessor"]
    end
    
    Pipeline --> RequestModel
    Pipeline --> Template
    Pipeline --> PostProcessor
    
    RequestModel --> API["External API"]
    API --> Response["API Response"]
    Response --> Template
    Template --> ExLabels["Extracted Labels"]
    ExLabels --> PostProcessor
    PostProcessor --> FinalLabels["Mapped Labels"]
    
    FinalLabels --> |"save()"| DB["Database"]
```

Sources:
- [backend/auto_labeling/pipeline/execution.py:22-29]()
- [backend/auto_labeling/views.py:150-162]()

## Label Types

The auto-labeling system supports three types of labels, corresponding to the main annotation tasks in Doccano:

### 1. Category (Classification Labels)

Used for document classification tasks. Each label has the format:
```json
[{ "label": "Category_Name" }, ...]
```

### 2. Span (Sequence Labels)

Used for sequence labeling tasks (like NER). Each label has the format:
```json
[{ "label": "Entity_Type", "start_offset": 0, "end_offset": 5 }, ...]
```

### 3. Text (Seq2seq Labels)

Used for sequence-to-sequence tasks. Each label has the format:
```json
[{ "text": "Generated_Text" }, ...]
```

Sources:
- [backend/auto_labeling/pipeline/execution.py:1-19]()
- [backend/auto_labeling/tests/test_views.py:160-250]()
- [docs/advanced/auto_labelling_config.md:44-53]()

## Deployment Considerations

When deploying Doccano with auto-labeling capabilities, consider the following:

1. **API Credentials**: Secure storage of API keys, access tokens, etc.
2. **Rate Limits**: Be aware of rate limits imposed by external services
3. **Costs**: Many external APIs have usage-based pricing
4. **Network Access**: Ensure the Doccano server has network access to the external APIs
5. **Task Queue**: Auto-labeling uses Celery for asynchronous processing, ensure it's properly configured

Sources:
- [docs/install_and_upgrade_doccano.md:103-135]()
- [docker/.env.example:1-17]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/migrations/0031_auto_20220127_0032.py](backend/api/migrations/0031_auto_20220127_0032.py)
- [backend/api/urls.py](backend/api/urls.py)
- [backend/auto_labeling/exceptions.py](backend/auto_labeling/exceptions.py)
- [backend/auto_labeling/pipeline/__init__.py](backend/auto_labeling/pipeline/__init__.py)
- [backend/auto_labeling/pipeline/execution.py](backend/auto_labeling/pipeline/execution.py)
- [backend/auto_labeling/pipeline/labels.py](backend/auto_labeling/pipeline/labels.py)
- [backend/auto_labeling/tests/test_views.py](backend/auto_labeling/tests/test_views.py)
- [backend/auto_labeling/urls.py](backend/auto_labeling/urls.py)
- [backend/auto_labeling/views.py](backend/auto_labeling/views.py)
- [backend/labels/__init__.py](backend/labels/__init__.py)
- [backend/labels/admin.py](backend/labels/admin.py)
- [backend/labels/apps.py](backend/labels/apps.py)
- [backend/labels/managers.py](backend/labels/managers.py)
- [backend/labels/migrations/0002_rename_annotationrelations_relation.py](backend/labels/migrations/0002_rename_annotationrelations_relation.py)
- [backend/labels/migrations/0006_rename_relation_relationold.py](backend/labels/migrations/0006_rename_relation_relationold.py)
- [backend/labels/migrations/0010_rename_relationnew_relation.py](backend/labels/migrations/0010_rename_relationnew_relation.py)
- [backend/labels/migrations/0015_create_boundingbox_table.py](backend/labels/migrations/0015_create_boundingbox_table.py)
- [backend/labels/migrations/0016_segmentation.py](backend/labels/migrations/0016_segmentation.py)
- [backend/labels/migrations/__init__.py](backend/labels/migrations/__init__.py)
- [backend/labels/models.py](backend/labels/models.py)
- [backend/labels/permissions.py](backend/labels/permissions.py)
- [backend/labels/serializers.py](backend/labels/serializers.py)
- [backend/labels/tests/test_bbox.py](backend/labels/tests/test_bbox.py)
- [backend/labels/urls.py](backend/labels/urls.py)
- [backend/labels/views.py](backend/labels/views.py)
- [backend/metrics/urls.py](backend/metrics/urls.py)
- [backend/metrics/views.py](backend/metrics/views.py)

</details>



This document provides a comprehensive reference for Doccano's REST API, which allows programmatic interaction with the annotation platform. The API enables developers to manage projects, examples, annotations, and utilize auto-labeling features through HTTP requests.

For information about project setup and configuration, see [Installation & Deployment](#2). For details on how to use the web interface, refer to [Annotation Interfaces](#6).

## API Overview

Doccano's API follows RESTful principles and uses standard HTTP methods:

- `GET`: Retrieve resources
- `POST`: Create resources
- `PUT`/`PATCH`: Update resources
- `DELETE`: Remove resources

All API endpoints require authentication, and most endpoints require specific permissions based on the user's role in the project.

## Authentication

Most API endpoints require authentication. The API uses token-based authentication, which requires including an authentication token in the request headers:

```
Authorization: Token YOUR_AUTH_TOKEN
```

## API Endpoints Structure

### API Endpoint Organization

```mermaid
graph TB
    API["Doccano API"] --> ProjectAPI["Project Management"]
    API --> ExampleAPI["Example Management"]
    API --> AnnotationAPI["Annotation API"]
    API --> AutoLabelingAPI["Auto-Labeling API"]
    API --> MetricsAPI["Metrics API"]
    
    ProjectAPI -->|"Project CRUD"| ProjectCRUD["Project Operations"]
    ProjectAPI -->|"Member Management"| MemberAPI["Member Operations"]
    ProjectAPI -->|"Label Type Management"| LabelTypeAPI["Label Type Operations"]
    
    ExampleAPI -->|"Example CRUD"| ExampleCRUD["Example Operations"]
    ExampleAPI -->|"Import/Export"| ImportExportAPI["Import/Export Operations"]
    
    AnnotationAPI --> CategoryAPI["Category Endpoints"]
    AnnotationAPI --> SpanAPI["Span Endpoints"]
    AnnotationAPI --> TextLabelAPI["Text Label Endpoints"]
    AnnotationAPI --> RelationAPI["Relation Endpoints"]
    AnnotationAPI --> BoundingBoxAPI["Bounding Box Endpoints"]
    AnnotationAPI --> SegmentationAPI["Segmentation Endpoints"]
    
    AutoLabelingAPI --> TemplateAPI["Template Endpoints"]
    AutoLabelingAPI --> ConfigAPI["Config Endpoints"]
    AutoLabelingAPI --> TestingAPI["Testing Endpoints"]
    AutoLabelingAPI --> ExecutionAPI["Execution Endpoint"]
    
    MetricsAPI --> ProgressAPI["Progress Endpoints"]
    MetricsAPI --> DistributionAPI["Distribution Endpoints"]
```

Sources: [backend/labels/urls.py](), [backend/auto_labeling/urls.py](), [backend/metrics/urls.py]()

### API Resources Relationship

```mermaid
erDiagram
    Project ||--o{ Example : "contains"
    Project ||--o{ CategoryType : "defines"
    Project ||--o{ SpanType : "defines"
    Project ||--o{ RelationType : "defines"
    Project ||--o{ AutoLabelingConfig : "configures"
    Project ||--o{ Member : "has"
    
    Example ||--o{ Category : "has"
    Example ||--o{ Span : "has"
    Example ||--o{ TextLabel : "has"
    Example ||--o{ BoundingBox : "has"
    Example ||--o{ Segmentation : "has"
    Example ||--o{ Relation : "has"
    
    Span ||--o{ Relation : "connects"
    
    CategoryType ||--o{ Category : "instantiates"
    SpanType ||--o{ Span : "instantiates"
    RelationType ||--o{ Relation : "instantiates"
    CategoryType ||--o{ BoundingBox : "instantiates"
    CategoryType ||--o{ Segmentation : "instantiates"
    
    User ||--o{ Member : "is"
    User ||--o{ Category : "creates"
    User ||--o{ Span : "creates"
    User ||--o{ TextLabel : "creates"
    User ||--o{ BoundingBox : "creates"
    User ||--o{ Segmentation : "creates"
    User ||--o{ Relation : "creates"
```

Sources: [backend/labels/models.py](), [backend/labels/serializers.py]()

## Annotation Endpoints

Annotation endpoints allow creation, retrieval, updating, and deletion of labels for examples.

### Common Features Across Annotation Endpoints

All annotation endpoints:
- Require authentication
- Require project membership
- Filter results by user for non-collaborative projects
- Automatically associate the authenticated user with created annotations
- Use similar URL patterns based on the annotation type

### Category Endpoints

Categories represent document-level classifications.

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/examples/{example_id}/categories` | List categories for an example |
| POST | `/examples/{example_id}/categories` | Create a category |
| GET | `/examples/{example_id}/categories/{annotation_id}` | Get a specific category |
| PUT | `/examples/{example_id}/categories/{annotation_id}` | Update a category |
| DELETE | `/examples/{example_id}/categories/{annotation_id}` | Delete a category |
| DELETE | `/examples/{example_id}/categories` | Delete all categories for an example |

Request format for creating a category:
```json
{
  "label": 1
}
```

Response format:
```json
{
  "id": 1,
  "prob": 0.0,
  "user": 1,
  "example": 1,
  "created_at": "2023-01-01T00:00:00Z",
  "updated_at": "2023-01-01T00:00:00Z",
  "label": 1
}
```

Sources: [backend/labels/views.py:81-93](), [backend/labels/serializers.py:8-23]()

### Span Endpoints

Spans represent text selections with labels (e.g., named entities).

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/examples/{example_id}/spans` | List spans for an example |
| POST | `/examples/{example_id}/spans` | Create a span |
| GET | `/examples/{example_id}/spans/{annotation_id}` | Get a specific span |
| PUT | `/examples/{example_id}/spans/{annotation_id}` | Update a span |
| DELETE | `/examples/{example_id}/spans/{annotation_id}` | Delete a span |
| DELETE | `/examples/{example_id}/spans` | Delete all spans for an example |

Request format for creating a span:
```json
{
  "label": 1,
  "start_offset": 0,
  "end_offset": 5
}
```

Response format:
```json
{
  "id": 1,
  "prob": 0.0,
  "user": 1,
  "example": 1,
  "created_at": "2023-01-01T00:00:00Z",
  "updated_at": "2023-01-01T00:00:00Z",
  "label": 1,
  "start_offset": 0,
  "end_offset": 5
}
```

Notes:
- Spans cannot overlap in projects where `allow_overlapping` is set to false
- Constraints ensure that `start_offset < end_offset` and both values are non-negative

Sources: [backend/labels/views.py:96-103](), [backend/labels/serializers.py:26-43](), [backend/labels/models.py:43-86]()

### Text Label Endpoints

Text labels are used for sequence-to-sequence tasks (e.g., translation, summarization).

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/examples/{example_id}/texts` | List text labels for an example |
| POST | `/examples/{example_id}/texts` | Create a text label |
| GET | `/examples/{example_id}/texts/{annotation_id}` | Get a specific text label |
| PUT | `/examples/{example_id}/texts/{annotation_id}` | Update a text label |
| DELETE | `/examples/{example_id}/texts/{annotation_id}` | Delete a text label |
| DELETE | `/examples/{example_id}/texts` | Delete all text labels for an example |

Request format for creating a text label:
```json
{
  "text": "Sample text output"
}
```

Response format:
```json
{
  "id": 1,
  "prob": 0.0,
  "user": 1,
  "example": 1,
  "created_at": "2023-01-01T00:00:00Z",
  "updated_at": "2023-01-01T00:00:00Z",
  "text": "Sample text output"
}
```

Sources: [backend/labels/views.py:106-113](), [backend/labels/serializers.py:46-60]()

### Relation Endpoints

Relations represent connections between spans.

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/examples/{example_id}/relations` | List relations for an example |
| POST | `/examples/{example_id}/relations` | Create a relation |
| GET | `/examples/{example_id}/relations/{annotation_id}` | Get a specific relation |
| PUT | `/examples/{example_id}/relations/{annotation_id}` | Update a relation |
| DELETE | `/examples/{example_id}/relations/{annotation_id}` | Delete a relation |
| DELETE | `/examples/{example_id}/relations` | Delete all relations for an example |

Request format for creating a relation:
```json
{
  "from_id": 1,
  "to_id": 2,
  "type": 1
}
```

Response format:
```json
{
  "id": 1,
  "prob": 0.0,
  "user": 1,
  "example": 1,
  "created_at": "2023-01-01T00:00:00Z",
  "updated_at": "2023-01-01T00:00:00Z",
  "from_id": 1,
  "to_id": 2,
  "type": 1
}
```

Notes:
- Both `from_id` and `to_id` must reference spans in the same example

Sources: [backend/labels/views.py:116-123](), [backend/labels/serializers.py:63-70](), [backend/labels/models.py:108-130]()

### Bounding Box Endpoints

Bounding boxes represent rectangular regions in images.

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/examples/{example_id}/bboxes` | List bounding boxes for an example |
| POST | `/examples/{example_id}/bboxes` | Create a bounding box |
| GET | `/examples/{example_id}/bboxes/{annotation_id}` | Get a specific bounding box |
| PUT | `/examples/{example_id}/bboxes/{annotation_id}` | Update a bounding box |
| DELETE | `/examples/{example_id}/bboxes/{annotation_id}` | Delete a bounding box |
| DELETE | `/examples/{example_id}/bboxes` | Delete all bounding boxes for an example |

Request format for creating a bounding box:
```json
{
  "label": 1,
  "x": 10.0,
  "y": 10.0,
  "width": 100.0,
  "height": 50.0
}
```

Response format:
```json
{
  "id": 1,
  "uuid": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "prob": 0.0,
  "user": 1,
  "example": 1,
  "created_at": "2023-01-01T00:00:00Z",
  "updated_at": "2023-01-01T00:00:00Z",
  "label": 1,
  "x": 10.0,
  "y": 10.0,
  "width": 100.0,
  "height": 50.0
}
```

Notes:
- All coordinates and dimensions must be non-negative

Sources: [backend/labels/views.py:126-133](), [backend/labels/serializers.py:73-93](), [backend/labels/models.py:133-148]()

### Segmentation Endpoints

Segmentations represent polygonal regions in images.

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/examples/{example_id}/segments` | List segmentations for an example |
| POST | `/examples/{example_id}/segments` | Create a segmentation |
| GET | `/examples/{example_id}/segments/{annotation_id}` | Get a specific segmentation |
| PUT | `/examples/{example_id}/segments/{annotation_id}` | Update a segmentation |
| DELETE | `/examples/{example_id}/segments/{annotation_id}` | Delete a segmentation |
| DELETE | `/examples/{example_id}/segments` | Delete all segmentations for an example |

Request format for creating a segmentation:
```json
{
  "label": 1,
  "points": [[10, 10], [100, 10], [100, 100], [10, 100]]
}
```

Response format:
```json
{
  "id": 1,
  "uuid": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "prob": 0.0,
  "user": 1,
  "example": 1,
  "created_at": "2023-01-01T00:00:00Z",
  "updated_at": "2023-01-01T00:00:00Z",
  "label": 1,
  "points": [[10, 10], [100, 10], [100, 100], [10, 100]]
}
```

Sources: [backend/labels/views.py:136-143](), [backend/labels/serializers.py:96-113](), [backend/labels/models.py:151-155]()

## Auto-Labeling Endpoints

Auto-labeling allows integration with external APIs for automated annotation.

### Template Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/auto-labeling/templates` | List available templates |
| GET | `/auto-labeling/templates/{option_name}` | Get a specific template |

Query parameters for template listing:
- `task_name`: Filter templates by task type (e.g., "DocumentClassification")

Response example for template list:
```json
[
  "Custom REST Request",
  "Amazon Comprehend Sentiment Analysis",
  "GCP Entity Analysis"
]
```

Response example for template detail:
```json
{
  "name": "Amazon Comprehend Sentiment Analysis",
  "description": "Template for Amazon Comprehend sentiment analysis",
  "template": "..."
}
```

Sources: [backend/auto_labeling/urls.py:14-20](), [backend/auto_labeling/views.py:32-47]()

### Configuration Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/auto-labeling/configs` | List auto-labeling configurations |
| POST | `/auto-labeling/configs` | Create an auto-labeling configuration |
| GET | `/auto-labeling/configs/{config_id}` | Get a specific configuration |
| PUT | `/auto-labeling/configs/{config_id}` | Update a configuration |
| DELETE | `/auto-labeling/configs/{config_id}` | Delete a configuration |

Request format for creating a configuration:
```json
{
  "model_name": "Amazon Comprehend Sentiment Analysis",
  "model_attrs": {
    "aws_access_key": "your_access_key",
    "aws_secret_access_key": "your_secret_key",
    "region_name": "us-east-1",
    "language_code": "en"
  },
  "template": "...",
  "label_mapping": {
    "POSITIVE": "Positive",
    "NEGATIVE": "Negative",
    "NEUTRAL": "Neutral",
    "MIXED": "Mixed"
  },
  "task_type": "Category"
}
```

Sources: [backend/auto_labeling/urls.py:21-22](), [backend/auto_labeling/views.py:50-66]()

### Testing Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/auto-labeling/request-testing` | Test a request model |
| POST | `/auto-labeling/label-extractor-testing` | Test label extraction |
| POST | `/auto-labeling/label-mapper-testing` | Test label mapping |

Request format for request testing:
```json
{
  "model_name": "GCP Entity Analysis",
  "model_attrs": {
    "key": "your_api_key",
    "type": "PLAIN_TEXT",
    "language": "en"
  },
  "text": "example text"
}
```

Request format for label extraction testing:
```json
{
  "response": { ... },
  "template": "...",
  "task_type": "Category"
}
```

Request format for label mapping testing:
```json
{
  "response": [{"label": "NEGATIVE"}],
  "label_mapping": {"NEGATIVE": "Negative"},
  "task_type": "Category"
}
```

Sources: [backend/auto_labeling/urls.py:23-35](), [backend/auto_labeling/views.py:69-147]()

### Execution Endpoint

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/auto-labeling` | Execute auto-labeling for an example |

Query parameters:
- `example`: ID of the example to auto-label

Response:
```json
{
  "ok": true
}
```

Notes:
- This endpoint applies all configured auto-labeling models to the specified example
- Labels are created with the authenticated user as the creator
- Duplicate labels are prevented based on project configuration

Sources: [backend/auto_labeling/urls.py:36](), [backend/auto_labeling/views.py:150-162]()

## Metrics Endpoints

Metrics endpoints provide information about annotation progress and distributions.

### Progress Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/progress` | Get annotation progress |
| GET | `/member-progress` | Get progress by project member |

Response format for progress:
```json
{
  "total": 100,
  "remaining": 40,
  "complete": 60
}
```

Response format for member progress:
```json
{
  "admin": {
    "complete": 40,
    "incomplete": 60
  },
  "annotator1": {
    "complete": 30,
    "incomplete": 70
  }
}
```

Sources: [backend/metrics/urls.py:12-13](), [backend/metrics/views.py:16-38]()

### Distribution Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/category-distribution` | Get category distribution |
| GET | `/relation-distribution` | Get relation distribution |
| GET | `/span-distribution` | Get span distribution |

Response format:
```json
{
  "admin": {
    "Positive": 25,
    "Negative": 15,
    "Neutral": 20
  },
  "annotator1": {
    "Positive": 18,
    "Negative": 12,
    "Neutral": 10
  }
}
```

Sources: [backend/metrics/urls.py:14-17](), [backend/metrics/views.py:41-66](), [backend/labels/managers.py:3-33]()

## Error Handling

The API uses standard HTTP status codes to indicate the success or failure of a request:

| Status Code | Description |
|-------------|-------------|
| 200 | OK - The request was successful |
| 201 | Created - The resource was successfully created |
| 204 | No Content - The request was successful (for DELETE operations) |
| 400 | Bad Request - The request was malformed or invalid |
| 401 | Unauthorized - Authentication is required |
| 403 | Forbidden - The user does not have permission |
| 404 | Not Found - The resource was not found |
| 500 | Internal Server Error - An unexpected error occurred |

### Specific Error Types

For auto-labeling, the API defines several specific error types:

| Error Type | Description |
|------------|-------------|
| URLConnectionError | Failed to establish a connection to the external API |
| AWSTokenError | Invalid security token for AWS services |
| SampleDataException | The response is empty or contains no labels |
| TemplateMappingError | Unable to map the API response using the provided template |
| ResponseJSONDecodeError | Unable to decode the API response as JSON |

Sources: [backend/auto_labeling/exceptions.py]()

## Permissions

API endpoints enforce different permission requirements:

| Permission | Description |
|------------|-------------|
| IsAuthenticated | User must be authenticated |
| IsProjectMember | User must be a member of the project |
| IsProjectAdmin | User must be an admin of the project |
| IsProjectStaffAndReadOnly | Project staff with read-only access |
| CanEditLabel | User can only edit their own labels (in non-collaborative projects) |

Sources: [backend/labels/permissions.py](), [backend/projects/permissions.py]()

## Typical API Workflow

```mermaid
sequenceDiagram
    participant Client
    participant API
    participant Database
    
    Client->>API: Authenticate
    API->>Client: Return token
    
    Client->>API: Create project
    API->>Database: Store project
    API->>Client: Return project details
    
    Client->>API: Define label types
    API->>Database: Store label types
    API->>Client: Return label types
    
    Client->>API: Import dataset
    API->>Database: Store examples
    API->>Client: Return success status
    
    Client->>API: Get examples
    API->>Database: Fetch examples
    API->>Client: Return examples
    
    Client->>API: Create annotation
    API->>Database: Store annotation
    API->>Client: Return annotation
    
    Client->>API: Configure auto-labeling
    API->>Database: Store configuration
    API->>Client: Return configuration
    
    Client->>API: Execute auto-labeling
    API->>Database: Store auto-generated labels
    API->>Client: Return success
    
    Client->>API: Get metrics
    API->>Database: Calculate metrics
    API->>Client: Return metrics
    
    Client->>API: Export annotations
    API->>Database: Retrieve annotations
    API->>Client: Return formatted annotations
```

Sources: Combined understanding from all provided files

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/mkdocs-deployment.yml](.github/workflows/mkdocs-deployment.yml)
- [.github/workflows/publish-image.yml](.github/workflows/publish-image.yml)
- [.github/workflows/pypi-publish.yml](.github/workflows/pypi-publish.yml)
- [.github/workflows/test-installation.yml](.github/workflows/test-installation.yml)
- [.gitignore](.gitignore)
- [backend/cli.py](backend/cli.py)
- [backend/config/settings/aws.py](backend/config/settings/aws.py)
- [backend/config/settings/gcp.py](backend/config/settings/gcp.py)
- [backend/examples/tests/test_example.py](backend/examples/tests/test_example.py)
- [backend/examples/views/example.py](backend/examples/views/example.py)
- [backend/labels/tests/test_category.py](backend/labels/tests/test_category.py)
- [backend/labels/tests/test_span.py](backend/labels/tests/test_span.py)
- [backend/labels/tests/test_text_label.py](backend/labels/tests/test_text_label.py)
- [backend/poetry.lock](backend/poetry.lock)
- [backend/pyproject.toml](backend/pyproject.toml)
- [docs/requirements.txt](docs/requirements.txt)
- [frontend/.eslintrc.js](frontend/.eslintrc.js)
- [frontend/assets/6737785.png](frontend/assets/6737785.png)
- [frontend/assets/images/demo/cat.jpeg](frontend/assets/images/demo/cat.jpeg)
- [frontend/components/tasks/image/RegionList.vue](frontend/components/tasks/image/RegionList.vue)
- [frontend/components/tasks/sequenceLabeling/EntityEditor.vue](frontend/components/tasks/sequenceLabeling/EntityEditor.vue)
- [frontend/components/tasks/sequenceLabeling/LabelingMenu.vue](frontend/components/tasks/sequenceLabeling/LabelingMenu.vue)
- [frontend/i18n/index.js](frontend/i18n/index.js)
- [frontend/jest.config.js](frontend/jest.config.js)
- [frontend/nuxt.config.js](frontend/nuxt.config.js)
- [frontend/package.json](frontend/package.json)
- [frontend/pages/demo/image-classification/index.vue](frontend/pages/demo/image-classification/index.vue)
- [frontend/pages/demo/object-detection/index.vue](frontend/pages/demo/object-detection/index.vue)
- [frontend/pages/demo/segmentation/index.vue](frontend/pages/demo/segmentation/index.vue)
- [frontend/plugins/vue-konva.js](frontend/plugins/vue-konva.js)
- [frontend/tsconfig.json](frontend/tsconfig.json)
- [frontend/vue-shim.d.ts](frontend/vue-shim.d.ts)
- [frontend/yarn.lock](frontend/yarn.lock)

</details>



This document provides comprehensive instructions for developers who want to set up a development environment and contribute to Doccano. It covers environment setup, project structure, development workflows, and best practices for both frontend and backend development. For information about general usage, see [Overview](#1).

## System Architecture

Doccano follows a modern web application architecture with a clear separation between frontend and backend components.

```mermaid
graph TB
    User["Browser"] <--> Frontend["Vue.js/Nuxt.js Frontend"]
    Frontend <--> Backend["Django REST API"]
    Backend <--> DB["Database (SQLite/PostgreSQL)"]
    Backend <--> TaskQueue["Celery Task Queue"]
    TaskQueue --> DataImport["Data Import/Export"]
    TaskQueue --> AutoLabeling["Auto Labeling Service"]
    
    subgraph "Frontend Layer"
        Frontend
    end
    
    subgraph "Backend Layer"
        Backend
        TaskQueue
        DataImport
        AutoLabeling
    end
    
    subgraph "Data Layer"
        DB
    end
```

Sources: [backend/cli.py](), [frontend/nuxt.config.js](), [backend/pyproject.toml]()

## Setting Up Development Environment

### Prerequisites

- Python 3.8+ (for backend)
- Node.js 18+ (for frontend)
- yarn (for frontend package management)
- Git

### Backend Setup

1. Clone the repository and navigate to the backend directory:
   ```bash
   git clone https://github.com/doccano/doccano.git
   cd doccano/backend
   ```

2. Install Poetry (dependency management tool) and dependencies:
   ```bash
   pip install poetry
   poetry install
   ```

3. Run database migrations and create an admin user:
   ```bash
   poetry run task wait_for_db
   poetry run task migrate
   poetry run python manage.py create_roles
   poetry run python manage.py create_admin --username admin --password password --email admin@example.com
   ```

4. Start the development server:
   ```bash
   poetry run python manage.py runserver
   ```

Sources: [backend/pyproject.toml](), [backend/cli.py]()

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd doccano/frontend
   ```

2. Install dependencies:
   ```bash
   yarn install
   ```

3. Start the development server:
   ```bash
   yarn dev
   ```

The frontend application will be available at http://localhost:3000 and will automatically proxy API requests to the backend at http://localhost:8000.

Sources: [frontend/package.json](), [frontend/nuxt.config.js]()

## Project Structure

### Backend Structure

The backend is built with Django and Django REST Framework with the following component organization:

```mermaid
graph TB
    Django["Django Project"] --> API["api: Core API & Middleware"]
    Django --> Config["config: Settings & URLs"]
    Django --> Projects["projects: Project Management"]
    Django --> Examples["examples: Example Management"]
    Django --> Labels["labels: Label Management"]
    Django --> ImportExport["data_import/data_export: I/O Management"]
    Django --> AutoLabeling["auto_labeling: ML Integration"]
    
    Projects --> ProjectModels["models.py: Project Models"]
    Projects --> ProjectViews["views.py: Project API Views"]
    Projects --> ProjectPermissions["permissions.py: Access Controls"]
    
    Examples --> ExampleModels["models.py: Example Models"]
    Examples --> ExampleViews["views.py: Example API Views"]
    
    Labels --> LabelModels["models.py: Label Type Models"]
    Labels --> LabelViews["views.py: Label API Views"]
```

Sources: [backend/examples/views/example.py](), [backend/cli.py](), [backend/pyproject.toml]()

### Frontend Structure

The frontend uses Vue.js with Nuxt.js for server-side rendering and follows this organization:

```mermaid
graph TB
    Nuxt["Nuxt.js Application"] --> Pages["pages: Route Pages"]
    Nuxt --> Components["components: Vue Components"]
    Nuxt --> Store["store: Vuex State Management"]
    Nuxt --> Services["services: API Client Services"]
    Nuxt --> Plugins["plugins: Vue Plugins"]
    
    Components --> TaskComponents["tasks: Annotation Components"]
    Components --> ProjectComponents["projects: Management Components"]
    Components --> SharedComponents["shared: Common UI Components"]
    
    TaskComponents --> TextClassification["textClassification"]
    TaskComponents --> SequenceLabeling["sequenceLabeling"]
    TaskComponents --> ImageClassification["imageClassification"]
    TaskComponents --> ObjectDetection["objectDetection"]
    TaskComponents --> Segmentation["segmentation"]
    
    Store --> AuthModule["auth.js: Authentication"]
    Store --> ProjectModule["project.js: Project Management"]
    Store --> ExampleModule["example.js: Example Management"]
```

Sources: [frontend/components/tasks/sequenceLabeling/EntityEditor.vue](), [frontend/pages/demo/image-classification/index.vue](), [frontend/nuxt.config.js]()

## Backend Development

### Key Components

#### Django Models

The core models in Doccano include:

- **Project**: Represents an annotation project with its settings and metadata
- **Example**: A data item to be annotated (text, image, audio)
- **Label Types**: Defines the possible annotations (Category, Span, Relation)
- **Labels**: The actual annotations applied to examples

Django models use inheritance for different label types:

```mermaid
graph TD
    Label["Label (Abstract Base)"] --> Category["Category: Classification Label"]
    Label --> Span["Span: Sequence Label"]
    Label --> TextLabel["TextLabel: Seq2Seq Label"]
    Label --> Relation["Relation: Entity Relation"]
```

Sources: [backend/labels/tests/test_span.py](), [backend/labels/tests/test_category.py](), [backend/labels/tests/test_text_label.py]()

#### API Views

The REST API is built with Django REST Framework viewsets:

- **ProjectViewSet**: Project CRUD operations
- **ExampleList**: List and create examples for a project
- **ExampleDetail**: Retrieve, update, delete examples
- **LabelList**: List and create labels for an example
- **LabelDetail**: Retrieve, update, delete labels

Sources: [backend/examples/views/example.py]()

#### Asynchronous Tasks

Long-running operations are handled by Celery tasks:

- Data import/export
- Auto-labeling

To run the Celery worker for development:

```bash
poetry run doccano task
```

Sources: [backend/cli.py]()

### Testing

Backend tests use Django's test framework and are organized by app:

```bash
# Run all tests
poetry run task test

# Run specific tests
poetry run python manage.py test examples.tests.test_example
```

Sources: [backend/examples/tests/test_example.py](), [backend/pyproject.toml]()

## Frontend Development

### Component Architecture

The frontend is organized around annotation task types, each with specialized components:

#### Text Classification
- `LabelGroup.vue`: Manages classification labels
- `DocumentClassification.vue`: Main annotation interface

#### Sequence Labeling (NER)
- `EntityEditor.vue`: Manages entity annotations
- `LabelingMenu.vue`: Label selection interface

#### Image Annotation
- `VBoundingBox.vue`: Bounding box creation for object detection
- `VSegmentation.vue`: Polygon creation for segmentation
- `RegionList.vue`: Manages annotated regions

Sources: [frontend/components/tasks/sequenceLabeling/EntityEditor.vue](), [frontend/components/tasks/sequenceLabeling/LabelingMenu.vue](), [frontend/components/tasks/image/RegionList.vue]()

### State Management

Vuex stores manage application state with modules for:

- Authentication (user login, roles)
- Projects (project listing, creation, configuration)
- Examples (data to be annotated)
- Labels (annotations)

### API Services

API communication is handled by services that use Axios for HTTP requests:

- `ProjectService`: Project CRUD operations
- `ExampleService`: Example management
- `LabelService`: Label operations

### Internationalization

Doccano supports multiple languages through the Nuxt i18n module:

- English (default)
- Chinese
- French
- German

Sources: [frontend/i18n/index.js]()

### Testing

Frontend tests use Jest and Vue Test Utils:

```bash
# Run all tests
yarn test

# Run with coverage report
yarn test --coverage
```

Sources: [frontend/jest.config.js]()

## Development Workflow

### Code Style and Linting

#### Backend
- Code formatting with Black
- Import sorting with isort
- Type checking with mypy

```bash
# Format code
poetry run task black

# Check imports
poetry run task isort

# Type checking
poetry run task mypy
```

Sources: [backend/pyproject.toml]()

#### Frontend
- ESLint for JavaScript/TypeScript linting
- Prettier for code formatting

```bash
# Lint code
yarn lint

# Format code
yarn lintfix

# Check formatting
yarn lint:prettier

# Fix formatting
yarn fix:prettier
```

Sources: [frontend/package.json](), [frontend/.eslintrc.js]()

### Continuous Integration

Doccano uses GitHub Actions for CI/CD:

- `ci.yml`: Runs tests and linting for both frontend and backend
- `publish-image.yml`: Builds and publishes Docker images
- `pypi-publish.yml`: Publishes to PyPI for releases

CI pipeline runs on all pull requests and ensures code quality before merging.

Sources: [.github/workflows/ci.yml](), [.github/workflows/publish-image.yml](), [.github/workflows/pypi-publish.yml]()

## Building for Production

### Backend

```bash
# Collect static files
poetry run python manage.py collectstatic

# Run with production server
poetry run doccano webserver
```

### Frontend

```bash
# Build for production
yarn build

# Start production server
yarn start
```

### Docker

For a production-ready Docker build:

```bash
docker-compose -f docker-compose.prod.yml up -d
```

Sources: [backend/cli.py](), [frontend/package.json](), [.dockerignore]()

## Cloud Deployment

Doccano supports various cloud environments:

### AWS

The AWS configuration (`backend/config/settings/aws.py`) supports:
- S3 for file storage
- RDS for database (PostgreSQL)

### Google Cloud

The GCP configuration (`backend/config/settings/gcp.py`) supports:
- Cloud Storage for file storage
- Cloud SQL for database

Sources: [backend/config/settings/aws.py](), [backend/config/settings/gcp.py]()

## Contributing Guidelines

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Ensure tests pass and code is properly formatted
5. Submit a pull request

All contributions should include appropriate tests and documentation.

## Troubleshooting

Common development issues:

- **Database migration errors**: Delete the database file and run migrations again
- **Frontend-backend connection issues**: Verify API URLs and CORS settings
- **Node.js dependency issues**: Clear node_modules and reinstall

## Database Schema

The core data model relationships are shown below:

```mermaid
erDiagram
    Project ||--o{ Example : contains
    Project ||--o{ Label_Type : defines
    Example ||--o{ Label : has
    User ||--o{ Label : creates
    Label_Type ||--o{ Label : categorizes
    
    Project {
        int id
        string name
        text description
        enum project_type
        bool collaborative_annotation
        bool single_class_classification
    }
    
    Example {
        int id
        int project_id
        text text
        string filename
        json meta
    }
    
    Label {
        int id
        int example_id
        int user_id
        int label_type_id
    }
    
    Label_Type {
        int id
        int project_id
        string text
        string background_color
    }
```

Sources: [backend/examples/tests/test_example.py](), [backend/labels/tests/test_span.py](), [backend/labels/tests/test_category.py]()

---

# Page: Setting Up Development Environment

# Setting Up Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [backend/cli.py](backend/cli.py)
- [backend/examples/tests/test_example.py](backend/examples/tests/test_example.py)
- [backend/examples/views/example.py](backend/examples/views/example.py)
- [backend/labels/tests/test_category.py](backend/labels/tests/test_category.py)
- [backend/labels/tests/test_span.py](backend/labels/tests/test_span.py)
- [backend/labels/tests/test_text_label.py](backend/labels/tests/test_text_label.py)
- [backend/poetry.lock](backend/poetry.lock)
- [backend/pyproject.toml](backend/pyproject.toml)
- [frontend/.eslintrc.js](frontend/.eslintrc.js)
- [frontend/assets/6737785.png](frontend/assets/6737785.png)
- [frontend/assets/images/demo/cat.jpeg](frontend/assets/images/demo/cat.jpeg)
- [frontend/components/tasks/image/RegionList.vue](frontend/components/tasks/image/RegionList.vue)
- [frontend/components/tasks/sequenceLabeling/EntityEditor.vue](frontend/components/tasks/sequenceLabeling/EntityEditor.vue)
- [frontend/components/tasks/sequenceLabeling/LabelingMenu.vue](frontend/components/tasks/sequenceLabeling/LabelingMenu.vue)
- [frontend/i18n/index.js](frontend/i18n/index.js)
- [frontend/jest.config.js](frontend/jest.config.js)
- [frontend/nuxt.config.js](frontend/nuxt.config.js)
- [frontend/package.json](frontend/package.json)
- [frontend/pages/demo/image-classification/index.vue](frontend/pages/demo/image-classification/index.vue)
- [frontend/pages/demo/object-detection/index.vue](frontend/pages/demo/object-detection/index.vue)
- [frontend/pages/demo/segmentation/index.vue](frontend/pages/demo/segmentation/index.vue)
- [frontend/plugins/vue-konva.js](frontend/plugins/vue-konva.js)
- [frontend/tsconfig.json](frontend/tsconfig.json)
- [frontend/vue-shim.d.ts](frontend/vue-shim.d.ts)
- [frontend/yarn.lock](frontend/yarn.lock)

</details>



This document provides detailed instructions for setting up a local development environment for the Doccano project. It covers both backend (Django) and frontend (Vue.js/Nuxt.js) setup procedures, required dependencies, and configuration steps. For deploying Doccano to production environments, see [Installation & Deployment](#2).

## System Requirements

Before setting up your development environment, ensure you have the following prerequisites installed:

| Requirement | Version | Notes |
|-------------|---------|-------|
| Python      | 3.8+    | Required for backend |
| Node.js     | 12+     | Required for frontend |
| npm/yarn    | Latest  | Package manager for frontend |
| Poetry      | Latest  | Dependency management for Python |
| Git         | Latest  | Version control |

Sources: [backend/pyproject.toml:1-16](), [frontend/package.json:1-18]()

## Development Environment Architecture

The Doccano development environment consists of several components that work together:

```mermaid
graph TD
    Browser["Browser"] <--> FrontEnd["Frontend Dev Server<br>(Nuxt.js on port 3000)"]
    FrontEnd <--> BackendAPI["Backend API<br>(Django on port 8000)"]
    BackendAPI <--> Database[(SQLite Database<br>db.sqlite3)]
    BackendAPI <--> CeleryWorker["Celery Worker<br>(Task Queue)"]
    CeleryWorker <--> Flower["Flower<br>(Celery Monitor)"]
    
    classDef plain fill:#fff,stroke:#333,stroke-width:1px;
    class Browser,FrontEnd,BackendAPI,Database,CeleryWorker,Flower plain;
```

**Development Environment Components**

- **Frontend**: Vue.js application with Nuxt.js framework running on port 3000
- **Backend API**: Django application running on port 8000
- **Database**: SQLite by default for development
- **Celery Worker**: Background task processing
- **Flower**: Optional monitoring tool for Celery tasks

Sources: [frontend/nuxt.config.js:24-26](), [frontend/nuxt.config.js:104-111](), [backend/cli.py:15-22]()

## Setting Up the Backend

### Cloning the Repository

Start by cloning the Doccano repository:

```bash
git clone https://github.com/doccano/doccano.git
cd doccano
```

### Installing Dependencies with Poetry

The backend uses Poetry for dependency management:

```bash
cd backend
poetry install
```

This will install all dependencies specified in the `pyproject.toml` file, including both production and development dependencies.

Sources: [backend/pyproject.toml:38-71](), [backend/pyproject.toml:73-87]()

### Initializing the Database

Initialize the database using the Doccano CLI:

```bash
poetry run doccano init
```

This command performs several operations:
1. Waits for the database to be available
2. Runs Django migrations
3. Creates default roles

Sources: [backend/cli.py:72-77](), [backend/cli.py:134-135]()

### Creating an Admin User

Create an administrator account to access the web interface:

```bash
poetry run doccano createuser --username admin --password password --email admin@example.com
```

You can customize the username, password, and email as needed.

Sources: [backend/cli.py:79-83](), [backend/cli.py:142-146]()

## Setting Up the Frontend

### Installing Dependencies

Navigate to the frontend directory and install dependencies using yarn:

```bash
cd ../frontend
yarn install
```

This will install all the frontend dependencies defined in `package.json`.

Sources: [frontend/package.json:19-60](), [frontend/package.json:62-96]()

## Development Workflow

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Backend Dependencies<br>poetry install"]
    B --> C["Initialize Database<br>doccano init"]
    C --> D["Create Admin User<br>doccano createuser"]
    D --> E["Install Frontend Dependencies<br>yarn install"]
    E --> F["Run Backend Components"]
    F --> G["Run Frontend Server"]
    
    F --> F1["Start Django Server<br>doccano webserver"]
    F --> F2["Start Celery Worker<br>doccano task"]
    F --> F3["Optional: Start Flower<br>doccano flower"]
    
    classDef plain fill:#fff,stroke:#333,stroke-width:1px;
    class A,B,C,D,E,F,G,F1,F2,F3 plain;
```

### Running the Backend

To start the Django development server:

```bash
cd backend
poetry run doccano webserver --port 8000
```

In a separate terminal, start the Celery worker for background tasks:

```bash
cd backend
poetry run doccano task
```

Optionally, you can also start Flower to monitor Celery tasks:

```bash
cd backend
poetry run doccano flower
```

Sources: [backend/cli.py:91-96](), [backend/cli.py:99-110](), [backend/cli.py:113-122]()

### Running the Frontend

Start the Nuxt.js development server:

```bash
cd frontend
yarn dev
```

This will start the frontend development server with hot-reloading at http://localhost:3000. The server is configured to proxy API requests to the backend at http://localhost:8000.

Sources: [frontend/package.json:7-17](), [frontend/nuxt.config.js:104-111]()

## Backend Development Configuration

The backend has various configuration options that can be set through environment variables or an environment file.

### Environment Variables

Key environment variables for development:

| Variable | Description | Default |
|----------|-------------|---------|
| `DOCCANO_HOME` | Directory for storing data | `~/doccano` |
| `DATABASE_URL` | Database connection URI | `sqlite:///{DOCCANO_HOME}/db.sqlite3` |
| `MEDIA_ROOT` | Directory for media files | `{DOCCANO_HOME}/media` |
| `DEBUG` | Debug mode flag | `False` |

You can set these variables directly or use an environment file with the `--env_file` option:

```bash
poetry run doccano webserver --env_file .env
```

Sources: [backend/cli.py:14-22](), [backend/cli.py:152-153](), [backend/cli.py:158-159](), [backend/cli.py:163-164]()

## Frontend Development Configuration

The frontend is configured via `nuxt.config.js`. The key configurations for development are:

### API Proxy Configuration

The frontend automatically proxies API requests to the backend:

```javascript
proxy: {
  '/v1/': {
    target: process.env.API_URL || 'http://127.0.0.1:8000'
  },
  '/media': {
    target: process.env.API_URL || 'http://127.0.0.1:8000'
  }
}
```

If needed, you can override the backend URL by setting the `API_URL` environment variable.

Sources: [frontend/nuxt.config.js:100-111]()

### Environment Variables

Frontend environment variables can be defined in `nuxt.config.js`:

```javascript
env: {
  baseUrl: '/v1'
}
```

Sources: [frontend/nuxt.config.js:28-30]()

## Development Code Structure

Understanding the code organization is helpful for development:

```mermaid
graph TD
    subgraph "Code Structure"
        Root["doccano/"] --> Backend["backend/"]
        Root --> Frontend["frontend/"]
        
        Backend --> BackendConfig["config/"]
        Backend --> BackendAPI["api/"]
        Backend --> BackendCLI["cli.py<br>(CLI commands)"]
        
        Frontend --> FrontendComponents["components/"]
        Frontend --> FrontendPages["pages/"]
        Frontend --> FrontendPlugins["plugins/"]
        Frontend --> FrontendConfig["nuxt.config.js"]
    end
    
    classDef plain fill:#fff,stroke:#333,stroke-width:1px;
    class Root,Backend,Frontend,BackendConfig,BackendAPI,BackendCLI,FrontendComponents,FrontendPages,FrontendPlugins,FrontendConfig plain;
```

Sources: [backend/cli.py:1-184](), [frontend/nuxt.config.js:1-179](), [frontend/package.json:1-109](), [backend/pyproject.toml:1-160](), [.dockerignore:1-25]()

## Development Tools

### Backend Development Tools

Poetry tasks for code quality are defined in `pyproject.toml`:

```bash
# Format code with isort
poetry run task isort

# Lint with flake8
poetry run task flake8

# Format with black
poetry run task black

# Type checking with mypy
poetry run task mypy
```

Sources: [backend/pyproject.toml:151-159]()

### Frontend Development Tools

Tools for frontend development:

```bash
# Lint code
yarn lint

# Fix linting issues
yarn lintfix

# Check formatting
yarn lint:prettier

# Fix formatting
yarn fix:prettier

# Run tests
yarn test
```

Sources: [frontend/package.json:7-17](), [frontend/.eslintrc.js:1-26]()

## Internationalization Support

Doccano supports multiple languages. When developing, be aware of the i18n configuration:

```bash
locales: [
  { name: 'English', code: 'en', iso: 'en-CA', file: 'en' },
  { name: '中文', code: 'zh', iso: 'zh-CN', file: 'zh' },
  { name: 'Français', code: 'fr', iso: 'fr-CA', file: 'fr' },
  { name: 'Deutsch', code: 'de', iso: 'de-DE', file: 'de' }
]
```

Sources: [frontend/i18n/index.js:1-39]()

## Development Tips

1. **Database Migrations**: If you make changes to models, create migrations with `poetry run python manage.py makemigrations` and apply them with `poetry run doccano migrate`

2. **Hot Reloading**: Both the frontend and backend support hot reloading during development

3. **TypeScript Support**: The frontend uses TypeScript. Configure your editor to use the TypeScript settings in `tsconfig.json`

4. **Environment Isolation**: Use Poetry's virtual environment to isolate dependencies

Sources: [frontend/tsconfig.json:1-23](), [backend/cli.py:86-88]()

---

# Page: Frontend Development

# Frontend Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/.eslintrc.js](frontend/.eslintrc.js)
- [frontend/assets/6737785.png](frontend/assets/6737785.png)
- [frontend/assets/images/demo/cat.jpeg](frontend/assets/images/demo/cat.jpeg)
- [frontend/assets/project/creation.gif](frontend/assets/project/creation.gif)
- [frontend/components/project/ProjectList.vue](frontend/components/project/ProjectList.vue)
- [frontend/components/tasks/image/RegionList.vue](frontend/components/tasks/image/RegionList.vue)
- [frontend/components/tasks/sequenceLabeling/EntityEditor.vue](frontend/components/tasks/sequenceLabeling/EntityEditor.vue)
- [frontend/components/tasks/sequenceLabeling/LabelingMenu.vue](frontend/components/tasks/sequenceLabeling/LabelingMenu.vue)
- [frontend/domain/models/page.ts](frontend/domain/models/page.ts)
- [frontend/domain/models/project/project.ts](frontend/domain/models/project/project.ts)
- [frontend/i18n/index.js](frontend/i18n/index.js)
- [frontend/jest.config.js](frontend/jest.config.js)
- [frontend/nuxt.config.js](frontend/nuxt.config.js)
- [frontend/package.json](frontend/package.json)
- [frontend/pages/demo/image-classification/index.vue](frontend/pages/demo/image-classification/index.vue)
- [frontend/pages/demo/object-detection/index.vue](frontend/pages/demo/object-detection/index.vue)
- [frontend/pages/demo/segmentation/index.vue](frontend/pages/demo/segmentation/index.vue)
- [frontend/pages/projects/_id/dataset/export.vue](frontend/pages/projects/_id/dataset/export.vue)
- [frontend/pages/projects/_id/dataset/import.vue](frontend/pages/projects/_id/dataset/import.vue)
- [frontend/pages/projects/index.vue](frontend/pages/projects/index.vue)
- [frontend/plugins/services.ts](frontend/plugins/services.ts)
- [frontend/plugins/vue-konva.js](frontend/plugins/vue-konva.js)
- [frontend/repositories/project/apiProjectRepository.ts](frontend/repositories/project/apiProjectRepository.ts)
- [frontend/repositories/upload/apiParseRepository.ts](frontend/repositories/upload/apiParseRepository.ts)
- [frontend/services/application/project/projectApplicationService.ts](frontend/services/application/project/projectApplicationService.ts)
- [frontend/tsconfig.json](frontend/tsconfig.json)
- [frontend/vue-shim.d.ts](frontend/vue-shim.d.ts)
- [frontend/yarn.lock](frontend/yarn.lock)

</details>



This document provides a comprehensive guide for developers working with Doccano's frontend codebase. It covers the architecture, technology stack, component structure, and development patterns used in the frontend application. For setting up your development environment, see [Setting Up Development Environment](#9.1). For backend development details, see [Backend Development](#9.3).

## Technology Stack

Doccano's frontend is built using modern JavaScript/TypeScript technologies:

- **Vue.js (v2)**: Core UI framework
- **Nuxt.js**: Application framework that extends Vue.js
- **TypeScript**: For type safety and improved developer experience
- **Vuetify**: Material Design component framework
- **Vue Router**: For application routing (provided by Nuxt)
- **Vuex**: For state management
- **Axios**: For API requests
- **i18n**: For internationalization support

Sources: [frontend/package.json:19-60](frontend/package.json:19-60), [frontend/nuxt.config.js:1-179](frontend/nuxt.config.js:1-179)

## Architecture Overview

Doccano's frontend follows a clean architecture approach with clear separation of concerns. The application is organized into layers that represent different responsibilities.

### Frontend Architecture Diagram

```mermaid
graph TD
    subgraph "UI Layer"
        Pages["Pages (*.vue)"]
        Components["Components (*.vue)"]
        Layouts["Layouts (*.vue)"]
    end

    subgraph "Application Layer"
        Services["Application Services (*.applicationService.ts)"]
    end

    subgraph "Domain Layer"
        Models["Domain Models (*.ts)"]
    end

    subgraph "Data Access Layer"
        Repositories["Repositories (*.repository.ts)"]
        ApiService["API Service"]
    end

    Pages --> Components
    Pages --> Services
    Components --> Services
    Services --> Repositories
    Services --> Models
    Repositories --> ApiService
    ApiService --> BackendAPI["Backend REST API"]

    classDef default stroke:#333,stroke-width:1px,fill:none
```

Sources: [frontend/services/application/project/projectApplicationService.ts:1-133](frontend/services/application/project/projectApplicationService.ts:1-133), [frontend/repositories/project/apiProjectRepository.ts:1-121](frontend/repositories/project/apiProjectRepository.ts:1-121), [frontend/domain/models/project/project.ts:1-166](frontend/domain/models/project/project.ts:1-166)

### Directory Structure

```mermaid
graph TD
    Frontend["frontend/"]
    Frontend --> Assets["assets/"]
    Frontend --> Components["components/"]
    Frontend --> Domain["domain/models/"]
    Frontend --> I18n["i18n/"]
    Frontend --> Layouts["layouts/"]
    Frontend --> Middleware["middleware/"]
    Frontend --> Pages["pages/"]
    Frontend --> Plugins["plugins/"]
    Frontend --> Repositories["repositories/"]
    Frontend --> Services["services/"]
    Frontend --> Static["static/"]
    Frontend --> Store["store/"]
    
    Domain --> ProjectModel["project/project.ts"]
    Domain --> PageModel["page.ts"]
    Domain --> OtherModels["Other domain models"]
    
    Components --> ProjectComps["project/*"]
    Components --> TaskComps["tasks/*"]
    Components --> CommonComps["Common UI components"]
    
    Services --> AppServices["application/*"]
    AppServices --> ProjectService["project/projectApplicationService.ts"]
    AppServices --> ExampleService["example/exampleApplicationService.ts"]
    AppServices --> TaskServices["tasks/*"]
    
    Repositories --> ApiRepos["*Repository.ts files"]
    
    Pages --> ProjectPages["projects/*"]
    Pages --> DemoPages["demo/*"]
    Pages --> AuthPages["Auth-related pages"]
    
    Plugins --> ServicesPlugin["services.ts"]
    Plugins --> RepositoriesPlugin["repositories.ts"]
    Plugins --> OtherPlugins["Other plugins"]

    classDef default stroke:#333,stroke-width:1px,fill:none
```

Sources: [frontend/nuxt.config.js:43-52](frontend/nuxt.config.js:43-52), [frontend/plugins/services.ts:1-50](frontend/plugins/services.ts:1-50)

## Core Concepts

### Domain Models

Domain models represent the business entities and encapsulate business rules. They form the core of the application and are independent of UI or data access concerns.

Key domain models include:

- **Project**: Represents annotation projects with metadata and configuration
- **Page**: Generic pagination container for API responses
- **Label/Category/Span/Relation**: Different types of annotations
- **Example**: Documents to be annotated

Example of Project model:

```mermaid
classDiagram
    class Project {
        +id: number
        +name: string
        +description: string
        +guideline: string
        +projectType: ProjectType
        +enableRandomOrder: boolean
        +enableSharingMode: boolean
        +exclusiveCategories: boolean
        +allowOverlappingSpans: boolean
        +enableGraphemeMode: boolean
        +useRelation: boolean
        +tags: TagItem[]
        +allowMemberToCreateLabelType: boolean
        +users: number[]
        +createdAt: string
        +updatedAt: string
        +author: string
        +isTextProject: boolean
        +create()
        +canDefineLabel(): boolean
        +canDefineCategory(): boolean
        +canDefineSpan(): boolean
        +canDefineRelation(): boolean
        +get taskNames(): string[]
        +get resourceType(): string
        +get isImageProject(): boolean
        +get isAudioProject(): boolean
    }
```

Sources: [frontend/domain/models/project/project.ts:1-166](frontend/domain/models/project/project.ts:1-166), [frontend/domain/models/page.ts:1-9](frontend/domain/models/page.ts:1-9)

### Application Services

Application services implement use cases and orchestrate the flow of data between the UI and repositories. They contain application-specific business rules and work with domain models.

```mermaid
classDiagram
    class ProjectApplicationService {
        -repository: APIProjectRepository
        +list(q: SearchQueryData): Promise<Page<Project>>
        +findById(id: string): Promise<Project>
        +create(fields: ProjectFields): Promise<Project>
        +update(projectId: number, fields): Promise<void>
        +bulkDelete(projects: Project[]): Promise<void>
        +clone(project: Project): Promise<Project>
    }
```

Sources: [frontend/services/application/project/projectApplicationService.ts:1-133](frontend/services/application/project/projectApplicationService.ts:1-133)

### Repositories

Repositories abstract data access logic and provide methods to interact with the backend API. They map between API responses and domain models.

```mermaid
classDiagram
    class APIProjectRepository {
        -request: ApiService
        +list(query: SearchQuery): Promise<Page<Project>>
        +findById(id: string): Promise<Project>
        +create(item: Project): Promise<Project>
        +update(item: Project): Promise<void>
        +bulkDelete(projectIds: number[]): Promise<void>
        +clone(project: Project): Promise<Project>
    }
```

Sources: [frontend/repositories/project/apiProjectRepository.ts:1-121](frontend/repositories/project/apiProjectRepository.ts:1-121)

### Plugin System

Doccano uses Nuxt.js plugins to inject services and repositories into the Vue instance, making them globally accessible.

```mermaid
flowchart TD
    subgraph "Plugin Registration"
        NuxtConfig["nuxt.config.js"] --> Plugins["plugins: [...]"]
        Plugins --> ServicePlugin["services.ts"]
        Plugins --> RepositoriesPlugin["repositories.ts"]
        Plugins --> OtherPlugins["Other plugins"]
    end

    subgraph "Plugin Implementation"
        ServicePlugin --> ServiceRegister["Register services"]
        RepositoriesPlugin --> RepoRegister["Register repositories"]
    end

    subgraph "Usage in Components"
        VueComponent["Vue Component"] --> UsesServices["this.$services.project.list()"]
        VueComponent --> UsesRepositories["this.$repositories.project"]
    end
```

Sources: [frontend/plugins/services.ts:1-50](frontend/plugins/services.ts:1-50), [frontend/nuxt.config.js:43-52](frontend/nuxt.config.js:43-52)

## Component Structure

Doccano's UI is built using Vue.js components organized into several categories:

### Pages

Pages are top-level components that correspond to routes in the application. They typically contain layout and component composition but little direct HTML markup.

Example structure of the Projects page:

```mermaid
graph TD
    ProjectsIndex["pages/projects/index.vue"]
    ProjectList["components/project/ProjectList.vue"]
    FormDelete["components/project/FormDelete.vue"]
    
    ProjectsIndex --> ProjectList
    ProjectsIndex --> FormDelete
    
    ProjectsIndex --> ServiceCall["$services.project.list()"]
    ProjectsIndex --> Router["$router push/fetch"]
    
    classDef default stroke:#333,stroke-width:1px,fill:none
```

Sources: [frontend/pages/projects/index.vue:1-111](frontend/pages/projects/index.vue:1-111), [frontend/components/project/ProjectList.vue:1-144](frontend/components/project/ProjectList.vue:1-144)

### Task-specific Components

Task-specific components implement annotation interfaces for different project types:

- Text Classification
- Sequence Labeling
- Seq2seq
- Image Classification
- Bounding Box
- Segmentation
- Speech-to-Text

Example of Sequence Labeling component:

```mermaid
graph TD
    EntityEditor["components/tasks/sequenceLabeling/EntityEditor.vue"]
    VAnnotator["v-annotator (external library)"]
    LabelingMenu["components/tasks/sequenceLabeling/LabelingMenu.vue"]
    
    EntityEditor --> VAnnotator
    EntityEditor --> LabelingMenu
    
    EntityEditor --> DataHandling["Entity & Relation handling"]
    LabelingMenu --> Events["@click:label events"]
    
    classDef default stroke:#333,stroke-width:1px,fill:none
```

Sources: [frontend/components/tasks/sequenceLabeling/EntityEditor.vue:1-280](frontend/components/tasks/sequenceLabeling/EntityEditor.vue:1-280), [frontend/components/tasks/sequenceLabeling/LabelingMenu.vue:1-113](frontend/components/tasks/sequenceLabeling/LabelingMenu.vue:1-113)

## Data Flow

The following diagram illustrates the typical data flow within the frontend application:

```mermaid
sequenceDiagram
    participant Component as Vue Component
    participant Service as Application Service
    participant Repository as Repository
    participant API as API Service
    participant Backend as Backend API

    Component->>Service: Call method (e.g., list projects)
    Service->>Repository: Call repository method
    Repository->>API: Make HTTP request
    API->>Backend: REST API call
    Backend->>API: Response (JSON)
    API->>Repository: Raw response data
    Repository->>Service: Mapped domain objects
    Service->>Component: Domain objects
    Component->>Component: Update UI
```

Sources: [frontend/services/application/project/projectApplicationService.ts:1-133](frontend/services/application/project/projectApplicationService.ts:1-133), [frontend/repositories/project/apiProjectRepository.ts:1-121](frontend/repositories/project/apiProjectRepository.ts:1-121)

## State Management

Doccano uses a combination of approaches for state management:

1. **Vuex Store**: For global application state
2. **Component-local state**: For UI-specific state
3. **Service-based state management**: Application services maintain their own state

Since the application follows a service-oriented architecture, most of the application state is managed through services rather than directly in Vuex.

Sources: [frontend/pages/projects/index.vue:51-57](frontend/pages/projects/index.vue:51-57), [frontend/components/tasks/sequenceLabeling/EntityEditor.vue:107-119](frontend/components/tasks/sequenceLabeling/EntityEditor.vue:107-119)

## Internationalization

Doccano supports multiple languages through the nuxt-i18n module. Translations are stored in JSON files under the i18n directory.

Supported languages:
- English (default)
- Chinese
- French
- German

```mermaid
graph LR
    I18nConfig["i18n/index.js"]
    LangFiles["i18n/*.js"]
    NuxtConfig["nuxt.config.js"]
    Component["Vue Component"]
    
    I18nConfig --> NuxtConfig
    LangFiles --> I18nConfig
    NuxtConfig --> I18nModule["nuxt-i18n module"]
    I18nModule --> Component
    Component --> TranslateMethod["$t('key')"]
    
    classDef default stroke:#333,stroke-width:1px,fill:none
```

Sources: [frontend/i18n/index.js:1-39](frontend/i18n/index.js:1-39), [frontend/nuxt.config.js:56-58](frontend/nuxt.config.js:56-58)

## Development Workflow

### Commands

The frontend application includes several npm/yarn scripts for development:

| Command | Description |
|---------|-------------|
| `yarn dev` | Start development server |
| `yarn build` | Build for production |
| `yarn start` | Start production server |
| `yarn generate` | Generate static project |
| `yarn lint` | Run linter |
| `yarn lintfix` | Fix linting issues automatically |
| `yarn test` | Run tests |

Sources: [frontend/package.json:7-17](frontend/package.json:7-17)

### Development Environment

The development server provides:
- Hot reloading
- API proxying to the backend
- Source maps
- TypeScript compilation

Configuration for the development environment is in `nuxt.config.js`:

Sources: [frontend/nuxt.config.js:100-112](frontend/nuxt.config.js:100-112)

### Coding Standards

The project uses ESLint and Prettier for code formatting and linting:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| ESLint | Code quality and style checking | `.eslintrc.js` |
| Prettier | Code formatting | ESLint integration |
| TypeScript | Type checking | `tsconfig.json` |

Sources: [frontend/.eslintrc.js:1-26](frontend/.eslintrc.js:1-26), [frontend/tsconfig.json:1-23](frontend/tsconfig.json:1-23)

## Building Frontend Features

When building new features for Doccano's frontend, follow these patterns:

1. **Define domain models** in the domain/models directory
2. **Create repositories** for API access
3. **Implement application services** with business logic
4. **Create Vue components** for the UI
5. **Register** new services and repositories in plugins

```mermaid
flowchart TD
    Domain["1. Define Domain Model"] --> Repository["2. Create Repository"]
    Repository --> Service["3. Implement Application Service"]
    Service --> Component["4. Create Vue Component"]
    Component --> Register["5. Register in Plugins"]
    
    Domain --> DomainFile["domain/models/newFeature.ts"]
    Repository --> RepoFile["repositories/newFeature/apiNewFeatureRepository.ts"]
    Service --> ServiceFile["services/application/newFeature/newFeatureApplicationService.ts"]
    Component --> ComponentFile["components/newFeature/*.vue"]
    Register --> PluginFile["plugins/services.ts, repositories.ts"]
    
    classDef default stroke:#333,stroke-width:1px,fill:none
```

Sources: [frontend/plugins/services.ts:12-48](frontend/plugins/services.ts:12-48), [frontend/domain/models/project/project.ts:25-53](frontend/domain/models/project/project.ts:25-53)

## Testing

Jest is used for testing Vue components and JavaScript/TypeScript code. Test files should be placed in the same directory as the files they test, with a `.spec.js` or `.spec.ts` extension.

Sources: [frontend/jest.config.js:1-16](frontend/jest.config.js:1-16), [frontend/package.json:63-80](frontend/package.json:63-80)

## Deployment

The frontend application can be built for production using:
```
yarn build
```

This generates optimized files in the `.nuxt/dist` directory, which can be served by a static web server or the backend application.

Sources: [frontend/nuxt.config.js:151-178](frontend/nuxt.config.js:151-178)

## Best Practices

1. **Use TypeScript** for all new code
2. **Follow the architecture patterns** established in the project
3. **Create domain models** for business entities with validation
4. **Use application services** for business logic
5. **Keep components focused** on presentation concerns
6. **Add i18n support** for all user-facing text
7. **Write tests** for critical functionality

Sources: [frontend/domain/models/project/project.ts:27-52](frontend/domain/models/project/project.ts:27-52), [frontend/services/application/project/projectApplicationService.ts:29-32](frontend/services/application/project/projectApplicationService.ts:29-32)

---

# Page: Backend Development

# Backend Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/migrations/0031_auto_20220127_0032.py](backend/api/migrations/0031_auto_20220127_0032.py)
- [backend/api/urls.py](backend/api/urls.py)
- [backend/cli.py](backend/cli.py)
- [backend/data_import/pipeline/data.py](backend/data_import/pipeline/data.py)
- [backend/data_import/pipeline/factories.py](backend/data_import/pipeline/factories.py)
- [backend/data_import/pipeline/label.py](backend/data_import/pipeline/label.py)
- [backend/data_import/pipeline/label_types.py](backend/data_import/pipeline/label_types.py)
- [backend/data_import/pipeline/labels.py](backend/data_import/pipeline/labels.py)
- [backend/data_import/pipeline/readers.py](backend/data_import/pipeline/readers.py)
- [backend/data_import/tests/test_data.py](backend/data_import/tests/test_data.py)
- [backend/data_import/tests/test_label.py](backend/data_import/tests/test_label.py)
- [backend/data_import/tests/test_label_types.py](backend/data_import/tests/test_label_types.py)
- [backend/data_import/tests/test_labels.py](backend/data_import/tests/test_labels.py)
- [backend/data_import/tests/test_reader.py](backend/data_import/tests/test_reader.py)
- [backend/examples/tests/test_example.py](backend/examples/tests/test_example.py)
- [backend/examples/views/example.py](backend/examples/views/example.py)
- [backend/labels/tests/test_category.py](backend/labels/tests/test_category.py)
- [backend/labels/tests/test_span.py](backend/labels/tests/test_span.py)
- [backend/labels/tests/test_text_label.py](backend/labels/tests/test_text_label.py)
- [backend/poetry.lock](backend/poetry.lock)
- [backend/pyproject.toml](backend/pyproject.toml)

</details>



This document outlines the architecture, components, and development guidelines for the Doccano backend system. It covers the Django-based backend architecture, API structure, data models, and core processes like data import/export and task processing. For frontend development information, see [Frontend Development](#9.2).

## 1. Backend Architecture Overview

Doccano's backend is built with Django and Django REST Framework, following a modular architecture. The system uses Celery for asynchronous task processing such as data import/export and auto-labeling.

```mermaid
flowchart TB
    subgraph "Doccano Backend"
        Django["Django Application"]
        DRF["Django REST Framework API"]
        Celery["Celery Task Queue"]
        
        Django --> DRF
        Django --> Celery
    end
    
    subgraph "Storage"
        DB[(Database)]
        Media["Media Storage"]
    end
    
    subgraph "External Services"
        AuthProviders["Authentication Providers"]
        AutoLabelingAPIs["Auto-Labeling Services"]
    end
    
    Frontend["Frontend Application"] --> DRF
    DRF --> DB
    Celery --> DB
    Celery --> Media
    DRF --> AuthProviders
    Celery --> AutoLabelingAPIs
```

Sources:
- [backend/pyproject.toml]()
- [backend/cli.py]()
- [backend/config/celery.py]() (referenced in cli.py)

## 2. Setting Up Development Environment

### 2.1. Prerequisites

Doccano backend requires:
- Python 3.8+
- Poetry for dependency management
- Database (SQLite default, PostgreSQL supported)

### 2.2. Installing Dependencies

The project uses Poetry for dependency management. Dependencies are defined in `pyproject.toml`:

```bash
# Install dependencies
poetry install
```

Key dependencies include:
- Django 4.1+
- Django REST Framework
- Celery for asynchronous tasks
- Auto-labeling-pipeline

Sources:
- [backend/pyproject.toml:38-71]()

### 2.3. Development Server

The backend provides a CLI for starting various services:

```bash
# Run web server
python -m backend.cli webserver

# Run Celery task worker
python -m backend.cli task

# Run Celery flower (monitoring)
python -m backend.cli flower
```

Sources:
- [backend/cli.py:92-123]()

## 3. Core Backend Components

### 3.1. Data Models

```mermaid
erDiagram
    Project ||--o{ Example : contains
    Project ||--o{ LabelType : defines
    Example ||--o{ Label : has
    LabelType ||--o{ Label : classifies
    User ||--o{ Label : creates
    Project ||--o{ Member : includes
    User ||--o{ Member : participates

    Project {
        UUID id
        string name
        string description
        string project_type
        bool collaborative_annotation
        bool randomize_document_order
    }

    Example {
        UUID id
        string text
        string filename
        JSON meta
    }

    LabelType {
        UUID id
        string text
        string prefix_key
        string suffix_key
    }

    Label {
        UUID id
        datetime created_at
    }

    User {
        UUID id
        string username
        string email
    }

    Member {
        UUID id
        string role
    }
```

The core data models include:
- **Project**: Container for annotation tasks
- **Example**: Documents to be annotated
- **LabelType**: Category, Span, Relation types
- **Label**: Actual annotations (Category, Span, Text, Relation)
- **User/Member**: Users with roles in projects

Sources:
- [backend/data_import/pipeline/labels.py:8-12]()
- [backend/data_import/pipeline/label.py:8-14]()
- [backend/examples/views/example.py:7-11]()

### 3.2. API Structure

Doccano uses Django REST Framework to provide a RESTful API. The main endpoints include:

| Endpoint Pattern | Description |
|------------------|-------------|
| `/api/projects/` | Project management |
| `/api/projects/{id}/examples/` | Example management |
| `/api/projects/{id}/labels/` | Label management |
| `/api/projects/{id}/label-types/` | Label type management |
| `/api/projects/{id}/members/` | Member management |
| `/api/tasks/status/{task_id}` | Task status checking |

```mermaid
flowchart TD
    Client["Client Application"]
    DRF["Django REST Framework"]
    AuthMiddleware["Authentication Middleware"]
    PermissionMiddleware["Permission Middleware"]
    Controllers["View Controllers"]
    Serializers["Serializers"]
    Models["Django Models"]
    DB[(Database)]
    
    Client --> |"HTTP Request"| DRF
    DRF --> AuthMiddleware
    AuthMiddleware --> PermissionMiddleware
    PermissionMiddleware --> Controllers
    Controllers --> Serializers
    Serializers --> Models
    Models <--> DB
    
    Controllers --> |"HTTP Response"| Client
```

Sources:
- [backend/api/urls.py]()
- [backend/examples/views/example.py:1-55]()

### 3.3. Authentication and Authorization

Doccano supports various authentication methods:
- Username/password authentication
- OAuth providers (GitHub, Google, etc.)
- OpenID Connect

Authorization is role-based with different permission levels:
- Admin: Full project access
- Annotator: Can annotate documents
- Approver: Can approve annotations

Sources:
- [backend/examples/views/example.py:4-11]()
- [backend/pyproject.toml:57]() (dj-rest-auth with social extras)

## 4. Data Import/Export Pipeline

The data import pipeline is responsible for importing data from various formats and converting them to Example and Label objects.

```mermaid
flowchart LR
    subgraph "Import Process"
        Upload["Upload Files"]
        Parse["Parse Files"]
        Process["Process Records"]
        CreateExamples["Create Examples"]
        CreateLabels["Create Labels"]
    end
    
    Upload --> Parse
    Parse --> Process
    Process --> CreateExamples
    Process --> CreateLabels
    
    subgraph "Classes"
        Reader["Reader"]
        Parser["Parser"]
        Examples["Examples"]
        Labels["Labels"]
        LabelTypes["LabelTypes"]
    end
    
    Parse --> |"uses"| Reader
    Reader --> |"uses"| Parser
    Process --> |"creates"| Examples
    Process --> |"creates"| Labels
    Labels --> |"references"| LabelTypes
```

### 4.1. Data Format Handling

The system supports multiple data formats through specialized parsers:

| Format | Parser Class |
|--------|-------------|
| CSV | CSVParser |
| JSON | JSONParser |
| JSONL | JSONLParser |
| Excel | ExcelParser |
| Plain Text | TextFileParser |
| CoNLL | CoNLLParser |
| FastText | FastTextParser |

Sources:
- [backend/data_import/pipeline/factories.py:27-40]()
- [backend/data_import/pipeline/readers.py]()
- [backend/data_import/pipeline/data.py]()

### 4.2. Label Handling

```mermaid
classDiagram
    class Label {
        <<abstract>>
        +UUID uuid
        +UUID example_uuid
        +create_type(Project) LabelType
        +create(User, Example, LabelTypes) LabelModel
    }
    
    class CategoryLabel {
        +string label
        +parse(UUID, obj) CategoryLabel
    }
    
    class SpanLabel {
        +string label
        +int start_offset
        +int end_offset
        +parse(UUID, obj) SpanLabel
    }
    
    class TextLabel {
        +string text
        +parse(UUID, obj) TextLabel
    }
    
    class RelationLabel {
        +string type
        +int from_id
        +int to_id
        +parse(UUID, obj) RelationLabel
    }
    
    Label <|-- CategoryLabel
    Label <|-- SpanLabel
    Label <|-- TextLabel
    Label <|-- RelationLabel
```

The system supports various label types:
- **CategoryLabel**: For document classification
- **SpanLabel**: For sequence labeling (NER)
- **TextLabel**: For sequence-to-sequence (translation, summarization)
- **RelationLabel**: For relation extraction

Sources:
- [backend/data_import/pipeline/label.py]()
- [backend/data_import/pipeline/labels.py]()
- [backend/data_import/tests/test_label.py]()

## 5. Asynchronous Task Processing

Doccano uses Celery for asynchronous task processing, especially for computationally intensive operations like data import/export and auto-labeling.

```mermaid
sequenceDiagram
    participant Client
    participant API as "Django API"
    participant TaskQueue as "Celery Queue"
    participant Worker as "Celery Worker"
    participant DB as "Database"
    
    Client->>API: Request resource-intensive operation
    API->>TaskQueue: Create task
    API->>Client: Return task ID
    
    TaskQueue->>Worker: Process task
    Worker->>DB: Update data
    
    Client->>API: Poll task status
    API->>DB: Check task status
    API->>Client: Return task status
```

### 5.1. Task Queue Configuration

The task queue is configured in `backend/config/celery.py` and can be started using the CLI:

```bash
# Start Celery worker
python -m backend.cli task

# Start Flower for monitoring Celery
python -m backend.cli flower
```

### 5.2. Task Status Monitoring

Task status can be checked via the API:

```
GET /api/tasks/status/{task_id}
```

Sources:
- [backend/cli.py:99-123]()
- [backend/api/urls.py:1-7]()

## 6. Development Guidelines

### 6.1. Code Style

Doccano follows standard Python coding conventions:
- Black for code formatting
- Flake8 for linting
- Isort for import ordering
- Mypy for type checking

Configuration for these tools is in `pyproject.toml`.

Sources:
- [backend/pyproject.toml:96-120]()

### 6.2. Testing

Test files are typically named with a `test_` prefix and located close to the implementation files. The project uses Django's test framework and unittest:

```bash
# Run tests
python -m backend.cli test
```

Sources:
- [backend/data_import/tests/test_label.py]()
- [backend/data_import/tests/test_labels.py]()
- [backend/examples/tests/test_example.py]()
- [backend/labels/tests/test_span.py]()

### 6.3. Debugging Tips

- Use Django's debug toolbar in development
- Check Celery Flower for task monitoring
- Examine logs in development environment

## 7. API Development

When developing new API endpoints, follow this pattern:

1. Create serializers for request/response data
2. Create view classes using Django REST Framework views
3. Add URL patterns to the appropriate URL configuration
4. Add permissions using Django REST Framework permissions

```mermaid
flowchart TD
    SerializerClass["Create Serializer Class"] --> ViewClass["Create View Class"]
    ViewClass --> URLConfig["Add URL Pattern"]
    ViewClass --> Permissions["Add Permissions"]
    URLConfig --> Testing["Write Tests"]
    Permissions --> Testing
    Testing --> Documentation["Update Documentation"]
```

Example view class pattern:

```python
# List/Create view
class ExampleList(generics.ListCreateAPIView):
    serializer_class = ExampleSerializer
    permission_classes = [IsAuthenticated & (IsProjectAdmin | IsProjectStaffAndReadOnly)]
    
    def get_queryset(self):
        # Custom queryset logic
        
    def perform_create(self, serializer):
        # Custom creation logic

# Detail view
class ExampleDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Example.objects.all()
    serializer_class = ExampleSerializer
    permission_classes = [IsAuthenticated & (IsProjectAdmin | IsProjectStaffAndReadOnly)]
```

Sources:
- [backend/examples/views/example.py:13-54]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/mkdocs-deployment.yml](.github/workflows/mkdocs-deployment.yml)
- [.github/workflows/publish-image.yml](.github/workflows/publish-image.yml)
- [.github/workflows/pypi-publish.yml](.github/workflows/pypi-publish.yml)
- [.github/workflows/test-installation.yml](.github/workflows/test-installation.yml)
- [.gitignore](.gitignore)
- [backend/config/settings/aws.py](backend/config/settings/aws.py)
- [backend/config/settings/gcp.py](backend/config/settings/gcp.py)
- [docs/requirements.txt](docs/requirements.txt)

</details>



This document describes the Continuous Integration (CI) and Continuous Deployment (CD) processes used in the Doccano project. It explains how code changes are automatically tested, built, and deployed to different environments. For information about setting up a local development environment, see [Setting Up Development Environment](#9.1).

## Overview

Doccano employs GitHub Actions for its CI/CD pipeline, automating the testing, building, and deployment processes. The pipeline ensures code quality, manages releases, and handles the deployment of artifacts to PyPI and Docker Hub.

```mermaid
flowchart TD
    subgraph "CI/CD Pipeline Overview"
        dev["Developer\nCode Changes"] --> pr["Pull Request"]
        pr --> ci["CI Checks\n(Tests, Lint, etc.)"]
        ci --> merge["Merge to Master"]
        merge --> release["Create Release"]
        release --> artifacts["Artifact Publishing"]
        artifacts --> pypi["PyPI Package"]
        artifacts --> docker["Docker Images"]
        merge --> docs["Documentation\nDeployment"]
    end
```

Sources: [.github/workflows/ci.yml](), [.github/workflows/pypi-publish.yml](), [.github/workflows/publish-image.yml](), [.github/workflows/mkdocs-deployment.yml]()

## Continuous Integration

Doccano's CI process automatically tests and validates code changes whenever new code is pushed or a pull request is created.

### CI Workflow

```mermaid
flowchart TD
    subgraph "CI Workflow"
        push["Push to Repository"] --> trigger["Trigger CI Workflow"]
        pr["Create Pull Request"] --> trigger
        
        trigger --> backend["Backend Checks"]
        trigger --> frontend["Frontend Checks"]
        trigger --> docker["Docker Checks"]
        
        subgraph "Backend Checks"
            b1["Setup Python"] --> b2["Install Dependencies"]
            b2 --> b3["Run Migrations"]
            b3 --> b4["Lint (flake8, isort)"]
            b4 --> b5["Format (black)"]
            b5 --> b6["Type Check (mypy)"]
            b6 --> b7["Run Tests"]
        end
        
        subgraph "Frontend Checks"
            f1["Setup Node.js"] --> f2["Install Yarn"]
            f2 --> f3["Install npm modules"]
            f3 --> f4["Lint (ESLint)"]
            f4 --> f5["Format (Prettier)"]
        end
        
        subgraph "Docker Checks"
            d1["Run hadolint"] --> d2["Validate Dockerfiles"]
        end
    end
```

Sources: [.github/workflows/ci.yml:1-70]()

### Backend Checks

The backend CI process runs whenever code is pushed or a pull request is created. It performs the following checks:

1. **Setup**: Sets up Python 3.8 environment
2. **Dependencies**: Installs dependencies using Poetry
3. **Database**: Waits for the database and runs migrations
4. **Linting**: Checks code with flake8 and isort
5. **Formatting**: Validates code formatting with black
6. **Type Checking**: Runs mypy for static type checking
7. **Testing**: Runs the test suite

Sources: [.github/workflows/ci.yml:6-40]()

### Frontend Checks

The frontend CI process includes:

1. **Setup**: Sets up Node.js 18.x
2. **Dependencies**: Installs Yarn and npm modules
3. **Linting**: Checks code with ESLint
4. **Formatting**: Validates code formatting with Prettier

Sources: [.github/workflows/ci.yml:42-59]()

### Docker Checks

Docker images are validated using hadolint to ensure they follow best practices:

```mermaid
flowchart LR
    checkout["Checkout Code"] --> hadolint["Run hadolint"]
    hadolint --> validate["Validate Dockerfiles"]
```

Sources: [.github/workflows/ci.yml:61-70]()

### Security Analysis

Doccano includes automated security analysis using GitHub's CodeQL:

```mermaid
flowchart TD
    subgraph "CodeQL Analysis"
        trigger["Triggered Events"] --> checkout["Checkout Repository"]
        checkout --> init["Initialize CodeQL"]
        init --> build["Autobuild"]
        build --> analyze["Perform Analysis"]
        
        subgraph "Trigger Events"
            push["Push to master"]
            pr["Pull Request to master"]
            schedule["Weekly Schedule"]
        end
        
        push --> trigger
        pr --> trigger
        schedule --> trigger
    end
```

Sources: [.github/workflows/codeql-analysis.yml:1-72]()

The CodeQL analysis runs on:
- Pushes to the master branch
- Pull requests targeting the master branch
- Weekly schedule (every Friday at 3:00 UTC)

It analyzes both Python and JavaScript code for security vulnerabilities.

## Continuous Deployment

Doccano's CD process automates the deployment of packages, Docker images, and documentation.

### Package Publishing

When a new release is created on GitHub, the PyPI publishing workflow is triggered:

```mermaid
flowchart TD
    subgraph "PyPI Publishing Workflow"
        release["Create GitHub Release"] --> checkout["Checkout Code"]
        checkout --> prepare["Preparation"]
        prepare --> setup_node["Setup Node.js"]
        setup_node --> build_frontend["Build Frontend"]
        build_frontend --> copy["Copy to Backend"]
        copy --> setup_python["Setup Python"]
        setup_python --> install_deps["Install Dependencies"]
        install_deps --> collect_static["Collect Static Files"]
        collect_static --> build_package["Build Python Package"]
        build_package --> publish["Publish to PyPI"]
    end
```

Sources: [.github/workflows/pypi-publish.yml:1-54]()

The process:
1. Prepares the environment
2. Builds the frontend using Node.js
3. Copies the built frontend to the backend directory
4. Sets up Python and installs dependencies
5. Collects static files
6. Builds a Python package
7. Publishes the package to PyPI

### Docker Image Publishing

Docker images are built and published automatically:

```mermaid
flowchart TD
    subgraph "Docker Publishing Workflow"
        trigger["Trigger Events"] --> checkout["Checkout Code"]
        checkout --> meta["Extract Docker Metadata"]
        meta --> setup_qemu["Setup QEMU"]
        setup_qemu --> setup_buildx["Setup Docker Buildx"]
        setup_buildx --> login["Login to DockerHub"]
        login --> build_main["Build & Push Main Image"]
        build_main --> build_backend["Build & Push Backend Image"]
        build_backend --> build_frontend["Build & Push Frontend Image"]
        
        subgraph "Trigger Events"
            schedule["Daily Schedule"]
            tag["Push Tag (v*.*.*)"]
        end
        
        schedule --> trigger
        tag --> trigger
    end
```

Sources: [.github/workflows/publish-image.yml:1-69]()

The Docker publishing workflow:
1. Runs on a daily schedule and when version tags are pushed
2. Extracts metadata from Docker tags
3. Sets up QEMU and Docker Buildx for multi-platform builds
4. Builds and pushes images for multiple platforms (linux/amd64, linux/arm64)
5. Creates three types of images:
   - Main image: `doccano/doccano:<version>`
   - Backend image: `doccano/doccano:backend`
   - Frontend image: `doccano/doccano:frontend`

### Documentation Deployment

Documentation is automatically deployed to GitHub Pages:

```mermaid
flowchart LR
    push["Push to master"] --> checkout["Checkout Code"]
    checkout --> deploy["Deploy to GitHub Pages"]
```

Sources: [.github/workflows/mkdocs-deployment.yml:1-20]()

The documentation deployment workflow:
1. Runs when changes are pushed to the master branch
2. Uses MkDocs to build and deploy documentation to GitHub Pages

## Installation Testing

To ensure Doccano works across different environments, an automated installation testing workflow runs daily:

```mermaid
flowchart TD
    subgraph "Installation Testing"
        schedule["Daily Schedule"] --> matrix["Matrix Strategy"]
        matrix --> setup["Setup Python"]
        setup --> sqlite["Configure SQLite (Windows only)"]
        sqlite --> install["Install doccano"]
        install --> init["Test doccano init"]
        init --> createuser["Test doccano createuser"]
        
        subgraph "Matrix Strategy"
            os["OS: macOS, Ubuntu, Windows"]
            python["Python: 3.8, 3.9, 3.10"]
        end
    end
```

Sources: [.github/workflows/test-installation.yml:1-33]()

This workflow:
1. Tests installation on multiple operating systems (macOS, Ubuntu, Windows)
2. Tests with different Python versions (3.8, 3.9, 3.10)
3. Validates the functionality of Doccano CLI commands

## Release Process

The release process combines several workflows to deliver a new version of Doccano:

```mermaid
flowchart TD
    dev["Development"] --> pr["Pull Request"]
    pr --> ci["CI Checks"]
    ci --> merge["Merge to Master"]
    merge --> tag["Create Version Tag"]
    tag --> release["Create GitHub Release"]
    
    release --> pypi["PyPI Publishing"]
    tag --> docker["Docker Publishing"]
    merge --> docs["Documentation Deployment"]
    
    pypi --> package["PyPI Package"]
    docker --> images["Docker Images"]
    docs --> pages["GitHub Pages"]
```

Sources: [.github/workflows/pypi-publish.yml](), [.github/workflows/publish-image.yml](), [.github/workflows/mkdocs-deployment.yml]()

## GitHub Actions Configuration Files

The CI/CD pipeline is defined in the following GitHub Actions workflow files:

| Workflow File | Purpose | Trigger |
|---------------|---------|---------|
| [.github/workflows/ci.yml]() | Main CI checks | Push, Pull Request |
| [.github/workflows/codeql-analysis.yml]() | Security analysis | Push to master, PR to master, Weekly |
| [.github/workflows/publish-image.yml]() | Build and publish Docker images | Daily, Version tag |
| [.github/workflows/pypi-publish.yml]() | Publish package to PyPI | Release creation |
| [.github/workflows/mkdocs-deployment.yml]() | Deploy documentation | Push to master |
| [.github/workflows/test-installation.yml]() | Test installation across platforms | Daily |

Sources: [.github/workflows/]()

## Docker Configuration

Doccano uses Docker for containerized deployment. The Docker build process is configured in several files:

| File | Purpose |
|------|---------|
| [docker/Dockerfile]() | Main Docker image |
| [docker/Dockerfile.prod]() | Production backend image |
| [docker/Dockerfile.nginx]() | Frontend Nginx image |
| [.dockerignore]() | Files excluded from Docker build |

Sources: [.dockerignore:1-25]()

The `.dockerignore` file excludes unnecessary files from the Docker build context, improving build performance and reducing image size.

## Cloud Deployment Configuration

Doccano supports deployment to different cloud environments with specific configuration files:

### AWS Configuration

```python
DJANGO_DRF_FILEPOND_STORAGES_BACKEND = "storages.backends.s3boto3.S3Boto3Storage"
AWS_ACCESS_KEY_ID = env("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = env("AWS_SECRET_ACCESS_KEY")
AWS_S3_REGION_NAME = env("REGION_NAME", "us-west-1")
AWS_STORAGE_BUCKET_NAME = env("BUCKET_NAME", "doccano")
```

Sources: [backend/config/settings/aws.py:1-15]()

### Google Cloud Configuration

```python
DJANGO_DRF_FILEPOND_STORAGES_BACKEND = "storages.backends.gcloud.GoogleCloudStorage"
GS_BUCKET_NAME = env("BUCKET_NAME", "doccano")
GS_PROJECT_ID = env("GS_PROJECT_ID")
```

Sources: [backend/config/settings/gcp.py:1-17]()

These settings files allow Doccano to use cloud storage services for storing uploaded files and exported data.

## Summary

Doccano's CI/CD pipeline provides automated testing, building, and deployment processes that ensure code quality and simplify releases. The pipeline consists of multiple GitHub Actions workflows that handle different aspects of the development lifecycle, from code validation to artifact publishing.

For more information about development environment setup, see [Setting Up Development Environment](#9.1), [Frontend Development](#9.2), and [Backend Development](#9.3).