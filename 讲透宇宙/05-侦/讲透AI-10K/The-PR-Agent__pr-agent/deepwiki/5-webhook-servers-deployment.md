<!-- source: DeepWiki mcp.deepwiki.com · repo The-PR-Agent/pr-agent · page 5 Webhook Servers & Deployment · fetched 2026-11-19 -->

# Webhook Servers & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile.github_action](Dockerfile.github_action)
- [action.yaml](action.yaml)
- [docker/Dockerfile](docker/Dockerfile)
- [docs/docs/usage-guide/additional_configurations.md](docs/docs/usage-guide/additional_configurations.md)
- [github_action/entrypoint.sh](github_action/entrypoint.sh)
- [pr_agent/secret_providers/__init__.py](pr_agent/secret_providers/__init__.py)
- [pr_agent/servers/bitbucket_app.py](pr_agent/servers/bitbucket_app.py)
- [pr_agent/servers/github_app.py](pr_agent/servers/github_app.py)
- [pr_agent/servers/gitlab_webhook.py](pr_agent/servers/gitlab_webhook.py)
- [pr_agent/servers/gunicorn_config.py](pr_agent/servers/gunicorn_config.py)

</details>



This page provides a high-level overview of how PR-Agent operates as a persistent service. PR-Agent can be deployed in several server-side modes, primarily as a **FastAPI-based webhook server** that listens for events from Git providers (GitHub, GitLab, Bitbucket, etc.), or as a **polling daemon** for environments where webhooks are not feasible.

## Deployment Architecture

PR-Agent is designed to be cloud-native and containerized. The core logic is decoupled from the entrypoint, allowing the same codebase to run as a long-lived server, a serverless function, or a CI/CD action.

### Server-to-Code Mapping
The following diagram illustrates how external webhook events are routed through specific server implementations to the core `PRAgent` logic.

**Webhook Routing & Logic Flow**
```mermaid
graph TD
    subgraph "External_Events"
        GH["GitHub Webhook"]
        GL["GitLab Webhook"]
        BB["Bitbucket Webhook"]
    end

    subgraph "Server_Layer_FastAPI"
        GHS["github_app.py"]
        GLS["gitlab_webhook.py"]
        BBS["bitbucket_app.py"]
    end

    subgraph "Core_Logic"
        Agent["PRAgent.handle_request()"]
        Config["get_settings()"]
    end

    GH -->|"/api/v1/github_webhooks"| GHS
    GL -->|"POST /"| GLS
    BB -->|"POST /"| BBS

    GHS -->|"async_tasks.add_task"| Agent
    GLS -->|"BackgroundTasks"| Agent
    BBS -->|"BackgroundTasks"| Agent
    
    Agent -.->|"reads"| Config
```
**Sources:**
- [pr_agent/servers/github_app.py:38-54]() — GitHub webhook route definition and background task dispatch.
- [pr_agent/servers/gitlab_webhook.py:30-38]() — GitLab request handling and `PRAgent` invocation.
- [pr_agent/servers/bitbucket_app.py:139-166]() — Bitbucket command processing and settings application.
- [pr_agent/agent/pr_agent.py:1-20]() — Core request dispatcher.

## Supported Deployment Modes

PR-Agent supports multiple infrastructure targets via specialized entrypoints and Docker stages defined in the project's [docker/Dockerfile:1-50]().

### 1. Webhook Servers (FastAPI)
The most common deployment is a self-hosted FastAPI server. These servers handle:
- **Authentication:** Verifying signatures using `verify_signature` (HMAC for GitHub [pr_agent/servers/github_app.py:69-74]()) or JWT for Bitbucket Cloud [pr_agent/servers/bitbucket_app.py:33-56]().
- **Event Routing:** Distinguishing between PR creation, comments, and code pushes.
- **Concurrency:** Managing push-trigger logic via `DefaultDictWithTimeout` to avoid redundant processing [pr_agent/servers/github_app.py:77-78]().

For details on platform-specific server logic, see **[GitHub, GitLab & Bitbucket Webhook Servers](#5.1)** and **[Azure DevOps, Bitbucket Server & Gerrit Servers](#5.2)**.

### 2. GitHub Action
PR-Agent can run as a standard GitHub Action. It is defined in [action.yaml:1-9]() and uses a dedicated Dockerfile [Dockerfile.github_action:1-15]().
- **Entrypoint:** The action executes [github_action/entrypoint.sh:1-3](), which runs the `github_action_runner.py`.

### 3. Serverless (AWS Lambda)
While not explicitly detailed in the top-level Dockerfile, the architecture supports serverless execution by wrapping the FastAPI `app` or using the CLI entrypoint [docker/Dockerfile:47-49]() within a Lambda-compatible container.

### 4. Polling Daemon
For users who cannot expose a public endpoint for webhooks, PR-Agent provides a polling mode for GitHub. It periodically checks for new events using the GitHub API.
- **Source:** [docker/Dockerfile:24-26]() defines the `github_polling` stage running `pr_agent/servers/github_polling.py`.

## Containerization & Execution

PR-Agent uses a multi-stage [docker/Dockerfile:1-50]() to produce optimized images for different environments. Production deployments typically use **Gunicorn** with **Uvicorn workers** to handle concurrent asynchronous requests.

**Process Execution Hierarchy**
```mermaid
graph TD
    subgraph "Container_Runtime"
        Guni["gunicorn_config.py"]
        Worker["uvicorn.workers.UvicornWorker"]
        App["github_app.py:app"]
    end

    Guni -->|"configures"| Worker
    Worker -->|"serves"| App
    App -->|"calls"| AgentClass["PRAgent()"]
```

| Component | File Path | Role |
| :--- | :--- | :--- |
| **Gunicorn Config** | [pr_agent/servers/gunicorn_config.py:1-192]() | Defines worker counts, timeouts (240s), and binding [pr_agent/servers/gunicorn_config.py:74-81](). |
| **FastAPI App** | [pr_agent/servers/github_app.py:35-39]() | Defines the `app` and `router` for GitHub App deployments. |
| **CLI Entrypoint** | [docker/Dockerfile:47-49]() | Used for local execution and GitHub Actions via `pr_agent/cli.py`. |

**Sources:**
- [docker/Dockerfile:12-14]() — GitHub App image stage using Gunicorn.
- [pr_agent/servers/gunicorn_config.py:74-81]() — Worker and timeout configuration.

## Infrastructure Integration

### Secret Management
Servers can integrate with cloud secret managers to retrieve sensitive tokens at runtime. The `get_secret_provider` function [pr_agent/secret_providers/__init__.py:4-24]() supports:
- **Google Cloud Storage**
- **AWS Secrets Manager**

### Identity Verification
Webhook servers use identity providers to verify if a user is eligible to trigger PR-Agent commands [pr_agent/servers/github_app.py:117-122](). This ensures that only authorized contributors can consume AI tokens based on `Eligibility` status [pr_agent/identity_providers/identity_provider.py:1-25]().

---

## Child Pages

- **[GitHub, GitLab & Bitbucket Webhook Servers](#5.1)**: Deep dive into the FastAPI implementations for major SaaS Git platforms.
- **[Azure DevOps, Bitbucket Server & Gerrit Servers](#5.2)**: Details on self-hosted Git providers and the polling daemon.
- **[Docker, Lambda & GitHub Action Deployment](#5.3)**: Technical guide for CI/CD workflows, Docker targets, and serverless configuration.

---

