<!-- source: DeepWiki mcp.deepwiki.com · repo rivet-dev/agentos · page 4 Filesystem & Storage · fetched 2026-11-16 -->

# Filesystem & Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/execution/assets/runners/wasi-module.js](crates/execution/assets/runners/wasi-module.js)
- [crates/native-sidecar/tests/filesystem.rs](crates/native-sidecar/tests/filesystem.rs)
- [crates/vfs/assets/base-filesystem.json](crates/vfs/assets/base-filesystem.json)
- [crates/vfs/package-format/v1.bare](crates/vfs/package-format/v1.bare)
- [crates/vfs/src/engine/engines/object.rs](crates/vfs/src/engine/engines/object.rs)
- [crates/vfs/src/posix/overlay_fs.rs](crates/vfs/src/posix/overlay_fs.rs)
- [crates/vfs/src/posix/vfs.rs](crates/vfs/src/posix/vfs.rs)
- [crates/vfs/tests/conformance.rs](crates/vfs/tests/conformance.rs)
- [crates/vfs/tests/posix_root_fs.rs](crates/vfs/tests/posix_root_fs.rs)
- [crates/vfs/tests/posix_vfs.rs](crates/vfs/tests/posix_vfs.rs)
- [examples/filesystem/mount-custom-vfs.ts](examples/filesystem/mount-custom-vfs.ts)
- [packages/agentos-toolchain/src/generated-package-format.ts](packages/agentos-toolchain/src/generated-package-format.ts)
- [packages/core/tests/mount-reconfigure.test.ts](packages/core/tests/mount-reconfigure.test.ts)
- [packages/core/tests/mount.test.ts](packages/core/tests/mount.test.ts)
- [packages/runtime-core/src/kernel-proxy.ts](packages/runtime-core/src/kernel-proxy.ts)
- [website/src/content/docs/docs/agent-to-agent.mdx](website/src/content/docs/docs/agent-to-agent.mdx)
- [website/src/content/docs/docs/approvals.mdx](website/src/content/docs/docs/approvals.mdx)
- [website/src/content/docs/docs/crash-course.mdx](website/src/content/docs/docs/crash-course.mdx)
- [website/src/content/docs/docs/filesystem.mdx](website/src/content/docs/docs/filesystem.mdx)
- [website/src/content/docs/docs/permissions.mdx](website/src/content/docs/docs/permissions.mdx)

</details>



AgentOS implements a multi-layered virtual filesystem stack that provides every VM with a consistent POSIX-like environment. The system uses an overlay filesystem to combine a read-only base layer (containing system binaries and core utilities) with a mutable, copy-on-write (COW) layer for persistent or ephemeral changes.

The filesystem architecture is designed to support high-performance local operations while allowing external storage systems (like S3 or Google Drive) to be mounted directly into the guest's directory tree.

### High-Level Architecture

The filesystem stack is composed of three primary components: the **Virtual Filesystem (VFS) Trait**, the **Overlay FS**, and the **Mount Plugin System**.

```mermaid
graph TD
    subgraph "Guest VM Space"
        API["Filesystem API (read/write/stat)"]
        Guard["Path Guard (POSIX Normalization)"]
        Shell["Shell & Exec (sh/spawn)"]
    end

    subgraph "Kernel VFS Layer"
        VFS_Trait["VirtualFileSystem Trait"]
        Overlay["OverlayFilesystem (COW)"]
        MountTable["MountTable / Mount Registry"]
    end

    subgraph "Storage Backends"
        Base["Base Layer (assets/base-filesystem.json)"]
        Mem["MemoryFileSystem (Mutable)"]
        Host["HostDirFilesystem"]
        S3["S3/Object Storage Plugin"]
    end

    API --> Guard
    Guard --> VFS_Trait
    VFS_Trait --> Overlay
    Overlay --> Base
    Overlay --> Mem
    VFS_Trait --> MountTable
    MountTable --> Host
    MountTable --> S3
    Shell --> API
```
**Sources:** [crates/native-sidecar/tests/filesystem.rs:11-16](), [website/src/content/docs/docs/filesystem.mdx:7-17](), [packages/runtime-core/src/kernel-proxy.ts:16-18]()

---

### Virtual Filesystem (VFS) & Overlay

The core of the storage engine is the `VirtualFileSystem` trait (Rust) and interface (TypeScript) [packages/runtime-core/src/test-runtime.ts:16](). This abstraction allows the kernel to treat different storage backends uniformly. 

