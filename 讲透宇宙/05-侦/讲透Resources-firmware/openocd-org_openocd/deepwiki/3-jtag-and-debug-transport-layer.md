<!-- source: DeepWiki mcp.deepwiki.com · repo openocd-org/openocd · page 3 JTAG and Debug Transport Layer · fetched 2026-11-16 -->

# JTAG and Debug Transport Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/jtag/adapter.c](src/jtag/adapter.c)
- [src/jtag/adapter.h](src/jtag/adapter.h)
- [src/jtag/commands.c](src/jtag/commands.c)
- [src/jtag/commands.h](src/jtag/commands.h)
- [src/jtag/core.c](src/jtag/core.c)
- [src/jtag/drivers/driver.c](src/jtag/drivers/driver.c)
- [src/jtag/drivers/minidriver_imp.h](src/jtag/drivers/minidriver_imp.h)
- [src/jtag/hla/hla_transport.c](src/jtag/hla/hla_transport.c)
- [src/jtag/jtag.h](src/jtag/jtag.h)
- [src/jtag/minidriver.h](src/jtag/minidriver.h)
- [src/jtag/swd.h](src/jtag/swd.h)
- [src/jtag/swim.c](src/jtag/swim.c)
- [src/jtag/swim.h](src/jtag/swim.h)
- [src/jtag/tcl.c](src/jtag/tcl.c)
- [src/jtag/tcl.h](src/jtag/tcl.h)
- [src/target/adi_v5_dapdirect.c](src/target/adi_v5_dapdirect.c)
- [src/target/adi_v5_jtag.c](src/target/adi_v5_jtag.c)
- [src/target/adi_v5_swd.c](src/target/adi_v5_swd.c)
- [src/target/arm_adi_v5.c](src/target/arm_adi_v5.c)
- [src/target/arm_adi_v5.h](src/target/arm_adi_v5.h)
- [src/target/arm_cti.c](src/target/arm_cti.c)
- [src/target/arm_cti.h](src/target/arm_cti.h)
- [src/target/arm_dap.c](src/target/arm_dap.c)
- [src/target/arm_tpiu_swo.c](src/target/arm_tpiu_swo.c)
- [src/transport/transport.c](src/transport/transport.c)
- [src/transport/transport.h](src/transport/transport.h)

</details>



## Purpose and Scope

The JTAG and Debug Transport Layer provides the communication infrastructure between OpenOCD's high-level target operations and physical debug hardware. This layer implements debug protocols (JTAG and SWD), manages the ARM Debug Interface (ADI v5/v6), and abstracts hardware-specific adapter drivers into a unified interface.

