<!-- source: DeepWiki mcp.deepwiki.com · repo google/adk-python · page 11 Deployment · fetched 2026-11-13 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/adk-debug/references/cli-run.md](.agents/skills/adk-debug/references/cli-run.md)

</details>



This page serves as a high-level overview of deploying ADK agents to production environments. ADK provides a unified command-line interface (`cli_tools_click.py` [src/google/adk/cli/cli_tools_click.py:1-217]()) and extensible deployer architecture (`DeployerFactory` [src/google/adk/cli/cli_deploy.py:43-43]()) to package and deploy agents across serverless, managed, and containerized infrastructure targets.

For information about local development and testing, see [Getting Started](#2). For web server configuration details, see [FastAPI Server](#9.3).

---

## Deployment Architecture and Flow

ADK coordinates production deployments through the `adk deploy` command group implemented via Click [src/google/adk/cli/cli_tools_click.py:1-217](). Deployments are managed using a factory pattern (`DeployerFactory` [src/google/adk/cli/cli_deploy.py:43-43]()) that handles source staging, dependency resolution, and generation of target-specific infrastructure artifacts.

Title: ADK Deployment Routing and Execution

```mermaid
graph TB
    CLI["cli_tools_click.py<br/>"cli_deploy_group""] --> Factory["DeployerFactory<br/>"cli_deploy.py""]

    subgraph "Deployment Targets"
        CloudRun[""cloud_run"<br/>cli_deploy_cloud_run"]
        AgentEngine[""agent_engine"<br/>cli_deploy_agent_engine"]
        GKE[""gke"<br/>cli_deploy_gke"]
        Docker[""docker"<br/>cli_deploy_docker"]
    end

    subgraph "Implementation Functions"
        CR_Func[""to_cloud_run"<br/>cli_deploy.py"]
        AE_Func[""to_agent_engine"<br/>cli_deploy.py"]
        GKE_Func[""to_gke"<br/>cli_deploy.py"]
    end

    Factory --> CloudRun
    Factory --> AgentEngine
    Factory --> GKE
    Factory --> Docker

    CloudRun --> CR_Func
    AgentEngine --> AE_Func
    GKE --> GKE_Func
```
Sources: [src/google/adk/cli/cli_tools_click.py:1-217](), [src/google/adk/cli/cli_deploy.py:43-43]()

---

## 11.1 Deployment Overview

The deployment subsystem abstracts the details of preparing an agent codebase for production. It validates agent project structures, stages required source files and environment variables, generates container templates, and invokes platform-specific deployment commands. The `_validate_worker_pool` function [src/google/adk/cli/cli_deploy.py:109-131]() ensures Cloud Build worker pool resource names are correctly formatted, while `_apply_worker_pool_to_agent_config` [src/google/adk/cli/cli_deploy.py:134-179]() handles worker pool configuration nesting. The `_validate_app_name` function [src/google/adk/cli/deployers/_dockerfile_template.py:41-61]() validates the application name for Dockerfile integration.

For complete details on deployment targets, base deployer abstractions, Dockerfile template generation, and source staging, see [Deployment Overview](#11.1).

Title: Agent Source Staging and Packaging Pipeline

```mermaid
graph LR
    Source[""AgentSourceDirectory""] --> ValidateApp[""_validate_app_name"<br/>_dockerfile_template.py"]
    ValidateApp --> ValidateWorkerPool[""_validate_worker_pool"<br/>cli_deploy.py"]
    ValidateWorkerPool --> Staged[""StagedTempFolder""]
    Staged --> Dockergen[""_render_dockerfile"<br/>_dockerfile_template.py"]
    Dockergen --> Build[""ContainerImageBuild""]
```
Sources: [src/google/adk/cli/cli_deploy.py:109-179](), [src/google/adk/cli/deployers/_dockerfile_template.py:41-61](), [src/google/adk/cli/deployers/_dockerfile_template.py:201-205]()

---

## 11.2 Cloud Run Deployment

The `adk deploy cloud_run` command packages an ADK agent into a serverless containerized service on Google Cloud Run. It utilizes a secure Dockerfile template with a non-root user and executes `gcloud run deploy` with appropriate service configuration and environment variables. The `_GCLOUD_CMD` constant [src/google/adk/cli/cli_deploy.py:56-56]() defines the target command executable. The Dockerfile template (`_DOCKERFILE_TEMPLATE` [src/google/adk/cli/deployers/_dockerfile_template.py:127-176]()) includes provisions for agent gateway root certificates and sets up environment variables for CA bundles [src/google/adk/cli/deployers/_dockerfile_template.py:141-143]().

For details on private Cloud Build worker pools, `gcloud` integration options, and service configuration, see [Cloud Run Deployment](#11.2).

Title: Cloud Run Deployment Invocation Sequence

```mermaid
sequenceDiagram
    participant User
    participant CLI as cli_deploy_group
    participant Deploy as to_cloud_run
    participant DockerfileTemplate as _render_dockerfile
    participant GCloud as _GCLOUD_CMD

    User->>CLI: adk deploy cloud_run
    CLI->>Deploy: to_cloud_run()
    Deploy->>Deploy: StageFiles
    Deploy->>DockerfileTemplate: _render_dockerfile(app_name, ...)
    DockerfileTemplate-->>Deploy: DockerfileContent
    Deploy->>GCloud: run deploy --source temp_folder
    GCloud-->>User: DeploymentComplete
```
Sources: [src/google/adk/cli/cli_deploy.py:56-56](), [src/google/adk/cli/deployers/_dockerfile_template.py:127-176](), [src/google/adk/cli/deployers/_dockerfile_template.py:141-143]()

---

## 11.3 Vertex AI Agent Engine Deployment

The `adk deploy agent_engine` command deploys agents to Vertex AI Agent Engine by registering them as managed Reasoning Engine instances. It automatically injects required platform dependencies, such as `_AGENT_ENGINE_REQUIREMENT` [src/google/adk/cli/cli_deploy.py:62-64](), ensuring correct resolution to the v2 SDK surface. The `_AGENT_PLATFORM_DISTRIBUTIONS` [src/google/adk/cli/cli_deploy.py:71-74]() constant helps identify relevant packages.

For information on dependency baking, reasoning engine integration, and Gemini Enterprise registration hints, see [Vertex AI Agent Engine Deployment](#11.3).

Title: Vertex AI Agent Engine Integration Flow

```mermaid
graph TD
    Agent[""LocalAgentCode""] --> AppTemplate[""_AGENT_ENGINE_REQUIREMENT"<br/>cli_deploy.py"]
    AppTemplate --> AdkApp[""AdkApp Wrapper""]
    AdkApp --> Vertex[""VertexAiReasoningEngine""]
```
Sources: [src/google/adk/cli/cli_deploy.py:62-64](), [src/google/adk/cli/cli_deploy.py:71-74]()

---

## 11.4 GKE Deployment

The `adk deploy gke` command enables enterprise-scale deployments on Google Kubernetes Engine (GKE). It generates Kubernetes manifests, builds container images via Cloud Build, and applies configurations using `kubectl` integration.

For cluster setup, manifest specifications, and code executor sandbox pairing, see [GKE Deployment](#11.4).

Title: GKE Manifest Deployment Pipeline

```mermaid
graph LR
    Manifests[""deployment.yaml & service.yaml""] --> Kubectl[""kubectl_apply""]
    Kubectl --> GKE[""GKEKubernetesCluster""]
```
Sources: [src/google/adk/cli/cli_deploy.py:43-43]()

---

## 11.5 Deployment Configuration

ADK deployments support common configuration options for managing observability, security, and environment state. Parameters such as `trace_to_cloud`, `otel_to_cloud`, `with_ui`, `log_level`, and `allow_origins` control how the containerized FastAPI server behaves in production. The `_validate_trigger_options` function [src/google/adk/cli/cli_deploy.py:82-107]() validates trigger-related options.

For detailed documentation on environment variables, CORS origins, triggers, and feature flags, see [Deployment Configuration](#11.5).

Sources: [src/google/adk/cli/cli_deploy.py:82-107]()

---

