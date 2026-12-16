<!-- source: DeepWiki mcp.deepwiki.com · repo open-mpi/ompi · extra page MTL Framework · fetched 2026-11-19 -->

# MTL Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/opal_check_ofi.m4](config/opal_check_ofi.m4)
- [ompi/mca/mtl/ofi/Makefile.am](ompi/mca/mtl/ofi/Makefile.am)
- [ompi/mca/mtl/ofi/configure.m4](ompi/mca/mtl/ofi/configure.m4)
- [ompi/mca/mtl/ofi/help-mtl-ofi.txt](ompi/mca/mtl/ofi/help-mtl-ofi.txt)
- [ompi/mca/mtl/ofi/mtl_ofi.c](ompi/mca/mtl/ofi/mtl_ofi.c)
- [ompi/mca/mtl/ofi/mtl_ofi.h](ompi/mca/mtl/ofi/mtl_ofi.h)
- [ompi/mca/mtl/ofi/mtl_ofi_compat.h](ompi/mca/mtl/ofi/mtl_ofi_compat.h)
- [ompi/mca/mtl/ofi/mtl_ofi_component.c](ompi/mca/mtl/ofi/mtl_ofi_component.c)
- [ompi/mca/mtl/ofi/mtl_ofi_endpoint.c](ompi/mca/mtl/ofi/mtl_ofi_endpoint.c)
- [ompi/mca/mtl/ofi/mtl_ofi_endpoint.h](ompi/mca/mtl/ofi/mtl_ofi_endpoint.h)
- [ompi/mca/mtl/ofi/mtl_ofi_improbe_opt.pm](ompi/mca/mtl/ofi/mtl_ofi_improbe_opt.pm)
- [ompi/mca/mtl/ofi/mtl_ofi_iprobe_opt.pm](ompi/mca/mtl/ofi/mtl_ofi_iprobe_opt.pm)
- [ompi/mca/mtl/ofi/mtl_ofi_irecv_opt.pm](ompi/mca/mtl/ofi/mtl_ofi_irecv_opt.pm)
- [ompi/mca/mtl/ofi/mtl_ofi_isend_opt.pm](ompi/mca/mtl/ofi/mtl_ofi_isend_opt.pm)
- [ompi/mca/mtl/ofi/mtl_ofi_mr.c](ompi/mca/mtl/ofi/mtl_ofi_mr.c)
- [ompi/mca/mtl/ofi/mtl_ofi_opt.h](ompi/mca/mtl/ofi/mtl_ofi_opt.h)
- [ompi/mca/mtl/ofi/mtl_ofi_request.h](ompi/mca/mtl/ofi/mtl_ofi_request.h)
- [ompi/mca/mtl/ofi/mtl_ofi_types.h](ompi/mca/mtl/ofi/mtl_ofi_types.h)
- [ompi/mca/osc/ucx/configure.m4](ompi/mca/osc/ucx/configure.m4)
- [ompi/mca/pml/ucx/configure.m4](ompi/mca/pml/ucx/configure.m4)
- [opal/mca/btl/ofi/Makefile.am](opal/mca/btl/ofi/Makefile.am)
- [opal/mca/btl/ofi/btl_ofi.h](opal/mca/btl/ofi/btl_ofi.h)
- [opal/mca/btl/ofi/btl_ofi_atomics.c](opal/mca/btl/ofi/btl_ofi_atomics.c)
- [opal/mca/btl/ofi/btl_ofi_component.c](opal/mca/btl/ofi/btl_ofi_component.c)
- [opal/mca/btl/ofi/btl_ofi_context.c](opal/mca/btl/ofi/btl_ofi_context.c)
- [opal/mca/btl/ofi/btl_ofi_endpoint.c](opal/mca/btl/ofi/btl_ofi_endpoint.c)
- [opal/mca/btl/ofi/btl_ofi_endpoint.h](opal/mca/btl/ofi/btl_ofi_endpoint.h)
- [opal/mca/btl/ofi/btl_ofi_frag.c](opal/mca/btl/ofi/btl_ofi_frag.c)
- [opal/mca/btl/ofi/btl_ofi_frag.h](opal/mca/btl/ofi/btl_ofi_frag.h)
- [opal/mca/btl/ofi/btl_ofi_module.c](opal/mca/btl/ofi/btl_ofi_module.c)
- [opal/mca/btl/ofi/btl_ofi_rdma.c](opal/mca/btl/ofi/btl_ofi_rdma.c)
- [opal/mca/btl/ofi/btl_ofi_rdma.h](opal/mca/btl/ofi/btl_ofi_rdma.h)
- [opal/mca/btl/ofi/configure.m4](opal/mca/btl/ofi/configure.m4)
- [opal/mca/btl/usnic/Makefile.am](opal/mca/btl/usnic/Makefile.am)
- [opal/mca/btl/usnic/configure.m4](opal/mca/btl/usnic/configure.m4)
- [opal/mca/common/ofi/Makefile.am](opal/mca/common/ofi/Makefile.am)
- [opal/mca/common/ofi/common_ofi.c](opal/mca/common/ofi/common_ofi.c)
- [opal/mca/common/ofi/common_ofi.h](opal/mca/common/ofi/common_ofi.h)
- [opal/mca/common/ofi/configure.m4](opal/mca/common/ofi/configure.m4)
- [opal/mca/common/ofi/help-common-ofi.txt](opal/mca/common/ofi/help-common-ofi.txt)
- [opal/mca/common/ofi/owner.txt](opal/mca/common/ofi/owner.txt)

