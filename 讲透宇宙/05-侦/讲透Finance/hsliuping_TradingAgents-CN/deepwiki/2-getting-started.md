<!-- source: DeepWiki mcp.deepwiki.com · repo hsliuping/TradingAgents-CN · page 2 Getting Started · fetched 2026-11-12 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [app/core/config.py](app/core/config.py)
- [app/main.py](app/main.py)

</details>



This page provides a high-level overview of the setup and configuration pathways for the TradingAgents-CN platform. As a parent page, it summarizes the primary onboarding steps—installation, configuration, and quick start execution—while pointing to dedicated child pages for deep technical instructions.

For detailed installation procedures and dependency management, refer to [Installation](#2.1). For comprehensive environment variable and configuration reference, see [Configuration Guide](#2.2). For running your first analysis workflows via different interfaces, consult [Quick Start Examples](#2.3).

## Setup & Configuration Overview

TradingAgents-CN combines a FastAPI backend (`app/main.py`), a Vue 3 frontend interface, and a multi-agent orchestration engine. Getting started involves preparing your environment file, resolving dependencies, and launching the services either via Docker or manual local execution.

Setup and configuration flow relies on mapping environment properties from `.env.example` into the Pydantic `Settings` model defined in `app/core/config.py`, which then initializes the backend application in `app/main.py`.

```mermaid
flowchart TD
    A["Environment Template<br/>.env.example"] -->|Copy & Edit| B["Runtime Settings<br/>app/core/config.py"]
    B -->|Configuration Values| C["Application Initialization<br/>app/main.py"]
    C -->|Database Connection| D["MongoDB & Redis<br/>app/core/database.py"]
```
Sources: [.env.example:1-50](), [app/core/config.py:23-64](), [app/main.py:16-30]()

---

## 2.1 Installation

TradingAgents-CN supports both containerized Docker deployments and native local installations. Dependency definitions are managed via standard packaging specifications (`pyproject.toml` and `requirements.txt`), ensuring robust builds for both backend services and frontend applications.

For step-by-step instructions on Docker Compose setups, Python virtual environments, database initialization, and starting scripts, see [Installation](#2.1).

```mermaid
flowchart LR
    subgraph "Execution Environments"
        A1["Docker Compose"] -->|Build Containers| B["FastAPI Backend<br/>app/main.py"]
        A2["Local Python<br/>pyproject.toml"] -->|pip install -e .| B
    end
    B -->|API Routing| C["Vue Frontend<br/>frontend/"]
    B -->|Task Processing| D["Worker Services<br/>app/worker/"]
```
Sources: [app/main.py:1-68](), [.env.example:1-35]()

---

## 2.2 Configuration Guide

The platform uses a centralized configuration system defined in `app/core/config.py` which reads from environment files modeled after `.env.example`. Key configuration domains include:
- **Database Connections**: MongoDB (`MONGODB_HOST`, `MONGODB_PORT`, `MONGODB_DATABASE`) and Redis (`REDIS_HOST`, `REDIS_PORT`) configuration [app/core/config.py:38-80]().
- **Security Settings**: JWT secret tokens (`JWT_SECRET`), CSRF protection (`CSRF_SECRET`), and admin credentials [app/core/config.py:81-86](), [app/core/config.py:132-136]().
- **API Keys**: LLM provider tokens (DeepSeek, DashScope, OpenAI) and Chinese stock data source keys (Tushare, AKShare) [.env.example:78-117]().

For detailed instructions on configuring multi-tier settings, proxy routing, and data source priorities, see [Configuration Guide](#2.2).

Sources: [.env.example:1-218](), [app/core/config.py:23-183]()

---

## 2.3 Quick Start Examples

Once installed and configured, you can execute your first stock analysis task using multiple interfaces:
- **Command Line Interface**: Running inspection or analysis commands via `cli/main.py`.
- **Web User Interface**: Interacting with the Vue 3 frontend for real-time progress monitoring and stock detail views.
- **REST API**: Submitting analysis tasks directly to FastAPI endpoints exposed under `app/main.py`.

For concrete walkthroughs of running your first analysis and validating your setup, see [Quick Start Examples](#2.3).

Sources: [app/main.py:16-32]()

---

