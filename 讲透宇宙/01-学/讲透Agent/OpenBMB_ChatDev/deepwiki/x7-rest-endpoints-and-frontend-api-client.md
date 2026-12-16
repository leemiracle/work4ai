<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/ChatDev · extra page REST Endpoints and Frontend API Client · fetched 2026-11-13 -->

# REST Endpoints and Frontend API Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/utils/apiFunctions.js](frontend/src/utils/apiFunctions.js)
- [server/bootstrap.py](server/bootstrap.py)
- [server/routes/__init__.py](server/routes/__init__.py)
- [server/routes/sessions.py](server/routes/sessions.py)
- [server/routes/tools.py](server/routes/tools.py)
- [server/routes/workflows.py](server/routes/workflows.py)
- [server/services/workflow_storage.py](server/services/workflow_storage.py)
- [utils/middleware.py](utils/middleware.py)

</details>



This page details the RESTful API endpoints exposed by the ChatDev backend and how the frontend interacts with them. The backend API, built with FastAPI, provides functionalities for workflow CRUD operations, managing workflow graphs, retrieving configuration schemas, handling sessions, interacting with tools, and supporting batch execution and file uploads. The frontend API client, primarily implemented in `frontend/src/utils/apiFunctions.js`(), mirrors these backend functionalities.

## Backend API Structure

The FastAPI backend aggregates its API routers in `server/routes/__init__.py`(). These routers are then included in the main FastAPI application during initialization in `server/bootstrap.py`().

```mermaid
graph TD
    A[FastAPI App] --> B{server/bootstrap.py::init_app};
    B --> C[Add Middleware];
    B --> D[Include Routers];
    D --> E[server/routes/__init__.py::ALL_ROUTERS];
    E --> F[health.router];
    E --> G[vuegraphs.router];
    E --> H[workflows.router];
    E --> I[uploads.router];
    E --> J[artifacts.router];
    E --> K[sessions.router];
    E --> L[batch.router];
    E --> M[execute.router];
    E --> N[execute_sync.router];
    E --> O[tools.router];
    E --> P[websocket.router];
    B --> Q[config_schema_router];
```
Sources:
- `server/routes/__init__.py`()
- `server/bootstrap.py`()

## Workflow Management (CRUD)

The core of ChatDev involves managing workflow YAML files. The backend provides endpoints for creating, reading, updating, renaming, copying, and deleting these workflows. The frontend interacts with these endpoints via functions in `frontend/src/utils/apiFunctions.js`().

### Create/Upload Workflow

Workflows can be uploaded as YAML content. The `postYaml` function in the frontend client handles this.
The backend endpoint is `/api/workflows/upload/content` (POST).
It expects a JSON body with `filename` and `content`.
The `server/services/workflow_storage.py::validate_workflow_content`() function is used to validate the incoming YAML content against the defined schema and ensure the filename is safe. `server/services/workflow_storage.py::persist_workflow`() then saves the file to disk.

```mermaid
sequenceDiagram
    participant F as "Frontend (apiFunctions.js)"
    participant B as "Backend (workflows.py)"
    participant S as "Workflow Storage (workflow_storage.py)"

    F->>B: POST /api/workflows/upload/content (filename, content)
    B->>S: validate_workflow_content(filename, content)
    S-->>B: (safe_filename, yaml_content) or ValidationError
    alt Validation Error
        B-->>F: 400 Bad Request (detail: validation error)
    else Success
        B->>S: persist_workflow(safe_filename, content, yaml_content, ...)
        S-->>B: Success
        B-->>F: 200 OK (status: success, filename, message)
    end
```
Sources:
- `frontend/src/utils/apiFunctions.js:16-66`()
- `server/routes/workflows.py:30-62`()
- `server/services/workflow_storage.py:65-81`()
- `server/services/workflow_storage.py:84-109`()

### Read/Fetch Workflows

The frontend can fetch a list of all available workflows and their descriptions, as well as the content of a specific workflow.

*   **List Workflows**: `fetchWorkflowsWithDesc`() in the frontend calls `/api/workflows` (GET) to get a list of filenames, then for each filename, it calls `/api/workflows/{filename}/desc` (GET) to retrieve its description.
    *   `server/routes/workflows.py::list_workflows`() returns a list of `.yaml` files from `YAML_DIR`.
    *   `server/routes/workflows.py::get_workflow_desc`() reads the specified YAML file, validates its content, and extracts the `graph.description` field.
*   **Fetch Workflow Content**: `fetchWorkflowYAML`() in the frontend calls `/api/workflows/{filename}/get` (GET).
    *   `server/routes/workflows.py::get_workflow_yaml`() reads the content of the specified YAML file.
*   **Fetch Workflow Arguments**: `fetchWorkflowArgs`() in the frontend calls `/api/workflows/{filename}/args` (GET).
    *   `server/routes/workflows.py::get_workflow_args`() reads the specified YAML file, validates its content, and extracts the `graph.args` field.

