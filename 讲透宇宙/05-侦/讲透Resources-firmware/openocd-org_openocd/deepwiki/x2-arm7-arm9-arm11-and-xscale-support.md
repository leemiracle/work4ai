<!-- source: DeepWiki mcp.deepwiki.com · repo openocd-org/openocd · extra page ARM7, ARM9, ARM11, and XScale Support · fetched 2026-11-16 -->

# ARM7, ARM9, ARM11, and XScale Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/target/arm11.c](src/target/arm11.c)
- [src/target/arm11.h](src/target/arm11.h)
- [src/target/arm11_dbgtap.c](src/target/arm11_dbgtap.c)
- [src/target/arm11_dbgtap.h](src/target/arm11_dbgtap.h)
- [src/target/arm720t.c](src/target/arm720t.c)
- [src/target/arm720t.h](src/target/arm720t.h)
- [src/target/arm7_9_common.c](src/target/arm7_9_common.c)
- [src/target/arm7_9_common.h](src/target/arm7_9_common.h)
- [src/target/arm7tdmi.c](src/target/arm7tdmi.c)
- [src/target/arm7tdmi.h](src/target/arm7tdmi.h)
- [src/target/arm920t.c](src/target/arm920t.c)
- [src/target/arm920t.h](src/target/arm920t.h)
- [src/target/arm926ejs.c](src/target/arm926ejs.c)
- [src/target/arm926ejs.h](src/target/arm926ejs.h)
- [src/target/arm946e.c](src/target/arm946e.c)
- [src/target/arm966e.c](src/target/arm966e.c)
- [src/target/arm966e.h](src/target/arm966e.h)
- [src/target/arm9tdmi.c](src/target/arm9tdmi.c)
- [src/target/arm9tdmi.h](src/target/arm9tdmi.h)
- [src/target/embeddedice.c](src/target/embeddedice.c)
- [src/target/etb.c](src/target/etb.c)
- [src/target/etb.h](src/target/etb.h)
- [src/target/etm.c](src/target/etm.c)
- [src/target/etm.h](src/target/etm.h)
- [src/target/etm_dummy.c](src/target/etm_dummy.c)
- [src/target/fa526.c](src/target/fa526.c)
- [src/target/feroceon.c](src/target/feroceon.c)
- [src/target/xscale.c](src/target/xscale.c)
- [src/target/xscale.h](src/target/xscale.h)

</details>





This document covers OpenOCD's support for legacy ARM processor architectures: ARM7TDMI, ARM9TDMI/ARM9E-S, ARM11, and Intel XScale cores. These processors use EmbeddedICE or proprietary debug interfaces rather than the modern CoreSight debug architecture. For ARMv7-M (Cortex-M) support, see [Cortex-M and ARMv7-M Support](#4.2.1). For ARMv7-A (Cortex-A) support, see [Cortex-A and ARMv7-A Support](#4.2.2).

## Architecture Overview

These processor families represent ARM's earlier generations before the unified Cortex branding:

| Family | Architecture | Pipeline | Debug Interface | Key Examples |
|--------|-------------|----------|-----------------|--------------|
| ARM7TDMI | ARMv4T | 3-stage | EmbeddedICE | ARM7TDMI, ARM720T |
| ARM9TDMI | ARMv4T | 5-stage | EmbeddedICE | ARM920T, ARM922T |
| ARM9E-S | ARMv5TE | 5-stage | EmbeddedICE | ARM926EJ-S, ARM946E-S, ARM966E-S |
| ARM11 | ARMv6 | 8-stage | ARM11 Debug TAP | ARM1136, ARM1156, ARM1176 |
| XScale | ARMv5TE | 7-stage | XScale Debug Handler | PXA255, PXA270, IXP425 |

**Common Characteristics:**
- Multiple processor modes with banked registers
- Thumb instruction set support (ARM7TDMI and later)
- Optional MMU and caches
- CP15 coprocessor for system control
- JTAG-based debugging

Sources: [src/target/arm7_9_common.c:34-50](), [src/target/arm11.c:1-12](), [src/target/xscale.c:31-48]()

## Target Type Hierarchy

