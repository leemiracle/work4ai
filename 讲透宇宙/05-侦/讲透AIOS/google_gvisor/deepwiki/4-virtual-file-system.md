<!-- source: DeepWiki mcp.deepwiki.com · repo google/gvisor · page 4 Virtual File System · fetched 2026-11-16 -->

# Virtual File System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/abi/linux/file.go](pkg/abi/linux/file.go)
- [pkg/sentry/fsimpl/fsconfigfd/BUILD](pkg/sentry/fsimpl/fsconfigfd/BUILD)
- [pkg/sentry/fsimpl/fsconfigfd/fsconfigfd.go](pkg/sentry/fsimpl/fsconfigfd/fsconfigfd.go)
- [pkg/sentry/fsimpl/gofer/BUILD](pkg/sentry/fsimpl/gofer/BUILD)
- [pkg/sentry/fsimpl/gofer/directory.go](pkg/sentry/fsimpl/gofer/directory.go)
- [pkg/sentry/fsimpl/gofer/filesystem.go](pkg/sentry/fsimpl/gofer/filesystem.go)
- [pkg/sentry/fsimpl/gofer/gofer.go](pkg/sentry/fsimpl/gofer/gofer.go)
- [pkg/sentry/fsimpl/gofer/gofer_test.go](pkg/sentry/fsimpl/gofer/gofer_test.go)
- [pkg/sentry/fsimpl/gofer/handle.go](pkg/sentry/fsimpl/gofer/handle.go)
- [pkg/sentry/fsimpl/gofer/regular_file.go](pkg/sentry/fsimpl/gofer/regular_file.go)
- [pkg/sentry/fsimpl/gofer/revalidate.go](pkg/sentry/fsimpl/gofer/revalidate.go)
- [pkg/sentry/fsimpl/gofer/save_restore.go](pkg/sentry/fsimpl/gofer/save_restore.go)
- [pkg/sentry/fsimpl/gofer/special_file.go](pkg/sentry/fsimpl/gofer/special_file.go)
- [pkg/sentry/fsimpl/gofer/symlink.go](pkg/sentry/fsimpl/gofer/symlink.go)
- [pkg/sentry/fsimpl/kernfs/BUILD](pkg/sentry/fsimpl/kernfs/BUILD)
- [pkg/sentry/fsimpl/mountfd/BUILD](pkg/sentry/fsimpl/mountfd/BUILD)
- [pkg/sentry/fsimpl/mountfd/mountfd.go](pkg/sentry/fsimpl/mountfd/mountfd.go)
- [pkg/sentry/fsimpl/tmpfs/BUILD](pkg/sentry/fsimpl/tmpfs/BUILD)
- [pkg/sentry/fsimpl/tmpfs/device_file.go](pkg/sentry/fsimpl/tmpfs/device_file.go)
- [pkg/sentry/fsimpl/tmpfs/directory.go](pkg/sentry/fsimpl/tmpfs/directory.go)
- [pkg/sentry/fsimpl/tmpfs/filesystem.go](pkg/sentry/fsimpl/tmpfs/filesystem.go)
- [pkg/sentry/fsimpl/tmpfs/named_pipe.go](pkg/sentry/fsimpl/tmpfs/named_pipe.go)
- [pkg/sentry/fsimpl/tmpfs/regular_file.go](pkg/sentry/fsimpl/tmpfs/regular_file.go)
- [pkg/sentry/fsimpl/tmpfs/socket_file.go](pkg/sentry/fsimpl/tmpfs/socket_file.go)
- [pkg/sentry/fsimpl/tmpfs/symlink.go](pkg/sentry/fsimpl/tmpfs/symlink.go)
- [pkg/sentry/fsimpl/tmpfs/tar.go](pkg/sentry/fsimpl/tmpfs/tar.go)
- [pkg/sentry/fsimpl/tmpfs/tar_test.go](pkg/sentry/fsimpl/tmpfs/tar_test.go)
- [pkg/sentry/fsimpl/tmpfs/tmpfs.go](pkg/sentry/fsimpl/tmpfs/tmpfs.go)
- [pkg/sentry/fsimpl/tmpfs/tmpfs_test.go](pkg/sentry/fsimpl/tmpfs/tmpfs_test.go)
- [pkg/sentry/syscalls/linux/sys_inotify.go](pkg/sentry/syscalls/linux/sys_inotify.go)
- [pkg/sentry/syscalls/linux/sys_mount.go](pkg/sentry/syscalls/linux/sys_mount.go)
- [pkg/sentry/syscalls/linux/sys_mount_fd.go](pkg/sentry/syscalls/linux/sys_mount_fd.go)
- [pkg/sentry/vfs/BUILD](pkg/sentry/vfs/BUILD)
- [pkg/sentry/vfs/anonfs.go](pkg/sentry/vfs/anonfs.go)
- [pkg/sentry/vfs/dentry.go](pkg/sentry/vfs/dentry.go)
- [pkg/sentry/vfs/file_description.go](pkg/sentry/vfs/file_description.go)
- [pkg/sentry/vfs/file_description_impl_util.go](pkg/sentry/vfs/file_description_impl_util.go)
- [pkg/sentry/vfs/file_description_impl_util_test.go](pkg/sentry/vfs/file_description_impl_util_test.go)
- [pkg/sentry/vfs/filesystem.go](pkg/sentry/vfs/filesystem.go)
- [pkg/sentry/vfs/filesystem_impl_util.go](pkg/sentry/vfs/filesystem_impl_util.go)
- [pkg/sentry/vfs/mount.go](pkg/sentry/vfs/mount.go)
- [pkg/sentry/vfs/namespace.go](pkg/sentry/vfs/namespace.go)
- [pkg/sentry/vfs/options.go](pkg/sentry/vfs/options.go)
- [pkg/sentry/vfs/pathname.go](pkg/sentry/vfs/pathname.go)
- [pkg/sentry/vfs/propagation.go](pkg/sentry/vfs/propagation.go)
- [pkg/sentry/vfs/resolving_path.go](pkg/sentry/vfs/resolving_path.go)
- [pkg/sentry/vfs/vfs.go](pkg/sentry/vfs/vfs.go)
- [test/syscalls/linux/mount.cc](test/syscalls/linux/mount.cc)
- [test/syscalls/linux/mount_fd.cc](test/syscalls/linux/mount_fd.cc)
- [test/syscalls/linux/unlink.cc](test/syscalls/linux/unlink.cc)