Sources:
- `frontend/src/utils/apiFunctions.js:186-238`()
- `frontend/src/utils/apiFunctions.js:240-289`()
- `frontend/src/utils/apiFunctions.js:186-238`()
- `server/routes/workflows.py:64-68`()
- `server/routes/workflows.py:156-189`()
- `server/routes/workflows.py:240-269`()
- `server/routes/workflows.py:71-153`()

### Update Workflow

To update an existing workflow, the frontend uses `updateYaml`(). This function sends a PUT request to `/api/workflows/{filename}/update`.
The backend's `server/routes/workflows.py::update_workflow_content`() endpoint handles this, using `server/services/workflow_storage.py::validate_workflow_content`() and `server/services/workflow_storage.py::persist_workflow`() with `allow_overwrite=True`.

Sources:
- `frontend/src/utils/apiFunctions.js:68-104`()
- `server/routes/workflows.py:272-289`()
- `server/services/workflow_storage.py:65-81`()
- `server/services/workflow_storage.py:84-109`()

### Rename Workflow

The `postYamlNameChange`() function in the frontend sends a POST request to `/api/workflows/{filename}/rename`.
The backend's `server/routes/workflows.py::rename_workflow_file`() endpoint uses `server/services/workflow_storage.py::rename_workflow`() to perform the file system operation and update the `id` field within the YAML content.

Sources:
- `frontend/src/utils/apiFunctions.js:106-144`()
- `server/routes/workflows.py:292-310`()
- `server/services/workflow_storage.py:111-165`()

### Copy Workflow

The `postYamlCopy`() function in the frontend sends a POST request to `/api/workflows/{filename}/copy`.
The backend's `server/routes/workflows.py::copy_workflow_file`() endpoint uses `server/services/workflow_storage.py::copy_workflow`() to duplicate the file.

Sources:
- `frontend/src/utils/apiFunctions.js:146-184`()
- `server/routes/workflows.py:313-331`()
- `server/services/workflow_storage.py:167-194`()

### Delete Workflow

The `deleteWorkflow`() function in the frontend sends a DELETE request to `/api/workflows/{filename}/delete`.
The backend's `server/routes/workflows.py::delete_workflow_file`() endpoint removes the specified YAML file.

Sources:
- `frontend/src/utils/apiFunctions.js:330-359`()
- `server/routes/workflows.py:334-362`()

## VueGraph Endpoints

VueGraph endpoints are used to convert workflow YAML content into a format suitable for the VueFlow component in the frontend, which visualizes the workflow graph.

*   **Convert YAML to VueGraph**: `fetchVueGraph`() in the frontend calls `/api/vuegraphs/from-yaml` (POST).
    *   The backend endpoint `server/routes/vuegraphs.py::get_vue_graph_from_yaml`() takes YAML content and returns a `VueGraph` object.
*   **Convert VueGraph to YAML**: `postVueGraph`() in the frontend calls `/api/vuegraphs/to-yaml` (POST).
    *   The backend endpoint `server/routes/vuegraphs.py::get_yaml_from_vue_graph`() takes a `VueGraph` object and returns the corresponding YAML content.

Sources:
- `frontend/src/utils/apiFunctions.js:291-309`()
- `frontend/src/utils/apiFunctions.js:311-328`()
- `server/routes/vuegraphs.py:20-30`()
- `server/routes/vuegraphs.py:33-43`()

## Configuration Schema Endpoints

The frontend dynamically generates forms based on the backend's configuration schemas.

*   **Fetch Config Schema**: `fetchConfigSchema`() in the frontend calls `/api/config-schema/{schema_path}` (GET).
    *   The backend endpoint `server/config_schema_router.py::get_config_schema`() returns the JSON schema for a given path (e.g., `node_configs/agent`).

Sources:
- `frontend/src/utils/apiFunctions.js:400-415`()
- `server/config_schema_router.py:16-26`()

## Session Endpoints

Sessions are used to manage the state and artifacts of a workflow run.

*   **Download Session**: `downloadSession`() in the frontend calls `/api/sessions/{session_id}/download` (GET).
    *   The backend endpoint `server/routes/sessions.py::download_session`() creates a zip archive of the session directory (`WARE_HOUSE_DIR/session_{session_id}`) and returns it as a `FileResponse`. It includes security checks for `session_id` to prevent path traversal.

Sources:
- `frontend/src/utils/apiFunctions.js:417-436`()
- `server/routes/sessions.py:17-84`()

## Tool Endpoints

The backend provides endpoints to list and create local tools.

*   **List Local Tools**: `fetchLocalTools`() in the frontend calls `/api/tools/local` (GET).
    *   The backend endpoint `server/routes/tools.py::list_local_tools`() retrieves metadata for all available tools from the `utils.function_catalog`() and returns them.