```mermaid
graph TB
    TARGET["struct target<br/>Generic target interface"]
    ARM_BASE["struct arm<br/>arm.h<br/>Base ARM architecture"]
    
    ARM7_9["struct arm7_9_common<br/>arm7_9_common.h:28-82<br/>EmbeddedICE infrastructure"]
    ARM11["struct arm11_common<br/>arm11.h:36-70<br/>ARM11-specific state"]
    XSCALE["struct xscale_common<br/>xscale.h:36-70<br/>XScale-specific state"]
    
    ARM7TDMI["arm7tdmi_target<br/>arm7tdmi.c<br/>ARM7TDMI core"]
    ARM9TDMI["arm9tdmi_target<br/>arm9tdmi.c<br/>ARM9TDMI/ARM9E-S"]
    ARM920T["arm920t_target<br/>arm920t.c<br/>ARM920T + MMU"]
    ARM926["arm926ejs_target<br/>arm926ejs.c<br/>ARM926EJ-S + MMU"]
    ARM720T["arm720t_target<br/>arm720t.c<br/>ARM720T + MMU"]
    ARM966["arm966e_target<br/>arm966e.c<br/>ARM966E-S no MMU"]
    FA526["fa526_target<br/>fa526.c<br/>FA526 core"]
    FEROCEON["feroceon_target<br/>feroceon.c<br/>Feroceon core"]
    ARM946E["arm946e_target<br/>arm946e.c<br/>ARM946E-S"]
    
    TARGET --> ARM_BASE
    ARM_BASE --> ARM7_9
    ARM_BASE --> ARM11
    ARM_BASE --> XSCALE
    
    ARM7_9 --> ARM7TDMI
    ARM7_9 --> ARM9TDMI
    ARM7_9 --> ARM920T
    ARM7_9 --> ARM926
    ARM7_9 --> ARM720T
    ARM7_9 --> ARM966
    ARM7_9 --> FA526
    ARM7_9 --> FEROCEON
    ARM7_9 --> ARM946E
    
    ARM7_9 -.uses.-> EICE["EmbeddedICE<br/>embeddedice.c"]
    ARM11 -.uses.-> DPM["arm_dpm<br/>Debug Programmers' Model"]
    XSCALE -.uses.-> HANDLER["Debug Handler<br/>mini-ICache code"]
```

Sources: [src/target/arm7_9_common.h:23-82](), [src/target/arm11.h:36-70](), [src/target/xscale.h:36-70]()

## EmbeddedICE Debug Architecture (ARM7/ARM9)

ARM7 and ARM9 processors use the EmbeddedICE debug module, which provides hardware breakpoints, watchpoints, and debug state control through dedicated JTAG scan chains.

### EmbeddedICE Register Set

```mermaid
graph TB
    subgraph "JTAG Scan Chains"
        CHAIN1["Scan Chain 1<br/>Debug/EmbeddedICE"]
        CHAIN2["Scan Chain 2<br/>EmbeddedICE Registers"]
    end
    
    subgraph "EmbeddedICE Registers"
        DBG_CTRL["Debug Control<br/>EICE_DBG_CTRL"]
        DBG_STAT["Debug Status<br/>EICE_DBG_STAT<br/>Method of Entry bits"]
        
        W0_ADDR["Watchpoint 0 Address<br/>EICE_W0_ADDR_VALUE"]
        W0_MASK["Watchpoint 0 Mask<br/>EICE_W0_ADDR_MASK"]
        W0_DATA["Watchpoint 0 Data<br/>EICE_W0_DATA_VALUE"]
        W0_CTRL["Watchpoint 0 Control<br/>EICE_W0_CONTROL_VALUE"]
        
        W1_ADDR["Watchpoint 1 Address<br/>EICE_W1_ADDR_VALUE"]
        W1_MASK["Watchpoint 1 Mask<br/>EICE_W1_ADDR_MASK"]
        W1_DATA["Watchpoint 1 Data<br/>EICE_W1_DATA_VALUE"]
        W1_CTRL["Watchpoint 1 Control<br/>EICE_W1_CONTROL_VALUE"]
    end
    
    subgraph "Usage"
        HW_BP["Hardware Breakpoints<br/>address match only"]
        WATCHPOINT["Watchpoints<br/>data value match"]
        SW_BP["Software Breakpoints<br/>BKPT instruction detection"]
    end
    
    CHAIN2 --> DBG_CTRL
    CHAIN2 --> DBG_STAT
    CHAIN2 --> W0_ADDR
    CHAIN2 --> W0_MASK
    CHAIN2 --> W0_DATA
    CHAIN2 --> W0_CTRL
    CHAIN2 --> W1_ADDR
    CHAIN2 --> W1_MASK
    CHAIN2 --> W1_DATA
    CHAIN2 --> W1_CTRL
    
    W0_ADDR --> HW_BP
    W0_CTRL --> HW_BP
    W0_DATA --> WATCHPOINT
    W1_ADDR --> SW_BP
```

### EmbeddedICE Operations

**Watchpoint Configuration:**
The `arm7_9_set_breakpoint()` function configures hardware breakpoints using EmbeddedICE watchpoint units:

```c
// Hardware breakpoint setup in arm7_9_common.c:191-214
if (breakpoint->type == BKPT_HARD) {
    uint32_t mask = (breakpoint->length == 4) ? 0x3u : 0x1u;
    
    if (breakpoint->number == 0) {
        embeddedice_set_reg(&arm7_9->eice_cache->reg_list[EICE_W0_ADDR_VALUE], 
                           breakpoint->address);
        embeddedice_set_reg(&arm7_9->eice_cache->reg_list[EICE_W0_ADDR_MASK], 
                           mask);
        embeddedice_set_reg(&arm7_9->eice_cache->reg_list[EICE_W0_CONTROL_VALUE], 
                           EICE_W_CTRL_ENABLE);
    }
}
```

