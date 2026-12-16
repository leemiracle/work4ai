<!-- source: DeepWiki mcp.deepwiki.com · repo infinition/capybara · extra page Interrupts & Exceptions (NVIC) · fetched 2026-11-16 -->

# Interrupts & Exceptions (NVIC)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/clock_probe.rs](examples/clock_probe.rs)
- [examples/horloge_probe.rs](examples/horloge_probe.rs)
- [examples/irq_probe.rs](examples/irq_probe.rs)
- [src/emulator/cpu/mod.rs](src/emulator/cpu/mod.rs)
- [src/emulator/cpu/nvic.rs](src/emulator/cpu/nvic.rs)
- [src/emulator/peripherals/snsys.rs](src/emulator/peripherals/snsys.rs)

</details>



This page details the implementation of the ARMv7-M Nested Vectored Interrupt Controller (NVIC), SysTick timer, exception stacking, return behavior (`EXC_RETURN`), and IT block state preservation within the Capybara emulator.

---

## 1. NVIC Architecture & Register Model

The Nested Vectored Interrupt Controller is modeled by the `Nvic` struct defined in `[src/emulator/cpu/nvic.rs:1-23]()`. It manages external interrupt enable and pending states through bit-array registers, the Vector Table Offset Register (`vtor`), and the SysTick countdown timer.

To avoid performance degradation from checking pending bits before every instruction, `Nvic` utilizes an `en_attente` optimization flag [src/emulator/cpu/nvic.rs:15-23](). When no interrupts or system ticks are pending, the CPU bypasses pending queue scans entirely.

### Core Register Mapping

`Nvic` exposes memory-mapped register access via `read_reg` and `write_reg` [src/emulator/cpu/nvic.rs:43-86]():
- **ISER / ICER (`0xE000_E100`..`0xE000_E19C`)**: Interrupt Set-Enable and Clear-Enable arrays (`iser: [u32; 8]`) [src/emulator/cpu/nvic.rs:3-4]().
- **ISPR / ICPR (`0xE000_E200`..`0xE000_E29C`)**: Interrupt Set-Pending and Clear-Pending arrays (`ispr: [u32; 8]`, `icpr: [u32; 8]`) [src/emulator/cpu/nvic.rs:5-6]().
- **VTOR (`0xE000_ED08`)**: Vector Table Offset Register (`vtor`), dictating the base address of the vector table [src/emulator/cpu/nvic.rs:10]().

```mermaid
graph TD
    subcode["Code Entity Space"]
        N["Nvic struct\n[src/emulator/cpu/nvic.rs:1-23]()"]
        CPU["Cpu struct\n[src/emulator/cpu/mod.rs:16-30]()"]
        Step["Cpu::step\n[src/emulator/cpu/mod.rs:64-103]()"]
        Req["Nvic::request_irq\n[src/emulator/cpu/nvic.rs:113-120]()"]
        Get["Nvic::get_highest_pending_irq\n[src/emulator/cpu/nvic.rs:122-131]()"]
    end

    subnl["Natural Language Space"]
        Triggers["External Hardware Peripherals / DMA"] -->|Calls| Req
        Req -->|Sets en_attente = true| N
        CPU -->|Checks en_attente in Thread mode| Step
        Step -->|Finds highest priority via| Get
    end

    Req --- N
    Get --- N
    Step --- CPU
```
*Figure 1: Natural Language to Code Entity mapping for NVIC interrupt request and polling flows.*

Sources: `[src/emulator/cpu/nvic.rs:1-140]()`, `[src/emulator/cpu/mod.rs:16-103]()`

---

## 2. SysTick Timer Integration

SysTick is system exception number 15, bypassing the external `ISER` enable blocks [src/emulator/cpu/nvic.rs:11-14, 88-89](). It is controlled entirely by `SYST_CSR`, `SYST_RVR`, and `SYST_CVR` [src/emulator/cpu/nvic.rs:7-9]().

### Ticking Logic

