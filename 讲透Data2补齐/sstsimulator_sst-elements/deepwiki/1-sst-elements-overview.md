<!-- source: DeepWiki mcp.deepwiki.com · repo sstsimulator/sst-elements · page 1 SST Elements Overview · fetched 2026-11-22 -->

# SST Elements Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTORS.TXT](CONTRIBUTORS.TXT)
- [Makefile.am](Makefile.am)
- [README.md](README.md)
- [autogen.sh](autogen.sh)
- [src/Makefile.am](src/Makefile.am)
- [src/sst/Makefile.am](src/sst/Makefile.am)
- [src/sst/elements/Makefile.am](src/sst/elements/Makefile.am)
- [src/sst/elements/ariel/arielfrontendcommon.cc](src/sst/elements/ariel/arielfrontendcommon.cc)
- [src/sst/elements/ariel/arielfrontendcommon.h](src/sst/elements/ariel/arielfrontendcommon.h)
- [src/sst/elements/ariel/frontend/epa/epafrontend.cc](src/sst/elements/ariel/frontend/epa/epafrontend.cc)
- [src/sst/elements/ariel/frontend/epa/epafrontend.h](src/sst/elements/ariel/frontend/epa/epafrontend.h)
- [src/sst/elements/firefly/hadesSHMEM.cc](src/sst/elements/firefly/hadesSHMEM.cc)
- [src/sst/elements/firefly/hadesSHMEM.h](src/sst/elements/firefly/hadesSHMEM.h)
- [src/sst/elements/firefly/nic.cc](src/sst/elements/firefly/nic.cc)
- [src/sst/elements/firefly/nic.h](src/sst/elements/firefly/nic.h)
- [src/sst/elements/firefly/nicArbitrateDMA.h](src/sst/elements/firefly/nicArbitrateDMA.h)
- [src/sst/elements/firefly/nicEntryBase.cc](src/sst/elements/firefly/nicEntryBase.cc)
- [src/sst/elements/firefly/nicEntryBase.h](src/sst/elements/firefly/nicEntryBase.h)
- [src/sst/elements/firefly/nicEvents.h](src/sst/elements/firefly/nicEvents.h)
- [src/sst/elements/firefly/nicMsgStream.cc](src/sst/elements/firefly/nicMsgStream.cc)
- [src/sst/elements/firefly/nicMsgStream.h](src/sst/elements/firefly/nicMsgStream.h)
- [src/sst/elements/firefly/nicRdmaStream.cc](src/sst/elements/firefly/nicRdmaStream.cc)
- [src/sst/elements/firefly/nicRdmaStream.h](src/sst/elements/firefly/nicRdmaStream.h)
- [src/sst/elements/firefly/nicRecvCtx.cc](src/sst/elements/firefly/nicRecvCtx.cc)
- [src/sst/elements/firefly/nicRecvCtx.h](src/sst/elements/firefly/nicRecvCtx.h)
- [src/sst/elements/firefly/nicRecvEntry.h](src/sst/elements/firefly/nicRecvEntry.h)
- [src/sst/elements/firefly/nicRecvMachine.cc](src/sst/elements/firefly/nicRecvMachine.cc)
- [src/sst/elements/firefly/nicRecvMachine.h](src/sst/elements/firefly/nicRecvMachine.h)
- [src/sst/elements/firefly/nicRecvStream.cc](src/sst/elements/firefly/nicRecvStream.cc)
- [src/sst/elements/firefly/nicRecvStream.h](src/sst/elements/firefly/nicRecvStream.h)
- [src/sst/elements/firefly/nicSendEntry.h](src/sst/elements/firefly/nicSendEntry.h)
- [src/sst/elements/firefly/nicSendMachine.cc](src/sst/elements/firefly/nicSendMachine.cc)
- [src/sst/elements/firefly/nicSendMachine.h](src/sst/elements/firefly/nicSendMachine.h)
- [src/sst/elements/firefly/nicShmem.cc](src/sst/elements/firefly/nicShmem.cc)
- [src/sst/elements/firefly/nicShmem.h](src/sst/elements/firefly/nicShmem.h)
- [src/sst/elements/firefly/nicShmemMove.cc](src/sst/elements/firefly/nicShmemMove.cc)
- [src/sst/elements/firefly/nicShmemMove.h](src/sst/elements/firefly/nicShmemMove.h)
- [src/sst/elements/firefly/nicShmemRecvMachine.h](src/sst/elements/firefly/nicShmemRecvMachine.h)
- [src/sst/elements/firefly/nicShmemSendEntry.h](src/sst/elements/firefly/nicShmemSendEntry.h)
- [src/sst/elements/firefly/nicShmemStream.cc](src/sst/elements/firefly/nicShmemStream.cc)
- [src/sst/elements/firefly/nicShmemStream.h](src/sst/elements/firefly/nicShmemStream.h)
- [src/sst/elements/firefly/thingHeap.h](src/sst/elements/firefly/thingHeap.h)
- [src/sst/elements/firefly/virtNic.cc](src/sst/elements/firefly/virtNic.cc)
- [src/sst/elements/firefly/virtNic.h](src/sst/elements/firefly/virtNic.h)
- [src/sst/elements/vanadis/decoder/vdecoder.h](src/sst/elements/vanadis/decoder/vdecoder.h)
- [src/sst/elements/vanadis/decoder/vmipsdecoder.h](src/sst/elements/vanadis/decoder/vmipsdecoder.h)
- [src/sst/elements/vanadis/decoder/vriscv64decoder.h](src/sst/elements/vanadis/decoder/vriscv64decoder.h)
- [src/sst/elements/vanadis/inst/regfile.h](src/sst/elements/vanadis/inst/regfile.h)
- [src/sst/elements/vanadis/inst/vadd.h](src/sst/elements/vanadis/inst/vadd.h)
- [src/sst/elements/vanadis/inst/vaddi.h](src/sst/elements/vanadis/inst/vaddi.h)
- [src/sst/elements/vanadis/inst/vaddiu.h](src/sst/elements/vanadis/inst/vaddiu.h)
- [src/sst/elements/vanadis/inst/vand.h](src/sst/elements/vanadis/inst/vand.h)
- [src/sst/elements/vanadis/inst/vandi.h](src/sst/elements/vanadis/inst/vandi.h)
- [src/sst/elements/vanadis/inst/vbcmp.h](src/sst/elements/vanadis/inst/vbcmp.h)
- [src/sst/elements/vanadis/inst/vbcmpi.h](src/sst/elements/vanadis/inst/vbcmpi.h)
- [src/sst/elements/vanadis/inst/vbcmpil.h](src/sst/elements/vanadis/inst/vbcmpil.h)
- [src/sst/elements/vanadis/inst/vdivmod.h](src/sst/elements/vanadis/inst/vdivmod.h)
- [src/sst/elements/vanadis/inst/vfpsignlogic.h](src/sst/elements/vanadis/inst/vfpsignlogic.h)
- [src/sst/elements/vanadis/inst/vinst.h](src/sst/elements/vanadis/inst/vinst.h)
- [src/sst/elements/vanadis/inst/vinstall.h](src/sst/elements/vanadis/inst/vinstall.h)
- [src/sst/elements/vanadis/inst/vjl.h](src/sst/elements/vanadis/inst/vjl.h)
- [src/sst/elements/vanadis/inst/vjlr.h](src/sst/elements/vanadis/inst/vjlr.h)
- [src/sst/elements/vanadis/inst/vjr.h](src/sst/elements/vanadis/inst/vjr.h)
- [src/sst/elements/vanadis/inst/vjump.h](src/sst/elements/vanadis/inst/vjump.h)
- [src/sst/elements/vanadis/inst/vmulsplit.h](src/sst/elements/vanadis/inst/vmulsplit.h)
- [src/sst/elements/vanadis/inst/vscmp.h](src/sst/elements/vanadis/inst/vscmp.h)
- [src/sst/elements/vanadis/inst/vscmpi.h](src/sst/elements/vanadis/inst/vscmpi.h)
- [src/sst/elements/vanadis/inst/vsetreg.h](src/sst/elements/vanadis/inst/vsetreg.h)
- [src/sst/elements/vanadis/inst/vspeculate.h](src/sst/elements/vanadis/inst/vspeculate.h)
- [src/sst/elements/vanadis/lsq/vbasiclsq.h](src/sst/elements/vanadis/lsq/vbasiclsq.h)
- [src/sst/elements/vanadis/lsq/vlsq.h](src/sst/elements/vanadis/lsq/vlsq.h)
- [src/sst/elements/vanadis/lsq/vmemwriterec.h](src/sst/elements/vanadis/lsq/vmemwriterec.h)
- [src/sst/elements/vanadis/os/include/futex.h](src/sst/elements/vanadis/os/include/futex.h)
- [src/sst/elements/vanadis/os/include/process.h](src/sst/elements/vanadis/os/include/process.h)
- [src/sst/elements/vanadis/os/syscall/getaffinity.h](src/sst/elements/vanadis/os/syscall/getaffinity.h)
- [src/sst/elements/vanadis/os/syscall/getcpu.h](src/sst/elements/vanadis/os/syscall/getcpu.h)
- [src/sst/elements/vanadis/os/syscall/setaffinity.h](src/sst/elements/vanadis/os/syscall/setaffinity.h)
- [src/sst/elements/vanadis/os/vappruntimememory.h](src/sst/elements/vanadis/os/vappruntimememory.h)
- [src/sst/elements/vanadis/os/vnodeos.cc](src/sst/elements/vanadis/os/vnodeos.cc)
- [src/sst/elements/vanadis/os/vnodeos.h](src/sst/elements/vanadis/os/vnodeos.h)
- [src/sst/elements/vanadis/tests/basic_vanadis.py](src/sst/elements/vanadis/tests/basic_vanadis.py)
- [src/sst/elements/vanadis/tests/boom_vanadis-kingsley.py](src/sst/elements/vanadis/tests/boom_vanadis-kingsley.py)
- [src/sst/elements/vanadis/tests/no_rtr_vanadis.py](src/sst/elements/vanadis/tests/no_rtr_vanadis.py)
- [src/sst/elements/vanadis/tests/small/misc/openmp/mipsel/2core-2thread/vanadis.stdout.gold](src/sst/elements/vanadis/tests/small/misc/openmp/mipsel/2core-2thread/vanadis.stdout.gold)
- [src/sst/elements/vanadis/vanadis.cc](src/sst/elements/vanadis/vanadis.cc)
- [src/sst/elements/vanadis/vanadis.h](src/sst/elements/vanadis/vanadis.h)

