<!-- source: DeepWiki mcp.deepwiki.com · repo CryptoSignal/Crypto-Signal · page 7 Development & Deployment · fetched 2026-11-12 -->

# Development & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [app/requirements-step-1.txt](app/requirements-step-1.txt)
- [app/requirements-step-2.txt](app/requirements-step-2.txt)
- [docker-compose.dev.yml](docker-compose.dev.yml)
- [docker-compose.yml](docker-compose.yml)
- [lib/ta-lib-0.4.0-src.tar.gz](lib/ta-lib-0.4.0-src.tar.gz)

</details>



This page provides comprehensive information for developers working with or deploying the CryptoSignal application. We'll cover setting up a development environment, building the application, deployment options, and debugging techniques. For information about the configuration system and options, see [Configuration System](#2).

## Development State

CryptoSignal is currently in a Beta development state. This means that while the code is generally stable, documentation may sometimes lag behind the latest features and changes.

Sources: [README.md:3-3]()

## Development Environment Setup

### Requirements

To develop and deploy CryptoSignal, you need:

- Docker CE (Community Edition)
- Git
- A text editor or IDE
- Python 3.6+ (if developing outside Docker)

### Development Workflow

```mermaid
flowchart TD
    A["Git Repository"] --> B["Configure config.yml"]
    B --> C["Development Mode"]
    C --> D["Code Changes"]
    D --> E["Testing"]
    E --> F["Build Docker Image"]
    F --> G["Deploy"]
    
    E -->|"Issues Found"| D
    
    subgraph "Local Development"
        C
        D
        E
    end
    
    subgraph "Deployment"
        F
        G
    end
```

### Setting Up Development Environment

CryptoSignal provides a Docker-based development environment that allows you to make code changes without rebuilding the Docker image.

1. Clone the repository
2. Create a `config.yml` file in the root directory
3. Use the development Docker Compose file:

```bash
docker-compose -f docker-compose.dev.yml up
```

The development Docker Compose file mounts your local `./app` directory into the container, allowing you to make code changes that are immediately reflected in the running application.

Sources: [docker-compose.dev.yml:1-9](), [README.md:38-48]()

## Building the Application

### Docker Build Process

CryptoSignal uses Docker for both development and deployment. The build process is defined in the `Dockerfile`.

```mermaid
flowchart TD
    A["Python 3.6 Base Image"] --> B["Install TA-Lib"]
    B --> C["Add Application Code"]
    C --> D["Install Python Dependencies"]
    D --> E["Set Entrypoint to app.py"]
    
    subgraph "Dependencies Installation"
        F["requirements-step-1.txt (NumPy, Cython)"]
        G["requirements-step-2.txt (TA-Lib, ccxt, etc.)"]
    end
    
    F --> D
    G --> D
```

The Docker build process:

1. Starts with a Python 3.6 base image
2. Installs TA-lib (required for technical analysis)
3. Adds the application code to the `/app` directory
4. Installs Python dependencies in two sequential steps:
   - First from `requirements-step-1.txt` (core dependencies like NumPy)
   - Then from `requirements-step-2.txt` (remaining dependencies)
5. Sets the entrypoint to `app.py`

This two-step dependency installation is necessary because pip doesn't install requirements sequentially, and some packages have specific installation order requirements.

### Using the Makefile

The repository includes a `Makefile` to simplify Docker operations:

| Command | Description |
|---------|-------------|
| `make build` | Builds the Docker image and tags it with the current Git branch name |
| `make run` | Runs the application with your local config.yml mounted |

Example usage:
```bash
make build  # Build the Docker image
make run    # Run the application
```

Sources: [Dockerfile:1-22](), [Makefile:1-12]()

## Docker Environment Architecture

The following diagram illustrates the Docker container environment for CryptoSignal:

```mermaid
flowchart TD
    A["Local config.yml"] --> |"Mount"| C["CryptoSignal Container"]
    C --> D["app/ Directory"]
    D --> G["app.py (Entry Point)"]
    
    C --> E["TA-Lib 0.4.0"]
    C --> F["Python Dependencies"]
    
    F --> F1["ccxt (Exchange API)"]
    F --> F2["TA-lib (Technical Analysis)"]
    F --> F3["structlog (Logging)"]
    F --> F4["pandas (Data Processing)"]
    F --> F5["Notification Libraries"]
    
    subgraph "Container Environment"
        D
        E
        F
        G
    end
```

