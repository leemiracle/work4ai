<!-- source: DeepWiki mcp.deepwiki.com · repo doccano/doccano · page 9 Development Guide · fetched 2026-11-19 -->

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

