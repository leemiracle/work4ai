<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/ChatDev · extra page Batch Execution Service · fetched 2026-11-13 -->

# Batch Execution Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/pages/BatchRunView.vue](frontend/src/pages/BatchRunView.vue)
- [frontend/src/pages/TutorialView.vue](frontend/src/pages/TutorialView.vue)
- [frontend/src/router/index.js](frontend/src/router/index.js)
- [server/routes/batch.py](server/routes/batch.py)
- [server/services/batch_parser.py](server/services/batch_parser.py)
- [server/services/batch_run_service.py](server/services/batch_run_service.py)
- [uv.lock](uv.lock)
- [workflow/graph_context.py](workflow/graph_context.py)

</details>



The Batch Execution Service enables users to run multiple tasks in parallel using a single workflow definition and a batch input file. This is particularly useful for scenarios requiring repetitive execution of a workflow with varying inputs, such as testing, data processing, or generating multiple outputs based on a dataset. The service integrates with the frontend for user interaction and provides real-time progress updates via WebSockets.

## Architecture and Data Flow

The batch execution process involves several components:

1.  **Frontend (`BatchRunView.vue`)**: Provides the user interface for selecting a workflow, uploading a batch input file (CSV/Excel), configuring batch settings (e.g., parallelism, log level), and monitoring the execution progress.
2.  **Backend API (`routes/batch.py`)**: Exposes the `/api/workflows/batch` endpoint to initiate batch runs. It receives the uploaded file, session ID, workflow YAML file name, and batch settings.
3.  **Batch Parser (`server/services/batch_parser.py`)**: Responsible for parsing the uploaded CSV or Excel file into a list of `BatchTask` objects. Each `BatchTask` represents a single execution of the workflow with specific inputs.
4.  **Batch Run Service (`server/services/batch_run_service.py`)**: Orchestrates the parallel execution of individual tasks. It manages concurrency using semaphores, executes each task, collects results, and reports progress back to the frontend via WebSockets.
5.  **Workflow Execution Core**: For each `BatchTask`, the `BatchRunService` invokes the core workflow execution logic, similar to a single workflow run, but with inputs derived from the batch file.

The data flow is as follows:

1.  The user interacts with the `BatchRunView` in the frontend to select a workflow and upload an input file.
2.  Upon initiating a batch run, the frontend sends a POST request to `/api/workflows/batch` with the file, session ID, workflow name, and batch parameters [server/routes/batch.py:15-21]().
3.  The `execute_batch` endpoint in `routes/batch.py` receives the request. It reads the uploaded file content and uses `parse_batch_file` from `batch_parser.py` to convert it into a list of `BatchTask` objects [server/routes/batch.py:31-32]().
4.  A `BatchRunService` instance is created, and its `run_batch` method is called asynchronously [server/routes/batch.py:44-54]().
5.  The `run_batch` method iterates through the `BatchTask` list, executing each task concurrently up to the `max_parallel` limit [server/services/batch_run_service.py:51-52]().
6.  For each task, `_run_single_task` is called, which sets up a `GraphContext` and `GraphExecutor` to run the specified workflow with the task's inputs [server/services/batch_run_service.py:200-220]().
7.  During execution, `websocket_manager` sends real-time updates (e.g., `batch_task_started`, `batch_task_completed`, `batch_task_failed`) to the frontend [server/services/batch_run_service.py:63-70](), [server/services/batch_run_service.py:98-110](), [server/services/batch_run_service.py:129-138]().
8.  Upon completion of all tasks, `_write_batch_outputs` saves the aggregated results to CSV and JSON files in the session's warehouse directory [server/services/batch_run_service.py:162-190]().
9.  A final `batch_completed` message is sent to the frontend [server/services/batch_run_service.py:152-159]().

