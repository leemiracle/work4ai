<!-- source: DeepWiki mcp.deepwiki.com · repo rehosting/penguin · page 4 Guest-Host Communication · fetched 2026-11-16 -->

# Guest-Host Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [guest-utils/native/Makefile](guest-utils/native/Makefile)
- [guest-utils/native/hyp_file_op.c](guest-utils/native/hyp_file_op.c)
- [guest-utils/native/portal_call.h](guest-utils/native/portal_call.h)
- [guest-utils/native/send_hypercall_raw.c](guest-utils/native/send_hypercall_raw.c)
- [guest-utils/native/send_portalcall.c](guest-utils/native/send_portalcall.c)
- [guest-utils/native/send_syscall.c](guest-utils/native/send_syscall.c)
- [guest-utils/native/test_nvram.c](guest-utils/native/test_nvram.c)
- [pyplugins/apis/events.py](pyplugins/apis/events.py)
- [pyplugins/apis/execs.py](pyplugins/apis/execs.py)
- [pyplugins/apis/fs.py](pyplugins/apis/fs.py)
- [pyplugins/apis/kffi.py](pyplugins/apis/kffi.py)
- [pyplugins/apis/mem.py](pyplugins/apis/mem.py)
- [pyplugins/apis/osi.py](pyplugins/apis/osi.py)
- [pyplugins/apis/send_hypercall.py](pyplugins/apis/send_hypercall.py)
- [pyplugins/apis/signals.py](pyplugins/apis/signals.py)
- [pyplugins/apis/syscalls.py](pyplugins/apis/syscalls.py)
- [pyplugins/apis/uprobes.py](pyplugins/apis/uprobes.py)
- [pyplugins/hyper/__init__.py](pyplugins/hyper/__init__.py)
- [pyplugins/hyper/consts.py](pyplugins/hyper/consts.py)
- [pyplugins/hyper/portal.py](pyplugins/hyper/portal.py)
- [pyplugins/interventions/__init__.py](pyplugins/interventions/__init__.py)
- [tests/unit_tests/test_target/patches/tests/nvram.yaml](tests/unit_tests/test_target/patches/tests/nvram.yaml)

</details>



Guest-host communication in Penguin enables bidirectional data transfer and control between the emulated guest system and the host hypervisor. This page documents the communication mechanisms that allow plugins to interact with the guest, provision filesystems, intercept operations, and monitor execution.

