<!-- source: DeepWiki mcp.deepwiki.com · repo pnoker/iot-dc3 · page 5 Deployment · fetched 2026-11-16 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.env.example](.env.example)
- [Dockerfile](Dockerfile)
- [dc3/deploy/helm/dc3/README.md](dc3/deploy/helm/dc3/README.md)
- [dc3/deploy/helm/dc3/templates/app-deployment.yaml](dc3/deploy/helm/dc3/templates/app-deployment.yaml)
- [dc3/deploy/helm/dc3/values.yaml](dc3/deploy/helm/dc3/values.yaml)
- [dc3/deploy/k8s/README.md](dc3/deploy/k8s/README.md)
- [dc3/deploy/k8s/drivers/generate.sh](dc3/deploy/k8s/drivers/generate.sh)
- [dc3/deploy/k8s/drivers/list.txt](dc3/deploy/k8s/drivers/list.txt)
- [dc3/deploy/k8s/kustomization.yaml](dc3/deploy/k8s/kustomization.yaml)
- [dc3/deploy/k8s/web/deployment.yaml](dc3/deploy/k8s/web/deployment.yaml)
- [dc3/docker-compose-db.yml](dc3/docker-compose-db.yml)
- [dc3/docker-compose-dev.yml](dc3/docker-compose-dev.yml)
- [dc3/docker-compose.yml](dc3/docker-compose.yml)
- [dc3/env/dev.env](dc3/env/dev.env)
- [dc3/env/dev.env.sh](dc3/env/dev.env.sh)

</details>



This document provides comprehensive instructions for deploying the IoT-DC3 platform using Docker, Docker Compose, and Kubernetes. It covers the deployment architecture, container configuration, infrastructure requirements, and multi-environment strategies.

## Deployment Architecture

The IoT-DC3 platform uses a microservices architecture implemented through containerized services. The platform consists of core center services, infrastructure dependencies, and protocol-specific drivers, all communicating via gRPC and message brokers.

### Core Components and Ports

```mermaid
flowchart TB
    subgraph "Infrastructure Services"
        postgres["dc3-postgres
        Port: 35432:5432"]
        rabbitmq["dc3-rabbitmq
        Ports: 35672, 31883:1883, 15672"]
    end

    subgraph "Core Services"
        gateway["dc3-gateway
        Port: 8000"]
        auth["dc3-center-auth
        Ports: 8300/9300"]
        manager["dc3-center-manager
        Ports: 8400/9400"]
        data["dc3-center-data
        Ports: 8500/9500"]
        agentic["dc3-center-agentic
        Port: 8600"]
        web["dc3-web
        Ports: 8080:80 / 8443:443"]
    end

    subgraph "Protocol Drivers"
        modbus["dc3-driver-modbus-tcp"]
        mqtt["dc3-driver-mqtt"]
        opcua["dc3-driver-opc-ua"]
        plcs7["dc3-driver-plcs7"]
        listening["dc3-driver-listening-virtual
        Ports: 6270/6271"]
    end

    Infrastructure_Services --> Core_Services
    Core_Services --> Protocol_Drivers
    web --> gateway
```

Sources: [dc3/docker-compose.yml:79-280](), [dc3/docker-compose-db.yml:25-89](), [.env.example:76-87]()

### Container Dependencies

```mermaid
flowchart TB
    subgraph "Client Space"
        browser["Browser (dc3-web)"]
    end

    subgraph "Application Space"
        gateway["dc3-gateway"]
        auth["dc3-center-auth"]
        manager["dc3-center-manager"]
        data["dc3-center-data"]
        agentic["dc3-center-agentic"]
    end

    subgraph "Persistence & Messaging"
        db["dc3-postgres"]
        mq["dc3-rabbitmq"]
    end

    browser -- "REST" --> gateway
    gateway -- "gRPC" --> auth
    gateway -- "gRPC" --> manager
    gateway -- "gRPC" --> data
    gateway -- "REST" --> agentic

    auth -- "SQL" --> db
    manager -- "SQL" --> db
    data -- "SQL" --> db
    
    manager -- "Events" --> mq
    data -- "PointValues" --> mq
    agentic -- "Context" --> mq
```