```mermaid
graph TD
    subgraph Frontend
        A[BatchRunView.vue] -- User Action (Upload File, Start Batch) --> B(POST /api/workflows/batch)
        A -- Real-time Updates (WebSocket) --> F[Log Display / Dashboard]
    end

    subgraph Backend
        B -- FastAPI Route --> C{routes/batch.py::execute_batch}
        C -- Reads File Content --> D[server/services/batch_parser.py::parse_batch_file]
        D -- Returns List of BatchTask --> C
        C -- Creates BatchRunService & Calls run_batch (async) --> E[server/services/batch_run_service.py::run_batch]
        E -- Manages Concurrency (Semaphore) --> G{server/services/batch_run_service.py::run_task}
        G -- Calls _run_single_task --> H[Workflow Execution Core]
        H -- Returns Task Results --> G
        G -- Sends WebSocket Messages --> I(WebSocketManager)
        E -- Writes Batch Outputs --> J[Warehouse Directory (CSV, JSON)]
        I -- Sends Messages to Frontend --> A
    end

    subgraph Workflow Execution Core
        H -- Initializes --> K[workflow/graph_context.py::GraphContext]
        H -- Executes --> L[workflow/graph.py::GraphExecutor]
        L -- Uses TaskInputBuilder --> M[utils/task_input.py::TaskInputBuilder]
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#ccf,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:2px
    style D fill:#ccf,stroke:#333,stroke-width:2px
    style E fill:#ccf,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#ccf,stroke:#333,stroke-width:2px
    style H fill:#cfc,stroke:#333,stroke-width:2px
    style I fill:#ccf,stroke:#333,stroke-width:2px
    style J fill:#fcc,stroke:#333,stroke-width:2px
    style K fill:#cfc,stroke:#333,stroke-width:2px
    style L fill:#cfc,stroke:#333,stroke-width:2px
    style M fill:#cfc,stroke:#333,stroke-width:2px
```
Sources: [frontend/src/pages/BatchRunView.vue](), [server/routes/batch.py:15-21](), [server/routes/batch.py:31-32](), [server/routes/batch.py:44-54](), [server/services/batch_run_service.py:51-52](), [server/services/batch_run_service.py:63-70](), [server/services/batch_run_service.py:98-110](), [server/services/batch_run_service.py:129-138](), [server/services/batch_run_service.py:152-159](), [server/services/batch_run_service.py:162-190](), [server/services/batch_run_service.py:200-220]()

## Frontend Component: `BatchRunView.vue`

The `BatchRunView.vue` component provides the user interface for managing batch executions.

### Key Features

*   **Workflow Selection**: Allows users to select a workflow YAML file from a dropdown list [frontend/src/pages/BatchRunView.vue:66-111]().
*   **Input File Upload**: Supports uploading CSV or Excel files containing batch tasks [frontend/src/pages/BatchRunView.vue:113-132]().
*   **Batch Settings**: A modal dialog (`BatchSettingsModal`) allows configuring `max_parallel` (number of concurrent tasks) and `log_level` [frontend/src/pages/BatchRunView.vue:6-11]().
*   **Real-time Logging**: Displays log messages for each task and overall batch progress in a terminal-like view [frontend/src/pages/BatchRunView.vue:17-25]().
*   **Dashboard Metrics**: Shows key metrics like completed rows, total time, success rate, and current status in a dashboard view [frontend/src/pages/BatchRunView.vue:29-59]().
*   **Progress Bar**: Visualizes the overall progress of the batch run [frontend/src/pages/BatchRunView.vue:54-58]().
*   **Output Download**: Provides a button to download the batch results (CSV and JSON) once the run is complete [frontend/src/pages/BatchRunView.vue:200-208]().

### Routing

The `BatchRunView` is accessible via the `/batch-run` route, as defined in `frontend/src/router/index.js` [frontend/src/router/index.js:18-20]().

### Data Handling

The component uses `ref` and `reactive` from Vue to manage its state, including:
*   `workflowFiles`: List of available workflow YAML files.
*   `selectedWorkflow`: The currently selected workflow.
*   `selectedInputFile`: The uploaded batch input file.
*   `logMessages`: Array of log entries for display.
*   `status`, `completedRows`, `totalRows`, `successCount`, `failureCount`, `totalTime`: Metrics for the dashboard.
*   `maxParallel`, `logLevel`: Batch execution settings.

WebSocket messages from the backend are processed to update the UI in real-time. For example, `batch_task_started` and `batch_task_completed` events update the progress and metrics.

Sources: [frontend/src/pages/BatchRunView.vue](), [frontend/src/pages/BatchRunView.vue:6-11](), [frontend/src/pages/BatchRunView.vue:17-25](), [frontend/src/pages/BatchRunView.vue:29-59](), [frontend/src/pages/BatchRunView.vue:54-58](), [frontend/src/pages/BatchRunView.vue:66-111](), [frontend/src/pages/BatchRunView.vue:113-132](), [frontend/src/pages/BatchRunView.vue:200-208](), [frontend/src/router/index.js:18-20]()

