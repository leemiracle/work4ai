<!-- source: DeepWiki mcp.deepwiki.com · repo jepsen-io/jepsen · page 3 Remote Execution and System Management · fetched 2026-11-19 -->

# Remote Execution and System Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [antithesis/composer/check](antithesis/composer/check)
- [antithesis/composer/op](antithesis/composer/op)
- [antithesis/src/jepsen/antithesis/composer.clj](antithesis/src/jepsen/antithesis/composer.clj)
- [antithesis/test/jepsen/antithesis/composer_test.clj](antithesis/test/jepsen/antithesis/composer_test.clj)
- [jepsen/src/jepsen/control.clj](jepsen/src/jepsen/control.clj)
- [jepsen/src/jepsen/control/clj_ssh.clj](jepsen/src/jepsen/control/clj_ssh.clj)
- [jepsen/src/jepsen/control/core.clj](jepsen/src/jepsen/control/core.clj)
- [jepsen/src/jepsen/control/docker.clj](jepsen/src/jepsen/control/docker.clj)
- [jepsen/src/jepsen/control/k8s.clj](jepsen/src/jepsen/control/k8s.clj)
- [jepsen/src/jepsen/control/net.clj](jepsen/src/jepsen/control/net.clj)
- [jepsen/src/jepsen/control/sshj.clj](jepsen/src/jepsen/control/sshj.clj)
- [jepsen/src/jepsen/control/util.clj](jepsen/src/jepsen/control/util.clj)
- [jepsen/src/jepsen/db.clj](jepsen/src/jepsen/db.clj)
- [jepsen/src/jepsen/os/debian.clj](jepsen/src/jepsen/os/debian.clj)
- [jepsen/src/jepsen/role.clj](jepsen/src/jepsen/role.clj)
- [jepsen/test/jepsen/control/net_test.clj](jepsen/test/jepsen/control/net_test.clj)
- [jepsen/test/jepsen/control/util_test.clj](jepsen/test/jepsen/control/util_test.clj)
- [jepsen/test/jepsen/control_test.clj](jepsen/test/jepsen/control_test.clj)
- [jepsen/test/jepsen/db_test.clj](jepsen/test/jepsen/db_test.clj)
- [jepsen/test/jepsen/role_test.clj](jepsen/test/jepsen/role_test.clj)

</details>



This document provides an overview of how Jepsen controls remote nodes, manages system configuration, and orchestrates database lifecycles. It covers the core abstractions and layered architecture that enable Jepsen to execute commands, transfer files, and coordinate distributed system testing across multiple nodes.

