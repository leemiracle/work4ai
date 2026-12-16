<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/huggingface_hub · extra page Sandbox · fetched 2026-11-22 -->

# Sandbox

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/concepts/sandbox.md](docs/source/en/concepts/sandbox.md)
- [docs/source/en/guides/sandbox.md](docs/source/en/guides/sandbox.md)
- [docs/source/en/package_reference/sandbox.md](docs/source/en/package_reference/sandbox.md)
- [src/huggingface_hub/_sandbox.py](src/huggingface_hub/_sandbox.py)
- [src/huggingface_hub/_sandbox_cache.py](src/huggingface_hub/_sandbox_cache.py)
- [src/huggingface_hub/cli/sandbox.py](src/huggingface_hub/cli/sandbox.py)
- [tests/test_sandbox.py](tests/test_sandbox.py)

</details>



This page details the sandbox subsystem within `huggingface_hub`, covering its concepts, usage, and underlying implementation. Sandboxes provide ephemeral remote code execution environments built on Hugging Face Jobs. They enable users to run code in isolated cloud machines, manage files, and interact with processes, either as dedicated virtual machines or as shared environments within a host.

## Core Concepts

A sandbox is essentially an HF Job running a small, static HTTP server called `sbx-server` [docs/source/en/concepts/sandbox.md:13-14](). The `huggingface_hub` client communicates with this server via the Jobs proxy. This design leverages existing Jobs infrastructure for billing, hardware, and permissions, avoiding the need for a dedicated sandbox backend [docs/source/en/concepts/sandbox.md:31-32]().

There are two primary types of sandboxes [docs/source/en/guides/sandbox.md:25-26]():

1.  **Dedicated Sandboxes**: One Job (VM) per sandbox, offering full VM isolation. Best for GPU workloads or untrusted code [docs/source/en/guides/sandbox.md:29-36]().
2.  **Shared/Pooled Sandboxes**: One Job (VM) hosts many sandboxes, providing isolation via UID and Landlock. Ideal for many cheap CPU sandboxes, like RL rollouts or fan-out tasks [docs/source/en/guides/sandbox.md:29-36]().

### Sandbox Architecture Overview

```mermaid
flowchart LR
    subgraph "Your Machine"
        Client["huggingface_hub<br/>Sandbox / SandboxPool<br/>(or hf sandbox CLI)"]
    end

    subgraph "Hugging Face Infrastructure"
        Proxy["Jobs Proxy<br/>(Namespace Auth)"]
        subgraph "HF Job (VM)"
            SbxServer["sbx-server<br/>(static binary, port 49983)"]
            SandboxEnv["Sandbox Environment<br/>(exec / files / procs)"]
        end
    end

    Client -- "HTTPS + X-Sandbox-Token" --> Proxy
    Proxy --> SbxServer
    SbxServer -- "Interacts with" --> SandboxEnv
```
Sources: [docs/source/en/concepts/sandbox.md:15-29]()

### Bootstrapping the `sbx-server`

When a sandbox Job starts, a `/bin/sh -c` script fetches the `sbx-server` binary, makes it executable, and then `exec`s it [docs/source/en/concepts/sandbox.md:33-34](). The `sbx-server` is a ~640KB static musl build with no runtime dependencies, allowing it to run in any `x86_64` Linux image [docs/source/en/concepts/sandbox.md:35-36]().

The bootstrap process involves:
*   **Download with Fallback**: The binary is primarily downloaded from the HF CDN using `wget` or `curl`. If these are unavailable, it falls back to copying the binary from a mounted volume of the server's Hub repository [docs/source/en/concepts/sandbox.md:38-42]().
*   **Custom HTTP Server**: `sbx-server` implements HTTP/1.1 by hand to support live output streaming, which requires flushing each chunk as it's produced [docs/source/en/concepts/sandbox.md:43-46]().
*   **Port 49983**: The server listens on a high, uncommon port to avoid conflicts with common development ports [docs/source/en/concepts/sandbox.md:47-48]().

The bootstrap script `_BOOTSTRAP_DOWNLOAD` [src/huggingface_hub/_sandbox.py:128-153]() ensures the downloaded binary's SHA256 digest matches `SANDBOX_SERVER_SHA256` [src/huggingface_hub/_sandbox.py:77]() before execution, preventing unverified code from running.

