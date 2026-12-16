<!-- source: DeepWiki mcp.deepwiki.com · repo doccano/doccano · page 3 System Architecture · fetched 2026-11-19 -->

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

