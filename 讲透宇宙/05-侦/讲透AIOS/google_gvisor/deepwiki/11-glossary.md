<!-- source: DeepWiki mcp.deepwiki.com · repo google/gvisor · page 11 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/abi/linux/BUILD](pkg/abi/linux/BUILD)
- [pkg/abi/linux/file.go](pkg/abi/linux/file.go)
- [pkg/abi/nvgpu/classes.go](pkg/abi/nvgpu/classes.go)
- [pkg/abi/nvgpu/ctrl.go](pkg/abi/nvgpu/ctrl.go)
- [pkg/abi/nvgpu/frontend.go](pkg/abi/nvgpu/frontend.go)
- [pkg/abi/nvgpu/nvgpu.go](pkg/abi/nvgpu/nvgpu.go)
- [pkg/abi/nvgpu/uvm.go](pkg/abi/nvgpu/uvm.go)
- [pkg/sentry/devices/nvproxy/BUILD](pkg/sentry/devices/nvproxy/BUILD)
- [pkg/sentry/devices/nvproxy/frontend.go](pkg/sentry/devices/nvproxy/frontend.go)
- [pkg/sentry/devices/nvproxy/frontend_unsafe.go](pkg/sentry/devices/nvproxy/frontend_unsafe.go)
- [pkg/sentry/devices/nvproxy/nvproxy.go](pkg/sentry/devices/nvproxy/nvproxy.go)
- [pkg/sentry/devices/nvproxy/object.go](pkg/sentry/devices/nvproxy/object.go)
- [pkg/sentry/devices/nvproxy/save_restore.go](pkg/sentry/devices/nvproxy/save_restore.go)
- [pkg/sentry/devices/nvproxy/save_restore_unsafe.go](pkg/sentry/devices/nvproxy/save_restore_unsafe.go)
- [pkg/sentry/devices/nvproxy/seccomp_filters.go](pkg/sentry/devices/nvproxy/seccomp_filters.go)
- [pkg/sentry/devices/nvproxy/uvm.go](pkg/sentry/devices/nvproxy/uvm.go)
- [pkg/sentry/devices/nvproxy/uvm_unsafe.go](pkg/sentry/devices/nvproxy/uvm_unsafe.go)
- [pkg/sentry/devices/nvproxy/version.go](pkg/sentry/devices/nvproxy/version.go)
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
- [pkg/sentry/fsimpl/testutil/BUILD](pkg/sentry/fsimpl/testutil/BUILD)
- [pkg/sentry/fsimpl/testutil/kernel.go](pkg/sentry/fsimpl/testutil/kernel.go)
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
- [pkg/sentry/kernel/BUILD](pkg/sentry/kernel/BUILD)
- [pkg/sentry/kernel/kernel.go](pkg/sentry/kernel/kernel.go)
- [pkg/sentry/kernel/task.go](pkg/sentry/kernel/task.go)
- [pkg/sentry/kernel/task_clone.go](pkg/sentry/kernel/task_clone.go)
- [pkg/sentry/kernel/task_exec.go](pkg/sentry/kernel/task_exec.go)
- [pkg/sentry/kernel/task_exit.go](pkg/sentry/kernel/task_exit.go)
- [pkg/sentry/kernel/task_start.go](pkg/sentry/kernel/task_start.go)
- [pkg/sentry/kernel/thread_group.go](pkg/sentry/kernel/thread_group.go)
- [pkg/sentry/kernel/threads.go](pkg/sentry/kernel/threads.go)
- [pkg/sentry/platform/kvm/BUILD](pkg/sentry/platform/kvm/BUILD)
- [pkg/sentry/platform/kvm/address_space.go](pkg/sentry/platform/kvm/address_space.go)
- [pkg/sentry/platform/kvm/bluepill.go](pkg/sentry/platform/kvm/bluepill.go)
- [pkg/sentry/platform/kvm/bluepill_amd64.go](pkg/sentry/platform/kvm/bluepill_amd64.go)
- [pkg/sentry/platform/kvm/bluepill_amd64.s](pkg/sentry/platform/kvm/bluepill_amd64.s)
- [pkg/sentry/platform/kvm/bluepill_amd64_unsafe.go](pkg/sentry/platform/kvm/bluepill_amd64_unsafe.go)
- [pkg/sentry/platform/kvm/bluepill_arm64.go](pkg/sentry/platform/kvm/bluepill_arm64.go)
- [pkg/sentry/platform/kvm/bluepill_arm64.s](pkg/sentry/platform/kvm/bluepill_arm64.s)
- [pkg/sentry/platform/kvm/bluepill_arm64_unsafe.go](pkg/sentry/platform/kvm/bluepill_arm64_unsafe.go)
- [pkg/sentry/platform/kvm/bluepill_fault.go](pkg/sentry/platform/kvm/bluepill_fault.go)
- [pkg/sentry/platform/kvm/bluepill_unsafe.go](pkg/sentry/platform/kvm/bluepill_unsafe.go)
- [pkg/sentry/platform/kvm/kvm_const.go](pkg/sentry/platform/kvm/kvm_const.go)
- [pkg/sentry/platform/kvm/kvm_const_arm64.go](pkg/sentry/platform/kvm/kvm_const_arm64.go)
- [pkg/sentry/platform/kvm/kvm_test.go](pkg/sentry/platform/kvm/kvm_test.go)
- [pkg/sentry/platform/kvm/machine.go](pkg/sentry/platform/kvm/machine.go)
- [pkg/sentry/platform/kvm/machine_amd64.go](pkg/sentry/platform/kvm/machine_amd64.go)
- [pkg/sentry/platform/kvm/machine_amd64_unsafe.go](pkg/sentry/platform/kvm/machine_amd64_unsafe.go)
- [pkg/sentry/platform/kvm/machine_arm64.go](pkg/sentry/platform/kvm/machine_arm64.go)
- [pkg/sentry/platform/kvm/machine_arm64_unsafe.go](pkg/sentry/platform/kvm/machine_arm64_unsafe.go)
- [pkg/sentry/platform/kvm/machine_unsafe.go](pkg/sentry/platform/kvm/machine_unsafe.go)
- [pkg/sentry/platform/kvm/physical_map.go](pkg/sentry/platform/kvm/physical_map.go)
- [pkg/sentry/platform/kvm/physical_map_amd64.go](pkg/sentry/platform/kvm/physical_map_amd64.go)
- [pkg/sentry/platform/kvm/physical_map_arm64.go](pkg/sentry/platform/kvm/physical_map_arm64.go)
- [pkg/sentry/platform/systrap/BUILD](pkg/sentry/platform/systrap/BUILD)
- [pkg/sentry/platform/systrap/context_queue.go](pkg/sentry/platform/systrap/context_queue.go)
- [pkg/sentry/platform/systrap/metrics.go](pkg/sentry/platform/systrap/metrics.go)
- [pkg/sentry/platform/systrap/shared_context.go](pkg/sentry/platform/systrap/shared_context.go)
- [pkg/sentry/platform/systrap/stub_unsafe.go](pkg/sentry/platform/systrap/stub_unsafe.go)
- [pkg/sentry/platform/systrap/subprocess.go](pkg/sentry/platform/systrap/subprocess.go)
- [pkg/sentry/platform/systrap/subprocess_amd64.go](pkg/sentry/platform/systrap/subprocess_amd64.go)
- [pkg/sentry/platform/systrap/subprocess_arm64.go](pkg/sentry/platform/systrap/subprocess_arm64.go)
- [pkg/sentry/platform/systrap/subprocess_unsafe.go](pkg/sentry/platform/systrap/subprocess_unsafe.go)
- [pkg/sentry/platform/systrap/sysmsg/BUILD](pkg/sentry/platform/systrap/sysmsg/BUILD)
- [pkg/sentry/platform/systrap/sysmsg/sighandler_amd64.c](pkg/sentry/platform/systrap/sysmsg/sighandler_amd64.c)
- [pkg/sentry/platform/systrap/sysmsg/sighandler_arm64.c](pkg/sentry/platform/systrap/sysmsg/sighandler_arm64.c)
- [pkg/sentry/platform/systrap/sysmsg/syshandler_amd64.S](pkg/sentry/platform/systrap/sysmsg/syshandler_amd64.S)
- [pkg/sentry/platform/systrap/sysmsg/sysmsg.go](pkg/sentry/platform/systrap/sysmsg/sysmsg.go)
- [pkg/sentry/platform/systrap/sysmsg/sysmsg.h](pkg/sentry/platform/systrap/sysmsg/sysmsg.h)
- [pkg/sentry/platform/systrap/sysmsg/sysmsg_amd64.go](pkg/sentry/platform/systrap/sysmsg/sysmsg_amd64.go)
- [pkg/sentry/platform/systrap/sysmsg/sysmsg_arm64.go](pkg/sentry/platform/systrap/sysmsg/sysmsg_arm64.go)
- [pkg/sentry/platform/systrap/sysmsg/sysmsg_lib.c](pkg/sentry/platform/systrap/sysmsg/sysmsg_lib.c)
- [pkg/sentry/platform/systrap/sysmsg/sysmsg_offsets.h](pkg/sentry/platform/systrap/sysmsg/sysmsg_offsets.h)
- [pkg/sentry/platform/systrap/sysmsg/sysmsg_offsets_amd64.h](pkg/sentry/platform/systrap/sysmsg/sysmsg_offsets_amd64.h)
- [pkg/sentry/platform/systrap/sysmsg/sysmsg_unsafe.go](pkg/sentry/platform/systrap/sysmsg/sysmsg_unsafe.go)
- [pkg/sentry/platform/systrap/sysmsg_thread.go](pkg/sentry/platform/systrap/sysmsg_thread.go)
- [pkg/sentry/platform/systrap/sysmsg_thread_unsafe.go](pkg/sentry/platform/systrap/sysmsg_thread_unsafe.go)
- [pkg/sentry/platform/systrap/systrap.go](pkg/sentry/platform/systrap/systrap.go)
- [pkg/sentry/socket/netstack/netstack.go](pkg/sentry/socket/netstack/netstack.go)
- [pkg/sentry/syscalls/linux/BUILD](pkg/sentry/syscalls/linux/BUILD)
- [pkg/sentry/syscalls/linux/linux64.go](pkg/sentry/syscalls/linux/linux64.go)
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
- [pkg/tcpip/checker/checker.go](pkg/tcpip/checker/checker.go)
- [pkg/tcpip/network/arp/arp.go](pkg/tcpip/network/arp/arp.go)
- [pkg/tcpip/network/arp/arp_test.go](pkg/tcpip/network/arp/arp_test.go)
- [pkg/tcpip/network/ip_test.go](pkg/tcpip/network/ip_test.go)
- [pkg/tcpip/network/ipv4/BUILD](pkg/tcpip/network/ipv4/BUILD)
- [pkg/tcpip/network/ipv4/icmp.go](pkg/tcpip/network/ipv4/icmp.go)
- [pkg/tcpip/network/ipv4/ipv4.go](pkg/tcpip/network/ipv4/ipv4.go)
- [pkg/tcpip/network/ipv4/ipv4_test.go](pkg/tcpip/network/ipv4/ipv4_test.go)
- [pkg/tcpip/network/ipv6/BUILD](pkg/tcpip/network/ipv6/BUILD)
- [pkg/tcpip/network/ipv6/icmp.go](pkg/tcpip/network/ipv6/icmp.go)
- [pkg/tcpip/network/ipv6/icmp_test.go](pkg/tcpip/network/ipv6/icmp_test.go)
- [pkg/tcpip/network/ipv6/ipv6.go](pkg/tcpip/network/ipv6/ipv6.go)
- [pkg/tcpip/network/ipv6/ipv6_test.go](pkg/tcpip/network/ipv6/ipv6_test.go)
- [pkg/tcpip/network/ipv6/ndp.go](pkg/tcpip/network/ipv6/ndp.go)
- [pkg/tcpip/network/ipv6/ndp_test.go](pkg/tcpip/network/ipv6/ndp_test.go)
- [pkg/tcpip/socketops.go](pkg/tcpip/socketops.go)
- [pkg/tcpip/stack/ndp_test.go](pkg/tcpip/stack/ndp_test.go)
- [pkg/tcpip/stack/nic.go](pkg/tcpip/stack/nic.go)
- [pkg/tcpip/stack/registration.go](pkg/tcpip/stack/registration.go)
- [pkg/tcpip/stack/route.go](pkg/tcpip/stack/route.go)
- [pkg/tcpip/stack/stack.go](pkg/tcpip/stack/stack.go)
- [pkg/tcpip/stack/stack_test.go](pkg/tcpip/stack/stack_test.go)
- [pkg/tcpip/stack/transport_test.go](pkg/tcpip/stack/transport_test.go)
- [pkg/tcpip/tcpip.go](pkg/tcpip/tcpip.go)
- [pkg/tcpip/transport/icmp/endpoint.go](pkg/tcpip/transport/icmp/endpoint.go)
- [pkg/tcpip/transport/packet/endpoint.go](pkg/tcpip/transport/packet/endpoint.go)
- [pkg/tcpip/transport/raw/endpoint.go](pkg/tcpip/transport/raw/endpoint.go)
- [pkg/tcpip/transport/tcp/BUILD](pkg/tcpip/transport/tcp/BUILD)
- [pkg/tcpip/transport/tcp/accept.go](pkg/tcpip/transport/tcp/accept.go)
- [pkg/tcpip/transport/tcp/connect.go](pkg/tcpip/transport/tcp/connect.go)
- [pkg/tcpip/transport/tcp/dispatcher.go](pkg/tcpip/transport/tcp/dispatcher.go)
- [pkg/tcpip/transport/tcp/endpoint.go](pkg/tcpip/transport/tcp/endpoint.go)
- [pkg/tcpip/transport/tcp/endpoint_state.go](pkg/tcpip/transport/tcp/endpoint_state.go)
- [pkg/tcpip/transport/tcp/forwarder.go](pkg/tcpip/transport/tcp/forwarder.go)
- [pkg/tcpip/transport/tcp/protocol.go](pkg/tcpip/transport/tcp/protocol.go)
- [pkg/tcpip/transport/tcp/rack.go](pkg/tcpip/transport/tcp/rack.go)
- [pkg/tcpip/transport/tcp/rcv.go](pkg/tcpip/transport/tcp/rcv.go)
- [pkg/tcpip/transport/tcp/segment.go](pkg/tcpip/transport/tcp/segment.go)
- [pkg/tcpip/transport/tcp/snd.go](pkg/tcpip/transport/tcp/snd.go)
- [pkg/tcpip/transport/tcp/test/e2e/tcp_test.go](pkg/tcpip/transport/tcp/test/e2e/tcp_test.go)
- [pkg/tcpip/transport/tcp/testing/context/context.go](pkg/tcpip/transport/tcp/testing/context/context.go)
- [pkg/tcpip/transport/udp/endpoint.go](pkg/tcpip/transport/udp/endpoint.go)
- [pkg/tcpip/transport/udp/udp_test.go](pkg/tcpip/transport/udp/udp_test.go)
- [runsc/boot/BUILD](runsc/boot/BUILD)
- [runsc/boot/controller.go](runsc/boot/controller.go)
- [runsc/boot/loader.go](runsc/boot/loader.go)
- [runsc/boot/loader_test.go](runsc/boot/loader_test.go)
- [runsc/boot/nvproxy.go](runsc/boot/nvproxy.go)
- [runsc/boot/restore.go](runsc/boot/restore.go)
- [runsc/boot/vfs.go](runsc/boot/vfs.go)
- [runsc/cmd/BUILD](runsc/cmd/BUILD)
- [runsc/cmd/boot.go](runsc/cmd/boot.go)
- [runsc/cmd/gofer.go](runsc/cmd/gofer.go)
- [runsc/config/config.go](runsc/config/config.go)
- [runsc/config/config_test.go](runsc/config/config_test.go)
- [runsc/config/flags.go](runsc/config/flags.go)
- [runsc/container/BUILD](runsc/container/BUILD)
- [runsc/container/console_test.go](runsc/container/console_test.go)
- [runsc/container/container.go](runsc/container/container.go)
- [runsc/container/container_test.go](runsc/container/container_test.go)
- [runsc/container/multi_container_test.go](runsc/container/multi_container_test.go)
- [runsc/container/shared_volume_test.go](runsc/container/shared_volume_test.go)
- [runsc/sandbox/BUILD](runsc/sandbox/BUILD)
- [runsc/sandbox/sandbox.go](runsc/sandbox/sandbox.go)
- [runsc/specutils/BUILD](runsc/specutils/BUILD)
- [runsc/specutils/specutils.go](runsc/specutils/specutils.go)
- [runsc/specutils/specutils_test.go](runsc/specutils/specutils_test.go)
- [test/runner/BUILD](test/runner/BUILD)
- [test/runner/defs.bzl](test/runner/defs.bzl)
- [test/runner/main.go](test/runner/main.go)
- [test/syscalls/BUILD](test/syscalls/BUILD)
- [test/syscalls/linux/BUILD](test/syscalls/linux/BUILD)
- [test/syscalls/linux/mount.cc](test/syscalls/linux/mount.cc)
- [test/syscalls/linux/mount_fd.cc](test/syscalls/linux/mount_fd.cc)
- [test/syscalls/linux/unlink.cc](test/syscalls/linux/unlink.cc)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the gVisor repository. It is intended to help onboarding engineers navigate the architectural layers of the system.

