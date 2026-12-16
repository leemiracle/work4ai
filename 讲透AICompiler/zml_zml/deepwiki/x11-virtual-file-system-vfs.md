<!-- source: DeepWiki mcp.deepwiki.com · repo zml/zml · extra page Virtual File System (vfs) · fetched 2026-11-17 -->

# Virtual File System (vfs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD.bazel](BUILD.bazel)
- [examples/io/BUILD.bazel](examples/io/BUILD.bazel)
- [examples/io/main.zig](examples/io/main.zig)
- [tools/zls.sh](tools/zls.sh)
- [vfs/BUILD.bazel](vfs/BUILD.bazel)
- [vfs/base.zig](vfs/base.zig)
- [vfs/file.zig](vfs/file.zig)
- [vfs/gcs.zig](vfs/gcs.zig)
- [vfs/hf.zig](vfs/hf.zig)
- [vfs/http.zig](vfs/http.zig)
- [vfs/parallel_read.zig](vfs/parallel_read.zig)
- [vfs/s3.zig](vfs/s3.zig)
- [vfs/vfs.zig](vfs/vfs.zig)
- [zml/safetensors.zig](zml/safetensors.zig)

</details>



The Virtual File System (vfs) layer in ZML provides a unified abstraction over diverse storage backends and protocols, enabling seamless access to local files, HTTP(S) resources, and remote object stores like Hugging Face (hf), Amazon S3 (s3), and Google Cloud Storage (gs). This abstraction enables transparent scheme-based routing, concurrent parallel reads, and efficient streaming of large model weights into the tensor loading subsystem (`TensorStore`).

This document presents a detailed technical overview of the vfs implementation, covering scheme registration, the parallel reading mechanism (`parallel_read`), and how remote model weights are streamed to `TensorStore` for efficient model loading.

---

## 1. Overview and Architecture

The primary role of the vfs layer is to abstract file-like I/O operations over multiple schemes or protocols, allowing client code to open URIs of form `<scheme>://<path>` without needing to care about the underlying transport mechanism.

Supported schemes include:
- `file` for local file system access,
- `http` and `https` for HTTP(S) GET requests,
- `hf` for Hugging Face model hosting,
- `s3` for Amazon S3 storage,
- `gs` for Google Cloud Storage.

The core vfs object holds a map of scheme strings to backend I/O implementations (`std.Io`), and dispatches open/read/etc. operations accordingly.

Typical usage steps:
1. Instantiate backend-specific vfs objects (e.g. `vfs.File`, `vfs.HTTP`, `vfs.HF`, `vfs.S3`, `vfs.GCS`).
2. Register each backend with the main `vfs.VFS` instance, associating each scheme to its backend.
3. Perform file/directory and streaming I/O operations via the unified `vfs.VFS` interface.

This is exemplified in the `examples/io/main.zig` sample, showing registration and commands like `cat`, `ls`, `stat`, and loading weights.

### Key Components

- **`vfs.VFS`**: Main VFS manager that holds mappings from scheme names to backend I/O handlers.
- **Scheme-specific backends** (`vfs.file.File`, `vfs.http.HTTP`, `vfs.hf.HF`, `vfs.s3.S3`, `vfs.gcs.GCS`): Implement the `std.Io` interface to provide remote or local file semantics.
- **`parallel_read`**: A generic concurrent worker pool mechanism for efficient downloading of file chunks.
- **`TensorStore` integration (in loader code)**: Uses VFS to stream tensor data from remote backends into memory or buffers, enabling model loading without full download first.

---

## 2. Scheme Registration and Dispatch (`vfs/vfs.zig`)

`vfs.VFS` acts as a registry and dispatcher of file system backends by scheme string.

### Initialization and Registration