</details>



This document provides a high-level overview of the Structural Simulation Toolkit (SST) Elements repository, which contains a collection of components, subcomponents, and modules that can be used to build complex computer architecture simulations.

## Purpose and Scope

The SST Elements repository contains the component libraries that work with the SST Core simulation framework. These elements provide the building blocks for creating detailed simulations of computer systems, from individual processor cores to complete networks of computing nodes. This document introduces the major simulation components and their relationships.

## SST Elements Architecture

```mermaid
graph TB
    subgraph "SST Core Framework"
        CORE["SST Core"]
    end
    
    subgraph "CPU Simulation Elements"
        VANADIS["Vanadis<br/>CPU Simulator<br/>RISC-V64/MIPS"]
        ARIEL["Ariel<br/>Tracing CPU"]
    end
    
    subgraph "Memory Hierarchy Elements"
        MEMH["memHierarchy<br/>Cache/Memory System"]
    end
    
    subgraph "Network & Communication Elements"
        FIREFLY["Firefly<br/>NIC & SHMEM"]
        MERLIN["Merlin<br/>Network Topologies"]
    end
    
    subgraph "Workload Generation Elements"
        EMBER["Ember<br/>Synthetic Motifs"]
        ZODIAC["Zodiac<br/>Trace Replay"]
    end
    
    subgraph "Specialized Elements"
        BALAR["Balar<br/>GPGPU-Sim Interface"]
        LLYR["Llyr<br/>Dataflow Simulation"]
        MMU["MMU<br/>Memory Management"]
    end
    
    %% Primary relationships
    CORE --> VANADIS
    CORE --> ARIEL
    CORE --> FIREFLY
    CORE --> EMBER
    
    VANADIS --> MEMH
    ARIEL --> MEMH
    BALAR --> MEMH
    
    FIREFLY --> MEMH
    EMBER --> FIREFLY
    EMBER --> MERLIN
    
    VANADIS --> MMU
```

