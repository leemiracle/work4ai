<!-- source: DeepWiki mcp.deepwiki.com · repo doccano/doccano · page 8 API Reference · fetched 2026-11-19 -->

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

