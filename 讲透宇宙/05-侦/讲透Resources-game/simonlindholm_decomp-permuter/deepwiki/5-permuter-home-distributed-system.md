<!-- source: DeepWiki mcp.deepwiki.com · repo simonlindholm/decomp-permuter · page 5 permuter@home Distributed System · fetched 2026-11-16 -->

# permuter@home Distributed System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/net/client.py](src/net/client.py)
- [src/net/core.py](src/net/core.py)
- [src/net/evaluator.py](src/net/evaluator.py)
- [src/net/server.py](src/net/server.py)

</details>



The **permuter@home** (p@h) system is a distributed computing extension for `decomp-permuter`. It allows a central controller to coordinate work between "Clients" (users wanting to permute a function) and "Workers" (servers providing CPU cycles). This architecture enables massive parallelization of the permutation process across multiple machines while maintaining a secure, sandboxed environment for code execution.

### System Architecture

The system consists of three primary roles:
1.  **Client**: The user-facing side that packages a local permutation task into a portable format and submits it to the network.
2.  **Worker (Server)**: A provider machine that receives tasks, executes them within a Docker sandbox, and returns improved results.
3.  **Controller**: A central hub (written in Rust) that manages connections, performs access control (vouching), and routes work between clients and workers.

#### Data Flow and Code Entity Map

The following diagram illustrates how high-level roles map to specific classes and modules in the codebase.

```mermaid
graph TD
    subgraph "Client Side (Python)"
        A["pah.py CLI"] -- "initializes" --> B["Connection [src/net/client.py]"]
        B -- "packages" --> C["PermuterData [src/net/core.py]"]
    end

    subgraph "Controller (Rust)"
        D["Controller [src/net/controller/]"]
    end

    subgraph "Worker Side (Python/Docker)"
        E["Server [src/net/server.py]"] -- "spawns" --> F["evaluator.py [src/net/evaluator.py]"]
        F -- "sandboxes" --> G["DockerPort [src/net/server.py]"]
    end

    B <== "Encrypted SocketPort" ==> D
    D <== "Encrypted SocketPort" ==> E
    E <== "FilePort (stdin/out)" ==> F
```
Sources: [src/net/client.py:108-128](), [src/net/server.py:243-265](), [src/net/evaluator.py:1-20](), [src/net/core.py:47-62]()

---

### Core Components

#### 5.1 [Network Protocol and Core](#5.1)
The networking layer is built on a custom framing protocol defined in `src/net/core.py`. It utilizes the `Port` abstraction to handle encrypted communication using **NaCl** (Networking and Cryptography library). 
*   **Encryption**: All traffic is encrypted using `SecretBox` or `Box` with incremental nonces to prevent replay attacks [src/net/core.py:225-231]().
*   **Serialization**: The `PermuterData` dataclass serves as the universal container for transferring a permutation task, including the source code, target binary, and the compilation script [src/net/core.py:47-62]().
*   **Version Pinning**: The `PERMUTER_VERSION` constant ensures that clients and servers are compatible [src/net/core.py:22]().

For details, see [Network Protocol and Core](#5.1).

#### 5.2 [Client (permuter@home user side)](#5.2)
The client logic in `src/net/client.py` is responsible for bridging a local `Permuter` instance to the remote network.
*   **Portability**: The `make_portable_permuter` function transforms local file paths into a portable `PermuterData` object [src/net/client.py:83-105]().
*   **Script Fixups**: `_make_script_portable` modifies shell scripts to remove absolute paths and machine-specific directories [src/net/client.py:55-80]().
*   **Feedback Loop**: The `Connection` class manages the asynchronous exchange of `Task` and `Feedback` items between the local UI and the remote worker [src/net/client.py:108-137]().

For details, see [Client (permuter@home user side)](#5.2).

#### 5.3 [Worker Server and Evaluator](#5.3)
The worker component consists of a management layer (`server.py`) and an execution node (`evaluator.py`).
*   **Orchestration**: `NetThread` handles the network I/O while `ServerInner` manages the lifecycle of worker processes [src/net/server.py:243-265]().
*   **Sandboxing**: Execution happens inside `evaluator.py`, which is typically run inside a Docker container via `DockerPort` to isolate the host system from potentially malicious compile scripts [src/net/server.py:1450-1480]().
*   **Parallelism**: The `multiprocess_worker` function in the evaluator allows a single worker node to utilize multiple CPU cores for candidate evaluation [src/net/evaluator.py:190-210]().

For details, see [Worker Server and Evaluator](#5.3).

#### 5.4 [Controller Server (Rust)](#5.4)
The Controller is a high-performance hub located in `src/net/controller/`. It does not perform permutations itself but acts as a matchmaker.
*   **Routing**: It tracks available workers and active clients, routing `Work` packets to workers based on priority and availability.
*   **Security**: Implements a "vouch" system where trusted users must approve new participants before they can contribute or request work.
*   **Persistence**: Uses a database (handled in `db.rs` and `save.rs`) to maintain stats and user permissions across restarts.

For details, see [Controller Server (Rust)](#5.4).

#### 5.5 [pah.py CLI and Systray](#5.5)
Users interact with the system primarily through `pah.py`.
*   **Commands**: Supports `run-client`, `run-server`, `vouch`, and `stats` [pah.py]().
*   **Systray**: A Go-based helper provides desktop notifications and status icons for the distributed process.
*   **Resilience**: The `Reconnector` class implements exponential backoff to handle intermittent network failures [src/net/client.py]().

For details, see [pah.py CLI and Systray](#5.5).

---

### Security Model

The security of p@h relies on three layers:
1.  **Transport Security**: NaCl-encrypted ports ensure that code and binaries cannot be intercepted or tampered with in transit [src/net/core.py:225-245]().
2.  **Access Control**: The Controller requires a valid `SigningKey` in `pah.conf`. Users must be "vouched" by existing trusted members to prevent sybil attacks [src/net/core.py:104-110]().
3.  **Execution Isolation**: Workers run the `evaluator.py` inside Docker containers with restricted memory, CPU, and disabled networking to mitigate the risk of executing arbitrary code from the `compile_script` [src/net/server.py:1450-1465]().

| Component | Security Responsibility | Code Entity |
| :--- | :--- | :--- |
| **Core** | Encryption / Framing | `Port`, `SocketPort`, `SecretBox` |
| **Controller** | Authentication / Vouching | `src/net/controller/` |
| **Worker** | Sandboxing / Resource Limits | `DockerPort`, `evaluator.py` |

Sources: [src/net/core.py:12-20](), [src/net/server.py:237-242](), [src/net/evaluator.py:1-10]()

---