## Core Architectural Components

### Sentry
The **Sentry** is the heart of gVisor. It is a user-space kernel that emulates the Linux kernel ABI. It handles system calls, manages memory, and implements process lifecycles.
*   **Implementation**: Defined primarily in `pkg/sentry/kernel` [pkg/sentry/kernel/kernel.go:149-160]().
*   **Data Flow**: Intercepts application system calls and translates them into operations against the Sentry's internal state or host resources.

### Loader
The **Loader** is responsible for booting the Sentry and starting the initial container process. It sets up the environment, loads the ELF binary, and configures the stack.
*   **Implementation**: `runsc/boot/loader.go` [runsc/boot/loader.go:16-17]().
*   **Key Function**: `Loader.Run()` initializes the kernel and starts the application [runsc/boot/loader.go:15-16]().

### Gofer
A **Gofer** is a helper process that provides filesystem access to the Sentry. Because the Sentry is sandboxed and cannot open host files directly, it communicates with a Gofer via a protocol (9P or Lisafs) to perform file operations.
*   **Implementation**: `pkg/sentry/fsimpl/gofer` [pkg/sentry/fsimpl/gofer/gofer.go:15-16]().
*   **Security**: The Gofer runs in a separate isolation domain, often with restricted permissions to only the container's rootfs.

