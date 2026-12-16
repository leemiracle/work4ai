<!-- source: DeepWiki mcp.deepwiki.com · repo ShishirPatil/gorilla · page 5 GoEx — Gorilla Execution Engine · fetched 2026-11-19 -->

# GoEx — Gorilla Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [goex/.env.example](goex/.env.example)
- [goex/CONTRIBUTE.md](goex/CONTRIBUTE.md)
- [goex/README.md](goex/README.md)
- [goex/__init__.py](goex/__init__.py)
- [goex/authorizations/__init__.py](goex/authorizations/__init__.py)
- [goex/authorizations/scripts/__init__.py](goex/authorizations/scripts/__init__.py)
- [goex/authorizations/scripts/authorization_utils.py](goex/authorizations/scripts/authorization_utils.py)
- [goex/authorizations/scripts/consts.py](goex/authorizations/scripts/consts.py)
- [goex/authorizations/scripts/discord_authorization.py](goex/authorizations/scripts/discord_authorization.py)
- [goex/authorizations/scripts/dropbox_authorization.py](goex/authorizations/scripts/dropbox_authorization.py)
- [goex/authorizations/scripts/github_authorization.py](goex/authorizations/scripts/github_authorization.py)
- [goex/cli.py](goex/cli.py)
- [goex/docker/docker/dockerfile](goex/docker/docker/dockerfile)
- [goex/docker/mysql_docker/dockerfile](goex/docker/mysql_docker/dockerfile)
- [goex/docker/sqllite_docker/dockerfile](goex/docker/sqllite_docker/dockerfile)
- [goex/exec_engine/container_utils/__init__.py](goex/exec_engine/container_utils/__init__.py)
- [goex/exec_engine/docker_sandbox.py](goex/exec_engine/docker_sandbox.py)
- [goex/requirements.txt](goex/requirements.txt)

</details>



GoEx is a sandboxed execution engine designed to safely execute LLM-generated code for interacting with APIs, databases, and filesystems [goex/README.md:1-5](). It bridges the gap between natural language prompts and verifiable actions by providing a secure environment that manages credentials and supports "undo" operations through reverse calls [goex/README.md:5-6]().

## Overview of Execution Capabilities

GoEx processes natural language through the `ExecutionEngine` to generate and run code in three primary domains [goex/cli.py:40-43, 145]():

| Action Type | Description | Key Components |
| :--- | :--- | :--- |
| **RESTful API** | Interaction with services like Gmail, Slack, and GitHub using OAuth2 or API keys. | `PythonAPIExecutor` [goex/cli.py:43](), `authorize_service` [goex/cli.py:132]() |
| **Database** | Execution of SQL commands against SQLite or MySQL backends. | `SQLiteManager`, `MySQLManager` [goex/cli.py:13]() |
| **Filesystem** | Local file operations, code writing, and directory management with Git-based versioning. | `initialize_fs` [goex/cli.py:147](), `Filesystem_Type` [goex/cli.py:12]() |

### From Natural Language to Sandboxed Code
The following diagram illustrates how GoEx transforms a user prompt into a secure execution within the `DockerSandbox`.

**Prompt to Execution Flow**
```mermaid
graph TD
    User["User Prompt"] -- "cli.py" --> EE["ExecutionEngine"]
    EE -- "prompt_execute()" --> Pipeline["exec_engine/pipeline.py"]
    Pipeline -- "gen_api_pair()" --> LLM["LLM (GPT-4)"]
    LLM -- "Generated Code" --> DS["DockerSandbox"]
    DS -- "create_python_sandbox()" --> Container["Docker Container (ubuntu:latest)"]
    Container -- "python_executor.py" --> Result["Execution Output"]

    subgraph "Code Entity Space"
        EE
        Pipeline
        DS
        Container
    end
```
Sources: [goex/cli.py:40-60](), [goex/exec_engine/docker_sandbox.py:31-54](), [goex/docker/docker/dockerfile:1-20]()

## CLI Usage and Configuration

The `goex` CLI tool provides the primary interface for users to set configurations and execute prompts [goex/README.md:32-35]().

*   **Execution**: `goex execute -prompt "<task>" -type <rest|db|fs>` [goex/README.md:93, 148, 209]().
*   **Authorization**: `goex -authorize <service>` triggers OAuth2 flows for supported platforms [goex/README.md:85]().
*   **Configuration**: Settings are stored in `user_config.json` and managed via `goex -set_config <key> <value>` [goex/cli.py:20, 101-121]().

For detailed internal workflows, see **[GoEx Architecture and Execution Engine](#5.1)**.

## Safety and Sandboxing

GoEx prioritizes security by ensuring that model-generated code never runs directly on the host machine.

1.  **Docker Isolation**: All code is executed within an Ubuntu-based Docker container [goex/exec_engine/docker_sandbox.py:51, 79]().
2.  **Dependency Management**: The engine dynamically extracts required libraries from generated code and installs them in the container using `extract_dependencies` [goex/exec_engine/docker_sandbox.py:108-110]().
3.  **Undo Mechanism**: For REST and Filesystem operations, GoEx attempts to generate a "backward call" to revert changes [goex/cli.py:56, 65-72](). For filesystems, it can use Git-based resets [goex/cli.py:170]().

**Sandboxing and Dependency Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        P["'Send a Slack message'"]
    end

    subgraph "Code Entity Space"
        Code["Generated Python Code"]
        Parser["code_parser.py:extract_dependencies"]
        Reqs["requirements.txt"]
        Image["docker_sandbox.py:create_image_from_code"]
        
        Code --> Parser
        Parser --> Reqs
        Reqs --> Image
        Image --> Container["Docker Instance"]
    end

    P --> Code
```
Sources: [goex/exec_engine/docker_sandbox.py:102-115](), [goex/exec_engine/container_utils/code_parser.py:8](), [goex/docker/docker/dockerfile:16-17]()

## Credentials and Authorization

GoEx manages sensitive tokens to ensure they are available during execution but hidden from the LLM [goex/README.md:232]().

*   **OAuth 2.0**: Uses `mkcert` for secure local redirects [goex/README.md:38-60](). Supported services include Gmail, Slack, Spotify, GitHub, and Dropbox [goex/README.md:85]().
*   **Raw API Keys**: Allows manual insertion of credentials for services not using OAuth2 [goex/cli.py:34]().
*   **Storage**: Credentials are kept in a local `credentials` folder and mounted into the Docker sandbox at runtime [goex/exec_engine/docker_sandbox.py:57-71]().

For details on managing service tokens, see **[GoEx Authorization and Credentials](#5.2)**.

Sources: [goex/README.md:1-235](), [goex/cli.py:1-172](), [goex/exec_engine/docker_sandbox.py:1-144](), [goex/docker/docker/dockerfile:1-20]().

---

