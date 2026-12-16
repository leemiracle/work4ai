<!-- source: DeepWiki mcp.deepwiki.com · repo Pithus/bazaar · page 6 Infrastructure & Deployment · fetched 2026-11-16 -->

# Infrastructure & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)

</details>



This page provides a high-level overview of Pithus's containerized deployment architecture, encompassing both local development and production environments, as well as the continuous integration and deployment (CI/CD) pipeline. The system leverages Docker Compose for defining and running multi-container applications, orchestrating services such as Django, PostgreSQL, Minio, Redis, Elasticsearch, MobSF, and Traefik. The CI/CD pipeline automates code quality checks and Docker image builds, ensuring consistent and reliable deployments.

For detailed information on specific configurations and setups, refer to the linked child pages.

## Local Development Environment

The local development environment for Pithus is configured using Docker Compose, allowing developers to run the entire application stack on their local machines. This setup is defined in the `local.yml` file and includes services for the Django application, PostgreSQL database, Minio object storage, Redis for caching and task queuing, Elasticsearch for data indexing, and MobSF for static analysis. The Django application runs within a Docker container built from `compose/local/django/Dockerfile` [compose/local/django/Dockerfile:1-28](). Django-Q workers are also configured to handle asynchronous tasks. Environment variables for local development are managed through `.envs/.local/` files. A `Makefile` provides convenient commands for common development tasks.

For a comprehensive guide to setting up and using the local development environment, see [Local Development Environment](#6.1).

Sources:
- [compose/local/django/Dockerfile]()
- [Makefile]()
- [local.yml]()
- [.envs/.local/]()

## Production Deployment

The production deployment of Pithus is also containerized using Docker Compose, optimized for a robust and scalable environment. This setup is defined in the `production.yml` file. It includes dedicated Dockerfiles for the core Django application (`pithus-core`), the PostgreSQL database (`pithus-db`) which includes maintenance scripts, and the Traefik reverse proxy (`pithus-web`). Traefik handles incoming requests, routing them to the appropriate services and managing TLS certificates for secure communication. The production environment also integrates Prometheus for monitoring.

For an in-depth explanation of the production deployment architecture and configuration, see [Production Deployment](#6.2).

Sources:
- [compose/production/django/Dockerfile]()
- [compose/production/postgres/Dockerfile]()
- [compose/production/traefik/Dockerfile]()
- [production.yml]()

## CI/CD Pipeline

Pithus utilizes a GitHub Actions workflow for its CI/CD pipeline, defined in `.github/workflows/ci.yml` [.github/workflows/ci.yml:1-145](). This pipeline automates several critical steps, including code quality checks, Docker image building, and pushing images to the GitHub Package Registry. The `flake8` job performs linting to ensure code style and quality [.github/workflows/ci.yml:19-38](). Separate jobs (`push-core`, `push-db`, `push-web`) are responsible for building and pushing Docker images for the `pithus-core`, `pithus-db`, and `pithus-web` services, respectively [.github/workflows/ci.yml:50-81](), [.github/workflows/ci.yml:83-112](), [.github/workflows/ci.yml:114-145](). The image tagging strategy ensures proper versioning, and GitHub Package Registry authentication is handled securely. Dependabot is configured to automatically update dependencies [.github/dependabot.yml:1-8]().

For a detailed breakdown of the CI/CD workflow and its components, see [CI/CD Pipeline](#6.3).

Sources:
- [.github/workflows/ci.yml]()
- [.github/dependabot.yml]()

### Diagram: CI/CD Workflow Overview
```mermaid
graph TD
    A[Code Push/PR to master] --> B{GitHub Actions Trigger};

    subgraph "GitHub Actions Workflow (.github/workflows/ci.yml)"
        B --> C[flake8 Linting];
        C --> D{Build Docker Images};
        D --> D1[Build pithus-core (compose/production/django/Dockerfile)];
        D --> D2[Build pithus-db (compose/production/postgres/Dockerfile)];
        D --> D3[Build pithus-web (compose/production/traefik/Dockerfile)];
        D1 --> E[Push pithus-core to GitHub Package Registry];
        D2 --> F[Push pithus-db to GitHub Package Registry];
        D3 --> G[Push pithus-web to GitHub Package Registry];
    end

    E --> H[Deployment Trigger (Manual/Automated)];
    F --> H;
    G --> H;
    H --> I[Production Environment];

    subgraph "Dependency Management"
        J[Dependabot (.github/dependabot.yml)] --> K[Automated Dependency Updates];
        K --> A;
    end
```
Sources:
- [.github/workflows/ci.yml:1-145]()
- [.github/dependabot.yml:1-8]()
- [compose/production/django/Dockerfile]()
- [compose/production/postgres/Dockerfile]()
- [compose/production/traefik/Dockerfile]()

### Diagram: Core Service Topology
```mermaid
graph TD
    subgraph "Pithus Application Stack"
        A[Traefik "pithus-web"] --> B[Django "pithus-core"];
        B --> C[PostgreSQL "pithus-db"];
        B --> D[Minio "pithus-minio"];
        B --> E[Redis "pithus-redis"];
        B --> F[Elasticsearch "pithus-elasticsearch"];
        B --> G[MobSF "pithus-mobsf"];
        B -- "Async Tasks" --> E;
    end

    subgraph "External Access"
        H[User/Client] --> A;
    end

    subgraph "Monitoring"
        B -- "Metrics" --> I[Prometheus];
    end
```
Sources:
- [local.yml]()
- [production.yml]()

---

