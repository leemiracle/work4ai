<!-- source: DeepWiki mcp.deepwiki.com · repo mlflow/mlflow · page 10 Environment and Configuration · fetched 2026-11-19 -->

# Environment and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/flower_classifier/image_pyfunc.py](examples/flower_classifier/image_pyfunc.py)
- [examples/pyfunc/README.md](examples/pyfunc/README.md)
- [examples/pyfunc/custom_code.py](examples/pyfunc/custom_code.py)
- [examples/pyfunc/infer_model_code_paths.py](examples/pyfunc/infer_model_code_paths.py)
- [examples/pyfunc/train.py](examples/pyfunc/train.py)
- [mlflow/entities/_job_status.py](mlflow/entities/_job_status.py)
- [mlflow/environment_variables.py](mlflow/environment_variables.py)
- [mlflow/genai/scorers/job.py](mlflow/genai/scorers/job.py)
- [mlflow/server/__init__.py](mlflow/server/__init__.py)
- [mlflow/server/job_api.py](mlflow/server/job_api.py)
- [mlflow/server/jobs/__init__.py](mlflow/server/jobs/__init__.py)
- [mlflow/server/jobs/_executor_runner.py](mlflow/server/jobs/_executor_runner.py)
- [mlflow/server/jobs/_job_runner.py](mlflow/server/jobs/_job_runner.py)
- [mlflow/server/jobs/executor.py](mlflow/server/jobs/executor.py)
- [mlflow/server/jobs/executor_registry.py](mlflow/server/jobs/executor_registry.py)
- [mlflow/server/jobs/local_executor.py](mlflow/server/jobs/local_executor.py)
- [mlflow/server/jobs/router.py](mlflow/server/jobs/router.py)
- [mlflow/server/jobs/utils.py](mlflow/server/jobs/utils.py)
- [mlflow/utils/_capture_modules.py](mlflow/utils/_capture_modules.py)
- [mlflow/utils/_capture_transformers_modules.py](mlflow/utils/_capture_transformers_modules.py)
- [mlflow/utils/environment.py](mlflow/utils/environment.py)
- [mlflow/utils/requirements_utils.py](mlflow/utils/requirements_utils.py)
- [tests/projects/utils.py](tests/projects/utils.py)
- [tests/pyfunc/custom_model/transitive_test/__init__.py](tests/pyfunc/custom_model/transitive_test/__init__.py)
- [tests/pyfunc/custom_model/transitive_test/model_with_transitive.py](tests/pyfunc/custom_model/transitive_test/model_with_transitive.py)
- [tests/pyfunc/custom_model/transitive_test/transitive_dependency.py](tests/pyfunc/custom_model/transitive_test/transitive_dependency.py)
- [tests/pyfunc/test_inferred_code_path.py](tests/pyfunc/test_inferred_code_path.py)
- [tests/server/auth/test_fastapi_job_ownership.py](tests/server/auth/test_fastapi_job_ownership.py)
- [tests/server/jobs/test_endpoint.py](tests/server/jobs/test_endpoint.py)
- [tests/server/jobs/test_executor_engine.py](tests/server/jobs/test_executor_engine.py)
- [tests/server/jobs/test_executor_registry.py](tests/server/jobs/test_executor_registry.py)
- [tests/server/jobs/test_jobs.py](tests/server/jobs/test_jobs.py)
- [tests/server/jobs/test_router.py](tests/server/jobs/test_router.py)
- [tests/server/jobs/test_utils.py](tests/server/jobs/test_utils.py)
- [tests/server/test_init.py](tests/server/test_init.py)
- [tests/utils/test_environment.py](tests/utils/test_environment.py)
- [tests/utils/test_requirements_utils.py](tests/utils/test_requirements_utils.py)

</details>



This document introduces MLflow's environment variable configuration system, HTTP communication and REST utilities, and Python environment packaging mechanisms. It covers how MLflow configures behavior through centralized environment variables, manages robust HTTP requests with retry logic and authentication, and handles dependency resolution for reproducible model environments.

