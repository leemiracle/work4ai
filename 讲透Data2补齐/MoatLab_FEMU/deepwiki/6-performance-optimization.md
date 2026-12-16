<!-- source: DeepWiki mcp.deepwiki.com · repo MoatLab/FEMU · page 6 Performance Optimization · fetched 2026-11-22 -->

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [femu-scripts/femu-copy-scripts.sh](femu-scripts/femu-copy-scripts.sh)
- [femu-scripts/ftk/qmp-vcpu-pin](femu-scripts/ftk/qmp-vcpu-pin)
- [femu-scripts/ftk/qmp.py](femu-scripts/ftk/qmp.py)
- [femu-scripts/pin.sh](femu-scripts/pin.sh)

</details>



This page documents techniques and configurations for optimizing the performance of FEMU. The goal is to achieve the highest possible I/O throughput and lowest latency for accurate SSD emulation. For information about the overall system architecture, see [System Architecture](#3).

## Overview of Performance Considerations

FEMU's performance is critical for accurately emulating modern SSDs with realistic latency and throughput characteristics. Since FEMU runs within a virtualized environment, there are various factors that can impact its performance:

- CPU scheduling between host and guest
- Memory allocation and access patterns
- I/O path overhead
- Interrupt handling
- Threading and synchronization

```mermaid
flowchart TD
    subgraph "FEMU Performance Factors"
        CPU["CPU Scheduling"]
        MEM["Memory Management"]
        IO["I/O Path"]
        INT["Interrupt Handling"]
        THRD["Threading Model"]
    end

    HOST["Host System"] --> CPU
    CPU --> PERF["FEMU Performance"]
    MEM --> PERF
    IO --> PERF
    INT --> PERF
    THRD --> PERF
    
    PERF --> METRICS["Performance Metrics"]
    METRICS --> IOPS["IOPS"]
    METRICS --> LAT["Latency"]
    METRICS --> THPT["Throughput"]
```

Sources: [femu-scripts/pin.sh]()

## CPU Pinning

CPU pinning is one of the most effective techniques for improving FEMU performance. It involves explicitly mapping virtual CPUs (vCPUs) and QEMU threads to specific physical CPUs, which prevents the operating system scheduler from migrating these processes across different CPU cores.

### Benefits of CPU Pinning

- Reduces context switching overhead
- Improves cache locality and reduces cache misses
- Minimizes scheduling jitter
- Provides more predictable and consistent latency

### CPU Pinning in FEMU

FEMU provides built-in scripts for CPU pinning that are designed to optimize performance:

```mermaid
sequenceDiagram
    participant User
    participant FEMU as "FEMU VM"
    participant pin.sh as "pin.sh"
    participant qmp_vcpu_pin as "qmp-vcpu-pin"
    participant Host as "Host OS"
    
    User->>FEMU: Start VM
    User->>pin.sh: Execute pin.sh
    pin.sh->>qmp_vcpu_pin: Call with QMP socket path
    qmp_vcpu_pin->>FEMU: Connect via QMP
    qmp_vcpu_pin->>FEMU: query-cpus-fast
    FEMU-->>qmp_vcpu_pin: Return vCPU thread IDs
    qmp_vcpu_pin->>Host: taskset -pc for each vCPU
    pin.sh->>Host: taskset -cp for QEMU main thread
    User->>FEMU: Run workload with optimized CPU affinity
```

Sources: [femu-scripts/pin.sh](), [femu-scripts/ftk/qmp-vcpu-pin]()

### How to Use CPU Pinning

To pin FEMU vCPUs to physical CPUs, run the following script after starting the FEMU VM:

```bash
./pin.sh
```

The script performs two key operations:
1. Pins each vCPU to a dedicated physical CPU using `qmp-vcpu-pin`
2. Pins the QEMU main thread to remaining physical CPUs

The `pin.sh` script automatically detects the number of available physical CPUs and creates an optimal mapping:

```
sudo ./ftk/qmp-vcpu-pin -s ./qmp-sock $(seq 0 $NRCPUS)
```

Sources: [femu-scripts/pin.sh:9-9]()

### Custom CPU Pinning

For workloads with specific requirements, you can modify the CPU pinning configuration:

1. Edit `pin.sh` to change the CPU mapping
2. Use `qmp-vcpu-pin` directly with your desired CPU mapping:

```bash
sudo ./ftk/qmp-vcpu-pin -s ./qmp-sock 1 3 5 7  # Pin vCPUs to CPUs 1,3,5,7
```

Sources: [femu-scripts/ftk/qmp-vcpu-pin:20-24]()

## NUMA Considerations

For systems with Non-Uniform Memory Access (NUMA) architecture, performance can be significantly affected by memory placement. It's generally recommended to keep all FEMU processes within the same NUMA node.

```mermaid
flowchart LR
    subgraph "NUMA Node 0"
        CPU0["CPU 0-7"]
        MEM0["Local Memory"]
    end
    
    subgraph "NUMA Node 1"
        CPU1["CPU 8-15"]
        MEM1["Local Memory"]
    end
    
    subgraph "FEMU Process Placement"
        POPT["Optimal: Same NUMA Node"]
        PSUB["Suboptimal: Cross-Node"]
    end
    
    CPU0 --- MEM0
    CPU1 --- MEM1
    
    MEM0 -.-> |"Fast Access"| CPU0
    MEM1 -.-> |"Fast Access"| CPU1
    MEM0 -.-> |"Slow Access"| CPU1
    MEM1 -.-> |"Slow Access"| CPU0
    
    POPT --> |"Pin vCPUs to"| CPU0
    PSUB --> |"vCPUs spread across"| CPU0
    PSUB --> |"vCPUs spread across"| CPU1
```

### NUMA-Aware CPU Pinning Recommendations

1. Identify your system's NUMA topology:
```bash
numactl --hardware
```

2. Pin all FEMU vCPUs to cores within the same NUMA node:
```bash
# Example: Pin to cores 0-7 (NUMA node 0)
sudo ./ftk/qmp-vcpu-pin -s ./qmp-sock 0 1 2 3 4 5 6 7
```

3. Allocate memory from the same NUMA node when launching FEMU:
```bash
numactl --cpunodebind=0 --membind=0 ./run-blackbox.sh
```

Sources: [femu-scripts/ftk/qmp-vcpu-pin]()

## QMP Interface for Performance Management

FEMU leverages the QEMU Monitor Protocol (QMP) to enable runtime performance management. The `qmp.py` library provides a Python interface to QMP, allowing programmatic control of various FEMU aspects.

```mermaid
classDiagram
    class QEMUMonitorProtocol {
        __init__(address, server, debug)
        connect(negotiate)
        cmd(name, args, id)
        command(cmd, **kwds)
        get_sock_fd()
        settimeout(timeout)
    }
    
    class QMPError {
    }
    
    QMPError <|-- QMPConnectError
    QMPError <|-- QMPCapabilitiesError
    QMPError <|-- QMPTimeoutError
    
    QEMUMonitorProtocol -- QMPError
```

### QMP Performance Control Examples

1. Query the current vCPU status:
```python
# Connect to QMP
qmp = QEMUMonitorProtocol("./qmp-sock")
qmp.connect()

# Get vCPU information
vcpus = qmp.command('query-cpus-fast')
```

2. Adjust vCPU throttling (for controlling emulation speed):
```python
# Throttle vCPU to 50% of normal speed
qmp.command('cpu-throttle', ratio=50)
```

Sources: [femu-scripts/ftk/qmp.py:29-185]()

## I/O Path Optimization

The I/O path in FEMU consists of several layers, each of which can impact performance. Understanding and optimizing this path is crucial for achieving high performance.

```mermaid
flowchart TD
    subgraph "Guest OS"
        APP["Application"]
        FS["File System"]
        BIO["Block I/O Layer"]
        NVME["NVMe Driver"]
    end
    
    subgraph "QEMU/FEMU"
        QNVME["QEMU NVMe Controller"]
        FCTL["FemuCtrl"]
        FTL["Flash Translation Layer"]
        NAND["NAND Simulation"]
    end
    
    APP --> FS
    FS --> BIO
    BIO --> NVME
    NVME --> QNVME
    QNVME --> FCTL
    FCTL --> FTL
    FTL --> NAND
    
    subgraph "Optimization Points"
        OP1["Guest I/O Scheduler"]
        OP2["NVMe Queue Depth"]
        OP3["FTL Configuration"]
        OP4["NAND Timing Parameters"]
    end
    
    OP1 -.-> BIO
    OP2 -.-> NVME
    OP3 -.-> FTL
    OP4 -.-> NAND
```

### I/O Path Optimization Recommendations

1. Configure optimal NVMe queue depth in the guest OS
2. Use appropriate I/O scheduler in the guest OS
3. Select the appropriate SSD mode for your workload:
   - BlackBox mode for general performance testing
   - NoSSD mode for highest raw performance
   - WhiteBox/OCSSD for host-managed flash investigations
   - ZNS for zoned namespace workloads

4. Optimize guest I/O patterns:
   - Use direct I/O (O_DIRECT) to bypass buffer cache
   - Align I/Os to page boundaries
   - Use queue depths that match your emulated SSD capabilities

## VM Configuration Optimization

The configuration of the FEMU virtual machine itself can significantly impact performance.

### Memory Configuration

1. Allocate sufficient memory to prevent swapping
2. Use hugepages to reduce TLB misses and page table overhead:
```bash
# Add to your run script
-mem-path /dev/hugepages -mem-prealloc
```

3. Consider using memory locking to prevent page faults:
```bash
# Add to your run script before launching QEMU
ulimit -l unlimited
```

### Network Configuration

If you're accessing FEMU over the network, consider using virtio-net with vhost:
```bash
# Add to your run script
-netdev tap,id=hostnet0,vhost=on -device virtio-net-pci,netdev=hostnet0
```

### Disk Configuration

For the VM root filesystem, use virtio-blk with cache=none:
```bash
# Add to your run script
-drive file=your_image.qcow2,if=virtio,aio=native,cache=none
```

## Performance Benchmarking and Monitoring

To ensure your performance optimizations are effective, it's important to benchmark and monitor FEMU performance.

### Recommended Benchmarking Tools

- FIO (Flexible I/O Tester): For comprehensive I/O testing
- IOzone: For file system performance testing
- dd: For quick simple tests

### Sample FIO Configuration for FEMU Testing

```
[global]
ioengine=libaio
direct=1
numjobs=4
runtime=60
time_based=1
group_reporting=1

[randread]
bs=4k
rw=randread
size=1G

[randwrite]
bs=4k
rw=randwrite
size=1G

[seqread]
bs=128k
rw=read
size=1G

[seqwrite]
bs=128k
rw=write
size=1G
```

### Performance Monitoring

Monitor system performance during FEMU operation:

1. CPU usage:
```bash
mpstat -P ALL 1
```

2. Memory usage:
```bash
free -m -s 1
```

3. I/O performance:
```bash
iostat -x 1
```

## Troubleshooting Performance Issues

### Common Performance Issues and Solutions

| Issue | Potential Causes | Solutions |
|-------|------------------|-----------|
| High latency | CPU contention | Apply CPU pinning, isolate cores |
| | I/O queue congestion | Optimize queue depth, use multiple queues |
| | Excessive interrupts | Use interrupt coalescing |
| Low throughput | Insufficient queue depth | Increase queue depth in guest |
| | CPU bottleneck | Add vCPUs, apply CPU pinning |
| | Guest OS bottlenecks | Optimize guest I/O scheduler |
| Inconsistent performance | CPU frequency scaling | Set CPU governor to "performance" |
| | NUMA effects | Ensure all FEMU processes on same NUMA node |
| | Host system interference | Isolate cores for FEMU use only |

### Performance Debugging

When experiencing performance issues:

1. Check CPU utilization per core
2. Verify CPU pinning is correctly applied
3. Monitor interrupt distribution
4. Check for system throttling (thermal, power)
5. Analyze guest I/O patterns with blktrace

```bash
# Inside guest
blktrace -d /dev/nvme0n1 -o trace
# Process and analyze
blkparse -i trace
```

## Conclusion

Performance optimization in FEMU involves carefully configuring both the host system and the virtual machine. CPU pinning is one of the most effective techniques for improving performance, and FEMU provides built-in tools for this purpose. Additionally, proper configuration of memory, I/O paths, and careful benchmarking can lead to significant performance improvements.

For debugging and extending FEMU with new features, see [Debugging and Development](#7).

---