Sources: [dc3/docker-compose.yml:117-125](), [dc3/docker-compose.yml:168-170](), [dc3/deploy/helm/dc3/values.yaml:51-85]()

## Infrastructure Requirements

The IoT-DC3 platform requires several pluggable infrastructure services. While the default stack uses PostgreSQL and RabbitMQ, the platform supports various alternatives through abstraction layers.

| Service | Default Container | Logical Port | Options |
| :--- | :--- | :--- | :--- |
| **Relational DB** | `dc3-postgres` | 5432 | PostgreSQL, MySQL, MariaDB |
| **Message Broker** | `dc3-rabbitmq` | 5672 | RabbitMQ, Kafka, Pulsar, RocketMQ |
| **Time-Series DB** | `dc3-timescale` | 5432 | TimescaleDB, InfluxDB, TDengine, IoTDB |

For details on how to switch between these providers, see [Configuration](#5.1).

Sources: [dc3/docker-compose.yml:24-44](), [.env.example:31-60]()

## Docker Containerization

The platform uses a unified **multi-stage Dockerfile** at the repository root. This allows for a single build context that produces all service images while maximizing layer caching for Maven dependencies.

- **Builder Stage**: Runs `mvn package` using a JDK 21 image [Dockerfile:56-72]().
- **Runtime Base**: Declares common environment defaults, timezones, and JRE 21 [Dockerfile:78-89]().
- **Service Targets**: Specific targets for `dc3-gateway`, `dc3-center-auth`, etc., which inherit from the base and copy their respective JAR files [Dockerfile:101-180]().

For detailed container specifications and dependency graphs, see [Docker Containers](#5.2).

Sources: [Dockerfile:21-41](), [dc3/docker-compose-dev.yml:81-84]()

## Kubernetes and Helm

For production orchestration, IoT-DC3 provides both **Kustomize** manifests and a **Helm** chart.

### Helm Deployment
The Helm chart organizes the platform into:
1. **Stateful Dependencies**: Single-replica `StatefulSets` for PostgreSQL and RabbitMQ [dc3/deploy/helm/dc3/values.yaml:86-114]().
2. **Stateless App Tier**: `Deployments` with horizontal scaling (HPA) support for center services [dc3/deploy/helm/dc3/templates/app-deployment.yaml:27-43]().
3. **Protocol Drivers**: Standardized `Deployments` for various IoT protocols [dc3/deploy/helm/dc3/values.yaml:206-230]().

### Kustomize
Located in `dc3/deploy/k8s`, this provides a flat manifest structure for simpler environments, including resource limits, Pod Disruption Budgets (PDB), and Ingress configurations [dc3/deploy/k8s/kustomization.yaml:18-94]().

For detailed Kubernetes setup and driver generation scripts, see [Kubernetes and Helm](#5.3).

Sources: [dc3/deploy/helm/dc3/values.yaml:1-230](), [dc3/deploy/k8s/kustomization.yaml:1-191]()

## Configuration Management

Deployment behavior is primarily controlled via environment variables. The system distinguishes between:
- **Build-time settings**: Handled via Maven profiles (`dev`, `test`, `pro`) [Dockerfile:60-71]().
- **Runtime settings**: Handled via `.env` files or Kubernetes `ConfigMaps`/`Secrets` [dc3/deploy/helm/dc3/values.yaml:50-85]().

Key configuration categories include:
- **Facade Mode**: Choosing between `local` and `grpc` for inter-service calls [.env.example:90]().
- **Security Keys**: Mandatory HMAC and JWT signing keys [.env.example:17-18]().
- **Driver Leases**: Controlling how drivers register and maintain health status [.env.example:129-131]().

For a full reference of available variables, see [Configuration](#5.1).

Sources: [dc3/env/dev.env.sh:61-81](), [.env.example:1-167]()

---