**Software Breakpoint Support:**
Software breakpoints use one watchpoint unit to detect BKPT instruction execution:

```c
// Software breakpoint detection in arm7_9_common.c:108-150
if (arm7_9->sw_breakpoints_added == 1) {
    // Configure watchpoint 0 to match ARM breakpoint instruction
    embeddedice_set_reg(&arm7_9->eice_cache->reg_list[EICE_W0_DATA_VALUE], 
                       arm7_9->arm_bkpt);
    embeddedice_set_reg(&arm7_9->eice_cache->reg_list[EICE_W0_CONTROL_VALUE], 
                       EICE_W_CTRL_ENABLE);
}
```

Sources: [src/target/arm7_9_common.c:54-150](), [src/target/arm7_9_common.c:176-274]()

## ARM11 Debug Architecture

ARM11 uses a different debug architecture based on scan chain 7 for register access and the Debug Programmers' Model (DPM) for instruction execution.

### ARM11 JTAG Scan Chains

```mermaid
graph LR
    subgraph "ARM11 JTAG Instructions"
        SCAN_N["SCAN_N<br/>Select scan chain"]
        HALT["HALT<br/>Enter debug state"]
        RESTART["RESTART<br/>Exit debug state"]
        INTEST["INTEST<br/>Access scan chain data"]
        ITRSEL["ITRSEL<br/>Instruction Transfer Register"]
    end
    
    subgraph "Scan Chains"
        CHAIN0["Chain 0: Unused"]
        CHAIN1["Chain 1: Debug TAP<br/>Breakpoint/watchpoint status"]
        CHAIN2["Chain 2: EmbeddedICE"]
        CHAIN4["Chain 4: ETM"]
        CHAIN5["Chain 5: ITR/DTR<br/>Instruction/Data Transfer"]
        CHAIN6["Chain 6: ETM"]
        CHAIN7["Chain 7: Scan Chain 7<br/>CP14 debug registers"]
    end
    
    SCAN_N --> CHAIN1
    SCAN_N --> CHAIN5
    SCAN_N --> CHAIN7
    INTEST --> CHAIN5
```

Sources: [src/target/arm11.h:82-91]()

**Scan Chain 7 Registers:**

| Address | Register | Purpose |
|---------|----------|---------|
| 7 | VCR | Vector Catch Register |
| 8 | PC | Program Counter |
| 64-69 | BVR0-BVR5 | Breakpoint Value Registers |
| 80-85 | BCR0-BCR5 | Breakpoint Control Registers |
| 96-101 | WVR0-WVR5 | Watchpoint Value Registers |
| 112-117 | WCR0-WCR5 | Watchpoint Control Registers |

Sources: [src/target/arm11.h:93-101]()

### ITR/DTR Instruction Execution

ARM11 uses the Instruction Transfer Register (ITR) and Data Transfer Register (DTR) for executing instructions and transferring data. The `arm11_add_ir()` function is used to set the JTAG instruction register, and `arm11_add_dr_scan_vc()` adds data register scans, handling TAP state transitions. [src/target/arm11_dbgtap.c:124-142](), [src/target/arm11_dbgtap.c:54-62]()

```mermaid
sequenceDiagram
    participant OCD as OpenOCD
    participant ITR as ITR Register
    participant Core as ARM11 Core
    participant DTR as DTR Register
    
    Note over OCD,DTR: Register Read Operation
    OCD->>ITR: Write MCR instruction<br/>(move register to DTR)
    ITR->>Core: Execute MCR
    Core->>DTR: Write register value
    DTR->>OCD: Read data via JTAG
    
    Note over OCD,DTR: Register Write Operation
    OCD->>DTR: Write data via JTAG
    DTR->>Core: Data available
    OCD->>ITR: Write MRC instruction<br/>(move DTR to register)
    ITR->>Core: Execute MRC
    Core->>DTR: Read data
```

**Implementation:**

```c
// ITR execution in arm11.c:76-210
int arm11_run_instr_data_prepare(struct arm11_common *arm11) {
    // Enable ITR mode in DSCR
    return arm11_write_dscr(arm11, DSCR_ITR_EN | arm11->dscr);
}

// Execute instruction with data transfer
int arm11_run_instr_data_from_core_via_r0(struct arm11_common *arm11,
                                           uint32_t opcode, uint32_t *data) {
    // Write instruction to ITR
    // Read result from DTR
}
```

Sources: [src/target/arm11.c:76-210](), [src/target/arm11_dbgtap.c:1-222](), [src/target/arm11.h:36-103]()

## XScale-Specific Debug Architecture