For detailed information about specific subsystems, see:
- Remote control implementation details: [3.1](#3.1)
- Database lifecycle management: [3.2](#3.2)  
- Operating system configuration: [3.3](#3.3)

## Architecture Overview

Jepsen's remote execution system uses a layered architecture that separates high-level operations from transport-specific implementations:

```mermaid
graph TB
    subgraph "Test Orchestration Layer"
        Core["jepsen.core/run!"]
        TestMap["Test Map<br/>:nodes, :sessions, :db, :os"]
    end
    
    subgraph "High-Level Control API"
        ExecAPI["jepsen.control<br/>exec, upload, download<br/>cd, sudo, su"]
        UtilAPI["jepsen.control.util<br/>install-archive!<br/>start-daemon!<br/>stop-daemon!"]
    end
    
    subgraph "Session Management"
        Sessions["Session Bindings<br/>*host*, *session*<br/>*dir*, *sudo*"]
        WithNodes["with-nodes<br/>with-all-nodes"]
    end
    
    subgraph "Remote Protocol"
        Protocol["Remote Protocol<br/>connect, disconnect!<br/>execute!, upload!<br/>download!"]
    end
    
    subgraph "Transport Implementations"
        SSHJ["SSHJRemote<br/>default"]
        CljSSH["clj-ssh Remote<br/>legacy"]
        Docker["DockerRemote<br/>docker exec"]
        K8s["K8sRemote<br/>kubectl exec"]
    end
    
    subgraph "Node Management"
        OS["jepsen.os/OS<br/>setup!, teardown!"]
        DB["jepsen.db/DB<br/>setup!, teardown!<br/>kill!, start!"]
    end
    
    Core --> TestMap
    TestMap --> WithNodes
    TestMap --> OS
    TestMap --> DB
    
    ExecAPI --> Sessions
    UtilAPI --> ExecAPI
    OS --> ExecAPI
    DB --> ExecAPI
    
    WithNodes --> Sessions
    Sessions --> Protocol
    
    Protocol --> SSHJ
    Protocol --> CljSSH
    Protocol --> Docker
    Protocol --> K8s
    
    SSHJ -.SSH.-> Nodes["Target Nodes<br/>n1, n2, n3..."]
    CljSSH -.SSH.-> Nodes
    Docker -.docker exec.-> Nodes
    K8s -.kubectl exec.-> Nodes
```

Sources: [jepsen/src/jepsen/control.clj:1-364](), [jepsen/src/jepsen/control/core.clj:1-178](), [jepsen/src/jepsen/db.clj:1-227](), [jepsen/src/jepsen/os/debian.clj:1-193]()

## The Remote Protocol

The `jepsen.control.core/Remote` protocol defines the core abstraction for remote operations. All transport implementations must implement these five methods:

| Method | Purpose |
|--------|---------|
| `connect` | Establish a connection to a remote node |
| `disconnect!` | Close an existing connection |
| `execute!` | Run a shell command and return results |
| `upload!` | Copy local files to remote node |
| `download!` | Copy remote files to local machine |

Each method receives a **context map** containing execution parameters:

```
Context Map:
  :dir           - Working directory for commands
  :sudo          - User to execute commands as
  :sudo-password - Password for sudo authentication (if needed)
```

Sources: [jepsen/src/jepsen/control/core.clj:9-64]()

## Connection and Session Management

### Session Lifecycle

```mermaid
sequenceDiagram
    participant Test as "Test Orchestration"
    participant Control as "jepsen.control"
    participant Remote as "Remote Implementation"
    participant Node as "Target Node"
    
    Test->>Control: with-ssh {:username, :password...}
    Test->>Remote: connect(conn-spec)
    Remote->>Node: Establish connection
    Remote-->>Test: session object
    
    Note over Test,Node: Session stored in test :sessions map
    
    Test->>Control: with-node test node
    Control->>Control: Bind *host*, *session*
    Test->>Control: exec :whoami
    Control->>Remote: execute!(session, ctx, action)
    Remote->>Node: Run command
    Node-->>Remote: {:exit 0 :out "root" :err ""}
    Remote-->>Test: result
    
    Test->>Remote: disconnect!(session)
    Remote->>Node: Close connection
```

Sessions are established during test setup and stored in the test map's `:sessions` field, which maps node names to `Remote` objects. The `with-node` macro binds the appropriate session to dynamic variables for subsequent operations.

Sources: [jepsen/src/jepsen/control.clj:230-284](), [jepsen/src/jepsen/control/sshj.clj:119-145]()

### Dynamic Binding Variables

The `jepsen.control` namespace uses dynamic bindings to track execution context:

| Variable | Purpose | Default |
|----------|---------|---------|
| `*host*` | Current target hostname | `nil` |
| `*session*` | Current Remote session | `nil` |
| `*dir*` | Working directory | `"/"` |
| `*sudo*` | User to sudo to | `nil` |
| `*username*` | SSH username | `"root"` |
| `*password*` | SSH password | `"root"` |
| `*port*` | SSH port | `22` |
| `*remote*` | Remote implementation | `ssh` (SSHJ) |

These bindings are established by macros like `with-ssh`, `with-session`, and `with-node`.

Sources: [jepsen/src/jepsen/control.clj:44-57]()

## Transport Implementations

### SSHJ (Default)

The default transport uses the SSHJ library for SSH connections:

- **Implementation**: `jepsen.control.sshj/SSHJRemote`
- **Concurrency limit**: 6 concurrent channels per connection
- **Authentication**: Public key (with agent support), then username/password fallback
- **Optimizations**: Native `scp` for file transfers

Sources: [jepsen/src/jepsen/control/sshj.clj:1-211](), [jepsen/src/jepsen/control/sshj.clj:196-202]()

### clj-ssh (Legacy)

Alternative SSH implementation using clj-ssh:

- **Implementation**: `jepsen.control.clj-ssh/Remote`
- **Concurrency limit**: 8 concurrent channels per connection
- **Access**: `jepsen.control/clj-ssh`

Sources: [jepsen/src/jepsen/control/clj_ssh.clj:1-102](), [jepsen/src/jepsen/control.clj:35-41]()

### Docker

For containerized testing environments:

- **Implementation**: `jepsen.control.docker/DockerRemote`
- **Operations**: Uses `docker exec` and `docker cp`
- **Node resolution**: Resolves container IDs from host:port mappings

Sources: [jepsen/src/jepsen/control/docker.clj:1-93]()

### Kubernetes

For testing in Kubernetes clusters:

- **Implementation**: `jepsen.control.k8s/K8sRemote`
- **Operations**: Uses `kubectl exec` and `kubectl cp`
- **Configuration**: Supports custom context and namespace

Sources: [jepsen/src/jepsen/control/k8s.clj:1-112]()

## Core Operations

### Command Execution

The `exec` function is the primary interface for running remote commands:

```clojure
(c/exec :whoami)                    ; Simple command
(c/exec :echo "hello" :> "/tmp/f")  ; With redirection
(c/exec :ls :-la "/var/log")        ; With flags
```

Command construction flow:

```mermaid
graph LR
    Args["Arguments<br/>:ls :-la /tmp"] --> Escape["escape<br/>Shell escaping"]
    Escape --> Command["Command String<br/>'ls -la /tmp'"]
    Command --> WrapCD["wrap-cd<br/>Prepend 'cd /dir;'"]
    WrapCD --> WrapSudo["wrap-sudo<br/>Wrap in sudo if needed"]
    WrapSudo --> SSH["ssh*<br/>Execute via Remote"]
    SSH --> Throw["throw-on-nonzero-exit<br/>Check exit code"]
    Throw --> Stdout["just-stdout<br/>Extract output"]
```

Sources: [jepsen/src/jepsen/control.clj:155-161](), [jepsen/src/jepsen/control.clj:107-118](), [jepsen/src/jepsen/control.clj:125-153]()

### File Transfer

Upload and download operations use the Remote protocol:

```clojure
(c/upload "local.txt" "/remote/path")
(c/download "/remote/log" "local-dir")
(c/upload-resource! "resource.conf" "/etc/app.conf")
```

Sources: [jepsen/src/jepsen/control.clj:171-193]()

### Context Management

Macros modify execution context for nested operations:

```clojure
(c/cd "/var/log"
  (c/exec :ls))  ; Executes in /var/log

(c/sudo "nobody"
  (c/exec :id))  ; Runs as nobody

(c/su  ; sudo root
  (c/exec :systemctl :restart :nginx))
```

Sources: [jepsen/src/jepsen/control.clj:207-228]()

## Parallel Node Operations

### with-nodes Pattern

Execute operations across multiple nodes concurrently:

```mermaid
graph TB
    Test["Test Map<br/>:nodes [n1 n2 n3 n4 n5]<br/>:sessions {n1->sess1...}"]
    WithNodes["with-nodes* test nodes f"]
    
    Test --> WithNodes
    
    WithNodes --> Thread1["Thread: n1<br/>with-session n1 sess1<br/>(f n1)"]
    WithNodes --> Thread2["Thread: n2<br/>with-session n2 sess2<br/>(f n2)"]
    WithNodes --> Thread3["Thread: n3<br/>with-session n3 sess3<br/>(f n3)"]
    
    Thread1 --> Result["Result Map<br/>{n1 result1<br/>n2 result2<br/>n3 result3}"]
    Thread2 --> Result
    Thread3 --> Result
```

Usage examples:

```clojure
; Execute on all nodes
(c/with-all-nodes test
  (c/exec :hostname))

; Execute on specific nodes
(c/with-nodes test [:n1 :n2]
  (c/exec :uptime))

; Function-based form
(c/with-nodes* test nodes
  (fn [node]
    (c/exec :df :-h)))
```

Sources: [jepsen/src/jepsen/control.clj:285-323]()

## Utility Functions

The `jepsen.control.util` namespace provides high-level operations built on the core control API:

### Software Installation

| Function | Purpose |
|----------|---------|
| `install-archive!` | Download and extract tarball/zip to destination |
| `wget!` | Download file via wget with retry logic |
| `cached-wget!` | Download with caching in `/tmp/jepsen/wget-cache` |

### Daemon Management

| Function | Purpose |
|----------|---------|
| `start-daemon!` | Start daemon with `start-stop-daemon` |
| `stop-daemon!` | Stop daemon by pidfile or process name |
| `daemon-running?` | Check if daemon is alive via pidfile |
| `signal!` | Send signal to named process |

### File Operations

| Function | Purpose |
|----------|---------|
| `file?` | Check if path is a regular file |
| `exists?` | Check if path exists |
| `ls` | List directory entries with options |
| `write-file!` | Write string to file |
| `tmp-file!` | Create temporary file |
| `tmp-dir!` | Create temporary directory |

Sources: [jepsen/src/jepsen/control/util.clj:1-487]()

## Integration with Test Lifecycle

Remote execution integrates with test phases through the DB and OS protocols:

```mermaid
sequenceDiagram
    participant Core as "jepsen.core/run!"
    participant Sessions as "with-sessions"
    participant OS as "jepsen.os/OS"
    participant DB as "jepsen.db/DB"
    participant Control as "jepsen.control"
    
    Note over Core: Preparation Phase
    Core->>Sessions: Open SSH connections
    Sessions->>Control: connect for each node
    Control-->>Sessions: sessions map
    
    Core->>OS: with-os test
    loop For each node
        OS->>Control: with-node test node
        OS->>Control: setup! test node
        Control->>Control: exec commands
    end
    
    Core->>DB: with-db test
    loop For each node
        DB->>Control: with-node test node
        DB->>Control: setup! test node
        Control->>Control: exec, upload, etc.
    end
    
    Note over Core: Execution Phase
    Note over Core: (operations run)
    
    Note over Core: Teardown Phase
    Core->>DB: db/teardown!
    Core->>OS: os/teardown!
    Core->>Sessions: Close connections
```

Sources: [jepsen/src/jepsen/db.clj:162-199]()

## Role-Based Node Management

For heterogeneous clusters where nodes have different roles (e.g., coordinator nodes vs storage nodes), the `jepsen.role` namespace provides utilities:

### Role Assignment

Tests define roles in the `:roles` map:

```clojure
{:nodes ["n1" "n2" "n3" "n4" "n5"]
 :roles {:coordinator ["n1"]
         :worker      ["n2" "n3" "n4" "n5"]}}
```

### Role-Aware Components

The namespace provides wrappers that restrict operations to specific roles:

| Component | Purpose |
|-----------|---------|
| `jepsen.role/db` | DB that dispatches to role-specific DBs |
| `restrict-client` | Client that connects only to specific role nodes |
| `restrict-nemesis` | Nemesis that operates on specific role nodes |

Example DB with roles:

```clojure
(def db
  (role/db
    {:zookeeper (zk-db)
     :kafka     (kafka-db)}))

; When setup! is called on node "n1" with role :zookeeper,
; it calls (zk-db)'s setup! with a restricted test map
; containing only zookeeper nodes
```

Sources: [jepsen/src/jepsen/role.clj:1-174]()

## Error Handling and Retry Logic

### Automatic Retry

The remote implementations include automatic retry for transient failures:

```mermaid
graph TD
    Execute["execute! action"] --> Try["Attempt operation"]
    Try --> Success{"Success?"}
    Success -->|Yes| Return["Return result"]
    Success -->|No| Error["Check error type"]
    
    Error --> Recoverable{"Recoverable?<br/>Session down<br/>Packet corrupt<br/>Connection error"}
    
    Recoverable -->|Yes| Retries{"Retries < 5?"}
    Recoverable -->|No| Throw["Throw exception"]
    
    Retries -->|Yes| Backoff["Exponential backoff"]
    Retries -->|No| Throw
    
    Backoff --> Try
```

Retry is configured via `*retries*` dynamic variable (default: 5 attempts).

Sources: [jepsen/src/jepsen/control/sshj.clj:88-112](), [jepsen/src/jepsen/control.clj:57]()

### Exception Types

Control operations throw structured exceptions:

| Exception Type | When Thrown |
|----------------|-------------|
| `:jepsen.control/session-error` | Failed to establish SSH connection |
| `:jepsen.control/ssh-failed` | SSH operation failed (retryable) |
| `:jepsen.control/nonzero-exit` | Command exited with non-zero status |
| `:jepsen.control/dummy` | Dummy mode enabled (no real execution) |
| `:jepsen.control/no-session-available` | No session bound in dynamic scope |

Sources: [jepsen/src/jepsen/control/core.clj:161-177](), [jepsen/src/jepsen/control.clj:134-140]()

## Network Utilities

The `jepsen.control.net` namespace provides network-related control operations:

| Function | Purpose |
|----------|---------|
| `reachable?` | Test if node is reachable via ping |
| `local-ip` | Get local node's IP address |
| `ip` | Resolve hostname to IP (memoized) |
| `control-ip` | Get control node's IP as seen by DB node |

IP resolution attempts local DNS first, then falls back to remote `getent`:

```clojure
(cn/ip "n1")           ; => "192.168.1.101"
(cn/control-ip)        ; => "192.168.1.1" (from DB node perspective)
```

Sources: [jepsen/src/jepsen/control/net.clj:1-79]()

## Concurrency and Performance

### Channel Limits

SSH connections have limited concurrent channels. Implementations use semaphores to prevent exceeding these limits:

- **SSHJ**: 6 concurrent operations per connection
- **clj-ssh**: 8 concurrent operations per connection

### SCP Optimization

File transfers automatically fall back to native `scp` command for better performance than SFTP:

```clojure
; Automatically uses native scp if available
(c/upload "large-file.tar.gz" "/remote/path")
```

Sources: [jepsen/src/jepsen/control/sshj.clj:196-202](), [jepsen/src/jepsen/control/clj_ssh.clj:87-93]()

---

