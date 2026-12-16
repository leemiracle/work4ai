<!-- source: DeepWiki mcp.deepwiki.com · repo BerriAI/litellm · page 4 Configuration and Deployment · fetched 2026-11-13 -->

# Configuration and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [litellm/integrations/prometheus.py](litellm/integrations/prometheus.py)
- [litellm/proxy/proxy_config.yaml](litellm/proxy/proxy_config.yaml)
- [litellm/types/integrations/prometheus.py](litellm/types/integrations/prometheus.py)

</details>



This page guides the configuration and deployment of LiteLLM in various environments, from development to production. It covers configuration file structure, environment variable management, deployment patterns (Docker, Kubernetes, Helm), CLI usage, and container build pipelines.

For information about router configuration and load balancing strategies, see [Router and Load Balancing](#2.3). For database schema details, see [Database Schema and Models](#3.5.4).

---

## 4.1 Configuration Management

LiteLLM uses a YAML configuration file (`config.yaml`) as the primary configuration source, supplemented by environment variables and secret managers. The system loads configurations dynamically during proxy initialization.

**Diagram: config.yaml Structure and Code Mapping**
```mermaid
graph TB
    ConfigYAML["ConfigYAML (litellm/proxy/_types.py)"]
    
    ConfigYAML --> ModelList["model_list: List[dict]"]
    ConfigYAML --> LiteLLMSettings["litellm_settings: dict"]
    ConfigYAML --> GeneralSettings["general_settings: ConfigGeneralSettings"]
    ConfigYAML --> MCPServers["mcp_servers: dict"]
    
    ModelList --> ModelEntry["Deployment (litellm/types/router.py)"]
    ModelEntry --> LiteLLMParams["litellm_params: dict"]
    LiteLLMParams --> Model["model: string"]
    LiteLLMParams --> APIKey["api_key: string"]
    
    GeneralSettings --> MasterKey["master_key: string"]
    GeneralSettings --> StoreModelInDB["store_model_in_db: boolean"]
    
    MCPServers --> MCPServerEntry["MCP Server Configuration"]
    MCPServerEntry --> Transport["transport: string"]
    MCPServerEntry --> Command["command: string"]
    MCPServerEntry --> Args["args: List[string]"]
    MCPServerEntry --> Description["description: string"]
    MCPServerEntry --> URL["url: string"]

    LiteLLMSettings --> MCPSemanticToolFilter["mcp_semantic_tool_filter: dict"]
    MCPSemanticToolFilter --> Enabled["enabled: boolean"]
    MCPSemanticToolFilter --> EmbeddingModel["embedding_model: string"]
    MCPSemanticToolFilter --> TopK["top_k: int"]
    MCPSemanticToolFilter --> SimilarityThreshold["similarity_threshold: float"]
```
Sources: [litellm/proxy/proxy_config.yaml:1-63]()

For details on `config.yaml` structure, environment variables, secret managers, and overrides, see [Configuration Management](#4.1).

Sources: [litellm/proxy/proxy_config.yaml:1-63]()

---

## 4.2 Deployment Options

LiteLLM supports multiple deployment patterns including Docker, Docker Compose, Kubernetes, and Helm. Applications are served via entrypoint scripts or componentized entrypoints.

**Diagram: Deployment Flow and Code Entities**
```mermaid
graph LR
    subgraph "Entrypoints"
        Entrypoint["docker/prod_entrypoint.sh"]
        MigrationScript["litellm/proxy/prisma_migration.py"]
        GatewayEntry["docker/component_entrypoint.sh (gateway)"]
        BackendEntry["docker/component_entrypoint.sh (backend)"]
    end

    subgraph "Infrastructure"
        DB["Postgres (DATABASE_URL)"]
        Prometheus["Prometheus Metrics (/metrics)"]
    end

    subgraph "Runtime"
        ProxyApp["litellm.proxy.proxy_server:app"]
        GatewayApp["gateway.launch:app"]
        BackendApp["backend.main:app"]
    end

    Entrypoint --> MigrationScript
    MigrationScript --> DB
    Entrypoint --> ProxyApp
    GatewayEntry --> GatewayApp
    BackendEntry --> BackendApp
    ProxyApp --> DB
    GatewayApp --> DB
    BackendApp --> DB
    ProxyApp --> Prometheus
    GatewayApp --> Prometheus
    BackendApp --> Prometheus
```
Sources: [Dockerfile:1-169](), [litellm/integrations/prometheus.py:1-22]()

For details on Docker, Compose, Kubernetes, Helm, Terraform, and cloud platform best practices, see [Deployment Options](#4.2).

Sources: [Dockerfile:1-169](), [litellm/integrations/prometheus.py:1-22]()

---

## 4.3 CLI Reference

The LiteLLM Proxy is primarily managed through command-line flags and entrypoint parameters. In containerized environments, commands translate directly into proxy startup parameters.

For a comprehensive reference of `proxy_cli.py` commands, options, and flags for starting and managing the proxy, see [CLI Reference](#4.3).

Sources: [Dockerfile:167]()

---

## 4.4 CI/CD, Code Quality, and Container Builds

LiteLLM utilizes optimized build processes managed by `uv` to ensure fast, reproducible builds across CI platforms.

For details on container build processes, CI/CD workflows, quality budgets, license checks, and image scanning, see [CI/CD, Code Quality, and Container Builds](#4.4).

Sources: [Dockerfile:1-169]()

---

## 4.5 Rust Bridge and Performance Layer

LiteLLM includes a Rust-based performance layer (`litellm-rust/`) to handle computationally intensive tasks. 

For details on the `litellm-rust` workspace, core transform crates, gateway/inference crates, the PyO3 python-bridge, and the staged migration strategy, see [Rust Bridge and Performance Layer](#4.5).

Sources: [README.md:35-37]()

---

