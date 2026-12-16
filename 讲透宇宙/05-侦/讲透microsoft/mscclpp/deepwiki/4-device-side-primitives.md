<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/mscclpp · page 4 Device-Side Primitives · fetched 2026-11-24 -->

# Device-Side Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mscclpp/assert_device.hpp](include/mscclpp/assert_device.hpp)
- [include/mscclpp/concurrency_device.hpp](include/mscclpp/concurrency_device.hpp)
- [include/mscclpp/device.hpp](include/mscclpp/device.hpp)
- [include/mscclpp/fifo_device.hpp](include/mscclpp/fifo_device.hpp)
- [include/mscclpp/memory_channel_device.hpp](include/mscclpp/memory_channel_device.hpp)
- [include/mscclpp/packet_device.hpp](include/mscclpp/packet_device.hpp)
- [include/mscclpp/poll_device.hpp](include/mscclpp/poll_device.hpp)
- [include/mscclpp/port_channel_device.hpp](include/mscclpp/port_channel_device.hpp)
- [include/mscclpp/semaphore.hpp](include/mscclpp/semaphore.hpp)
- [include/mscclpp/semaphore_device.hpp](include/mscclpp/semaphore_device.hpp)
- [python/csrc/semaphore_py.cpp](python/csrc/semaphore_py.cpp)
- [src/core/semaphore.cc](src/core/semaphore.cc)
- [test/mp_unit/CMakeLists.txt](test/mp_unit/CMakeLists.txt)
- [test/mp_unit/semaphore_perf_tests.cu](test/mp_unit/semaphore_perf_tests.cu)

</details>



Device-Side Primitives provide GPU kernel-level communication and synchronization mechanisms that enable direct GPU-to-GPU data transfer and coordination without CPU intervention. These primitives form the foundation for high-performance collective communication operations in MSCCL++.

