<!-- source: DeepWiki mcp.deepwiki.com · repo firecracker-microvm/firecracker · page 8 API Reference · fetched 2026-11-16 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [FAQ.md](FAQ.md)
- [README.md](README.md)
- [SPECIFICATION.md](SPECIFICATION.md)
- [docs/api_requests/actions.md](docs/api_requests/actions.md)
- [docs/api_requests/patch-network-interface.md](docs/api_requests/patch-network-interface.md)
- [docs/device-api.md](docs/device-api.md)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/kernel-policy.md](docs/kernel-policy.md)
- [docs/logger.md](docs/logger.md)
- [docs/metrics.md](docs/metrics.md)
- [docs/mmds/mmds-design.md](docs/mmds/mmds-design.md)
- [docs/mmds/mmds-user-guide.md](docs/mmds/mmds-user-guide.md)
- [docs/network-setup.md](docs/network-setup.md)
- [docs/rootfs-and-kernel-setup.md](docs/rootfs-and-kernel-setup.md)
- [docs/snapshotting/snapshot-support.md](docs/snapshotting/snapshot-support.md)
- [src/firecracker/swagger/firecracker.yaml](src/firecracker/swagger/firecracker.yaml)

</details>



This document provides a complete reference for the Firecracker REST API. It covers the API architecture, all available endpoints, request/response formats, and operational semantics. For information about higher-level architecture concepts, see [Architecture](#3). For practical usage examples, see [Getting Started](#9.1).

## API Overview

Firecracker exposes a RESTful HTTP API over a Unix domain socket. The API is the sole control interface for configuring, starting, and managing microVMs [src/firecracker/swagger/firecracker.yaml:3-7](). All configuration operations are performed through synchronous HTTP requests, with the API server running in a dedicated thread separate from the VMM and vCPU threads.

### Design Principles

- **Unix Socket Only**: API communication occurs exclusively over Unix domain sockets for security and simplicity. No TCP/IP networking is exposed [src/firecracker/swagger/firecracker.yaml:7-20]().
- **Synchronous Operations**: All API requests are processed synchronously and return success/failure immediately [src/firecracker/swagger/firecracker.yaml:43-44]().
- **Pre-boot vs Runtime**: API endpoints are divided into pre-boot configuration (before machine startup) and runtime operations (after boot). For example, `/balloon` supports `PUT` only pre-boot but `PATCH` at runtime [src/firecracker/swagger/firecracker.yaml:80-110]().
- **Idempotent Where Possible**: Many operations, such as configuring network interfaces or drives, are idempotent before the VM starts.
- **Single VM per Process**: Each Firecracker process manages exactly one microVM through one API socket [SPECIFICATION.md:13-17]().

Sources: [src/firecracker/swagger/firecracker.yaml:1-25](), [SPECIFICATION.md:1-23](), [src/firecracker/swagger/firecracker.yaml:80-110]()

## API Architecture

For details, see [API Architecture](#8.1).

### Communication Model

The API server parses HTTP requests and converts them into internal commands. These commands are sent to the VMM thread for execution via a channel.

**VMM Action Handling Diagram**
```mermaid
graph TB
    Client["Client Process<br/>(curl, SDK)"]
    UnixSocket["Unix Domain Socket<br/>/tmp/firecracker.socket"]
    APIThread["HttpServer Thread"]
    
    subgraph "VMM Thread (EventManager)"
        VmmAction["VmmAction Enum<br/>(src/vmm/src/rpc_interface.rs)"]
        Preboot["PrebootApiController"]
        Runtime["RuntimeApiController"]
        VMM["Vmm Struct<br/>(src/vmm/src/lib.rs)"]
    end

    Client -->|"HTTP/1.1"| UnixSocket
    UnixSocket --> APIThread
    APIThread -->|"VmmAction (Channel)"| VmmAction
    VmmAction -->|"handle_request()"| Preboot
    VmmAction -->|"handle_request()"| Runtime
    Preboot --> VMM
    Runtime --> VMM
```

Sources: [src/firecracker/swagger/firecracker.yaml:3-17](), [SPECIFICATION.md:20-23](), [src/vmm/src/lib.rs:1-10]()

### Request/Response Format

All requests use JSON payloads with `Content-Type: application/json`. Responses return standard HTTP status codes [src/firecracker/swagger/firecracker.yaml:21-24]().

| Status Code | Meaning |
|------------|---------|
| 200 | Success with response body [src/firecracker/swagger/firecracker.yaml:32-35]() |
| 204 | Success with no response body [src/firecracker/swagger/firecracker.yaml:52-53]() |
| 400 | Bad Request - invalid parameters or state [src/firecracker/swagger/firecracker.yaml:54-57]() |
| 500 | Internal Server Error [src/firecracker/swagger/firecracker.yaml:58-61]() |

Sources: [src/firecracker/swagger/firecracker.yaml:1-61]()

### API State Machine

The Firecracker API enforces strict state transitions. Certain endpoints are only available before the VM starts, while others are runtime-only [docs/device-api.md:1-13]().

**API Endpoint Availability**
```mermaid
stateDiagram-v2
    [*] --> NotStarted: Process Start
    NotStarted --> Running: InstanceStart (PUT /actions)
    Running --> Paused: Pause (PATCH /vm)
    Paused --> Running: Resume (PATCH /vm)
    Running --> Exit: Guest Shutdown / Reset
    
    note left of NotStarted
        Allowed:
        /boot-source
        /machine-config
        /drives (PUT)
        /network-interfaces (PUT)
        /snapshot/load
    end note
    
    note right of Running
        Allowed:
        /mmds (PATCH)
        /balloon (PATCH)
        /drives (PATCH)
        /network-interfaces (PATCH)
        /vm (Pause)
    end note
```

Sources: [docs/device-api.md:15-35](), [src/firecracker/swagger/firecracker.yaml:80-110](), [docs/api_requests/actions.md:9-12]()

## MicroVM Lifecycle APIs

For details, see [MicroVM Lifecycle APIs](#8.2).

- **`/actions`**: Used for one-time triggers like `InstanceStart` (booting the VM), `FlushMetrics`, or `SendCtrlAltDel` (graceful reboot/shutdown on x86) [docs/api_requests/actions.md:9-34]().
- **`/vm`**: Manages the runtime state of the microVM, specifically allowing `Pause` and `Resume` operations to halt or restart vCPU execution [docs/device-api.md:31]().

Sources: [docs/api_requests/actions.md:1-63](), [src/firecracker/swagger/firecracker.yaml:41-62]()

## Configuration APIs

For details, see [Configuration APIs](#8.3).

- **`/boot-source`**: Defines the kernel image path (supporting ELF, `bzImage` on x86_64, and PVH), optional initrd, and the kernel command line (`boot_args`) [docs/device-api.md:45-47](), [CHANGELOG.md:29-32]().
- **`/machine-config`**: Configures the number of vCPUs, memory size (MiB), SMT status, and `huge_pages` (None/2M/Transparent) [docs/device-api.md:24](), [CHANGELOG.md:20-24]().
- **`/cpu-config`**: Allows applying modifiers to CPUID, MSRs, or registers to customize guest-visible CPU features [docs/device-api.md:48-50]().

Sources: [docs/device-api.md:45-51](), [src/firecracker/swagger/firecracker.yaml:26-40](), [CHANGELOG.md:20-32]()

## Device Configuration APIs

For details, see [Device Configuration APIs](#8.4).

- **`/drives/{id}`**: Configures VirtIO-Block or vhost-user-block devices. Supports live updates via `PATCH` for rate limiting and host path changes. Now supports `VIRTIO_BLK_F_BLK_SIZE` and `VIRTIO_BLK_F_TOPOLOGY` [docs/device-api.md:56-62](), [CHANGELOG.md:55-58]().
- **`/network-interfaces/{id}`**: Configures VirtIO-Net devices, including host TAP interface and rate limiters. Supports `PATCH` for rate limit updates [docs/api_requests/patch-network-interface.md:1-32]().
- **`/vsock`**: Configures the VirtIO-Vsock device. Includes host-to-guest throughput optimizations and RX fixes for pause/resume cycles [docs/device-api.md:32](), [CHANGELOG.md:74-81](), [CHANGELOG.md:94-106]().
- **`/balloon`**: Configures dynamic memory reclamation and statistics via VirtIO-Balloon [src/firecracker/swagger/firecracker.yaml:63-130]().
- **`/pmem`**: Configures VirtIO-Pmem devices for persistent memory [docs/device-api.md:34]().
- **`/entropy`**: Configures VirtIO-RNG device [docs/device-api.md:33]().
- **`/serial`**: Configures the 8250 serial device with optional rate limiting [docs/device-api.md:35]().
- **PCI Support**: Enabled via `--enable-pci` flag, allowing VirtIO devices to use PCI transport for higher throughput [docs/getting-started.md:210-216]().

Sources: [docs/device-api.md:17-35](), [src/firecracker/swagger/firecracker.yaml:63-130](), [docs/api_requests/patch-network-interface.md:1-56](), [CHANGELOG.md:55-106]()

## Snapshot APIs

For details, see [Snapshot APIs](#8.5).

- **`/snapshot/create`**: Creates a snapshot of a `Paused` microVM. Includes an optional `sync_snapshot_files` field to control `fsync` behavior for faster creation [docs/device-api.md:52-55](), [CHANGELOG.md:37-45]().
- **`/snapshot/load`**: Loads a microVM from a snapshot. Now includes a `huge_pages` field to select host page configuration during restoration [docs/device-api.md:65-68](), [CHANGELOG.md:33-36]().

Sources: [docs/device-api.md:29-30](), [docs/device-api.md:52-68](), [CHANGELOG.md:33-45]()

## MMDS (Metadata Service)

For details, see [MMDS (Metadata Service)](#8.6).

The MicroVM Metadata Service (MMDS) provides a local JSON data store accessible to the guest. It consists of a backend (API), a `Mmds` data store, and the *Dumbo* network stack [docs/mmds/mmds-design.md:1-7]().
- **`/mmds`**: Interface to `GET`, `PUT`, or `PATCH` the JSON content in the store [src/vmm/src/mmds/data_store.rs:138-165]().
- **`/mmds/config`**: Configures the MMDS version (`V1` or `V2`), IPv4 address, and which network interfaces can access the service [docs/mmds/mmds-user-guide.md:42-73]().

Sources: [docs/mmds/mmds-design.md:1-51](), [src/vmm/src/mmds/data_store.rs:12-21](), [docs/mmds/mmds-user-guide.md:7-105]()

## Metrics and Logging APIs

For details, see [Metrics and Logging APIs](#8.7).

- **`/logger`**: Configures the destination (named pipe or file) and level for Firecracker's internal logs [docs/device-api.md:23]().
- **`/metrics`**: Configures the destination for periodic JSON metrics. Supports new optional fields: `emit_id` (instance ID emission) and `properties` (operator-defined key-value pairs) [docs/metrics.md:3-6](), [CHANGELOG.md:15-19]().
- **Flush Metrics**: Triggered via `PUT /actions` with `FlushMetrics` action type [docs/api_requests/actions.md:22-32]().

Sources: [docs/metrics.md:1-88](), [SPECIFICATION.md:57-60](), [docs/api_requests/actions.md:22-32](), [CHANGELOG.md:15-19]()

---