**Related Pages:**
- For JTAG core implementation details (TAP state machine, scan operations, SVF/XSVF processing), see [JTAG Core and TAP State Machine](#3.1)
- For ARM-specific debug architecture (DAP/DP/AP details, MEM-AP operations, CoreSight integration), see [ARM Debug Interface Architecture (ADI v5/v6)](#3.2)
- For debug adapter driver implementation and interface specifications, see [Debug Adapter Driver Interface](#3.3)
- For target-level operations that consume this layer, see [Target Management Framework](#4.1)

---

## Transport Protocol Overview

OpenOCD supports two primary debug transport protocols for on-chip debugging:

| Protocol | Pin Count | Speed | Common Usage |
|----------|-----------|-------|--------------|
| **JTAG** | 4+ pins (TDI, TDO, TCK, TMS, optional TRST) | Typically slower | Legacy ARM cores, multi-device scan chains |
| **SWD** | 2 pins (SWDIO, SWCLK) | Higher throughput | Modern Cortex-M, Cortex-A cores |

### JTAG (Joint Test Action Group)

JTAG operates through a scan chain of Test Access Ports (TAPs), each with a state machine defined by IEEE 1149.1. Multiple devices can be daisy-chained, with each TAP having an instruction register (IR) and data registers (DR).

**Key Structures:**
- `struct jtag_tap` ([src/jtag/jtag.h:101-144]()) - Represents a single TAP in the scan chain
- `struct scan_field` ([src/jtag/jtag.h:87-99]()) - Defines data to be scanned in/out
- `enum tap_state` ([src/jtag/jtag.h:37-57]()) - TAP state machine states

**Sources:** [src/jtag/jtag.h:1-605](), [src/jtag/core.c:1-1947]()

### SWD (Serial Wire Debug)

SWD is a two-wire alternative to JTAG that provides similar debug capabilities with reduced pin count. It uses packet-based communication with 3-bit ACK responses.

**ACK Values:**
- `SWD_ACK_OK` (0x1) - Transaction successful
- `SWD_ACK_WAIT` (0x2) - Target busy, retry
- `SWD_ACK_FAULT` (0x4) - Error occurred

**Sources:** [src/target/arm_adi_v5.h:30-33](), [src/jtag/swd.h:1-100]()

---

## ARM Debug Interface (ADI) Architecture

The ARM Debug Interface defines a standardized architecture for accessing debug resources on ARM-based systems. OpenOCD primarily implements ADI v5 and v6.

### DAP/DP/AP Hierarchy

```mermaid
graph TB
    subgraph "Debug Interface Abstraction"
        DAP["struct adiv5_dap<br/>Debug Access Port<br/>Container for debug session"]
        DP["Debug Port (DP)<br/>Transport agent<br/>JTAG-DP or SW-DP"]
        AP["struct adiv5_ap<br/>Access Port (AP)<br/>Resource access interface"]
    end
    
    subgraph "AP Types"
        MEMAP["MEM-AP<br/>Memory access<br/>CSW, TAR, DRW registers"]
        JTAGAP["JTAG-AP<br/>JTAG scan chain access"]
        COMAP["COM-AP<br/>Communication channels"]
    end
    
    subgraph "Transport Implementations"
        JTAG_IMPL["adi_v5_jtag.c<br/>JTAG-DP implementation<br/>DPACC/APACC instructions"]
        SWD_IMPL["adi_v5_swd.c<br/>SW-DP implementation<br/>2-wire protocol"]
    end
    
    subgraph "Operations Interface"
        DAP_OPS["struct dap_ops<br/>connect()<br/>queue_dp_read/write()<br/>queue_ap_read/write()<br/>run()"]
    end
    
    DAP --> DP
    DAP --> AP
    AP --> MEMAP
    AP --> JTAGAP
    AP --> COMAP
    DP --> DAP_OPS
    DAP_OPS --> JTAG_IMPL
    DAP_OPS --> SWD_IMPL
```

**Sources:** [src/target/arm_adi_v5.h:246-330](), [src/target/arm_adi_v5.h:332-470](), [src/target/arm_adi_v5.c:21-67]()

### Key Data Structures

#### `struct adiv5_dap`

The DAP structure represents a complete debug session and manages the connection to a target device.

```
Key Fields:
- const struct dap_ops *ops          - Transport-specific operations
- struct jtag_tap *tap               - Associated JTAG TAP (if using JTAG)
- uint32_t dp_ctrl_stat              - DP control/status register cache
- struct adiv5_ap ap[DP_APSEL_MAX+1] - Array of Access Ports
- uint64_t select                    - Cached SELECT register value
- bool select_valid                  - SELECT cache validity flag
- struct list_head cmd_journal       - Queued transaction list
```

**Source:** [src/target/arm_adi_v5.h:348-470]()

#### `struct adiv5_ap`

The AP structure represents an Access Port for accessing target resources.

```
Key Fields for MEM-AP:
- struct adiv5_dap *dap              - Parent DAP
- uint64_t ap_num                    - AP number/address
- uint32_t csw_default               - Default CSW register value
- uint32_t csw_value                 - Cached CSW register value
- target_addr_t tar_value            - Cached TAR register value
- bool tar_valid                     - TAR cache validity
- uint32_t tar_autoincr_block        - TAR autoincrement block size
- bool packed_transfers_supported    - Supports packed byte/halfword transfers
- bool unaligned_access_bad          - Unaligned access not supported
```

**Source:** [src/target/arm_adi_v5.h:250-329]()

---

## MEM-AP Register Map

The Memory Access Port (MEM-AP) provides memory-mapped access to target resources.

| Register | Offset (ADIv5) | Purpose |
|----------|----------------|---------|
| CSW | 0x00 | Control/Status Word - access size, address increment mode |
| TAR | 0x04 | Transfer Address Register - target address |
| TAR64 | 0x08 | 64-bit TAR extension (large physical address) |
| DRW | 0x0C | Data Read/Write - access target memory at TAR |
| BD0-BD3 | 0x10-0x1C | Banked Data registers - avoid TAR updates |
| CFG | 0xF4 | Configuration - big-endian, large address support |
| BASE | 0xF8 | Debug Base Address - CoreSight component location |
| IDR | 0xFC | Identification Register - AP type and version |

**CSW Register Fields:**
- Size (bits 2:0): 0=8-bit, 1=16-bit, 2=32-bit, 3=64-bit, etc.
- AddrInc (bits 5:4): 0=off, 1=single, 2=packed
- DeviceEn (bit 6): Enable device access
- DbgSwEnable (bit 31): Enable debug software access

**Sources:** [src/target/arm_adi_v5.h:118-210](), [src/target/arm_adi_v5.c:102-232]()

---

## Transaction Queuing and Batching

### Command Queue Architecture

OpenOCD uses a transaction queue to batch debug operations, reducing communication overhead and improving performance.

```mermaid
sequenceDiagram
    participant Target as "Target Layer<br/>target_read_memory()"
    participant AP as "Access Port<br/>mem_ap_read_buf()"
    participant Queue as "Command Queue<br/>dap_cmd structures"
    participant Transport as "Transport Layer<br/>dap_ops->run()"
    participant HW as "Hardware<br/>Debug Adapter"
    
    Target->>AP: Read 1KB from 0x20000000
    AP->>AP: Setup CSW (32-bit, auto-inc)
    AP->>AP: Setup TAR (0x20000000)
    
    loop For each word
        AP->>Queue: Queue AP_REG_DRW read
    end
    
    AP->>Transport: dap_run()
    Transport->>HW: Execute batch of reads
    HW-->>Transport: Return data
    Transport-->>AP: Fill buffers
    AP-->>Target: Return data
```

**Sources:** [src/target/arm_adi_v5.c:612-728](), [src/target/adi_v5_jtag.c:177-208]()

### JTAG Command Queuing

For JTAG transport, commands are queued as `struct dap_cmd` objects:

```
struct dap_cmd {
    struct list_head lh;
    uint8_t instr;              - JTAG_DP_DPACC or JTAG_DP_APACC
    uint16_t reg_addr;          - Register address
    uint8_t rnw;                - Read/Write flag
    uint8_t *invalue;           - Buffer for read data
    uint8_t ack;                - ACK response
    uint32_t memaccess_tck;     - Extra TCK cycles after AP access
    uint64_t dp_select;         - SELECT register value
    struct scan_field fields[2]; - JTAG scan fields
}
```

**Source:** [src/target/adi_v5_jtag.c:111-125]()

### Transaction Flow Diagram

```mermaid
graph LR
    subgraph "High-Level Operation"
        READ["mem_ap_read_u32()<br/>0x20001000"]
    end
    
    subgraph "Register Setup"
        CSW["Queue CSW write<br/>32-bit, single increment"]
        TAR["Queue TAR write<br/>0x20001000 & 0xFFFFFFF0"]
        BD["Queue BD0 read<br/>offset = addr & 0xC"]
    end
    
    subgraph "Transport Execution"
        RUN["dap_run()"]
        JTAG["For JTAG:<br/>Execute APACC scans<br/>with WAIT retry"]
        SWD["For SWD:<br/>Execute packet sequences<br/>with WAIT retry"]
    end
    
    READ --> CSW
    CSW --> TAR
    TAR --> BD
    BD --> RUN
    RUN --> JTAG
    RUN --> SWD
```

**Sources:** [src/target/arm_adi_v5.c:245-260](), [src/target/adi_v5_jtag.c:248-286](), [src/target/adi_v5_swd.c:122-135]()

---

## Memory Access Optimization

### Banked Addressing

MEM-AP provides banked data registers (BD0-BD3) that allow accessing multiple addresses within a 16-byte block without updating TAR, reducing transaction overhead.

**Example:** Reading from address 0x20001004:
1. Setup TAR = 0x20001000 (aligned to 16-byte boundary)
2. Read from BD1 (offset 0x4) instead of DRW

**Implementation:** [src/target/arm_adi_v5.c:245-260]()

### TAR Auto-Increment

The CSW register's AddrInc field enables automatic TAR increment after each DRW access:
- **CSW_ADDRINC_SINGLE**: TAR increments by access size (1/2/4/8 bytes)
- **CSW_ADDRINC_PACKED**: Four bytes are transferred from each DRW operation regardless of size

**Source:** [src/target/arm_adi_v5.c:165-203]()

### Packed Transfers

For 8-bit and 16-bit accesses, packed mode allows transferring 4 bytes per DRW operation:
- 8-bit packed: Four byte reads/writes per DRW access
- 16-bit packed: Two halfword reads/writes per DRW access

Not all MEM-APs support packed transfers; OpenOCD probes for support at runtime.

**Source:** [src/target/arm_adi_v5.c:353-467]()

---

## Transport-Specific Implementations

### JTAG Transport

JTAG-DP uses two instructions to access the Debug Port and Access Ports:

| Instruction | Value | Purpose |
|-------------|-------|---------|
| JTAG_DP_DPACC | 0xFA | Access DP registers |
| JTAG_DP_APACC | 0xFB | Access AP registers |
| JTAG_DP_ABORT | 0xF8 | Clear sticky errors |
| JTAG_DP_IDCODE | 0xFE | Read DP identification |

Each access scans a 35-bit value (3-bit address/RnW + 32-bit data), with 3-bit ACK response.

**Key Functions:**
- `adi_jtag_dp_scan_cmd()` ([src/target/adi_v5_jtag.c:248-257]()) - Queue JTAG scan operation
- `jtag_ap_q_read()` / `jtag_ap_q_write()` - Queue AP register access
- `jtag_dp_q_read()` / `jtag_dp_q_write()` - Queue DP register access

**Sources:** [src/target/adi_v5_jtag.c:36-47](), [src/target/adi_v5_jtag.c:248-286]()

### SWD Transport

SWD uses 8-bit command packets followed by 3-bit ACK and 32-bit data (for reads):

**Command Packet Format:**
```
Bit 0: START (always 1)
Bit 1: APnDP (0=DP, 1=AP)
Bit 2: RnW (0=write, 1=read)
Bits 4:3: A[3:2] register address
Bit 5: Parity
Bit 6: STOP (always 0)
Bit 7: PARK (always 1)
```

**Key Functions:**
- `swd_queue_dp_read_inner()` ([src/target/adi_v5_swd.c:130-145]()) / `swd_queue_dp_write_inner()` ([src/target/adi_v5_swd.c:148-192]()) - Queue DP access
- `swd_queue_ap_read()` / `swd_queue_ap_write()` - Queue AP access
- `swd_cmd()` - Construct command byte with parity

**Sources:** [src/target/adi_v5_swd.c:54-176](), [src/jtag/swd.h:35-48]()

### SWD Multidrop Support

ADIv6 introduces multidrop SWD, allowing multiple devices on a single SWD bus. Devices are selected using the TARGETSEL register with dormant state transitions.

**Selection Sequence:**
1. Send JTAG_TO_DORMANT sequence
2. Send DORMANT_TO_SWD sequence
3. Write DP_TARGETSEL with target identifier
4. Read DP_DPIDR to verify connection
5. Read DP_DLPIDR to confirm target instance

**Source:** [src/target/adi_v5_swd.c:179-230]()

---

## Integration Points

### Upper Layer Integration (Target Operations)

Target implementations access memory through MEM-AP operations:

```mermaid
graph TB
    TARGET["Target Implementation<br/>cortex_m.c, cortex_a.c"]
    ARM_ADI["ARM ADI v5 Interface<br/>arm_adi_v5.c"]
    MEMOP["mem_ap_read_buf()<br/>mem_ap_write_buf()"]
    SETUP["mem_ap_setup_transfer()<br/>Configure CSW, TAR"]
    QUEUE["dap_queue_ap_read/write()<br/>Queue transactions"]
    RUN["dap_run()<br/>Execute queue"]
    
    TARGET --> ARM_ADI
    ARM_ADI --> MEMOP
    MEMOP --> SETUP
    SETUP --> QUEUE
    QUEUE --> RUN
```

**Example Call Chain:**
1. `target_read_memory()` (generic target layer)
2. `cortex_m_read_memory()` (Cortex-M specific)
3. `mem_ap_read_buf()` (MEM-AP abstraction)
4. `mem_ap_setup_transfer()` (configure CSW/TAR)
5. `dap_queue_ap_read()` (queue read operations)
6. `dap_run()` (execute transaction queue)

**Sources:** [src/target/arm_adi_v5.c:730-752](), [src/target/arm_adi_v5.c:612-728]()

### Lower Layer Integration (Adapter Drivers)

The `struct dap_ops` interface abstracts transport-specific operations:

```
struct dap_ops {
    int (*connect)(struct adiv5_dap *dap);
    int (*send_sequence)(struct adiv5_dap *dap, enum swd_special_seq seq);
    int (*queue_dp_read)(struct adiv5_dap *dap, unsigned reg, uint32_t *data);
    int (*queue_dp_write)(struct adiv5_dap *dap, unsigned reg, uint32_t data);
    int (*queue_ap_read)(struct adiv5_ap *ap, unsigned reg, uint32_t *data);
    int (*queue_ap_write)(struct adiv5_ap *ap, unsigned reg, uint32_t data);
    int (*queue_ap_abort)(struct adiv5_dap *dap, uint8_t *ack);
    int (*run)(struct adiv5_dap *dap);
    int (*quit)(struct adiv5_dap *dap);
};
```

**Implementations:**
- `jtag_dp_ops` - JTAG transport ([src/target/adi_v5_jtag.c:543-554]())
- `swd_dap_ops` - SWD transport ([src/target/adi_v5_swd.c:655-667]())

**Sources:** [src/target/arm_adi_v5.h:472-536](), [src/target/arm_dap.c:90-157]()

---

## Error Handling and Recovery

### Sticky Error Flags

The DP CTRL/STAT register contains sticky error flags that persist until explicitly cleared:

| Flag | Bit | Meaning |
|------|-----|---------|
| SSTICKYORUN | 1 | Overrun error (transaction queue overflow) |
| SSTICKYCMP | 4 | Comparison mismatch (for pushed-compare) |
| SSTICKYERR | 5 | General sticky error |
| WDATAERR | 7 | Write data error (SWD only) |

**Clearing Errors:** Write to DP_ABORT register
- `ORUNERRCLR` (bit 4) - Clear overrun error
- `STKERRCLR` (bit 2) - Clear sticky error (SWD)
- `WDERRCLR` (bit 3) - Clear write data error (SWD)

**Sources:** [src/target/arm_adi_v5.h:67-96](), [src/target/adi_v5_swd.c:75-82]()

### WAIT Retry Logic

When a target is busy, it responds with WAIT ACK. OpenOCD automatically retries the transaction.

**JTAG WAIT Handling:**
- Check ACK after APACC/DPACC scan
- If WAIT, retry after delay
- Maximum retry count configured per adapter

**SWD WAIT Handling:**
- Receive 3-bit ACK = 0x2 (WAIT)
- Retry transaction
- Exponential backoff or fixed delay

**Sources:** [src/target/adi_v5_jtag.c:371-409](), [src/target/adi_v5_swd.c:417-448]()

---

## Performance Considerations

### Transaction Batching

Batching multiple operations into a single queue execution significantly improves performance:

**Without Batching:**
- Read 256 words = 256 individual USB round-trips
- Total time ≈ 256 × USB_latency

**With Batching:**
- Read 256 words = 1 setup + 256 queued reads + 1 execute
- Total time ≈ USB_latency + (256 × adapter_processing_time)

**Implementation:** Commands are queued via `dap_queue_ap_read()` and executed together via `dap_run()`.

**Source:** [src/target/arm_adi_v5.c:612-728]()

### CSW/TAR Caching

OpenOCD caches CSW and TAR register values to avoid redundant writes:

```c
if (csw != ap->csw_value) {
    dap_queue_ap_write(ap, MEM_AP_REG_CSW(ap->dap), csw);
    ap->csw_value = csw;
}

if (!ap->tar_valid || tar != ap->tar_value) {
    dap_queue_ap_write(ap, MEM_AP_REG_TAR(ap->dap), (uint32_t)(tar & 0xffffffffUL));
    ap->tar_value = tar;
    ap->tar_valid = true;
}
```

**Source:** [src/target/arm_adi_v5.c:102-136]()

### Memory Access Ticks

For JTAG transport, additional TCK cycles can be added after MEM-AP access to allow hardware time to complete memory operations:

```c
ap->memaccess_tck = 8;  /* 8 extra TCK cycles after AP access */
```

Configured per-AP and tunable based on target requirements.

**Source:** [src/target/adi_v5_jtag.c:282-283](), [src/target/arm_adi_v5.h:306]()

---

## Key APIs and Entry Points

### DAP Initialization

```c
dap_dp_init() // Initialize Debug Port, power up debug domains
dap_dp_init_or_reconnect() // Initialize or reconnect after error
mem_ap_init() // Initialize Memory Access Port, probe capabilities
```

**Source:** [src/target/arm_adi_v5.c:787-946]()

### Memory Access

```c
mem_ap_read_u32() // Async read of 32-bit word
mem_ap_write_u32() // Async write of 32-bit word
mem_ap_read_atomic_u32() // Synchronous read (executes queue)
mem_ap_write_atomic_u32() // Synchronous write (executes queue)
mem_ap_read_buf() // Read buffer with specified access size
mem_ap_write_buf() // Write buffer with specified access size
```

**Source:** [src/target/arm_adi_v5.c:245-752]()

### Register Access

```c
dap_queue_dp_read() // Queue DP register read
dap_queue_dp_write() // Queue DP register write
dap_queue_ap_read() // Queue AP register read
dap_queue_ap_write() // Queue AP register write
dap_run() // Execute queued transactions
```

**Source:** [src/target/arm_adi_v5.h:553-576]()

### Transport Control

```c
dap_to_swd() // Switch from JTAG to SWD mode
dap_to_jtag() // Switch from SWD to JTAG mode
dap_send_sequence() // Send special sequence (line reset, dormant, etc.)
```

**Source:** [src/target/arm_adi_v5.c:960-983]()

---

## Quirks and Hardware Workarounds

### TI BE-32 Quirks

Some TI processors (TMS470, TMS570) use big-endian memory ordering despite ARMv7 architecture. Special handling is required for byte ordering in memory accesses.

**Flag:** `dap->ti_be_32_quirks`

**Source:** [src/target/arm_adi_v5.c:489-630]()

### Nuvoton NPCX Quirks

Nuvoton NPCX M4 has issues with non-4-byte-aligned MMIO writes. Workaround: mirror data to all 4 bytes of DRW register.

**Flag:** `dap->nu_npcx_quirks`

**Source:** [src/target/arm_adi_v5.c:523-563]()

### ST-Link AP Write Flush

ST-Link adapters require a dummy DP_RDBUFF read after AP writes to ensure the write completes.

**Flag:** `dap->stlink_flush_ap_write`

**Source:** [src/target/arm_adi_v5.h:408]()

---

