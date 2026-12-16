<!-- source: DeepWiki mcp.deepwiki.com · repo cvat-ai/cvat · page 7 SDK and CLI · fetched 2026-11-19 -->

# SDK and CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cvat-sdk/.gitignore](cvat-sdk/.gitignore)
- [cvat-sdk/.openapi-generator-ignore](cvat-sdk/.openapi-generator-ignore)
- [cvat-sdk/README.md](cvat-sdk/README.md)
- [cvat-sdk/cvat_sdk/core/client.py](cvat-sdk/cvat_sdk/core/client.py)
- [cvat-sdk/gen/generator-config.yml](cvat-sdk/gen/generator-config.yml)
- [cvat-sdk/pyproject.toml](cvat-sdk/pyproject.toml)
- [site/content/en/docs/api_sdk/sdk/_index.md](site/content/en/docs/api_sdk/sdk/_index.md)
- [site/content/en/docs/api_sdk/sdk/highlevel-api.md](site/content/en/docs/api_sdk/sdk/highlevel-api.md)
- [tests/python/cli/test_cli_misc.py](tests/python/cli/test_cli_misc.py)
- [tests/python/cli/util.py](tests/python/cli/util.py)
- [tests/python/sdk/self-signed.crt](tests/python/sdk/self-signed.crt)
- [tests/python/sdk/self-signed.key](tests/python/sdk/self-signed.key)
- [tests/python/sdk/test_client.py](tests/python/sdk/test_client.py)

</details>



The CVAT Python SDK (`cvat-sdk`) and Command-Line Interface (`cvat-cli`) provide programmatic and terminal-based access to the CVAT server. These tools allow developers and data scientists to automate annotation workflows, manage projects and tasks, and integrate CVAT into machine learning pipelines.

## Overview

The programmatic interface is divided into two primary components:
1.  **Python SDK**: A library providing multi-layered access to CVAT, from low-level REST wrappers to high-level object proxies [site/content/en/docs/api_sdk/sdk/_index.md:14-24]().
2.  **CLI**: A command-line utility built on top of the SDK for performing common operations like task creation, listing, and auto-annotation from a shell [tests/python/cli/test_cli_misc.py:28-36]().

### Component Architecture

The following diagram illustrates the relationship between the SDK layers and the CVAT Server.

**SDK and CLI Relationship**
```mermaid
graph TD
    subgraph "Client Environment"
        CLI["cvat-cli"] --> Core
        
        subgraph "cvat-sdk"
            PT["cvat_sdk.pytorch (Adapter)"] --> Core
            AA["cvat_sdk.auto_annotation"] --> Core
            Core["cvat_sdk.core (High-level)"] --> API["cvat_sdk.api_client (Low-level)"]
        end
    end

    subgraph "CVAT Server"
        API --> Django["Django REST API"]
    end

    classDef entity fill:#fff,stroke:#333,stroke-width:2px;
    class CLI,PT,AA,Core,API,Django entity;
```
**Sources:** [cvat-sdk/README.md:6-13](), [site/content/en/docs/api_sdk/sdk/_index.md:14-24]()

---

## Python SDK

The `cvat-sdk` library is the foundation for all Python-based interactions with CVAT. It supports authentication via credentials or access tokens and provides a `Client` class to manage sessions [cvat-sdk/cvat_sdk/core/client.py:67-97]().

### SDK Layers
*   **Low-level API (`cvat_sdk.api_client`)**: Contains auto-generated code from the OpenAPI spec. It provides direct wrappers for every REST endpoint [cvat-sdk/gen/generator-config.yml:4-6]().
*   **High-level API (`cvat_sdk.core`)**: Provides "Repository" proxies (e.g., `TasksRepo`, `ProjectsRepo`) that return local objects representing server entities. These objects simplify operations like `task.update()` or `task.fetch()` [cvat-sdk/cvat_sdk/core/client.py:30-36](), [site/content/en/docs/api_sdk/sdk/highlevel-api.md:54-75]().
*   **Specialized Adapters**: Includes a `pytorch` adapter for loading CVAT datasets directly into PyTorch `Dataset` objects and an `auto_annotation` interface for running local inference models against CVAT data [site/content/en/docs/api_sdk/sdk/_index.md:31-38]().

For details, see [Python SDK](#7.1).

**Sources:** [cvat-sdk/cvat_sdk/core/client.py:93-130](), [cvat-sdk/README.md:6-13](), [site/content/en/docs/api_sdk/sdk/_index.md:14-24](), [site/content/en/docs/api_sdk/sdk/highlevel-api.md:10-16]()

---

## CLI Reference

The `cvat-cli` tool provides a convenient way to interact with CVAT without writing Python code. It is distributed as part of the `cvat-sdk` package.

### Key Functionalities
*   **Authentication**: Supports `--auth` flags, environment variables like `CVAT_ACCESS_TOKEN`, and interactive password prompts via `getpass` [tests/python/cli/test_cli_misc.py:48-150]().
*   **Resource Management**: Commands to `create`, `ls`, and `delete` tasks and projects. It supports organization context via the `--organization` argument [tests/python/cli/test_cli_misc.py:61-101](), [tests/python/cli/util.py:66-85]().
*   **Server Compatibility**: The CLI performs version checks and warns users if the server version is incompatible with the SDK version [tests/python/cli/test_cli_misc.py:29-38]().
*   **Advanced Tools**: Includes an `auto-annotation` agent for running local models on server tasks using an event-stream based architecture [tests/python/cli/test_cli_misc.py:13-18](), [tests/python/cli/test_cli_misc.py:168-193]().

For details, see [CLI Reference](#7.2).

**Sources:** [tests/python/cli/test_cli_misc.py:28-162](), [tests/python/cli/util.py:66-94]()

---

## Entity Mapping

The following diagram bridges the high-level system concepts to the specific Python classes and repositories used in the SDK.

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "System Concepts"
        T[Task]
        P[Project]
        J[Job]
        U[User]
    end

    subgraph "SDK Core Entities (cvat_sdk.core)"
        TR["TasksRepo / Task"]
        PR["ProjectsRepo / Project"]
        JR["JobsRepo / Job"]
        UR["UsersRepo / User"]
    end

    subgraph "SDK API Models (cvat_sdk.api_client.models)"
        TM["TaskRead / TaskWriteRequest"]
        PM["ProjectRead / ProjectWriteRequest"]
    end

    T -.-> TR
    P -.-> PR
    J -.-> JR
    U -.-> UR

    TR --> TM
    PR --> PM
```
**Sources:** [cvat-sdk/cvat_sdk/core/client.py:30-36](), [site/content/en/docs/api_sdk/sdk/highlevel-api.md:23-24](), [tests/python/cli/test_cli_misc.py:63-82]()

### Installation Summary
The SDK and CLI are installed via `pip`. Optional dependencies are required for advanced features like mask processing or PyTorch integration [cvat-sdk/pyproject.toml:32-34]().

| Extra | Description | Dependencies |
| :--- | :--- | :--- |
| `masks` | Support for mask-based annotations | `numpy` |
| `pytorch` | PyTorch Dataset adapters and auto-annotation | `torch`, `torchvision`, `scikit-image` |

**Sources:** [cvat-sdk/pyproject.toml:32-34](), [cvat-sdk/README.md:19-36](), [site/content/en/docs/api_sdk/sdk/_index.md:40-59]()

---

