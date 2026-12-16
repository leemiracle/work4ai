<!-- source: DeepWiki mcp.deepwiki.com · repo Datalux/Osintgram · page 2 Installation and Setup · fetched 2026-11-19 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [docker_reqs.txt](docker_reqs.txt)
- [requirements.txt](requirements.txt)

</details>



This document details the various methods for installing and configuring Osintgram on your system. Osintgram can be deployed through three primary methods: local Python installation, Docker containers, or Docker Compose. Each method has specific prerequisites and setup procedures that will be covered in detail.

For information about using Osintgram's commands after installation, see [Features and Commands](#5).

## Prerequisites

Before installing Osintgram, ensure you meet these general requirements:

- Python 3.9+ (for local installation)
- Docker (for container-based installation)
- Docker Compose (for Makefile-assisted installation)
- Instagram account credentials (required for all installation methods)
- Internet connection

## Installation Methods Overview

Osintgram offers three installation approaches, each suited to different environments and user preferences:

```mermaid
flowchart TD
    Start["Choose Installation Method"]
    Python["Local Python Installation"]
    Docker["Docker Container"]
    DockerCompose["Docker Compose with Makefile"]
    
    Start --> Python
    Start --> Docker
    Start --> DockerCompose
    
    Python --> PythonSteps["1. Clone repo
    2. Create virtual environment
    3. Install dependencies
    4. Configure credentials"]
    
    Docker --> DockerSteps["1. Clone repo
    2. Build Docker image
    3. Run container
    4. Mount volume for output"]
    
    DockerCompose --> ComposeSteps["1. Clone repo
    2. Run 'make setup'
    3. Run 'make run'"]
    
    PythonSteps --> Usage["Osintgram
    Ready for Use"]
    DockerSteps --> Usage
    ComposeSteps --> Usage
```

Sources: [README.md:57-172](). [Dockerfile:1-27](). [Makefile:1-40]()

## Method 1: Local Python Installation

This method involves installing Osintgram directly on your system using Python.

### Steps:

1. **Clone the repository**
   ```bash
   git clone https://github.com/Datalux/Osintgram.git
   cd Osintgram
   ```

2. **Create a virtual environment**
   ```bash
   python3 -m venv venv
   ```

3. **Activate the virtual environment**
   - On Windows (PowerShell): `.\venv\Scripts\activate.ps1`
   - On Linux/macOS/Git Bash: `source venv/bin/activate`

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Configure credentials**
   Create or edit `config/credentials.ini` with your Instagram login details:
   ```ini
   [Credentials]
   username = your_instagram_username
   password = your_instagram_password
   ```

6. **Run Osintgram**
   - Interactive mode: `python3 main.py <target_username>`
   - Direct command execution: `python3 main.py <target_username> --command <command_name>`

Sources: [README.md:57-85](). [requirements.txt:1-7]()

## Method 2: Docker Installation

Using Docker provides an isolated environment to run Osintgram without affecting your local system.

### Steps:

1. **Clone the repository** (if you haven't already)
   ```bash
   git clone https://github.com/Datalux/Osintgram.git
   cd Osintgram
   ```

2. **Configure credentials**
   Create or edit `config/credentials.ini` with your Instagram login details.

3. **Build the Docker image**
   ```bash
   docker build -t osintgram .
   ```

4. **Run the container**
   ```bash
   docker run --rm -it -v "$PWD/output:/home/osintgram/output" osintgram <target_username>
   ```

### Key Docker Run Options:

| Option | Purpose |
|--------|---------|
| `--rm` | Removes the container after execution to prevent clutter |
| `-i` | Enables interactive mode for command input |
| `-t` | Allocates a pseudo-TTY for colored output |
| `-v "$PWD/output:/home/osintgram/output"` | Mounts the local output directory to the container |

Sources: [README.md:90-125](). [Dockerfile:1-27]()

## Method 3: Docker Compose with Makefile

This method simplifies the Docker setup process using Docker Compose and make commands.

```mermaid
flowchart TD
    Start["Docker Compose Setup"]
    Setup["make setup"]
    Run["make run"]
    Dev["make build-run-testing"]
    Clean["make cleanup-testing"]
    
    Start --> Setup
    Setup --> Run
    
    subgraph "Development Workflow"
        Setup --> Dev
        Dev --> Clean
    end
    
    Run --> Usage["Osintgram Running"]
    Clean --> Done["Container Removed"]
```

### Steps:

1. **Clone the repository** (if you haven't already)
   ```bash
   git clone https://github.com/Datalux/Osintgram.git
   cd Osintgram
   ```

2. **Run the setup command** to configure credentials
   ```bash
   make setup
   ```
   This will prompt you for your Instagram username and password.

3. **Run Osintgram**
   ```bash
   make run
   ```
   This will build the Docker container, prompt for a target username, and run Osintgram.

### Additional Makefile Commands:

| Command | Description |
|---------|-------------|
| `make setup` | Interactive setup for Instagram credentials |
| `make run` | Builds and runs Osintgram in a container |
| `make build-run-testing` | Builds and runs a container for development/testing |
| `make cleanup-testing` | Removes the testing container |

Sources: [README.md:126-153](). [Makefile:1-40]()

## Configuration Details

Regardless of installation method, Osintgram requires proper configuration to function correctly.

### Credential Configuration

The `config/credentials.ini` file stores your Instagram login information:

```ini
[Credentials]
username = your_instagram_username
password = your_instagram_password
```

### Output Configuration

Osintgram creates an `output` directory to store downloaded media and data files. When using Docker, this directory is mounted to the container using volume mapping.

```mermaid
flowchart LR
    Config["Configuration Files"]
    Creds["credentials.ini"]
    Settings["settings.json"]
    
    User["User Input"]
    
    Osintgram["Osintgram Core"]
    
    Output["Output Directory"]
    Media["Downloaded Media"]
    Data["Data Files"]
    
    Config --> Creds
    Config --> Settings
    
    Creds --> Osintgram
    Settings --> Osintgram
    User --> Osintgram
    
    Osintgram --> Output
    Output --> Media
    Output --> Data
```

Sources: [README.md:77-79](). [Dockerfile:22-24]()

## Troubleshooting Common Installation Issues

### Virtual Environment Issues
If you have trouble with the virtual environment:
- Ensure you have Python 3.9+ installed
- Try creating the virtual environment with `python -m venv venv` instead of `python3`
- On Windows, you may need to run `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser` before activating

### Docker Issues
- Ensure Docker is properly installed and running with `docker --version`
- If you get permission errors, you may need to run Docker commands with `sudo` or add your user to the Docker group

### Instagram Authentication Issues
- Ensure your credentials are correct in `config/credentials.ini`
- Instagram may sometimes require additional verification steps when logging in from a new device

## Version Control and Updates

To update Osintgram to the latest stable version:

```bash
git checkout master
git pull origin master
```

For the development version with the latest features:

```bash
git checkout development
git pull origin development
```

If using Docker, rebuild your image after updating:

```bash
docker build -t osintgram .
```

Sources: [README.md:155-172]()

## Next Steps

After installation, refer to the [Features and Commands](#5) documentation to learn how to use Osintgram effectively.

For information about the system architecture and components, see [Architecture](#3).

---