For host-side proxy systems and FIFO mechanisms that complement these device primitives, see [Core Communication Infrastructure](#2). For high-level execution systems and kernels that utilize these primitives, see [Execution System](#5).

## Memory Channels and Device Handles

Memory channels enable direct device-to-device memory operations through mapped remote memory regions, supporting both raw memory access and packet-based protocols.

### Channel Architecture

```mermaid
graph LR
    subgraph "Local GPU [mscclpp::MemoryChannelDeviceHandle]"
        KERNEL["GPU Kernel"] --> MEM_HANDLE["MemoryChannelDeviceHandle"]
        MEM_HANDLE --> SRC_PTR["src_ (local memory)"]
        MEM_HANDLE --> DST_PTR["dst_ (remote memory)"]
        MEM_HANDLE --> PACKET_BUF["packetBuffer_"]
        MEM_HANDLE --> SEM_HANDLE["MemoryDevice2DeviceSemaphoreDeviceHandle"]
    end
    
    subgraph "Remote GPU"
        REMOTE_MEM["Remote Memory"]
        REMOTE_SEM["Remote Semaphore"]
    end
    
    DST_PTR -.->|"Direct Access"| REMOTE_MEM
    SEM_HANDLE -.->|"signal()/wait()"| REMOTE_SEM
```

### Memory Operations

`MemoryChannelDeviceHandle` provides multiple operation modes:

**Direct Access Operations:**
- `read<T>(index)`: Load values from remote memory [include/mscclpp/memory_channel_device.hpp:74-76]().
- `write<T>(index, value)`: Store values to remote memory [include/mscclpp/memory_channel_device.hpp:83-85]().

**Bulk Transfer Operations:**
- `put<Alignment>()`: Copy from local to remote memory [include/mscclpp/memory_channel_device.hpp:102-106]().
- `get<Alignment>()`: Copy from remote to local memory [include/mscclpp/memory_channel_device.hpp:129-133]().

**Packet-Based Operations:**
- `putPackets<PacketType>()`: Write data as packets with flags [include/mscclpp/memory_channel_device.hpp:148-154]().
- `getPackets<PacketType>()`: Read and validate packet data [include/mscclpp/memory_channel_device.hpp:172-178]().

For details, see [Memory Channels and Device Handles](#4.1).

**Sources:** [include/mscclpp/memory_channel_device.hpp:15-224]()

## Device Synchronization Primitives

MSCCL++ provides fundamental synchronization primitives for coordinating GPU kernel execution across thread blocks and managing resource access.

### DeviceSyncer - Device-Wide Barrier

`DeviceSyncer` implements a device-wide barrier that synchronizes multiple thread blocks within a kernel using atomic operations and a multi-counter approach to avoid race conditions.

```mermaid
graph TB
    subgraph "DeviceSyncer Architecture"
        TB1["ThreadBlock_1"] --> COUNTER1["count_[0]"]
        TB2["ThreadBlock_2"] --> COUNTER1
        TB3["ThreadBlock_3"] --> COUNTER1
        
        COUNTER1 --> COUNTER2["count_[1]"]
        COUNTER2 --> COUNTER3["count_[2]"]
        COUNTER3 --> COUNTER1
        
        CURRENT["currentCountIdx_"] --> COUNTER1
    end
    
    subgraph "Sync Process [mscclpp::DeviceSyncer::sync]"
        SYNC_START["sync(blockNum)"] --> ATOMIC_ADD["atomicFetchAdd(count, 1)"]
        ATOMIC_ADD --> POLL_WAIT["POLL_MAYBE_JAILBREAK"]
        POLL_WAIT --> NEXT_COUNTER["Switch currentCountIdx_"]
        NEXT_COUNTER --> SYNC_COMPLETE["All blocks synchronized"]
    end
```

**Sources:** [include/mscclpp/concurrency_device.hpp:28-69]()

### DeviceSemaphore - Resource Access Control

`DeviceSemaphore` provides counting semaphore functionality for controlling access to shared resources across thread blocks using atomic fetch-and-add operations [include/mscclpp/concurrency_device.hpp:97-132]().

| Operation | Purpose | Memory Ordering |
|-----------|---------|-----------------|
| `set(value)` | Initialize semaphore value | `memoryOrderRelease` |
| `acquire()` | Decrease counter, wait if needed | `memoryOrderAcquire` |
| `release()` | Increase counter | `memoryOrderRelease` |

### Low-Latency Packet Structures

MSCCL++ implements `LL16Packet` (16 bytes) and `LL8Packet` (8 bytes) for low-latency communication with built-in synchronization through flag validation [include/mscclpp/packet_device.hpp:19-159](). Readers use `read()` or `readOnce()` to spin until the expected flag value appears.

For details, see [Device Synchronization Primitives](#4.2).

**Sources:** [include/mscclpp/concurrency_device.hpp:97-132](), [include/mscclpp/packet_device.hpp:19-161]()

## FIFO and Semaphore Device Handles

These handles enable asynchronous operations through the proxy system or direct peer-to-peer signaling.

### FIFO Device Handles

The `FifoDeviceHandle` allows GPU threads to push `ProxyTrigger` objects to a concurrent FIFO [include/mscclpp/fifo_device.hpp:100-135](). The host-side proxy consumes these triggers to execute offloaded operations like InfiniBand RDMA.

### Semaphore Device Handles

MSCCL++ provides specialized handles for different signaling directions:
- `Host2DeviceSemaphoreDeviceHandle`: Allows the device to `wait()` or `poll()` for signals from the host [include/mscclpp/semaphore_device.hpp:17-58]().
- `MemoryDevice2DeviceSemaphoreDeviceHandle`: Enables direct GPU-to-GPU signaling via atomic increments on remote memory [include/mscclpp/semaphore_device.hpp:61-135]().

### Port Channel Device Handles

`PortChannelDeviceHandle` combines a FIFO handle and a semaphore handle to provide a high-level interface for proxy-based communication [include/mscclpp/port_channel_device.hpp:123-150]().

```mermaid
graph TB
    subgraph "PortChannel Logic [mscclpp::PortChannelDeviceHandle]"
        KERNEL["GPU Kernel"] --> PC_PUT["put(offset, size)"]
        PC_PUT --> FIFO_PUSH["fifo_.push(TriggerData)"]
        
        KERNEL --> PC_SIGNAL["signal()"]
        PC_SIGNAL --> FIFO_PUSH_SIG["fifo_.push(TriggerFlag)"]
        
        KERNEL --> PC_WAIT["wait()"]
        PC_WAIT --> SEM_WAIT["semaphore_.wait()"]
    end
    
    FIFO_PUSH --> PROXY["Proxy Service (Host)"]
    FIFO_PUSH_SIG --> PROXY
    PROXY -.->|"Signals Completion"| SEM_WAIT
```

For details, see [FIFO and Semaphore Device Handles](#4.3).

**Sources:** [include/mscclpp/fifo_device.hpp:100-135](), [include/mscclpp/semaphore_device.hpp:17-135](), [include/mscclpp/port_channel_device.hpp:123-150]()

---