Intel XScale processors use a unique debug architecture with a debug handler loaded into the mini-instruction cache (mini-ICache).

### XScale Debug Handler Mechanism

```mermaid
graph TB
    subgraph "XScale Debug Infrastructure"
        JTAG["JTAG Interface"]
        DCSR["DCSR Register<br/>Debug Control/Status<br/>XSCALE_DCSR"]
        TX["TX Register<br/>Debug handler → OpenOCD<br/>XSCALE_TX"]
        RX["RX Register<br/>OpenOCD → Debug handler<br/>XSCALE_RX"]
        HANDLER["Debug Handler<br/>2K mini-ICache code<br/>xscale_debug_handler"]
    end
    
    subgraph "XScale Core"
        MINI_IC["Mini-ICache<br/>2KB dedicated memory"]
        VECTORS["Exception Vectors<br/>High/Low vectors"]
        CORE["Core Execution"]
    end
    
    subgraph "Debug Operations"
        POLL["Poll TX for debug entry"]
        SEND["Send commands via RX"]
        RECEIVE["Receive data via TX"]
        RESUME["Resume via RX command"]
    end
    
    JTAG --> DCSR
    JTAG --> TX
    JTAG --> RX
    
    HANDLER --> MINI_IC
    HANDLER --> VECTORS
    
    TX --> POLL
    RX --> SEND
    TX --> RECEIVE
    RX --> RESUME
    
    MINI_IC --> CORE
```

Sources: [src/target/xscale.c:89-90]()

### Debug Handler Loading

The debug handler is loaded into the mini-ICache at addresses 0x0 and 0xFFFF0000 (low and high vectors). The `xscale_debug_handler` array [src/target/xscale.c:62-67]() contains the binary code for this handler.

```c
// Loading exception vectors in xscale.c:719-771
static int xscale_update_vectors(struct target *target) {
    struct xscale_common *xscale = target_to_xscale(target);
    
    // Calculate branches to debug handler
    low_reset_branch = (xscale->handler_address + 0x20 - 0x0 - 0x8) >> 2;
    high_reset_branch = (xscale->handler_address + 0x20 - 0xffff0000 - 0x8) >> 2;
    
    xscale->low_vectors[0] = ARMV4_5_B((low_reset_branch & 0xffffff), 0);
    xscale->high_vectors[0] = ARMV4_5_B((high_reset_branch & 0xffffff), 0);
    
    // Load into mini-ICache
    xscale_load_ic(target, 0x0, xscale->low_vectors);
    xscale_load_ic(target, 0xffff0000, xscale->high_vectors);
}
```

Sources: [src/target/xscale.c:719-771]()

### TX/RX Communication Protocol

The `XSCALE_TX` and `XSCALE_RX` registers [src/target/xscale.c:89-90]() are used for communication between OpenOCD and the debug handler. `xscale_read_dcsr()` [src/target/xscale.c:160-212]() is used to read the Debug Control and Status Register.

**Polling for Debug Entry:**

```c
// Poll TX register in xscale.c:797-832
static int xscale_poll(struct target *target) {
    if ((target->state == TARGET_RUNNING) || 
        (target->state == TARGET_DEBUG_RUNNING)) {
        
        retval = xscale_read_tx(target, 0);
        if (retval == ERROR_OK) {
            // TX has data - entered debug state
            target->state = TARGET_HALTED;
            retval = xscale_debug_entry(target);
        }
    }
}
```

**Sending Commands:**

```c
// Send data via RX in xscale.c:417-493
static int xscale_write_rx(struct target *target) {
    // Poll until rx_read is low
    // Set rx_valid to transfer data
    field2 = 0x1;
    jtag_add_dr_scan(target->tap, 3, fields, TAP_IDLE);
}
```

Sources: [src/target/xscale.c:62-67](), [src/target/xscale.c:719-771](), [src/target/xscale.c:797-832]()

## CP15 Coprocessor Access Mechanisms

ARM processors with MMU support use Coprocessor 15 (CP15) for system control, memory management, and cache operations. OpenOCD implements two access modes for CP15 registers.

### Physical vs Interpreted Access Modes

