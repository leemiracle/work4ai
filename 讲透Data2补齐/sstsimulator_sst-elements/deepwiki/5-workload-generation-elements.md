<!-- source: DeepWiki mcp.deepwiki.com · repo sstsimulator/sst-elements · page 5 Workload Generation Elements · fetched 2026-11-22 -->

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

