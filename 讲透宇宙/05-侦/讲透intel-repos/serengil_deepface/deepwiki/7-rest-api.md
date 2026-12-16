<!-- source: DeepWiki mcp.deepwiki.com · repo serengil/deepface · page 7 REST API · fetched 2026-11-19 -->

# REST API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pylintrc](.pylintrc)
- [Dockerfile](Dockerfile)
- [deepface/api/.env.example](deepface/api/.env.example)
- [deepface/api/src/app.py](deepface/api/src/app.py)
- [deepface/api/src/dependencies/container.py](deepface/api/src/dependencies/container.py)
- [deepface/api/src/modules/auth/__init__.py](deepface/api/src/modules/auth/__init__.py)
- [deepface/api/src/modules/auth/service.py](deepface/api/src/modules/auth/service.py)
- [deepface/api/src/modules/core/routes.py](deepface/api/src/modules/core/routes.py)
- [deepface/api/src/modules/core/service.py](deepface/api/src/modules/core/service.py)
- [entrypoint.sh](entrypoint.sh)
- [scripts/dockerize.sh](scripts/dockerize.sh)
- [scripts/service.sh](scripts/service.sh)
- [tests/unit/test_api.py](tests/unit/test_api.py)

</details>



The DeepFace REST API provides HTTP endpoints for web service integration of face recognition functionality. The API is implemented as a Flask application that wraps the core DeepFace library, providing endpoints for face verification, analysis, representation, and database operations.

This page provides an overview of the REST API system. For detailed information, see:
- **API Architecture** (page 7.1) - Application structure, authentication, and dependency injection
- **API Endpoints** (page 7.2) - Complete endpoint reference with parameters and examples
- **API Deployment** (page 7.3) - Docker and local deployment configurations

For the Python library interface, see page 2.1. For database integration, see page 5.

## System Overview

The REST API follows a layered architecture with clear separation of concerns between HTTP handling, business logic, and core functionality.

### Application Architecture

Application structure with Flask factory pattern, service layer, and dependency injection:

```mermaid
graph TB
    subgraph "Entry Point"
        CreateApp["create_app()"]
        LoadEnv["load_dotenv()"]
    end
    
    subgraph "Configuration Layer"
        Variables["Variables class"]
        Container["Container class"]
        Variables --> Container
    end
    
    subgraph "HTTP Layer"
        Blueprint["routes Blueprint"]
        Home["GET /"]
        Represent["POST /represent"]
        Verify["POST /verify"]
        Analyze["POST /analyze"]
        Register["POST /register"]
        Search["POST /search"]
        BuildIndex["POST /build/index"]
    end
    
    subgraph "Middleware"
        AuthService["AuthService"]
        ExtractImage["extract_image_from_request()"]
    end
    
    subgraph "Service Layer"
        ServiceModule["service module"]
        SvcRepresent["represent()"]
        SvcVerify["verify()"]
        SvcAnalyze["analyze()"]
        SvcRegister["register()"]
        SvcSearch["search()"]
        SvcBuildIndex["build_index()"]
    end
    
    subgraph "Core Library"
        DeepFace["DeepFace module"]
    end
    
    LoadEnv --> CreateApp
    CreateApp --> Variables
    CreateApp --> Container
    Container --> AuthService
    CreateApp --> Blueprint
    
    Blueprint --> Home
    Blueprint --> Represent
    Blueprint --> Verify
    Blueprint --> Analyze
    Blueprint --> Register
    Blueprint --> Search
    Blueprint --> BuildIndex
    
    Represent --> AuthService
    Verify --> AuthService
    Analyze --> AuthService
    Register --> AuthService
    Search --> AuthService
    BuildIndex --> AuthService
    
    Represent --> ExtractImage
    Verify --> ExtractImage
    Analyze --> ExtractImage
    Register --> ExtractImage
    Search --> ExtractImage
    
    Represent --> SvcRepresent
    Verify --> SvcVerify
    Analyze --> SvcAnalyze
    Register --> SvcRegister
    Search --> SvcSearch
    BuildIndex --> SvcBuildIndex
    
    SvcRepresent --> DeepFace
    SvcVerify --> DeepFace
    SvcAnalyze --> DeepFace
    SvcRegister --> DeepFace
    SvcSearch --> DeepFace
    SvcBuildIndex --> DeepFace
```