```mermaid
graph TB
    subgraph "Physical Access Mode"
        PHYS_WRITE["arm920t_write_cp15_physical<br/>arm920t.c:123-169"]
        PHYS_READ["arm920t_read_cp15_physical<br/>arm920t.c:71-121"]
        PHYS_SCAN["Scan Chain 15<br/>Direct register access<br/>6-bit address space"]
    end
    
    subgraph "Interpreted Access Mode"
        INTERP_WRITE["arm920t_write_cp15_interpreted<br/>arm920t.c:282-324"]
        INTERP_READ["arm920t_read_cp15_interpreted<br/>arm920t.c:234-280"]
        INTERP_EXEC["arm920t_execute_cp15<br/>Execute MRC/MCR via scan chain"]
        TESTSTATE["CP15 Test State Register<br/>Enable interpreted mode"]
    end
    
    subgraph "CP15 Operations"
        MMU["MMU Control<br/>Enable/disable translation"]
        CACHE["Cache Control<br/>I-cache, D-cache operations"]
        TLB["TLB Operations<br/>Invalidate entries"]
        TTB["Translation Table Base"]
    end
    
    PHYS_WRITE --> PHYS_SCAN
    PHYS_READ --> PHYS_SCAN
    
    INTERP_WRITE --> TESTSTATE
    INTERP_READ --> TESTSTATE
    TESTSTATE --> INTERP_EXEC
    
    PHYS_SCAN --> MMU
    PHYS_SCAN --> CACHE
    INTERP_EXEC --> TLB
    INTERP_EXEC --> TTB
```

### Physical Access Implementation (ARM920T)

Physical access provides direct register access through scan chain 15 with a 6-bit address space:

```c
// Physical read in arm920t.c:71-121
static int arm920t_read_cp15_physical(struct target *target,
                                      int reg_addr, uint32_t *value) {
    // Select scan chain 15
    arm_jtag_scann(jtag_info, 0xf, TAP_IDLE);
    
    // Setup fields: access_type=1 (physical), reg_addr (6 bits)
    fields[0].num_bits = 1;
    fields[0].out_value = &access_type_buf;  // 1 for physical
    
    fields[2].num_bits = 6;
    fields[2].out_value = &reg_addr_buf;
    
    // First scan: send address
    jtag_add_dr_scan(jtag_info->tap, 4, fields, TAP_IDLE);
    
    // Second scan: read value
    fields[1].in_value = (uint8_t *)value;
    jtag_add_dr_scan(jtag_info->tap, 4, fields, TAP_IDLE);
}
```

**Physical Address Encoding:**

```c
// Address macro in arm920t.c:56
#define ARM920T_CP15_PHYS_ADDR(x, y, z) ((x << 5) | (y << 1) << (z))

// Example addresses:
#define CP15PHYS_CTRL        ARM920T_CP15_PHYS_ADDR(0, 0x1, 0)  // Control
#define CP15PHYS_CACHETYPE   ARM920T_CP15_PHYS_ADDR(0, 0x0, 1)  // Cache type
#define CP15PHYS_TESTSTATE   ARM920T_CP15_PHYS_ADDR(0, 0xf, 0)  // Test state
```

Sources: [src/target/arm920t.c:56](), [src/target/arm920t.c:71-121]()

### Interpreted Access Implementation

Interpreted access executes actual MRC/MCR instructions through the core:

```c
// Interpreted read in arm920t.c:234-280
static int arm920t_read_cp15_interpreted(struct target *target,
                                         uint32_t cp15_opcode, 
                                         uint32_t address, 
                                         uint32_t *value) {
    // Load address into R1
    regs[1] = address;
    arm9tdmi_write_core_regs(target, 0x2, regs);
    
    // Enable interpreted mode
    arm920t_read_cp15_physical(target, CP15PHYS_TESTSTATE, &cp15c15);
    cp15c15 |= 1;  // Set interpret mode bit
    arm920t_write_cp15_physical(target, CP15PHYS_TESTSTATE, cp15c15);
    
    // Execute CP15 instruction (MRC) with ARM load
    arm920t_execute_cp15(target, cp15_opcode, ARMV4_5_LDR(0, 1));
    
    // Disable interpreted mode
    cp15c15 &= ~1U;
    arm920t_write_cp15_physical(target, CP15PHYS_TESTSTATE, cp15c15);
    
    // Retrieve value from R0
    arm9tdmi_read_core_regs(target, 0x1, regs_p);
}
```

Sources: [src/target/arm920t.c:234-280]()

### ARM926EJ-S CP15 Access

ARM926EJ-S uses a different scan chain 15 format with 14-bit addressing. The `arm926ejs_cp15_read` function [src/target/arm926ejs.c:41-113]() handles this by polling the `access_t` bit to ensure the operation completes.

```c
// ARM926 CP15 read in arm926ejs.c:41-113
static int arm926ejs_cp15_read(struct target *target, 
                               uint32_t op1, uint32_t op2,
                               uint32_t crn, uint32_t crm, 
                               uint32_t *value) {
    uint32_t address = ARM926EJS_CP15_ADDR(op1, op2, crn, crm);
    
    // 14-bit address field
    fields[2].num_bits = 14;
    fields[2].out_value = address_buf;
    
    // Access_t = 1 for read
    fields[1].num_bits = 1;
    fields[1].out_value = &access_t;
    
    // Poll until access completes (access_t returns 1)
    for (;;) {
        jtag_add_dr_scan(jtag_info->tap, 4, fields, TAP_IDLE);
        retval = jtag_execute_queue();
        
        if (buf_get_u32(&access_t, 0, 1) == 1)
            break;  // Access complete
    }
}
```