---

## Domain Concepts

### Sandbox
In gVisor, a **Sandbox** represents an isolation boundary. It typically corresponds to a single Sentry instance and can contain one or more containers (e.g., a Kubernetes Pod).
*   **Code Entity**: `Sandbox` struct in `runsc/sandbox/sandbox.go` [runsc/sandbox/sandbox.go:154-160]().
*   **Lifecycle**: Managed by the `runsc` command-line tool.

### Platform
The **Platform** is the abstraction layer that allows the Sentry to execute sandboxed code. It provides mechanisms for memory mapping and CPU execution interception.
*   **Implementations**: `ptrace`, `KVM`, and `systrap` [runsc/boot/loader.go:55-56]().
*   **Code Entity**: `platform.Platform` interface [pkg/sentry/kernel/kernel.go:168-168]().

### Netstack
**Netstack** is gVisor's user-space networking stack, written in Go. It provides a complete implementation of TCP, UDP, IP, and other protocols, allowing sandboxed applications to have network connectivity without direct host socket access.
*   **Implementation**: `pkg/tcpip/stack` [pkg/tcpip/stack/stack.go:74-80]().
*   **Key Entity**: `stack.Stack` [pkg/tcpip/stack/stack.go:74-74]().

### nvproxy
**nvproxy** is a proxying layer for NVIDIA GPU drivers. It intercepts `ioctl` calls to `/dev/nvidia*` and `/dev/nvidia-uvm` to ensure safety and ABI compatibility between the sandboxed application and the host driver.
*   **Implementation**: `pkg/sentry/devices/nvproxy` [pkg/sentry/devices/nvproxy/version.go:91-98]().
*   **ABI Mapping**: Maps specific driver versions to supported ioctls [pkg/sentry/devices/nvproxy/version.go:133-134]().

