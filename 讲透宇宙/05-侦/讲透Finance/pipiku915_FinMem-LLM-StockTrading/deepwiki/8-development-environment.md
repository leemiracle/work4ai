<!-- source: DeepWiki mcp.deepwiki.com · repo pipiku915/FinMem-LLM-StockTrading · page 8 Development Environment · fetched 2026-11-12 -->

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [poetry.lock](poetry.lock)

</details>



This document describes the development environment for the FinMem-LLM-StockTrading system. The environment provides a containerized setup that ensures all developers work with the same tools and dependencies, reducing configuration issues and simplifying collaboration.

For information on running simulations within this environment, see [Running Simulations](#9.1). For details on dependency management, see [Dependencies](#8.2).

## Docker Container Configuration

The FinMem-LLM-StockTrading project uses Docker to create a consistent development environment. The development container configuration is defined in `.devcontainer/Dockerfile`.

### Docker Container Architecture

```mermaid
graph TD
    A["Development Container"] --> B["Python 3.10.13"]
    A --> C["Google Cloud CLI"]
    A --> D["Python Dependencies"]
    A --> E["Workspace Setup"]
    
    B --> F["Base Image: python:3.10.13-bookworm"]
    C --> G["Cloud Integration"]
    D --> H["requirements.txt"]
    E --> I["/workspace/ofcourseistillloveyou"]
```

The Docker container includes:

- Python 3.10.13 (based on Debian Bookworm)
- Google Cloud CLI for cloud service integration
- Python dependencies installed from requirements.txt
- Configured workspace directory

Sources: [.devcontainer/Dockerfile:1-13]()

### Container Setup

The Dockerfile installs the necessary system packages, Google Cloud CLI, and Python dependencies:

```
FROM python:3.10.13-bookworm
USER root
ARG DEBIAN_FRONTEND=noninteractive
RUN DEBIAN_FRONTEND=noninteractive \
    && apt-get update \ 
    && apt-get install -y apt-transport-https ca-certificates gnupg curl sudo
# Google Cloud CLI installation
RUN curl https://packages.cloud.google.com/apt/doc/apt-key.gpg | sudo gpg --dearmor -o /usr/share/keyrings/cloud.google.gpg
RUN echo "deb [signed-by=/usr/share/keyrings/cloud.google.gpg] https://packages.cloud.google.com/apt cloud-sdk main" | sudo tee -a /etc/apt/sources.list.d/google-cloud-sdk.list
RUN apt-get update && sudo apt-get install google-cloud-cli
# Python dependencies
COPY .devcontainer/requirements.txt /workspace/ofcourseistillloveyou/requirements.txt
WORKDIR /workspace/ofcourseistillloveyou
RUN pip install -r requirements.txt
```

This setup ensures all developers have access to identical development environments with all required tools pre-installed.

Sources: [.devcontainer/Dockerfile:1-13]()

## Development Tools and Integration

The development environment includes several tools to facilitate efficient development:

```mermaid
graph TD
    A["Development Tools"] --> B["VS Code Extensions"]
    A --> C["Docker Container"]
    A --> D["Poetry Dependency Management"]
    A --> E["Gitpod Integration"]
    
    B --> F["Remote Development"]
    C --> G["Consistent Environment"]
    D --> H["Dependency Tracking"]
    E --> I["Cloud Development"]
    
    F --> J["Local Container Development"]
    I --> K["Browser-based Development"]
```

### VS Code Integration

The project supports development in Visual Studio Code using the Remote - Containers extension. This allows developers to work directly within the Docker container while using VS Code's full feature set.

### Gitpod Support

Based on the system architecture diagrams, the project includes Gitpod integration. Gitpod provides a cloud-based development environment accessible through a web browser, allowing development without local setup.

## Dependency Management

The FinMem-LLM-StockTrading system uses Poetry for dependency management, providing several advantages:

```mermaid
graph TD
    A["Poetry Dependency Management"] --> B["pyproject.toml"]
    A --> C["poetry.lock"]
    
    B --> D["Dependency Specifications"]
    B --> E["Project Metadata"]
    
    C --> F["Locked Versions"]
    C --> G["Deterministic Builds"]
    
    H["Poetry Commands"] --> I["poetry install"]
    H --> J["poetry add"]
    H --> K["poetry update"]
    H --> L["poetry remove"]
```

Poetry manages dependencies through:
- `pyproject.toml`: Defines project metadata and dependencies
- `poetry.lock`: Locks all dependencies to specific versions for reproducibility

For more detailed information on dependency management, see [Dependencies](#8.2).

## Setting Up the Development Environment

### Local Development Setup

To set up the local development environment:

1. Install Docker on your system
2. Clone the repository:
   ```bash
   git clone https://github.com/pipiku915/FinMem-LLM-StockTrading.git
   cd FinMem-LLM-StockTrading
   ```
3. Build and run the Docker container:
   ```bash
   docker build -f .devcontainer/Dockerfile -t finmem-dev .
   docker run -it --rm -v $(pwd):/workspace/ofcourseistillloveyou finmem-dev
   ```

### VS Code Setup

If using VS Code with the Remote - Containers extension:

1. Open the repository folder in VS Code
2. When prompted, select "Reopen in Container"
3. VS Code will build and start the container automatically

### Gitpod Setup

To use Gitpod for development:

1. Open the repository in Gitpod by prefixing the GitHub URL with `gitpod.io/#`
2. The development environment will be automatically set up based on the `.gitpod.yml` configuration

Sources: [.devcontainer/Dockerfile:1-13]()

## Development and Deployment Infrastructure

The complete development and deployment infrastructure includes components for environment setup, dependency management, and state management:

```mermaid
graph TD
    A["Development Environment"] --> B["Docker Container"]
    B --> C["Python 3.10"]
    B --> D["Google Cloud CLI"]
    
    A --> E["VS Code Extensions"]
    
    F["Dependency Management"] --> G["Poetry"]
    G --> H["poetry.lock"]
    
    I["Gitpod Integration"] --> J[".gitpod.yml"]
    J --> B
    J --> E
    
    K["Checkpoint System"] --> L["Save Agent State"]
    K --> M["Save Environment State"]
    K --> N["Resume Training/Testing"]
```

The checkpoint system allows saving and restoring simulation states, facilitating incremental development and testing.

Sources: [.devcontainer/Dockerfile:1-13]()

## Using the Development Environment

Once the development environment is set up, you can:

1. Run simulations using the `run.py` script (see [Running Simulations](#9.1))
2. Use the checkpoint system to save and resume simulation states (see [Checkpointing](#9.2))
3. Manage dependencies using Poetry (see [Dependencies](#8.2))

The containerized environment ensures consistent behavior across different development machines and simplifies the setup process for new contributors.

## Development Workflow

A typical development workflow involves:

1. Setting up the development environment as described above
2. Making code changes in your preferred editor (VS Code or Gitpod)
3. Testing changes by running simulations
4. Using the checkpoint system to save progress and compare results

This workflow ensures that all development occurs in a controlled, reproducible environment that matches what other developers are using.

---