- `vfs.VFS.init(allocator, base_io)` creates a new VFS instance.
- Backends are registered using `vfs.VFS.register(scheme, backend_io)`, mapping scheme strings (e.g., `"file"`, `"https"`, `"hf"`) to concrete `std.Io` implementations.
- The registry uses a thread-safe hashmap keyed on scheme strings.
- The root directory handle (for local cwd) and standard input/output handles are initialized internally.

### Path Resolution and Backend Lookup

- When performing operations, vfs parses paths: if the path contains a scheme prefix matching a registered scheme (e.g., `hf://repo/model`), it selects that backend.
- For relative paths or those without a scheme, it defaults to the base I/O (typically local `file` system).
- Example: `hf://` scheme is dispatched to Hugging Face backend.

### I/O Method Forwarding

- VFS implements the `std.Io` interface by forwarding calls (open, read, stat, etc.) to the appropriate registered backend based on scheme matching.
- Locking (`mutex`) is used in registration and handle management to ensure concurrency safety.
- File and directory handles are managed internally along with their backend association.

The following diagram illustrates the VFS scheme registration and dispatch architecture:

```mermaid
flowchart TD
    NATURAL["Natural Language Space"] -->|User requests URI| VFS["vfs.VFS"]
    VFS -->|Lookup scheme| BackendMap["scheme -> std.Io Backends"]
    BackendMap -- "file" --> FileFS["vfs.file.File"]
    BackendMap -- "http" / "https" --> HTTPFS["vfs.http.HTTP"]
    BackendMap -- "hf" --> HFFS["vfs.hf.HF"]
    BackendMap -- "s3" --> S3FS["vfs.s3.S3"]
    BackendMap -- "gs" --> GCSFS["vfs.gcs.GCS"]
    VFS -- "forward I/O" --> SelectedBackend["Selected Backend: std.Io"]

    style FileFS fill:none,stroke-width:0
    style HTTPFS fill:none,stroke-width:0
    style HFFS fill:none,stroke-width:0
    style S3FS fill:none,stroke-width:0
    style GCSFS fill:none,stroke-width:0
```

Sources: `vfs/vfs.zig:1-181`(), `examples/io/main.zig:19-60`()

---

## 3. Parallel Reading of Remote Files (`vfs/parallel_read.zig`)

Downloading large remote files efficiently is a key feature, for which the vfs layer leverages `parallel_read`.

### Design Goals

- Perform HTTP range requests concurrently over multiple chunks of a remote file.
- Handle retries with exponential backoff on transient errors.
- Aggregate downloaded chunks into pre-allocated memory buffers matching tensor offset layouts.
- Provide generic parallelism logic independent of specific backends.

### Key Concepts and Data Structures

- **`InitOpts`**: Configuration specifying chunk size, number of workers, queue capacity, retry limits, and delay timings.
- **`BatchState`**: Tracks the number of pending chunks and error state for a batch.
- **`Pool(Job)`**: A generic worker pool type parameterized with a `Job` struct describing a chunk download task.
- **`Job`**: Holds metadata about the chunk, its file offset, destination buffers, and reference back to the batch.

### Workflow

1. The client prepares a batch of jobs covering the entire file (`file_size`) split into chunks.
2. Jobs are enqueued into the pool's job queue.
3. Worker coroutines in `Pool` concurrently dequeue jobs and perform HTTP range GETs.
4. `perform()` method on `Job` issues the HTTP request with appropriate range headers and authorization.
5. On success, downloaded data is streamed directly into the provided buffers.
6. In case of recoverable failures, jobs are retried with increasing delays.
7. When all chunks complete, the batch signals completion.

This design enables high throughput when downloading large model weight files from HTTP-based backends (`hf`, `s3`, `gs`).

---

## 4. Backends Implementation Details

### 4.1 File Backend (`vfs/file.zig`)

- Implements pure local filesystem access using `std.Io.Dir` and `std.Io.File`.
- Supports optional direct I/O for aligned reads to optimize large sequential accesses.
- Maintains handle pools and synchronizes between buffered and direct I/O handles.
- Implements all standard file and directory operations.
- Optimized for large file reads with aligned buffers for zero-copy or DMA-based transfers.

