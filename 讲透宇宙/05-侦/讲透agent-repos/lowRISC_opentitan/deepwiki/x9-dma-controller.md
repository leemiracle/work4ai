<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/opentitan · extra page DMA Controller · fetched 2026-11-19 -->

# DMA Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/ip/dma/data/dma.hjson](hw/ip/dma/data/dma.hjson)
- [hw/ip/dma/data/dma_sec_cm_testplan.hjson](hw/ip/dma/data/dma_sec_cm_testplan.hjson)
- [hw/ip/dma/data/dma_testplan.hjson](hw/ip/dma/data/dma_testplan.hjson)
- [hw/ip/dma/doc/interfaces.md](hw/ip/dma/doc/interfaces.md)
- [hw/ip/dma/doc/registers.md](hw/ip/dma/doc/registers.md)
- [hw/ip/dma/doc/sub_words.svg](hw/ip/dma/doc/sub_words.svg)
- [hw/ip/dma/dv/cov/dma_cov.core](hw/ip/dma/dv/cov/dma_cov.core)
- [hw/ip/dma/dv/cov/dma_cov_bind.sv](hw/ip/dma/dv/cov/dma_cov_bind.sv)
- [hw/ip/dma/dv/cov/dma_cov_if.sv](hw/ip/dma/dv/cov/dma_cov_if.sv)
- [hw/ip/dma/dv/dma_sim.core](hw/ip/dma/dv/dma_sim.core)
- [hw/ip/dma/dv/dma_sim_cfg.hjson](hw/ip/dma/dv/dma_sim_cfg.hjson)
- [hw/ip/dma/dv/env/dma_env.core](hw/ip/dma/dv/env/dma_env.core)
- [hw/ip/dma/dv/env/dma_env.sv](hw/ip/dma/dv/env/dma_env.sv)
- [hw/ip/dma/dv/env/dma_env_cfg.sv](hw/ip/dma/dv/env/dma_env_cfg.sv)
- [hw/ip/dma/dv/env/dma_env_cov.sv](hw/ip/dma/dv/env/dma_env_cov.sv)
- [hw/ip/dma/dv/env/dma_env_pkg.sv](hw/ip/dma/dv/env/dma_env_pkg.sv)
- [hw/ip/dma/dv/env/dma_if.sv](hw/ip/dma/dv/env/dma_if.sv)
- [hw/ip/dma/dv/env/dma_pull_seq.sv](hw/ip/dma/dv/env/dma_pull_seq.sv)
- [hw/ip/dma/dv/env/dma_scoreboard.sv](hw/ip/dma/dv/env/dma_scoreboard.sv)
- [hw/ip/dma/dv/env/dma_seq_item.sv](hw/ip/dma/dv/env/dma_seq_item.sv)
- [hw/ip/dma/dv/env/dma_virtual_sequencer.sv](hw/ip/dma/dv/env/dma_virtual_sequencer.sv)
- [hw/ip/dma/dv/env/seq_lib/dma_base_vseq.sv](hw/ip/dma/dv/env/seq_lib/dma_base_vseq.sv)
- [hw/ip/dma/dv/env/seq_lib/dma_generic_smoke_vseq.sv](hw/ip/dma/dv/env/seq_lib/dma_generic_smoke_vseq.sv)
- [hw/ip/dma/dv/env/seq_lib/dma_generic_stress_vseq.sv](hw/ip/dma/dv/env/seq_lib/dma_generic_stress_vseq.sv)
- [hw/ip/dma/dv/env/seq_lib/dma_generic_vseq.sv](hw/ip/dma/dv/env/seq_lib/dma_generic_vseq.sv)
- [hw/ip/dma/dv/env/seq_lib/dma_handshake_smoke_vseq.sv](hw/ip/dma/dv/env/seq_lib/dma_handshake_smoke_vseq.sv)
- [hw/ip/dma/dv/env/seq_lib/dma_handshake_vseq.sv](hw/ip/dma/dv/env/seq_lib/dma_handshake_vseq.sv)
- [hw/ip/dma/dv/env/seq_lib/dma_vseq_list.sv](hw/ip/dma/dv/env/seq_lib/dma_vseq_list.sv)
- [hw/ip/dma/dv/sva/dma_bind.sv](hw/ip/dma/dv/sva/dma_bind.sv)
- [hw/ip/dma/dv/sva/dma_sva.core](hw/ip/dma/dv/sva/dma_sva.core)
- [hw/ip/dma/dv/tb/tb.sv](hw/ip/dma/dv/tb/tb.sv)
- [hw/ip/dma/lint/dma.waiver](hw/ip/dma/lint/dma.waiver)
- [hw/ip/dma/rtl/dma.sv](hw/ip/dma/rtl/dma.sv)
- [hw/ip/dma/rtl/dma_pkg.sv](hw/ip/dma/rtl/dma_pkg.sv)
- [hw/ip/dma/rtl/dma_reg_pkg.sv](hw/ip/dma/rtl/dma_reg_pkg.sv)
- [hw/ip/dma/rtl/dma_reg_top.sv](hw/ip/dma/rtl/dma_reg_top.sv)
- [sw/device/lib/dif/dif_dma.c](sw/device/lib/dif/dif_dma.c)
- [sw/device/lib/dif/dif_dma.h](sw/device/lib/dif/dif_dma.h)
- [sw/device/lib/dif/dif_dma_unittest.cc](sw/device/lib/dif/dif_dma_unittest.cc)

