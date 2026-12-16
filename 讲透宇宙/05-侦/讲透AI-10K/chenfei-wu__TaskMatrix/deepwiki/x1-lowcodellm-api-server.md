<!-- source: DeepWiki mcp.deepwiki.com · repo chenfei-wu/TaskMatrix · extra page LowCodeLLM API Server · fetched 2026-11-19 -->

# LowCodeLLM API Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LowCodeLLM/Dockerfile](LowCodeLLM/Dockerfile)
- [LowCodeLLM/src/app.py](LowCodeLLM/src/app.py)
- [LowCodeLLM/src/requirements.txt](LowCodeLLM/src/requirements.txt)
- [LowCodeLLM/src/supervisord.conf](LowCodeLLM/src/supervisord.conf)

</details>



## Purpose and Overview

The LowCodeLLM API Server provides the HTTP interface for interacting with the LowCodeLLM system. It exposes endpoints for generating workflows from natural language prompts, extending existing workflows, and executing workflows. This server acts as the middleware between user interfaces (like the web UI described in [LowCodeLLM Web Interface](#1.2.3)) and the core LowCodeLLM functionality.

For details about the overall LowCodeLLM architecture and internal components, see [LowCodeLLM Architecture](#1.2.1).

## Architecture Overview

The API server is built using Flask and follows a straightforward RESTful design. It initializes the core `lowCodeLLM` engine and exposes its functionality through HTTP endpoints.

```mermaid
graph TD
    subgraph "Client Applications"
        WebUI["Web Interface"]
        OtherClients["Other Clients"]
    end
    
    subgraph "LowCodeLLM API Server"
        FlaskApp["app.py Flask Application"]
        CORS["CORS Middleware"]
        Logging["Logging System"]
        APIEndpoints["API Endpoints"]
    end
    
    subgraph "Core Engine"
        LowCodeLLMEngine["lowCodeLLM Class"]
        PlanningLLM["Planning LLM"]
        ExecutingLLM["Executing LLM"]
    end
    
    WebUI --> |"HTTP Requests"| FlaskApp
    OtherClients --> |"HTTP Requests"| FlaskApp
    FlaskApp --> CORS
    FlaskApp --> Logging
    FlaskApp --> APIEndpoints
    APIEndpoints --> |"Function Calls"| LowCodeLLMEngine
    LowCodeLLMEngine --> PlanningLLM
    LowCodeLLMEngine --> ExecutingLLM
```

Sources: [LowCodeLLM/src/app.py:1-66]()

## API Endpoints

The server exposes four main endpoints:

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/` | GET | Serves the main application HTML page |
| `/api/get_workflow` | POST | Generates a new workflow from a task prompt |
| `/api/extend_workflow` | POST | Extends an existing workflow with additional steps |
| `/api/execute` | POST | Executes a confirmed workflow with provided input and history |

### Detailed Endpoint Specifications

#### 1. Root Endpoint (`/`)

Returns the main HTML page for the web interface.

```mermaid
sequenceDiagram
    participant Client
    participant FlaskApp as "Flask Application"
    
    Client->>FlaskApp: GET /
    FlaskApp->>Client: Return index.html
```

Sources: [LowCodeLLM/src/app.py:20-22]()

#### 2. Get Workflow Endpoint (`/api/get_workflow`)

```mermaid
sequenceDiagram
    participant Client
    participant APIServer as "API Server"
    participant LLMEngine as "lowCodeLLM Engine"
    participant PlanningLLM
    
    Client->>APIServer: POST /api/get_workflow<br>{task_prompt: "..."}
    APIServer->>LLMEngine: get_workflow(task_prompt)
    LLMEngine->>PlanningLLM: Generate workflow based on prompt
    PlanningLLM-->>LLMEngine: Return structured workflow JSON
    LLMEngine-->>APIServer: Return workflow
    APIServer-->>Client: 200 OK + workflow JSON
    
    alt Error occurs
        APIServer-->>Client: 500 + {errmsg: "internal errors"}
    end
```

**Request Format:**
```json
{
  "task_prompt": "Create a text summarization application"
}
```

**Response Format:**
A JSON structure representing the workflow.

Sources: [LowCodeLLM/src/app.py:24-35]()

#### 3. Extend Workflow Endpoint (`/api/extend_workflow`)

```mermaid
sequenceDiagram
    participant Client
    participant APIServer as "API Server"
    participant LLMEngine as "lowCodeLLM Engine"
    participant PlanningLLM
    
    Client->>APIServer: POST /api/extend_workflow<br>{task_prompt, current_workflow, step}
    APIServer->>LLMEngine: extend_workflow(task_prompt, current_workflow, step)
    LLMEngine->>PlanningLLM: Generate sub-workflow
    PlanningLLM-->>LLMEngine: Return sub-workflow JSON
    LLMEngine-->>APIServer: Return sub-workflow
    APIServer-->>Client: 200 OK + sub-workflow JSON
    
    alt Error occurs
        APIServer-->>Client: 500 + {errmsg: "internal errors"}
    end
```

**Request Format:**
```json
{
  "task_prompt": "Create a text summarization application",
  "current_workflow": { /* existing workflow structure */ },
  "step": "specific step to expand"
}
```

**Response Format:**
A JSON structure representing the sub-workflow to be integrated.

Sources: [LowCodeLLM/src/app.py:37-50]()

#### 4. Execute Endpoint (`/api/execute`)

```mermaid
sequenceDiagram
    participant Client
    participant APIServer as "API Server"
    participant LLMEngine as "lowCodeLLM Engine"
    participant ExecutingLLM
    
    Client->>APIServer: POST /api/execute<br>{task_prompt, confirmed_workflow, curr_input, history}
    APIServer->>LLMEngine: execute(task_prompt, confirmed_workflow, history, curr_input)
    LLMEngine->>ExecutingLLM: Execute workflow with inputs
    ExecutingLLM-->>LLMEngine: Return execution results
    LLMEngine-->>APIServer: Return response
    APIServer-->>Client: 200 OK + response JSON
    
    alt Error occurs
        APIServer-->>Client: 500 + {errmsg: "internal errors"}
    end
```

**Request Format:**
```json
{
  "task_prompt": "Create a text summarization application",
  "confirmed_workflow": { /* final workflow structure */ },
  "curr_input": "Text to be processed by the workflow",
  "history": [ /* previous interactions */ ]
}
```

**Response Format:**
A JSON structure with the execution results.

Sources: [LowCodeLLM/src/app.py:52-66]()

## Error Handling

The API server implements consistent error handling across all endpoints:

1. Each endpoint is wrapped in a try-except block
2. Exceptions are logged with detailed information
3. A generic error message is returned to avoid leaking implementation details
4. Standard HTTP 500 status code is used for all errors

```mermaid
flowchart TD
    A["API Endpoint Handler"] --> B{"Try execution"}
    B -->|"Success"| C["Return result with 200 OK"]
    B -->|"Exception"| D["Log detailed error"]
    D --> E["Return generic error with 500 status"]
```

Sources: [LowCodeLLM/src/app.py:27-35](), [LowCodeLLM/src/app.py:41-50](), [LowCodeLLM/src/app.py:55-66]()

## Deployment Configuration

The LowCodeLLM API Server is designed to be deployed using Docker with Gunicorn as the WSGI server and Supervisord for process management.

### Docker Deployment

```mermaid
flowchart TD
    A["Docker Container"] --> B["Ubuntu 22.04 Base Image"]
    B --> C["Python 3.11"]
    C --> D["Pip Dependencies"]
    D --> E["Flask Application"]
    E --> F["Supervisord"]
    F --> G["Gunicorn WSGI Server"]
    G --> H["Flask App Workers"]
```

The Docker configuration:
- Uses Ubuntu 22.04 as the base image
- Installs Python 3.11 and required dependencies
- Copies application code to /app/src
- Uses Supervisord to manage the Gunicorn process

Sources: [LowCodeLLM/Dockerfile:1-16]()

### Server Configuration

The Gunicorn WSGI server is configured with:
- Binding to 0.0.0.0:8888
- Timeout of 300 seconds for long-running operations
- Gevent worker class for improved concurrency
- Debug-level logging with output capture

Sources: [LowCodeLLM/src/supervisord.conf:1-12]()

## Dependencies

The API server relies on the following key dependencies:

| Dependency | Version | Purpose |
|------------|---------|---------|
| Flask | 2.2.5 | Web framework for the API server |
| Flask_Cors | 3.0.10 | Cross-Origin Resource Sharing support |
| openai | 0.27.2 | OpenAI API client for LLM interactions |
| gunicorn | 20.1.0 | WSGI HTTP server |
| gevent | 21.8.0 | Asynchronous networking library |

Sources: [LowCodeLLM/src/requirements.txt:1-6]()

## Integration with Core LowCodeLLM

The API server integrates with the core LowCodeLLM engine through a simple initialization and method calling pattern:

```mermaid
sequenceDiagram
    participant app as "Flask app.py"
    participant lowCodeLLM as "lowCodeLLM Class"
    
    Note over app,lowCodeLLM: Initialization
    app->>lowCodeLLM: Initialize: llm = lowCodeLLM()
    
    Note over app,lowCodeLLM: API Request Handling
    app->>app: Receive HTTP request
    app->>app: Parse request JSON
    app->>lowCodeLLM: Call appropriate method
    lowCodeLLM-->>app: Return result
    app->>app: Format and return HTTP response
```

The core integration points are:
1. Initialization of the lowCodeLLM instance at server startup
2. Calling appropriate methods based on the API endpoint requested
3. Error handling for any exceptions that occur during processing

Sources: [LowCodeLLM/src/app.py:13](), [LowCodeLLM/src/app.py:30](), [LowCodeLLM/src/app.py:45](), [LowCodeLLM/src/app.py:61]()

---