Sources: [src/sst/elements/vanadis/vanadis.cc:33-398](). [src/sst/elements/vanadis/decoder/vriscv64decoder.h:44-300](). [src/sst/elements/vanadis/decoder/vmipsdecoder.h:171-431](). [src/sst/elements/firefly/nic.cc:36-377]().

## Core Components Overview

### Vanadis CPU Simulator

Vanadis is a detailed CPU simulator that supports both RISC-V64 and MIPS instruction set architectures. It implements an out-of-order execution pipeline with register renaming, reorder buffer, and multiple functional units.

```mermaid
graph TB
    subgraph "Vanadis CPU Component"
        CPU["VANADIS_COMPONENT"]
        
        subgraph "Decoder"
            DECODER["VanadisDecoder"]
            RISCV["VanadisRISCV64Decoder"]
            MIPS["VanadisMIPSDecoder"]
            BRANCH["VanadisBasicBranchUnit"]
            OS_HANDLER["VanadisOSHandler"]
        end
        
        subgraph "Pipeline"
            ROB["Reorder Buffer"]
            ISA_TABLES["ISA Tables"]
            REG_FILE["Register Files"]
            FU_INT["Integer Functional Units"]
            FU_FP["FP Functional Units"]
            FU_BRANCH["Branch Units"]
        end
        
        subgraph "Memory Interface"
            LSQ["VanadisBasicLoadStoreQueue"]
            MEM_IF["StandardMem Interface"]
        end
    end
    
    subgraph "Memory Hierarchy"
        L1I["L1 I-Cache"]
        L1D["L1 D-Cache"]
        L2["L2 Cache"]
        MMU["MMU"]
    end
    
    CPU --> DECODER
    DECODER --> RISCV
    DECODER --> MIPS
    DECODER --> BRANCH
    DECODER --> OS_HANDLER
    
    CPU --> ROB
    CPU --> ISA_TABLES
    CPU --> REG_FILE
    CPU --> FU_INT
    CPU --> FU_FP
    CPU --> FU_BRANCH
    
    CPU --> LSQ
    LSQ --> MEM_IF
    MEM_IF --> L1D
    CPU --> L1I
    
    L1I --> L2
    L1D --> L2
    
    L1I --> MMU
    L1D --> MMU
```

