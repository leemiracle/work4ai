<!-- source: DeepWiki mcp.deepwiki.com · repo yutiansut/QUANTAXIS · page 7 Deployment · fetched 2026-11-12 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/pythonapp.yml](.github/workflows/pythonapp.yml)
- [.github/workflows/pythonpackage.yml](.github/workflows/pythonpackage.yml)
- [.github/workflows/qabase_docker.yml](.github/workflows/qabase_docker.yml)
- [.github/workflows/qaeventmq_docker.yml](.github/workflows/qaeventmq_docker.yml)
- [.github/workflows/qajupyter_docker.yml](.github/workflows/qajupyter_docker.yml)
- [docker/qa-base-gitee/Dockerfile](docker/qa-base-gitee/Dockerfile)
- [docker/qa-base/Dockerfile](docker/qa-base/Dockerfile)
- [docker/qa-community-rust/Dockerfile](docker/qa-community-rust/Dockerfile)
- [docker/qa-community-rust/run-community.sh](docker/qa-community-rust/run-community.sh)
- [docker/qa-community-rust/runcelery.sh](docker/qa-community-rust/runcelery.sh)
- [docker/qa-community-rust/wait_for_it.sh](docker/qa-community-rust/wait_for_it.sh)
- [docker/qa-jupyter-go-r/Dockerfile](docker/qa-jupyter-go-r/Dockerfile)
- [docker/qa-jupyter/Dockerfile](docker/qa-jupyter/Dockerfile)
- [docker/qa-jupyter/jupyter_notebook_config.py](docker/qa-jupyter/jupyter_notebook_config.py)
- [docker/qa-service-future/docker-compose.yaml](docker/qa-service-future/docker-compose.yaml)
- [docker/qa-service-pro/docker-compose.yaml](docker/qa-service-pro/docker-compose.yaml)
- [docker/qa-service-rust/docker-compose.yaml](docker/qa-service-rust/docker-compose.yaml)
- [docker/qa-service-rust/env.env](docker/qa-service-rust/env.env)
- [docker/qa-service-rust/start.bat](docker/qa-service-rust/start.bat)
- [docker/qa-service-rust/wait_for_it.sh](docker/qa-service-rust/wait_for_it.sh)
- [docker/qa-service/docker-compose.yaml](docker/qa-service/docker-compose.yaml)
- [docker/qa-service/start.bat](docker/qa-service/start.bat)

</details>



This document provides a high-level overview of the deployment strategies and configurations for the QUANTAXIS system. QUANTAXIS is designed as a microservices-based platform, utilizing Docker and modern orchestration tools to manage data fetching, analysis, and trading workflows.

## 1. Deployment Overview

QUANTAXIS utilizes a containerized architecture to ensure environment consistency across research and production. The deployment ecosystem ranges from a single-container research environment to a multi-service professional trading stack.

```mermaid
graph TD
    subgraph "External Sources"
        TDX["TDX/Tushare/Binance"]
    end

    subgraph "Data Layer"
        MGDB["mgdb (MongoDB)"]
        CH["qaclickhouse (ClickHouse)"]
        RD["redis (Redis)"]
    end

    subgraph "Messaging"
        MQ["qaeventmq (RabbitMQ)"]
    end

    subgraph "Execution & Logic"
        QA["qa (QA Community/Jupyter)"]
        WEB["qaweb (Celery/Webserver)"]
        TRD["qatrader (Trading Server)"]
        COL["qamarketcollector (Collector)"]
    end

    TDX --> COL
    COL --> MGDB
    COL --> MQ
    QA --> MGDB
    QA --> MQ
    WEB --> MQ
    TRD --> MQ
    TRD --> MGDB
    CH -.-> QA
```

Sources: [docker/qa-service/docker-compose.yaml:2-115](), [docker/qa-service-pro/docker-compose.yaml:2-207]()

## 2. Deployment Tiers

QUANTAXIS offers several deployment configurations, defined via `docker-compose.yaml` files, to match different use cases:

*   **Standard (`qa-service`)**: The baseline deployment featuring MongoDB, RabbitMQ, the QA Community container (Jupyter), and the QA Web server. [docker/qa-service/docker-compose.yaml:1-128]().
*   **Futures Trading (`qa-service-future`)**: Adds specialized components for futures, including `qactpbeebroker` for CTP integration and a dedicated market collector. [docker/qa-service-future/docker-compose.yaml:112-143]().
*   **Professional (`qa-service-pro`)**: A full-stack production environment including Airflow for DAG scheduling, ClickHouse for high-performance analytics, and the Open Trade Gateway. [docker/qa-service-pro/docker-compose.yaml:108-248]().
*   **Rust Enhanced (`qa-service-rust`)**: Integrates Rust-based components and Redis for high-frequency data caching and performance-critical tasks. [docker/qa-service-rust/docker-compose.yaml:86-118]().

For details, see [Service Architecture](#7.2).

## 3. Container Images

The QUANTAXIS ecosystem is built upon a hierarchy of Docker images:

| Image Name | Purpose | Key Components |
| :--- | :--- | :--- |
| `qabase` | Foundation | Python 3.8, locales, base requirements [docker/qa-base/Dockerfile:1-48]() |
| `qa-jupyter` | Research | Jupyter Lab, TA-Lib, interactive widgets [docker/qa-jupyter/Dockerfile:1-48]() |
| `qacommunity-rust` | All-in-one | Rust 1.55, Go 1.15, Celery, Webserver, Jupyter [docker/qa-community-rust/Dockerfile:1-113]() |
| `qaeventmq` | Messaging | RabbitMQ with pre-configured exchanges [docker/qa-service/docker-compose.yaml:79-90]() |

For details, see [Docker Setup](#7.1).

## 4. Environment and Configuration

The framework relies on a centralized setting management system. The `QA_Setting` class (often accessed via the `QASETTING` singleton) manages connections to the various microservices.

### Service Coordination
Services are coordinated using environment variables and entrypoint scripts. For instance, the `wait_for_it.sh` script is used to ensure RabbitMQ is available before starting Celery workers or trading servers. [docker/qa-community-rust/wait_for_it.sh:1-10]().

### Startup Flow
1.  **Network Setup**: A dedicated bridge network (e.g., `172.19.0.0/24`) is created with static IPs. [docker/qa-service/docker-compose.yaml:123-128]().
2.  **Resource Initialization**: Volumes like `qamg` (database) and `qacode` (user logic) are mapped. [docker/qa-service/docker-compose.yaml:116-122]().
3.  **Service Launch**: Containers start, and scripts like `runcelery.sh` launch background tasks. [docker/qa-community-rust/runcelery.sh:1-14]().

For details, see [Environment Configuration](#7.3).

## 5. CI/CD Workflows

QUANTAXIS uses GitHub Actions to automate the building and publishing of Docker images to registries (Docker Hub and GHCR).

*   **Docker Publish**: Triggered on master/develop branch pushes or version tags. [ .github/workflows/docker-publish.yml:12-23]().
*   **Compatibility Verification**: Before building, a `verify_compatibility.py` script is executed to ensure framework integrity. [ .github/workflows/docker-publish.yml:43-44]().
*   **Multi-Platform Support**: Images are built for both `linux/amd64` and `linux/arm64`. [ .github/workflows/docker-publish.yml:72]().

Sources: [ .github/workflows/docker-publish.yml:1-76](), [ .github/workflows/qabase_docker.yml:1-30]()

***

**Child Pages:**
*   [Docker Setup](#7.1) — Detailed Dockerfile structures, base images, and Jupyter configurations.
*   [Service Architecture](#7.2) — Deep dive into the microservices, Airflow DAGs, and Kubernetes options.
*   [Environment Configuration](#7.3) — Guide to `QA_Setting`, database resource managers, and setup scripts.

---