### 4.2 HTTP Backend (`vfs/http.zig`)

- Implements basic HTTP/HTTPS transport using `std.http.Client`.
- Supports range GET with retries on transient network errors.
- Used as the base component for other HTTP-based backends like Hugging Face, S3, and GCS.

### 4.3 Hugging Face Backend (`vfs/hf.zig`)

- Extends HTTP backend with Hugging Face authentication and API logic.
- Supports querying Hugging Face API for model metadata, LFS (Large File Storage) pointer resolution.
- Uses `parallel_read` and a worker pool to fetch model weights in parallel HTTP requests with range headers.
- Manages authentication tokens and rate limiting gracefully.
- Provides JSON API parsing for directory tree listing.

### 4.4 Amazon S3 Backend (`vfs/s3.zig`)

- Implements S3 access with AWS Signature Version 4-based request signing.
- Supports concurrent range GET chunk downloads with retry logic via `parallel_read`.
- Uses standard HTTP client but injects auth headers per request.
- Supports automatic region and credential detection or environment-configured credentials.
- Error and retry handling includes transient network and HTTP errors.

### 4.5 Google Cloud Storage Backend (`vfs/gcs.zig`)

- Similar to S3 but uses Google OAuth credentials and token refresh.
- Detects GCP environment for metadata server usage.
- Implements signed requests for OAuth2 token-based authentication.
- Uses `parallel_read` to download file chunks concurrently.
- Handles rate limits and exponential backoff.

---

## 5. Streaming Remote Model Weights into TensorStore

`TensorStore` is responsible for model weight tensor loading from storage into memory.

### Integration with VFS and Parallel Read

- When loading tensors, `TensorStore` uses the registered vfs backend instance to open a remote file.
- To avoid monolithic downloads, large tensor parts are loaded via `parallel_read` abstraction:
  - The tensor's byte ranges are split into fixed-size chunks (e.g., 16 MiB).
  - The chunk requests are dispatched concurrently to the backend.
- Data is streamed directly into memory buffers allocated for the tensor, respecting alignment and offset requirements.
- This streaming is managed through the `TensorReader` interface, which wraps around the vfs `File.Reader` abstraction.
- `parallel_read` batch jobs call the backend's HTTP client with the appropriate range headers.
- Error handling, retries, and backoff ensure robustness during model weight streaming.

This design allows scalable, high-throughput model loading from remote sources, reducing wait times and memory footprint by streaming only requested chunks.

The diagram below illustrates this flow from user invoking weight load to concurrent parallel chunk downloads:

```mermaid
sequenceDiagram
    actor User as "Loader/TensorStore"
    participant VFS as "vfs.VFS"
    participant Backend as "Scheme Backend (HF, S3, GS, etc.)"
    participant Pool as "parallel_read.Pool"
    participant HTTP as "std.http.Client"

    User->>VFS: Request open tensor weight file URI
    VFS->>Backend: Dispatch open/read requests
    User->>Pool: Submit chunk download jobs
    Pool->>Backend: Range GET requests (parallel)
    Backend->>HTTP: HTTP GET with Range headers + Auth
    HTTP-->>Backend: HTTP Response chunk
    Backend-->>Pool: Feed chunk data to buffer
    Pool-->>User: Signals batch completion
    User->>TensorStore: Assemble tensor data from chunks
```

Sources: `vfs/parallel_read.zig:1-153`(), `vfs/hf.zig:1-156`(), `vfs/s3.zig:1-186`(), `vfs/gcs.zig:1-180`(), `zml/safetensors.zig:82-197`(), `examples/io/main.zig:32-60`()

---

## 6. Code Entities Reference

