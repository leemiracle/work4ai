# Page: SST Elements Overview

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

# Page: Build System and Infrastructure

# Build System and Infrastructure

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
- [src/sst/elements/ariel/Makefile.am](src/sst/elements/ariel/Makefile.am)
- [src/sst/elements/ariel/api/Makefile.am](src/sst/elements/ariel/api/Makefile.am)
- [src/sst/elements/ariel/arielfrontendcommon.cc](src/sst/elements/ariel/arielfrontendcommon.cc)
- [src/sst/elements/ariel/arielfrontendcommon.h](src/sst/elements/ariel/arielfrontendcommon.h)
- [src/sst/elements/ariel/configure.m4](src/sst/elements/ariel/configure.m4)
- [src/sst/elements/ariel/frontend/epa/epafrontend.cc](src/sst/elements/ariel/frontend/epa/epafrontend.cc)
- [src/sst/elements/ariel/frontend/epa/epafrontend.h](src/sst/elements/ariel/frontend/epa/epafrontend.h)
- [src/sst/elements/ariel/frontend/simple/examples/stream/Makefile](src/sst/elements/ariel/frontend/simple/examples/stream/Makefile)
- [src/sst/elements/ariel/mpi/Makefile.am](src/sst/elements/ariel/mpi/Makefile.am)
- [src/sst/elements/ariel/tests/testMPI/hello.cc](src/sst/elements/ariel/tests/testMPI/hello.cc)
- [src/sst/elements/ariel/tests/testMPI/reduce.cc](src/sst/elements/ariel/tests/testMPI/reduce.cc)
- [src/sst/elements/ariel/tests/testMPI/test-mpi.py](src/sst/elements/ariel/tests/testMPI/test-mpi.py)
- [src/sst/elements/ariel/tests/testsuite_default_Ariel.py](src/sst/elements/ariel/tests/testsuite_default_Ariel.py)
- [src/sst/elements/ariel/tests/testsuite_mpi_Ariel.py](src/sst/elements/ariel/tests/testsuite_mpi_Ariel.py)
- [src/sst/elements/ariel/tests/testsuite_testio_Ariel.py](src/sst/elements/ariel/tests/testsuite_testio_Ariel.py)
- [src/sst/elements/memHierarchy/tests/testsuite_default_memHierarchy_memHSieve.py](src/sst/elements/memHierarchy/tests/testsuite_default_memHierarchy_memHSieve.py)

</details>



This document describes the build system and infrastructure components that enable the compilation and integration of SST Elements. It covers the autotools-based build system, component registration mechanisms, and testing frameworks used across the repository.

## Overview of SST Elements Build System

The SST Elements repository uses an autotools-based build system (autoconf, automake, libtool) to manage the compilation and installation of simulation components. This system provides a flexible framework for handling dependencies, configuration options, and platform-specific adaptations.

```mermaid
flowchart TD
    subgraph "Build System Components"
        autogen["autogen.sh<br/>Element Discovery"]
        configure["configure<br/>Platform Detection"]
        makefiles["Makefile.am Files<br/>Build Rules"]
        m4files["M4 Files<br/>Configuration Macros"]
    end

    subgraph "Build Process Flow"
        autogen --> configure
        configure --> make["make<br/>Compilation"]
        make --> install["make install<br/>Installation"]
    end

    subgraph "Element Registration"
        register["SST_REGISTER_TOOL<br/>Component Registration"]
        element_config["Element Config Files<br/>(configure.m4)"]
    end

    autogen -.-> element_config
    element_config -.-> configure
    makefiles -.-> make
    register -.-> install
```

Sources: [autogen.sh](), [Makefile.am](), [src/sst/elements/ariel/Makefile.am]()

## Element Discovery and Configuration

The build system automatically discovers and configures elements within the repository. This process is primarily managed by the `autogen.sh` script, which scans the `src/sst/elements` directory for components and generates the necessary configuration files.

### Element Discovery Process

1. The `autogen.sh` script scans the `src/sst/elements` directory for subdirectories
2. For each element directory:
   - If a `.ignore` file exists (and no `.unignore` file), the element is skipped
   - If a `configure.m4` file exists, it's included in the build configuration
   - If a `Makefile.am` exists, the element is added to the build process
3. Configuration files are generated to include discovered elements

```mermaid
flowchart TD
    scan["Scan src/sst/elements"]
    check_ignore["Check for .ignore/.unignore"]
    check_m4["Check for configure.m4"]
    check_makefile["Check for Makefile.am"]
    add_m4["Add to m4 includes"]
    add_make["Add to build list"]
    generate["Generate config files"]

    scan --> check_ignore
    check_ignore -- "No .ignore" --> check_m4
    check_ignore -- ".ignore exists" --> skip["Skip element"]
    check_m4 -- "configure.m4 exists" --> add_m4
    check_m4 -- "No configure.m4" --> check_makefile
    check_makefile -- "Makefile.am exists" --> add_make
    add_m4 --> generate
    add_make --> generate
```

Sources: [autogen.sh:54-101]()

### Element Configuration Files

Each element can include a `configure.m4` file that defines element-specific configuration options, dependency checks, and build flags. These files are processed during the configuration phase to determine which elements can be built on the current system.

Example from Ariel element:

```
SST_ariel_CONFIG
├── Check for PIN tool
├── Check for ptrace capabilities
├── Check for shared memory support
├── Check for zlib compression library
└── Configure API and MPI subdirectories
```

Sources: [src/sst/elements/ariel/configure.m4]()

## Makefile Structure

The repository uses a hierarchical structure of Makefile.am files to define build rules. The top-level Makefile.am includes subdirectories, which in turn include element-specific Makefiles.

```mermaid
flowchart TD
    root["Makefile.am<br/>(Repository Root)"]
    src["src/Makefile.am"]
    sst["src/sst/Makefile.am"]
    elements["src/sst/elements/Makefile.am"]
    element_makefiles["Element-specific Makefile.am<br/>(e.g., ariel/Makefile.am)"]
    
    root --> src
    src --> sst
    sst --> elements
    elements --> element_makefiles
```

Sources: [Makefile.am](), [src/Makefile.am](), [src/sst/Makefile.am](), [src/sst/elements/Makefile.am](), [src/sst/elements/ariel/Makefile.am]()

### Element-Specific Makefiles

Each element directory contains a Makefile.am that defines:

1. Component sources and headers
2. Build flags and dependencies
3. Installation rules
4. Testing infrastructure

Example structure from Ariel element:

```
ariel/Makefile.am
├── Define component library (libariel.la)
├── Source files and headers
├── Conditional compilation based on dependencies
├── Installation rules
└── PIN tool compilation (if available)
```

Sources: [src/sst/elements/ariel/Makefile.am]()

## Component Registration

SST Elements uses a registration mechanism to make components discoverable by the SST Core at runtime. This is handled through the `SST_REGISTER_TOOL` macro, which registers element sources, tests, and other metadata.

```mermaid
flowchart LR
    subgraph "Registration Process"
        install["make install"]
        register["SST_REGISTER_TOOL"]
        core["SST Core Registry"]
    end

    install --> register
    register --> core

    subgraph "Registered Information"
        source["Element Source Location"]
        tests["Element Test Location"]
        testsuites["Element Test Suites"]
        libraries["Element Libraries"]
    end

    register --> source
    register --> tests
    register --> testsuites
    register --> libraries
```

Sources: [src/sst/elements/ariel/Makefile.am:247-253](), [src/sst/elements/ariel/Makefile.am:284-289](), [Makefile.am:10-15]()

## Testing Infrastructure

The SST Elements repository includes a comprehensive testing framework to validate component functionality. Tests are organized by element and use Python-based test scripts that leverage the SST Python API.

### Test Organization

Tests are typically located in an element's `tests` directory and include:

1. Python test scripts that define simulation configurations
2. Reference output files for validation
3. Test applications and input data
4. Test suite definitions

```mermaid
flowchart TD
    subgraph "Element Test Structure"
        testsuite["testsuite_*.py<br/>Test Suite Definition"]
        testscripts["Python Test Scripts<br/>Simulation Configurations"]
        reffiles["Reference Files<br/>Expected Output"]
        testapps["Test Applications<br/>Compiled During Test"]
    end

    testsuite --> testscripts
    testscripts --> simulation["SST Simulation Run"]
    simulation --> output["Test Output"]
    output --> compare["Compare with Reference"]
    reffiles --> compare
    compare --> result["Pass/Fail Result"]
```

Sources: [src/sst/elements/ariel/tests/testsuite_default_Ariel.py](), [src/sst/elements/ariel/tests/testsuite_testio_Ariel.py](), [src/sst/elements/ariel/tests/testsuite_mpi_Ariel.py](), [src/sst/elements/memHierarchy/tests/testsuite_default_memHierarchy_memHSieve.py]()

### Test Suite Implementation

Test suites are implemented as Python classes that inherit from `SSTTestCase`. Each test method defines a specific test scenario and uses helper methods to:

1. Set up test environments
2. Run SST simulations
3. Validate outputs against references
4. Clean up test artifacts

Example test flow from Ariel:

```
ArielTestCase
├── setUp() - Compile test applications
├── test_*() - Individual test cases
│   ├── Configure test parameters
│   ├── Run SST simulation
│   └── Validate outputs
└── tearDown() - Clean up
```

Sources: [src/sst/elements/ariel/tests/testsuite_default_Ariel.py:26-107](), [src/sst/elements/ariel/tests/testsuite_testio_Ariel.py:28-248]()

## Platform-Specific Adaptations

The build system includes mechanisms to handle platform-specific differences, particularly between Linux and macOS environments. These adaptations ensure that SST Elements can be built and run on various platforms.

```mermaid
flowchart TD
    configure["configure<br/>Platform Detection"]
    
    subgraph "Platform-Specific Code"
        osx_check["#ifdef SST_COMPILE_MACOSX<br/>macOS-specific code"]
        linux_check["#ifndef SST_COMPILE_MACOSX<br/>Linux-specific code"]
    end
    
    subgraph "Conditional Compilation"
        pin_check["PIN Tool Support"]
        ptrace_check["ptrace Support"]
        mpi_check["MPI Support"]
    end
    
    configure --> osx_check
    configure --> linux_check
    configure --> pin_check
    configure --> ptrace_check
    configure --> mpi_check
```

Sources: [src/sst/elements/ariel/frontend/epa/epafrontend.cc:11-13](), [src/sst/elements/ariel/frontend/epa/epafrontend.cc:201-206](), [src/sst/elements/ariel/Makefile.am:139-298]()

## External Tool Integration

The build system supports integration with external tools that enhance SST Elements functionality. Notable examples include:

1. **PIN Tool** - For dynamic binary instrumentation in Ariel
2. **EPA Tools** - Alternative instrumentation framework
3. **MPI** - For parallel application tracing

```mermaid
flowchart TD
    subgraph "External Tool Integration"
        pin["PIN Tool<br/>Binary Instrumentation"]
        epa["EPA Tools<br/>Alternative Instrumentation"]
        mpi["MPI<br/>Parallel Application Support"]
    end
    
    subgraph "Integration Points"
        configure["configure<br/>Tool Detection"]
        build["Conditional Build Rules"]
        runtime["Runtime Environment Setup"]
    end
    
    pin --> configure
    epa --> configure
    mpi --> configure
    
    configure --> build
    build --> runtime
```

Sources: [src/sst/elements/ariel/Makefile.am:13-20](), [src/sst/elements/ariel/Makefile.am:111-116](), [src/sst/elements/ariel/frontend/epa/epafrontend.cc:152-170]()

## Summary

The SST Elements build system provides a flexible and extensible framework for managing the compilation, installation, and testing of simulation components. Key features include:

1. Automatic element discovery and configuration
2. Platform-specific adaptations
3. External tool integration
4. Comprehensive testing infrastructure
5. Component registration for runtime discovery

This infrastructure enables developers to focus on implementing simulation components while providing a consistent build and test environment across the repository.

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sst/elements/cacheTracer/tests/testsuite_default_cacheTracer.py](src/sst/elements/cacheTracer/tests/testsuite_default_cacheTracer.py)
- [src/sst/elements/cassini/tests/testsuite_default_cassini_prefetch.py](src/sst/elements/cassini/tests/testsuite_default_cassini_prefetch.py)
- [src/sst/elements/ember/tests/ESshmem_List-of-Tests](src/sst/elements/ember/tests/ESshmem_List-of-Tests)
- [src/sst/elements/ember/tests/testsuite_default_ember_ESshmem.py](src/sst/elements/ember/tests/testsuite_default_ember_ESshmem.py)
- [src/sst/elements/ember/tests/testsuite_default_ember_nightly.py](src/sst/elements/ember/tests/testsuite_default_ember_nightly.py)
- [src/sst/elements/ember/tests/testsuite_default_ember_qos.py](src/sst/elements/ember/tests/testsuite_default_ember_qos.py)
- [src/sst/elements/ember/tests/testsuite_default_ember_sweep.py](src/sst/elements/ember/tests/testsuite_default_ember_sweep.py)
- [src/sst/elements/kingsley/tests/testsuite_default_kingsley.py](src/sst/elements/kingsley/tests/testsuite_default_kingsley.py)
- [src/sst/elements/memHierarchy/tests/testsuite_default_memHierarchy_hybridsim.py](src/sst/elements/memHierarchy/tests/testsuite_default_memHierarchy_hybridsim.py)
- [src/sst/elements/memHierarchy/tests/testsuite_default_memHierarchy_memHA.py](src/sst/elements/memHierarchy/tests/testsuite_default_memHierarchy_memHA.py)
- [src/sst/elements/memHierarchy/tests/testsuite_default_memHierarchy_sdl.py](src/sst/elements/memHierarchy/tests/testsuite_default_memHierarchy_sdl.py)
- [src/sst/elements/merlin/tests/testsuite_default_merlin.py](src/sst/elements/merlin/tests/testsuite_default_merlin.py)
- [src/sst/elements/messier/tests/testsuite_default_Messier.py](src/sst/elements/messier/tests/testsuite_default_Messier.py)
- [src/sst/elements/miranda/tests/testsuite_default_miranda.py](src/sst/elements/miranda/tests/testsuite_default_miranda.py)
- [src/sst/elements/prospero/tests/testsuite_default_prospero.py](src/sst/elements/prospero/tests/testsuite_default_prospero.py)
- [src/sst/elements/rdmaNic/tests/testsuite_default_rdmaNic.py](src/sst/elements/rdmaNic/tests/testsuite_default_rdmaNic.py)
- [src/sst/elements/samba/tests/testsuite_default_Samba.py](src/sst/elements/samba/tests/testsuite_default_Samba.py)
- [src/sst/elements/shogun/tests/testsuite_default_shogun.py](src/sst/elements/shogun/tests/testsuite_default_shogun.py)
- [src/sst/elements/vanadis/tests/testsuite_default_vanadis.py](src/sst/elements/vanadis/tests/testsuite_default_vanadis.py)
- [src/sst/elements/zodiac/test/testsuite_default_SiriusZodiacTrace.py](src/sst/elements/zodiac/test/testsuite_default_SiriusZodiacTrace.py)

</details>



## Purpose and Scope

The SST Elements Testing Framework provides comprehensive validation infrastructure for all simulation components within the SST Elements repository. This framework ensures correctness, performance consistency, and cross-platform compatibility across the diverse collection of simulation elements including CPU simulators, memory hierarchies, network components, and specialized simulation modules.