## Backend API Endpoint: `/api/workflows/batch`

The FastAPI endpoint `POST /api/workflows/batch` initiates a batch workflow execution.

### Parameters

*   `file`: The uploaded batch input file (CSV or Excel) [server/routes/batch.py:16]().
*   `session_id`: The ID of the current user session [server/routes/batch.py:17]().
*   `yaml_file`: The name of the workflow YAML file to execute for each task [server/routes/batch.py:18]().
*   `max_parallel`: (Optional) The maximum number of tasks to run concurrently, defaults to 5 [server/routes/batch.py:19]().
*   `log_level`: (Optional) The logging level for the batch run (e.g., "DEBUG", "INFO") [server/routes/batch.py:20]().

### Functionality

1.  **Session Validation**: Ensures the `session_id` is valid and connected to a WebSocket manager [server/routes/batch.py:23-25]().
2.  **Parameter Validation**: Checks `max_parallel` is at least 1 [server/routes/batch.py:27-28]() and `log_level` is a valid `LogLevel` enum member [server/routes/batch.py:37-41]().
3.  **File Parsing**: Reads the uploaded file content and calls `parse_batch_file` to extract `BatchTask` objects [server/routes/batch.py:31-32]().
4.  **Asynchronous Execution**: Creates an instance of `BatchRunService` and calls its `run_batch` method. This call is wrapped in `asyncio.create_task` to allow the API endpoint to return immediately while the batch run proceeds in the background [server/routes/batch.py:44-54]().
5.  **Response**: Returns a status indicating that the batch run has been accepted, along with the session ID, batch ID, and task count [server/routes/batch.py:56-61]().

Sources: [server/routes/batch.py:15-21](), [server/routes/batch.py:16](), [server/routes/batch.py:17](), [server/routes/batch.py:18](), [server/routes/batch.py:19](), [server/routes/batch.py:20](), [server/routes/batch.py:23-25](), [server/routes/batch.py:27-28](), [server/routes/batch.py:31-32](), [server/routes/batch.py:37-41](), [server/routes/batch.py:44-54](), [server/routes/batch.py:56-61]()

## Batch Parser Service: `server/services/batch_parser.py`

The `batch_parser.py` module is responsible for converting raw batch input files (CSV or Excel) into a structured list of `BatchTask` objects.

### `BatchTask` Dataclass

The `BatchTask` dataclass defines the structure for each individual task within a batch run [server/services/batch_parser.py:14-19]():

*   `row_index`: The original row number in the input file.
*   `task_id`: An optional unique identifier for the task.
*   `task_prompt`: The main prompt or task description for the workflow.
*   `attachment_paths`: A list of file paths for attachments relevant to this task.
*   `vars_override`: A dictionary of variables to override in the workflow's context for this specific task.

### `parse_batch_file` Function

This is the main entry point for parsing batch files [server/services/batch_parser.py:23-38]().

1.  **File Type Check**: Validates that the input file is either CSV, XLSX, or XLS [server/services/batch_parser.py:26-27]().
2.  **Read Data**: Calls `_read_csv` or `_read_excel` based on the file extension to load the data into a Pandas DataFrame [server/services/batch_parser.py:29-32]().
3.  **Parse DataFrame**: Delegates to `_parse_dataframe` to convert the DataFrame rows into `BatchTask` objects [server/services/batch_parser.py:34]().
4.  **Error Handling**: Raises `ValidationError` for unsupported file types, empty batch files, or issues during parsing.

### `_parse_dataframe` Function

This internal function processes the Pandas DataFrame to create `BatchTask` instances [server/services/batch_parser.py:63-102]().

1.  **Column Mapping**: Identifies standard columns like "id", "task", "attachments", and "vars" (case-insensitive) [server/services/batch_parser.py:64-68]().
2.  **Row Iteration**: Iterates through each row of the DataFrame [server/services/batch_parser.py:73]().
3.  **Data Extraction**:
    *   `task_prompt`: Extracted from the "task" column using `_get_cell_text` [server/services/batch_parser.py:74]().
    *   `attachment_paths`: Parsed from the "attachments" column, expecting a JSON list, using `_parse_json_list` [server/services/batch_parser.py:75]().
    *   `vars_override`: Parsed from the "vars" column, expecting a JSON object, using `_parse_json_dict` [server/services/batch_parser.py:76]().