---

## System Interaction Diagram

The following diagram illustrates how high-level concepts map to specific code entities and their interactions during a system call.

**System Call Interception Flow**
```mermaid
graph TD
    subgraph "Application Space"
        "App[Application]" -- "SYSCALL" --> "Platform[platform.Platform]"
    end

    subgraph "Sentry Kernel (pkg/sentry/kernel)"
        "Platform" -- "Intercept" --> "Task[kernel.Task]"
        "Task" -- "Dispatch" --> "SyscallTable[kernel.SyscallTable]"
        "SyscallTable" -- "Execute" --> "VFS[vfs.VirtualFilesystem]"
    end

    subgraph "Filesystem Access (pkg/sentry/fsimpl)"
        "VFS" -- "Read/Write" --> "GoferClient[gofer.filesystem]"
        "GoferClient" -- "Lisafs/9P" --> "GoferProcess[runsc/cmd/gofer]"
    end

    subgraph "Networking (pkg/tcpip/stack)"
        "SyscallTable" -- "SocketOps" --> "Netstack[stack.Stack]"
        "Netstack" -- "PacketOut" --> "NIC[stack.nic]"
    end
```
**Sources**: [pkg/sentry/kernel/kernel.go:15-35](), [runsc/boot/loader.go:42-64](), [pkg/tcpip/stack/stack.go:74-90](), [pkg/sentry/fsimpl/gofer/gofer.go:15-20]().

