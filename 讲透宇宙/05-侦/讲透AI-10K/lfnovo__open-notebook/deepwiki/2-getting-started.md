<!-- source: DeepWiki mcp.deepwiki.com · repo lfnovo/open-notebook · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/0-START-HERE/index.md](docs/0-START-HERE/index.md)
- [docs/0-START-HERE/quick-start-cloud.md](docs/0-START-HERE/quick-start-cloud.md)
- [docs/0-START-HERE/quick-start-external-ollama.md](docs/0-START-HERE/quick-start-external-ollama.md)
- [docs/0-START-HERE/quick-start-local.md](docs/0-START-HERE/quick-start-local.md)
- [docs/0-START-HERE/quick-start-openai.md](docs/0-START-HERE/quick-start-openai.md)
- [docs/1-INSTALLATION/docker-compose.md](docs/1-INSTALLATION/docker-compose.md)
- [docs/1-INSTALLATION/from-source.md](docs/1-INSTALLATION/from-source.md)
- [docs/1-INSTALLATION/index.md](docs/1-INSTALLATION/index.md)
- [docs/1-INSTALLATION/single-container.md](docs/1-INSTALLATION/single-container.md)
- [docs/1-INSTALLATION/windows-native.md](docs/1-INSTALLATION/windows-native.md)
- [docs/index.md](docs/index.md)

</details>



This page provides an overview of the initial setup, configuration, and troubleshooting process for Open Notebook. It covers deployment options, core configuration requirements, and the high-level workflow for getting your first instance running. For step-by-step installation instructions, environment details, and AI provider configuration, see the child pages.

**Related child pages:**
- For step-by-step Docker Compose installation, see [Quick Start Guide](#2.1)
- For comprehensive environment variables, see [Environment Configuration](#2.2)
- For AI provider UI configuration and credential management, see [AI Provider Setup](#2.3)
- For troubleshooting common issues and error resolution, see [Troubleshooting Common Issues](#2.4)

Sources: [docs/1-INSTALLATION/docker-compose.md:1-20](), [docs/0-START-HERE/index.md:1-23]()

---

## Prerequisites & Architecture Overview

Before deploying Open Notebook, ensure you meet the system requirements and understand how the container architecture interacts with database storage and background job execution.

### System Requirements

| Requirement | Purpose | Minimum Version / Spec |
|-------------|---------|------------------------|
| **Docker with Compose v2** | Container orchestration for multi-service setup | Docker Desktop 20.10+ / Compose v2 [docs/1-INSTALLATION/docker-compose.md:16-16]() |
| **RAM** | Application memory and local model caching | 4 GB free (8+ GB recommended for local models) [docs/1-INSTALLATION/docker-compose.md:17-17](), [docs/0-START-HERE/quick-start-local.md:10-10]() |
| **Disk Space** | Storage for SurrealDB, uploads, and caches | 5–10 GB free [docs/1-INSTALLATION/docker-compose.md:7-10]() |
| **AI Provider Access** | Cloud API key or local model server (Ollama) | API credentials or local instance [docs/1-INSTALLATION/docker-compose.md:18-18]() |

Sources: [docs/1-INSTALLATION/docker-compose.md:14-19](), [docs/0-START-HERE/quick-start-local.md:7-12]()

### Diagram: Deployment Architecture to Code Entities

This diagram bridges natural language deployment components to their underlying configuration files, runtime binaries, and entrypoints.

```mermaid
graph TB
    subgraph "Deployment Configuration"
        DC["docker-compose.yml"]
    end

    subgraph "Container Space"
        subgraph "open_notebook Service"
            API["FastAPI App<br/>run_api.py"]
            Worker["Background Worker<br/>surreal_commands.cli.worker"]
            UI["Next.js Frontend<br/>frontend/"]
        end

        subgraph "surrealdb Service"
            DB["SurrealDB Instance<br/>surreal start"]
        end
    end

    DC -->|"builds/starts"| API
    DC -->|"builds/starts"| DB
    API -->|"ws://surrealdb:8000/rpc"| DB
    Worker -->|"async jobs"| DB
    UI -->|"proxy API requests"| API
```
Sources: [docs/1-INSTALLATION/docker-compose.md:3-10](), [docs/1-INSTALLATION/windows-native.md:54-65]()

---

## Quick Start Guide

The standard installation method uses Docker Compose to provision SurrealDB and the Open Notebook application container (which runs the FastAPI backend, Next.js frontend, and background worker concurrently). 

For detailed single-container, multi-container, and native installation pathways, see [Quick Start Guide](#2.1).

Sources: [docs/1-INSTALLATION/docker-compose.md:3-11](), [docs/1-INSTALLATION/index.md:5-11]()

---

## Environment Configuration

Open Notebook relies on environment variables for security encryption, database connectivity, and optional runtime parameters. The most critical setting is `OPEN_NOTEBOOK_ENCRYPTION_KEY`, which secures stored AI provider credentials in the database.

For a comprehensive reference of all environment variables, including `CORS_ORIGINS`, embedding batch sizes, and worker thread limits, see [Environment Configuration](#2.2).

Sources: [docs/1-INSTALLATION/docker-compose.md:34-54](), [docs/1-INSTALLATION/docker-compose.md:111-118]()

---

## AI Provider Setup

Once the application is running, AI capabilities must be configured via the web UI. This includes storing credentials securely, discovering available models, setting default models for chat and embeddings, and testing provider connectivity.

For step-by-step instructions on credential management and model provisioning, see [AI Provider Setup](#2.3).

Sources: [docs/1-INSTALLATION/docker-compose.md:84-88](), [docs/0-START-HERE/quick-start-cloud.md:42-55]()

---

## Troubleshooting Common Issues

If you encounter connection drops, database timeout errors, or failing background worker tasks, common fixes include verifying the `SURREAL_URL` endpoint, checking container health endpoints, and inspecting logs.

For detailed solutions to connection errors and deployment problems, see [Troubleshooting Common Issues](#2.4).

Sources: [docs/1-INSTALLATION/docker-compose.md:77-82](), [docs/1-INSTALLATION/windows-native.md:148-186]()

---

