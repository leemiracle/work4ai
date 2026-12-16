<!-- source: DeepWiki mcp.deepwiki.com · repo Nasiko-Labs/nasiko · page 6 CLI Tool · fetched 2026-11-13 -->

# CLI Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/auth/auth_manager.py](cli/auth/auth_manager.py)
- [cli/commands/registry.py](cli/commands/registry.py)
- [cli/commands/upload_agent.py](cli/commands/upload_agent.py)
- [cli/core/api_client.py](cli/core/api_client.py)

</details>



The Nasiko CLI is a unified command-line interface built with `Typer` that serves as the primary entry point for developers to interact with the Nasiko platform. It abstracts complex operations such as secure authentication, multi-cluster Kubernetes management, local stack orchestration via Docker Compose, and agent lifecycle management (upload, discovery, and observation).

### CLI Architecture Overview

The CLI is structured into several command groups, leveraging a shared `APIClient` [cli/core/api_client.py:22-25]() and `AuthManager` [cli/auth/auth_manager.py:44-45]() to ensure all interactions with the Nasiko Backend are secure and consistent.

| Component | Role | Key Code Entity |
| :--- | :--- | :--- |
| **Auth Manager** | Handles JWT storage in OS keyring or encrypted files. | `AuthManager` |
| **API Client** | Wraps `requests` with auto-token renewal and retry logic. | `APIClient` |
| **Registry Commands** | Interfaces with the Agent Registry for discovery. | `list_agents_command` |
| **Upload Commands** | Handles packaging and transmitting agent source code. | `upload_zip_command` |
| **Setup Commands** | Manages Infrastructure-as-Code (Terraform/Helm/Compose). | `nasiko setup` group |

#### Bridging CLI Commands to Backend Services
The following diagram illustrates how CLI commands map to specific backend logic and infrastructure components.

"CLI Command to Backend Mapping"
```mermaid
graph TD
    subgraph "CLI Space"
        A["nasiko login"] --> B["AuthManager"]
        C["nasiko upload"] --> D["APIClient.upload_file"]
        E["nasiko registry list"] --> F["APIClient.get"]
    end

    subgraph "Backend Space"
        B -- "POST /auth/users/login" --> G["nasiko-backend: AuthHandler"]
        D -- "POST /api/v1/agents/upload" --> H["nasiko-backend: AgentUploadHandler"]
        F -- "GET /api/v1/registry/agents" --> I["nasiko-backend: RegistryHandler"]
    end

    subgraph "Infrastructure"
        H -- "Push to" --> J["Redis Stream: deploy_agent"]
        J -- "Consume" --> K["Agent Orchestrator"]
    end
```
Sources: [cli/auth/auth_manager.py:199-203](), [cli/core/api_client.py:120-130](), [cli/commands/upload_agent.py:50-54](), [cli/commands/registry.py:27-31]()

---

## Authentication and Agent Management

The CLI provides a secure authentication flow that persists credentials using the system's native keyring (via `keyring` library) with an encrypted file fallback [cli/auth/auth_manager.py:11-20](). Once authenticated, users can perform agent-related operations directly from their terminal.

*   **Secure Login:** Uses `AuthManager.login` to exchange access keys for JWTs [cli/auth/auth_manager.py:199-211]().
*   **Agent Deployment:** Supports uploading agents from a `.zip` file [cli/commands/upload_agent.py:18-22]() or a local directory [cli/commands/upload_agent.py:92-96](). Directory uploads are automatically zipped into a temporary file before transmission [cli/commands/upload_agent.py:123-130]().
*   **Discovery:** The `registry` command group allows users to list all available agents [cli/commands/registry.py:23-25]() or view detailed `AgentCard` metadata for a specific agent [cli/commands/registry.py:66-72]().

For detailed information on token renewal, encryption logic, and specific upload flags, see **[Authentication and Agent Commands](#6.1)**.

Sources: [cli/auth/auth_manager.py:44-50](), [cli/commands/upload_agent.py:18-187](), [cli/commands/registry.py:23-113]()

---

## Infrastructure and Stack Control

The `nasiko setup` command group is responsible for the "Day 0" and "Day 1" operations of the platform. It manages both local development environments and production-grade Kubernetes clusters.

### Local Stack Management
The CLI interacts with Docker Compose to spin up the core Nasiko services (Gateway, Backend, Redis, MongoDB). It handles environment variable injection and network configuration to ensure agents can communicate with the platform.

### Cluster Management
For remote deployments, the CLI orchestrates:
*   **Terraform Execution:** Bootstrapping VPCs and Kubernetes clusters on AWS or DigitalOcean.
*   **Registry Setup:** Deploying and configuring a Harbor instance for private agent images.
*   **Helm Deployments:** Installing the Nasiko core applications into the cluster.

For details on bootstrapping clusters and managing the local Docker lifecycle, see **[Infrastructure Setup Commands](#6.2)**.

"CLI Infrastructure Flow"
```mermaid
graph LR
    subgraph "CLI Tooling"
        direction TB
        L["nasiko setup local"]
        R["nasiko setup cluster"]
    end

    subgraph "Local Environment"
        L -- "Exec" --> DC["Docker Compose"]
        DC -- "Start" --> CS["Core Services"]
    end

    subgraph "Cloud Environment"
        R -- "Invoke" --> TF["Terraform"]
        TF -- "Provision" --> K8S["K8S Cluster"]
        R -- "Deploy" --> H["Helm Charts"]
    end
```
Sources: [cli/setup/config.py:19-19](), [cli/core/settings.py:40-40]()

---

## Technical Reference

### Core CLI Entities

| Class/Function | File Path | Description |
| :--- | :--- | :--- |
| `AuthManager` | [cli/auth/auth_manager.py:44]() | Manages JWT tokens, encryption, and keyring interactions. |
| `APIClient` | [cli/core/api_client.py:22]() | Handles HTTP requests to the backend with auth headers. |
| `upload_zip_command` | [cli/commands/upload_agent.py:18]() | Main entry point for ZIP-based agent deployment. |
| `list_agents_command` | [cli/commands/registry.py:23]() | Fetches and formats the global agent registry list. |
| `get_cluster_api_url` | [cli/setup/config.py:41]() | Resolves the backend URL based on the active cluster context. |

Sources: [cli/auth/auth_manager.py:44-45](), [cli/core/api_client.py:22-25](), [cli/commands/upload_agent.py:18-18](), [cli/commands/registry.py:23-23](), [cli/setup/config.py:41-41]()

---

