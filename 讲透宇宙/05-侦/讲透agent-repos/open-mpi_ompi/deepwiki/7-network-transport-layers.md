<!-- source: DeepWiki mcp.deepwiki.com · repo open-mpi/ompi · page 7 Network Transport Layers · fetched 2026-11-19 -->

# Network Transport Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/opal_check_ofi.m4](config/opal_check_ofi.m4)
- [contrib/build-mca-comps-outside-of-tree/autogen.sh](contrib/build-mca-comps-outside-of-tree/autogen.sh)
- [contrib/build-mca-comps-outside-of-tree/btl_tcp2.addr.h](contrib/build-mca-comps-outside-of-tree/btl_tcp2.addr.h)
- [contrib/build-mca-comps-outside-of-tree/btl_tcp2.c](contrib/build-mca-comps-outside-of-tree/btl_tcp2.c)
- [contrib/build-mca-comps-outside-of-tree/btl_tcp2.h](contrib/build-mca-comps-outside-of-tree/btl_tcp2.h)
- [contrib/build-mca-comps-outside-of-tree/btl_tcp2_addr.h](contrib/build-mca-comps-outside-of-tree/btl_tcp2_addr.h)
- [contrib/build-mca-comps-outside-of-tree/btl_tcp2_component.c](contrib/build-mca-comps-outside-of-tree/btl_tcp2_component.c)
- [contrib/build-mca-comps-outside-of-tree/btl_tcp2_endpoint.c](contrib/build-mca-comps-outside-of-tree/btl_tcp2_endpoint.c)
- [contrib/build-mca-comps-outside-of-tree/btl_tcp2_endpoint.h](contrib/build-mca-comps-outside-of-tree/btl_tcp2_endpoint.h)
- [contrib/build-mca-comps-outside-of-tree/btl_tcp2_frag.c](contrib/build-mca-comps-outside-of-tree/btl_tcp2_frag.c)
- [contrib/build-mca-comps-outside-of-tree/btl_tcp2_frag.h](contrib/build-mca-comps-outside-of-tree/btl_tcp2_frag.h)
- [contrib/build-mca-comps-outside-of-tree/btl_tcp2_proc.c](contrib/build-mca-comps-outside-of-tree/btl_tcp2_proc.c)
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
- [opal/mca/btl/tcp/btl_tcp.c](opal/mca/btl/tcp/btl_tcp.c)
- [opal/mca/btl/tcp/btl_tcp.h](opal/mca/btl/tcp/btl_tcp.h)
- [opal/mca/btl/tcp/btl_tcp_addr.h](opal/mca/btl/tcp/btl_tcp_addr.h)
- [opal/mca/btl/tcp/btl_tcp_component.c](opal/mca/btl/tcp/btl_tcp_component.c)
- [opal/mca/btl/tcp/btl_tcp_endpoint.c](opal/mca/btl/tcp/btl_tcp_endpoint.c)
- [opal/mca/btl/tcp/btl_tcp_endpoint.h](opal/mca/btl/tcp/btl_tcp_endpoint.h)
- [opal/mca/btl/tcp/btl_tcp_frag.c](opal/mca/btl/tcp/btl_tcp_frag.c)
- [opal/mca/btl/tcp/btl_tcp_frag.h](opal/mca/btl/tcp/btl_tcp_frag.h)
- [opal/mca/btl/tcp/btl_tcp_hdr.h](opal/mca/btl/tcp/btl_tcp_hdr.h)
- [opal/mca/btl/tcp/btl_tcp_proc.c](opal/mca/btl/tcp/btl_tcp_proc.c)
- [opal/mca/btl/tcp/btl_tcp_proc.h](opal/mca/btl/tcp/btl_tcp_proc.h)
- [opal/mca/btl/tcp/help-mpi-btl-tcp.txt](opal/mca/btl/tcp/help-mpi-btl-tcp.txt)
- [opal/mca/btl/usnic/Makefile.am](opal/mca/btl/usnic/Makefile.am)
- [opal/mca/btl/usnic/configure.m4](opal/mca/btl/usnic/configure.m4)
- [opal/mca/common/ofi/Makefile.am](opal/mca/common/ofi/Makefile.am)
- [opal/mca/common/ofi/common_ofi.c](opal/mca/common/ofi/common_ofi.c)
- [opal/mca/common/ofi/common_ofi.h](opal/mca/common/ofi/common_ofi.h)
- [opal/mca/common/ofi/configure.m4](opal/mca/common/ofi/configure.m4)
- [opal/mca/common/ofi/help-common-ofi.txt](opal/mca/common/ofi/help-common-ofi.txt)
- [opal/mca/common/ofi/owner.txt](opal/mca/common/ofi/owner.txt)
- [opal/util/malloc.c](opal/util/malloc.c)