*   **Create Local Tool**: `createLocalTool`() in the frontend calls `/api/tools/local` (POST).
    *   The backend endpoint `server/routes/tools.py::create_local_tool`() takes a filename and content, validates them, and writes the tool's Python code to the `FUNCTION_CALLING_DIR`. It also refreshes the function catalog.

Sources:
- `frontend/src/utils/apiFunctions.js:438-453`()
- `frontend/src/utils/apiFunctions.js:455-476`()
- `server/routes/tools.py:19-40`()
- `server/routes/tools.py:43-75`()

## Batch Execution Endpoints

Batch execution allows running multiple tasks in parallel.

*   **Start Batch Run**: `startBatchRun`() in the frontend calls `/api/batch/run` (POST).
    *   The backend endpoint `server/routes/batch.py::start_batch_run`() initiates a batch run based on the provided configuration.
*   **Get Batch Run Status**: `getBatchRunStatus`() in the frontend calls `/api/batch/status/{batch_id}` (GET).
    *   The backend endpoint `server/routes/batch.py::get_batch_run_status`() returns the current status of a specific batch run.
*   **Stop Batch Run**: `stopBatchRun`() in the frontend calls `/api/batch/stop/{batch_id}` (POST).
    *   The backend endpoint `server/routes/batch.py::stop_batch_run`() attempts to stop a running batch.

Sources:
- `frontend/src/utils/apiFunctions.js:478-493`()
- `frontend/src/utils/apiFunctions.js:495-508`()
- `frontend/src/utils/apiFunctions.js:510-522`()
- `server/routes/batch.py:20-30`()
- `server/routes/batch.py:33-43`()
- `server/routes/batch.py:46-56`()

## Upload Endpoints

Beyond workflow YAMLs, other files can be uploaded.

*   **Upload File**: `uploadFile`() in the frontend calls `/api/uploads/file` (POST).
    *   The backend endpoint `server/routes/uploads.py::upload_file`() handles general file uploads, typically for attachments or other workflow-related resources.

Sources:
- `frontend/src/utils/apiFunctions.js:361-398`()
- `server/routes/uploads.py:17-30`()

## Frontend API Client (`apiFunctions.js`)

The `frontend/src/utils/apiFunctions.js`() file serves as the primary interface for the frontend to interact with the backend API. It encapsulates the logic for making HTTP requests, handling responses, and managing potential errors.

```mermaid
classDiagram
    direction LR
    class apiFunctions_js {
        +addYamlSuffix(filename)
        +postYaml(filename, content)
        +updateYaml(filename, content)
        +postYamlNameChange(filename, newFilename)
        +postYamlCopy(filename, newFilename)
        +fetchWorkflowsWithDesc()
        +fetchWorkflowYAML(filename)
        +fetchWorkflowArgs(filename)
        +deleteWorkflow(filename)
        +fetchVueGraph(yamlContent)
        +postVueGraph(vueGraph)
        +uploadFile(file, filename, fileType)
        +fetchConfigSchema(schemaPath)
        +downloadSession(sessionId)
        +fetchLocalTools()
        +createLocalTool(filename, content, overwrite)
        +startBatchRun(workflowName, batchConfig)
        +getBatchRunStatus(batchId)
        +stopBatchRun(batchId)
    }
```
Sources:
- `frontend/src/utils/apiFunctions.js`()

## Middleware

The backend uses several middleware components to enhance security, logging, and request handling. These are configured in `utils/middleware.py`() and applied in `server/bootstrap.py`().

*   **CORS Middleware**: `utils/middleware.py::add_cors_middleware`() configures Cross-Origin Resource Sharing, allowing the frontend to make requests to the backend.
*   **Correlation ID Middleware**: `utils/middleware.py::correlation_id_middleware`() adds a unique `X-Correlation-ID` to each request and response for tracing and logging.
*   **Security Middleware**: `utils/middleware.py::security_middleware`() performs checks like validating content types for JSON endpoints and preventing path traversal attacks by inspecting URL paths.
*   **Rate Limit Middleware**: `utils/middleware.py::rate_limit_middleware`() is a placeholder for future rate-limiting functionality.

```mermaid
graph TD
    A[Client Request] --> B[FastAPI App];
    B -- "HTTP Request" --> C[CORS Middleware];
    C -- "Request" --> D[Correlation ID Middleware];
    D -- "Request with Correlation ID" --> E[Security Middleware];
    E -- "Validated Request" --> F[Rate Limit Middleware (Optional)];
    F -- "Processed Request" --> G[Route Handler];
    G -- "Response" --> F;
    F -- "Response" --> E;
    E -- "Response" --> D;
    D -- "Response with Correlation ID" --> C;
    C -- "HTTP Response" --> B;
    B --> A;
```
Sources:
- `utils/middleware.py:90-116`()
- `utils/middleware.py:16-47`()
- `utils/middleware.py:50-78`()
- `utils/middleware.py:81-87`()
- `server/bootstrap.py:16-22`()
- `server/bootstrap.py:25`()
- `utils/middleware.py:118-128`()

---

