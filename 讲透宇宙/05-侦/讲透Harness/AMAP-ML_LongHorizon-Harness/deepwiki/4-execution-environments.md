<!-- source: DeepWiki mcp.deepwiki.com · repo AMAP-ML/LongHorizon-Harness · page 4 Execution Environments · fetched 2026-11-13 -->

# Execution Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



The **Execution Environment** subsystem provides a unified abstraction for interacting with various computing environments where agents perform tasks. By decoupling the harness logic from the specific transport or runtime (Local, SSH, or Docker), the system ensures that agents can operate across diverse infrastructures—from a local development machine to remote servers or isolated containers—using a consistent interface.

## The Environment Protocol

At the core of this subsystem is the `Environment` protocol. This protocol defines the standard set of operations that any backend must implement to support the LongHorizon-Harness orchestration loop.

### Core Capabilities
The protocol requires four primary capabilities to enable the Manage-Execute-Audit (MEA) cycle:
1.  **Command Execution**: Running shell commands and capturing output.
2.  **File I/O**: Uploading and downloading files to/from the environment.
3.  **Visual Inspection**: Capturing screenshots of the current desktop state (for GUI tasks).
4.  **Directory Management**: Ensuring paths exist and managing workspaces.

The harness also utilizes a specialized `remote_io.py` utility to handle complex file operations, such as writing large prompt blocks via temporary files and subsequent uploads, ensuring that communication with the environment remains robust even for large context windows.

For a deep dive into the protocol definitions and I/O utilities, see **[Environment Protocol and Remote I/O](#4.1)**.

### Natural Language to Code Mapping: Protocol
The following diagram illustrates how the abstract concept of an "Environment" is realized through specific code entities and their interactions with the I/O utilities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Task Environment"]
        B["File Transfer"]
        C["Visual Evidence"]
    end

    subgraph "Code Entity Space"
        direction TB
        Protocol["Environment Protocol<br/>(environment/base.py)"]
        RemoteIO["remote_io.py"]
        
        Protocol -->|defines| Exec["exec()"]
        Protocol -->|defines| Screenshot["screenshot()"]
        Protocol -->|defines| Transfer["upload() / download()"]
        
        RemoteIO -->|uses| Transfer
        RemoteIO -->|implements| WriteRemote["write_remote_text()"]
        RemoteIO -->|implements| EnsureDir["ensure_remote_dir()"]
    end

    A --- Protocol
    B --- WriteRemote
    C --- Screenshot
```
**Sources:** [src/lh_harness/environment/base.py:1-50](), [src/lh_harness/environment/remote_io.py:1-60]()

---

## Concrete Backends

LongHorizon-Harness provides three concrete implementations of the `Environment` protocol. These backends are selected via the `--env` CLI flag using a URL-style scheme.

| Scheme | Backend | Use Case |
| :--- | :--- | :--- |
| `local` | `LocalEnvironment` | Running directly on the host machine. |
| `ssh://` | `SSHEnvironment` | Operating on a remote server via `asyncssh`. |
| `docker://` | `DockerEnvironment` | Running inside a container for isolation and reproducibility. |

### Environment Characteristics
*   **Local**: Provides the lowest latency and supports live mirroring of agent trajectories to a `tee_path` for real-time monitoring.
*   **SSH**: Uses asynchronous SSH connections. It parses URLs in the format `ssh://user@host:port` to establish persistent sessions.
*   **Docker**: Interacts with the Docker daemon to execute commands inside containers and uses `docker cp` for file transfers. It supports visual capture via standard Linux screenshot tools if a display is present in the container.

For implementation details on each backend and URL parsing logic, see **[Local, SSH, and Docker Environments](#4.2)**.

### Natural Language to Code Mapping: Backends
This diagram maps the physical execution targets to their respective Python classes and initialization logic.

```mermaid
graph LR
    subgraph "Physical Target"
        Host["Host Machine"]
        Remote["Remote Server"]
        Cont["Container"]
    end

    subgraph "Code Implementation"
        LocalEnv["LocalEnvironment<br/>(environment/local.py)"]
        SSHEnv["SSHEnvironment<br/>(environment/ssh.py)"]
        DockerEnv["DockerEnvironment<br/>(environment/docker.py)"]
        
        Factory["Environment Factory / Parser"]
    end

    Host --- LocalEnv
    Remote --- SSHEnv
    Cont --- DockerEnv

    Factory -->|"--env local"| LocalEnv
    Factory -->|"ssh://..."| SSHEnv
    Factory -->|"docker://..."| DockerEnv
```
**Sources:** [src/lh_harness/environment/local.py:1-40](), [src/lh_harness/environment/ssh.py:1-55](), [src/lh_harness/environment/docker.py:1-45]()

---

## Sub-Pages

*   **[Environment Protocol and Remote I/O](#4.1)**: Detailed documentation of `environment/base.py` and `remote_io.py`. Covers the methods required for the MEA loop and the mechanics of remote text writing.
*   **[Local, SSH, and Docker Environments](#4.2)**: Detailed documentation of the concrete backend classes. Covers `LocalEnvironment` mirroring, `SSHEnvironment` connection management, and `DockerEnvironment` command execution.

**Sources:** [README.md:93-93](), [README.zh-CN.md:93-93]()

---