</details>



This page covers the low-level network transport implementations in Open MPI, specifically the Byte Transfer Layer (BTL) framework and its various transport implementations, as well as OpenFabrics Interface (OFI) integration used by both BTL and MTL components.

For information about higher-level point-to-point messaging layers, see [Point-to-Point Messaging](#5.1). For OpenSHMEM transport implementation details, see [SPML Layer](#6.1).

## BTL Framework Overview

The Byte Transfer Layer (BTL) provides a unified interface for point-to-point communication across different network transports. Each BTL component implements the same base interface while providing transport-specific optimizations for different networking technologies.

### BTL Architecture

```mermaid
graph TB
    subgraph "Upper Layers"
        PML["PML OB1<br/>mca_pml_ob1_module_t"]
        OSC["OSC Components<br/>mca_osc_*_module_t"]
    end
    
    subgraph "BTL Framework"
        BTL_BASE["BTL Base<br/>mca_btl_base_module_t"]
        BTL_COMP["BTL Component<br/>mca_btl_base_component_t"]
    end
    
    subgraph "BTL Implementations"
        TCP_BTL["TCP BTL<br/>mca_btl_tcp_module_t"]
        OFI_BTL["OFI BTL<br/>mca_btl_ofi_module_t"]
        USNIC_BTL["usNIC BTL<br/>mca_btl_usnic_module_t"]
    end
    
    subgraph "Network Interfaces"
        SOCKETS["TCP Sockets"]
        LIBFABRIC["Libfabric Providers"]
        USNIC_HW["Cisco usNIC Hardware"]
    end
    
    PML --> BTL_BASE
    OSC --> BTL_BASE
    BTL_BASE --> TCP_BTL
    BTL_BASE --> OFI_BTL
    BTL_BASE --> USNIC_BTL
    
    TCP_BTL --> SOCKETS
    OFI_BTL --> LIBFABRIC
    USNIC_BTL --> USNIC_HW
```

The BTL framework defines a standard interface with operations for:
- **Memory registration**: `btl_register_mem` and `btl_deregister_mem`
- **Send operations**: `btl_send`, `btl_sendi` (send immediate)
- **RDMA operations**: `btl_put`, `btl_get`
- **Atomic operations**: `btl_atomic_op`, `btl_atomic_fop`

Sources: [opal/mca/btl/btl.h](), [opal/mca/btl/base/base.h]()

### BTL Component Registration

```mermaid
graph TB
    INIT["mca_btl_base_open"]
    QUERY["Component Query Phase"]
    SELECT["Component Selection"]
    
    subgraph "TCP BTL Registration"
        TCP_REG["mca_btl_tcp_component_register"]
        TCP_OPEN["mca_btl_tcp_component_open"]
        TCP_INIT["mca_btl_tcp_component_init"]
    end
    
    subgraph "OFI BTL Registration"
        OFI_REG["mca_btl_ofi_component_register"]
        OFI_OPEN["mca_btl_ofi_component_open"]
        OFI_INIT["mca_btl_ofi_component_init"]
    end
    
    INIT --> QUERY
    QUERY --> TCP_REG
    QUERY --> OFI_REG
    SELECT --> TCP_OPEN
    SELECT --> OFI_OPEN
    TCP_OPEN --> TCP_INIT
    OFI_OPEN --> OFI_INIT
```

Each BTL component registers parameters and capabilities during the MCA framework initialization phase. The framework then selects appropriate BTLs based on available hardware and configuration.

Sources: [opal/mca/btl/base/btl_base_frame.c](), [opal/mca/btl/tcp/btl_tcp_component.c:99-350](), [opal/mca/btl/ofi/btl_ofi_component.c:137-232]()

## TCP BTL Implementation

The TCP BTL provides socket-based communication using standard TCP/IP networking. It supports both IPv4 and IPv6 and includes connection management, flow control, and interface selection capabilities.

### TCP BTL Components

```mermaid
graph TB
    subgraph "TCP BTL Core"
        TCP_MODULE["mca_btl_tcp_module_t<br/>Main BTL module"]
        TCP_COMPONENT["mca_btl_tcp_component_t<br/>Component structure"]
        TCP_ENDPOINT["mca_btl_tcp_endpoint_t<br/>Per-peer endpoint"]
    end
    
    subgraph "Process Management"
        TCP_PROC["mca_btl_tcp_proc_t<br/>Process representation"]
        TCP_ADDR["mca_btl_tcp_addr_t<br/>Address information"]
        ADDR_RESOLVE["Address Resolution<br/>mca_btl_tcp_proc_create"]
    end
    
    subgraph "Fragment Handling"
        TCP_FRAG["mca_btl_tcp_frag_t<br/>Message fragments"]
        FRAG_SEND["mca_btl_tcp_frag_send"]
        FRAG_RECV["mca_btl_tcp_frag_recv"]
    end
    
    subgraph "Connection Management"
        CONN_EST["Connection Establishment<br/>mca_btl_tcp_endpoint_start_connect"]
        SOCK_MGR["Socket Management<br/>Event-driven I/O"]
        PROGRESS["Progress Engine<br/>opal_event_base_t"]
    end
    
    TCP_MODULE --> TCP_ENDPOINT
    TCP_ENDPOINT --> TCP_PROC
    TCP_PROC --> TCP_ADDR
    TCP_PROC --> ADDR_RESOLVE
    
    TCP_ENDPOINT --> FRAG_SEND
    TCP_ENDPOINT --> FRAG_RECV
    TCP_FRAG --> FRAG_SEND
    TCP_FRAG --> FRAG_RECV
    
    TCP_ENDPOINT --> CONN_EST
    CONN_EST --> SOCK_MGR
    SOCK_MGR --> PROGRESS
```

Sources: [opal/mca/btl/tcp/btl_tcp.h:95-200](), [opal/mca/btl/tcp/btl_tcp_proc.c:60-100](), [opal/mca/btl/tcp/btl_tcp_endpoint.c:80-120]()

### TCP Interface Selection

The TCP BTL includes sophisticated interface selection and address resolution to optimize communication across different network topologies.

```mermaid
graph TB
    subgraph "Interface Discovery"
        IF_ENUM["Interface Enumeration<br/>opal_if_*"]
        IF_FILTER["Interface Filtering<br/>if_include/if_exclude"]
        IF_SELECT["Interface Selection<br/>mca_btl_tcp_create"]
    end
    
    subgraph "Address Resolution"
        MODEX["MODEX Exchange<br/>mca_btl_tcp_modex_addr_t"]
        PROC_CREATE["mca_btl_tcp_proc_create"]
        GRAPH_CREATE["mca_btl_tcp_proc_create_interface_graph"]
    end
    
    subgraph "Bipartite Matching"
        BP_GRAPH["opal_bp_graph_t<br/>Interface graph"]
        REACHABLE["opal_reachable_t<br/>Reachability analysis"]
        SOLVE["opal_bp_graph_solve_bipartite_assignment"]
    end
    
    IF_ENUM --> IF_FILTER
    IF_FILTER --> IF_SELECT
    
    MODEX --> PROC_CREATE
    PROC_CREATE --> GRAPH_CREATE
    GRAPH_CREATE --> BP_GRAPH
    BP_GRAPH --> REACHABLE
    REACHABLE --> SOLVE
```

The TCP BTL uses a bipartite graph algorithm to optimally match local and remote network interfaces based on reachability and bandwidth characteristics.

Sources: [opal/mca/btl/tcp/btl_tcp_component.c:486-800](), [opal/mca/btl/tcp/btl_tcp_proc.c:141-357](), [opal/util/bipartite_graph.h]()

## OFI/Libfabric Integration

Open MPI provides extensive integration with OpenFabrics Interface (OFI) through both BTL and MTL implementations, along with common infrastructure for provider selection and configuration.

### OFI Architecture Overview

```mermaid
graph TB
    subgraph "MPI Layer"
        PML_OB1["PML OB1"]
        PML_UCX["PML UCX"]
        MTL_OFI["MTL OFI<br/>ompi_mtl_ofi"]
        OSC_RDMA["OSC RDMA"]
    end
    
    subgraph "Open MPI Transport Layer"
        BTL_OFI["BTL OFI<br/>mca_btl_ofi_module_t"]
        MTL_OFI_MOD["MTL OFI Module<br/>mca_mtl_ofi_module_t"]
        COMMON_OFI["Common OFI<br/>opal_common_ofi_module_t"]
    end
    
    subgraph "Libfabric API"
        FI_FABRIC["struct fid_fabric"]
        FI_DOMAIN["struct fid_domain"]
        FI_EP["struct fid_ep"]
        FI_CQ["struct fid_cq"]
        FI_AV["struct fid_av"]
    end
    
    subgraph "OFI Providers"
        EFA["EFA Provider"]
        VERBS["Verbs Provider"]
        TCP["TCP Provider"]
        PSM2["PSM2 Provider"]
    end
    
    PML_OB1 --> BTL_OFI
    MTL_OFI --> MTL_OFI_MOD
    OSC_RDMA --> BTL_OFI
    
    BTL_OFI --> COMMON_OFI
    MTL_OFI_MOD --> COMMON_OFI
    
    COMMON_OFI --> FI_FABRIC
    FI_FABRIC --> FI_DOMAIN
    FI_DOMAIN --> FI_EP
    FI_DOMAIN --> FI_CQ
    FI_DOMAIN --> FI_AV
    
    FI_FABRIC --> EFA
    FI_FABRIC --> VERBS
    FI_FABRIC --> TCP
    FI_FABRIC --> PSM2
```

Sources: [opal/mca/common/ofi/common_ofi.h:29-55](), [ompi/mca/mtl/ofi/mtl_ofi_types.h:41-111](), [opal/mca/btl/ofi/btl_ofi.h:100-200]()

### OFI Provider Selection

```mermaid
graph TB
    subgraph "Configuration Phase"
        HINTS["struct fi_info hints<br/>Capability requirements"]
        FI_GETINFO["fi_getinfo()<br/>Provider discovery"]
        VALIDATE["validate_info()<br/>Provider validation"]
    end
    
    subgraph "Provider Filtering"
        INCLUDE["provider_include<br/>Whitelist filtering"]
        EXCLUDE["provider_exclude<br/>Blacklist filtering"]
        SELECT["select_ofi_provider<br/>Provider selection"]
    end
    
    subgraph "Hardware Selection"
        NUMA_DIST["NUMA Distance<br/>opal_common_ofi_select_provider"]
        DEV_FILTER["Device Filtering<br/>get_provider_distance"]
        OPTIMAL["Optimal Provider<br/>Selected provider"]
    end
    
    HINTS --> FI_GETINFO
    FI_GETINFO --> VALIDATE
    VALIDATE --> INCLUDE
    INCLUDE --> EXCLUDE
    EXCLUDE --> SELECT
    
    SELECT --> NUMA_DIST
    NUMA_DIST --> DEV_FILTER
    DEV_FILTER --> OPTIMAL
```

The OFI integration includes sophisticated provider selection logic that considers hardware capabilities, NUMA topology, and user preferences to select optimal providers for each process.

Sources: [ompi/mca/mtl/ofi/mtl_ofi_component.c:316-374](), [opal/mca/common/ofi/common_ofi.c:711-850](), [opal/mca/btl/ofi/btl_ofi_component.c:65-135]()

### OFI Memory Registration

```mermaid
graph TB
    subgraph "Memory Registration API"
        REG_REQ["Registration Request"]
        RCACHE["mca_rcache_base_module_t<br/>Registration cache"]
        OFI_REG["ompi_mtl_ofi_reg_t<br/>OFI registration"]
    end
    
    subgraph "Device Memory Support"
        HMEM_DETECT["FI_HMEM Detection"]
        ACCEL_CHECK["opal_accelerator support"]
        MR_HMEM["FI_MR_HMEM mode"]
    end
    
    subgraph "Registration Process"
        FI_MR_REG["fi_mr_reg()<br/>Register with provider"]
        MR_KEY["Memory key<br/>fi_mr_key()"]
        MR_DESC["Memory descriptor<br/>fi_mr_desc()"]
    end
    
    REG_REQ --> RCACHE
    RCACHE --> OFI_REG
    
    HMEM_DETECT --> ACCEL_CHECK
    ACCEL_CHECK --> MR_HMEM
    
    OFI_REG --> FI_MR_REG
    FI_MR_REG --> MR_KEY
    FI_MR_REG --> MR_DESC
```

OFI components support both host and device memory registration with automatic caching to minimize registration overhead.

Sources: [ompi/mca/mtl/ofi/mtl_ofi.h:283-355](), [opal/mca/btl/ofi/btl_ofi_module.c:146-250](), [ompi/mca/mtl/ofi/mtl_ofi_component.c:637-847]()

## usNIC BTL Implementation

The usNIC BTL provides support for Cisco User Space NIC technology, enabling low-latency communication through user-space access to network hardware.

### usNIC Architecture

```mermaid
graph TB
    subgraph "usNIC BTL Core"
        USNIC_MODULE["mca_btl_usnic_module_t<br/>Main BTL module"]
        USNIC_ENDPOINT["mca_btl_usnic_endpoint_t<br/>Per-peer endpoint"]
        USNIC_PROC["mca_btl_usnic_proc_t<br/>Process representation"]
    end
    
    subgraph "Reliability Layer"
        ACK_MGR["mca_btl_usnic_ack_t<br/>ACK management"]
        RETRANS["Retransmission<br/>mca_btl_usnic_resend_frag"]
        WINDOW["Sliding Window<br/>Flow control"]
    end
    
    subgraph "Hardware Interface"
        USNIC_DEVICE["usNIC Device<br/>usd_device_t"]
        USNIC_QP["Queue Pairs<br/>usd_qp_t"]
        USNIC_WQ["Work Queues<br/>Send/Receive queues"]
    end
    
    subgraph "Fragment Management"
        SEND_FRAG["mca_btl_usnic_send_frag_t<br/>Send fragments"]
        RECV_FRAG["mca_btl_usnic_recv_frag_t<br/>Receive fragments"]
        CHUNK_FRAG["mca_btl_usnic_chunk_frag_t<br/>Large message chunks"]
    end
    
    USNIC_MODULE --> USNIC_ENDPOINT
    USNIC_ENDPOINT --> USNIC_PROC
    
    USNIC_ENDPOINT --> ACK_MGR
    ACK_MGR --> RETRANS
    RETRANS --> WINDOW
    
    USNIC_MODULE --> USNIC_DEVICE
    USNIC_DEVICE --> USNIC_QP
    USNIC_QP --> USNIC_WQ
    
    SEND_FRAG --> USNIC_WQ
    RECV_FRAG --> USNIC_WQ
    CHUNK_FRAG --> SEND_FRAG
```

The usNIC BTL implements its own reliability protocol since usNIC hardware provides unreliable delivery, requiring software-based acknowledgment and retransmission mechanisms.

Sources: [opal/mca/btl/usnic/btl_usnic.h](), [opal/mca/btl/usnic/btl_usnic_module.h](), [opal/mca/btl/usnic/btl_usnic_ack.h]()

### Transport Layer Integration

The network transport layers integrate with upper-level communication layers through well-defined interfaces:

| Transport | Use Case | Strengths | Configuration |
|-----------|----------|-----------|---------------|
| **TCP BTL** | Ethernet networks, compatibility | Universal availability, automatic tuning | `btl_tcp_if_include/exclude` |
| **OFI BTL** | High-performance networks | Hardware offload, zero-copy | `btl_ofi_provider_include/exclude` |
| **OFI MTL** | Ultra-low latency | Direct fabric access, optimized protocols | `mtl_ofi_provider_include/exclude` |
| **usNIC BTL** | Cisco UCS environments | User-space networking, CPU efficiency | Hardware auto-detection |

Each transport layer provides different trade-offs between performance, portability, and feature support, allowing Open MPI to adapt to diverse networking environments.

Sources: [opal/mca/btl/tcp/btl_tcp_component.c:225-349](), [opal/mca/btl/ofi/btl_ofi_component.c:137-231](), [ompi/mca/mtl/ofi/mtl_ofi_component.c:121-265](), [opal/mca/btl/usnic/configure.m4:36-49]()

---