Sources: [src/sst/elements/vanadis/vanadis.cc:33-398](). [src/sst/elements/vanadis/vanadis.h:105-114](). [src/sst/elements/vanadis/tests/basic_vanadis.py:330-442]().

### Firefly Network Interface and Communication

Firefly provides network interface controller (NIC) simulation and implements communication protocols including SHMEM (Symmetric Hierarchical Memory).

```mermaid
graph TB
    subgraph "Firefly NIC Component"
        NIC["Nic"]
        
        subgraph "Send Path"
            SEND_MACHINE["SendMachine"]
            SEND_ENTRY["SendEntryBase"]
        end
        
        subgraph "Receive Path"
            RECV_MACHINE["RecvMachine"]
            RECV_CTX["RecvCtx"]
            STREAM["Stream"]
        end
        
        subgraph "SHMEM Implementation"
            SHMEM["Shmem"]
            SHMEM_MOVE["ShmemMove"]
        end
        
        subgraph "Virtual NICs"
            VNIC1["VirtNic 0"]
            VNIC2["VirtNic 1"]
            VNICN["VirtNic N"]
        end
    end
    
    subgraph "Network Interface"
        LINK_CONTROL["SimpleNetwork Interface"]
    end
    
    subgraph "Host Interface"
        CORE_LINKS["Core Links"]
        MEM_MODEL["MemoryModel"]
    end
    
    NIC --> SEND_MACHINE
    NIC --> RECV_MACHINE
    NIC --> SHMEM
    
    SEND_MACHINE --> SEND_ENTRY
    RECV_MACHINE --> RECV_CTX
    RECV_CTX --> STREAM
    
    SHMEM --> SHMEM_MOVE
    
    NIC --> VNIC1
    NIC --> VNIC2
    NIC --> VNICN
    
    NIC --> LINK_CONTROL
    NIC --> MEM_MODEL
    
    VNIC1 --> CORE_LINKS
    VNIC2 --> CORE_LINKS
    VNICN --> CORE_LINKS
```

