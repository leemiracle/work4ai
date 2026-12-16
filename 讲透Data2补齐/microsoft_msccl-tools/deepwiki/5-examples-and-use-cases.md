<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/msccl-tools · page 5 Examples and Use Cases · fetched 2026-11-22 -->

# Examples and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/mscclang/allgather_a100_pcie.py](examples/mscclang/allgather_a100_pcie.py)
- [examples/mscclang/allgather_allpairs.py](examples/mscclang/allgather_allpairs.py)
- [examples/mscclang/allreduce_a100_ncv4.py](examples/mscclang/allreduce_a100_ncv4.py)
- [examples/mscclang/allreduce_a100_pcie_hierarchical.py](examples/mscclang/allreduce_a100_pcie_hierarchical.py)
- [msccl/programs/allreduce_a100_ring.py](msccl/programs/allreduce_a100_ring.py)
- [msccl/programs/allreduce_allpairs.py](msccl/programs/allreduce_allpairs.py)
- [msccl/programs/alltoall_a100_8kp1.py](msccl/programs/alltoall_a100_8kp1.py)
- [msccl/programs/alltoall_a100_yifan.py](msccl/programs/alltoall_a100_yifan.py)

</details>



This page demonstrates real-world examples and patterns for implementing collective communication algorithms using MSCCL-tools. It covers practical implementations of core collective operations (AllReduce, AllGather, AllToAll) using different algorithmic approaches and hardware-specific optimizations.