Sources: [src/huggingface_hub/_sandbox.py:76-77](), [src/huggingface_hub/_sandbox.py:128-153](), [docs/source/en/concepts/sandbox.md:33-48]()

## Authentication

Sandbox access is protected by two layers [docs/source/en/concepts/sandbox.md:47-52]():
1.  **Jobs Proxy Gate**: The Jobs proxy only forwards requests with an HF token that has read access to the job's namespace [docs/source/en/concepts/sandbox.md:49-50]().
2.  **Application Gate**: The `sbx-server` itself requires an `X-Sandbox-Token` header on all requests except `/health` [docs/source/en/concepts/sandbox.md:51-52]().

The sandbox token is derived, not stored, ensuring stateless reconnection [docs/source/en/concepts/sandbox.md:54-55]().

```text
nonce  = random 128-bit hex                       # stored in the job label "hf-sandbox-nonce"
token  = HMAC-SHA256(key=your_hf_token, msg="hf-sandbox:" + nonce)
```
[docs/source/en/concepts/sandbox.md:56-58]()

The `nonce` is public, stored in the job label `NONCE_LABEL` [src/huggingface_hub/_sandbox.py:63](), and the HMAC key is the user's HF token. This allows any machine with the HF token to recompute the sandbox token [docs/source/en/concepts/sandbox.md:59-60]().

### Token Scopes

Different tokens are used for dedicated and pooled sandboxes [docs/source/en/concepts/sandbox.md:70-71]():

| Credential                | Derived How                                     | Authorizes                                                              |
| :------------------------ | :---------------------------------------------- | :---------------------------------------------------------------------- |
| **Dedicated Sandbox Token** | `HMAC(hf_token, nonce)` from job's label        | That sandbox (which is the whole job)                                   |
| **Pool Host Token**       | `HMAC(hf_token, nonce)` from host job's label   | Pool management: create, list, delete sandboxes on that host, recover their tokens |
| **Pooled Sandbox Token**  | Random 256 bits, minted by host server per sandbox | That one sandbox — not a sibling, not the pool                          |

Sources: [src/huggingface_hub/_sandbox.py:63](), [docs/source/en/concepts/sandbox.md:54-79]()

## `Sandbox` Class

The `Sandbox` class [src/huggingface_hub/_sandbox.py:1600-1600]() represents a single sandbox environment, providing methods to interact with it.

### Lifecycle and Connection

*   **`Sandbox.create(...)`**: Creates a new dedicated sandbox. This involves creating a new HF Job with specific labels (`SANDBOX_LABEL`, `MODE_LABEL` set to `MODE_DEDICATED`) [src/huggingface_hub/_sandbox.py:1600-1600](). The job's startup script runs the `sbx-server`.
*   **`Sandbox.connect(id, ...)`**: Reconnects to an existing sandbox using its ID. It fetches job details via `HfApi.get_job_by_id` [src/huggingface_hub/_sandbox.py:1700-1700]() and re-derives the sandbox token from the `NONCE_LABEL` [src/huggingface_hub/_sandbox.py:1700-1700]().
*   **`sandbox.close()`**: Closes the underlying HTTP client connection to the sandbox server [src/huggingface_hub/_sandbox.py:1600-1600]().
*   **`sandbox.kill()`**: Terminates the sandbox by deleting its associated HF Job [src/huggingface_hub/_sandbox.py:1600-1600]().

### Command Execution

*   **`sandbox.run(command, ...)`**: Executes a command within the sandbox and waits for its completion. It supports shell strings or argv lists, environment variables, working directories, timeouts, and live output streaming via `on_stdout`/`on_stderr` callbacks [src/huggingface_hub/_sandbox.py:1600-1600]().
    *   Returns a `SandboxCommandResult` [src/huggingface_hub/_sandbox.py:239-247]() containing `stdout`, `stderr`, and `exit_code`.
    *   Raises `SandboxCommandError` [src/huggingface_hub/errors.py:100-100]() on non-zero exit codes unless `check=False`.
*   **`sandbox.run(command, background=True, ...)`**: Starts a command as a background process without waiting for it.
    *   Returns a `SandboxProcess` [src/huggingface_hub/_sandbox.py:250-259]() object.
