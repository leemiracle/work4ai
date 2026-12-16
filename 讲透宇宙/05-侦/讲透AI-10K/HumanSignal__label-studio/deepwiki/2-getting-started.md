<!-- source: DeepWiki mcp.deepwiki.com · repo HumanSignal/label-studio · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/source/guide/FAQ.md](docs/source/guide/FAQ.md)
- [docs/source/guide/active_learning.md](docs/source/guide/active_learning.md)
- [docs/source/guide/export.md](docs/source/guide/export.md)
- [docs/source/guide/frontend.md](docs/source/guide/frontend.md)
- [docs/source/guide/frontend_reference.md](docs/source/guide/frontend_reference.md)
- [docs/source/guide/index.md](docs/source/guide/index.md)
- [docs/source/guide/install.md](docs/source/guide/install.md)
- [docs/source/guide/labeling.md](docs/source/guide/labeling.md)
- [docs/source/guide/ml.md](docs/source/guide/ml.md)
- [docs/source/guide/ml_create.md](docs/source/guide/ml_create.md)
- [docs/source/guide/predictions.md](docs/source/guide/predictions.md)
- [docs/source/guide/project_settings.md](docs/source/guide/project_settings.md)
- [docs/source/guide/setup.md](docs/source/guide/setup.md)
- [docs/source/guide/signup.md](docs/source/guide/signup.md)
- [docs/source/guide/start.md](docs/source/guide/start.md)
- [docs/source/guide/storage.md](docs/source/guide/storage.md)
- [docs/source/guide/tasks.md](docs/source/guide/tasks.md)
- [images/logo.png](images/logo.png)

</details>



This document provides a high-level overview to guide users through the initial setup and basic usage of Label Studio. It covers installation methods, starting the server, essential configuration and settings, and the first steps to start labeling data.

For detailed, step-by-step technical instructions, please refer to the child pages linked throughout this guide.

---

## Installation Options

Label Studio supports multiple installation methods designed to fit different workflows and environments:

- **Pip installation:** Easily install Label Studio in a Python virtual environment or system Python for lightweight or local setups.
- **Docker installation:** Run Label Studio inside a Docker container for isolated and reproducible deployments.
- **Docker Compose:** Deploy a production-ready stack including Label Studio, PostgreSQL, and Nginx reverse proxy with a single command.
- **Source installation:** Clone and run the source code directly, suitable for development or customization.
- **Other methods:** Homebrew (macOS/Linux), Anaconda environments, and cloud platform one-click deployment buttons.

All methods require Python 3.8+ (for pip and source installs) or Docker (for containerized installs). It is recommended to use virtual environments to avoid dependency conflicts for Python installations.