Sources: [deepface/api/src/app.py:1-53](), [deepface/api/src/modules/core/routes.py:1-305](), [deepface/api/src/modules/core/service.py:1-213](), [deepface/api/src/dependencies/container.py:1-11](), [deepface/api/src/dependencies/variables.py]()

### Endpoint Categories

The API provides six primary endpoints organized into three functional categories:

| Category | Endpoint | Purpose | Status Code |
|----------|----------|---------|-------------|
| **Face Processing** | `POST /represent` | Extract face embeddings | 200 / 400 |
| | `POST /verify` | Compare two faces | 200 / 400 |
| | `POST /analyze` | Analyze demographics | 200 / 400 |
| **Database Operations** | `POST /register` | Store face in database | 200 / 400 / 500 |
| | `POST /search` | Query face database | 200 / 400 / 500 |
| | `POST /build/index` | Build search index | 200 / 400 / 500 |

Sources: [deepface/api/src/modules/core/routes.py:76-305]()

## Authentication

The API supports optional bearer token authentication controlled via environment variables.

### Authentication Flow

```mermaid
graph TB
    Request["HTTP Request"] --> Headers["Extract Authorization Header"]
    Headers --> Enabled{"Auth enabled?"}
    
    Enabled -->|No| Allow["Continue to endpoint"]
    Enabled -->|Yes| ExtractToken["extract_token()"]
    
    ExtractToken --> ValidFormat{"Bearer format?"}
    ValidFormat -->|No| Reject401["Return 401"]
    ValidFormat -->|Yes| CheckToken["Compare with DEEPFACE_AUTH_TOKEN"]
    
    CheckToken --> Match{"Tokens match?"}
    Match -->|No| Reject401
    Match -->|Yes| Allow
    
    Allow --> RouteHandler["Process request"]
```

The `AuthService` class implements token validation:
- Checks if authentication is enabled (`DEEPFACE_AUTH_TOKEN` environment variable)
- Extracts bearer token from `Authorization` header
- Validates token against configured value
- Returns 401 status for invalid/missing tokens

Sources: [deepface/api/src/modules/auth/service.py:1-40](), [deepface/api/src/modules/core/routes.py:79-81](), [tests/unit/test_api.py:452-518]()

### Authentication Configuration

Authentication is configured via environment variables:

| Variable | Purpose | Example |
|----------|---------|---------|
| `DEEPFACE_AUTH_TOKEN` | Bearer token value | `"my_secret_token"` |

When set, all endpoints require the `Authorization: Bearer <token>` header. When unset, authentication is disabled.

Sources: [deepface/api/.env.example:8-9](), [tests/unit/test_api.py:453-459]()

## Endpoint Overview

The API provides six endpoints covering face processing and database operations. Detailed documentation for each endpoint is available on page 7.2.

### Face Processing Endpoints

These endpoints perform face analysis without database interaction:

| Endpoint | Function | Primary Use Case |
|----------|----------|------------------|
| `POST /represent` | Extract embeddings | Generate face vectors for storage |
| `POST /verify` | Compare two faces | 1:1 verification |
| `POST /analyze` | Analyze demographics | Age, gender, emotion, race detection |

Sources: [deepface/api/src/modules/core/routes.py:76-189](), [deepface/api/src/modules/core/service.py:18-102]()

### Database Endpoints

These endpoints require database configuration via `DEEPFACE_CONNECTION_DETAILS`:

| Endpoint | Function | Primary Use Case |
|----------|----------|------------------|
| `POST /register` | Store face embedding | Add face to database |
| `POST /search` | Query database | 1:N face recognition |
| `POST /build/index` | Create search index | Optimize search performance |