For algorithm development guidance, see [Algorithm Development](#4). For MSCCLang language details, see [MSCCLang Programming Language](#3.2).

## Collective Communication Patterns

MSCCL-tools provides implementations for the three fundamental collective communication patterns, each with multiple algorithmic approaches optimized for different hardware configurations and data sizes.

### AllReduce Implementations

AllReduce operations combine data from all ranks and distribute the result to all ranks. The codebase includes several algorithmic approaches:

```mermaid
graph TB
    subgraph "AllReduce Algorithm Patterns"
        RING["Ring AllReduce<br/>allreduce_ring()"]
        ALLPAIRS["Allpairs AllReduce<br/>allreduce_allpairs()"]
        HIERARCHICAL["Hierarchical AllReduce<br/>hierarchical_allreduce()"]
    end
    
    subgraph "MSCCLang Constructs"
        CHUNK["chunk() References"]
        REDUCE["reduce() Operations"]
        COPY["copy() Operations"]
        BUFFER["Buffer Types<br/>input, output, scratch"]
    end
    
    subgraph "Hardware Optimizations"
        NVLINK["NVLINK Channels<br/>ch parameter"]
        THREADBLOCK["ThreadBlock Policy<br/>sendtb, recvtb"]
        PROTOCOL["NCCL Protocols<br/>LL, LL128, Simple"]
    end
    
    RING --> CHUNK
    ALLPAIRS --> CHUNK
    HIERARCHICAL --> CHUNK
    
    CHUNK --> REDUCE
    CHUNK --> COPY
    CHUNK --> BUFFER
    
    REDUCE --> NVLINK
    COPY --> THREADBLOCK
    BUFFER --> PROTOCOL
```

**Ring AllReduce Pattern**

The ring algorithm processes data in a circular fashion, reducing bandwidth requirements by only communicating with adjacent neighbors:

| Step | Operation | Code Pattern |
|------|-----------|--------------|
| Reduce Phase | `chunk().reduce()` | Each rank reduces with next rank in ring |
| Propagate Phase | `chunk().copy()` | Broadcast reduced chunks around ring |

**Allpairs AllReduce Pattern**

The allpairs approach uses direct communication between all rank pairs, optimized for small numbers of GPUs with high bandwidth interconnects:

| Phase | Operation | Data Movement |
|-------|-----------|---------------|
| Scatter | `copy()` to scratch | Send chunks to designated reducers |
| Reduce | `reduce()` with scratch | Local reduction at each rank |
| Gather | `copy()` from input | Broadcast reduced results |

Sources: [msccl/programs/allreduce_a100_ring.py:10-26](), [msccl/programs/allreduce_allpairs.py:6-29](), [examples/mscclang/allreduce_a100_ncv4.py:9-38]()

### AllGather Implementations

AllGather operations collect data from all ranks and distribute the complete dataset to all ranks:

```mermaid
graph LR
    subgraph "AllGather Patterns"
        ALLPAIRS_AG["Allpairs AllGather<br/>allgather_allpairs()"]
        HIER_AG["Hierarchical AllGather<br/>allgather_hier()"]
    end
    
    subgraph "Implementation Details"
        DIRECT["Direct Copy<br/>chunk().copy()"]
        STAGED["Staged Copy<br/>Multi-phase transfers"]
        REPLICATION["Interleaved Replication<br/>interleaved_replication=True"]
    end
    
    subgraph "Buffer Management"
        INPUT_BUF["Buffer.input"]
        OUTPUT_BUF["Buffer.output"]
        INDEX_CALC["Index Calculation<br/>get_dst_index()"]
    end
    
    ALLPAIRS_AG --> DIRECT
    HIER_AG --> STAGED
    
    DIRECT --> INPUT_BUF
    STAGED --> OUTPUT_BUF
    STAGED --> REPLICATION
    
    INPUT_BUF --> INDEX_CALC
    OUTPUT_BUF --> INDEX_CALC
```

**Allpairs AllGather**

Each rank directly sends its data chunk to all other ranks:

```python
# Pattern from allgather_allpairs.py
for r1 in range(gpus):
    for r2 in range(gpus):
        if r1 != r2:
            c = chunk(r1, Buffer.input, index, 1)
            c.copy(r2, Buffer.input, index, sendtb=r2, recvtb=r1)
```

**Hierarchical AllGather**

Uses staged transfers optimized for heterogeneous network topologies:

```python
# Pattern from allgather_a100_pcie.py
for chnk in range(2):
    for r in range(size):
        if ((r % 2) == chnk):
            c = chunk(r, Buffer.input, 0)
            c.copy(r + 1 - 2 * chnk, Buffer.output, r)
```

Sources: [examples/mscclang/allgather_allpairs.py:18-25](), [examples/mscclang/allgather_a100_pcie.py:18-31]()

### AllToAll Implementations

AllToAll operations exchange unique data between every pair of ranks, requiring sophisticated routing strategies:

```mermaid
graph TB
    subgraph "AllToAll Strategies"
        THREE_STEP["Three-Step AllToAll<br/>alltoall_three_step()"]
        HIERARCHICAL_AT["Hierarchical AllToAll<br/>alltoall_hierarchical()"]
    end
    
    subgraph "Multi-Node Optimization"
        LOCAL_GATHER["Local Gather Phase<br/>NVLINK transfers"]
        IB_TRANSFER["IB Transfer Phase<br/>Cross-node communication"]
        LOCAL_SCATTER["Local Scatter Phase<br/>Final distribution"]
    end
    
    subgraph "Routing Functions"
        RANK_CALC["RankFromNodeGpuPair()"]
        CROSS_NODE["CrossNodeGpus()"]
        BUFFER_KEY["Buffer Key Management"]
    end
    
    THREE_STEP --> LOCAL_GATHER
    THREE_STEP --> IB_TRANSFER  
    THREE_STEP --> LOCAL_SCATTER
    
    HIERARCHICAL_AT --> LOCAL_GATHER
    HIERARCHICAL_AT --> IB_TRANSFER
    
    LOCAL_GATHER --> RANK_CALC
    IB_TRANSFER --> CROSS_NODE
    LOCAL_SCATTER --> BUFFER_KEY
```

**Three-Step AllToAll Pattern**

Optimizes multi-node communication by minimizing expensive cross-node transfers:

| Phase | Communication | Optimization |
|-------|---------------|--------------|
| Local Gather | NVLINK | Collect node-destined data |
| Cross-Node Transfer | InfiniBand | Bulk transfer between nodes |
| Local Scatter | NVLINK | Distribute to final destinations |

**Key Routing Functions**

The implementation uses helper functions to manage complex multi-node topologies:

- `RankFromNodeGpuPair(n, g)`: Maps `(node, gpu)` pairs to global rank IDs
- `CrossNodeGpus(n1, n2)`: Determines which GPUs handle inter-node communication
- `AddChunk(ib_chunks, key, c)`: Groups chunks for efficient IB transfers

Sources: [msccl/programs/alltoall_a100_8kp1.py:6-79](), [msccl/programs/alltoall_a100_yifan.py:6-40]()

## Algorithmic Approaches and Optimization Patterns

Different algorithmic approaches offer trade-offs between bandwidth efficiency, latency, and hardware utilization:

### Ring vs Allpairs Trade-offs

| Algorithm | Bandwidth | Latency | Best For |
|-----------|-----------|---------|----------|
| Ring | O(1) per link | O(n) steps | Large n, limited bandwidth |
| Allpairs | O(n) per link | O(1) steps | Small n, high bandwidth |

### Hardware-Specific Optimizations

**ThreadBlock and Channel Management**

MSCCLang provides fine-grained control over GPU resources:

```python
# Manual threadblock assignment
ThreadblockPolicy.manual
sendtb=r2, recvtb=r1, ch=channel
```

**Protocol Selection**

Different NCCL protocols optimize for various data sizes and network characteristics:

- `Simple`: Basic protocol for large messages
- `LL`: Low-latency protocol for small messages  
- `LL128`: Optimized 128-byte protocol

**Interleaved Replication**

Enables overlapping communication and computation:

```python
with MSCCLProgram("algorithm", topology, collective, instances,
                  interleaved_replication=True, dependence_nop=True):
```

Sources: [examples/mscclang/allreduce_a100_ncv4.py:14-15](), [examples/mscclang/allgather_a100_pcie.py:16-17](), [msccl/programs/allreduce_a100_ring.py:7-9]()

## MSCCLang Usage Patterns

### Program Structure Template

All MSCCLang algorithms follow a consistent structure:

```mermaid
flowchart TD
    IMPORTS["Import Statements<br/>from msccl.language import *"]
    TOPOLOGY["Topology Definition<br/>fully_connected(gpus)"]
    COLLECTIVE["Collective Definition<br/>AllReduce(size, chunks, inplace)"]
    CONTEXT["MSCCLProgram Context<br/>with MSCCLProgram(...)"]
    ALGORITHM["Algorithm Implementation<br/>chunk(), copy(), reduce()"]
    OUTPUT["XML Generation<br/>XML(), Check()"]
    
    IMPORTS --> TOPOLOGY
    TOPOLOGY --> COLLECTIVE
    COLLECTIVE --> CONTEXT
    CONTEXT --> ALGORITHM
    ALGORITHM --> OUTPUT
    
    style CONTEXT fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ALGORITHM fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Common Code Patterns

**Chunk Operations**

- `chunk(rank, buffer, index, size)`: Create chunk reference
- `c.copy(dst_rank, dst_buffer, dst_index)`: Copy chunk between ranks
- `c.reduce(other_chunk)`: Perform reduction operation
- `c.split(n)`: Split chunk into n sub-chunks
- `c.group(other_chunk)`: Group chunks for bulk operations

**Buffer Management**

- `Buffer.input`: Source data buffer
- `Buffer.output`: Destination data buffer  
- `'scratch'`: Temporary scratch space
- Custom buffer names for routing: `f'copy_{node_id}'`

**Hardware Parameters**

- `sendtb`/`recvtb`: ThreadBlock assignment
- `ch`: Communication channel selection
- `protocol`: NCCL protocol choice

Sources: [examples/mscclang/allgather_allpairs.py:1-35](), [examples/mscclang/allreduce_a100_pcie_hierarchical.py:1-106](), [msccl/programs/alltoall_a100_8kp1.py:23-79]()

---