| Concept                         | Code Entity / Function                                   | File & Lines                      |
|--------------------------------|---------------------------------------------------------|----------------------------------|
| VFS core structure              | `VFS` struct                                            | `vfs/vfs.zig:16-91`              |
| Scheme backend registration    | `VFS.register()`                                        | `vfs/vfs.zig:50-55`              |
| Handle management              | `openHandle()`, `closeHandle()`                         | `vfs/vfs.zig:93-110`, `vfs/file.zig:130-145` |
| Parallel read pool             | `parallel_read.Pool(Job)`                               | `vfs/parallel_read.zig:55-153`   |
| Parallel read batch and jobs  | `BatchState`, `Job.perform()`                           | `vfs/parallel_read.zig:23-153`, `vfs/hf.zig:10-157`, `vfs/s3.zig:143-186` |
| HTTP request with Range header | `Job.perform()`                                          | `vfs/hf.zig:27-155`, `vfs/s3.zig:161-185`, `vfs/gcs.zig:136-180` |
| Tensor file streaming          | `TensorReader` struct                                    | `zml/safetensors.zig:67-197`     |
| Usage example (CLI playground) | `examples/io/main.zig:main`                              | `examples/io/main.zig:19-171`    |

---

## Summary

The ZML vfs layer presents a modular, extensible virtual file system abstraction for multiple remote/local file access schemes. Its key strengths include:

- **Scheme registration and dispatching** to route URIs transparently.
- **Robust concurrency** via the `parallel_read` worker pool to download large files efficiently.
- **Backend authentications**, such as AWS SigV4, OAuth, and Hugging Face tokens.
- **Streaming integration** with the `TensorStore` loader to incrementally fetch and assemble large model tensors remotely.
- **Consistent and thread-safe handle management** for scalable high performance in concurrent environments.

This architecture enables ZML to transparently load large pre-trained models over HTTP(S) or cloud object storage sources with minimal latency and resource overhead.

---

# Diagrams Summary

### Diagram 1: VFS Scheme Registration and Dispatch

```mermaid
flowchart TD
    NATURAL["User request: open URI"] --> VFS["vfs.VFS"]
    VFS -->|Lookup scheme| Backends["Registered backend std.Io per scheme"]
    Backends -- "file" --> FileBackend["vfs.file.File"]
    Backends -- "hf" --> HFBackend["vfs.hf.HF"]
    Backends -- "s3" --> S3Backend["vfs.s3.S3"]
    Backends -- "gs" --> GCSBackend["vfs.gcs.GCS"]
    Backends -- "https" --> HTTPBackend["vfs.http.HTTP"]
    VFS -->|Forward operations| SelectedBackend["Selected std.Io Backend"]
```

### Diagram 2: Remote Model Weight Streaming Flow

```mermaid
sequenceDiagram
    actor Loader as "TensorStore/Loader"
    participant VFS as "vfs.VFS"
    participant Backend as "Backend (hf/s3/gs)"
    participant Pool as "parallel_read.Pool"
    participant HTTP as "std.http.Client"

    Loader->>VFS: Open Remote Tensor File URI
    VFS->>Backend: Dispatch Open/Read Calls
    Loader->>Pool: Submit Parallel Chunk Jobs
    Pool->>Backend: HTTP Range GET Requests Concurrently
    Backend->>HTTP: Send HTTP Requests (with Auth)
    HTTP-->>Backend: Receive Data Chunks
    Backend-->>Pool: Write chunks to Buffers
    Pool-->>Loader: Notify Completion
    Loader->>TensorStore: Construct Tensor from Chunks
```

---

Sources summary:
- `vfs/vfs.zig:1-181`()
- `vfs/parallel_read.zig:1-153`()
- `vfs/hf.zig:1-156`()
- `vfs/s3.zig:1-186`()
- `vfs/gcs.zig:1-180`()
- `vfs/file.zig:1-194`()
- `zml/safetensors.zig:67-197`()
- `examples/io/main.zig:19-171`()

---