*   **`sandbox.processes()`**: Lists all background processes running in the sandbox [src/huggingface_hub/_sandbox.py:1600-1600]().
*   **`sandbox_process.kill()`**: Terminates a specific background process [src/huggingface_hub/_sandbox.py:1600-1600]().

### File Operations

The `sandbox.files` attribute provides an interface for file system interactions [src/huggingface_hub/_sandbox.py:1600-1600]():
*   **`sandbox.files.write(path, content)`**: Writes string, bytes, or file-like content to a file in the sandbox [src/huggingface_hub/_sandbox.py:1600-1600]().
*   **`sandbox.files.read_text(path)` / `read_bytes(path)`**: Reads file content from the sandbox [src/huggingface_hub/_sandbox.py:1600-1600]().
*   **`sandbox.files.upload(local_path, remote_path)`**: Uploads a local file to the sandbox [src/huggingface_hub/_sandbox.py:1600-1600]().
*   **`sandbox.files.download(remote_path, local_path)`**: Downloads a file from the sandbox to the local machine [src/huggingface_hub/_sandbox.py:1600-1600]().
*   **`sandbox.files.list(path)`**: Lists directory contents, returning `FileEntry` objects [src/huggingface_hub/_sandbox.py:1600-1600]().
*   **`sandbox.files.stat(path)`**: Retrieves file metadata [src/huggingface_hub/_sandbox.py:1600-1600]().
*   **`sandbox.files.exists(path)`**: Checks if a path exists [src/huggingface_hub/_sandbox.py:1600-1600]().
*   **`sandbox.files.mkdir(path)`**: Creates a directory [src/huggingface_hub/_sandbox.py:1600-1600]().
*   **`sandbox.files.delete(path)`**: Deletes a file or directory [src/huggingface_hub/_sandbox.py:1600-1600]().

Sources: [src/huggingface_hub/_sandbox.py:239-259](), [src/huggingface_hub/_sandbox.py:1600-1600](), [src/huggingface_hub/errors.py:100-100]()

## `SandboxPool` Class

The `SandboxPool` class [src/huggingface_hub/_sandbox.py:1900-1900]() manages a collection of shared sandboxes running on one or more host Jobs.

### Pool Management

*   **`SandboxPool.create(name, ...)`**: Creates a new sandbox pool. This involves launching a host Job configured to run multiple sandboxes. The host Job is labeled with `SANDBOX_LABEL`, `MODE_LABEL` set to `MODE_POOL`, and `POOL_LABEL` [src/huggingface_hub/_sandbox.py:1900-1900]().
*   **`SandboxPool.connect(name, ...)`**: Connects to an existing sandbox pool. It discovers active host Jobs by listing Jobs with specific labels [src/huggingface_hub/_sandbox.py:1900-1900]().
*   **`pool.create_sandbox(...)`**: Creates a new sandbox within the pool. This sends a request to one of the pool's host servers to provision a new isolated environment [src/huggingface_hub/_sandbox.py:1900-1900]().
*   **`pool.list_sandboxes()`**: Lists all sandboxes currently active within the pool [src/huggingface_hub/_sandbox.py:1900-1900]().
*   **`pool.kill_host(job_id)`**: Terminates a specific host Job within the pool [src/huggingface_hub/_sandbox.py:1900-1900]().
*   **`pool.close()`**: Closes HTTP clients for all managed hosts [src/huggingface_hub/_sandbox.py:1900-1900]().

### Pool Host Discovery and Caching

`SandboxPool` uses a local cache (`_sandbox_cache.py`) to store information about active pool hosts. This allows for faster reconnection and sandbox creation by avoiding repeated API calls to list and inspect Jobs.

*   **`read_pool_cache(pool_id, context)`**: Reads cached pool information from disk [src/huggingface_hub/_sandbox_cache.py:166-166]().
*   **`save_pool_cache(pool_cache, context)`**: Saves pool information to disk [src/huggingface_hub/_sandbox_cache.py:270-270]().
*   **`delete_pool_cache(pool_id, context)`**: Deletes a specific pool's cache entry [src/huggingface_hub/_sandbox_cache.py:330-330]().

The cache uses `CacheContext` [src/huggingface_hub/_sandbox_cache.py:75-75]() to ensure that cached entries are only read back by the same endpoint, credential, and namespace that wrote them, preventing cross-user or cross-namespace cache pollution. `CachedHost` [src/huggingface_hub/_sandbox_cache.py:113-113]() stores essential host details like `job_id`, `base_url`, and `nonce`.