</details>



The Virtual File System (VFS) in gVisor serves as a unified interface for accessing different types of filesystems. It manages mount points, filesystems, file operations, and mount namespaces, providing a consistent API for the rest of the sentry to interact with files regardless of their underlying implementation.

For detailed technical information on specific subsystems, see the following child pages:
- [VFS Core and Mount Management](#4.1) — Details on the `VirtualFilesystem` abstraction, path resolution, and mount propagation.
- [Gofer Filesystem](#4.2) — Documentation on the filesystem implementation backed by a 9P/Lisafs server.
- [Tmpfs and In-Memory Filesystems](#4.3) — Details on `tmpfs`, `pipefs`, and RAM-backed storage.
- [Special Filesystems](#4.4) — Documentation on synthetic filesystems like `procfs`, `sysfs`, and `devfs`.

## Architecture Overview

The VFS implementation follows a layered approach that separates interface from implementation. It is analogous to the Linux kernel's VFS layer but implemented in Go.

### Core Entity Relationship

The following diagram maps the high-level VFS concepts to their specific Go types within the `vfs` package.

```mermaid
classDiagram
    class "VirtualFilesystem" as VFS {
        +mountMu virtualFilesystemMutex
        +mounts mountTable
        +mountpoints map[*Dentry]map[*Mount]struct{}
        +fsTypes map[string]*registeredFilesystemType
        +Init(ctx context.Context)
    }

    class "Mount" as Mnt {
        +ID uint64
        +vfs *VirtualFilesystem
        +fs *Filesystem
        +root *Dentry
        +ns *MountNamespace
        +isShared bool
        +leader *Mount
    }

    class "Filesystem" as FS {
        +vfs *VirtualFilesystem
        +fsType FilesystemType
        +impl FilesystemImpl
    }

    class "Dentry" as Dnt {
        +mu sync.Mutex
        +dead bool
        +impl DentryImpl
    }

    class "FileDescription" as FD {
        +statusFlags atomicbitops.Uint32
        +vd VirtualDentry
        +impl FileDescriptionImpl
    }

    class "MountNamespace" as MNS {
        +root *Mount
        +mountpoints map[*Dentry]uint32
    }

    VFS "1" --> "many" Mnt : manages
    Mnt "1" --> "1" FS : references
    Mnt "1" --> "1" Dnt : root
    Mnt "many" --> "1" MNS : belongs to
    FS "1" --> "1" FilesystemImpl : delegates to
    Dnt "1" --> "1" DentryImpl : delegates to
    FD "1" --> "1" FileDescriptionImpl : delegates to
```

Sources: [pkg/sentry/vfs/vfs.go:62-151](), [pkg/sentry/vfs/mount.go:59-131](), [pkg/sentry/vfs/dentry.go:61-82](), [pkg/sentry/vfs/file_description.go:44-88](), [pkg/sentry/vfs/namespace.go:24-61](), [pkg/sentry/vfs/filesystem.go:34-47]()

## Primary Components

### VirtualFilesystem (VFS)
The `VirtualFilesystem` struct is the central registry. It maintains the `mountTable` which maps (parent mount, mount point) pairs to `Mount` objects, enabling path resolution across mount boundaries [pkg/sentry/vfs/vfs.go:68-80](). It also tracks registered `FilesystemType` implementations [pkg/sentry/vfs/vfs.go:129-132]().

### Mounts and Namespaces
A `Mount` represents an instance of a `Filesystem` attached to a specific `Dentry` in a `MountNamespace` [pkg/sentry/vfs/mount.go:43-53](). gVisor supports Linux-style mount propagation, including shared, private, and follower/leader relationships [pkg/sentry/vfs/mount.go:97-112](). For details on propagation logic, see [VFS Core and Mount Management](#4.1).

### Filesystems and Dentries
- **Filesystem**: Represents a single instance of a filesystem. It holds a `FilesystemImpl` which provides the actual logic for operations like `Sync` [pkg/sentry/vfs/filesystem.go:34-47]().
- **Dentry**: Represents a node in the filesystem tree. Each `Dentry` has an associated `DentryImpl` [pkg/sentry/vfs/dentry.go:61-82](). In memory-backed filesystems like `tmpfs`, dentries often map directly to inodes [pkg/sentry/fsimpl/tmpfs/tmpfs.go:109-110]().

### File Descriptions
A `FileDescription` (analogous to Linux `struct file`) represents an open file handle [pkg/sentry/vfs/file_description.go:34-41](). It tracks credentials, status flags (like `O_NONBLOCK`), and the `VirtualDentry` location [pkg/sentry/vfs/file_description.go:44-88]().

## Filesystem Implementations

gVisor includes several built-in filesystem implementations:

| Implementation | Purpose | Code Entity |
|----------------|---------|-------------|
| **Gofer** | Accesses host files via 9P/Lisafs protocol | `gofer.FilesystemType` [pkg/sentry/fsimpl/gofer/gofer.go:183-183]() |
| **Tmpfs** | In-memory application-mutable filesystem | `tmpfs.FilesystemType` [pkg/sentry/fsimpl/tmpfs/tmpfs.go:74-74]() |
| **Anonfs** | Backs files like pipes/sockets without paths | `vfs.anonFilesystemType` [pkg/sentry/vfs/anonfs.go:78-78]() |

### Gofer vs. Tmpfs Operations
The following diagram illustrates how a `Read` syscall is dispatched differently depending on the backend filesystem implementation.

```mermaid
sequenceDiagram
    participant Sentry as "Sentry Kernel"
    participant VFS as "vfs.FileDescription"
    participant Gofer as "gofer.regularFileFD"
    participant Tmpfs as "tmpfs.regularFileFD"

    Sentry->>VFS: Read(ctx, dst, opts)
    VFS->>VFS: Check statusFlags (O_RDONLY/O_RDWR)
    
    alt is Gofer
        VFS->>Gofer: PRead(ctx, dst, offset, opts)
        Gofer->>Gofer: getDentryReadWriter(ctx, d, offset)
        Gofer-->>Sentry: Return data via Lisafs/Host FD
    else is Tmpfs
        VFS->>Tmpfs: PRead(ctx, dst, offset, opts)
        Tmpfs->>Tmpfs: dataMu.RLock()
        Tmpfs-->>Sentry: Return data from MemoryFile (mf)
    end
```

Sources: [pkg/sentry/fsimpl/gofer/regular_file.go:110-169](), [pkg/sentry/fsimpl/tmpfs/regular_file.go:442-475](), [pkg/sentry/vfs/file_description.go:577-589](), [pkg/sentry/fsimpl/tmpfs/tmpfs.go:79-84]()

## Mount Propagation and Resolution
Path resolution is handled via the `resolvingPath` utility, which traverses components and automatically crosses `Mount` boundaries by consulting the `VirtualFilesystem.mounts` table [pkg/sentry/vfs/vfs.go:74-77]().

For more information on how gVisor handles complex path resolution and mount propagation, see [VFS Core and Mount Management](#4.1).

Sources:
- [pkg/sentry/vfs/vfs.go]()
- [pkg/sentry/vfs/mount.go]()
- [pkg/sentry/vfs/filesystem.go]()
- [pkg/sentry/vfs/file_description.go]()
- [pkg/sentry/fsimpl/gofer/gofer.go]()
- [pkg/sentry/fsimpl/tmpfs/tmpfs.go]()

---

