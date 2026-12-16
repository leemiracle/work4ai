<!-- source: DeepWiki mcp.deepwiki.com · repo Theldus/bread · extra page Serial Message Handling and Stop Events · fetched 2026-11-16 -->

# Serial Message Handling and Stop Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gdb.c](gdb.c)

</details>



This page details the serial message state machine, target stop data structures, halt reason reporting, and memory/breakpoint interaction implemented on the host bridge side within `gdb.c`.

---

## 1. Serial Message Handling State Machine (`serial_handle`)

The host bridge communicates with the target-side debug stub (`dbg.asm`) over a serial link. Incoming bytes from the serial file descriptor (`serial_fd`) are processed through a state machine that identifies command headers, register updates, memory reads/writes, single-stepping notifications, and breakpoint/watchpoint management events.

The serial state identifiers are defined as preprocessor macros [gdb.c:50-60]():

| Macro Name | Value | Description |
| :--- | :--- | :--- |
| `SERIAL_STATE_START` | `0x10` | Initial state waiting for command opcodes from target. |
| `SERIAL_STATE_ADD_SW_BREAK` | `0xA8` | Request to add software breakpoint. |
| `SERIAL_STATE_REM_SW_BREAK` | `0xB8` | Request to remove software breakpoint. |
| `SERIAL_STATE_SS` | `0xC8` | Single-step execution notification/command. |
| `SERIAL_STATE_READ_MEM_CMD` | `0xD8` | Memory read command state. |
| `SERIAL_STATE_CONTINUE` | `0xE8` | Continue execution state. |
| `SERIAL_STATE_WRITE_MEM_CMD` | `0xF8` | Memory write command state. |
| `SERIAL_STATE_REG_WRITE` | `0xA7` | Register write request state. |
| `SERIAL_STATE_ADD_HW_WATCH` | `0xB7` | Add hardware watchpoint state. |
| `SERIAL_STATE_REM_HW_WATCH` | `0xC7` | Remove hardware watchpoint state. |
| `SERIAL_MSG_OK` | `0x04` | Acknowledgment message byte. |

### Serial Message State Machine Flow

```mermaid
graph TD
    subg ["Serial Command Routing"]
        A["serial_fd"] --> B["serial_handle"]
        B --> C["SERIAL_STATE_START"]
        C --> D["SERIAL_STATE_ADD_SW_BREAK"]
        C --> E["SERIAL_STATE_REM_SW_BREAK"]
        C --> F["SERIAL_STATE_SS"]
        C --> G["SERIAL_STATE_READ_MEM_CMD"]
        C --> H["SERIAL_STATE_WRITE_MEM_CMD"]
        C --> I["SERIAL_STATE_REG_WRITE"]
        C --> J["SERIAL_STATE_ADD_HW_WATCH"]
        C --> K["SERIAL_STATE_REM_HW_WATCH"]
        C --> L["SERIAL_STATE_CONTINUE"]
    end
```

Sources: [gdb.c:40-62]()

---

## 2. Stop Data Structure (`x86_stop_data`) and Halt Reasons

Whenever the target debugger suspends execution (due to a breakpoint, watchpoint, single-step trap, or user interruption), it transmits a block of stop data back to the host bridge. This payload is captured into `union x86_stop_data` [gdb.c:126-138]().

### Data Layout

The stop data packet includes saved real-mode registers (`struct srm_x86_regs`), the stop reason code, the faulting/stopping address, and saved instruction bytes (when compiled without `UART_POLLING`) [gdb.c:126-138]().

```c
struct srm_x86_regs
{
	uint32_t edi;
	uint32_t esi;
	uint32_t ebp;
	uint32_t esp;
	uint32_t ebx;
	uint32_t edx;
	uint32_t ecx;
	uint32_t eax;
	uint16_t gs;
	uint16_t fs;
	uint16_t es;
	uint16_t ds;
	uint16_t ss;
	uint16_t eip;
	uint16_t cs;
	uint16_t eflags;
} __attribute__((packed));

union x86_stop_data
{
	struct d
	{
		struct   srm_x86_regs x86_regs;
		uint8_t  stop_reason;
		uint32_t stop_addr;
#ifndef UART_POLLING
		uint8_t  saved_insns[4];
#endif
	} __attribute__((packed)) d;
	uint8_t data[sizeof (struct d)];
} x86_stop_data;
```

### Stop Reasons

The bridge recognizes specific stop reason codes sent by the target stub [gdb.c:67-70]():
* `STOP_REASON_NORMAL` (`10`): Triggered by normal software/hardware breakpoints, single-stepping, or manual halts.
* `STOP_REASON_WATCHPOINT` (`20`): Triggered when a debug register (DR0-DR7) watchpoint condition is met.

### Halt Reason Reporting (`send_gdb_halt_reason`)

The function `send_gdb_halt_reason()` translates the target's stop reason into standard GDB Remote Serial Protocol (RSP) stop reply packets [gdb.c:222-242]():

```mermaid
graph TD
    subg ["Stop Event Translation"]
        A["Target Stop Event"] --> B["x86_stop_data"]
        B --> C["stop_reason"]
        C --> D{"stop_reason == STOP_REASON_NORMAL?"}
        D -- Yes --> E["send_gdb_cmd S05"]
        D -- No --> F["snprintf T05watch:stop_addr"]
        F --> G["send_gdb_cmd T05watch..."]
        E --> H["send_gdb_halt_reason"]
        G --> H
    end
```

Sources: [gdb.c:67-138](), [gdb.c:222-242]()

---

## 3. Instruction Patching and Memory Operations

To handle breakpoints and memory inspection safely in real-mode x86, the bridge coordinates memory reads, writes, and address translation.

### Address Translation (`TO_PHYS`)
Real-mode segment-offset pairs are converted to linear physical addresses using the macro [gdb.c:37-38]():
```c
#define TO_PHYS(S,O) (((S) << 4)+(O))
```

### Memory Dumps and Breakpoint Caching
Memory reads and writes interact with a local cache buffer (`dump_buffer`) to optimize packet generation for GDB memory requests (`m` and `M` packets). Software breakpoints utilize `breakpoint_insn_addr` to track active patch locations [gdb.c:75-82](). When instructions are read or modified around breakpoint zones, the bridge ensures original instruction bytes are preserved or restored accordingly via `saved_insns` [gdb.c:133-135]().

Sources: [gdb.c:37-82](), [gdb.c:126-138]()

---