Please see the child page [Installation Options](#2.1) for comprehensive instructions and examples for each method.

---

### Installation Flow Diagram

```mermaid
flowchart TD
    Start["User chooses installation method"]
    
    Start --> Pip["pip install"]
    Start --> Docker["Docker image"]
    Start --> Compose["Docker Compose"]
    Start --> Source["From source"]
    
    Pip --> PipSteps["1. Create venv<br/>2. pip install label-studio<br/>3. label-studio start"]
    Docker --> DockerSteps["1. docker pull heartexlabs/label-studio<br/>2. docker run with volume mount<br/>3. Access :8080"]
    Compose --> ComposeSteps["1. docker-compose up<br/>2. PostgreSQL + Nginx included<br/>3. Access :80"]
    Source --> SourceSteps["1. git clone<br/>2. poetry install<br/>3. manage.py migrate<br/>4. manage.py runserver"]
    
    PipSteps --> DB1["SQLite (label_studio.sqlite3)"]
    DockerSteps --> DB2["SQLite in container"]
    ComposeSteps --> DB3["PostgreSQL service"]
    SourceSteps --> DB4["SQLite (development)"]
    
    DB1 --> Running["Label Studio running"]
    DB2 --> Running
    DB3 --> Running
    DB4 --> Running
    
    Running --> FirstAccess["Open browser to localhost:8080"]
    FirstAccess --> CreateAccount["Create first user account"]
```

**Sources:** [README.md:24-132](), [docs/source/guide/install.md:12-210](), [docker-compose.yml:1-67]()

---

## Starting the Server

After installing Label Studio, start the server to begin using the platform. There are two common methods:

- Using the `label-studio` CLI command (pip or Docker installs)
- Using Django's development server command `manage.py runserver` (source installation)

### Basic Usage

```bash
# Start Label Studio server (default localhost:8080)
label-studio

# Or start server and initialize a project
label-studio start <project_name> --init
```

On startup, Label Studio:

- Reads configuration from CLI arguments and environment variables
- Runs database migrations if needed
- Ensures at least one user account exists (creating default user if necessary)
- Launches the web server listening on specified host/port

### Common Command Line Options

| Argument           | Environment Variable          | Default                   | Description                                   |
|--------------------|------------------------------|---------------------------|-----------------------------------------------|
| `-p`, `--port`     | `LABEL_STUDIO_PORT`           | `8080`                    | Port for the HTTP web server                   |
| `--host`           | `LABEL_STUDIO_HOST`           | `''` (all interfaces)     | Hostname or IP for server binding              |
| `-db`, `--database`| `LABEL_STUDIO_DATABASE`       | `label_studio.sqlite3`    | Path or connection string to database          |
| `--data-dir`       | `LABEL_STUDIO_BASE_DATA_DIR`  | OS-specific               | Base directory to store application data       |
| `--username`       | `LABEL_STUDIO_USERNAME`       | `default_user@localhost`  | Email for initial user account                  |
| `--password`       | `LABEL_STUDIO_PASSWORD`       | None                      | Password for initial user account               |

See full options listing in [docs/source/guide/start.md](start.md).

### Environment Variable Configuration

Label Studio supports environment variables mirroring CLI arguments for easier deployment configuration. These are commonly set in `.env` files for Docker or system environment variables.

### User Account Creation

On first run, Label Studio checks if any users exist:

- If none, creates default user automatically if username and password are provided via CLI or environment.
- If no credentials found and not in quiet mode, prompts interactively for username/password.
- User management logic is implemented in the `_create_user` function executed during server startup.

### Server Startup Sequence Diagram

```mermaid
sequenceDiagram
    participant User
    participant Server as "label_studio/server.py"
    participant DB as "Database (SQLite/Postgres)"
    participant App as "Django Application"

    User->>Server: label-studio start
    Server->>Server: _setup_env()
    Server->>Server: _apply_database_migrations()
    Server->>DB: Check if DB is synchronized
    DB-->>Server: False (on first run)
    Server->>DB: Run Django migrations
    Server->>Server: _create_user()
    Server->>DB: User.objects.create_user()
    Server->>App: _app_run(host, port)
    App->>User: Listening on http://localhost:8080
```

**Sources:** [label_studio/server.py:1-182](), [docs/source/guide/start.md:12-62](), [docs/source/guide/install.md:51-57]()

---

## Configuration and Settings Overview

Label Studio's behavior can be customized and configured via CLI, environment variables, or configuration files. Key configurable areas include:

### Database Configuration

- SQLite is the default database engine for local or single-user deployments.
- For production, PostgreSQL is recommended and configured via environment variables, especially in Docker Compose deployments.
- Connection details and file paths can be set with the `--database` CLI option or `LABEL_STUDIO_DATABASE` env var.
- SQLite stability fixes for Windows with Python 3.6–3.8 are applied automatically.

### Data Directory

- Application data such as database files, uploaded media, exports, and logs are stored under a base data directory.
- The base directory is set via `--data-dir` or `LABEL_STUDIO_BASE_DATA_DIR`. It defaults to OS-specific locations if not set.
- Within this directory, Label Studio manages:

  - `label_studio.sqlite3` or other DB files
  - `media/upload/` for user-uploaded files
  - `export/` for annotation snapshot exports

### Host and Port

- The server binds to a host and port specified via CLI or environment.
- The host setting is important for correct URL generation, especially when resolving cloud storage URIs (e.g., s3:// links) into HTTP URLs accessible by browsers.
- Default host is empty string `''` to bind to all IPv4 interfaces.

### Summary Diagram of Startup Flow with Config

```mermaid
graph LR
    Start["Execute label-studio start command"] --> SetupEnv["_setup_env() reads CLI/env variables"]
    SetupEnv --> MigrateDB["_apply_database_migrations()"]
    MigrateDB --> DBCheck["Check if DB synchronized"]
    DBCheck -- No --> RunMigrate["Run django migrate commands"]
    DBCheck -- Yes --> SkipMigrate["Skip migration"]
    RunMigrate --> CreateUser["_create_user() creates initial users if none"]
    SkipMigrate --> CreateUser
    CreateUser --> AppRun["_app_run() starts Django app"]
    AppRun --> Ready["Server listens on HOST:PORT"]
```

---

## Quick Start Checklist

1. **Install** Label Studio using your preferred method: pip, Docker, or Docker Compose. See [Installation Options](#2.1).
2. **Start the Server** using the `label-studio` CLI or `manage.py runserver` for source installs. See [Starting the Server](#2.2).
3. **Access Web UI** by opening `http://localhost:8080` (or the host/port you set).
4. **Create your User Account** — either via prompt on first run or via environment variables.
5. **Create a Project** through the UI or API and configure your labeling interface with templates or custom XML configs.
6. **Import Data** into your project from local files, URLs, or integrated cloud storage. See [Importing Data](#5.1).
7. **Start Labeling** interactively using the web interface or programmatically via the API.

This checklist helps move from installation to productive annotation workflows.

---

**Sources:**  
- [README.md:24-132]()  
- [docs/source/guide/install.md:12-210]()  
- [docs/source/guide/start.md:12-62]()  
- [label_studio/server.py:1-182]()  
- [docker-compose.yml:1-67]()  
- [docs/source/guide/tasks.md:1-18]()  
- [docs/source/guide/labeling.md:1-19]()  
- [docs/source/guide/storage.md:50-54]()

---