</details>



This document describes the OpenTitan DMA Controller IP block, covering its hardware architecture, register interface, operating modes, security features, and verification approach. The DMA Controller provides secure data movement capabilities within OpenTitan, offloading data transfer operations from the Ibex core.

For information about software-level device testing that may utilize the DMA, see [Device Libraries and Testing Framework](#4.4). For details on the overall hardware architecture, see [Hardware IP Blocks](#3.2).

Sources: [hw/ip/dma/data/dma.hjson:1-30]()

## Overview and Purpose

The DMA Controller enables secure data movement between different address spaces in the OpenTitan system:
- OpenTitan internal 32-bit bus
- SoC Control register bus (32-bit)
- SoC System address bus (64-bit)

The controller supports two primary operating modes: memory-to-memory transfers and hardware handshake mode for FIFO draining from low-speed IO peripherals. Additionally, it can perform inline SHA256/384/512 hashing during data transfers.

Sources: [hw/ip/dma/data/dma.hjson:10-15](), [hw/ip/dma/rtl/dma.sv:1-50]()

## Hardware Architecture

### Top-Level Block Structure

```mermaid
graph TB
    subgraph "DMA Controller (dma.sv)"
        REG["dma_reg_top<br/>Register Interface"]
        CTRL["Control FSM<br/>ctrl_state_q"]
        SHA["prim_sha2_32<br/>SHA Engine"]
        CLK_GATE["prim_clock_gating<br/>Dynamic Clock Gating"]
    end
    
    subgraph "TL-UL Interfaces"
        TL_DEV["tl_d_i/tl_d_o<br/>Device Port<br/>(Configuration)"]
        TL_HOST["host_tl_h_i/host_tl_h_o<br/>Host Port<br/>(OT Internal)"]
        TL_CTN["ctn_tl_h2d_o/ctn_tl_d2h_i<br/>CTN Port<br/>(SoC Control)"]
    end
    
    subgraph "System Interface"
        SYS["sys_i/sys_o<br/>SoC System Bus<br/>(64-bit)"]
    end
    
    subgraph "Control Signals"
        LSIO["lsio_trigger_i<br/>Hardware Handshake<br/>(11 signals)"]
        INTR["Interrupts<br/>dma_done<br/>dma_chunk_done<br/>dma_error"]
        ALERT["alert_tx_o<br/>fatal_fault"]
    end
    
    TL_DEV --> REG
    REG --> CTRL
    CTRL --> SHA
    CTRL --> TL_HOST
    CTRL --> TL_CTN
    CTRL --> SYS
    LSIO --> CTRL
    CTRL --> INTR
    CTRL --> ALERT
    CLK_GATE -.->|"Gates Clock"| CTRL
```

Sources: [hw/ip/dma/rtl/dma.sv:23-50](), [hw/ip/dma/data/dma.hjson:21-26]()

### Address Space Identifiers (ASIDs)

The DMA controller uses 4-bit fault-injected encoded ASIDs to identify address spaces:

| ASID Name | Encoding | Description | Address Width |
|-----------|----------|-------------|---------------|
| `OtInternalAddr` | `4'h7` | OpenTitan internal bus | 32-bit |
| `SocControlAddr` | `4'ha` | SoC control register bus | 32-bit |
| `SocSystemAddr` | `4'h9` | SoC system address bus | 64-bit |

Each transfer specifies both source and destination ASIDs via the `ADDR_SPACE_ID` register. The controller validates these values and routes requests to the appropriate interface.

Sources: [hw/ip/dma/rtl/dma_pkg.sv:30-37](), [hw/ip/dma/data/dma.hjson:238-283]()

### TL-UL Host Adapters

```mermaid
graph LR
    CTRL["DMA Control FSM"]
    
    subgraph "Host Adapter (tlul_adapter_host)"
        HOST_ADAPT["u_dma_host_tlul_host<br/>MAX_REQS=1"]
    end
    
    subgraph "CTN Adapter (tlul_adapter_host)"
        CTN_ADAPT["u_dma_ctn_tlul_host<br/>MAX_REQS=1"]
    end
    
    CTRL -->|"req_i<br/>addr_i<br/>we_i<br/>wdata_i"| HOST_ADAPT
    CTRL -->|"req_i<br/>addr_i<br/>we_i<br/>wdata_i"| CTN_ADAPT
    
    HOST_ADAPT -->|"host_tl_h_o"| OT_BUS["OT Internal Bus"]
    CTN_ADAPT -->|"ctn_tl_h2d_o"| CTN_BUS["SoC Control Bus"]
    
    OT_BUS -->|"host_tl_h_i"| HOST_ADAPT
    CTN_BUS -->|"ctn_tl_d2h_i"| CTN_ADAPT
    
    HOST_ADAPT -->|"valid_o<br/>rdata_o<br/>err_o"| CTRL
    CTN_ADAPT -->|"valid_o<br/>rdata_o<br/>err_o"| CTRL
```

The DMA controller instantiates two `tlul_adapter_host` modules to convert internal control signals to TL-UL bus transactions. Both adapters are configured with `MAX_REQS=1`, meaning only one outstanding request is permitted at a time.

Sources: [hw/ip/dma/rtl/dma.sv:206-257]()

## Control State Machine

### FSM States and Encoding

The DMA controller implements a sparse-encoded finite state machine for security:

```mermaid
stateDiagram-v2
    [*] --> DmaIdle
    
    DmaIdle --> DmaClearIntrSrc: Handshake Mode<br/>& clear_intr_src set
    DmaIdle --> DmaAddrSetup: Go bit set
    
    DmaClearIntrSrc --> DmaWaitIntrSrcResponse: Write issued
    DmaClearIntrSrc --> DmaAddrSetup: No clear needed
    
    DmaWaitIntrSrcResponse --> DmaClearIntrSrc: Next interrupt
    DmaWaitIntrSrcResponse --> DmaAddrSetup: All cleared
    DmaWaitIntrSrcResponse --> DmaError: Bus error
    
    DmaAddrSetup --> DmaError: Invalid config
    DmaAddrSetup --> DmaSendRead: Config valid
    
    DmaSendRead --> DmaWaitReadResponse: Read issued
    
    DmaWaitReadResponse --> DmaSendWrite: Read complete
    DmaWaitReadResponse --> DmaError: Bus error
    
    DmaSendWrite --> DmaWaitWriteResponse: Write issued
    
    DmaWaitWriteResponse --> DmaIdle: Transfer complete<br/>(mem-to-mem)
    DmaWaitWriteResponse --> DmaAddrSetup: Next transaction
    DmaWaitWriteResponse --> DmaShaFinalize: Hashing complete
    DmaWaitWriteResponse --> DmaError: Bus error
    
    DmaShaFinalize --> DmaShaWait: SHA processing
    
    DmaShaWait --> DmaIdle: Digest ready
    
    DmaError --> DmaIdle: Abort/Clear
    
    DmaIdle --> [*]
```

The FSM uses sparse encoding with minimum Hamming distance of 3 for fault detection. The encoding is defined in `dma_ctrl_state_e`:

| State | Encoding | Description |
|-------|----------|-------------|
| `DmaIdle` | `8'b11110111` | Waiting for GO bit |
| `DmaClearIntrSrc` | `8'b10101100` | Clearing interrupt sources |
| `DmaWaitIntrSrcResponse` | `8'b00101011` | Waiting for clear response |
| `DmaAddrSetup` | `8'b11110000` | Validating configuration |
| `DmaSendRead` | `8'b01000011` | Issuing read request |
| `DmaWaitReadResponse` | `8'b00011111` | Waiting for read data |
| `DmaSendWrite` | `8'b10010100` | Issuing write request |
| `DmaWaitWriteResponse` | `8'b11011001` | Waiting for write response |
| `DmaError` | `8'b01010110` | Error condition |
| `DmaShaFinalize` | `8'b00110001` | Finalizing SHA digest |
| `DmaShaWait` | `8'b01111010` | Waiting for SHA completion |

Sources: [hw/ip/dma/rtl/dma_pkg.sv:67-100](), [hw/ip/dma/rtl/dma.sv:86-88](), [hw/ip/dma/rtl/dma.sv:586-936]()

### Configuration Capture

During operation, configuration registers are locked via the `CFG_REGWEN` register. To handle registers that cannot use REGWEN (like `CONTROL`), the controller captures configuration at the start of an operation into `control_state_t`:

```mermaid
graph TB
    REG_IF["Register Interface<br/>reg2hw"]
    
    subgraph "Configuration Capture"
        CONTROL_D["control_d<br/>(Mux from registers)"]
        CONTROL_Q["control_q<br/>(Captured state)"]
    end
    
    FSM["Control FSM<br/>ctrl_state_q"]
    
    REG_IF -->|"control.opcode.q<br/>control.hardware_handshake_enable.q<br/>range_valid.q<br/>enabled_memory_range_*"| CONTROL_D
    
    CONTROL_D -->|"capture_state=1"| CONTROL_Q
    
    CONTROL_Q -->|"Used throughout<br/>operation"| FSM
```

The `control_state_t` structure contains:
- `opcode`: Operation type (Copy, SHA256/384/512)
- `cfg_handshake_en`: Hardware handshake enable
- `cfg_digest_swap`: Byte swap for digest output
- `range_valid`: Memory range validation enable
- `enabled_memory_range_base/limit`: DMA-enabled memory bounds

Sources: [hw/ip/dma/rtl/dma_pkg.sv:54-64](), [hw/ip/dma/rtl/dma.sv:269-296]()

## Register Interface

### Key Configuration Registers

| Register | Offset | Description |
|----------|--------|-------------|
| `SRC_ADDR_LO/HI` | 0x10, 0x14 | 64-bit source address |
| `DST_ADDR_LO/HI` | 0x18, 0x1C | 64-bit destination address |
| `ADDR_SPACE_ID` | 0x20 | Source and destination ASIDs |
| `TOTAL_DATA_SIZE` | 0x2C | Total bytes to transfer |
| `CHUNK_DATA_SIZE` | 0x30 | Bytes per chunk (for handshake mode) |
| `TRANSFER_WIDTH` | 0x34 | Transaction width (1/2/4 bytes) |
| `CONTROL` | 0x38 | Opcode, handshake enable, GO bit |
| `SRC_CONFIG` | 0x3C | Address increment/wrap control |
| `DST_CONFIG` | 0x40 | Address increment/wrap control |
| `STATUS` | 0x44 | Busy, done, error, digest valid flags |

The register interface is auto-generated from the HJSON specification via `reggen` and implements bus integrity checking.

Sources: [hw/ip/dma/data/dma.hjson:156-662](), [hw/ip/dma/rtl/dma_reg_top.sv:1-10]()

### Memory Range Protection

```mermaid
graph TB
    subgraph "Range Configuration Registers"
        BASE["ENABLED_MEMORY_RANGE_BASE<br/>(32-bit base address)"]
        LIMIT["ENABLED_MEMORY_RANGE_LIMIT<br/>(32-bit inclusive limit)"]
        VALID["RANGE_VALID<br/>(1-bit enable)"]
        REGWEN["RANGE_REGWEN<br/>(MuBi4 lock)"]
    end
    
    subgraph "Validation Logic"
        CHECK["Range Checking<br/>(lines 842-905)"]
    end
    
    BASE --> CHECK
    LIMIT --> CHECK
    VALID --> CHECK
    
    CHECK -->|"Valid range"| ALLOW["Transfer proceeds"]
    CHECK -->|"Invalid range"| ERROR["DmaRangeValidErr<br/>DmaBaseLimitErr<br/>DmaSrcAddrErr<br/>DmaDstAddrErr"]
    
    REGWEN -.->|"Locks when<br/>!= MuBi4True"| BASE
    REGWEN -.->|"Locks when<br/>!= MuBi4True"| LIMIT
    REGWEN -.->|"Locks when<br/>!= MuBi4True"| VALID
```

The DMA-enabled memory range restricts which addresses the DMA controller can access when transferring data between OT internal memory and external address spaces. The range is enforced when:
- Source ASID is `OtInternalAddr` and destination ASID is external (`SocControlAddr` or `SocSystemAddr`)
- Destination ASID is `OtInternalAddr` and source ASID is external

Sources: [hw/ip/dma/data/dma.hjson:284-348](), [hw/ip/dma/rtl/dma.sv:840-905]()

## Operating Modes

### Memory-to-Memory Mode

In memory-to-memory mode, the DMA controller performs a single transfer of the configured size:

1. Software configures source/destination addresses and ASIDs
2. Software sets `TOTAL_DATA_SIZE` and `CHUNK_DATA_SIZE` (both equal for single transfer)
3. Software sets `CONTROL.go` bit
4. Hardware performs read-then-write transactions until complete
5. Hardware sets `STATUS.done` and raises `intr_dma_done`

For multi-chunk transfers, `CHUNK_DATA_SIZE` < `TOTAL_DATA_SIZE`, and `intr_dma_chunk_done` is raised after each chunk.

Sources: [hw/ip/dma/data/dma_testplan.hjson:14-40](), [hw/ip/dma/rtl/dma.sv:647-684]()

### Hardware Handshake Mode

```mermaid
sequenceDiagram
    participant SW as Software
    participant DMA as DMA Controller
    participant LSIO as LSIO Peripheral
    participant MEM as Memory
    
    SW->>DMA: Configure src/dst/size
    SW->>DMA: Set CONTROL.hardware_handshake_enable
    SW->>DMA: Set handshake_intr_enable
    SW->>DMA: Configure clear_intr_src registers
    SW->>DMA: Set CONTROL.go
    
    loop Until SW clears GO
        LSIO->>DMA: Assert lsio_trigger_i[n]
        
        alt clear_intr_src enabled
            DMA->>MEM: Write to interrupt clear address
            Note over DMA: DmaClearIntrSrc state
        end
        
        DMA->>MEM: Read chunk_data_size bytes
        Note over DMA: DmaSendRead/WaitReadResponse
        
        DMA->>MEM: Write chunk_data_size bytes
        Note over DMA: DmaSendWrite/WaitWriteResponse
        
        DMA->>SW: Raise intr_dma_chunk_done
        
        LSIO->>DMA: Deassert lsio_trigger_i[n]
    end
    
    SW->>DMA: Clear CONTROL.go
    DMA->>SW: Set STATUS.done
```

Hardware handshake mode enables the DMA to drain FIFOs from low-speed IO peripherals:
- `lsio_trigger_i` is a vector of 11 handshake signals defined in `dma_pkg::lsio_trigger_t` [hw/ip/dma/rtl/dma_pkg.sv:8]()
- `handshake_intr_enable` register masks which triggers are active [hw/ip/dma/rtl/dma_reg_pkg.sv:189]()
- `clear_intr_src` register specifies which interrupt sources to clear before reading [hw/ip/dma/rtl/dma_reg_pkg.sv:193]()
- `intr_src_addr[n]` and `intr_src_wr_val[n]` specify addresses and values for clearing [hw/ip/dma/rtl/dma_reg_pkg.sv:201-205]()
- `clear_intr_bus` selects OT internal or CTN bus for each clear operation [hw/ip/dma/rtl/dma_reg_pkg.sv:197]()
- Controller remains busy until software clears the `CONTROL.go` bit [hw/ip/dma/rtl/dma.sv:647-672]()

Sources: [hw/ip/dma/data/dma.hjson:485-497](), [hw/ip/dma/rtl/dma.sv:259-267](), [hw/ip/dma/rtl/dma.sv:673-721](), [hw/ip/dma/data/dma_testplan.hjson:41-70]()

## Inline Hashing

### SHA-2 Integration

The DMA controller includes a `prim_sha2_32` module for inline SHA256/384/512 computation during data transfers:

```mermaid
graph TB
    subgraph "DMA Data Path"
        READ["Read Data<br/>read_return_data_q"]
        WRITE["Write Data"]
    end
    
    subgraph "SHA Engine (prim_sha2_32)"
        FIFO["FIFO Interface<br/>sha2_valid/sha2_data"]
        CORE["SHA-2 Core<br/>Multimode"]
        DIGEST["Digest Output<br/>sha2_digest[7:0]"]
    end
    
    subgraph "Control"
        FSM["Control FSM"]
        MODE["digest_mode_i<br/>(SHA2_256/384/512)"]
        LEN["message_length_i<br/>(bits)"]
    end
    
    READ -->|"When opcode in<br/>{OpcSha256,OpcSha384,OpcSha512}"| FIFO
    FIFO --> CORE
    CORE --> DIGEST
    
    FSM -->|"sha2_hash_start"| CORE
    FSM -->|"sha2_hash_process"| CORE
    MODE --> CORE
    LEN --> CORE
    
    DIGEST -->|"After DmaShaWait"| SHA_REGS["SHA2_DIGEST_0..15<br/>Registers"]
    
    READ -->|"Always"| WRITE
```

Key characteristics:
- Hashing operates in parallel with data movement [hw/ip/dma/rtl/dma.sv:410-430]()
- Only 4-byte transfer width is supported for hashing operations [hw/ip/dma/dv/env/dma_seq_item.sv:128-132]()
- The SHA engine starts when entering `DmaShaFinalize` state [hw/ip/dma/rtl/dma.sv:623-630]()
- Final digest is written to `SHA2_DIGEST_0` through `SHA2_DIGEST_15` registers [hw/ip/dma/rtl/dma_reg_pkg.sv:312-327]()
- `CONTROL.digest_swap` controls byte ordering in output registers [hw/ip/dma/rtl/dma.sv:442-445]()
- `STATUS.sha2_digest_valid` indicates when digest is ready [hw/ip/dma/rtl/dma_reg_pkg.sv:172-174]()

Sources: [hw/ip/dma/rtl/dma.sv:396-465](), [hw/ip/dma/data/dma.hjson:465-506]()

### SHA Operation Modes

| Opcode | Value | Digest Mode | Output Size |
|--------|-------|-------------|-------------|
| `OpcCopy` | `4'h0` | N/A | N/A |
| `OpcSha256` | `4'h1` | `SHA2_256` | 8 words (256 bits) |
| `OpcSha384` | `4'h2` | `SHA2_384` | 12 words (384 bits) |
| `OpcSha512` | `4'h3` | `SHA2_512` | 16 words (512 bits) |

Sources: [hw/ip/dma/rtl/dma_pkg.sv:40-45](), [hw/ip/dma/rtl/dma.sv:433-440]()

## Security Features

### Countermeasures Summary

| Countermeasure | Type | Implementation |
|----------------|------|----------------|
| `BUS.INTEGRITY` | Integrity | TL-UL end-to-end integrity on all interfaces [hw/ip/dma/rtl/dma_reg_top.sv:58-97]() |
| `ASID.INTERSIG.MUBI` | Encoding | 4-bit FI-protected ASID encoding [hw/ip/dma/rtl/dma_pkg.sv:30-37]() |
| `RANGE.CONFIG.REGWEN_MUBI` | Locking | MuBi4 lock for memory range configuration [hw/ip/dma/data/dma.hjson:147-149]() |
| `FSM.SPARSE` | Encoding | Sparse FSM encoding (Hamming distance ≥ 3) [hw/ip/dma/rtl/dma_pkg.sv:88-100]() |

Sources: [hw/ip/dma/data/dma.hjson:140-153]()

### Configuration Validation

The DMA controller validates all configuration parameters before starting a transfer in the `DmaAddrSetup` state:

```mermaid
graph TB
    START["DmaAddrSetup State"]
    
    START --> CHECK_SIZE{"chunk_data_size > 0<br/>total_data_size > 0"}
    CHECK_SIZE -->|No| ERR_SIZE["DmaSizeErr"]
    
    CHECK_SIZE -->|Yes| CHECK_OPC{"opcode valid"}
    CHECK_OPC -->|No| ERR_OPC["DmaOpcodeErr"]
    
    CHECK_OPC -->|Yes| CHECK_WIDTH{"transfer_width valid<br/>& SHA compat"}
    CHECK_WIDTH -->|No| ERR_SIZE2["DmaSizeErr"]
    
    CHECK_WIDTH -->|Yes| CHECK_ASID{"src_asid valid<br/>dst_asid valid"}
    CHECK_ASID -->|No| ERR_ASID["DmaAsidErr"]
    
    CHECK_ASID -->|Yes| CHECK_RANGE{"range_valid set"}
    CHECK_RANGE -->|No| ERR_RANGE["DmaRangeValidErr"]
    
    CHECK_RANGE -->|Yes| CHECK_BASE{"base <= limit"}
    CHECK_BASE -->|No| ERR_BASE["DmaBaseLimitErr"]
    
    CHECK_BASE -->|Yes| CHECK_ALIGN{"Addresses aligned"}
    CHECK_ALIGN -->|No| ERR_ADDR["DmaSrcAddrErr<br/>DmaDstAddrErr"]
    
    CHECK_ALIGN -->|Yes| CHECK_BOUNDS{"Addresses in range"}
    CHECK_BOUNDS -->|No| ERR_ADDR2["DmaSrcAddrErr<br/>DmaDstAddrErr"]
    
    CHECK_BOUNDS -->|Yes| PROCEED["DmaSendRead"]
    
    ERR_SIZE --> ERROR["DmaError State"]
    ERR_OPC --> ERROR
    ERR_SIZE2 --> ERROR
    ERR_ASID --> ERROR
    ERR_RANGE --> ERROR
    ERR_BASE --> ERROR
    ERR_ADDR --> ERROR
    ERR_ADDR2 --> ERROR
```

All detected errors are recorded in the `ERROR_CODE` register [hw/ip/dma/rtl/dma_reg_pkg.sv:288-309]() with individual error bits defined in `dma_pkg::dma_error_e` [hw/ip/dma/rtl/dma_pkg.sv:11-21]().

Sources: [hw/ip/dma/rtl/dma.sv:813-905](), [hw/ip/dma/data/dma.hjson:663-712]()

### Abort Mechanism

The `CONTROL.abort` bit provides immediate termination:
- Setting `CONTROL.abort` forces FSM to `DmaIdle` regardless of current state [hw/ip/dma/rtl/dma.sv:640-645]()
- OpenTitan-internal transactions are guaranteed to complete
- `STATUS.aborted` bit is set upon completion [hw/ip/dma/rtl/dma_reg_pkg.sv:274-277]()
- Abort has highest priority and overrides all other operations [hw/ip/dma/rtl/dma.sv:587-590]()

Sources: [hw/ip/dma/rtl/dma.sv:639-646](), [hw/ip/dma/data/dma.hjson:517-527]()

## Verification Approach

### DV Environment Architecture

```mermaid
graph TB
    subgraph "UVM Testbench (dma_env)"
        ENV["dma_env"]
        CFG["dma_env_cfg"]
        VSEQ["dma_virtual_sequencer"]
        SB["dma_scoreboard"]
        COV["dma_env_cov"]
    end
    
    subgraph "TL-UL Agents"
        DEV_AGENT["Device Agent<br/>(Configuration)"]
        HOST_AGENT["Host Agent<br/>(OT Internal)"]
        CTN_AGENT["CTN Agent<br/>(SoC Control)"]
        SYS_AGENT["SYS Agent<br/>(SoC System)"]
    end
    
    subgraph "Memory Models"
        HOST_MEM["mem_model<br/>(Host)"]
        CTN_MEM["mem_model<br/>(CTN)"]
        SYS_MEM["mem_model<br/>(SYS)"]
    end
    
    subgraph "FIFO Models"
        HOST_FIFO["dma_handshake_mode_fifo<br/>(Host src/dst)"]
        CTN_FIFO["dma_handshake_mode_fifo<br/>(CTN src/dst)"]
        SYS_FIFO["dma_handshake_mode_fifo<br/>(SYS src/dst)"]
    end
    
    subgraph "Pull Sequences"
        HOST_SEQ["dma_pull_seq<br/>(Host)"]
        CTN_SEQ["dma_pull_seq<br/>(CTN)"]
        SYS_SEQ["dma_pull_seq<br/>(SYS)"]
    end
    
    ENV --> CFG
    ENV --> VSEQ
    ENV --> SB
    ENV --> COV
    
    VSEQ --> DEV_AGENT
    VSEQ --> HOST_SEQ
    VSEQ --> CTN_SEQ
    VSEQ --> SYS_SEQ
    
    HOST_SEQ --> HOST_AGENT
    HOST_SEQ --> HOST_MEM
    HOST_SEQ --> HOST_FIFO
    
    CTN_SEQ --> CTN_AGENT
    CTN_SEQ --> CTN_MEM
    CTN_SEQ --> CTN_FIFO
    
    SYS_SEQ --> SYS_AGENT
    SYS_SEQ --> SYS_MEM
    SYS_SEQ --> SYS_FIFO
    
    HOST_AGENT -->|"A/D Channel"| SB
    CTN_AGENT -->|"A/D Channel"| SB
    SYS_AGENT -->|"A/D Channel"| SB
```

The verification environment uses:
- **`dma_seq_item`**: Randomized DMA configuration parameters [hw/ip/dma/dv/env/dma_seq_item.sv:32]()
- **`dma_pull_seq`**: TL-UL device sequences that respond to DMA requests [hw/ip/dma/dv/env/dma_pull_seq.sv]()
- **`dma_scoreboard`**: Checks data integrity and protocol compliance [hw/ip/dma/dv/env/dma_scoreboard.sv:5]()
- **`mem_model`**: Provides read/write data for memory-to-memory transfers [hw/ip/dma/dv/env/seq_lib/dma_base_vseq.sv:51-56]()
- **`dma_handshake_mode_fifo`**: Models FIFO behavior for handshake mode [hw/ip/dma/dv/env/dma_handshake_mode_fifo.sv]()

Sources: [hw/ip/dma/dv/env/dma_env_pkg.sv:1-75](), [hw/ip/dma/dv/env/dma_env.sv:1-20](), [hw/ip/dma/dv/env/dma_scoreboard.sv:1-110]()

### Test Sequence Hierarchy

```mermaid
graph TB
    BASE["dma_base_vseq<br/>(Common methods)"]
    
    GENERIC["dma_generic_vseq<br/>(Generic transfers)"]
    MEMORY["dma_memory_vseq<br/>(Memory-only constraint)"]
    HANDSHAKE["dma_handshake_vseq<br/>(Handshake-only constraint)"]
    
    GENERIC_SMOKE["dma_generic_smoke_vseq<br/>(8 txns, 1 iter)"]
    MEMORY_SMOKE["dma_memory_smoke_vseq<br/>(8 txns, 1 iter)"]
    HANDSHAKE_SMOKE["dma_handshake_smoke_vseq<br/>(8 txns, 1 iter)"]
    
    STRESS_G["dma_generic_stress_vseq"]
    STRESS_M["dma_memory_stress_vseq"]
    STRESS_H["dma_handshake_stress_vseq"]
    STRESS_ALL["dma_stress_all_vseq"]
    
    SPECIAL["dma_abort_vseq<br/>dma_config_lock_vseq<br/>dma_memory_region_lock_vseq<br/>dma_mem_enabled_vseq<br/>dma_short_transfer_vseq<br/>dma_longer_transfer_vseq"]
    
    BASE --> GENERIC
    GENERIC --> MEMORY
    GENERIC --> HANDSHAKE
    
    GENERIC --> GENERIC_SMOKE
    MEMORY --> MEMORY_SMOKE
    HANDSHAKE --> HANDSHAKE_SMOKE
    
    GENERIC --> STRESS_G
    MEMORY --> STRESS_M
    HANDSHAKE --> STRESS_H
    GENERIC --> STRESS_ALL
    
    BASE --> SPECIAL
```

Sources: [hw/ip/dma/dv/env/seq_lib/dma_vseq_list.sv:1-22](), [hw/ip/dma/dv/dma_sim_cfg.hjson:48-120]()

### Scoreboard Checking

The `dma_scoreboard` performs comprehensive checking:

**Address Channel Checking** (`process_tl_addr_txn`):
- Address alignment (4-byte for all transactions) [hw/ip/dma/dv/env/dma_scoreboard.sv:146]()
- Address range validation against expected ranges [hw/ip/dma/dv/env/dma_scoreboard.sv:135-155]()
- DMA-enabled memory range enforcement [hw/ip/dma/dv/env/dma_scoreboard.sv:144-145]()
- Source/destination ASID matching
- Transaction size and byte enable checking
- Byte-by-byte data comparison for writes

**Data Channel Checking** (`process_tl_data_txn`):
- Matching address and data channel transactions by source ID
- TL-UL error detection and propagation [hw/ip/dma/dv/env/dma_scoreboard.sv:39-40]()
- Completion prediction (chunk done vs. transfer done) [hw/ip/dma/dv/env/dma_scoreboard.sv:29-33]()
- Interrupt prediction based on configuration [hw/ip/dma/dv/env/dma_scoreboard.sv:52-60]()

Sources: [hw/ip/dma/dv/env/dma_scoreboard.sv:5-110](), [hw/ip/dma/dv/env/dma_scoreboard.sv:124-537]()

### Coverage Collection

The `dma_env_cov` class defines functional coverage:

**Configuration Coverage** (`dma_config_cg`):
- Source/destination addresses and alignment [hw/ip/dma/dv/env/dma_env_cov.sv:54-68]()
- ASIDs and their combinations [hw/ip/dma/dv/env/dma_env_cov.sv:70-72]()
- Transfer sizes and transaction widths [hw/ip/dma/dv/env/dma_env_cov.sv:74-86]()
- Handshake mode and address increment/wrap settings [hw/ip/dma/dv/env/dma_env_cov.sv:96-104]()
- Memory range configurations [hw/ip/dma/dv/env/dma_env_cov.sv:88-94]()

**Error Coverage** (`dma_error_code_cg`):
- Each error type (source/destination address, opcode, size, ASID, etc.) [hw/ip/dma/dv/env/dma_env_cov.sv:209-215]()
- Bus errors on all three address spaces [hw/ip/dma/dv/env/dma_env_cov.sv:219-235]()

Sources: [hw/ip/dma/dv/env/dma_env_cov.sv:1-300](), [hw/ip/dma/dv/env/dma_env_cov.sv:49-263]()

### Address Generation Patterns

The DMA controller generates addresses based on `SRC_CONFIG` and `DST_CONFIG` registers:

**Auto-Increment Mode** (`increment=1`, `wrap=0`):
- Address increments by `transfer_width` after each transaction [hw/ip/dma/rtl/dma.sv:740-811]()

**Fixed Address Mode** (`increment=0`):
- Address remains constant [hw/ip/dma/rtl/dma_pkg.sv:49]()

**Chunk Wrap Mode** (`increment=1`, `wrap=1`):
- Address increments within chunk and resets at chunk boundary [hw/ip/dma/rtl/dma_pkg.sv:50]()

Sources: [hw/ip/dma/rtl/dma.sv:740-811](), [hw/ip/dma/data/dma.hjson:547-599]()

---

