<!-- source: DeepWiki mcp.deepwiki.com · repo strands-agents/harness-sdk · page 12 Sandboxes & Execution Environments · fetched 2026-11-13 -->

# Sandboxes & Execution Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-py/src/strands/sandbox/__init__.py](strands-py/src/strands/sandbox/__init__.py)
- [strands-py/src/strands/sandbox/docker.py](strands-py/src/strands/sandbox/docker.py)
- [strands-py/src/strands/sandbox/not_a_sandbox_local_environment.py](strands-py/src/strands/sandbox/not_a_sandbox_local_environment.py)
- [strands-py/src/strands/sandbox/ssh.py](strands-py/src/strands/sandbox/ssh.py)
- [strands-py/tests/strands/agent/test_agent_sandbox.py](strands-py/tests/strands/agent/test_agent_sandbox.py)
- [strands-py/tests/strands/sandbox/test_docker.py](strands-py/tests/strands/sandbox/test_docker.py)
- [strands-py/tests/strands/sandbox/test_ssh.py](strands-py/tests/strands/sandbox/test_ssh.py)
- [strands-py/tests_integ/sandbox/test_docker.py](strands-py/tests_integ/sandbox/test_docker.py)
- [strands-ts/src/__fixtures__/test-sandbox.node.ts](strands-ts/src/__fixtures__/test-sandbox.node.ts)
- [strands-ts/src/sandbox/__tests__/docker.test.node.ts](strands-ts/src/sandbox/__tests__/docker.test.node.ts)
- [strands-ts/src/sandbox/__tests__/ssh.test.node.ts](strands-ts/src/sandbox/__tests__/ssh.test.node.ts)
- [strands-ts/src/sandbox/base.ts](strands-ts/src/sandbox/base.ts)
- [strands-ts/src/sandbox/constants.ts](strands-ts/src/sandbox/constants.ts)
- [strands-ts/src/sandbox/docker.ts](strands-ts/src/sandbox/docker.ts)
- [strands-ts/src/sandbox/posix-shell.ts](strands-ts/src/sandbox/posix-shell.ts)
- [strands-ts/src/sandbox/ssh.ts](strands-ts/src/sandbox/ssh.ts)
- [strands-ts/test/integ/sandbox/docker.test.node.ts](strands-ts/test/integ/sandbox/docker.test.node.ts)

</details>



The Strands SDK provides a robust sandbox abstraction layer designed to execute untrusted code or system commands in isolated environments. This architecture ensures that LLM-generated code—such as bash scripts or Python snippets—runs within a controlled boundary, preventing accidental or malicious impact on the host system.

## Purpose & Scope

