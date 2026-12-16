<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MFlashKV · page 5 SSD Target (Kernel Module and Control Tool) · fetched 2026-12-14 -->

# SSD Target (Kernel Module and Control Tool)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [target/README.md](target/README.md)
- [target/mflashkv_target.c](target/mflashkv_target.c)

</details>



This page provides an overview of `mflashkv_target.ko`, the kernel module that takes exclusive ownership of offline NVMe controllers on the storage host, bypassing the OS filesystem [target/README.md:1-3](). It manages transport connections, queues, and Direct Memory Access (DMA) resources for both CUDA (via InfiniBand/RoCE verbs) and Ascend (via URMA) initiator backends [target/README.md:16-23](). Control operations, parameter configuration, and connection handshakes are driven by the `target_ctl` user-space tool [target/README.md:14]().

For deep technical dives into individual areas, refer to the child pages:
- [Kernel Module Internals](#5.1) — Controller takeover, queue provisioning, DMA slots, HBM import, NVMe QoS (`target/mflashkv_target.c`, `dma_slots.h`, `nvme_qos.h`, `target_hbm.c`).
- [Transports: verbs and URMA](#5.2) — Build-time selection between `TRANSPORT=verbs` and `TRANSPORT=urma`, MTU, traffic class, `rd_atomic`, and DRAM vs HBM placement (`target/README.md:16-23]`).
- [target_ctl and the Control UAPI](#5.3) — The `prepare`, `prepare-urma`, `connect`, and `stop` workflows, endpoint file formats, and ABI versioning (`target/target_uapi.h`).

---

## 5.1 Kernel Module Internals

The `mflashkv_target.ko` kernel module is responsible for binding directly to NVMe PCI controllers, bypassing standard OS block device layers to expose ultra-low latency direct block I/O [target/README.md:1-3](). The module accepts parameters specifying target PCI Bus/Device/Function (`bdfs`) and serial numbers (`serials`) [target/mflashkv_target.c:34-37](). Internally, controllers and their provisioned I/O queue pairs are tracked via the `kt_target` data structure [target/mflashkv_target.c:122-153](), managing states such as `INITIALIZING`, `READY`, `RECOVERY_ONLY`, and `DEAD` [target/mflashkv_target.c:158-159]().

Queue depth provisioning, arbitration schemes (Round Robin vs Weighted Round Robin), and command credit distribution are configured through module parameters [target/mflashkv_target.c:57-105]() and managed via NVMe QoS headers [target/mflashkv_target.c:30]().

```mermaid
graph TD
    sub51_NLS["Natural Language Space: Target Kernel State"] --> sub51_CES["Code Entity Space: mflashkv_target.c"]
    
    sub51_CES --> sub51_Target["struct kt_target\n[target/mflashkv_target.c:122-153]()"]
    sub51_CES --> sub51_Lifecycle["enum target_lifecycle\n[target/mflashkv_target.c:158-159]()"]
    sub51_CES --> sub51_Params["Module Parameters\n[target/mflashkv_target.c:34-68]()"]

    sub51_Target --> sub51_PCI["struct pci_dev *ssd\n[target/mflashkv_target.c:123]()"]
    sub51_Target --> sub51_Bar["void __iomem *bar\n[target/mflashkv_target.c:124]()"]
    sub51_Target --> sub51_Queues["void *queues\n[target/mflashkv_target.c:125]()"]

    sub51_Lifecycle --> sub51_States["INITIALIZING, READY, RECOVERY_ONLY, DEAD\n[target/mflashkv_target.c:158-159]()"]
```
*Figure 5.1: Mapping of target kernel structures to code entities in `mflashkv_target.c`.*

For details on controller takeover sequences, queue provisioning, DMA slot maps, HBM import, and NVMe QoS enforcement, see [Kernel Module Internals](#5.1).

**Sources:** `target/README.md:1-3`, `target/mflashkv_target.c:30-159`

---

## 5.2 Transports: verbs and URMA

`mflashkv_target.ko` supports two mutually exclusive transport backends selected at build time: InfiniBand/RoCE verbs for CUDA platforms and URMA for Ascend platforms [target/README.md:16-23](). 

The Verbs target utilizes OFED headers and configures parameters such as `path_mtu`, `traffic_class`, and `rd_atomic` [target/README.md:26-31](). It can operate in a standard DRAM mode or import GPU DMA-BUFs via `hbm=1` when PCIe peer-to-peer DMA is supported [target/README.md:32-33](). Conversely, the URMA target integrates with UBCORE and UDMA headers, allocating coherent CPU memory and exposing segment tokens for AIV initiators [target/README.md:44-50]().

| Parameter | Verbs Backend (`TRANSPORT=verbs`) | URMA Backend (`TRANSPORT=urma`) |
|---|---|---|
| **HCA / Device** | RoCEv2 NIC (`hca`, `ssd_hcas`) [target/README.md:19,26]() | CPU URMA device (`hca`, `urma_eid`) [target/README.md:19,46]() |
| **Data Placement** | DRAM or imported GPU DMA-BUF (`hbm=1`) [target/README.md:21,32]() | DRAM segment registrations [target/README.md:21,46]() |
| **Connection Setup** | `target_ctl prepare` + exchange files [target/README.md:22]() | `target_ctl prepare-urma` + local endpoint [target/README.md:22,48]() |

For details on build-time transport selection, MTU negotiation, buffer placement rules, and token security, see [Transports: verbs and URMA](#5.2).

**Sources:** `target/README.md:16-50`

---

## 5.3 target_ctl and the Control UAPI

The `target_ctl` CLI utility coordinates the connection handshake between the SSD target kernel module and the host initiator [target/README.md:14](). It communicates with the kernel module via control IOCTLs defined in `target_uapi.h` [target/README.md:34]().

The workflow proceeds through distinct lifecycle commands: initializing endpoint contexts via `prepare` or `prepare-urma`, exchanging peer endpoint binary files securely over a controlled channel, establishing connections via `connect`, and tearing down resources via `stop` [target/README.md:14-22](). Endpoint files contain sensitive RDMA addresses and access keys, and are strictly created with `0600` permissions [target/README.md:34-38]().

```mermaid
graph TD
    sub53_NLS["Natural Language Space: Control Workflow"] --> sub53_CES["Code Entity Space: target_ctl & UAPI"]
    
    sub53_CES --> sub53_Tool["target_ctl CLI\n[target/README.md:14]()"]
    sub53_CES --> sub53_UAPI["target_uapi.h ABI Definitions\n[target/README.md:34]()"]

    sub53_Tool --> sub53_Prep["prepare / prepare-urma\n[target/README.md:22,38]()"]
    sub53_Tool --> sub53_Conn["connect\n[target/README.md:22]()"]
    sub53_Tool --> sub53_Stop["stop INDEX\n[target/README.md:14]()"]

    sub53_Prep --> sub53_Bin["Endpoint Binaries 0600\n[target/README.md:34,38]()"]
```
*Figure 5.2: Control flow bridging user CLI commands to UAPI definitions.*

For details on the command-line interface, ABI versioning rules, file formats, and security considerations, see [target_ctl and the Control UAPI](#5.3).

**Sources:** `target/README.md:14-38`

---