Sources: [src/sst/elements/firefly/nic.cc:36-377](). [src/sst/elements/firefly/nic.h:57-150](). [src/sst/elements/firefly/nicSendMachine.cc:24-52]().

### Memory Hierarchy

The memory hierarchy in SST Elements provides a complete memory system simulation, including caches, memory controllers, and coherence protocols.

```mermaid
graph TB
    subgraph "CPU Components"
        CPU["CPU"]
        LSQ["Load/Store Queue"]
    end
    
    subgraph "Cache Hierarchy"
        L1I["L1 I-Cache"]
        L1D["L1 D-Cache"]
        L2["L2 Cache"]
        LLC["Last-Level Cache"]
    end
    
    subgraph "Memory Controllers"
        DIR_CTRL["Directory Controller"]
        MEM_CTRL["Memory Controller"]
    end
    
    subgraph "Memory Model"
        SIMPLE_MEM["Simple Memory"]
        DETAILED_MEM["Detailed Memory"]
    end
    
    subgraph "Memory Management"
        MMU["Memory Management Unit"]
        TLB["Translation Lookaside Buffer"]
    end
    
    CPU --> LSQ
    LSQ --> L1D
    CPU --> L1I
    
    L1I --> L2
    L1D --> L2
    L2 --> LLC
    
    LLC --> DIR_CTRL
    DIR_CTRL --> MEM_CTRL
    MEM_CTRL --> SIMPLE_MEM
    MEM_CTRL --> DETAILED_MEM
    
    L1I --> TLB
    L1D --> TLB
    TLB --> MMU
```

Sources: [src/sst/elements/vanadis/tests/basic_vanadis.py:280-319](). [src/sst/elements/vanadis/tests/basic_vanadis.py:408-442]().

## Key Simulation Components

### Vanadis CPU

Vanadis is a cycle-approximate, out-of-order CPU simulator that supports both RISC-V64 and MIPS instruction sets. Key features include:

- Out-of-order execution with register renaming
- Configurable functional units with different latencies
- Reorder buffer for instruction retirement
- Support for hardware multi-threading
- Integration with memory hierarchy through standard interfaces
- OS simulation for system calls and process management

The CPU pipeline includes stages for fetch, decode, issue, execute, and retire, with configurable parameters for each stage.

| Pipeline Stage | Configurable Parameters |
|----------------|-------------------------|
| Fetch | `fetches_per_cycle` |
| Decode | `decodes_per_cycle` |
| Issue | `issues_per_cycle` |
| Execute | Functional unit count and latency |
| Retire | `retires_per_cycle` |

Sources: [src/sst/elements/vanadis/vanadis.cc:354-362](). [src/sst/elements/vanadis/vanadis.h:115-155](). [src/sst/elements/vanadis/tests/basic_vanadis.py:81-85]().

### Firefly NIC and Communication

Firefly provides network interface controller (NIC) simulation with the following features:

- Support for multiple virtual NICs per physical NIC
- Send and receive machines for network communication
- SHMEM implementation for one-sided communication
- Integration with memory models for DMA operations
- Support for different virtual networks (VNs) for different traffic types

The NIC component connects to the network through a SimpleNetwork interface and to the host through memory interfaces and core links.

Sources: [src/sst/elements/firefly/nic.cc:36-168](). [src/sst/elements/firefly/nic.h:57-150](). [src/sst/elements/firefly/nicShmem.cc:23-275]().

### Memory Management

The MMU component provides memory management functionality:

- Virtual to physical address translation
- Page fault handling
- TLB simulation
- Memory protection

It integrates with the CPU and memory hierarchy components to provide a complete memory system simulation.

