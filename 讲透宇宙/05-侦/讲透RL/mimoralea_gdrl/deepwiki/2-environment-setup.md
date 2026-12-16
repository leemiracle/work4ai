<!-- source: DeepWiki mcp.deepwiki.com · repo mimoralea/gdrl · page 2 Environment Setup · fetched 2026-11-13 -->

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docker/fix-permissions](docker/fix-permissions)
- [docker/jupyter_notebook_config.py](docker/jupyter_notebook_config.py)
- [docker/start-notebook.sh](docker/start-notebook.sh)
- [docker/start-singleuser.sh](docker/start-singleuser.sh)
- [docker/start.sh](docker/start.sh)

</details>



## Purpose and Scope

This page documents the Docker-based environment setup for the Grokking Deep Reinforcement Learning (GDRL) repository. The environment provides a reproducible execution platform with pre-configured dependencies, GPU support, and a Jupyter notebook server for running all educational content.

**Note:** Running code outside the Docker container is not supported. The entire system is designed around Docker containerization to ensure consistency across different host systems.

For detailed information about specific aspects of the environment:
- Docker image contents and CUDA configuration: see [Docker Environment](#2.1)
- Jupyter server settings and security: see [Jupyter Configuration](#2.2)
- Python packages and RL libraries: see [Dependencies and Libraries](#2.3)

---

## Docker-Based Architecture

The repository uses a pre-built Docker image (`mimoralea/gdrl:v0.14`) that encapsulates all dependencies, configurations, and runtime requirements. This approach eliminates environment-related issues and provides GPU acceleration support through NVIDIA Docker.

### Container Lifecycle

```mermaid
graph TD
    Host["Host System<br/>(Mac/Linux/Windows)"] -->|clone| Repo["git clone gdrl"]
    Repo -->|docker pull| Registry["Docker Hub<br/>mimoralea/gdrl:v0.14"]
    Registry -->|create| Container["Docker Container<br/>Ubuntu 16.04 + CUDA 10.1"]
    
    Container -->|mounts volume| NotebooksVol["$PWD/notebooks/<br/>↔<br/>/mnt/notebooks/"]
    Container -->|exposes port| Port["8888:8888<br/>(Jupyter)"]
    Container -->|executes| StartScript["start-notebook.sh"]
    
    StartScript -->|sources| StartMain["start.sh"]
    StartMain -->|runs hooks| Hooks["start-notebook.d/"]
    StartMain -->|configures user| UserSetup["NB_USER/NB_UID/NB_GID"]
    StartMain -->|launches| JupyterCmd["jupyter notebook"]
    
    JupyterCmd -->|loads config| JupyterConfig["jupyter_notebook_config.py"]
    JupyterConfig -->|sets| Password["Password: gdrl"]
    JupyterConfig -->|binds| IPPort["0.0.0.0:8888"]
    
    NotebooksVol -.->|persistent storage| Host
```

**Sources:** [README.md:8-18](), [docker/start-notebook.sh:1-17](), [docker/start.sh:1-151](), [docker/jupyter_notebook_config.py:10-14]()

### Volume Mounting Strategy

The container uses a bidirectional volume mount to persist notebook changes and results:

| Host Path | Container Path | Purpose |
|-----------|----------------|---------|
| `$PWD/notebooks/` (Mac/Linux) | `/mnt/notebooks/` | Workspace for all chapter notebooks |
| `%CD%/notebooks/` (Windows) | `/mnt/notebooks/` | Workspace for all chapter notebooks |

This ensures that:
- Code modifications persist beyond container lifecycle
- Experimental results (`.npy` files) are saved to the host
- Model checkpoints are accessible after container shutdown
- Video recordings remain available for analysis

**Sources:** [README.md:14-16]()

---

## Runtime Configuration Files

The Docker environment includes several configuration and startup scripts that orchestrate the container initialization:

```mermaid
graph LR
    subgraph "Entry Point"
        StartNotebook["start-notebook.sh<br/>(Line 1-17)"]
    end
    
    subgraph "Main Orchestration"
        StartMain["start.sh<br/>(Line 1-151)"]
        RunHooks["run-hooks function<br/>(Line 14-37)"]
    end
    
    subgraph "User Management"
        CheckRoot{{"id -u == 0?"}}
        SetUsername["usermod -l $NB_USER<br/>(Line 47)"]
        SetUID["usermod -u $NB_UID<br/>(Line 81)"]
        SetGID["groupadd -g $NB_GID<br/>(Line 88)"]
        ChownHome["chown $NB_UID:$NB_GID<br/>(Line 54)"]
    end
    
    subgraph "Permissions"
        FixPerms["fix-permissions<br/>(Line 1-36)"]
        FindChgrp["find + chgrp $NB_GID<br/>(Line 26)"]
        FindChmod["find + chmod g+rwX<br/>(Line 27)"]
    end
    
    subgraph "Jupyter Launch"
        JupyterConfig["jupyter_notebook_config.py"]
        NotebookApp["NotebookApp.ip = 0.0.0.0<br/>(Line 11)"]
        NotebookPort["NotebookApp.port = 8888<br/>(Line 12)"]
        NotebookPass["NotebookApp.password = sha1:...<br/>(Line 14)"]
    end
    
    StartNotebook -->|"sources"| StartMain
    StartMain -->|"executes"| RunHooks
    StartMain --> CheckRoot
    CheckRoot -->|"yes"| SetUsername
    SetUsername --> SetUID
    SetUID --> SetGID
    SetGID --> ChownHome
    ChownHome -->|"preserves write access"| FixPerms
    FixPerms --> FindChgrp
    FixPerms --> FindChmod
    CheckRoot -->|"launches as $NB_USER"| JupyterConfig
    JupyterConfig --> NotebookApp
    JupyterConfig --> NotebookPort
    JupyterConfig --> NotebookPass
```

**Sources:** [docker/start-notebook.sh:1-17](), [docker/start.sh:1-151](), [docker/fix-permissions:1-36](), [docker/jupyter_notebook_config.py:10-14]()

### Configuration Parameters

#### Jupyter Server Configuration

The `jupyter_notebook_config.py` file defines core Jupyter settings:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `c.NotebookApp.ip` | `'0.0.0.0'` | Bind to all interfaces (required for container access) |
| `c.NotebookApp.port` | `8888` | Jupyter service port |
| `c.NotebookApp.open_browser` | `False` | Disable auto-browser launch (headless) |
| `c.NotebookApp.password` | `'sha1:ad3f500ecc93:...'` | Pre-hashed password for `'gdrl'` |
| `c.FileContentsManager.delete_to_trash` | `False` | Direct deletion (no trash folder) |

**Sources:** [docker/jupyter_notebook_config.py:10-17]()

#### User and Permission Management

The `start.sh` script handles dynamic user configuration:

| Environment Variable | Default | Purpose |
|---------------------|---------|---------|
| `$NB_USER` | `jovyan` | Username inside container |
| `$NB_UID` | Container user ID | User ID mapping for file permissions |
| `$NB_GID` | Container group ID | Group ID mapping for file permissions |
| `$CHOWN_HOME` | Not set | Whether to change ownership of home directory |
| `$GRANT_SUDO` | Not set | Whether to grant sudo access to user |

The script performs these operations (when running as root):
1. **Username update:** [docker/start.sh:47]() changes `jovyan` to `$NB_USER`
2. **UID mapping:** [docker/start.sh:81]() sets user ID to `$NB_UID`
3. **GID mapping:** [docker/start.sh:88-89]() creates group with `$NB_GID`
4. **Home ownership:** [docker/start.sh:53-54]() ensures correct permissions

**Sources:** [docker/start.sh:42-96]()

---

## Startup Sequence

The container initialization follows a precise sequence to ensure proper configuration before Jupyter launches:

```mermaid
sequenceDiagram
    participant Docker
    participant StartNotebook as start-notebook.sh
    participant StartMain as start.sh
    participant Hooks as Hook Scripts
    participant UserMgmt as User Management
    participant FixPerms as fix-permissions
    participant Jupyter as Jupyter Notebook

    Docker->>StartNotebook: Execute entry point
    StartNotebook->>StartNotebook: Check JUPYTERHUB_API_TOKEN
    StartNotebook->>StartMain: Source start.sh with jupyter notebook
    
    StartMain->>Hooks: run-hooks /usr/local/bin/start-notebook.d
    Hooks-->>StartMain: Complete
    
    StartMain->>StartMain: Check if root (id -u == 0)
    
    alt Running as Root
        StartMain->>UserMgmt: Update jovyan username to $NB_USER
        UserMgmt-->>StartMain: Complete
        
        StartMain->>UserMgmt: Set UID to $NB_UID
        UserMgmt-->>StartMain: Complete
        
        StartMain->>UserMgmt: Set GID to $NB_GID
        UserMgmt-->>StartMain: Complete
        
        opt CHOWN_HOME == 1
            StartMain->>FixPerms: chown /home/$NB_USER
            FixPerms->>FixPerms: find + chgrp $NB_GID
            FixPerms->>FixPerms: find + chmod g+rwX
            FixPerms-->>StartMain: Permissions fixed
        end
        
        StartMain->>Hooks: run-hooks /usr/local/bin/before-notebook.d
        Hooks-->>StartMain: Complete
        
        StartMain->>Jupyter: exec sudo -E -H -u $NB_USER jupyter notebook
    else Not Root
        StartMain->>Hooks: run-hooks /usr/local/bin/before-notebook.d
        Hooks-->>StartMain: Complete
        
        StartMain->>Jupyter: exec jupyter notebook
    end
    
    Jupyter->>Jupyter: Load jupyter_notebook_config.py
    Jupyter->>Jupyter: Bind to 0.0.0.0:8888
    Jupyter->>Jupyter: Set password (sha1 hash)
    Jupyter-->>Docker: Server ready at http://localhost:8888
```

**Sources:** [docker/start-notebook.sh:7-16](), [docker/start.sh:39-150](), [docker/fix-permissions:20-34]()

### Hook Execution

The `start.sh` script implements a hook system using the `run-hooks` function [docker/start.sh:14-37](). This function:

1. Checks if hook directory exists
2. Iterates through all files in the directory
3. For `*.sh` files: sources them directly
4. For executable files: runs them as commands
5. Ignores non-executable files

Hook directories processed:
- `/usr/local/bin/start-notebook.d/` — before user/permission setup
- `/usr/local/bin/before-notebook.d/` — immediately before Jupyter launch

This extensibility mechanism allows custom initialization scripts without modifying core startup files.

**Sources:** [docker/start.sh:14-37](), [docker/start.sh:39](), [docker/start.sh:103](), [docker/start.sh:147]()

---

## Access and Usage

### Container Execution

To start the environment, users run the Docker container with appropriate volume mounts and port mappings:

**Mac/Linux:**
```bash
docker run -it --rm -p 8888:8888 -v "$PWD"/notebooks/:/mnt/notebooks/ mimoralea/gdrl:v0.14
```

**Windows:**
```bash
docker run -it --rm -p 8888:8888 -v %CD%/notebooks/:/mnt/notebooks/ mimoralea/gdrl:v0.14
```

**With GPU support (NVIDIA Docker):**
```bash
docker run -it --rm --gpus all -p 8888:8888 -v "$PWD"/notebooks/:/mnt/notebooks/ mimoralea/gdrl:v0.14
```

**Sources:** [README.md:12-17]()

### Docker Run Flags

| Flag | Purpose |
|------|---------|
| `-it` | Interactive terminal (required for seeing output) |
| `--rm` | Remove container after exit (keeps host clean) |
| `-p 8888:8888` | Map container port 8888 to host port 8888 |
| `-v <host>:<container>` | Mount host directory into container |
| `--gpus all` | Enable all GPU devices (requires nvidia-docker) |

### Accessing Jupyter

After container startup, the terminal displays a URL similar to:
```
http://127.0.0.1:8888/?token=...
```

Users access the Jupyter interface by:
1. Opening a browser to `http://localhost:8888`
2. Entering password: `gdrl` (pre-configured in [docker/jupyter_notebook_config.py:14]())
3. Navigating to chapter notebooks in the file browser

The password is hashed using SHA-1 (`sha1:ad3f500ecc93:b573bc1c5450b57ecbc0795b90371515d4dbb281`), which corresponds to the plaintext password `"gdrl"`.

**Sources:** [README.md:18](), [docker/jupyter_notebook_config.py:14]()

---

## SSL Certificate Generation

The Jupyter configuration includes optional SSL certificate generation for HTTPS access:

```mermaid
graph TD
    CheckEnv{{"GEN_CERT<br/>env var set?"}}
    GetDataDir["jupyter_data_dir()<br/>(Line 21)"]
    CreateDir["os.makedirs(dir_name)<br/>(Line 24)"]
    CatchEEXIST{{"errno == EEXIST?"}}
    GenCert["openssl req -new -newkey rsa:2048<br/>(Line 31-37)"]
    ChmodPem["os.chmod(pem_file, S_IRUSR | S_IWUSR)<br/>(Line 39)"]
    SetCert["c.NotebookApp.certfile = pem_file<br/>(Line 40)"]
    SkipSSL["Use HTTP only"]
    
    CheckEnv -->|"yes"| GetDataDir
    CheckEnv -->|"no"| SkipSSL
    GetDataDir --> CreateDir
    CreateDir --> CatchEEXIST
    CatchEEXIST -->|"yes, dir exists"| GenCert
    CatchEEXIST -->|"no"| GenCert
    GenCert --> ChmodPem
    ChmodPem --> SetCert
```

The SSL generation logic [docker/jupyter_notebook_config.py:20-40]():
1. Checks for `GEN_CERT` environment variable
2. Determines Jupyter data directory path
3. Creates directory if it doesn't exist (handles `EEXIST` exception)
4. Generates self-signed certificate with OpenSSL (2048-bit RSA, 365-day validity)
5. Restricts certificate file permissions to owner read/write only
6. Configures Jupyter to use the generated certificate

This feature is disabled by default. Users must explicitly set `GEN_CERT=1` when starting the container to enable HTTPS.

**Sources:** [docker/jupyter_notebook_config.py:19-40]()

---

## Environment Variables Reference

The startup scripts recognize several environment variables for customization:

| Variable | Used In | Default | Purpose |
|----------|---------|---------|---------|
| `JUPYTERHUB_API_TOKEN` | start-notebook.sh:7 | Not set | Triggers single-user JupyterHub mode |
| `JUPYTER_ENABLE_LAB` | start-notebook.sh:11 | Not set | Launch JupyterLab instead of Notebook |
| `NB_USER` | start.sh:47 | `jovyan` | Container username |
| `NB_UID` | start.sh:81 | Default UID | User ID for permission mapping |
| `NB_GID` | start.sh:88 | Default GID | Group ID for permission mapping |
| `NB_GROUP` | start.sh:88 | `$NB_USER` | Group name (falls back to username) |
| `CHOWN_HOME` | start.sh:52 | Not set | Change ownership of `/home/$NB_USER` |
| `CHOWN_HOME_OPTS` | start.sh:54 | Not set | Options for chown command |
| `CHOWN_EXTRA` | start.sh:56 | Not set | Comma-separated list of extra directories to chown |
| `CHOWN_EXTRA_OPTS` | start.sh:58 | Not set | Options for extra chown operations |
| `GRANT_SUDO` | start.sh:93 | Not set | Grant sudo access to `$NB_USER` |
| `CONDA_DIR` | start.sh:94 | Environment-specific | Conda installation directory |
| `GEN_CERT` | jupyter_notebook_config.py:20 | Not set | Generate SSL certificate for HTTPS |

**Sources:** [docker/start-notebook.sh:7-12](), [docker/start.sh:46-96](), [docker/jupyter_notebook_config.py:20]()

---

## Permission Management Details

The `fix-permissions` script ensures correct file ownership and permissions for mounted volumes:

```mermaid
graph TD
    Script["fix-permissions script<br/>(bash)"]
    Args["$@ - directories to fix"]
    
    Script --> FindOps["find operations on each directory"]
    
    FindOps --> Find1["find: files not group $NB_GID<br/>or not g+rwX"]
    Find1 --> Chgrp["exec chgrp $NB_GID"]
    Find1 --> ChmodFiles["exec chmod g+rwX"]
    
    FindOps --> Find2["find: directories only<br/>without setuid/setgid"]
    Find2 --> ChmodDirs["exec chmod +6000<br/>(set setuid + setgid)"]
    
    Chgrp -.->|"ensures"| GroupOwner["All files owned by group $NB_GID"]
    ChmodFiles -.->|"ensures"| GroupWrite["Group has read/write/execute"]
    ChmodDirs -.->|"ensures"| Sticky["Directories inherit group ownership"]
```

The script performs two find operations [docker/fix-permissions:21-34]():

1. **Group and Permission Fix:**
   - Finds files not owned by `$NB_GID` or lacking group read/write/execute
   - Executes `chgrp $NB_GID` to change group ownership
   - Executes `chmod g+rwX` to add group permissions

2. **Setuid/Setgid Bit Setting:**
   - Finds directories lacking setuid and setgid bits (octal `6000`)
   - Executes `chmod +6000` to set both bits
   - Ensures new files inherit directory's group ownership

This approach avoids touching files that already have correct permissions, minimizing Docker layer size during image builds.

**Sources:** [docker/fix-permissions:1-36]()

---

## Integration with Repository Structure

The environment setup integrates with the broader repository architecture:

```mermaid
graph TB
    subgraph "Host Filesystem"
        RepoRoot["gdrl/ (repository root)"]
        NotebooksDir["notebooks/ directory"]
        DockerDir["docker/ directory"]
    end
    
    subgraph "Container Filesystem"
        MntNotebooks["/mnt/notebooks/<br/>(mounted from host)"]
        UsrLocal["/usr/local/bin/<br/>(startup scripts)"]
        CondaEnv["/opt/conda/<br/>(Python environment)"]
        JupyterConfig["~/.jupyter/<br/>(config files)"]
    end
    
    subgraph "Process Space"
        StartupScripts["start-notebook.sh<br/>start.sh<br/>fix-permissions"]
        JupyterServer["jupyter notebook process<br/>(PID 1 or $NB_USER)"]
        Kernels["IPython kernels<br/>(execute notebook cells)"]
    end
    
    NotebooksDir -->|"volume mount"| MntNotebooks
    DockerDir -.->|"used to build image"| UsrLocal
    
    UsrLocal --> StartupScripts
    StartupScripts --> JupyterConfig
    StartupScripts --> JupyterServer
    JupyterServer --> Kernels
    Kernels -.->|"read/write"| MntNotebooks
    
    MntNotebooks -.->|"persisted back to"| NotebooksDir
```

Key integration points:

1. **Volume Mount:** [README.md:14-16]() specifies the bidirectional mount between host `notebooks/` and container `/mnt/notebooks/`

2. **Startup Scripts:** The `docker/` directory contains scripts that are copied into `/usr/local/bin/` during image build

3. **Jupyter Config:** [docker/jupyter_notebook_config.py]() is installed in the Jupyter configuration directory within the container

4. **Results Persistence:** Training results (`.npy` files in `results/` subdirectories) are written through the mount to the host filesystem, enabling analysis without re-training (see [Results and Data Management](#5))

**Sources:** [README.md:8-18](), [docker/start-notebook.sh:1-17](), [docker/jupyter_notebook_config.py:1-41]()

---