Sources: [src/target/arm926ejs.c:41-113]()

### ARM720T CP15 Access

The ARM720T uses a different sequence of JTAG scans to access CP15 registers, involving multiple "clock" cycles for fetch, decode, and execute stages. The `arm720t_scan_cp15` function [src/target/arm720t.c:32-85]() is a helper for these multi-stage operations.

```c
// CP15 read in arm720t.c:88-102
static int arm720t_read_cp15(struct target *target, uint32_t opcode, uint32_t *value)
{
	/* fetch CP15 opcode */
	arm720t_scan_cp15(target, opcode, NULL, 1, 1);
	/* "DECODE" stage */
	arm720t_scan_cp15(target, ARMV4_5_NOP, NULL, 1, 1);
	/* "EXECUTE" stage (1) */
	arm720t_scan_cp15(target, ARMV4_5_NOP, NULL, 1, 0);
	arm720t_scan_cp15(target, 0x0, NULL, 0, 1);
	/* "EXECUTE" stage (2) */
	arm720t_scan_cp15(target, 0x0, NULL, 0, 1);
	/* "EXECUTE" stage (3), CDATA is read */
	arm720t_scan_cp15(target, ARMV4_5_NOP, value, 1, 1);

	return ERROR_OK;
}
```

Sources: [src/target/arm720t.c:32-118]()

## Common ARM7/ARM9 Infrastructure

The `struct arm7_9_common` provides shared infrastructure for all ARM7 and ARM9 family processors.

### Core Structure

```mermaid
graph TB
    subgraph "arm7_9_common Structure"
        BASE["struct arm arm<br/>Base ARM architecture"]
        JTAG["struct arm_jtag jtag_info<br/>JTAG operations"]
        EICE["struct reg_cache *eice_cache<br/>EmbeddedICE registers"]
        
        BKPT["Breakpoint instruction values<br/>arm_bkpt, thumb_bkpt"]
        WP_STATE["Watchpoint state<br/>wp0_used, wp1_used<br/>wp_available"]
        SW_BP["Software breakpoint tracking<br/>sw_breakpoints_added<br/>sw_breakpoint_count"]
        
        FLAGS["Configuration flags<br/>has_single_step<br/>has_monitor_mode<br/>has_vector_catch"]
    end
    
    subgraph "Key Operations"
        DEBUG_ENTRY["arm7_9_debug_entry<br/>Enter debug state"]
        RESTORE["arm7_9_restore_context<br/>Exit debug state"]
        SET_BP["arm7_9_set_breakpoint<br/>Configure watchpoints"]
        UNSET_BP["arm7_9_unset_breakpoint<br/>Clear watchpoints"]
    end
    
    BASE --> DEBUG_ENTRY
    JTAG --> DEBUG_ENTRY
    EICE --> SET_BP
    WP_STATE --> SET_BP
    SW_BP --> SET_BP
```

Sources: [src/target/arm7_9_common.h:23-82]()

### Debug Entry and Context Saving

The `arm7_9_debug_entry` function [src/target/arm7_9_common.c:52]() is responsible for handling the transition into debug state, saving the processor's context, and determining the reason for entry.

```c
// Debug entry in arm7_9_common.c (conceptual - actual implementation varies)
static int arm7_9_debug_entry(struct target *target) {
    struct arm7_9_common *arm7_9 = target_to_arm7_9(target);
    
    // 1. Read debug status to determine entry reason
    embeddedice_read_reg(dbg_stat);
    debug_reason = buf_get_u32(dbg_stat->value, 6, 4);
    
    // 2. Save core registers via scan chain
    arm7_9->read_core_regs(target, 0xffff, core_regs);
    
    // 3. Read CPSR and determine processor mode
    arm_set_cpsr(arm, cpsr_value);
    
    // 4. Save banked registers for current mode
    arm7_9->read_core_regs(target, 0x7f00, banked_regs);
    
    // 5. Examine MMU and cache state (if applicable)
    arm7_9->post_debug_entry(target);
    
    return ERROR_OK;
}
```

Sources: [src/target/arm7_9_common.c:54-164]()

### Memory Access with Cache Management

For targets with MMU and cache, memory access functions like `arm720t_read_memory` [src/target/arm720t.c:265-286]() temporarily disable caches to ensure direct memory access and then restore the original state.

```c
// Memory read with cache disable in arm720t.c:265-286
static int arm720t_read_memory(struct target *target,
                               target_addr_t address, 
                               uint32_t size, 
                               uint32_t count, 
                               uint8_t *buffer) {
    struct arm720t_common *arm720t = target_to_arm720(target);
    
    // Disable cache but leave MMU enabled
    if (arm720t->armv4_5_mmu.armv4_5_cache.d_u_cache_enabled) {
        arm720t_disable_mmu_caches(target, 0, 1, 0);
    }
    
    retval = arm7_9_read_memory(target, address, size, count, buffer);
    
    // Re-enable cache
    if (arm720t->armv4_5_mmu.armv4_5_cache.d_u_cache_enabled) {
        arm720t_enable_mmu_caches(target, 0, 1, 0);
    }
    
    return retval;
}
```