Sources: [src/sst/elements/vanadis/os/vnodeos.cc:101-114](). [src/sst/elements/vanadis/tests/basic_vanadis.py:170-177]().

## Component Integration

SST Elements components are designed to be modular and composable. They can be connected together to form complete system simulations. The following diagram shows how the components are typically connected in a simulation:

```mermaid
graph TB
    subgraph "Node"
        subgraph "CPU"
            VANADIS["Vanadis CPU"]
            LSQ["Load/Store Queue"]
        end
        
        subgraph "Memory Hierarchy"
            L1I["L1 I-Cache"]
            L1D["L1 D-Cache"]
            L2["L2 Cache"]
            DIR["Directory Controller"]
            MEM["Memory Controller"]
        end
        
        subgraph "Network Interface"
            NIC["Firefly NIC"]
            SHMEM["SHMEM Engine"]
        end
        
        subgraph "OS"
            NODE_OS["VanadisNodeOS"]
            MMU["MMU"]
        end
    end
    
    subgraph "Network"
        ROUTER["Merlin Router"]
    end
    
    VANADIS --> LSQ
    VANADIS --> L1I
    LSQ --> L1D
    
    L1I --> L2
    L1D --> L2
    L2 --> DIR
    DIR --> MEM
    
    VANADIS --> NODE_OS
    NODE_OS --> MMU
    
    VANADIS --> NIC
    NIC --> SHMEM
    NIC --> ROUTER
    
    NODE_OS --> MEM
```

Sources: [src/sst/elements/vanadis/tests/basic_vanadis.py:329-442](). [src/sst/elements/vanadis/tests/basic_vanadis.py:455-537]().

## Configuration and Usage

SST Elements components are configured through Python scripts that define the components, their parameters, and their connections. The following example shows a simplified configuration for a Vanadis CPU with memory hierarchy:

```python
# Create CPU
cpu = sst.Component("cpu", "vanadis.VanadisCPU")
cpu.addParams({
    "clock": "2.3GHz",
    "hardware_threads": 1,
    "physical_fp_registers": 168,
    "physical_integer_registers": 180,
    "reorder_slots": 64,
    "decodes_per_cycle": 4,
    "issues_per_cycle": 4,
    "retires_per_cycle": 4
})

# Create decoder
decoder = cpu.setSubComponent("decoder", "vanadis.VanadisRISCV64Decoder", 0)
decoder.addParams({
    "uop_cache_entries": 1536,
    "predecode_cache_entries": 4
})

# Create LSQ
lsq = cpu.setSubComponent("lsq", "vanadis.VanadisBasicLoadStoreQueue")
lsq.addParams({
    "max_stores": 8,
    "max_loads": 16
})

# Create memory interfaces
cpu_dcache_if = lsq.setSubComponent("memory_interface", "memHierarchy.standardInterface")
cpu_icache_if = cpu.setSubComponent("mem_interface_inst", "memHierarchy.standardInterface")

# Create caches
l1dcache = sst.Component("l1dcache", "memHierarchy.Cache")
l1icache = sst.Component("l1icache", "memHierarchy.Cache")
l2cache = sst.Component("l2cache", "memHierarchy.Cache")

# Connect components
sst.Link("cpu_dcache_link").connect((cpu_dcache_if, "port", "1ns"), (l1dcache, "high_network_0", "1ns"))
sst.Link("cpu_icache_link").connect((cpu_icache_if, "port", "1ns"), (l1icache, "high_network_0", "1ns"))
```

Sources: [src/sst/elements/vanadis/tests/basic_vanadis.py:329-442]().

## Summary

The SST Elements repository provides a comprehensive set of components for computer architecture simulation. The key components include:

1. **Vanadis CPU Simulator**: A detailed out-of-order CPU simulator supporting RISC-V64 and MIPS
2. **Firefly NIC and Communication**: Network interface and communication protocols
3. **Memory Hierarchy**: Cache and memory system simulation
4. **Memory Management**: Virtual memory and address translation
5. **Network Simulation**: Topology and routing simulation

These components can be combined to create complete system simulations, from single-core processors to large-scale distributed systems.

For more detailed information on specific components, refer to the respective component documentation.

---

