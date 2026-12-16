<!-- source: DeepWiki mcp.deepwiki.com · repo Tanq16/ExpenseOwl · page 5 Deployment Options · fetched 2026-11-12 -->

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [go.mod](go.mod)
- [internal/api/import-export.go](internal/api/import-export.go)
- [internal/web/templates/manifest.json](internal/web/templates/manifest.json)
- [kubernetes/Expenseowl-configmap.yml](kubernetes/Expenseowl-configmap.yml)
- [kubernetes/README.md](kubernetes/README.md)

</details>



This page documents the various methods for deploying ExpenseOwl in different environments. ExpenseOwl is designed to be flexible and can be deployed as a standalone binary, Docker container, or in a Kubernetes cluster. Each deployment option has specific advantages depending on your infrastructure needs and technical requirements.

For information about the general system architecture, see [System Architecture](#2).

## Deployment Architecture Overview

ExpenseOwl's deployment architecture follows a self-contained design pattern where all components (frontend, backend, and configuration) are packaged into a single deployable unit. This simplifies the deployment process and eliminates the need for complex infrastructure setups.

```mermaid
flowchart TB
    subgraph "Build Process"
        source["Source Code"] --> |"go build"| binary["Binary Executable"]
        source --> |"Docker build"| container["Docker Container"]
    end

    subgraph "Deployment Options"
        binary --> standalone["Standalone Binary"]
        container --> dockerRun["Docker Run"]
        container --> dockerCompose["Docker Compose"]
        container --> k8s["Kubernetes Deployment"]
    end

    subgraph "Storage Persistence"
        volume["Volume Mount"]
        pvc["Persistent Volume Claim"]
        localDir["Local Directory"]
    end

    dockerRun --> volume
    dockerCompose --> volume
    k8s --> pvc
    standalone --> localDir

    style source fill:#f5f5f5,stroke:#333
    style binary fill:#f5f5f5,stroke:#333
    style container fill:#f5f5f5,stroke:#333
```

Sources: [README.md:94-146](), [.github/workflows/release.yml:55-76](), [Dockerfile:1-26]()

## Binary Deployment

The simplest deployment method is running ExpenseOwl as a standalone binary. This option requires minimal setup and is ideal for personal use or testing.

### Binary Installation

ExpenseOwl binaries are automatically built for multiple operating systems and architectures through GitHub Actions. You can download the appropriate binary from the project's releases page.

```mermaid
sequenceDiagram
    participant User
    participant GitHub as "GitHub Releases"
    participant Binary as "ExpenseOwl Binary"
    participant DataDir as "Data Directory"

    User->>GitHub: Download appropriate binary
    User->>Binary: Execute binary
    Binary->>DataDir: Create data directory if not exists
    Binary-->>User: HTTP server listening on port 8080
    User->>Binary: Access web interface
```

Sources: [README.md:123-131](), [.github/workflows/release.yml:55-76]()

### Running the Binary

Once downloaded, you can run the binary directly:

```
./expenseowl
```

By default, ExpenseOwl creates a `data` directory in the current working directory. You can specify a custom data directory:

```
./expenseowl -data /custom/path
```

Sources: [README.md:159-168]()

### Configuration Options

When running as a binary, ExpenseOwl can be configured through environment variables:

- `CURRENCY`: Set the default currency symbol (e.g., `usd`, `eur`, `jpy`)
- `EXPENSE_CATEGORIES`: A comma-separated list of expense categories
- `START_DATE`: The custom monthly start date (1-28)

Example:

```
CURRENCY=eur EXPENSE_CATEGORIES="Rent,Food,Transport,Fun,Bills" ./expenseowl
```

Sources: [README.md:193-216]()

## Docker Deployment

Docker deployment is the recommended method for running ExpenseOwl as it provides better isolation and simplified management.

### Docker Container Architecture

```mermaid
flowchart TB
    user["User Browser"] --> |"HTTP port 8080"| container["ExpenseOwl Container"]
    
    subgraph "Docker Container"
        container --> |"Access/Store"| volume["Volume Mount /app/data"]
    end

    subgraph "Host System"
        volume --> hostDir["Host Directory"]
    end

    style user fill:#f5f5f5,stroke:#333
    style container fill:#f5f5f5,stroke:#333
    style volume fill:#f5f5f5,stroke:#333
    style hostDir fill:#f5f5f5,stroke:#333
```

Sources: [README.md:94-109](), [Dockerfile:1-26]()

### Running with Docker Command

The simplest way to run ExpenseOwl with Docker is using the `docker run` command:

```
docker run --rm -d \
--name expenseowl \
-p 8080:8080 \
-v $HOME/expenseowl:/app/data \
tanq16/expenseowl:main
```

This command:
- Creates a container named "expenseowl"
- Maps port 8080 from the container to port 8080 on the host
- Mounts a volume from your home directory to the container's data directory
- Uses the latest image from Docker Hub

Sources: [README.md:98-109](), [Dockerfile:10-26]()

### Docker Compose Setup

For easier management, you can use Docker Compose:

```yaml
services:
  budgetlord:
    image: tanq16/expenseowl:main
    restart: unless-stopped
    ports:
      - 5006:8080
    volumes:
      - /home/user/expenseowl:/app/data
```

Save this to a `docker-compose.yml` file and run:

```
docker-compose up -d
```

This approach is more maintainable for long-term deployment and works well with container management systems like Portainer or Dockge.

Sources: [README.md:111-122]()

### Docker Configuration

The Docker container can be configured using environment variables. Add them to your `docker run` command or Docker Compose file:

```
docker run --rm -d \
--name expenseowl \
-p 8080:8080 \
-v $HOME/expenseowl:/app/data \
-e CURRENCY=eur \
-e EXPENSE_CATEGORIES="Rent,Food,Transport,Fun,Bills" \
tanq16/expenseowl:main
```

For Docker Compose, add an `environment` section:

```yaml
services:
  budgetlord:
    image: tanq16/expenseowl:main
    restart: unless-stopped
    ports:
      - 5006:8080
    volumes:
      - /home/user/expenseowl:/app/data
    environment:
      - CURRENCY=eur
      - EXPENSE_CATEGORIES=Rent,Food,Transport,Fun,Bills
```

Sources: [README.md:193-216]()

## Kubernetes Deployment

For users with Kubernetes clusters, ExpenseOwl can be deployed using the provided Kubernetes manifests.

### Kubernetes Architecture

```mermaid
flowchart TB
    subgraph "Kubernetes Cluster"
        subgraph "ExpenseOwl Namespace"
            ingress["Ingress"]
            service["Service"]
            deployment["Deployment"]
            configMap["ConfigMap"]
            pvc["PVC"]
            
            pod1["Pod 1"]
            pod2["Pod 2 (Optional)"]
        end
    end
    
    ingress --> service
    service --> pod1
    service --> pod2
    deployment --> pod1
    deployment --> pod2
    configMap --> pod1
    configMap --> pod2
    pvc --> pod1
    pvc --> pod2
    
    user["External User"] --> ingress
    
    style ingress fill:#f5f5f5,stroke:#333
    style service fill:#f5f5f5,stroke:#333
    style deployment fill:#f5f5f5,stroke:#333
    style configMap fill:#f5f5f5,stroke:#333
    style pvc fill:#f5f5f5,stroke:#333
    style pod1 fill:#f5f5f5,stroke:#333
    style pod2 fill:#f5f5f5,stroke:#333
    style user fill:#f5f5f5,stroke:#333
```

Sources: [kubernetes/README.md:1-18](), [kubernetes/Expenseowl-configmap.yml:1-9]()

### Kubernetes Resource Components

ExpenseOwl's Kubernetes deployment consists of several key resources:

1. **Namespace**: Isolates ExpenseOwl resources
2. **Deployment**: Manages ExpenseOwl pod lifecycle
3. **Service**: Exposes the application within the cluster
4. **ConfigMap**: Stores configuration data like expense categories and currency
5. **PersistentVolumeClaim (PVC)**: Provides persistent storage for expense data
6. **Ingress**: Exposes the application outside the cluster

### Deployment Instructions

To deploy ExpenseOwl on Kubernetes, apply the provided manifests:

```bash
kubectl apply -f kubernetes/_namespace.yml
kubectl apply -f kubernetes/Expenseowl-Deployment.yml
kubectl apply -f kubernetes/Expenseowl-configmap.yml
kubectl apply -f kubernetes/Expenseowl-svc.yml
kubectl apply -f kubernetes/Expenseowl-pvc.yml
kubectl apply -f kubernetes/Expenseowl-ingress.yml
```

For testing or debugging, you can port-forward directly to a pod:

```bash
kubectl port-forward pod/<pod-name> 8080:8080
```

After deployment, the application should be available at `http://expenseowl.localhost/` (depending on your ingress configuration).

Sources: [kubernetes/README.md:5-17]()

### Kubernetes Configuration

The ConfigMap provided in the Kubernetes manifests configures ExpenseOwl with default expense categories and currency:

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: expenseowl-config
  namespace: expenseowl
data:
  EXPENSE_CATEGORIES: "Food,Groceries,Travel,Rent,Utilities,Money Transfer,Entertainment,Healthcare,Shopping,Other"
  CURRENCY: jpy
```

You can modify this ConfigMap to customize the default configuration.

Sources: [kubernetes/Expenseowl-configmap.yml:1-9]()

## Continuous Deployment with GitHub Actions

ExpenseOwl uses GitHub Actions to automate the build and release process for binaries and Docker images.

```mermaid
flowchart TB
    push["Git Push to main"]
    release["Create GitHub Release"]
    build["Build Binaries"]
    docker["Build Docker Images"]
    publish["Publish Release"]
    
    push --> release
    release --> build
    build --> publish
    release --> docker
    build --> docker
    
    subgraph "Binary Outputs"
        linuxAmd64["Linux AMD64"]
        linuxArm64["Linux ARM64"]
        windowsAmd64["Windows AMD64"] 
        windowsArm64["Windows ARM64"]
        macAmd64["macOS AMD64"]
        macArm64["macOS ARM64"]
    end
    
    build --> linuxAmd64
    build --> linuxArm64
    build --> windowsAmd64
    build --> windowsArm64
    build --> macAmd64
    build --> macArm64
    
    subgraph "Docker Images"
        mainTag["tanq16/expenseowl:main"]
        versionTag["tanq16/expenseowl:v{version}"]
    end
    
    docker --> mainTag
    docker --> versionTag
    
    style push fill:#f5f5f5,stroke:#333
    style release fill:#f5f5f5,stroke:#333
    style build fill:#f5f5f5,stroke:#333
    style docker fill:#f5f5f5,stroke:#333
    style publish fill:#f5f5f5,stroke:#333
```

Sources: [.github/workflows/release.yml:1-113]()

The GitHub Actions workflow:

1. Triggers on push to the main branch
2. Creates a new release with an incremented version number
3. Builds binaries for multiple platforms (Linux, Windows, macOS) and architectures (AMD64, ARM64)
4. Builds multi-architecture Docker images (AMD64, ARM64)
5. Publishes the binaries to GitHub Releases
6. Pushes Docker images to Docker Hub with both latest (`main`) and version-specific tags

This automated process ensures that the latest version of ExpenseOwl is always available for all deployment methods.

Sources: [.github/workflows/release.yml:1-113]()

## Importing/Exporting Data Between Deployments

When migrating between deployment options or upgrading your deployment, you may need to transfer expense data. ExpenseOwl provides import/export functionality through the web interface and API.

### Export Options

From the Settings page, you can export all expense data as:
- CSV format
- JSON format

### Import Options

Similarly, on the Settings page, you can import data from:
- CSV files (must contain name, category, amount, and date columns)
- JSON files (must match ExpenseOwl's data format)

This functionality makes it easy to migrate between deployment options or perform backups.

Sources: [internal/api/import-export.go:18-334]()

## Considerations for Production Deployment

While ExpenseOwl is primarily designed for personal or homelab use, there are some important considerations for production-like environments:

1. **Security**: ExpenseOwl has no built-in authentication. For public-facing deployments, use a reverse proxy with authentication (like Nginx Proxy Manager).

2. **Data Backups**: Regardless of deployment method, implement a backup strategy for the data directory to prevent data loss.

3. **Updates**: Regular updates ensure you have the latest features and security fixes. Docker deployment makes this process simpler with image tagging.

4. **Resource Requirements**: ExpenseOwl has minimal resource requirements:
   - CPU: Very low usage
   - Memory: ~20-50MB
   - Storage: Depends on number of expenses, but typically < 10MB for years of data

Sources: [README.md:154-157]()

## Summary of Deployment Options

| Deployment Method | Best For | Configuration | Data Storage | Update Method |
|-------------------|----------|--------------|--------------|---------------|
| Binary | Personal use, testing | Environment variables | Local directory | Replace binary |
| Docker | Recommended for most users | Environment variables, volume mounts | Docker volume | Update image |
| Kubernetes | Multi-user environments, high availability | ConfigMap, PVC | Persistent Volume | Update deployment |

Choose the deployment option that best suits your environment and technical requirements.

---