4.  **Validation**:
    *   Ensures that at least `task_prompt` or `attachment_paths` is provided for each task [server/services/batch_parser.py:78-82]().
    *   Checks for duplicate `task_id` values [server/services/batch_parser.py:85-91]().
5.  **Task Creation**: Appends a new `BatchTask` object to the list [server/services/batch_parser.py:93-100]().

Sources: [server/services/batch_parser.py:14-19](), [server/services/batch_parser.py:23-38](), [server/services/batch_parser.py:26-27](), [server/services/batch_parser.py:29-32](), [server/services/batch_parser.py:34](), [server/services/batch_parser.py:63-102](), [server/services/batch_parser.py:64-68](), [server/services/batch_parser.py:73](), [server/services/batch_parser.py:74](), [server/services/batch_parser.py:75](), [server/services/batch_parser.py:76](), [server/services/batch_parser.py:78-82](), [server/services/batch_parser.py:85-91]()

## Batch Run Service: `server/services/batch_run_service.py`

The `BatchRunService` class orchestrates the execution of multiple `BatchTask` objects in parallel.

### `BatchRunService` Class

*   **`__init__`**: Initializes a logger for the service [server/services/batch_run_service.py:29-30]().

### `run_batch` Method

This asynchronous method manages the entire batch execution process [server/services/batch_run_service.py:33-160]().

1.  **Initialization**:
    *   Sets up `batch_id` and `total` task count [server/services/batch_run_service.py:43-44]().
    *   Sends a `batch_started` WebSocket message to the frontend [server/services/batch_run_service.py:46-49]().
    *   Initializes an `asyncio.Semaphore` to control `max_parallel` concurrent tasks [server/services/batch_run_service.py:51]().
    *   Initializes counters for `success_count` and `failure_count`, and a list `result_rows` to store results [server/services/batch_run_service.py:52-54]().
2.  **`run_task` Inner Function**:
    *   This `async` function is responsible for executing a single `BatchTask` [server/services/batch_run_service.py:56-144]().
    *   Generates a unique `task_id` and `task_dir` for each task [server/services/batch_run_service.py:58-59]().
    *   Sends a `batch_task_started` WebSocket message [server/services/batch_run_service.py:63-70]().
    *   Calls `_run_single_task` in a separate thread (`asyncio.to_thread`) to avoid blocking the event loop with synchronous workflow execution [server/services/batch_run_service.py:75-82]().
    *   **Success Handling**: If `_run_single_task` succeeds, increments `success_count`, appends results to `result_rows`, and sends a `batch_task_completed` WebSocket message [server/services/batch_run_service.py:83-110]().
    *   **Failure Handling**: If an exception occurs, increments `failure_count`, records the error in `result_rows`, and sends a `batch_task_failed` WebSocket message [server/services/batch_run_service.py:112-138]().
3.  **`run_with_limit` Inner Function**:
    *   Acquires a semaphore before calling `run_task`, ensuring that `max_parallel` tasks are run concurrently [server/services/batch_run_service.py:141-143]().
4.  **Parallel Execution**: Uses `asyncio.gather` to run all `run_with_limit` tasks concurrently [server/services/batch_run_service.py:145]().
5.  **Output Writing**: After all tasks complete, calls `_write_batch_outputs` to save the aggregated results [server/services/batch_run_service.py:147]().
6.  **Completion Message**: Sends a final `batch_completed` WebSocket message to the frontend [server/services/batch_run_service.py:149-159]().

### `_run_single_task` Method

This private method executes a single workflow for a given `BatchTask` [server/services/batch_run_service.py:193-255]().

1.  **Workflow Loading**: Loads the `GraphConfig` for the specified `yaml_file` [server/services/batch_run_service.py:200]().
2.  **Task Input Building**: Uses `TaskInputBuilder` to construct the `task_input` dictionary, incorporating the `task_prompt`, `attachment_paths`, and `vars_override` from the `BatchTask` [server/services/batch_run_service.py:202-208]().
3.  **Graph Context Setup**: Creates a `GraphContext` and sets its output directory to the task-specific `task_dir` [server/services/batch_run_service.py:210-214]().
4.  **Workflow Execution**: Initializes and runs a `GraphExecutor` with the `GraphContext` and `task_input` [server/services/batch_run_service.py:216-220]().
5.  **Result Collection**: Records the execution duration, token usage, and graph outputs [server/services/batch_run_service.py:222-230]().
6.  **Return Value**: Returns a dictionary containing the task's results, status, and metrics [server/services/batch_run_service.py:232-240]().

