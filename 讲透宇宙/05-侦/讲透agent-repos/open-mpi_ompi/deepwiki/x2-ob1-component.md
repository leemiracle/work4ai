<!-- source: DeepWiki mcp.deepwiki.com · repo open-mpi/ompi · extra page OB1 Component · fetched 2026-11-19 -->

# OB1 Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ompi/mca/pml/ob1/pml_ob1.c](ompi/mca/pml/ob1/pml_ob1.c)
- [ompi/mca/pml/ob1/pml_ob1.h](ompi/mca/pml/ob1/pml_ob1.h)
- [ompi/mca/pml/ob1/pml_ob1_component.c](ompi/mca/pml/ob1/pml_ob1_component.c)
- [ompi/mca/pml/ob1/pml_ob1_hdr.h](ompi/mca/pml/ob1/pml_ob1_hdr.h)
- [ompi/mca/pml/ob1/pml_ob1_irecv.c](ompi/mca/pml/ob1/pml_ob1_irecv.c)
- [ompi/mca/pml/ob1/pml_ob1_isend.c](ompi/mca/pml/ob1/pml_ob1_isend.c)
- [ompi/mca/pml/ob1/pml_ob1_rdma.c](ompi/mca/pml/ob1/pml_ob1_rdma.c)
- [ompi/mca/pml/ob1/pml_ob1_rdmafrag.c](ompi/mca/pml/ob1/pml_ob1_rdmafrag.c)
- [ompi/mca/pml/ob1/pml_ob1_rdmafrag.h](ompi/mca/pml/ob1/pml_ob1_rdmafrag.h)
- [ompi/mca/pml/ob1/pml_ob1_recvfrag.c](ompi/mca/pml/ob1/pml_ob1_recvfrag.c)
- [ompi/mca/pml/ob1/pml_ob1_recvfrag.h](ompi/mca/pml/ob1/pml_ob1_recvfrag.h)
- [ompi/mca/pml/ob1/pml_ob1_recvreq.c](ompi/mca/pml/ob1/pml_ob1_recvreq.c)
- [ompi/mca/pml/ob1/pml_ob1_recvreq.h](ompi/mca/pml/ob1/pml_ob1_recvreq.h)
- [ompi/mca/pml/ob1/pml_ob1_sendreq.c](ompi/mca/pml/ob1/pml_ob1_sendreq.c)
- [ompi/mca/pml/ob1/pml_ob1_sendreq.h](ompi/mca/pml/ob1/pml_ob1_sendreq.h)
- [opal/mca/btl/sm/btl_sm_send.c](opal/mca/btl/sm/btl_sm_send.c)

</details>



The OB1 Component is Open MPI's default Point-to-Point Messaging Layer (PML) implementation, providing reliable message passing with support for multiple transport protocols including eager send, rendezvous, and RDMA operations. This document covers the OB1 component's architecture, message protocols, request handling, and integration with the Byte Transfer Layer (BTL) framework.