Sources: [src/target/arm720t.c:188-286]()

## Target Implementation Examples

### ARM7TDMI Implementation

The ARM7TDMI core has a 3-stage pipeline. `arm7tdmi_clock_out` [src/target/arm7tdmi.c:108-120]() and `arm7tdmi_clock_data_in` [src/target/arm7tdmi.c:123-159]() are used for JTAG-based instruction and data transfer.

```mermaid
graph TB
    subgraph "ARM7TDMI Pipeline"
        FETCH["FETCH"]
        DECODE["DECODE"]
        EXECUTE["EXECUTE"]
    end
    
    subgraph "JTAG Operations"
        CLOCK_OUT["arm7tdmi_clock_out<br/>arm7tdmi.c:108-120<br/>Put instruction in pipeline"]
        CLOCK_IN["arm7tdmi_clock_data_in<br/>arm7tdmi.c:123-159<br/>Read data bus"]
    end
    
    subgraph "Debug Operations"
        EXAMINE["arm7tdmi_examine_debug_reason<br/>Read scan chain 1"]
        READ_REGS["arm7tdmi_read_core_regs<br/>2-stage pipeline consideration"]
        WRITE_REGS["arm7tdmi_write_core_regs<br/>2-stage pipeline consideration"]
    end
    
    FETCH --> DECODE
    DECODE --> EXECUTE
    
    CLOCK_OUT --> FETCH
    EXECUTE --> CLOCK_IN
```

**ARM7TDMI pipeline has 3 stages**, requiring fewer NOPs than ARM9:

```c
// Register read in arm7tdmi.c (simplified)
static void arm7tdmi_read_core_regs(struct target *target,
                                    uint32_t mask, 
                                    uint32_t *core_regs[16]) {
    // STMIA r0-15, [r0] at debug speed
    arm7tdmi_clock_out(jtag_info, ARMV4_5_STMIA(0, mask & 0xffff, 0, 0), 0);
    
    // fetch NOP, STM in DECODE stage
    arm7tdmi_clock_out(jtag_info, ARMV4_5_NOP, 0);
    
    // fetch NOP, STM in EXECUTE stage (1st cycle)
    arm7tdmi_clock_out(jtag_info, ARMV4_5_NOP, 0);
    
    for (i = 0; i <= 15; i++) {
        if (mask & (1 << i))
            arm7tdmi_clock_data_in(jtag_info, core_regs[i]);
    }
}
```

Sources: [src/target/arm7tdmi.c:34-103](), [src/target/arm7tdmi.c:105-263]()

### ARM920T Implementation (with MMU)

The ARM920T adds MMU and cache support to the ARM9TDMI core. The `arm920t_post_debug_entry` function [src/target/arm920t.c:399-471]() is crucial for reading CP15 registers to determine the MMU and cache state upon entering debug mode.

```c
// Post debug entry in arm920t.c:399-471
int arm920t_post_debug_entry(struct target *target) {
    struct arm920t_common *arm920t = target_to_arm920(target);
    
    // Read CP15 control register
    arm920t_read_cp15_physical(target, CP15PHYS_CTRL, 
                               &arm920t->cp15_control_reg);
    
    // Identify cache type
    arm920t_read_cp15_physical(target, CP15PHYS_CACHETYPE, 
                               &cache_type_reg);
    armv4_5_identify_cache(cache_type_reg, 
                          &arm920t->armv4_5_mmu.armv4_5_cache);
    
    // Determine MMU/cache state
    arm920t->armv4_5_mmu.mmu_enabled = 
        arm920t->cp15_control_reg & 0x1U;
    arm920t->armv4_5_mmu.armv4_5_cache.d_u_cache_enabled = 
        arm920t->cp15_control_reg & 0x4U;
    arm920t->armv4_5_mmu.armv4_5_cache.i_cache_enabled = 
        arm920t->cp15_control_reg & 0x1000U;
    
    // Save fault status/address
    arm920t_read_cp15_interpreted(target, 0xee150f10, 0x0, 
                                  &arm920t->d_fsr);
    arm920t_read_cp15_interpreted(target, 0xee160f10, 0x0, 
                                  &arm920t->d_far);
    
    return ERROR_OK;
}
```

Sources: [src/target/arm920t.c:20-38](), [src/target/arm920t.c:399-471]()

### ARM926EJ-S Implementation

ARM926EJ-S adds Jazelle support and uses different CP15 encoding. The `arm926ejs_examine_debug_reason` function [src/target/arm926ejs.c:208-309]() decodes the Method-Of-Entry field from the debug status register to determine why the core entered debug state.