Database endpoints return 500 status if `DEEPFACE_CONNECTION_DETAILS` is not configured.

Sources: [deepface/api/src/modules/core/routes.py:191-305](), [deepface/api/src/modules/core/service.py:104-213](), [tests/unit/test_api.py:520-544]()

## Configuration

The API is configured through environment variables loaded from a `.env` file.

### Environment Variables

```mermaid
graph LR
    subgraph "Configuration Sources"
        EnvFile[".env file"]
        EnvVars["Environment Variables"]
    end
    
    subgraph "Variables Class"
        Auth["auth_token"]
        DbType["database_type"]
        ConnDetails["connection_details"]
        FaceRecModels["face_recognition_models"]
        FaceDetModels["face_detection_models"]
    end
    
    subgraph "Usage"
        AuthService["AuthService"]
        ModelLoading["Model preloading"]
        DbOps["Database operations"]
    end
    
    EnvFile --> LoadDotenv["load_dotenv()"]
    EnvVars --> LoadDotenv
    LoadDotenv --> Auth
    LoadDotenv --> DbType
    LoadDotenv --> ConnDetails
    LoadDotenv --> FaceRecModels
    LoadDotenv --> FaceDetModels
    
    Auth --> AuthService
    FaceRecModels --> ModelLoading
    FaceDetModels --> ModelLoading
    DbType --> DbOps
    ConnDetails --> DbOps
```

Sources: [deepface/api/src/app.py:4-7](), [deepface/api/src/dependencies/variables.py]()

### Configuration Reference

| Variable | Purpose | Example Value |
|----------|---------|---------------|
| `DEEPFACE_DATABASE_TYPE` | Database backend | `"postgres"`, `"mongo"`, `"weaviate"` |
| `DEEPFACE_CONNECTION_DETAILS` | Database connection string | `"postgresql://user:pass@host:5432/db"` |
| `DEEPFACE_FACE_RECOGNITION_MODELS` | Models to preload (comma-separated) | `"VGG-Face,Facenet"` |
| `DEEPFACE_FACE_DETECTION_MODELS` | Detectors to preload (comma-separated) | `"mtcnn"` |
| `DEEPFACE_AUTH_TOKEN` | Bearer token for authentication | `"your_secret_token"` |

Sources: [deepface/api/.env.example:1-9]()

### Model Preloading

The `load_models_on_startup()` function loads specified models during application initialization to reduce first-request latency:

```mermaid
graph TD
    CreateApp["create_app()"] --> LoadModels["load_models_on_startup()"]
    
    LoadModels --> FaceRecVar["face_recognition_models variable"]
    LoadModels --> FaceDetVar["face_detection_models variable"]
    
    FaceRecVar --> SplitRec["Split by comma"]
    FaceDetVar --> SplitDet["Split by comma"]
    
    SplitRec --> BuildRec["DeepFace.build_model(task='facial_recognition')"]
    SplitDet --> BuildDet["DeepFace.build_model(task='face_detector')"]
    
    BuildRec --> Cache["Model singleton cache"]
    BuildDet --> Cache
```

Sources: [deepface/api/src/app.py:41-53]()

## Input Format Support

The `extract_image_from_request()` helper function supports multiple image input formats:

### Image Extraction Flow

```mermaid
graph TD
    Extract["extract_image_from_request(img_key)"] --> CheckFiles{"request.files exists?"}
    
    CheckFiles -->|Yes| GetFile["request.files.get(img_key)"]
    GetFile --> ValidateFile{"file and filename?"}
    ValidateFile -->|No| Error["ValueError"]
    ValidateFile -->|Yes| LoadFile["image_utils.load_image_from_file_storage()"]
    LoadFile --> NumpyArray["Return np.ndarray"]
    
    CheckFiles -->|No| CheckJson{"request.is_json?"}
    CheckJson -->|Yes| GetJsonStr["Extract string from JSON"]
    CheckJson -->|No| GetFormStr["Extract string from form data"]
    
    GetJsonStr --> ReturnStr["Return string (path/URL/base64)"]
    GetFormStr --> ReturnStr
```