The method `Nvic::tick_systick` advances the current value register (`syst_cvr`) by the elapsed CPU cycle count [src/emulator/cpu/nvic.rs:91-111]():
- If `syst_cvr` drops to zero or below, it reloads from `syst_rvr` and sets the `COUNTFLAG` bit (`1 << 16`) in `syst_csr` [src/emulator/cpu/nvic.rs:97-99]().
- If `TICKINT` (`1 << 1`]`) is enabled, `systick_pending` and `en_attente` are set to `true`, signaling the CPU pipeline [src/emulator/cpu/nvic.rs:100-105]().

Sources: `[src/emulator/cpu/nvic.rs:7-14](), [src/emulator/cpu/nvic.rs:91-111]()`

---

## 3. Exception Lifecycle, Stacking, and Preemption

Exceptions are polled within `Cpu::step` prior to executing the next instruction [src/emulator/cpu/mod.rs:64-103](). 

### Dispatch Conditions

To prevent unbounded stack growth without a fully prioritized nesting scheduler, exception entry is restricted [src/emulator/cpu/mod.rs:87-90]():
1. `self.nvic.en_attente` must be asserted [src/emulator/cpu/mod.rs:90]().
2. The CPU must be operating in `Mode::Thread` [src/emulator/cpu/mod.rs:90]().
3. `primask` must be `0` (interrupts globally enabled) [src/emulator/cpu/mod.rs:90]().

If these conditions hold, the core checks SysTick first (`self.nvic.systick_pending`), followed by external interrupts via `get_highest_pending_irq()` [src/emulator/cpu/mod.rs:91-99]().

```mermaid
graph TD
    Start["Cpu::step"] --> CheckHalt["Is Halted?"]
    CheckHalt -->|No| CheckReturn["Is PC >= 0xFFFF_FFF0?"]
    CheckReturn -->|Yes| ExecReturn["exception_return()"]
    CheckReturn -->|No| CheckPending["nvic.en_attente && Mode::Thread && primask == 0"]
    CheckPending -->|Yes| CheckSysTick["systick_pending?"]
    CheckSysTick -->|Yes| EnterSysTick["enter_exception(SYSTICK)"]
    CheckSysTick -->|No| CheckIRQ["get_highest_pending_irq()"]
    CheckIRQ -->|Some(irq)| EnterIRQ["enter_exception(irq + 16)"]
    CheckPending -->|No| FetchInst["Fetch and Execute Instruction"]
    CheckIRQ -->|None| ClearAttente["nvic.en_attente = false"]
    ClearAttente --> FetchInst
```
*Figure 2: Exception evaluation and dispatch pipeline inside `Cpu::step`.*

Sources: `[src/emulator/cpu/mod.rs:64-103](), [src/emulator/cpu/nvic.rs:122-131]()`

---

## 4. Exception Return and `EXC_RETURN` Handling

When an exception handler finishes, the program counter (`pc`) is loaded with an `EXC_RETURN` magic value in the range `0xFFFF_FFF0` to `0xFFFF_FFFF`.

### Return Execution

In `Cpu::step`, if `pc >= 0xFFFF_FFF0` while the CPU is in `Mode::Handler`, `exception_return` is invoked rather than fetching a standard instruction [src/emulator/cpu/mod.rs:74-81]():
- The processor restores registers and stack pointers (`MSP`/`PSP`) from the stacking frame.
- Processor mode transitions back from `Mode::Handler` to `Mode::Thread`.

Sources: `[src/emulator/cpu/mod.rs:74-81]()`

---

## 5. IT Block State (`ITSTATE`) Preservation

ARMv7-M supports IT (If-Then) blocks for conditional execution of up to four consecutive Thumb instructions.

### State Advancement

The 8-bit `itstate` register tracks the active condition mask and execution status (`self.regs.itstate`) [src/emulator/cpu/mod.rs:135-146]():
- Before executing an instruction, if `(self.regs.itstate & 0x0F) != 0`, the current condition is evaluated via `Thumb16::eval_condition` [src/emulator/cpu/mod.rs:138-140]().
- `self.advance_itstate()` updates the state bits prior to instruction execution [src/emulator/cpu/mod.rs:141]().
- If the condition evaluates to false (`!taken`), the instruction is skipped, consuming 1 cycle [src/emulator/cpu/mod.rs:142-145]().

Sources: `[src/emulator/cpu/mod.rs:135-146]()`

---

