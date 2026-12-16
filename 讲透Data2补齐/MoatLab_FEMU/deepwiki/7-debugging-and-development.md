<!-- source: DeepWiki mcp.deepwiki.com · repo MoatLab/FEMU · page 7 Debugging and Development · fetched 2026-11-22 -->

# Debugging and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.git-submodule-status](.git-submodule-status)
- [.gitignore](.gitignore)
- [femu-scripts/gdb-run.sh](femu-scripts/gdb-run.sh)
- [femu-scripts/getaff.sh](femu-scripts/getaff.sh)
- [femu-scripts/ide-run.sh](femu-scripts/ide-run.sh)

</details>



This page documents the tools, techniques, and workflows for debugging FEMU and developing new features. It covers how to set up debugging environments, trace code execution, analyze performance bottlenecks, and extend the FEMU framework with new functionality. For information about performance optimization without debugging, see [Performance Optimization](#6).

## Debugging Tools

FEMU provides several built-in tools to aid in debugging, investigating issues, and extending the codebase.

### GDB Integration

FEMU includes a dedicated script for running the emulator under GDB control, which is essential for inspecting internal state and tracing execution flow.

```bash
./femu-scripts/gdb-run.sh
```

This script:
- Sets up a RAM-backed tmpfs filesystem for the emulated SSD
- Creates a raw disk image for testing
- Configures hugepages for better memory performance
- Launches QEMU under GDB with appropriate NVMe device parameters

Once in GDB, developers can:
- Set breakpoints in the FEMU codebase
- Step through execution
- Inspect variables and memory
- Trace control flow through the command processing pipeline

```mermaid
flowchart TD
    subgraph "Debugging Setup"
        Dev["Developer"] -->|Launches| GDB["gdb-run.sh"]
        GDB -->|Controls| QEMU["QEMU VM Process"]
        QEMU -->|Contains| FEMU["FemuCtrl"]
        
        Dev -->|Sets Breakpoints| BP["Key Debug Points"]
        BP -->|nvme_process_sq| SQ["Submission Queue Processing"]
        BP -->|nvme_io_cmd| IO["I/O Command Processing"]
        BP -->|nvme_proc_cqe| CQ["Completion Queue Processing"]
        BP -->|FTL Specific| FTL["FTL Operations"]
    end
    
    FEMU -->|Mode specific| BB["ssd_read/ssd_write"]
    FEMU -->|Mode specific| WB["ocssd_read/ocssd_write"]
    FEMU -->|Mode specific| ZNS["zns_read/zns_write"]
    
    BB --> NAND["NAND Simulation"]
    WB --> NAND
    ZNS --> NAND
```

Sources: [femu-scripts/gdb-run.sh]()

### Log and Trace Facilities

FEMU provides multiple logging mechanisms:

1. **Console Logging**: All output is captured to a file via the `tee` command in run scripts:
   ```bash
   tee /media/log
   ```

2. **QEMU Tracing**: The QEMU trace events system can be enabled with:
   ```bash
   -trace events=/path/to/events
   ```
   
3. **QMP Interface**: FEMU exposes the QEMU Machine Protocol for monitoring:
   ```bash
   -qmp unix:./qmp-sock,server,nowait
   ```

### Thread Affinity Analysis

FEMU provides a script to examine thread affinity, critical for debugging multi-threaded performance issues:

```bash
./femu-scripts/getaff.sh
```

This script:
- Identifies all QEMU processes
- Lists all thread IDs for each process
- Displays the CPU affinity for each thread

Sources: [femu-scripts/getaff.sh]()

## Development Workflow

### Debugging Lifecycle

The typical debugging workflow in FEMU follows these steps:

```mermaid
flowchart LR
    Issue["Issue Detected"] --> Build["Build with Debug Symbols"]
    Build --> GDBRun["Run with GDB"]
    GDBRun --> Debug["Identify Root Cause"]
    Debug --> Modify["Modify Code"]
    Modify --> Rebuild["Rebuild"]
    Rebuild --> Test["Test Fix"]
    Test --> Verify["Verify Solution"]
    
    Debug -->|"Add print statements"| Rebuild
    Debug -->|"Set GDB breakpoints"| GDBRun
    Test -->|"Issue persists"| Debug
```

### Build with Debug Symbols

For effective debugging, build FEMU with debug symbols and minimal optimizations:

```bash
./configure --enable-debug --disable-werror
make -j$(nproc)
```

This ensures that:
- Line numbers are preserved in stack traces
- Variables are not optimized away
- Code flow is more directly traceable to source

## Common Debug Scenarios

### NVMe Command Flow Issues

When NVMe commands aren't being processed correctly, follow this debugging path:

```mermaid
flowchart TD
    Start["Command Flow Issue"] --> SQ["Check Submission Queue"]
    SQ --> Process["Examine Command Processing"]
    Process --> FTL["Debug FTL Operations"]
    FTL --> Complete["Verify Completion Queue"]
    
    SQ -->|"Set Breakpoint"| BP1["nvme_process_sq"]
    Process -->|"Set Breakpoint"| BP2["nvme_io_cmd or admin handlers"]
    FTL -->|"Set Breakpoint"| BP3["ssd_read/write or equivalent"]
    Complete -->|"Set Breakpoint"| BP4["nvme_post_cqe"]
    
    subgraph "Key Files"
        F1["hw/femu/nvme.c"]
        F2["hw/femu/nvme-io.c"]
        F3["hw/femu/ftl.c / oc12.c / zns.c"]
    end
```

Key breakpoints for command flow debugging:
1. `nvme_process_sq` - Entry point for submission queue processing
2. `nvme_io_cmd` - I/O command handling
3. Mode-specific handlers (`ssd_read`, `ssd_write`, etc.)
4. `nvme_post_cqe` - Completion queue entry posting

Sources: [hw/femu/nvme-io.c](), [hw/femu/ftl.c]()

### NAND Simulation Issues

When troubleshooting the NAND simulation component:

```mermaid
flowchart TD
    Issue["NAND Simulation Issue"] --> Map["Check LPN-PPA Mapping"]
    Map --> Access["Debug Flash Access"]
    Access --> Latency["Verify Latency Calculation"]
    Latency --> GC["Examine Garbage Collection"]
    
    Map -->|"Set Breakpoint"| BP1["ftl_read_page / ftl_write_page"]
    Access -->|"Set Breakpoint"| BP2["ssd_advance_status"]
    Latency -->|"Set Breakpoint"| BP3["ssd_read_latency / ssd_write_latency"]
    GC -->|"Set Breakpoint"| BP4["do_gc"]
```

Key files to examine:
- `hw/femu/ftl.c` - BlackBox SSD FTL implementation
- `hw/femu/oc12.c`, `hw/femu/oc20.c` - OpenChannel SSD implementations
- `hw/femu/zns.c` - Zoned Namespace implementation

### Performance Bottlenecks

For performance issues:

1. Use Linux `perf` to profile FEMU:
   ```bash
   sudo perf record -g -p $(pgrep qemu)
   sudo perf report
   ```

2. Check thread affinity with `getaff.sh` and optimize with CPU pinning:
   ```bash
   ./femu-scripts/getaff.sh
   # After identifying thread IDs, pin critical threads:
   taskset -cp <cpu_list> <thread_id>
   ```

3. Enable per-operation logging to identify slow operations

Sources: [femu-scripts/getaff.sh]()

## Extending FEMU

### Adding New SSD Modes

To add a new SSD emulation mode:

1. Create new mode implementation files (e.g., `newmode.c`, `newmode.h`)
2. Add mode identifier in `hw/femu/nvme.h`
3. Implement required interfaces:
   - Read/write operations
   - Command processing handlers
   - Internal data structures
4. Update mode selection in `nvme_init_ctrl`
5. Create a run script based on existing examples

```mermaid
flowchart TD
    subgraph "Add New SSD Mode"
        AddFiles["1. Create Implementation Files"] --> 
        DefineMode["2. Add Mode Identifier"] -->
        Implement["3. Implement Interfaces"] -->
        UpdateInit["4. Update Initialization"] -->
        CreateScript["5. Create Run Script"]
    end
    
    Implement --> ReadWrite["Read/Write Operations"]
    Implement --> CommandProc["Command Processing"]
    Implement --> DataStructs["Internal Data Structures"]
    
    subgraph "Existing Mode Examples"
        BB["BlackBox: ftl.c/h"]
        WB["WhiteBox: oc12.c/h, oc20.c/h"]
        ZNS["ZNS: zns.c/h"]
    end
    
    Implement -.-> BB
    Implement -.-> WB
    Implement -.-> ZNS
```

### Modifying the FTL

To extend or customize the Flash Translation Layer:

1. Identify the relevant FTL implementation for your target mode:
   - BlackBox SSD: `hw/femu/ftl.c`
   - WhiteBox SSD: `hw/femu/oc12.c` or `hw/femu/oc20.c`
   - ZNS SSD: `hw/femu/zns.c`

2. Common FTL components to modify:
   - Address mapping (LPN to PPA translation)
   - Garbage collection algorithm
   - Wear leveling strategy
   - Write buffering and caching

3. Testing FTL modifications:
   - Use GDB to track page mappings and GC operations
   - Add logging to verify correct behavior
   - Run performance benchmarks to validate improvements

### Extending the NVMe Command Set

To add support for new NVMe commands:

1. Add command opcode definitions in `hw/femu/nvme.h`
2. Implement command handlers:
   - Admin commands in `hw/femu/nvme-admin.c`
   - I/O commands in `hw/femu/nvme-io.c`
3. Update command processing switch statements
4. Integrate with the appropriate mode-specific implementations

## IDE Debugging Alternative

For cases where NVMe debugging is not the focus, FEMU provides an alternative IDE-based debugging setup:

```bash
./femu-scripts/ide-run.sh
```

This script configures FEMU with IDE drives instead of NVMe, which can be useful for isolating issues or debugging the guest OS separately from the NVMe controller.

Sources: [femu-scripts/ide-run.sh]()

## Debugging Checklist

When troubleshooting FEMU issues, follow this checklist:

1. **Environment Setup**
   - Verify hugepages are properly configured
   - Check tmpfs mounting for test images
   - Ensure KVM is available and working

2. **Build Configuration**
   - Build with debug symbols enabled
   - Check for relevant compiler warnings

3. **Runtime Analysis**
   - Use the appropriate run script (GDB, IDE, or standard)
   - Set breakpoints at key processing points
   - Monitor thread affinity and CPU usage
   - Check log output for error messages or warnings

4. **Code Tracing**
   - Follow the command processing pipeline from submission to completion
   - Verify FTL operations for the specific SSD mode
   - Check interrupt handling and DMA operations

Sources: [femu-scripts/gdb-run.sh](), [femu-scripts/getaff.sh](), [femu-scripts/ide-run.sh]()