Sources: [src/huggingface_hub/_sandbox.py:1900-1900](), [src/huggingface_hub/_sandbox_cache.py:75-113](), [src/huggingface_hub/_sandbox_cache.py:166-330]()

## `_SandboxServer` (Internal)

The `_SandboxServer` class [src/huggingface_hub/_sandbox.py:300-300]() is an internal representation of the connection to a running `sbx-server` instance within a Job. It handles the low-level HTTP communication.

### Key Responsibilities

*   **Token Derivation**: Computes the `sandbox_token` using `_derive_sandbox_token` [src/huggingface_hub/_sandbox.py:300-300]() from the HF token and the job's public nonce.
*   **HTTP Client Management**: Manages an `httpx2.Client` [src/huggingface_hub/_sandbox.py:300-300]() for making requests to the `sbx-server`.
*   **Health Checks**: Performs initial health checks (`/health` endpoint) to verify server protocol compatibility [src/huggingface_hub/_sandbox.py:300-300]().
*   **Request Dispatch**: Provides methods like `_exec`, `_files_read`, `_files_write`, `_processes_list`, etc., which map directly to `sbx-server` API endpoints [src/huggingface_hub/_sandbox.py:300-300]().

### `_derive_sandbox_token`

This function [src/huggingface_hub/_sandbox.py:2400-2400]() is crucial for stateless authentication. It computes an HMAC-SHA256 hash using the user's HF token as the key and a message constructed from a fixed prefix (`"hf-sandbox:"`) and the job's public nonce. This derived token is then sent in the `X-Sandbox-Token` header.

```mermaid
graph TD
    A[User's HF Token] --> B{HMAC-SHA256 Key}
    C[Public Job Nonce] --> D{Message: "hf-sandbox:" + Nonce}
    B -- Key --> E[HMAC-SHA256]
    D -- Message --> E
    E --> F[X-Sandbox-Token]
```
Sources: [src/huggingface_hub/_sandbox.py:300-300](), [src/huggingface_hub/_sandbox.py:2400-2400]()

## CLI Integration (`hf sandbox`)

The `huggingface_hub` CLI provides commands under `hf sandbox` [src/huggingface_hub/cli/sandbox.py:57-57]() to manage sandboxes.

### Main Commands

*   **`hf sandbox create [image]`**: Creates a new sandbox. By default, it creates a dedicated sandbox. The `--pool <pool_name>` option creates a shared sandbox within a specified pool [src/huggingface_hub/cli/sandbox.py:78-159]().
*   **`hf sandbox exec <sandbox_id> -- <command>`**: Executes a command in a running sandbox. Supports working directories, environment variables, and timeouts [src/huggingface_hub/cli/sandbox.py:169-180]().
*   **`hf sandbox kill <sandbox_id>`**: Terminates a sandbox [src/huggingface_hub/cli/sandbox.py:200-210]().
*   **`hf sandbox ls`**: Lists active sandboxes [src/huggingface_hub/cli/sandbox.py:220-250]().
*   **`hf sandbox files <sandbox_id> <subcommand>`**: Provides file operations (e.g., `hf sandbox files upload`, `download`, `ls`, `cat`) [src/huggingface_hub/cli/sandbox.py:260-400]().

### Pool Commands (`hf sandbox pool`)

*   **`hf sandbox pool create <pool_name>`**: Creates a new sandbox pool host [src/huggingface_hub/cli/sandbox.py:410-440]().
*   **`hf sandbox pool ls`**: Lists active sandbox pools and their hosts [src/huggingface_hub/cli/sandbox.py:450-470]().
*   **`hf sandbox pool kill <pool_name>`**: Terminates a sandbox pool (all its hosts) [src/huggingface_hub/cli/sandbox.py:480-490]().

### Process Commands (`hf sandbox process`)

*   **`hf sandbox process ls <sandbox_id>`**: Lists background processes running in a sandbox [src/huggingface_hub/cli/sandbox.py:40-40]().
*   **`hf sandbox process kill <sandbox_id> <pid>`**: Kills a specific background process [src/huggingface_hub/cli/sandbox.py:40-40]().

Sources: [src/huggingface_hub/cli/sandbox.py:40-490]()

---

