<!-- source: DeepWiki mcp.deepwiki.com · repo xlang-ai/CUA-Gym · page 6 Dataset and Deployment · fetched 2026-12-07 -->

# Dataset and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



CUA-Gym provides a large-scale, verifiable dataset for training computer-use agents (CUAs). This section covers the structure of the **CUA-Gym Dataset** hosted on Hugging Face, the mechanics of the **task bundle format**, and the deployment of the **CUA-Gym-Hub** mock web environments which serve as the substrate for these tasks.

The relationship between the dataset, the materialization script, and the hub environments is illustrated below:

### CUA-Gym Deployment Architecture
```mermaid
graph TD
    subgraph "Hugging Face / Local Storage"
        [Dataset_Archive] --> [Task_Bundle_N]
        [Task_Bundle_N] --> [task.json]
        [Task_Bundle_N] --> [reward.py]
        [Task_Bundle_N] --> [initial_setup.py]
    end

    subgraph "Deployment Workflow"
        [Task_Bundle_N] -- "URL Placeholders" --> [materialize_dataset_urls.py]
        [url_variables.json] -- "Mapping" --> [materialize_dataset_urls.py]
        [materialize_dataset_urls.py] -- "Injected URLs" --> [Executable_Task]
    end

    subgraph "Execution Environment (CUA-Gym-Hub)"
        [Executable_Task] -- "State Injection" --> [Mock_Web_App]
        [Mock_Web_App] -- "HTTP /state" --> [reward.py]
        [Agent_Action] -- "HTTP /post" --> [Mock_Web_App]
    end

    [Mock_Web_App] --- [Notion_Mock]
    [Mock_Web_App] --- [Gmail_Mock]
    [Mock_Web_App] --- [CRM_Mock]
```
**Sources:** [README.md:108-114](), [README.md:126-126]()

---

## CUA-Gym Dataset Format

The CUA-Gym dataset contains **32,112** verified RLVR training tuples [README.md:47-47](). Each tuple consists of a task instruction, an executable environment setup, and a programmatic reward function.

The dataset is structured to support both quick inspection and full execution:
- **`tasks.parquet`**: Contains metadata, task instructions, and taxonomy labels for easy filtering.
- **`cua_gym_tasks_v1.tar.zst`**: The primary archive containing the full task bundles.
- **`url_variables.json`**: A configuration file used to map environment placeholders to actual deployment URLs.

Each individual task bundle is a self-contained directory. For example, a task targeting a spreadsheet application includes the logic to populate the file (`initial_setup.py`) and the logic to verify the agent's edits (`reward.py`).

For details on the archive structure and how to load the data in Python, see [CUA-Gym Dataset Format](#6.1).

**Sources:** [README.md:108-110](), [README.md:37-42]()

---

## Materializing Dataset URLs

To ensure the dataset remains portable and independent of specific hosting infrastructure, all web-based tasks use URL placeholders (e.g., `__CUA_GYM_NOTION_URL__`). Before an agent can attempt a task, these placeholders must be replaced with the actual URLs of the deployed mock applications.

The `materialize_dataset_urls.py` script automates this process by:
1. Reading the `url_variables.json` mapping.
2. Checking environment variables for overrides.
3. Performing string replacement across all task files (`task.json`, `reward.py`, etc.).

This allows users to deploy the **CUA-Gym-Hub** on their own infrastructure (local, Kubernetes, or cloud) and point the dataset to those instances seamlessly.

For details on the materialization workflow and placeholder syntax, see [Materializing Dataset URLs (materialize_dataset_urls.py)](#6.2).

**Sources:** [README.md:126-126]()

---

## CUA-Gym-Hub Mock Web Environments

**CUA-Gym-Hub** is the environment layer of the project. It consists of 94 synthesized mock web applications [README.md:45-45](). Unlike real-world websites, these mocks are designed specifically for RL training.

### Key Technical Features:
- **State Injection**: Tasks ship their own JSON state. The `/go` endpoint allows a task to inject its specific "world" into a generic mock app [README.md:146-148]().
- **Session Isolation**: Every URL includes a session ID (`sid`). This allows parallel RL workers to interact with the same application instance without interference [README.md:126-126]().
- **Unified HTTP API**: All mocks implement a standard interface for state management:
  - `GET /state`: Retrieve the current internal state of the app.
  - `POST /post`: Mutate the state programmatically.
  - `POST /upload`: Inject files into the mock environment.

### Code Entity Space: Mock Web API
```mermaid
sequenceDiagram
    participant A as reward.py / Agent
    participant H as CUA-Gym-Hub (e.g. notion_mock)
    participant S as Internal State Store

    Note over A, S: State Injection
    A->>H: GET /go?sid=task_123&initial_state={...}
    H->>S: Initialize sid:task_123
    H-->>A: 200 OK (Ready)

    Note over A, S: Verification
    A->>H: GET /state?sid=task_123
    H->>S: Fetch state for sid:task_123
    H-->>A: JSON State Object
```
**Sources:** [README.md:114-114](), [README.md:145-150]()

For details on the available mock applications and how to deploy them using `npm`, see [CUA-Gym-Hub Mock Web Environments](#6.3).

**Sources:** [README.md:137-140](), [README.md:150-150]()

---