This page provides a high-level overview of the sandbox abstraction and execution environments used by shell and bash tools across both SDKs (`strands-py` and `strands-ts`). For deep technical details on specific sandboxes, process streaming, and error handling, see the child pages:
- [Docker & SSH Sandboxes](#12.1)
- [Process Streaming & Sandbox Errors](#12.2)

Sources: [strands-ts/src/sandbox/base.ts:1-41](), [strands-py/src/strands/sandbox/__init__.py:1-32]()

## Sandbox Architecture & PosixShell

The sandbox system is built around a provider-agnostic interface that allows agents to interact with remote or containerized filesystems and shells as if they were local. The core of this system is the `Sandbox` base class [`strands-ts/src/sandbox/base.ts:42-189`]() in TypeScript and `Sandbox` [`strands-py/src/strands/sandbox/base.py:1-189`]() (implied via module exports) in Python, which defines the contract for execution and file manipulation.

Most sandboxes in the SDK inherit from `PosixShellSandbox` [`strands-ts/src/sandbox/posix-shell.ts:65`]() / [`strands-py/src/strands/sandbox/posix_shell.py:1-130`]() (implied). This class provides default implementations for complex operations (like reading/writing files or listing directories) by translating them into standard POSIX shell commands.

```mermaid
graph TD
    subgraph "Natural Language Space"
        "IsolatedEnvironment"
        "RemoteHost"
        "Container"
    end

    subgraph "Code Entity Space"
        "Sandbox[Sandbox Class]" 
        "PosixShellSandbox[PosixShellSandbox Class]"
        "DockerSandbox[DockerSandbox Class]"
        "SshSandbox[SshSandbox Class]"
        "streamProcess[_stream_process Function]"
    end

    "IsolatedEnvironment" --- "Sandbox"
    "RemoteHost" --- "SshSandbox"
    "Container" --- "DockerSandbox"
    
    "Sandbox" --> "PosixShellSandbox"
    "PosixShellSandbox" --> "DockerSandbox"
    "PosixShellSandbox" --> "SshSandbox"
    
    "DockerSandbox" -.-> "streamProcess"
    "SshSandbox" -.-> "streamProcess"
```
**Sources:** [strands-ts/src/sandbox/base.ts:42](), [strands-ts/src/sandbox/posix-shell.ts:65](), [strands-ts/src/sandbox/docker.ts:36](), [strands-ts/src/sandbox/ssh.ts:92]()

## Sandbox Implementations Overview

The SDK provides primary production-grade sandboxes and utilities for testing:

| Sandbox Type | Implementation | Description |
| :--- | :--- | :--- |
| **Docker** | `DockerSandbox` | Executes commands in a running container via `docker exec`. |
| **SSH** | `SshSandbox` | Connects to a remote host via OpenSSH for execution. |
| **Test** | `TestSandbox` | Utility for testing that runs commands in a local directory via `sh -c`. |

### Docker Sandbox
The `DockerSandbox` [`strands-ts/src/sandbox/docker.ts:36`]() / [`strands-py/src/strands/sandbox/docker.py:19`]() targets a specific container ID. It supports setting a custom `user` and `workingDir` [`strands-ts/src/sandbox/docker.ts:16-33`]() / [`strands-py/src/strands/sandbox/docker.py:27`]() (implied). Unlike SSH, it passes environment variables directly via the `-e` flag [`strands-ts/src/sandbox/docker.ts:60-68`]() / [`strands-py/src/strands/sandbox/docker.py:80-87`](), avoiding shell quoting for those values. It automatically vends `sandbox_file_editor` and `sandbox_shell` tools [`strands-ts/src/sandbox/docker.ts:83-96`]() / [`strands-py/src/strands/sandbox/docker.py:99-117`].

### SSH Sandbox
The `SshSandbox` [`strands-ts/src/sandbox/ssh.ts:92`]() / [`strands-py/src/strands/sandbox/ssh.py:67`]() is stateless; each command execution spawns a fresh `ssh` process. It includes an AppSec-approved `ALLOWED_SSH_OPTIONS` allowlist [`strands-ts/src/sandbox/ssh.ts:17-52`]() / [`strands-py/src/strands/sandbox/ssh.py:23-60`]() to prevent unsafe configurations like `ProxyCommand` or `LocalForward`. Like the Docker backend, it vends tools specialized for the remote host [`strands-ts/src/sandbox/ssh.ts:157-168]`].

For detailed configuration, environment lifecycle, and child implementations, see **[Docker & SSH Sandboxes](#12.1)**.

Sources: [strands-ts/src/sandbox/docker.ts:36-96](), [strands-ts/src/sandbox/ssh.ts:92-169](), [strands-ts/src/__fixtures__/test-sandbox.node.ts:13-30](), [strands-py/src/strands/sandbox/docker.py:19-117](), [strands-py/src/strands/sandbox/ssh.py:67-180]()

## Execution, Streaming & Data Structures

All sandboxes rely on process streaming modules to bridge child processes with async generators, allowing agents to receive real-time output chunks and manage execution timeouts or cancellation signals.

```mermaid
sequenceDiagram
    participant A as "Agent/Tool"
    participant S as "Sandbox(Docker/SSH)"
    participant P as "streamProcess"
    participant C as "OSProcess"

    A->>S: "executeStreaming(command)"
    S->>P: "spawn(binary, args)"
    P->>C: "exec"
    C-->>P: "stdout/stderr data"
    P-->>A: "yield StreamChunk"
    C-->>P: "exit code"
    P-->>A: "yield ExecutionResult"
```
**Sources:** [strands-ts/src/sandbox/stream-process.ts:1-181](), [strands-py/src/strands/sandbox/stream_process.py:1-133]()

### Key Data Structures
- **`StreamChunk`**: A packet of output containing data and source (`stdout` or `stderr`).
- **`ExecutionResult`**: The final summary containing `exitCode`, full captured output, and `outputFiles`.
- **`ExecuteOptions`**: Configuration for a specific run (`timeout`, `signal`, `env`).
- **`FileInfo`**: Metadata for directory listings (`name`, `isDir`).

For details on process streaming, error management, and timeout taxonomy, see **[Process Streaming & Sandbox Errors](#12.2)**.

Sources: [strands-ts/src/sandbox/types.ts:1-61](), [strands-ts/src/sandbox/base.ts:15-28]()

---

## Child Pages
- **[Docker & SSH Sandboxes](#12.1)**: Details the Docker sandbox container lifecycle, SSH remote host shell execution, key authentication, `SandboxBase`/`PosixShell`, constants, and the local non-sandbox environment.
- **[Process Streaming & Sandbox Errors](#12.2)**: Covers `stream-process` implementations for incremental stdout/stderr capture, execution timeouts, signal handling, and the sandbox error taxonomy across both SDKs.

---