For details on specific plugins that use these communication channels, see [Plugin Ecosystem](#5). For information on the boot sequence and runtime orchestration, see [Orchestration and Runtime](#3.4).

## Communication Architecture

Penguin provides five primary communication channels between guest and host:

| Channel | Direction | Purpose | Implementation |
|---------|-----------|---------|----------------|
| **Portal** | Bidirectional | Memory-mapped hypercall interface for structured commands | `igloo.ko` kernel module + `Portal` plugin |
| **Hypercalls** | Guest → Host | Custom event-driven callbacks | PANDA hypercall API + `SendHypercall` plugin |
| **VPN/vsock** | Bidirectional | Network tunnel for guest networking | `vhost-device-vsock` + `VPN` plugin |
| **Shared Directory** | Bidirectional | Filesystem sharing via virtfs | QEMU `-virtfs` with 9P protocol |
| **Serial Console** | Bidirectional | Console output and root shell access | QEMU serial devices (ttyS0/ttyAMA0) |

**Overall Communication Architecture**

```mermaid
graph TB
    subgraph "Guest System"
        GuestProc["Guest Process<br/>(userspace)"]
        IglooKO["igloo.ko<br/>Kernel Module"]
        Kernel["Linux Kernel"]
        
        GuestProc -->|"syscall/ioctl"| IglooKO
        GuestProc -->|"syscall"| Kernel
        IglooKO -->|"hypercall"| Kernel
    end
    
    subgraph "QEMU/PANDA Layer"
        PANDA["PANDA<br/>Hypercall Handler"]
        VirtFS["9P Server<br/>(virtfs)"]
        VsockDev["vsock Device<br/>(vhost-user)"]
        SerialDev["Serial Device<br/>(ttyS0/ttyAMA0)"]
    end
    
    subgraph "Host Plugins"
        Portal["Portal Plugin<br/>portal.py"]
        LiveImage["LiveImage Plugin<br/>live_image.py"]
        Uprobes["Uprobes Plugin<br/>uprobes.py"]
        PortalCall["PortalCall Plugin<br/>portalcall.py"]
        SendHyper["SendHypercall Plugin<br/>send_hypercall.py"]
        VPN["VPN Plugin"]
    end
    
    subgraph "Host Infrastructure"
        SharedDir["Shared Directory<br/>results/N/shared_dir"]
        VhostVsock["vhost-device-vsock<br/>Process"]
        ConsoleLog["console.log"]
    end
    
    Kernel -->|"IGLOO_HYPER_*"| PANDA
    PANDA -->|"callback"| Portal
    PANDA -->|"callback"| SendHyper
    
    Portal -->|"register interrupts"| Uprobes
    Portal -->|"provides API"| LiveImage
    Portal -->|"provides API"| PortalCall
    
    Kernel -->|"9P protocol"| VirtFS
    VirtFS -->|"mount"| SharedDir
    
    Kernel -->|"vsock packets"| VsockDev
    VsockDev -->|"unix socket"| VhostVsock
    VhostVsock -->|"network tunnel"| VPN
    
    Kernel -->|"serial output"| SerialDev
    SerialDev -->|"write"| ConsoleLog
```

Sources: [pyplugins/hyper/portal.py:1-129](), [pyplugins/apis/send_hypercall.py:44-75](), [pyplugins/apis/uprobes.py:47-55]()

---

## Portal System

The `Portal` plugin provides the foundational memory-mapped communication mechanism. It manages memory regions registered via `IGLOO_HYPER_REGISTER_MEM_REGION` [pyplugins/hyper/portal.py:181-182]() and handles structured commands via `PortalCmd` [pyplugins/hyper/portal.py:55-126]().

For details, see [Portal Plugin and Memory Regions](#4.1).

### Architecture

The Portal system uses a per-CPU memory region containing a `region_header` [pyplugins/hyper/portal.py:174-175]().

**Portal Memory Region Structure**

```mermaid
graph LR
    subgraph "Guest Memory"
        MemRegion["Memory Region<br/>(per-CPU)"]
        Header["region_header<br/>32 bytes"]
        DataArea["Data Area<br/>(variable size)"]
        
        MemRegion --> Header
        MemRegion --> DataArea
    end
    
    subgraph "region_header Fields"
        Op["op: u32<br/>(operation code)"]
        Size["size: u32<br/>(data size)"]
        Addr["addr: u64<br/>(address/value)"]
        Pid["pid: u64<br/>(process ID)"]
    end
    
    Header --> Op
    Header --> Size
    Header --> Addr
    Header --> Pid
    
    subgraph "Host Access"
        Portal["Portal Plugin"]
        ReadState["_read_memregion_state()"]
        WriteState["_write_memregion_state()"]
    end
    
    Portal --> ReadState
    Portal --> WriteState
    
    ReadState -.->|"read"| Header
    WriteState -.->|"write"| Header
```

Sources: [pyplugins/hyper/portal.py:173-176](), [pyplugins/hyper/portal.py:286-300]()

### PortalCmd Protocol

The `PortalCmd` class encapsulates operations defined in the `HYPER_OP` enum [pyplugins/hyper/consts.py:52-64]().

**Key Operations:**
- `HYPER_OP_READ`: Read memory from guest [pyplugins/apis/mem.py:198-203]().
- `HYPER_OP_WRITE`: Write data to guest [pyplugins/apis/mem.py:153-154]().
- `HYPER_OP_OSI_PROC`: Query process info [pyplugins/apis/osi.py:179-180]().

Sources: [pyplugins/hyper/portal.py:55-113](), [pyplugins/hyper/consts.py:51-64]()

---

## Communication Channels

Penguin uses multiple hypercall-based channels to bridge the guest and host.

For details, see [Communication Channels](#4.3).

### Custom Hypercalls (SendHypercall)

The `SendHypercall` plugin handles custom commands from the guest utility `send_hypercall` [guest-utils/native/Makefile:63-65]().

**Hypercall Flow:**
1. Guest prepares a pointer array containing command and arguments.
2. Guest issues `IGLOO_SEND_HYPERCALL` (0xB335A535) [pyplugins/apis/events.py:78]().
3. Host `on_send_hypercall` reads the pointers and dispatches to registered callbacks [pyplugins/apis/send_hypercall.py:116-179]().

### PortalCall (Syscall Interception)

The `PortalCall` plugin intercepts `sendto` syscalls with a magic number to execute host-side functions without a dedicated hypercall instruction.

### Event System

The `Events` plugin maps hypercall magic numbers to named events like `igloo_open` or `igloo_shell` [pyplugins/apis/events.py:57-81](). It uses `panda.arch.get_arg` to extract parameters from CPU registers [pyplugins/apis/events.py:128-129]().

Sources: [pyplugins/apis/send_hypercall.py:74-75](), [pyplugins/apis/events.py:57-81](), [pyplugins/apis/events.py:123-149]()

---

## Guest Filesystem Provisioning

Penguin dynamically constructs the guest environment using the `LiveImage` plugin and a set of static utilities.

For details, see [Guest Filesystem Provisioning](#4.2).

### /igloo Directory Structure

The guest environment is centered around the `/igloo/` directory, which contains:
- `boot/`: Boot scripts like `preinit.sh`.
- `static/`: Static binaries including `busybox`, `hyp_file_op`, and `send_portalcall` [guest-utils/native/Makefile:67-73]().
- `igloo.ko`: The kernel module enabling Portal communication.

### File Transfer (hyp_file_op)

The `hyp_file_op` utility allows the guest to request files from the host via Portal commands [guest-utils/native/Makefile:67-69](). The host `LiveImage` plugin serves these requests, providing the root filesystem tarball and configuration patches.

Sources: [pyplugins/core/live_image.py:46-54](), [guest-utils/native/Makefile:67-73]()

---