Sources: [deepface/api/src/modules/core/routes.py:29-74]()

### Supported Formats

| Input Type | Content-Type | Processing | Example |
|------------|--------------|------------|---------|
| File path | `application/json` | String passed to DeepFace | `{"img": "/path/image.jpg"}` |
| Image URL | `application/json` | String passed to DeepFace | `{"img": "https://example.com/img.jpg"}` |
| Base64 encoded | `application/json` | String passed to DeepFace | `{"img": "data:image/jpeg;base64,..."}` |
| File upload | `multipart/form-data` | Converted to numpy array | File field in form data |

Sources: [tests/unit/test_api.py:114-160](), [tests/unit/test_api.py:183-247](), [tests/unit/test_api.py:379-450]()

## Error Handling

The service layer wraps DeepFace operations with try-except blocks and returns structured error responses.

### Error Flow

```mermaid
graph TD
    Route["Route handler"] --> Service["Service function"]
    
    Service --> Try["try: DeepFace operation"]
    Try --> Success{"Success?"}
    
    Success -->|Yes| Return200["return (result, 200)"]
    Success -->|No| Catch["except Exception"]
    
    Catch --> FormatTrace["traceback.format_exc()"]
    FormatTrace --> LogError["logger.error()"]
    LogError --> Return400["return ({'error': message}, 400)"]
```

Sources: [deepface/api/src/modules/core/service.py:18-44](), [deepface/api/src/modules/core/service.py:47-73]()

### HTTP Status Codes

| Status | Meaning | Common Causes |
|--------|---------|---------------|
| 200 | Success | Valid request processed successfully |
| 400 | Bad Request | Invalid image data, processing error |
| 401 | Unauthorized | Missing/invalid authentication token |
| 500 | Server Error | Missing database configuration |

### Error Response Format

All error responses follow this structure:

```json
{
  "error": "Exception while [operation]: [error message] - [traceback]"
}
```

Sources: [deepface/api/src/modules/core/service.py:40-44](), [tests/unit/test_api.py:249-291]()

### Database Configuration Errors

Database endpoints return 500 status when `DEEPFACE_CONNECTION_DETAILS` is not set:

```json
{
  "error": "Database connection details must be provided in `DEEPFACE_CONNECTION_DETAILS` environment variables"
}
```

Sources: [deepface/api/src/modules/core/routes.py:199-203](), [tests/unit/test_api.py:520-544]()

## Configuration and Deployment

### Docker Configuration

The API is containerized with specific configuration for production deployment:

```mermaid
graph TB
    subgraph "Container Setup"
        BASE["python:3.8.12"]
        BASE --> DEPS["System Dependencies"]
        DEPS --> PY_DEPS["Python Requirements"]
        PY_DEPS --> APP_FILES["Application Files"]
    end
    
    subgraph "Runtime Configuration"
        APP_FILES --> WORKDIR["/app/deepface/api/src"]
        WORKDIR --> PORT["EXPOSE 5000"]
        PORT --> ENTRYPOINT["entrypoint.sh"]
    end
    
    subgraph "Process Management"
        ENTRYPOINT --> GUNICORN["gunicorn --workers=1 --timeout=7200"]
        GUNICORN --> BIND["--bind=0.0.0.0:5000"]
        BIND --> WSGI["app:create_app()"]
    end
```

Sources: [Dockerfile:1-67](), [entrypoint.sh:5]()

### Key Configuration Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| Workers | 1 | Single worker process for model consistency |
| Timeout | 7200s | Long timeout for heavy processing |
| Port | 5000 | Standard API port |
| Log Level | debug | Detailed logging for troubleshooting |

Sources: [entrypoint.sh:5](), [Dockerfile:65]()

---