---

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Dentry** | A directory entry in the VFS layer representing a file or directory. | `pkg/sentry/vfs/dentry.go` |
| **FD** | File Descriptor. In gVisor, this can refer to a host FD or a sandboxed application FD. | `pkg/fd/fd.go` |
| **Lisafs** | A high-performance file system protocol used for Sentry-to-Gofer communication. | `pkg/lisafs/lisafs.go` |
| **NIC** | Network Interface Card. Represents a logical network interface in Netstack. | [pkg/tcpip/stack/nic.go:41-45]() |
| **PID** | Process ID. The Sentry maintains its own internal PID namespace. | [runsc/sandbox/sandbox.go:116-128]() |
| **S/R** | Save/Restore. Refers to the mechanism for checkpointing and resuming a sandbox. | [runsc/boot/loader.go:172-188]() |
| **UDS** | Unix Domain Socket. Used for control communication between `runsc` and the sandbox. | [runsc/sandbox/sandbox.go:93-98]() |
| **VFS** | Virtual File System. The abstraction layer for all filesystem operations. | [pkg/sentry/kernel/kernel.go:83-83]() |

---

## Networking Entity Mapping

This diagram bridges the natural language networking concepts to the specific code structs used in the `netstack` implementation.

**Networking Code Entity Mapping**
```mermaid
graph LR
    subgraph "Logical Concept"
        "NetStack[Networking Stack]"
        "Interface[Network Interface]"
        "Protocol[IP Protocol]"
        "Endpoint[Addressable Point]"
    end

    subgraph "Code Entity Space"
        "NetStack" --- "StackStruct[stack.Stack]"
        "Interface" --- "NICStruct[stack.nic]"
        "Protocol" --- "IPv4Struct[ipv4.protocol]"
        "Protocol" --- "IPv6Struct[ipv6.protocol]"
        "Endpoint" --- "IPv4EP[ipv4.endpoint]"
        "Endpoint" --- "IPv6EP[ipv6.endpoint]"
    end

    "StackStruct" --> "NICStruct"
    "NICStruct" --> "IPv4EP"
    "NICStruct" --> "IPv6EP"
    "IPv4EP" --> "IPv4Struct"
    "IPv6EP" --> "IPv6Struct"
```
**Sources**: [pkg/tcpip/stack/stack.go:74-100](), [pkg/tcpip/stack/nic.go:41-50](), [pkg/tcpip/network/ipv4/ipv4.go:1-50](), [pkg/tcpip/network/ipv6/ipv6.go:1-50]().

---

## Container States

 gVisor containers follow a state machine similar to OCI-compliant runtimes, managed within the `Loader`.

*   **Creating**: The container is being initialized but the init process has not started [runsc/boot/loader.go:106-108]().
*   **Running**: The init process is active [runsc/boot/loader.go:109-110]().
*   **Stopped**: The init process has exited and resources are being cleaned up [runsc/boot/loader.go:111-112]().

**Sources**: [runsc/boot/loader.go:103-113](), [runsc/container/container.go:117-118]().