### `_write_batch_outputs` Method

This private method writes the collected batch results to CSV and JSON files [server/services/batch_run_service.py:162-190]().

1.  **Output Directory**: Creates a session-specific directory in the `WARE_HOUSE_DIR` [server/services/batch_run_service.py:163-164]().
2.  **CSV Output**: Writes results to `batch_results.csv`, including `row_index`, `task_id`, `status`, `duration_ms`, `token_usage`, `results`, and `error` [server/services/batch_run_service.py:166-187]().
3.  **JSON Output**: Dumps the full `result_rows` list to `batch_manifest.json` [server/services/batch_run_service.py:189-190]().

Sources: [server/services/batch_run_service.py:29-30](), [server/services/batch_run_service.py:33-160](), [server/services/batch_run_service.py:43-44](), [server/services/batch_run_service.py:46-49](), [server/services/batch_run_service.py:51](), [server/services/batch_run_service.py:52-54](), [server/services/batch_run_service.py:56-144](), [server/services/batch_run_service.py:58-59](), [server/services/batch_run_service.py:63-70](), [server/services/batch_run_service.py:75-82](), [server/services/batch_run_service.py:83-110](), [server/services/batch_run_service.py:112-138](), [server/services/batch_run_service.py:141-143](), [server/services/batch_run_service.py:145](), [server/services/batch_run_service.py:147](), [server/services/batch_run_service.py:149-159](), [server/services/batch_run_service.py:162-190](), [server/services/batch_run_service.py:163-164](), [server/services/batch_run_service.py:166-187](), [server/services/batch_run_service.py:189-190](), [server/services/batch_run_service.py:193-255](), [server/services/batch_run_service.py:200](), [server/services/batch_run_service.py:202-208](), [server/services/batch_run_service.py:210-214](), [server/services/batch_run_service.py:216-220](), [server/services/batch_run_service.py:222-230](), [server/services/batch_run_service.py:232-240]()

```mermaid
classDiagram
    direction BT
    class BatchRunService {
        +run_batch(session_id, yaml_file, tasks, websocket_manager, max_parallel, file_base, log_level)
        -_run_single_task(session_id, yaml_file, task, task_dir, log_level)
        -_write_batch_outputs(session_id, result_rows)
        -_sanitize_label(label)
    }

    class BatchTask {
        +row_index: int
        +task_id: Optional[str]
        +task_prompt: str
        +attachment_paths: List[str]
        +vars_override: Dict[str, Any]
    }

    class BatchParser {
        +parse_batch_file(content, filename)
        -_read_csv(content)
        -_read_excel(content)
        -_parse_dataframe(df)
        -_get_cell_text(row, column)
        -_parse_json_list(row, column, row_index)
        -_parse_json_dict(row, column, row_index)
        -_ensure_string_list(value, row_index, field)
    }

    class FastAPI_Route {
        +execute_batch(file, session_id, yaml_file, max_parallel, log_level)
    }

    class GraphExecutor {
        +execute(context, task_input)
    }

    class GraphContext {
        +config: GraphConfig
        +vars: Dict[str, Any]
        +directory: Path
        +record(outputs)
    }

    class TaskInputBuilder {
        +build(task_prompt, attachment_paths, vars_override)
    }

    class WebSocketManager {
        +send_message(session_id, message)
    }

    FastAPI_Route --> BatchParser : "calls parse_batch_file"
    FastAPI_Route --> BatchRunService : "calls run_batch (async)"
    BatchParser ..> BatchTask : "creates"
    BatchRunService ..> BatchTask : "processes"
    BatchRunService --> GraphExecutor : "calls execute"
    BatchRunService --> GraphContext : "configures"
    BatchRunService --> TaskInputBuilder : "uses to build input"
    BatchRunService --> WebSocketManager : "sends progress updates"
    GraphExecutor --> GraphContext : "operates on"
    GraphContext ..> GraphConfig : "contains"
    BatchRunService ..> LogLevel : "uses"
    FastAPI_Route ..> LogLevel : "uses"
```
Sources: [server/services/batch_run_service.py](), [server/services/batch_parser.py](), [server/routes/batch.py](), [workflow/graph_context.py](), [entity/enums.py](), [entity/graph_config.py](), [utils/task_input.py]()

---