This document covers the testing infrastructure, test execution patterns, and validation approaches used across SST Elements. For information about specific simulation components being tested, see the individual component documentation sections [2](#2), [3](#3), [4](#4), and [6](#6).

## Framework Architecture

The testing framework is built on Python's unittest infrastructure with specialized extensions for SST simulation testing. All test suites inherit from the base `SSTTestCase` class and follow standardized patterns for simulation execution and validation.

```mermaid
graph TB
    subgraph "Test Framework Core"
        SSTTestCase["SSTTestCase<br/>(Base Class)"]
        sst_unittest["sst_unittest<br/>(Core Framework)"]
        sst_unittest_support["sst_unittest_support<br/>(Utilities)"]
        sst_unittest_parameterized["sst_unittest_parameterized<br/>(Parameterized Tests)"]
    end
    
    subgraph "Component Test Suites"
        testcase_vanadis["testcase_vanadis<br/>(Vanadis CPU Tests)"]
        testcase_memHierarchy["testcase_memHierarchy_sdl<br/>testcase_memHierarchy_memHA<br/>(Memory Hierarchy Tests)"]
        testcase_merlin["testcase_merlin_Component<br/>(Network Topology Tests)"]
        testcase_rdmaNic["testcase_rdmaNic<br/>(RDMA NIC Tests)"]
        testcase_prospero["testcase_prospero<br/>(Memory Trace Tests)"]
        testcase_ember["testcase_Ember_ESshmem<br/>testcase_EmberSweep<br/>(Workload Generation Tests)"]
    end
    
    subgraph "Test Execution Flow"
        run_sst["run_sst()<br/>(SST Simulation Execution)"]
        compare_output["Output Comparison<br/>(testing_compare_diff, testing_compare_sorted_diff)"]
        reference_files["Reference Files<br/>(refFiles/ directories)"]
    end
    
    SSTTestCase --> testcase_vanadis
    SSTTestCase --> testcase_memHierarchy
    SSTTestCase --> testcase_merlin
    SSTTestCase --> testcase_rdmaNic
    SSTTestCase --> testcase_prospero
    SSTTestCase --> testcase_ember
    
    sst_unittest --> SSTTestCase
    sst_unittest_support --> SSTTestCase
    sst_unittest_parameterized --> testcase_vanadis
    sst_unittest_parameterized --> testcase_rdmaNic
    sst_unittest_parameterized --> testcase_ember
    
    testcase_vanadis --> run_sst
    testcase_memHierarchy --> run_sst
    testcase_merlin --> run_sst
    run_sst --> compare_output
    compare_output --> reference_files
```

**Sources:** [src/sst/elements/vanadis/tests/testsuite_default_vanadis.py:3-4](), [src/sst/elements/memHierarchy/tests/testsuite_default_memHierarchy_sdl.py:3-4](), [src/sst/elements/merlin/tests/testsuite_default_merlin.py:3-4]()

## Test Types and Classification

The framework supports several distinct test patterns optimized for different validation requirements:

| Test Type | Purpose | Example Components | Key Characteristics |
|-----------|---------|-------------------|-------------------|
| **Basic Component Tests** | Validate core functionality | Miranda, Cassini, Kingsley | Single test per component feature |
| **Parameterized Tests** | Comprehensive parameter sweeps | Vanadis, RDMA NIC, Ember | Matrix-driven test generation |
| **Reference Validation** | Output correctness verification | All components | Golden file comparison |
| **Cross-Platform Tests** | Architecture compatibility | Vanadis (RISC-V/MIPS) | Multi-ISA validation |
| **Nightly Tests** | Extended validation suites | Prospero, Ember sweeps | Resource-intensive tests |

### Parameterized Test Framework

Several components use parameterized testing to achieve comprehensive coverage across multiple configurations. The parameterized framework generates test matrices dynamically:

```mermaid
graph LR
    subgraph "Test Matrix Generation"
        build_test_matrix["build_vanadis_test_matrix()<br/>build_rdmaNic_test_matrix()<br/>build_ESshmem_test_matrix()"]
        test_matrix["Test Matrix<br/>(List of test configurations)"]
        parameterized_expand["@parameterized.expand<br/>(Decorator)"]
    end
    
    subgraph "Test Execution"
        test_template["Test Template Methods<br/>(vanadis_test_template,<br/>rdmaNic_test_template)"]
        sst_execution["SST Simulation<br/>(run_sst)"]
        validation["Output Validation<br/>(Reference comparison)"]
    end
    
    build_test_matrix --> test_matrix
    test_matrix --> parameterized_expand
    parameterized_expand --> test_template
    test_template --> sst_execution
    sst_execution --> validation
```

**Sources:** [src/sst/elements/vanadis/tests/testsuite_default_vanadis.py:24-125](), [src/sst/elements/rdmaNic/tests/testsuite_default_rdmaNic.py:18-49](), [src/sst/elements/ember/tests/testsuite_default_ember_ESshmem.py:23-59]()

## Test Execution Workflow

The standard test execution pattern follows a consistent workflow across all SST Elements components:

```mermaid
flowchart TD
    setUp["setUp()<br/>(Test Initialization)"]
    checkSkip["Skip Condition Checks<br/>(Dependencies, Platform, Build Type)"]
    setupFiles["Test File Setup<br/>(Symlinks, Compilation, Downloads)"]
    
    subgraph "Test Execution Core"
        setEnv["Environment Setup<br/>(VANADIS_EXE, SST_* variables)"]
        runSST["run_sst()<br/>(SDL file, output files, timeout)"]
        captureOutput["Output Capture<br/>(stdout, stderr, MPI files)"]
    end
    
    subgraph "Validation Phase"
        checkErr["Error File Validation<br/>(os_test_file)"]
        compareOutput["Output Comparison<br/>(testing_compare_diff,<br/>testing_compare_sorted_diff,<br/>testing_stat_output_diff)"]
        assertions["Test Assertions<br/>(assertTrue, assertEqual)"]
    end
    
    tearDown["tearDown()<br/>(Cleanup)"]
    
    setUp --> checkSkip
    checkSkip --> setupFiles
    setupFiles --> setEnv
    setEnv --> runSST
    runSST --> captureOutput
    captureOutput --> checkErr
    checkErr --> compareOutput
    compareOutput --> assertions
    assertions --> tearDown
```

**Sources:** [src/sst/elements/vanadis/tests/testsuite_default_vanadis.py:170-262](), [src/sst/elements/memHierarchy/tests/testsuite_default_memHierarchy_memHA.py:184-245]()

## Component-Specific Testing Approaches

### CPU Simulation Testing (Vanadis)

The Vanadis CPU simulator uses the most comprehensive testing approach with cross-architecture validation:

- **Architecture Coverage**: Tests both RISC-V64 and MIPS architectures
- **Test Categories**: Basic I/O, mathematics, operations, miscellaneous functions, multi-threading
- **Compilation Integration**: Automatic test program compilation using musl cross-compilers
- **OS Integration**: Validates system call handling and OS interaction

**Sources:** [src/sst/elements/vanadis/tests/testsuite_default_vanadis.py:29-126]()

### Memory Hierarchy Testing

Memory hierarchy components use dual testing approaches:

1. **SDL Configuration Tests**: Validate different memory system topologies
2. **Hardware Abstraction Tests**: Test memory controllers, backends, and interfaces with statistical output comparison

**Sources:** [src/sst/elements/memHierarchy/tests/testsuite_default_memHierarchy_sdl.py:64-123](), [src/sst/elements/memHierarchy/tests/testsuite_default_memHierarchy_memHA.py:184-385]()

### Network Component Testing

Network components focus on topology validation and traffic pattern testing:

- **Topology Testing**: Dragon, Fat-tree, Torus, HyperX network configurations
- **Platform Dependencies**: Conditional testing based on external library availability (sympy for Polarfly/Polarstar)
- **Traffic Validation**: Sorted output comparison for non-deterministic network behavior

**Sources:** [src/sst/elements/merlin/tests/testsuite_default_merlin.py:77-110]()

## Test Infrastructure and Utilities

### File Organization Pattern

Each SST element follows a standardized directory structure for testing:

```
src/sst/elements/<component>/tests/
├── testsuite_default_<component>.py
├── refFiles/
│   ├── test_<component>_<case>.out
│   └── ...
├── <test_configuration>.py (SDL files)
└── test_data/ (component-specific test inputs)
```

### Output Validation Methods

The framework provides multiple output comparison strategies:

| Method | Purpose | Use Case |
|--------|---------|----------|
| `testing_compare_diff` | Direct file comparison | Deterministic output |
| `testing_compare_sorted_diff` | Sorted line comparison | Non-deterministic ordering |
| `testing_stat_output_diff` | Statistical output validation | SST statistics with tolerances |
| `testing_compare_filtered_diff` | Filtered comparison | Ignore specific output patterns |

### Skip Condition Management

Tests implement comprehensive skip conditions to handle platform dependencies:

- **Dependency Checks**: External libraries (PIN, DRAMSim, GOBLIN_HMCSIM)
- **Compiler Availability**: Cross-compilation toolchains (musl-gcc)
- **Build Configuration**: Nightly vs. regular test execution
- **Platform Constraints**: MPI rank/thread limitations

**Sources:** [src/sst/elements/vanadis/tests/testsuite_default_vanadis.py:266-285](), [src/sst/elements/memHierarchy/tests/testsuite_default_memHierarchy_memHA.py:30-134](), [src/sst/elements/prospero/tests/testsuite_default_prospero.py:28-71]()

### Test Data Management

Components requiring external test data implement automated download and setup:

- **Trace File Management**: Prospero downloads and extracts memory trace files
- **Binary Compilation**: Vanadis and RDMA NIC compile test programs during setup
- **Symlink Management**: Efficient test file organization through symbolic links

**Sources:** [src/sst/elements/prospero/tests/testsuite_default_prospero.py:254-270](), [src/sst/elements/vanadis/tests/testsuite_default_vanadis.py:289-302](), [src/sst/elements/rdmaNic/tests/testsuite_default_rdmaNic.py:217-242]()

---

# Page: CPU Simulation Elements

# CPU Simulation Elements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sst/elements/ariel/ariel_shmem.h](src/sst/elements/ariel/ariel_shmem.h)
- [src/sst/elements/ariel/arielcore.cc](src/sst/elements/ariel/arielcore.cc)
- [src/sst/elements/ariel/arielcore.h](src/sst/elements/ariel/arielcore.h)
- [src/sst/elements/ariel/arielcpu.cc](src/sst/elements/ariel/arielcpu.cc)
- [src/sst/elements/ariel/arielcpu.h](src/sst/elements/ariel/arielcpu.h)
- [src/sst/elements/ariel/arielevent.h](src/sst/elements/ariel/arielevent.h)
- [src/sst/elements/ariel/arielfenceev.h](src/sst/elements/ariel/arielfenceev.h)
- [src/sst/elements/ariel/arielflushev.h](src/sst/elements/ariel/arielflushev.h)
- [src/sst/elements/ariel/arielfrontend.h](src/sst/elements/ariel/arielfrontend.h)
- [src/sst/elements/ariel/frontend/pin3/fesimple.cc](src/sst/elements/ariel/frontend/pin3/fesimple.cc)
- [src/sst/elements/ariel/frontend/pin3/pin3frontend.cc](src/sst/elements/ariel/frontend/pin3/pin3frontend.cc)
- [src/sst/elements/ariel/frontend/pin3/pin3frontend.h](src/sst/elements/ariel/frontend/pin3/pin3frontend.h)
- [src/sst/elements/ariel/frontend/simple/fesimple.cc](src/sst/elements/ariel/frontend/simple/fesimple.cc)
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



This page provides an overview of the CPU simulation components within SST-Elements, focusing on the processor models that simulate instruction execution, pipeline stages, and CPU microarchitecture. The SST-Elements repository includes two primary CPU simulation elements: Vanadis and Ariel, each with different approaches to processor simulation.

## Purpose and Scope

This document covers:
- The Vanadis detailed CPU simulator with RISC-V and MIPS support
- The Ariel PIN-based CPU tracing frontend
- Core architectural components and execution models
- How these CPU models interact with memory hierarchy elements

For information about memory hierarchy components that connect to these CPU models, see [Memory Hierarchy Elements](#3).

## CPU Simulation Elements Overview

```mermaid
graph TB
    subgraph "SST CPU Simulation Elements"
        subgraph "Vanadis CPU"
            VANADIS["VanadisComponent<br/>Detailed CPU Simulator"]
            DECODER["VanadisDecoder<br/>ISA Decoders"]
            PIPELINE["Pipeline Stages<br/>Fetch/Decode/Issue/Execute/Retire"]
            ROB["Reorder Buffer<br/>Out-of-Order Execution"]
            LSQ["Load-Store Queue<br/>Memory Access"]
            FUNC_UNITS["Functional Units<br/>Integer/FP/Branch"]
        end

        subgraph "Ariel CPU"
            ARIEL["ArielCPU<br/>PIN-based Tracing"]
            FRONTEND["ArielFrontend<br/>PIN/PEBIL Interface"]
            TUNNEL["ArielTunnel<br/>Shared Memory Communication"]
            CORE["ArielCore<br/>Event Processing"]
        end

        subgraph "ISA Support"
            RISCV["RISC-V64 Decoder<br/>RV64GC Support"]
            MIPS["MIPS Decoder<br/>MIPS64 Support"]
        end

        subgraph "Memory Interface"
            STDMEM["StandardMem Interface<br/>Cache/Memory Connection"]
        end
    end

    %% Connections
    VANADIS --> DECODER
    DECODER --> RISCV
    DECODER --> MIPS
    VANADIS --> PIPELINE
    PIPELINE --> ROB
    PIPELINE --> LSQ
    PIPELINE --> FUNC_UNITS
    
    ARIEL --> FRONTEND
    FRONTEND --> TUNNEL
    ARIEL --> CORE
    
    LSQ --> STDMEM
    CORE --> STDMEM
```

Sources: [src/sst/elements/vanadis/vanadis.h:100-112](). [src/sst/elements/ariel/arielcpu.h:40-44](). [src/sst/elements/vanadis/decoder/vriscv64decoder.h:44-52](). [src/sst/elements/vanadis/decoder/vmipsdecoder.h:171-177]().

## Vanadis CPU Simulator

Vanadis is a detailed CPU simulator that models the microarchitecture of a processor, including pipeline stages, register files, and functional units. It supports both RISC-V64 and MIPS instruction set architectures.

### Architecture and Components

```mermaid
graph TB
    subgraph "Vanadis CPU Architecture"
        VCPU["VanadisComponent<br/>Core Controller"]
        
        subgraph "Pipeline Stages"
            FETCH["Fetch Stage"]
            DECODE["Decode Stage"]
            ISSUE["Issue Stage"]
            EXECUTE["Execute Stage"]
            RETIRE["Retire Stage"]
        end
        
        subgraph "Hardware Resources"
            REG_FILE["Register Files<br/>Integer/FP"]
            ROB["Reorder Buffer<br/>Out-of-Order Execution"]
            FU_INT["Integer Units<br/>ALU/DIV"]
            FU_FP["FP Units<br/>ADD/MUL/DIV"]
            FU_BR["Branch Units"]
            LSQ["Load-Store Queue"]
        end
        
        subgraph "Memory Interface"
            ICACHE["Instruction Cache Interface"]
            DCACHE["Data Cache Interface"]
        end
        
        subgraph "OS Interface"
            OS_LINK["OS Link<br/>System Calls"]
        end
    end
    
    %% Connections
    VCPU --> FETCH
    FETCH --> DECODE
    DECODE --> ISSUE
    ISSUE --> EXECUTE
    EXECUTE --> RETIRE
    
    FETCH --> ICACHE
    EXECUTE --> FU_INT
    EXECUTE --> FU_FP
    EXECUTE --> FU_BR
    EXECUTE --> LSQ
    LSQ --> DCACHE
    
    ISSUE --> REG_FILE
    ISSUE --> ROB
    RETIRE --> ROB
    
    VCPU --> OS_LINK
```

Sources: [src/sst/elements/vanadis/vanadis.cc:33-398](). [src/sst/elements/vanadis/vanadis.h:104-186]().

### Key Features

1. **Out-of-Order Execution**: Implements a reorder buffer (ROB) to support out-of-order execution with in-order retirement.
2. **Multiple ISA Support**: Includes decoders for both RISC-V64 and MIPS instruction sets.
3. **Configurable Pipeline**: Allows configuration of fetch, decode, issue, and retire widths.
4. **Hardware Multi-threading**: Supports multiple hardware threads per core.
5. **Functional Units**: Configurable number and latency of integer, floating-point, and branch units.

### Configuration Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `hardware_threads` | Number of hardware threads per core | 1 |
| `physical_integer_registers` | Number of physical integer registers per thread | 128 |
| `physical_fp_registers` | Number of physical floating-point registers per thread | 128 |
| `reorder_slots` | Number of slots in the reorder buffer | 64 |
| `issues_per_cycle` | Maximum instructions issued per cycle | 2 |
| `retires_per_cycle` | Maximum instructions retired per cycle | 2 |
| `decodes_per_cycle` | Maximum instructions decoded per cycle | 2 |
| `integer_arith_units` | Number of integer arithmetic units | 2 |
| `integer_arith_cycles` | Cycles per integer arithmetic operation | 2 |
| `fp_arith_units` | Number of floating-point arithmetic units | 2 |
| `fp_arith_cycles` | Cycles per floating-point arithmetic operation | 8 |

Sources: [src/sst/elements/vanadis/vanadis.h:115-155](). [src/sst/elements/vanadis/vanadis.cc:286-342]().

### Instruction Pipeline

The Vanadis CPU implements a classic five-stage pipeline with support for out-of-order execution:

1. **Fetch**: Retrieves instructions from the instruction cache
2. **Decode**: Decodes instructions into micro-operations
3. **Issue**: Allocates physical registers and schedules instructions for execution
4. **Execute**: Performs the actual computation in functional units
5. **Retire**: Commits results and updates architectural state

```mermaid
sequenceDiagram
    participant Fetch
    participant Decode
    participant Issue
    participant Execute
    participant Retire
    
    Note over Fetch: Fetch instructions from I-cache
    Fetch->>Decode: Instruction bytes
    Note over Decode: Decode into micro-ops
    Decode->>Issue: Micro-operations
    Note over Issue: Register renaming<br/>Resource allocation
    Issue->>Execute: Ready instructions
    Note over Execute: ALU/FPU/Branch/Memory operations
    Execute->>Retire: Completed instructions
    Note over Retire: In-order retirement<br/>Architectural state update
```

Sources: [src/sst/elements/vanadis/vanadis.cc:490-793](). [src/sst/elements/vanadis/vanadis.h:196-217]().

### ISA Decoders

Vanadis supports multiple instruction set architectures through specialized decoder components:

#### RISC-V64 Decoder

The RISC-V64 decoder supports the RV64GC instruction set, including:
- Integer operations (RV64I)
- Multiplication and division (RV64M)
- Atomic operations (RV64A)
- Floating-point operations (RV64F, RV64D)
- Compressed instructions (RV64C)

```
VanadisRISCV64Decoder
├── Instruction decoding
├── Register mapping (35 int, 32 fp registers)
├── Floating-point mode: FP64
└── System call handling
```

Sources: [src/sst/elements/vanadis/decoder/vriscv64decoder.h:44-300](). [src/sst/elements/vanadis/decoder/vriscv64decoder.h:309-1000]().

#### MIPS Decoder

The MIPS decoder supports the MIPS64 instruction set, including:
- Integer operations
- Floating-point operations
- Branch and jump instructions
- Memory access instructions

```
VanadisMIPSDecoder
├── Instruction decoding
├── Register mapping (34 int, 34 fp registers)
├── Floating-point mode: FP32
└── System call handling
```

Sources: [src/sst/elements/vanadis/decoder/vmipsdecoder.h:171-297](). [src/sst/elements/vanadis/decoder/vmipsdecoder.h:433-1000]().

### Load-Store Queue

The Load-Store Queue (LSQ) manages memory operations, ensuring proper ordering and handling memory dependencies:

```mermaid
graph TB
    subgraph "Load-Store Queue"
        LSQ["VanadisLoadStoreQueue"]
        BASIC_LSQ["VanadisBasicLoadStoreQueue"]
        
        subgraph "Memory Operations"
            LOAD_ENTRY["Load Entries"]
            STORE_ENTRY["Store Entries"]
            FENCE_ENTRY["Fence Entries"]
        end
        
        subgraph "Memory Interface"
            MEM_IF["StandardMem Interface"]
        end
    end
    
    LSQ --> BASIC_LSQ
    BASIC_LSQ --> LOAD_ENTRY
    BASIC_LSQ --> STORE_ENTRY
    BASIC_LSQ --> FENCE_ENTRY
    BASIC_LSQ --> MEM_IF
```

Sources: [src/sst/elements/vanadis/lsq/vlsq.h:39-45](). [src/sst/elements/vanadis/lsq/vbasiclsq.h:38-73]().

## Ariel CPU Simulator

Ariel is a PIN-based CPU simulator that uses dynamic binary instrumentation to trace application execution and feed it into SST. It provides a lighter-weight alternative to detailed microarchitectural simulation.

### Architecture and Components

```mermaid
graph TB
    subgraph "Ariel CPU Architecture"
        ACPU["ArielCPU<br/>Main Component"]
        
        subgraph "Frontend"
            PIN["PIN Tool<br/>Binary Instrumentation"]
            TUNNEL["ArielTunnel<br/>Shared Memory"]
        end
        
        subgraph "Cores"
            CORE1["ArielCore 0"]
            CORE2["ArielCore 1"]
            COREN["ArielCore N"]
        end
        
        subgraph "Memory Management"
            MEMMGR["ArielMemoryManager"]
            MALLOC["Malloc Interception"]
        end
        
        subgraph "Memory Interface"
            CACHE_LINKS["StandardMem Interface"]
        end
    end
    
    %% Connections
    ACPU --> PIN
    PIN --> TUNNEL
    TUNNEL --> CORE1
    TUNNEL --> CORE2
    TUNNEL --> COREN
    
    ACPU --> MEMMGR
    MEMMGR --> MALLOC
    
    CORE1 --> CACHE_LINKS
    CORE2 --> CACHE_LINKS
    COREN --> CACHE_LINKS
```

Sources: [src/sst/elements/ariel/arielcpu.h:40-44](). [src/sst/elements/ariel/arielcpu.cc:31-100]().

### Key Features

1. **Dynamic Binary Instrumentation**: Uses PIN to instrument applications at runtime.
2. **Lightweight Simulation**: Focuses on memory access patterns rather than detailed pipeline simulation.
3. **Multi-core Support**: Simulates multiple cores with configurable parameters.
4. **Memory Allocation Tracking**: Intercepts and tracks memory allocations.
5. **Flexible Frontend**: Supports different instrumentation tools (PIN, PEBIL).

### Configuration Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `corecount` | Number of CPU cores to emulate | 1 |
| `maxissuepercycle` | Maximum requests per cycle, per core | 1 |
| `maxcorequeue` | Maximum queue depth per core | 64 |
| `maxtranscore` | Maximum pending transactions | 16 |
| `pipetimeout` | Read timeout between Ariel and traced application | 10 |
| `cachelinesize` | Line size of the attached caching structure | 64 |
| `arieltool` | Path to the Ariel PIN-tool shared library | "" |
| `executable` | Executable to trace | "" |

Sources: [src/sst/elements/ariel/arielcpu.h:46-63](). [src/sst/elements/ariel/arielcpu.cc:136-139]().

### Execution Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant PIN as "PIN Tool"
    participant Tunnel as "ArielTunnel"
    participant Core as "ArielCore"
    participant Cache as "Memory Hierarchy"
    
    App->>PIN: Execute instruction
    PIN->>Tunnel: Instrument memory access
    Tunnel->>Core: Send memory event
    Core->>Core: Process event
    Core->>Cache: Issue memory request
    Cache-->>Core: Memory response
    Core->>Core: Update statistics
```

Sources: [src/sst/elements/ariel/arielcore.cc:132-200](). [src/sst/elements/ariel/frontend/pin3/fesimple.cc:1-100]().

### ArielCore

Each ArielCore represents a single CPU core in the simulation:

```
ArielCore
├── Event processing
│   ├── Read events
│   ├── Write events
│   ├── Allocate events
│   └── Free events
├── Memory interface
│   ├── StandardMem requests
│   └── Response handling
└── Statistics tracking
```

Sources: [src/sst/elements/ariel/arielcore.h:68-133](). [src/sst/elements/ariel/arielcore.cc:28-111]().

### PIN Frontend

The PIN frontend uses dynamic binary instrumentation to trace application execution:

```
PIN Frontend
├── Instruction instrumentation
├── Memory access tracking
├── Function call tracing
└── Shared memory communication
```

Sources: [src/sst/elements/ariel/frontend/pin3/pin3frontend.cc:1-100](). [src/sst/elements/ariel/frontend/pin3/fesimple.cc:60-100]().

## Comparison of CPU Models

| Feature | Vanadis | Ariel |
|---------|---------|-------|
| **Simulation Approach** | Detailed microarchitectural | Trace-based |
| **ISA Support** | RISC-V64, MIPS | x86 (via PIN) |
| **Pipeline Modeling** | Explicit 5-stage pipeline | Implicit |
| **Out-of-Order Execution** | Yes | No |
| **Register Renaming** | Yes | No |
| **Functional Units** | Configurable | N/A |
| **Memory Access** | Load-Store Queue | Direct requests |
| **Simulation Speed** | Slower, more detailed | Faster, less detailed |
| **Use Case** | Microarchitecture research | Memory system research |

Sources: [src/sst/elements/vanadis/vanadis.h:104-186](). [src/sst/elements/ariel/arielcpu.h:40-63]().

## Integration with Memory Hierarchy

Both CPU models connect to the memory hierarchy using the StandardMem interface:

```mermaid
graph TB
    subgraph "CPU Models"
        VANADIS["Vanadis CPU"]
        ARIEL["Ariel CPU"]
    end
    
    subgraph "Memory Interface"
        STDMEM["StandardMem Interface"]
    end
    
    subgraph "Memory Hierarchy"
        L1I["L1 Instruction Cache"]
        L1D["L1 Data Cache"]
        L2["L2 Cache"]
        MM["Memory Controller"]
    end
    
    VANADIS -- "Instruction Fetch" --> STDMEM
    VANADIS -- "Load/Store" --> STDMEM
    ARIEL -- "Memory Access" --> STDMEM
    
    STDMEM --> L1I
    STDMEM --> L1D
    L1I --> L2
    L1D --> L2
    L2 --> MM
```

Sources: [src/sst/elements/vanadis/vanadis.cc:248-264](). [src/sst/elements/ariel/arielcpu.cc:191-204]().

## Example Configuration

The following is a simplified example of configuring a Vanadis CPU in an SST Python input file:

```python
# Create a Vanadis CPU core
cpu = sst.Component("cpu0", "vanadis.VanadisCPU")
cpu.addParams({
    "clock": "2.0GHz",
    "verbose": 0,
    "hardware_threads": 1,
    "physical_fp_registers": 168,
    "physical_integer_registers": 180,
    "integer_arith_cycles": 2,
    "integer_arith_units": 2,
    "fp_arith_cycles": 8,
    "fp_arith_units": 2,
    "reorder_slots": 64,
    "decodes_per_cycle": 2,
    "issues_per_cycle": 2,
    "retires_per_cycle": 2
})

# Configure the RISC-V decoder
decoder = cpu.setSubComponent("decoder", "vanadis.VanadisRISCV64Decoder", 0)
decoder.addParams({
    "decode_max_ins_per_cycle": 2,
    "uop_cache_entries": 1536,
    "predecode_cache_entries": 4
})

# Configure the load-store queue
lsq = cpu.setSubComponent("lsq", "vanadis.VanadisBasicLoadStoreQueue")
lsq.addParams({
    "verbose": 0,
    "address_mask": 0xFFFFFFFF,
    "max_stores": 8,
    "max_loads": 16
})
```

Sources: [src/sst/elements/vanadis/tests/basic_vanadis.py:340-365]().

## Summary

SST-Elements provides two complementary CPU simulation approaches:

1. **Vanadis**: A detailed microarchitectural simulator with RISC-V and MIPS support, featuring out-of-order execution, register renaming, and configurable functional units. Ideal for CPU architecture research.

2. **Ariel**: A lightweight, PIN-based tracing simulator that focuses on memory access patterns rather than detailed pipeline simulation. Better suited for memory system research where detailed CPU modeling is not required.

Both models integrate with the SST memory hierarchy through the StandardMem interface, allowing them to be used with various cache and memory components.

---

# Page: Vanadis CPU Simulator

# Vanadis CPU Simulator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sst/elements/vanadis/Makefile.am](src/sst/elements/vanadis/Makefile.am)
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
- [src/sst/elements/vanadis/os/callev/voscallall.h](src/sst/elements/vanadis/os/callev/voscallall.h)
- [src/sst/elements/vanadis/os/callev/voscallwritev.h](src/sst/elements/vanadis/os/callev/voscallwritev.h)
- [src/sst/elements/vanadis/os/include/futex.h](src/sst/elements/vanadis/os/include/futex.h)
- [src/sst/elements/vanadis/os/include/process.h](src/sst/elements/vanadis/os/include/process.h)
- [src/sst/elements/vanadis/os/syscall/getaffinity.h](src/sst/elements/vanadis/os/syscall/getaffinity.h)
- [src/sst/elements/vanadis/os/syscall/getcpu.h](src/sst/elements/vanadis/os/syscall/getcpu.h)
- [src/sst/elements/vanadis/os/syscall/mmap.h](src/sst/elements/vanadis/os/syscall/mmap.h)
- [src/sst/elements/vanadis/os/syscall/setaffinity.h](src/sst/elements/vanadis/os/syscall/setaffinity.h)
- [src/sst/elements/vanadis/os/vappruntimememory.h](src/sst/elements/vanadis/os/vappruntimememory.h)
- [src/sst/elements/vanadis/os/vcpuos.h](src/sst/elements/vanadis/os/vcpuos.h)
- [src/sst/elements/vanadis/os/vcpuos2.h](src/sst/elements/vanadis/os/vcpuos2.h)
- [src/sst/elements/vanadis/os/vmipscpuos.h](src/sst/elements/vanadis/os/vmipscpuos.h)
- [src/sst/elements/vanadis/os/vnodeos.cc](src/sst/elements/vanadis/os/vnodeos.cc)
- [src/sst/elements/vanadis/os/vnodeos.h](src/sst/elements/vanadis/os/vnodeos.h)
- [src/sst/elements/vanadis/os/vnodeoshandler.cc](src/sst/elements/vanadis/os/vnodeoshandler.cc)
- [src/sst/elements/vanadis/os/voscallfunc.h](src/sst/elements/vanadis/os/voscallfunc.h)
- [src/sst/elements/vanadis/os/vriscvcpuos.h](src/sst/elements/vanadis/os/vriscvcpuos.h)
- [src/sst/elements/vanadis/tests/basic_vanadis.py](src/sst/elements/vanadis/tests/basic_vanadis.py)
- [src/sst/elements/vanadis/tests/boom_vanadis-kingsley.py](src/sst/elements/vanadis/tests/boom_vanadis-kingsley.py)
- [src/sst/elements/vanadis/tests/no_rtr_vanadis.py](src/sst/elements/vanadis/tests/no_rtr_vanadis.py)
- [src/sst/elements/vanadis/tests/small/misc/openmp/mipsel/2core-2thread/vanadis.stdout.gold](src/sst/elements/vanadis/tests/small/misc/openmp/mipsel/2core-2thread/vanadis.stdout.gold)
- [src/sst/elements/vanadis/vanadis.cc](src/sst/elements/vanadis/vanadis.cc)
- [src/sst/elements/vanadis/vanadis.h](src/sst/elements/vanadis/vanadis.h)

</details>



The Vanadis CPU Simulator is a detailed processor simulation component within the SST (Structural Simulation Toolkit) Elements framework. It provides cycle-accurate simulation of RISC-V64 and MIPS instruction set architectures with a focus on detailed pipeline modeling, memory hierarchy integration, and operating system interaction.

This document covers the architecture, components, and operation of the Vanadis CPU simulator. For information about memory hierarchy components that connect to Vanadis, see [Memory Hierarchy Elements](#3).

## 1. Overview

Vanadis implements an out-of-order superscalar processor model with a detailed pipeline, register renaming, and speculative execution. It supports multi-core configurations with hardware multi-threading and integrates with SST's memory hierarchy components to model complete systems.

```mermaid
graph TD
    subgraph "Vanadis CPU Architecture"
        CPU["Vanadis CPU Component"]
        DECODER["ISA Decoder<br/>(MIPS/RISC-V64)"]
        PIPELINE["Pipeline Stages<br/>(Fetch, Decode, Issue, Execute, Retire)"]
        ROB["Reorder Buffer"]
        REGFILE["Register Files<br/>(Integer/FP)"]
        LSQ["Load/Store Queue"]
        FU["Functional Units<br/>(Int/FP/Branch)"]
        BRANCH["Branch Predictor"]
        OS["OS Handler"]
    end

    CPU --> DECODER
    CPU --> PIPELINE
    CPU --> ROB
    CPU --> REGFILE
    CPU --> LSQ
    
    DECODER --> OS
    DECODER --> BRANCH
    
    PIPELINE --> FU
    
    subgraph "Memory System"
        ICACHE["Instruction Cache"]
        DCACHE["Data Cache"]
        MEM_HIER["Memory Hierarchy"]
    end
    
    LSQ --> DCACHE
    DECODER --> ICACHE
    DCACHE --> MEM_HIER
    ICACHE --> MEM_HIER
    
    subgraph "System Integration"
        NODE_OS["Node OS Component"]
        MMU["MMU Component"]
    end
    
    OS --> NODE_OS
    NODE_OS --> MMU
```

Sources: [src/sst/elements/vanadis/vanadis.h:95-102](), [src/sst/elements/vanadis/vanadis.cc:33-398]()

## 2. Key Components

### 2.1 CPU Component

The `VanadisComponent` (or `VanadisDebugComponent` in debug builds) is the main component class that orchestrates the simulation. It manages the pipeline stages, hardware threads, and interfaces with memory and OS components.

Key parameters include:
- Hardware thread count
- Physical register counts (integer and floating point)
- Functional unit configuration (arithmetic, division, branch units)
- Pipeline width parameters (fetches, decodes, issues, retires per cycle)
- ROB (reorder buffer) size

```mermaid
classDiagram
    class VanadisComponent {
        -VanadisDecoder[] thread_decoders
        -VanadisRegisterFile[] register_files
        -VanadisCircularQueue~VanadisInstruction*~[] rob
        -VanadisISATable[] issue_isa_tables
        -VanadisISATable[] retire_isa_tables
        -VanadisLoadStoreQueue* lsq
        -VanadisFunctionalUnit[] fu_int_arith
        -VanadisFunctionalUnit[] fu_int_div
        -VanadisFunctionalUnit[] fu_fp_arith
        -VanadisFunctionalUnit[] fu_fp_div
        -VanadisFunctionalUnit[] fu_branch
        +tick() bool
        +performFetch() int
        +performDecode() int
        +performIssue() int
        +performExecute() int
        +performRetire() int
    }
```

Sources: [src/sst/elements/vanadis/vanadis.h:95-102](), [src/sst/elements/vanadis/vanadis.cc:33-398]()

### 2.2 ISA Decoders

Vanadis supports two instruction set architectures through dedicated decoder implementations:

1. **RISC-V64 Decoder** (`VanadisRISCV64Decoder`): Implements the RISC-V 64-bit instruction set
2. **MIPS Decoder** (`VanadisMIPSDecoder`): Implements the MIPS instruction set

The decoders translate machine instructions into micro-operations that flow through the pipeline. They handle instruction fetching, decoding, and branch prediction.

```mermaid
graph TD
    subgraph "Decoder Architecture"
        DECODER["VanadisDecoder<br/>(Abstract Base)"]
        RISCV["VanadisRISCV64Decoder"]
        MIPS["VanadisMIPSDecoder"]
        
        FETCH["Instruction Fetch"]
        PREDECODE["Predecode Cache"]
        UOP_CACHE["Micro-op Cache"]
        BRANCH["Branch Predictor"]
        
        OS_HANDLER["OS Handler<br/>(System Calls)"]
    end
    
    DECODER --> RISCV
    DECODER --> MIPS
    
    RISCV --> FETCH
    MIPS --> FETCH
    
    FETCH --> PREDECODE
    PREDECODE --> UOP_CACHE
    
    RISCV --> OS_HANDLER
    MIPS --> OS_HANDLER
    
    RISCV --> BRANCH
    MIPS --> BRANCH
```

Sources: [src/sst/elements/vanadis/decoder/vriscv64decoder.h:44-300](), [src/sst/elements/vanadis/decoder/vmipsdecoder.h:171-430]()

### 2.3 Pipeline Implementation

Vanadis implements a 5-stage pipeline with out-of-order execution:

1. **Fetch**: Retrieves instructions from the instruction cache
2. **Decode**: Decodes instructions into micro-operations
3. **Issue**: Allocates resources and issues instructions to functional units
4. **Execute**: Executes instructions in functional units
5. **Retire**: Commits results in program order

The pipeline is implemented through methods in the `VanadisComponent` class:
- `performFetch()`
- `performDecode()`
- `performIssue()`
- `performExecute()`
- `performRetire()`

These methods are called during each cycle of simulation by the `tick()` method.

Sources: [src/sst/elements/vanadis/vanadis.cc:491-822]()

### 2.4 Register Management

Vanadis implements register renaming to enable out-of-order execution while maintaining precise exceptions. It maintains:

1. **Physical Register Files**: Actual storage for register values
2. **ISA Tables**: Map architectural registers to physical registers
   - Issue tables: Track register mappings at issue time
   - Retire tables: Track register mappings at retirement time

```mermaid
graph TD
    subgraph "Register Management"
        ISA_REG["Architectural Registers<br/>(ISA-defined)"]
        ISSUE_TABLE["Issue ISA Table<br/>(Register Mapping)"]
        RETIRE_TABLE["Retire ISA Table<br/>(Register Mapping)"]
        PHYS_REG["Physical Register File<br/>(Actual Storage)"]
        REG_STACK["Register Free List<br/>(Available Registers)"]
    end
    
    ISA_REG --> ISSUE_TABLE
    ISSUE_TABLE --> PHYS_REG
    RETIRE_TABLE --> PHYS_REG
    REG_STACK --> ISSUE_TABLE
    ISSUE_TABLE --> RETIRE_TABLE
```

Sources: [src/sst/elements/vanadis/inst/regfile.h:30-67](), [src/sst/elements/vanadis/vanadis.cc:186-218]()

### 2.5 Load-Store Queue

The `VanadisBasicLoadStoreQueue` manages memory operations, ensuring proper ordering and handling memory dependencies. It interfaces with the memory hierarchy through SST's StandardMem interface.

Key features:
- Tracks pending loads and stores
- Handles memory ordering constraints
- Manages store buffer
- Splits memory operations that cross cache lines

Sources: [src/sst/elements/vanadis/lsq/vbasiclsq.h:38-133]()

### 2.6 OS Integration

Vanadis includes OS simulation through:

1. **OS Handlers**: Per-ISA handlers for system calls (`VanadisMIPSOSHandler2`, `VanadisRISCV64OSHandler2`)
2. **Node OS Component**: System-wide OS simulation (`VanadisNodeOSComponent`)

The OS handlers translate system calls from the simulated application to the Node OS component, which implements the actual system call functionality.

```mermaid
graph TD
    subgraph "OS Integration"
        CPU["Vanadis CPU"]
        DECODER["ISA Decoder"]
        OS_HANDLER["OS Handler<br/>(ISA-specific)"]
        NODE_OS["VanadisNodeOS<br/>(System-wide OS)"]
        
        SYSCALL["System Call<br/>Implementation"]
        PROCESS["Process Management"]
        MEMORY["Memory Management"]
        FILE["File System"]
    end
    
    CPU --> DECODER
    DECODER --> OS_HANDLER
    OS_HANDLER --> NODE_OS
    
    NODE_OS --> SYSCALL
    NODE_OS --> PROCESS
    NODE_OS --> MEMORY
    NODE_OS --> FILE
```

Sources: [src/sst/elements/vanadis/os/vriscvcpuos.h:122-146](), [src/sst/elements/vanadis/os/vmipscpuos.h:124-146](), [src/sst/elements/vanadis/os/vnodeos.h:43-65]()

## 3. Instruction Execution Flow

The following diagram illustrates how an instruction flows through the Vanadis CPU pipeline:

```mermaid
sequenceDiagram
    participant IC as Instruction Cache
    participant DEC as Decoder
    participant ROB as Reorder Buffer
    participant ISS as Issue Logic
    participant FU as Functional Units
    participant LSQ as Load/Store Queue
    participant RF as Register File
    participant DC as Data Cache
    
    IC->>DEC: Fetch instruction
    DEC->>ROB: Decode to micro-ops
    ROB->>ISS: Check resources
    ISS->>FU: Issue to functional unit
    
    alt Memory Operation
        ISS->>LSQ: Issue load/store
        LSQ->>DC: Execute memory op
        DC-->>LSQ: Return data (load)
        LSQ-->>RF: Write result (load)
    else ALU Operation
        FU->>RF: Execute and write result
    end
    
    RF->>ROB: Mark instruction complete
    ROB->>ROB: Retire in-order
```

Sources: [src/sst/elements/vanadis/vanadis.cc:491-822]()

### 3.1 Instruction Decoding

The decoding process converts machine instructions into micro-operations:

1. Check if instruction is in micro-op cache
2. If not, check if instruction bytes are in predecode cache
3. If not, request instruction bytes from memory
4. Decode instruction into micro-operations
5. Cache decoded micro-operations for future use

For RISC-V64, the decoder handles various instruction formats (R-type, I-type, S-type, etc.) and translates them into Vanadis micro-operations.

Sources: [src/sst/elements/vanadis/decoder/vriscv64decoder.h:131-300](), [src/sst/elements/vanadis/decoder/vmipsdecoder.h:433-450]()

### 3.2 Register Renaming and Issue

During instruction issue:

1. Check if source registers are available
2. Allocate physical registers for destination registers
3. Update register mapping tables
4. Issue instruction to appropriate functional unit

This process enables out-of-order execution while maintaining program correctness.

Sources: [src/sst/elements/vanadis/vanadis.cc:526-720]()

### 3.3 Execution and Retirement

Execution occurs in functional units:
- Integer arithmetic units
- Floating-point units
- Branch units
- Load/store queue

Retirement happens in program order:
1. Check if instruction at head of ROB is complete
2. Update architectural state (retire register mappings)
3. Handle exceptions and mispredictions
4. Remove instruction from ROB

Sources: [src/sst/elements/vanadis/vanadis.cc:723-793](), [src/sst/elements/vanadis/vanadis.cc:822-1000]()

## 4. Memory System Integration

Vanadis integrates with SST's memory hierarchy components through the StandardMem interface:

```mermaid
graph TD
    subgraph "Vanadis CPU"
        CPU["CPU Core"]
        ICACHE_IF["Instruction Cache Interface"]
        DCACHE_IF["Data Cache Interface"]
        LSQ["Load/Store Queue"]
    end
    
    subgraph "Memory Hierarchy"
        ICACHE["L1 Instruction Cache"]
        DCACHE["L1 Data Cache"]
        L2["L2 Cache"]
        MEM_CTRL["Memory Controller"]
        MEM["Main Memory"]
    end
    
    CPU --> ICACHE_IF
    CPU --> LSQ
    LSQ --> DCACHE_IF
    
    ICACHE_IF --> ICACHE
    DCACHE_IF --> DCACHE
    
    ICACHE --> L2
    DCACHE --> L2
    L2 --> MEM_CTRL
    MEM_CTRL --> MEM
```

The CPU component has two memory interfaces:
1. Instruction memory interface: Used by the decoder to fetch instructions
2. Data memory interface: Used by the load/store queue for data operations

Sources: [src/sst/elements/vanadis/vanadis.cc:244-269](), [src/sst/elements/vanadis/lsq/vbasiclsq.h:75-89]()

## 5. Configuration and Usage

Vanadis is configured through SST's Python configuration system. A typical configuration includes:

1. CPU parameters (cores, threads, pipeline width, etc.)
2. Memory hierarchy components
3. OS component
4. Application to run

Example parameters for the Vanadis CPU component:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `hardware_threads` | Number of hardware threads per core | 1 |
| `physical_integer_registers` | Number of physical integer registers | 128 |
| `physical_fp_registers` | Number of physical floating point registers | 128 |
| `reorder_slots` | Size of reorder buffer | 64 |
| `issues_per_cycle` | Maximum instructions issued per cycle | 2 |
| `retires_per_cycle` | Maximum instructions retired per cycle | 2 |
| `decodes_per_cycle` | Maximum instructions decoded per cycle | 2 |
| `integer_arith_units` | Number of integer arithmetic units | 2 |
| `integer_arith_cycles` | Latency for integer operations | 2 |
| `fp_arith_units` | Number of floating point units | 2 |
| `fp_arith_cycles` | Latency for floating point operations | 8 |

Sources: [src/sst/elements/vanadis/vanadis.h:115-155](), [src/sst/elements/vanadis/tests/basic_vanadis.py:65-95]()

### 5.1 Python Configuration Example

The `basic_vanadis.py` script provides a template for configuring Vanadis simulations:

```python
# CPU configuration
cpuParams = {
    "clock": cpu_clock,
    "verbose": verbosity,
    "hardware_threads": numThreads,
    "physical_fp_registers": 168 * numThreads,
    "physical_integer_registers": 180 * numThreads,
    "reorder_slots": rob_slots,
    "decodes_per_cycle": decodes_per_cycle,
    "issues_per_cycle": issues_per_cycle,
    "retires_per_cycle": retires_per_cycle
}

# Decoder configuration
decoderParams = {
    "uop_cache_entries": 1536,
    "predecode_cache_entries": 4
}
```

Sources: [src/sst/elements/vanadis/tests/basic_vanadis.py:222-271]()

## 6. Supported ISAs

### 6.1 RISC-V64 Support

The RISC-V64 decoder (`VanadisRISCV64Decoder`) supports:
- Base integer instructions (RV64I)
- Multiplication and division (RV64M)
- Floating-point operations (RV64F, RV64D)
- Atomic operations
- System instructions

The decoder translates RISC-V instructions into Vanadis micro-operations that flow through the pipeline.

Sources: [src/sst/elements/vanadis/decoder/vriscv64decoder.h:44-300]()

### 6.2 MIPS Support

The MIPS decoder (`VanadisMIPSDecoder`) supports:
- MIPS32/MIPS64 instruction set
- Floating-point operations
- System calls
- Memory operations

Like the RISC-V decoder, it translates MIPS instructions into Vanadis micro-operations.

Sources: [src/sst/elements/vanadis/decoder/vmipsdecoder.h:171-430]()

## 7. OS Simulation

Vanadis includes a detailed OS simulation through the `VanadisNodeOSComponent`:

```mermaid
graph TD
    subgraph "OS Simulation"
        NODE_OS["VanadisNodeOSComponent"]
        PROCESS_MGR["Process Management"]
        THREAD_MGR["Thread Management"]
        MEM_MGR["Memory Management"]
        FILE_SYS["File System"]
        SYSCALL["System Call Handling"]
    end
    
    subgraph "Per-CPU OS Interface"
        RISCV_OS["VanadisRISCV64OSHandler"]
        MIPS_OS["VanadisMIPSOSHandler"]
    end
    
    CPU["Vanadis CPU"]
    MMU["MMU Component"]
    
    CPU --> RISCV_OS
    CPU --> MIPS_OS
    
    RISCV_OS --> NODE_OS
    MIPS_OS --> NODE_OS
    
    NODE_OS --> PROCESS_MGR
    NODE_OS --> THREAD_MGR
    NODE_OS --> MEM_MGR
    NODE_OS --> FILE_SYS
    NODE_OS --> SYSCALL
    
    NODE_OS --> MMU
```

The OS simulation supports:
- Process creation and management
- Thread creation and scheduling
- Memory management (virtual memory, page tables)
- File system operations
- System calls

Sources: [src/sst/elements/vanadis/os/vnodeos.h:43-65](), [src/sst/elements/vanadis/os/vnodeos.cc:37-119]()

### 7.1 System Call Handling

System calls follow this path:
1. Application executes a system call instruction
2. CPU decoder recognizes system call and routes to OS handler
3. OS handler creates appropriate system call event
4. Event is sent to Node OS component
5. Node OS processes system call and returns result
6. Result is written back to application registers

Supported system calls include:
- File operations (open, close, read, write)
- Process management (fork, clone, exit)
- Memory management (mmap, brk)
- Time-related calls (gettimeofday)
- Thread synchronization (futex)

Sources: [src/sst/elements/vanadis/os/vriscvcpuos.h:122-146](), [src/sst/elements/vanadis/os/vmipscpuos.h:124-146]()

## 8. Performance Statistics

Vanadis collects detailed performance statistics:

| Statistic | Description |
|-----------|-------------|
| `cycles` | Number of cycles executed |
| `instructions_retired` | Number of instructions completed |
| `instructions_decoded` | Number of instructions decoded |
| `instructions_issued` | Number of instructions issued |
| `loads_issued` | Number of load operations issued |
| `stores_issued` | Number of store operations issued |
| `branch_mispredicts` | Number of branch mispredictions |
| `rob_slots_in_use` | Average ROB occupancy |
| `phys_int_reg_in_use` | Integer register usage |
| `phys_fp_reg_in_use` | Floating point register usage |

These statistics can be used to analyze application performance and identify bottlenecks.

Sources: [src/sst/elements/vanadis/vanadis.h:157-194](), [src/sst/elements/vanadis/vanadis.cc:381-394]()

## 9. Conclusion

The Vanadis CPU Simulator provides a detailed, cycle-accurate model of RISC-V64 and MIPS processors. It implements a modern out-of-order pipeline with register renaming, speculative execution, and detailed memory system integration. The simulator can be used to evaluate application performance, explore microarchitectural design choices, and study system-level interactions between the CPU, memory hierarchy, and operating system.

---

# Page: Ariel Tracing CPU Simulator

# Ariel Tracing CPU Simulator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sst/elements/ariel/Makefile.am](src/sst/elements/ariel/Makefile.am)
- [src/sst/elements/ariel/api/Makefile.am](src/sst/elements/ariel/api/Makefile.am)
- [src/sst/elements/ariel/ariel_shmem.h](src/sst/elements/ariel/ariel_shmem.h)
- [src/sst/elements/ariel/arielcore.cc](src/sst/elements/ariel/arielcore.cc)
- [src/sst/elements/ariel/arielcore.h](src/sst/elements/ariel/arielcore.h)
- [src/sst/elements/ariel/arielcpu.cc](src/sst/elements/ariel/arielcpu.cc)
- [src/sst/elements/ariel/arielcpu.h](src/sst/elements/ariel/arielcpu.h)
- [src/sst/elements/ariel/arielevent.h](src/sst/elements/ariel/arielevent.h)
- [src/sst/elements/ariel/arielfenceev.h](src/sst/elements/ariel/arielfenceev.h)
- [src/sst/elements/ariel/arielflushev.h](src/sst/elements/ariel/arielflushev.h)
- [src/sst/elements/ariel/arielfrontend.h](src/sst/elements/ariel/arielfrontend.h)
- [src/sst/elements/ariel/configure.m4](src/sst/elements/ariel/configure.m4)
- [src/sst/elements/ariel/frontend/pin3/fesimple.cc](src/sst/elements/ariel/frontend/pin3/fesimple.cc)
- [src/sst/elements/ariel/frontend/pin3/pin3frontend.cc](src/sst/elements/ariel/frontend/pin3/pin3frontend.cc)
- [src/sst/elements/ariel/frontend/pin3/pin3frontend.h](src/sst/elements/ariel/frontend/pin3/pin3frontend.h)
- [src/sst/elements/ariel/frontend/simple/examples/stream/Makefile](src/sst/elements/ariel/frontend/simple/examples/stream/Makefile)
- [src/sst/elements/ariel/frontend/simple/fesimple.cc](src/sst/elements/ariel/frontend/simple/fesimple.cc)
- [src/sst/elements/ariel/mpi/Makefile.am](src/sst/elements/ariel/mpi/Makefile.am)
- [src/sst/elements/ariel/tests/testMPI/hello.cc](src/sst/elements/ariel/tests/testMPI/hello.cc)
- [src/sst/elements/ariel/tests/testMPI/reduce.cc](src/sst/elements/ariel/tests/testMPI/reduce.cc)
- [src/sst/elements/ariel/tests/testMPI/test-mpi.py](src/sst/elements/ariel/tests/testMPI/test-mpi.py)
- [src/sst/elements/ariel/tests/testsuite_default_Ariel.py](src/sst/elements/ariel/tests/testsuite_default_Ariel.py)
- [src/sst/elements/ariel/tests/testsuite_mpi_Ariel.py](src/sst/elements/ariel/tests/testsuite_mpi_Ariel.py)
- [src/sst/elements/ariel/tests/testsuite_testio_Ariel.py](src/sst/elements/ariel/tests/testsuite_testio_Ariel.py)
- [src/sst/elements/memHierarchy/tests/testsuite_default_memHierarchy_memHSieve.py](src/sst/elements/memHierarchy/tests/testsuite_default_memHierarchy_memHSieve.py)

</details>



## Overview

The Ariel Tracing CPU Simulator is a component within the SST (Structural Simulation Toolkit) Elements library that provides dynamic binary instrumentation capabilities for application tracing and simulation. Ariel enables detailed CPU simulation by intercepting memory operations from a running application and feeding them into the SST memory hierarchy simulation. This allows researchers and developers to analyze application behavior and performance without modifying the application source code.

Ariel primarily uses PIN (a dynamic binary instrumentation tool developed by Intel) as its default frontend, but also supports other instrumentation methods like PEBIL and EPAX through its EPA (External Process Attach) frontend.

For detailed information about the memory hierarchy components that Ariel connects to, see [Memory Hierarchy Elements](#3).

Sources: [src/sst/elements/ariel/arielcpu.h:40-143](), [src/sst/elements/ariel/arielcpu.cc:31-221]()

## Architecture

Ariel's architecture consists of several key components that work together to provide CPU simulation capabilities:

```mermaid
graph TB
    subgraph "Ariel CPU Component"
        ArielCPU["ArielCPU\nMain Component"]
        ArielCore["ArielCore\nCore Simulation"]
        ArielFrontend["ArielFrontend\nInstrumentation Interface"]
        ArielMemMgr["ArielMemoryManager\nAddress Translation"]
        ArielTunnel["ArielTunnel\nIPC Communication"]
    end
    
    subgraph "Instrumentation Tools"
        PIN3["PIN3 Frontend\nIntel PIN Tool"]
        EPA["EPA Frontend\nPEBIL/EPAX"]
    end
    
    subgraph "Memory Hierarchy"
        Cache["Cache\nL1/L2/L3"]
        MemCtrl["Memory Controller"]
    end
    
    ArielCPU --> ArielCore
    ArielCPU --> ArielFrontend
    ArielCPU --> ArielMemMgr
    
    ArielFrontend --> PIN3
    ArielFrontend --> EPA
    
    PIN3 --> ArielTunnel
    EPA --> ArielTunnel
    
    ArielTunnel --> ArielCore
    
    ArielCore --> Cache
    Cache --> MemCtrl
```

The Ariel CPU component creates one or more Ariel cores, which process memory events from the application being traced. The frontend (PIN or EPA) instruments the application and sends memory operations through a shared memory tunnel to the Ariel cores. The memory manager handles address translation between virtual and physical addresses.

Sources: [src/sst/elements/ariel/arielcpu.h:40-143](), [src/sst/elements/ariel/arielcpu.cc:31-221](), [src/sst/elements/ariel/arielcore.h:68-213]()

## Component Interaction Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Frontend as "Ariel Frontend (PIN/EPA)"
    participant Tunnel as "Ariel Tunnel"
    participant Core as "Ariel Core"
    participant MemHierarchy as "Memory Hierarchy"
    
    App->>Frontend: Execute memory operation
    Frontend->>Tunnel: Create ArielCommand
    Tunnel->>Core: Process ArielCommand
    Core->>MemHierarchy: Issue memory request
    MemHierarchy->>Core: Return memory response
    Core->>Tunnel: Update statistics
```

1. The application being traced executes memory operations (reads/writes)
2. The Ariel frontend (PIN or EPA) intercepts these operations
3. Memory operations are converted to ArielCommand objects and sent through the tunnel
4. Ariel cores process these commands and issue appropriate memory requests
5. The memory hierarchy processes the requests and returns responses
6. Statistics are collected and updated

Sources: [src/sst/elements/ariel/arielcore.cc:125-243](), [src/sst/elements/ariel/ariel_shmem.h:42-61](), [src/sst/elements/ariel/frontend/pin3/fesimple.cc:334-457]()

## Key Components

### ArielCPU

The main component that initializes and manages the simulation. It creates Ariel cores, connects to the memory hierarchy, and manages the frontend.

Key responsibilities:
- Initialize the simulation environment
- Create and manage Ariel cores
- Connect to the memory hierarchy
- Handle simulation lifecycle (init, setup, finish)

Sources: [src/sst/elements/ariel/arielcpu.h:40-143](), [src/sst/elements/ariel/arielcpu.cc:31-221]()

### ArielCore

Represents a CPU core in the simulation. Processes memory events from the application and issues memory requests to the memory hierarchy.

Key responsibilities:
- Process memory read/write events
- Handle memory allocation/deallocation
- Issue memory requests to the cache
- Collect statistics

Sources: [src/sst/elements/ariel/arielcore.h:68-213](), [src/sst/elements/ariel/arielcore.cc:28-111]()

### ArielFrontend

Abstract interface for different instrumentation methods. The two main implementations are PIN3Frontend and EPAFrontend.

Key responsibilities:
- Instrument the application
- Intercept memory operations
- Send memory events to Ariel cores

Sources: [src/sst/elements/ariel/arielfrontend.h:35-57](), [src/sst/elements/ariel/frontend/pin3/pin3frontend.h:38-93]()

### ArielMemoryManager

Handles address translation between virtual and physical addresses. Different implementations support various memory allocation strategies.

Key responsibilities:
- Translate virtual to physical addresses
- Manage memory pools
- Handle memory allocation/deallocation

Sources: [src/sst/elements/ariel/arielmemmgr.h](), [src/sst/elements/ariel/arielmemmgr_simple.h]()

### ArielTunnel

Provides inter-process communication between the instrumented application and the simulation. Uses shared memory to transfer memory events.

Key responsibilities:
- Create shared memory region
- Transfer memory events between processes
- Synchronize communication

Sources: [src/sst/elements/ariel/ariel_shmem.h:127-192]()

## Event Types and Processing

Ariel processes various types of events from the instrumented application:

```mermaid
classDiagram
    ArielEvent <|-- ArielReadEvent
    ArielEvent <|-- ArielWriteEvent
    ArielEvent <|-- ArielAllocateEvent
    ArielEvent <|-- ArielFreeEvent
    ArielEvent <|-- ArielFlushEvent
    ArielEvent <|-- ArielFenceEvent
    ArielEvent <|-- ArielNoOpEvent
    ArielEvent <|-- ArielExitEvent
    
    class ArielEvent {
        +getEventType() ArielEventType
    }
    
    class ArielReadEvent {
        +getAddress() uint64_t
        +getLength() uint32_t
    }
    
    class ArielWriteEvent {
        +getAddress() uint64_t
        +getLength() uint32_t
        +getPayload() uint8_t*
    }
    
    class ArielAllocateEvent {
        +getVirtualAddress() uint64_t
        +getAllocationLength() uint64_t
        +getAllocationLevel() uint32_t
    }
    
    class ArielFreeEvent {
        +getVirtualAddress() uint64_t
    }
    
    class ArielFlushEvent {
        +getVirtualAddress() uint64_t
        +getLength() uint64_t
    }
    
    class ArielFenceEvent {
    }
    
    class ArielNoOpEvent {
    }
    
    class ArielExitEvent {
    }
```

The event processing flow in ArielCore:

1. Events are received from the tunnel and placed in a queue
2. The core processes events from the queue in each simulation cycle
3. Different event types trigger different actions:
   - Read/Write events issue memory requests to the cache
   - Allocate/Free events manage memory allocation
   - Flush/Fence events ensure memory consistency
   - NoOp events increment instruction count without memory operations
   - Exit events terminate the simulation

Sources: [src/sst/elements/ariel/arielevent.h:25-51](), [src/sst/elements/ariel/arielcore.cc:765-862]()

## Memory Operation Handling

Ariel handles memory operations by intercepting them from the application and translating them into memory requests for the SST memory hierarchy:

```mermaid
flowchart TD
    A["Intercept Memory Operation"] --> B["Create ArielCommand"]
    B --> C["Send Through Tunnel"]
    C --> D["Create ArielEvent"]
    D --> E["Process Event in ArielCore"]
    E --> F{Event Type?}
    F -->|Read| G["Handle Read Request"]
    F -->|Write| H["Handle Write Request"]
    F -->|Allocate| I["Handle Allocation"]
    F -->|Free| J["Handle Free"]
    F -->|Flush| K["Handle Flush"]
    F -->|Fence| L["Handle Fence"]
    G --> M["Issue Memory Read"]
    H --> N["Issue Memory Write"]
    I --> O["Allocate Memory"]
    J --> P["Free Memory"]
    K --> Q["Flush Cache Line"]
    L --> R["Memory Fence"]
```

### Read Operations

1. The frontend intercepts a memory read operation
2. An ArielCommand with type ARIEL_PERFORM_READ is created
3. The command is sent through the tunnel to the Ariel core
4. The core creates an ArielReadEvent
5. The event is processed, translating the virtual address to physical
6. A memory read request is issued to the cache
7. Statistics are updated

Sources: [src/sst/elements/ariel/arielcore.cc:536-608](), [src/sst/elements/ariel/frontend/pin3/fesimple.cc:334-352]()

### Write Operations

1. The frontend intercepts a memory write operation
2. An ArielCommand with type ARIEL_PERFORM_WRITE is created
3. The command is sent through the tunnel to the Ariel core
4. The core creates an ArielWriteEvent
5. The event is processed, translating the virtual address to physical
6. A memory write request is issued to the cache
7. Statistics are updated

Sources: [src/sst/elements/ariel/arielcore.cc:610-689](), [src/sst/elements/ariel/frontend/pin3/fesimple.cc:354-384]()

## Frontends

Ariel supports multiple frontends for instrumenting applications:

### PIN Frontend

The default frontend uses Intel PIN for dynamic binary instrumentation. It intercepts memory operations and sends them to the simulation.

Key features:
- Dynamic binary instrumentation without source code modification
- Detailed memory operation tracking
- Support for multi-threaded applications
- Function profiling

Sources: [src/sst/elements/ariel/frontend/pin3/pin3frontend.h:38-93](), [src/sst/elements/ariel/frontend/pin3/pin3frontend.cc:43-257](), [src/sst/elements/ariel/frontend/pin3/fesimple.cc:334-457]()

### EPA Frontend

An alternative frontend that uses PEBIL or EPAX for instrumentation. This provides similar functionality to the PIN frontend but with different instrumentation tools.

Key features:
- Support for PEBIL and EPAX instrumentation
- Compatible with platforms where PIN is not available
- Similar functionality to the PIN frontend

Sources: [src/sst/elements/ariel/frontend/epa/epafrontend.h](), [src/sst/elements/ariel/frontend/epa/epafrontend.cc]()

## Configuration and Usage

Ariel can be configured with various parameters to control its behavior:

### Basic Configuration

```python
# Example SST Python configuration
ariel_cpu = sst.Component("cpu", "ariel.ariel")
ariel_cpu.addParams({
    "verbose" : 1,                  # Verbosity level
    "clock" : "2GHz",               # CPU clock frequency
    "corecount" : 4,                # Number of CPU cores
    "memmgr" : "ariel.MemoryManagerSimple",  # Memory manager
    "executable" : "/path/to/app",  # Application to trace
    "maxcorequeue" : 256,           # Maximum events in core queue
    "maxtranscore" : 16,            # Maximum transactions per core
    "cachelinesize" : 64,           # Cache line size in bytes
})
```

### Advanced Configuration

```python
# Advanced configuration options
ariel_cpu.addParams({
    "arielmode" : 1,                # 0=disable until enabled, 1=start enabled, 2=auto-detect
    "arielinterceptcalls" : 1,      # Intercept malloc/free calls
    "arielstack" : 1,               # Track stack for malloc calls
    "writepayloadtrace" : 1,        # Trace write payloads
    "pipetimeout" : 10,             # Timeout for communication pipe
    "appstdin" : "input.txt",       # Stdin for the application
    "appstdout" : "output.txt",     # Stdout for the application
    "appstderr" : "error.txt",      # Stderr for the application
})
```

### MPI Support

Ariel supports tracing MPI applications by using a special launcher:

```python
# MPI configuration
ariel_cpu.addParams({
    "mpimode" : 1,                  # Enable MPI mode
    "mpiranks" : 4,                 # Number of MPI ranks
    "mpitracerank" : 0,             # Rank to trace
})
```

Sources: [src/sst/elements/ariel/arielcpu.h:44-118](), [src/sst/elements/ariel/tests/testsuite_default_Ariel.py:109-176](), [src/sst/elements/ariel/tests/testsuite_mpi_Ariel.py:127-176]()

## Memory Management

Ariel provides different memory management strategies through its ArielMemoryManager interface:

### Simple Memory Manager

The basic memory manager that provides simple address translation.

Key features:
- Basic virtual to physical address translation
- Single memory pool
- No special allocation strategies

### Malloc Memory Manager

A more advanced memory manager that intercepts malloc/free calls and provides multi-level memory support.

Key features:
- Intercepts malloc/free calls
- Supports multiple memory pools
- Allows for different memory types (e.g., fast memory, slow memory)
- Tracks memory allocations

Sources: [src/sst/elements/ariel/arielmemmgr.h](), [src/sst/elements/ariel/arielmemmgr_simple.h](), [src/sst/elements/ariel/arielmemmgr_malloc.h]()

## Inter-Process Communication

Ariel uses shared memory for communication between the instrumented application and the simulation:

```mermaid
graph LR
    subgraph "Application Process"
        App["Application"]
        PIN["PIN Tool"]
        FrontendTunnel["Frontend Tunnel"]
    end
    
    subgraph "SST Process"
        ArielTunnel["Ariel Tunnel"]
        ArielCore["Ariel Core"]
    end
    
    subgraph "Shared Memory"
        ShmemRegion["Shared Memory Region"]
    end
    
    App --> PIN
    PIN --> FrontendTunnel
    FrontendTunnel --> ShmemRegion
    ShmemRegion --> ArielTunnel
    ArielTunnel --> ArielCore
```

The ArielTunnel class provides the communication mechanism:

- Creates a shared memory region between processes
- Defines the structure of messages (ArielCommand)
- Handles synchronization between processes
- Provides methods for reading and writing messages

Sources: [src/sst/elements/ariel/ariel_shmem.h:127-192](), [src/sst/elements/ariel/arielcore.cc:407-528]()

## Statistics Collection

Ariel collects various statistics during simulation:

### Core Statistics

- Instruction count
- Read/write requests
- Read/write latency
- Cache line splits
- Floating point operations
- Cycle count

### Memory Statistics

- Memory allocations
- Memory frees
- Page faults
- TLB hits/misses

Statistics are registered during initialization and updated during simulation. They can be output in various formats (text, CSV, etc.) for analysis.

Sources: [src/sst/elements/ariel/arielcore.cc:59-86](), [src/sst/elements/ariel/arielcpu.h:90-113]()

## Testing and Validation

Ariel includes several test cases to validate its functionality:

### Stream Benchmark

Tests basic memory operations using the STREAM benchmark.

### OpenMP Tests

Tests multi-threaded applications using OpenMP.

### MPI Tests

Tests MPI applications with multiple ranks.

### I/O Redirection Tests

Tests input/output redirection for applications.

Sources: [src/sst/elements/ariel/tests/testsuite_default_Ariel.py:109-176](), [src/sst/elements/ariel/tests/testsuite_mpi_Ariel.py:127-176](), [src/sst/elements/ariel/tests/testsuite_testio_Ariel.py:127-188]()

## Integration with Memory Hierarchy

Ariel integrates with the SST memory hierarchy to simulate memory operations:

```mermaid
graph TB
    subgraph "Ariel CPU"
        ArielCore["ArielCore"]
    end
    
    subgraph "Memory Hierarchy"
        L1Cache["L1 Cache"]
        L2Cache["L2 Cache"]
        L3Cache["L3 Cache"]
        MemCtrl["Memory Controller"]
        Memory["Main Memory"]
    end
    
    ArielCore -->|"StandardMem Interface"| L1Cache
    L1Cache --> L2Cache
    L2Cache --> L3Cache
    L3Cache --> MemCtrl
    MemCtrl --> Memory
```

Ariel uses the StandardMem interface to connect to the memory hierarchy:

1. Ariel cores issue memory requests through the StandardMem interface
2. The memory hierarchy processes the requests
3. Responses are returned to the Ariel cores
4. Statistics are updated based on the responses

Sources: [src/sst/elements/ariel/arielcore.cc:125-243](), [src/sst/elements/ariel/arielcpu.cc:165-211]()

## Conclusion

The Ariel Tracing CPU Simulator provides a powerful tool for analyzing application behavior and performance through dynamic binary instrumentation. It integrates with the SST memory hierarchy to provide detailed simulation of memory operations without requiring source code modification. With support for multiple frontends and memory management strategies, Ariel can be used to simulate a wide range of applications and architectures.

---

# Page: Memory Hierarchy Elements

# Memory Hierarchy Elements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sst/elements/memHierarchy/Makefile.am](src/sst/elements/memHierarchy/Makefile.am)
- [src/sst/elements/memHierarchy/cacheController.cc](src/sst/elements/memHierarchy/cacheController.cc)
- [src/sst/elements/memHierarchy/cacheController.h](src/sst/elements/memHierarchy/cacheController.h)
- [src/sst/elements/memHierarchy/cacheFactory.cc](src/sst/elements/memHierarchy/cacheFactory.cc)
- [src/sst/elements/memHierarchy/directoryController.cc](src/sst/elements/memHierarchy/directoryController.cc)
- [src/sst/elements/memHierarchy/directoryController.h](src/sst/elements/memHierarchy/directoryController.h)
- [src/sst/elements/memHierarchy/memLink.cc](src/sst/elements/memHierarchy/memLink.cc)
- [src/sst/elements/memHierarchy/memLink.h](src/sst/elements/memHierarchy/memLink.h)
- [src/sst/elements/memHierarchy/memLinkBase.h](src/sst/elements/memHierarchy/memLinkBase.h)
- [src/sst/elements/memHierarchy/memNIC.cc](src/sst/elements/memHierarchy/memNIC.cc)
- [src/sst/elements/memHierarchy/memNIC.h](src/sst/elements/memHierarchy/memNIC.h)
- [src/sst/elements/memHierarchy/membackend/backing.h](src/sst/elements/memHierarchy/membackend/backing.h)
- [src/sst/elements/memHierarchy/membackend/memBackend.h](src/sst/elements/memHierarchy/membackend/memBackend.h)
- [src/sst/elements/memHierarchy/membackend/memBackendConvertor.cc](src/sst/elements/memHierarchy/membackend/memBackendConvertor.cc)
- [src/sst/elements/memHierarchy/membackend/memBackendConvertor.h](src/sst/elements/memHierarchy/membackend/memBackendConvertor.h)
- [src/sst/elements/memHierarchy/membackend/simpleMemBackend.h](src/sst/elements/memHierarchy/membackend/simpleMemBackend.h)
- [src/sst/elements/memHierarchy/membackend/simpleMemBackendConvertor.cc](src/sst/elements/memHierarchy/membackend/simpleMemBackendConvertor.cc)
- [src/sst/elements/memHierarchy/membackend/simpleMemBackendConvertor.h](src/sst/elements/memHierarchy/membackend/simpleMemBackendConvertor.h)
- [src/sst/elements/memHierarchy/memoryController.cc](src/sst/elements/memHierarchy/memoryController.cc)
- [src/sst/elements/memHierarchy/memoryController.h](src/sst/elements/memHierarchy/memoryController.h)
- [src/sst/elements/memHierarchy/multithreadL1Shim.cc](src/sst/elements/memHierarchy/multithreadL1Shim.cc)
- [src/sst/elements/memHierarchy/multithreadL1Shim.h](src/sst/elements/memHierarchy/multithreadL1Shim.h)
- [src/sst/elements/memHierarchy/scratchpad.cc](src/sst/elements/memHierarchy/scratchpad.cc)
- [src/sst/elements/memHierarchy/scratchpad.h](src/sst/elements/memHierarchy/scratchpad.h)
- [src/sst/elements/memHierarchy/standardInterface.cc](src/sst/elements/memHierarchy/standardInterface.cc)
- [src/sst/elements/memHierarchy/standardInterface.h](src/sst/elements/memHierarchy/standardInterface.h)
- [src/sst/elements/memHierarchy/testcpu/standardCPU.cc](src/sst/elements/memHierarchy/testcpu/standardCPU.cc)
- [src/sst/elements/memHierarchy/testcpu/standardCPU.h](src/sst/elements/memHierarchy/testcpu/standardCPU.h)

</details>



The Memory Hierarchy Elements in SST provide a comprehensive framework for simulating memory systems with various levels of detail and complexity. This document covers the core components that make up the memory hierarchy simulation infrastructure, including memory controllers, caches, directories, and the interfaces between them.

For information about specific CPU simulation elements that connect to this memory hierarchy, see [CPU Simulation Elements](#2).

## Overview of Memory Hierarchy Architecture

The memory hierarchy in SST consists of several key components that work together to simulate memory systems with varying levels of fidelity. These components include caches, memory controllers, directory controllers, and various interfaces that connect them.

```mermaid
graph TB
    subgraph "Memory Hierarchy Components"
        CACHE["Cache<br/>Simulates cache levels (L1/L2/L3)"]
        MEMCTRL["MemoryController<br/>Interfaces with memory backends"]
        DIRCTRL["DirectoryController<br/>Manages coherence"]
        SCRATCH["Scratchpad<br/>Fast local memory"]
    end
    
    subgraph "Interfaces"
        MEMLINK["MemLink<br/>Direct component connection"]
        MEMNIC["MemNIC<br/>Network interface"]
        STDMEM["StandardInterface<br/>CPU-memory interface"]
    end
    
    subgraph "Memory Backends"
        SIMPLE["SimpleMemory<br/>Basic timing model"]
        TIMING["TimingDRAM<br/>Detailed DRAM model"]
        DRAMSIM["DRAMSim<br/>External simulator integration"]
        BACKING["Backing Store<br/>Memory contents"]
    end
    
    CACHE -- "Uses" --> MEMLINK
    CACHE -- "Uses" --> MEMNIC
    MEMCTRL -- "Uses" --> MEMLINK
    MEMCTRL -- "Uses" --> MEMNIC
    MEMCTRL -- "Controls" --> SIMPLE
    MEMCTRL -- "Controls" --> TIMING
    MEMCTRL -- "Controls" --> DRAMSIM
    MEMCTRL -- "Uses" --> BACKING
    DIRCTRL -- "Uses" --> MEMLINK
    DIRCTRL -- "Uses" --> MEMNIC
    SCRATCH -- "Uses" --> MEMLINK
    SCRATCH -- "Uses" --> MEMNIC
    
    CPU[External CPU Component] -- "Connects via" --> STDMEM
    STDMEM -- "Translates to" --> MEMLINK
```

Sources: [src/sst/elements/memHierarchy/Makefile.am:1-541](src/sst/elements/memHierarchy/Makefile.am:1-541), [src/sst/elements/memHierarchy/memoryController.h:1-190](src/sst/elements/memHierarchy/memoryController.h:1-190), [src/sst/elements/memHierarchy/cacheController.h:1-500](src/sst/elements/memHierarchy/cacheController.h:1-500), [src/sst/elements/memHierarchy/directoryController.h:1-100](src/sst/elements/memHierarchy/directoryController.h:1-100)

## Core Components

### Memory Controller

The Memory Controller (`MemController`) serves as the interface between the memory hierarchy and the actual memory backend models. It handles memory requests, translates addresses, and manages the backing store for memory contents.

Key responsibilities:
- Receives memory requests from higher-level components
- Forwards requests to the appropriate memory backend
- Manages address translation between global and local memory spaces
- Handles memory content backing (storing actual memory values)
- Processes responses from memory backends and forwards them back up the hierarchy

```mermaid
graph TB
    subgraph "MemoryController"
        CTRL["MemController<br/>Main controller logic"]
        BACKCONV["MemBackendConvertor<br/>Translates requests to backend format"]
        BACKING["Backing Store<br/>Memory contents"]
    end
    
    subgraph "Memory Backends"
        SIMPLE["SimpleMemory<br/>Constant latency model"]
        TIMING["TimingDRAM<br/>Detailed timing model"]
        DRAMSIM["DRAMSim/Ramulator<br/>External simulator integration"]
    end
    
    subgraph "Interfaces"
        LINK["MemLinkBase<br/>Communication interface"]
        CUSTOM["CustomCmdHandler<br/>Custom command processing"]
    end
    
    LINK -- "Memory requests" --> CTRL
    CTRL -- "Translates requests" --> BACKCONV
    BACKCONV -- "Backend-specific requests" --> SIMPLE
    BACKCONV -- "Backend-specific requests" --> TIMING
    BACKCONV -- "Backend-specific requests" --> DRAMSIM
    CTRL -- "Read/Write data" --> BACKING
    CTRL -- "Custom commands" --> CUSTOM
    SIMPLE -- "Responses" --> BACKCONV
    TIMING -- "Responses" --> BACKCONV
    DRAMSIM -- "Responses" --> BACKCONV
    BACKCONV -- "Translated responses" --> CTRL
    CTRL -- "Memory responses" --> LINK
```

The Memory Controller supports different types of backing stores for memory contents:
- `mmap`: Memory-mapped file backing
- `malloc`: Malloc-based memory allocation
- `none`: No backing (for performance-focused simulations)

Sources: [src/sst/elements/memHierarchy/memoryController.cc:1-600](src/sst/elements/memHierarchy/memoryController.cc:1-600), [src/sst/elements/memHierarchy/memoryController.h:1-190](src/sst/elements/memHierarchy/memoryController.h:1-190), [src/sst/elements/memHierarchy/membackend/backing.h:1-100](src/sst/elements/memHierarchy/membackend/backing.h:1-100)

### Cache Controller

The Cache Controller (`Cache`) simulates various levels of cache memory (L1, L2, L3) with different coherence protocols and inclusion policies. It manages cache lines, handles coherence traffic, and interfaces with both higher and lower levels of the memory hierarchy.

Key features:
- Configurable cache size, associativity, and line size
- Support for different coherence protocols (MESI, MSI, None)
- Support for inclusive and non-inclusive caches
- Prefetching capabilities through listener interfaces
- Bank conflict modeling

```mermaid
graph TB
    subgraph "Cache Controller"
        CACHE["Cache<br/>Main controller"]
        COHMGR["CoherenceController<br/>Protocol implementation"]
        MSHR["MSHR<br/>Miss Status Holding Register"]
        ARRAY["CacheArray<br/>Cache storage"]
        REPL["ReplacementManager<br/>Replacement policy"]
    end
    
    subgraph "Interfaces"
        LINKUP["MemLinkBase (high)<br/>To CPU/higher cache"]
        LINKDOWN["MemLinkBase (low)<br/>To lower cache/memory"]
        PREFETCH["CacheListener<br/>Prefetcher interface"]
    end
    
    LINKUP -- "Requests from CPU/higher" --> CACHE
    CACHE -- "Processes events" --> COHMGR
    COHMGR -- "Checks/updates" --> ARRAY
    ARRAY -- "Uses" --> REPL
    COHMGR -- "Tracks misses" --> MSHR
    COHMGR -- "Responses/requests" --> LINKDOWN
    LINKDOWN -- "Responses from lower" --> CACHE
    CACHE -- "Responses" --> LINKUP
    COHMGR -- "Prefetch requests" --> PREFETCH
    PREFETCH -- "Generated prefetches" --> CACHE
```

The Cache Controller supports different coherence protocols through specialized coherence managers:
- `MESI_L1`: MESI protocol for L1 caches
- `MESI_Inclusive`: MESI protocol for inclusive caches
- `MESI_Private_Noninclusive`: MESI protocol for non-inclusive private caches
- `MESI_Shared_Noninclusive`: MESI protocol for non-inclusive shared caches
- `Incoherent_L1`: No coherence for L1 caches
- `Incoherent`: No coherence for lower-level caches

Sources: [src/sst/elements/memHierarchy/cacheController.cc:1-450](src/sst/elements/memHierarchy/cacheController.cc:1-450), [src/sst/elements/memHierarchy/cacheController.h:1-500](src/sst/elements/memHierarchy/cacheController.h:1-500), [src/sst/elements/memHierarchy/cacheFactory.cc:1-200](src/sst/elements/memHierarchy/cacheFactory.cc:1-200)

### Directory Controller

The Directory Controller (`DirectoryController`) manages cache coherence in distributed memory systems. It tracks which caches have copies of memory blocks and coordinates coherence actions between them.

Key responsibilities:
- Tracks ownership and sharing status of memory blocks
- Processes coherence requests from caches
- Forwards requests to memory when needed
- Sends invalidation and fetch requests to maintain coherence
- Manages MSHRs for outstanding requests

```mermaid
graph TB
    subgraph "DirectoryController"
        DIR["DirectoryController<br/>Main controller"]
        MSHR["MSHR<br/>Miss Status Holding Register"]
        ENTRIES["Directory Entries<br/>Ownership tracking"]
        CACHE["Entry Cache<br/>Recently used entries"]
    end
    
    subgraph "Interfaces"
        LINKUP["MemLinkBase (high)<br/>To caches"]
        LINKDOWN["MemLinkBase (low)<br/>To memory"]
    end
    
    LINKUP -- "Coherence requests" --> DIR
    DIR -- "Tracks outstanding" --> MSHR
    DIR -- "Looks up/updates" --> ENTRIES
    DIR -- "Caches entries" --> CACHE
    DIR -- "Memory requests" --> LINKDOWN
    LINKDOWN -- "Memory responses" --> DIR
    DIR -- "Coherence responses" --> LINKUP
```

The Directory Controller supports different coherence protocols:
- MSI: Basic coherence with Modified, Shared, and Invalid states
- MESI: Extended coherence adding an Exclusive state for optimization

Sources: [src/sst/elements/memHierarchy/directoryController.cc:1-500](src/sst/elements/memHierarchy/directoryController.cc:1-500), [src/sst/elements/memHierarchy/directoryController.h:1-100](src/sst/elements/memHierarchy/directoryController.h:1-100)

### Scratchpad

The Scratchpad component simulates a fast, software-managed local memory similar to those found in GPUs and accelerators. It provides a separate address space from main memory with explicit data movement.

Key features:
- Configurable size and line size
- Support for direct scratchpad access (read/write)
- Support for DMA-like transfers between scratchpad and main memory
- Optional backing store for memory contents

```mermaid
graph TB
    subgraph "Scratchpad"
        SCRATCH["Scratchpad<br/>Main controller"]
        BACKEND["ScratchBackendConvertor<br/>Timing model"]
        BACKING["Backing Store<br/>Memory contents"]
    end
    
    subgraph "Interfaces"
        CPU["CPU Link<br/>To processor"]
        MEM["Memory Link<br/>To main memory"]
    end
    
    CPU -- "Scratchpad requests" --> SCRATCH
    SCRATCH -- "Scratchpad access" --> BACKEND
    SCRATCH -- "Read/write data" --> BACKING
    SCRATCH -- "Memory requests" --> MEM
    MEM -- "Memory responses" --> SCRATCH
    BACKEND -- "Timing responses" --> SCRATCH
    SCRATCH -- "Scratchpad responses" --> CPU
```

The Scratchpad supports several types of operations:
- `ScratchRead`: Read from scratchpad
- `ScratchWrite`: Write to scratchpad
- `ScratchGet`: Copy from main memory to scratchpad
- `ScratchPut`: Copy from scratchpad to main memory
- `RemoteRead`: Read directly from main memory
- `RemoteWrite`: Write directly to main memory

Sources: [src/sst/elements/memHierarchy/scratchpad.cc:1-200](src/sst/elements/memHierarchy/scratchpad.cc:1-200), [src/sst/elements/memHierarchy/scratchpad.h:1-100](src/sst/elements/memHierarchy/scratchpad.h:1-100)

## Communication Infrastructure

### Memory Events

Memory events are the primary communication mechanism between components in the memory hierarchy. They represent memory operations and coherence actions.

Key event types:
- `MemEvent`: Basic memory operation (read, write, etc.)
- `MemEventBase`: Base class for all memory events
- `MemEventInit`: Initialization events for setup
- `MoveEvent`: Events for scratchpad data movement
- `MemEventCustom`: Custom commands for specialized operations

```mermaid
classDiagram
    class MemEventBase {
        +id: Event::id_type
        +cmd: Command
        +getCmd()
        +getSrc()
        +getDst()
    }
    
    class MemEvent {
        +addr: Addr
        +size: uint32_t
        +payload: vector~uint8_t~
        +getAddr()
        +getSize()
        +getPayload()
    }
    
    class MemEventInit {
        +initCmd: InitCommand
        +getInitCmd()
    }
    
    class MoveEvent {
        +srcAddr: Addr
        +dstAddr: Addr
        +size: uint32_t
    }
    
    class MemEventCustom {
        +customCmd: uint32_t
        +getCustomCmd()
    }
    
    MemEventBase <|-- MemEvent
    MemEventBase <|-- MemEventInit
    MemEventBase <|-- MoveEvent
    MemEventBase <|-- MemEventCustom
```

Sources: [src/sst/elements/memHierarchy/memEvent.h](src/sst/elements/memHierarchy/memEvent.h), [src/sst/elements/memHierarchy/memEventBase.h](src/sst/elements/memHierarchy/memEventBase.h), [src/sst/elements/memHierarchy/moveEvent.h](src/sst/elements/memHierarchy/moveEvent.h)

### Memory Links

Memory links provide the communication infrastructure between components in the memory hierarchy. They handle event routing, address translation, and network interfacing.

Key link types:
- `MemLinkBase`: Base class for all memory links
- `MemLink`: Direct component-to-component link
- `MemNIC`: Network interface for memory components
- `MemNICFour`: Network interface with separate request/response networks

```mermaid
graph TB
    subgraph "Memory Link Types"
        BASE["MemLinkBase<br/>Base class"]
        LINK["MemLink<br/>Direct link"]
        NIC["MemNIC<br/>Network interface"]
        NICFOUR["MemNICFour<br/>Split network interface"]
    end
    
    subgraph "Network Components"
        SIMPLE["SimpleNetwork<br/>Core network interface"]
        MERLIN["Merlin<br/>Network model"]
    end
    
    subgraph "Memory Components"
        CACHE["Cache"]
        MEMCTRL["MemoryController"]
        DIRCTRL["DirectoryController"]
    end
    
    BASE --> LINK
    BASE --> NIC
    BASE --> NICFOUR
    
    LINK -- "Direct connection" --> CACHE
    LINK -- "Direct connection" --> MEMCTRL
    LINK -- "Direct connection" --> DIRCTRL
    
    NIC -- "Network connection" --> SIMPLE
    NICFOUR -- "Split network connection" --> SIMPLE
    SIMPLE -- "Network model" --> MERLIN
```

Memory links support address mapping and translation through region specifications:
- `start`: Starting address of the region
- `end`: Ending address of the region
- `interleaveSize`: Size of interleaved chunks
- `interleaveStep`: Distance between interleaved chunks

Sources: [src/sst/elements/memHierarchy/memLinkBase.h:1-100](src/sst/elements/memHierarchy/memLinkBase.h:1-100), [src/sst/elements/memHierarchy/memLink.h:1-100](src/sst/elements/memHierarchy/memLink.h:1-100), [src/sst/elements/memHierarchy/memNIC.h:1-100](src/sst/elements/memHierarchy/memNIC.h:1-100), [src/sst/elements/memHierarchy/memNIC.cc:1-100](src/sst/elements/memHierarchy/memNIC.cc:1-100)

### Standard Interface

The Standard Interface (`StandardInterface`) provides a standardized API for CPU components to interact with the memory hierarchy. It translates between the standard memory interface and the internal memory events.

Key features:
- Implements the `StandardMem` interface from SST Core
- Translates between `StandardMem::Request` and `MemEvent`
- Handles address translation and request tracking
- Supports both cacheable and non-cacheable requests
- Provides MMIO (memory-mapped I/O) functionality

```mermaid
graph TB
    subgraph "StandardInterface"
        STDIF["StandardInterface<br/>Main interface"]
        CONV["MemEventConverter<br/>Event translation"]
        UNCONV["UntimedMemEventConverter<br/>Init event translation"]
    end
    
    subgraph "External Components"
        CPU["CPU Component"]
    end
    
    subgraph "Memory Hierarchy"
        LINK["MemLinkBase<br/>To memory hierarchy"]
    end
    
    CPU -- "StandardMem::Request" --> STDIF
    STDIF -- "Translates requests" --> CONV
    CONV -- "Creates MemEvents" --> STDIF
    STDIF -- "Init events" --> UNCONV
    UNCONV -- "Translates init events" --> STDIF
    STDIF -- "MemEvents" --> LINK
    LINK -- "MemEvent responses" --> STDIF
    STDIF -- "StandardMem::Request" --> CPU
```

Sources: [src/sst/elements/memHierarchy/standardInterface.h:1-100](src/sst/elements/memHierarchy/standardInterface.h:1-100), [src/sst/elements/memHierarchy/standardInterface.cc:1-200](src/sst/elements/memHierarchy/standardInterface.cc:1-200)

## Memory Backend System

The memory backend system provides different models for simulating memory timing and behavior. It separates the memory controller logic from the specific timing models.

### Backend Convertors

Backend convertors translate between memory events and backend-specific requests. They handle request queuing, timing, and response generation.

Key convertor types:
- `MemBackendConvertor`: Base class for all convertors
- `SimpleMemBackendConvertor`: For simple memory models
- `FlagMemBackendConvertor`: Adds flag support for specialized operations
- `ExtMemBackendConvertor`: For external memory simulators
- `ScratchBackendConvertor`: For scratchpad memory

```mermaid
classDiagram
    class MemBackendConvertor {
        +handleMemEvent(MemEvent*)
        +clock(Cycle_t)
        +doResponse(ReqId, uint32_t)
    }
    
    class SimpleMemBackendConvertor {
        +issue(BaseReq*)
    }
    
    class FlagMemBackendConvertor {
        +issue(BaseReq*)
    }
    
    class ExtMemBackendConvertor {
        +issue(BaseReq*)
    }
    
    class ScratchBackendConvertor {
        +handleScratchEvent(MoveEvent*)
    }
    
    MemBackendConvertor <|-- SimpleMemBackendConvertor
    MemBackendConvertor <|-- FlagMemBackendConvertor
    MemBackendConvertor <|-- ExtMemBackendConvertor
    MemBackendConvertor <|-- ScratchBackendConvertor
```

Sources: [src/sst/elements/memHierarchy/membackend/memBackendConvertor.h:1-200](src/sst/elements/memHierarchy/membackend/memBackendConvertor.h:1-200), [src/sst/elements/memHierarchy/membackend/memBackendConvertor.cc:1-200](src/sst/elements/memHierarchy/membackend/memBackendConvertor.cc:1-200), [src/sst/elements/memHierarchy/membackend/simpleMemBackendConvertor.h:1-100](src/sst/elements/memHierarchy/membackend/simpleMemBackendConvertor.h:1-100)

### Memory Backends

Memory backends implement specific memory timing models. They determine how long memory operations take and can model various memory technologies and configurations.

Key backend types:
- `SimpleMemory`: Basic constant-latency memory model
- `TimingDRAM`: Detailed DRAM timing model with banks, rows, and columns
- `DRAMSim`: Interface to the DRAMSim external simulator
- `Ramulator`: Interface to the Ramulator external simulator
- `VaultSim`: HMC vault simulator
- `HBMDRAMSim`: High Bandwidth Memory simulator

```mermaid
graph TB
    subgraph "Memory Backends"
        BASE["MemBackend<br/>Base class"]
        SIMPLE["SimpleMemory<br/>Constant latency"]
        TIMING["TimingDRAM<br/>Detailed timing"]
        DRAMSIM["DRAMSim<br/>External simulator"]
        RAMULATOR["Ramulator<br/>External simulator"]
        VAULTSIM["VaultSim<br/>HMC simulator"]
        HBM["HBMDRAMSim<br/>HBM simulator"]
    end
    
    subgraph "Backend Convertors"
        CONV["MemBackendConvertor"]
    end
    
    BASE --> SIMPLE
    BASE --> TIMING
    BASE --> DRAMSIM
    BASE --> RAMULATOR
    BASE --> VAULTSIM
    BASE --> HBM
    
    CONV -- "Issues requests" --> BASE
    BASE -- "Completes requests" --> CONV
```

Sources: [src/sst/elements/memHierarchy/membackend/memBackend.h:1-100](src/sst/elements/memHierarchy/membackend/memBackend.h:1-100), [src/sst/elements/memHierarchy/membackend/simpleMemBackend.h:1-100](src/sst/elements/memHierarchy/membackend/simpleMemBackend.h:1-100), [src/sst/elements/memHierarchy/Makefile.am:400-500](src/sst/elements/memHierarchy/Makefile.am:400-500)

### Backing Store

The backing store system provides actual storage for memory contents during simulation. It allows reading and writing memory values and can persist memory state between simulations.

Key backing store types:
- `BackingMMAP`: Memory-mapped file backing
- `BackingMalloc`: Malloc-based memory allocation

```mermaid
classDiagram
    class Backing {
        +set(Addr, uint8_t)
        +set(Addr, size_t, vector~uint8_t~&)
        +get(Addr)
        +get(Addr, size_t, vector~uint8_t~&)
        +printToFile(string)
    }
    
    class BackingMMAP {
        -buffer_: uint8_t*
        -size_: size_t
        -offset_: size_t
        -mmapfile_: string
    }
    
    class BackingMalloc {
        -memory_: uint8_t*
        -size_: size_t
    }
    
    Backing <|-- BackingMMAP
    Backing <|-- BackingMalloc
```

Sources: [src/sst/elements/memHierarchy/membackend/backing.h:1-200](src/sst/elements/memHierarchy/membackend/backing.h:1-200)

## Integration Example

The following diagram shows how the different components of the memory hierarchy can be connected to form a complete memory system:

```mermaid
graph TB
    subgraph "CPU Components"
        CPU1["CPU Core 1"]
        CPU2["CPU Core 2"]
    end
    
    subgraph "L1 Caches"
        L1I1["L1 I-Cache 1<br/>MESI_L1"]
        L1D1["L1 D-Cache 1<br/>MESI_L1"]
        L1I2["L1 I-Cache 2<br/>MESI_L1"]
        L1D2["L1 D-Cache 2<br/>MESI_L1"]
    end
    
    subgraph "L2 Caches"
        L2_1["L2 Cache 1<br/>MESI_Inclusive"]
        L2_2["L2 Cache 2<br/>MESI_Inclusive"]
    end
    
    subgraph "Shared L3 Cache"
        L3["L3 Cache<br/>MESI_Shared_Noninclusive"]
    end
    
    subgraph "Directory"
        DIR["Directory Controller<br/>MESI protocol"]
    end
    
    subgraph "Memory"
        MEM["Memory Controller"]
        BACKEND["TimingDRAM Backend"]
        BACKING["MMAP Backing Store"]
    end
    
    CPU1 -- "StandardInterface" --> L1I1
    CPU1 -- "StandardInterface" --> L1D1
    CPU2 -- "StandardInterface" --> L1I2
    CPU2 -- "StandardInterface" --> L1D2
    
    L1I1 -- "MemLink" --> L2_1
    L1D1 -- "MemLink" --> L2_1
    L1I2 -- "MemLink" --> L2_2
    L1D2 -- "MemLink" --> L2_2
    
    L2_1 -- "MemLink" --> L3
    L2_2 -- "MemLink" --> L3
    
    L3 -- "MemNIC" --> DIR
    DIR -- "MemLink" --> MEM
    MEM -- "MemBackendConvertor" --> BACKEND
    MEM -- "Uses" --> BACKING
```

This example shows a dual-core system with private L1 and L2 caches, a shared L3 cache, a directory controller for coherence, and a memory controller with a timing DRAM backend and MMAP backing store.

Sources: [src/sst/elements/memHierarchy/cacheFactory.cc:1-200](src/sst/elements/memHierarchy/cacheFactory.cc:1-200), [src/sst/elements/memHierarchy/memoryController.cc:1-200](src/sst/elements/memHierarchy/memoryController.cc:1-200), [src/sst/elements/memHierarchy/directoryController.cc:1-200](src/sst/elements/memHierarchy/directoryController.cc:1-200)

## Configuration Parameters

The following tables summarize the key configuration parameters for the main memory hierarchy components:

### Memory Controller Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `clock` | Clock frequency of controller | Required |
| `backend.mem_size` | Size of physical memory with units | Required |
| `addr_range_start` | Lowest address handled by this memory | 0 |
| `addr_range_end` | Highest address handled by this memory | uint64_t-1 |
| `interleave_size` | Size of interleaved chunks | 0B |
| `interleave_step` | Distance between interleaved chunks | 0B |
| `backing` | Type of backing store (none, malloc, mmap) | mmap |
| `backing_in_file` | File to pre-load memory contents from | "" |
| `backing_out_file` | File to write memory contents to | "" |
| `request_width` | Max request width to the backend in bytes | 64 |

Sources: [src/sst/elements/memHierarchy/memoryController.h:40-65](src/sst/elements/memHierarchy/memoryController.h:40-65)

### Cache Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `cache_frequency` | Clock frequency of cache | Required |
| `cache_size` | Cache size with units | Required |
| `associativity` | Associativity of the cache | Required |
| `access_latency_cycles` | Latency to access the cache data array | Required |
| `L1` | Whether cache is an L1 | false |
| `cache_line_size` | Size of a cache line in bytes | 64 |
| `coherence_protocol` | Coherence protocol (MESI, MSI, NONE) | MESI |
| `cache_type` | Cache type (inclusive, noninclusive, noninclusive_with_directory) | inclusive |
| `mshr_num_entries` | Number of MSHR entries | -1 |
| `replacement_policy` | Cache replacement policy | lru |
| `prefetcher` | Prefetcher to use | none |

Sources: [src/sst/elements/memHierarchy/cacheController.h:54-117](src/sst/elements/memHierarchy/cacheController.h:54-117)

### Directory Controller Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `clock` | Clock rate of controller | 1GHz |
| `entry_cache_size` | Size of directory entry cache | 0 |
| `cache_line_size` | Size of a cache line in bytes | 64 |
| `coherence_protocol` | Coherence protocol (MESI, MSI) | MESI |
| `mshr_num_entries` | Number of MSHRs | -1 |
| `access_latency_cycles` | Latency of directory access in cycles | 0 |
| `addr_range_start` | Lowest address handled by this directory | 0 |
| `addr_range_end` | Highest address handled by this directory | uint64_t-1 |
| `interleave_size` | Size of interleaved chunks | 0B |
| `interleave_step` | Distance between interleaved chunks | 0B |

Sources: [src/sst/elements/memHierarchy/directoryController.h:50-72](src/sst/elements/memHierarchy/directoryController.h:50-72)

## Conclusion

The Memory Hierarchy Elements in SST provide a flexible and extensible framework for simulating memory systems with varying levels of detail. The components can be combined in different ways to model a wide range of memory architectures, from simple single-level caches to complex multi-level hierarchies with coherence protocols and detailed DRAM timing models.

For more detailed information about specific components, refer to the source code and the SST documentation.

---

# Page: Memory Controllers and Cache Systems

# Memory Controllers and Cache Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sst/elements/memHierarchy/cacheController.cc](src/sst/elements/memHierarchy/cacheController.cc)
- [src/sst/elements/memHierarchy/cacheController.h](src/sst/elements/memHierarchy/cacheController.h)
- [src/sst/elements/memHierarchy/cacheFactory.cc](src/sst/elements/memHierarchy/cacheFactory.cc)
- [src/sst/elements/memHierarchy/directoryController.cc](src/sst/elements/memHierarchy/directoryController.cc)
- [src/sst/elements/memHierarchy/directoryController.h](src/sst/elements/memHierarchy/directoryController.h)
- [src/sst/elements/memHierarchy/memLink.cc](src/sst/elements/memHierarchy/memLink.cc)
- [src/sst/elements/memHierarchy/memLink.h](src/sst/elements/memHierarchy/memLink.h)
- [src/sst/elements/memHierarchy/memLinkBase.h](src/sst/elements/memHierarchy/memLinkBase.h)
- [src/sst/elements/memHierarchy/memNIC.cc](src/sst/elements/memHierarchy/memNIC.cc)
- [src/sst/elements/memHierarchy/memNIC.h](src/sst/elements/memHierarchy/memNIC.h)
- [src/sst/elements/memHierarchy/memoryController.cc](src/sst/elements/memHierarchy/memoryController.cc)
- [src/sst/elements/memHierarchy/memoryController.h](src/sst/elements/memHierarchy/memoryController.h)
- [src/sst/elements/memHierarchy/multithreadL1Shim.cc](src/sst/elements/memHierarchy/multithreadL1Shim.cc)
- [src/sst/elements/memHierarchy/multithreadL1Shim.h](src/sst/elements/memHierarchy/multithreadL1Shim.h)
- [src/sst/elements/memHierarchy/scratchpad.cc](src/sst/elements/memHierarchy/scratchpad.cc)
- [src/sst/elements/memHierarchy/scratchpad.h](src/sst/elements/memHierarchy/scratchpad.h)

</details>



This document provides an overview of the memory controller and cache system components in SST-Elements' memHierarchy library. These components form the backbone of memory hierarchy simulation, managing data movement between processors and memory.

For information about network interfaces used by these components, see [Network and Communication Elements](#4).

## Overview of Memory Hierarchy Components

The memHierarchy library provides a set of components that model different parts of a memory hierarchy, from caches close to the processor to memory controllers that interface with memory models. These components work together to simulate memory access patterns, coherence protocols, and memory performance.

```mermaid
graph TD
    subgraph "Memory Hierarchy Components"
        CACHE["Cache Controller<br/>(Cache)"]
        DIRCTR["Directory Controller<br/>(DirectoryController)"]
        MEMCTR["Memory Controller<br/>(MemController)"]
        SCRATCH["Scratchpad<br/>(Scratchpad)"]
        MTSHIM["Multi-Thread L1 Shim<br/>(MultiThreadL1)"]
    end

    subgraph "Communication Infrastructure"
        MEMLINK["MemLink<br/>(Direct Connection)"]
        MEMNIC["MemNIC<br/>(Network Connection)"]
    end

    subgraph "Memory Backend"
        BACKEND["Memory Backend<br/>(Various Implementations)"]
        CONVERTOR["Backend Convertor"]
    end

    CPU[/"CPU/Processor"/] --> MTSHIM
    MTSHIM --> CACHE
    CPU --> CACHE
    CACHE --> DIRCTR
    DIRCTR --> MEMCTR
    CPU --> SCRATCH
    SCRATCH --> MEMCTR
    
    CACHE -.-> MEMLINK
    DIRCTR -.-> MEMLINK
    MEMCTR -.-> MEMLINK
    SCRATCH -.-> MEMLINK
    
    CACHE -.-> MEMNIC
    DIRCTR -.-> MEMNIC
    MEMCTR -.-> MEMNIC
    SCRATCH -.-> MEMNIC
    
    MEMCTR --> CONVERTOR
    CONVERTOR --> BACKEND
```

Sources: [src/sst/elements/memHierarchy/cacheController.h:41-119](), [src/sst/elements/memHierarchy/directoryController.h:44-85](), [src/sst/elements/memHierarchy/memoryController.h:35-85](), [src/sst/elements/memHierarchy/scratchpad.h:38-79](), [src/sst/elements/memHierarchy/multithreadL1Shim.h:36-53]()

## Memory Controller

The Memory Controller (`MemController`) serves as the interface between the memory hierarchy and the actual memory backend models. It handles memory requests from caches or directory controllers and forwards them to the appropriate memory backend.

### Memory Controller Architecture

```mermaid
graph TD
    subgraph "Memory Controller"
        MCTRL["MemController"]
        BKCONV["MemBackendConvertor"]
        HANDLER["Custom Command Handler<br/>(Optional)"]
        BACKING["Backing Store<br/>(malloc/mmap)"]
    end
    
    subgraph "Memory Backend"
        BACKEND["Memory Backend<br/>(Various Implementations)"]
    end
    
    subgraph "Communication"
        LINK["MemLinkBase<br/>(highlink)"]
    end
    
    LINK --> |"MemEvents"| MCTRL
    MCTRL --> |"handleEvent()"| BKCONV
    BKCONV --> |"access()"| BACKEND
    BACKEND --> |"handleMemResponse()"| MCTRL
    MCTRL --> |"Optional"| HANDLER
    MCTRL <--> |"read/write"| BACKING
```

Sources: [src/sst/elements/memHierarchy/memoryController.h:35-85](), [src/sst/elements/memHierarchy/memoryController.cc:47-185]()

### Key Features of Memory Controller

1. **Memory Request Handling**: Processes memory requests (reads, writes, flushes) from higher-level components
2. **Backing Store**: Provides optional backing store for memory contents using malloc or mmap
3. **Address Translation**: Translates global addresses to local memory addresses
4. **Custom Command Support**: Supports custom memory commands through extensible handlers

### Memory Controller Configuration

The Memory Controller requires several key parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `backend.mem_size` | Size of physical memory with units (e.g., "8GiB") | Required |
| `clock` | Clock frequency of controller | Required |
| `addr_range_start` | Lowest address handled by this memory | 0 |
| `addr_range_end` | Highest address handled by this memory | uint64_t-1 |
| `interleave_size` | Size of interleaved chunks | "0B" |
| `interleave_step` | Distance between interleaved chunks | "0B" |
| `backing` | Type of backing store (none, malloc, mmap) | "mmap" |

Sources: [src/sst/elements/memHierarchy/memoryController.h:41-63](), [src/sst/elements/memHierarchy/memoryController.cc:48-366]()

### Memory Controller Operation

The Memory Controller operates by:

1. Receiving memory events through its link interface
2. Processing events based on their command type (GetS, GetX, PutM, etc.)
3. Forwarding requests to the memory backend through the backend convertor
4. Receiving responses from the backend and forwarding them back up the hierarchy
5. Managing the backing store for memory contents if enabled

```mermaid
sequenceDiagram
    participant Cache as "Cache/Directory"
    participant MC as "Memory Controller"
    participant Conv as "Backend Convertor"
    participant Backend as "Memory Backend"
    
    Cache->>MC: MemEvent (GetS/GetX/Write)
    MC->>Conv: handleMemEvent()
    Conv->>Backend: access()
    Backend-->>Conv: response
    Conv-->>MC: handleMemResponse()
    MC-->>Cache: MemEvent Response
```

Sources: [src/sst/elements/memHierarchy/memoryController.cc:369-494](), [src/sst/elements/memHierarchy/memoryController.cc:541-600]()

## Directory Controller

The Directory Controller (`DirectoryController`) manages cache coherence by tracking which caches have copies of memory blocks. It serves as an intermediary between caches and memory, ensuring data consistency across multiple caches.

### Directory Controller Architecture

```mermaid
graph TD
    subgraph "Directory Controller"
        DIRCTR["DirectoryController"]
        MSHR["MSHR<br/>(Miss Status Holding Register)"]
        DIRCACHE["Directory Cache<br/>(Cached Directory Entries)"]
        DIRENTRY["Directory Entries<br/>(Owner/Sharers Tracking)"]
    end
    
    subgraph "Communication"
        LINKUP["MemLinkBase<br/>(highlink)"]
        LINKDOWN["MemLinkBase<br/>(lowlink)"]
    end
    
    LINKUP --> |"Cache Requests"| DIRCTR
    DIRCTR --> |"Memory Requests"| LINKDOWN
    LINKDOWN --> |"Memory Responses"| DIRCTR
    DIRCTR --> |"Cache Commands"| LINKUP
    DIRCTR <--> MSHR
    DIRCTR <--> DIRCACHE
    DIRCACHE <--> DIRENTRY
```

Sources: [src/sst/elements/memHierarchy/directoryController.h:44-85](), [src/sst/elements/memHierarchy/directoryController.cc:31-364]()

### Key Features of Directory Controller

1. **Coherence Protocol Support**: Implements MSI or MESI coherence protocols
2. **Directory Cache**: Caches directory entries to improve performance
3. **MSHR Management**: Tracks outstanding requests and dependencies
4. **Address Interleaving**: Supports address interleaving for distributed directories

### Directory Controller Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| `clock` | Clock rate of controller | "1GHz" |
| `entry_cache_size` | Size of directory entry cache | 0 |
| `coherence_protocol` | Coherence protocol (MESI, MSI) | "MESI" |
| `mshr_num_entries` | Number of MSHR entries | -1 (unlimited) |
| `addr_range_start` | Lowest address handled by this directory | 0 |
| `addr_range_end` | Highest address handled by this directory | uint64_t-1 |
| `interleave_size` | Size of interleaved chunks | "0B" |
| `interleave_step` | Distance between interleaved chunks | "0B" |

Sources: [src/sst/elements/memHierarchy/directoryController.h:50-72](), [src/sst/elements/memHierarchy/directoryController.cc:31-364]()

### Directory Controller Operation

The Directory Controller processes various types of memory events:

1. **Read Requests (GetS)**: Tracks sharers and forwards requests to memory if needed
2. **Write Requests (GetX)**: Invalidates other copies and grants exclusive access
3. **Replacements (PutM/PutS/PutE)**: Updates directory state when caches evict blocks
4. **Invalidations**: Manages invalidation of cache blocks for coherence

```mermaid
sequenceDiagram
    participant Cache1 as "Cache 1"
    participant Cache2 as "Cache 2"
    participant Dir as "Directory Controller"
    participant Mem as "Memory Controller"
    
    Cache1->>Dir: GetS (Read Request)
    Dir->>Mem: GetS (if not cached)
    Mem-->>Dir: GetSResp
    Dir-->>Cache1: GetSResp
    
    Cache2->>Dir: GetX (Write Request)
    Dir->>Cache1: Inv (Invalidate)
    Cache1-->>Dir: AckInv
    Dir-->>Cache2: GetXResp
```

Sources: [src/sst/elements/memHierarchy/directoryController.cc:475-595]()

## Cache Controller

The Cache Controller (`Cache`) implements a cache memory that stores recently accessed data to reduce memory access latency. It supports various coherence protocols and can be configured as different levels in the memory hierarchy (L1, L2, L3, etc.).

### Cache Controller Architecture

```mermaid
graph TD
    subgraph "Cache Controller"
        CACHE["Cache"]
        COHMGR["Coherence Manager<br/>(Protocol Implementation)"]
        MSHR["MSHR<br/>(Miss Status Holding Register)"]
        CACHEARR["Cache Array<br/>(Data Storage)"]
        REPL["Replacement Policy"]
        PREFETCH["Prefetcher<br/>(Optional)"]
    end
    
    subgraph "Communication"
        LINKUP["MemLinkBase<br/>(highlink)"]
        LINKDOWN["MemLinkBase<br/>(lowlink)"]
    end
    
    LINKUP --> |"CPU Requests"| CACHE
    CACHE --> |"handleEvent()"| COHMGR
    COHMGR <--> MSHR
    COHMGR <--> CACHEARR
    CACHEARR <--> REPL
    COHMGR --> |"Miss Requests"| LINKDOWN
    LINKDOWN --> |"Responses"| COHMGR
    COHMGR --> |"Responses"| LINKUP
    PREFETCH -.-> |"Optional"| COHMGR
```

Sources: [src/sst/elements/memHierarchy/cacheController.h:49-119](), [src/sst/elements/memHierarchy/cacheFactory.cc:31-95]()

### Key Features of Cache Controller

1. **Flexible Configuration**: Configurable as any level in the cache hierarchy
2. **Coherence Protocols**: Supports MESI, MSI, or non-coherent operation
3. **Inclusivity Options**: Supports inclusive, non-inclusive, and non-inclusive with directory caches
4. **Prefetching**: Optional prefetching support
5. **Replacement Policies**: Various replacement policies (LRU, LFU, etc.)
6. **Banking**: Support for multiple banks to increase throughput

### Cache Controller Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| `cache_frequency` | Clock frequency | Required |
| `cache_size` | Cache size with units | Required |
| `associativity` | Associativity of the cache | Required |
| `access_latency_cycles` | Latency to access cache data | Required |
| `cache_line_size` | Size of a cache line in bytes | 64 |
| `coherence_protocol` | Coherence protocol (MESI, MSI, NONE) | "MESI" |
| `cache_type` | Cache type (inclusive, noninclusive, noninclusive_with_directory) | "inclusive" |
| `L1` | Whether this cache is an L1 | false |
| `mshr_num_entries` | Number of MSHR entries | -1 |
| `replacement_policy` | Cache replacement policy | "lru" |

Sources: [src/sst/elements/memHierarchy/cacheController.h:54-117](), [src/sst/elements/memHierarchy/cacheFactory.cc:98-216]()

### Cache Controller Operation

The Cache Controller processes memory events through its coherence manager:

1. **Read Requests (GetS)**: Checks cache for data, issues miss request if needed
2. **Write Requests (GetX)**: Checks cache for data, ensures exclusive access
3. **Replacements**: Handles evictions and writebacks
4. **Coherence Messages**: Processes invalidations, fetch requests, etc.

```mermaid
sequenceDiagram
    participant CPU as "CPU/Upper Level"
    participant Cache as "Cache Controller"
    participant Lower as "Lower Level Cache/Memory"
    
    CPU->>Cache: GetS (Read Request)
    alt Cache Hit
        Cache-->>CPU: GetSResp (Data)
    else Cache Miss
        Cache->>Lower: GetS
        Lower-->>Cache: GetSResp (Data)
        Cache-->>CPU: GetSResp (Data)
    end
    
    CPU->>Cache: GetX (Write Request)
    alt Cache Hit (Exclusive)
        Cache-->>CPU: GetXResp
    else Cache Hit (Shared)
        Cache->>Lower: Upgrade Request
        Lower-->>Cache: Upgrade Response
        Cache-->>CPU: GetXResp
    else Cache Miss
        Cache->>Lower: GetX
        Lower-->>Cache: GetXResp
        Cache-->>CPU: GetXResp
    end
```

Sources: [src/sst/elements/memHierarchy/cacheController.cc:40-208](), [src/sst/elements/memHierarchy/cacheController.cc:231-374]()

## Scratchpad

The Scratchpad (`Scratchpad`) component simulates a software-managed memory that provides high-bandwidth, low-latency access to data. Unlike caches, scratchpads are explicitly managed by software.

### Scratchpad Architecture

```mermaid
graph TD
    subgraph "Scratchpad"
        SCRATCH["Scratchpad"]
        BACKEND["Scratch Backend Convertor"]
        BACKING["Backing Store<br/>(malloc/mmap)"]
    end
    
    subgraph "Communication"
        LINKUP["MemLinkBase<br/>(highlink)"]
        LINKDOWN["MemLinkBase<br/>(lowlink)"]
    end
    
    LINKUP --> |"CPU Requests"| SCRATCH
    SCRATCH --> |"Remote Memory Requests"| LINKDOWN
    LINKDOWN --> |"Remote Memory Responses"| SCRATCH
    SCRATCH --> |"Responses"| LINKUP
    SCRATCH <--> BACKEND
    SCRATCH <--> BACKING
```

Sources: [src/sst/elements/memHierarchy/scratchpad.h:38-79](), [src/sst/elements/memHierarchy/scratchpad.cc:35-176]()

### Key Features of Scratchpad

1. **Explicit Management**: Software-controlled memory space
2. **Local and Remote Operations**: Supports both local scratchpad access and remote memory access
3. **Data Movement**: Supports explicit data movement between scratchpad and main memory
4. **Backing Store**: Optional backing store for memory contents

### Scratchpad Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| `clock` | Clock frequency | Required |
| `size` | Size of the scratchpad in bytes | Required |
| `scratch_line_size` | Number of bytes in a scratch line | "64B" |
| `memory_line_size` | Number of bytes in a remote memory line | "64B" |
| `backing` | Type of backing store (none, malloc, mmap) | "malloc" |
| `memory_addr_offset` | Offset for remote memory addresses | size |
| `response_per_cycle` | Maximum responses per cycle | 0 (unlimited) |

Sources: [src/sst/elements/memHierarchy/scratchpad.h:44-55](), [src/sst/elements/memHierarchy/scratchpad.cc:61-176]()

### Scratchpad Operation

The Scratchpad supports several types of operations:

1. **Scratch Read/Write**: Direct access to the scratchpad memory
2. **Remote Read/Write**: Access to remote memory through the memory hierarchy
3. **Scratch Get/Put**: Copy data between scratchpad and remote memory

```mermaid
sequenceDiagram
    participant CPU as "CPU"
    participant Scratch as "Scratchpad"
    participant Mem as "Memory"
    
    CPU->>Scratch: Scratch Read
    Scratch-->>CPU: Read Response
    
    CPU->>Scratch: Scratch Write
    Scratch-->>CPU: Write Acknowledgement
    
    CPU->>Scratch: Remote Read
    Scratch->>Mem: Memory Read
    Mem-->>Scratch: Memory Response
    Scratch-->>CPU: Read Response
    
    CPU->>Scratch: Scratch Get (Copy to Scratch)
    Scratch->>Mem: Memory Read
    Mem-->>Scratch: Memory Response
    Scratch-->>CPU: Get Acknowledgement
    
    CPU->>Scratch: Scratch Put (Copy to Memory)
    Scratch->>Mem: Memory Write
    Mem-->>Scratch: Write Acknowledgement
    Scratch-->>CPU: Put Acknowledgement
```

Sources: [src/sst/elements/memHierarchy/scratchpad.cc:35-59]()

## Multi-Thread L1 Shim

The Multi-Thread L1 Shim (`MultiThreadL1`) is a component that allows multiple CPU threads to share a single L1 cache, simulating hardware multithreading.

### Multi-Thread L1 Shim Architecture

```mermaid
graph TD
    subgraph "Multi-Thread L1 Shim"
        MTSHIM["MultiThreadL1"]
        REQQ["Request Queue"]
        RESPQ["Response Queue"]
        REQMAP["Thread Request Map"]
    end
    
    CPU1["CPU Thread 0"] --> |"Requests"| MTSHIM
    CPU2["CPU Thread 1"] --> |"Requests"| MTSHIM
    CPU3["CPU Thread N"] --> |"Requests"| MTSHIM
    
    MTSHIM --> |"Responses"| CPU1
    MTSHIM --> |"Responses"| CPU2
    MTSHIM --> |"Responses"| CPU3
    
    MTSHIM <--> |"Requests/Responses"| L1["L1 Cache"]
    
    MTSHIM <--> REQQ
    MTSHIM <--> RESPQ
    MTSHIM <--> REQMAP
```

Sources: [src/sst/elements/memHierarchy/multithreadL1Shim.h:36-53](), [src/sst/elements/memHierarchy/multithreadL1Shim.cc:27-65]()

### Key Features of Multi-Thread L1 Shim

1. **Thread Multiplexing**: Routes requests from multiple CPU threads to a single L1 cache
2. **Request Tracking**: Tracks which thread each request came from to route responses correctly
3. **Throughput Control**: Can limit the number of requests and responses per cycle

### Multi-Thread L1 Shim Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| `clock` | Clock frequency | "1GHz" |
| `requests_per_cycle` | Maximum requests to forward per cycle | 0 (unlimited) |
| `responses_per_cycle` | Maximum responses to forward per cycle | 0 (unlimited) |

Sources: [src/sst/elements/memHierarchy/multithreadL1Shim.h:42-48](), [src/sst/elements/memHierarchy/multithreadL1Shim.cc:69-70]()

### Multi-Thread L1 Shim Operation

The Multi-Thread L1 Shim operates by:

1. Receiving requests from multiple CPU threads
2. Forwarding requests to the L1 cache
3. Receiving responses from the L1 cache
4. Routing responses back to the appropriate CPU thread

```mermaid
sequenceDiagram
    participant CPU0 as "CPU Thread 0"
    participant CPU1 as "CPU Thread 1"
    participant Shim as "Multi-Thread L1 Shim"
    participant L1 as "L1 Cache"
    
    CPU0->>Shim: Memory Request
    Shim->>Shim: Record Thread ID
    Shim->>L1: Forward Request
    
    CPU1->>Shim: Memory Request
    Shim->>Shim: Record Thread ID
    Shim->>L1: Forward Request
    
    L1-->>Shim: Response
    Shim->>Shim: Look up Thread ID
    Shim-->>CPU0: Route Response
    
    L1-->>Shim: Response
    Shim->>Shim: Look up Thread ID
    Shim-->>CPU1: Route Response
```

Sources: [src/sst/elements/memHierarchy/multithreadL1Shim.cc:84-135]()

## Communication Infrastructure

Memory hierarchy components communicate with each other through a set of link interfaces that handle the routing and delivery of memory events.

### MemLink and MemNIC

Two primary link types are used for communication:

1. **MemLink**: Direct connection between components
2. **MemNIC**: Network-based connection using SST's network infrastructure

```mermaid
graph TD
    subgraph "Communication Classes"
        MLB["MemLinkBase<br/>(Abstract Base Class)"]
        ML["MemLink<br/>(Direct Connection)"]
        MNIC["MemNIC<br/>(Network Connection)"]
        MNICF["MemNICFour<br/>(Split Network)"]
    end
    
    MLB --> ML
    MLB --> MNIC
    MNIC --> MNICF
    
    subgraph "Memory Components"
        CACHE["Cache"]
        DIRCTR["Directory Controller"]
        MEMCTR["Memory Controller"]
        SCRATCH["Scratchpad"]
    end
    
    ML <-.-> CACHE
    ML <-.-> DIRCTR
    ML <-.-> MEMCTR
    ML <-.-> SCRATCH
    
    MNIC <-.-> CACHE
    MNIC <-.-> DIRCTR
    MNIC <-.-> MEMCTR
    MNIC <-.-> SCRATCH
```

Sources: [src/sst/elements/memHierarchy/memLinkBase.h:41-210](), [src/sst/elements/memHierarchy/memLink.h:42-149](), [src/sst/elements/memHierarchy/memNIC.h:47-116]()

### Key Features of Communication Infrastructure

1. **Address-Based Routing**: Routes memory events based on address ranges
2. **Region Management**: Manages memory regions for interleaved addressing
3. **Event Translation**: Translates memory events to network events and back
4. **Initialization**: Handles component discovery and initialization

Sources: [src/sst/elements/memHierarchy/memLink.cc:22-41](), [src/sst/elements/memHierarchy/memNIC.cc:31-58]()

## Memory Event Types

The memory hierarchy components communicate using various types of memory events:

| Event Type | Description | Used For |
|------------|-------------|----------|
| `GetS` | Get Shared | Read requests |
| `GetX` | Get Exclusive | Write requests |
| `GetSX` | Get Shared Exclusive | Read-modify-write |
| `PutM` | Put Modified | Writeback of modified data |
| `PutS` | Put Shared | Eviction of shared data |
| `PutE` | Put Exclusive | Eviction of exclusive data |
| `Inv` | Invalidate | Invalidation requests |
| `FetchInv` | Fetch and Invalidate | Request data and invalidate |
| `FetchInvX` | Fetch and Invalidate Exclusive | Downgrade exclusive to shared |
| `FlushLine` | Flush Line | Flush cache line to memory |
| `FlushLineInv` | Flush Line and Invalidate | Flush and invalidate cache line |

Sources: [src/sst/elements/memHierarchy/cacheController.cc:271-361](), [src/sst/elements/memHierarchy/directoryController.cc:513-582]()

## Conclusion

The memory controllers and cache systems in SST-Elements' memHierarchy library provide a flexible and configurable framework for simulating memory hierarchies. These components can be combined in various ways to model different memory system architectures, from simple single-level caches to complex multi-level hierarchies with coherence protocols.

The modular design allows for easy extension and customization, enabling researchers to explore a wide range of memory system designs and evaluate their performance characteristics.

---

# Page: Memory Backend Systems and Interfaces

# Memory Backend Systems and Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sst/elements/memHierarchy/Makefile.am](src/sst/elements/memHierarchy/Makefile.am)
- [src/sst/elements/memHierarchy/membackend/backing.h](src/sst/elements/memHierarchy/membackend/backing.h)
- [src/sst/elements/memHierarchy/membackend/memBackend.h](src/sst/elements/memHierarchy/membackend/memBackend.h)
- [src/sst/elements/memHierarchy/membackend/memBackendConvertor.cc](src/sst/elements/memHierarchy/membackend/memBackendConvertor.cc)
- [src/sst/elements/memHierarchy/membackend/memBackendConvertor.h](src/sst/elements/memHierarchy/membackend/memBackendConvertor.h)
- [src/sst/elements/memHierarchy/membackend/simpleMemBackend.h](src/sst/elements/memHierarchy/membackend/simpleMemBackend.h)
- [src/sst/elements/memHierarchy/membackend/simpleMemBackendConvertor.cc](src/sst/elements/memHierarchy/membackend/simpleMemBackendConvertor.cc)
- [src/sst/elements/memHierarchy/membackend/simpleMemBackendConvertor.h](src/sst/elements/memHierarchy/membackend/simpleMemBackendConvertor.h)
- [src/sst/elements/memHierarchy/standardInterface.cc](src/sst/elements/memHierarchy/standardInterface.cc)
- [src/sst/elements/memHierarchy/standardInterface.h](src/sst/elements/memHierarchy/standardInterface.h)
- [src/sst/elements/memHierarchy/testcpu/standardCPU.cc](src/sst/elements/memHierarchy/testcpu/standardCPU.cc)
- [src/sst/elements/memHierarchy/testcpu/standardCPU.h](src/sst/elements/memHierarchy/testcpu/standardCPU.h)

</details>



This document describes the memory backend systems and interfaces in SST's memHierarchy component. Memory backends provide timing models for memory accesses and serve as the final destination for memory requests in the memory hierarchy. This page focuses on the backend architecture, available backend implementations, and the interfaces used to connect memory controllers to these backends.

For information about memory controllers and cache systems, see [Memory Controllers and Cache Systems](#3.1).

## Memory Backend Architecture Overview

The memory backend system in memHierarchy is designed with a layered architecture that separates the memory controller logic from the specific memory timing models. This separation allows for modular development and easy integration of different memory models.

```mermaid
graph TD
    subgraph "Memory Controller Layer"
        MC["MemoryController"]
        CMC["CoherentMemoryController"]
    end

    subgraph "Convertor Layer"
        MBC["MemBackendConvertor"]
        SMBC["SimpleMemBackendConvertor"]
        FMBC["FlagMemBackendConvertor"]
        EMBC["ExtMemBackendConvertor"]
    end

    subgraph "Backend Layer"
        MB["MemBackend"]
        SMB["SimpleMemBackend"]
        FMB["FlagMemBackend"]
        EMB["ExtMemBackend"]
    end

    subgraph "Specific Backend Implementations"
        SIMPLE["SimpleMemory"]
        TIMING["TimingDRAM"]
        DRAMSIM["DRAMSim"]
        VAULT["VaultSim"]
        RAMULATOR["Ramulator"]
    end

    subgraph "Backing Store"
        BACKING["Backing"]
        MALLOC["BackingMalloc"]
        MMAP["BackingMMAP"]
    end

    MC --> MBC
    CMC --> MBC
    
    MBC --> MB
    SMBC --> SMB
    FMBC --> FMB
    EMBC --> EMB
    
    SMB --> SIMPLE
    SMB --> TIMING
    SMB --> DRAMSIM
    SMB --> VAULT
    SMB --> RAMULATOR
    
    MB --> BACKING
    BACKING --> MALLOC
    BACKING --> MMAP
```

Sources:
- [src/sst/elements/memHierarchy/Makefile.am:26-60]()
- [src/sst/elements/memHierarchy/membackend/memBackend.h:39-125]()
- [src/sst/elements/memHierarchy/membackend/backing.h:30-471]()

## Memory Backend Interface Hierarchy

The memory backend system uses a class hierarchy to define different types of backends with varying capabilities. The base class `MemBackend` defines the common interface, while specialized subclasses add functionality for different types of memory models.

```mermaid
classDiagram
    class MemBackend {
        +setup()
        +finish()
        +clock(cycle)
        +getMemSize()
        +getRequestWidth()
        +getMaxReqPerCycle()
        +isClocked()
        +issueCustomRequest()
        +getBackendConvertorType()
    }
    
    class SimpleMemBackend {
        +issueRequest(reqId, addr, isWrite, numBytes)
        +handleMemResponse(reqId)
        +setResponseHandler(func)
    }
    
    class FlagMemBackend {
        +issueRequest(reqId, addr, isWrite, flags, numBytes)
        +handleMemResponse(reqId, flags)
        +setResponseHandler(func)
    }
    
    class ExtMemBackend {
        +issueRequest(reqId, addr, isWrite, ins, flags, numBytes)
        +issueCustomRequest(reqId, customData)
        +handleMemResponse(reqId, flags)
        +setResponseHandler(func)
    }
    
    MemBackend <|-- SimpleMemBackend
    MemBackend <|-- FlagMemBackend
    MemBackend <|-- ExtMemBackend
```

Sources:
- [src/sst/elements/memHierarchy/membackend/memBackend.h:39-204]()

## Backend Convertors

Backend convertors serve as adapters between memory controllers and memory backends. They translate memory requests from the controller into a format that the backend can process, and handle responses from the backend back to the controller.

```mermaid
classDiagram
    class MemBackendConvertor {
        -MemBackend* m_backend
        -std::deque<BaseReq*> m_requestQueue
        -std::map<uint32_t,BaseReq*> m_pendingRequests
        +handleMemEvent(MemEvent*)
        +handleCustomEvent(CustomData*, id_type, string)
        +clock(cycle)
        +turnClockOff()
        +turnClockOn(cycle)
        +doResponse(reqId, flags)
        +sendResponse(id, flags)
        #issue(BaseReq*)*
    }
    
    class SimpleMemBackendConvertor {
        +issue(BaseReq*)
        +handleMemResponse(reqId)
    }
    
    class FlagMemBackendConvertor {
        +issue(BaseReq*)
        +handleMemResponse(reqId, flags)
    }
    
    class ExtMemBackendConvertor {
        +issue(BaseReq*)
        +handleMemResponse(reqId, flags)
    }
    
    MemBackendConvertor <|-- SimpleMemBackendConvertor
    MemBackendConvertor <|-- FlagMemBackendConvertor
    MemBackendConvertor <|-- ExtMemBackendConvertor
    
    class BaseReq {
        +id()
        +decrement()
        +increment(bytes)
        +isDone()
        +issueDone()
        +getString()
        +isMemEv()
        +isCustCmd()
        +getRqstr()
    }
    
    class MemReq {
        -MemEvent* m_event
        -uint32_t m_offset
        -uint32_t m_numReq
        +baseAddr()
        +addr()
        +processed()
        +id()
        +getMemEvent()
        +isWrite()
        +size()
        +increment(bytes)
        +decrement()
        +issueDone()
        +isDone()
    }
    
    class CustomReq {
        -CustomData* m_info
        -std::string m_rqstr
        -Event::id_type m_evId
        +getInfo()
        +getRqstr()
        +getEvId()
    }
    
    BaseReq <|-- MemReq
    BaseReq <|-- CustomReq
    
    MemBackendConvertor --> BaseReq : manages
```

Sources:
- [src/sst/elements/memHierarchy/membackend/memBackendConvertor.h:37-356]()
- [src/sst/elements/memHierarchy/membackend/memBackendConvertor.cc:33-287]()
- [src/sst/elements/memHierarchy/membackend/simpleMemBackendConvertor.h:26-54]()
- [src/sst/elements/memHierarchy/membackend/simpleMemBackendConvertor.cc:27-51]()

## Request Flow Through the Backend System

The following diagram illustrates how memory requests flow through the backend system, from the memory controller to the backend and back.

```mermaid
sequenceDiagram
    participant MC as MemoryController
    participant MBC as MemBackendConvertor
    participant MB as MemBackend
    participant BS as Backing Store
    
    MC->>MBC: handleMemEvent(MemEvent*)
    Note over MBC: Create MemReq object
    MBC->>MBC: setupMemReq(MemEvent*)
    MBC->>MBC: Add to m_requestQueue
    
    loop Clock cycle
        MC->>MBC: clock(cycle)
        MBC->>MBC: Process m_requestQueue
        
        loop For each request in queue
            MBC->>MBC: issue(BaseReq*)
            MBC->>MB: issueRequest(reqId, addr, isWrite, numBytes)
            MB-->>MBC: Return success/failure
            
            alt Request accepted
                MBC->>MBC: req->increment(m_backendRequestWidth)
                Note over MBC: If request fully issued, remove from queue
            else Request rejected
                Note over MBC: Keep in queue for next cycle
            end
        end
        
        alt Backend is clocked
            MBC->>MB: clock(cycle)
            MB->>BS: Access backing store
            MB-->>MBC: handleMemResponse(reqId)
        end
    end
    
    MB->>MBC: handleMemResponse(reqId)
    MBC->>MBC: doResponse(reqId)
    MBC->>MBC: req->decrement()
    
    alt Request complete
        MBC->>MC: sendResponse(id, flags)
    end
```

Sources:
- [src/sst/elements/memHierarchy/membackend/memBackendConvertor.cc:76-143]()
- [src/sst/elements/memHierarchy/membackend/memBackendConvertor.cc:163-226]()
- [src/sst/elements/memHierarchy/membackend/simpleMemBackendConvertor.cc:34-42]()

## Backing Store

The backing store provides actual storage for memory data in the simulation. It allows for reading and writing data at specific memory addresses, and can be implemented in different ways.

```mermaid
classDiagram
    class Backing {
        +set(addr, value)
        +set(addr, size, data)
        +get(addr)
        +get(addr, size, data)
        +printToFile(outfile)
        +printToScreen(addr_offset, addr_start, addr_interleave_size, addr_interleave_step)
    }
    
    class BackingMMAP {
        -uint8_t* buffer_
        -size_t size_
        -size_t offset_
        -std::string mmapfile_
        +set(addr, value)
        +set(addr, size, data)
        +get(addr)
        +get(addr, size, data)
        +printToFile(outfile)
        +printToScreen(addr_offset, addr_start, addr_interleave_size, addr_interleave_step)
    }
    
    class BackingMalloc {
        -std::map<Addr,uint8_t*> buffer_
        -unsigned int alloc_unit_
        -unsigned int shift_
        -bool init_
        +set(addr, value)
        +set(addr, size, data)
        +get(addr)
        +get(addr, size, data)
        +printToFile(outfile)
        +printToScreen(addr_offset, addr_start, addr_interleave_size, addr_interleave_step)
        -allocIfNeeded(bAddr)
    }
    
    Backing <|-- BackingMMAP
    Backing <|-- BackingMalloc
```

The backing store implementations provide two different approaches to memory storage:

1. **BackingMMAP**: Uses memory-mapped files to store data. This allows for persistence between simulation runs and can be useful for debugging.
   - Maps a file into memory using `mmap()`
   - Can initialize from an existing file
   - Provides direct access to memory through a contiguous buffer

2. **BackingMalloc**: Uses dynamically allocated memory to store data. This is more flexible but doesn't provide persistence.
   - Allocates memory chunks on-demand
   - Uses a map to track allocated chunks
   - More memory-efficient for sparse memory access patterns

Sources:
- [src/sst/elements/memHierarchy/membackend/backing.h:30-471]()

## StandardMem Interface

The StandardMem interface provides a standardized way for components to interact with the memory hierarchy. It translates between the component's memory requests and the internal MemEvent format used by memHierarchy.

```mermaid
classDiagram
    class StandardMem {
        +send(Request*)
        +poll()
        +sendUntimedData(Request*)
        +recvUntimedData()
        +getLineSize()
        +setMemoryMappedAddressRegion(start, size)
    }
    
    class StandardInterface {
        -MemLinkBase* link_
        -std::map<id_type, std::pair<Request*,Command>> requests_
        -std::map<id_t, MemEventBase*> responses_
        +send(Request*)
        +poll()
        +sendUntimedData(Request*)
        +recvUntimedData()
        +getLineSize()
        +setMemoryMappedAddressRegion(start, size)
        -receive(Event*)
    }
    
    StandardMem <|-- StandardInterface
    
    class MemEventConverter {
        +convert(Read*)
        +convert(Write*)
        +convert(FlushAddr*)
        +convert(FlushCache*)
        +convert(ReadLock*)
        +convert(WriteUnlock*)
        +convert(LoadLink*)
        +convert(StoreConditional*)
        +convert(MoveData*)
        +convert(CustomReq*)
    }
    
    StandardInterface --> MemEventConverter
```

The StandardInterface serves as a bridge between components that use the StandardMem interface and the memHierarchy system. It:

1. Converts StandardMem::Request objects to MemEvents
2. Tracks outstanding requests and matches responses to them
3. Handles special cases like noncacheable regions and MMIO

Sources:
- [src/sst/elements/memHierarchy/standardInterface.h:68-254]()
- [src/sst/elements/memHierarchy/standardInterface.cc:34-1000]()

## Available Memory Backend Models

memHierarchy provides several memory backend models with different levels of detail and performance characteristics:

| Backend | Description | Features |
|---------|-------------|----------|
| SimpleMemory | Basic constant-latency memory model | - Fixed access time<br>- No contention modeling<br>- Simplest model |
| SimpleDRAM | Simple DRAM timing model | - Basic row buffer modeling<br>- Configurable timing parameters<br>- Limited contention modeling |
| TimingDRAM | More detailed DRAM timing model | - Detailed timing parameters<br>- Row buffer management<br>- Bank conflicts<br>- Address mapping policies |
| DRAMSim | Integration with DRAMSim2 | - Cycle-accurate DRAM simulation<br>- Detailed power modeling<br>- Various DRAM configurations |
| DRAMSim3 | Integration with DRAMSim3 | - Improved cycle-accurate simulation<br>- Support for newer DRAM technologies<br>- Enhanced power modeling |
| Ramulator | Integration with Ramulator | - Support for many DRAM standards<br>- Extensible for new DRAM types<br>- Detailed timing model |
| VaultSim | HMC Vault simulation | - Models Hybrid Memory Cube vaults<br>- 3D stacked memory simulation |
| GoblinHMC | Integration with GoblinHMC | - Detailed HMC simulation<br>- Support for HMC protocols |
| CramSim | Integration with CramSim | - Detailed DDR4 simulation<br>- Support for various memory configurations |

Sources:
- [src/sst/elements/memHierarchy/Makefile.am:26-60]()
- [src/sst/elements/memHierarchy/Makefile.am:435-514]()
- [src/sst/elements/memHierarchy/membackend/simpleMemBackend.h:25-72]()

## Memory Backend Selection and Configuration

When configuring a memory system in SST, you need to select an appropriate backend model and configure it according to your simulation needs. The selection is done through the Python configuration file.

Here's an example of how to configure a memory controller with a SimpleMemory backend:

```python
# Example configuration (not actual code)
memory = sst.Component("memory", "memHierarchy.MemController")
memory.addParams({
    "clock" : "1GHz",
    "addr_range_start" : 0,
    "addr_range_end" : 512*1024*1024 - 1,
    "backing" : "malloc"
})

backend = memory.setSubComponent("backend", "memHierarchy.simpleMem")
backend.addParams({
    "access_time" : "100ns",
    "mem_size" : "512MiB"
})
```

The backend selection is determined by the subcomponent specified in the `setSubComponent` call. The available backend types are registered in the SST Element Library and can be found in the Makefile.am file.

Sources:
- [src/sst/elements/memHierarchy/Makefile.am:26-60]()
- [src/sst/elements/memHierarchy/Makefile.am:435-514]()
- [src/sst/elements/memHierarchy/testcpu/standardCPU.cc:121-125]()

## Testing Memory Backends

memHierarchy includes a standardCPU component that can be used to test memory backends. This component generates memory requests with configurable patterns and can be used to validate the behavior of different memory models.

```mermaid
graph TD
    subgraph "Test Components"
        SCPU["standardCPU"]
        TCPU["trivialCPU"]
        STCPU["streamCPU"]
    end
    
    subgraph "Memory Interface"
        SI["StandardInterface"]
    end
    
    subgraph "Memory Hierarchy"
        MC["MemoryController"]
        MBC["MemBackendConvertor"]
        MB["MemBackend"]
    end
    
    SCPU --> SI
    TCPU --> SI
    STCPU --> SI
    
    SI --> MC
    MC --> MBC
    MBC --> MB
```

The standardCPU component:
- Generates read, write, and other memory operations
- Configurable operation mix (read_freq, write_freq, etc.)
- Tracks statistics about memory operations
- Can test different memory access patterns

Sources:
- [src/sst/elements/memHierarchy/testcpu/standardCPU.h:41-157]()
- [src/sst/elements/memHierarchy/testcpu/standardCPU.cc:30-482]()

## Integration with External Memory Simulators

memHierarchy can integrate with external memory simulators through specialized backends. These backends act as bridges between SST and the external simulator, translating SST's memory requests into a format the external simulator understands and vice versa.

The integration is typically done through one of two approaches:

1. **Linked Library Integration**: The external simulator is compiled as a library and linked with SST. This approach is used for DRAMSim, DRAMSim3, and Ramulator.

2. **API Integration**: A custom backend implements the API of the external simulator. This approach is used for VaultSim and GoblinHMC.

The Makefile.am file contains conditional compilation sections for each supported external simulator, which are enabled based on the configuration options provided during SST's build process.

Sources:
- [src/sst/elements/memHierarchy/Makefile.am:435-514]()
- [src/sst/elements/memHierarchy/Makefile.am:529-538]()

## Summary

The memory backend system in memHierarchy provides a flexible and extensible framework for modeling memory systems with different levels of detail. The key components of this system are:

1. **Memory Backends**: Implement specific memory timing models
2. **Backend Convertors**: Translate between memory controllers and backends
3. **Backing Store**: Provides storage for memory data
4. **StandardMem Interface**: Provides a standardized way for components to interact with memory

By selecting an appropriate backend and configuring it correctly, users can model a wide range of memory systems, from simple constant-latency models to detailed DRAM simulations.

---

# Page: Network and Communication Elements

# Network and Communication Elements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sst/elements/ember/pyember.py](src/sst/elements/ember/pyember.py)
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
- [src/sst/elements/kingsley/tests/noc_mesh_32_test.py](src/sst/elements/kingsley/tests/noc_mesh_32_test.py)
- [src/sst/elements/kingsley/tests/refFiles/test_kingsley_noc_mesh_32_test.out](src/sst/elements/kingsley/tests/refFiles/test_kingsley_noc_mesh_32_test.out)
- [src/sst/elements/merlin/Makefile.am](src/sst/elements/merlin/Makefile.am)
- [src/sst/elements/merlin/interfaces/pymerlin-interface.py](src/sst/elements/merlin/interfaces/pymerlin-interface.py)
- [src/sst/elements/merlin/merlin.cc](src/sst/elements/merlin/merlin.cc)
- [src/sst/elements/merlin/pymerlin-base.py](src/sst/elements/merlin/pymerlin-base.py)
- [src/sst/elements/merlin/pymerlin-endpoint.py](src/sst/elements/merlin/pymerlin-endpoint.py)
- [src/sst/elements/merlin/pymerlin.py](src/sst/elements/merlin/pymerlin.py)
- [src/sst/elements/merlin/test/bisection/bisection_test.h](src/sst/elements/merlin/test/bisection/bisection_test.h)
- [src/sst/elements/merlin/tests/dragon_128_test.py](src/sst/elements/merlin/tests/dragon_128_test.py)
- [src/sst/elements/merlin/tests/dragon_128_test_deferred.py](src/sst/elements/merlin/tests/dragon_128_test_deferred.py)
- [src/sst/elements/merlin/tests/hyperx_128_test.py](src/sst/elements/merlin/tests/hyperx_128_test.py)
- [src/sst/elements/merlin/tests/refFiles/test_merlin_dragon_128_test.out](src/sst/elements/merlin/tests/refFiles/test_merlin_dragon_128_test.out)
- [src/sst/elements/merlin/tests/refFiles/test_merlin_dragon_128_test_deferred.out](src/sst/elements/merlin/tests/refFiles/test_merlin_dragon_128_test_deferred.out)
- [src/sst/elements/merlin/tests/refFiles/test_merlin_hyperx_128_test.out](src/sst/elements/merlin/tests/refFiles/test_merlin_hyperx_128_test.out)
- [src/sst/elements/merlin/topology/dragonfly.cc](src/sst/elements/merlin/topology/dragonfly.cc)
- [src/sst/elements/merlin/topology/dragonfly.h](src/sst/elements/merlin/topology/dragonfly.h)
- [src/sst/elements/merlin/topology/fattree.cc](src/sst/elements/merlin/topology/fattree.cc)
- [src/sst/elements/merlin/topology/fattree.h](src/sst/elements/merlin/topology/fattree.h)
- [src/sst/elements/merlin/topology/hyperx.cc](src/sst/elements/merlin/topology/hyperx.cc)
- [src/sst/elements/merlin/topology/hyperx.h](src/sst/elements/merlin/topology/hyperx.h)
- [src/sst/elements/merlin/topology/mesh.cc](src/sst/elements/merlin/topology/mesh.cc)
- [src/sst/elements/merlin/topology/mesh.h](src/sst/elements/merlin/topology/mesh.h)
- [src/sst/elements/merlin/topology/pymerlin-topo-dragonfly.py](src/sst/elements/merlin/topology/pymerlin-topo-dragonfly.py)
- [src/sst/elements/merlin/topology/pymerlin-topo-fattree.py](src/sst/elements/merlin/topology/pymerlin-topo-fattree.py)
- [src/sst/elements/merlin/topology/pymerlin-topo-hyperx.py](src/sst/elements/merlin/topology/pymerlin-topo-hyperx.py)
- [src/sst/elements/merlin/topology/pymerlin-topo-mesh.py](src/sst/elements/merlin/topology/pymerlin-topo-mesh.py)
- [src/sst/elements/merlin/topology/singlerouter.cc](src/sst/elements/merlin/topology/singlerouter.cc)
- [src/sst/elements/merlin/topology/singlerouter.h](src/sst/elements/merlin/topology/singlerouter.h)
- [src/sst/elements/merlin/topology/torus.cc](src/sst/elements/merlin/topology/torus.cc)
- [src/sst/elements/merlin/topology/torus.h](src/sst/elements/merlin/topology/torus.h)

</details>



This document provides an overview of the network and communication elements in the SST (Structural Simulation Toolkit) framework, focusing on the components that enable network simulation and inter-component communication. It covers the Firefly network interface controller (NIC), Merlin network topologies, and the SHMEM communication API implementation.

## Overview of Network Architecture

The SST network simulation infrastructure consists of several key components that work together to model high-performance computing networks:

```mermaid
graph TB
    subgraph "Network Interface Components"
        NIC["Nic (Firefly)"]
        VNIC["VirtNic (Virtual NIC)"]
        SHMEM["Shmem (PGAS Operations)"]
    end

    subgraph "Network Fabric (Merlin)"
        ROUTER["Router"]
        LINK_CTRL["LinkControl Interface"]
        TOPOLOGIES["Network Topologies"]
    end

    subgraph "Communication Protocols"
        HADES["Hades SHMEM API"]
        SEND_RECV["Send/Receive Operations"]
        RMA["Remote Memory Access"]
    end

    NIC --> LINK_CTRL
    VNIC --> NIC
    HADES --> VNIC
    NIC --> SHMEM
    LINK_CTRL --> ROUTER
    ROUTER --> TOPOLOGIES
```

Sources: [src/sst/elements/firefly/nic.h:57-668](), [src/sst/elements/firefly/nicShmem.h:17-233](), [src/sst/elements/firefly/virtNic.h:17-32]()

## Firefly NIC Component

The Firefly NIC (Network Interface Controller) is the primary component that handles network communication in SST. It provides an interface between compute nodes and the network fabric.

### NIC Architecture

```mermaid
graph TB
    subgraph "Nic Component"
        CORE_LINKS["Core Links (to CPU)"]
        SEND_MACHINES["Send Machines"]
        RECV_MACHINES["Receive Machines"]
        LINK_CONTROL["Link Control"]
        SHMEM_ENGINE["Shmem Engine"]
        MEM_MODEL["Memory Model"]
    end

    subgraph "External Components"
        CPU["CPU Component"]
        NETWORK["Network (Merlin)"]
    end

    CPU --> CORE_LINKS
    CORE_LINKS --> SEND_MACHINES
    CORE_LINKS --> SHMEM_ENGINE
    SEND_MACHINES --> LINK_CONTROL
    LINK_CONTROL --> RECV_MACHINES
    LINK_CONTROL --> NETWORK
    RECV_MACHINES --> CORE_LINKS
    SHMEM_ENGINE --> SEND_MACHINES
    SEND_MACHINES --> MEM_MODEL
    RECV_MACHINES --> MEM_MODEL
```

Sources: [src/sst/elements/firefly/nic.cc:36-356](), [src/sst/elements/firefly/nic.h:57-668]()

The Nic class is the main component that implements the network interface. It handles:

- Communication with CPU cores through virtual NICs (vNics)
- Sending and receiving network packets
- SHMEM (Shared Memory) operations
- Memory operations with configurable latency

Key parameters for the NIC component include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| nid | Node ID on network | -1 |
| verboseLevel | Debug output verbosity | 0 |
| verboseMask | Debug output mask | -1 |
| numVNs | Number of virtual networks | 1 |
| num_vNics | Number of virtual NICs | 1 |
| txDelay_ns | Send delay in nanoseconds | 50 |
| rxMatchDelay_ns | Receive match delay in nanoseconds | 100 |
| hostReadDelay_ns | Host read delay in nanoseconds | 200 |
| numSendMachines | Number of send machines | 1 |
| numRecvNicUnits | Number of receive units | 1 |

Sources: [src/sst/elements/firefly/nic.h:69-126]()

### Send and Receive Machines

The NIC contains dedicated send and receive machines that handle network traffic:

```mermaid
graph TB
    subgraph "Send Machine"
        SEND_ENTRY["SendEntry"]
        IN_Q["InQ (DMA from host)"]
        OUT_Q["OutQ (to network)"]
    end

    subgraph "Receive Machine"
        RECV_CTX["RecvCtx (per vNic)"]
        STREAM_MAP["Stream Map"]
        RECV_ENTRY["RecvEntry"]
    end

    SEND_ENTRY --> IN_Q
    IN_Q --> OUT_Q
    OUT_Q --> NETWORK["Network"]
    
    NETWORK --> RECV_CTX
    RECV_CTX --> STREAM_MAP
    STREAM_MAP --> RECV_ENTRY
```

Sources: [src/sst/elements/firefly/nicSendMachine.h:19-233](), [src/sst/elements/firefly/nicSendMachine.cc:24-176](), [src/sst/elements/firefly/nicRecvMachine.h:17-229]()

The send and receive machines handle different types of traffic:
- **Send Machine**: Manages outgoing packets, handles DMA from host memory, and interfaces with the network
- **Receive Machine**: Processes incoming packets, matches them to posted receives, and delivers data to the appropriate virtual NIC

## SHMEM Implementation

The SHMEM (Shared Memory) implementation provides a PGAS (Partitioned Global Address Space) programming model for communication.

### SHMEM Architecture

```mermaid
graph TB
    subgraph "SHMEM Components"
        HADES_SHMEM["HadesSHMEM API"]
        NIC_SHMEM["Nic::Shmem Engine"]
        SHMEM_STREAM["ShmemStream"]
        SHMEM_SEND["ShmemSendEntry"]
    end

    subgraph "Operations"
        PUT["Put/Putv"]
        GET["Get/Getv"]
        ATOMIC["Atomic (Add/Fadd/Swap)"]
        WAIT["Wait Operations"]
        COLLECTIVE["Collective Operations"]
    end

    HADES_SHMEM --> NIC_SHMEM
    NIC_SHMEM --> SHMEM_SEND
    NIC_SHMEM --> SHMEM_STREAM
    
    PUT --> NIC_SHMEM
    GET --> NIC_SHMEM
    ATOMIC --> NIC_SHMEM
    WAIT --> NIC_SHMEM
    COLLECTIVE --> HADES_SHMEM
```

Sources: [src/sst/elements/firefly/nicShmem.h:17-233](), [src/sst/elements/firefly/nicShmem.cc:23-763](), [src/sst/elements/firefly/hadesSHMEM.h:48-500]()

The SHMEM implementation consists of:

1. **HadesSHMEM**: High-level SHMEM API implementation that interfaces with applications
2. **Nic::Shmem**: NIC-level implementation of SHMEM operations
3. **ShmemStream**: Handles incoming SHMEM operations
4. **ShmemSendEntry**: Manages outgoing SHMEM operations

### SHMEM Operations

SHMEM supports several types of operations:

| Operation Type | Description | Implementation |
|----------------|-------------|----------------|
| Put/Putv | Write data to remote memory | One-sided operation |
| Get/Getv | Read data from remote memory | One-sided operation |
| Atomic | Atomic operations (Add, Fadd, Swap, Cswap) | Atomic memory operations |
| Wait | Wait for memory value to change | Local polling operation |
| Collective | Barrier, Broadcast, Collect, etc. | Group synchronization |

Sources: [src/sst/elements/firefly/nicShmem.cc:183-233](), [src/sst/elements/firefly/hadesSHMEM.cc:492-613]()

## Network Communication Flow

The following diagram illustrates the flow of a network packet through the system:

```mermaid
sequenceDiagram
    participant App as Application
    participant VNIC as VirtNic
    participant NIC as Nic
    participant NET as Network
    participant RNIC as Remote Nic
    participant RVNIC as Remote VirtNic
    participant RApp as Remote Application

    App->>VNIC: Send Request
    VNIC->>NIC: NicCmdEvent
    NIC->>NIC: Create SendEntry
    NIC->>NIC: DMA from host memory
    NIC->>NET: FireflyNetworkEvent
    NET->>RNIC: FireflyNetworkEvent
    RNIC->>RNIC: Process in RecvMachine
    RNIC->>RNIC: Match to RecvEntry
    RNIC->>RVNIC: Notify completion
    RVNIC->>RApp: Deliver data
```

Sources: [src/sst/elements/firefly/nic.cc:399-424](), [src/sst/elements/firefly/nicSendMachine.cc:24-97](), [src/sst/elements/firefly/nicRecvMachine.cc:22-23]()

### Message Types

The NIC handles several types of messages:

1. **Standard Messages**: Point-to-point communication
2. **RDMA Messages**: Remote Direct Memory Access operations
3. **SHMEM Messages**: Shared memory operations

Each message type has its own header format and processing path through the NIC.

Sources: [src/sst/elements/firefly/nicEvents.h:50-59](), [src/sst/elements/firefly/nic.h:208-256]()

## Merlin Network Integration

The Firefly NIC integrates with the Merlin network simulation through the SimpleNetwork interface.

```mermaid
graph TB
    subgraph "Firefly NIC"
        LINK_SEND["LinkSendWidget"]
        LINK_RECV["LinkRecvWidget"]
        SIMPLE_NET["SimpleNetwork Interface"]
    end

    subgraph "Merlin Network"
        LINK_CONTROL["LinkControl"]
        ROUTER["Router"]
        TOPOLOGY["Network Topology"]
    end

    LINK_SEND --> SIMPLE_NET
    LINK_RECV --> SIMPLE_NET
    SIMPLE_NET --> LINK_CONTROL
    LINK_CONTROL --> ROUTER
    ROUTER --> TOPOLOGY
```

Sources: [src/sst/elements/firefly/nic.cc:144-167](), [src/sst/elements/firefly/nic.h:498-502](), [src/sst/elements/merlin/Makefile.am:70-73]()

### Network Topologies

Merlin provides several network topologies that can be used with the Firefly NIC:

| Topology | Description | File |
|----------|-------------|------|
| Torus | n-dimensional torus network | topology/torus.h |
| Mesh | n-dimensional mesh network | topology/mesh.h |
| Fat Tree | Fat tree network | topology/fattree.h |
| Dragonfly | Dragonfly network | topology/dragonfly.h |
| HyperX | HyperX network | topology/hyperx.h |
| PolarFly | PolarFly network | topology/polarfly.h |
| Single Router | Single router network | topology/singlerouter.h |

Sources: [src/sst/elements/merlin/Makefile.am:41-56](), [src/sst/elements/merlin/merlin.cc:68-90]()

## Python Configuration Interface

SST provides Python modules for configuring network simulations:

```mermaid
graph TB
    subgraph "Python Modules"
        PYMERLIN["pymerlin"]
        PYMERLIN_BASE["pymerlin-base"]
        PYMERLIN_ENDPOINT["pymerlin-endpoint"]
        PYMERLIN_ROUTER["pymerlin-router"]
        PYMERLIN_INTERFACE["pymerlin-interface"]
        PYMERLIN_TOPO["pymerlin-topo-*"]
    end

    subgraph "SST Components"
        NIC["Nic Component"]
        ROUTER["Router Component"]
        TOPOLOGY["Topology Component"]
    end

    PYMERLIN --> PYMERLIN_BASE
    PYMERLIN_BASE --> PYMERLIN_ENDPOINT
    PYMERLIN_BASE --> PYMERLIN_ROUTER
    PYMERLIN_BASE --> PYMERLIN_INTERFACE
    PYMERLIN_BASE --> PYMERLIN_TOPO
    
    PYMERLIN_ENDPOINT --> NIC
    PYMERLIN_ROUTER --> ROUTER
    PYMERLIN_TOPO --> TOPOLOGY
```

Sources: [src/sst/elements/merlin/merlin.cc:44-90](), [src/sst/elements/merlin/pymerlin.py:1-55](), [src/sst/elements/merlin/pymerlin-base.py:17-52]()

The Python interface allows users to:
- Configure network topologies
- Set up endpoints (NICs)
- Define traffic patterns
- Configure routers and links
- Create platform definitions for reuse

## Conclusion

The network and communication elements in SST provide a flexible framework for simulating high-performance computing networks. The Firefly NIC and Merlin network components work together to model various network topologies and communication patterns, while the SHMEM implementation provides a high-level programming model for communication.

For more information about specific CPU simulation elements, see [CPU Simulation Elements](#2).

For more information about memory hierarchy elements, see [Memory Hierarchy Elements](#3).

---

# Page: Firefly NIC and Communication System

# Firefly NIC and Communication System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sst/elements/firefly/ctrlMsg.cc](src/sst/elements/firefly/ctrlMsg.cc)
- [src/sst/elements/firefly/ctrlMsg.h](src/sst/elements/firefly/ctrlMsg.h)
- [src/sst/elements/firefly/ctrlMsgFunctors.h](src/sst/elements/firefly/ctrlMsgFunctors.h)
- [src/sst/elements/firefly/ctrlMsgMemory.h](src/sst/elements/firefly/ctrlMsgMemory.h)
- [src/sst/elements/firefly/ctrlMsgMemoryBase.h](src/sst/elements/firefly/ctrlMsgMemoryBase.h)
- [src/sst/elements/firefly/ctrlMsgProcessQueuesState.cc](src/sst/elements/firefly/ctrlMsgProcessQueuesState.cc)
- [src/sst/elements/firefly/ctrlMsgProcessQueuesState.h](src/sst/elements/firefly/ctrlMsgProcessQueuesState.h)
- [src/sst/elements/firefly/ctrlMsgTiming.h](src/sst/elements/firefly/ctrlMsgTiming.h)
- [src/sst/elements/firefly/ctrlMsgTimingBase.h](src/sst/elements/firefly/ctrlMsgTimingBase.h)
- [src/sst/elements/firefly/ctrlMsgWaitReq.h](src/sst/elements/firefly/ctrlMsgWaitReq.h)
- [src/sst/elements/firefly/funcSM/event.h](src/sst/elements/firefly/funcSM/event.h)
- [src/sst/elements/firefly/funcSM/init.h](src/sst/elements/firefly/funcSM/init.h)
- [src/sst/elements/firefly/functionSM.cc](src/sst/elements/firefly/functionSM.cc)
- [src/sst/elements/firefly/functionSM.h](src/sst/elements/firefly/functionSM.h)
- [src/sst/elements/firefly/hades.cc](src/sst/elements/firefly/hades.cc)
- [src/sst/elements/firefly/hades.h](src/sst/elements/firefly/hades.h)
- [src/sst/elements/firefly/hadesMP.cc](src/sst/elements/firefly/hadesMP.cc)
- [src/sst/elements/firefly/hadesMP.h](src/sst/elements/firefly/hadesMP.h)
- [src/sst/elements/firefly/hadesSHMEM.cc](src/sst/elements/firefly/hadesSHMEM.cc)
- [src/sst/elements/firefly/hadesSHMEM.h](src/sst/elements/firefly/hadesSHMEM.h)
- [src/sst/elements/firefly/libfirefly.cc](src/sst/elements/firefly/libfirefly.cc)
- [src/sst/elements/firefly/loopBack.cc](src/sst/elements/firefly/loopBack.cc)
- [src/sst/elements/firefly/loopBack.h](src/sst/elements/firefly/loopBack.h)
- [src/sst/elements/firefly/mem.h](src/sst/elements/firefly/mem.h)
- [src/sst/elements/firefly/memoryModel/busBridgeUnit.h](src/sst/elements/firefly/memoryModel/busBridgeUnit.h)
- [src/sst/elements/firefly/memoryModel/busWidget.h](src/sst/elements/firefly/memoryModel/busWidget.h)
- [src/sst/elements/firefly/memoryModel/cacheUnit.h](src/sst/elements/firefly/memoryModel/cacheUnit.h)
- [src/sst/elements/firefly/memoryModel/loadUnit.h](src/sst/elements/firefly/memoryModel/loadUnit.h)
- [src/sst/elements/firefly/memoryModel/memReq.h](src/sst/elements/firefly/memoryModel/memReq.h)
- [src/sst/elements/firefly/memoryModel/memUnit.h](src/sst/elements/firefly/memoryModel/memUnit.h)
- [src/sst/elements/firefly/memoryModel/muxUnit.h](src/sst/elements/firefly/memoryModel/muxUnit.h)
- [src/sst/elements/firefly/memoryModel/nicUnit.h](src/sst/elements/firefly/memoryModel/nicUnit.h)
- [src/sst/elements/firefly/memoryModel/sharedTlb.h](src/sst/elements/firefly/memoryModel/sharedTlb.h)
- [src/sst/elements/firefly/memoryModel/sharedTlbUnit.h](src/sst/elements/firefly/memoryModel/sharedTlbUnit.h)
- [src/sst/elements/firefly/memoryModel/simpleMemoryModel.h](src/sst/elements/firefly/memoryModel/simpleMemoryModel.h)
- [src/sst/elements/firefly/memoryModel/storeUnit.h](src/sst/elements/firefly/memoryModel/storeUnit.h)
- [src/sst/elements/firefly/memoryModel/thread.h](src/sst/elements/firefly/memoryModel/thread.h)
- [src/sst/elements/firefly/memoryModel/unit.h](src/sst/elements/firefly/memoryModel/unit.h)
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
- [src/sst/elements/firefly/nicTester.cc](src/sst/elements/firefly/nicTester.cc)
- [src/sst/elements/firefly/nicVirtNic.h](src/sst/elements/firefly/nicVirtNic.h)
- [src/sst/elements/firefly/protocolAPI.h](src/sst/elements/firefly/protocolAPI.h)
- [src/sst/elements/firefly/pyfirefly.py](src/sst/elements/firefly/pyfirefly.py)
- [src/sst/elements/firefly/thingHeap.h](src/sst/elements/firefly/thingHeap.h)
- [src/sst/elements/firefly/virtNic.cc](src/sst/elements/firefly/virtNic.cc)
- [src/sst/elements/firefly/virtNic.h](src/sst/elements/firefly/virtNic.h)

</details>



This document describes the Network Interface Controller (NIC) and communication system in the Firefly component of SST-Elements. The Firefly NIC provides a high-performance network interface that supports both traditional messaging and SHMEM (Symmetric Hierarchical Memory) operations for parallel applications.

## Overview

The Firefly NIC is a key component that enables network communication between nodes in SST simulations. It implements both standard messaging protocols and SHMEM operations for one-sided communication. The NIC handles packet transmission, reception, and processing, and interfaces with the host memory system.

```mermaid
graph TB
    subgraph "Firefly NIC Architecture"
        NIC["Nic Class"]
        VNIC["VirtNic (Virtual NIC)"]
        SEND["SendMachine"]
        RECV["RecvMachine"]
        SHMEM["Shmem Operations"]
        MEM["Memory Model"]
        
        NIC --- VNIC
        NIC --- SEND
        NIC --- RECV
        NIC --- SHMEM
        NIC --- MEM
    end
    
    subgraph "External Interfaces"
        LINK["Link Control"]
        HOST["Host Interface"]
        
        NIC --- LINK
        NIC --- HOST
    end
```

Sources: [src/sst/elements/firefly/nic.h:57-668](), [src/sst/elements/firefly/nic.cc:36-356]()

## NIC Component Architecture

The Firefly NIC is implemented as an SST Component that connects to the network fabric and provides communication services to the host. It consists of several key subsystems:

```mermaid
graph TB
    subgraph "NIC Component"
        NIC_CORE["Nic Core"]
        
        subgraph "Send Path"
            SEND_MACH["SendMachine"]
            SEND_ENTRY["SendEntry"]
            SEND_Q["Send Queue"]
            
            SEND_MACH --- SEND_ENTRY
            SEND_MACH --- SEND_Q
        end
        
        subgraph "Receive Path"
            RECV_MACH["RecvMachine"]
            RECV_STREAM["Stream Processing"]
            RECV_CTX["Receive Context"]
            
            RECV_MACH --- RECV_STREAM
            RECV_MACH --- RECV_CTX
        end
        
        subgraph "SHMEM Subsystem"
            SHMEM_OPS["SHMEM Operations"]
            SHMEM_MOVE["SHMEM Data Movement"]
            SHMEM_STREAM["SHMEM Stream"]
            
            SHMEM_OPS --- SHMEM_MOVE
            SHMEM_OPS --- SHMEM_STREAM
        end
        
        subgraph "Memory Interface"
            MEM_MODEL["Memory Model"]
            DMA_ARB["DMA Arbitration"]
            
            MEM_MODEL --- DMA_ARB
        end
        
        NIC_CORE --- SEND_MACH
        NIC_CORE --- RECV_MACH
        NIC_CORE --- SHMEM_OPS
        NIC_CORE --- MEM_MODEL
    end
    
    subgraph "External"
        NETWORK["Network"]
        HOST["Host"]
        
        NETWORK --- NIC_CORE
        HOST --- NIC_CORE
    end
```

Sources: [src/sst/elements/firefly/nic.h:57-668](), [src/sst/elements/firefly/nic.cc:36-356](), [src/sst/elements/firefly/nicSendMachine.h:19-267](), [src/sst/elements/firefly/nicRecvMachine.h:17-228]()

### Core NIC Class

The `Nic` class is the central component that manages all aspects of network communication. It initializes the send and receive machines, handles memory operations, and interfaces with the host and network.

Key responsibilities:
- Initializing and managing virtual NICs (vNics)
- Setting up send and receive machines
- Managing DMA operations to/from host memory
- Handling SHMEM operations
- Interfacing with the network through the link control

Sources: [src/sst/elements/firefly/nic.h:57-668](), [src/sst/elements/firefly/nic.cc:36-356]()

### Virtual NIC (VirtNic)

The `VirtNic` class provides a virtualized interface to the physical NIC, allowing multiple cores or processes to share a single physical NIC. Each virtual NIC has its own context and can operate independently.

```mermaid
graph TB
    subgraph "Virtual NIC System"
        NIC["Nic"]
        VNIC1["VirtNic 0"]
        VNIC2["VirtNic 1"]
        VNICN["VirtNic N"]
        
        NIC --- VNIC1
        NIC --- VNIC2
        NIC --- VNICN
        
        CORE1["Core 0"]
        CORE2["Core 1"]
        COREN["Core N"]
        
        VNIC1 --- CORE1
        VNIC2 --- CORE2
        VNICN --- COREN
    end
```

Sources: [src/sst/elements/firefly/virtNic.h:1-674](), [src/sst/elements/firefly/nic.cc:175-178](), [src/sst/elements/firefly/nic.h:326-337]()

## Send Path

The send path in the Firefly NIC handles outgoing messages, breaking them into packets and transmitting them over the network.

### SendMachine

The `SendMachine` class is responsible for processing outgoing messages. It takes entries from the send queue, breaks them into packets, and sends them through the network interface.

```mermaid
flowchart TD
    subgraph "Send Path"
        ENTRY["SendEntry"]
        SEND_MACHINE["SendMachine"]
        IN_Q["InQ (DMA from Host)"]
        OUT_Q["OutQ (Network TX)"]
        NETWORK["Network"]
        
        ENTRY --> SEND_MACHINE
        SEND_MACHINE --> IN_Q
        IN_Q --> OUT_Q
        OUT_Q --> NETWORK
    end
```

Key components:
- `SendMachine`: Manages the sending of messages
- `InQ`: Handles DMA operations from host memory
- `OutQ`: Manages the interface to the network
- `SendEntry`: Base class for different types of send operations

Sources: [src/sst/elements/firefly/nicSendMachine.h:19-267](), [src/sst/elements/firefly/nicSendMachine.cc:24-176](), [src/sst/elements/firefly/nicSendEntry.h:1-588]()

### Send Entry Types

The NIC supports different types of send entries for different communication patterns:

- `CmdSendEntry`: Standard message send
- `GetOrgnEntry`: Used for RDMA get operations
- `ShmemSendEntry`: Base class for SHMEM operations
- `ShmemPutSendEntry`: SHMEM put operations
- `ShmemGetSendEntry`: SHMEM get operations

Sources: [src/sst/elements/firefly/nicSendEntry.h:1-588](), [src/sst/elements/firefly/nicShmemSendEntry.h]()

## Receive Path

The receive path handles incoming packets, processes them, and delivers them to the appropriate destination.

### RecvMachine

The `RecvMachine` class processes incoming packets from the network. It manages different types of streams based on the packet type (standard message, RDMA, or SHMEM).

```mermaid
flowchart TD
    subgraph "Receive Path"
        NETWORK["Network"]
        RECV_MACHINE["RecvMachine"]
        STREAM_MAP["Stream Map"]
        
        subgraph "Stream Types"
            MSG_STREAM["MsgStream"]
            RDMA_STREAM["RdmaStream"]
            SHMEM_STREAM["ShmemStream"]
        end
        
        NETWORK --> RECV_MACHINE
        RECV_MACHINE --> STREAM_MAP
        STREAM_MAP --> MSG_STREAM
        STREAM_MAP --> RDMA_STREAM
        STREAM_MAP --> SHMEM_STREAM
    end
```

Key components:
- `RecvMachine`: Manages incoming packets
- `StreamBase`: Base class for different stream types
- `MsgStream`: Handles standard message packets
- `RdmaStream`: Processes RDMA operations
- `ShmemStream`: Manages SHMEM operations

Sources: [src/sst/elements/firefly/nicRecvMachine.h:17-228](), [src/sst/elements/firefly/nicRecvMachine.cc:1-634](), [src/sst/elements/firefly/nicShmemStream.cc:17-336]()

### Receive Contexts

The `Ctx` (Context) class within the `RecvMachine` manages the receive context for each virtual NIC. It handles posted receives, memory regions, and matching of incoming messages.

Sources: [src/sst/elements/firefly/nicRecvCtx.cc:17-943]()

## SHMEM Subsystem

The SHMEM (Symmetric Hierarchical Memory) subsystem provides one-sided communication operations that allow direct access to remote memory.

### SHMEM Operations

The `Shmem` class within the NIC implements SHMEM operations such as put, get, atomic operations, and synchronization primitives.

```mermaid
flowchart TD
    subgraph "SHMEM Subsystem"
        SHMEM["Nic::Shmem"]
        
        subgraph "Operations"
            PUT["Put/Putv"]
            GET["Get/Getv"]
            ATOMIC["Atomic (Add/Fadd/Swap/Cswap)"]
            WAIT["Wait Operations"]
        end
        
        subgraph "Memory Management"
            REG_MEM["Registered Memory"]
            PENDING_OPS["Pending Operations"]
        end
        
        SHMEM --> PUT
        SHMEM --> GET
        SHMEM --> ATOMIC
        SHMEM --> WAIT
        SHMEM --> REG_MEM
        SHMEM --> PENDING_OPS
    end
```

Key operations:
- `put/putv`: Write data to remote memory
- `get/getv`: Read data from remote memory
- `add/fadd`: Atomic add operations
- `swap/cswap`: Atomic swap operations
- `wait_until`: Wait for a memory location to satisfy a condition

Sources: [src/sst/elements/firefly/nicShmem.h:17-635](), [src/sst/elements/firefly/nicShmem.cc:17-763](), [src/sst/elements/firefly/nicShmemStream.cc:17-336]()

### SHMEM Data Movement

The `ShmemSendMove` class handles the efficient movement of data for SHMEM operations, including alignment and chunking of large transfers.

Sources: [src/sst/elements/firefly/nicShmemMove.cc:1-741]()

### Hades SHMEM Interface

The `HadesSHMEM` class provides the high-level SHMEM API that applications use to perform SHMEM operations. It interfaces with the NIC's SHMEM subsystem.

```mermaid
flowchart TD
    subgraph "SHMEM Interface Layers"
        APP["Application"]
        HADES_SHMEM["HadesSHMEM API"]
        NIC_SHMEM["Nic::Shmem Implementation"]
        NETWORK["Network"]
        
        APP --> HADES_SHMEM
        HADES_SHMEM --> NIC_SHMEM
        NIC_SHMEM --> NETWORK
    end
```

Sources: [src/sst/elements/firefly/hadesSHMEM.h:17-674](), [src/sst/elements/firefly/hadesSHMEM.cc:17-1000]()

## Memory System Integration

The Firefly NIC integrates with a memory system model to accurately simulate memory access latencies and contention.

### Simple Memory Model

The `SimpleMemoryModel` provides a configurable memory hierarchy model that includes caches, TLBs, and memory controllers.

```mermaid
flowchart TD
    subgraph "Memory System"
        NIC["Nic"]
        
        subgraph "SimpleMemoryModel"
            MEM_UNIT["MemUnit"]
            CACHE_UNIT["CacheUnit"]
            BUS_BRIDGE["BusBridgeUnit"]
            
            subgraph "Memory Hierarchy"
                HOST_CACHE["Host Cache"]
                TLB["TLB"]
                MEM_CTRL["Memory Controller"]
            end
            
            MEM_UNIT --> MEM_CTRL
            CACHE_UNIT --> HOST_CACHE
            BUS_BRIDGE --> TLB
        end
        
        NIC --> BUS_BRIDGE
        BUS_BRIDGE --> CACHE_UNIT
        CACHE_UNIT --> MEM_UNIT
    end
```

Key components:
- `SimpleMemoryModel`: Top-level memory model
- `MemUnit`: Simulates main memory
- `CacheUnit`: Models cache behavior
- `BusBridgeUnit`: Simulates the PCIe bus between NIC and host
- `TLBUnit`: Models address translation

Sources: [src/sst/elements/firefly/memoryModel/simpleMemoryModel.h:17-696](), [src/sst/elements/firefly/memoryModel/cacheUnit.h:1-744](), [src/sst/elements/firefly/memoryModel/busBridgeUnit.h:1-121]()

### DMA Operations

The NIC performs DMA operations to efficiently transfer data between the host memory and the NIC. The `ArbitrateDMA` class manages contention for DMA resources.

```mermaid
flowchart TD
    subgraph "DMA System"
        NIC["Nic"]
        ARB_DMA["ArbitrateDMA"]
        MEM_MODEL["MemoryModel"]
        HOST_MEM["Host Memory"]
        
        NIC --> ARB_DMA
        ARB_DMA --> MEM_MODEL
        MEM_MODEL --> HOST_MEM
    end
```

Sources: [src/sst/elements/firefly/nic.cc:727-772](), [src/sst/elements/firefly/nicArbitrateDMA.h]()

## Network Integration

The Firefly NIC integrates with SST's network models through the SimpleNetwork interface.

### Link Control

The `LinkControl` widget manages the interface to the network, handling sending and receiving of packets.

```mermaid
flowchart TD
    subgraph "Network Interface"
        NIC["Nic"]
        LINK_CTRL["LinkControl"]
        LINK_SEND["LinkSendWidget"]
        LINK_RECV["LinkRecvWidget"]
        NETWORK["SimpleNetwork"]
        
        NIC --> LINK_CTRL
        NIC --> LINK_SEND
        NIC --> LINK_RECV
        LINK_CTRL --> NETWORK
        LINK_SEND --> LINK_CTRL
        LINK_RECV --> LINK_CTRL
    end
```

Sources: [src/sst/elements/firefly/nic.h:163-197](), [src/sst/elements/firefly/nic.cc:144-167](), [src/sst/elements/firefly/nic.cc:626-656]()

## Control Message Protocol

The Control Message Protocol provides a higher-level messaging interface on top of the NIC.

### Process Queues State

The `ProcessQueuesState` class manages message queues, matching of receives, and processing of control messages.

```mermaid
flowchart TD
    subgraph "Control Message Protocol"
        PQS["ProcessQueuesState"]
        
        subgraph "Message Queues"
            PSTD_RECV["Posted Receives"]
            UNEXP_MSG["Unexpected Messages"]
            PENDING_RECV["Pending Receives"]
        end
        
        subgraph "Operations"
            ISEND["Isend"]
            IRECV["Irecv"]
            WAIT["Wait"]
        end
        
        PQS --> PSTD_RECV
        PQS --> UNEXP_MSG
        PQS --> PENDING_RECV
        PQS --> ISEND
        PQS --> IRECV
        PQS --> WAIT
    end
```

Sources: [src/sst/elements/firefly/ctrlMsgProcessQueuesState.h:17-674](), [src/sst/elements/firefly/ctrlMsgProcessQueuesState.cc:17-1000]()

## Configuration Parameters

The Firefly NIC component supports numerous configuration parameters to customize its behavior:

| Parameter | Description | Default |
|-----------|-------------|---------|
| nid | Node ID on network | -1 |
| verboseLevel | Output verbosity level | 0 |
| verboseMask | Output verbosity mask | -1 |
| numVNs | Number of virtual networks | 1 |
| getHdrVN | VN to send headers on | 0 |
| getRespLargeVN | VN for large get responses | 0 |
| getRespSmallVN | VN for small get responses | 0 |
| shmemAckVN | VN for SHMEM acknowledgments | 0 |
| numSendMachines | Number of send machines | 1 |
| numRecvNicUnits | Number of receive units | 1 |
| nicAllocationPolicy | Allocation policy for NIC | RoundRobin |
| packetSize | Network packet size | - |
| useSimpleMemoryModel | Use simple memory model | 0 |
| useTrivialMemoryModel | Use trivial memory model | false |

Sources: [src/sst/elements/firefly/nic.h:69-127](), [src/sst/elements/firefly/nic.cc:36-100]()

## Performance Statistics

The Firefly NIC collects various statistics to monitor performance:

| Statistic | Description |
|-----------|-------------|
| sentByteCount | Number of bytes sent on network |
| rcvdByteCount | Number of bytes received from network |
| sentPkts | Number of packets sent on network |
| rcvdPkts | Number of packets received from network |
| networkStall | Time the outbound network port was blocked |
| hostStall | Time the host blocked inbound network packets |
| recvStreamPending | Number of pending receive stream memory operations |
| sendStreamPending | Number of pending send stream memory operations |

Sources: [src/sst/elements/firefly/nic.h:135-149](), [src/sst/elements/firefly/nic.cc:312-320]()

## Integration with Host System

The Firefly NIC integrates with the host system through the Hades OS component.

```mermaid
flowchart TD
    subgraph "Host Integration"
        HADES["Hades OS"]
        NIC["Nic"]
        VNIC["VirtNic"]
        PROTO["Protocol (CtrlMsg/SHMEM)"]
        
        HADES --> VNIC
        VNIC --> NIC
        HADES --> PROTO
        PROTO --> NIC
    end
```

Sources: [src/sst/elements/firefly/hades.cc:17-673](), [src/sst/elements/firefly/virtNic.cc:1-164]()

## Summary

The Firefly NIC and Communication System provides a comprehensive network interface for SST simulations, supporting both traditional messaging and SHMEM operations. It features a detailed memory model, efficient DMA operations, and integration with various network models. The modular design allows for customization and extension to support different communication patterns and protocols.

---

# Page: Merlin Network Topologies

# Merlin Network Topologies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sst/elements/ember/pyember.py](src/sst/elements/ember/pyember.py)
- [src/sst/elements/kingsley/tests/noc_mesh_32_test.py](src/sst/elements/kingsley/tests/noc_mesh_32_test.py)
- [src/sst/elements/kingsley/tests/refFiles/test_kingsley_noc_mesh_32_test.out](src/sst/elements/kingsley/tests/refFiles/test_kingsley_noc_mesh_32_test.out)
- [src/sst/elements/merlin/Makefile.am](src/sst/elements/merlin/Makefile.am)
- [src/sst/elements/merlin/interfaces/pymerlin-interface.py](src/sst/elements/merlin/interfaces/pymerlin-interface.py)
- [src/sst/elements/merlin/merlin.cc](src/sst/elements/merlin/merlin.cc)
- [src/sst/elements/merlin/pymerlin-base.py](src/sst/elements/merlin/pymerlin-base.py)
- [src/sst/elements/merlin/pymerlin-endpoint.py](src/sst/elements/merlin/pymerlin-endpoint.py)
- [src/sst/elements/merlin/pymerlin.py](src/sst/elements/merlin/pymerlin.py)
- [src/sst/elements/merlin/test/bisection/bisection_test.h](src/sst/elements/merlin/test/bisection/bisection_test.h)
- [src/sst/elements/merlin/tests/dragon_128_test.py](src/sst/elements/merlin/tests/dragon_128_test.py)
- [src/sst/elements/merlin/tests/dragon_128_test_deferred.py](src/sst/elements/merlin/tests/dragon_128_test_deferred.py)
- [src/sst/elements/merlin/tests/hyperx_128_test.py](src/sst/elements/merlin/tests/hyperx_128_test.py)
- [src/sst/elements/merlin/tests/refFiles/test_merlin_dragon_128_test.out](src/sst/elements/merlin/tests/refFiles/test_merlin_dragon_128_test.out)
- [src/sst/elements/merlin/tests/refFiles/test_merlin_dragon_128_test_deferred.out](src/sst/elements/merlin/tests/refFiles/test_merlin_dragon_128_test_deferred.out)
- [src/sst/elements/merlin/tests/refFiles/test_merlin_hyperx_128_test.out](src/sst/elements/merlin/tests/refFiles/test_merlin_hyperx_128_test.out)
- [src/sst/elements/merlin/topology/dragonfly.cc](src/sst/elements/merlin/topology/dragonfly.cc)
- [src/sst/elements/merlin/topology/dragonfly.h](src/sst/elements/merlin/topology/dragonfly.h)
- [src/sst/elements/merlin/topology/fattree.cc](src/sst/elements/merlin/topology/fattree.cc)
- [src/sst/elements/merlin/topology/fattree.h](src/sst/elements/merlin/topology/fattree.h)
- [src/sst/elements/merlin/topology/hyperx.cc](src/sst/elements/merlin/topology/hyperx.cc)
- [src/sst/elements/merlin/topology/hyperx.h](src/sst/elements/merlin/topology/hyperx.h)
- [src/sst/elements/merlin/topology/mesh.cc](src/sst/elements/merlin/topology/mesh.cc)
- [src/sst/elements/merlin/topology/mesh.h](src/sst/elements/merlin/topology/mesh.h)
- [src/sst/elements/merlin/topology/pymerlin-topo-dragonfly.py](src/sst/elements/merlin/topology/pymerlin-topo-dragonfly.py)
- [src/sst/elements/merlin/topology/pymerlin-topo-fattree.py](src/sst/elements/merlin/topology/pymerlin-topo-fattree.py)
- [src/sst/elements/merlin/topology/pymerlin-topo-hyperx.py](src/sst/elements/merlin/topology/pymerlin-topo-hyperx.py)
- [src/sst/elements/merlin/topology/pymerlin-topo-mesh.py](src/sst/elements/merlin/topology/pymerlin-topo-mesh.py)
- [src/sst/elements/merlin/topology/singlerouter.cc](src/sst/elements/merlin/topology/singlerouter.cc)
- [src/sst/elements/merlin/topology/singlerouter.h](src/sst/elements/merlin/topology/singlerouter.h)
- [src/sst/elements/merlin/topology/torus.cc](src/sst/elements/merlin/topology/torus.cc)
- [src/sst/elements/merlin/topology/torus.h](src/sst/elements/merlin/topology/torus.h)

</details>



This document describes the network topology implementations available in the Merlin network simulation component of SST. Network topologies define how routers are connected to each other and to endpoints, determining the structure of the simulated network.

## Overview

Merlin provides several network topology implementations that can be used to model different network architectures commonly found in high-performance computing systems. Each topology is implemented as a subcomponent of the Merlin router and defines the connectivity pattern between routers and endpoints.

The topology component is responsible for:
1. Defining the network structure
2. Implementing routing algorithms for the specific topology
3. Managing the connections between routers and endpoints

For information about the router implementation itself, see [Merlin Router](#4.1).

## Topology Base Class

All network topologies in Merlin inherit from the `Topology` base class defined in [src/sst/elements/merlin/pymerlin-base.py:599-648]().

```mermaid
classDiagram
    class Topology {
        +network_name: string
        +endPointLinks: list
        +built: bool
        +router: RouterTemplate
        +build(endpoint)
        +_build_impl(endpoint)
        +getEndPointLinks()
        +getNumNodes()
        +getRouterNameForId(rtr_id)
        +findRouterById(rtr_id)
        +_instanceRouter(radix, rtr_id)
    }
```

The `Topology` base class provides common functionality for all topology implementations:

- `network_name`: A name prefix for the network components
- `endPointLinks`: A list of links connecting to endpoints
- `router`: The router template to use for creating routers
- `build()`: Method to build the topology, applying the network name prefix
- `_build_impl()`: Implementation-specific build method (overridden by subclasses)
- `getNumNodes()`: Returns the total number of nodes in the topology
- `getRouterNameForId()`: Returns the name of a router given its ID
- `findRouterById()`: Finds a router component by its ID
- `_instanceRouter()`: Creates a router instance with the specified radix and ID

Sources: [src/sst/elements/merlin/pymerlin-base.py:599-648]()

## Available Topologies

Merlin provides the following network topology implementations:

```mermaid
graph TD
    Topology["Topology Base Class"]
    Torus["Torus Topology"]
    Mesh["Mesh Topology"]
    FatTree["Fat Tree Topology"]
    Dragonfly["Dragonfly Topology"]
    HyperX["HyperX Topology"]
    SingleRouter["Single Router Topology"]
    PolarFly["PolarFly Topology"]
    PolarStar["PolarStar Topology"]
    
    Topology --> Torus
    Topology --> Mesh
    Topology --> FatTree
    Topology --> Dragonfly
    Topology --> HyperX
    Topology --> SingleRouter
    Topology --> PolarFly
    Topology --> PolarStar
```

Sources: [src/sst/elements/merlin/Makefile.am:41-56](), [src/sst/elements/merlin/merlin.cc:68-90]()

## Mesh and Torus Topologies

Mesh and torus topologies organize routers in an n-dimensional grid. The difference between them is that a torus includes wrap-around links at the edges of each dimension, while a mesh does not.

```mermaid
graph TD
    subgraph "Mesh Topology (2D Example)"
        M00["Router 0,0"] --- M01["Router 0,1"] --- M02["Router 0,2"]
        M10["Router 1,0"] --- M11["Router 1,1"] --- M12["Router 1,2"]
        M20["Router 2,0"] --- M21["Router 2,1"] --- M22["Router 2,2"]
        
        M00 --- M10 --- M20
        M01 --- M11 --- M21
        M02 --- M12 --- M22
    end
    
    subgraph "Torus Topology (2D Example)"
        T00["Router 0,0"] --- T01["Router 0,1"] --- T02["Router 0,2"]
        T10["Router 1,0"] --- T11["Router 1,1"] --- T12["Router 1,2"]
        T20["Router 2,0"] --- T21["Router 2,1"] --- T22["Router 2,2"]
        
        T00 --- T10 --- T20 --- T00
        T01 --- T11 --- T21 --- T01
        T02 --- T12 --- T22 --- T02
        
        T00 --- T02
        T10 --- T12
        T20 --- T22
    end
```

Both mesh and torus topologies are implemented using a common base class `_topoMeshBase` in Python, with specific implementations for each topology.

### Configuration Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| shape | Dimensions of the mesh/torus (e.g., "4x4x2") | Required |
| width | Number of links between routers in each dimension | "1x1x1" |
| local_ports | Number of endpoints per router | Required |

### Implementation Details

Both mesh and torus topologies use dimension-ordered routing (DOR) by default, where packets are routed in one dimension at a time until they reach their destination.

The Python implementation for both topologies is in the `_topoMeshBase` class, with specific implementations in the `topoMesh` and `topoTorus` classes:

```python
class _topoMeshBase(Topology):
    # Common implementation for mesh and torus
    
class topoMesh(_topoMeshBase):
    def _getTopologyName(self):
        return "merlin.mesh"
    
    def _includeWrapLinks(self):
        return False
    
class topoTorus(_topoMeshBase):
    def _getTopologyName(self):
        return "merlin.torus"
    
    def _includeWrapLinks(self):
        return True
```

The C++ implementations are in the `topo_mesh` and `topo_torus` classes, which handle the routing algorithms.

Sources: [src/sst/elements/merlin/topology/pymerlin-topo-mesh.py:22-247](), [src/sst/elements/merlin/topology/mesh.h](), [src/sst/elements/merlin/topology/torus.h]()

## Fat Tree Topology

The Fat Tree topology is a tree-based network where the bandwidth increases as you move up the tree, allowing for full bisection bandwidth. Merlin implements a generalized fat tree that can have different numbers of up and down links at each level.

```mermaid
graph TD
    subgraph "Fat Tree Example (2 levels)"
        C0["Core Router 0"] --- A0["Agg Router 0"]
        C0 --- A1["Agg Router 1"]
        C1["Core Router 1"] --- A0
        C1 --- A1
        
        A0 --- E0["Edge Router 0"]
        A0 --- E1["Edge Router 1"]
        A1 --- E2["Edge Router 2"]
        A1 --- E3["Edge Router 3"]
        
        E0 --- H0["Host 0"]
        E0 --- H1["Host 1"]
        E1 --- H2["Host 2"]
        E1 --- H3["Host 3"]
        E2 --- H4["Host 4"]
        E2 --- H5["Host 5"]
        E3 --- H6["Host 6"]
        E3 --- H7["Host 7"]
    end
```

### Configuration Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| shape | Specification of the fat tree in the format "down_links,up_links:down_links,up_links:..." | Required |
| routing_alg | Routing algorithm ("deterministic" or "adaptive") | "deterministic" |
| adaptive_threshold | Threshold for adaptive routing decisions | 0.5 |

### Implementation Details

The fat tree topology is implemented in the `topoFatTree` class in Python and the `topo_fattree` class in C++. The topology is built recursively, starting from the top level and working down to the leaf nodes.

The shape parameter defines the structure of the fat tree. For example, a shape of "4,2:2,2" defines a fat tree with:
- Level 0: 4 down links (to hosts), 2 up links (to level 1)
- Level 1: 2 down links (to level 0), 2 up links (to level 2, if it existed)

The routing algorithm can be either deterministic or adaptive:
- Deterministic routing always takes the same path for a given source-destination pair
- Adaptive routing can choose different paths based on network congestion

Sources: [src/sst/elements/merlin/topology/pymerlin-topo-fattree.py:22-230](), [src/sst/elements/merlin/topology/fattree.h](), [src/sst/elements/merlin/topology/fattree.cc]()

## Dragonfly Topology

The Dragonfly topology is a hierarchical network designed for large-scale systems. It organizes routers into groups, with high connectivity within groups and selective connectivity between groups.

```mermaid
graph TD
    subgraph "Dragonfly Topology"
        subgraph "Group 0"
            G0R0["Router 0"] --- G0R1["Router 1"]
            G0R0 --- G0R2["Router 2"]
            G0R1 --- G0R2
            
            G0R0 --- G0H0["Host 0"]
            G0R1 --- G0H1["Host 1"]
            G0R2 --- G0H2["Host 2"]
        end
        
        subgraph "Group 1"
            G1R0["Router 0"] --- G1R1["Router 1"]
            G1R0 --- G1R2["Router 2"]
            G1R1 --- G1R2
            
            G1R0 --- G1H0["Host 3"]
            G1R1 --- G1H1["Host 4"]
            G1R2 --- G1H2["Host 5"]
        end
        
        subgraph "Group 2"
            G2R0["Router 0"] --- G2R1["Router 1"]
            G2R0 --- G2R2["Router 2"]
            G2R1 --- G2R2
            
            G2R0 --- G2H0["Host 6"]
            G2R1 --- G2H1["Host 7"]
            G2R2 --- G2H2["Host 8"]
        end
        
        G0R0 --- G1R0
        G0R1 --- G2R0
        G1R1 --- G2R1
    end
```

### Configuration Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| hosts_per_router | Number of hosts connected to each router | Required |
| routers_per_group | Number of routers in each group | Required |
| intergroup_links | Number of links from each router to routers in other groups | Required |
| num_groups | Number of groups in the network | Required |
| algorithm | Routing algorithm ("minimal", "valiant", "adaptive-local", "ugal", "min-a") | "minimal" |
| adaptive_threshold | Threshold for adaptive routing decisions | 2.0 |
| global_routes | Mode for interpreting global link map ("absolute" or "relative") | "absolute" |
| intragroup_links | Number of links between each pair of routers in a group | 1 |

### Routing Algorithms

The Dragonfly topology supports several routing algorithms:

1. **Minimal (MIN)**: Routes packets along the shortest path
2. **Valiant (VAL)**: Routes packets through a randomly selected intermediate group to avoid congestion
3. **Adaptive-Local (ADAPTIVE_LOCAL)**: Chooses between minimal and non-minimal paths based on local congestion
4. **UGAL**: Universal Globally-Adaptive Load-balanced routing, which dynamically selects between minimal and non-minimal paths
5. **MIN-A**: A variant of minimal routing with additional adaptivity

### Implementation Details

The Dragonfly topology is implemented in the `topoDragonFly` class in Python and the `topo_dragonfly` class in C++. The implementation includes:

- A `RouteToGroup` class that manages the mapping of global links between groups
- Support for different virtual networks (VNs) with different routing algorithms
- Handling of failed links for fault tolerance

Sources: [src/sst/elements/merlin/topology/pymerlin-topo-dragonfly.py:22-201](), [src/sst/elements/merlin/topology/dragonfly.h:175-307](), [src/sst/elements/merlin/topology/dragonfly.cc:230-332]()

## HyperX Topology

The HyperX topology is a generalization of the hypercube topology, allowing for arbitrary dimensions and multiple links between routers in each dimension.

```mermaid
graph TD
    subgraph "HyperX Topology (2x2x2 Example)"
        R000["Router 0,0,0"] --- R001["Router 0,0,1"]
        R010["Router 0,1,0"] --- R011["Router 0,1,1"]
        R100["Router 1,0,0"] --- R101["Router 1,0,1"]
        R110["Router 1,1,0"] --- R111["Router 1,1,1"]
        
        R000 --- R010
        R001 --- R011
        R100 --- R110
        R101 --- R111
        
        R000 --- R100
        R001 --- R101
        R010 --- R110
        R011 --- R111
    end
```

### Configuration Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| shape | Dimensions of the HyperX (e.g., "4x4x2") | Required |
| width | Number of links between routers in each dimension | "1x1x1" |
| local_ports | Number of endpoints per router | Required |
| algorithm | Routing algorithm ("DOR", "DOAL", "valiant", "VDAL", "DOR-ND", "MIN-A") | "DOR" |

### Routing Algorithms

The HyperX topology supports several routing algorithms:

1. **DOR (Dimension-Ordered Routing)**: Routes packets in one dimension at a time
2. **DOAL (Dimension-Ordered Adaptive Local)**: Adaptive version of DOR that can choose different paths within dimensions
3. **Valiant**: Routes through a random intermediate node
4. **VDAL (Valiant Dimension-Ordered Adaptive Local)**: Combination of Valiant and DOAL
5. **DOR-ND (Dimension-Ordered Non-Deterministic)**: Non-deterministic version of DOR
6. **MIN-A (Minimal Adaptive)**: Adaptive minimal routing

### Implementation Details

The HyperX topology is implemented in the `topoHyperX` class in Python and the `topo_hyperx` class in C++. The implementation includes:

- Support for arbitrary dimensions and widths
- Multiple routing algorithms with different levels of adaptivity
- Handling of virtual networks with different routing algorithms

Sources: [src/sst/elements/merlin/topology/pymerlin-topo-hyperx.py:22-184](), [src/sst/elements/merlin/topology/hyperx.h:145-237](), [src/sst/elements/merlin/topology/hyperx.cc:28-196]()

## Single Router Topology

The Single Router topology is a simple topology consisting of a single router with all endpoints connected directly to it. This is useful for simple simulations or for testing.

```mermaid
graph TD
    R["Router"] --- H0["Host 0"]
    R --- H1["Host 1"]
    R --- H2["Host 2"]
    R --- H3["Host 3"]
    R --- H4["Host 4"]
    R --- H5["Host 5"]
```

### Configuration Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| num_ports | Number of ports on the router (equal to the number of endpoints) | Required |

### Implementation Details

The Single Router topology is implemented in the `topoSingle` class in Python and the `topo_singlerouter` class in C++. It's a simple topology with no routing decisions, as all endpoints are directly connected to the single router.

Sources: [src/sst/elements/merlin/topology/pymerlin-topo-mesh.py:216-247](), [src/sst/elements/merlin/topology/singlerouter.h](), [src/sst/elements/merlin/topology/singlerouter.cc]()

## Using Topologies in Simulations

To use a topology in a simulation, you need to:

1. Create an instance of the topology class
2. Configure the topology parameters
3. Create a router template
4. Set the router template in the topology
5. Build the topology with endpoints

Here's an example of setting up a Dragonfly topology:

```python
# Create and configure the topology
topo = topoDragonFly()
topo.hosts_per_router = 4
topo.routers_per_group = 8
topo.intergroup_links = 4
topo.num_groups = 5
topo.algorithm = ["minimal", "ugal"]

# Create and configure the router
router = hr_router()
router.link_bw = "4GB/s"
router.flit_size = "8B"
router.xbar_bw = "6GB/s"
router.input_latency = "20ns"
router.output_latency = "20ns"
router.input_buf_size = "4kB"
router.output_buf_size = "4kB"
router.num_vns = 2
router.xbar_arb = "merlin.xbar_arb_lru"

# Set the router in the topology
topo.router = router
topo.link_latency = "20ns"

# Create a system and build the topology
system = System()
system.setTopology(topo)
system.allocateNodes(endpoint, "linear")
system.build()
```

Sources: [src/sst/elements/merlin/tests/dragon_128_test.py:22-82]()

## Topology Integration with Routers

Topologies in Merlin are integrated with routers through the `hr_router` component. When a topology is built, it creates router instances and configures them with the appropriate topology subcomponent.

```mermaid
graph TD
    System["System"] --> Topology["Topology"]
    Topology --> RouterTemplate["RouterTemplate (hr_router)"]
    Topology --> Build["build()"]
    
    Build --> CreateRouters["Create Router Instances"]
    CreateRouters --> ConfigureTopology["Configure Topology Subcomponent"]
    ConfigureTopology --> ConnectLinks["Connect Links"]
    
    RouterTemplate --> InstanceRouter["instanceRouter()"]
    InstanceRouter --> Router["hr_router Component"]
    Router --> TopologySlot["Topology Slot"]
    
    TopologySlot --> TopologyImpl["Topology Implementation<br>(topo_dragonfly, topo_mesh, etc.)"]
```

The integration process works as follows:

1. The `System` class calls the `build()` method of the `Topology` instance
2. The topology creates router instances using the `_instanceRouter()` method
3. Each router is configured with a topology subcomponent (e.g., "merlin.dragonfly", "merlin.mesh")
4. The topology connects the routers according to the topology structure
5. The topology connects endpoints to the appropriate routers

Sources: [src/sst/elements/merlin/pymerlin-base.py:633-648](), [src/sst/elements/merlin/topology/pymerlin-topo-dragonfly.py:163-200]()

## Conclusion

Merlin provides a rich set of network topologies for simulating different network architectures. Each topology has its own characteristics, configuration parameters, and routing algorithms. By understanding these topologies, you can create accurate simulations of various network architectures and evaluate their performance under different workloads.

For more information on other aspects of Merlin, refer to the related wiki pages:
- [Merlin Router](#4.1) for details on the router implementation
- [Firefly NIC and Communication System](#4.1) for information on the network interface
- [Workload Generation Elements](#5) for details on generating traffic for your network simulations

---

# Page: Workload Generation Elements

# Workload Generation Elements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sst/elements/ember/Makefile.am](src/sst/elements/ember/Makefile.am)
- [src/sst/elements/ember/ember.cc](src/sst/elements/ember/ember.cc)
- [src/sst/elements/ember/shmem/motifs/emberShmemAtomicInc.h](src/sst/elements/ember/shmem/motifs/emberShmemAtomicInc.h)
- [src/sst/elements/ember/shmem/motifs/emberShmemAtomicIncV2.h](src/sst/elements/ember/shmem/motifs/emberShmemAtomicIncV2.h)
- [src/sst/elements/ember/shmem/motifs/emberShmemFAM_AtomicInc.h](src/sst/elements/ember/shmem/motifs/emberShmemFAM_AtomicInc.h)
- [src/sst/elements/ember/shmem/motifs/emberShmemFAM_Cswap.h](src/sst/elements/ember/shmem/motifs/emberShmemFAM_Cswap.h)
- [src/sst/elements/ember/shmem/motifs/emberShmemFAM_Gatherv.h](src/sst/elements/ember/shmem/motifs/emberShmemFAM_Gatherv.h)
- [src/sst/elements/ember/shmem/motifs/emberShmemFAM_Get2.h](src/sst/elements/ember/shmem/motifs/emberShmemFAM_Get2.h)
- [src/sst/elements/ember/shmem/motifs/emberShmemFAM_Put.h](src/sst/elements/ember/shmem/motifs/emberShmemFAM_Put.h)
- [src/sst/elements/ember/shmem/motifs/emberShmemFAM_Scatterv.h](src/sst/elements/ember/shmem/motifs/emberShmemFAM_Scatterv.h)
- [src/sst/elements/ember/shmem/motifs/emberShmemRing.h](src/sst/elements/ember/shmem/motifs/emberShmemRing.h)
- [src/sst/elements/ember/shmem/motifs/emberShmemRing2.h](src/sst/elements/ember/shmem/motifs/emberShmemRing2.h)
- [src/sst/elements/ember/test/EmberEP.py](src/sst/elements/ember/test/EmberEP.py)
- [src/sst/elements/ember/test/Tester.py](src/sst/elements/ember/test/Tester.py)
- [src/sst/elements/ember/test/basicDetailedModel.py](src/sst/elements/ember/test/basicDetailedModel.py)
- [src/sst/elements/ember/test/basicDetailedModelParams.py](src/sst/elements/ember/test/basicDetailedModelParams.py)
- [src/sst/elements/ember/test/bgqParams.py](src/sst/elements/ember/test/bgqParams.py)
- [src/sst/elements/ember/test/chamaOpenIBParams.py](src/sst/elements/ember/test/chamaOpenIBParams.py)
- [src/sst/elements/ember/test/chamaPSMParams.py](src/sst/elements/ember/test/chamaPSMParams.py)
- [src/sst/elements/ember/test/cramsimDetailedModelParams.py](src/sst/elements/ember/test/cramsimDetailedModelParams.py)
- [src/sst/elements/ember/test/defaultParams.py](src/sst/elements/ember/test/defaultParams.py)
- [src/sst/elements/ember/test/detailedModel.py](src/sst/elements/ember/test/detailedModel.py)
- [src/sst/elements/ember/test/detailedShmemModel.py](src/sst/elements/ember/test/detailedShmemModel.py)
- [src/sst/elements/ember/test/emberLoad.py](src/sst/elements/ember/test/emberLoad.py)
- [src/sst/elements/ember/test/generateNidListQOS.py](src/sst/elements/ember/test/generateNidListQOS.py)
- [src/sst/elements/ember/test/generateNidListRandom.py](src/sst/elements/ember/test/generateNidListRandom.py)
- [src/sst/elements/ember/test/loadFileParse.py](src/sst/elements/ember/test/loadFileParse.py)
- [src/sst/elements/ember/test/loadInfo.py](src/sst/elements/ember/test/loadInfo.py)
- [src/sst/elements/ember/test/loadQOS](src/sst/elements/ember/test/loadQOS)
- [src/sst/elements/ember/test/loadUtils.py](src/sst/elements/ember/test/loadUtils.py)
- [src/sst/elements/ember/test/networkConfig.py](src/sst/elements/ember/test/networkConfig.py)
- [src/sst/elements/ember/test/paramFiles/8k_dragonflyParams.py](src/sst/elements/ember/test/paramFiles/8k_dragonflyParams.py)
- [src/sst/elements/ember/test/paramFiles/8k_fattreeParams.py](src/sst/elements/ember/test/paramFiles/8k_fattreeParams.py)
- [src/sst/elements/ember/test/paramFiles/8k_hyperxParams.py](src/sst/elements/ember/test/paramFiles/8k_hyperxParams.py)
- [src/sst/elements/ember/test/paramUtils.py](src/sst/elements/ember/test/paramUtils.py)
- [src/sst/elements/ember/test/shmemSim.py](src/sst/elements/ember/test/shmemSim.py)
- [src/sst/elements/ember/test/timingDetailedModelParams.py](src/sst/elements/ember/test/timingDetailedModelParams.py)
- [src/sst/elements/ember/tests/testsuite_default_ember_otf2.py](src/sst/elements/ember/tests/testsuite_default_ember_otf2.py)
- [src/sst/elements/firefly/Makefile.am](src/sst/elements/firefly/Makefile.am)
- [src/sst/elements/hermes/Makefile.am](src/sst/elements/hermes/Makefile.am)
- [src/sst/elements/hermes/libhermes.c](src/sst/elements/hermes/libhermes.c)
- [src/sst/elements/thornhill/Makefile.am](src/sst/elements/thornhill/Makefile.am)
- [src/sst/elements/zodiac/Makefile.am](src/sst/elements/zodiac/Makefile.am)

</details>



This document provides an overview of the workload generation components in SST-Elements, which are used to drive simulations by creating synthetic traffic patterns or replaying traces. These components allow users to model realistic application behavior without requiring the full application code.

## Purpose and Scope

The workload generation elements in SST provide mechanisms to:
1. Generate synthetic communication patterns (Ember)
2. Replay communication traces from real applications (Zodiac)
3. Configure and parameterize workloads for distributed memory simulations

For information about the network elements that these workloads run on, see [Network and Communication Elements](#4).

## Overview of Workload Generation Architecture

```mermaid
graph TB
    subgraph "Workload Generation Elements"
        EMBER["Ember<br/>Synthetic Motif Generator"]
        ZODIAC["Zodiac<br/>Trace Replay"]
    end
    
    subgraph "Communication Protocols"
        HADES["Firefly Hades<br/>Protocol Handler"]
        HADES_MP["HadesMP<br/>MPI Protocol"]
        HADES_SHMEM["HadesSHMEM<br/>SHMEM Protocol"]
    end
    
    subgraph "Network Interface"
        FIREFLY["Firefly<br/>NIC Component"]
    end
    
    subgraph "Network"
        MERLIN["Merlin<br/>Network"]
    end
    
    EMBER --> HADES
    ZODIAC --> HADES
    HADES --> HADES_MP
    HADES --> HADES_SHMEM
    HADES_MP --> FIREFLY
    HADES_SHMEM --> FIREFLY
    FIREFLY --> MERLIN
```

Sources: [src/sst/elements/ember/ember.cc:1-84](), [src/sst/elements/firefly/Makefile.am:1-186](), [src/sst/elements/zodiac/Makefile.am:1-87]()

## Ember Synthetic Workload Generator

Ember is the primary workload generation system in SST, providing a framework for creating synthetic communication patterns called "motifs". These motifs can be chained together to create complex workloads that model real application behavior.

### Ember Architecture

```mermaid
graph TB
    subgraph "Ember Engine"
        ENGINE["EmberEngine<br/>Component"]
        GEN["EmberGenerator<br/>Base Class"]
        MPIGEN["EmberMpiGenerator"]
        SHMEMGEN["EmberShmemGenerator"]
    end
    
    subgraph "Motif Libraries"
        MPI_MOTIFS["MPI Motifs<br/>(Halo3D, AllReduce, etc)"]
        SHMEM_MOTIFS["SHMEM Motifs<br/>(AtomicInc, FAM_Get, etc)"]
    end
    
    subgraph "Configuration"
        LOAD["emberLoad.py<br/>Configuration Script"]
        PARAMS["Parameter Files<br/>(defaultParams.py, etc)"]
    end
    
    ENGINE --> GEN
    GEN --> MPIGEN
    GEN --> SHMEMGEN
    MPIGEN --> MPI_MOTIFS
    SHMEMGEN --> SHMEM_MOTIFS
    LOAD --> ENGINE
    PARAMS --> LOAD
```

Sources: [src/sst/elements/ember/embergen.h](), [src/sst/elements/ember/test/emberLoad.py:1-523](), [src/sst/elements/ember/test/defaultParams.py:1-133]()

### Ember Motifs

Ember provides a rich library of motifs that model common communication patterns found in HPC applications:

#### MPI Motifs
- Point-to-point: PingPong, SendRecv
- Collective: Allreduce, Barrier, Bcast, Alltoall
- Stencil patterns: Halo1D, Halo2D, Halo3D
- Application patterns: Sweep3D, LQCD, FFT3D, NAS-LU

#### SHMEM Motifs
- Atomic operations: AtomicInc, Fadd, Add
- Memory operations: Get, Put
- Collectives: Barrier, Broadcast, Collect
- FAM (Fabric Attached Memory): FAM_Get, FAM_Put, FAM_Scatterv, FAM_Gatherv

Sources: [src/sst/elements/ember/Makefile.am:78-187](), [src/sst/elements/ember/shmem/motifs/emberShmemAtomicInc.h:1-431](), [src/sst/elements/ember/shmem/motifs/emberShmemFAM_Get2.h:1-307]()

### Ember Configuration

Ember workloads are typically configured using Python scripts. The main configuration script is `emberLoad.py`, which processes command-line parameters and sets up the simulation.

Key configuration components:
- **Motif Chains**: Sequences of motifs that form a workload
- **Network Configuration**: Topology, bandwidth, latency
- **Node Mapping**: Assignment of ranks to nodes
- **Parameter Files**: Pre-defined parameter sets for different platforms

Example configuration flow:
1. Define network topology and parameters
2. Define node allocation strategy
3. Configure motif chain
4. Set up detailed compute models (optional)

Sources: [src/sst/elements/ember/test/emberLoad.py:1-523](), [src/sst/elements/ember/test/loadInfo.py:1-151](), [src/sst/elements/ember/test/EmberEP.py:1-222]()

### Load File Format

Ember supports a text-based load file format for defining complex workloads:

```
[JOB_ID] 10
[NID_LIST] 0-15
[NUM_CORES] 1
[PARAM] ember:verbose=1
[MOTIF] Init
[MOTIF] Halo3D nx=64 ny=64 nz=64 iterations=1
[MOTIF] Fini
```

The load file parser supports:
- Multiple jobs with different parameters
- Node list generation functions
- Parameter substitution
- Detailed motif configuration

Sources: [src/sst/elements/ember/test/loadFileParse.py:1-156](), [src/sst/elements/ember/test/loadQOS:1-56]()

## Zodiac Trace Replay

Zodiac provides trace replay capabilities for MPI applications, allowing simulation of real application communication patterns captured from previous runs.

### Zodiac Architecture

```mermaid
graph TB
    subgraph "Zodiac Components"
        ZTRACE["ZodiacTraceReader<br/>Base Component"]
        ZSIRIUS["ZodiacSiriusTraceReader"]
        ZOTF["ZodiacOTFTraceReader"]
        ZDUMPI["ZodiacDUMPITraceReader"]
    end
    
    subgraph "Trace Formats"
        SIRIUS["Sirius<br/>Trace Format"]
        OTF["OTF<br/>Trace Format"]
        DUMPI["DUMPI<br/>Trace Format"]
    end
    
    subgraph "Event System"
        ZEVENT["ZodiacEvent<br/>Base Class"]
        ZSEND["SendEvent"]
        ZRECV["RecvEvent"]
        ZBARRIER["BarrierEvent"]
        ZCOMPUTE["ComputeEvent"]
    end
    
    ZTRACE --> ZEVENT
    ZSIRIUS --> ZTRACE
    ZOTF --> ZTRACE
    ZDUMPI --> ZTRACE
    
    ZSIRIUS --> SIRIUS
    ZOTF --> OTF
    ZDUMPI --> DUMPI
    
    ZEVENT --> ZSEND
    ZEVENT --> ZRECV
    ZEVENT --> ZBARRIER
    ZEVENT --> ZCOMPUTE
```

Sources: [src/sst/elements/zodiac/Makefile.am:1-87](), [src/sst/elements/ember/tests/testsuite_default_ember_otf2.py:1-90]()

### Trace Formats Supported

Zodiac supports multiple trace formats:

1. **Sirius**: Native trace format for Zodiac
2. **OTF/OTF2**: Open Trace Format, a standard trace format
3. **DUMPI**: DUMPI trace format from SST/DUMPI

The trace readers convert the trace events into a common internal event format that can be processed by the simulation.

Sources: [src/sst/elements/zodiac/Makefile.am:55-82]()

## Integration with Network Models

Workload generators connect to the network simulation through the Firefly NIC component, which provides the interface between the application-level communication and the network-level packet transmission.

```mermaid
graph TB
    subgraph "Workload Generation"
        EMBER["Ember<br/>Motif Generator"]
        ZODIAC["Zodiac<br/>Trace Replay"]
    end
    
    subgraph "Protocol Layer"
        HERMES["Hermes<br/>API"]
        FIREFLY_PROTO["Firefly<br/>Protocol Implementation"]
    end
    
    subgraph "Network Interface"
        VIRTNIC["VirtNic<br/>Virtual NIC"]
        NIC["Firefly NIC<br/>Component"]
    end
    
    subgraph "Network"
        MERLIN["Merlin<br/>Network"]
    end
    
    EMBER --> HERMES
    ZODIAC --> HERMES
    HERMES --> FIREFLY_PROTO
    FIREFLY_PROTO --> VIRTNIC
    VIRTNIC --> NIC
    NIC --> MERLIN
```

Sources: [src/sst/elements/hermes/Makefile.am:1-28](), [src/sst/elements/firefly/Makefile.am:1-186](), [src/sst/elements/ember/test/EmberEP.py:1-222]()

## Node Allocation and Mapping

Ember provides several strategies for mapping ranks to nodes in the simulation:

### Node Mapping Strategies

1. **Linear**: Sequential assignment of ranks to nodes
2. **Random**: Random assignment of ranks to nodes
3. **Custom**: User-defined mapping through a mapping file
4. **QoS-based**: Quality of Service based mapping for network traffic classes

```mermaid
graph LR
    subgraph "Node Mapping"
        LINEAR["Linear<br/>Mapping"]
        RANDOM["Random<br/>Mapping"]
        CUSTOM["Custom<br/>Mapping"]
        QOS["QoS-based<br/>Mapping"]
    end
    
    subgraph "Generator Functions"
        GEN_LINEAR["generateNidListRange"]
        GEN_RANDOM["generateNidListRandom"]
        GEN_INTERVAL["generateNidListInterval"]
        GEN_QOS["generateNidListQOS"]
    end
    
    LINEAR --> GEN_LINEAR
    RANDOM --> GEN_RANDOM
    CUSTOM --> GEN_INTERVAL
    QOS --> GEN_QOS
```

Sources: [src/sst/elements/ember/test/generateNidListQOS.py:1-157](), [src/sst/elements/ember/test/generateNidListRandom.py:1-17](), [src/sst/elements/ember/test/networkConfig.py:1-198]()

## Detailed Compute Models

Ember supports integration with detailed compute models to provide more accurate simulation of computation phases between communication events.

```mermaid
graph TB
    subgraph "Ember"
        MOTIF["Ember<br/>Motif"]
        COMPUTE_EV["ComputeEvent"]
        DETAILED_EV["DetailedComputeEvent"]
    end
    
    subgraph "Detailed Models"
        BASIC["BasicDetailedModel"]
        SHMEM["ShmemDetailedModel"]
        MIRANDA["Miranda<br/>CPU Model"]
    end
    
    subgraph "Memory System"
        CACHE["Cache<br/>Hierarchy"]
        MEM["Memory<br/>Controller"]
    end
    
    MOTIF --> COMPUTE_EV
    MOTIF --> DETAILED_EV
    DETAILED_EV --> BASIC
    DETAILED_EV --> SHMEM
    BASIC --> MIRANDA
    SHMEM --> MIRANDA
    MIRANDA --> CACHE
    CACHE --> MEM
```

Sources: [src/sst/elements/ember/test/detailedModel.py:1-27](), [src/sst/elements/ember/test/basicDetailedModel.py:1-145](), [src/sst/elements/ember/test/detailedShmemModel.py:1-160](), [src/sst/elements/thornhill/Makefile.am:1-32]()

### Detailed Model Types

1. **BasicDetailedModel**: Simple CPU and memory hierarchy model
2. **ShmemDetailedModel**: Model optimized for SHMEM operations
3. **Custom Models**: User-defined detailed models

The detailed models can be selectively applied to specific nodes or phases of the simulation to balance simulation accuracy and performance.

Sources: [src/sst/elements/ember/test/basicDetailedModelParams.py:1-91](), [src/sst/elements/ember/test/timingDetailedModelParams.py:1-90](), [src/sst/elements/ember/test/cramsimDetailedModelParams.py:1-90]()

## Platform-Specific Configurations

Ember includes pre-configured parameter sets for various HPC platforms:

1. **Default**: Generic parameters for basic simulations
2. **BGQ**: Parameters modeling IBM BlueGene/Q systems
3. **Chama**: Parameters for Chama system (with PSM or OpenIB)
4. **Network-specific**: Parameters optimized for specific network topologies
   - Dragonfly
   - Fat Tree
   - Torus
   - HyperX

Sources: [src/sst/elements/ember/test/bgqParams.py:1-98](), [src/sst/elements/ember/test/chamaPSMParams.py:1-80](), [src/sst/elements/ember/test/chamaOpenIBParams.py:1-80](), [src/sst/elements/ember/test/paramFiles/8k_dragonflyParams.py:1-116](), [src/sst/elements/ember/test/paramFiles/8k_fattreeParams.py:1-111](), [src/sst/elements/ember/test/paramFiles/8k_hyperxParams.py:1-115]()

## Example Workflow

A typical workflow for using Ember to simulate an application:

1. **Define Network**: Choose topology and configure network parameters
2. **Select Motifs**: Choose motifs that represent the application's communication pattern
3. **Configure Parameters**: Set up node mapping, detailed compute models, etc.
4. **Run Simulation**: Execute the simulation with SST
5. **Analyze Results**: Collect and analyze performance data

Example command line:
```
sst emberLoad.py --topo=fattree --shape=4,4:1 --numNodes=16 --numCores=1 \
    --cmdLine="Init" --cmdLine="Halo3D nx=32 ny=32 nz=32 iterations=10" --cmdLine="Fini"
```

Sources: [src/sst/elements/ember/test/emberLoad.py:1-523](), [src/sst/elements/ember/test/shmemSim.py:1-32]()

## Summary

The workload generation elements in SST provide flexible mechanisms for modeling application behavior in large-scale simulations:

- **Ember** offers synthetic motifs for common communication patterns
- **Zodiac** enables trace replay of real applications
- Both integrate with the network simulation through the Firefly NIC component
- Detailed compute models can be added for more accurate simulation
- Platform-specific parameter sets facilitate modeling of real systems

These components allow researchers and system designers to evaluate the performance of applications on future system architectures without requiring the full application code.

---

# Page: Ember Motif Generation Framework

# Ember Motif Generation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sst/elements/ember/Makefile.am](src/sst/elements/ember/Makefile.am)
- [src/sst/elements/ember/ember.cc](src/sst/elements/ember/ember.cc)
- [src/sst/elements/ember/shmem/motifs/emberShmemAtomicInc.h](src/sst/elements/ember/shmem/motifs/emberShmemAtomicInc.h)
- [src/sst/elements/ember/shmem/motifs/emberShmemAtomicIncV2.h](src/sst/elements/ember/shmem/motifs/emberShmemAtomicIncV2.h)
- [src/sst/elements/ember/shmem/motifs/emberShmemFAM_AtomicInc.h](src/sst/elements/ember/shmem/motifs/emberShmemFAM_AtomicInc.h)
- [src/sst/elements/ember/shmem/motifs/emberShmemFAM_Cswap.h](src/sst/elements/ember/shmem/motifs/emberShmemFAM_Cswap.h)
- [src/sst/elements/ember/shmem/motifs/emberShmemFAM_Gatherv.h](src/sst/elements/ember/shmem/motifs/emberShmemFAM_Gatherv.h)
- [src/sst/elements/ember/shmem/motifs/emberShmemFAM_Get2.h](src/sst/elements/ember/shmem/motifs/emberShmemFAM_Get2.h)
- [src/sst/elements/ember/shmem/motifs/emberShmemFAM_Put.h](src/sst/elements/ember/shmem/motifs/emberShmemFAM_Put.h)
- [src/sst/elements/ember/shmem/motifs/emberShmemFAM_Scatterv.h](src/sst/elements/ember/shmem/motifs/emberShmemFAM_Scatterv.h)
- [src/sst/elements/ember/shmem/motifs/emberShmemRing.h](src/sst/elements/ember/shmem/motifs/emberShmemRing.h)
- [src/sst/elements/ember/shmem/motifs/emberShmemRing2.h](src/sst/elements/ember/shmem/motifs/emberShmemRing2.h)
- [src/sst/elements/ember/test/EmberEP.py](src/sst/elements/ember/test/EmberEP.py)
- [src/sst/elements/ember/test/Tester.py](src/sst/elements/ember/test/Tester.py)
- [src/sst/elements/ember/test/basicDetailedModel.py](src/sst/elements/ember/test/basicDetailedModel.py)
- [src/sst/elements/ember/test/basicDetailedModelParams.py](src/sst/elements/ember/test/basicDetailedModelParams.py)
- [src/sst/elements/ember/test/bgqParams.py](src/sst/elements/ember/test/bgqParams.py)
- [src/sst/elements/ember/test/chamaOpenIBParams.py](src/sst/elements/ember/test/chamaOpenIBParams.py)
- [src/sst/elements/ember/test/chamaPSMParams.py](src/sst/elements/ember/test/chamaPSMParams.py)
- [src/sst/elements/ember/test/cramsimDetailedModelParams.py](src/sst/elements/ember/test/cramsimDetailedModelParams.py)
- [src/sst/elements/ember/test/defaultParams.py](src/sst/elements/ember/test/defaultParams.py)
- [src/sst/elements/ember/test/detailedModel.py](src/sst/elements/ember/test/detailedModel.py)
- [src/sst/elements/ember/test/detailedShmemModel.py](src/sst/elements/ember/test/detailedShmemModel.py)
- [src/sst/elements/ember/test/emberLoad.py](src/sst/elements/ember/test/emberLoad.py)
- [src/sst/elements/ember/test/generateNidListQOS.py](src/sst/elements/ember/test/generateNidListQOS.py)
- [src/sst/elements/ember/test/generateNidListRandom.py](src/sst/elements/ember/test/generateNidListRandom.py)
- [src/sst/elements/ember/test/loadFileParse.py](src/sst/elements/ember/test/loadFileParse.py)
- [src/sst/elements/ember/test/loadInfo.py](src/sst/elements/ember/test/loadInfo.py)
- [src/sst/elements/ember/test/loadQOS](src/sst/elements/ember/test/loadQOS)
- [src/sst/elements/ember/test/loadUtils.py](src/sst/elements/ember/test/loadUtils.py)
- [src/sst/elements/ember/test/networkConfig.py](src/sst/elements/ember/test/networkConfig.py)
- [src/sst/elements/ember/test/paramFiles/8k_dragonflyParams.py](src/sst/elements/ember/test/paramFiles/8k_dragonflyParams.py)
- [src/sst/elements/ember/test/paramFiles/8k_fattreeParams.py](src/sst/elements/ember/test/paramFiles/8k_fattreeParams.py)
- [src/sst/elements/ember/test/paramFiles/8k_hyperxParams.py](src/sst/elements/ember/test/paramFiles/8k_hyperxParams.py)
- [src/sst/elements/ember/test/paramUtils.py](src/sst/elements/ember/test/paramUtils.py)
- [src/sst/elements/ember/test/shmemSim.py](src/sst/elements/ember/test/shmemSim.py)
- [src/sst/elements/ember/test/timingDetailedModelParams.py](src/sst/elements/ember/test/timingDetailedModelParams.py)
- [src/sst/elements/ember/tests/testsuite_default_ember_otf2.py](src/sst/elements/ember/tests/testsuite_default_ember_otf2.py)
- [src/sst/elements/firefly/Makefile.am](src/sst/elements/firefly/Makefile.am)
- [src/sst/elements/hermes/Makefile.am](src/sst/elements/hermes/Makefile.am)
- [src/sst/elements/hermes/libhermes.c](src/sst/elements/hermes/libhermes.c)
- [src/sst/elements/thornhill/Makefile.am](src/sst/elements/thornhill/Makefile.am)
- [src/sst/elements/zodiac/Makefile.am](src/sst/elements/zodiac/Makefile.am)

</details>



The Ember Motif Generation Framework is a component of the SST (Structural Simulation Toolkit) Elements library that enables the creation and execution of synthetic communication patterns (motifs) for large-scale parallel application simulation. This framework allows users to model the communication behavior of applications without implementing their full computational logic, focusing instead on their communication characteristics.

## Purpose and Scope

This document covers:
- The architecture of the Ember motif generation system
- How motifs are defined, configured, and executed
- The relationship between Ember and other SST components
- Available motif types (MPI, SHMEM, and FAM)
- How to create and use motifs in simulations

For information about the Firefly NIC and Communication System that Ember uses for network communication, see [Firefly NIC and Communication System](#4.1).

## Architecture Overview

The Ember framework consists of several key components that work together to generate and execute communication motifs.

```mermaid
graph TB
    subgraph "Ember Framework"
        EmberEngine["EmberEngine Component"]
        EmberGenerator["EmberGenerator Base Class"]
        
        subgraph "Generator Types"
            MpiGen["embermpigen"]
            ShmemGen["emberShmemGen"]
        end
        
        subgraph "Motif Libraries"
            MpiMotifs["MPI Motifs"]
            ShmemMotifs["SHMEM Motifs"]
            FamMotifs["FAM Motifs"]
        end
        
        EmberEngine --> EmberGenerator
        EmberGenerator --> MpiGen
        EmberGenerator --> ShmemGen
        MpiGen --> MpiMotifs
        ShmemGen --> ShmemMotifs
        ShmemGen --> FamMotifs
    end
    
    subgraph "External Components"
        Firefly["Firefly Communication Layer"]
        Hermes["Hermes API"]
        Merlin["Merlin Network"]
    end
    
    EmberEngine --> Firefly
    Firefly --> Hermes
    Firefly --> Merlin
```

Sources: [src/sst/elements/ember/ember.cc:1-84](), [src/sst/elements/ember/Makefile.am:1-365]()

## Core Components

### EmberEngine

The EmberEngine is the main component that drives the execution of motifs. It loads and configures the appropriate generator based on the specified motif type and parameters.

### EmberGenerator

EmberGenerator is the base class for all motif generators. It provides the interface for generating events that represent communication operations.

```mermaid
classDiagram
    class EmberGenerator {
        +generate(evQ) bool
        +getName() string
    }
    
    class EmberMPIGenerator {
        +generate(evQ) bool
    }
    
    class EmberShmemGenerator {
        +generate(evQ) bool
    }
    
    EmberGenerator <|-- EmberMPIGenerator
    EmberGenerator <|-- EmberShmemGenerator
    
    EmberMPIGenerator <|-- EmberPingPongGenerator
    EmberMPIGenerator <|-- EmberAllreduceGenerator
    EmberMPIGenerator <|-- EmberHalo3DGenerator
    
    EmberShmemGenerator <|-- EmberShmemPutGenerator
    EmberShmemGenerator <|-- EmberShmemGetGenerator
    EmberShmemGenerator <|-- EmberShmemFAM_GetGenerator
```

Sources: [src/sst/elements/ember/embergen.h](), [src/sst/elements/ember/mpi/embermpigen.h](), [src/sst/elements/ember/shmem/emberShmemGen.h]()

## Motif Types

Ember supports three main types of motifs:

1. **MPI Motifs**: Simulate MPI communication patterns
2. **SHMEM Motifs**: Simulate OpenSHMEM communication patterns
3. **FAM (Fabric-Attached Memory) Motifs**: Simulate operations on shared memory regions

### MPI Motifs

MPI motifs simulate common Message Passing Interface communication patterns. These include:

- Point-to-point communication (Send/Recv)
- Collective operations (Allreduce, Bcast, etc.)
- Neighborhood communication patterns (Halo exchanges)
- Application-specific patterns (Sweep3D, LQCD, etc.)

Sources: [src/sst/elements/ember/Makefile.am:77-187]()

### SHMEM Motifs

SHMEM motifs simulate OpenSHMEM communication patterns, including:

- Put/Get operations
- Atomic operations
- Collective operations
- Synchronization operations

Sources: [src/sst/elements/ember/Makefile.am:226-255]()

### FAM Motifs

FAM motifs simulate operations on fabric-attached memory, including:

- Get/Put operations
- Atomic operations
- Scatter/Gather operations

Sources: [src/sst/elements/ember/Makefile.am:250-255](), [src/sst/elements/ember/shmem/motifs/emberShmemFAM_Get2.h:1-307](), [src/sst/elements/ember/shmem/motifs/emberShmemFAM_Put.h:1-100]()

## Motif Execution Flow

The following diagram illustrates the execution flow of an Ember motif:

```mermaid
sequenceDiagram
    participant User
    participant EmberLoad as "emberLoad.py"
    participant EmberEngine
    participant MotifGenerator
    participant Firefly
    participant Network

    User->>EmberLoad: Configure simulation
    EmberLoad->>EmberLoad: Parse motif parameters
    EmberLoad->>EmberEngine: Create and configure
    EmberEngine->>MotifGenerator: Create generator
    
    loop For each phase
        EmberEngine->>MotifGenerator: generate(evQ)
        MotifGenerator->>EmberEngine: Return events
        EmberEngine->>Firefly: Execute communication events
        Firefly->>Network: Transmit data
        Network-->>Firefly: Receive data
        Firefly-->>EmberEngine: Event completion
    end
    
    EmberEngine->>EmberLoad: Simulation complete
```

Sources: [src/sst/elements/ember/test/emberLoad.py:1-523](), [src/sst/elements/ember/emberengine.h]()

## Configuration and Usage

### Python Configuration

Ember simulations are typically configured using Python scripts. The main configuration script is `emberLoad.py`, which sets up the network topology, node configuration, and motif parameters.

Key configuration components include:

1. **Network Configuration**: Defines the network topology and parameters
2. **Node Configuration**: Defines the number of nodes and cores per node
3. **Motif Configuration**: Defines the communication patterns to simulate

Sources: [src/sst/elements/ember/test/emberLoad.py:1-523](), [src/sst/elements/ember/test/defaultParams.py:1-133]()

### Motif Parameters

Each motif has specific parameters that control its behavior. Common parameters include:

- **iterations**: Number of times to repeat the motif
- **messageSize**: Size of messages to send/receive
- **computeTime**: Simulated computation time between communications

Example motif configuration:

```python
motif = {
    'cmd': 'Halo3D26 nx=64 ny=64 nz=64 pex=4 pey=4 pez=4 iterations=10',
    'printStats': 1
}
```

Sources: [src/sst/elements/ember/test/emberLoad.py:68-72](), [src/sst/elements/ember/test/loadInfo.py:1-151]()

## Motif Loading System

The Ember framework includes a flexible system for loading and configuring motifs. This system allows users to define complex workloads with multiple motifs running on different nodes.

```mermaid
graph TD
    subgraph "Motif Loading System"
        LoadFile["Load File"]
        LoadInfo["LoadInfo Class"]
        EmberEP["EmberEP Class"]
        ParseLoadFile["ParseLoadFile Class"]
        
        LoadFile --> ParseLoadFile
        ParseLoadFile --> LoadInfo
        LoadInfo --> EmberEP
    end
    
    subgraph "Simulation Components"
        EmberEngine["EmberEngine"]
        Network["Network Topology"]
    end
    
    EmberEP --> EmberEngine
    EmberEP --> Network
```

Sources: [src/sst/elements/ember/test/loadInfo.py:1-151](), [src/sst/elements/ember/test/EmberEP.py:1-222](), [src/sst/elements/ember/test/loadFileParse.py:1-156]()

### Load File Format

Load files define the motifs to run on specific nodes. The format includes:

- **JOB_ID**: Unique identifier for the job
- **NID_LIST**: List of node IDs to run the job on
- **MOTIF**: Motif to run, with parameters

Example load file:

```
[JOB_ID] 1
[NID_LIST] 0-15
[MOTIF] Init
[MOTIF] Halo3D26 nx=64 ny=64 nz=64 pex=4 pey=4 pez=4 iterations=10
[MOTIF] Fini
```

Sources: [src/sst/elements/ember/test/loadFileParse.py:1-156](), [src/sst/elements/ember/test/loadQOS:1-56]()

## Network Integration

Ember integrates with the Merlin network simulator to model the communication network. The network configuration includes:

- **Topology**: Network topology (torus, fat tree, dragonfly, etc.)
- **Link Bandwidth**: Bandwidth of network links
- **Link Latency**: Latency of network links

```mermaid
graph TB
    subgraph "Ember"
        EmberEngine["EmberEngine"]
        EmberEP["EmberEP"]
    end
    
    subgraph "Firefly"
        VirtNic["VirtNic"]
        Nic["Nic"]
        Protocol["Protocol Handler"]
    end
    
    subgraph "Merlin"
        LinkControl["LinkControl"]
        Router["Router"]
        Network["Network"]
    end
    
    EmberEngine --> EmberEP
    EmberEP --> VirtNic
    VirtNic --> Nic
    Nic --> Protocol
    Nic --> LinkControl
    LinkControl --> Router
    Router --> Network
```

Sources: [src/sst/elements/ember/test/emberLoad.py:240-307](), [src/sst/elements/ember/test/networkConfig.py:1-197]()

## Example Motifs

### MPI Ping Pong

The MPI Ping Pong motif simulates a ping-pong communication pattern between two nodes, where messages are sent back and forth.

```python
motif = {
    'cmd': 'PingPong messageSize=1024 iterations=1000',
    'printStats': 1
}
```

### SHMEM Atomic Increment

The SHMEM Atomic Increment motif simulates atomic increment operations on remote memory locations.

```python
motif = {
    'cmd': 'ShmemAtomicIncInt dataSize=1000 updates=10000',
    'printStats': 1
}
```

Sources: [src/sst/elements/ember/shmem/motifs/emberShmemAtomicInc.h:1-431]()

### FAM Get

The FAM Get motif simulates get operations on fabric-attached memory.

```python
motif = {
    'cmd': 'ShmemFAM_Get2 totalBytes=1G getLoop=1000 blockSize=8192',
    'printStats': 1
}
```

Sources: [src/sst/elements/ember/shmem/motifs/emberShmemFAM_Get2.h:1-307]()

## Advanced Features

### Detailed Compute Models

Ember supports integration with detailed compute models to simulate computation between communication operations. This allows for more accurate simulation of application behavior.

```mermaid
graph TB
    subgraph "Ember"
        EmberEngine["EmberEngine"]
        DetailedCompute["Detailed Compute Event"]
    end
    
    subgraph "Detailed Model"
        Miranda["Miranda CPU"]
        MemHierarchy["Memory Hierarchy"]
    end
    
    EmberEngine --> DetailedCompute
    DetailedCompute --> Miranda
    Miranda --> MemHierarchy
```

Sources: [src/sst/elements/ember/test/detailedModel.py:1-27](), [src/sst/elements/ember/test/basicDetailedModel.py:1-145](), [src/sst/elements/ember/test/detailedShmemModel.py:1-160]()

### Quality of Service (QoS)

Ember supports quality of service features for network traffic, allowing different types of traffic to have different priorities.

```python
[PARAM] merlin:portcontrol:output_arb=merlin.arb.output.qos.multi
[PARAM] merlin:portcontrol:arbitration:qos_settings=[30,-1,30,-1,30,-1,-1,-1]
```

Sources: [src/sst/elements/ember/test/generateNidListQOS.py:1-157](), [src/sst/elements/ember/test/loadQOS:1-56]()

## Creating Custom Motifs

Users can create custom motifs by extending the appropriate generator class (EmberMPIGenerator or EmberShmemGenerator) and implementing the `generate()` method.

The `generate()` method is called repeatedly until it returns `true`, indicating that the motif has completed. Each call to `generate()` adds events to the event queue, which are then executed by the EmberEngine.

Example structure of a custom motif:

```cpp
class MyCustomMotif : public EmberMPIGenerator {
public:
    MyCustomMotif(SST::ComponentId_t id, Params& params) :
        EmberMPIGenerator(id, params, "MyCustomMotif"), m_phase(0) {
        // Parse parameters
    }
    
    bool generate(std::queue<EmberEvent*>& evQ) {
        switch(m_phase) {
            case 0:
                // Initialize
                enQ_init(evQ);
                break;
            case 1:
                // Perform communication
                enQ_send(evQ, ...);
                break;
            // More phases...
            case N:
                // Finalize
                enQ_fini(evQ);
                return true;  // Motif complete
        }
        m_phase++;
        return false;  // Motif not complete
    }
    
private:
    int m_phase;
    // Other member variables
};
```

Sources: [src/sst/elements/ember/mpi/motifs/emberpingpong.h](), [src/sst/elements/ember/shmem/motifs/emberShmemRing.h:1-133]()

## Conclusion

The Ember Motif Generation Framework provides a flexible and powerful system for simulating communication patterns in parallel applications. By separating communication patterns from computation, Ember allows users to focus on the aspects of application behavior that are most relevant to network performance.

The framework's integration with other SST components, such as Firefly and Merlin, enables end-to-end simulation of parallel applications, from the application layer down to the network hardware.

---

# Page: Specialized Simulation Elements

# Specialized Simulation Elements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sst/elements/balar/.gitignore](src/sst/elements/balar/.gitignore)
- [src/sst/elements/balar/Makefile.am](src/sst/elements/balar/Makefile.am)
- [src/sst/elements/balar/balarMMIO.cc](src/sst/elements/balar/balarMMIO.cc)
- [src/sst/elements/balar/balarMMIO.h](src/sst/elements/balar/balarMMIO.h)
- [src/sst/elements/balar/balar_packet.h](src/sst/elements/balar/balar_packet.h)
- [src/sst/elements/balar/configure.m4](src/sst/elements/balar/configure.m4)
- [src/sst/elements/balar/devNote.md](src/sst/elements/balar/devNote.md)
- [src/sst/elements/balar/dmaEngine.cc](src/sst/elements/balar/dmaEngine.cc)
- [src/sst/elements/balar/dmaEngine.h](src/sst/elements/balar/dmaEngine.h)
- [src/sst/elements/balar/testcpu/balarTestCPU.cc](src/sst/elements/balar/testcpu/balarTestCPU.cc)
- [src/sst/elements/balar/testcpu/balarTestCPU.h](src/sst/elements/balar/testcpu/balarTestCPU.h)
- [src/sst/elements/balar/tests/vectorAdd/.gitignore](src/sst/elements/balar/tests/vectorAdd/.gitignore)
- [src/sst/elements/balar/tests/vectorAdd/Makefile](src/sst/elements/balar/tests/vectorAdd/Makefile)
- [src/sst/elements/balar/util.cc](src/sst/elements/balar/util.cc)
- [src/sst/elements/balar/util.h](src/sst/elements/balar/util.h)
- [src/sst/elements/llyr/llyr.cc](src/sst/elements/llyr/llyr.cc)
- [src/sst/elements/llyr/llyr.h](src/sst/elements/llyr/llyr.h)
- [src/sst/elements/llyr/llyrHelpers.h](src/sst/elements/llyr/llyrHelpers.h)
- [src/sst/elements/llyr/llyrTypes.h](src/sst/elements/llyr/llyrTypes.h)
- [src/sst/elements/llyr/lsQueue.h](src/sst/elements/llyr/lsQueue.h)
- [src/sst/elements/llyr/mappers/llyrMapper.h](src/sst/elements/llyr/mappers/llyrMapper.h)
- [src/sst/elements/llyr/mappers/pyMapper.h](src/sst/elements/llyr/mappers/pyMapper.h)
- [src/sst/elements/llyr/mappers/simpleMapper.h](src/sst/elements/llyr/mappers/simpleMapper.h)
- [src/sst/elements/llyr/pes/complexPE.h](src/sst/elements/llyr/pes/complexPE.h)
- [src/sst/elements/llyr/pes/controlPE.h](src/sst/elements/llyr/pes/controlPE.h)
- [src/sst/elements/llyr/pes/dummyPE.h](src/sst/elements/llyr/pes/dummyPE.h)
- [src/sst/elements/llyr/pes/fpPE.h](src/sst/elements/llyr/pes/fpPE.h)
- [src/sst/elements/llyr/pes/intPE.h](src/sst/elements/llyr/pes/intPE.h)
- [src/sst/elements/llyr/pes/loadPE.h](src/sst/elements/llyr/pes/loadPE.h)
- [src/sst/elements/llyr/pes/logicPE.h](src/sst/elements/llyr/pes/logicPE.h)
- [src/sst/elements/llyr/pes/processingElement.h](src/sst/elements/llyr/pes/processingElement.h)
- [src/sst/elements/llyr/pes/storePE.h](src/sst/elements/llyr/pes/storePE.h)

</details>



This page provides an overview of specialized simulation components in SST-Elements that extend beyond the core CPU, memory, and network simulation capabilities. These components enable simulation of specialized hardware accelerators and unique computational architectures.

The specialized elements covered in this document include:
- Balar: A GPU simulation interface that connects SST with GPGPU-Sim
- Llyr: A dataflow architecture simulation framework

For information about CPU simulation elements, see [CPU Simulation Elements](#2). For network and communication elements, see [Network and Communication Elements](#4).

## Balar GPU Simulation Interface

Balar is a specialized component that enables GPU simulation within SST by interfacing with GPGPU-Sim, an external GPU simulator. It provides a bridge between SST's memory hierarchy and GPGPU-Sim's internal memory system, allowing for integrated CPU-GPU system simulation.

### Architecture Overview

```mermaid
graph TB
    subgraph "SST Simulation Environment"
        subgraph "CPU Components"
            VANADIS["Vanadis CPU"]
            TEST_CPU["BalarTestCPU"]
        end
        
        subgraph "Memory Hierarchy"
            L1["L1 Cache"]
            L2["L2 Cache"]
            MEM["Memory Controller"]
        end
        
        subgraph "Balar GPU Interface"
            MMIO["BalarMMIO<br/>MMIO Interface"]
            DMA["DMA Engine"]
            HANDLERS["BalarHandlers<br/>Request Handlers"]
        end
        
        subgraph "External GPU Simulator"
            GPGPUSIM["GPGPU-Sim"]
            GPU_CORES["GPU Cores"]
            GPU_MEM["GPU Memory System"]
        end
    end
    
    %% Connections
    VANADIS -- "CUDA API Calls" --> MMIO
    TEST_CPU -- "CUDA API Calls" --> MMIO
    MMIO -- "Memory Requests" --> L1
    L1 --> L2
    L2 --> MEM
    
    MMIO -- "DMA Requests" --> DMA
    DMA -- "Memory Transfers" --> MEM
    
    MMIO <-- "Callback Interface" --> GPGPUSIM
    MMIO -- "Memory Requests" --> GPU_CORES
    GPU_CORES --> GPU_MEM
    
    %% Component relationships
    MMIO -- "Uses" --> HANDLERS
```

Sources: [src/sst/elements/balar/balarMMIO.h](). [src/sst/elements/balar/balarMMIO.cc](). [src/sst/elements/balar/dmaEngine.h](). [src/sst/elements/balar/testcpu/balarTestCPU.h]().

### Key Components

#### BalarMMIO

The `BalarMMIO` component serves as the primary interface between SST and GPGPU-Sim. It provides a memory-mapped I/O interface that:

1. Receives CUDA API calls from CPU components
2. Translates these calls to GPGPU-Sim operations
3. Manages memory transfers between host and device
4. Handles callbacks from GPGPU-Sim when operations complete

```mermaid
classDiagram
    class BalarMMIO {
        +handleEvent(StandardMem::Request*)
        +handleGPUCache(StandardMem::Request*)
        +send_read_request_SST()
        +send_write_request_SST()
        +SST_callback_event_done()
        -mmio_iface: StandardMem*
        -gpu_to_cache_links: StandardMem**
        -pending_packets_per_stream: map
    }
    
    class BalarHandlers {
        +handle(StandardMem::Read*)
        +handle(StandardMem::Write*)
        +handle(StandardMem::ReadResp*)
        +handle(StandardMem::WriteResp*)
    }
    
    BalarMMIO --> BalarHandlers : uses
```

Sources: [src/sst/elements/balar/balarMMIO.h:56-225](). [src/sst/elements/balar/balarMMIO.cc:29-130]().

#### DMA Engine

The DMA Engine facilitates memory transfers between the host and GPU memory spaces:

- Handles large data transfers for CUDA memcpy operations
- Provides efficient movement of data between SST memory hierarchy and GPGPU-Sim
- Operates asynchronously to simulate realistic DMA behavior

```mermaid
graph TB
    subgraph "DMA Engine"
        DMA_CTRL["DMA Controller"]
        TRANSFER["Transfer Engine"]
        QUEUE["Request Queue"]
    end
    
    subgraph "Memory Interfaces"
        MMIO_IF["MMIO Interface"]
        MEM_IF["Memory Interface"]
    end
    
    DMA_CTRL --> QUEUE
    QUEUE --> TRANSFER
    TRANSFER --> MMIO_IF
    TRANSFER --> MEM_IF
    
    MMIO_IF -- "Control Registers" --> DMA_CTRL
    MEM_IF -- "Data Transfer" --> TRANSFER
```

Sources: [src/sst/elements/balar/dmaEngine.h:16-229](). [src/sst/elements/balar/dmaEngine.cc:27-100]().

#### BalarTestCPU

The `BalarTestCPU` component provides a testing framework for Balar:

- Generates CUDA API calls from trace files
- Verifies correctness of GPU operations
- Measures performance metrics
- Enables standalone testing without requiring a full CPU model

```mermaid
graph TB
    subgraph "BalarTestCPU"
        TRACE["CudaAPITraceParser"]
        HANDLER["mmioHandlers"]
        STATS["Statistics"]
    end
    
    TRACE -- "Generate CUDA Calls" --> CPU_CORE["CPU Core Logic"]
    CPU_CORE -- "Send to GPU" --> MEM_IF["Memory Interface"]
    MEM_IF -- "Responses" --> HANDLER
    HANDLER -- "Update" --> STATS
    
    MEM_IF -- "Connect to" --> BALAR["Balar GPU Interface"]
```

Sources: [src/sst/elements/balar/testcpu/balarTestCPU.h:47-169](). [src/sst/elements/balar/testcpu/balarTestCPU.cc:36-85]().

### CUDA API Flow

The following diagram illustrates how CUDA API calls flow through the Balar system:

```mermaid
sequenceDiagram
    participant CPU as CPU Component
    participant MMIO as BalarMMIO
    participant DMA as DMA Engine
    participant MEM as Memory Hierarchy
    participant GPGPU as GPGPU-Sim
    
    CPU->>MMIO: CUDA API Call
    MMIO->>GPGPU: Forward API Call
    
    alt Memory Transfer H2D
        MMIO->>DMA: Request H2D Transfer
        DMA->>MEM: Read Host Memory
        MEM-->>DMA: Data
        DMA->>GPGPU: Write Device Memory
        GPGPU-->>MMIO: H2D Transfer Complete
    end
    
    alt Kernel Execution
        GPGPU->>GPGPU: Execute Kernel
        GPGPU-->>MMIO: Kernel Complete
    end
    
    alt Memory Transfer D2H
        MMIO->>DMA: Request D2H Transfer
        DMA->>GPGPU: Read Device Memory
        GPGPU-->>DMA: Data
        DMA->>MEM: Write Host Memory
        MEM-->>DMA: Transfer Complete
        DMA-->>MMIO: D2H Transfer Complete
    end
    
    MMIO-->>CPU: API Call Complete
```

Sources: [src/sst/elements/balar/balarMMIO.cc:201-562](). [src/sst/elements/balar/testcpu/balarTestCPU.cc:293-367]().

### Memory System Integration

Balar integrates with SST's memory hierarchy to provide realistic memory system simulation:

- GPU memory requests are routed through SST's cache hierarchy
- Memory transfers use DMA for efficient data movement
- Coherence is maintained between CPU and GPU memory spaces

```mermaid
graph TB
    subgraph "CPU Side"
        CPU["CPU"]
        L1C["L1 Cache"]
        L2C["L2 Cache"]
    end
    
    subgraph "GPU Side"
        GPU["GPU Cores"]
        L1G["L1G Cache"]
        L2G["L2G Cache"]
    end
    
    subgraph "Shared Memory System"
        DIR["Directory Controller"]
        MEM["Memory Controller"]
        DRAM["DRAM"]
    end
    
    CPU --> L1C
    L1C --> L2C
    L2C --> DIR
    
    GPU --> L1G
    L1G --> L2G
    L2G --> DIR
    
    DIR --> MEM
    MEM --> DRAM
```

Sources: [src/sst/elements/balar/balarMMIO.cc:158-189](). [src/sst/elements/balar/balarMMIO.h:214-220]().

## Llyr Dataflow Simulation

Llyr is a specialized component for simulating dataflow architectures. It provides a flexible framework for modeling various dataflow computing paradigms, from coarse-grained to fine-grained dataflow systems.

### Architecture Overview

```mermaid
graph TB
    subgraph "Llyr Component"
        CONFIG["LlyrConfig"]
        MAPPER["LlyrMapper"]
        
        subgraph "Graphs"
            HW_GRAPH["Hardware Graph"]
            APP_GRAPH["Application Graph"]
            MAPPED_GRAPH["Mapped Graph"]
        end
        
        subgraph "Processing Elements"
            PE_INT["Integer PEs"]
            PE_FP["Floating Point PEs"]
            PE_LOGIC["Logic PEs"]
            PE_MEM["Memory PEs"]
            PE_CTRL["Control PEs"]
        end
        
        LS_QUEUE["Load/Store Queue"]
    end
    
    subgraph "Memory Interface"
        MEM_IF["StandardMem Interface"]
        CACHE["Cache Hierarchy"]
    end
    
    %% Connections
    CONFIG --> MAPPER
    MAPPER --> HW_GRAPH
    MAPPER --> APP_GRAPH
    MAPPER --> MAPPED_GRAPH
    
    MAPPED_GRAPH --> PE_INT
    MAPPED_GRAPH --> PE_FP
    MAPPED_GRAPH --> PE_LOGIC
    MAPPED_GRAPH --> PE_MEM
    MAPPED_GRAPH --> PE_CTRL
    
    PE_MEM --> LS_QUEUE
    LS_QUEUE --> MEM_IF
    MEM_IF --> CACHE
```

Sources: [src/sst/elements/llyr/llyr.h:39-165](). [src/sst/elements/llyr/llyr.cc:33-129]().

### Key Components

#### LlyrComponent

The main component that orchestrates the dataflow simulation:

- Constructs hardware and application graphs
- Maps application to hardware using a mapper
- Executes the dataflow computation
- Interfaces with the memory hierarchy

```mermaid
classDiagram
    class LlyrComponent {
        +init(phase: uint32_t)
        +setup()
        +finish()
        -tick(currentCycle: Cycle_t): bool
        -constructHardwareGraph(fileName: string)
        -constructSoftwareGraph(fileName: string)
        -doLoadStoreOps(numOps: uint32_t)
        -hardwareGraph_: LlyrGraph~opType~
        -applicationGraph_: LlyrGraph~AppNode~
        -mappedGraph_: LlyrGraph~ProcessingElement*~
        -llyr_mapper_: LlyrMapper*
        -configData_: LlyrConfig*
        -ls_queue_: LSQueue*
    }
    
    class LlyrMemHandlers {
        +handle(StandardMem::Read*)
        +handle(StandardMem::Write*)
        +handle(StandardMem::ReadResp*)
        +handle(StandardMem::WriteResp*)
    }
    
    LlyrComponent --> LlyrMemHandlers : uses
```

Sources: [src/sst/elements/llyr/llyr.h:39-165](). [src/sst/elements/llyr/llyr.cc:33-129]().

#### Processing Elements

Llyr includes various types of processing elements (PEs) that model different computational operations:

| PE Type | Description | Operations |
|---------|-------------|------------|
| IntPE | Integer arithmetic | ADD, SUB, MUL, DIV, REM |
| FpPE | Floating-point arithmetic | FADD, FSUB, FMUL, FDIV |
| LogicPE | Logical operations | AND, OR, XOR, NOT, SLL, SLR |
| LoadPE | Memory load operations | LD, LDADDR, STREAM_LD |
| StorePE | Memory store operations | ST, STADDR, STREAM_ST |
| ControlPE | Control flow operations | BUFFER, REPEATER, MERGE, SEL |
| ComplexPE | Complex operations | TSIN, TCOS, TTAN |

Each PE type implements the `ProcessingElement` interface with specialized behavior for its operation type.

```mermaid
classDiagram
    class ProcessingElement {
        <<abstract>>
        +doCompute(): bool
        +doSend(): bool
        +doReceive(data: LlyrData): bool
        +bindInputQueue(src: ProcessingElement*): uint32_t
        +bindOutputQueue(dst: ProcessingElement*): uint32_t
        #op_binding_: opType
        #processor_id_: uint32_t
        #pending_op_: bool
        #input_queues_: vector~LlyrQueue*~
        #output_queues_: vector~LlyrQueue*~
    }
    
    class IntProcessingElement {
        +doCompute(): bool
    }
    
    class FPProcessingElement {
        +doCompute(): bool
    }
    
    class LogicProcessingElement {
        +doCompute(): bool
    }
    
    class LoadProcessingElement {
        +doCompute(): bool
        +doReceive(data: LlyrData): bool
    }
    
    class StoreProcessingElement {
        +doCompute(): bool
        +doReceive(data: LlyrData): bool
    }
    
    ProcessingElement <|-- IntProcessingElement
    ProcessingElement <|-- FPProcessingElement
    ProcessingElement <|-- LogicProcessingElement
    ProcessingElement <|-- LoadProcessingElement
    ProcessingElement <|-- StoreProcessingElement
```

Sources: [src/sst/elements/llyr/pes/processingElement.h:54-576](). [src/sst/elements/llyr/pes/intPE.h:27-321](). [src/sst/elements/llyr/pes/fpPE.h:30-318](). [src/sst/elements/llyr/pes/logicPE.h:27-180](). [src/sst/elements/llyr/pes/loadPE.h:27-168](). [src/sst/elements/llyr/pes/storePE.h:29-214]().

#### Graph Mapping

Llyr uses a mapping system to map application graphs to hardware graphs:

- Hardware graph defines the available processing elements and their connections
- Application graph defines the computational dataflow
- Mapper assigns application nodes to hardware PEs
- Mapped graph represents the final execution plan

```mermaid
graph TB
    subgraph "Mapping Process"
        APP["Application Graph<br/>(Computation)"]
        HW["Hardware Graph<br/>(Resources)"]
        MAPPER["Mapper<br/>(Assignment)"]
        MAPPED["Mapped Graph<br/>(Execution)"]
    end
    
    APP --> MAPPER
    HW --> MAPPER
    MAPPER --> MAPPED
    
    subgraph "Mapper Types"
        SIMPLE["SimpleMapper<br/>(Basic Mapping)"]
        PY["PyMapper<br/>(Python-based Mapping)"]
    end
    
    MAPPER --- SIMPLE
    MAPPER --- PY
```

Sources: [src/sst/elements/llyr/mappers/llyrMapper.h:31-233](). [src/sst/elements/llyr/mappers/simpleMapper.h:28-233](). [src/sst/elements/llyr/mappers/pyMapper.h:45-233]().

### Dataflow Execution Model

Llyr implements a dataflow execution model where:

1. Processing elements (PEs) execute when all required inputs are available
2. Results are pushed to output queues
3. Connected PEs consume data from their input queues
4. Memory operations are handled through a load/store queue

```mermaid
sequenceDiagram
    participant PE1 as Source PE
    participant Q as Queue
    participant PE2 as Destination PE
    participant LSQ as Load/Store Queue
    participant MEM as Memory
    
    PE1->>Q: Push Data Token
    Q->>PE2: Data Available
    
    alt Memory Operation
        PE2->>LSQ: Request Memory Op
        LSQ->>MEM: Issue Memory Request
        MEM-->>LSQ: Memory Response
        LSQ-->>PE2: Return Data
    end
    
    PE2->>PE2: Process Data
    PE2->>Q: Push Result
```

Sources: [src/sst/elements/llyr/llyr.cc:215-286](). [src/sst/elements/llyr/pes/processingElement.h:215-350]().

### Memory System Integration

Llyr integrates with SST's memory hierarchy through the `StandardMem` interface:

- Load operations fetch data from memory
- Store operations write data to memory
- Memory requests are queued and managed through the LSQueue
- Memory responses are routed back to the requesting PE

```mermaid
graph TB
    subgraph "Llyr Component"
        PE_LD["Load PE"]
        PE_ST["Store PE"]
        LSQ["Load/Store Queue"]
        MEM_HANDLERS["LlyrMemHandlers"]
    end
    
    subgraph "Memory System"
        MEM_IF["StandardMem Interface"]
        CACHE["Cache Hierarchy"]
        MEM["Main Memory"]
    end
    
    PE_LD -- "Load Request" --> LSQ
    PE_ST -- "Store Request" --> LSQ
    
    LSQ -- "Issue Request" --> MEM_IF
    MEM_IF -- "Response" --> MEM_HANDLERS
    MEM_HANDLERS -- "Update" --> LSQ
    LSQ -- "Return Data" --> PE_LD
    
    MEM_IF -- "Memory Access" --> CACHE
    CACHE -- "Memory Access" --> MEM
```

Sources: [src/sst/elements/llyr/llyr.cc:288-365](). [src/sst/elements/llyr/lsQueue.h:1-100]().

## Comparison of Specialized Elements

| Feature | Balar | Llyr |
|---------|-------|------|
| **Architecture Type** | GPU | Dataflow |
| **External Dependencies** | GPGPU-Sim | None |
| **Memory Interface** | StandardMem | StandardMem |
| **Programming Model** | CUDA | Custom Dataflow |
| **Execution Model** | SIMT | Dataflow |
| **Primary Use Case** | CPU-GPU Heterogeneous Systems | Dataflow Accelerators |
| **Integration Method** | MMIO Interface | Direct Memory Interface |

Sources: [src/sst/elements/balar/balarMMIO.h:56-225](). [src/sst/elements/llyr/llyr.h:39-165]().

## Conclusion

The specialized simulation elements in SST provide capabilities for modeling advanced computing architectures beyond traditional CPUs:

- **Balar** enables integrated CPU-GPU simulation by connecting SST with GPGPU-Sim, allowing for realistic modeling of heterogeneous computing systems.

- **Llyr** provides a flexible framework for simulating dataflow architectures, supporting various computational models from coarse-grained to fine-grained dataflow.

These specialized elements extend SST's simulation capabilities to cover a broader range of modern computing architectures, enabling researchers to explore heterogeneous and specialized computing systems.

---

# Page: Balar GPU Simulation Interface

# Balar GPU Simulation Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sst/elements/balar/.gitignore](src/sst/elements/balar/.gitignore)
- [src/sst/elements/balar/Makefile.am](src/sst/elements/balar/Makefile.am)
- [src/sst/elements/balar/balarMMIO.cc](src/sst/elements/balar/balarMMIO.cc)
- [src/sst/elements/balar/balarMMIO.h](src/sst/elements/balar/balarMMIO.h)
- [src/sst/elements/balar/balar_packet.h](src/sst/elements/balar/balar_packet.h)
- [src/sst/elements/balar/configure.m4](src/sst/elements/balar/configure.m4)
- [src/sst/elements/balar/devNote.md](src/sst/elements/balar/devNote.md)
- [src/sst/elements/balar/dmaEngine.cc](src/sst/elements/balar/dmaEngine.cc)
- [src/sst/elements/balar/dmaEngine.h](src/sst/elements/balar/dmaEngine.h)
- [src/sst/elements/balar/testcpu/balarTestCPU.cc](src/sst/elements/balar/testcpu/balarTestCPU.cc)
- [src/sst/elements/balar/testcpu/balarTestCPU.h](src/sst/elements/balar/testcpu/balarTestCPU.h)
- [src/sst/elements/balar/tests/vectorAdd/.gitignore](src/sst/elements/balar/tests/vectorAdd/.gitignore)
- [src/sst/elements/balar/tests/vectorAdd/Makefile](src/sst/elements/balar/tests/vectorAdd/Makefile)
- [src/sst/elements/balar/util.cc](src/sst/elements/balar/util.cc)
- [src/sst/elements/balar/util.h](src/sst/elements/balar/util.h)

</details>



The Balar GPU Simulation Interface provides integration between the Structural Simulation Toolkit (SST) and GPGPU-Sim, enabling GPU simulation within SST's system-level simulation framework. This page documents the architecture, components, and interfaces of the Balar module, focusing on how it enables CUDA API calls to be intercepted, processed, and simulated through GPGPU-Sim.

## Overview

Balar connects SST's memory hierarchy to GPGPU-Sim through a memory-mapped I/O (MMIO) interface. This allows CPU components in SST to issue CUDA API calls that are then simulated by GPGPU-Sim, with memory accesses routed through SST's memory hierarchy simulation.

```mermaid
graph TB
    subgraph "SST Simulation Environment"
        CPU["CPU Component<br>(Vanadis/TestCPU)"]
        MEM["Memory Hierarchy<br>(memHierarchy)"]
        BALAR["BalarMMIO<br>Component"]
        DMA["DMA Engine"]
    end
    
    subgraph "External GPU Simulator"
        GPGPUSIM["GPGPU-Sim"]
    end
    
    CPU -- "CUDA API Calls" --> BALAR
    BALAR -- "Memory Requests" --> MEM
    BALAR -- "DMA Transfers" --> DMA
    DMA -- "Memory Access" --> MEM
    BALAR <-- "Callbacks" --> GPGPUSIM
    GPGPUSIM -- "Memory Requests" --> BALAR
    
    classDef default font-family:Arial;
```

Sources: [src/sst/elements/balar/balarMMIO.h](), [src/sst/elements/balar/balarMMIO.cc](), [src/sst/elements/balar/dmaEngine.h]()

## Key Components

### BalarMMIO Component

The BalarMMIO component is the core of the Balar interface, acting as a bridge between SST and GPGPU-Sim. It handles CUDA API calls from CPU components, translates them for GPGPU-Sim, and manages memory transfers between the host and device.

```mermaid
classDiagram
    class BalarMMIO {
        +handleEvent(Request* req)
        +handleGPUCache(Request* req)
        +send_read_request_SST()
        +send_write_request_SST()
        +SST_callback_event_done()
        -mmio_iface: StandardMem*
        -gpu_to_cache_links: StandardMem**
        -handlers: BalarHandlers*
        -pending_packets_per_stream: map
    }
    
    class BalarHandlers {
        +handle(Read* read)
        +handle(Write* write)
        +handle(ReadResp* resp)
        +handle(WriteResp* resp)
    }
    
    BalarMMIO *-- BalarHandlers
    
    classDef default font-family:Arial;
```

Sources: [src/sst/elements/balar/balarMMIO.h:56-225](), [src/sst/elements/balar/balarMMIO.cc:29-184]()

### DMA Engine

The DMA Engine facilitates memory transfers between SST's memory space and the simulator's memory space. It handles bulk data transfers for operations like `cudaMemcpy` and `cudaMemcpyAsync`.

```mermaid
classDiagram
    class DMAEngine {
        +handleEvent(Request* req)
        +tick(Cycle_t x)
        -mmio_iface: StandardMem*
        -mem_iface: StandardMem*
        -dma_requests: vector
    }
    
    class DMAHandlers {
        +handle(Write* write)
        +handle(ReadResp* resp)
        +handle(WriteResp* resp)
    }
    
    DMAEngine *-- DMAHandlers
    
    classDef default font-family:Arial;
```

Sources: [src/sst/elements/balar/dmaEngine.h:37-168](), [src/sst/elements/balar/dmaEngine.cc:27-318]()

### BalarTestCPU

The BalarTestCPU is a test component that can generate CUDA API calls from trace files, allowing for testing and validation of the Balar interface without requiring a full CPU simulator.

```mermaid
classDiagram
    class BalarTestCPU {
        +handleEvent(Request* ev)
        +clockTic(Cycle_t)
        +createGPUReqFromPacket()
        -memory: StandardMem*
        -gpuHandler: mmioHandlers*
        -trace_parser: CudaAPITraceParser*
    }
    
    class mmioHandlers {
        +handle(ReadResp* resp)
        +handle(WriteResp* resp)
    }
    
    class CudaAPITraceParser {
        +getNextCall()
        -traceStream: ifstream
        -initReqs: queue
        -dptr_map: map
        -func_map: map
    }
    
    BalarTestCPU *-- mmioHandlers
    BalarTestCPU *-- CudaAPITraceParser
    
    classDef default font-family:Arial;
```

Sources: [src/sst/elements/balar/testcpu/balarTestCPU.h:47-169](), [src/sst/elements/balar/testcpu/balarTestCPU.cc:36-96]()

## Communication Flow

The communication between SST components and GPGPU-Sim follows a specific protocol using memory-mapped I/O and DMA transfers.

```mermaid
sequenceDiagram
    participant CPU as "CPU Component"
    participant BALAR as "BalarMMIO"
    participant DMA as "DMA Engine"
    participant MEM as "Memory Hierarchy"
    participant GPGPU as "GPGPU-Sim"
    
    Note over CPU,GPGPU: CUDA API Call Flow
    
    CPU->>MEM: Write CUDA packet to scratch memory
    MEM-->>CPU: Write response
    CPU->>BALAR: Write to MMIO address (with scratch memory address)
    BALAR->>DMA: Request to read CUDA packet
    DMA->>MEM: Read from scratch memory
    MEM-->>DMA: Return CUDA packet
    DMA-->>BALAR: CUDA packet data
    BALAR->>GPGPU: Process CUDA call
    
    Note over BALAR,GPGPU: GPU Execution
    
    GPGPU->>BALAR: Memory read/write requests
    BALAR->>MEM: Forward to memory hierarchy
    MEM-->>BALAR: Memory response
    BALAR-->>GPGPU: Return data
    
    Note over BALAR,GPGPU: CUDA Call Completion
    
    GPGPU->>BALAR: Callback for completed operation
    BALAR->>DMA: Write results to memory (if needed)
    DMA->>MEM: Write data
    MEM-->>DMA: Write response
    DMA-->>BALAR: Transfer complete
    BALAR-->>CPU: Operation complete response
    
    classDef default font-family:Arial;
```

Sources: [src/sst/elements/balar/balarMMIO.cc:607-699](), [src/sst/elements/balar/testcpu/balarTestCPU.cc:193-367]()

## CUDA API Handling

Balar supports a wide range of CUDA API calls, which are processed through a packet-based communication system.

### CUDA Call Packet Structure

CUDA API calls are encapsulated in `BalarCudaCallPacket_t` structures, which contain the call ID and parameters.

```mermaid
classDiagram
    class BalarCudaCallPacket_t {
        +cuda_call_id: CudaAPI_t
        +isSSTmem: bool
        +cuda_malloc: struct
        +register_fatbin: struct
        +register_function: struct
        +cuda_memcpy: struct
        +cudaMemcpyAsync: struct
        +configure_call: struct
        +setup_argument: struct
        +cuda_launch: struct
        +...other CUDA calls
    }
    
    class BalarCudaCallReturnPacket_t {
        +cuda_call_id: CudaAPI_t
        +cuda_error: cudaError_t
        +is_cuda_call_done: bool
        +fat_cubin_handle: uint64_t
        +cudamalloc: struct
        +cudamemcpy: struct
        +...other return values
    }
    
    classDef default font-family:Arial;
```

Sources: [src/sst/elements/balar/balar_packet.h:116-351]()

### Supported CUDA Operations

Balar supports a comprehensive set of CUDA operations, including:

| Category | Operations |
|----------|------------|
| Memory Management | `cudaMalloc`, `cudaFree`, `cudaMemcpy`, `cudaMemcpyAsync`, `cudaMemcpyToSymbol`, `cudaMemcpyFromSymbol` |
| Kernel Execution | `cudaConfigureCall`, `cudaSetupArgument`, `cudaLaunch` |
| Synchronization | `cudaThreadSynchronize`, `cudaStreamSynchronize`, `cudaEventSynchronize` |
| Resource Management | `cudaRegisterFatBinary`, `cudaRegisterFunction`, `cudaRegisterVar`, `cudaRegisterTexture` |
| Stream/Event Handling | `cudaStreamCreate`, `cudaStreamDestroy`, `cudaEventCreate`, `cudaEventRecord`, `cudaEventElapsedTime` |

Sources: [src/sst/elements/balar/balar_packet.h:30-68](), [src/sst/elements/balar/balarMMIO.cc:201-562]()

## Memory Handling

Balar manages memory transfers between the host (SST) and device (GPGPU-Sim) memory spaces.

### Host-to-Device Transfers

For host-to-device transfers (`cudaMemcpy` with `cudaMemcpyHostToDevice`), Balar:
1. Reads data from SST memory space
2. Transfers it to GPGPU-Sim's memory space
3. Notifies the CPU when the transfer is complete

```mermaid
flowchart TD
    A["CPU issues cudaMemcpy H2D"] --> B["BalarMMIO receives request"]
    B --> C["DMA reads data from SST memory"]
    C --> D["Data transferred to GPGPU-Sim"]
    D --> E["GPGPU-Sim processes memory write"]
    E --> F["GPGPU-Sim signals completion"]
    F --> G["BalarMMIO notifies CPU"]
    
    classDef default font-family:Arial;
```

Sources: [src/sst/elements/balar/balarMMIO.cc:211-276]()

### Device-to-Host Transfers

For device-to-host transfers (`cudaMemcpy` with `cudaMemcpyDeviceToHost`), Balar:
1. Requests data from GPGPU-Sim
2. Uses DMA to write the data to SST memory space
3. Notifies the CPU when the transfer is complete

```mermaid
flowchart TD
    A["CPU issues cudaMemcpy D2H"] --> B["BalarMMIO receives request"]
    B --> C["Request sent to GPGPU-Sim"]
    C --> D["GPGPU-Sim reads memory"]
    D --> E["GPGPU-Sim signals completion with data"]
    E --> F["DMA writes data to SST memory"]
    F --> G["BalarMMIO notifies CPU"]
    
    classDef default font-family:Arial;
```

Sources: [src/sst/elements/balar/balarMMIO.cc:277-385]()

## GPU Memory Access

GPGPU-Sim accesses memory through Balar, which routes requests through SST's memory hierarchy.

```mermaid
flowchart TD
    A["GPU core issues memory request"] --> B["Request sent to BalarMMIO"]
    B --> C["BalarMMIO creates StandardMem request"]
    C --> D["Request sent to memory hierarchy"]
    D --> E["Memory hierarchy processes request"]
    E --> F["Response returns to BalarMMIO"]
    F --> G["BalarMMIO forwards to GPGPU-Sim"]
    
    classDef default font-family:Arial;
```

Sources: [src/sst/elements/balar/balarMMIO.cc:158-189](), [src/sst/elements/balar/balarMMIO.cc:581-596]()

## Stream Management

Balar implements a lightweight stream management system to handle CUDA streams correctly.

```mermaid
classDiagram
    class BalarMMIO {
        -pending_packets_per_stream: map<cudaStream_t, queue<BalarCudaCallPacket_t*>>
        -cudalaunch_stream_stack: stack<cudaStream_t>
        +SST_callback_event_done()
    }
    
    classDef default font-family:Arial;
```

Each CUDA stream has its own queue of pending operations, ensuring correct ordering of operations within a stream. When GPGPU-Sim completes an operation, it calls back to Balar with the associated stream, allowing Balar to process the next operation in that stream.

Sources: [src/sst/elements/balar/balarMMIO.h:176-183](), [src/sst/elements/balar/balarMMIO.cc:201-562]()

## Integration with SST

Balar integrates with SST through the component system and standardized interfaces.

### Component Registration

Balar registers itself as an SST component with the necessary parameters and interfaces:

```mermaid
classDiagram
    class BalarMMIO {
        <<SST Component>>
        +SST_ELI_REGISTER_COMPONENT()
        +SST_ELI_DOCUMENT_PARAMS()
        +SST_ELI_DOCUMENT_SUBCOMPONENT_SLOTS()
        +SST_ELI_DOCUMENT_PORTS()
    }
    
    classDef default font-family:Arial;
```

Sources: [src/sst/elements/balar/balarMMIO.h:58-76]()

### Memory Interfaces

Balar uses SST's StandardMem interface to communicate with the memory hierarchy:

```mermaid
flowchart TD
    A["BalarMMIO"] -- "mmio_iface" --> B["StandardMem Interface"]
    A -- "gpu_to_cache_links[i]" --> C["StandardMem Interface (per GPU core)"]
    B --> D["Memory Hierarchy"]
    C --> D
    
    classDef default font-family:Arial;
```

Sources: [src/sst/elements/balar/balarMMIO.h:208-220](), [src/sst/elements/balar/balarMMIO.cc:74-121]()

## Usage Example

A typical usage of Balar involves:

1. Creating a CPU component (Vanadis or BalarTestCPU)
2. Creating a BalarMMIO component
3. Creating memory hierarchy components
4. Connecting them together
5. Running CUDA applications

The following Python configuration snippet illustrates this setup:

```python
# Example (not actual code)
cpu = sst.Component("cpu", "balar.BalarTestCPU")
cpu.addParams({
    "gpu_addr": "0x1000",
    "scratch_mem_addr": "0x2000",
    "trace_file": "cuda_calls.trace",
    "cuda_executable": "./vectorAdd"
})

gpu = sst.Component("gpu", "balar.balarMMIO")
gpu.addParams({
    "base_addr": "0x1000",
    "mmio_size": "512",
    "gpu_cores": "1",
    "cuda_executable": "./vectorAdd"
})

# Connect components
sst.Link("cpu_gpu_link").connect(
    (cpu, "memory", "1ns"),
    (gpu, "mmio_iface", "1ns")
)
```

Sources: [src/sst/elements/balar/devNote.md:9-15]()

## Testing and Validation

Balar includes a test framework with:

1. BalarTestCPU for generating CUDA API calls from traces
2. Validation of memory transfers by comparing simulated results with reference data
3. Statistics collection for performance analysis

```mermaid
flowchart TD
    A["Test Trace File"] --> B["BalarTestCPU"]
    B --> C["BalarMMIO"]
    C --> D["GPGPU-Sim"]
    D --> E["Memory Hierarchy"]
    D --> F["Results"]
    G["Reference Data"] --> H["Comparison"]
    F --> H
    H --> I["Statistics"]
    
    classDef default font-family:Arial;
```

Sources: [src/sst/elements/balar/testcpu/balarTestCPU.cc:234-281](), [src/sst/elements/balar/devNote.md:31-47]()

## Limitations and Future Work

Current limitations and areas for future development include:

1. Automated generation of CUDA call traces
2. Enhanced stream operation handling
3. Improved memory subsystem configuration
4. Better statistics matching with the original Balar implementation

Sources: [src/sst/elements/balar/devNote.md:20-88]()

## Conclusion

The Balar GPU Simulation Interface provides a flexible and powerful way to integrate GPU simulation into SST's system-level simulation framework. By connecting SST with GPGPU-Sim through a memory-mapped I/O interface, Balar enables accurate simulation of heterogeneous CPU-GPU systems with detailed memory hierarchy modeling.

---

# Page: Llyr Dataflow Simulation

# Llyr Dataflow Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sst/elements/llyr/llyr.cc](src/sst/elements/llyr/llyr.cc)
- [src/sst/elements/llyr/llyr.h](src/sst/elements/llyr/llyr.h)
- [src/sst/elements/llyr/llyrHelpers.h](src/sst/elements/llyr/llyrHelpers.h)
- [src/sst/elements/llyr/llyrTypes.h](src/sst/elements/llyr/llyrTypes.h)
- [src/sst/elements/llyr/lsQueue.h](src/sst/elements/llyr/lsQueue.h)
- [src/sst/elements/llyr/mappers/llyrMapper.h](src/sst/elements/llyr/mappers/llyrMapper.h)
- [src/sst/elements/llyr/mappers/pyMapper.h](src/sst/elements/llyr/mappers/pyMapper.h)
- [src/sst/elements/llyr/mappers/simpleMapper.h](src/sst/elements/llyr/mappers/simpleMapper.h)
- [src/sst/elements/llyr/pes/complexPE.h](src/sst/elements/llyr/pes/complexPE.h)
- [src/sst/elements/llyr/pes/controlPE.h](src/sst/elements/llyr/pes/controlPE.h)
- [src/sst/elements/llyr/pes/dummyPE.h](src/sst/elements/llyr/pes/dummyPE.h)
- [src/sst/elements/llyr/pes/fpPE.h](src/sst/elements/llyr/pes/fpPE.h)
- [src/sst/elements/llyr/pes/intPE.h](src/sst/elements/llyr/pes/intPE.h)
- [src/sst/elements/llyr/pes/loadPE.h](src/sst/elements/llyr/pes/loadPE.h)
- [src/sst/elements/llyr/pes/logicPE.h](src/sst/elements/llyr/pes/logicPE.h)
- [src/sst/elements/llyr/pes/processingElement.h](src/sst/elements/llyr/pes/processingElement.h)
- [src/sst/elements/llyr/pes/storePE.h](src/sst/elements/llyr/pes/storePE.h)

</details>



This page documents the Llyr dataflow simulation component within SST Elements. Llyr provides a configurable dataflow architecture simulation capability that allows users to model and evaluate dataflow computing paradigms.

## Overview

Llyr is a specialized simulation element in SST that enables the modeling of dataflow architectures. Unlike traditional control-flow architectures where instructions are executed sequentially, dataflow architectures execute operations when their input data becomes available. Llyr implements this paradigm by providing a framework for defining, mapping, and simulating dataflow graphs on hardware resources.

The component supports various processing element types, memory operations, and control flow mechanisms that can be composed to create complex dataflow applications.

Sources:
[src/sst/elements/llyr/llyr.h:39-165]()
[src/sst/elements/llyr/llyr.cc:33-129]()

## Architecture

Llyr's architecture consists of several key components that work together to simulate dataflow execution:

```mermaid
graph TD
    subgraph "Llyr Component"
        LC["LlyrComponent"]
        HG["Hardware Graph"]
        AG["Application Graph"]
        MG["Mapped Graph"]
        LSQ["Load/Store Queue"]
        MM["Memory Interface"]
        MAP["Mapper"]
    end
    
    subgraph "Processing Elements"
        PE["ProcessingElement Base"]
        IPE["Integer PE"]
        FPE["Floating Point PE"]
        LPE["Logic PE"]
        CPE["Complex PE"]
        CTPE["Control PE"]
        LDPE["Load PE"]
        STPE["Store PE"]
    end
    
    subgraph "Memory System"
        MEM["Memory Interface"]
        MEMH["memHierarchy"]
    end
    
    LC --> HG
    LC --> AG
    LC --> MG
    LC --> LSQ
    LC --> MM
    LC --> MAP
    
    MAP --> MG
    
    MG --> PE
    PE --> IPE
    PE --> FPE
    PE --> LPE
    PE --> CPE
    PE --> CTPE
    PE --> LDPE
    PE --> STPE
    
    LDPE --> LSQ
    STPE --> LSQ
    LSQ --> MM
    MM --> MEMH
```

Sources:
[src/sst/elements/llyr/llyr.h:39-165]()
[src/sst/elements/llyr/llyr.cc:33-129]()
[src/sst/elements/llyr/pes/processingElement.h:54-165]()

## Core Components

### LlyrComponent

The `LlyrComponent` is the main class that orchestrates the dataflow simulation. It handles initialization, graph construction, mapping, and execution of the dataflow model.

Key responsibilities:
- Parsing hardware and application graph descriptions
- Initializing memory
- Managing the simulation clock
- Coordinating the execution of processing elements
- Handling memory operations through the load/store queue

Sources:
[src/sst/elements/llyr/llyr.h:39-165]()
[src/sst/elements/llyr/llyr.cc:33-129]()

### Graph Representation

Llyr uses three primary graph representations:

1. **Hardware Graph**: Represents the physical hardware topology
2. **Application Graph**: Represents the dataflow application
3. **Mapped Graph**: Represents the application mapped onto the hardware

```mermaid
graph LR
    subgraph "Graph Construction and Mapping"
        HW["Hardware Graph\n(LlyrGraph<opType>)"]
        APP["Application Graph\n(LlyrGraph<AppNode>)"]
        MAP["Mapper\n(LlyrMapper)"]
        MAPPED["Mapped Graph\n(LlyrGraph<ProcessingElement*>)"]
    end
    
    HW --> MAP
    APP --> MAP
    MAP --> MAPPED
```

Sources:
[src/sst/elements/llyr/llyr.h:148-150]()
[src/sst/elements/llyr/llyr.cc:108-121]()

### Processing Elements

Processing Elements (PEs) are the fundamental computational units in Llyr. Each PE implements a specific operation type and follows the dataflow execution model, where operations are executed when all required inputs are available.

The PE hierarchy includes:

- `ProcessingElement`: Base class for all PEs
- `IntProcessingElement`: Integer arithmetic operations
- `FPProcessingElement`: Floating-point operations
- `LogicProcessingElement`: Logical operations
- `ComplexProcessingElement`: Complex mathematical functions
- `ControlProcessingElement`: Control flow operations
- `LoadProcessingElement`: Memory load operations
- `StoreProcessingElement`: Memory store operations
- `DummyProcessingElement`: Placeholder PE

```mermaid
classDiagram
    ProcessingElement <|-- IntProcessingElement
    ProcessingElement <|-- FPProcessingElement
    ProcessingElement <|-- LogicProcessingElement
    ProcessingElement <|-- ComplexProcessingElement
    ProcessingElement <|-- ControlProcessingElement
    ProcessingElement <|-- LoadProcessingElement
    ProcessingElement <|-- StoreProcessingElement
    ProcessingElement <|-- DummyProcessingElement
    
    IntProcessingElement <|-- IntConstProcessingElement
    IntProcessingElement <|-- AdvIntProcessingElement
    LoadProcessingElement <|-- AdvLoadProcessingElement
    StoreProcessingElement <|-- AdvStoreProcessingElement
    LogicProcessingElement <|-- LogicConstProcessingElement
    
    class ProcessingElement {
        +opType op_binding_
        +uint32_t processor_id_
        +doCompute()
        +doReceive()
        +doSend()
        +bindInputQueue()
        +bindOutputQueue()
    }
```

Sources:
[src/sst/elements/llyr/pes/processingElement.h:54-165]()
[src/sst/elements/llyr/pes/intPE.h:27-653]()
[src/sst/elements/llyr/pes/fpPE.h:30-242]()
[src/sst/elements/llyr/pes/logicPE.h:27-486]()
[src/sst/elements/llyr/pes/complexPE.h:29-158]()
[src/sst/elements/llyr/pes/controlPE.h:30-650]()
[src/sst/elements/llyr/pes/loadPE.h:27-450]()
[src/sst/elements/llyr/pes/storePE.h:29-348]()
[src/sst/elements/llyr/pes/dummyPE.h:27-43]()

### Memory System

Llyr interfaces with SST's memory hierarchy through the `StandardMem` interface. Memory operations are managed through a Load/Store Queue (`LSQueue`) that tracks pending memory requests and handles responses.

```mermaid
sequenceDiagram
    participant PE as Processing Element
    participant LSQ as Load/Store Queue
    participant MI as Memory Interface
    participant MH as memHierarchy
    
    PE->>LSQ: Create memory request
    LSQ->>MI: Send request
    MI->>MH: Forward to memory system
    MH-->>MI: Response
    MI-->>LSQ: Handle response
    LSQ-->>PE: Return data
```

Sources:
[src/sst/elements/llyr/lsQueue.h:37-160]()
[src/sst/elements/llyr/llyr.cc:288-365]()

## Execution Model

Llyr implements a dataflow execution model where operations are executed when their input data is available. The execution follows these steps:

1. **Initialization**: Parse hardware and application graphs, initialize memory
2. **Mapping**: Map the application graph onto the hardware graph
3. **Execution**: On each clock tick:
   - Perform a breadth-first search (BFS) on the mapped graph
   - For each PE, check if inputs are available
   - If inputs are available, execute the PE's operation
   - Forward results to connected PEs
   - Process memory operations through the load/store queue

```mermaid
flowchart TD
    START["Start Clock Tick"] --> BFS["Begin BFS on Mapped Graph"]
    BFS --> VISIT["Visit Next PE"]
    VISIT --> LS["Process Load/Store Operations"]
    LS --> COMPUTE["Execute PE Compute"]
    COMPUTE --> SEND["Forward Results"]
    SEND --> CHECK{"More PEs?"}
    CHECK -->|Yes| VISIT
    CHECK -->|No| END["End Clock Tick"]
```

Sources:
[src/sst/elements/llyr/llyr.cc:215-286]()

## Data Types and Operations

Llyr supports a variety of data types and operations:

### Data Types

- `LlyrData`: A 64-bit data container (implemented as `std::bitset<64>`)
- `AppNode`: Application graph node containing operation type and arguments
- `HardwareNode`: Hardware graph node containing PE configuration

Sources:
[src/sst/elements/llyr/llyrTypes.h:28-165]()

### Operation Types

Llyr supports a comprehensive set of operations categorized as:

| Category | Operations |
|----------|------------|
| Memory | LD, LDADDR, STREAM_LD, ST, STADDR, STREAM_ST, ALLOCA |
| Logic | AND, OR, XOR, NOT, SLL, SLR, ROL, ROR, AND_IMM, OR_IMM |
| Comparison | EQ, NE, UGT, UGE, SGT, SGE, ULT, ULE, SLT, SLE |
| Integer | ADD, SUB, MUL, DIV, REM, ADDCONST, SUBCONST, MULCONST, DIVCONST, REMCONST, INC, INC_RST, ACC |
| Floating Point | FADD, FSUB, FMUL, FDIV, FMatMul |
| Complex | TSIN, TCOS, TTAN |
| Control | BUFFER, REPEATER, ROS, RNE, ROZ, ROO, ONEONAND, GATED_ONE, MERGE, FILTER, SEL, RET |

Sources:
[src/sst/elements/llyr/llyrTypes.h:82-158]()
[src/sst/elements/llyr/llyrHelpers.h:31-350]()

## Mappers

Mappers are responsible for mapping the application graph onto the hardware graph. Llyr provides different mapping strategies:

1. **SimpleMapper**: A basic mapping strategy that assigns application nodes to hardware nodes sequentially
2. **PyMapper**: A Python-based mapper that allows for custom mapping algorithms

```mermaid
graph TD
    subgraph "Mapper Hierarchy"
        LM["LlyrMapper\n(Abstract Base)"]
        SM["SimpleMapper"]
        PM["PyMapper"]
    end
    
    LM --> SM
    LM --> PM
    
    subgraph "Mapping Process"
        APP["Application Graph"]
        HW["Hardware Graph"]
        MAP["Mapper"]
        OUT["Mapped Graph"]
    end
    
    APP --> MAP
    HW --> MAP
    MAP --> OUT
```

Sources:
[src/sst/elements/llyr/mappers/llyrMapper.h:31-222]()
[src/sst/elements/llyr/mappers/simpleMapper.h:28-232]()
[src/sst/elements/llyr/mappers/pyMapper.h:45-650]()

## Configuration

Llyr is configured through SST's parameter system. Key configuration parameters include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| verbose | Output verbosity level | 0 |
| clock | Clock frequency | 1GHz |
| device_addr | Address of device (if not standalone) | 0 |
| starting_addr | Address of device memory | 0 |
| application | Application graph file | app.in |
| hardware_graph | Hardware graph file | grid.cfg |
| mapping_tool | External mapping tool | "" |
| mem_init | Memory initialization file | "" |
| ls_entries | Number of L/S entries to process each tick | 1 |
| queue_depth | Number of buffer elements | 256 |
| *_latency | Latency for different operation types | varies |

Sources:
[src/sst/elements/llyr/llyr.h:53-71]()
[src/sst/elements/llyr/llyr.cc:39-103]()

## Graph File Formats

### Hardware Graph

The hardware graph file defines the physical topology of processing elements. It uses a DOT-like format:

```
0 [op=ADD]
1 [op=MUL]
2 [op=DIV]
0 -- 1
1 -- 2
```

Sources:
[src/sst/elements/llyr/llyr.cc:392-451]()

### Application Graph

The application graph file defines the dataflow application. It specifies nodes with operation types and arguments, and edges representing data dependencies:

```
0 pe_type=ADD
1 pe_type=MUL, arg0=5
2 pe_type=DIV
0 -- 1
1 -- 2
```

Sources:
[src/sst/elements/llyr/llyr.cc:455-478]()
[src/sst/elements/llyr/llyr.cc:481-541]()

## Integration with SST

Llyr integrates with the broader SST ecosystem through:

1. **StandardMem Interface**: Connects to memory hierarchy components
2. **SST Component API**: Registers as a primary component
3. **Statistics**: Collects and reports performance metrics

```mermaid
graph TD
    subgraph "SST Framework"
        CORE["SST Core"]
        MEMH["memHierarchy"]
        STATS["Statistics"]
    end
    
    subgraph "Llyr Component"
        LLYR["LlyrComponent"]
        MEM["Memory Interface"]
        PE["Processing Elements"]
    end
    
    CORE --> LLYR
    LLYR --> MEM
    MEM --> MEMH
    LLYR --> STATS
    LLYR --> PE
```

Sources:
[src/sst/elements/llyr/llyr.h:44-86]()
[src/sst/elements/llyr/llyr.cc:56-72]()

## Example Workflow

1. Define hardware graph in a configuration file
2. Define application graph in an application file
3. Configure Llyr component in SST Python script
4. Run simulation
5. Analyze results

The simulation executes the dataflow application by propagating data tokens through the mapped graph, executing operations when inputs are available, and tracking memory operations through the load/store queue.

Sources:
[src/sst/elements/llyr/llyr.cc:167-204]()
[src/sst/elements/llyr/llyr.cc:215-286]()

## Conclusion

Llyr provides a flexible framework for simulating dataflow architectures within SST. Its modular design allows for various processing element types, memory operations, and mapping strategies, making it suitable for exploring different dataflow computing paradigms.

For more information on other specialized simulation elements in SST, see [Specialized Simulation Elements](#6).