Every VM starts with an **Overlay Filesystem** [crates/vfs/src/posix/overlay_fs.rs:1-10](). This combines a read-only "lower" layer—the **Base Filesystem**—with a "upper" layer that captures all writes. The base layer is bootstrapped from a predefined manifest [crates/vfs/assets/base-filesystem.json:1-10]().

**Key Concepts:**
*   **Copy-on-Write (COW):** Files in the lower layer are only copied to the upper layer when a write operation is initiated.
*   **Whiteouts:** Deleting a file that exists in the lower layer creates a "whiteout" entry in the upper layer to hide it from the view.
*   **Snapshots:** The mutable state can be exported as a `SidecarResourceSnapshot` [packages/runtime-core/src/sidecar-process.ts:26](), allowing the VM state to persist across sleep/wake cycles [website/src/content/docs/docs/filesystem.mdx:7-8]().

For details, see [Virtual Filesystem (VFS) & Overlay](#4.1).

**Sources:** [crates/vfs/src/posix/overlay_fs.rs:1-10](), [website/src/content/docs/docs/filesystem.mdx:7-8](), [packages/runtime-core/src/kernel-proxy.ts:26-29]()

---

### Mount Plugins & External Storage

AgentOS supports attaching external storage to specific paths in the VM via the `mountFs` API [website/src/content/docs/docs/filesystem.mdx:53-55](). Mounts are defined using a `MountConfig` which specifies the plugin type and its specific configuration.

| Mount Type | Code Entity | Description |
| :--- | :--- | :--- |
| **Native Mount** | `NativeMountConfig` | High-performance mounts handled by the sidecar (e.g., `host_dir`, `s3`, `google_drive`) [packages/runtime-core/src/kernel-proxy.ts:39-45](). |
| **Host Directory** | `HostDirFilesystem` | Maps a directory on the host machine into the VM with symlink escape protection [crates/native-sidecar/tests/filesystem.rs:50-55](). |
| **JS Bridge** | `LocalCompatMount` | Allows TypeScript-defined filesystems to be bridged to the Rust sidecar [packages/runtime-core/src/kernel-proxy.ts:273-277](). |
| **Memory** | `MemoryFileSystem` | An ephemeral in-memory backend for temporary storage [crates/native-sidecar/tests/filesystem.rs:15](). |

Mounts can be configured as `readOnly` [packages/runtime-core/src/kernel-proxy.ts:36](). The sidecar manages these plugins via `SidecarMountDescriptor` [packages/runtime-core/src/kernel-proxy.ts:49-55]().

For details, see [Mount Plugins & External Storage](#4.2).

**Sources:** [packages/runtime-core/src/kernel-proxy.ts:31-73](), [website/src/content/docs/docs/filesystem.mdx:9-59](), [packages/core/tests/mount.test.ts:120-132]()

---

### Filesystem API & Shell Execution

The `AgentOs` class provides a high-level API for interacting with the filesystem, including `readFile`, `writeFile`, `stat`, and `move` [packages/core/tests/mount.test.ts:8-32](). Every call passes through path normalization to ensure POSIX compliance.

**System Interaction Diagram:**

```mermaid
sequenceDiagram
    participant User as "Client API (TS/Rust)"
    participant Proxy as "KernelProxy / Sidecar Client"
    participant Sidecar as "agent-os-sidecar"
    participant VFS as "HostDir / Memory FS"

    User->>Proxy: writeFile("/data/foo.txt", "content")
    Proxy->>Sidecar: JSON-RPC: fs_write
    Sidecar->>VFS: write_file_with_mode()
    VFS-->>Sidecar: Success (0o600)
    Sidecar-->>User: void
```

**Features:**
*   **Permissions:** Filesystem access is governed by a kernel-level permission policy [website/src/content/docs/docs/permissions.mdx:7-14](). Rules can be defined by glob paths and specific operations like `read` or `write` [website/src/content/docs/docs/permissions.mdx:70-72]().
*   **Shell Management:** The system provides `ShellHandle` and `PTY` support for interactive sessions [packages/runtime-core/src/kernel-proxy.ts:15]().
*   **WASI Support:** A WASI preview1 runner bridges guest syscalls (like `fd_read`, `path_open`) to the host filesystem implementation [crates/execution/assets/runners/wasi-module.js:131-154]().

For details, see [Filesystem API & Shell Execution](#4.3).

**Sources:** [website/src/content/docs/docs/filesystem.mdx:63-86](), [packages/runtime-core/src/kernel-proxy.ts:15-18](), [crates/execution/assets/runners/wasi-module.js:131-154](), [website/src/content/docs/docs/permissions.mdx:70-72]()

---

