<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMined/PySyft · page 7 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [justfile](justfile)
- [packages/grid/backend/backend.dockerfile](packages/grid/backend/backend.dockerfile)
- [packages/grid/backend/grid/bootstrap.py](packages/grid/backend/grid/bootstrap.py)
- [packages/grid/backend/grid/start.sh](packages/grid/backend/grid/start.sh)
- [packages/grid/frontend/frontend.dockerfile](packages/grid/frontend/frontend.dockerfile)
- [packages/syft/src/syft/custom_worker/__init__.py](packages/syft/src/syft/custom_worker/__init__.py)
- [tox.ini](tox.ini)

</details>



This page explains how to deploy PySyft in different environments. It covers deployment options ranging from local Python processes to containerized solutions using Docker and Kubernetes, with both local and cloud-based configurations. For details about specific deployment configuration options, see [Configuration](#7.3).

## Deployment Architecture Overview

PySyft supports several deployment options to accommodate different use cases and security requirements. The system can be deployed as:

1. Python Process - Simplest deployment for development and testing
2. Docker Container - Isolated deployment with better reproducibility
3. Kubernetes (K8s) - Production-grade deployment with high availability and scalability

Each deployment type supports different server roles:

```mermaid
flowchart TD
    subgraph "Deployment Options"
        Python["Python Process"]
        Docker["Docker Container"]
        K8s["Kubernetes"]
    end

    subgraph "Server Types"
        DS["Datasite Server"]
        GW["Gateway Server"]
    end

    subgraph "Server Roles"
        High["High-side Domain"]
        Low["Low-side Domain"]
    end

    Python --> DS
    Python --> GW
    Docker --> DS
    Docker --> GW
    K8s --> DS
    K8s --> GW

    DS --> High
    DS --> Low
    GW --> High
    GW --> Low
```

Sources: [tox.ini:1-55](), [justfile:9-77]()

## Python Process Deployment

Python process deployment is the simplest approach, suitable for development and testing. In this mode, PySyft servers run directly as Python processes on your local machine.

### Starting a Python Server

You can start a PySyft server by running the command:

```bash
python -c "import syft as sy; sy.serve(name='my_server', dev_mode=True)"
```

This command launches a PySyft datasite with default configurations. The `dev_mode=True` parameter enables features helpful for development.

### Configuration Options

The server can be configured through parameters passed to the `serve` function:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `name` | Server name | Required |
| `dev_mode` | Enable development mode | `False` |
| `port` | Port to listen on | `8080` |
| `host` | Host to bind to | `0.0.0.0` |
| `reset` | Reset the database on startup | `False` |
| `create_root` | Create root user on startup | `False` |
| `root_email` | Email for root user | `None` |
| `root_password` | Password for root user | `None` |

Sources: [packages/grid/backend/grid/start.sh:1-62]()

## Docker Container Deployment

Docker container deployment provides an isolated and reproducible environment for running PySyft servers. This deployment method is suitable for development, testing, and small-scale production scenarios.

### Docker Container Architecture

```mermaid
flowchart TD
    subgraph "Docker Deployment"
        Container["Docker Container"]
        Backend["Backend Service (grid/start.sh)"]
        Frontend["Frontend Service (Node.js)"]
        Postgres["PostgreSQL Database"]
        SeaweedFS["SeaweedFS Storage"]
    end

    subgraph "Container Components"
        UvicornServer["Uvicorn Server (APP_MODULE=grid.main:app)"]
        Bootstrap["bootstrap.py (Server Credentials)"]
        GridBackend["Grid Backend (FastAPI)"]
    end

    Container --> Backend
    Container --> Frontend
    Container --> Postgres
    Container --> SeaweedFS

    Backend --> UvicornServer
    UvicornServer --> GridBackend
    Backend --> Bootstrap
```

Sources: [packages/grid/backend/backend.dockerfile:1-94](), [packages/grid/frontend/frontend.dockerfile:1-51](), [packages/grid/backend/grid/start.sh:1-62]()

### Building and Running Docker Containers

PySyft provides a tox command to launch a single container:

```bash
tox -e single_container.launch
```

This command builds and starts a Docker container with PySyft. You can configure the container by setting environment variables:

```bash
SERVER_NAME=my_server SERVER_TYPE=datasite SERVER_PORT=8080 tox -e single_container.launch
```

To stop and remove the container:

```bash
tox -e single_container.destroy
```

### Custom Docker Builds

You can also build the Docker images manually using the provided Dockerfiles:

1. Backend:
   ```bash
   docker build -f packages/grid/backend/backend.dockerfile . -t openmined/syft-backend:local
   ```

2. Frontend:
   ```bash
   docker build -f packages/grid/frontend/frontend.dockerfile ./packages/grid/frontend -t openmined/syft-frontend:local
   ```

Sources: [tox.ini:605-639](), [packages/grid/backend/backend.dockerfile:1-94](), [packages/grid/frontend/frontend.dockerfile:1-51]()

## Kubernetes Deployment

Kubernetes deployment is the recommended approach for production environments. It provides high availability, scalability, and robust management features.

### Kubernetes Deployment Architecture

```mermaid
flowchart TD
    subgraph "Kubernetes Cluster"
        direction TB
        Ingress["Ingress Controller"]
        
        subgraph "Syft Namespace"
            Proxy["Proxy Service (Nginx)"]
            BackendSvc["Backend Service"]
            FrontendSvc["Frontend Service"]
            PostgresSvc["PostgreSQL Service"]
            SeaweedFSSvc["SeaweedFS Service"]
            
            subgraph "Deployments/StatefulSets"
                BackendPods["Backend Pods (Datasite/Gateway)"]
                FrontendPods["Frontend Pods"]
                PostgresPod["PostgreSQL Pod"]
                SeaweedFSPod["SeaweedFS Pod"]
            end
        end
    end
    
    Ingress --> Proxy
    Proxy --> BackendSvc
    Proxy --> FrontendSvc
    BackendSvc --> BackendPods
    FrontendSvc --> FrontendPods
    BackendPods --> PostgresSvc
    BackendPods --> SeaweedFSSvc
    PostgresSvc --> PostgresPod
    SeaweedFSSvc --> SeaweedFSPod
```

Sources: [tox.ini:472-558](), [justfile:102-127]()

### Local K8s Deployment with K3D

PySyft provides tools to easily deploy to local Kubernetes clusters using K3D. The `justfile` contains commands to manage these deployments.

#### Setting up a Registry

First, set up a local container registry:

```bash
just start-registry
```

#### Deploying a Datasite (High-side)

To deploy a high-side datasite:

```bash
just start-high  # Create the K8s cluster
just deploy-high # Deploy PySyft to the cluster
just wait-high   # Wait for all pods to be ready
```

This will deploy a datasite with high-side configuration on http://localhost:8080 (default port).

#### Deploying a Datasite (Low-side)

To deploy a low-side datasite:

```bash
just start-low   # Create the K8s cluster
just deploy-low  # Deploy PySyft to the cluster
just wait-low    # Wait for all pods to be ready
```

This will deploy a datasite with low-side configuration on http://localhost:8081 (default port).

#### Deploying a Gateway

To deploy a gateway server:

```bash
just start-gw    # Create the K8s cluster
just deploy-gw   # Deploy PySyft to the cluster
just wait-gw     # Wait for all pods to be ready
```

This will deploy a gateway server on http://localhost:8082 (default port).

#### Setting up High-side and Low-side Together

For data synchronization scenarios, you'll need both high-side and low-side datasites:

```bash
# Setup both high and low side
just start-high deploy-high wait-high
just start-low deploy-low wait-low
```

#### Cleaning Up

To clean up deployments:

```bash
just delete-high      # Delete high-side cluster
just delete-low       # Delete low-side cluster
just delete-gw        # Delete gateway cluster
just delete-all       # Delete all clusters and registry
```

Sources: [justfile:78-183](), [tox.ini:472-602]()

### Cloud Kubernetes Deployment

PySyft can be deployed to cloud Kubernetes services like Google Kubernetes Engine (GKE) and Azure Kubernetes Service (AKS).

#### Deploying to Google Cloud

First, authenticate with Google Cloud:

```bash
just auth-gcloud
```

Then deploy to GKE:

```bash
just deploy-gcp-high <gcp_cluster> <gcp_registry_url>
```

For a low-side deployment:

```bash
just deploy-gcp-low <gcp_cluster> <gcp_registry_url>
```

To purge a deployment:

```bash
just purge-gcp <gcp_cluster>
```

#### Deploying to Azure

First, authenticate with Azure:

```bash
just auth-az
```

Then deploy to AKS:

```bash
just deploy-az-high <aks_cluster> <az_registry>
```

Sources: [justfile:387-494]()

## Server Credentials Management

PySyft servers require unique credentials (UID and private key) for identification and security. These credentials are managed by the `bootstrap.py` script.

```mermaid
sequenceDiagram
    participant Server as "Server Startup"
    participant Bootstrap as "bootstrap.py"
    participant CredFile as "credentials.json"
    participant ENV as "Environment Variables"
    
    Server->>Bootstrap: Request credentials
    Bootstrap->>ENV: Check SERVER_PRIVATE_KEY & SERVER_UID
    Bootstrap->>CredFile: Check stored credentials
    
    alt Credentials in ENV and file match
        Bootstrap->>Server: Return credentials
    else Credentials in ENV only
        Bootstrap->>CredFile: Save credentials to file
        Bootstrap->>Server: Return credentials
    else No credentials found
        Bootstrap->>Bootstrap: Generate new credentials
        Bootstrap->>CredFile: Save new credentials
        Bootstrap->>Server: Return new credentials
    else Credentials mismatch
        Bootstrap->>Server: Raise Exception
    end
```

The server credentials are handled in the following priority:

1. If valid credentials exist in both environment variables and credentials file, and they match, use them
2. If valid credentials exist only in environment variables, save them to the credentials file
3. If no credentials exist, generate new ones and save to the credentials file
4. If credentials exist in both places but don't match, raise an exception

This ensures that servers maintain consistent identities across restarts while allowing flexibility in credential management.

Sources: [packages/grid/backend/grid/bootstrap.py:1-185](), [packages/grid/backend/grid/start.sh:13-17]()

## Environment Variables

PySyft servers can be configured using environment variables. Below is a table of common environment variables:

| Environment Variable | Description | Default Value |
|----------------------|-------------|---------------|
| `SERVER_NAME` | Name of the server | `"default_server_name"` |
| `SERVER_TYPE` | Type of server (datasite/gateway) | `"datasite"` |
| `SERVER_SIDE_TYPE` | Side type (high/low) | `"high"` |
| `RELEASE` | Release environment | `"production"` |
| `DEV_MODE` | Enable development mode | `"False"` |
| `DEBUGGER_ENABLED` | Enable debugger | `"False"` |
| `TRACING` | Enable OpenTelemetry tracing | `"False"` |
| `DEFAULT_ROOT_EMAIL` | Default root user email | `"info@openmined.org"` |
| `DEFAULT_ROOT_PASSWORD` | Default root user password | `"changethis"` |
| `POSTGRESQL_DBNAME` | PostgreSQL database name | `"syftdb_postgres"` |
| `POSTGRESQL_HOST` | PostgreSQL host | `"localhost"` |
| `POSTGRESQL_PORT` | PostgreSQL port | `"5432"` |
| `POSTGRESQL_USERNAME` | PostgreSQL username | `"syft_postgres"` |
| `POSTGRESQL_PASSWORD` | PostgreSQL password | `"example"` |
| `CREDENTIALS_PATH` | Path to credentials file | `"$HOME/data/creds/credentials.json"` |
| `SERVER_PRIVATE_KEY` | Server private key | Generated if not provided |
| `SERVER_UID` | Server unique identifier | Generated if not provided |

Sources: [packages/grid/backend/backend.dockerfile:70-91](), [packages/grid/backend/grid/start.sh:1-62](), [packages/grid/backend/grid/bootstrap.py:20-32]()

## Troubleshooting

Here are some common issues and their solutions:

### Pods Not Starting in Kubernetes

If pods are not starting in Kubernetes, you can check their status:

```bash
kubectl get pods --namespace syft
kubectl describe pod <pod-name> --namespace syft
```

For PySyft-specific tools, use:

```bash
just k9s-high  # For high-side cluster
just k9s-low   # For low-side cluster
just k9s-gw    # For gateway cluster
```

### Server Credential Issues

If you encounter credential mismatches, you can delete the credentials file and let the system regenerate it:

```bash
rm $HOME/data/creds/credentials.json
```

Or use the bootstrap script directly:

```bash
python packages/grid/backend/grid/bootstrap.py --file
```

### Database Reset

To reset the database state:

```bash
just reset-high  # For high-side cluster
just reset-low   # For low-side cluster
just reset-gw    # For gateway cluster
```

### Docker Cache Issues

If you encounter Docker build issues, you can clean the Docker cache:

```bash
just prune-docker
```

Sources: [justfile:500-550](), [packages/grid/backend/grid/bootstrap.py:152-155]()

## Development Tools

PySyft provides several tools to assist with development and debugging:

### Hot Reloading

Enable hot reloading in development mode:

```bash
DEV_MODE=True tox -e single_container.launch
```

In Kubernetes:

```bash
tox -e dev.k8s.hotreload
```

### Remote Debugging

Enable remote debugging:

```bash
DEBUGGER_ENABLED=True tox -e single_container.launch
```

### Monitoring with SigNoz

For monitoring and tracing:

```bash
just start-signoz
just auth-gcloud  # or just auth-az for Azure
```

Then enable tracing in your deployment:

```bash
tracing=true just deploy-high
```

Sources: [tox.ini:10-11](), [packages/grid/backend/grid/start.sh:18-55](), [justfile:193-309]()

---

