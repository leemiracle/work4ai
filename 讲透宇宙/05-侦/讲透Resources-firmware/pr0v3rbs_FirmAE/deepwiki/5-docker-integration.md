<!-- source: DeepWiki mcp.deepwiki.com · repo pr0v3rbs/FirmAE · page 5 Docker Integration · fetched 2026-11-16 -->

# Docker Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/Dockerfile](core/Dockerfile)
- [docker-helper.py](docker-helper.py)

</details>



This page documents the Docker integration within FirmAE, explaining how containerization is used to provide isolated, reproducible environments for firmware emulation and analysis. The Docker integration enables parallel processing of multiple firmware images and standardizes the execution environment across different host systems.

## Purpose and Scope

The Docker integration in FirmAE serves to:
- Isolate the emulation environment from the host system
- Enable parallel processing of multiple firmware images
- Ensure reproducibility of analysis results
- Standardize dependencies and tool versions
- Simplify deployment across different systems

For information about installing Docker for FirmAE, see [Docker Environment Setup](#2.1).

## Docker Environment Architecture

FirmAE uses Docker to create isolated environments for firmware emulation. The system architecture consists of a host system that runs multiple Docker containers, each responsible for emulating and analyzing individual firmware images.

```mermaid
flowchart TD
    subgraph "Host System"
        dh["docker_helper.py"]
        host_fs["Host Filesystem"]
        db[("PostgreSQL Database")]
    end

    subgraph "Docker Container 1"
        run1["run.sh"]
        emulation1["Emulation Process"]
    end

    subgraph "Docker Container 2"
        run2["run.sh"]
        emulation2["Emulation Process"]
    end

    subgraph "Docker Container N"
        runN["run.sh"]
        emulationN["Emulation Process"]
    end

    dh -->|"creates/manages"| run1
    dh -->|"creates/manages"| run2
    dh -->|"creates/manages"| runN

    host_fs -->|"mounted at /work/firmwares/"| run1
    host_fs -->|"mounted at /work/firmwares/"| run2
    host_fs -->|"mounted at /work/firmwares/"| runN
    
    host_fs -->|"mounted at /work/FirmAE/"| run1
    host_fs -->|"mounted at /work/FirmAE/"| run2
    host_fs -->|"mounted at /work/FirmAE/"| runN

    db <-->|"stores results"| run1
    db <-->|"stores results"| run2
    db <-->|"stores results"| runN
```

Sources: [docker-helper.py:46-70](). [core/Dockerfile:47-53]()

## Docker Container Base Image

The FirmAE Docker container is built using a custom Dockerfile that sets up all necessary dependencies for firmware emulation and analysis. The container is based on Ubuntu 18.04 and includes:

1. Basic system utilities
2. Network tools and utilities
3. Python with required packages
4. Binwalk and its dependencies
5. QEMU emulators for different architectures (ARM, MIPS, x86)
6. Analysis tools including Selenium and Chrome

The Dockerfile also creates required directories and sets appropriate environment variables:

```mermaid
flowchart TD
    ubuntu["Ubuntu 18.04 Base Image"]
    
    subgraph "System Tools"
        basic["Basic Utilities<br>(wget, tar, bc, etc.)"]
        network["Network Tools<br>(socat, net-tools, iptables)"]
    end
    
    subgraph "Analysis Environment"
        python["Python/Python3"]
        binwalk["Binwalk 2.3.4"]
        qemu["QEMU Emulators<br>(ARM, MIPS, x86)"]
        chrome["Google Chrome"]
        selenium["Selenium"]
    end
    
    subgraph "Configuration"
        env["Environment Variables<br>USER=root<br>FIRMAE_DOCKER=true"]
        dirs["Directories<br>/work/FirmAE<br>/work/firmwares"]
    end
    
    ubuntu --> basic
    ubuntu --> network
    ubuntu --> python
    python --> binwalk
    ubuntu --> qemu
    python --> selenium
    selenium --> chrome
    ubuntu --> dirs
    ubuntu --> env
```

Sources: [core/Dockerfile:1-54]()

## Docker Helper Module

The `docker_helper.py` script is the core component that manages Docker containers in FirmAE. It provides an interface for creating, running, and monitoring firmware analysis containers.

### Docker Helper Class Structure

```mermaid
classDiagram
    class docker_helper {
        +firmae_root: string
        +count: int
        +last_core: string
        +remove_image: bool
        +__init__(firmae_root, remove_image)
        +__sync_status()
        +get_container_list(with_pause)
        +stop_core(container_name)
        +run_core(idx, mode, brand, firmware_path)
        +run_command(core, cmd)
        +run_script(core, script)
        +check_result(firmware, docker_name, brand, iid, is_emulation)
        +get_docker_tap_ip(docker_name)
    }
```

Sources: [docker-helper.py:18-203]()

### Key Functions

The Docker helper provides several key functions:

1. **Container Management**:
   - Creating new containers with `run_core()`
   - Stopping containers with `stop_core()`
   - Listing running containers with `get_container_list()`

2. **Command Execution**:
   - Running commands in containers with `run_command()`
   - Running scripts in containers with `run_script()`

3. **Monitoring**:
   - Checking emulation and analysis results with `check_result()`
   - Getting container network information with `get_docker_tap_ip()`

Sources: [docker-helper.py:41-203]()

## Container Creation and Workflow

When a firmware needs to be analyzed, FirmAE creates a Docker container and mounts the necessary directories:

```mermaid
sequenceDiagram
    participant User
    participant docker_helper as "docker_helper.py"
    participant Docker as "Docker Engine"
    participant Container as "FirmAE Container"
    participant QEMU as "QEMU Emulation"
    
    User->>docker_helper: run.sh -a [brand] [firmware]
    docker_helper->>Docker: Create container
    Docker->>Container: Start container
    docker_helper->>Container: Execute run.sh
    Container->>Container: Extract firmware
    Container->>Container: Create QEMU image
    Container->>Container: Configure network
    Container->>QEMU: Start emulation
    QEMU-->>Container: Emulation results
    Container-->>docker_helper: Report status
    
    alt Emulation successful
        Container->>Container: Run analysis
        Container-->>docker_helper: Analysis results
    else Emulation failed
        Container-->>docker_helper: Failure report
    end
    
    docker_helper->>Docker: Stop container
    docker_helper-->>User: Final report
```

Sources: [docker-helper.py:44-151]()

## Docker Container Command Line Options

The `docker-helper.py` script supports several command-line modes for different operations:

| Mode | Description | Example Usage |
|------|-------------|---------------|
| `-ec` | Emulate firmware with container | `python docker-helper.py -ec [brand] [firmware]` |
| `-ea` | Emulate and analyze firmware | `python docker-helper.py -ea [brand] [firmware]` |
| `-er` | Run interactive shell in container | `python docker-helper.py -er [firmware]` |
| `-ed` | Run in debug mode | `python docker-helper.py -ed [firmware]` |
| `-c` | Run a command in all containers | `python docker-helper.py -c "command"` |
| `-s` | Run a script in all containers | `python docker-helper.py -s script.sh` |

Sources: [docker-helper.py:205-303]()

## Parallel Firmware Analysis

FirmAE leverages Docker to analyze multiple firmware images in parallel. The system uses a process pool to manage parallel container execution:

```mermaid
flowchart TD
    dh["docker_helper"]
    pool["Multiprocessing Pool"]
    
    firmware1["Firmware 1"]
    firmware2["Firmware 2"]
    firmware3["Firmware 3"]
    firmwareN["Firmware N"]
    
    container1["Docker Container 1"]
    container2["Docker Container 2"]
    container3["Docker Container 3"]
    containerN["Docker Container N"]
    
    dh -->|"creates"| pool
    pool -->|"process 1"| firmware1
    pool -->|"process 2"| firmware2
    pool -->|"process 3"| firmware3
    pool -->|"process N"| firmwareN
    
    firmware1 -->|"analyze in"| container1
    firmware2 -->|"analyze in"| container2
    firmware3 -->|"analyze in"| container3
    firmwareN -->|"analyze in"| containerN
```

Sources: [docker-helper.py:242-272]()

## Container Resource Mapping

The Docker containers used by FirmAE map several key resources from the host system:

| Host Resource | Container Mount Point | Purpose |
|---------------|------------------------|---------|
| /dev | /dev | Access to device files for emulation |
| FirmAE directory | /work/FirmAE | Access to FirmAE scripts and tools |
| Firmware directory | /work/firmwares | Access to firmware files for analysis |
| PostgreSQL database | (network connection) | Storage of analysis results |

The containers are run with the `--privileged=true` flag to give them full access to host devices, which is necessary for certain emulation operations.

Sources: [docker-helper.py:48-56](). [core/Dockerfile:47-49]()

## Docker Environment Variables

The Docker container sets specific environment variables to indicate it's running in a containerized environment:

```
USER=root
FIRMAE_DOCKER=true
```

These variables are used by scripts within FirmAE to adjust their behavior when running inside a Docker container.

Sources: [core/Dockerfile:52-53]()

## Monitoring Container Status

FirmAE includes functionality to monitor the progress of firmware emulation and analysis within containers. The `check_result()` method watches for the creation of result files that indicate success or failure:

1. For emulation, it monitors: `scratch/{iid}/result`
2. For analysis, it monitors: `analyses/analyses_log/{brand}/{iid}/result`

The function checks these files with appropriate timeouts (40 minutes for emulation, 60 minutes for analysis) to determine if the process succeeded.

Sources: [docker-helper.py:172-194]()

## Communication Between Containers and Host

The communication between the host system and Docker containers is handled through:

1. **File system mapping**: The host's FirmAE directory and firmware directory are mounted in the container
2. **Result files**: Containers write result files that are read by the host
3. **PostgreSQL database**: Both host and containers connect to the same database
4. **Docker command execution**: The host executes commands in containers using `docker exec`

Sources: [docker-helper.py:48-56](). [docker-helper.py:152-170]()

## Best Practices for Docker Integration

When working with FirmAE's Docker integration:

1. Ensure Docker is properly installed and the current user has permissions to run Docker commands
2. Provide absolute paths when specifying firmware locations
3. Monitor system resources when running parallel analysis, as multiple QEMU instances can be resource-intensive
4. Use the `-er` mode for debugging issues within the container environment
5. For batch processing, create a list file (.list) with firmware paths for efficient processing

Sources: [docker-helper.py:210-304]()

---