As a parent page, this section provides a high-level overview of configuration subsystems. For detailed documentation, refer to the child pages:
- **Environment Variables**: [Environment Variables](#10.1) — Detailed reference for all `MLFLOW_*` environment variables, `_EnvironmentVariable`, and `_BooleanEnvironmentVariable` classes.
- **HTTP Communication and REST Utilities**: [HTTP Communication and REST Utilities](#10.2) — In-depth coverage of `rest_utils.py`, `request_utils.py`, retry mechanisms, and request header providers.
- **Environment Packaging**: [Environment Packaging and Dependency Resolution](#10.3) — Documentation on conda, virtualenv, uv environment management, and dependency inference via requirements utilities.

---

## Environment Variable System

MLflow uses a centralized environment variable system defined in `mlflow/environment_variables.py`. All environment variables adhere to strict naming conventions:
- **Public variables**: Names begin with `MLFLOW_` [mlflow/environment_variables.py:4-4]()
- **Internal-use variables**: Names begin with `_MLFLOW_` [mlflow/environment_variables.py:5-5]()

### Environment Variable Classes

The configuration system is built around `_EnvironmentVariable` for typed value parsing and `_BooleanEnvironmentVariable` for boolean flags [mlflow/environment_variables.py:13-98]().

Title: Environment Variable Entity Relationships
```mermaid
classDiagram
    class "_EnvironmentVariable" {
        +str name
        +type type
        +default default
        +bool defined
        +get_raw() str|None
        +set(value)
        +unset()
        +get() Any
    }

    class "_BooleanEnvironmentVariable" {
        +get() bool
    }

    "_EnvironmentVariable" <|-- "_BooleanEnvironmentVariable"

    class "EnvironmentVariableUsage" {
        "MLFLOW_TRACKING_URI"
        "MLFLOW_HTTP_REQUEST_MAX_RETRIES"
        "MLFLOW_S3_ENDPOINT_URL"
        "MLFLOW_SCORING_SERVER_REQUEST_TIMEOUT"
        "MLFLOW_ENABLE_MULTIPART_UPLOAD"
        "MLFLOW_ENABLE_ASYNC_TRACE_LOGGING"
    }

    "_EnvironmentVariable" --> "EnvironmentVariableUsage" : "configures"
```
Sources: [mlflow/environment_variables.py:13-99]()

### Key Environment Variable Categories

| Category | Examples | Purpose |
|----------|----------|---------|
| **Tracking URIs** | `MLFLOW_TRACKING_URI`, `MLFLOW_REGISTRY_URI` | Configure backend storage and model registry locations [mlflow/environment_variables.py:103-107]() |
| **Workspace Management** | `MLFLOW_ENABLE_WORKSPACES`, `MLFLOW_WORKSPACE_STORE_URI` | Control workspace-aware behavior and specify workspace store URI [mlflow/environment_variables.py:111-116]() |
| **AI Gateway & Assistant** | `MLFLOW_ENABLE_AI_GATEWAY`, `MLFLOW_ENABLE_REMOTE_ASSISTANT`, `MLFLOW_SANDBOX_DOCKER_IMAGE` | Enable AI Gateway features, remote assistant capabilities, and sandbox Docker images [mlflow/environment_variables.py:119-166]() |
| **HTTP Configuration** | `MLFLOW_HTTP_REQUEST_MAX_RETRIES`, `MLFLOW_HTTP_REQUEST_TIMEOUT` | Control HTTP retry behavior and timeouts |
| **Authentication** | `MLFLOW_TRACKING_USERNAME`, `MLFLOW_TRACKING_TOKEN` | Configure credentials for remote tracking servers |
| **Storage & Multipart** | `MLFLOW_S3_ENDPOINT_URL`, `MLFLOW_ENABLE_MULTIPART_UPLOAD` | Cloud storage and parallel artifact transfer settings |
| **Serving & Tracing** | `MLFLOW_SCORING_SERVER_REQUEST_TIMEOUT`, `MLFLOW_ENABLE_ASYNC_TRACE_LOGGING` | Model serving and asynchronous trace logging flags |

For details on all supported variables, see [Environment Variables](#10.1).

Sources: [mlflow/environment_variables.py:101-168]()

---

## HTTP Communication Configuration

MLflow's HTTP communication system provides configurable retry logic, timeout handling, and authentication through `http_request` in `mlflow/utils/rest_utils.py` and robust session management in `mlflow/utils/request_utils.py`.

### HTTP Request Flow with Retry Logic

The request lifecycle resolves headers, injects workspace context, and applies exponential backoff with jitter for transient network failures.

Title: HTTP Request Lifecycle with Retries
```mermaid
sequenceDiagram
    participant Client as "MlflowClient"
    participant http_request as "mlflow.utils.rest_utils.http_request"
    participant retry_logic as "mlflow.utils.request_utils._get_http_response_with_retries"
    participant requests as "requests.Session"
    participant Server as "Tracking Server"

    Client->>http_request: "http_request(host_creds, endpoint, method)"
    http_request->>http_request: "resolve_request_headers()"
    http_request->>http_request: "get_request_workspace()"
    http_request->>retry_logic: "_get_http_response_with_retries()"

    loop "Retry with Jittered Backoff"
        retry_logic->>requests: "request(method, url, headers, timeout)"
        requests->>Server: "HTTP Request"
        Server-->>requests: "Response (429/500/503)"

        alt "Is Transient Failure"
            retry_logic->>retry_logic: "JitteredRetry.get_backoff_time()"
            retry_logic->>retry_logic: "time.sleep()"
        else "Success or Fatal Error"
            retry_logic-->>http_request: "Response"
        end
    end

    http_request-->>Client: "Response"
```
Sources: [mlflow/utils/rest_utils.py:103-146](), [mlflow/utils/request_utils.py:146-190]()

### HTTP Configuration and Authentication

The retry subsystem relies on `JitteredRetry` to wrap `urllib3` retry logic, adding randomness to wait times. Connection efficiency is optimized via TCP keepalive options configured in `_build_socket_options`. Authentication is managed via `MlflowHostCreds`, supporting Basic Auth, Bearer Tokens, and Databricks SDK authentication.

For detailed documentation, see [HTTP Communication and REST Utilities](#10.2).

Sources: [mlflow/utils/rest_utils.py:103-146](), [mlflow/utils/request_utils.py:146-190]()

---

## Environment Packaging and Dependency Resolution

MLflow manages Python environments for reproducible model deployment using `conda`, `virtualenv`, and `uv` package managers.

### Environment Packaging Architecture

MLflow encapsulates environment specifications in model metadata artifacts (such as `conda.yaml`, `requirements.txt`, and `python_env.yaml`), enabling serving runtimes to reconstruct exact execution environments.

Title: Environment Packaging Components
```mermaid
graph TD
    ArtifactRepo["ArtifactRepository"] --> CondaYAML["conda.yaml"]
    ArtifactRepo --> RequirementsTXT["requirements.txt"]
    ArtifactRepo --> PythonEnvYAML["python_env.yaml"]

    subgraph "Resolution Utilities"
        CondaYAML --> EnvModule["mlflow.utils.environment"]
        RequirementsTXT --> ReqUtils["mlflow.utils.requirements_utils"]
    end

    EnvModule --> ReqUtils
```
Sources: [mlflow/utils/environment.py:58-68](), [mlflow/utils/requirements_utils.py:1-4]()

Dependency inference and requirements parsing are handled via environment utilities (`mlflow/utils/environment.py` [mlflow/utils/environment.py:1-1127](), `mlflow/utils/requirements_utils.py` [mlflow/utils/requirements_utils.py:1-708]()), which support recursive references, version constraints, and virtual environment provisioning.

For complete details on dependency resolution and environment managers, see [Environment Packaging and Dependency Resolution](#10.3).

Sources: [mlflow/utils/environment.py:58-68](), [mlflow/utils/requirements_utils.py:1-4]()

---

## Configuration Validation and Limits

MLflow enforces bounds on configuration parameters to prevent excessive resource utilization:
- **HTTP Retry Limits**: Internal safety limits restrict maximum retries.
- **Backoff Limits**: Backoff parameters restrict maximum backoff wait times.
- **Job Execution Configuration**: Environment variables like `MLFLOW_SERVER_JOB_ENABLE_PERIODIC_TASKS` [mlflow/environment_variables.py:18-19]() control job runner behavior, and `MLFLOW_SERVER_JOB_TRANSIENT_ERROR_RETRY_BASE_DELAY` [mlflow/server/jobs/utils.py:28-28]() and `MLFLOW_SERVER_JOB_TRANSIENT_ERROR_RETRY_MAX_DELAY` [mlflow/server/jobs/utils.py:29-29]() define retry delays for transient errors in jobs.
- **Runtime Context**: Utilities detect execution within Databricks Notebooks, Jobs, or Model Serving environments.

Sources: [mlflow/environment_variables.py:1-1926](), [mlflow/server/jobs/utils.py:28-29](), [tests/server/jobs/test_jobs.py:14-19]()

---