Sources: [Dockerfile:1-22](), [app/requirements-step-1.txt:1-3](), [app/requirements-step-2.txt:1-17]()

## Deployment Options

### Simple Docker Deployment

The most straightforward way to deploy CryptoSignal is using Docker directly:

```bash
# Pull the latest image
docker pull shadowreaver/crypto-signal:master

# Run the application
docker run --rm -v $PWD/config.yml:/app/config.yml shadowreaver/crypto-signal:master
```

### Docker Compose Deployment

For a more managed deployment, you can use Docker Compose:

```bash
# Using the provided docker-compose.yml
docker-compose up
```

The docker-compose.yml file defines a simple service setup that:
- Uses the shadowreaver/crypto-signal:master image
- Mounts your local config.yml file into the container

```mermaid
flowchart TD
    A["docker-compose.yml"] --> B["Docker Compose"]
    B --> C["CryptoSignal Container"]
    D["Local config.yml"] --> |"Mount"| C
    C --> E["app.py Process"]
```

Sources: [docker-compose.yml:1-8](), [README.md:38-48]()

## Dependency Management

CryptoSignal's dependencies are managed through two requirement files:

### Core Dependencies (requirements-step-1.txt)

```
numpy==1.14.0
Cython==0.28.2
```

These are installed first as they are prerequisites for other packages.

### Application Dependencies (requirements-step-2.txt)

The main application dependencies include:

| Category | Dependencies |
|----------|-------------|
| Exchange Integration | ccxt==1.13.26 |
| Technical Analysis | TA-lib==0.4.15, tulipy==0.2.1, stockstats==0.2.0 |
| Data Processing | pandas==0.22.0 |
| Notifications | twilio==6.6.3, slackweb==1.0.5, python-telegram-bot==10.0.1, webcord==0.2 |
| Logging | structlog==17.2.0, python-json-logger==0.1.8 |
| Utilities | tabulate==0.8.2, tenacity==4.8.0, jinja2==2.10, requests==2.18.4, PyYAML==3.12 |

Sources: [app/requirements-step-1.txt:1-3](), [app/requirements-step-2.txt:1-17](), [Dockerfile:16-20]()

## Logging & Debugging

CryptoSignal uses `structlog` and `python-json-logger` for structured logging that is easy to parse and analyze.

### Debugging Process

```mermaid
flowchart TD
    A["Run CryptoSignal Container"] --> B["Check Container Logs"]
    B --> C{"Issues?"}
    C -->|"Yes"| D["Examine Error Messages"]
    C -->|"No"| E["Review Analysis Results"]
    
    D --> F["Update Configuration/Code"]
    F --> A
    
    E --> G["Validate Results"]
    G --> H{"Expected Results?"}
    H -->|"No"| F
    H -->|"Yes"| I["Success"]
```

### Accessing Logs

To view the application logs when running in Docker:

```bash
# For direct Docker execution
docker logs <container_id>

# For Docker Compose
docker-compose logs
```

### Development Debugging Techniques

1. **Live Code Changes**: Use the development Docker Compose file to mount your local code into the container, allowing you to add debug statements and see changes immediately.

2. **Container Shell Access**: Access the running container to explore the environment:
   ```bash
   docker exec -it <container_id> /bin/bash
   ```

3. **Environment Inspection**: Examine the installed dependencies and configuration:
   ```bash
   # Inside the container
   pip list
   ls -la /app
   ```

Sources: [app/requirements-step-2.txt:3-4](), [docker-compose.dev.yml:1-9]()

## Feature Development

CryptoSignal is designed with modularity in mind, making it easy to extend with new features:

```mermaid
flowchart TD
    A["app.py (Entry Point)"] --> B["Behaviour System"]
    B --> C["Exchange Interface"]
    B --> D["Strategy Analyzer"]
    D --> E["Technical Indicators"]
    D --> F["Informants"]
    D --> G["Crossovers"]
    B --> H["Notifier"]
    
    subgraph "Extension Points"
        E
        F
        G
        H
    end
```

When developing new features, focus on these modular extension points:
- Adding new technical indicators
- Implementing new informants
- Creating custom crossover strategies
- Adding notification channels

Sources: [README.md:12-33]()

---