For information about other PML implementations like UCX, see [UCX Component](#5.1.2). For details about the MTL framework used by some fabrics, see [MTL Framework](#5.1.3).

## Architecture Overview

The OB1 component implements a sophisticated multi-protocol messaging system that automatically selects the optimal transfer method based on message size, network capabilities, and buffer characteristics.

### Core Data Structures

```mermaid
graph TB
    subgraph "PML OB1 Module"
        PML["mca_pml_ob1_t<br/>Main module structure"]
        Component["mca_pml_ob1_component<br/>Component interface"]
    end
    
    subgraph "Request Management"
        SendReq["mca_pml_ob1_send_request_t<br/>Send request tracking"]
        RecvReq["mca_pml_ob1_recv_request_t<br/>Receive request tracking"]
        RecvFrag["mca_pml_ob1_recv_frag_t<br/>Incoming fragments"]
        RdmaFrag["mca_pml_ob1_rdma_frag_t<br/>RDMA operations"]
    end
    
    subgraph "Communication Protocols"
        EagerProto["Eager Protocol<br/>Small messages"]
        RndvProto["Rendezvous Protocol<br/>Large messages"]
        RdmaProto["RDMA Protocol<br/>High-performance transfers"]
    end
    
    subgraph "Headers"
        MatchHdr["mca_pml_ob1_match_hdr_t<br/>Message matching"]
        RndvHdr["mca_pml_ob1_rendezvous_hdr_t<br/>Rendezvous setup"]
        FragHdr["mca_pml_ob1_frag_hdr_t<br/>Fragment headers"]
    end
    
    PML --> SendReq
    PML --> RecvReq
    SendReq --> EagerProto
    SendReq --> RndvProto
    SendReq --> RdmaProto
    RecvReq --> RecvFrag
    RndvProto --> RdmaFrag
    
    EagerProto --> MatchHdr
    RndvProto --> RndvHdr
    RdmaProto --> FragHdr
```

**OB1 Component Architecture**

Sources: [ompi/mca/pml/ob1/pml_ob1.h:54-92](), [ompi/mca/pml/ob1/pml_ob1_sendreq.h:46-63](), [ompi/mca/pml/ob1/pml_ob1_recvreq.h:42-61]()

### Message Flow Pipeline

```mermaid
graph TB
    subgraph "Send Path"
        SendInit["MPI_Send/MPI_Isend"]
        SendAlloc["MCA_PML_OB1_SEND_REQUEST_ALLOC"]
        SendInit2["MCA_PML_OB1_SEND_REQUEST_INIT"]
        SendStart["MCA_PML_OB1_SEND_REQUEST_START"]
        
        SendInit --> SendAlloc
        SendAlloc --> SendInit2
        SendInit2 --> SendStart
    end
    
    subgraph "Protocol Selection"
        ProtoSelect["mca_pml_ob1_send_request_start_btl"]
        EagerCheck["Size < eager_limit?"]
        RndvCheck["RDMA capable?"]
        
        SendStart --> ProtoSelect
        ProtoSelect --> EagerCheck
        EagerCheck -->|Yes| EagerSend["Eager Send"]
        EagerCheck -->|No| RndvCheck
        RndvCheck -->|Yes| RdmaSend["RDMA Transfer"]
        RndvCheck -->|No| RndvSend["Rendezvous Send"]
    end
    
    subgraph "Receive Path"
        RecvPost["MPI_Recv/MPI_Irecv"]
        RecvAlloc["MCA_PML_OB1_RECV_REQUEST_ALLOC"]
        RecvInit2["MCA_PML_OB1_RECV_REQUEST_INIT"]
        RecvStart["MCA_PML_OB1_RECV_REQUEST_START"]
        
        RecvPost --> RecvAlloc
        RecvAlloc --> RecvInit2
        RecvInit2 --> RecvStart
    end
    
    subgraph "Matching Engine"
        FragArrive["mca_pml_ob1_recv_frag_callback_match"]
        MatchProc["mca_pml_ob1_recv_frag_match_proc"]
        MatchOne["match_one"]
        
        FragArrive --> MatchProc
        MatchProc --> MatchOne
        MatchOne --> RecvStart
    end
```

**Message Processing Pipeline**

Sources: [ompi/mca/pml/ob1/pml_ob1_sendreq.c:491-600](), [ompi/mca/pml/ob1/pml_ob1_recvfrag.c:453-500](), [ompi/mca/pml/ob1/pml_ob1_irecv.c:77-102]()

## Message Protocols

### Eager Protocol

The eager protocol is used for small messages that can be sent immediately without receiver acknowledgment. Messages are copied directly into pre-allocated buffers.

```mermaid
graph LR
    subgraph "Sender"
        App1["Application"]
        EagerSend["mca_pml_ob1_send_request_start_copy"]
        BTLSend["mca_bml_base_send"]
    end
    
    subgraph "Network"
        EagerMsg["MATCH Header + Data"]
    end
    
    subgraph "Receiver"
        EagerRecv["mca_pml_ob1_recv_frag_callback_match"]
        MatchEng["Matching Engine"]
        DataCopy["Data Copy to User Buffer"]
    end
    
    App1 --> EagerSend
    EagerSend --> BTLSend
    BTLSend --> EagerMsg
    EagerMsg --> EagerRecv
    EagerRecv --> MatchEng
    MatchEng --> DataCopy
```

**Eager Protocol Flow**

Sources: [ompi/mca/pml/ob1/pml_ob1_sendreq.c:609-700](), [ompi/mca/pml/ob1/pml_ob1_recvfrag.c:296-323]()

### Rendezvous Protocol

The rendezvous protocol is used for large messages, implementing a two-phase approach where the sender first sends a rendezvous request, waits for receiver acknowledgment, then transfers the data.

```mermaid
sequenceDiagram
    participant S as Sender
    participant R as Receiver
    
    Note over S,R: Rendezvous Protocol
    
    S->>R: RNDV Header (message info)
    Note over R: Match posted receive
    R->>S: ACK with transfer details
    S->>R: Data fragments
    Note over R: Assemble fragments
    R->>S: FIN (completion)
```

**Rendezvous Protocol Sequence**

Sources: [ompi/mca/pml/ob1/pml_ob1_sendreq.c:491-600](), [ompi/mca/pml/ob1/pml_ob1_recvreq.c:287-362]()

### RDMA Protocol

For high-performance networks supporting RDMA operations, OB1 can use remote memory access to transfer data directly between memory regions.

| Protocol Component | Function | Description |
|-------------------|----------|-------------|
| Registration | `mca_pml_ob1_rdma_btls` | Memory registration check |
| PUT Operation | `mca_pml_ob1_recv_request_put_frag` | Remote write to receiver |
| GET Operation | `mca_pml_ob1_recv_request_get_frag` | Remote read from sender |
| Completion | `mca_pml_ob1_rget_completion` | RDMA operation completion |

Sources: [ompi/mca/pml/ob1/pml_ob1_recvreq.c:449-547](), [ompi/mca/pml/ob1/pml_ob1_rdma.c:39-114]()

## Request Management

### Send Request Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Allocated: MCA_PML_OB1_SEND_REQUEST_ALLOC
    Allocated --> Initialized: MCA_PML_OB1_SEND_REQUEST_INIT
    Initialized --> Started: MCA_PML_OB1_SEND_REQUEST_START
    Started --> InProgress: Protocol selected
    InProgress --> Completing: Data transfer complete
    Completing --> MPIComplete: MCA_PML_OB1_SEND_REQUEST_MPI_COMPLETE
    MPIComplete --> PMLComplete: send_request_pml_complete
    PMLComplete --> [*]: MCA_PML_OB1_SEND_REQUEST_RETURN
    
    InProgress --> Failed: Transfer error
    Failed --> [*]: Error cleanup
```

**Send Request State Machine**

Sources: [ompi/mca/pml/ob1/pml_ob1_sendreq.h:187-200](), [ompi/mca/pml/ob1/pml_ob1_sendreq.h:258-293]()

### Receive Request Processing

The receive request handling includes message matching, fragment assembly, and completion tracking.

```mermaid
graph TB
    subgraph "Receive Request States"
        RecvPost["Posted Receive<br/>req_match_received = false"]
        RecvMatch["Matched<br/>req_match_received = true"]
        RecvProgress["In Progress<br/>req_bytes_received < req_bytes_packed"]
        RecvComplete["Complete<br/>recv_request_pml_complete"]
    end
    
    subgraph "Fragment Handling"
        FragArrive["Fragment Arrival"]
        FragMatch["Fragment Matching"]
        FragProcess["mca_pml_ob1_recv_request_progress_frag"]
        FragAssemble["Data Assembly"]
    end
    
    subgraph "Completion Check"
        CompCheck["recv_request_pml_complete_check"]
        BytesCheck["req_bytes_received >= req_bytes_packed"]
        MatchCheck["req_match_received == true"]
    end
    
    RecvPost --> RecvMatch
    RecvMatch --> RecvProgress
    RecvProgress --> RecvComplete
    
    FragArrive --> FragMatch
    FragMatch --> FragProcess
    FragProcess --> FragAssemble
    FragAssemble --> CompCheck
    
    CompCheck --> BytesCheck
    CompCheck --> MatchCheck
    BytesCheck --> RecvComplete
    MatchCheck --> RecvComplete
```

**Receive Request Processing Flow**

Sources: [ompi/mca/pml/ob1/pml_ob1_recvreq.h:209-222](), [ompi/mca/pml/ob1/pml_ob1_recvreq.c:557-605]()

## Fragment Management

### Out-of-Order Fragment Handling

OB1 implements sophisticated fragment ordering to handle out-of-order delivery while maintaining message semantics.

```mermaid
graph TB
    subgraph "Fragment Queues"
        UnexpQueue["Unexpected Queue<br/>unexpected_frags"]
        CantMatchQueue["Out-of-Order Queue<br/>frags_cant_match"]
        SpecificQueue["Posted Receives<br/>specific_receives"]
    end
    
    subgraph "Sequence Management"
        SeqCheck["Sequence Check<br/>hdr_seq vs expected_sequence"]
        SeqMatch["In Order"]
        SeqOOO["Out of Order"]
    end
    
    subgraph "Fragment Processing"
        FragCallback["mca_pml_ob1_recv_frag_callback_match"]
        FragMatch["mca_pml_ob1_recv_frag_match_proc"]
        OrderedInsert["ompi_pml_ob1_append_frag_to_ordered_list"]
    end
    
    FragCallback --> FragMatch
    FragMatch --> SeqCheck
    SeqCheck --> SeqMatch
    SeqCheck --> SeqOOO
    
    SeqMatch --> UnexpQueue
    SeqMatch --> SpecificQueue
    SeqOOO --> OrderedInsert
    OrderedInsert --> CantMatchQueue
```

**Fragment Ordering and Queue Management**

Sources: [ompi/mca/pml/ob1/pml_ob1_recvfrag.c:119-231](), [ompi/mca/pml/ob1/pml_ob1_recvfrag.c:443-451]()

### Header Types and Structure

| Header Type | Constant | Purpose | Key Fields |
|-------------|----------|---------|------------|
| Match | `MCA_PML_OB1_HDR_TYPE_MATCH` | Message matching | `hdr_ctx`, `hdr_src`, `hdr_tag`, `hdr_seq` |
| Rendezvous | `MCA_PML_OB1_HDR_TYPE_RNDV` | Large message setup | `hdr_msg_length`, `hdr_src_req` |
| Fragment | `MCA_PML_OB1_HDR_TYPE_FRAG` | Data fragments | `hdr_frag_offset`, `hdr_dst_req` |
| ACK | `MCA_PML_OB1_HDR_TYPE_ACK` | Acknowledgment | `hdr_send_offset`, `hdr_send_size` |
| PUT | `MCA_PML_OB1_HDR_TYPE_PUT` | RDMA put operation | `hdr_dst_ptr`, `hdr_dst_size` |

Sources: [ompi/mca/pml/ob1/pml_ob1_hdr.h:43-52](), [ompi/mca/pml/ob1/pml_ob1_hdr.h:104-152]()

## BTL Integration

### BTL Selection and Usage

```mermaid
graph TB
    subgraph "BML Endpoint"
        EagerBTLs["btl_eager<br/>Small message BTLs"]
        RdmaBTLs["btl_rdma<br/>RDMA capable BTLs"]
        SendBTLs["btl_send<br/>General send BTLs"]
    end
    
    subgraph "Protocol Mapping"
        EagerProto2["Eager Protocol"] --> EagerBTLs
        RndvProto2["Rendezvous Protocol"] --> SendBTLs
        RdmaProto2["RDMA Protocol"] --> RdmaBTLs
    end
    
    subgraph "BTL Operations"
        BTLSend["btl_send"]
        BTLSendi["btl_sendi"]
        BTLPut["btl_put"]
        BTLGet["btl_get"]
    end
    
    EagerBTLs --> BTLSend
    EagerBTLs --> BTLSendi
    SendBTLs --> BTLSend
    RdmaBTLs --> BTLPut
    RdmaBTLs --> BTLGet
```

**BTL Integration Architecture**

Sources: [ompi/mca/pml/ob1/pml_ob1_sendreq.c:78-149](), [ompi/mca/pml/ob1/pml_ob1_rdma.c:39-114]()

### Progress Engine

The OB1 progress engine handles pending operations and drives communication forward.

```mermaid
graph LR
    subgraph "Pending Queues"
        SendPending["send_pending"]
        RecvPending["recv_pending"]
        RdmaPending["rdma_pending"]
        PcktPending["pckt_pending"]
    end
    
    subgraph "Progress Functions"
        SendProgress["mca_pml_ob1_send_request_process_pending"]
        RecvProgress["mca_pml_ob1_recv_request_process_pending"]
        ProgressMacro["MCA_PML_OB1_PROGRESS_PENDING"]
    end
    
    SendPending --> SendProgress
    RecvPending --> RecvProgress
    RdmaPending --> SendProgress
    PcktPending --> ProgressMacro
```

**Progress Engine Components**

Sources: [ompi/mca/pml/ob1/pml_ob1_sendreq.c:50-96](), [ompi/mca/pml/ob1/pml_ob1_recvreq.c:52-69](), [ompi/mca/pml/ob1/pml_ob1.h:67-84]()

## Configuration and Parameters

Key OB1 configuration parameters control protocol behavior and performance characteristics:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `free_list_num` | 4 | Initial free list size |
| `send_pipeline_depth` | 3 | Send pipeline depth |
| `recv_pipeline_depth` | 4 | Receive pipeline depth |
| `max_rdma_per_request` | 4 | Max RDMA operations per request |
| `unexpected_limit` | 128 | Unexpected message buffer size |
| `use_all_rdma` | false | Use all available RDMA BTLs |

Sources: [ompi/mca/pml/ob1/pml_ob1_component.c:200-253]()

---