```c
// Examine debug reason in arm926ejs.c:208-309
static int arm926ejs_examine_debug_reason(struct target *target) {
    // Read Method-Of-Entry field from debug status
    debug_reason = buf_get_u32(dbg_stat->value, 6, 4);
    
    switch (debug_reason) {
    case 0:  // No debug entry
    case 1:  // Breakpoint from EICE unit 0
    case 2:  // Breakpoint from EICE unit 1
    case 3:  // BKPT instruction
    case 4:  // Vector catch
    case 5:  // External breakpoint
    case 6:  // Watchpoint from EICE unit 0
    case 7:  // Watchpoint from EICE unit 1
    case 8:  // External watchpoint
    case 9:  // Internal debug request
    case 10: // External debug request
    case 11: // Debug re-entry from system speed access
    case 12: // Mystery reason (requires resume+halt)
    }
}
```

Sources: [src/target/arm926ejs.c:22-33](), [src/target/arm926ejs.c:208-309]()

### XScale Target Operations

XScale targets rely heavily on the debug handler for operations like `xscale_resume` [src/target/xscale.c:1106-1259](), which involves updating exception vectors, handling breakpoints, and communicating with the handler via TX/RX registers.

```c
// Resume with trace support in xscale.c:1106-1259
static int xscale_resume(struct target *target, bool current,
                        target_addr_t address, 
                        bool handle_breakpoints, 
                        bool debug_execution) {
    // Update exception vectors
    xscale_update_vectors(target);
    
    // Handle breakpoint at current PC
    if (handle_breakpoints) {
        struct breakpoint *breakpoint;
        breakpoint = breakpoint_find(target, current_pc);
        if (breakpoint) {
            // Single step over breakpoint
            xscale_enable_single_step(target, next_pc);
            xscale_send_u32(target, 0x30);  // Resume command
            xscale_debug_entry(target);      // Wait for step complete
            xscale_disable_single_step(target);
            xscale_set_breakpoint(target, breakpoint);
        }
    }
    
    // Send resume command (0x30 or 0x31 for trace)
    if (xscale->trace.mode != XSCALE_TRACE_DISABLED) {
        xscale_send_u32(target, 0x62);  // Clean trace buffer
        xscale_send_u32(target, 0x31);  // Resume with trace
    } else {
        xscale_send_u32(target, 0x30);  // Resume without trace
    }
    
    // Send CPSR and registers
    xscale_send_u32(target, buf_get_u32(arm->cpsr->value, 0, 32));
    for (i = 7; i >= 0; i--) {
        xscale_send_u32(target, 
                       buf_get_u32(arm->core_cache->reg_list[i].value, 0, 32));
    }
    xscale_send_u32(target, buf_get_u32(arm->pc->value, 0, 32));
    
    return ERROR_OK;
}
```

Sources: [src/target/xscale.c:1032-1069](), [src/target/xscale.c:1106-1259]()

## Configuration and Usage

### Target Declaration Examples

**ARM7TDMI:**
```tcl
target create $_TARGETNAME arm7tdmi -chain-position $_CHIPNAME.cpu
```

**ARM920T:**
```tcl
target create $_TARGETNAME arm920t -chain-position $_CHIPNAME.cpu
$_TARGETNAME configure -work-area-phys 0x00200000 -work-area-size 0x4000
```

**ARM926EJ-S:**
```tcl
target create $_TARGETNAME arm926ejs -chain-position $_CHIPNAME.cpu
$_TARGETNAME configure -work-area-phys 0x00200000 -work-area-size 0x20000
```

**ARM11:**
```tcl
target create $_TARGETNAME arm11 -chain-position $_CHIPNAME.cpu
arm11 memwrite burst enable
arm11 step_irq_enable on
```

**XScale:**
```tcl
target create $_TARGETNAME xscale -chain-position $_CHIPNAME.cpu
$_TARGETNAME configure -work-area-phys 0xa0000000 -work-area-size 0x4000
```

### Limitations and Considerations

**EmbeddedICE Watchpoint Limitations:**
- Only 2 hardware watchpoint units available
- One unit may be reserved for software breakpoint detection
- Watchpoint 1 may have restrictions on some variants

**ARM11 Specific:**
- Memory write burst operations may be unreliable on some implementations
- Hardware single-step support varies by implementation
- Some cores require software simulation for Thumb stepping

**XScale Specific:**
- Debug handler must be loaded before debug operations
- TX/RX registers are half-duplex
- DCC channel has no proper flow control
- Vector catch implementation differs from standard ARM

**CP15 Access:**
- Physical access is faster but limited to specific registers
- Interpreted access supports all CP15 operations but is slower
- Some operations require specific processor states

Sources: [src/target/arm7_9_common.c:376-436](), [src/target/arm11.c:60-74](), [src/target/xscale.c:31-48]()

---

