<!-- source: DeepWiki mcp.deepwiki.com · repo doccano/doccano · page 1 Overview · fetched 2026-11-19 -->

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