</details>



The MTL (Message Transport Layer) Framework provides an alternative path for MPI point-to-point messaging that bypasses the PML layer and communicates directly with high-performance network fabrics. This document covers the MTL framework architecture and its primary implementation for OpenFabrics Interface (OFI). For information about the standard PML-based point-to-point messaging path, see [OB1 Component](#5.1.1) and [UCX Component](#5.1.2).

## Framework Architecture

The MTL framework sits between the MPI API layer and network transport layers, providing a streamlined path for point-to-point operations on fabrics that support advanced features like native tag matching.

```mermaid
graph TB
    subgraph "MPI API Layer"
        API["MPI_Send/MPI_Recv<br/>MPI_Isend/MPI_Irecv"]
    end
    
    subgraph "MTL Framework"
        MTL_Base["mca_mtl_base_module_t<br/>MTL Interface"]
        MTL_OFI["mca_mtl_ofi_module_t<br/>OFI MTL Implementation"]
    end
    
    subgraph "OFI MTL Components"
        Component["mca_mtl_ofi_component_t<br/>Component Management"]
        Endpoint["mca_mtl_ofi_endpoint_t<br/>Peer Connections"]
        Request["ompi_mtl_ofi_request_t<br/>Operation Tracking"]
        Context["mca_mtl_ofi_context_t<br/>Execution Contexts"]
    end
    
    subgraph "Fabric Layer"
        OFI["OpenFabrics Interface<br/>libfabric"]
        Provider["OFI Providers<br/>(EFA, PSM2, etc.)"]
    end
    
    API --> MTL_Base
    MTL_Base --> MTL_OFI
    MTL_OFI --> Component
    MTL_OFI --> Endpoint
    MTL_OFI --> Request
    MTL_OFI --> Context
    Component --> OFI
    OFI --> Provider
```

**Sources:** [ompi/mca/mtl/ofi/mtl_ofi.h:41-111](), [ompi/mca/mtl/ofi/mtl_ofi_types.h:115-118]()

## OFI MTL Implementation

The OFI MTL implementation leverages libfabric's advanced features including native tag matching, scalable endpoints, and completion queue data for efficient MPI communication.

### Core Module Structure

```mermaid
graph TB
    subgraph "mca_mtl_ofi_module_t"
        Base["base: mca_mtl_base_module_t<br/>MTL Interface"]
        Fabric["fabric: struct fid_fabric*<br/>Fabric Domain"]
        Domain["domain: struct fid_domain*<br/>Access Domain"]
        AV["av: struct fid_av*<br/>Address Vector"]
        Sep["sep: struct fid_ep*<br/>Scalable Endpoint"]
    end
    
    subgraph "Context Management"
        Contexts["ofi_ctxt: mca_mtl_ofi_context_t*<br/>Execution Contexts Array"]
        CommMap["comm_to_context: int*<br/>Communicator to Context Mapping"]
        ThreadCtx["total_ctxts_used: int<br/>Active Context Count"]
    end
    
    subgraph "Configuration"
        ThreadMultiple["mpi_thread_multiple: bool<br/>Thread Safety Mode"]
        NumContexts["num_ofi_contexts: int<br/>Context Count"]
        EnableSep["enable_sep: int<br/>Scalable Endpoint Enable"]
        ThreadGrouping["thread_grouping: int<br/>Thread Grouping Feature"]
    end
    
    Base --> Fabric
    Fabric --> Domain
    Domain --> AV
    Domain --> Sep
    Sep --> Contexts
    Contexts --> CommMap
    CommMap --> ThreadCtx
```

**Sources:** [ompi/mca/mtl/ofi/mtl_ofi_types.h:41-111](), [ompi/mca/mtl/ofi/mtl_ofi_component.c:95-118]()

## Component Initialization and Provider Selection

The MTL OFI component handles provider discovery, selection, and initialization through a sophisticated process that considers hardware locality and provider capabilities.

```mermaid
graph TB
    subgraph "Component Registration"
        Register["ompi_mtl_ofi_component_register()<br/>Parameter Setup"]
        Priority["param_priority = 25<br/>Component Priority"]
        TagMode["ofi_tag_mode<br/>Tag Format Selection"]
        Progress["control_progress/data_progress<br/>Progress Model"]
    end
    
    subgraph "Provider Selection"
        GetInfo["fi_getinfo()<br/>Provider Discovery"]
        Filter["select_ofi_provider()<br/>Hardware-Aware Selection"]
        Validate["Provider Validation<br/>Capability Checks"]
    end
    
    subgraph "Initialization Flow"
        InitDevice["mca_mtl_ofi_init_device()<br/>Device Setup"]
        InitSep["ompi_mtl_ofi_init_sep()<br/>Scalable Endpoint"]
        InitRegular["ompi_mtl_ofi_init_regular_ep()<br/>Regular Endpoint"]
        TagDefine["ompi_mtl_ofi_define_tag_mode()<br/>Tag Format Setup"]
    end
    
    Register --> GetInfo
    GetInfo --> Filter
    Filter --> Validate
    Validate --> InitDevice
    InitDevice --> InitSep
    InitDevice --> InitRegular
    InitDevice --> TagDefine
```

**Sources:** [ompi/mca/mtl/ofi/mtl_ofi_component.c:567-1480](), [ompi/mca/mtl/ofi/mtl_ofi_component.c:316-374]()

## Request Management and Operation Types

The MTL OFI implementation manages different types of MPI operations through a unified request structure with specialized callbacks for each operation type.

### Request Structure and Types

```mermaid
graph TB
    subgraph "ompi_mtl_ofi_request_t"
        Super["super: mca_mtl_request_t<br/>Base Request"]
        Type["type: ompi_mtl_ofi_request_type_t<br/>Operation Type"]
        Context["ctx: struct fi_context2<br/>OFI Context"]
        CompCount["completion_count: volatile int<br/>Completion Counter"]
    end
    
    subgraph "Callback Functions"
        EventCB["event_callback<br/>Success Handler"]
        ErrorCB["error_callback<br/>Error Handler"]
    end
    
    subgraph "Request Types"
        Send["OMPI_MTL_OFI_SEND<br/>Send Operations"]
        Recv["OMPI_MTL_OFI_RECV<br/>Receive Operations"]
        Ack["OMPI_MTL_OFI_ACK<br/>Acknowledgment"]
        Probe["OMPI_MTL_OFI_PROBE<br/>Probe Operations"]
    end
    
    subgraph "Memory Management"
        Buffer["buffer: void*<br/>Pack Buffer"]
        Length["length: size_t<br/>Buffer Size"]
        Convertor["convertor: opal_convertor_t*<br/>Data Converter"]
        MR["mr: ompi_mtl_ofi_reg_t*<br/>Memory Registration"]
    end
    
    Type --> Send
    Type --> Recv
    Type --> Ack
    Type --> Probe
    Super --> EventCB
    Super --> ErrorCB
    Buffer --> MR
```

**Sources:** [ompi/mca/mtl/ofi/mtl_ofi_request.h:32-98](), [ompi/mca/mtl/ofi/mtl_ofi.h:375-442]()

## Tag Format and Protocol Management

The OFI MTL implements sophisticated tag encoding schemes to pack MPI communicator ID, source rank, and message tag information into OFI tags, with different formats optimized for various provider capabilities.

### Tag Format Selection

```mermaid
graph TB
    subgraph "Tag Mode Selection"
        Auto["MTL_OFI_TAG_AUTO<br/>Automatic Selection"]
        Full["MTL_OFI_TAG_FULL<br/>FI_REMOTE_CQ_DATA"]
        Tag1["MTL_OFI_TAG_1<br/>Fallback Format"]
        Tag2["MTL_OFI_TAG_2<br/>Alternative Format"]
    end
    
    subgraph "Tag Format Structures"
        CQData["CQ Data Mode:<br/>30 bits CID + 32 bits Tag<br/>Source in CQ Data"]
        Format1["Format 1:<br/>12 bits CID + 18 bits Source + 32 bits Tag"]
        Format2["Format 2:<br/>24 bits CID + 18 bits Source + 20 bits Tag"]
    end
    
    subgraph "Protocol Bits"
        SyncSend["sync_send<br/>Synchronous Send Mark"]
        SyncAck["sync_send_ack<br/>Acknowledgment Mark"]
        ProtoMask["sync_proto_mask<br/>Protocol Mask"]
    end
    
    Auto --> Full
    Auto --> Tag1
    Full --> CQData
    Tag1 --> Format1
    Tag2 --> Format2
    
    CQData --> SyncSend
    Format1 --> SyncSend
    Format2 --> SyncSend
```

**Sources:** [ompi/mca/mtl/ofi/mtl_ofi_types.h:141-286](), [ompi/mca/mtl/ofi/mtl_ofi_component.c:377-419]()

## Scalable Endpoints and Context Management

For providers supporting scalable endpoints, the OFI MTL can create multiple transmit and receive contexts to improve multi-threaded performance and reduce lock contention.

### Context Architecture

```mermaid
graph TB
    subgraph "Scalable Endpoint Structure"
        SEP["sep: struct fid_ep*<br/>Scalable Endpoint"]
        NumCtx["num_ofi_contexts<br/>Context Count"]
        RxBits["rx_ctx_bits<br/>Context Bits"]
    end
    
    subgraph "Context Array"
        CtxArray["ofi_ctxt[i]<br/>Context Array"]
        TxEP["tx_ep: struct fid_ep*<br/>Transmit Context"]
        RxEP["rx_ep: struct fid_ep*<br/>Receive Context"]
        CQ["cq: struct fid_cq*<br/>Completion Queue"]
        Lock["context_lock: opal_mutex_t<br/>Thread Lock"]
    end
    
    subgraph "Context Mapping"
        CommCtx["comm_to_context[comm_id]<br/>Communicator Mapping"]
        Threshold["threshold_comm_context_id<br/>Round-robin Threshold"]
        TotalUsed["total_ctxts_used<br/>Active Context Count"]
    end
    
    SEP --> CtxArray
    CtxArray --> TxEP
    CtxArray --> RxEP
    CtxArray --> CQ
    CtxArray --> Lock
    NumCtx --> CommCtx
    CommCtx --> Threshold
```

**Sources:** [ompi/mca/mtl/ofi/mtl_ofi_types.h:29-39](), [ompi/mca/mtl/ofi/mtl_ofi_component.c:444-497](), [ompi/mca/mtl/ofi/mtl_ofi.c:48-166]()

## Progress and Completion Handling

The MTL OFI implementation provides efficient progress mechanisms with support for both single-threaded and multi-threaded operation modes.

```mermaid
graph TB
    subgraph "Progress Functions"
        Progress["ompi_mtl_ofi_progress()<br/>Main Progress Function"]
        CtxProgress["ompi_mtl_ofi_context_progress()<br/>Per-Context Progress"]
        NoInline["ompi_mtl_ofi_progress_no_inline()<br/>Registration Function"]
    end
    
    subgraph "Completion Processing"
        CQRead["fi_cq_read()<br/>Read Completions"]
        EventCB["ofi_req->event_callback<br/>Success Handler"]
        ErrorRead["fi_cq_readerr()<br/>Error Processing"]
        ErrorCB["ofi_req->error_callback<br/>Error Handler"]
    end
    
    subgraph "Threading Support"
        ThreadLocal["ompi_mtl_ofi_per_thread_ctx<br/>Thread-Local Context"]
        ContextLock["MTL_OFI_CONTEXT_LOCK<br/>Context Locking"]
        RoundRobin["Round-robin Context Selection<br/>Multi-threaded Progress"]
    end
    
    Progress --> CtxProgress
    CtxProgress --> CQRead
    CQRead --> EventCB
    CQRead --> ErrorRead
    ErrorRead --> ErrorCB
    Progress --> ThreadLocal
    ThreadLocal --> ContextLock
    ContextLock --> RoundRobin
```

**Sources:** [ompi/mca/mtl/ofi/mtl_ofi.h:133-269](), [ompi/mca/mtl/ofi/mtl_ofi.h:73-79]()

---

