<!-- source: DeepWiki mcp.deepwiki.com · repo Datalux/Osintgram · page 7 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)

</details>



This document details the various methods to deploy and run Osintgram. The tool offers flexible deployment options to accommodate different user preferences and environments. For information about installing and setting up Osintgram, see [Installation and Setup](#2).

## Deployment Options Overview

Osintgram supports three primary deployment methods:

1. **Local Python Installation** - Running directly in a Python environment
2. **Docker Container** - Running in an isolated Docker container
3. **Docker Compose** - Using Docker Compose with Makefile support

The choice of deployment method depends on your specific requirements, environment constraints, and familiarity with the different technologies.

```mermaid
flowchart TD
    User["User"] --> DeploymentOptions["Deployment Options"]
    DeploymentOptions --> LocalPython["Local Python Installation"]
    DeploymentOptions --> DockerContainer["Docker Container"]
    DeploymentOptions --> DockerCompose["Docker Compose with Makefile"]
    
    LocalPython --> VirtualEnv["Python Virtual Environment"]
    VirtualEnv --> PythonRun["Run: python3 main.py <target>"]
    
    DockerContainer --> DockerBuild["Build: docker build -t osintgram ."]
    DockerBuild --> DockerRun["Run: docker run --rm -it osintgram <target>"]
    
    DockerCompose --> ComposeRun["Run: docker-compose run osintgram <target>"]
    DockerCompose --> MakefileRun["Run: make run"]
    
    PythonRun --> OsintgramInstance["Osintgram Instance"]
    DockerRun --> OsintgramInstance
    ComposeRun --> OsintgramInstance
    MakefileRun --> OsintgramInstance
```

Sources: [README.md:57-64](), [README.md:90-96](), [README.md:126-135]()

## 1. Local Python Installation

The local Python installation method involves running Osintgram directly on your machine within a Python environment. This approach offers the most direct access to the code and is ideal for development or customization.

### Prerequisites

- Python 3.x installed
- Git installed (for cloning the repository)

### Deployment Steps

1. Clone the repository
   ```bash
   git clone https://github.com/Datalux/Osintgram.git
   ```

2. Navigate to the directory
   ```bash
   cd Osintgram
   ```

3. Create and activate a virtual environment
   ```bash
   python3 -m venv venv
   
   # On Windows PowerShell
   .\venv\Scripts\activate.ps1
   
   # On Linux/macOS/Git Bash
   source venv/bin/activate
   ```

4. Install dependencies
   ```bash
   pip install -r requirements.txt
   ```

5. Configure credentials
   - Manually edit `config/credentials.ini` with your Instagram username and password
   - OR run the setup command: `make setup` (if make is available)

6. Run the application
   ```bash
   python3 main.py <target_username>
   ```

```mermaid
sequenceDiagram
    participant User
    participant Shell
    participant PythonEnv as "Python Virtual Environment"
    participant Osintgram
    participant Instagram as "Instagram API"
    
    User->>Shell: git clone repository
    User->>Shell: cd Osintgram
    User->>Shell: python3 -m venv venv
    User->>Shell: activate venv
    User->>PythonEnv: pip install -r requirements.txt
    User->>PythonEnv: configure credentials.ini
    User->>PythonEnv: python3 main.py <target>
    PythonEnv->>Osintgram: initialize
    Osintgram->>Instagram: authenticate
    Osintgram->>Osintgram: set target
    User->>Osintgram: enter commands
    Osintgram->>Instagram: API requests
    Instagram->>Osintgram: data responses
    Osintgram->>User: display results
```

Sources: [README.md:57-84]()

## 2. Docker Container Deployment

Running Osintgram in a Docker container provides an isolated environment with all dependencies pre-configured. This approach is ideal for users who want a clean, reproducible environment without affecting their local system.

### Prerequisites

- Docker installed ([Docker installation guide](https://docs.docker.com/get-docker/))
- Credentials configured (in `config/credentials.ini`)

### Deployment Steps

1. Build the Docker image
   ```bash
   docker build -t osintgram .
   ```

2. Run the container
   ```bash
   docker run --rm -it -v "$PWD/output:/home/osintgram/output" osintgram <target>
   ```

### Docker Container Structure

The Osintgram Docker image uses a multi-stage build process to optimize the container size and security:

```mermaid
flowchart TD
    subgraph "Build Stage"
        PythonBuild["Python 3.9.2 Alpine"]
        Wheels["Python Wheels"]
        BuildDeps["Build Dependencies"]
    end
    
    subgraph "Final Container"
        PythonRuntime["Python 3.9.2 Alpine"]
        OsintgramUser["Non-root User: osintgram"]
        AppFiles["Application Files"]
        ConfigDir["Configuration Directory"]
    end
    
    PythonBuild --> BuildDeps
    BuildDeps --> Wheels
    Wheels --> PythonRuntime
    PythonRuntime --> OsintgramUser
    OsintgramUser --> AppFiles
    OsintgramUser --> ConfigDir
    AppFiles --> Entrypoint["Entrypoint: python main.py"]
```

### Docker Run Command Options

| Option | Description |
|--------|-------------|
| `--rm` | Removes the container after execution (prevents clutter) |
| `-i` | Interactive mode (allows input for commands) |
| `-t` | Allocates a pseudo-TTY (enables colored output) |
| `-v "$PWD/output:/home/osintgram/output"` | Mounts local output directory to container |

Sources: [README.md:90-125](), [Dockerfile:1-27]()

## 3. Docker Compose Deployment

Docker Compose provides a streamlined way to define and run the Osintgram container. This method is particularly useful for users who prefer a more declarative approach or want to integrate Osintgram with other services.

### Prerequisites

- Docker installed
- Docker Compose installed ([Docker Compose installation guide](https://docs.docker.com/compose/install/))
- Credentials configured (in `config/credentials.ini`)

### Deployment Steps

1. Run using Docker Compose
   ```bash
   docker-compose run osintgram <target>
   ```

### Using the Makefile

The Osintgram repository provides a Makefile with convenient commands to simplify deployment:

| Command | Description |
|---------|-------------|
| `make setup` | Interactive setup for Instagram credentials |
| `make run` | Builds and runs the container (prompts for target) |
| `make build-run-testing` | Creates a container for development/testing |
| `make cleanup-testing` | Removes the testing container |

```mermaid
flowchart LR
    User["User"] --> Makefile["Makefile Commands"]
    
    Makefile --> Setup["make setup"]
    Makefile --> Run["make run"]
    Makefile --> TestBuild["make build-run-testing"]
    Makefile --> Cleanup["make cleanup-testing"]
    
    Setup --> Credentials["Create credentials.ini"]
    Run --> DockerCompose["docker-compose build & run"]
    TestBuild --> DevContainer["Development Container"]
    Cleanup --> RemoveContainer["Remove Dev Container"]
    
    DockerCompose --> Osintgram["Osintgram Interactive Shell"]
    DevContainer --> Shell["Shell Access for Development"]
```

Sources: [README.md:126-153](), [Makefile:1-40]()

## Deployment Considerations

### Output Directory

All deployment methods save output (photos, text files, JSON files) to the `output` directory. When using Docker or Docker Compose, this directory is mounted from your local filesystem to preserve data after the container stops.

### Credentials Management

Regardless of deployment method, Osintgram requires Instagram credentials to function:

1. Create `config/credentials.ini` manually, or
2. Use `make setup` to generate it interactively

### Resource Consumption

| Deployment Method | Resource Footprint | Isolation | Ease of Use |
|-------------------|-------------------|-----------|-------------|
| Local Python | Minimal | Low | Medium |
| Docker Container | Medium | High | Medium |
| Docker Compose | Medium | High | High |

### Development Workflow

For developers looking to modify Osintgram:

1. Local Python installation offers the most direct access to the code
2. For Docker-based development, use `make build-run-testing` to create a development container
3. Use `make cleanup-testing` to clean up when finished

Sources: [README.md:155-172](), [Makefile:25-40]()

## Troubleshooting

### Common Issues

1. **Container exits immediately**: Ensure you're using the `-it` flags with `docker run` to enable interactive mode
2. **Authentication failures**: Check that your credentials are correctly configured in `config/credentials.ini`
3. **Missing output files**: Verify that the volume mount is correct when using Docker

### Container Access

To access a running container for debugging:

```bash
docker exec -it <container_id> /bin/sh
```

Sources: [README.md:51-55]()

---

