<!-- source: DeepWiki mcp.deepwiki.com · repo louisgthier/decompai · page 5 Sandboxed Execution · fetched 2026-11-16 -->

# Sandboxed Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tools/sandboxed_shell/dockerized_bash.py](src/tools/sandboxed_shell/dockerized_bash.py)
- [src/utils/utils.py](src/utils/utils.py)

</details>



DecompAI executes all binary analysis operations inside isolated Docker containers to ensure security, reproducibility, and environment consistency. This page documents the sandboxed execution architecture, focusing on how the system spawns and manages ephemeral "runner" containers from the main application container.

For information about the specific tools that execute in these sandboxed environments, see [Binary Analysis Tools](#4). For details on the runner container image configuration, see [Runner Container Environment](#5.4). For the shell tool interface exposed to the agent, see [SandboxedShellTool](#5.3).

---

## Execution Architecture Overview

DecompAI implements a Docker-in-Docker pattern where the main application container (`decompai`) has access to the host's Docker socket at `/var/run/docker.sock`. This enables it to spawn sibling containers (not child containers) using the `decompai-runner` image. The system provides two execution modes:

1. **One-off execution**: Ephemeral containers that execute a single command and terminate
2. **Persistent execution**: Long-running containers with interactive shell sessions that maintain state

```mermaid
graph TB
    subgraph "Host Machine"
        DockerDaemon["Docker Daemon<br/>/var/run/docker.sock"]
    end
    
    subgraph "DecompAI App Container"
        RunCommandInDocker["run_command_in_docker()<br/>src/utils/utils.py:48-80"]
        DockerizedBashProcess["DockerizedBashProcess<br/>src/tools/sandboxed_shell/dockerized_bash.py:19-273"]
        
        subgraph "Usage Patterns"
            Objdump["objdump wrapper<br/>utils.py:139"]
            R2Commands["radare2 commands<br/>dump_memory, get_string_at_address"]
            GhidraHeadless["Ghidra analyzeHeadless<br/>run_ghidra_post_script"]
            ShellTools["kali_stateful_shell<br/>r2_stateful_shell"]
        end
    end
    
    subgraph "Ephemeral Runner Containers"
        OneOffContainer["One-off Container<br/>--rm flag<br/>Single command"]
        PersistentContainer["Persistent Container<br/>tail -f /dev/null<br/>Interactive shell"]
    end
    
    RunCommandInDocker -->|"docker run --rm"| DockerDaemon
    DockerizedBashProcess -->|"docker run -d<br/>docker exec"| DockerDaemon
    
    DockerDaemon -->|spawns| OneOffContainer
    DockerDaemon -->|spawns| PersistentContainer
    
    Objdump --> RunCommandInDocker
    R2Commands --> RunCommandInDocker
    GhidraHeadless --> RunCommandInDocker
    ShellTools --> DockerizedBashProcess
    
    style RunCommandInDocker fill:#f9f9f9
    style DockerizedBashProcess fill:#f9f9f9
```

**Sources:** [src/utils/utils.py:48-80](), [src/tools/sandboxed_shell/dockerized_bash.py:19-273]()

---

## One-Off Command Execution

The `run_command_in_docker()` function in [src/utils/utils.py:48-80]() provides a simple interface for executing single commands in ephemeral containers. Each invocation spawns a new container, executes the command, captures output, and removes the container.

### Implementation Details

| Aspect | Implementation |
|--------|----------------|
| Function | `run_command_in_docker(command: str) -> CommandResult` |
| Container naming | `decompai-runner-<uuid>` with unique UUID per execution |
| Platform | `linux/amd64` architecture enforcement |
| Cleanup | Automatic via `--rm` flag |
| Output handling | Captures stdout and stderr separately, combines with separator |

```mermaid
sequenceDiagram
    participant Tool as "Tool Function"
    participant RCD as "run_command_in_docker()"
    participant Docker as "Docker Daemon"
    participant Container as "Runner Container"
    
    Tool->>RCD: "command string"
    RCD->>RCD: "build_docker_image()<br/>if needed"
    RCD->>RCD: "generate UUID<br/>container name"
    RCD->>RCD: "format mount flags<br/>for workspace"
    RCD->>Docker: "docker run --rm<br/>--name decompai-runner-UUID"
    Docker->>Container: "spawn container"
    Container->>Container: "/bin/sh -c <command>"
    Container-->>Docker: "stdout, stderr"
    Docker-->>RCD: "subprocess.CompletedProcess"
    RCD->>RCD: "combine outputs<br/>with '=== STDERR ==='<br/>separator"
    RCD-->>Tool: "CommandResult object"
    Docker->>Container: "auto-remove (--rm)"
```

**Sources:** [src/utils/utils.py:48-80](), [src/utils/utils.py:24-33]()

### Usage Patterns

One-off execution is used for stateless binary analysis operations where command history is irrelevant:

```python
# Architecture detection using file command
result = run_command_in_docker(f"file {binary_path}")

# Disassembly using objdump
result = run_command_in_docker(f"mips-linux-gnu-objdump -m mips -EL -ds {binary_path}")

# Memory dump using radare2
result = run_command_in_docker(f"r2 -qc 'pxj {length} @ {hex(address)}; quit' {binary_path}")
```

**Sources:** [src/utils/utils.py:123-137](), [src/utils/utils.py:139-171](), [src/utils/utils.py:358-369]()

### CommandResult Object

The function returns a `CommandResult` object [src/utils/utils.py:38-45]() with three fields:

| Field | Type | Description |
|-------|------|-------------|
| `stdout` | `str` | Standard output stream only |
| `stderr` | `str` | Standard error stream only |
| `combined` | `str` | Combined output with stderr separator if present |

The `__str__()` method returns the combined output, making it convenient for direct string usage.

**Sources:** [src/utils/utils.py:38-45]()

---

## Persistent Container Execution

The `DockerizedBashProcess` class [src/tools/sandboxed_shell/dockerized_bash.py:19-273]() implements persistent containers with interactive bash sessions. This mode is essential for tools that maintain state across multiple commands, such as radare2's shell interface.

### Class Architecture

```mermaid
classDiagram
    class DockerizedBashProcess {
        -strip_newlines: bool
        -return_err_output: bool
        -persistent: bool
        -container_id: str
        -persistent_process: Popen
        -workdir: str
        -mounted_dirs: Dict
        -runner_image: str
        -docker_platform: str
        -privileged: bool
        -container_name: str
        
        +__init__(persistent, workdir, mounted_dirs, ...)
        +run(commands, filter_color_codes) str
        -_run(command) str
        -_run_persistent(command) str
        -_initialize_persistent_container(name) str
        -_initialize_persistent_shell()
        +stop_persistent_container()
        +_remove_color_codes(text) str
        +__enter__()
        +__exit__()
        +__del__()
    }
```

**Sources:** [src/tools/sandboxed_shell/dockerized_bash.py:19-273]()

### Initialization Parameters

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `strip_newlines` | `bool` | `False` | Remove trailing newlines from output |
| `return_err_output` | `bool` | `False` | Return output even on command errors |
| `persistent` | `bool` | `False` | Enable persistent container mode |
| `workdir` | `str` | `"/"` | Container working directory |
| `mounted_dirs` | `Dict[str, str]` | `None` | Host-to-container volume mappings |
| `runner_image` | `str` | `"decompai-runner"` | Docker image name |
| `docker_platform` | `str` | `"linux/amd64"` | Architecture platform |
| `privileged` | `bool` | `True` | Run container in privileged mode |

**Sources:** [src/tools/sandboxed_shell/dockerized_bash.py:28-60]()

### Persistent Mode Operation

When `persistent=True`, the class manages a long-running container and interactive shell:

```mermaid
sequenceDiagram
    participant Client as "Tool/Agent"
    participant DBP as "DockerizedBashProcess"
    participant Docker as "Docker Daemon"
    participant Container as "Persistent Container"
    participant Shell as "Interactive Bash"
    
    Client->>DBP: "run(command1)"
    DBP->>DBP: "check container_id == None"
    DBP->>Docker: "docker run -d --name sandbox_UUID<br/>tail -f /dev/null"
    Docker->>Container: "spawn persistent container"
    Container->>Container: "tail -f /dev/null<br/>(keeps alive)"
    Docker-->>DBP: "container_id"
    DBP->>Docker: "docker exec -i container_id bash"
    Docker->>Shell: "start interactive bash"
    DBP->>DBP: "store Popen process"
    DBP->>Shell: "command1; echo __COMMAND_DONE__UUID"
    Shell->>Shell: "execute command1"
    Shell-->>DBP: "output until marker"
    DBP-->>Client: "output string"
    
    Client->>DBP: "run(command2)"
    DBP->>Shell: "command2; echo __COMMAND_DONE__UUID"
    Shell->>Shell: "execute in same session<br/>(state preserved)"
    Shell-->>DBP: "output until marker"
    DBP-->>Client: "output string"
    
    Client->>DBP: "stop_persistent_container()"
    DBP->>Shell: "terminate()"
    DBP->>Docker: "docker stop container_id"
    Docker->>Container: "stop and remove (--rm)"
```

**Sources:** [src/tools/sandboxed_shell/dockerized_bash.py:62-111](), [src/tools/sandboxed_shell/dockerized_bash.py:184-229]()

### Command Marker Pattern

Persistent mode uses a unique marker pattern to delimit command output [src/tools/sandboxed_shell/dockerized_bash.py:184-229]():

1. Generate unique marker: `__COMMAND_DONE__<uuid>`
2. Append marker echo to command: `{command}; echo {marker}`
3. Write command to stdin of persistent shell process
4. Read lines from stdout until marker encountered
5. Return accumulated output excluding marker line

This pattern enables reliable output capture without relying on exit codes or timing assumptions.

**Sources:** [src/tools/sandboxed_shell/dockerized_bash.py:184-229]()

### Context Manager Support

The class implements context manager protocol for automatic cleanup:

```python
with DockerizedBashProcess(persistent=True, mounted_dirs={...}) as process:
    result1 = process.run("cd /tmp")
    result2 = process.run("pwd")  # Will output /tmp due to persistent state
# Container automatically stopped on exit
```

The `__enter__()`, `__exit__()`, and `__del__()` methods ensure containers are properly cleaned up.

**Sources:** [src/tools/sandboxed_shell/dockerized_bash.py:257-267]()

---

## Container Lifecycle

### Non-Persistent Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created: "run_command_in_docker()"
    Created --> Running: "docker run --rm"
    Running --> Completed: "command exits"
    Completed --> [*]: "auto-removed (--rm)"
    
    note right of Created
        Unique name: decompai-runner-<uuid>
        Mount flags applied
        Platform: linux/amd64
    end note
    
    note right of Completed
        Output captured
        CommandResult returned
        Container destroyed
    end note
```

**Sources:** [src/utils/utils.py:48-80]()

### Persistent Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Uninitialized: "DockerizedBashProcess(persistent=True)"
    Uninitialized --> Creating: "first run() call"
    Creating --> ContainerRunning: "_initialize_persistent_container()"
    ContainerRunning --> ShellReady: "_initialize_persistent_shell()"
    ShellReady --> Executing: "run(command)"
    Executing --> ShellReady: "command complete"
    ShellReady --> Stopping: "stop_persistent_container() or __exit__"
    Stopping --> ShellTerminated: "persistent_process.terminate()"
    ShellTerminated --> [*]: "docker stop container_id"
    
    note right of ContainerRunning
        Container runs: tail -f /dev/null
        Named: sandbox_<hex>
        --rm flag for auto-cleanup
    end note
    
    note right of ShellReady
        Interactive bash via docker exec -i
        Popen process stored
        stdin/stdout pipes open
    end note
```

**Sources:** [src/tools/sandboxed_shell/dockerized_bash.py:62-111](), [src/tools/sandboxed_shell/dockerized_bash.py:231-255]()

### Cleanup Mechanisms

The system provides multiple cleanup layers:

| Mechanism | Scope | Implementation |
|-----------|-------|----------------|
| `--rm` flag | All containers | Automatic removal when container stops |
| Context manager | Persistent mode | `__exit__()` calls `stop_persistent_container()` |
| Destructor | Persistent mode | `__del__()` as fallback cleanup |
| Manual cleanup | Persistent mode | Explicit `stop_persistent_container()` call |

**Sources:** [src/tools/sandboxed_shell/dockerized_bash.py:231-267]()

---

## Volume Mounting and Workspace Sharing

Both execution modes support volume mounting to share the agent workspace with runner containers. This enables file-based communication and persistent analysis artifacts.

### Mount Configuration

The `get_runner_mounts()` function [src/utils/docker_env.py]() constructs the mount mapping, typically including the session path. The `format_mount_flags()` function [src/utils/utils.py:13-17]() or [src/tools/sandboxed_shell/dockerized_bash.py:11-17]() converts this mapping to Docker volume flags.

```mermaid
graph LR
    subgraph "Host Filesystem"
        SessionRoot["/tmp/decompai_analysis_sessions/<hash>/"]
        Binary["binary_file"]
        Workspace["agent_workspace/"]
        Scripts["*.py scripts"]
    end
    
    subgraph "DecompAI App Container"
        SessionRootMount["/tmp/decompai_analysis_sessions/<hash>/"]
        MountFlags["format_mount_flags()"]
    end
    
    subgraph "Runner Container"
        ContainerRoot["/tmp/decompai_analysis_sessions/<hash>/"]
        ContainerBinary["binary_file"]
        ContainerWorkspace["agent_workspace/"]
        ContainerScripts["*.py scripts"]
    end
    
    SessionRoot -.->|"bind mount"| SessionRootMount
    SessionRootMount -->|"pass via -v flag"| MountFlags
    MountFlags -->|"docker run -v ..."| ContainerRoot
    
    Binary -.-> ContainerBinary
    Workspace -.-> ContainerWorkspace
    Scripts -.-> ContainerScripts
```

**Sources:** [src/utils/docker_env.py](), [src/utils/utils.py:13-17](), [src/tools/sandboxed_shell/dockerized_bash.py:11-17]()

### Mount Flag Format

Mount flags follow the Docker volume syntax:

```
-v /host/path:/container/path -v /host/path2:/container/path2
```

Example from `run_command_in_docker()`:
```python
mount_flags = format_mount_flags(get_runner_mounts())
# Result: " -v /tmp/decompai_analysis_sessions/abc123:/tmp/decompai_analysis_sessions/abc123"
```

The leading space ensures proper concatenation in the docker command string.

**Sources:** [src/utils/utils.py:13-17](), [src/utils/utils.py:53-58]()

### Workspace Isolation

Each binary analysis session gets an isolated workspace directory:

| Directory | Purpose | Location |
|-----------|---------|----------|
| Session root | Per-binary analysis session | `/tmp/decompai_analysis_sessions/<sha256>/` |
| Binary copy | Original binary | `<session_root>/<binary_name>` |
| Agent workspace | Agent's working directory | `<session_root>/agent_workspace/` |
| Ghidra projects | Ghidra analysis artifacts | `<session_root>/ghidra_project.{gpr,rep,lock}` |
| Scripts | Temporary analysis scripts | `<session_root>/agent_workspace/*.py` |

The entire session root is mounted into runner containers at the same path, ensuring consistent file paths across containers.

**Sources:** [src/utils/utils.py:91-113]()

---

## Security Considerations

### Privilege Mode

Persistent containers run with `--privileged` flag by default [src/tools/sandboxed_shell/dockerized_bash.py:37](), granting extended capabilities. This is necessary for certain binary analysis operations (e.g., ptrace for debugging) but has security implications:

- Container has access to host devices
- Capabilities are not restricted
- AppArmor/SELinux profiles may be disabled

For production deployments, consider:
- Running with `privileged=False` and adding specific capabilities as needed
- Implementing additional sandboxing layers (seccomp profiles, network isolation)
- Using read-only root filesystem where possible

**Sources:** [src/tools/sandboxed_shell/dockerized_bash.py:28-60]()

### Command Injection Protection

Both execution modes use `shlex.quote()` to safely escape command strings:

```python
# In run_command_in_docker
docker_run_command = (
    f"docker run --rm --name {container_name}"
    f"{mount_flags} "
    f"--platform linux/amd64 -w / {settings.DECOMPAI_RUNNER_IMAGE} "
    f"/bin/sh -c {shlex.quote(command)}"
)

# In DockerizedBashProcess._run
safe_command = shlex.quote(command)
docker_run_command = (
    f"docker run --rm{privileged_arg}{mounted_dirs_args}{workdir_arg} "
    f"--platform {self.docker_platform} {self.runner_image} bash -c {safe_command}"
)
```

This prevents shell injection when user-controlled input is included in commands.

**Sources:** [src/utils/utils.py:58](), [src/tools/sandboxed_shell/dockerized_bash.py:150-157]()

### Image Trust

The system builds or pulls the `decompai-runner` image, which contains all binary analysis tools. The `build_docker_image()` function [src/utils/utils.py:24-33]() checks if the image should be built locally using `should_build_runner_image()` [src/utils/docker_env.py]().

Security considerations:
- Verify Dockerfile.runner contents before building
- Use digest-based image references in production
- Scan runner image for vulnerabilities
- Limit network access from runner containers

**Sources:** [src/utils/utils.py:24-33]()

### Container Isolation Limits

Important: The Docker-in-Docker pattern means runner containers are **siblings** of the app container, not children. They share:
- Host kernel
- Docker daemon resources
- Network namespace (unless isolated)
- Volume mounts to host filesystem

This is not a full security boundary. For analyzing untrusted binaries, consider:
- Running the entire DecompAI stack in a VM
- Using gVisor or Kata Containers for stronger isolation
- Implementing network policies to block outbound connections
- Monitoring container resource usage to prevent DoS

**Sources:** Based on Docker-in-Docker architecture described in high-level diagrams

---

## ANSI Color Code Filtering

The `DockerizedBashProcess` class includes automatic filtering of ANSI color codes [src/tools/sandboxed_shell/dockerized_bash.py:269-273]() to ensure clean output for LLM processing:

```python
@staticmethod
def _remove_color_codes(text: str) -> str:
    """Remove ANSI color codes from the given text."""
    ansi_escape = re.compile(r'\x1B\[[0-?]*[ -/]*[@-~]')
    return ansi_escape.sub('', text)
```

This is applied by default when `filter_color_codes=True` in the `run()` method (default behavior). Many command-line tools (radare2, objdump, Ghidra) emit colored output that interferes with text parsing.

**Sources:** [src/tools/sandboxed_shell/dockerized_bash.py:113-137](), [src/tools/sandboxed_shell/dockerized_bash.py:269-273]()

---

